# Hill College House: last collapsed UV faces on the grass edges

![Identical local Blender crop and UV layout diagram](hill-grass-edge-uv.jpg)

The cleaned candidate retained four point-mapped triangles per near and middle tier, on the two thin ends of the grass edge at X = ±37.70 m. This local trial unfolds each pair into a two-triangle chart around its original atlas anchor. No new textures were baked. The original five near/mid maps are copied unchanged. The seven-texel local neighborhoods are constant in Normal, MaskMap, Emissive and ControlMask; BaseColor is the same green patch.

- Near 36,198 and middle 23,142 triangles; collapsed UVs 4/4 to 0/0, with exactly 12 corners changed per tier. Far already had zero and was not touched.
- Direct FBX comparison found changes only to UV and UVIndex. Independent Blender 4.3.2 reopened both candidates and found identical topology, world-vertex positions and split normals, no zero-area geometry, no remaining collapsed UVs in the two body meshes.
- Original appearance: the fixed-seed 720×364 mid-view comparison, with the same camera, color and normal maps, had zero changed pixels. This is one offline crop, not a runtime mipmap or material acceptance.
- Trial SHA-256: main `7d97a00bd12a08658d0cdf6d9aceb4ea8fce9f0b0268b7ef86645bc39f839c37`; mid `8c7c61dd1c7bf9249a37d6dcda9f180b8875869f305a60b7670ed55aee78e0f0`. The bridge/planter geometry and windows remain untouched; near/mid/far upper silhouette differences are a separate issue. Local FBX only, no binaries added to the PR, no Editor, package, merge, or release.
