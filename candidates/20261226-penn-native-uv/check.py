"""Measure the Blender readback, sample actual maps, and draw a paired CPU diagnostic."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROLES = ('BaseColor', 'Normal', 'MaskMap', 'Emissive', 'ControlMask')
from profiles import MODELS
from atlas import chunks
HERE = Path(__file__).resolve().parent


def map_name(t, role):
    return STEM + ('_LOD2' if t == 2 else '') + '_' + role + '.png'


def nearest(a, uv):
    x, y = (uv * [a.shape[1], -a.shape[0]] + [0, a.shape[0]]).astype(int).T
    return a[y.clip(0, a.shape[0]-1), x.clip(0, a.shape[1]-1)]


def bilinear(a, uv):
    xy = uv * [a.shape[1], -a.shape[0]] + [-.5, a.shape[0] - .5]
    x, y = np.floor(xy).astype(int).T
    wx, wy = (xy - np.floor(xy)).T
    total = np.zeros((len(x), a.shape[2]))
    for j in (0, 1):
        for i in (0, 1):
            pixels = a[(y + j).clip(0, a.shape[0]-1), (x + i).clip(0, a.shape[1]-1)]
            total += pixels * ((wx if i else 1 - wx) * (wy if j else 1 - wy))[:, None]
    return total


def frame(z, view, atlas):
    hits = z[view + '_hits']
    bary = z[view + '_bary']
    valid = (hits >= 0) & (hits < len(z['f']))
    idx = hits[valid]
    n = (z['n'][idx] * bary[:, :, None]).sum(axis=1)
    light = np.sqrt(.72 + .87 * np.maximum(0, n @ np.array([-.4, -.48, .78])))
    images = []
    samples = []
    diagnostic = []
    for name in ('old_uv', 'uv'):
        uv = z[name][idx]
        tex = (uv * bary[:, :, None]).sum(axis=1)
        rgb = bilinear(atlas, tex)[:, :3]
        samples.append(rgb)
        failed = np.abs(np.linalg.det(uv[:, 1:] - uv[:, :1])) < 1e-12
        diagnostic.append(int(failed.sum()))
        color = (rgb * light[:, None]).clip(0, 255).round().astype('u1')
        img = np.full((*hits.shape, 3), (229, 235, 239), dtype='u1')
        img[hits >= len(z['f'])] = [77, 112, 131]  # Native windows do not have an offline material.
        if view == 'detail':
            color[failed] = [235, 48, 107]
        img[valid] = color
        images.append(Image.fromarray(img))
    delta = abs(samples[1] - samples[0])
    return images, dict(visible_body_samples=len(idx), visible_collapsed_uv_before_after=diagnostic,
                        max_base_rgb8_change_without_overlay=round(float(delta.max()), 6),
                        mean_abs_base_rgb8_change_without_overlay=round(float(delta.mean()), 6))


def font(size, bold=False):
    return ImageFont.truetype('DejaVuSans' + ('-Bold' if bold else '') + '.ttf', size)


def sheet(frames, path):
    page = Image.new('RGB', (1460, 1060), '#f6f7fa')
    pen = ImageDraw.Draw(page)
    def label(x, y, msg, size=20, bold=False, fill='#172e43'):
        pen.text((x, y), msg, font=font(size, bold), fill=fill)
    label(28, 18, TITLE + '    /    Native window model', 32, True)
    label(28, 66, 'Blender 4.3.2 readback     •     Orthographic CPU projections     •     Native panes use a blue proxy     •     Offline only', 19)
    for i in range(3):
        x = 28 + i * 472
        label(x, 111, f'LOD{i}    /    Candidate', 18, True)
        page.paste(frames[i]['main'][1], (x, 141))
    label(28, 387, 'Same-camera detail', 24, True)
    label(335, 391, 'Pink marks visible triangles with zero UV area. The base colour is sampled from the actual atlas.', 19)
    label(213, 441, 'Before    /    UV diagnostic', 19, True)
    label(815, 441, 'After    /    UV diagnostic', 19, True)
    for i in range(2):
        y = 480 + i * 284
        label(28, y + 77, f'LOD{i}', 24, True)
        label(28, y + 115, f'{REP[i]:,} → 0', 19, True, '#0b7666')
        label(28, y + 147, 'collapsed UVs', 17)
        for j in range(2):
            page.paste(frames[i]['detail'][j], (213 + j * 602, y))
    page.save(path, format='WEBP', quality=92, method=5)


def compare(depth, a, b):
    rows = []
    for i, (d0, d1) in enumerate(zip(depth[a], depth[b])):
        overlap = (d0 > 0) & (d1 > 0)
        union = (d0 > 0) | (d1 > 0)
        rows.append(dict(azimuth_deg=i * 45, silhouette_iou=round(float(overlap.sum() / union.sum()), 6),
                         shared_rays=int(overlap.sum()), depth_change_gt1m=int((abs(d0[overlap]-d1[overlap]) > 1).sum())))
    return rows


def intersects(tris, centre, half):
    # Separating axis theorem for all UV triangles versus an axis-aligned square.
    q = tris - centre
    valid = ((q.min(axis=1) <= half) & (q.max(axis=1) >= -half)).all(axis=1)
    p = q[valid]
    if not len(p):
        return False
    e = p - np.roll(p, 1, axis=1)
    normal = e[:, :, ::-1] * [-1, 1]
    proj = p @ normal.transpose(0, 2, 1)
    bound = np.abs(normal).sum(axis=2) * half
    return bool(((proj.min(axis=1) <= bound) & (proj.max(axis=1) >= -bound)).all(axis=1).any())


def run(family, source, candidate, out):
    global STEM, TITLE, REP, SWATCHES
    profile = MODELS[family]
    STEM, TITLE, REP, SWATCHES = (profile[k] for k in ('stem', 'title', 'repair', 'swatches'))

    assert __debug__
    expected = json.loads((HERE / family / 'manifest.json').read_text())
    assert {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in candidate.iterdir()} == expected['candidate']
    assert {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in source.iterdir()} == expected['source']
    aliases = json.loads((candidate / 'settings.json').read_text())['sharedAssets']
    assert aliases == {STEM + '_LOD1_' + r + '.png': map_name(0, r) for r in ROLES}
    report = dict(settings_aliases=len(aliases), png={}, tiers=[])
    frames = []
    depth = []
    for t in range(3):
        data = np.load(out / f'tier{t}.npz')
        old_uv = data['old_uv']
        new_uv = data['uv']
        changed = (old_uv != new_uv).any(axis=(1, 2))
        bad = abs(np.linalg.det(old_uv[:, 1:] - old_uv[:, :1])) < 1e-12
        assert np.array_equal(changed, bad) and changed.sum() == REP[t]
        S = profile.get('far_size', 2048) if t == 2 else 4096
        plates = SWATCHES.get(2 if t == 2 else 0, {})
        if plates:
            points = np.floor((old_uv[bad, 0] * [1, -1] + [0, 1]) * S).astype(int)
            for old, center in plates.items():
                select = (points == old).all(axis=1)
                assert select.any()
                if profile['patch']:
                    # 64 px guard around the new 64 px tile, tested against ALL original
                    # triangles, including fully degenerate source material samples.
                    assert not intersects((old_uv * [1, -1] + [0, 1]) * S, center, 96)
                coords = (new_uv[bad][select] * [1, -1] + [0, 1]) * S
                assert abs(coords - center).max() <= 4.001
        check = dict(repaired_uv_faces=int(changed.sum()), role_max_abs_bilinear_delta8={})
        for role in ROLES:
            name = map_name(t, role)
            with Image.open(candidate / name) as img:
                img.load()
                assert img.size == (S, S)
                pixels = np.asarray(img)
                report['png'][name] = dict(mode=img.mode, size=list(img.size),
                                           decoded_sha256=hashlib.sha256(pixels.tobytes()).hexdigest())
                if t != 1:
                    old_png = (source / name).read_bytes()
                    new_png = (candidate / name).read_bytes()
                    assert [c for c in chunks(old_png) if c[4:8] != b'IDAT'] == [c for c in chunks(new_png) if c[4:8] != b'IDAT']
                    with Image.open(source / name) as orig:
                        baseline = np.array(orig)
                    if profile['patch'] and plates:
                        for (a, b), (x, y) in plates.items():
                            baseline[y-32:y+32, x-32:x+32] = baseline[b, a]
                    assert np.array_equal(baseline, pixels)
                    del baseline
                    if role == 'Emissive':
                        assert old_png == new_png
                for old, (x, y) in plates.items():
                    assert (pixels[y-8:y+8, x-8:x+8] == pixels[old[1], old[0]]).all()
                if plates:
                    old = old_uv[bad, 0]
                    new = new_uv[bad].mean(axis=1)
                    assert np.array_equal(nearest(pixels, old), nearest(pixels, new))
                    gap = abs(bilinear(pixels, old) - bilinear(pixels, new))
                    check['role_max_abs_bilinear_delta8'][role] = round(float(gap.max()), 6)
                if role == 'Emissive':
                    probe_uv = data['contacts'][:, 1:]
                    values = bilinear(pixels, probe_uv)[:, :3]
                    check['backing_samples'] = len(values)
                    check['backing_nonzero_rgb'] = int((values.max(axis=1) > 0).sum())
                    check['nearest_nonzero_rgb'] = int((nearest(pixels, probe_uv)[:, :3].max(axis=1) > 0).sum())
                    assert check['backing_samples'] == 7 * profile['win'][t]
                    assert not check['nearest_nonzero_rgb'] and not check['backing_nonzero_rgb']
                if role == 'BaseColor':
                    views = {}
                    for name_view in (['main', 'detail'] if t < 2 else ['main']):
                        views[name_view], check[name_view] = frame(data, name_view, pixels)
                    frames.append(views)
        depth.append(data['depth'])
        report['tiers'].append(check)
    report['lod0_to_1'] = compare(depth, 0, 1)
    report['lod1_to_2'] = compare(depth, 1, 2)
    sheet(frames, out / 'matched.webp')
    (out / 'checks.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('family', choices=MODELS)
    parser.add_argument('source', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('evidence', type=Path)
    args = parser.parse_args()
    run(args.family, args.source, args.candidate, args.evidence)
