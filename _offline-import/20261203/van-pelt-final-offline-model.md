# Van Pelt Library — offline model-stage acceptance

![Matched entrance and end views: LOD1 reference and repaired LOD2](van-pelt-final-offline-model.jpg)

Completed the entrance volume, corrected the far upper end-wall depth, and restored a continuous pale fascia around the long sides and both ends. The final pass remapped just the two end-wall quads and used two independent texture regions with 16-pixel gutters. The existing FBX vertex, index, edge and normal arrays are unchanged from the entrance candidate; pixels outside the two end-wall regions are byte-identical when decoded. Smaller awning details stay simplified at distance.

All five FBX files reopened in Blender 4.3.2 (97,776 / 45,720 / 84 body triangles, plus two window meshes of 1,444 triangles); no zero-area triangles below the defined threshold, exact same-facing duplicate triangles, or out-of-range UVs. Ten PNG maps decoded. The repaired entrance retains the near/mid reference plane at all 1,225 front samples, with unchanged results at 1,848 outside-entry controls. Sixteen silhouette views retained all previously shared sample hits, recovered 287 and added no out-of-reference hits; minimum overlap 98.76% compared to 98.63% before. Identical camera comparisons show that the color strip now turns both corners.

Final LOD2 FBX SHA-256: ed3ee69941e5b6c2eccbc3d35db274cee9b3a1a0a3e1fa4c7faf7b1a0310844e. Final LOD2 BaseColor SHA-256: 64e031273a950b3f982339e373d325041824156290b3c19963a53a239c8a15b6. The near/mid point-sampled details and documented microscopic triangulation slivers remain unchanged. **Offline model stage only:** no Editor import, in-game checks, release, or binary upload.
