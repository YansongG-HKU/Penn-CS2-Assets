# Penn College Hall · sandstone turret bases and offline acceptance

The six far turret bases were using a dark green atlas region. Moved 96 collar and shaft triangles to a padded spare tile, using the sandstone tone observed on the matching LOD1 faces (pooled median RGB 142/118/86). Geometry, corner normals, tangent frames, red caps, surrounding roof and all original pixels outside the replacement tile are unchanged. A same-camera crop separates the corrected masonry from the real cast shadow. [Detail comparison](college-hall-sandstone-detail.jpg).

The modified far FBX reopens with 284 triangles and no exact same-facing duplicate, zero-area face, collapsed UV or out-of-range UV. Main and LOD1 bodies remain the existing 113,150 and 80,618 triangles; their four independent glass and window parts also reopen. Ten PNG maps decode.

Existing zero-area UV mappings in those two bodies are preserved, not counted as textured islands: every flagged triangle is a single point, 0.57% of main physical triangle area and 0.44% of LOD1. Over 24 exterior ray views they account for 4,610 of 494,698 main surface hits (0.93%) and 3,327 of 494,408 LOD1 hits (0.67%), with stone trims and dark roof details apparent in atlas and geometry samples. They are not treated as missing textures or a reason to replace the mesh's entire UV set. This is offline model-stage acceptance only; Editor tangent/material behavior, glass and window bindings remain unverified.

No model or map binary included, and no Editor import, game validation, packaging or release.
