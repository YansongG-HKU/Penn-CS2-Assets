"""Penn Quad • align window assemblies to their actual supporting planes.
Uniform rectangular blocks only. Excludes the tower, Ward and the arched wing."""
from quad_panels import *
from quad_cuts import clip_top
from glass_metrics import measure
from surface import tangent_basis,update_edges,indexed,ids_array,tangent_data,replace,write,field,normals
from fbx_helpers import digest
from section_targets import pane_check
from room_clearance import slab
from support_scan import tags
from plate_rays import inspect
def rects(k):return k.startswith('Penn/Quad')and k.split('Quad')[-1]not in ('McClelland','Ward','MemorialTower')
def save_changes(m,dst,points,cut=(),uv=None,extra=None):
    # Preserve vertex and loop indices throughout, except at removed cards.
    g=m.g;old=m.t
    used=np.ones(len(old),bool);used[list(cut)]=False
    where=np.flatnonzero(used)
    v,t=np.unique(old[used],return_inverse=True)
    t=t.reshape(-1,3)
    q=m.q if uv is None else uv
    raw=points@m.inv
    before=m.raw[old];after=raw[old]
    orig=normal(before);post=normal(after)
    deviation=abs(np.sum(orig*post,axis=1)-1.)
    assert deviation.max()<.0001,(m.name,deviation.max(),deviation.argmax())
    keep=used&((abs(after-before)>1e-8).any((1,2))|(abs(q-m.q)>1.e-9).any((1,2)))
    n=normals(g)
    newn=n.copy()
    change=keep&(deviation>1.e-8)
    if change.any():newn[change]=flat(after[change])
    if tangent_data(g):
        if keep.any():
            tangents=tangent_basis(after[keep],q[keep],newn[keep])
            for (name,x),y in zip(tangent_data(g),tangents):
                x[keep]=y
                replace(g,name,x[used])
        elif not used.all():
            for name,x in tangent_data(g):replace(g,name,x[used])
    replace(g,'Vertices',raw[v])
    if not used.all():
        if any(c.id==b'LayerElementSmoothing'for c in g.elems):
            key='LayerElementSmoothing/Smoothing'
            replace(g,key,field(g,key,1).ravel()[used])
        a=t.copy();a[:,2]=~a[:,2]
        replace(g,'PolygonVertexIndex',a);update_edges(g,t)
    if not used.all()or change.any():indexed(g,'LayerElementNormal/Normals','LayerElementNormal/NormalsIndex',newn[used])
    if not used.all()or uv is not None:indexed(g,'LayerElementUV/UV','LayerElementUV/UVIndex',q[used])
    before_top=topology(m.p,old,1.e-5)
    after_top=topology(points[v],t,1.e-5)
    assert not unsafe(q[used]).any(),m.name
    assert np.array_equal(ids_array(g),t)
    assert np.array_equal(field(g,'Vertices',3)[t],after[used])
    if extra is not None:
        add,uv2=extra
        n2=flat(add)@m.inv
        raw2=add@m.inv
        assert not unsafe(uv2).any()
        for (name,data),b in zip(tangent_data(g),tangent_basis(raw2,uv2,n2)):
            replace(g,name,np.concatenate([data,b]))
        if any(c.id==b'LayerElementSmoothing'for c in g.elems):
            key='LayerElementSmoothing/Smoothing'
            replace(g,key,np.r_[field(g,key,1).ravel(),np.zeros(len(add),'i4')])
        verts=field(g,'Vertices',3);ix=ids_array(g)
        # Retain seams between co-located independent muntins.
        count=len(add)//2
        gkey=np.c_[np.repeat(np.arange(count),6),np.rint(raw2.reshape(-1,3)*1e6).astype('i8')]
        _,iv,jv=np.unique(gkey,axis=0,return_index=True,return_inverse=True)
        assert len(iv)==count*4
        allp=np.vstack([verts,raw2.reshape(-1,3)[iv]])
        t=np.vstack([ix,len(verts)+jv.reshape(-1,3)])
        assert np.max(abs(allp[t[-len(add):]]-raw2))<1.e-6
        replace(g,'Vertices',allp)
        a=t.copy();a[:,2]=~a[:,2]
        replace(g,'PolygonVertexIndex',a);update_edges(g,t)
        indexed(g,'LayerElementNormal/Normals','LayerElementNormal/NormalsIndex',np.concatenate([newn[used],n2]))
        indexed(g,'LayerElementUV/UV','LayerElementUV/UVIndex',np.concatenate([q[used],uv2]))
        after_top=topology(allp,t,1.e-5)
    dst.mkdir(parents=True,exist_ok=True)
    p=dst/m.name;assert not p.exists()
    write(m.root,m.version,p)
    return dict(old=len(old),new=len(t),touch=int(keep.sum()),removed=int((~used).sum()),topology_before=before_top,topology=after_top,
        old_sha=digest(m.f),new_sha=digest(p),bytes=p.stat().st_size-m.f.stat().st_size)
