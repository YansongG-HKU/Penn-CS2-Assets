"""Fisher round reading room. Match the actual seven bearings in the LOD0 window chart."""
from fisher import *
from mesh_choice import subset
from window_match import data,measures
from surface import normal

def shell_by_bay():
    c=np.array([-14.,2.])
    # Fourteen edges through the seven window faces, plus six to meet the covered wing.
    centers=np.arange(99.,262.,27.)
    angles=np.deg2rad(np.r_[35.,54.,73.,(centers[:,None]+[-6.75,6.75]).ravel(),287.,306.,325.])
    assert len(angles)==20
    rings=[]
    for r,z in [(13.40,0.),(13.40,6.50),(13.70,6.95),(11.80,6.95),(11.80,17.),(12.30,17.50)]:
        rings.append(footprint_ring(c+r*np.stack([np.cos(angles),np.sin(angles)],1),z))
    rings += [ring(c,.6,25.,6),np.array([[-14.,2.,25.10]])]
    return drum(rings,c,cap=(False,False))
def run_by_bay(root,out,edit):
    r=j(root/'index.json')[K]
    cur,mid=[load_meshes(root/'cache',K,r,z) for z in (2,1)]
    v,f=cur['']; d=pieces((v,f))
    ids=next(g for g in components(v,f,1e-4) if g[0]==54)
    assert len(ids)==284
    d[54]=shell_by_bay()
    for k in range(392,584,12):
        p,t=d[k];d[k]=subset(p,t,normal(p[t])[:,2]>-.99)
    for k in [12,22,32,42]:
        p,t=d[k];tri=p[t]
        buried=(normal(tri)[:,2]<-.99)&(np.max(abs(tri[:,:,2]),1)<.00002)
        assert buried.sum()==2
        d[k]=subset(p,t,~buried)
    m=combine(d.values())
    b,w=data(root/'cache',K,r['base'],2)
    w0=data(root/'cache',K,r['base'],0)[1]
    q,n,mass=points(w,samples4());j1,dist,_=b.closest(q,n,cutoff=2.,angle=.7)
    cap=np.isin(j1,ids).reshape(-1,4)
    assert np.array_equal(cap.any(1),cap.all(1)) and cap.all(1).sum()==183
    keep=~cap.all(1)
    a=w0.tri.mean(1);xy=a[:,:2]-[-14.,2.]
    depth=(xy*w0.n[:,:2]).sum(1)
    src=((abs(depth-13.51)<.002)&(a[:,2]<6.5))|((abs(depth-11.91)<.002)&(a[:,2]>6.5)&(a[:,2]<17.))
    assert src.sum()==77
    raw=w0.tri[src].copy()
    R=np.where(a[src,2]<6.5,13.4,11.8)
    delta=R*np.cos(np.deg2rad(6.75))+.018-depth[src]
    raw[:,:,:2]+=w0.n[src,None,:2]*delta[:,None,None]
    new=combine([subset(w.p,w.t,keep),prepare(raw.reshape(-1,3),np.arange(len(raw)*3).reshape(-1,3))])
    uv=np.concatenate([w.uv[keep],w0.uv[src]])
    win=Mesh(*new);win.uv=uv
    W=support(win,Mesh(*m));print(W,measures(win,w0),measures(w0,win),len(new[1]),flush=True)
    assert len(new[1])==len(uv) and W['total_m2']==W['near_backing_within_5cm_m2']
    res=dict(rings=7,original_far_faces=int((~keep).sum()),referenced_main_faces=int(src.sum()),new_offset_m=.018,
        from_main=measures(w0,win),to_main=measures(win,w0),support=W,topology=topology(*m))
    nm=r['base']+'_LOD2_Win.fbx'
    res['write']=rewrite(root/'staged'/K/nm,root/'cache'/K/(nm+'.npz'),edit/'edits'/K/nm,*new,uv)
    write_geo(m,out/(K+'.npz'));write_geo(new,out/(K+'_Win.npz'));save(out/(K+'.json'),res)
if __name__=='__main__':run_by_bay(*map(Path,sys.argv[1:]))
