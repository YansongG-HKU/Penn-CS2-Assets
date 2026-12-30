"""Measure the reopened stadium with the documented BaseColor cutout, alongside uncut bounds."""
from franklin_live import K,cap_intervals
from window_match import data
from review import j,save
from palette import sample
from PIL import Image
from pathlib import Path
import sys,numpy as np,shapely
def hit(m,p,d,img):
    ray=np.broadcast_to(np.asarray(d,dtype=float),p.shape)
    points=p.copy()
    distance=np.zeros(len(p))
    todo=np.arange(len(p))
    for _ in range(12):
        f,h,w=m.cast(points[todo],ray[todo])
        distance[todo]+=h
        if img is None:break
        seen=f>=0
        if not seen.any():break
        where=todo[seen]
        uv=m.sample(f[seen],w[seen])
        empty=sample(img,uv,'BaseColor',False)[:,3]<=127.5
        todo=where[empty]
        if not len(todo):break
        distance[todo]+=.0002
        points[todo]=p[todo]+ray[todo]*distance[todo,None]
    else:raise ValueError('alpha ray loops')
    return distance
def rays(mid,old,new,image,step=.14):
    X,Y=np.meshgrid(np.arange(-115,115,step)+step*.413,np.arange(-76,74,step)+step*.17)
    start=np.stack([X.ravel(),Y.ravel(),np.ones(X.size)*50.],1)
    def z(m,image,d,b):
        u=start.copy();u[:,2]=b
        return np.concatenate([b+d*hit(m,w,[0.,0.,d],image) for w in np.array_split(u,15)])
    def scores(a,b,d):
        inside=(a>2.)&(b>2.) if d<0 else (np.isfinite(a)&np.isfinite(b))
        e=abs(a[inside]-b[inside])
        def cnt(t):return round(float(np.sum(t)*step*step),4)
        rec=dict(common_m2=cnt(inside),p90_m=round(float(np.percentile(e,90)),5),p95_m=round(float(np.percentile(e,95)),5),
            gt_5cm_m2=cnt(e>.05),gt_1m_m2=cnt(e>1.),mean_m=round(float(e.mean()),5))
        if d<0:
            rec.update(mid_only_gt2_m2=cnt((a>2.)&(b<=2.)),far_only_gt2_m2=cnt((a<=2.)&(b>2.)),peak_m=round(float(b.max()),5))
        else:rec.update(missing_m2=cnt(np.isfinite(a)&~np.isfinite(b)),additional_m2=cnt(~np.isfinite(a)&np.isfinite(b)))
        return rec
    out=dict(samples=len(start),step_m=step)
    for name,d,b in [('top',-1,50.),('bottom',1,-5.)]:
        a=z(mid,None,d,b)
        out[name]={'before':scores(a,z(old,None,d,b),d),'after':scores(a,z(new,image,d,b),d)}
    return out
def slots(mid,new,img,B):
    line=shapely.LineString(B[:,:2]);interval=cap_intervals(mid,B)
    along=np.arange(.02,line.length,.04)
    def xy(x):return shapely.get_coordinates(shapely.line_interpolate_point(line,x))
    def check(s):
        c=xy(s)
        u=xy(s+.01)-xy(s-.01);n=np.column_stack([u[:,1],-u[:,0]])
        n/=np.linalg.norm(n,axis=1,keepdims=True)
        start=np.column_stack([c-.41*n,np.full(len(c),30.)])
        h=30.-hit(new,start,[0.,0.,-1.],img)
        matched_h=30.-hit(mid,start,[0.,0.,-1.],None)
        def scan(z,dir):
            orig=np.column_stack([c-dir*2.*n,np.full(len(c),z)])
            return hit(new,orig,np.column_stack([dir*n,np.zeros(len(n))]),img)<3.
        return np.array([h>26.0,scan(25.65,-1),scan(25.65,1),scan(25.,-1),h>24.0,matched_h>24.0])
    report={}
    for desc,S in [('expected_caps',interval.mean(1)),('expected_gaps',(interval[:-1,1]+interval[1:,0])/2),('profile_4cm',along)]:
        masks=check(S)
        report[desc]=dict(n=len(S),top=int(masks[0].sum()),front=int(masks[1].sum()),back=int(masks[2].sum()),
            solid_wall_at_25m=int(masks[3].sum()),solid_under_top=int(masks[4].sum()),source_under_top=int(masks[5].sum()),
            new_under_top_misses=int((masks[5]&~masks[4]).sum()),
            top_runs=int(np.diff(masks[0].astype(int),prepend=0).clip(min=0).sum()),
            front_runs=int(np.diff(masks[1].astype(int),prepend=0).clip(min=0).sum()),
            back_runs=int(np.diff(masks[2].astype(int),prepend=0).clip(min=0).sum()))
    return report
def run(root,dest,geo,out):
    stem=j(root/'index.json')[K]['base']
    mid,old,new=[data(r/'cache',K,stem,l)[0]for r,l in [(root,1),(root,2),(dest,2)]]
    img=np.asarray(Image.open(dest/'staged'/K/(stem+'_LOD2_BaseColor.png')))
    B=np.asarray(j(geo/(K+'.json'))['profile'])
    s=slots(mid,new,img,B);print(s,flush=True)
    r=rays(mid,old,new,img);print(r,flush=True)
    save(out,dict(asset=K,clip_threshold=.5,slots=s,vertical=r))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
