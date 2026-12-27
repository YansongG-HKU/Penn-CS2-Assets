"""Checks from the imported files only. Coordinates are in model metres."""
import json,sys
from pathlib import Path
import numpy as np
from rays import Mesh
from components import topology, components
K='Penn/HillCollegeHouse'
def j(f):return json.loads(f.read_text())
def span(a):
    return np.array([np.min(a),np.max(a)]).round(6).tolist()
def probe(a,points,axis,direction,expected):
    p=np.array(points,dtype='f8')
    v=np.zeros_like(p);v[:,axis]=direction
    idx,d,_=a.cast(p,v)
    assert (idx>=0).all(),np.where(idx<0)
    y=p[:,axis]+direction*d
    err=abs(y-expected)
    assert err.max()<.00003,(y[err.argmax()],err.max(),p[err.argmax()])
    return dict(n=len(idx),interval_m=span(y),max_abs_error_m=round(float(err.max()),7))
def survey(a,level,origins,result):
    terrain=[[x,y,2.6] for x in np.linspace(-2.445,2.445,17) for y in np.r_[np.linspace(-23.98,-18.48,111),-22.2005,-22.1995,-18.6005,-18.5995]]
    cuts=[[x,y,2.6] for x in [-33.,-9.,-3.,-2.655,2.655,3.,9.,33.] for y in np.linspace(-22.195,-18.605,15)]
    entry=[[x,-18.8,z] for x in [-1.62,-.88,.88,1.62] for z in [.017,.5,1.5,2.7]]
    posts=[[*p,25.] for p in origins]
    slab=[[x,y,25.] for x in [-33,-29,-14,0,14,29,33] for y in [-14.,14.]]+[[x,y,25.] for x in [-33.,33.] for y in [-7.,0,7.]]
    atrium=[[x,y,25.] for x in np.arange(-26,27,2) for y in np.arange(-8,9,2)]
    item=dict(bridge_and_banks=probe(a,terrain,2,-1,0.),trough=probe(a,cuts,2,-1,-.62),
        solid_door=probe(a,entry,1,1,-18.402),deck=probe(a,atrium,2,-1,3.6),roof=probe(a,slab,2,-1,22.95),
        points=int(len(posts)),highest_m=round(float(a.p[:,2].max()),6))
    tip=a.p[a.p[:,2]>23.94]
    delta=np.linalg.norm((tip[None,:,:2]-origins[:,None,:]),axis=2)
    assert (np.sum(delta<.087,axis=1)==(1 if level==2 else 4)).all()
    assert np.max(abs(tip[:,2]-23.95))<.00001
    item['tip_samples_z_m']=span(tip[:,2])
    item['metal_roof_support']=probe(a,[[x+.17,y+.17,24.2] for x,y in origins],2,-1,22.95)
    item['topology']=topology(a.p,a.t,1e-5)
    if level==2:
        idx=result['shell_start'];length=result['shell_triangles']
        t=a.t[idx:idx+length]
        item['roof_shell_topology']=topology(a.p,t,1e-5)
        assert not any(item['roof_shell_topology'].values())
        assert len(a.t)<=500
        # Open edges only where the stake enters the slab and rail enters its beam.
        p=a.p[a.t];ed=np.stack([p,np.roll(p,-1,axis=1)],2).reshape(-1,2,3)
        edgekeys=np.rint(ed*1.e5).astype('i8')
        swap=np.lexsort((edgekeys[:,:,2],edgekeys[:,:,1],edgekeys[:,:,0]))[:,0].astype(bool)
        edgekeys[swap]=edgekeys[swap,::-1]
        _,ids,count=np.unique(edgekeys,axis=0,return_index=True,return_counts=True)
        opened=ed[ids[count==1]]
        assert len(opened)==210
        for z,expected in [(22.94,186),(.983,24)]:
            selected=opened[np.max(abs(opened[:,:,2]-z),axis=1)<.00006]
            assert len(selected)==expected,(len(selected),expected)
            item.setdefault('buried_edges_by_z',{})[str(z)]=len(selected)
        assert len(opened)==item['topology']['open_edges']
    return item
def main(root,baseline):
    v=j(root/'index.json')[K];nm=v['base']
    log=j(root/'cache'/K/'reopen.json');old=j(baseline/'cache'/K/'reopen.json')
    result=j(root/'changes.json')['body'][nm+'_LOD2.fbx']['details']
    for k,m in log.items():
        assert m['sha']==v['final'][k] and m['units_cm']==100 and not any(m[x] for x in ('bad_uv','uv_1e12','uv_half_zero','zero'))
        assert m['images']==old[k]['images'] and m['objects'][0][2]==[1.0,1.0,1.0]
        if k.endswith('_Win.fbx'):assert m['sha']==old[k]['sha']
    levels=[]
    for i,s in enumerate(['','_LOD1','_LOD2']):
        a=Mesh.read(root/'cache'/K/(nm+s+'.fbx.npz'))
        if i==0:
            origins=[]
            for g in components(a.p,a.t):
                if a.tri[g,:,2].max()>23.9:origins.append((a.tri[g,:,:2].min((0,1))+a.tri[g,:,:2].max((0,1)))*.5)
            origins=np.array(origins);assert len(origins)==62
        levels.append(survey(a,i,origins,result))
    (root/'readback.json').write_text(json.dumps(dict(units='model metres',levels=levels,source='Blender FBX import'),indent=1)+'\n')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
