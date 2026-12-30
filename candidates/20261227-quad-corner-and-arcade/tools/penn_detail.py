"""Measure exactly what the imported candidates contain, including precision loss on _Win."""
from pathlib import Path
import numpy as np,sys
from anchor_faces import fbx
from rays import Mesh
from support_scan import tags
from plate_rays import inspect
from components import topology,components
from window_match import measures,support
from glass_metrics import measure
from review import j,save
def shoot(m,p,u):
    p=np.asarray(p,float).reshape(-1,3)
    return m.cast(p,np.broadcast_to(np.asarray(u,float),p.shape))
def coverage(w,m):
    # Independent of the centroid test. Occluded behind the opaque muntins is allowed.
    groups=components(w.p,w.t,1e-5)
    B=np.array([[i+.231,j+.416,18.-i-j-.647]for i in range(18)for j in range(18-i)])/18.
    p=(B@w.tri).reshape(-1,3)
    n=np.repeat(w.n,len(B),axis=0)
    back,d,b=shoot(m,p,-n)
    i,dist,q=shoot(m,p,n)
    visible=(i<0)|(dist>=.395)
    backed=(back>=0)&(d>.0009)&(d<=.201)
    short=backed&(d<.051)
    pane=np.array([visible.reshape(-1,len(B))[g].mean()for g in groups])
    return dict(groups=len(pane),samples=len(p),within_51mm=int(short.sum()),within_201mm=int(backed.sum()),
            visible=int(visible.sum()),unbacked_visible=int((visible&~backed).sum()),
            fully_obscured=int((pane==0).sum()),least_exposed_fraction=round(float(pane.min()),6),
            median_back_m=round(float(np.median(d)),6),p95_back_m=round(float(np.percentile(d,.95*100)),6)if np.mean(np.isfinite(d))>.952 else None)
def checks(root,k,body_uv=False):
    levels=[]
    for l in range(3):
        _,m=fbx(root,k,l)
        _,w=fbx(root,k,l,'_Win')
        _,ref=fbx(root,k,0,'_Win')
        def uv(q):return [measure(q.astype(r).astype('f8')) for r in ('f4','f2')]
        t=tags(m.tri,[.0012])[0]
        floor=float(m.p[:,2].min())
        ids=np.unique(t[m.tri[:,:,2].min(1)<=max(.005,floor+.006)])
        nc=len(np.unique(t))-len(ids)
        report,stats=inspect(m)
        a=dict(tris=len(m.t),windows=len(w.t),body_topology=topology(m.p,m.t),
           base_and_summit_m=[round(float(x),6) for x in (floor,m.p[:,2].max())],
           clusters_clear_of_structure=nc,overlap=report,win_uv=uv(w.uv),window_trace=measures(w,ref),
           backing=coverage(w,m))
        if body_uv:a['body_uv']=uv(m.uv)
        levels.append(a)
    return levels
