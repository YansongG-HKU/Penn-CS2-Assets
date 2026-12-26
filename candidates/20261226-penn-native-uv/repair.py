"""Author/verify the three body FBXs using Blender's FBX parser and actual importer."""
import argparse
import array
import hashlib
import json
from pathlib import Path
import struct
import sys
import zlib

import bpy
from io_scene_fbx import encode_bin, parse_fbx
import numpy as np
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from profiles import MODELS

TIERS = ('', '_LOD1', '_LOD2')
METHODS = dict(zip('BCZYILFDRSilfdbc', ('bool', 'char', 'int8', 'int16', 'int32', 'int64',
                                     'float32', 'float64', 'bytes', 'string', 'int32_array',
                                     'int64_array', 'float32_array', 'float64_array',
                                     'bool_array', 'byte_array')))


def encode(e):
    node = encode_bin.FBXElem(e.id)
    for tag, prop in zip(e.props_type, e.props):
        getattr(node, 'add_' + METHODS[chr(tag)])(prop)
    node.elems = list(map(encode, e.elems))
    return node


def visit(e):
    yield e
    for c in e.elems:
        yield from visit(c)


def identity(tree):
    h = hashlib.sha256()
    for node in visit(tree):
        h.update(struct.pack('<III', len(node.id), len(node.props), len(node.elems)) + node.id)
        for tag, val in zip(node.props_type, node.props):
            if isinstance(val, array.array):
                raw = val.typecode.encode() + val.tobytes()
            else:
                raw = val if isinstance(val, bytes) else repr(val).encode()
            h.update(struct.pack('<BQ', tag, len(raw)) + raw)
    return h.hexdigest()


def get(node, name):
    elem, = [e for e in node.elems if e.id.decode() == name]
    return elem


def field(node, name, columns):
    return np.array(get(node, name).props[0]).reshape(-1, columns)


def put(node, name, values):
    ref = get(node, name).props
    ref[0] = array.array(ref[0].typecode, values.ravel())


