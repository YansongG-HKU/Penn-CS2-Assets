"""Fit angular stations on horizontal seating rims using the exported middle FBX.
The outer wall, reference elevations, end transverse profiles and cap locations stay fixed."""
import numpy as np
from ortho import raster
def tune(v,t,mid):
    step=.183
    size=(765,255)
    def rasterize(p,f):
        pp=p.copy();pp[:,:2]=(pp[:,:2]-[68.5,-70.1])/step
        return raster(pp,f,size)[0]
    ref=rasterize(*mid)
    # Focus on the kink between seat and wall, omitting the separate crown.
    region=(ref>1.8)&(ref<23.8)
    under=-rasterize(mid[0]*[1.,1.,-1.],mid[1])
    lower_ids=np.unique(t[(np.min(v[t][:,:,2],axis=1)>6.9)&(np.min(v[t][:,:,2],axis=1)<7.1)].ravel())
    def score(q):
        y=rasterize(q,t)
        both=region&(y>2.)
        gap=(region&(y<=2.))|((ref<=1.8)&(y>2.))
        dz=np.abs(y[both]-ref[both])
        below=0.
        if z==14.7 or z==7.:
            base=-rasterize(q*[1.,1.,-1.],t)
            pair=(base>.5)&(under>.5)&np.isfinite(base)&np.isfinite(under)
            err=np.abs(base[pair]-under[pair])
            below=.92*(np.clip((err-.85)*4.,0.,1.).sum()+.065*np.minimum(err,2.).sum())
        return (below+.03*dz.sum()+.09*((dz-.5).clip(0,.7)).sum()+np.clip((dz-.89)*5.,0.,1.).sum()+gap.sum()*.55)*step**2
    z=0.
    start=score(v)
    out=v.copy()
    for z,xc,yc,rx,ry,dx,dy in [(14.7,72.094,1.25,23.135,56.9,.17,.46),(7.,71.094,1.,22.135,64.15,.16,.52),(16.35,72.0815,1.25,23.,56.75,.17,.48),(2.4,71.0815,1.50,10.,50.5,.235,1.)]:
        center=np.array([xc,yc])
        def ids_at(height):
            i=np.flatnonzero((np.abs(v[:,2]-height)<.0002)&(v[:,0]>xc+.2))
            if height==14.7:i=np.intersect1d(i,lower_ids)
            return i[v[i,1].argsort()]
        ids=[ids_at(z)]
        if z==2.4:
            # Pick the inner rim of the two co-elevated lower boundaries.
            bottom=ids_at(.65)
            b=v[bottom,:2]-center
            near=(np.linalg.norm(b/[rx,ry],axis=1)<1.1)
            ids.append(bottom[near])
        n=len(ids[0])+1
        assert all(len(u)==n-1 for u in ids)
        original=v[ids[0],:2]
        ang=np.arange(1,n)*np.pi/n-np.pi/2
        R=np.array([rx+dx,ry+dy])
        guess=np.stack([np.cos(ang),np.sin(ang)],1)*R+center
        def setpts(points):
            for sel in ids:out[sel,:2]=points
        def loss(points):
            setpts(points)
            return score(out)+.13*np.square(points-guess).sum()
        x=guess.copy() if loss(guess)<loss(original) else original.copy()
        normals=(guess-center)/R**2
        normals/=np.linalg.norm(normals,axis=1,keepdims=True)
        # Coordinate descent in matched pairs keeps the oval symmetric.
        best=loss(x)
        for scale in [1.,.45,.2,.1]:
            for kind in (0,1):
                for i in range(n//2):
                    j=n-2-i
                    if i==j and kind:continue
                    direction=normals[i] if kind==0 else normals[i,::-1]*[1.,-1.]
                    old=x.copy()
                    for a in (-2,-1,1,2):
                        trial=old.copy()
                        trial[i]+=a*scale*(.062 if kind==0 else .28)*direction
                        trial[j]=center+(trial[i]-center)*[1.,-1.]
                        if (np.diff(trial[:,1])<=.18).any():continue
                        m=loss(trial)
                        if m<best:best=m;x=trial
        setpts(x)
    z=0.
    assert score(out)<start+.1
    return out,t
