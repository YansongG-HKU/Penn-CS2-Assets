"""Match only windows exposed through the openings between the tower, return and stair hall."""
from campus_panes import *
K='Penn/FisherFineArts'
KEEP=[26,32,35]
HIDDEN=[10,14,15,19,20,29,30,85,86,87,88,89]
def edit_fisher(d,out):
    d=P(d);out=P(out)
    w=readmesh(d,K,0,'_Win');f=readmesh(d,K,2,'_Win')
    a=native(d,K,0);c=native(d,K,2)
    group(w);group(f)
    missing,extra=diffidx(w,f)
    assert not len(extra) and len(missing)==93
    assert set(np.concatenate([w.groups[i]for i in HIDDEN+KEEP]))==set(missing)
    for l in (1,0):
        b=readmesh(d,K,l)
        near=readmesh(d,K,l,'_Win')
        assert np.array_equal(near.uv,w.uv)
        assert np.max(abs(near.tri-w.tri))<.0002
        ix=np.concatenate([w.groups[x] for x in HIDDEN+KEEP])
        poses=visibility(b,near,ix,40,128)
        hits={i:sum(x for j,x in zip(ix,poses['exposures'])if j in w.groups[i])for i in KEEP+HIDDEN}
        print(l,hits,flush=True)
        assert min(hits[i]for i in KEEP)>0 and max(hits[i]for i in HIDDEN)==0
        remove=np.sort(np.concatenate([w.groups[i]for i in HIDDEN]))
        rec=native(d,K,l).write(out/'edits',remove,[],[],[],eps=1.e-9)
        savej(out/'records'/('FisherFineArts-'+str(l)+'.json'),dict(export=rec,proof=poses,hits=hits,stored=KEEP,omitted=HIDDEN))
    body=readmesh(d,K,2);ix=np.sort(np.concatenate([w.groups[i]for i in KEEP]))
    side=f.groups[222]
    assert len(ix)==6 and np.max(abs(c.tri[side,:,1]+2.018))<.00002
    tgt=c.tri[side,:,1].mean()
    new=a.tri[ix].copy()
    assert abs(new[:,:,1]+2.21).max()<.00003
    new[:,:,1]=tgt
    pane=soup(new,a.q[ix])
    record=support(pane,body);new_edge=classify(body,pane)
    print('new',record,new_edge,flush=True)
    assert new_edge['interior']==0
    assert not any(record[v]for v in ('no_match_m2','behind_by_1cm_m2','coplanar_within_1mm_m2','deeper_than_20cm_m2'))
    # A triangle lying partly behind the end wall of an adjoining wing can still light up at its end.
    # No projection across the arch or outwards to the front face of that wing.
    rec=c.write(out/'edits',[],new,a.q[ix],a.n[ix],eps=1.e-9)
    savej(out/'records'/'FisherFineArts-2.json',dict(export=rec,restored=KEEP,old_near=-2.21,plane=tgt,old_far_count=len(f.t),new_edges=new_edge,new_support=record))
if __name__=='__main__':edit_fisher(*map(P,sys.argv[1:3]))
