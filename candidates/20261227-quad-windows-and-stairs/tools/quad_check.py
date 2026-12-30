"""Local checks of the actual reimported Quadrangle FBX sets. This is not a gameplay test."""
from section_targets import *
from alpha_sections import low,windows,group,visible
from glass_metrics import measure
from guard8 import unsafe
from room_clearance import slab
from masked_delta import assess
import re,traceback
def datum(root,k):
    body=fbx(root,k,1)[1]
    wall=body.tri[np.ptp(body.tri[:,:,2],1)>13.6]
    v=wall[wall[:,:,2].min(1)<.61]
    assert len(v)==8
    X,Y=np.round(v.max((0,1))[:2],4)
    L,M,H=body.p.max(0).round(4)
    tops=body.tri[np.abs(body.tri[:,:,2]-H).max(1)<.001]
    assert len(tops)in (2,4,6)
    a=body.tri[abs(body.tri[:,:,2].min(1)-14.30)<.0002]
    r=a[np.ptp(a[:,:,0],axis=1)>2*X+.59]
    R=round(float(r[:,:,2].max()),4)
    assert abs(R+2.90-H)<.001
    return X,Y,L,M,H,R,tops
def line(m,w,k,l,root,dimensions):
    X,Y,L,M,H,R,tops=dimensions
    assert np.max(abs(m.p.max(0)-[L,M,H]))<.00008
    assert np.max(abs(m.p.min(0)-[-L,-M,-.05]))<.00008
    # Each tread for the full exposed width, with a separate test at
    # the head of the stair reaching the recessed entry.
    treads=[]
    for width,left,right,height in [(2.,.33,.90,.60),(2.3,.90,1.80,.40),(2.6,1.80,2.70,.20),(2.6,2.70,M-Y,0.)]:
        p=grid(np.linspace(-width+.006,width-.006,65),-Y-np.linspace(left+.007,right-.007,31),[.69])
        treads.append(exact(m,p,height))
    p=grid(np.linspace(-.98,.98,49),-Y-np.linspace(.13,.336,19),[.69])
    treads.append(exact(m,p,.60))
    bottom=exact(m,grid(np.linspace(-L+.01,L-.01,77),np.linspace(-M+.01,M-.01,61),[-.14]),-.05,2,1)
    # Entrance faces. The six near panels project 45 mm past the leaf.
    a,t=group(root,k,l)
    p=grid(np.linspace(-.975,.975,51),[-Y-.412],np.linspace(.69,3.17,51))
    depth=-p[:,1]-visible(a,p,np.array([0.,1.,0.]),t)-Y
    assert np.isfinite(depth).all()and min(depth)>.0799 and max(depth)<(.1251 if l==0 else .0801),(k,l,min(depth),max(depth))
    # Checked at both original ridge returns, primary ridge and each chimney.
    tips=[]
    for x,y,z in [(-X-.312,0.,R+.25),(X+.312,0.,R+.25),(-X+.58,0.,R)]:
        tips.append(exact(m,np.array([[x,y,H+.1]]),z,eps=.00009))
    caps=exact(m,tops.mean(1)+[0.,0.,.1],H,eps=.00009)
    # No glazed dormer should extend below the pitched roof behind it.
    dorm=w.tri[w.tri[:,:,2].min(1)>14.4]
    low=np.argmin(dorm[:,:,2],axis=1)
    p=dorm[np.arange(len(low)),low].copy()
    p[:,1]-=.018*np.sign(p[:,1])
    g=R-(R-14.3)*abs(p[:,1])/(Y+.5)
    delta=p[:,2]-g
    assert min(delta)>.0177 and max(delta)<.0183,(k,delta)
    return dict(treads=treads,underside=bottom,entry=dict(samples=len(depth),range_m=np.round([min(depth),max(depth)],6).tolist()),
         crest=tips,chimney=caps,dormer=dict(count=len(p)//2,cut_clearance_m=np.round([min(delta),max(delta)],6).tolist()))
def study(old,root,k,detail=True):
    dims=datum(old,k);levels=[]
    _,master=fbx(root,k,0,'_Win')
    for l in range(3):
        m,row=audit(old,root,k,l)
        _,w=fbx(root,k,l,'_Win')
        assert np.array_equal(w.uv,master.uv)
        assert np.max(abs(w.tri-master.tri))<.00003
        if l==2:assert len(m.t)<=500
        d=row['after']
        assert not d['disconnected_groups_above_grade'] and not d['exposed_plate_centers']
        assert not any(d['topology'][b]for b in ['multiple_owners','wrong_pair','repeated_triangles','collapsed_edges']),(k,l,d['topology'])
        c=slab(m,w);assert not c,(l,c[:2])
        r=pane_check(m,w,19)
        assert max(abs(np.asarray(r['backing_distance_m_p0_p50_p100'])-.018))<.000015 and r['missed_back']==0
        b=fbx(old,k,l)[1];v=fbx(old,k,l,'_Win')[1]
        previous=slab(b,v)
        row['clearance']=dict(test_m=.001,edge_omitted_m=.001,old_pairs=len(previous),old_rooms=len(set(e[0]for e in previous)),new_pairs=len(c),dense=r)
        row['layers']={}
        for code,M in [('_Win',w),('',m)]:
            B=v if code else b
            item=dict(old_triangles=len(B.t),old_half_risk=int(unsafe(B.uv).sum()),triangles=len(M.t),half_risk=int(unsafe(M.uv).sum()))
            assert not item['half_risk']
            if code or l==2:
                for name,prec in [('native','f4'),('half','f2')]:
                    u=measure(M.uv.astype(prec).astype('f8'))
                    assert not any(u[f]for f in ['small','zero','intersections']),(k,l,code,u)
                    item[name]=u
            row['layers'][code or 'body']=item
        row['survey']=line(m,w,k,l,root,dims)
        levels.append(row)
    d=dict(levels=levels)
    if detail:
        d.update(masked_sides=assess(root,k,264),low_before=low(old,k),low_after=low(root,k),
           previous_visibility=windows(old,k,556),visible_windows=windows(root,k,556,(1,2,4)))
    return d
if __name__=='__main__':
    old,root,out=map(Path,sys.argv[1:4])
    rx=sys.argv[4] if len(sys.argv)>4 else '.'
    count=0
    for k in sorted(j(root/'index.json')):
        if not re.search(rx,k):continue
        try:
            d=study(old,root,k,'--fast'not in sys.argv)
            save(out/(k+'.json'),d)
            print(k,*[r['after']['triangles']for r in d['levels']],flush=True)
        except Exception as e:
            print('ERROR',k,str(e)[:168],flush=True);traceback.print_exc()
            count+=1
    if count:raise ValueError(('incomplete',count))
