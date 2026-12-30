"""Retain the top outline of the 44 piers in the curved end without allocating another material."""
from free_tile import *
# Reuse only the low-contrast east brick band. Leave all straight elevations, seats and track maps in place.
U0=12
U1=184
V=724
W,H=400,64
U=(200,616,200,616)
Y0=(716,716,788,788)
from cap_filter import solve
def east_map(t,points,project,sign):
    p=t[42:86,0,:,:2]
    p=p[p[:,0,1]*sign>0]
    c=(p[:,0]+p[:,2])*.5
    u=p[:,1]-p[:,0];v=(p[:,2]-p[:,1])/.7
    assert len(c)==22 and abs(np.linalg.norm(u,axis=1)-1.).max()<.00002
    assert abs(np.linalg.norm(v,axis=1)-1.).max()<.00002 and abs((u*v).sum(1)).max()<.00002
    return solve(points,c,u,v,project,H,W,reg=.008,weights=(1.,1.65,1.5),drop=(.05,.13),wc=40.)
def remap(q):
    q[2:34,:,0]=(U0+(q[2:34,:,0]*1024.-U0)*(U1-U0)/1000.)/1024.
def update(y,role,tile,stone):
    src=y[V:V+103,12:1012]
    # Only BaseColor varies along the horizontal. The other four channels
    # are constant and are copied byte for byte.
    if role=='BaseColor':
        assert np.all(src[:,:,3]==255)and np.max(abs(np.diff(src[:,:,:3].astype('i4'),axis=1)))<=8
        z=np.asarray(Image.fromarray(src).resize((U1-U0,103),Image.Resampling.LANCZOS))
    else:
        assert (src==src[0,0]).all()
        z=src[:,:U1-U0].copy()
    old=y[V:V+103,12:1012].copy()
    y[V-4:V+103+4,U0-4:U1+4]=np.pad(z,((4,4),(4,4),(0,0)),mode='edge')
    for i,x in enumerate(U):
        q=y[Y0[i]-4:Y0[i]+H+4,x-4:x+W+4]
        q[:]=stone[1-i//2][role]
        if role=='BaseColor':q[:,:,3]=np.pad(tile[i%2],4,mode='edge')
    # Compare bilinear samples at every old texel centre with the new chart.
    j=(np.arange(1000)+.5)*(U1-U0)/1000.-.5
    b=np.floor(j).astype(int);f=(j-b)[None,:,None]
    approx=(1.-f)*z[:,np.clip(b,0,U1-U0-1)]+f*z[:,np.clip(b+1,0,U1-U0-1)]
    error=abs(approx-old)
    assert error.max()<=8,(role,error.max())
    return [round(float(error.mean()),7),round(float(error.max()),7)]
def contour(t,sign):
    # Circumscribe one quarter of the coping in the two original tangent
    # planes and a mid-arc support line. The fourth edge is the inside chord.
    p=t[42:86,:2,:,:2].reshape(-1,2)
    p=p[p[:,1]*sign>0]*[1,-sign]
    y=-73.067
    x=72.24
    X=114.705
    Y=-.075
    d=(X-x,Y-y)
    slope=d[1]/d[0]
    b=(p[:,1]-slope*p[:,0]).min()-.25
    q=np.array([[x,y],[(y-b)/slope,y],[X,Y],[X,b+slope*X]])
    poly=sh.Polygon(q[[0,1,3,2]])
    assert poly.is_valid and poly.buffer(-.015).contains(sh.MultiPoint(p)),p[np.argmin((p[:,0]-x)*slope-(p[:,1]-y))]
    q=q*[1,-sign]
    along=q[2]-q[0];along/=np.linalg.norm(along)
    u=np.stack([along,[-along[1],along[0]]])
    raw=q@u.T;lo=raw.min(0);hi=raw.max(0)
    y0,x0=np.mgrid[0:H,0:W]
    # Slightly inset the active chart in its tile so that the full-size
    # integrated coping area is retained under bilinear filtering, and
    # individual brick centres survive the first 2x2 mip reduction.
    offset=np.array([1.5,0.0]);span=np.array([397.0,64.0])
    xy=(lo+(np.c_[x0.ravel()+.5,y0.ravel()+.5]-offset)/span*(hi-lo))@u
    return q,((raw-lo)/(hi-lo)*span+offset)/[W,H],east_map(t,xy,lambda a:((a@u.T-lo)/(hi-lo))*span+offset,sign)
def caps(quad,t,z,ts,qs,ids,dz):
    tiles=[]
    for i,sign in enumerate((-1,1)):
        v,p,alpha=contour(t,sign);tiles.append(alpha)
        for j in (0,1):
            h=26.12-2*dz*j
            a=quad(np.c_[v,np.full(4,h)])
            q=quad((p*[W,H]+[U[i+2*j],Y0[i+2*j]])/1024.)
            if normal(a)[0,2]*(1-2*j)<0:a=a[:,::-1];q=q[:,::-1]
            ts.append(a);qs.append(q);ids.extend([30+i*2+j]*2)
    return tiles
