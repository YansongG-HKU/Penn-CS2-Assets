# Van Pelt Library — offline model review

![Southeast and northwest views of all three levels](van-pelt-three-lods-audit.jpg)

- Exercised five actual FBX files in Blender 4.3.2: 97,776 / 45,720 / 76 body triangles; two separate 1,444-triangle window meshes. Ten original PNG maps decoded. All five meshes share the origin; no zero-area triangles under the stated 10⁻¹⁰ m² threshold, exact same-orientation duplicate triangles, or UV values outside [0,1] at 10⁻⁵ tolerance.
- The 12 upper end-wall vertices in the far candidate move 0.30 m to align with LOD1; existing street-level setbacks, UVs, and non-target FBX arrays stay unchanged. The 16-view half-meter-ray minimum silhouette agreement improves from 98.63% to 98.76%, with 287 recovered hits and zero lost or newly outside hits. This is an offline comparison, not an editor result.
- Main/LOD1 inherit point-sampled detail (5,892 / 5,820 triangles). Four additional ~1.19×10⁻⁷ m² collinear-UV slivers per tier come from triangulating four six-vertex threshold-edge polygons with intermediate points along a straight edge. They are distinct from broad unsampled exterior faces and are unchanged.
- Model appearance is not yet signed off: the far candidate loses the light roofline trim and reads darker at the entrance. Check the fascia and setback in matched near/far views before deciding whether the remaining difference should be baked or modeled. Window overlay and gameplay materials not represented in these previews.

Evidence only; no model, reference package, Editor import, in-game test, or release in this commit.
