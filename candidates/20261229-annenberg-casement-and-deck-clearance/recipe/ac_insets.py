"""Examine crops within the new glazing plane independently of any frame occlusion."""
from ac_lights import *
from plane_clip import triangulate
from ac_double import verify
from visibility import Wgrid
import shapely as sh
def portions(w,i,depth):
    g=w.groups[i];n=normal(w.tri[g])[0];n[2]=0.;n/=np.linalg.norm(n)
    previous=w.tri[g].copy()
    T=previous-n*depth;C=T.mean((0,1))
    R=chart(T,n)
    return T,C,R,n
def crops(m,a,b,offset,screen=12,angles=17):
    records=[]
    for k in (10,13,18,24):
        q,c,r,n=portions(a,k,offset)
        t=b.tri[b.groups[k]]
        assert np.max(abs((t-c)@n))<.00004
        def region(P):return sh.union_all(sh.polygons((P-c)@r),grid_size=.00002).simplify(.00003)
        A=region(q);B=region(t)
        assert (B-A).area<.00010
        P=sh.simplify(sh.set_precision(A-B,.00006),.00004)
        shadow=c+triangulate(P)@r.T
        test=verify(m,shadow,n,screen,angles)
        records.append(dict(panel=int(k),removed_m2=round(P.area,6),test=test))
    return records
