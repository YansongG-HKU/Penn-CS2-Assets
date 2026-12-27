"""Ward octagonal corner tower and the McClelland source proxy.
Only repair geometry that can be measured from the staged original.
No survey fit or assumption about the renovated terrace."""
from quad_detail import *
from variants_cuts import clip_top
from types import SimpleNamespace
import shapely as sh
WARD='Penn/QuadWard'
MCC='Penn/QuadMcClelland'
def rectangle_slots(v):
    return seats(SimpleNamespace(groups={i:g for i,g in v.groups.items()if len(g)==2},tri=v.tri))
def prepare(m,v,full=True):
    ws=rectangle_slots(v)
    info=bind(m,v,ws,full)
    assert not info['missing'] and not info['unbound'],(m.name,info)
    z0=11.2 if 'QuadMcClelland'in m.name else 14.6
    top=dormers(m,ws,z0)
    assert all('surface'in w for w in ws if abs(w['low']-z0)<.001)
    for w in ws:
        assert len(w['bars'])==(3 if full else 1) and len(w['rail'])==int(full)
        assert all(len(w[k])==1 for k in ('lintel','sill','cap'))
    return ws
def seat_heights(a,b,u):
    near=prepare(a,u,True)
    mid=prepare(b,u,False)
    wall=box(a.tri[a.groups[0]])
    assert np.allclose(wall[2::3],[0.,10.9 if 'QuadMcClelland'in a.name else 14.3],atol=1.e-4)
    for w,v in zip(near,mid):
        assert w['i']==v['i']
        if 'core'in w:
            assert abs(w['core_d']-w['d']+.16)<1.e-4
            # The glazed part begins just above the higher of the two
            # actual slope intersections, including 18 mm of backing.
            target=round(float(max(y['surface']+y['pitch']*.018 for y in (w,v))+.018),4)
            assert w['low']<=target<w['low']+.35,(w,target)
            delta=target-w['low'];shift=0.
        else:
            axis=w['ax'];s=w['sign']
            side=wall[axis+(3 if s>0. else 0)]*s
            assert abs(side-w['d']+.16)<.0001,(w,side)
            shift=-.142;delta=0.
        for u0 in (w,v):
            u0['lift']=delta;u0['shift']=shift
    return near,mid

def openings(k,u,ws,body):
    p,q=panes(u,ws)
    report=[]
    if k==WARD:
        # At the glazing depth the real octagonal tower cuts through two
        # rows of windows. Remove only the areas inside its footprint.
        g,=[g for g in body.groups.values()if len(g)==28]
        pts=body.tri[g].reshape(-1,3)
        footprint=sh.MultiPoint(pts[:,:2].round(5)).convex_hull
        for w in ws:
            f=w['g'];ids=np.unique(u.t[f])
            s=w['s'];a=w['ax'];v=p[ids]
            j=np.argsort(v[:,s])
            lo=v[j[0],s];hi=v[j[-1],s]
            A=sh.LineString([v[j[0],:2],v[j[-1],:2]])
            inside=A.intersection(footprint)
            if inside.length<.0003:continue
            assert w['sign']==-1 and lo< -8.9 and w['low']<12.
            cut=sh.get_coordinates(inside)[:,s].max()
            assert cut>lo and hi-cut>.28
            # End the clipped pane one quarter millimetre beyond the
            # mathematical intersection to avoid a coincident line.
            p[ids[j[:2]],s]=cut+.00025
            matrix=np.linalg.solve(u.tri[f,1:][:,:,[s,2]]-u.tri[f,:1][:,:,[s,2]],q[f,1:]-q[f,:1])
            q[f]+=np.matmul((p[u.t[f]]-u.tri[f])[:,:,[s,2]],matrix)
            report.append(dict(pane=int(w['i']),axis=int(a),before=float(lo),intersection=float(cut),after=float(cut+.00025),width=float(hi-cut-.00025)))
        assert len(report)==8
    else:
        for i,g in u.groups.items():
            if len(g)==2:continue
            assert len(g)==9
            ids=np.unique(u.t[g])
            assert abs(p[ids,1]+9.46).max()<.0001
            p[ids,1]=-9.418
            report.append(dict(arcade=int(i),width=float(np.ptp(p[ids,0]))))
        assert len(report)==12
    for fmt in ('f4','f2'):
        test=q.astype(fmt).astype('f8')
        assert np.array_equal(np.floor(test*5),np.floor(u.q*5))
        r=measure(test)
        assert not r['small']and not r['intersections'],r
    assert not unsafe(q).any()
    return p,q,report
def ward(m,p,sel,ex):
    v=p[m.t];removed=set()
    g,=[g for g in m.groups.values()if len(g)==28]
    t=v[g]
    tower=sh.MultiPoint(t[:,:,:2].reshape(-1,2)).convex_hull.buffer(-.001)
    zlim=t[:,:,2].max()
    # All redundant corner stones and bars strictly behind the complete
    # opaque tower wall. Never rely on the glass as an occluder.
    inside=sh.contains_xy(tower,v[:,:,0],v[:,:,1]).all(1)&(v[:,:,2].max(1)<zlim-.001)
    ground=(abs(v[:,:,2]).max(1)<.00003)&(normal(v)[:,2]<-.999)
    roof_cap=(abs(v[:,:,2]-16.7).max(1)<.00003)&(normal(v)[:,2]>.9999)
    assert roof_cap.sum()==6
    removed.update(np.where(inside|ground|roof_cap)[0].tolist())
    # A restored LOD1 strip can be culled only if all corners are buried.
    live=~(sh.contains_xy(tower,ex[:,:,0],ex[:,:,1]).all(1)&(ex[:,:,2].max(1)<zlim-.001))
    return np.setdiff1d(sorted(removed),sel),live
