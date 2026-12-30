# Penn College Hall · far turret geometry and material

The 284-triangle far candidate restores six roof turrets, versus 152 triangles in the original far body. The tested 16-view minimum silhouette agreement with LOD1 improved from 0.9717 to 0.9866; 506 previously missing probes were recovered, without newly projecting outside the middle silhouette.

Two matched-angle shader previews showed that the added caps had inherited green roof colors. Twenty-four cap triangles now point to a separate, padded atlas tile with the warm red sampled from the corresponding LOD1 caps. This is a translation in UV space, so geometry, corner normals, tangents, and all other UVs are unchanged. All original atlas pixels outside the 36 × 48 tile are unchanged. Blender independently reopened the modified far FBX: 284 triangles, no zero-area triangles, collapsed/out-of-range UV, or exact same-facing duplicates. The dark collars are not yet corrected.

All three body tiers and four original window/glass pieces reopened; ten PNG maps decode. The main and LOD1 bodies contain existing point-sampled UV faces (15,848 and 7,272). Their visual role must be classified before the whole asset is called complete; no mass UV change was made. [Matched-camera preview](college-hall-far-turrets.jpg). No Editor/game validation or release, and this commit includes no model or map binaries.