def prepare(m,v,full=True):
    ws=seats(v)
    info=bind(m,v,ws,full)
    assert not info['missing'] and not info['unbound'],(m.name,info)
    top=dormers(m,ws)
    assert all('surface'in w for w in ws if abs(w['low']-14.6)<.001)
    for w in ws:
        assert len(w['bars'])==(3 if full else 1) and len(w['rail'])==int(full)
        assert all(len(w[k])==1 for k in ('lintel','sill','cap'))
    return ws
def seat_heights(a,b,u):
    near=prepare(a,u,True)
    mid=prepare(b,u,False)
    wall=box(a.tri[a.groups[0]])
    assert np.allclose(wall[2::3],[0.,14.3],atol=1.e-4)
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
def panes(v,ws):
    p=v.p.copy();q=v.q.copy()
    for w in ws:
        g=w['g'];i=np.unique(v.t[g])
        assert len(i)==4
        p[i]+=w['N']*w['shift']
        if w['lift']>.0001:
            sel=i[p[i,2]<w['low']+.0001]
            assert len(sel)==2
            p[sel,2]+=w['lift']
            # Preserve the affine mapping on the retained aperture.
            work=v.tri[g][:,:,[w['s'],2]]
            matrix=np.linalg.solve(work[:,1:]-work[:,:1],q[g,1:]-q[g,:1])
            q[g]+=np.matmul((p[v.t[g]]-v.tri[g])[:,:,[w['s'],2]],matrix)
    assert np.array_equal(np.floor(5*q),np.floor(5*v.q))
    assert np.array_equal(np.floor(5*q.astype('f2').astype('f8')),np.floor(5*q))
    assert not unsafe(q).any()
    for prec in ('f4','f2'):
        h=measure(q.astype(prec).astype('f8'))
        assert not h['small']and not h['intersections'],(v.name,h)
    return p,q
def join(m,ws,exclude=()):
    p=m.p.copy();done=set();remove=[]
    records=Counter()
    def ids(i):
        assert i not in done,(m.name,i)
        done.add(i);return np.unique(m.t[m.groups[i]])
    for w in ws:
        lift=w['lift'];z=w['low'];axis=w['ax'];s=w['sign'];normal_axis=w['N']
        for tag in ['frame','bars','rail','sill','lintel','cap']:
            for j in w[tag]:
                t=ids(j);loc=m.p[t].copy()
                if tag in ('rail','bars'):
                    u=loc[:,axis]*s
                    assert abs(u.min()-w['d']+.01)<.0001
                    # Stops sit behind the visible front of each muntin.
                    # Separate the central mullion and rail at the crossing.
                    is_side=np.ptp(loc[:,w['s']])<.08
                    delta=.005 if tag=='rail'else (.004 if is_side else .002)
                    back=u<w['d']
                    loc[back,axis]=s*(w['d']+delta)
                    if tag=='rail':loc[~back,axis]-=s*.005
                if lift and tag in ('frame','bars','sill'):
                    low=loc[:,2]<z+.003
                    loc[low,2]+=lift
                loc+=w['shift']*normal_axis
                p[t]=loc;records[tag]+=1
        if 'core'in w:
            v=ids(w['core']);mask=v[p[v,axis]*s>w['core_d']-.001]
            assert len(mask)==4
            p[mask,axis]=s*(w['d']-.018)
            records['dormers']+=1
    wall=box(m.tri[m.groups[0]])
    for j,g in m.groups.items():
        if j in done or g[0]in exclude:continue
        h=box(m.tri[g])
        if len(g)==2:
            # Only remove the old add-on backings, no authored masonry.
            assert abs(h[5]-h[2]-1.7)<.001 or abs(h[5]-h[2]-1.8)<.001,(m.name,h)
            remove.extend(g);records['retired_card']+=1
        elif len(g)==12 and abs(h[2])<.0001 and .18<h[5]<.61 and abs(h[4]-wall[1])<.0001:
            # Snap the rear of the flight at the shared foundation plane.
            u=ids(j);p[u[abs(p[u,1]-wall[1])<.0001],1]=wall[1]
        elif abs(h[0])<1.91 and h[3]<1.91 and h[2]>.598 and h[5]<4.21 and h[4]<wall[1]-.1199 and h[1]>wall[1]-.73:
            v=ids(j)
            p[v,1]+=.12
            records['entry']+=1
    return p,np.array(remove,dtype=int),dict(records)
