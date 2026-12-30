# 宾夕法尼亚大学 · Quad 的 31 段窗台、台阶和远档

本批覆盖 31 个导入单元。差量重建后，Blender 4.3.2 回读 186 份 FBX，使用 37 组同镜图复核。远档主体合计 6,724 → 9,706 三角，独立 ZIP 合计 213.16 → 175.89 MB。按十进制计，本校完整候选 46 个导入单元中，最大单包 20.51 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

### 窗和入口

以每一段原来的墙、坡顶、楼层和门洞为基准，逐窗处理窗框穿过室内窗面、悬空窗台及老虎窗下部进入坡面的问题。窗洞保持 18 毫米净衬距，老虎窗玻璃下沿随实际坡面裁切。拆掉 [Fitler 门前](views/QuadFitler-entry.webp) 与正门重合的一樘窗及其框件。三档保留 5,270 个窗层三角面，逐段对照近档的窗面位置和 UV。中档使用来自近档的可见窗棂面，远档由中档窗框和石材投影生成带透明通道的饰面，保留独立窗层。各段的 [建模记录](details/operations) 内可以查到替换范围和表面转印数据。

- **回读**　从 Blender 回读结果向窗后取样 2,703,510 次，衬距在 17.996 至 18.004 毫米之间。按 1 毫米检测厚度、略去开口外沿 1 毫米计算，近中远档框墙与窗面相交配对数由 42,314 / 10,682 / 130 降至零。高于地面的无支撑组由 1,860 / 1,860 / 0 降至零。可见同向叠面中心由 10,546 / 2 / 234 降至零。隐藏接合面经裁剪后有开边，单个构件并非都独立封闭。
- **高程**　地块下表面 −0.05 米、铺面 0 米，入口三阶面高 0.20 / 0.40 / 0.60 米。对台阶与顶平台取样 836,163 次、地块底面 436,821 次、入口 241,893 次。五条贴地剖线中，相邻档位深度改变超过 0.25 米的投影线长合计，近中档从 31.20 米降到零，中远档从 563.31 米降到 9.81 米。这些是多视角累计量，不能看作地基的实际缝宽。详见[逐段实测](details/steps)。
- **三角面和 UV**　近档主体 369,966 → 261,696，中档 272,838 → 212,034。远档保留阶梯、山墙、烟囱与入口体量，主体每段 226 至 446 个三角形。主体 UV 在半精度模拟下有塌缩或翻向风险的三角形由 163,026 / 91,758 / 4 降至零，远档窗层相应的 249 个也全部消除。模拟仅用于测试量化余量。
- **切换**　16 视角可见窗面交并比按段等权平均，近中档 83.03% → 96.22%，中远档 78.80% → 90.33%。31 段均有提升。合成二倍、四倍缩小后中远档分别为 85.23% 和 77.61%。按实际透明通道裁切的 [24 视角](details/masked) 中，中远档轮廓交并比平均 99.43% → 99.76%，共有投影内深度跳变大于 1 米的平均面积 3.91 → 1.71 平方米。部分山墙转角和饰面仍有前后面采样差异，单段平均差异超过 2 毫米的投影面积最大约 0.222 平方米，待编辑器检查。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [QuadAshhurst](records/QuadAshhurst.json) · [地面](details/QuadAshhurst-grade.json) | 196 → 306 | 454 | 0.95 → 0.95 | 7.32 → 5.93 | [全景](views/QuadAshhurst-main.webp) |
| [QuadBaird](records/QuadBaird.json) · [地面](details/QuadBaird-grade.json) | 172 → 286 | 420 | 0.99 → 0.99 | 7.35 → 5.84 | [全景](views/QuadBaird-main.webp) |
| [QuadBaldwinE](records/QuadBaldwinE.json) · [地面](details/QuadBaldwinE-grade.json) | 120 → 226 | 338 | 0.61 → 0.61 | 7.27 → 5.97 | [全景](views/QuadBaldwinE-main.webp) · [山墙](views/QuadBaldwinE-gable.webp) |
| [QuadBaldwinW](records/QuadBaldwinW.json) · [地面](details/QuadBaldwinW-grade.json) | 180 → 286 | 436 | 0.94 → 0.94 | 6.90 → 5.49 | [全景](views/QuadBaldwinW-main.webp) |
| [QuadBishopWhite](records/QuadBishopWhite.json) · [地面](details/QuadBishopWhite-grade.json) | 204 → 306 | 472 | 1.2 → 1.2 | 6.85 → 5.35 | [全景](views/QuadBishopWhite-main.webp) |
| [QuadBodine](records/QuadBodine.json) · [地面](details/QuadBodine-grade.json) | 204 → 306 | 472 | 0.94 → 0.94 | 5.44 → 5.39 | [全景](views/QuadBodine-main.webp) |
| [QuadBrooks](records/QuadBrooks.json) · [地面](details/QuadBrooks-grade.json) | 204 → 306 | 472 | 1.2 → 1.2 | 5.58 → 5.49 | [全景](views/QuadBrooks-main.webp) |
| [QuadButcher](records/QuadButcher.json) · [地面](details/QuadButcher-grade.json) | 324 → 426 | 648 | 2.19 → 2.19 | 5.08 → 4.94 | [全景](views/QuadButcher-main.webp) · [端墙](views/QuadButcher-side.webp) |
| [QuadCarruth](records/QuadCarruth.json) · [地面](details/QuadCarruth-grade.json) | 120 → 226 | 338 | 0.5 → 0.5 | 7.19 → 5.87 | [全景](views/QuadCarruth-main.webp) |
| [QuadChestnut](records/QuadChestnut.json) · [地面](details/QuadChestnut-grade.json) | 180 → 286 | 436 | 0.94 → 0.94 | 6.66 → 5.44 | [全景](views/QuadChestnut-main.webp) |
| [QuadClassOf28](records/QuadClassOf28.json) · [地面](details/QuadClassOf28-grade.json) | 204 → 306 | 470 | 0.95 → 0.95 | 5.48 → 5.41 | [全景](views/QuadClassOf28-main.webp) |
| [QuadCleemann](records/QuadCleemann.json) · [地面](details/QuadCleemann-grade.json) | 264 → 366 | 534 | 1.32 → 1.32 | 6.85 → 5.24 | [全景](views/QuadCleemann-main.webp) |
| [QuadCoxe](records/QuadCoxe.json) · [地面](details/QuadCoxe-grade.json) | 204 → 306 | 470 | 0.89 → 0.89 | 6.86 → 5.45 | [全景](views/QuadCoxe-main.webp) |
| [QuadCraig](records/QuadCraig.json) · [地面](details/QuadCraig-grade.json) | 204 → 306 | 470 | 1.23 → 1.23 | 6.56 → 5.41 | [全景](views/QuadCraig-main.webp) |
| [QuadEFSmith](records/QuadEFSmith.json) · [地面](details/QuadEFSmith-grade.json) | 204 → 306 | 472 | 1.2 → 1.2 | 6.78 → 5.34 | [全景](views/QuadEFSmith-main.webp) |
| [QuadFitler](records/QuadFitler.json) · [地面](details/QuadFitler-grade.json) | 180 → 286 | 420 | 0.95 → 0.95 | 6.55 → 5.36 | [全景](views/QuadFitler-main.webp) · [入口](views/QuadFitler-entry.webp) |
| [QuadFoerderer](records/QuadFoerderer.json) · [地面](details/QuadFoerderer-grade.json) | 204 → 306 | 472 | 1.2 → 1.2 | 6.76 → 5.36 | [全景](views/QuadFoerderer-main.webp) |
| [QuadFranklin](records/QuadFranklin.json) · [地面](details/QuadFranklin-grade.json) | 204 → 306 | 486 | 1.2 → 1.2 | 6.60 → 5.31 | [全景](views/QuadFranklin-main.webp) |
| [QuadHopkinson](records/QuadHopkinson.json) · [地面](details/QuadHopkinson-grade.json) | 180 → 286 | 420 | 0.95 → 0.95 | 7.03 → 5.55 | [全景](views/QuadHopkinson-main.webp) |
| [QuadLeidy](records/QuadLeidy.json) · [地面](details/QuadLeidy-grade.json) | 204 → 306 | 488 | 0.87 → 0.87 | 6.69 → 5.18 | [全景](views/QuadLeidy-main.webp) |
| [QuadLippincott](records/QuadLippincott.json) · [地面](details/QuadLippincott-grade.json) | 180 → 286 | 436 | 1.22 → 1.22 | 6.65 → 5.37 | [全景](views/QuadLippincott-main.webp) |
| [QuadMagee](records/QuadMagee.json) · [地面](details/QuadMagee-grade.json) | 264 → 366 | 566 | 1.79 → 1.79 | 6.39 → 5.14 | [全景](views/QuadMagee-main.webp) |
| [QuadMcKean](records/QuadMcKean.json) · [地面](details/QuadMcKean-grade.json) | 264 → 366 | 630 | 1.52 → 1.52 | 5.88 → 4.68 | [全景](views/QuadMcKean-main.webp) · [端墙](views/QuadMcKean-side.webp) |
| [QuadMorgan](records/QuadMorgan.json) · [地面](details/QuadMorgan-grade.json) | 204 → 306 | 470 | 0.89 → 0.89 | 6.43 → 5.33 | [全景](views/QuadMorgan-main.webp) |
| [QuadMorris](records/QuadMorris.json) · [地面](details/QuadMorris-grade.json) | 264 → 366 | 598 | 1.79 → 1.79 | 6.37 → 4.89 | [全景](views/QuadMorris-main.webp) |
| [QuadNewYorkAlumni](records/QuadNewYorkAlumni.json) · [地面](details/QuadNewYorkAlumni-grade.json) | 180 → 286 | 418 | 0.95 → 0.95 | 7.17 → 5.63 | [全景](views/QuadNewYorkAlumni-main.webp) |
| [QuadRodney](records/QuadRodney.json) · [地面](details/QuadRodney-grade.json) | 204 → 306 | 486 | 1.2 → 1.2 | 6.77 → 5.37 | [全景](views/QuadRodney-main.webp) |
| [QuadSmith](records/QuadSmith.json) · [地面](details/QuadSmith-grade.json) | 180 → 286 | 420 | 0.99 → 0.99 | 6.97 → 5.57 | [全景](views/QuadSmith-main.webp) |
| [QuadSpeakman](records/QuadSpeakman.json) · [地面](details/QuadSpeakman-grade.json) | 348 → 446 | 762 | 1.49 → 1.49 | 14.63 → 13.51 | [全景](views/QuadSpeakman-main.webp) · [端墙](views/QuadSpeakman-side.webp) |
| [QuadWarwick](records/QuadWarwick.json) · [地面](details/QuadWarwick-grade.json) | 500 → 366 | 568 | 0.29 → 1.32 | 7.10 → 5.52 | [全景](views/QuadWarwick-main.webp) |
| [QuadWilson](records/QuadWilson.json) · [地面](details/QuadWilson-grade.json) | 180 → 286 | 434 | 1.23 → 1.23 | 6.98 → 5.56 | [全景](views/QuadWilson-main.webp) · [窗台](views/QuadWilson-joint.webp) |

