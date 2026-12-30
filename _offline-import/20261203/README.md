# Penn CS2 offline import packages

Cleaned staging candidates, not game-ready mods or Paradox Mods releases; Editor acceptance pending. Existing Git LFS rules for FBX, PNG and Blend are unchanged. These archive ZIPs are ordinary Git objects under this staging path. Not a byte-for-byte archive of originals; retain originals. No third-party reference packages are bundled.

| Package | Bytes | SHA-256 |
| --- | ---: | --- |
| [Franklin-Field-CS2-import-OFFLINE.zip](Franklin-Field-CS2-import-OFFLINE.zip) | 525087 | `b9cf50703391ad18d3cd9492621e3b1f1a565b8d97dc050c90f7394d1a489b28` |
| [Quad-McClelland-CS2-import-OFFLINE.zip](Quad-McClelland-CS2-import-OFFLINE.zip) | 2544136 | `69250443e592247eff9c6fd89e10d27490125092c4fab7e4c5ed9bf7c735b59c` |
| [Van-Pelt-Library-CS2-import-OFFLINE.zip](Van-Pelt-Library-CS2-import-OFFLINE.zip) | 4909035 | `886a4d6dc26faab6e2bbf9aaaf528b69484bf92cec7305ad7f40096a992602c3` |
| [Quad-Warwick-CS2-import-OFFLINE.zip](Quad-Warwick-CS2-import-OFFLINE.zip) | 7243010 | `f0c2954aa43d7b1b58ea018cebd4c598823e86baa274d051c281b052b1d63a52` |
| [Hill-College-House-CS2-import-OFFLINE.zip](Hill-College-House-CS2-import-OFFLINE.zip) | 7250631 | `71e5431131ad9cb6e27231a49ba9b0a6ed9cf038b767df905c8eda9896c6ddca` |
| [Quad-Memorial-Tower-CS2-import-OFFLINE.zip](Quad-Memorial-Tower-CS2-import-OFFLINE.zip) | 8193354 | `4cb6e365bc56e8eb011dd72a1b496e6a4d3019bc85e6b288c4f59fec1a4a962f` |
| [Penn-Museum-CS2-import-OFFLINE.zip](Penn-Museum-CS2-import-OFFLINE.zip) | 9116849 | `8a183e10eb9f96e1111d7954d2749f19fb717282c6b6a7523a4e1ee3931fed42` |
| [Annenberg-Center-CS2-import-OFFLINE.zip](Annenberg-Center-CS2-import-OFFLINE.zip) | 10488567 | `a5f2a0decad417869efc9c02fdd67eaf58c7f82bce00d633e7ad1127844d24a3` |
| [Wistar-Institute-CS2-import-OFFLINE.zip](Wistar-Institute-CS2-import-OFFLINE.zip) | 2329917 | `560547408d75850e4789753315495fa1e319cca35543774fd2fd8540f5eadfdb` |

## Source notes

- Penn — Quad McClelland compared the game-asset footprint against [OpenStreetMap way 320602420](https://www.openstreetmap.org/way/320602420); © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The original explanatory overlay is not in the import package.
- Penn — Wistar Institute references a [Philadelphia municipal footprint layer](https://services.arcgis.com/fLeGjb7u4uXqeF9q/arcgis/rest/services/LI_BUILDING_FOOTPRINTS/FeatureServer/0) (OID 494057), [NOAA point-cloud dataset metadata](https://noaa-nos-coastal-lidar-pds.s3.amazonaws.com/entwine/geoid18/9848/ept.json), [Penn Facilities](https://facilities.upenn.edu/maps/locations/wistar-institute) and [Ballinger design information](https://www.ballinger.com/design/robert-and-penny-fox-tower/). Source point clouds, GIS extracts, screenshots and documentation are not included.

See [the import gate](editor-import-gate.md). For this staging snapshot, seven Penn packages still need another large-file transfer route: Claudia Cohen Hall, College Hall, Fisher Fine Arts Library, Houston Hall, Irvine Auditorium, Quad Ward and Steinberg–Dietrich Hall. No pointer substitutes.
