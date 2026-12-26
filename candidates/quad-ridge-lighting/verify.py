"""Run inside Blender. Verify effective files and save world-space geometry for view comparisons."""
import sys
import json
import hashlib
from pathlib import Path
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def rows(items,key,n=3,dtype=np.float32):
    data = np.empty((len(items),n),dtype=dtype)
    items.foreach_get(key,data.ravel())
    return data.astype(int if dtype == np.int32 else float)


def read(f, body=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert 'FINISHED' in bpy.ops.import_scene.fbx(filepath=str(f), use_image_search=False,
                                                 use_custom_normals=True)
    obj, = [ob for ob in bpy.context.scene.objects if ob.type == 'MESH']
    matrix = np.asarray(obj.matrix_world)
    assert np.allclose(matrix,np.eye(4),atol=2e-5), (f,matrix)
    mesh = obj.data
    assert len(mesh.materials)==int(body), (f,len(mesh.materials))
    maps = []
    for image in bpy.data.images:
        if image.filepath:
            path = Path(bpy.path.abspath(image.filepath)).resolve()
            assert path.parent==f.parent and path.is_file() and min(image.size)>0, (f,path)
            maps.append(path.name)
    assert len(maps)==(3 if body else 0), (f,maps)
    coords = rows(mesh.vertices,'co')@matrix[:3,:3].T + matrix[:3,3]
    faces = rows(mesh.polygons,'vertices',3,np.int32)
    points = coords[faces]
    uv = rows(mesh.uv_layers.active.data,'uv',2).reshape(-1,3,2)
    normals = rows(mesh.corner_normals,'vector').reshape(-1,3,3)@matrix[:3,:3].T
    assert np.all(np.isfinite(points)) and np.all(np.isfinite(normals)) and np.all(np.isfinite(uv))
    assert uv.min()>=0 and uv.max()<=1
    geo = np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
    sizes = np.linalg.norm(geo,axis=1)
    assert sizes.min()>1e-10, (f,sizes.min())
    geo /= sizes[:,None]
    areas = np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))
    result = dict(triangles=len(points),zero_uv=int(np.sum(areas<1e-12)),maps=sorted(maps),
                  zmin=float(points[:,:,2].min()),zmax=float(points[:,:,2].max()))
    return dict(t=points,n=normals,uv=uv,face=geo),result


def tree(obj):
    p = obj['t']
    return BVHTree.FromPolygons(p.reshape(-1,3).tolist(),np.arange(len(p)*3).reshape(-1,3).tolist(),
                                all_triangles=True)


def hit(bvh,start,direction):
    p,normal,face,distance = bvh.ray_cast(start,direction)
    assert p is not None, (start,direction)
    return np.asarray(p),np.asarray(normal),face


def centers(obj):
    pts = obj['t']
    top = pts[:,:,2].max()
    caps = pts[(pts[:,:,2].min(1)>top-.001)&(obj['face'][:,2]>.99)]
    xs = sorted(round(float(x),4) for x in np.unique(caps[:,:,0]))
    assert len(xs) in (2,4,6)
    result = []
    for left,right in zip(xs[::2],xs[1::2]):
        assert abs(right-left-2.1)<.001
        result.append((left+right)/2)
    assert abs(caps[:,:,1].max()-.75)<.001 and abs(caps[:,:,1].min()+.75)<.001
    return np.array(result),top


