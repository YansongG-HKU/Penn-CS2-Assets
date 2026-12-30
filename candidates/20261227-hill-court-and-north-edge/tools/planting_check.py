"""Re-sample the new planting beds and Hill entrance from the Blender return path."""
from palette import sample,encode
from PIL import Image
from anchor_faces import fbx
from planting import beds,asset
from scipy.spatial import cKDTree
def down9(root,k,l,p,colour=False,z=.117):
    f,m=fbx(root,k,l);o=np.c_[p,np.full(len(p),z)]
    i,d,b=m.cast(o,np.broadcast_to([0.,0.,-1.],o.shape))
    if colour:
        img=np.asarray(Image.open(f.parent/(j(root/'index.json')[k]['base']+('_LOD2' if l==2 else '')+'_BaseColor.png')))
        c=sample(img,m.sample(i,b),'BaseColor')
        return np.where(i<0,np.nan,z-d),c[:,:3]
    return np.where(i<0,np.nan,z-d)
def bed_points(plan):
    ps=[];green=[]
    for i,(first,last,x,y) in enumerate(plan):
        lo,hi=x[:2]
        a,b=(hi-lo)
        X,Y=np.meshgrid(np.arange(lo[0]+.027,hi[0],.055),np.arange(lo[1]+.027,hi[1],.055))
        p=np.c_[X.ravel(),Y.ravel()]
        mask=((p>=y[0])&(p<=y[1])).all(1)
        ps.append(p);green.extend(mask)
    return np.vstack(ps),np.array(green)
def stripe_checks(prev,dest,k):
    plan=list(beds(asset(prev,k,1)));p,green=bed_points(plan)
    z,a=down9(dest,k,1,p,True)
    before,old=down9(prev,k,2,p,True)
    after,new=down9(dest,k,2,p,True)
    r=down9(dest,k,0,p)
    info=dict(step_m=.055,samples=len(p))
    def stats(m):
        return np.round(np.percentile(m,[50,95,100]),6).tolist()
    for part,mask in [('inside',green),('border',~green)]:
        assert np.isfinite([r[mask],z[mask],before[mask],after[mask]]).all()
        dif=np.abs(z-r);target=np.where(green,.080,.060)
        selected=mask&(abs(z-target)<.00005)
        row=dict(total=int(mask.sum()),mid_design_exceptions=int((mask&~selected).sum()),near_middle_z_p50_p95_max=stats(dif[mask]))
        for name,v,t in [('prior',before,old),('new',after,new)]:
            dz=abs(z-v);dv=abs(t-a)
            row[name]=dict(delta_m_p50_p95_max=stats(dz[mask]),mean_m=round(float(dz[mask].mean()),7),
                over25mm=int((dz[mask]>.025).sum()),base_rgb_mean_abs=round(float(dv[mask].mean()),4),
                base_rgb_median=np.round(np.median(t[mask],axis=0),3).tolist(),
                target_median=np.median(a[mask],axis=0).round(3).tolist())
        info[part]=row
    return info
from hill_openings import survey
from hill_seat import window_grid,match
from support_scan import tags
from plate_rays import inspect
from components import components,topology
from review import j,save
from rays import Mesh
from pathlib import Path
from fbx_helpers import digest
from planting import penn
import numpy as np,sys
def check_hill(prev,root):
    k=penn[0];f,base=fbx(root,k,0)
    origins=[]
    for g in components(base.p,base.t):
        t=base.tri[g]
        if t[:,:,2].max()>23.9:origins.append((t[:,:,:2].min((0,1))+t[:,:,:2].max((0,1)))*.5)
    assert len(origins)==62
    _,w2=fbx(root,k,2,'_Win')
    out=[]
    for l in range(3):
        h,m=fbx(root,k,l);source,old=fbx(prev,k,l)
        pane,w=fbx(root,k,l,'_Win')
        assert digest(pane)==digest(fbx(prev,k,l,'_Win')[0])
        x=survey(m,l,np.asarray(origins),dict(shell_start=172,shell_triangles=68))
        x.update(level=l,prior=digest(source),current=digest(h),window=digest(pane))
        clusters=tags(m.tri,[.0012])[0]
        x['shells']=len(np.unique(clusters))
        assert x['shells']==1
        x['plate_checks']=[inspect(z)[0]for z in (old,m)]
        assert x['plate_checks'][1]['centers_exposed']==0
        centres=[]
        for g in components(m.p,m.t):
            t=m.tri[g];lo=t.min((0,1));hi=t.max((0,1));c=(lo+hi)*.5
            if abs(abs(c[0])-2.57)<.0001 and .95<hi[2]<1 and lo[2]<.001:centres.append(c[:2])
        expect=np.array([[u,v]for u in (-2.57,2.57)for v in (-22.2,-21.05,-19.75,-18.6)])
        assert len(centres)==8 and np.max(cKDTree(centres).query(expect)[0])<.00001
        x['bridge_balusters_xy_m']=np.round(centres,5).tolist()
        if l<2:
            assert np.array_equal(m.t,old.t) and np.array_equal(m.uv,old.uv)
            idx=max(components(m.p,m.t),key=len)
            # Only the main architectural shell, no frames or trim.
            sel=[g for g in components(m.p,m.t) if len(g)==110 and np.ptp(m.tri[g,:,:2],axis=(0,1)).min()>35.]
            assert len(sel)==1
            wall=Mesh(m.p,m.t[sel[0]])
            d,D,i=match(w,w2);assert max(abs(d))<.000015
            s,n=window_grid(w)
            dx=n[:,[1,0,2]]*[-1,1,0]
            a,b=np.meshgrid(np.linspace(-.56,.56,9),np.linspace(-.61,.61,11))
            o=s[:,None,:]+dx[:,None,:]*a.ravel()[None,:,None]
            o[:,:,2]+=b.ravel()
            i,r,_=wall.cast(o.reshape(-1,3),np.broadcast_to(-n[:,None,:],o.shape).reshape(-1,3))
            assert (i>=0).all() and min(r)>.01795 and max(r)<.01805
            x.update(panes=len(s),sampled=len(i),clearance_m=[round(float(v),7)for v in (min(r),max(r))])
        else:
            # The exact silhouette tangent at y=-18 is ambiguous at
            # one projection size. Step either side with physical rays.
            rows=[]
            for sign in [-1,1]:
                z=np.arange(.021,21.68,.01)
                for offset in [-.001,.001]:
                    p=np.c_[np.full(len(z),40.*sign),np.full(len(z),-18.+offset),z]
                    t,d,_=m.cast(p,np.broadcast_to([-sign,0.,0.],p.shape))
                    hit=t>=0
                    count=int((hit&(m.n[t,0]*sign<0.)).sum())
                    rows.append(dict(sign=sign,offset_m=offset,rays=len(p),hits=int(hit.sum()),back=count))
                    assert not count
            x.update(edge_probes=rows)
        out.append(x)
    return out
def main(prev,root,out):
    info={}
    for k in sorted(j(root/'index.json')):
        if k not in penn:continue
        v=stripe_checks(prev,root,k)
        assert v['inside']['new']['over25mm']==v['border']['new']['over25mm']==0
        if k==penn[0]:v['hill']=check_hill(prev,root)
        info[k]=v
        print(k,v['samples'],v['border']['new']['delta_m_p50_p95_max'][-1],flush=True)
    save(out,info)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
