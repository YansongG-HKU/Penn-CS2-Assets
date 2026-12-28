# Hill College House 全部 17 个成员复验

[北缘修正](../20261227-hill-north-curb/) · [前后同镜](../20261228-hill-verified-and-penn-sections/Hill-rim.png) · [剖面记录](../20261228-hill-verified-and-penn-sections/) · [逐成员摘要、引用与尺度](archive.json)

北缘试件 ZIP 实测 **6,598,155 字节**，比当前完整件少 174 字节。两包分别从三档 FBX、10 张独立贴图和一份共享设置重建，对 34 个归档条目逐一解压并校验 CRC、文件长度和 SHA-256。压缩档内仅有 `ProjectFiles/HillCollegeHouse/` 下的 17 个文件。同镜图、台账和复验工具不进导入包。

| 版本 | 目录字节 | ZIP 字节 | ZIP SHA-256 |
|---|---:|---:|---|
| [完整候选](../20261227-penn-window-precision/) | 7,319,685 | 6,598,329 | `3b3ad9bd47a8bf22dbc4424f69dbaf2549709ae5691b2b72faabd7ed087e758a` |
| [北缘独立试件](../20261227-hill-north-curb/) | 7,319,541 | 6,598,155 | `e73b11b3d9014f28b30cac3f30511e7d5d1ef092ad2f13758367bf3408792cc3` |

## 复验结论

- 独立差量只替换 `NA_HillCollegeHouse_10x6_LOD2.fbx`，其中压缩数据从 16,389 减至 16,215 字节。主体近中远为 36,198、23,886、486 面，三档窗层各 540 面。6 份 FBX 均是米制（100 cm），+Y 向上。所有 PNG 引用只含文件名，主体三档的引用均能解析。窗层没有自带贴图引用。顶点与 UV 坐标均有限，FP32 与模拟 FP16 下 UV 零面积及转向变化均为零。
- 五张 4,096 方图供近档及中档共享，另五张 1,024 方图供远档。各图逐块校验 PNG 校验和、解压行长和过滤码。已核实本轮缺失的近档法线贴图，重建的 1,199,128 字节与完整清单的完整摘要 `41284d361e82c3d0e58f59c2c39a816335c0fb10201200ee37ce206c6c44a9aa` 一致。上次报告中的体积估算和整件贴图待取现已补齐。
- 复用已绑定相同 FBX 摘要的[上一轮实测](../20261228-hill-verified-and-penn-sections/)。Z 75.1 mm 截面 989 条大偏移和 28 条额外命中清零。92,594 个上表面样点已比较五图读数，270 块窗格的角点 UV 一致。需要实看内院窗饰、远档侧壁、北缘斜坡和南侧桥头。相同贴图不保证新增侧面的视觉效果。
- 来源为当前分支的 [模型审查件](../../model-qa/20261224-0500/restored-current-model-only/HillCollegeHouse/fbx/split/)、[旧导入件](../../_offline-import/20261203/Hill-College-House-CS2-import-OFFLINE.zip)、[纹理优化差量](../../texture-optimization/20261224/)及后续候选差量。旧 ZIP 的 SHA-256 为 `71e5431131ad9cb6e27231a49ba9b0a6ed9cf038b767df905c8eda9896c6ddca`，只取匹配的贴图来源。旧几何没有替换当前几何。近档法线由同像素实体重做 PNG 行过滤和无损压缩，按每行差分绝对和决定是否选用平均预测，zlib level 9、memLevel 9、FILTERED、IDAT 每块 65,536 字节。Git LFS 指针未作实体使用。

## 从完整目录重放

本次已在 JavaScript 环境还原差量、生成 ZIP 并在内存中重读。以下另列原生复验入口。需 Python 3.12、zstandard、zlib 1.3.2、Pillow 和具备 `Math.f16round` 的 Node.js。使用含 Penn 子目录的完整候选根目录及全新工作路径。在本目录运行。若压缩器版本导致档案摘要有差异，核对每项解包摘要并保留差异记录，不能直接判为通过。

```sh
set -eu
P=../20261227-penn-window-precision
T=../20261227-hill-north-curb
mkdir work
mkdir -p work/current/Penn
cp -R "${FULL:?}/Penn/HillCollegeHouse" work/current/Penn/
python "$P/delta.py" apply work/current work/trial "$T/patches"
python "$P/pack.py" work/current reference.json work/z0 work/source-sizes.json
python "$P/pack.py" work/trial "$T/index.json" work/z1 work/trial-sizes.json
node check_zip.mjs source work/z0/Penn/HillCollegeHouse.zip
node check_zip.mjs rebuilt work/z1/Penn/HillCollegeHouse.zip
node ../20261228-hill-verified-and-penn-sections/verify.mjs work/current work/trial Penn/HillCollegeHouse
```

[原生 Blender 回导与检查](../20261227-hill-north-curb/#重放顺序)仍待在能执行 Blender 4.3.2 的云环境运行。实际庭院标高、碰撞和日夜切档需另验。CS2 编辑器与游戏验收 0/153。未替换完整候选、未发布。
