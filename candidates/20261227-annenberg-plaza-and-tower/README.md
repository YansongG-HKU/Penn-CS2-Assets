# 宾夕法尼亚大学 · Annenberg Center 玻璃门厅、左侧坡道与屋顶

本批覆盖 1 个导入单元。差量重建后，Blender 4.3.2 回读 9 份 FBX，使用 7 组同镜图复核。远档主体合计 462 → 500 三角，独立 ZIP 合计 11.36 → 10.35 MB。按十进制计，本校完整候选 46 个导入单元中，最大单包 20.51 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

## 广场入口与六边形塔楼

[校方设施页](https://facilities.upenn.edu/maps/locations/annenberg-center-performing-arts)和 [PennAccess](https://facilities.upenn.edu/sites/default/files/pennaccess/PA0010-AnnenbergCntr.pdf)确认由 Locust Walk 进入南侧庭院，主入口左侧有坡道。保留[原模型](../../AnnenbergCenter/SOURCES.txt)四级踏步及 0.80 米门槛。按地块净空给左侧坡道留出 11.20 米坡段，坡脚厚 6 毫米。坡长、宽度与位置为模型估算。东侧次入口、室内、路径及碰撞待核。

**实景高程待核。** [旧场址核对](../../docs/annenberg-existing-site-entry-reference-20261121.md)记录模型与地理轮廓的投影交并比仅约 52%。[独立的实测屋面片](../../docs/annenberg-measured-roof-cores-20261121.md)采用 NAVD88 高程减 22.29 米，局部抬高带中位高度 48.30 米。其[后续测区](../../docs/annenberg-central-roof-end-zone-extension-20261121.md)仍缺完整边界、墙体和门槛基准。本次保持三档内部对齐，未将局部最高屋面套到现有塔楼上。

- 主体三角面 28,715 / 18,466 / 462 → 27,222 / 17,458 / 500。撤下近、中档重复的薄背板和完全位于翼楼内部的四组窗，沿各自墙面法线连接余下的 200 组窗框，校正 14 处偏转到邻面的窗顶石饰。各档 402 个窗层三角面的 UV 完全一致。保留三档分立的 70 / 40 / 30 个玻璃三角面及原 UV。
- [实际回导](details/steps.json)在入口玻璃平面附近以 12.3 毫米间距每档投射 420,816 条正面射线。未命中门框或玻璃的样点 8,771 / 10,066 / 48,060 → 各档零。门厅玻璃保留到后墙 4.72 米的空间。独立窗层每档 26,532 次测量全部有承托，背距约 6 至 60 毫米。部分塔窗外向视线会遇到雨棚、窗格和相邻翼楼。
- 脱离地面构件组 206 / 206 / 0、外露同向重合中心 1,623 / 41 / 32 均降至各档零。检查 2,248 个坡顶与踏步交接点、20,228 个坡面点。两翼内退台面 14.35 米、后连接体 12.35 米、塔顶 31.20 米、雨棚 9.20 米均按原件核对。保留内部相交面、局部开边和细部接触，无整栋水密性声明。
- [近、中档 UV 防护](details/operations/UV.json)用原图集空白区保留 73 组采样值，基础色通道差最高约 2.48/255，法线贴图有一组局部差约 4.43/255。远档在 1024 图集内单独铺开，模拟半精度检测全套零面积三角面 30,652 → 0。近中远三档浮点 UV 均无退化。
- [24 视角](details/masked/AnnenbergCenter.json)中远档主体轮廓交并比均值 99.48% → 99.93%，深度差超过 1 米的平均投影 153.68 → 8.49 平方米，深度差第 95 百分位的视角均值 1.249 → 0.143 米。16 视角独立窗层可见投影的近中档交并比 82.21%，中远档 89.53%。细窗格和石饰在远处仍有简化。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [AnnenbergCenter](records/AnnenbergCenter.json) · [地面](details/AnnenbergCenter-grade.json) | 462 → 500 | 932 | 4.23 → 0.0 | 11.36 → 10.35 | [正面](views/AnnenbergCenter-main.webp) · [entrance](views/AnnenbergCenter-entrance.webp) · [雨棚](views/AnnenbergCenter-canopy.webp) · [翼楼](views/AnnenbergCenter-wing.webp) · [屋面](views/AnnenbergCenter-roof.webp) · [塔楼](views/AnnenbergCenter-tower.webp) · [踏步](views/AnnenbergCenter-stairs.webp) |

## 重建和回读

本次增量基于提交 `3034b8434d1cfea51dc6aecbabac2d14b707311d`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
python tools/annenberg_check.py prior work work/steps.json
cmp work/steps.json details/steps.json
python tools/masked_lod.py prior work work/masked Penn/AnnenbergCenter
cmp work/masked/Penn/AnnenbergCenter.json details/masked/AnnenbergCenter.json
python tools/approach.py work work/street
cmp work/street/Penn/AnnenbergCenter.json details/approach/AnnenbergCenter.json
```

### 编辑器复验

只取 AnnenbergCenter 重建目录并保留设置、相对贴图和特殊层。核对左坡顶、门槛与雨棚，留意玻璃背后的门厅深度、窗框交叉、夜间切档和碰撞。平地、斜坡分别保存再加载。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
