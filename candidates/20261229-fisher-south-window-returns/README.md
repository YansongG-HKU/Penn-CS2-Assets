# Fisher Fine Arts Library 南翼窗层

以宾大 12 月 27 日完整候选为直接输入，只改三档窗面 FBX。[逐文件指纹](patches/manifest.json)和[24 帧同镜观察](views.md)对应同一模型。回导 6 个 FBX，共 30,097 个三角形。ZIP 从 18,055,805 降到 18,050,048 字节。主体和 PNG、导入配置均保留原字节。局部坐标沿用原模型，方向名用于识别视角。

| 检查 | 原档 | 本次 |
|---|---:|---:|
| 近 / 中 / 远窗面三角形 | 398 / 398 / 305 | 311 / 311 / 311 |
| 近远 UV 覆盖差 / 近档域 | 9.736% | 0 |
| 远档窗面 70 视角可见像素合计 | 392,520 | 392,889 |
| 远档含窗面 | 805 | 811 |

## 找到并复查三扇窗

- 对原来近、中档存在而远档缺失的 15 组窗，每个三角形 820 个内部点、128 个方位和 17 个仰角双面投射。原编号 26、32、35 的近档外露命中分别为 396、58、1,089，中档为 396、58、4,504。**撤回**较稀疏检查中将 26、32 归作完全遮挡的结论。三扇全部保留。以远档相邻高窗 222 的既有进退将同一窗面贴合 y = −2.018 m。7.2 m² 全部有背衬。其余 12 组在两档全都没有外露命中，远档原已省去。复核后移除两档各 87 个被遮挡三角形。详见[每组命中及导出记录](operations/south/)。
- [70 向光栅复核](panes.json)在启用和关闭主体背面剔除两组测试下，近中档可见像素均无增减，远档增加 369，损失 0。三档窗面 UV 三角形集合相同，远档排列次序不同。未发现单精度、半精度零面积或翻转。窗后照明仍需实机判断。

## 复查边界

[背衬检查](support.json)同时保留四点代理、120 点及 820 点采样。四点代理在近档有 11.3101 m² 未找到同向面。改从窗后 1.7 mm 沿反法线寻找实体，每档 255,020 点在 95 mm 射程内均有命中。仍有近中各 468 点和远档 82 点先遇到朝向不同的实体，不能据此判为全窗合格。远档另两扇拱窗与圆厅邻接的六条主体边穿越窗域，七个测点离局部斜面小于 1 mm。此处保留原状以免丢失仍可见窗面。近中档的窗棂交界也需复核。主体远档已有 500 面，附层开销另列。

[2022 年测量外壳](../20261121-fisher-fine-arts-survey/)与当前试件的占地和屋顶不同。本次仅处理当前导入方案的窗域和切档，未把异版外壳套在现有立面上。仍缺统一的入口、标高、保护修复年份与放置验证。

## 重建和复测

Linux x86_64、Blender 4.3.2 含 io_scene_fbx、g++、[依赖版本](requirements.txt)。在本目录中运行。FULL 指向已核过 SHA-256 的 [12 月 27 日完整候选](../20261227-penn-window-precision/)实物根目录，下一层为 Penn。WORK 是未创建的工作目录。前版本选择见 [previous.json](previous.json)，前后版本都从 FULL 独立重建。请勿按日期反复叠加差量。

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1
T=../20261227-penn-window-precision
python replay.py "$FULL" "$WORK" "$T" --render
python audit.py "$WORK" "$T"
python additional.py "$WORK" "$T"
python rebuild.py "$WORK" "$T"
python verify_panes.py "$WORK" "$T"
python recheck_fisher.py "$WORK" "$T"
```

分别验证[归档和 FBX 回导](readback.json)、[几何与同镜图](measures/)、[主体远档 UV、窗面及背面](addendum.json)和[窗层生成](operations/)。无图模式可省略 --render。复现文件与 RGB 摘要需相同版本、渲染设备和浮点环境。测量使用局部米制坐标，不能代替场地实测。按 [Paradox 建筑流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)分别列主体和含附层的三角面数。尚需在获准的 [Editor](https://cs2.paradoxwikis.com/Assets%3A_Importing) 中查看比例、地形贴合、昼夜、玻璃、切档、碰撞及存档重载。三校实机 0/153。
