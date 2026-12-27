# 宾夕法尼亚大学 · Hill 北侧绿带、窗棂与桥栏

本批覆盖 1 个导入单元。差量重建后，Blender 4.3.2 回读 6 份 FBX，使用 5 组同镜图复核。远档主体合计 498 → 500 三角，独立 ZIP 合计 6.62 → 6.60 MB。按十进制计，本校完整候选 46 个导入单元中，最大单包 20.51 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

## Hill College House 近景与远档

- 以既有 270 组开窗为锚，近档中央竖梃外侧增加 4 毫米厚度，侧梃背面收进 3 毫米。同向共面交片中心从外部可见的数量从 1,944 降至 0，原交片面积合计 3.499 平方米。窗层没有改动。近档与中档各用 26,730 条射线复核窗到墙身的间距，均为 18 毫米。
- 近中档收起了绿带内部重复的底面。远档从入口门楣内和门背回收 8 个三角面，给北侧绿带补充顶面和侧壁。按原 4,096 像素底色取样，在远档 1,024 像素贴图空位复用颜色。三档 78,147 个内点高差从 8 厘米降到零，14,447 个边石点从 6 厘米降到 2 厘米。在地面上方 25 毫米处，16 个方位共 19,948 个横向测位，原远档漏掉 1,176 处并多出 4 处，现三档命中数均为 17,896 且命中位置一致。
- 远档桥栏立柱从每边 3 根恢复到 4 根。只移除上下端埋入桥面和栏杆内的封口，保留 64 个三角面配额。三档分别通过 1,955 个桥面和岸线测点、120 个沟底测点、16 个门扇测点、243 个院台测点及 62 个屋顶尖饰支点。院台高 3.60 米，屋面 22.95 米，顶点 23.95 米，均按模型局部零点计算。

[专项测点](details/north.json) · [接近地面横测](details/approach/HillCollegeHouse.json) · [透明度与切档](details/masked/HillCollegeHouse.json) · [操作明细](details/operations)

### 尚需实机观察

近中档各有 570 条多面共用边，远档有 278 条开边，需按内部接合与外壳分开看。对恰好沿南侧墙边的投影，部分像素首个命中面背向镜头。沿边内外各偏移 1 毫米，共发射 8,664 条射线，命中面中未测得反向面。保留掠视角和远档边石 2 厘米的观察项，尤其关注斜坡、桥头碰撞、门缝及快速拉远的效果。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [HillCollegeHouse](records/HillCollegeHouse.json) · [地面](details/HillCollegeHouse-grade.json) | 498 → 500 | 1040 | 15.14 → 15.14 | 6.62 → 6.60 | [整体](views/HillCollegeHouse-overview.webp) · [入口桥](views/HillCollegeHouse-bridge.webp) · [北向](views/HillCollegeHouse-north.webp) · [近档窗棂](views/HillCollegeHouse-bar.webp) · [屋面](views/HillCollegeHouse-roof.webp) |

## 重建和回读

本次增量基于提交 `1cbfa8270d97c0456a8cb67a2c40761edbd7d686`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
python tools/planting_check.py prior work work/north.json
cmp work/north.json details/north.json
python tools/masked_lod.py prior work work/masked Penn/HillCollegeHouse
cmp work/masked/Penn/HillCollegeHouse.json details/masked/HillCollegeHouse.json
python tools/approach.py work work/street
cmp work/street/Penn/HillCollegeHouse.json details/approach/HillCollegeHouse.json
```

[复验脚本](tools/planting_check.py)内含上一批桥面、庭院和屋顶几何断言。绿带按间隔 55 毫米取样，未更改场地的世界高程。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
