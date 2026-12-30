"""Re-seat Hill's repeated assemblies as rigid groups. Keep all daylight openings, dimensions and atlas charts."""
from paired_windows import *
from anchor_faces import fbx,shift
from hill_verify import survey
from window_match import support,measures
K='Penn/HillCollegeHouse'
def window_grid(w):
    joined=components(w.p,w.t,.00012)
    assert len(joined)==270 and all(len(g)==2 for g in joined)
    A=w.tri[np.array(joined)].reshape(-1,6,3)
    normal=w.n[np.array(joined)[:,0]]
    s=(A.min(1)+A.max(1))*.5
    return s,normal
def frames(m,w):
    labels=tags(m.tri,[.0012])[0]
    u,count=np.unique(labels,return_counts=True)
    big=u[np.argmax(count)]
    ids=u[u!=big]
    assert len(ids)==270
    L=np.array([m.tri[labels==x].min((0,1))for x in ids])
    U=np.array([m.tri[labels==x].max((0,1))for x in ids])
    center,N=window_grid(w)
    dist,order=cKDTree(center).query((L+U)*.5)
    assert len(np.unique(order))==len(center) and dist.max()<.5,(dist.max(),len(np.unique(order)))
    local=(L+U)*.5-center[order]
    assert np.max(abs((local*N[order]).sum(1)-.095))<.035
    assert abs(local[:,:2]*(1-abs(N[order,:2]))).max()<.0001
    V=np.zeros(m.p.shape)
    for face,normal in zip(ids,N[order]):
        V[np.unique(m.t[labels==face])]=normal
    assert not np.any(V[m.t[labels==big]])
    return V,labels,big
def modify(root,out):
    far=fbx(root,K,2,'_Win')[1]
    logs=[]
    for l in [0,1]:
        f,m=fbx(root,K,l);g,w=fbx(root,K,l,'_Win')
        v,labels,big=frames(m,w)
        d,D,ix=match(w,far);assert max(abs(d+.362))<.000015
        actual=np.zeros_like(w.p)
        actual[w.t]=w.n[:,None].round(0)
        assert (np.abs(actual).sum(1)==1).all()
        body=shift(f,m,out/'edits'/K/f.name,m.p-.362*v.round(0),rigid=True)
        pane=shift(g,w,out/'edits'/K/g.name,w.p-.362*actual,rigid=True)
        logs.append(dict(level=l,body=body,window=pane))
    save(out/'records'/(K+'.json'),logs)
def verify(before,root,target):
    a,w2=fbx(root,K,2,'_Win')
    report=[];checks=[]
    for l in [0,1,2]:
        f,m=fbx(root,K,l)
        if l==0:
            origins=[]
            for g in components(m.p,m.t):
                if m.tri[g,:,2].max()>23.9:origins.append((m.tri[g,:,:2].min((0,1))+m.tri[g,:,:2].max((0,1)))*.5)
            origins=np.array(origins);assert len(origins)==62
        checks.append(survey(m,l,origins,dict(shell_start=244,shell_triangles=68)))
        if l==2:continue
        _,orig=fbx(before,K,l);_,prior=fbx(before,K,l,'_Win');_,w=fbx(root,K,l,'_Win')
        for x,y in [(orig,m),(prior,w)]:
            assert np.array_equal(x.t,y.t) and np.array_equal(x.uv,y.uv)
        v,labels,big=frames(orig,prior)
        assert np.max(abs(m.p-(orig.p-.362*v.round(0))))<.000018
        d,D,i=match(w,w2);assert max(abs(d))<.000015
        faces=labels==big
        wall=Mesh(m.p,m.t[faces])
        node=tags(m.tri,[.0012])[0]
        cc=len(np.unique(node))
        print(l,'components',cc,flush=True)
        assert cc==1
        datum=[]
        for q in [prior,w]:
            s,n=window_grid(q)
            dx=n[:,[1,0,2]]*[-1,1,0]
            x,z=np.meshgrid(np.linspace(-.56,.56,9),np.linspace(-.61,.61,11))
            o=s[:,None,:]+dx[:,None,:]*x.ravel()[None,:,None]
            o[:,:,2]+=z.ravel()
            idx,dd,_=wall.cast(o.reshape(-1,3),np.broadcast_to(-n[:,None,:],o.shape).reshape(-1,3))
            assert np.all(idx>=0)
            datum.append(dict(samples=len(dd),clear_range_m=np.round([dd.min(),dd.max()],6).tolist()))
        assert min(datum[1]['clear_range_m'])>.01795 and max(datum[1]['clear_range_m'])<.01805
        report.append(dict(level=l,paired_assemblies=270,unchanged_uv=True,old_body_shells=271,body_shells=cc,
             prior=datum[0],current=datum[1],wall_separated=support(w,wall),prior_to_backs=support(prior,orig),window_to_backs=support(w,m),projection_to_far=measures(w,w2)))
    save(target,dict(assembly=report,entrance_roof_and_moat=checks))
if __name__=='__main__':
    if sys.argv[1]=='build':modify(*map(Path,sys.argv[2:]))
    elif sys.argv[1]=='verify':verify(*map(Path,sys.argv[2:]))
    else:raise ValueError('build or verify')
