"""Clip coincident horizontal faces in the historic doorway cut. New loops inherit their donor UVs."""
from memorial_stitch import *
from rays import bary
from plate_rays import pairs
import shapely as sh
from collections import defaultdict
def planar(m,a):
    p,i,k,A=pairs(m)
    G=defaultdict(set)
    for x,y in zip(i,k):
        if abs(m.n[x,2])>.99999 and (m.tri[x,0,2]<.61 or abs(m.tri[x,0,2]-14.3)<.001):
            z=round(float(m.tri[x,0,2]),3);sig=np.sign(m.n[x,2])
            G[(z,sig)].update([int(x),int(y)])
    cut=[];T=[];Q=[];N=[]
    for (z,sg),ids in G.items():
        used=sh.Polygon()
        count=0
        for i in sorted(ids,key=lambda i:-m.area[i]):
            pos=m.tri[i,:,:2];pol=sh.Polygon(pos.round(7))
            rem=sh.difference(pol,used,grid_size=.0000001)
            used=sh.union(used,pol,grid_size=.0000001)
            if abs(rem.area-pol.area)<1.e-6:continue
            cut.append(i);count+=1
            if rem.is_empty:continue
            fs=sh.get_parts(sh.constrained_delaunay_triangles(rem))
            for tri in fs:
                if tri.area<1.e-6:continue
                v=np.array(tri.exterior.coords)[:3]
                if sh.is_ccw(tri.exterior)!=(sg>0):v=v[::-1]
                weights=bary(np.broadcast_to(pos,(3,3,2)),v)
                t=weights@a.tri[i];u=weights@a.q[i];n=norm(weights@a.n[i])
                if abs(area2(u[None])[0])<2e-10:continue
                assert weights.min()>-.002
                T.append(t);Q.append(u);N.append(n)
    return cut,T,Q,N
def main(root,out):
    book={}
    for l in range(2):
        f,m=fbx(root,K,l)
        b=j(root/'index.json')[K]['base'];a=Asset(root/'staged',root/'cache',K,b,l)
        m=Mesh(a.p,a.t,a.q)
        cut,t,q,n=planar(m,a)
        v=np.concatenate([np.delete(m.tri,cut,0),t])
        new=Mesh(v.reshape(-1,3),np.arange(v.size//3).reshape(-1,3))
        print(l,len(cut),len(t),inspectmesh(new),len(pairs(new)[1]),flush=True)
        rec=a.write(out/'edits',cut,t,q,n)
        book[l]=rec
    save(out/'records'/'planar.json',book)
if __name__=='__main__':
    import sys
    main(*map(Path,sys.argv[1:3]))
