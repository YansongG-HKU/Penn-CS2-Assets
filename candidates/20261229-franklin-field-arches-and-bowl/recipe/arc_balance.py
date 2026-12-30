"""Minimax fit for a fixed number of relief panels. The join has to lie inside the current roof plan."""
import numpy as np
from scipy.optimize import minimize
def fit(q,c,p,outside):
    p=p+[outside[0,0],0.]
    # The initial values are feasible, but the radial offsets can be limited
    # by exterior corners. Slide the joins only within actual spaces between piers.
    def frame(z):
        u=np.diff(z,axis=0);L=np.linalg.norm(u,axis=1)
        u/=L[:,None]
        return u,np.column_stack([u[:,1],-u[:,0]]),L
    uo,no,lo=frame(outside)
    def chain(x):return np.vstack([q[0],x[:-1].reshape(-1,2),q[-1]])
    def errors(z):
        u,n,L=frame(z)
        g=p-z[c];i=(g*u[c]).sum(1);e=(g*n[c]).sum(1)
        return e,i,L[c]-i
    def constraint(x):
        z=chain(x);e,i,j=errors(z)
        wall=(outside[:-1]*no).sum(1)-z[1:-1]@no.T
        return np.r_[x[-1]-e,x[-1]+e,i-.66,j-.66,wall.ravel()-.010]
    def fun(x):
        e,i,j=errors(chain(x))
        return x[-1]+.018*np.dot(e,e)+.0008*np.sum((chain(x)-q)**2)
    x0=np.r_[q[1:-1].ravel(),.62]
    info=minimize(fun,x0,method='SLSQP',constraints=dict(type='ineq',fun=constraint),
                  options=dict(ftol=1.e-10,maxiter=200))
    assert info.success and np.min(constraint(info.x))>-.000001,info.message
    v=chain(info.x)
    return np.vstack([v[0],np.round(v[1:-1],5),v[-1]])
