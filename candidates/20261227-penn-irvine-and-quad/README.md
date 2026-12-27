# 宾夕法尼亚大学 · Irvine 屋面、Cohen 门阶与纪念塔通道

本批覆盖 3 个导入单元。差量重建后，Blender 4.3.2 回读 18 份 FBX，使用 18 组同镜图复核。远档主体合计 3,344 → 1,494 三角，独立 ZIP 合计 48.32 → 13.94 MB。按十进制计，本校完整候选 46 个导入单元中，最大单包 20.51 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

## 建模与复测

### Irvine Auditorium

采用[市政建筑轮廓和高程参考](../20261120-irvine-closed-survey-envelope)、[主屋面测点](../20261120-irvine-lidar-roof-controls)、[中心屋面拟合](../20261120-irvine-main-roof-blockout)和[侧翼拟合](../20261120-irvine-secondary-roof-surfaces)。在原 7 × 7 地块上重建，保留 56 米见方的铺装与枢轴。原来宽约 35 米的八角屋顶改为方形塔楼和分坡四面顶，檐口约 17.56 × 17.68 米。三档均保留主屋面 32 个外坡三角、北侧平台和两个抬高顶、三组五坡屋顶与四个斜向转角。远档用收边斜面简化内平台，并保留四个老虎窗的轮廓。具体数据见[屋面、门前通道和窗面](details/irvine.json)。