def info(mesh,v):
    h=tags(mesh.tri,[.001])[0]
    freestanding=len(set(h)-set(h[mesh.tri[:,:,2].min(1)<.01]))
    p=inspect(mesh)[0]
    cross=slab(mesh,v)
    return dict(detached=freestanding,pairs=p['incidences'],exposed=p['centers_exposed'],
       crossings=len(cross),samples=pane_check(mesh,v,13),first=cross[:2])
def tracery(m,p,ws):
    # Carry only the three outward strips missing from the middle mesh.
    # Their donors share the very same texture files.
    choose=[]
    for w in ws:
        for i in w['bars']+w['rail']:
            g=m.groups[i]
            if i in w['bars'] and np.ptp(p[m.t[g],w['s']])>.08:continue
            h=g[normal(p[m.t[g]])@w['N']>.999]
            assert len(h)==2
            choose.extend(h)
    return (p[m.t[choose]],m.q[choose])
def run(root,out,k,dry=False):
    assert rects(k),k
    a,b=(asset(root,k,l)for l in range(2))
    u=asset(root,k,0,'_Win');w=midpane=asset(root,k,1,'_Win')
    assert np.array_equal(u.t,w.t)and np.array_equal(u.q,w.q)and abs(u.p-w.p).max()<1.e-4
    pre,mid=seat_heights(a,b,u)
    drop=[];body=[[],[]]
    if k=='Penn/QuadFitler':
        # One complete glazed bay overlays all six door panels and the
        # opening of the centred portal. Retain the uninterrupted stair,
        # door leaf, keystone of the door surround and its landing.
        for mesh,ws,cut in [(a,pre,body[0]),(b,mid,body[1])]:
            w,=[s for s in ws if s['ax']==1 and s['sign']<0 and s['low']<1.3 and s['x']>-.91 and s['X']<1.01]
            assert abs(w['x']+.9)<.0001 and abs(w['X']-1)<.0001
            if not drop:drop=list(w['g'])
            assert drop==list(w['g'])
            for name in ('frame','bars','rail','sill','lintel','cap'):
                for idx in w[name]:
                    cut.extend(mesh.groups[idx])
            ws.pop(next(r for r,s in enumerate(ws)if s is w))
    t,q=panes(u,pre);rows=[]
    for i,(mesh,v,ws) in enumerate([(a,u,pre),(b,midpane,mid)]):
        p,sel,record=join(mesh,ws,set(body[i]))
        if drop:record['retired_central_window_over_portal']=1
        cut,xt,qu,report=clip_top(mesh,p,ws)
        sel=np.concatenate([sel,cut,np.asarray(body[i],dtype=int)])
        left=np.delete(mesh.t,sel,axis=0)
        if i==0:strips=tracery(mesh,p,ws)
        else:
            xt=np.concatenate([xt,strips[0]])
            qu=np.concatenate([qu,strips[1]])
            record['muntin_strips']=len(strips[0])//2
        sv=xt.reshape(-1,3)
        r=info(Mesh(np.vstack([p,sv]),np.vstack([left,np.arange(len(sv)).reshape(-1,3)+len(p)])),Mesh(t,np.delete(u.t,drop,axis=0)))
        r['removed_same_plane_or_buried_m2']=report
        if not dry:
            dst=out/'edits'/k
            r['body']=save_changes(mesh,dst,p,sel,extra=(xt,qu));r['pane']=save_changes(v,dst,t,cut=drop,uv=q)
        r['actions']=record
        print(k,i,record,r['detached'],r['pairs'],r['exposed'],r['crossings'],r['samples']['backing_distance_m_p0_p50_p100'],r['first'][:1],flush=True)
        rows.append(r)
    if not dry:save(out/'records'/(k+'.json'),rows)
if __name__=='__main__':
    import traceback
    root,out,rx=Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]
    for k in j(root/'index.json'):
        if rects(k)and re.search(rx,k):
            try:run(root,out,k,'--dry'in sys.argv)
            except Exception as e:
                print('ERROR',k,str(e)[:167],flush=True);traceback.print_exc()
