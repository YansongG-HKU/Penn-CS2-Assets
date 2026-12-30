"""Use the 128 existing high-detail caps in their original order. Do not renumber or replace any UV loop."""
from geo import *
from vertex_move import relocate
from surface import field,node,parse_fbx
from scipy.spatial import cKDTree
from visibility import Wgrid
from building_parts import soup
K='Penn/FranklinField'
def template(d):
    near=readmesh(d,K,0)
    mid=asset(d,K,1)
    r,v=parse_fbx.parse(str(mid.f.with_name(mid.base+'.fbx')))
    g=node(r,'Objects/Geometry')
    p=field(g,'Vertices',3)@mid.R
    t=p[near.t[:1536]]
    assert np.max(abs(t-near.tri[:1536]))<.00002
    assert abs(near.uv[:1536]-mid.q[:1536]).max()<.000003
    assert np.all((normal(t)*normal(mid.tri[:1536])).sum(1)>.85)
    return mid,t.reshape(128,12,3,3)
def offsets(x,y):
    a=x.mean((1,2));b=y.mean((1,2))
    def row(t):return np.round(np.percentile(t,[0,25,50,75,100]),7).tolist()
    return dict(ordered_m=row(np.linalg.norm(a-b,axis=1)),
                nearest_m=row(cKDTree(a).query(b)[0]),other_m=row(cKDTree(b).query(a)[0]))
def hold(mesh,t):
    p=(Wgrid(19)@t[:,:2]).reshape(-1,3);p[:,2]=27.
    f,h,_=mesh.cast(p,np.broadcast_to([0.,0.,-1.],p.shape))
    z=(27.-h).reshape(len(t),-1)
    counts=(z>24.991).sum(1)
    return dict(under_each=z.shape[1],counts=counts.tolist(),at_least=int(counts.min()),
                sum=int(counts.sum()),unsupported=int(sum(counts==0)))
def revise(d,out):
    m,t=template(d)
    v=m.tri[:1536].reshape(t.shape)
    a,b=42,86
    ids=m.t[a*12:b*12]
    p=m.p.copy()
    p[ids]=t[a:b].reshape(-1,3,3)
    fresh=p[m.t]
    assert np.array_equal(fresh[a*12:b*12],t[a:b].reshape(-1,3,3))
    assert np.array_equal(fresh[:a*12],m.tri[:a*12]) and np.array_equal(fresh[b*12:],m.tri[b*12:])
    assert abs(fresh[:1536].reshape(t.shape)-t).max()<.00003
    tier=soup(m.tri[1536:])
    prior=hold(tier,v[a:b]);current=hold(tier,t[a:b])
    assert not current['unsupported']
    result=relocate(m,p,out/'edits')
    result.update(before=prior,after=current,arc=offsets(t[a:b],v[a:b]))
    print('mid',result['arc'],prior['at_least'],current['at_least'],flush=True)
    savej(out/'records'/K/'ends.json',result)
if __name__=='__main__':revise(*map(P,sys.argv[1:3]))
