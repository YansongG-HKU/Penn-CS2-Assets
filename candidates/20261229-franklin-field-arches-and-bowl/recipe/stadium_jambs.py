"""Close five reveals, including the soffits and recessed sill, using only measured endpoints on the middle mesh."""
from stadium_posts import *
from free_tile import *
from precision import overlap
from surface import tangent_basis
from visibility import Wgrid
from scipy.spatial import cKDTree
from collections import Counter
STARTS=[10983,11141,11197,11253,11309]
def indices():return np.concatenate([np.arange(s,s+26) for s in STARTS])
def ends(d):
    a=readmesh(d,K,0);m=asset(d,K,1)
    loop=indices()
    tri=a.tri[loop]
    dist,idx=cKDTree(m.p).query(tri)
    assert dist.max()<.000015
    t=m.p[idx]
    assert np.all((normal(t)*normal(tri)).sum(1)>.999999)
    # Confirm both rims coincide with corresponding boundaries on the mid model.
    def edges(ix):return Counter(tuple(sorted((int(i),int(j))))for i,j in zip(ix.ravel(),np.roll(ix,1,axis=1).ravel()))
    ons=edges(m.t);sect=edges(idx)
    stats=Counter()
    for edge,n in sect.items():
        stats[(n,ons[edge])]+=1
    # The old inner screens are separate objects. Coincident vertices are welded for this test.
    if set(stats)!={(2,0),(1,1)}:
        rep=cKDTree(m.p)
        same={int(row):int(min(rep.query_ball_point(p,.00002))) for row,p in enumerate(m.p)}
        remap=np.array([same[i]for i in range(len(m.p))])
        ons=edges(remap[m.t]);sect=edges(remap[idx])
        stats=Counter((n,ons[edge])for edge,n in sect.items())
    assert stats=={(1,1):130,(2,0):130},stats
    return m,t,dict(shared_edges=stats[1,1],new_edges=stats[2,0],source=STARTS,nearest_m=float(dist.max()))
def check_uv(q,uv):
    x=sh.polygons(q)
    y=sh.polygons(uv)
    i,j=sh.STRtree(x).query(y)
    p=int(sum(sh.area(sh.intersection(x[j],y[i]))>1.e-10))
    assert p==0
    inside=overlap(uv)
    assert not inside['pairs_gt_1e_minus_9']
    return dict(added_pairs=p,internal=inside)
def jambs(d,out):
    m,t,r=ends(d)
    a=readmesh(d,K,0)
    q=(a.uv[indices()].astype('f8')*1024-[912,864])/[79,96]
    assert np.all(abs(q-np.rint(q))<.00001)
    q=np.rint(q)
    charts=Spare(m,np.vstack([a.uv,m.q]),1024,guard=5)
    uv=np.empty_like(q)
    maps={role:np.array(Image.open(texture(m,role)))[64:160,912:991] for role in ROLES}
    def sample_strip(x,y,M,w,h):
        use={}
        for role,swatch in maps.items():
            raw=np.asarray(Image.fromarray(swatch).resize((w,h),Image.Resampling.BOX))
            use[role]=raw[::-1][np.minimum(h-1,(y*h).astype(int)),np.minimum(w-1,(x*w).astype(int))]
        return use
    cases=sorted(range(65),key=lambda i:-np.linalg.norm(t[2*i,1]-t[2*i,0]))
    for i in cases:
        l=slice(2*i,2*i+2)
        cap=np.linalg.norm(t[2*i,1]-t[2*i,0])
        sizes=[(52,12),(40,12),(28,10)] if cap>2 else []
        sizes+=[(22,10),(18,8),(16,7),(12,6),(8,5)]
        uv[l]=charts.add('reveal '+str(i),t[l],q[l],sizes,sample_strip)
    r.update(added_uv={ty:check_uv(m.q.astype(ty).astype('f8'),uv.astype(ty).astype('f8'))for ty in ('f4','f2')},
             fbx=m.write(out/'edits',[],t,uv,flat(t),sections=np.repeat(np.arange(5),26)),
             swatches=charts.save(out/'edits'))
    print('returns',r['shared_edges'],r['new_edges'],r['fbx']['after'],r['fbx']['delta_bytes'],flush=True)
    savej(out/'records'/K/'jambs.json',r)
if __name__=='__main__':jambs(*map(P,sys.argv[1:3]))
