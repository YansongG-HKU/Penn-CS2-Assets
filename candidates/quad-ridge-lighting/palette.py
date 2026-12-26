"""Preserve nearest palette samples and bound full-resolution bilinear drift on two variants."""
from pathlib import Path
import numpy as np
from PIL import Image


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
            assert im.size == (2048,2048)
            role = png.stem.split('_')[-1]
            drift = 0.
            for u,v in points:
                a,b = int(u),int(v)
                old = sample(im,(u,v))
                # Extrema on the square of interest occur on the grid cut by bilinear cell edges.
                for x in (a+.2,a+.5,a+.8):
                    for y in (b+.2,b+.5,b+.8):
                        drift = max(drift,float(np.max(np.abs(sample(im,(x,y))-old))))
                if role=='Normal':
                    assert im.getpixel((a,2047-b))[:3] == (128,128,255)
            assert drift < (4 if role=='BaseColor' else 1e-5), (source,role,drift)
            bounds[role] = round(drift,6)
    assert len(bounds)==5
    return bounds


def repair_palette(source,target,api):
    parse_fbx,encode_bin,child,value,clone,signature,digest,unit = api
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
    assert len(degenerate) in (6270,3558,5682,3222)
    assert not np.ptp(charts[degenerate],axis=1).any()
    points,remap = np.unique(charts[degenerate,0]*2048,axis=0,return_inverse=True)
    assert len(points)==2
    guard_report = guard(source,points)
    # A 0.6 px right triangle per swatch, with deliberate palette reuse, never leaves the source texel.
    boxes = np.floor(points[:,None,:])+np.array([[.2,.2],[.8,.2],[.2,.8]])
    assert (np.floor(boxes)==np.floor(points[:,None,:])).all()
    idx[degenerate] = len(raw)//2 + remap.reshape(-1,1)*3 + np.arange(3)
    raw.extend((boxes/2048).ravel().tolist())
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
    with encode_bin.FBXElem.enable_multithreading_cm():
        payload=clone(root)
    encode_bin.write(str(target),payload,version)
    rebuilt,tag=parse_fbx.parse(str(target))
    assert tag==version and signature(rebuilt)==signature(root)
    return dict(zero_uv_before=len(degenerate), max_bilinear_delta_255=guard_report,
                old_sha256=digest(source),new_sha256=digest(target))
