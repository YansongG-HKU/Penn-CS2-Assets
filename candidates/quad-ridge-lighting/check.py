"""Compare every replayed asset byte with the committed candidate hash lists."""
from pathlib import Path
import csv
import hashlib
import json
import sys


def load(folder,name):
    return json.loads((folder/(name+'.json')).read_text())


def main(root):
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    folder = Path(__file__).resolve().parent/'evidence'
    source,patch,verify = (load(folder,key) for key in ('source','patch','verified'))
    assert set(source)==set(patch)==set(verify) and len(source)==30
    results=[]
    for family, spec in sorted(source.items()):
        record=patch[family]
        before=spec['local_files']
        far,=[n for n in before if n.endswith('_LOD2.fbx')]
        assert before[far]==record['old_sha256']
        after={**before,far:record['new_sha256']}
        for filename,data in record['palette'].items():
            assert before[filename]==data['old_sha256']
            after[filename]=data['new_sha256']
        for key,expected in [('before',before),('after',after)]:
            out=root/key/family
            actual={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir()}
            assert len(actual)==17 and actual==expected, (family,key)
            assert sum(p.stat().st_size for p in out.iterdir())==record['bytes_'+key]
        measured=verify[family]['verification']
        fbxs=verify[family]['fbx']
        results.append(dict(segment=family,bytes_before=record['bytes_before'],bytes_after=record['bytes_after'],
                        body_lod0=fbxs[far.replace('_LOD2','')]['triangles'],
                        body_lod1=fbxs[far.replace('_LOD2','_LOD1')]['triangles'],
                        body_lod2=fbxs[far]['triangles'],stacks=len(measured['centers_m']),
                        model_top_m=round(measured['top_m'],5),cap_hits=measured['cap_hits'],
                        matched_probes=sum(x['matched'] for x in measured['sampled'].values()),
                        corner_min_dot_before=round(measured['before_min_dot'],8),
                        corner_min_dot_after=round(measured['after_min_dot'],8),
                        uv_repairs=sum(p['zero_uv_before'] for p in record['palette'].values()),
                        zero_uv_after=sum(a['zero_uv'] for a in fbxs.values()),
                        lod2_sha256=after[far]))
    with (root/'segments.csv').open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(results[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)
    print('Verified both sets of 510 complete files against pinned evidence.')


if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
