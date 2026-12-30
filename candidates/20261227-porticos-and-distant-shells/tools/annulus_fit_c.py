"""Fit an inscribed low-resolution footprint to surveyed model perimeter samples, then compensate chord bias."""
import numpy as np,shapely
from scipy.optimize import minimize
def boundary(v,n):
    centre=np.array([-2.719,1.65])
    ordered=v[np.argsort(np.arctan2(v[:,1]-centre[1],v[:,0]-centre[0]))]
    # Minimise squared distances from the reference outline to polygon edges.
    x=ordered.copy()
    while len(x)>n:
        u=np.roll(x,1,axis=0);w=np.roll(x,-1,axis=0)
        err=abs(np.linalg.det(np.stack([x-u,w-u],1)))/np.linalg.norm(w-u,axis=1)
        err*=np.where(x[:,0]>31,1.5,np.where(x[:,0]<-90,.75,1.))
        x=np.delete(x,np.argmin(err),axis=0)
    poly=shapely.Polygon(ordered)
    assert poly.is_valid
    # Match symmetric difference. Solve one supporting line at a time.
    extent=shapely.box(34,-90,112,90)
    def costparts(q):return q.area+.7*q.intersection(extent).area
    def cost(p):
        y=p.reshape(-1,2)
        g=shapely.Polygon(y)
        return costparts(poly.symmetric_difference(g))+0.02*np.sum((y-x)**2) if g.is_valid else 1e9
    opt=minimize(cost,x.ravel(),method='L-BFGS-B',bounds=[(z-4,z+4) for z in x.ravel()],options=dict(maxiter=28,ftol=1.e-7))
    assert opt.fun<=cost(x.ravel())+.01
    return opt.x.reshape(-1,2)
def rings(p,t,count):
    tri=p[t];tri=tri[np.all(abs(tri[:,:,2]+.127)<.001,axis=1)]
    shape=shapely.union_all(shapely.polygons(tri[:,:,:2]))
    assert len(shape.interiors)==1
    v=np.asarray(shape.exterior.coords)[:-1];h=np.asarray(shape.interiors[0].coords)[:-1]
    return rim(v),boundary(h,max(10,count-4))

def rim(v):
    from scipy.optimize import minimize
    poly=shapely.Polygon(v)
    # At the seat return the underside changes abruptly between the 12.7 cm
    # subgrade apron and the raked soffit. Concentrate vertices in those areas.
    x=np.array([[-106.,-13.],[-75.,-56.],[-51.,-65.1],[39.,-65.1],[62.,-58.],[91.,-30.],[98.4,-9.],[98.4,12.],[90.1,36.],[62.,61.4],[37.,68.1],[-50.,68.1],[-75.,61.],[-106.,15.5]])
    focus=shapely.union_all([shapely.box(91,-35,109,38),shapely.box(-84.8,-70.,70,-63.),shapely.box(-84.8,65.,70,72)])
    def cost(p):
        y=p.reshape(-1,2);g=shapely.Polygon(y)
        if not g.is_valid:return 1.e8
        e=g.symmetric_difference(poly)
        return e.intersection(focus).area*4+e.area+.05*((y-x)**2).sum()
    start=x.ravel()
    opt=minimize(cost,start,method='L-BFGS-B',bounds=[(c-8,c+8) for c in start],options=dict(maxiter=53,ftol=1.e-8))
    return opt.x.reshape(-1,2)
