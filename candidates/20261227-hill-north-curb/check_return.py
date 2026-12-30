"""Check the six Blender returns against both locked manifests. No changes on disk."""
from pathlib import Path
import json
import sys
import numpy as np


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(condition, context):
    if not condition:
        raise ValueError(context)


def main(cache, sizes):
    home = Path(__file__).resolve().parent
    source = read(home / "evidence.json")
    trial = source["trial"]
    key = "Penn/HillCollegeHouse"
    row = read(home / "index.json")[key]
    returns = read(cache / key / "reopen.json")
    check(set(returns) == set(source["source_readback"]), "incomplete readback")
    for name, expected in source["source_readback"].items():
        r = returns[name]
        check(r["sha"] == row["final"][name], name)
        for field in ("version", "units_cm", "images"):
            check(r[field] == expected[field], (name, field))
        check(np.allclose(r["bounds"], expected["bounds"], rtol=0, atol=.00006), name)
        if name != trial["name"]:
            for field in ("triangles", "bytes", "uv_sha", "pos_sha", "normal_sha"):
                check(r[field] == expected[field], (name, field))
            continue
        check(r["sha"] == trial["sha256"] and r["bytes"] == trial["bytes"], name)
        check(r["triangles"] == trial["triangles"] and r["uv_sha"] == trial["uv_sha256"], name)
        check(all(r[x] == 0 for x in ("zero", "bad_uv", "uv_1e12", "uv_half_zero", "point")), name)
        check(len(r["objects"]) == len(expected["objects"]) == 1, name)
        changed = r["objects"][0].copy()
        changed[1] = expected["triangles"]
        check(changed == expected["objects"][0], (name, "object settings"))
        with np.load(cache / key / (name + ".npz"), allow_pickle=False) as mesh:
            p, t, n, uv = [mesh[k].astype(dtype) for k, dtype in
                           (("p", "f8"), ("t", "i8"), ("n", "f8"), ("uv", "f8"))]
        tri = p[t]
        normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        normal /= np.linalg.norm(normal, axis=1, keepdims=True)
        check((n * normal[:, None]).sum(-1).min() > .999, (name, "shading"))
        def area(u):
            a, b = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]
            return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
        check(uv.min() >= 0 and uv.max() <= 1, "UV bounds")
        check((np.sign(area(uv)) * area(uv.astype("f2").astype("f8")) > 2e-9).all(), "UV winding")
        north = tri[(tri[:, :, 1].min(1) > 19.79) & (tri[:, :, 1].max(1) < 23.51) &
                    (tri[:, :, 2].max(1) < .09)]
        check(len(north) == 28, "north bed")
        for z, extent in [(.060, [76., 3.7]), (.080, [75.4, 3.1])]:
            points = north[np.abs(north[:, :, 2] - z) < .00001]
            check(np.allclose(np.ptp(points, axis=0)[:2], extent, rtol=0, atol=.00002), z)
    final = read(sizes)[key]
    check(final["bytes"] == source["size"]["trial_directory_bytes"], final)
    print("Blender comparison passed", key, final)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
