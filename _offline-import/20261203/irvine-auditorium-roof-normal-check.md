# Irvine Auditorium 7×7 — far roof diagnosis, not accepted yet

Five FBX members from the approved offline archive reopened in Blender 4.3.2: body 19,196 / 16,088 / 562 triangles, window overlay 518 at both near and mid. No zero-area geometry, same-facing duplicates at six-decimal world-coordinate comparison, or nonfinite/out-of-bounds UVs at tolerance 0.00001. All ten textures decoded (near/mid 4096², far 1024²; preserve actual RGB/RGBA layouts). Different file hashes are not a missing roof revision: each body tier is equivalent to the previous low-wing roof revision at the oriented face / world-space normals (five decimals) and UV (six decimals) comparison. Far silhouette minimum IoU vs mid is 97.15% across the tested sixteen 0.5 m grid projections; that is a coarse outline metric, not a surface/texture pass.

Most collapsed UV triangles in near/mid correspond to an authored dark material swatch (10,658 of 10,744 and 7,622 of 7,660) and total only 1.33% / 1.00% of surface area. Preserve them. There were no collapsed UVs in the far body.

[Same-angle body tiers and far roof normal map isolation](irvine-auditorium-roof-normal-check.jpg): the prominent speckling and shading bands on the high central roof diminish markedly when bypassing the far normal map with visibility, geometry, camera, lighting and base color fixed. Some geometric faceting remains. This isolates a contribution from the far normal chain; it does not yet distinguish faulty texels from an atlas/tangent mismatch. Target that roof area, with the low wing, green spire, dormers and walls as controls. A global bypass is not a production change.

Sources and assets unchanged; only evidence added to this draft. No Editor, game test, or release.
