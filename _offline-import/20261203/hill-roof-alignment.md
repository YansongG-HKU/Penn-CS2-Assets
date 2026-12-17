# Hill College House: far roof alignment (model phase only)

The near mesh reaches 23.95 m because it contains 62 thin roof posts, not because the roof slab is 23.95 m high. The near and middle roof slabs are at 22.95 m. This candidate aligns the far roof slab from 22.50 to 22.95 m and does not reintroduce thin posts at distant viewing ranges.

Only 16 roof-height control points changed, affecting 40 of the 304 far triangles. The raw FBX diff preserves all other fields, including UV, normals, materials, references and indices. A clean Blender readback kept 304 non-degenerate triangles with exact UV and indexed topology; decoded corner-normal max absolute delta was 5.96e-8. The test used the separate middle candidate with the prior UV repair. Both underlying builds remain separate from the original. Four roof-section samples agree at 22.95 m; two lower court samples did not change.

The silhouette intersection over union against LOD1 was checked on 16 orthographic views (eight azimuths, elevations 5°/18°, 0.28 m ray spacing). Worst agreement improved from 96.80% to 98.53%; 14 views improved, two were unchanged. All 5,476 newly hit silhouette samples were inside the middle reference, with no lost matching samples. The clay image compares geometry only.

This is offline Blender/FBX evidence for a targeted patch, not completed model acceptance. No edited FBX, original archive, Editor import, game validation, package or release accompanies this commit.
