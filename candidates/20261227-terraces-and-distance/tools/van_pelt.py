"""Reconnect Van Pelt's orphaned window/door frames using the existing LOD0 and LOD1 wall sections."""
from pathlib import Path
import numpy as np,sys
from shell_parts import *
from replace_mesh import axes_for,rewrite
from fbx_helpers import parse_fbx,digest,field,node,replace,write
from window_match import data,support,measures,views
from review import j,save
from rays import Mesh
K='Penn/VanPeltLibrary'
def profile(z,axis):
    return [66.50,15.80][axis] if z<5. else [66.80,16.][axis] if z>22. else [68.,17.][axis]
def wall(vert,z,side):
    axis=0 if abs(vert[0])>67.8 else 1
    direction=np.sign(vert[axis]-axis)
    return axis,direction*(profile(z,axis)-[68.21,17.21][axis]+.018)
def remap_windows(w):
    v=w.p.copy()
    for g in components(w.p,w.t,1.e-4):
        ids=np.unique(w.t[g]);p=v[ids];c=p.mean(0)
        if abs(c[1]+16.26)<.002:
            v[ids,1]-=2.258
        else:
            axis,step=wall(c,c[2],True)
            assert abs(abs(c[axis]-axis)-[68.21,17.21][axis])<.001,c
            v[ids,axis]+=step
    return v
def remap_body(m,l):
    v=m.p.copy();assigned=np.zeros(len(v),bool)
    first=[48654,31374][l];last=[48858,31494][l]
    counts={}
    for g in components(m.p,m.t,.0001):
        ids=np.unique(m.t[g])
        assert not assigned[ids].any()
        assigned[ids]=True
        k=g[0];p=v[ids];c=p.mean(0)
        if k in (984,990):
            # The longitudinal wall stops at the outside face of each last pier.
            # Close the exposed two vertical return slots at both ends. Only move
            # the inside edge of the wall cap. Maintain exterior x and y planes.
            select=ids[abs(abs(p[:,0])-67.5)<.0001]
            assert len(select)>0
            v[select,0]=-67.35 if k==984 else 65.35
        elif 1134<=k<first:
            axis,step=wall(c,c[2],False)
            assert np.ptp(p[:,axis])<.4 and abs(abs(c[axis]-axis)-[68.21,17.21][axis])<.21,(k,c)
            v[ids,axis]+=step
            key=('base' if c[2]<5 else 'attic' if c[2]>22 else 'main')+('_x' if axis==0 else '_y')
            counts[key]=counts.get(key,0)+1
        elif first<k<last:
            assert np.min(p[:,1])>=-16.81 and p[:,1].max()<=-16.199
            v[ids,1]-=2.258
            counts['entry']=counts.get('entry',0)+1
    assert assigned.all()
    return v,counts
def far(m):
    d=pieces((m.p,m.t));assert sorted(d)==[0,6,15]
    def belt(a,b,z):return footprint_ring([[-a,1-b],[a,1-b],[a,1+b],[-a,1+b]],z)
    shell=solid([belt(*spec) for spec in [(68.2,17.2,0),(68.2,17.2,.6),(66.5,15.8,.6),(66.5,15.8,4.8),(68,17,4.8),
        (68,17,22),(66.8,16,22),(66.8,16,26.5),(67.2,16.4,26.5),(67.2,16.4,28),(67.,16.,28),(67.,16.,28.4)]])
    block=box([-6,-18.5,0],[6,-15.8,5])
    return combine([d[0],boolean([shell,block])])
def just_positions(root,edit,name,v):
    src=root/'staged'/K/name;cached=root/'cache'/K/(name+'.npz')
    orig=np.load(cached);base=orig['p'].astype('f8')
    obj,version=parse_fbx.parse(str(src));g=node(obj,'Objects/Geometry')
    raw=field(g,'Vertices',3);rot=axes_for(raw,base)
    delta=v-base
    # All moved groups are translations or axis-parallel side-wall rectangles.
    moved=raw+delta@rot.T
    t=orig['t']
    cos=(normal(base[t])*normal((moved@rot)[t])).sum(1)
    assert cos.min()>.99999,float(cos.min())
    replace(g,'Vertices',moved);dst=edit/'edits'/K/name
    dst.parent.mkdir(exist_ok=True,parents=True)
    write(obj,version,dst)
    return dict(before=digest(src),after=digest(dst),vertices=int((np.linalg.norm(delta,axis=1)>1.e-5).sum()),max_m=float(np.linalg.norm(delta,axis=1).max()))
def run(root,out,edit):
    row=j(root/'index.json')[K];base=row['base'];results={}
    geo=[]
    for l in [0,1,2]:
        b,w=data(root/'cache',K,base,l)
        nm=base+('','_LOD1','_LOD2')[l]
        if l<2:
            v,counts=remap_body(b,l);m=(v,b.t)
            v1=remap_windows(w)
            w1=Mesh(v1,w.t);w1.uv=w.uv
            body_info=just_positions(root,edit,nm+'.fbx',v)
            win_info=just_positions(root,edit,nm+'_Win.fbx',v1)
        else:
            m=far(b);counts={};body_info=topology(*m)
            write_geo(m,out/(K+'.npz'))
            win_info=rewrite(root/'staged'/K/(nm+'_Win.fbx'),root/'cache'/K/(nm+'_Win.fbx.npz'),
                edit/'edits'/K/(nm+'_Win.fbx'),w1.p,w1.t,w1.uv)
        actual=Mesh(*m)
        sup=support(w1,actual)
        print(l,len(m[1]),counts,sup,flush=True)
        geo.append((actual,w1))
        results[str(l)]=dict(groups=counts,body=body_info,windows=win_info,support=sup,topology=topology(*m))
    results['visible']=views(geo,768);print(results['visible'],flush=True)
    save(out/(K+'.json'),results)
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
