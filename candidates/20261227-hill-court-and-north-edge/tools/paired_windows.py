"""Pair full-size pane groups by UV and geometry. Depth, not window scale or rotation, is allowed to vary."""
from pathlib import Path
from components import components
from window_match import data
from rays import Mesh
from support_scan import tags
from review import j,save
import numpy as np,sys,re
from collections import Counter
from scipy.spatial import cKDTree
def match(pane,ref,tol=.8):
    if len(pane.t)!=len(ref.t):return
    # Unique 2D UV triangles on windows are the key irrespective of face order.
    d,ix=cKDTree(ref.uv.mean(1)).query(pane.uv.mean(1))
    if np.max(d)>1.e-6 or len(set(ix))!=len(ix):return
    if np.max(abs(pane.n-ref.n[ix]))>.001:return
    u=pane.uv;x=ref.uv[ix]
    remap=np.argmin(np.linalg.norm(u[:,:,None]-x[:,None,:],axis=3),axis=2)
    if np.max(abs(u-x[np.arange(len(x))[:,None],remap]))>1.e-6:return
    tri=ref.tri[ix][np.arange(len(x))[:,None],remap]
    delta=tri-pane.tri;proj=(delta*pane.n[:,None]).sum(2)
    if np.max(abs(proj))>tol or np.max(abs(delta-pane.n[:,None]*proj[:,:,None]))>.00015:return
    return proj.mean(1),delta,ix
def parallel(root,k):
    stem=j(root/'index.json')[k]['base'];p=root/'cache'/k
    files=[p/(stem+s+'_Win.fbx.npz') for s in ('','_LOD1','_LOD2')]
    if not all(q.exists()for q in files):return None
    a,b,c=[Mesh.read(f)for f in files]
    log=[]
    for m in [a,b]:
        rec=match(m,c,2.)
        if rec is None:return None
        d,D,ix=rec
        log.append(dict(triangles=len(m.t),behind5cm=int((d<-.05).sum()),in_front5cm=int((d>.05).sum()),shifts=Counter(d.round(3).tolist()).most_common(8)))
    return log
def scan(root,out):
    res={}
    for k in sorted(j(root/'index.json')):
        r=parallel(root,k)
        if not r:continue
        res[k]=r
        if any(x['behind5cm']+x['in_front5cm']for x in r):print(k,r[0]['shifts'][:3],r[1]['shifts'][:3],flush=True)
    save(out,res)
if __name__=='__main__':scan(*map(Path,sys.argv[1:]))
