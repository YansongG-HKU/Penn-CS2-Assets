# Steinberg–Dietrich Hall — offline model acceptance

Three roof volumes on the south side return to the far tier, and the long north façade keeps its vertical window bands. The roof repair preserves the original mesh elements, UVs and tangent frames. The north façade uses a colour projection from the middle-detail model only on its two existing chart faces; the other texture regions and channels are unchanged.

- Blender 4.3.2 reopened all five FBX files. Body triangle counts are 24,820 / 14,812 / 350, from 320 in the old far version; each independent window mesh has 326 triangles. No zero-area faces, same-facing duplicates, out-of-range UVs or line-collapsed UVs were found by the defined checks. Legacy point UVs are unchanged. Ten files decoded and all five shared texture aliases resolve.
- Across 16 views, the worst silhouette overlap improved from 97.17% to 99.15%, with 3,641 recovered reference hits and no sampled losses or new hits outside the reference.
- The north colour projection used 82,800 valid rays and changed 41,411 atlas texels without touching another face’s owned texels. The emission map was untouched. In the night check, the north and south p95 distance between a far luminous point and a visible reference window was 0.15 m, with no sampled point more than one metre away. The east and west far maps had no positive luminous samples in that check.

![Matched Blender comparisons of roof volume and north window bands](steinberg-final-offline-model.jpg)

Only model-stage evidence. No model binaries, asset-editor import package or in-game verification.
