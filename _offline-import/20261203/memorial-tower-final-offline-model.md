# Quad Memorial Tower — offline model acceptance

The far tier restores 40 native crown merlons and their supporting cornices, plus the two annex dormers, both chimneys and the gable trim. The annex ridge moves from 19.50 to 18.275 m to match the middle-detail model. The exterior wall and roof eave coordinates are retained to avoid disturbing the existing window layout. The existing roof UV islands were retained, with the authored tangent-space frames rotated only on the four changed roof-slope triangles. The restored dormer panes retain the old emission pattern through isolated atlas patches.

- Blender 4.3.2 reopened all five FBX files. Body counts are 12,692 / 10,364 / 1,068 triangles, from 472 in the original far tier. No zero-area faces, same-facing duplicates or out-of-range UVs were found in the defined checks. Native near/mid meshes and separate window FBX files remain byte-identical. Ten maps decode and the five shared LOD1 texture aliases resolve.
- Across 16 views, worst silhouette overlap rose from 94.40% to 96.71%; 579 reference sample points were recovered, with no sampled losses or newly gained points outside the reference.
- Four-direction Blender emission sampling found no new off-window bright hits. One of 2,582 previously matched north-facing sample points changed; all other previously matched points were retained. This is not a game-shader check.

![Middle-detail reference and before/after far-tier comparison](memorial-tower-final-offline-model.jpg)

Only model-stage evidence. No import package, model binaries, editor import or gameplay acceptance.
