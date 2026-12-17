# Fisher Fine Arts Library: offline model check

![Mid reference, earlier far, and repaired far model](./fisher-entrance-and-far-model.jpg)

The entrance previously lost its gable at far distance. The candidate replaces the flat roof with the pitched entrance and returns verified against the reopened mid-distance model. The same far file retains the earlier restoration of the five rotunda dormers. The near and mid meshes and their window submeshes are unchanged. The further simplification of the rotunda and darker underside shadow remain visible from some angles.

- Five FBX files reopen: 15,816 near, 12,264 mid, 686 far body triangles, plus 398 window triangles each for near/mid. No collapsed UV triangles, exact same-facing duplicate faces, or zero-area triangles in the readback scan. Retains the 64 × 48 m footing and pivot.
- Entrance grid: 483 sampled heights compared with the mid-distance donor. Maximum mismatch fell from 2.50 m to under 0.004 mm. The prior 664 triangles outside the entrance alteration match, with identical per-corner UVs and below 0.007 mm position drift. In 16 comparisons against mid, the worst whole-building silhouette overlap was 97.95%, versus 95.80% before the entrance/dormer work; no new sampled silhouette outside the reference and previous far silhouette combined.
- All 10 PNGs decoded; this geometry pass did not repack or change the maps. The already-isolated far roof normal correction changes 10,444 pixels from the source catalog texture; the other nine images are unchanged. Test is Blender FBX readback and matching renders. No Editor, in-game lighting test, packaging, release, or binary model upload.
