"""Close the common exposed field perimeter at the west stands without moving a single ground node."""
from stadium_posts import *
from free_tile import *
def border(a,m,quad,ts,qs,ids):
    P=np.unique(a.tri[a.groups[457]].reshape(-1,3),axis=0)
    D=np.unique(a.tri[a.groups[467]].reshape(-1,3),axis=0)
    assert len(P)==12 and len(D)==33
    # Only the two arcs have identical outer stations on the pitch and
    # foundation. The other edges differ and cannot be joined by extrusion.
    nodes=P[[4,2,0,1,3,5]]
    gap,j=cKDTree(D[:,:2]).query(nodes[:,:2])
    assert gap.max()<.000001
    lower=D[j]
    assert abs(nodes[:,2]-.013).max()<.000001 and abs(lower[:,2]+.127).max()<.000001
    assert np.allclose(np.ptp(m.tri[9138:9140,:,2]),.14,atol=.00003)
    assert abs(m.tri[9138:9140,:,2].min()+.127)<.000015
    colors={}
    for role in ROLES:
        im=np.asarray(Image.open(texture(m,role)))
        c=encode(sample(im,(Wgrid(11)@m.q[9138:9140]).reshape(-1,2),role))
        assert (c==c[0]).all()
        colors[role]=c[0]
    used=Spare(a,a.q,1024,guard=6);used.bit[560:]=True
    entries=[]
    for i in [0,1,3,4]:
        t=quad([lower[i+1],lower[i],nodes[i+1],nodes[i]])
        assert (normal(t)*t.mean(1)).sum(1).min()>40. and abs(normal(t)[:,2]).max()<.0001
        x,y,w,h=used.find([(96,5),(80,5),(64,5),(48,5),(32,5)])
        p=used.pad
        q=(quad([[w,0],[0,0],[w,h],[0,h]])+[x+p,y+p])/1024.
        ts.append(t);qs.append(q);ids.extend([40]*2)
        entries.append([x,y,x+w+p*2,y+h+p*2])
    # Extend only along existing stations, over the three uncovered
    # portions of the actual capping course at +13 mm.
    assert np.allclose(m.q[9132:9134],m.q[9138:9140],atol=1.e-6)
    mask=sh.union_all(sh.polygons(a.tri[a.groups[457],:,:2]))
    prior=sh.union_all(sh.polygons(a.tri[a.groups[467],:,:2]))
    for slot,ix in enumerate([[10,14,20],[14,16,20],[11,15,17],[25,29,31]]):
        t=D[ix][None].copy();t[:,:,2]=.013
        if normal(t)[0,2]<0:t=t[:,::-1]
        rim=sh.Polygon(t[0,:,:2])
        assert rim.intersection(mask).area<.0001 and rim.difference(prior).area<.001
        mask=mask.union(rim)
        x,y,w,h=used.find([(86,8),(60,6),(42,6),(28,6),(14,5)])
        q=(np.array([[[0.,0.],[w,0.],[.65*w,h]]])+[x+p,y+p])/1024.
        ts.append(t);qs.append(q);ids.append(43)
        entries.append([x,y,x+w+p*2,y+h+p*2])
    return colors,entries
