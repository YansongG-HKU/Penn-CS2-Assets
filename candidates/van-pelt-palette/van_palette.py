"""Narrow palette correction for two pinned Van Pelt mesh variants."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
import types
import numpy as np
from PIL import Image
import zlib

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


def sample(im, p):
    x,y = p[0]-.5, im.height-p[1]-.5
    i,j = int(x), int(y)
    s,t = x-i, y-j
    return sum(np.asarray(im.getpixel((i+u,j+v))) * w for u,v,w in
               [(0,0,(1-s)*(1-t)),(1,0,s*(1-t)),(0,1,(1-s)*t),(1,1,s*t)])


def guard(source, points):
    bounds = {}
    for png in sorted(source.parent.glob('*.png')):
        if '_LOD2_' in png.name:
            continue
        with Image.open(png) as im:
            assert im.size == (4096,4096)
            role = png.stem.split('_')[-1]
            drift = 0.
            for u,v in points:
                a,b = int(u),int(v)
                old = sample(im,(u,v))
                # Extrema on the square of interest occur on the grid cut by bilinear cell edges.
                for x in (a+.0625,a+.5,a+.5625):
                    for y in (b+.25,b+.5,b+.75):
                        drift = max(drift,float(np.max(np.abs(sample(im,(x,y))-old))))
                if role=='Normal':
                    assert im.getpixel((a,4095-b))[:3] == (128,128,255)
            assert drift < (.45 if role=='BaseColor' else 1e-5), (source,role,drift)
            bounds[role] = round(drift,6)
    assert len(bounds)==5
    return bounds


def repair_palette(source,target,expected):
    root,version = parse_fbx.parse(str(source))
    mesh = child(child(root,b'Objects'),b'Geometry')
    uv = child(mesh,b'LayerElementUV')
    assert value(uv,b'MappingInformationType')==b'ByPolygonVertex'
    assert value(uv,b'ReferenceInformationType')==b'IndexToDirect'
    raw = value(uv,b'UV')
    index = value(uv,b'UVIndex')
    idx = np.asarray(index).reshape(-1,3).copy()
    charts = np.array(raw).reshape(-1,2)[idx]
    degenerate = np.flatnonzero(np.abs(np.linalg.det(charts[:,1:]-charts[:,:1]))<1e-12)
    before = len(degenerate)
    reference = [1720.375732421875,1273.36376953125]
    degenerate = np.flatnonzero(np.all(charts*4096==reference,axis=(1,2)))
    assert len(degenerate)==expected,source
    assert not np.ptp(charts[degenerate],axis=1).any()
    points,remap = np.unique(charts[degenerate,0]*4096,axis=0,return_inverse=True)
    assert len(points)==1
    guard_report = guard(source,points)
    # A 0.5 px right triangle per swatch, with deliberate palette reuse, never leaves the source texel.
    boxes = np.floor(points[:,None,:])+np.array([[.0625,.25],[.5625,.25],[.0625,.75]])
    assert (np.floor(boxes)==np.floor(points[:,None,:])).all()
    idx[degenerate] = len(raw)//2 + remap.reshape(-1,1)*3 + np.arange(3)
    raw.extend((boxes/4096).ravel().tolist())
    index[:] = type(index)(index.typecode,idx.ravel().tolist())
    faces = np.array(value(mesh,b'PolygonVertexIndex')).reshape(-1,3)[degenerate]
    assert np.all(faces[:,2]<0)
    faces[:,2] = ~faces[:,2]
    points3 = np.array(value(mesh,b'Vertices')).reshape(-1,3)[faces]
    nl = child(mesh,b'LayerElementNormal')
    normal = np.array(value(nl,b'Normals')).reshape(-1,3)[np.asarray(value(nl,b'NormalsIndex'))]
    normal = normal.reshape(-1,3,3)[degenerate]
    x = (points3[:,1]-points3[:,0])[:,None,:]
    tangent = unit(x-normal*np.sum(normal*x,axis=2,keepdims=True))
    bitangent = unit(np.cross(normal,tangent))
    assert np.all(np.sum(bitangent * (points3[:,2]-points3[:,0])[:,None,:],axis=2)>0)
    for key, data in ((b'Tangent',tangent),(b'Binormal',bitangent)):
        layer=child(mesh,b'LayerElement'+key)
        assert value(layer,b'MappingInformationType')==b'ByPolygonVertex'
        assert value(layer,b'ReferenceInformationType')==b'Direct'
        buf=value(layer,key+b's')
        arr=np.asarray(buf).reshape(-1,3,3)
        arr[degenerate]=data
    # Override only the writer's local zlib reference. Keep the module itself untouched.
    previous = encode_bin.zlib
    encode_bin.zlib = types.SimpleNamespace(compress=lambda data,level: zlib.compress(data,9))
    with encode_bin.FBXElem.enable_multithreading_cm():
        payload=clone(root)
    encode_bin.zlib = previous
    encode_bin.write(str(target),payload,version)
    rebuilt,tag=parse_fbx.parse(str(target))
    assert tag==version and signature(rebuilt)==signature(root)
    return dict(zero_uv_before=before,repaired=len(degenerate),zero_uv_after=before-len(degenerate),
                bytes_before=source.stat().st_size,bytes_after=target.stat().st_size, max_bilinear_delta_255=guard_report,
                old_sha256=digest(source),new_sha256=digest(target))


def main(folder,out):
    if not __debug__:
        raise RuntimeError('Assertions required')
    out.mkdir(parents=True,exist_ok=False)
    dest=out/'after'/'VanPeltLibrary'
    dest.mkdir(parents=True)
    rows={}
    expected={
        'NA_VanPeltLibrary_18x6.fbx': ('8a8c2cdbac5266e39b4805ff1d1b1ab77b252e8bd3b572b2b2a00ad23846b72c',69310),
        'NA_VanPeltLibrary_18x6_LOD1.fbx': ('105659a0ae7456a8db10cc4821f6c4e1bde1837daa517f62f30f52fa387e166a',34654)
    }
    manifest=json.loads(Path(__file__).with_name('source.json').read_text())
    assert {p.name:digest(p) for p in folder.iterdir()}==manifest
    for f in sorted(folder.iterdir()):
        dst=dest/f.name
        if f.name in expected:
            h,count=expected[f.name]
            assert digest(f)==h
            rows[f.name]=repair_palette(f,dst,count)
        else:
            shutil.copyfile(f,dst)
            assert digest(dst)==digest(f)
    assert set(rows)==set(expected)
    (out/'patch.json').write_text(json.dumps(rows,indent=2)+'\n')
    print(rows)


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
