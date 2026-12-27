# 宾夕法尼亚大学 · Quad 转角、拱窗和纪念塔

本批覆盖 3 个导入单元。差量重建后，Blender 4.3.2 回读 18 份 FBX，使用 9 组同镜图复核。远档主体合计 1,264 → 1,338 三角，独立 ZIP 合计 43.79 → 40.53 MB。按十进制计，本校完整候选 46 个导入单元中，最大单包 20.51 MB。单包只含导入文件，不重复装入脚本、对照图、历史版本或源项目。

**范围限制**　[McClelland 场地记录](../20261120-mcclelland-site)和[设计方资料](https://www.beyerblinderbelle.com/work/view/university-of-pennsylvania-quadrangle-dormitories-renovation/)表明旧三层坡屋顶与改造后的露台、低矮天窗体量不符。本次只维护仓库原有代理模型的几何、窗层和切换表现，McClelland 不能按实景通过。2022 年上下庭院地面中位数相差约 4.07 米，不能据此设定露台、门槛或屋顶的高度。

### 三段分别处理

- **Ward**　根据八角塔与侧墙实际交线裁短八片受挡窗面，统一转角支点。保留塔、烟囱、阶梯、老虎窗和檐线。逐档使用同一套 214 个窗三角面。中远档可见窗交并比由 75.16% 提高至 89.08%。详见[转角窗](views/QuadWard-corner.webp)和[回读测量](details/steps/QuadWard.json)。
- **McClelland**　保留 12 个拱窗的轮廓，每个拱窗仍由 9 个窗面三角形组成。修正窗台、窗后衬面、入口三阶和平台，补齐前伸部分的承托。全段三档各 310 个窗三角面。中远档可见窗交并比 79.50% → 88.14%。见[拱窗](views/QuadMcClelland-arcade.webp)和[入口](views/QuadMcClelland-landing.webp)。
- **Memorial Tower**　近、中档各清除 52 张重复衬片。缩短伸入室内窗层的 232 / 52 组窗棂根部，保留原有外边线，补齐中档可见窗棂。未改三档独立窗层。早期试算只补中档时，中远档可见窗交并比从 85.17% 降到 71.12%。最终移去垛口底部和门楣背后 14 个有完整承托的接触面三角形，用 16 个三角形承载按实际中档投影的八片窗饰，交并比达到 90.28%。[窗棂](views/QuadMemorialTower-bays.webp)和[通道](views/QuadMemorialTower-portal.webp)均可同镜核对。
- **通道与塔冠**　[独立测点](details/steps/tower.json)按每档 4,108 条双向通道测线、54 个地坪点、56 个拱顶点和 1,558 个侧向测点核查，未命中遮挡。净宽 4.20 米，中线拱顶净高 5.42 米，主屋脊 18.275 米、最高点 41.34 米。六排 40 个垛口实体和 34 个间隙在前、后、上三个方向均区分正确。远档 60 条开边只在七个有实体衬面的接合处和八片裁切饰面。关闭裁切将遮住全部 52 樘窗。按实际基础色透明度复核 17,784 个位置，原图和二倍、四倍缩小都保持每樘窗可见。

### 共同复验

[窗层和高程](details/steps)使用实际回读三档结果。向窗后共取样 322,164 次。Ward 和 McClelland 的三阶分别高出原铺面 0.20、0.40 和 0.60 米，底面 −0.05 米，共取样台阶及平台 53,946 次、底面 28,182 次、入口 15,606 次。按窗边留 1 毫米、窗面两侧各检测 1 毫米计算，近、中档原有的 4,347 / 1,131 个穿插配对已消除。远档新测为零，旧 Ward 斜窗未套用轴向旧测，未填补旧数。无支撑组由 118 / 118 / 12 降至零，可见同向重面中心由 809 / 1 / 0 降至零。主体半精度 UV 塌缩或反向风险由 13,530 / 7,254 / 56 降至零，远档窗层的 3 个同类风险也已消除。

[透明裁切后的 24 视角](details/masked)按段等权平均，中远档轮廓交并比 99.54% → 99.76%，共有投影内深度改变超过 1 米的平均面积 6.24 → 4.18 平方米。五条贴地剖线中，深度差超过 25 厘米的中远档投影线长合计 48.26 → 3.51 米。16 视角可见窗面交并比近中档平均 82.63% → 96.12%，中远档平均 79.94% → 89.17%。缩小到二分之一和四分之一后，中远档为 85.02% 和 76.53%。

## 分项证据

[统计表](assets.csv)含三档主体、附加层合计、原始字节数、压缩包摘要与轮廓投影。核验记录还列出逐文件摘要、单位、PNG 引用、着色法线、浮点 UV 与半精度敏感区。表中高差面积取中档和远档共同覆盖处，统计顶面高差大于 1 米的平面投影。此通用检查按几何计算，不扣除透明像素。轮廓检查包含 17 个视角。同镜图用固定色标记独立窗层、玻璃和其他特殊表面。

地面记录在同一栋建筑的局部米制坐标中，核对主体上下表面和 −0.125、0.025、0.35、1.25 米四个高度的切线。线长包含内侧面和重合线，面积包含架空层与檐口。局部切档偏差不能直接换算为实景海拔误差，也不能单凭最低点判断悬浮或穿地。

| 资产和证据 | 远档主体三角 | 远档全层三角 | 高差面积 m² | ZIP MB | 同镜 |
|---|---:|---:|---:|---:|---|
| [QuadMcClelland](records/QuadMcClelland.json) · [地面](details/QuadMcClelland-grade.json) | 464 → 488 | 798 | 1.28 → 1.43 | 18.22 → 16.99 | [全景](views/QuadMcClelland-main.webp) · [拱廊](views/QuadMcClelland-arcade.webp) · [平台](views/QuadMcClelland-landing.webp) |
| [QuadWard](records/QuadWard.json) · [地面](details/QuadWard-grade.json) | 302 → 350 | 564 | 2.18 → 0.87 | 18.83 → 16.91 | [全景](views/QuadWard-main.webp) · [转角](views/QuadWard-corner.webp) · [侧面](views/QuadWard-return.webp) |
| [QuadMemorialTower](records/QuadMemorialTower.json) · [地面](details/QuadMemorialTower-grade.json) | 498 → 500 | 604 | 4.16 → 4.16 | 6.73 → 6.64 | [全景](views/QuadMemorialTower-main.webp) · [窗间墙](views/QuadMemorialTower-bays.webp) · [门廊](views/QuadMemorialTower-portal.webp) |

## 重建和回读

本次增量基于提交 `825c8b6279ae0d5fb434312dd9f1aa93d1a0ea09`。先按[屋面参考版](../20261226-roof-reference)说明在独立路径还原 `work/ref`，保留原目录。下列命令从当前候选目录执行，脚本按[层次表](layers.json)自动重放全部前置差量，输出目录必须尚未创建。三校分开重建，芝大独立住宅与食堂的组合场景不混入独立单元。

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
python tools/variants_check.py prior work work/steps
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
cmp work/steps/tower.json details/steps/tower.json
```

[逐段处理记录](details/operations)包含 UV、裁切、壳体和转印。纪念塔远档在 264 像素视角下，双面采样比剔除背面提前超过 2 毫米的投影均值仍有 1.56 平方米。编辑器需要专看垛口侧缘、窗棂、遮挡和坡地接合。McClelland 另需实际改建露台与两侧回廊的同基准剖面。

## 验收边界

2026-12-27 查阅 [Paradox 建筑资产流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings)和[导入指引](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)。本项目用 500 个三角面筛查远档主体开销，分别核算独立窗层和玻璃。缩减三角面后，仍需检查真实设备上的材质、反射、采样与切换距离。离线首检累计为三校 119 个独立资产，另计宾大 Quad 34 段。编辑器及游戏仍为 0/153。

后续在获准的独立 CS2 环境逐项导入。按文件 SHA 记录版本、导入警告、平地和坡地的落地、入口碰撞、昼夜窗面、玻璃、各距离切档与保存重载。待实机和标注疑项关闭后再评估合并，当前保持草稿。
