# 宾夕法尼亚大学 · Houston Hall 北门、两翼与双层凸窗

本批覆盖 1 个导入单元。差量重建后，Blender 4.3.2 回读 6 份 FBX，使用 7 组同镜图复核。远档主体合计 244 → 500 三角，独立 ZIP 合计 17.52 → 18.04 MB。按十进制计，本校完整候选 46 个导入单元中，最大单包 20.51 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

## 北门与街道一侧分别检查

[校方设施记录](https://facilities.upenn.edu/maps/locations/houston-hall)和 [PennAccess](https://facilities.upenn.edu/sites/default/files/pennaccess/pa0245-houstonhall.pdf)确认 Penn Commons 一侧的中央木门和浅坡。按[原模型](../../HoustonHall/SOURCES.txt)以 +Y 为北，保留 −Y 的 Spruce Street 台阶。本批直接在现有三档模型上修正，未取用旧试件二进制。北门按南门木作简化，坡长 4.87 米、高差 0.356 米、平台高 0.36 米采用[先前近似剖面](../../_audit/20261124-houston-north-entry-and-roof-trial.md)。东南侧次入口和室内未复原。没有实地标高和通行合规结论。

- 中、近档各校正 102 组窗框，34 处内收，修正横竖分格同面交叉，连上原来脱离主体的 42 组部件。外露同向重合中心 704 / 4 / 0 → 0 / 0 / 0。两翼[四个两层凸窗](../../_audit/20261125-houston-lod2-four-wing-bays.md)下方补齐支承。恢复远档石帽、双坡顶、两座烟囱和五级台阶。模型 Z=0 为原场地板上表面，板底 −0.05 米，主屋脊 17.40 米，左右翼脊 21.40 米，顶饰 21.50 米。
- [重建后回导](details/steps.json)每档核对北门斜面 10,823 点、南面踏步 10,020 点、凸窗 52,608 点和窗后支承 13,464 点。各档 102 个窗位共用相同 UV。转角斜视方位 270°、仰角 8° 下，近中档的东南侧窗帽下缘各有一个像素疑似背面。每档独立发射 961 条邻域射线，465 条命中正面，496 条位于轮廓外，没有背面首命中。
- [UV 防护](details/operations/UV.json)迁移 28 组原 UV 采样，五张共用贴图尺寸不变，原基础色最大通道取样差 1.37/255。另为面板分配[两处独立留白](details/operations/portal.json)。全套模拟半精度下退化三角面由 62 降至 0。原远档自发光图上 314 个高于 32/255 的亮点中心均在有效 UV 外，按 6 厘米间距从四面取样未发现有效亮点。重投影沿用中档无亮点的主体自发光图，保留独立窗层。此项无法代表游戏夜景。
- [24 个角度](details/masked/HoustonHall.json)中远档主体轮廓交并比均值 98.87% → 99.85%，深度差超过 1 米的平均投影 156.15 → 3.99 平方米，深度差第 95 百分位的视角均值 1.434 → 0.120 米。顶视高度超过 2 米的轮廓交并比从 93.35% 提升至 99.66%，仅中档覆盖的面积 134.63 → 6.45 平方米。两档共同覆盖处的垂直差超 1 米面积从 0 增至 3.04 平方米，主要为四处凸窗上方的高窗石饰和主门上方小窗台。远档省略突出的细石饰，墙面保留投影颜色。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [HoustonHall](records/HoustonHall.json) · [地面](details/HoustonHall-grade.json) | 244 → 500 | 704 | 0.0 → 3.04 | 17.52 → 18.04 | [南向](views/HoustonHall-south.webp) · [北门](views/HoustonHall-north.webp) · [浅坡](views/HoustonHall-approach.webp) · [南阶](views/HoustonHall-street.webp) · [东向](views/HoustonHall-east.webp) · [窗台](views/HoustonHall-sill.webp) · [屋面](views/HoustonHall-roof.webp) |

## 重建和回读

本次增量基于提交 `9744c2e09079488190fbc210d75cd5563ea69101`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
python tools/houston_check.py prior work work/steps.json
cmp work/steps.json details/steps.json
python tools/masked_lod.py prior work work/masked Penn/HoustonHall
cmp work/masked/Penn/HoustonHall.json details/masked/HoustonHall.json
python tools/approach.py work work/street
cmp work/street/Penn/HoustonHall.json details/approach/HoustonHall.json
```

### 导入前

只取重建出的 HoustonHall 目录，随附 settings.json、窗层和所有相对贴图。在测试存档观察夜间窗带和两侧入口、平地与斜坡下接地、门前通路、地块边缘碰撞、切档时屋脊和窗框，最后保存重载。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
