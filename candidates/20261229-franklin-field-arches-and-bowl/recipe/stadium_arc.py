"""Fit a continuous chain through the high-detail pier centres, retaining the tangent joins and avoiding the outside of the existing wall."""
from arc_balance import fit
from stadium_posts import *
def line(x):
    v=np.diff(x,axis=0);L=np.linalg.norm(v,axis=1)
    u=v/L[:,None]
    return u,np.column_stack([u[:,1],-u[:,0]]),L
def positions(a,t,n=15,r=None):
    centre=t[:,:2,:,:2].mean((1,2))
    far=a.tri[np.arange(142,174,2)][:,:2,:2];outside=np.vstack([far[:,0],far[-1,1]])
    x=outside[0,0]
    p=centre[42:86];p0=p-[x,0.]
    bounds=np.rint(np.linspace(0,len(p),n+1)).astype(int)
    if n in (12,11,10):
        h={12:[3,3,4,4,4,4],11:[3,4,4,4,5],10:[3,4,5,5,5]}[n]
        bounds=np.r_[0,np.cumsum(h+([4] if n==11 else [])+h[::-1])]
    centers=np.repeat(np.arange(n),np.diff(bounds))
    # Stations are between adjacent bays. Derive a least squares profile
    # on the original principal axes, with fixed tangent endpoints.
    phase=(np.arange(44)+.5)*np.pi/44.
    A=np.dot(np.sin(phase),p0[:,0])/np.sum(np.sin(phase)**2)
    B=-np.dot(np.cos(phase),p0[:,1])/np.sum(np.cos(phase)**2)
    w=bounds*np.pi/44.
    start=np.c_[np.sin(w),-np.cos(w)]*[A,B]
    start[[0,-1],0]=0.
    start[0,1]=centre[0,1];start[-1,1]=centre[-1,1]
    u,normal0,L=line(start)
    direction=np.column_stack([np.sin(w)/A,-np.cos(w)/B])
    direction/=np.linalg.norm(direction,axis=1)[:,None]
    # Offset the interior stations along the local ellipse normal. Hold the
    # signed external reach inside the actual distant upper-tier footprint.
    uo,no,lo=line(outside)
    limit=(((outside[:-1]-[x,0.])*no).sum(1)[None,:]-start@no.T-.012)
    dot=direction@no.T
    allowed=np.where(dot>1.e-4,limit/np.maximum(dot,1.e-4),np.inf).min(1)
    q=start.copy()
    for _ in range(8):
        u,norm,L=line(q)
        g=norm[centers];c=centers
        frac=((p0-q[c])*u[c]).sum(1)/L[c]
        assert frac.min()>.04 and frac.max()<.96,(frac.min(),frac.max())
        R=np.zeros((len(p),n+1))
        R[np.arange(len(p)),c]=(1.-frac)*(direction[c]*g).sum(1)
        R[np.arange(len(p)),c+1]=frac*(direction[c+1]*g).sum(1)
        y=((p0-start[c])*g).sum(1)
        coef=np.linalg.lstsq(R[:,1:-1],y,rcond=None)[0]
        step=np.clip(coef,-.3,allowed[1:-1])
        q[1:-1]=start[1:-1]+step[:,None]*direction[1:-1]
    q[:,0]+=x
    if n in (10,11,12):q=fit(q,centers,p0,outside)
    z=np.vstack([[a.tri[140,0,0],centre[0,1]],q,[a.tri[174,1,0],centre[-1,1]]])
    series=np.r_[0,bounds+42,len(t)]
    return z,series
def reach(a,t,z,series):
    x=t[:,:2,:,:2].mean((1,2))
    u,n,L=line(z)
    k=np.repeat(np.arange(len(L)),np.diff(series))
    D=x-z[k]
    loc=(D*u[k]).sum(1)
    error=(D*n[k]).sum(1)
    # Location on the local XY centre-line, width along the 1 m long side.
    rad=.5*abs(((t[:,0,1,:2]-t[:,0,0,:2])*u[k]).sum(1))
    gap=np.minimum(loc-rad,L[k]-loc-rad)
    assert gap.min()>.03,(gap.min(),gap.argmin())
    return (np.r_[0,L.cumsum()][k]+loc),rad,error,gap
def scope(d,n=15):
    a=asset(d,K,2);m,t=template(d)
    z,s=positions(a,t,n);loc,r,e,g=reach(a,t,z,s)
    print(n,'err',abs(e).max(),np.percentile(abs(e),[50,90,99]),'gap',g.min(),'rad',r.min(),r.max())
    a0=soup(a.tri[:30]);p=np.concatenate([np.linspace(u,v,4097)[1:-1]for u,v in zip(z[1:-2],z[2:-1])])
    pts=np.c_[p,np.full(len(p),27.)];i,h,_=a0.cast(pts,np.broadcast_to([0.,0.,-1.],pts.shape))
    print('intersections',sum(i<0),np.percentile((27.-h)[i>=0],[0,25,50,75,100]),'room',z[:,0].max())
    print('minZ regular')
    for j in [0,-2]:
        p=np.linspace(z[j],z[j+1],800)
        pts=np.c_[p,np.full(len(p),27.)];i,h,_=a0.cast(pts,np.broadcast_to([0.,0.,-1.],pts.shape))
        print(j,sum(i<0),np.percentile((27.-h)[i>=0],[0,25,50,75,100]))
if __name__=='__main__':
 for n in (14,15,16):scope(P(sys.argv[1]),n)
