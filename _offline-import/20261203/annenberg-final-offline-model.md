# Annenberg Center — offline model acceptance

The far tier restores two side roof slabs and the recessed centre slab. The plaza entrance canopy and all original far mesh elements retain their indexed geometry, normals and UV coordinates. The three slabs add 30 triangles and reuse the original material atlas; no new texture bytes are required.

- Blender 4.3.2 reopened five FBX files. Body triangles: 28,248 / 17,904 / 210, with 418 triangles in each independent window mesh. The defined checks found no zero-area triangles, same-facing duplicates, out-of-range UVs or line-collapsed UVs. Ten texture files decoded and five shared texture aliases resolved. Near/mid point UVs are unchanged.
- Across 16 whole-building views, the worst silhouette overlap improved from 97.85% to 98.65%. The repaired far mesh recovered 800 reference samples, with no sampled losses and no new samples outside the reference. In a separate roof test, 44,499 of 44,534 sampled roof hits were within 6 mm of the middle tier.
- In Blender’s four-direction night check, 95% of the sampled bright points in each direction fell within 0.15 m of a visible middle-tier window point; no sampled bright point was farther than 1 m. This was a geometry and texture check, not a game shader test.

![Matched before-and-after renders of the three roof slabs](annenberg-final-offline-model.jpg)

Model-stage evidence only: no asset-editor import, gameplay test, model binaries or new package.
