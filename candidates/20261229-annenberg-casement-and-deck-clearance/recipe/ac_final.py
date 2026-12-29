"""Run on the full old and new imported Annenberg layers, including the separate entrance glass."""
from distance_proof import *
from ac_insets import K,raw,crops
from actual_foot import alpha_grade
from reg_witness import windows,vertical,xy
from reg_pixel import face_check
from cross_ledger import scan
from annenberg_check import lobby,step,top
from precision import overlap
from section_views import Wgrid
def ground(m):
    q=xy(-39.995,39.995,-35.995,35.995,z=-.126,n=1039,m=937)
    f,h,_=m.cast(q,np.broadcast_to([0.,0.,1.],q.shape))
    return dict(ground=-.05,samples=len(q),miss=int((f<0).sum()),back=int((m.n[f,2]>-.9999).sum()),
        high=int((abs(h-.076)>.00004).sum()),max_mm=round(float(np.max(abs(h-.076))*1000.),7))
def entry(r,d,l):
    m=readmesh(d,K,l);w=readmesh(d,K,l,'_Win');g=readmesh(d,K,l,'_Gls')
    X=readmesh(r,K,l,'_Gls');old=readmesh(r,K,l,'_Win')
    assert all(np.array_equal(getattr(X,k),getattr(g,k))for k in ['t','p','uv'])
    assert np.array_equal(w.t,old.t) and np.array_equal(w.uv,readmesh(d,K,0,'_Win').uv)
    cap=top(m);st=step(m);view=lobby(m,g)
    p=ground(m)
    assert not p['high'] and not p['back'] and not p['miss']
    assert not view['unseated_glass_groups']and not view['uncovered']
    sets=test(m)
    sec=scan(d,K,l)
    count={k:[t['count'],round(float(t['pairwise_m2']),7)]for k,t in sets.items()}
    v=rows(d,K,l,550,16,(.2,1.,7.,19.,34.,58.,82.))[1]
    contacts=windows(m,w,31)
    sample=readmesh(d,K,0,'_Win')
    result=dict(ground=p,entry=view,maps_changed_corners=int((abs(w.uv-old.uv).max(2)>1.e-7).sum()),
                max_angular_uv_change=round(float(abs(w.uv-old.uv).max()),8),frames=contacts,window_faces=sec,stairs=st,roof=cap,
                stack=count,shell=topology(m.p,m.t,1.e-5),detached=len(loose(m)[1]),views=v,
                coincident_tiers_max_xyz_mm=round(float(abs(w.tri-sample.tri).max()*1000),6),
                room_overlap=[overlap(w.uv.astype(t).astype('f8'))for t in ('f4','f2')])
    print(d,l,count,len(sec['hits']),v['visible'],v['through_above_1mm'],result['detached'],contacts['standoff_mm'],flush=True)
    return result
def verify(d,e):
    report={}
    for i,folder in enumerate((d,e)):
        t=report[('before','after')[i]]=status(folder,K)
        t['floor']=alpha_grade(folder,K)
        t['elevation']=[entry(d,folder,l)for l in range(3)]
        if i:
            for l,a in enumerate(t['elevation']):
                b=a['frames']
                assert not a['detached'] and not a['stack']['same'][0]
                assert not a['window_faces']['hits'] and not a['window_faces']['curved'] and not b['edges']['interior_over_1mm']
                assert not b['no_support'] and not b['rear_bad'] and not b['near'] and not b['below_7mm']
                assert b['standoff_mm'][0]>10 and b['standoff_mm'][1]<40
                assert not a['views']['above_1mm']
                assert not any(item['pairs_gt_1e_minus_9'] for item in a['room_overlap'])
                assert max(row['max_abs_error_m'] for group in (a['stairs'],a['roof'])for row in group.values())<.00005
                assert a['coincident_tiers_max_xyz_mm']<.01
                a['masked']=crops(readmesh(e,K,l),raw(d,l,'_Win'),raw(e,l,'_Win'),.028,18,23)
                assert not any(x['test']['escaped'] for x in a['masked'])
            assert t['interfaces']['body']<=500 and not t['clusters']
            t['views240']=face_check(readmesh(e,K,2),1009,24,(.1,1.,3.1,9.,16.,25.,35.,54.,76.,88.))
            assert not t['views240']['verified_back_hits'] and not any(item['pairs_gt_1e_minus_9']for item in t['uv'])
            print('far240',t['views240']['verified_back_hits'],flush=True)
    report['tops']=[vertical([readmesh(r,K,l) for r in [d,e]for l in [1,2]],s) for s in (900,1320,2400)]
    return json.loads(json.dumps(report,allow_nan=False))
if __name__=='__main__':savej(P(sys.argv[3]),verify(*map(P,sys.argv[1:3])))
