"""Trim only opposing, touching, axis-aligned cap pairs and split all resulting T-junctions locally."""
import numpy as np
import shapely
from surface import normal,flat
from mesh_choice import prepare,topology
from chart import area2

def trim(tri,uv,decimal=5):
    tri=tri.round(decimal)
    ns=normal(tri);axes=abs(ns).argmax(1)
    assert np.min(abs(ns).max(1))>=.99999
    rows=[];clipped=0.
    for i,(p,n,axis) in enumerate(zip(tri,ns,axes)):
        at=p[0,axis]
        xy=[a for a in range(3) if a!=axis]
        opp=np.flatnonzero((ns@n<-.9999)&(np.max(abs(tri[:,:,axis]-at),1)<1.e-7))
        original=shapely.Polygon(p[:,xy]);poly=original
        if len(opp):
            mask=shapely.union_all(shapely.polygons(tri[opp][:,:,xy]))
            poly=original.difference(mask)
            clipped+=original.area-poly.area
        for part in shapely.get_parts(poly):
            if part.area<1.e-10:continue
            points=np.zeros((len(part.exterior.coords)-1,3));points[:,axis]=at
            points[:,xy]=np.asarray(part.exterior.coords)[:-1]
            rows.append((i,axis,xy,points))
    P=np.unique(np.concatenate([r[-1] for r in rows]).round(7),axis=0)
    new=[];charts=[];src=[]
    for i,axis,xy,p in rows:
        ring=[]
        for a,b in zip(p,np.roll(p,-1,axis=0)):
            d=b-a
            if d@d<1.e-12:continue
            u=(P-a)@d/(d@d)
            ok=(np.linalg.norm(P-a-u[:,None]*d,axis=1)<1.e-6)&(u>=-1.e-6)&(u<1-1.e-6)
            r=np.flatnonzero(ok);ring.extend(P[r[np.argsort(u[r])]])
        assert len(ring)>=3
        poly=shapely.Polygon(np.asarray(ring)[:,xy]);assert poly.is_valid
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(poly)):
            v=np.empty((3,3));v[:,axis]=p[0,axis]
            v[:,xy]=np.asarray(t.exterior.coords)[:3]
            if normal(v[None])[0]@ns[i]<0:v=v[::-1]
            b=tri[i][:,xy]
            weights=np.c_[v[:,xy],np.ones(3)]@np.linalg.inv(np.c_[b,np.ones(3)])
            assert np.min(weights)>-1.e-5
            q=weights@uv[i]
            new.append(v);charts.append(q);src.append(i)
    new=np.asarray(new);charts=np.asarray(charts);src=np.asarray(src)
    assert np.min((ns[src]*normal(new)).sum(1))>.9999
    m=prepare(new.reshape(-1,3),np.arange(3*len(new)).reshape(-1,3))
    assert len(m[1])==len(new) and not any(topology(*m).values()),topology(*m)
    return new,charts,src,clipped/2
