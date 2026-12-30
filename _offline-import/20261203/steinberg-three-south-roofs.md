# Steinberg–Dietrich Hall: far-LOD south roofs

![Before and after under the same Blender camera](steinberg-three-south-roofs.jpg)

LOD0 and LOD1 resolve three south roof tops at Z=21 m. The prior far mesh stops their volumes at Z=18 m. This offline candidate restores the three roof volumes with 30 triangles, preserving the 320 preceding faces and the texture files. Roof tops sample their corresponding existing atlas regions. The main roof and entrance stay unchanged.

350 triangles reopened in Blender. Across 357,744 rays and 16 views, 17,681 samples hit restored faces, all with better depth against LOD1. Mid-only silhouette hits decreased from 2,576 to 122. No added face was sampled outside or in front of the reference under the test tolerance, and no original silhouette hit was lost.

Candidate SHA-256: `c47a8528d286b8721c41b8ee1577fb5ceebdd23fd5e1b62453da1c3d1738bba2`. No model or texture binary included in this evidence commit. This is not full model acceptance or an Asset Editor/game test.
