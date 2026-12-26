"""Recover each standalone native-window model from the pinned Penn pack, replay FBX deltas into a fresh directory."""
import argparse
import hashlib
import io
import json
from pathlib import Path
from profiles import MODELS
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent
BASE = '2b4d7993b8e481ac3984e2cf23857b9e95e8d138'
ORIGINAL = 'model-qa/20261224-0500/restored-current-model-only/'
OPT = 'texture-optimization/20261224/'



def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def recover(repo, family):
    profile = MODELS[family]
    folder = profile["folder"]
    prefix = "batch02/" + folder + "/"
    model = ORIGINAL + folder + "/fbx/split/"
    def read(path):
        return subprocess.check_output(['git', '-C', str(repo), 'show', BASE + ':' + path])

    overlay = b''.join(read(OPT + f'Penn-CS2-Assets-Direct-verified-optimization-delta.zip.part{i:02}')
                       for i in range(1, 5))
    require(sha(overlay) == 'aa8056caabf6323317be23a75890da776e093ec34085b882c4c71e748daf7f63',
            'Direct overlay bytes changed')
    packed = read(OPT + 'consolidated/Penn-pack-consolidated-overlay.zip')
    require(sha(packed) == '783db30e9a59fe9bd53f8ae313392482ed424e7c8fd568f065d1d5d2cf17253f',
            'Pack overlay bytes changed')
    with zipfile.ZipFile(io.BytesIO(overlay)) as wave, zipfile.ZipFile(io.BytesIO(packed)) as final:
        hashes = json.loads(final.read('CANDIDATE-MEMBERS.json'))
        direct = json.loads(wave.read('CANDIDATE-MEMBERS.json'))
        members = {}
        for path, h in hashes.items():
            if not path.startswith(prefix):
                continue
            name = path[len(prefix):]
            require(Path(name).name == name and '\\' not in name and name not in ('.', '..'), path)
            key = folder + '/' + name
            data = wave.read(key) if key in wave.namelist() else read(model + name)
            require(sha(data) == h == direct[key], 'Pinned member verification failed: ' + path)
            members[name] = data
    # Recreate a local copy of the shared black Emissive map and five ordered
    # per-model settings aliases as used in the isolated trial, without cross-directory references.
    settings = json.loads(members['settings.json'])['sharedAssets']
    stem = profile['stem']
    emissive = stem + '_Emissive.png'
    if emissive not in members:
        owner = 'HoustonHall/NA_HoustonHall_11x5_Emissive.png'
        require(settings[emissive] == '../' + owner, 'Unexpected shared map')
        with zipfile.ZipFile(io.BytesIO(overlay)) as z:
            data = z.read(owner)
        require(sha(data) == hashes['batch02/' + owner], 'Emission owner mismatch')
        members[emissive] = data
    roles = ('BaseColor', 'Normal', 'MaskMap', 'ControlMask', 'Emissive')
    local = {}
    for role in roles:
        alias = f'{stem}_LOD1_{role}.png'
        target = f'{stem}_{role}.png'
        require(settings[alias] == settings.get(target, target) and target in members, alias)
        local[alias] = target
    members['settings.json'] = (json.dumps({'sharedAssets': local}, indent=2) + '\n').encode()
    require(len(members) == 17, 'Unexpected count')
    return members


def save(data, folder):
    folder.mkdir(parents=True, exist_ok=False)
    for name, blob in data.items():
        (folder / name).write_bytes(blob)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('family', choices=MODELS)
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument('--repo', type=Path, help='Local Penn git repository containing the pinned commit')
    src.add_argument('--base', type=Path, help='Alternatively, exact 17-file isolated trial directory')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--source-only', action='store_true', help='Only recover the original, no delta')
    args = parser.parse_args()
    require(__debug__, 'Run with assertions enabled')
    work = HERE / args.family
    manifest = json.loads((work / 'manifest.json').read_text())
    if args.repo:
        original = recover(args.repo, args.family)
    else:
        require({p.name for p in args.base.iterdir()} == set(manifest['source']), 'Unexpected input members')
        original = {name: (args.base / name).read_bytes() for name in manifest['source']}
    require({k: sha(v) for k, v in original.items()} == manifest['source'], 'Wrong source version')
    output = original
    if not args.source_only:
        from atlas import update
        import zstandard as zstd
        output = {k: update(k, v, MODELS[args.family]) for k, v in original.items()}
        for name, digest in manifest['deltas'].items():
            base = zstd.ZstdCompressionDict(original[name], dict_type=zstd.DICT_TYPE_RAWCONTENT)
            delta = (work / (name + '.zst')).read_bytes()
            require(sha(delta) == digest, 'Delta SHA mismatch: ' + name)
            output[name] = zstd.ZstdDecompressor(dict_data=base).decompress(delta, max_output_size=2**20)
        require({k: sha(v) for k, v in output.items()} == manifest['candidate'], 'Unexpected result')
    save(output, args.out)
    require(all((args.out / k).read_bytes() == v for k, v in output.items()), 'Write verification failed')
    print(f'Verified {len(output)} files, {sum(map(len, output.values())):,} bytes in {args.out}')


if __name__ == '__main__':
    main()
