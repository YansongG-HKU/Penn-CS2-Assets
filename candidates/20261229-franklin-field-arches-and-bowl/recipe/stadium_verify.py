"""Independent measurement of returned FBX geometry, control heights, filtered profiles and back-face exposure."""
from solid_audit import *
from stadium_posts import K,hold,offsets,soup
from stadium_fit import tests
from stadium_jambs import check_uv,indices
from stadium_level import bands
from stadium_coverage import coverage
from field_strata import scan
from below_views import located,summary
def survey(d,active):
    a,b,c=[readmesh(d,K,l) for l in range(3)]
    result={}
    for l,m in enumerate([a,b,c]):
        windows=read_windows(d,K,l)
        assert not windows['sections'] and not windows['curved'] and not windows['planes']['miss_or_over_1m']
        surfaces=test(m)
        r=dict(windows=windows,shell=topology(m.p,m.t,1.e-5),
               planes={k:[v['count'],round(v['pairwise_m2'],7)]for k,v in surfaces.items()})
        result[str(l)]=r
        if l==2:
            r.update(unsupported=len(loose(m)[1]),uv=[overlap(m.uv.astype(t).astype('f8')) for t in ('f4','f2')])
            assert not any(u['pairs_gt_1e_minus_9']for u in r['uv'])
            assert not r['unsupported'] and not surfaces['same']['count'] and not surfaces['opposed']['count']
        if l==1:
            r['body_60']=summary(located(d,K,l))
        for n,m0,angles in [(448,12,(1.,8.,28.,55.,84.)),(634,19,(.35,2.,9.,18.,37.,67.,84.)),(954,27,(.51,1.74,6.78,15.,39.,52.,79.,85.))]:
            if n>448 and l<2:break
            info=bands(d,l,n,m0,angles,active and l==2)
            r['views'+str(m0*len(angles))]=info
            print(d.name,l,m0*len(angles),info['visible'],info['above_1mm'],info['through_above_1mm'],info.get('edge_zone_per_axis_um'),flush=True)
    p,q=[m.tri[:1536].reshape(128,12,3,3) for m in (a,b)]
    result['piers']=dict(max_corner_m=float(abs(p-q).max()),centres=offsets(p[42:86],q[42:86]),
                         support=hold(soup(b.tri[1536:]),q[42:86]))
    result['filter']={}
    for s in (1,2,4,8):
        t=tests(d,2,s)
        result['filter'][str(s)]=t
        if active and s<8:
            assert all(v['centres']==128 for v in t['piers'].values())
            assert not any(v['hits'] for v in t['gaps'].values())
    result['coping']=coverage(d)
    result['local_ground']=scan(d)
    result['solid_grade']=grade(d,K)
    result['projection']=row(evidence(d,K,N=472,top_N=1296,street=(1.,7.,23.),naz=12))
    if active:
        assert len(c.t)==500 and len(b.t)==10632
        assert np.max(abs(p-q))<.00003
        assert not result['1']['body_60']['body_back']
        assert not result['piers']['support']['unsupported']
        assert abs(result['coping'][0]['area_m2']/30.80-1.)<.025
        assert not result['2']['views60']['through_above_1mm']
        for count in (60,133,216):
            counts=result['2']['views'+str(count)]['edge_zone_per_axis_um']
            assert all(k!='larger' and int(k)<=500 for k in counts),counts
        t=b.tri[-130:]
        r=a.tri[indices()]
        # Ordered donor triangles may be cyclically reindexed on import.
        err=np.min([np.max(abs(t-np.roll(r,j,axis=1)),axis=(1,2)) for j in range(3)],axis=0)
        assert err.max()<.00002
        result['jambs']=dict(highest_delta_m=float(err.max()),samples=len(err),charts={typ:check_uv(b.uv[:-130].astype(typ).astype('f8'),b.uv[-130:].astype(typ).astype('f8')) for typ in ('f4','f2')})
    return result
def verify(d,e):
    for l,t in [(0,''),(0,'_Win'),(1,'_Win'),(2,'_Win')]:
        a,b=[readmesh(r,K,l,t)for r in (d,e)]
        assert np.array_equal(a.tri,b.tri) and np.array_equal(a.uv,b.uv)
    r=dict(before=survey(d,False),after=survey(e,True))
    return json.loads(json.dumps(r))
if __name__=='__main__':
    out=verify(*map(P,sys.argv[1:3]))
    savej(P(sys.argv[3]),out)