- 从相同的模型局部 XY 垂直投射，对比 0.64 米间距的既有插值参考。落在 BIN 1385697 内的 31,067 个点按 0.25 米网格取样。近档绝对高差的中位数从 5.003 米降至 0.109 米，P90 从 10.38 降至 1.25 米，P95 仍有 3.06 米。23,932 点在 0.5 米以内，2,202 点超过 2 米。最大偏差 13.52 米在楼梯塔边缘，台阶式屋面和折角处需独立实测。远档中位数为 0.107 米。七处拟合面另按 0.13 米网格复算，三档各区中位数均不超过 0.026 米。这两组数只能检验模型与输入资料的一致性。插值曲面在陡边会平滑，原始点云留出误差不能移作成品精度。
- 水平基准采用仓库登记的 UTM 18N 原点 (483515.070, 4422324.065) 米。依据[原登记表](../20261120-irvine-roof-registration-controls)，本地 0 暂取 NAVD88 14.40 米。按存档地面模型五处铺装中值，东南路径相对该值约 +0.022 米，西侧 +0.032 米，34 街 +0.066 米，北侧服务区 −0.295 米，南侧人行道 +0.113 米且位于地块外。没有一个点直接测在门槛上。尖顶工作高度 62.28 米取自原档最高中心回波，接近历史剖面推算的 62.45 米。塔尖、颈座、天沟、外檐收口和入口坡度仍待核实。
- 依[校方楼宇资料](https://facilities.upenn.edu/maps/locations/irvine-auditorium)和[2019 年会场指南收录的 PennAccess 说明](https://cdn.ymaws.com/www.medievalacademy.org/resource/resmgr/pdfs/2019philadelphiaprogram.pdf)区分东南主门、西侧、东北、西北和北侧服务门。用分支已有实景对照图中的双尖拱窗、圆楼梯塔、铜构件和砖色校对外观。近中档沿用旧模型的门窗和石材造型，调整到新轮廓。立面节奏、开间数、近地带高度、老虎窗百叶以及遮挡处细节沿用项目造型或按可见比例估计。没有复建用地以外的台阶。已消除东南石框横穿入口下缘的问题。每门每档门面 1,440 点、门后覆盖 1,440 点、铺装和下部净空各 825 点通过几何核验。实体门板不代表寻路或碰撞已配置。
- 将原先的 83 组窗面改为 75 组，重用独立的 5 × 5 窗格子区。三档分别 57,969 个背衬探针全部在 51 毫米内命中，玻璃背距中位数 24 毫米。主体按材料生成砖缝、板岩、铜饰和灰缝法线，近中档共用 4096 图，远档采用 1024 图。每个近中档主体三角至少有 5 个像素中心，模拟半精度后最少 3 个。[图集记录](details/operations/Irvine-atlas.json)包括窗格映射。颜色和窗光需在游戏实测。
- [24 个视角](details/masked/IrvineAuditorium.json)中，中远档深度差超过 1 米的平均面积从 55.60 降至 23.97 平方米。近垂直俯视的区域面积反而从 0.88 增至约 10.75 平方米。新版保留了檐线、老虎窗、扶壁及尖塔饰圈的近档细节，远档只保留缩略轮廓。重点检查这些构件的切换。

### Claudia Cohen Hall

按[校方入口说明](https://facilities.upenn.edu/maps/locations/cohen-hall-claudia)，36th Street Walk 一面是楼梯，东侧 Perelman Quadrangle 另有平入口。这里只修主门前梯段。沿用前版两翼和约 23 米主峰，补齐门洞及门框厚度，保留 84 处原有窗位，将中心和转折处的 24 处窗位重排。门廊的 11 级台阶与 2.50 米平台是根据照片和既有模型比例生成的候选，透视、遮挡和缺少独立测高限制精度。不能据此认定实际台阶数或无障碍线路。

每档 704 个踏步点、1,760 个平台点、6,048 个自平台向内的门板测点通过。自街道方向，近中档各有 52 点先碰到扶手，符合位置。每档 108 组窗面共 65,664 个探针全部在 51 毫米内找到墙。重新分配 [UV](details/operations/Cohen-atlas.json) 后，拱上暗点在指定采样带内由 710 降至 0。看[入口剖面](details/cohen.json)。中远档[平均轮廓交并比](details/masked/ClaudiaCohenHall.json)从 0.9921 提至 0.9943，但深度差大于 1 米的平均投影区从 0.83 增至 4.51 平方米。中档新增柱饰、扶手和前庭细部需实机检查。

### Quad Memorial Tower

核对[宾大历史记录](https://penntoday.upenn.edu/2012-11-15/record/record-quadrangle-dormitories)和分支的[门洞原型](../../_audit/20261123-memorial-tower-through-arch-dome-trial.md)。保持 3 × 3 单元现有位置，通道宽度 4.20 米、拱顶 5.42 米。以本批中档为三维约束，主脊从远档 19.50 米改为 18.275 米，两座烟囱升到 21.175 米。两侧塔尖及中峰分别约 34.73、41.34 米。均为模型内部尺寸。

- 每档[4,108 条通行射线](details/quad.json)均未被楼体或窗层遮挡，另查地面 54 点、拱下 56 点、侧墙 1,558 点。近中档各 45 簇脱离构件接回楼体。补充门洞侧壁和铺装端面，裁去两侧石框背后合计 1.016 平方米的墙面，每侧 5,207 条射线确认有外层遮挡。三档外露的同向重面中心由 350 / 35 / 85 降到 0 / 0 / 0。近中档各多 293 个主体三角，远档少 586 个。各档窗层的 17,784 个背墙探针全部命中。
- 恢复[6,987 个半精度塌缩风险面](details/operations/Quad-precision.json)的图集采样，保留切线方向。对照旧色块的最大底色采样差约为 4.1/255。远档将五块三角面并回相邻墙面 UV，消除洞口石带的斜缝。同一平面还剩两条 UV 分界，都在底部的铺装接触平面。远档主体和独立窗层分别 498、104 个三角面。远档垛口采用底色透明通道。在阈值 0.5 下从正、反和上方检查六排 40 个实体和 34 个间隔。斜视和多级贴图仍待游戏验证。
- [24 个视角](details/masked/QuadMemorialTower.json)中，深度差超过 1 米的平均面积从 47.62 降至 9.21 平方米。虚拟焊接后，近中档各留 614 / 584 条单侧边、各 208 条多片共边，存在分件界面。远档闭合。采样未发现外露同向共面中心。近中档背向面先命中区各约 0.00031 平方米，仍需看近景，未宣称整件完全封闭。

## 复核条件

三件的单精度和模拟半精度均未发现塌缩 UV，独立窗层的[交叠检查](details/windows-uv.json)为零。纪念塔近中档主体仍有原设计共享色块，独立窗层和新建图集的检测结果不能扩展到所有共享色块。共面统计将反向装配接触与同向重面分开。Irvine 远档存在埋在交接处的同向面候选，射线检测未发现对外露出的重面中心。请对照 [平面记录](details/planes) 和 [可见性记录](details/facing) 检查局部。日夜、门槛、碰撞、室外坡道和学院间连接均须实机验收。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [ClaudiaCohenHall](records/ClaudiaCohenHall.json) · [地面](details/ClaudiaCohenHall-grade.json) | 1196 → 496 | 880 | 0.0 → 7.29 | 19.20 → 1.77 | [远景](views/ClaudiaCohenHall-distant.webp) · [正面](views/ClaudiaCohenHall-front.webp) · [背面](views/ClaudiaCohenHall-rear.webp) · [入口](views/ClaudiaCohenHall-entry.webp) · [街面](views/ClaudiaCohenHall-street.webp) |
| [IrvineAuditorium](records/IrvineAuditorium.json) · [地面](details/IrvineAuditorium-grade.json) | 1064 → 500 | 839 | 0.88 → 10.75 | 20.83 → 5.43 | [远景](views/IrvineAuditorium-distant.webp) · [入口](views/IrvineAuditorium-entry.webp) · [庭院](views/IrvineAuditorium-court.webp) · [上层](views/IrvineAuditorium-upper.webp) · [屋面](views/IrvineAuditorium-roof.webp) · [尖塔](views/IrvineAuditorium-spire.webp) |
| [QuadMemorialTower](records/QuadMemorialTower.json) · [地面](details/QuadMemorialTower-grade.json) | 1084 → 498 | 602 | 68.1 → 4.16 | 8.29 → 6.73 | [远景](views/QuadMemorialTower-distant.webp) · [正面](views/QuadMemorialTower-front.webp) · [背面](views/QuadMemorialTower-rear.webp) · [屋面](views/QuadMemorialTower-roof.webp) · [入口](views/QuadMemorialTower-entry.webp) · [烟囱](views/QuadMemorialTower-chimney.webp) · [门框](views/QuadMemorialTower-jamb.webp) |

## 重建和回读

本次增量基于提交 `e7c33e754e964b92f8131be1a447a92aab32470e`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

```sh
python replay.py work/ref work/staged
python pack.py work/staged index.json work/zips work/sizes.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- work/staged work/cache index.json '.'
python check_delivery.py work/staged work/cache
python replay.py work/ref work/previous --previous
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 --python proof.py -- work/previous work/staged index.json cameras.json work/proof
```

[完整目录](full.json)与[单包摘要](packages.json)覆盖全校。上述打包与回读仅处理 [本批单元](index.json)。若要打包全部单元，给 `pack.py` 传入 `full.json`。两个图像输入目录分别是本次修改前后的同一批资产。重建用 CPython 3.12、NumPy、zstandard、zlib 1.3.2 和 Pillow，按最终字节摘要校验。重新烘焙可能因浮点库和分图方式产生不同字节，交付复验以本次锁定的差量重建为准。

[建模和测量代码](tools)供追溯。附加剖面测量使用 embreex、SciPy、Shapely 等依赖。可在工作副本内用 `g++ -O3 -std=c++17 -fPIC -shared tools/raster.cpp -o tools/raster.so` 构建正交投影工具。执行下列追加命令可复测地面及专项测点。

```sh
cp index.json work/index.json
python tools/grade_sections.py work work/sections
g++ -O3 -std=c++17 -shared -fPIC tools/support_scan.cpp -o tools/tri_ties.so
mkdir -p prior
python - <<'PY'
import json,pathlib
d=json.load(open('patches/manifest.json'))['assets']
rows=json.load(open('index.json'))
pathlib.Path('prior/index.json').write_text(json.dumps({k:dict(base=v['base'],final=d[k]['original']) for k,v in rows.items()}))
PY
mv work/previous prior/staged
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- prior/staged prior/cache prior/index.json '.'
python tools/window_integrity.py work work/windows-uv.json
cmp work/windows-uv.json details/windows-uv.json
python tools/cohen_check.py prior work work/cohen.json
python tools/irvine_check.py prior work .. work/irvine.json
python tools/memorial_check.py prior work work/quad.json
cmp work/cohen.json details/cohen.json
cmp work/irvine.json details/irvine.json
cmp work/quad.json details/quad.json
python tools/masked_lod.py prior work work/masked Penn/ClaudiaCohenHall Penn/IrvineAuditorium Penn/QuadMemorialTower
cmp work/masked/Penn/ClaudiaCohenHall.json details/masked/ClaudiaCohenHall.json
cmp work/masked/Penn/IrvineAuditorium.json details/masked/IrvineAuditorium.json
cmp work/masked/Penn/QuadMemorialTower.json details/masked/QuadMemorialTower.json
```

重建须保留仓库里的 20261120-irvine-* 几何、测点和对应的 Python 文件。此处验的是最终导出结果，每个模型有一套重放码和对应的 FBX、PNG 散列。比较图通过相同的相机、光照和图像尺寸读回候选，固定颜色的窗层只作几何示意。Blender 4.3.2 自带的 io_scene_fbx 解析器、manifold3d 和 Shapely 2.1 还用于部分几何复核。旧模型和试验输出必须分开放置。

本批的 PNG 差量编码会比较原有逐字节异或方案和仅替换过滤后扫描数据的方式，选较小者。两个方式均使用原始 PNG 的头尾和元数据。重建前验证整套输入的 SHA-256，重建后再比对输出。三件合计 47 个补丁、约 10.69 MB。中间稿记录只用于说明操作过程，导入以 [最终索引](index.json) 为准。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
