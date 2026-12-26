"""Change only proven hard-plane corner frames in the hash-pinned LOD2 bodies."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
import types
import numpy as np
from palette import repair_palette

addon = types.ModuleType('io_scene_fbx')
addon.__path__ = ['/usr/share/blender/scripts/addons_core/io_scene_fbx']
sys.modules[addon.__name__] = addon
from io_scene_fbx import parse_fbx, encode_bin

METHODS = dict(zip(b'BCZYILFDRSifdlbc', (
    'add_bool', 'add_char', 'add_int8', 'add_int16', 'add_int32', 'add_int64',
    'add_float32', 'add_float64', 'add_bytes', 'add_string', 'add_int32_array',
    'add_float32_array','add_float64_array','add_int64_array','add_bool_array','add_byte_array'
)))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def child(node, key):
    single, = [x for x in node.elems if x.id == key]
    return single


def value(node, key):
    return child(node, key).props[0]


def clone(node):
    out = encode_bin.FBXElem(node.id)
    for k, v in zip(node.props_type, node.props):
        getattr(out, METHODS[k])(v)
    out.elems = [clone(x) for x in node.elems]
    return out


def signature(node):
    return node.id, bytes(node.props_type), tuple(node.props), tuple(map(signature, node.elems))


def unit(a):
    lengths = np.linalg.norm(a,axis=-1,keepdims=True)
    assert lengths.min() > 1e-10
    return a / lengths


def patch(source, target):
    root, version = parse_fbx.parse(str(source))
    assert version == 7400
    mesh = child(child(root, b'Objects'), b'Geometry')
    verts = np.array(value(mesh,b'Vertices')).reshape(-1,3)
    faces = np.array(value(mesh,b'PolygonVertexIndex')).reshape(-1,3)
    assert np.all(faces[:,:2]>=0) and np.all(faces[:,2]<0)
    faces[:,2] = ~faces[:,2]
    tris = verts[faces]
    edges = tris[:,1:] - tris[:,:1]
    normals = unit(np.cross(edges[:,0], edges[:,1]))
    layer = child(mesh,b'LayerElementNormal')
    assert value(layer,b'MappingInformationType') == b'ByPolygonVertex'
    assert value(layer,b'ReferenceInformationType') == b'IndexToDirect'
    n = value(layer,b'Normals')
    indices = value(layer,b'NormalsIndex')
    refs = np.array(indices).reshape(-1,3)
    old = np.array(n).reshape(-1,3)[refs]
    dots = np.sum(old * normals[:,None,:],axis=2)
    # The first 36 triangles are the massing template. No later ornaments or windows.
    assert np.array_equal(np.flatnonzero(dots.min(axis=1)<.97), np.arange(36))
    z = tris[:,:,2]
    walls = np.flatnonzero((np.abs(normals[:,2])<1e-5) & (z.min(1)<.01) & (z.max(1)>10))
    gables = np.flatnonzero((np.abs(normals[:,0])>.99999) & (z.min(1)>10) &
                            (np.ptp(z,axis=1)>3.6) & (np.arange(len(tris))<36))
    slopes = np.flatnonzero((normals[:,2]>.78) & (normals[:,2]<.86) &
                            (np.abs(normals[:,0])<1e-5) & (np.arange(len(tris))<36))
    assert (len(walls),len(gables),len(slopes)) == (8,4,4), source
    selected = np.concatenate([walls,gables,slopes])
    assert max(selected)<36 and len(set(selected))==16 and dots[selected].max()<.65
    assert np.all(np.ptp(tris[slopes,:,0],axis=1)>10)
    assert np.all(np.sum(normals[walls]*tris[walls].mean(axis=1),axis=1)>1)
    assert np.all(np.sum(normals[gables]*tris[gables].mean(axis=1),axis=1)>1)
    old_count = len(n)//3
    fresh, remap = np.unique(normals[selected],axis=0,return_inverse=True)
    n.extend(fresh.ravel().tolist())
    refs[selected] = (old_count + remap).reshape(-1,1)
    indices[:] = type(indices)(indices.typecode,refs.ravel().tolist())
    # Six source variants include explicit tangent frames. UV gradients determine handedness.
    tangents = any(x.id==b'LayerElementTangent' for x in mesh.elems)
    assert tangents == (source.parent.name in ('QuadAshhurst','QuadBaird','QuadBodine','QuadBrooks','QuadButcher','QuadClassOf28'))
    if tangents:
        uv_layer = child(mesh,b'LayerElementUV')
        uv = np.array(value(uv_layer,b'UV')).reshape(-1,2)[np.array(value(uv_layer,b'UVIndex'))]
        uv = uv.reshape(-1,3,2)[selected]
        grads = np.linalg.solve(uv[:,1:]-uv[:,:1], edges[selected])
        tangent = unit(grads[:,0])
        cross = np.cross(normals[selected],tangent)
        bitangent = cross * np.sign(np.sum(cross*grads[:,1],axis=1,keepdims=True))
        assert np.allclose(np.linalg.norm(bitangent,axis=1),1)
        for role, vec in [(b'Tangent',tangent),(b'Binormal',bitangent)]:
            item = child(mesh,b'LayerElement'+role)
            assert value(item,b'MappingInformationType')==b'ByPolygonVertex'
            assert value(item,b'ReferenceInformationType')==b'Direct'
            raw = value(item,role+b's')
            view = np.array(raw).reshape(-1,3,3)
            view[selected] = vec[:,None,:]
            raw[:] = type(raw)(raw.typecode,view.ravel().tolist())
    with encode_bin.FBXElem.enable_multithreading_cm():
        payload = clone(root)
    encode_bin.write(str(target),payload,version)
    final, read_version = parse_fbx.parse(str(target))
    assert version == read_version and signature(final) == signature(root)
    return dict(walls=walls.tolist(),gables=gables.tolist(),slopes=slopes.tolist(),
                corner_count=len(selected)*3, old_min_dot=float(dots[selected].min()),
                explicit_tangents=tangents, old_sha256=digest(source), new_sha256=digest(target))


def main(root):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    records = json.loads((root/'source.json').read_text())
    (root/'after').mkdir(exist_ok=False)
    report = {}
    for family, entry in sorted(records.items()):
        src = root / 'before' / family
        dest = root / 'after' / family
        dest.mkdir()
        assert {x.name:digest(x) for x in src.iterdir()} == entry['local_files']
        palette = {}
        for f in sorted(src.iterdir()):
            if f.name.endswith('_LOD2.fbx'):
                report[family] = patch(f,dest/f.name)
            elif (family in ('QuadAshhurst','QuadBaird') and f.suffix=='.fbx'
                  and '_Win' not in f.name):
                api=(parse_fbx,encode_bin,child,value,clone,signature,digest,unit)
                palette[f.name] = repair_palette(f,dest/f.name,api)
            else:
                shutil.copyfile(f,dest/f.name)
        changed = [x.name for x in dest.iterdir() if digest(x)!=entry['local_files'][x.name]]
        assert len(changed) == 1+len(palette) and sum(x.endswith('_LOD2.fbx') for x in changed)==1
        report[family]['palette'] = palette
        report[family].update(bytes_before=sum(f.stat().st_size for f in src.iterdir()),
                              bytes_after=sum(f.stat().st_size for f in dest.iterdir()))
    assert len(report)==30
    (root/'patch.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Patched',len(report),'bodies')


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
