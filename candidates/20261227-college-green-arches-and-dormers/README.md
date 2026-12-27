# 宾夕法尼亚大学 · College Hall 石阶、尖拱门和老虎窗

本批覆盖 1 个导入单元。差量重建后，Blender 4.3.2 回读 8 份 FBX，使用 8 组同镜图复核。远档主体合计 344 → 499 三角，独立 ZIP 合计 8.17 → 6.99 MB。按十进制计，本校完整候选 46 个导入单元中，最大单包 20.51 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

## College Green 台阶和入口

[宾大设施页](https://facilities.upenn.edu/maps/locations/college-hall)给出北门通往首层的 15 至 20 级石阶。按[原件记录](../../CollegeHall/SOURCES.txt)，College Green 一侧为本地负 Y。参照[北立面照片](https://commons.wikimedia.org/wiki/File:North_facade_of_College_Hall,_Penn_Campus.jpg)的门廊关系，在 11 × 7 既有地块试做 18 级，每级升 0.17 米，进深 0.30 米。门槛取 3.06 米。中央木门、尖拱、石柱、窗位和立灯均为模型估算。没有测绘高程，东侧无障碍路线和室内仍待核对。沿用模型已有的六个小角尖，不加历史大端塔。

- [三档回导测点](details/steps.json)包括每档 29,502 个梯段点、6,795 个平台点及 5,405 个门前点。远档以斜面表示台阶，和离散踏面最大差约 15.62 厘米。近、中档用完整石阶。保留前后绿地，在入口处断开草坪并露出踏步。
- 近、中、远主体 101,349 / 71,489 / 344 → 97,132 / 66,828 / 499。修正 270 组尖拱的接角，移开窗台与窗棂间的同平面重叠，补齐 459 块悬空檐饰的 2 厘米支承缺口。中央山墙前移后，删去其内部的另 9 块檐饰。全体外露重叠中心从 4,746 / 626 / 0 降至 0 / 0 / 0。保留部分结构内部接触及开边，无整栋水密性声明。
- 连接翼内 56 组窗片及附属框体撤下，8 组被墙角截去的窗移到完整墙面，对应窗框用同侧相邻原件补全。三档各留 261 组、2,615 个窗面三角，逐角 UV 相同。每档 172,590 个窗后采样均在 20 厘米内有支承。13 扇老虎窗底部另测每档 9,282 个点，原先均受坡屋面遮挡，旧远档背墙距离达到 29.09 至 35.28 米。调整基座并补齐远档小坡顶后，全部无遮挡且背墙距离为 5.38 至 6.01 厘米。五段屋顶平台逐档各测 56,515 点，另核对塔尖和灯顶。
- [近中档 UV](details/operations/UV.json)复用原图集的空白区，最大基础色样点偏差约 4.94/255。整包模拟半精度 UV 零面积面 118,142 → 0。远档 1024 图集独立铺开。两盏立灯的独立玻璃 FBX 仍用于近、中档，远档以简化灯体表示，沿用[官方特殊子网格分工](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)。旧远档正门两侧有 990 个窄带发光采样落在窗外。按中档主体重新投影后，远档主体发光图不再有超过 32 的亮点，仍须在游戏内实看独立窗层和灯罩。
- [24 视角](details/masked/CollegeHall.json)中远档主体轮廓交并比均值 99.75% → 99.78%，深度偏差大于 1 米的平均投影从 67.17 降到 36.06 平方米。16 个视角独立窗层的近中档可见投影交并比 89.74%，中远档 76.01%。远档省去细栏杆和部分窗棂，会多露窗面。512 像素背面检查仍有极少轮廓边界像素，保留标记，未认定实机无闪烁。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [CollegeHall](records/CollegeHall.json) · [地面](details/CollegeHall-grade.json) | 344 → 499 | 3114 | 41.68 → 15.01 | 8.17 → 6.99 | [总览](views/CollegeHall-main.webp) · [门廊](views/CollegeHall-portico.webp) · [塔楼](views/CollegeHall-tower.webp) · [东向](views/CollegeHall-east.webp) · [背面](views/CollegeHall-rear.webp) · [屋面](views/CollegeHall-roof.webp) · [门洞](views/CollegeHall-door.webp) · [局部](views/CollegeHall-detail.webp) |

## 重建和回读

本次增量基于提交 `90ca846b14ae622eddefe43f82018d8308ad9827`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
python tools/college_check.py prior work work/steps.json
cmp work/steps.json details/steps.json
python tools/masked_lod.py prior work work/masked Penn/CollegeHall
cmp work/masked/Penn/CollegeHall.json details/masked/CollegeHall.json
python tools/approach.py work work/street
cmp work/street/Penn/CollegeHall.json details/approach/CollegeHall.json
```

### 编辑器复验

只取重建后的 CollegeHall 目录。保留 settings、相对贴图、窗片和玻璃层。在平地与坡地查看门前踏步、门槛、草坪、折角窗与小坡顶，核对远档门拱、窗框、灯体和夜间外观。检查碰撞后保存并重载。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
