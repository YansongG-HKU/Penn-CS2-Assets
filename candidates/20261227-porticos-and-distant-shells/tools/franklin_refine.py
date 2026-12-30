"""Refit the curved soffit to middle-tier sampled depths, keeping both extrema and stations fixed in Z."""
import numpy as np
from rays import Mesh,unit
from franklin_fit import facing_underside
def follow(A,D,mid):
    # Points on the underside are fixed targets, not extra faces in the exported mesh.
    ref=facing_underside(mid)
    uv=(np.arange(20)+.5)/20.
    st=np.stack(np.meshgrid(uv,uv),-1).reshape(-1,2)
    st.sort(1)
    w=np.column_stack([st[:,0],st[:,1]-st[:,0],1.-st[:,1]])
    X=(w@ref.tri).reshape(-1,3)
    X=X[X[:,0]>72.09]
    o=X.copy();o[:,2]=-1
    d=np.zeros_like(o);d[:,2]=1.
    n=len(A)
    R=np.vstack([A,D])
    idx=np.arange(1,n-2)
    t=np.stack([np.stack([idx+n,idx+n+1,idx],1),np.stack([idx+n+1,idx+1,idx],1)],1).reshape(-1,3)
    def facing(Q):
        tang=unit(Q[2:]-Q[:-2]);norm=tang[:,[1,0]]*[1.,-1.]
        return np.vstack([norm[:1],norm,norm[-1:]])
    normal=np.vstack([facing(A),facing(D)])
    move=np.array([*range(2,n-2),*range(n+2,2*n-2)])
    move=move[move%n!=n//2]
    # Allow a small horizontal tangential movement on the inner curve so a single
    # diagonal need not approximate an entire stretched parallelogram.
    tang=np.zeros_like(normal)
    tang[n:]=normal[n:,::-1]*[-1.,1.]
    nm=np.concatenate([normal,tang])
    adj=np.arange(n+2,2*n-2)
    move=np.r_[move,adj+2*n]
    h=np.zeros(2*len(R))
    mx=np.where(np.arange(len(R))<n,.19,.27)
    mx=np.r_[mx,np.full(len(R),1.55)]
    lo=mx*-.95
    for it in range(18):
        q=R.copy();q[:,:2]+=(nm*h[:,None]).reshape(2,-1,2).sum(0)
        g=Mesh(q,t)
        idx,dist,f=g.cast(o,d)
        take=idx>=0
        delta=dist[take]-1.-X[take,2]
        u=g.n[idx[take]]
        F=t[idx[take]]
        gg=(normal[F]*u[:,None,:2]).sum(2)/u[:,2,None]
        J=np.zeros((len(delta),2*len(R)))
        tt=(tang[F]*u[:,None,:2]).sum(2)/u[:,2,None]
        J[np.arange(len(delta))[:,None],F+len(R)]=tt*f[take]
        J[np.arange(len(delta))[:,None],F]=gg*f[take]
        weights=1/(1+np.square(delta/(.13 if it<5 else .065)))
        W=J[:,move].T*weights
        damping=np.where(move<n,32.,np.where(move<2*n,8.,1.))
        dh=np.linalg.solve(W@J[:,move]+np.diag(damping),-W@delta-h[move]*damping)
        h[move]+=dh*.85
        h=h.clip(lo,mx)
    q=R.copy();q[:,:2]+=(nm*h[:,None]).reshape(2,-1,2).sum(0)
    q[:,1]=q[:,1].clip(A[:,1].min(),A[:,1].max()) # preserve Y bounds
    return q[:n],q[n:]
