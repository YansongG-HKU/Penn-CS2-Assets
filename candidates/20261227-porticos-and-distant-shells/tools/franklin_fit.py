"""Match each undercroft triangulation diagonal to mid-tier apron depths in model space."""
import numpy as np
from shell_parts import *
from rays import Mesh
def facing_underside(m):
    p,t=m;tri=p[t]
    mask=(abs(tri[:,:,2].min(1)+.53)<.001)&(abs(tri[:,:,2].max(1)-14.7)<.001)
    assert mask.sum()==112
    return Mesh(*subset(p,t,mask))
def choose(u,src):
    p,t=u
    tri=p[t]
    mask=(abs(tri[:,:,2].min(1)+.53)<.001)&(abs(tri[:,:,2].max(1)-14.7)<.001)
    sel=np.flatnonzero(mask)
    ref=facing_underside(src)
    # Face pairs span consecutive stations on both the inner and outer arc.
    t=t.copy()
    for i,j in sel.reshape(-1,2):
        a,b,c=t[i];d=t[j,1]
        assert np.array_equal(t[j],[b,d,c]),(t[i],t[j])
        if min(p[[a,b],0])<40:continue
        v0=t[[i,j]];v1=np.array([[a,b,d],[a,d,c]])
        u,v=np.meshgrid((np.arange(24)+.5)/24.,(np.arange(24)+.5)/24.)
        edge0=(1-u[:,:,None])*p[a]+u[:,:,None]*p[b]
        edge1=(1-u[:,:,None])*p[c]+u[:,:,None]*p[d]
        q=((1-v[:,:,None])*edge0+v[:,:,None]*edge1).reshape(-1,3);q[:,2]=-1.
        ray=np.broadcast_to([0.,0.,1.],q.shape)
        def depth(mesh):return mesh.cast(q,ray)[1]
        obs=depth(ref)
        def cost(cell):
            z=depth(Mesh(p,cell))
            ok=np.isfinite(z)&np.isfinite(obs)
            return np.abs(z[ok]-obs[ok]).mean()
        if cost(v1)<cost(v0):t[[i,j]]=v1
    return p,t