def degenerate(uv):
    return abs(np.linalg.det(uv[:, 1:] - uv[:, :1])) < 1e-12


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def fix_uv(g, lod, profile):
    layer = get(g, 'LayerElementUV')
    table = field(layer, 'UV', 2)
    indices = field(layer, 'UVIndex', 3)
    uv = table[indices]
    bad = degenerate(uv)
    assert bad.sum() == profile["repair"][lod]
    if not bad.any():
        return {}
    size = profile.get('far_size', 2048) if lod == 2 else 4096
    assert np.all(uv[bad] == uv[bad, :1])
    vertices = field(g, 'Vertices', 3)
    tri = field(g, 'PolygonVertexIndex', 3)
    tri[:, 2] = ~tri[:, 2]
    pts = vertices[tri[bad]]
    edges = pts[:, 1:] - pts[:, :1]
    normal = get(g, 'LayerElementNormal')
    n = field(normal, 'Normals', 3)[field(normal, 'NormalsIndex', 3)[bad]]
    # Use the dominant cyclic plane with positive UV winding.
    geom = unit(np.cross(edges[:, 0], edges[:, 1]))
    assert (n * geom[:, None]).sum(-1).min() > .99999
    axis = abs(geom).argmax(1)
    U = np.eye(3)[(axis + 1) % 3]
    V = np.eye(3)[(axis + 2) % 3] * np.sign(geom[np.arange(len(axis)), axis])[:, None]
    coords = pts @ np.stack((U, V), axis=2)
    norm = (coords - coords.min(axis=1, keepdims=True)) / np.ptp(coords, axis=1, keepdims=True)
    # Axis aligned quads preserve diagonal continuity. An oblique triangle on a
    # flat swatch instead gets an explicit positive basis, never a thin sliver.
    rect = np.max(abs(norm - norm.round()), axis=(1, 2)) < .001
    norm = norm.round().astype(int)
    norm[~rect] = [[0, 0], [1, 0], [0, 1]]
    det = np.linalg.det(norm[:, 1:] - norm[:, :1])
    norm[det < .5] = [[0, 0], [1, 0], [0, 1]]
    # Share only identical material swatches. Leave existing UV table entries and all valid indices intact.
    src = np.floor((uv[bad, 0] * (1, -1) + (0, 1)) * size).astype(int)
    totals = {}
    new_indices = np.full_like(indices[bad], -1)
    for old, (x, y) in profile["swatches"][2 if lod == 2 else 0].items():
        mask = (src == old).all(axis=1)
        totals[str(old)] = int(mask.sum())
        assert mask.any()
        new_indices[mask] = len(table) + norm[mask, :, 0] + 2 * norm[mask, :, 1]
        tile = (np.array([[-4, -4], [4, -4], [-4, 4], [4, 4]]) + (x, size - y)) / size
        table = np.vstack([table, tile])
    assert new_indices.min() >= 0
    indices[bad] = new_indices
    put(layer, 'UV', table)
    put(layer, 'UVIndex', indices)
    duv = table[new_indices[:, 1:]] - table[new_indices[:, :1]]
    assert np.allclose(np.linalg.det(duv) * size**2, 64, rtol=1e-12)
    # Rebuild the tangent basis from the actual face derivatives and stored split normals.
    tangents = get(g, 'LayerElementTangent')
    binormals = get(g, 'LayerElementBinormal')
    T = field(tangents, 'Tangents', 3).reshape(-1, 3, 3)
    B = field(binormals, 'Binormals', 3).reshape(-1, 3, 3)
    zero = int((np.linalg.norm(B[bad], axis=2) < .001).sum())
    deriv = np.linalg.solve(duv, edges)
    t = deriv[:, :1]
    T[bad] = unit(t - (t * n).sum(-1, keepdims=True) * n)
    B[bad] = unit(np.cross(n, T[bad]))
    assert (B[bad] * unit(deriv[:, 1:])).sum(-1).min() > 0
    assert np.all((np.cross(T[bad], B[bad]) * n).sum(-1) > .99999)
    put(tangents, 'Tangents', T)
    put(binormals, 'Binormals', B)
    return dict(repaired_per_source_pixel=totals, collapsed_binormal_corners_before=zero,
                collapsed_binormal_corners_after=0, new_uv_area_texels_squared=32)


def body(src, dst, lod, build, profile):
    tree, version = parse_fbx.parse(str(src))
    assert version == 7400
    changes = 0
    refs = set()
    for node in visit(tree):
        for i, value in enumerate(node.props):
            if isinstance(value, bytes) and value.lower().endswith(b'.png'):
                name = Path(value.decode()).name
                assert (src.parent / name).is_file() and name.startswith(profile["stem"])
                refs.add(name)
                if value != name.encode():
                    node.props[i] = name.encode()
                    changes += 1
    assert len(refs) == 3 and changes == 9
    detail = fix_uv(get(get(tree, 'Objects'), 'Geometry'), lod, profile)
    if build:
        with encode_bin.FBXElem.enable_multithreading_cm():
            binary = encode(tree)
        # Recompress array streams only. The following typed-tree comparison checks
        # all values, including untouched attributes, after the FBX is serialized.
        for node in visit(binary):
            for i, tag in enumerate(node.props_type):
                if chr(tag) not in 'ilfdbc':
                    continue
                prop = node.props[i]
                count, mode, length = struct.unpack('<3I', prop[:12])
                if mode == 1:
                    dense = zlib.compress(zlib.decompress(prop[12:]), 9)
                    if len(dense) < length:
                        node.props[i] = struct.pack('<3I', count, mode, len(dense)) + dense
        encode_bin.write(str(dst), binary, version)
    result, out_version = parse_fbx.parse(str(dst))
    assert version == out_version and identity(tree) == identity(result), dst
    return dict(typed_fbx_sha256=identity(result), fbx_version=version, local_pngs=sorted(refs),
                path_fields_normalized=changes, **detail)


