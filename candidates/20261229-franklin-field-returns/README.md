# Franklin Field 跑道边缘、看台底部和西端墙头

本批只替换[上次看台试件](../20261228-franklin-field-terraces)的远档主体。按完整技术树直接应用时，差量包含该 FBX 及上次保留的三张远档贴图。两份候选各自从同一套输入重建。脚本、检查记录和对照图都留在导入包外。

| 量测 | 上次试件 | 本次试件 |
|---|---:|---:|
| ZIP 字节 | 1,475,196 | 1,475,171 |
| 解包字节 | 1,692,597 | 1,692,581 |
| 主体近 / 中 / 远三角面 | 17,652 / 10,502 / 500 | 相同 |
| 三档各自的窗层三角面 | 286 | 286 |
| 中远主体平均投影交并比 | 98.913% | 99.105% |
| 中远交界处跨越 5 cm 地面阈值且高差大于 5 cm 的面积 | 80.28–85.07 m² | 64.23–70.58 m² |
| 中远共同覆盖处底高差大于 5 cm 的面积 | 1,380.78–1,385.17 m² | 1,338.97–1,348.40 m² |

## 做了什么

- 场地面在局部 Z = 0.013 m，外圈底面在 −0.127 m。沿近中档的地基内外圈拟合轮廓，重排场地边界，给看台下方的斜视线留足覆盖。没有整体抬升或缩放。四组 0.256 m 网格从上方首交的场地下表面点数原为 1,298、1,313、1,316、1,305，现均为零。
- 按看台的下缘、踏面和上层边界封闭西端两处截面与两条纵向背板，重排弧形连接面。移除西侧屋面内部四张被遮挡的接触面，将面数让给两端墙头。按远档砖墙透明边缘定位首根实柱，与近档分别相差 3.34 和 4.98 cm。跨对角线保留连续砖缝。远档保留简化阶梯，场内最高点 26.12 m，最低点 −0.53 m。高度以模型原点为准，地面绝对标高仍待现场控制点。
- [逐件复测](evidence/FranklinField.json)中 `focus.copied` 保留前版 54 个看台着色三角面的角点和 UV。远档主体的单精度和模拟半精度 UV 都没有零面积、翻向或重叠。场地边角移入相邻纯色区，3,321 个采样在五张图中均未跨色。墙头砖缝有意保留色差。三档窗与主体未测出穿插，远档窗背衬 4,290 点全部命中。窗层远档仍沿 Y 偏移 0.28 m，墙体也有对应偏移。保留原生窗并单列预算，远档总面数为 786。6 个 FBX、10 张 PNG、1 份 settings 完整，9 个图像引用可按相对路径及共享设置解析。

## 还需在编辑器中看什么

按 24 个方位、5 个俯角和 384 × 384 分辨率分开统计外壳与透明贴图。透明阈值取 127.5。下表记录 120 个视角中先遇背面的采样数，以及其中沿同一视线没有正面的采样数。不同视角可重复看到同一处。试件共有 4,356,040 个有效透明投影采样。

| 透明投影区域 | 上次背面 / 穿空 | 本次背面 / 穿空 |
|---|---:|---:|
| 地下 | 7,265 / 7,231 | 479 / 462 |
| 看台与场地，0 至 24.56 m | 5,631 / 2,937 | 0 / 0 |
| 上部透空墙头，24.56 m 以上 | 7,149 / 3,867 | 7,123 / 3,870 |

墙头穿空采样增加 3 点，侧看重复柱间仍可露出背面。未用不透明实墙填掉柱间开口。纯几何检查同区域为 90 / 32 → 86 / 30。四组投影中，两档顶面均高于 2 m 且高差超过 1 m 的面积略增加，每组约 0.66 至 1.11 m²，全场顶面高差超过 1 m 的面积则四组均减少。不能据此判定游戏切档通过。

以原点为中心做四种 2% 斜平面筛选，分别有 392、87、216、263 个地下首交背面会高于对应假设地面。这里计算的是几何相对地面的位置，未模拟地块整平。须重点查看西侧低视角、跑道外圈、看台端面和透明墙头，日夜双向切换并保存重载。

## 同镜对照

共 54 幅图。每行使用相同的正交镜头和固定光向，将 FBX 正面按 BaseColor 的透明度投影。每像素四次采样，独立窗层以蓝色标记。图中不包含地形、动态日照、材质视差或引擎切换。

### FranklinField

[全场与两侧看台](views/FranklinFieldBowl.svg) · [西端看台底部与侧封板](views/FranklinFieldWest.svg) · [西端两段顶墙收口](views/FranklinFieldRoof.svg) · [跑道边缘与外圈](views/FranklinFieldRing.svg) · [弧形看台与转角](views/FranklinFieldEast.svg) · [沿街立面与窗列](views/FranklinFieldFacade.svg)

## 独立复验

输入锁定到草稿 `f34b124e5906bc024e062b27a620f613b0f124fc`。先按[技术树说明](../20261227-penn-window-precision)重建完整候选，将包含 `Penn` 子目录的根目录设为 `FULL`。请保留所有原件。按[差量清单](patches/manifest.json)检查每个原始输入哈希，直接重建本批版本。对照件分别重建到空目录。参阅[来源](source.json)、[成员](members.csv)、[四组错位测量](grades.csv)和[最终哈希](index.json)。

以下步骤需要 Python 3.12、zstandard、zlib 1.3.2、NumPy、Pillow、支持 Math.f16round 的 Node.js 和 Blender 4.3.2。在本目录运行，输出目录必须是新建目录。压缩器版本可能影响 ZIP 摘要。

```sh
set -eu
P=../20261227-penn-window-precision
mkdir work
mkdir -p work/current/Penn
for a in FranklinField
do
  cp -R "${FULL:?}/Penn/$a" work/current/Penn/
done
python "$P/delta.py" apply work/current work/trial patches
mkdir -p work/from-FranklinField/Penn
cp -R work/current/Penn/FranklinField work/from-FranklinField/Penn/
python "$P/delta.py" apply work/from-FranklinField work/compare-FranklinField ../20261228-franklin-field-terraces/patches
node --max-old-space-size=4096 measure.mjs work/compare-FranklinField work/trial FranklinField
python "$P/pack.py" work/trial index.json work/zips work/sizes.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python "$P/scan_blender.py" -- work/trial work/cache index.json .
python check_return.py work/cache work/sizes.json
```

本批在云端用 JavaScript 完成真实文件的解码、导出、压缩、重新解析及图像测量。技术树沿用已记录的 Blender 回导摘要。独立试件使用其导出记录。新试件仍需按上方命令完成原生工具重放、Blender 回导和 CS2 验收。

仅把试件的 ProjectFiles 与 settings 放入独立授权环境。记录导入日志和哈希，检查平地、斜坡、日夜、双向切档、窗光、入口、碰撞以及保存重载。三校 Editor 和游戏实测保持 0/153。未合并或发布。
