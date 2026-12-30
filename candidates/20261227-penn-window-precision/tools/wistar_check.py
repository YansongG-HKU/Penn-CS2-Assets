"""Inspect the Wistar near, mid and distant pane edges on the reimported FBX."""
from layer_survey import fields
from section_targets import pane_check
from raw_channels import inspect_raw
from anchor_faces import fbx
from components import components,topology
from window_match import measures
from review import j,save
from rays import points,samples4
from pathlib import Path
from chart import area2
import numpy as np,sys
K="Penn/WistarInstitute"
def test(before,after,k=K):
    def openmesh(root,l):return fbx(root,k,l,'_Win')
    a=openmesh(before,0)[1];z=openmesh(after,0)[1]
    groups=components(a.p,a.t,.00001)
    assert len(groups)==1186
    out={}
    for l in range(3):
        f,b=openmesh(before,l);g,y=openmesh(after,l)
        old=j(before/'cache'/k/'reopen.json')[f.name]
        new=j(after/'cache'/k/'reopen.json')[g.name]
        assert all(old[s]==new[s]for s in ('units_cm','version','images'))
        def spec(v):return [(a,c,d)for a,tri,c,d in v['objects']]
        assert spec(old)==spec(new) and sum(e[1]for e in new['objects'])==len(y.t)
        assert not any(new[s] for s in ('zero','bad_uv','uv_1e12'))
        raw=inspect_raw(g)[0]
        assert not any(raw.get(s,[0])[0] for s in ('Normals','Tangents','Binormals'))
        assert np.array_equal(a.t,y.t) and np.array_equal(y.uv,z.uv)
        assert np.array_equal(y.p,b.p) if l<2 else len(y.t)<len(b.t)
        q=a.uv.astype('f8');h=y.uv.astype('f8')
        u=fields(h);assert not u['risky']
        for tag,code in [('f4','actual'),('f2','simulated')]:
            r=h.astype(tag).astype('f8')
            assert np.array_equal(np.floor(q*5),np.floor(r*5))
            assert (area2(q)*area2(r)>0).all()
            assert not any(u[code][t]for t in ('zero','small','intersections'))
        shift=y.p-a.p
        err=max(np.ptp(shift[a.t[ix]].reshape(-1,3),axis=0).max()for ix in groups)
        magnitude=np.linalg.norm(shift,axis=1)
        assert err<.000025 and abs(magnitude-(.013 if l==2 else 0)).max()<.000025
        oldwall=fbx(before,k,l)[1];wall=fbx(after,k,l)[1]
        assert np.array_equal(oldwall.tri,wall.tri)
        c=pane_check(wall,y,12)
        target=.018 if l==2 else .005
        assert np.max(np.abs(np.array(c['backing_distance_m_p0_p50_p100'])-target))<.000025
        assert not c['missed_back'] and not c['below_1mm']
        r=np.array([[u,v,1-u-v]for u in np.linspace(.04,.96,12) for v in np.linspace(.04,.96,12) if u+v<.98])
        p,n,mass=points(y,r);idx,d,w=wall.cast(p+.00015*n,n)
        blocked=(idx>=0)&(d<.7)
        ix=np.unique(np.flatnonzero(blocked)//len(r))
        assert ix.tolist()==[1196,1197] and d[blocked].min()>.16
        chk=[measures(q,r)for q,r in [(z,y),(y,z)]]
        assert not any(x['no_match_m2'] or x['different_uv_m2'] or x['small_uv_difference_m2']for x in chk)
        out[str(l)]=dict(before=fields(b.uv.astype('f8')),after=u,raw=raw,from_and_to_near=chk,
           before_support=pane_check(oldwall,b,12),support=c,nearby_obstruction=dict(facing_faces=ix.tolist(),
           distance_m=[round(float(d[blocked].min()),6),round(float(d[blocked].max()),6)],
           note='Existing projecting edge at x=37.32 m, z=6.50..6.69 m. No pane contacts the edge.'),
           registered_panels=len(groups),rigid_error_m=round(float(err),9),displacement_m=[round(float(v),8)for v in (magnitude.min(),magnitude.max())],
           dot_min=round(float((a.n*y.n).sum(1).min()),8), topology=topology(y.p,y.t,.0001))
    return out
if __name__=='__main__':
    o,r,d=map(Path,sys.argv[1:])
    data=test(o,r);save(d,data);print('Wistar',[(i,n['after']['n'],n['rigid_error_m'])for i,n in data.items()])
