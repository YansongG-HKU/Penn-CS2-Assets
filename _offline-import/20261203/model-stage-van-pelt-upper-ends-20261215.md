# Van Pelt Library — far-model upper end walls

Read the pinned cleaned source ZIP `886a4d6dc26faab6e2bbf9aaaf528b69484bf92cec7305ad7f40096a992602c3` and far FBX `171ae57c9319bcc8dea6a4f47f3250917fd5da4c458303bf1c0aa53559b9adc5` in Blender 4.3.2. Paired rays through the two short upper walls showed a repeatable setback mismatch. Distinguish this from side-on rays that intersect other parts of the building and from the intentional recessed first storey.

Candidate moved only 12 upper-tier vertices, the short ends at x=±66.5 m to ±66.8 m. The source FBX parsed tree is unchanged except the Vertices array: UVs, topology, original properties/references and all other vertices, including the entire recessed base, are unchanged. Fresh Blender readback: 76 triangles, identical overall bounds, zero geometric degenerates.

Across sixteen views at 0.5 m probe spacing, worst silhouette overlap versus LOD1 increased from 98.63% to 98.76%; no added missed or exterior hits on this grid. Median perpendicular difference at the end walls decreased from 0.300 m to below 0.00002 m in the chosen samples. Whole-building worst p95 depth was still about 2.07 m, so this does not close the other differences. The ±67.0 m alternative slightly improved worst p95 in this test but shifted the sampled wall about 0.20 m beyond the matching middle wall; prefer the smaller source-supported move. Retain both reversible candidates, no rebake.

Selected local FBX SHA-256: `5fd519a8913e49e971d6019725c035ff6cc695618cd50e52dce4e9a7db0e694f`. Render appearance and transition remain open. No binaries/package uploaded and no Editor/game run.