def readback(path, expected, profile):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assert bpy.ops.import_scene.fbx(filepath=str(path), use_image_search=False) == {'FINISHED'}
    obj, = bpy.data.objects
    mesh = obj.data
    assert len(mesh.uv_layers) == 1
    world = np.array(obj.matrix_world)
    xyz = np.array([obj.matrix_world @ vert.co for vert in mesh.vertices])
    faces = np.array([p.vertices[:] for p in mesh.polygons], dtype=np.int32)
    uv = np.array([u.uv[:] for u in mesh.uv_layers.active.data]).reshape(-1, 3, 2)
    assert np.isfinite(xyz).all() and np.isfinite(uv).all() and 0 <= uv.min() <= uv.max() <= 1
    assert np.allclose(world[:3, :3].T @ world[:3, :3], np.eye(3), atol=2e-6)
    assert np.linalg.norm(world[:3, 3]) < 1e-5
    normals = np.array([n.vector[:] for n in mesh.corner_normals]) @ world[:3, :3].T
    norm = normals.reshape(-1, 3, 3)
    p = xyz[faces]
    area2 = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    assert np.linalg.norm(area2, axis=1).min() > 1e-10
    if expected is not None:
        found = set()
        for image in bpy.data.images:
            resolved = Path(bpy.path.abspath(image.filepath)).resolve()
            image.reload()
            size = profile.get('far_size', 2048) if 'LOD2' in resolved.name else 4096
            assert resolved.parent == path.parent and resolved.is_file() and list(image.size) == [size] * 2
            found.add(resolved.name)
        assert found == set(expected)
    audit = dict(mesh=obj.name, materials=len(mesh.materials), vertices=len(xyz), triangles=len(faces),
                 bounds_m=[xyz.min(0).round(5).tolist(), xyz.max(0).round(5).tolist()],
                 origin_m=world[:3, 3].round(6).tolist(), scale=list(obj.scale),
                 geometry_sha256=hashlib.sha256(xyz.tobytes() + faces.tobytes()).hexdigest(),
                 split_normal_sha256=hashlib.sha256(norm.tobytes()).hexdigest(),
                 degenerate_uv=int(degenerate(uv).sum()), geometry_zero_area=0,
                 uv_sha256=hashlib.sha256(uv.tobytes()).hexdigest(),
                 outside_unit_uv=0)
    return (xyz, faces, norm, uv), audit


def check_pair(src, dst, expected, tri_count, win, profile):
    old, old_stats = readback(src, None, profile)
    new, new_stats = readback(dst, expected, profile)
    assert all(np.array_equal(old[i], new[i]) for i in range(3))
    assert np.array_equal(old[3][~degenerate(old[3])], new[3][~degenerate(old[3])])
    assert new_stats['degenerate_uv'] == 0 and new_stats['triangles'] == tri_count
    assert new_stats['materials'] == (0 if win else 1)
    if win:
        assert np.array_equal(old[3], new[3]) and src.read_bytes() == dst.read_bytes()
    else:
        x, y, z = profile['bounds']
        assert np.allclose(new_stats['bounds_m'], [[-x, -y, -.05], [x, y, z]], atol=1.e-4)
    return new, old[3], dict(before=old_stats, after=new_stats)


