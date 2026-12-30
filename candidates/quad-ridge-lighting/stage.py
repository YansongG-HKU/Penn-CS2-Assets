"""Reconstruct hash-selected Quad records from two existing branches into NEW local folders."""
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import zipfile

BASE = '0afdaf33f6081e7e65ec5395e8cffd1b1a9c6c2f'
QA = '2eeab62887cde26728b8113d2cdc7b12d813b2c8'
OPT = '2b4d7993b8e481ac3984e2cf23857b9e95e8d138'
STAGE = 'model-stage/20261224/'
TEX = 'texture-optimization/20261224/'
INPUTS = [
    (QA, STAGE + 'Penn-28-source-reconstruction/Penn-28-geometry-and-source-reconstruction-20261224.zip',
     6, 3, '760ae78ad667841ba2fcd633b0187b0d9f92a06cae67158c16a3f48aa773fb99'),
    (QA, STAGE + 'Penn-28-source-aligned-delta/Penn-28-source-aligned-model-material-delta-20261224.zip',
     7, 3, '985b2da50312cbf7398caaf549cfacbcabbece3ea13b557510698c015c90619a'),
    (QA, STAGE + 'QuadAshhurst-Baird-public-baseline/Penn-QuadAshhurst-Baird-public-baseline-portable-native-window-model-only.zip',
     2, 2, 'f7ec4b20be7039a7dcab045ded201fb3a6526d47dfd2002659ee5befe858f47f'),
    (QA, STAGE + 'QuadAshhurst-Baird-public-baseline/Penn-QuadAshhurst-Baird-exact-source-chimney-far-overlay.zip',
     0, 0, 'fda71a096c12921b86b1406b8619e3d0027a9b378435e86040105932522201ca'),
    (OPT, TEX + 'Penn-CS2-Assets-Quad-verified-optimization-delta.zip',
     4, 2, '5d3e55491238f67f7f6aa68176eb518ec98f95dbf562a96edcc229f7cddcbdc8'),
    (OPT, TEX + 'wave3/Penn10-verified-delta.zip',
     2, 2, 'de427d51af7d9ccc52a6f459207b94583e40082896f82f396810e8f283e48986'),
    (OPT, TEX + 'wave5/Penn-CS2-Assets-wave5-verified-delta.zip',
     2, 2, '80ec1f3a4cccbfba09de241167615f4d62f22bc051ba994ede7f44e4491f1bc6'),
    (OPT, TEX + 'consolidated/Penn-pack-consolidated-overlay.zip',
     0, 0, '783db30e9a59fe9bd53f8ae313392482ed424e7c8fd568f065d1d5d2cf17253f')
]

def sha(data):
    return hashlib.sha256(data).hexdigest()


def assemble(repo, spec):
    ref, name, count, digits, digest = spec
    parts = [name + f'.part{i+1:0{digits}}' for i in range(count)] or [name]
    data = b''.join(subprocess.check_output(['git', '-C', str(repo), 'show', ref + ':' + n]) for n in parts)
    if sha(data) != digest:
        raise ValueError(f'Archive checksum mismatch: {name}')
    return zipfile.ZipFile(io.BytesIO(data))


def stage(repo, root):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    root.mkdir(parents=True, exist_ok=False)
    with assemble(repo, INPUTS[-1]) as archive:
        members = json.loads(archive.read('CANDIDATE-MEMBERS.json'))
    selected = {n: h for n, h in members.items() if n.startswith(('batch01/Quad','batch04/Quad','batch06/Quad'))}
    wanted = set(selected.values()) | {h for n, h in members.items() if n.endswith('_Emissive.png')}
    found = {}
    for spec in INPUTS:
        with assemble(repo, spec) as z:
            for entry in z.namelist():
                if entry.endswith(('.fbx','.png','.json')):
                    data = z.read(entry)
                    h = sha(data)
                    if h in wanted:
                        found[h] = data
    families = sorted(set(str(PurePosixPath(n).parent) for n in selected))
    assert len(families) == 30
    for folder in families:
        family = PurePosixPath(folder).name
        for f in sorted((repo / family / 'textures').glob('*.png')):
            data = f.read_bytes()
            if sha(data) in wanted:
                found[sha(data)] = data
    result = {}
    for folder in families:
        family = PurePosixPath(folder).name
        out = root / 'before' / family
        out.mkdir(parents=True)
        local = {PurePosixPath(n).name: h for n, h in selected.items() if n.startswith(folder + '/')}
        aliases = json.loads(found[local['settings.json']])['sharedAssets']
        isolated = {}
        for alias, ref in aliases.items():
            import posixpath
            key = posixpath.normpath(posixpath.join(folder, ref))
            digest = members[key]
            assert alias.endswith('.png') and PurePosixPath(alias).name == alias
            if '_LOD1_' in alias:
                target = alias.replace('_LOD1_', '_')
                assert members[posixpath.normpath(posixpath.join(folder, aliases.get(target, target)))] == digest
                isolated[alias] = target
            else:
                assert alias not in local
                local[alias] = digest
        assert len(isolated) == 5
        for name, digest in local.items():
            if name == 'settings.json':
                continue
            if digest not in found:
                raise FileNotFoundError(f'Unmatched {family}/{name} {digest}. Check Git LFS textures.')
            (out / name).write_bytes(found[digest])
        (out / 'settings.json').write_text(json.dumps({'sharedAssets':isolated}, indent=2) + '\n')
        assert len(list(out.glob('*.png'))) == 10 and len(list(out.glob('*.fbx'))) == 6
        result[family] = dict(source_dir=folder, consolidated_settings_sha256=local['settings.json'],
                              local_files={f.name: sha(f.read_bytes()) for f in sorted(out.iterdir())})
        for k,v in aliases.items():
            key = posixpath.normpath(posixpath.join(folder,v))
            assert sha((out / isolated.get(k,k)).read_bytes()) == members[key]
    (root/'source.json').write_text(json.dumps(result, indent=2)+'\n')
    print('Verified independent folders:', len(result))


if __name__ == '__main__':
    stage(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
