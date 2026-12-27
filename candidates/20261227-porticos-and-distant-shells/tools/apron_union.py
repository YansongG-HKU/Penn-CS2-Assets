"""Joint planar fit of the playing surface and its annular underside to the middle-tier slab.
Weights rise at measured concourse returns next to the edge of the pitch."""
import numpy as np
from scipy.optimize import minimize
import shapely
def align(v,x0,y0,phase=0.):
    origin=np.array([-2.72,1.65])
    count=6128
    theta=(np.arange(count)+.37)*np.pi*2/count
    u=np.stack([np.cos(theta),np.sin(theta)],1)
    def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    def rays(p):
        th=np.mod(np.arctan2(p[:,1],p[:,0]),np.pi*2)
        order=th.argsort()
        right=np.searchsorted(th[order],theta)%len(p)
        i=order[right-1];j=order[right]
        a,b=p[i],p[j]
        den=cross(u,b-a)
        alpha=cross(a,u)/den
        r=cross(a,b)/den
        return r,i,j,alpha,(b-a)[:,[1,0]]*[1.,-1.]/den[:,None]
    ref=rays(v-origin)[0]
    xy=u*ref[:,None]+origin
    X,Y=xy.T
    critical=(X>91.25)|(Y<-63.)|(Y>65.)|((X<-84.5)&(((Y>-38.1)&(Y<-34.9))|((Y>37.9)&(Y<41.1))))
    weights=np.where(critical,6.,.9)
    weights[(X<-86.)&(Y>-34.9)&(Y<37.9)]=.95
    # The western wall hides a short reach of the oval at z=0, but the
    # annulus still has to cover the transition into both of its side returns.
    n=len(x0)
    x=x0-origin;y=y0-origin
    if phase:
        a=np.arange(len(y))*np.pi*2/len(y)+phase
        index=np.mod(np.rint(a*count/(2*np.pi)).astype(int),count)
        y=(u*ref[:,None])[index]
    p0=np.concatenate([x,y]);rmin=rays(y0-origin)[0]
    arc=np.minimum(rmin,ref)-.22
    def compute(z):
        p=z.reshape(-1,2);xx=p[:n];yy=p[n:]
        a,*qa=rays(xx);b,*qb=rays(yy)
        rate=np.maximum(a,b)
        error=rate-ref
        weights2=weights*np.where((error<0)&~critical,1.95,1.)
        delta=(2*np.pi/count)*ref
        grad=np.zeros_like(p)
        def add(f,params,k):
            i,j,t,h=params
            for axis in range(2):
                grad[k:,axis]+=np.bincount(i,weights=f*(1.-t)*h[:,axis],minlength=len(grad)-k)
                grad[k:,axis]+=np.bincount(j,weights=f*t*h[:,axis],minlength=len(grad)-k)
        loss=np.sqrt(error**2+.001**2)
        support=np.maximum(arc-b,0.)
        important=weights2*error/loss
        total=delta@(loss*weights2+.065*support)
        add(delta*important*(a>=b),qa,0)
        add(delta*(important*(b>a)-.065*(b<arc)),qb,n)
        delta0=p-p0
        return total+.015*(delta0**2).sum(),(grad+.03*delta0).ravel()
    p=p0.ravel()
    lo=np.r_[np.full(n*2,4.8),np.full(len(y)*2,8.)]
    fit=minimize(compute,p,jac=True,method='L-BFGS-B',bounds=list(zip(np.maximum(p-lo,np.tile(v.min(0)-origin,len(p0))),np.minimum(p+lo,np.tile(v.max(0)-origin,len(p0))))),options=dict(maxiter=240,ftol=1.e-10,maxcor=16))
    fixed=fit.x.reshape(-1,2)+origin
    def ordered(v):
        q=v-origin
        return v[np.argsort(np.arctan2(q[:,1],q[:,0]))]
    return ordered(fixed[:n]),ordered(fixed[n:])
