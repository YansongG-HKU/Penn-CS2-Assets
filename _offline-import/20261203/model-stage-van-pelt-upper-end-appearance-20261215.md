# Van Pelt Library: far upper-end appearance, 2026-12-15

[Fixed-camera whole building and corner comparison](./van-pelt-upper-end-comparison.jpg). This follows the [portable geometry readback](./model-stage-van-pelt-upper-ends-20261215.md).

Blender daylight render of original far FBX (171ae57c…) and corrected far FBX (5fd519a8…), on the same camera and light rig with the same source far base color and tangent-space normal. The bottom-right mid-LOD frame is a geometry reference, not the same texture atlas. Both far FBX versions read back as 76 triangles. The correction moves only the upper end walls 0.30 m toward their mid-LOD reference; the lower setback, topology, UV, and source texture bytes are unchanged.

This is a small silhouette change at whole-building scale. The zoomed corner does not exhibit a new visible seam in this view. The far mullions are still intentionally simpler than the mid model. Other maps, lighting and angles are not signed off; no new model binary, Editor import, game test, packaging, or release.