## 重建和回读

本次增量基于提交 `b2cda42771b2df2e9f4e167e3529cece3f1b5a8d`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
python tools/quad_check.py prior work work/steps
python tools/masked_lod.py prior work work/masked $(python -c 'import json;print(*json.load(open("index.json")))')
python tools/approach.py work work/street
python tools/contact_views.py work work/low
python - <<'PY'
import json
from pathlib import Path
for k in json.load(open('index.json')):
    nm=k.split('/')[1]+'.json'
    for f,d in [('masked','masked'),('street','approach'),('low','low'),('steps','steps')]:
        assert (Path('work')/f/(k+'.json')).read_bytes()==(Path('details')/d/nm).read_bytes(),(k,f)
PY
```

逐段的 `hidden.json` 对比了接合面裁剪前后近档的 36 视角投影。两面采样和仅正面采样都没有出现轮廓损失。Wilson 有一处共边像素的深度光栅值相差 0.139 米，用 25 条独立射线复核，最大深度差小于 0.008 毫米。保留 [Wilson 窗台同镜](views/QuadWilson-joint.webp) 和裁剪前的生成代码，供复查。独立重放命令从实际交付文件验证最终状态，不需要历史中间项目。

[宾大改造项目报道](https://penntoday.upenn.edu/news/after-multiphase-renovation-project-historic-quad-made-whole-again)可用于核对改造范围。这里按仓库现有设计的局部米制高程处理，未获得逐段竣工控制点。Ward、McClelland 和 Memorial Tower 另作专项处理。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
