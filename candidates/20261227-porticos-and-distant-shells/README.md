# 宾夕法尼亚大学 · 运动场、博物馆与远档轮廓

本批覆盖 4 个导入单元。差量重建后，Blender 4.3.2 回读 24 份 FBX，使用 5 组同镜图复核。远档主体合计 7,278 → 2,000 三角，独立 ZIP 合计 35.40 → 34.27 MB。按十进制计，本校完整候选 46 个导入单元中，最大单包 20.83 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

### Franklin Field 看台、场地和西侧台阶

- 远档主体 4,822 → 500 三角，单包 1.465 MB。西侧台阶保留原始两端和上部平台，中间使用倾斜面概括。按中档看台高度拟合上下两条斜面、内缘和场地接触带，保留独立窗层。1,144 个窗层测点均有支撑。跑道走向、码线和顶缘分段取自现有导出文件。五张远档贴图采用 1,024 像素边长，未引入外部图像。
- 旧远档有 105 处顶缘构件。新版将中档的 128 段实际位置投到前、上、后三条贴图带。按 BaseColor 的透明度大于 0.5 进行[专项射线检查](details/FranklinField-alpha.json)，128 处实体和 127 处间隔的中心均匹配。另沿曲线每 4 厘米取样，12,515 点的三条带各读出 128 段。顶缘下方三处未命中在中档同样存在。
- 专项对照用 0.14 米网格、1,761,296 个垂直测点。扣除透明部分后，共同覆盖处的顶面高差大于 1 米的面积从 47.29 降至 29.93 平方米，底面从 29.36 降至 24.25 平方米。底面大于 5 厘米的面积从 1,716.10 降至 1,390.35 平方米。仅中档底面覆盖约 13.23 平方米，仅远档底面覆盖约 21.42 平方米。底面平均绝对差从 1.56 增至 2.77 厘米。
- 下表未裁透明的几何数字为 46.14 → 134.57 平方米。必须在游戏检查远距采样、看台顶缘、开边、坡地穿插、窗面、碰撞和室外台阶。若顶缘透明失效，不可把本候选当作通过。Quad Warwick 是单个拼接段，余下 33 段未借用它的结论。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [QuadWarwick](records/QuadWarwick.json) · [地面](details/QuadWarwick-grade.json) | 552 → 500 | 713 | 0.15 → 0.29 | 7.44 → 7.10 | [远景](views/QuadWarwick-distant.webp) |
| [SteinbergDietrich](records/SteinbergDietrich.json) · [地面](details/SteinbergDietrich-grade.json) | 1248 → 500 | 830 | 0.0 → 0.0 | 17.64 → 17.21 | [远景](views/SteinbergDietrich-distant.webp) |
| [PennMuseum](records/PennMuseum.json) · [地面](details/PennMuseum-grade.json) | 656 → 500 | 676 | 0.0 → 0.0 | 8.86 → 8.50 | [远景](views/PennMuseum-distant.webp) |
| [FranklinField](records/FranklinField.json) · [地面](details/FranklinField-grade.json) | 4822 → 500 | 786 | 46.14 → 134.57 | 1.45 → 1.46 | [远景](views/FranklinField-distant.webp) · [看台](views/FranklinField-crest.webp) |

## 重建和回读

本次增量基于提交 `74ff1faec43a8157cf76ef0cb906bb8000c32c48`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
mkdir -p work/prior
cp previous.json work/prior/index.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- work/previous work/prior/cache previous.json '.'
mkdir -p work/profile/Penn
cp details/FranklinField-profile.json work/profile/Penn/FranklinField.json
python tools/stadium_check.py work/prior work work/profile work/alpha.json
```



## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
