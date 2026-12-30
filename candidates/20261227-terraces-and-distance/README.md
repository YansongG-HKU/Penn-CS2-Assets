# 宾夕法尼亚大学 · 屋面、入口与远档复验

截至 2026-12-27，本批 2 个独立导入单元，12 份 FBX 从差量重建并在 Blender 4.3.2 重新打开。远档主体合计 646 → 964 三角。独立 ZIP 合计 25.63 → 25.91 MB，以十进制计。完整目录含本校 46 个单元。三校离线首检仍为 119 个独立资产，另有宾大 Quad 34 段，CS2 Editor 和游戏验收仍为 0/153。

## 南入口与阅读圆厅

- [宾大图书馆楼层说明](https://www.library.upenn.edu/floor-plans/van-pelt)明确主入口有八级，另设地面层入口。[入口控制记录](../20261120-vanpelt-grade-anchors)给出的 1.421 米为铺装点之差。主门台阶以现有门框宽 4.20 米、步道 Z 0.06、门槛 Z 0.80 和雨篷投影为模型约束，八级等分。宽、进深和每级高都是衔接尺寸，尚无现场实测。东南入口维持待核。
- Van Pelt 近中档分别消除 1,444 处窗框封口重合。将退台窗框和独立窗面一同移回墙边，把被遮住的原门扇、窗和檐口移到入口正面。逐面裁去门楣内接触盖，保留原细节。三档主体回读无开边、多面共边或反向法线。每档[测点](details/VanPeltLibrary-sections.json)含 328 个踏面、31 个平台、41 个步道和 45 个门面样本。远档对中档立面另投 77,536 条射线恢复浅色窗间柱。16 个方向的切档未丢失可见窗层像素，较细窗棂仍在远档简化。
- Fisher Fine Arts 依据近中档圆厅的同心轮廓及七组窗向重建远档。独立窗层 411 → 305 三角。向近档核对的 [1,220 个样本](details/FisherFineArts-sections.json)没有漏配或 UV 超差。反向仍约 60.16 平方米近档窗面未在远档出现，与旧版相同，含屋面老虎窗。保持待查。
- Hill College House 已包括上一批平桥、庭院与屋缘修订，仍需核对上部围护和实机碰撞。Quad 34 段计入完整目录，未把这两栋的结果外推到 Quad。

## 逐项核对

数字见[完整表](assets.csv)。高度列是 17 视角检查中，中远档在同一平面位置最高可见表面相差大于 1 米的投影面积。其值包括檐口和附属体量，不能当作测绘误差。特殊窗层、玻璃等在总数中单列。图中采用固定颜色表示特殊表面，实机着色待验。

| 资产和核验记录 | 远档主体三角 | 远档全层 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [VanPeltLibrary](records/VanPeltLibrary.json) | 54 → 464 | 1908 | 114.65 → 2.58 | 5.79 → 5.40 | [入口](views/VanPeltLibrary-entrance.webp) · [转角](views/VanPeltLibrary-edge.webp) |
| [FisherFineArts](records/FisherFineArts.json) | 592 → 500 | 805 | 103.22 → 64.77 | 19.83 → 20.51 | [远景](views/FisherFineArts-distant.webp) · [圆厅](views/FisherFineArts-drum.webp) |

## 按哈希重放

本次增量的直接输入提交为 `3db70e02930093c01b08ddfd1ba58e6c4ade386e`。从[屋面参考版](../20261226-roof-reference)先还原到独立的 `work/ref`。在本目录运行以下命令。[重建程序](replay.py)会按[层次](layers.json)自动应用[上一批](../20261227-entrance-roof-glass)与本批增量，不需手动叠包。保留所有原目录。输出路径必须为空缺。仅对独立资产重建，芝大组合场景另行管理。

```sh
python replay.py work/ref work/final
python pack.py work/final index.json work/zips work/sizes.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- work/final work/cache index.json '.'
python check_delivery.py work/final work/cache
python replay.py work/ref work/previous --previous
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 --python proof.py -- work/previous work/final index.json cameras.json work/proof
```

最后两行仅供重画。[文件总表](full.json)及[独立包摘要](packages.json)覆盖完整学校目录。只重建变更单元的压缩包时使用 `index.json`。重建全部压缩包时改用 `full.json`。重建环境为 CPython 3.12、NumPy、Pillow、zstandard 和 zlib 1.3.2。差量重建会拒绝占位指针、哈希不符或未锁定的输入。

[建模与测点程序](tools)用于追溯。专项射线检查另用 embreex、SciPy、Shapely 等。可在脚本副本中用 `g++ -O3 -std=c++17 -fPIC -shared tools/raster.cpp -o tools/raster.so` 构建正交投影工具。将 `index.json` 放到 `work` 目录后，`python tools/replay_probes.py work work/probes` 复查涉及的专项断面。校验程序按重建后的 FBX、Blender 网格和摘要判定，不依赖原始创作过程的非确定性重烘焙。

## 仍需实机的项目

依据 [CS2 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入说明](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)核对文件层级、窗 UV、比例、相对 PNG、法线及远档开销。500 三角用于远档主体优化，另核算特殊层。标准精度的零面与极小 UV 已查，半精度往返为附加模拟，保留原文件中仍有的敏感区。未经核实的绝对地面、门槛或贴图显示不能按通过处理。

在独立、获准的 CS2 环境逐项导入。记录游戏版本、文件 SHA、导入警告、昼夜窗面和反射，分别检查平地、斜坡、接地、碰撞、近中远切换、保存重载。问题关闭前保持草稿，不上传创意工坊。