def visibility(test_mesh, win_mesh, out, profile):
    v, f, n, uv = test_mesh
    tree = BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True)
    x, y, z = profile['bounds']
    controls = [(-x+1, -y+1), (x-1, y-1), (-x+1, y-1), (x-1, -y+1)]
    if profile['folder'] == 'HoustonHall':
        controls += [(-34, 3), (34, 3), (-20, 1.9), (20, 1.9), (0, 2)]
    else:
        controls += [(0, 0), (-x/2, 0), (x/2, 0), (0, y/2), (0, -y/2)]
    tops = {}
    for a, b in controls:
        point, _, _, _ = tree.ray_cast((a, b, z+10), (0, 0, -1), z+11)
        assert point is not None
        tops[f'{a},{b}'] = round(float(point.z), 5)
    if profile['folder'] == 'HoustonHall':
        assert all(abs(tops[f'{a},1.9'] - 19.8) < 1.e-4 for a in (-20, 20))
    p = v[f]
    lot = ((abs(p[:, :, 0]).max(1) > x-.01) | (abs(p[:, :, 1]).max(1) > y-.01)) & (p[:, :, 2].max(1) < .001)
    out['excluded_lot_faces'] = int(lot.sum())
    body_tree = BVHTree.FromPolygons(v.tolist(), f[~lot].tolist(), all_triangles=True)
    # Ground checks sample the lower envelope, not game terrain or collision.
    contact = []
    for a in np.linspace(-x*.82, x*.82, 9):
        for b in np.linspace(-y*.76, y*.76, 7):
            point, _, _, _ = body_tree.ray_cast((a+.03, b+.07, -1), (0, 0, 1), z+2)
            if point is not None:
                contact.append(round(float(point.z), 5))
    assert len(contact) > 0
    out['sampled_top_z_m'] = tops
    out['lower_ray_hits'] = len(contact)
    out['lower_hits_at_lot_top'] = sum(abs(h) < .001 for h in contact)
    out['lower_z_range_m'] = [min(contact), max(contact)]

    # Seven interior samples per native pane triangle; retain the actual backing face UV
    # for the independent PNG test. Do not illuminate these a second time via the body.
    wv, wf, wn, _ = win_mesh
    weights = np.array([[1, 1, 1], [8, 1, 1], [1, 8, 1], [1, 1, 8],
                        [1, 4, 4], [4, 1, 4], [4, 4, 1]], dtype=float)
    weights /= weights.sum(axis=1, keepdims=True)
    probes = []
    misses = 0
    for tri in wv[wf]:
        outward = unit(np.cross(tri[1] - tri[0], tri[2] - tri[0]))
        for a in weights @ tri:
            strike, normal, idx, dist = tree.ray_cast(a.tolist(), (-outward).tolist(), 1.0)
            if strike is None:
                misses += 1
                continue
            q = p[idx]
            u, w = np.linalg.lstsq((q[1:] - q[:1]).T, np.array(strike) - q[0], rcond=None)[0]
            tex = np.array([1 - u - w, u, w]) @ uv[idx]
            probes.append([dist, *tex])
    probes = np.array(probes)
    assert len(probes) == len(wf)*7 and misses == 0
    out["misses_within_1m"] = misses
    out['pane_backing_samples'] = len(probes)
    out['pane_backing_m_range'] = [round(float(k), 6) for k in (probes[:, 0].min(), probes[:, 0].max())]
    return probes



def ray_grid(tree, center, toward_viewer, width, w, h):
    axis = unit(np.array(toward_viewer, dtype=float))
    right = unit(np.cross((0, 0, 1), axis))
    up = np.cross(axis, right)
    y, x = np.mgrid[:h, :w]
    base = np.array(center) + axis * 100
    origins = base + ((x + .5 - w/2)[:, :, None]*right + (h/2 - .5 - y)[:, :, None]*up) * (width/w)
    back = (-axis).tolist()
    depth = np.zeros((w * h,), dtype='f4')
    face = np.full((w * h,), -1, dtype='i4')
    for i, point in enumerate(origins.reshape(-1, 3).tolist()):
        _, _, hit, dist = tree.ray_cast(point, back, 200)
        if hit is not None:
            depth[i], face[i] = dist, hit
    return face.reshape(h, w), depth.reshape(h, w), origins - axis * depth.reshape(h, w, 1)


