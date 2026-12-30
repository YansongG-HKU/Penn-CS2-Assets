# Houston Hall — offline model acceptance

The two-story projecting bay windows remain visible in the far model. Four bay-facing triangles use separate UV charts, isolating their damaged normal texels from the shared atlas. Color and emission detail were resampled from the middle-detail façade. The two south cornice faces on each wing also use separate UV charts so the window-light correction does not accidentally alter the shared base-color chart or unrelated parts of the building.

- Blender 4.3.2 reopened all five FBX files. Body triangle counts are 14,104 / 9,484 / 544; separate window meshes have 204 triangles each. No zero-area faces, same-facing duplicates or out-of-range UVs were found in the defined checks. World geometry and the 16-view silhouette comparison were unchanged (99.60% worst overlap with the middle tier). Ten maps decoded and five shared texture aliases resolved.
- After the bay repair, a south-facing comparison identified 384 bright samples more than one metre from a visible middle-tier window. The isolated emission correction reduced this count to zero, preserved all 1,939 already-matched south samples and left the other three directional sample sets unchanged. Near-edge differences remain; this is an offline texture/geometry check, not a game-shader test.
- The day panels compare the pinned original with the corrected far model. The night panels isolate the lighting correction after the bay restoration.

![Day and night before/after detail](houston-final-offline-model.jpg)

Only model-stage evidence. No model binaries or asset-editor import package was pushed, and no editor or gameplay test was performed.
