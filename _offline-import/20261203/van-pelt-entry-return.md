# Van Pelt Library — far entrance volume restored

![Matching model views from the southeast: LOD1 reference, original LOD2, and repaired LOD2](van-pelt-entry-return.jpg)

The native main and middle meshes agree on a south entry body 12 m wide, 5 m tall, front plane at y = −18.5 m. The prior far surface was as much as 3.70 m behind that plane. The repair adds four visible quads (eight triangles) for front, sides and roof, with short returns to the existing far wall. The bottom is deliberately omitted because it would be coplanar with the existing plaza. Original FBX geometry, attributes, material references and UV array prefixes are preserved; the four additions use isolated atlas tiles with 16-pixel guards sampled from the near maps. This preserves the street-level setback outside the entrance. The nearby small middle-detail awning is simplified rather than promoted to the far mesh.

Blender 4.3.2 reopened all five FBX files (97,776 / 45,720 / 84 body triangles; 1,444 window triangles per separate mesh). There was no change in 1,848 outside-entry depth probes. All 1,225 entry front probes matched the middle reference; all 441 entrance roof probes hit the intended 5 m plane. Sixteen silhouette views did not add new outside hits or lose prior hits. Original maps outside the guarded entry tiles are unchanged relative to the fascia trial. Candidate LOD2 FBX SHA-256: 0436e71f065e027e81e9ee69557766ce22502c29d33e860ee4572209b2e079c6.

The short roof trim at the ends remains for final appearance review. Offline model evidence only; no asset or Editor/game result published.