def arcade(m,p,sel,ex):
    v=p[m.t];removed=[];n=normal(v)
    for i,g in m.groups.items():
        b=box(v[g])
        if len(g)==24 and abs(b[2]-.9)<.0001 and b[0]<-22.79 and b[1]<-9.41:
            q=g[(n[g,0]>.9999)&(abs(v[g,:,0]+21.9).max(1)<.00003)]
            assert len(q)==2
            # This end is covered by the first arcade jamb and its projecting sill.
            # The outside arris of the corner itself remains intact.
            assert v[q,:,1].min()>=-9.461 and v[q,:,1].max()<=-9.399
            removed.extend(q)
        if len(g)in (3,4):
            assert abs(b[1]+9.4555)<.00003 and abs(b[2]-1.05)<.001
            removed.extend(g)
        if len(g)==82:
            # The ring is made of eight wedges. Internal radial dividers
            # join the two radii at equal polar angles.
            t=v[g];a=t[:,:,[0,2]]-[(b[0]+b[3])*.5,2.45]
            r=np.linalg.norm(a,axis=2)
            inner=np.min(r,1);outer=np.max(r,1)
            mid=(abs(n[g,1])<.001)&(inner<1.15)&(outer>1.4)&(t[:,:,2].min(1)>2.451)
            hidden=n[g,1]>.9999
            assert mid.sum()==14 and hidden.sum()==16,(i,mid.sum(),hidden.sum())
            removed.extend(g[mid|hidden])
        if len(g)==12 and abs(b[1]+9.5)<.0001 and abs(b[2]-1.05)<.0001 and abs(b[5]-3.35)<.0001:
            # The mullion now starts beyond the surface of the glass.
            assert abs(b[4]+9.42)<.0001
    return np.asarray(removed,int),np.ones(len(ex),bool)
def run(root,out,k,dry=False):
    a,b=(asset(root,k,l)for l in range(2));u,w=(asset(root,k,l,'_Win')for l in range(2))
    assert np.array_equal(u.q,w.q)and np.max(abs(u.tri-w.tri))<.00001
    pre,mid=seat_heights(a,b,u)
    t,q,changes=openings(k,u,pre,a)
    rows=[]
    for i,(mesh,v,ws) in enumerate([(a,u,pre),(b,w,mid)]):
        p,sel,rec=join(mesh,ws)
        if k==WARD:
            # Snap the shared corner to its own measured planes. Blender
            # axis conversion had introduced a few micrometres of scatter.
            for g in mesh.groups.values():
                if len(g)==24 or g is mesh.groups[0]:
                    ids=np.unique(mesh.t[g])
                    assert abs(p[ids]-p[ids].round(4)).max()<.000015
                    p[ids]=p[ids].round(4)
        cut,xt,qu,report=clip_top(mesh,p,ws)
        sel=np.concatenate([sel,cut])
        if not i:strips=tracery(mesh,p,ws)
        else:
            xt=np.concatenate([xt,strips[0]])
            qu=np.concatenate([qu,strips[1]])
        remove,live=(ward if k==WARD else arcade)(mesh,p,sel,xt)
        sel=np.unique(np.r_[sel,remove])
        xt=xt[live];qu=qu[live]
        left=np.delete(mesh.t,sel,axis=0)
        sv=xt.reshape(-1,3)
        test=Mesh(np.vstack([p,sv]),np.vstack([left,np.arange(len(sv)).reshape(-1,3)+len(p)]))
        chk=info(test,Mesh(t,u.t));print(k,i,chk,flush=True)
        chk['special']=changes;chk['assembly']=rec;chk['trim_m2']=report
        if chk['pairs'] or chk['crossings']:
            z,(P,I,J,A,H)=inspect(test)
            for x,y,d in list(zip(I,J,A))[:7]:print('pair',x,y,round(float(d),6),box(test.tri[[x]]).round(3),box(test.tri[[y]]).round(3))
            for x in chk['first']:print('cross',x,box(test.tri[[x[1]]]).round(4))
        if not dry:
            dst=out/'edits'/k
            chk['body']=save_changes(mesh,dst,p,sel,extra=(xt,qu))
            chk['glass']=save_changes(v,dst,t,uv=q)
            print('top',chk['body']['topology'],flush=True)
        rows.append(chk)
    if not dry:save(out/'records'/(k+'.json'),rows)
if __name__=='__main__':
    import traceback
    root,out,rx=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]
    for k in (WARD,MCC):
        if re.search(rx,k):
            try:run(root,out,k,'--dry'in sys.argv)
            except Exception as e:print('ERROR',k,e,flush=True);traceback.print_exc()
