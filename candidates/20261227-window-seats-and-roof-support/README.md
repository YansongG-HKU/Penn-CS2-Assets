# 宾夕法尼亚大学 · Hill 窗组和入口复验

本批覆盖 1 个导入单元。差量重建后，Blender 4.3.2 回读 6 份 FBX，使用 4 组同镜图复核。远档主体合计 498 → 498 三角，独立 ZIP 合计 6.59 → 6.62 MB。按十进制计，本校完整候选 46 个导入单元中，最大单包 20.83 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

### 270 组窗和框

近、中档各有 270 个相互独立的窗框组件，底座与墙面留有空隙。以三个档位共用的 540 个窗面三角及其 UV 为配对依据。只沿各自墙面法线向内平移 0.362 米，窗面、横框和窗台整体移动。保留原始切线、法线和 UV，远档文件逐字节未变。

- [接触及入口测量](details/hill.json)按每档 26,730 次法线采样，玻璃至外墙净距 0.380 → 0.018 米。主体按 1.2 毫米容差检验的连通组 271 → 1。近中档各 2,160 个投影点均可在远档找到同 UV 窗面，独立墙面支撑均有命中。
- [门头修补](details/paint.json)针对原贴图门上方的深色矩形。先按近中档 UV 边界核实相邻区域都只涉及同一片砖墙，再以周围墙面校正低频亮度，保留颗粒。4,096 像素底色贴图共改动 1,094 个像素，中心红通道均值 44.98 → 63.55，相邻区约 63.71。法线与遮罩未更改。
- 三档每档复测桥与两岸 1,955 点、沟槽 120 点、实门 16 点、内院平台 243 点、主体屋面 20 点，并核验 62 根屋顶尖饰及其支撑。模型相对高度分别维持桥面零、沟底 −0.62 米、院台 3.60 米、主屋面 22.95 米、尖饰顶 23.95 米。参照 [Penn Today](https://penntoday.upenn.edu/news/full-renovation-penns-hill-college-house-track-fall-2017-occupancy-0)与[施工方项目介绍](https://www.intechconstruction.com/projects/university-of-pennsylvania-hill-college-house/)辨识入口与庭院，局部米数来自同一候选的读回。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [HillCollegeHouse](records/HillCollegeHouse.json) · [地面](details/HillCollegeHouse-grade.json) | 498 → 498 | 1038 | 14.69 → 15.14 | 6.59 → 6.62 | [远景](views/HillCollegeHouse-distant.webp) · [剖面](views/HillCollegeHouse-section.webp) · [庭院](views/HillCollegeHouse-court.webp) · [入口](views/HillCollegeHouse-entry.webp) |

## 重建和回读

本次增量基于提交 `0476c0a756ad9cabe67de958ae1829d1cb92c49e`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

```sh
python replay.py work/ref work/staged
python pack.py work/staged index.json work/zips work/sizes.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- work/staged work/cache index.json '.'
python check_delivery.py work/staged work/cache
python replay.py work/ref work/previous --previous
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 --python proof.py -- work/previous work/staged index.json cameras.json work/proof
```

[完整目录](full.json)与[单包摘要](packages.json)覆盖全校。上述打包与回读仅处理 [本批单元](index.json)。若要打包全部单元，给 `pack.py` 传入 `full.json`。两个图像输入目录分别是本次修改前后的同一批资产。重建用 CPython 3.12、NumPy、zstandard、zlib 1.3.2 和 Pillow，按最终字节摘要校验。重新烘焙可能因浮点库和分图方式产生不同字节，交付复验以本次锁定的差量重建为准。

[建模和测量代码](tools)供追溯。附加剖面测量使用 embreex、SciPy、Shapely 等依赖。可在工作副本内用 `g++ -O3 -std=c++17 -fPIC -shared tools/raster.cpp -o tools/raster.so` 构建正交投影工具。执行下列追加命令可复测地面及专项测点。以下使用一次性的工作树，先完成上面的同镜图再移动对照目录。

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
python tools/hill_seat.py verify prior work work/hill.json
python tools/hill_entry.py verify prior work work/paint.json
cmp work/hill.json details/hill.json
cmp work/paint.json details/paint.json
```

### 仍需复核

窗组移动完全沿水平方向，按投影计算的中远档顶面差异仍由 14.69 增至 15.14 平方米。上表高差包含窗台与挑檐。普通射线不区分框与墙，近档有 3.36 平方米未匹配，另有 316.31 平方米先遇到比窗面更突出的部件。单独对主墙复测，889.92 平方米窗面均在 5 厘米内取得支撑。窗框、遮挡、昼夜透光与门上贴图的实际显示待验。测点未发现桥、屋顶和院台高度变化。

[原始移动量](details/operations) · [窗面 UV](details/windows-uv.json) · [主体接触](details/links) · [外露背面](details/back)。该建筑仍有相交体，近档共用边多于两面的记录数为 570，不作水密性承诺。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。本批维持原三角面数，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
