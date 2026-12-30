"""Use the existing 1024 wall atlas. Rank each section in metres along the bowl."""
from stadium_arc import *
from stadium_skirt import border
from free_tile import *
from stadium_caps import caps,remap,update
from precision import overlap
def swatches(m):
    # Use the median at the original high-resolution chart for the repeated brick and coping.
    roles=[]
    for i in (4,2):
        roles.append({})
        for role in ROLES:
            im=np.asarray(Image.open(texture(m,role)))
            c=encode(sample(im,(Wgrid(13)@m.q[i:i+2]).reshape(-1,2),role))
            color=np.rint(np.median(c,axis=0)).astype('u1')
            roles[-1][role]=color
    return roles
def quad(v):
    return np.asarray(v)[[[0,1,2],[1,3,2]]]
def offset(z,h):
    u,n,L=line(z)
    # Adjacent faces must meet exactly on their shared radial bisector.
    d=n[:-1]+n[1:];d/=np.sum(n[:-1]*d,1)[:,None]
    return z+h*np.vstack([n[0],d,n[-1]])
def paint(a,m,cards,out):
    cards,tile,palette,skirt=cards
    data={}
    for role in ROLES:
        f=texture(a,role);raw=f.read_bytes();im=np.asarray(Image.open(io.BytesIO(raw)))
        y=im[::-1].copy()
        for origin,tiles in cards:
            # The lower wall UV position and derivatives are preserved.
            # Keep its last fully opaque line across the upper filtering margin.
            for j in range(-1,len(tiles)):
                lo=origin if j<0 else (tiles[j-1][1]+tiles[j][0])//2 if j else (origin+tiles[j][0])//2
                hi=(origin+tiles[0][0])//2 if j<0 else (tiles[j][1]+tiles[j+1][0])//2 if j<len(tiles)-1 else min(1024,tiles[j][1]+4)
                if j<0:
                    y[lo:hi]=y[origin-1]
                else:
                    Y,Z,alpha,c=tiles[j]
                    y[lo:hi]=c[role]
                    if role=='BaseColor':y[lo:hi,:,3]=alpha
        loss=update(y,role,tile,palette)
        for x0,y0,x1,y1 in skirt[1]:y[y0:y1,x0:x1]=skirt[0][role]
        outc=y[::-1]
        n=np.any(outc!=im,axis=2).sum()
        blob=raw
        if n:
            block=encode_png(raw,outc)
            opt=compact(block,2)
            if isinstance(opt,tuple):opt=opt[0]
            blob=min((block,opt),key=len)
            assert np.array_equal(np.asarray(Image.open(io.BytesIO(blob))),outc)
            g=out/a.k/f.name;g.parent.mkdir(parents=True,exist_ok=True)
            with g.open('xb')as fil:fil.write(blob)
        data[role]=dict(east_error=loss,texels=int(n),bytes_change=len(blob)-len(raw),sha=sha256(blob).hexdigest())
    return data
