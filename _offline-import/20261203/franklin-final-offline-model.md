# Franklin Field — offline model verification

[Grandstand row comparison and whole asset render](franklin-final-offline-model.jpg)

- Restored row definition on the distant lower and upper seating terraces from five and ten native LOD1 elevation transitions, respectively. Baked material detail only; the 352 selected terrace polygons retain their original geometry, and no field, track, entry or façade UV changed.
- New textures use two guarded, vacant LOD2 atlas tiles. Pixels outside those tiles remain identical to the baseline. The 30×20 lot trial retains its original centered bounds and origin; the game has not placed the lot.
- Blender 4.3.2 reopened three FBX files; ten PNG maps decoded and five LOD1 shared texture references resolve. Near/mid/far triangle counts are 16,048 / 9,142 / 4,018. The worst sampled whole-stadium silhouette overlap stayed at 99.16%.
- Draft offline evidence only. No model binaries, Editor import, in-game routing or acceptance test, or release package in this update.
