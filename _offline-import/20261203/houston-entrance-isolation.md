# Houston Hall: isolate distant entrance texture charts

Two near-black entrance panels in the far mesh become normally lit with the normal map disabled. The exact four exterior triangles (436/437 and 492/493) share UV regions with larger façade faces and some return faces, so a direct selective texture edit was rejected.

The model candidate moves only their 12 UV corners into two guarded 44 × 69 tiles in the 1024 atlas. They are half-resolution copies; color is box filtered, packed maps and emissive use nearest sampling, and only backwards-pointing source normals in the copies are neutralized before downsampling. UV orientation is unchanged. The source charts, geometry, original other model components and original texture pixels outside those tiles remain intact. Blender re-read all 544 original nondegenerate triangles with exact original indexed topology, world positions and decoded normals.

In the matched southeast render, 1,591 and 1,601 selected entrance pixels were below mean RGB 15 before, versus zero and zero after. In the northwest control image, 61 of 277,400 pixels differ by only one 8-bit RGB level, none by more. This is a targeted normal-shading repair; it does not remodel the doors, certify the other far-normal coverage, or validate mip behavior in the game.

Offline Blender evidence only; no asset binary, package, release or Editor testing was submitted.
