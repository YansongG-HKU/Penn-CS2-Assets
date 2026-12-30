# Claudia Cohen Hall — offline model verification

[Before and after: roof and upper window row](cohen-final-offline-model.jpg)

- Corrected flipped normal texels on 20 distant roof and gable triangles. The slate roof is no longer rendered black, without changing LOD2 mesh, UVs or base colors.
- Tucked 27 repeated upper windows and their trim under the game model's existing eave at near and medium distances. Kept the lower rows, roof geometry and footprint unchanged. Cleared 3,674 residual dark pixels above those windows from the shared roof color map, without changing non-roof-owned texels. This is a practical model simplification, not documentation of the original building's attic construction.
- Five FBX files reopened and ten PNG maps decoded. Near/mid/far body counts remain 14,522 / 9,266 / 96 triangles; 216 window-overlay triangles in each applicable tier. The 16-view worst far/mid silhouette overlap improved from 99.40% to 99.60%.
- Draft offline verification only. No Editor, in-game acceptance, release package or model binaries in this update.
