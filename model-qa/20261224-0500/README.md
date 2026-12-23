# 2026-12-24 offline model QA candidate

Model-only inspection branch; **not an import, game, package or release approval**. Branch is based on pinned public source commit `3a7097a0ef154f454e0ce67da0b26c37c26bfed4`. Separate source variants must not be merged indiscriminately. Native window meshes use material-free, independent room UV geometry; reported ray probes are Blender geometry checks, not in-game illumination.

| Asset / source scope | Body Main / LOD1 / LOD2 triangles | Native Win Main / LOD1 / LOD2 triangles | Proven model result |
|---|---:|---:|---|
| Steinberg Dietrich, public source near/mid + exact Dec19 far repair | 24036 / 14028 / 1248 | 330 / 330 / 330 | 163 groups, 2310 far backing probes; source masonry mass recovered, four panes corrected. Later historical near/mid variant remains separate. |
| Quad Ashhurst, pinned public baseline-derived repair | 10590 / 7854 / 148 | 148 / 148 / 152 | 74 groups each tier, 1064 far probes, 4 dormers restored. Later historical source not substituted. |
| Quad Baird, pinned public baseline-derived repair | 9726 / 7242 / 148 | 134 / 134 / 138 | 67 groups each tier, 966 far probes, 4 dormers restored. Later historical source not substituted. |
| Houston Hall, exact Dec21 far checkpoint compatibility | unavailable / unavailable / 232 body +12 lot | source near/mid 204 each / 204 far | 102 groups, 1428 far probes; near/mid body linkage remains open. |
| Van Pelt, canonical roof-cap variant only | 97776 / 63048 / 54 | 1444 / 1444 / 1444 | 722 groups, 10108 far probes on both independent canonical 40/54 variants; later 76-triangle trial kept separate. |
| Irvine Auditorium, exact Dec22 pruned mid with narrow source component restoration | current near/far unavailable / 14504 mid | source 518 / 518 / current far unavailable | Four arch components (187 triangles) restored, all 18130 re-read window-region ray positions within 21.43 μm, four same-depth normal ties. |

New binary identities (SHA-256):
- Steinberg far body: `27377142b904bae2cc9482dfe8de66f62c6c10599fb504315ee1e195b813d7f1`; far Win `ec370480cfbec0bbe845ac50d6c8522f6ac17d072d99a84f33addfe6b7ea610f`.
- Ashhurst far body: `19cbea0ebbde5f3d0f981294e0f797ed1a0bdd1fb5ee397b3eefc052f7eadc35`; far Win `cb414004dbb90146d61f2935114a6600956b793e7f975e921c6b051c220943f2`.
- Baird far body: `31c1e806329d879a088e29560088ba8d1f7d58299566957f3108a008256529a2`; far Win `7c426cbae1b93e42dcb84dff31c5a982c3999e80eed185f39e0d4af954334a32`.
- Houston far Win: `aea7a54003fedc79373317a152659007bb5bead411619e35f649df948ab8dc5a`.
- Van Pelt canonical far body: `248dad1ab9f0ae3a8bc3ed923849b10b586fe7b3b31673920b8586a5cd180f5e`; far Win `a70dcbf7e17d64e34ba9690eb4f392a408f30f83e0731d156f6abfbb61168607`.
- Irvine repaired mid body: `3cd4f77f67381f746e60fa1333bacdc32d1893a6dc77b609359441ab6a67a2aa`.

The user-delivered complete scoped offline package contains model data, textures, source proofs and visual comparison boards. Its SHA-256 is `f2fcd372905a6865e16d8cb650631c9efa38ab58bbf90f1077c716efcdb8320d` (67,413,402 bytes). Any binary files separately uploaded here are staging-only and must not be treated as complete editor import packages until the companion textures, source lineage, prop/grass/lighting requirements and editor/runtime validation are resolved.
