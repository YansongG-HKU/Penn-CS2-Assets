"""Verify Memorial Tower openings, upper profile and masked trim from reimport.
The solid-only stress result is retained next to BaseColor alpha tests.
"""
from memorial_check import *
from alpha_sections import Skin,shrink
from memorial_sills import shell
from components import weld
def silhouette(root):
    _,w=fbx(root,K,2,'_Win')
    m,t=group(root,K,2)
    assert t is not None
    base={}
    for s in (1,2,4):
        probe=coverage(w,Skin(m,shrink(t,s)))
        assert probe['groups']==52 and probe['fully_obscured']==0 and not probe['unbacked_visible']
        assert probe['within_51mm']==probe['samples']
        base[s]=probe
    return base
def contacts(root):
    _,m=fbx(root,K,2)
    # Reconstruct the exact expected shell from the supported surfaces.
    # Any deleted triangle outside the seven certified contacts is a failure.
    model=shell(root);target=np.concatenate(list(model.values()))
    delta=float(np.max(np.abs(m.tri-target)))
    assert delta<.00004,delta
    p,t=weld(m.p,m.t,1.e-5)
    sides=np.stack([t,np.roll(t,-1,axis=1)],2).reshape(-1,2)
    _,inv,n=np.unique(np.sort(sides,1),axis=0,return_inverse=True,return_counts=True)
    boundary=(n[inv.ravel()]==1).reshape(-1,3)
    tally={};i=0
    for part,a in model.items():
        mask=boundary[i:i+len(a)]
        expect=4 if part.startswith(('row','sash','lintel')) else 0
        assert int(mask.sum())==expect,(part,int(mask.sum()))
        if expect:tally[part]=expect
        if part.startswith('row'):
            v=m.tri[i:i+len(a)][mask]
            assert max(abs(v[:,2]-v[:,2].min()))<.0001
        if part=='lintel':
            assert max(abs(m.tri[i:i+len(a)][mask,1]+10.8))<.0001
        i+=len(a)
    assert sum(tally.values())==60
    return dict(boundary_edges=tally,shell_error_m=round(delta,8),contact_faces_removed=14,
       mask_triangles=16,scope='Six concealed crenel bases, lintel back against the spandrel and eight exterior cutout panels. No boundaries elsewhere.')
def main(old,new,out):
    result={}
    for name,R in [('baseline',old),('candidate',new)]:
        a=checks(R,K)
        for l,d in enumerate(a):
            d['portal']=arch(R,l);d['top']=top(R,l)
            print(name,l,d['portal']['body_block'],d['portal']['vault_max_error_m'],d['top'],flush=True)
        result[name]=a
    rows=result['crowns']=battlements(new)
    print([(r['blocks']['top']['solid'],r['gaps']['top']['solid'],[e['runs'] for e in r['scan'].values()])for r in rows],flush=True)
    result['review']=shell_review(new)
    result['contacts']=contacts(new)
    result['alpha_backing']=silhouette(new)
    save(out,result)
    for l,a in enumerate(result["candidate"]):
        assert not a['clusters_clear_of_structure']
        assert not a['body_topology']['wrong_pair'] and not a['overlap']['centers_exposed']
        b=a['backing'] if l!=2 else result['alpha_backing'][1]
        assert not b['unbacked_visible'] and not b['fully_obscured']
        for v in a['win_uv']:assert not(v['small'] or v['intersections'])
        p=a['portal']
        assert not p['body_block'] and not p['window_block'] and p['passages']==4108
        assert np.max(np.abs(p['floor_z_m']))<.00003 and p['vault_max_error_m']<.00003
        assert np.max(abs(np.array(p['half_width_m'])-2.1))<.00003
        assert abs(a['top']['ridge_m']-18.275)<.00003
        if l==2:
            assert a['tris']==500 and a['body_topology']['open_edges']==60
            assert not any(v for key,v in a['body_topology'].items()if key!='open_edges')
    for r in rows:
        for name in ['blocks','gaps']:
            for item in r[name].values():assert item['agree']==item['tested']
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
