"""Recover Fisher's missing drum shoulders and retain every authored far window UV."""
from shell_parts import *
from arch_fit import Inspector,load_meshes
from rays import Mesh,points,samples4,unit
from window_match import support,views
from review import j,save
from pathlib import Path
from replace_mesh import rewrite
import sys
K='Penn/FisherFineArts'
def shell(ring_n=20):
    c=[-14.,2.]
    indices=np.setdiff1d(np.arange(24),[1,2,22,23])
    assert len(indices)==ring_n
    rings=[]
    for r,z in [(13.40,0.),(13.40,6.50),(13.70,6.95),(11.80,6.95),(11.80,17.),(12.30,17.50)]:
        rings.append(ring(c,r,z,24)[indices])
    # All sectors on the lit side still use their original angle. Four vertices
    # behind the central wing and the base covered by the lot are omitted.
    rings.append(ring(c,.60,25.,6))
    rings.append(np.array([[-14.,2.,25.10]]))
    return drum(rings,c,cap=(False,False))
def realign(body,win,indices):
    q,n,_=points(win,samples4())
    ids,d,u=body.closest(q,n,cutoff=2.,angle=.7)
    covered=np.isin(ids,indices).reshape(-1,4)
    flag=covered.all(1)
    assert np.array_equal(flag,covered.any(1))
    src=ids.reshape(-1,4)[flag]
    assert (np.ptp(src,axis=1)==0).all()
    n=unit(body.n[src[:,0],:2])
    v=win.p.copy()
    loc=win.tri[flag];relative=loc[:,:,:2]-[-14.,2.]
    target=np.where(loc[:,:,2]<6.5,13.4,11.8)
    depths=target*np.cos(np.pi/24.)+.018-(relative*n[:,None]).sum(2)
    steps=n[:,None]*depths[:,:,None]
    ind=win.t[flag];active=np.unique(ind)
    assert not np.intersect1d(active,win.t[~flag]).size
    effect=np.zeros((len(v),2))
    # One plane constraint along a face, two at an edge shared between panels.
    # At an edge solve both offsets so neither pane intersects the other wall.
    for i in active:
        f,c=np.where(ind==i)
        A=n[f]; b=depths[f,c]
        effect[i]=np.linalg.lstsq(A,b,rcond=1.e-4)[0]
    error=float(abs((effect[ind]*n[:,None]).sum(2)-depths).max())
    assert error<.00002,error
    v[:,:2]+=effect
    info=dict(triangles=int(flag.sum()),vertices=len(active),max_delta_m=float(np.linalg.norm(effect,axis=1).max()),max_facet_error_m=error)
    return (v,win.t),info
def run(root,out):
    r=j(root/'index.json')[K]
    cur,mid=[load_meshes(root/'cache',K,r,z) for z in (2,1)]
    v,f=cur[''];d=pieces((v,f))
    ids=next(g for g in components(v,f,1e-4) if g[0]==54)
    assert len(ids)==284
    # Confirm each reconstructed level against the same footprints in both references.
    for l in (0,1):
        points_=load_meshes(root/'cache',K,r,l)[''][0]
        radius=np.linalg.norm(points_[:,:2]-[-14.,2.],axis=1)
        for R,z in [(13.4,0.),(13.4,6.5),(13.7,6.95),(11.8,17.),(12.3,17.5),(.0,25.1)]:
            active=(abs(points_[:,2]-z)<.001)&(abs(radius-R)<.001)
            assert active.any(),(l,R,z)
    d[54]=shell()
    for k in range(392,584,12):
        p,t=d[k]
        d[k]=subset(p,t,normal(p[t])[:,2]>-.99)
    for k in [12,22,32,42]:
        p,t=d[k]; tri=p[t]
        buried=(normal(tri)[:,2]<-.99)&(np.max(abs(tri[:,:,2]),1)<.00002)
        assert buried.sum()==2
        d[k]=subset(p,t,~buried)
    m=combine(d.values())
    new,info=realign(Mesh(v,f),Mesh(*cur['_Win']),ids)
    test=Inspector(cur,mid,300)
    ref=Mesh(*cur['_Win']);sw=Mesh(*new);check=Mesh(*m)
    sup=support(sw,check)
    matches=views([(Mesh(*mid['']),Mesh(*mid['_Win'])),(Mesh(v,f),ref),(check,sw)],512)
    results=dict(movement=info,metrics=test.rank(combine([m,new])),support=sup,visibility=matches,topology=topology(*m))
    print('shape',len(m[1]),results,flush=True)
    write_geo(m,out/(K+'.npz'));write_geo(new,out/(K+'_Win.npz'))
    save(out/(K+'.json'),results)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
