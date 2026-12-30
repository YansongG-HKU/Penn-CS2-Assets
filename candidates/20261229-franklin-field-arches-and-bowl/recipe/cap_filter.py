"""Fit the alpha transition in a fixed atlas to three nested grids of the same measured parapet.
The UV footprint and 50% cut stay fixed. Constrain both sides of the edge on each grid.
"""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.optimize import minimize
def distance(p,c,u,v):
    d=np.full(p.shape[:-1],-np.inf)
    for a,b,h in zip(c,u,v):
        z=p-a
        d=np.maximum(d,np.minimum(.50-abs(z@b),.35-abs(z@h)))
    return d
def bilinear(x,k,h,w):
    a=x/k-.5
    l=np.floor(a).astype(int)
    f=a-l
    t=np.arange(len(x))
    rows=[];cols=[];data=[]
    for j in (0,1):
        for i in (0,1):
            r=np.clip(l[:,1]+j,0,h//k-1)
            c=np.clip(l[:,0]+i,0,w//k-1)
            rows.append(t);cols.append(r*(w//k)+c)
            data.append(abs((1-i)-f[:,0])*abs((1-j)-f[:,1]))
    return csr_matrix((np.hstack(data),(np.hstack(rows),np.hstack(cols))),shape=(len(x),h*w//k**2))
def solve(pixels,c,u,v,project,H,W,reg=.025,weights=(1.,.85,.68),spreads=(55.,28.,12.),drop=(.05,.125),wc=4.):
    # Constrain a uniform neighbourhood in the real tangent frame around each cap.
    # The remaining area of the texture stays transparent.
    d=distance(pixels,c,u,v).reshape(H,W)
    X,Y=np.meshgrid(np.arange(-19,20)*.05,np.arange(-16,17)*.05)
    P=c[:,None]+u[:,None]*X.reshape(1,-1,1)+v[:,None]*Y.reshape(1,-1,1)
    x=project(P.reshape(-1,2))
    sd=np.tile(np.minimum(.5-abs(X),.35-abs(Y)).ravel(),len(c))
    inside=(x[:,0]>=0)&(x[:,0]<=W)&(x[:,1]>=0)&(x[:,1]<=H)
    x=x[inside];sd=sd[inside]
    M=[]
    for k,b,g in zip([1,2,4],weights,spreads):
        B=bilinear(x,k,H,W)
        truth=sd-drop[0] if k==1 else sd-drop[1] if k==2 else sd
        margin=np.clip(truth/(.25+.025*k),-1.,1.)*g
        sense=np.sign(truth);margin+=sense*[0.,2.,3.,0.,4.][k]
        gain=np.where(abs(truth)<.0001,.38,1.)*b
        if k==4:
            gain*=np.where(sd>.175,wc,1.)
            margin+=np.where(sd>.175,2.,0.)
        M.append((k,B,B.T.tocsr(),margin,sense,gain))
    raw=np.clip(d*580.+127.5,0.,255.)
    allowed=np.where(d<-.18,110.,255.)
    allowed=np.where(d<-.9,np.clip((d+1.64)*130.,0.,110.),allowed)
    use=allowed>0.
    base=np.zeros_like(raw)
    def f(z):
        base[use]=z
        loss=reg*np.sum((base-raw)**2)
        grad=reg*(base-raw)
        for k,A,AT,t,side,b in M:
            mean=base.reshape(H//k,k,W//k,k).mean(axis=(1,3))
            error=A@mean.ravel()-127.5-t
            err=np.where(error*side>0.,0.,error)
            loss+=np.sum(b*err*err)
            grad+=np.repeat(np.repeat((AT@(err*b)).reshape(mean.shape),k,axis=0),k,axis=1)/k**2
        return .5*loss,grad[use]
    z0=np.clip(np.maximum(raw[use],70.),0.,allowed[use])
    s=minimize(f,z0,jac=True,method='L-BFGS-B',bounds=np.c_[np.zeros(len(z0)),allowed[use]],
               options=dict(ftol=1.e-8,maxiter=120,maxcor=7))
    if not s.success and s.nit<120:raise RuntimeError(s.message)
    base[use]=s.x
    return np.clip(np.rint(base),0.,255.).astype('u1')
