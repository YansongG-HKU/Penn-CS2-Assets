"""Construct material charts and use the old 5×5 window atlas cells.
Dormer louvres and wall openings follow the revised façade in irvine_detail.
"""
from irvine_detail import *
from panelatlas import *
from rays import bary,blend3
from texture_finish import encode_png
from uv_study import ROLES
from PIL import Image
from palette import sample
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
def pri(c):
    if c.key=='site':return .447 if c.norm[2]>.9 else .19
    if c.norm[2]<-.96 and c.key in ('cross','podium','slate','drum','north'):return .31
    if c.mat in ('iron','wood','oak'):return .89
    if c.mat in ('brick','slate'):return 1.13
    return 1.
def glass(h,src):
    # Preserve a unique, upright sub-cell for each surviving aperture.
    old=list(groups(src).values())
    windows=list(h.panes.values())
    def center(t):return (t.min((0,1))+t.max((0,1)))/2
    A=np.stack([center(t)for t in windows]);B=np.stack([center(src.tri[g])for g in old])
    d=cdist(A,B)
    cost=d+6*np.not_equal.outer(np.array([len(t)>2 for t in windows]),np.array([len(g)>2 for g in old]))
    i,j=linear_sum_assignment(cost)
    assert len(i)==len(windows)==75
    UV=[]
    for a,b in zip(i,j):
        t=windows[a];g=old[b];q=src.uv[g];N=normal(t)[0]
        assert np.dot(N,normal(t).T).min()>.9999 and abs(N[2])<.001
        up=np.array([0.,0.,1.]);axes=np.stack([np.cross(up,N),up])
        xy=t@axes.T
        scale=np.min(np.ptp(q,axis=(0,1))/np.ptp(xy,axis=(0,1)))
        out=(xy-center(xy))*scale+center(q)
        assert np.all((out*5).astype(int)==(q.mean((0,1))*5).astype(int))
        UV.append(out)
    uv=np.concatenate(UV)
    for V in [uv,uv.astype('f2').astype('f8')]:
        report=measure(V)
        assert not report['intersections'] and not report['small'],report
    return geometry(np.concatenate(windows),uv),dict(zip(h.panes,j.tolist()))
colors={'granite':(113,109,103),'paving':(128,123,112),'grass':(57,83,37),'stone':(163,154,133),
        'cream':(189,181,157),'brick':(111,55,43),'slate':(51,56,60),'copper':(41,73,65),
        'iron':(29,31,30),'zinc':(109,121,120),'patina':(71,121,110),'oak':(55,36,28),'wood':(86,52,35)}
def value(m,role):
    if role=='BaseColor':return colors[m]
    if role=='Emissive':return (0,0,0,255)
    if role=='Normal':return (128,128,255)
    if role=='ControlMask':
        if m in ('paving','granite'):return (0,255,0,0)
        if m=='grass':return (0,0,0,0)
        if m=='brick':return (0,255,0,255)
        if m in ('stone','cream'):return (255,0,0,255)
        if m=='slate':return (0,0,255,0)
        return (0,0,0,255)
    if m in ('zinc','copper','patina'):return (77,0,0,102)
    return (102,0,0,127) if m=='slate' else (0,0,0,dict(iron=127,grass=13,granite=115,brick=38).get(m,51))
