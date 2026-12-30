# Penn model baseline cross-check — 2026-12-16

Compared all 16 cleaned building candidates with their corresponding repaired archives. No file was missing or added across the 236 FBX and PNG members checked. For all 76 FBX files, the geometry and its UV/normal data, model records, materials and connections matched. All 160 PNGs matched the archive in decoded mode, dimensions and pixels; 33 differed in encoded bytes. All 16 have the expected five main and five far atlas files by name. These checks do not establish game texture assignment or equivalence of other package files.

Verified that the 76 stored Blender readbacks refer to the exact FBX bytes in these cleaned candidates. All were single-mesh readbacks with one UV layer. The applied screen found no zero-area polygons at the 1e-10 m² threshold and no same-winding polygons with identical quantized vertex loops at 1 µm resolution. This does not rule out other forms of overlap or establish visual continuity.

Keep these assets as the reference baseline. The newer localized candidates (including Quad Ward dormer materials and Steinberg–Dietrich roof shapes) are distinct from this archive cross-check. No asset was changed or pushed and no Editor/game/release step was run.