def parts(d,n=10):
    a=asset(d,K,2);m,t=template(d)
    z,s=positions(a,t,n)
    p,r,e,g=reach(a,t,z,s)
    u,N,L=line(z);length=np.r_[0.,L.cumsum()]
    for j in range(len(L)):
        R=slice(s[j],s[j+1])
        assert abs(e[R]).max()<.335
    wall=a.tri[140:176].copy();mask=wall[:,:,2]>26.
    assert abs(wall[:,:,2][mask]-26.12).max()<.00001
    wall[:,:,2][mask]=25.12
    q=a.q[140:176].copy();q[:,:,1][mask]-=4./1024.
    remap(q)
    # The original exterior wall and the seat profile meet exactly at the parapet sill.
    seat=np.unique(a.tri[:30].reshape(-1,3),axis=0)
    high=seat[seat[:,2]>25.]
    # Some vertices are shared between the tier and end returns.
    assert cKDTree(wall[mask]).query(high)[0].max()<.00001
    before=[i for i in range(140,248)]+[453,454,455,456]
    ts=[wall];qs=[q];ids=[0]*len(q);records=[]
    loc=z[np.r_[0,1,n+1,n+2]]
    palette=swatches(m)
    dz=.000065
    plus,minus=offset(z,dz),offset(z,-dz)
    for h,(lo,hi) in enumerate([(0,1),(1,n+1),(n+1,n+2)]):
        origin=[677,850,977][h]
        # Store two independently mapped elevations. The two horizontal strips
        # retain real cap width over the 84 piers of both long elevations.
        I=slice(s[lo],s[hi]);u=(length[lo:hi+1]-length[lo])/(length[hi]-length[lo])
        tex=12.+u*1000.
        dx=(length[hi]-length[lo])/1000.
        xs=length[lo]+(np.arange(1024)-11.5)*dx
        sdf=(r[I,None]-abs(p[I,None]-xs[None,:])).max(0)/dx
        alpha=np.clip(np.rint(127.5+sdf*120.),0,255).astype('u1')
        rails=[]
        for face,seq in enumerate([plus,minus]):
            y=origin+(7+face*9 if h==1 else 6+face*8)
            H=4
            rails.append((y,y+H,alpha,palette[0]))
            for j in range(lo,hi):
                a0,a1=seq[j:j+2];x,X=tex[j-lo:j-lo+2]
                row=quad([[*a0,24.52],[*a1,24.52],[*a0,26.12],[*a1,26.12]])
                q=quad([[x,y],[X,y],[x,y+H],[X,y+H]])/1024.
                ts.append(row[:,::-1] if face else row);qs.append(q[:,::-1] if face else q);ids.extend([10+face]*2)
        if h!=1:
            # The top side projects the light cap, the underside projects brick.
            # Set the deck width from the original closed solid.
            h0,h1=t[s[lo],:2,:,1].min(),t[s[lo],:2,:,1].max()
            if h==2:h0,h1=h1,h0
            for face in (0,1):
                y=origin+22+face*8
                rails.append((y,y+3,alpha,palette[1-face]))
                z0=26.12 if not face else 26.12-2*dz
                x,X=z[lo,0],z[hi,0]
                row=quad([[x,h0,z0],[X,h0,z0],[x,h1,z0],[X,h1,z0]])
                q=quad([[12,y],[1012,y],[12,y+3],[1012,y+3]])/1024.
                ts.append(row[:,::-1] if face else row);qs.append(q[:,::-1] if face else q);ids.extend([20+h*2+face]*2)
        records.append((origin,rails))
    tile=caps(quad,t,z,ts,qs,ids,dz)
    skirt=border(a,m,quad,ts,qs,ids)
    T=np.vstack(ts);Q=np.vstack(qs)
    assert len(T)<=len(before)
    assert not any(unsafe(Q))
    for ty in ('f4','f2'):
        x=overlap(np.vstack([np.delete(a.q,before,axis=0),Q]).astype(ty).astype('f8'))
        assert not x['pairs_gt_1e_minus_9'],x
    rec=dict(nodes=np.round(z,9).tolist(),station=s.tolist(),width_along_chain_m=np.round(2*r,7).tolist(),
            normal_error_m=np.round(e,7).tolist(),nearest_end_m=np.round(g,6).tolist())
    return a,m,T,Q,before,ids,(records,tile,palette,skirt),rec
def generate(d,out):
    a,m,T,Q,drop,ids,cards,report=parts(d)
    fbx=a.write(out/'edits',drop,T,Q,flat(T),sections=ids)
    report.update(fbx=fbx,material=paint(a,m,cards,out/'edits'))
    print(K,fbx['after'],fbx['delta_bytes'],flush=True)
    savej(out/'records'/K/'piers.json',report)
if __name__=='__main__':generate(*map(P,sys.argv[1:3]))