def compare(models,patch):
    near,mid,old,new = models
    assert all(np.array_equal(old[k],new[k]) for k in ('t','uv','face'))
    idx = np.asarray(patch['slopes']+patch['walls']+patch['gables'])
    unchanged = np.setdiff1d(np.arange(len(old['t'])),idx)
    err = np.linalg.norm(old['n'][unchanged]-new['n'][unchanged],axis=2).max()
    assert err<.0002
    olddot,newdot = [np.sum(m['face'][idx,None,:]*m['n'][idx],axis=2) for m in (old,new)]
    assert olddot.max()<.66 and newdot.min()>.99999
    trees = [tree(obj) for obj in models]
    xs,top = centers(near)
    for model in models[1:]:
        x2,h2 = centers(model)
        assert np.allclose(xs,x2,atol=.0002) and abs(h2-top)<.0002
    cap_error = 0.
    for x in xs:
        for dx in np.linspace(-.9,.9,5):
            for dy in np.linspace(-.62,.62,5):
                for bvh in trees:
                    p,n,_ = hit(bvh,(x+dx,dy,top+3),(0,0,-1))
                    assert n[2]>.999
                    cap_error = max(cap_error,abs(p[2]-top))
    assert cap_error<.0001
    # Side hits on exposed shafts and downward hits on adjacent roof slopes.
    shaft_error = 0.
    cover = []
    for x in xs:
        for sign in (-1,1):
            for bvh, model in zip(trees,models):
                for z in [top-1,top-2.3]:
                    p,n,_ = hit(bvh,(x,sign*4,z),(0,-sign,0))
                    assert n[1]*sign>.999
                    shaft_error=max(shaft_error,abs(p[1]-sign*.6))
                q,n,_ = hit(bvh,(x,sign*.64,top-.6),(0,0,-1))
                assert .77<n[2]<.86, (q,n)
                pts=model['t'].reshape(-1,3)
                base=pts[(np.abs(np.abs(pts[:,0]-x)-.9)<.0002)&
                         (np.abs(np.abs(pts[:,1])-.6)<.0002)]
                assert len(base)>0 and q[2]>base[:,2].min()
                cover.append(q[2]-base[:,2].min())
    assert shaft_error<.0002
    # Matched exterior rays across all versions. Near/mid must agree with the chosen hard plane.
    checks = {}
    for label in ('slopes','walls','gables'):
        accepted = {i:0 for i in patch[label]}
        dots = []
        for i in patch[label]:
            tri = old['t'][i]
            n = old['face'][i]
            for u in np.arange(1,10)/10:
                for v in np.arange(1,10)/10:
                    if u+v>.91:
                        continue
                    origin = tri[0]*u + tri[1]*v + tri[2]*(1-u-v)
                    hits = [hit(bvh,origin+4*n,-n) for bvh in trees]
                    if hits[2][2]!=i or hits[3][2]!=i:
                        continue
                    if any(h[1]@n<.99995 or np.linalg.norm(h[0]-origin)>.12 for h in hits[:2]):
                        continue
                    if any((models[j]['n'][h[2]]@n).min()<.9999 for j,h in enumerate(hits[:2])):
                        continue
                    accepted[i]+=1
                    for m in (old,new):
                        vn=np.array([u,v,1-u-v])@m['n'][i]
                        dots.append(float((vn@n)/np.linalg.norm(vn)))
        pairs=np.asarray(dots).reshape(-1,2)
        print(label,accepted,flush=True)
        assert min(accepted.values())>0 and pairs[:,1].min()>.99999
        checks[label]=dict(matched=len(pairs),min_hits_per_face=min(accepted.values()),
                           old_mean_dot=float(pairs[:,0].mean()),new_min_dot=float(pairs[:,1].min()))
    return dict(centers_m=xs.tolist(),top_m=float(top),cap_hits=25*len(xs)*4,
                cap_max_error_m=float(cap_error),shaft_max_error_m=float(shaft_error),
                shaft_min_below_roof_m=float(min(cover)),unchanged_normal_error=float(err),
                before_min_dot=float(olddot.min()),after_min_dot=float(newdot.min()),sampled=checks)


def main(root):
    assert __debug__
    source=json.loads((root/'source.json').read_text())
    changes=json.loads((root/'patch.json').read_text())
    cache=root/'readback'
    cache.mkdir(exist_ok=True)
    result={}
    for family, record in sorted(changes.items()):
        print('CHECK',family,flush=True)
        out=root/'after'/family
        olddir=root/'before'/family
        names=source[family]['local_files']
        assert {p.name:sha(p) for p in olddir.iterdir()}==names
        far,=out.glob('*_LOD2.fbx')
        expected={**names,far.name:record['new_sha256']}
        expected.update({f:r['new_sha256'] for f,r in record['palette'].items()})
        assert {p.name:sha(p) for p in out.iterdir()}==expected
        prefix=far.name[:-9]
        objs=[]
        report={}
        for suffix in ('','_LOD1','_LOD2'):
            path=out/(prefix+suffix+'.fbx')
            scene,report[path.name]=read(path)
            if path.name in record['palette']:
                original,before=read(olddir/path.name)
                assert all(np.array_equal(scene[k],original[k]) for k in ('t','n','face'))
                uv=original['uv']
                collapsed=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))<1e-12
                assert np.array_equal(scene['uv'][~collapsed],uv[~collapsed])
                assert np.array_equal(np.floor(scene['uv']*2048),np.floor(uv*2048))
                assert before['zero_uv']==record['palette'][path.name]['zero_uv_before']
                for tag,model in zip(('before','after'),(original,scene)):
                    np.savez(cache/(path.stem+'-'+tag+'.npz'),**model)
            objs.append(scene)
            win=out/(prefix+suffix+'_Win.fbx')
            _,report[win.name]=read(win,False)
        old,report['before_LOD2']=read(olddir/far.name)
        objs.insert(2,old)
        assert all(r['zero_uv']==0 for r in report.values())
        comp=compare(objs,record)
        for tag,obj in zip(('before','after'),objs[2:]):
            np.savez(cache/(family+'-'+tag+'.npz'),**obj)
        result[family]={'fbx':report,'verification':comp}
        (root/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Verified',len(result),'in Blender',bpy.app.version_string)


if __name__=='__main__':
    main(Path(sys.argv[sys.argv.index('--')+1]).resolve())
