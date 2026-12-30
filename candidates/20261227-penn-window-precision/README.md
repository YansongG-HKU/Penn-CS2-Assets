# 宾夕法尼亚大学 · 五栋主体贴图和 Wistar 斜墙窗层

本批覆盖 5 个导入单元。差量重建后，Blender 4.3.2 回读 33 份 FBX，使用 11 组同镜图复核。远档主体合计 2,450 → 2,450 三角，独立 ZIP 合计 54.33 → 49.37 MB。按十进制计，本校完整候选 46 个导入单元中，最大单包 18.06 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

### 主体、窗层和贴图精度

- 五栋主体共 26,471 个三角面在半精度 UV 模拟中塌缩、翻转或过小。重新分配贴图区域后，风险数降至零。Fisher Fine Arts 的近、中档各修正一处窗角风险，共联动 22 个窗面。所有窗角保持原 5 × 5 房间格。
- [30 个保持形体的 FBX](details/fidelity) 包含 248,075 个三角面，导入位置、三角索引和法线与前版一致。按原贴图测试 8,477,780 个保留样本，无差异。另测 1,323,550 个修改样本，以 255 为满量程，最大通道差 2.084，平均 0.028。模拟半精度后，误差超过 3 的样本从 16,070 降至 0，最大值从 118.41 降至 2.914。此项为压力测试，不推断游戏的存储格式。
- [Wistar 窗层三档复测](details/wistar.json) 单独统计。三档共 653 个精度风险面清零。远档旧窗层中 550 个 UV 极小面和半精度下的 15 处相交一并消除。重新使用近档 1,186 组完整窗格，各组沿法向外移 13 毫米。远档窗层由 3,635 降为 2,978 个三角面，三档全层依次为 3,638、3,502、3,474。主体三档仍为 642、510、486 个三角面。
- 在 Blender 回读结果上，每档检查 196,548 个背墙位置，无空缺或小于 1 毫米的间隙。近、中档距墙约 5 毫米，远档约 18 毫米。三档各 14 个向外射线在 70 厘米内命中，限于第 1196 和 1197 面前方约 16 厘米以外的挑边，保留该处实有造型。近远档双向各查 11,912 个窗面取样点，未发现失配或房间 UV 改变。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [FisherFineArts](records/FisherFineArts.json) · [地面](details/FisherFineArts-grade.json) | 500 → 500 | 805 | 64.77 → 64.77 | 20.51 → 18.06 | [全景](views/FisherFineArts-main.webp) · [局部](views/FisherFineArts-surface.webp) |
| [PennMuseum](records/PennMuseum.json) · [地面](details/PennMuseum-grade.json) | 500 → 500 | 676 | 0.0 → 0.0 | 8.50 → 7.56 | [全景](views/PennMuseum-main.webp) · [局部](views/PennMuseum-surface.webp) |
| [SteinbergDietrich](records/SteinbergDietrich.json) · [地面](details/SteinbergDietrich-grade.json) | 500 → 500 | 830 | 0.0 → 0.0 | 17.21 → 15.34 | [全景](views/SteinbergDietrich-main.webp) · [局部](views/SteinbergDietrich-surface.webp) |
| [VanPeltLibrary](records/VanPeltLibrary.json) · [地面](details/VanPeltLibrary-grade.json) | 464 → 464 | 1908 | 2.58 → 2.58 | 5.40 → 5.83 | [全景](views/VanPeltLibrary-main.webp) · [局部](views/VanPeltLibrary-surface.webp) |
| [WistarInstitute](records/WistarInstitute.json) · [地面](details/WistarInstitute-grade.json) | 486 → 486 | 3474 | 0.26 → 0.26 | 2.72 → 2.58 | [全景](views/WistarInstitute-main.webp) · [局部](views/WistarInstitute-surface.webp) · [转角](views/WistarInstitute-corner.webp) |

## 重建和回读

本次增量基于提交 `eec1f04edfa2bd7dcc1bb4d3eb986203b9c69986`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
python tools/wistar_check.py prior work work/wistar.json
cmp work/wistar.json details/wistar.json
python tools/penn_fidelity.py prior work work/fidelity
python tools/masked_lod.py prior work work/masked $(python -c 'import json;print(*json.load(open("index.json")))')
python tools/approach.py work work/street
python tools/contact_views.py work work/low
python - <<'PY'
import json
from pathlib import Path
for k in json.load(open('index.json')):
    nm=k.split('/')[1]+'.json'
    for f,d in [('masked','masked'),('street','approach'),('low','low'),('fidelity','fidelity')]:
        assert (Path('work')/f/(k+'.json')).read_bytes()==(Path('details')/d/nm).read_bytes(),(k,f)
PY
```

同镜图共 54 帧，使用相同机位和照明。玻璃及窗层用统一色显示，不据此判定游戏反射或夜景。原有场地基准、建筑高度和其他尚未查明的远档差异仍按各项记录保留。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
