# Quad Ward: restore the far dormer roof finish

![Same camera and lighting; middle tier, before and after](ward-dormer-material-comparison.jpg)

The 4 dormer roofs were light in both near and middle meshes, but sampled a dark main-roof swatch at the far LOD. Their 16 slope faces now sample two shaded roof texture tiles taken from matching middle-tier faces. The tiles occupy previously unsampled regions of the far atlas with a 12 px edge pad and >16 px separation from existing UV coverage. Their control/emissive values retain the original sampled values. Textures outside the two new tiles remain byte-identical after decoding.

Blender reopened 298 positive-area triangles. Positions and corner normals matched exactly, as did all 282 other face UVs. No changes to the main roof, brick, windows, top silhouette, or near and middle tiers. Far model candidate SHA-256 `07d230773c07e07cc7529c44574fe2efaa909e3367fec2b159affd80edf8df08`.

This draft contains the visual receipt only, not model binaries. Separate gable accents and other model checks remain open; no Editor, game, or packaging test.
