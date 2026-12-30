"""Inspect the entrance and plinth on the actual reimport, in the retained local frame."""
from distance_proof import *
from public_halls import H as K,raw
from actual_foot import alpha_grade
from reg_witness import windows,vertical,xy,shoot
from reg_pixel import face_check
from cross_ledger import scan
from houston_check import entrance,bays,evaluate_ridge
from precision import overlap
from section_views import Wgrid
def entry(r,d,l):
    m=readmesh(d,K,l)
    w=readmesh(d,K,l,'_Win');ref=readmesh(r,K,l,'_Win')
    assert np.array_equal(ref.p,w.p)and np.array_equal(ref.uv,w.uv)and np.array_equal(ref.t,w.t)
    terrain=shoot(m,xy(-44.,44.,-20.,20.,z=-.137,n=1201,m=709),[0.,0.,1.],cut=(-.05004,-.04996))
    assert not any(terrain[k]for k in ['miss','off_target','wrong_orientation'])
    steps=entrance(m,l);alcoves=bays(m,l);ridges=evaluate_ridge(m)
    sets=test(m)
    sec=scan(d,K,l)
    count={k:[t['count'],round(float(t['pairwise_m2']),9)]for k,t in sets.items()}
    v=rows(d,K,l,551,16,(.2,1.,7.,19.,34.,58.,82.))[1]
    contacts=windows(m,w,49)
    sample=readmesh(d,K,0,'_Win')
    result=dict(ground=terrain,entrance=steps,bays=alcoves,roof=ridges,
                frames=contacts,window_faces=sec,stack=count,shell=topology(m.p,m.t,1.e-5),detached=len(loose(m)[1]),views=v,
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
                assert not a['detached'] and a['stack']['same'][1]<.00001
                assert not a['window_faces']['hits'] and not a['window_faces']['curved'] and not b['edges']['interior_over_1mm']
                assert not b['no_support'] and not b['rear_bad'] and not b['near'] and not b['below_7mm']
                assert b['standoff_mm'][0]>9.9 and b['standoff_mm'][1]<61 and b['nearest_frame_mm']>9.9
                assert not a['views']['above_1mm']
                assert not any(item['pairs_gt_1e_minus_9'] for item in a['room_overlap'])
                assert a['coincident_tiers_max_xyz_mm']<.01
                for k in ['entrance','bays','roof']:assert a[k]==report['before']['elevation'][l][k],(l,k)
            assert t['interfaces']['body']<=500 and not t['clusters']
            t['views240']=face_check(readmesh(e,K,2),1009,24,(.1,1.,3.1,9.,16.,25.,35.,54.,76.,88.))
            assert not t['views240']['verified_back_hits'] and not any(item['pairs_gt_1e_minus_9']for item in t['uv'])
            print('far240',t['views240']['verified_back_hits'],flush=True)
    report['tops']=[vertical([readmesh(r,K,l) for r in [d,e]for l in [1,2]],s) for s in (900,1320,2400)]
    return json.loads(json.dumps(report,allow_nan=False))
if __name__=='__main__':savej(P(sys.argv[3]),verify(*map(P,sys.argv[1:3])))