def paint(tiles,role):
    s=tiles.S
    def patch(c,u,v,dst,turn):
        m=c.mat
        if c.key in ['cross','podium','north','lift0','lift1'] and c.norm[2]>.93:m='slate'
        if c.key=='slate' and c.norm[2]<.08:m='stone'
        if c.key=='parapet' and c.norm[2]<.9:m='stone'
        dst[:]=value(m,role)
        if c.key=='cross' and s==1024:
            z=c.origin[2]+u*c.axis[0,2]+v*c.axis[1,2]
            dst[np.broadcast_to(z>28.523,dst.shape[:2])]=value('stone',role)
        if role not in ('Normal','BaseColor') or m not in ('brick','slate','paving'):return
        V=v+c.origin@c.axis[1];U=u+c.origin@c.axis[0]
        if m=='paving':
            if c.norm[2]<.9:return
            h,w=1.32,1.32
        elif m=='brick':h,w=.098,.243
        else:h,w=.266,.396
        y=np.floor(V/h);x=np.floor(U/w+.5*(y%2))
        d=(U/w+.5*(y%2)-x-.5)*w;e=(V/h-y-.5)*h
        thick={'brick':.014,'slate':.027,'paving':.035}[m]
        a=np.clip(1-(.5*w-abs(d))/thick,0.,1.)
        b=np.clip(1-(.5*h-abs(e))/thick,0.,1.)
        factor=1 if s>1024 else (.45 if m!='brick'else .215)
        if role=='Normal':
            strength=(16 if m!='paving' else 7)*factor
            nu=(np.sign(d)*a*strength).astype(int)
            nv=(np.sign(e)*b*strength).astype(int)
            dst[:,:,0]=128-nv if turn else 128+nu
            dst[:,:,1]=128+nu if turn else 128+nv
            dst[:,:,2]=np.round(127.5+np.sqrt(127.5**2-nu**2-nv**2))
        else:
            jitter=((x*79+y*29+x*y*11+13*x*x+41*y*y)%193/193.-.5)
            val=jitter*({'brick':20,'slate':12,'paving':5}[m])+np.maximum(a,b)*(30 if m=='brick'else -20)
            dst[:]=np.clip(dst+np.round(factor*val[:,:,None]),0,255)
    if role=='Emissive':return np.broadcast_to(np.array([0,0,0,255],'u1'),(s,s,4))
    return tiles.paint(value('iron',role),patch)
def reprojection(mid,far,S,h):
    # Four sub-texel rays for thin jambs and window trim, averaged within
    # their chart. Never transfer camera lighting or the source normals.
    ids=texels(far.uv,S)
    y,x=np.where(ids>=0)
    f=ids[y,x];q=far.uv[f];N=far.n[f]
    allow=np.array([k not in h.base for k,(_,t)in h.m.items() for n in t])
    for dy,dx in [(a,b) for a in (.243,.757) for b in (.243,.757)]:
        P=blend3(far.tri[f],bary(q,np.c_[x+dx,S-y-dy]/S))
        j,d,w=mid.cast(P+N*.61,-N)
        step=np.einsum('ij,ij->i',N,mid.n[j])
        keep=(j>=0)&(d<.765)&(step>.58)&allow[j]
        yield y[keep],x[keep],mid.sample(j[keep],w[keep])
def main(root,dest,src):
    halls=[Detailed(src,i)for i in range(3)]
    halls[1].base=set(halls[2].m)
    win,names=glass(halls[0],fbx(root,K,0,'_Win')[1])
    result=dict(window_count=len(halls[0].panes),retained_cells=names,levels={})
    levels=[Tiles(halls[:2],4096,5,6,pri),Tiles(halls[2:],1024,4,6,pri)]
    bodies=[]
    for l,h in enumerate(halls):
        m=geometry(h.data(),levels[l//2].assign(l%2))
        assert not any(topology(m.p,m.t).values())
        assert np.array_equal(np.concatenate(list(h.panes.values())),win.tri)
        result['levels'][l]=dict(body=generate(root,dest,K,l,'',m),windows=generate(root,dest,K,l,'_Win',win))
        bodies.append(m)
    result['atlas']=[t.stat for t in levels]
    probes=list(reprojection(bodies[1],bodies[2],1024,halls[1]))
    result['trim_subsamples']=sum(len(x)for y,x,q in probes)
    out=dest/'edits'/K
    for l,t in enumerate(levels):
        f=fbx(root,K,2*l)[0]
        for role in ROLES:
            src=f.with_name(f.stem+'_'+role+'.png')
            image=paint(t,role)
            if l and role in ['BaseColor','ControlMask','MaskMap']:
                donor=np.asarray(Image.open(out/src.name.replace('_LOD2','')))
                avg=image.astype('f4')
                for y,x,q in probes:
                    avg[y,x]+=(sample(donor,q,role).astype(float)-image[y,x])*.25
                image=np.clip(np.round(avg),0,255).astype('u1')
            (out/src.name).write_bytes(encode_png(src.read_bytes(),image))
            print(src.name,(out/src.name).stat().st_size,flush=True)
    save(dest/'records'/(K+'.json'),result)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
