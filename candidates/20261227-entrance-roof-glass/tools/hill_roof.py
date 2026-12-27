"""Fit the modelled Hill court and roof rim to LOD1 without moving the outer window anchors."""
import numpy as np,shapely as sh
from surface import normal,topology
from transfer import transfer

def patch_face(a,id):
    x=a.tri[id]
    n=normal(x[None])[0]
    d=np.argmax(abs(n))
    keep=[i for i in range(3) if i!=d]
    inv=np.linalg.inv(np.c_[x[:,keep],np.ones(3)])@a.q[id]
    return lambda p:p[:,:,keep]@inv[:2]+inv[2]

def shell(far):
    xyz=[];uv=[]
    def add(id,t):
        t=np.array(t)
        if t.ndim==2:t=t[[[0,1,2],[0,2,3]]]
        n=normal(far.tri[[id]])[0]
        flip=normal(t)@n<0
        t[flip]=t[flip,::-1]
        assert np.min(normal(t)@n)>.99999
        source=t.copy()
        source[:,:,2]=np.minimum(source[:,:,2],22.5)
        xyz.extend(t)
        uv.extend(patch_face(far,id)(source))
    # Eight outer and four inner vertical sections, with a separate strip above all windows.
    for id in (0,1,2,3,6,7,8,9,12,14,18,20):
        x=far.tri[id]
        a,b=x[:,:2].min(0),x[:,:2].max(0)
        if id in (1,9):a[0]=-27.5;b[0]=27.5
        floor=3.6 if id in (1,9,14,18) else 0.0
        for lo,hi in [(floor,21.7),(21.7,22.95)]:
            add(id,[[*a,lo],[*b,lo],[*b,hi],[*a,hi]])
    # The upper/bottom planar patches must share every long edge with adjoining walls.
    def plane(id,polygon):
        ring=sh.Polygon(polygon)
        tris=sh.get_parts(sh.constrained_delaunay_triangles(ring))
        z=22.95 if id in (5,11,17,23) else 0.
        add(id,[np.c_[np.array(t.exterior.coords)[:3],np.full(3,z)] for t in tris])
    for a,b in ((-18.,-9.5),(18.,9.5)):
        plane(5 if a<0 else 11,[[-36,a],[36,a],[36,b],[27.5,b],[-27.5,b],[-36,b]])
    for a,b in ((-36.,-27.5),(36.,27.5)):
        plane(17 if a<0 else 23,[[a,-9.5],[b,-9.5],[b,9.5],[a,9.5]])
    # The bottom is hidden by the solid foundation. Allocate each strip to its own old source.
    for i,x in [(4,-18.),(10,9.5),(16,-9.5)]:
        if i==16:
            # Interior span crosses more than one previous buried bottom chart.
            u=patch_face(far,16)
            box=np.array([[-36.,-9.5,0.],[36.,-9.5,0.],[36.,9.5,0.],[-36.,9.5,0.]])[[[0,2,1],[0,3,2]]]
            copy=box.copy();copy[:,:,0]=-36+(box[:,:,0]+36)*8.5/72.
            xyz.extend(box);uv.extend(u(copy))
        else:plane(i,[[-36,x],[36,x],[36,x+8.5],[-36,x+8.5]])
    deck=np.array([[-27.5,-9.5,3.6],[27.5,-9.5,3.6],[27.5,9.5,3.6],[-27.5,9.5,3.6]])[[[0,1,2],[0,2,3]]]
    xyz.extend(deck)
    xyz=np.array(xyz)
    diagnostic=topology(xyz.reshape(-1,3),np.arange(xyz.size//3).reshape(-1,3))
    assert not any(diagnostic.values()),diagnostic
    return xyz,np.array(uv),deck,diagnostic

def landmarks(near):
    pins=[]
    for j,g in near.groups.items():
        t=near.tri[g]
        if t[:,:,2].max()<=23.:continue
        lo=t.min((0,1));hi=t.max((0,1))
        assert len(t)==12 and np.allclose(hi-lo,[.12,.12,1.],atol=.0001)
        assert abs(lo[2]-22.95)<.0001
        pins.append(g)
    assert len(pins)==62
    return pins

def railing(far):
    # All four corners of each cap must be strictly inside the opaque handrail volume.
    cut=[]
    for side,posts in [(136,[148,160,172]),(184,[196,208,220])]:
        beam=far.tri[far.group(side)]
        for id in posts:
            g=far.group(id)
            roof=g[normal(far.tri[g])[:,2]>.9999]
            assert len(roof)==2
            t=far.tri[roof]
            assert (t>beam.min((0,1))+.001).all() and (t<beam.max((0,1))-.001).all()
            cut.extend(roof)
    return np.array(cut)

def make_far(near,mid,far,work):
    R,Q,D,diag=shell(far)
    deck_q=patch_face(mid,10)(D)
    pins=landmarks(near)
    # Reuse the dark metal on an existing post face. Its source coordinates already
    # cover a 0.12 × 1.00 metre patch. Taper only the distant outline, not the anchors.
    q=near.q[pins[0][0]]
    p=near.tri[pins[0][0]]
    hi=int(np.argmax(p[:,2]));i,j=[r for r in range(3) if r!=hi]
    cap=np.array([q[i],q[j],q[hi]+(q[i]-q[j])*.5])
    if np.linalg.norm(q[hi]-q[j])>np.linalg.norm(q[hi]-q[i]):cap[2]=q[hi]+(q[j]-q[i])*.5
    pin_q=cap[None]
    tex,stats=transfer(near,far,[deck_q,pin_q],work,128)
    pin_xy=[];section=[]
    for seq,g in enumerate(pins,start=1):
        points=near.tri[g]
        lo,hi=points.min((0,1)),points.max((0,1))
        x,y=(lo[:2]+hi[:2])*.5
        a=np.array([[lo[0],lo[1],22.94],[hi[0],lo[1],22.94],[x,hi[1],22.94],[x,y,hi[2]]])
        for i in range(3):
            pin_xy.append(a[[i,(i+1)%3,3]])
            section.append(seq)
    triangles=np.vstack([R,np.array(pin_xy)])
    maps=np.vstack([Q,tex[0],np.repeat(tex[1],len(pin_xy),axis=0)])
    cuts=railing(far)
    result=far.write(work,np.r_[far.group(0),cuts],triangles,maps,sections=np.r_[np.zeros(len(R),int),section])
    assert result['after']<=500
    return dict(change=result,posts=len(pins),post_triangles=len(pin_xy),shell_triangles=len(R),
              shell_start=result['before']-result['removed'],closed_shell=diag,interior_caps=cuts.tolist(),atlas=stats)
