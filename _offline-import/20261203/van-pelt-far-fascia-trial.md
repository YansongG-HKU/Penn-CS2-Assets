# Van Pelt Library — far roof fascia trial

![Matching LOD1 reference and LOD2 before/after views](van-pelt-far-fascia-trial.jpg)

The existing LOD1 light fascia occupies roughly z=26.5–28.0 m and projects about 0.4 m beyond the upper wall. The far mesh is intentionally flat there. An orthogonal ray projection from the existing LOD1 color map restored the light strip on the far wall without adding geometry. Four walls were sampled; 6,977 LOD2 color texels changed after excluding 681 texels sharing a 16× box-filter cell with non-target faces. No sampled non-target cells change at 1×, 2×, 4×, 8×, or 16×. This does not test the editor's texture filtering. The candidate FBX, UVs, and nine other PNGs are byte-identical to the previous test. Corrected LOD2 BaseColor SHA-256: a8311688b2f7358be15b87e32d1857565161d21b8185b01701dc2129cd3b4f3f.

Matched Blender renders restore the long light stripe. Small end returns are incomplete where the existing atlas guard forced an exclusion, and the entry setback/material is still open. Evidence only; no model files, import, or release.
