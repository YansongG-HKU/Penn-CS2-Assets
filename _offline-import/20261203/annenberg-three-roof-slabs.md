# Annenberg Center: three inset roofs recovered in the far mesh

[Same-camera before/after and mid-tier reference](annenberg-three-roof-slabs.jpg).

The near and mid models put both wing roof slabs at 14.35 m and the lower link slab at 12.35 m. The cleaned far file only used 14.0 / 12.0 m for those planes. Recovered the three simplified inset slabs, using the near/mid model's footprint as internal reference, retaining original eaves, tower and street-level details. This is cross-LOD alignment, not a measurement of the actual building. Three top-and-side mesh patches add 30 triangles (180 → 210). Existing indexed geometry, normals and UVs are exact after raw FBX append; the new faces use swatches and area-mapped interiors of their existing roof charts. Atlas pixels unchanged.

Blender reopened the source and new FBXs. 16 viewpoints, 293,712 sampled rays: 44,534 hits on new faces, all reduce the depth error versus mid; 44,499 within 6 mm, no new hits outside the mid silhouette and no existing far hits lost. Mid-covered / far-missed rays 768 → 154, 11 viewpoints improved, 5 unchanged. The remaining 154, the tower's material variation and full appearance checks are not closed. No Editor step, game check, packaging or binary upload.

Source far SHA-256: `b8fb410574b7809fdae7eb602a0e0630264c55b1033de4889e8c5032bb0dedca`. Cloud candidate SHA-256: `f64339e5103f1b2c23d4985f5be59a154cc2b2e44648725b37ef4dd4f5fc927a`.