def cameras(mesh, windows, lod, profile):
    v, f, _, _ = mesh
    wv, wf, _, _ = windows
    p = v[f]
    # Exclude the lot from building-only comparisons, retain the native panes.
    x, y, z = profile['bounds']
    body = ~(((abs(p[:, :, 0]).max(1) > x-.01) | (abs(p[:, :, 1]).max(1) > y-.01)) & (p[:, :, 2].max(1) < .001))
    combined = np.vstack([v, wv])
    no_lot = np.vstack([f[body], wf + len(v)])
    tree = BVHTree.FromPolygons(combined.tolist(), no_lot.tolist(), all_triangles=True)
    depth = []
    for i in range(8):
        az = i * np.pi / 4
        direction = (np.sin(az), -np.cos(az), np.tan(np.radians(17.)))
        depth.append(ray_grid(tree, (0, 0, z*.46), direction, max(z*2.35, 2.1*np.hypot(x, y)), 224, 128)[1])
    # For the close pair, use the common geometry after exact vertex/face readback equality.
    # Sample both sets of measured UVs at precisely the same surface coordinates.
    tree = BVHTree.FromPolygons(combined.tolist(), np.vstack([f, wf + len(v)]).tolist(),
                                all_triangles=True)
    view = {'depth': np.stack(depth)}
    for name, args in [('main', (*profile['site'], 460, 220)),
                       ('detail', (*profile['close'], 580, 272))]:
        if lod == 2 and name == 'detail':
            continue
        hits, _, xyz = ray_grid(tree, *args)
        valid = (hits >= 0) & (hits < len(f))
        tri = v[f[hits[valid]]]
        edge = tri[:, 1:] - tri[:, :1]
        rel = xyz[valid] - tri[:, 0]
        normal = np.cross(edge[:, 0], edge[:, 1])
        sqn = np.sum(normal * normal, axis=1)
        u = np.sum(np.cross(rel, edge[:, 1]) * normal, axis=1) / sqn
        t = np.sum(np.cross(edge[:, 0], rel) * normal, axis=1) / sqn
        view[name + '_hits'] = hits
        view[name + '_bary'] = np.stack([1-u-t, u, t], axis=-1)
    return view


def main():
    import shutil
    parser = argparse.ArgumentParser()
    parser.add_argument('family', choices=MODELS)
    parser.add_argument('source', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('evidence', type=Path)
    parser.add_argument('--rebuild-fbx', action='store_true', help='Write to a separate subdirectory inside evidence')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    src, dest, out = (p.resolve() for p in (args.source, args.candidate, args.evidence))
    if not __debug__ or src == dest:
        raise ValueError("Enable assertions and use different source and candidate directories")
    profile = MODELS[args.family]
    receipt = json.loads((HERE / args.family / 'manifest.json').read_text())
    assert {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in src.iterdir()} == receipt['source']
    out.mkdir(parents=True, exist_ok=False)
    if args.rebuild_fbx:
        root = out / 'rebuilt'
        root.mkdir()
        for p in dest.iterdir():
            if p.suffix != '.fbx' or p.name.endswith('_Win.fbx'):
                shutil.copyfile(p, root / p.name)
        dest = root
    status = dict(blender=bpy.app.version_string, tier=[])
    for lod, suffix in enumerate(TIERS):
        name = profile["stem"] + suffix
        model, win = name + '.fbx', name + '_Win.fbx'
        stat = body(src / model, dest / model, lod, args.rebuild_fbx, profile)
        mesh, old_uv, stat['body'] = check_pair(src / model, dest / model, stat['local_pngs'], profile["counts"][lod], False, profile)
        windows, _, stat['windows'] = check_pair(src / win, dest / win, [], profile["win"][lod], True, profile)
        contacts = visibility(mesh, windows, stat, profile)
        np.savez(out / f'tier{lod}.npz', v=mesh[0], f=mesh[1], n=mesh[2], uv=mesh[3],
                 old_uv=old_uv, **cameras(mesh, windows, lod, profile), contacts=contacts)
        status['tier'].append(stat)
        print(lod, stat['sampled_top_z_m'], stat['pane_backing_m_range'], flush=True)
    assert {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in dest.iterdir()} == receipt['candidate']
    (out / 'blender.json').write_text(json.dumps(status, indent=2) + '\n')


if __name__ == '__main__':
    main()
