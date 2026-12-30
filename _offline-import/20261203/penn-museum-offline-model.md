# Penn Museum — offline model verification

[Before and after: roof, rear and entrance](penn-museum-offline-model.jpg)

- Reprojected native LOD1 materials onto the distant rotunda and entrance roofs, the curved drum, and the entrance frontage. This removes atlas bleed and the dark drum band, and restores the light stone surround in the distant view. The entrance detail is baked at LOD2; it is not additional geometry.
- Localized atlas and UV changes on 176 far faces; positions, triangle indices and corner normals remain unchanged. The updated atlas blocks are isolated from control faces. A separate survey-derived roof trial was not substituted into the whole model.
- Blender 4.3.2 reopened five FBX files; ten PNG maps decoded. Three body meshes remain 5,408 / 4,376 / 294 triangles. A sixteen-view whole-body LOD comparison kept 99.51% worst silhouette overlap, with no newly lost or outside samples.
- Draft evidence only. No model binaries in this commit, and no asset editor, game acceptance or release test.
