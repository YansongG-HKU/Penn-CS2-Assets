"""Run inside Blender. Verify effective files and save world-space geometry for view comparisons."""
import sys
import json
import hashlib
from pathlib import Path
import numpy as np
import bpy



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
    assert np.allclose(matrix[:3,:3].T@matrix[:3,:3],np.eye(3),atol=2e-5), (f,matrix)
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



def main(source,root):
    assert __debug__
    dest=root/'after'/'VanPeltLibrary'
    patch=json.loads((root/'patch.json').read_text())
    manifest=json.loads(Path(__file__).with_name('source.json').read_text())
    assert {p.name:sha(p) for p in source.iterdir()}==manifest
    expected={**manifest,**{n:d['new_sha256'] for n,d in patch.items()}}
    assert {p.name:sha(p) for p in dest.iterdir()}==expected
    cache=root/'readback'
    cache.mkdir(exist_ok=True)
    results={}
    for n,info in sorted(patch.items()):
        before,original=read(source/n)
        after,candidate=read(dest/n)
        assert all(np.array_equal(before[k],after[k]) for k in ('t','n','face'))
        uv=before['uv']
        changed=np.all(uv*4096==[1720.375732421875,1273.36376953125],axis=(1,2))
        assert changed.sum()==info['repaired']
        assert original['zero_uv']==info['zero_uv_before']
        assert candidate['zero_uv']==info['zero_uv_after']
        assert np.array_equal(after['uv'][~changed],uv[~changed])
        assert np.array_equal(np.floor(after['uv']*4096),np.floor(uv*4096))
        assert original['maps']==candidate['maps']
        for tag,model in zip(('before','after'),(before,after)):
            np.savez(cache/(Path(n).stem+'-'+tag+'.npz'),**model)
        results[n]=dict(before=original,after=candidate)
    (root/'verified.json').write_text(json.dumps(results,indent=2)+'\n')
    print(results)


if __name__=='__main__':
    a,b=sys.argv[sys.argv.index('--')+1:]
    main(Path(a).resolve(),Path(b).resolve())
