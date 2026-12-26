# 宾大三栋原生窗模型的 UV 修补

本目录给出三栋独立离线候选的模型差量、可重放脚本、完整 SHA-256 和同镜诊断。每栋只需三个主体 FBX、三个独立原生窗 FBX、十张 PNG 和一份本地设置。保留原来的 7400 文件格式、米制原点、三角形索引、坐标、分离法线和所有原有效 UV。仅对退化面重建 UV 和切线基，整理主体中共 81 处跨目录 PNG 字段，并无损重压 FBX 数组。未改建筑体形及原生窗，未执行 CS2 Editor 或游戏验收。

| 同镜诊断 | 主体三角形，近 / 中 / 远 | 各档原生窗三角形 | 修复前点缩 UV，近 / 中 / 远 | 修复后 | 独立目录字节，前 → 后 |
|---|---|---|---|---|---|
| [Houston Hall](HoustonHall/matched.webp) | 13,908 / 9,288 / 244 | 204 | 9,498 / 4,902 / 0 | 0 | 20,211,423 → 20,080,399 |
| [Irvine Auditorium](IrvineAuditorium/matched.webp) | 19,196 / 14,504 / 1,040 | 518 | 10,744 / 6,916 / 26 | 0 | 23,731,685 → 24,276,893 |
| [Steinberg–Dietrich Hall](SteinbergDietrich/matched.webp) | 24,036 / 14,028 / 1,248 | 330 | 17,834 / 7,850 / 0 | 0 | 18,188,760 → 18,162,114 |

统计按本地独立设置，含贴图和 settings。Irvine 增加 545,208 字节，三栋合计增加 387,538 字节。没有降分辨率，近中共享 4096，远档前两栋 2048、Steinberg 1024。三栋共 57,770 个点缩三角面、52,536 个零长度副切线角已修复。图中粉色仅标记零面积 UV，蓝色代表示意窗。两列共用实际 Blender 回读几何和同一组命中点，分别采样修前、修后 UV。关掉标记后，实际基色变化极小。

## 复现

从本目录运行。指定的 Penn 克隆须已有 [2b4d799](https://github.com/YansongG-HKU/Penn-CS2-Assets/tree/2b4d7993b8e481ac3984e2cf23857b9e95e8d138) 对象。脚本仅通过本地 git show 读取，不切换分支。重建先验证 Direct 四个分片合成后的 SHA 和 consolidated 清单，按 batch02 指定记录恢复，再将共用的 Houston Emissive 原字节置于各自目录，生成只指向本目录的五个 LOD1 别名。也可用 `--base` 传入完全匹配该栋 manifest.json 源哈希的 17 文件目录。不要将不同来源的旧试验版叠加。

重放环境为 Python 3.12.14、NumPy 2.3.5、Pillow 13.0.0、zstandard 0.25.0、zlib 1.3.2、Blender 4.3.2 与 DejaVu Sans。使用普通模式运行 Python，保留断言。不同压缩器可能产生不同字节，重放遇到 SHA 差异会停止。输出必须是新目录。

```sh
set -eu
repo="$(git rev-parse --show-toplevel)"
work="$(mktemp -d)"
for name in HoustonHall IrvineAuditorium SteinbergDietrich
do
    python3 replay.py "$name" --repo "$repo" --source-only --out "$work/source/$name"
    python3 replay.py "$name" --base "$work/source/$name" --out "$work/candidate/$name"
    blender -b -t 1 --factory-startup --python-exit-code 1 --python repair.py -- \
        "$name" "$work/source/$name" "$work/candidate/$name" "$work/check/$name"
    python3 check.py "$name" "$work/source/$name" "$work/candidate/$name" "$work/check/$name"
done
printf '%s\n' "$work"
```

每个 `.fbx.zst` 使用同名原 FBX 作 Zstandard 原始字典。PNG 差量包含在 atlas.py 和 profiles.py 中。向上述 Blender 命令末尾追加 `--rebuild-fbx` 可在新的核验目录内直接从源 FBX 重新制作，再比对候选 SHA。每栋的 manifest.json 记录全部源文件、差量、结果哈希，blender.json 记录 Blender 回读与几何测点，checks.json 记录像素、窗后发光和八向轮廓数据。临时 npz 用于本地复查，不带入试导入目录。

## 验证边界

- 原先每个受影响的面三个 UV 相同。新 UV 为 8 × 8 像素范围内的正向三角形。Houston 直接复用已有的两个 16 × 16 同值色块，全套 PNG 字节不变。Irvine 和 Steinberg 只在图集空位复制各旧点最邻近像素，分别有九块和七块 64 × 64 色块。所有相关档位的原 UV 三角形与新增色块外扩 64 像素的范围无交集。原图其余像素及非 IDAT 块均校验不变。各栋所有 Emissive 和原生窗文件逐字节不变。
- 五种贴图按最近邻采样均保持原值。双线性采样与旧点的最大绝对通道差为基色 1.45、法线 2.48、MaskMap 0.97、ControlMask 0.49 以内，单位为 8 位通道值。原本无有效切线基的表面仍需在游戏中观察法线响应、斜视与缩小过滤。统一色块只保留既有单色效果，没有推断新的实景细节。
- 每个原生窗三角面向内发射七条射线，三档共 22,092 条均在一米内命中主体，命中处 Emissive RGB 最近邻和双线性采样均为零。实际昼夜窗光仍待引擎确认。
- 排除每档十二个地块面后，以 9 × 7 网格向上测下包络。Houston 近中每档 53 个命中中 49 个落在零面，另外四个对应两翼向外挑出的窗体下沿，高 0.8 米。其余档位的命中处均在零面一毫米以内。这里只是抽样，不认证斜坡、碰撞或通行。
- 每档排除地块，包含窗片，在 17° 仰角、八个方位、224 × 128 网格下比较外轮廓。近中最小 IoU 均为 100%，中远最小值依表序为 90.64%、95.42%、95.13%。这三个中远差异保留在候选内。Houston 的 244 面远档已经有两座 19.8 米烟囱、17.4 米中央屋脊和两侧坡顶。翼脊从近中 21.4 米降至远档 21.0 米，四个凸窗也有简化。旧报告中 544 面远档的分数和入口坡道不能转用于此版。
- 只在获准的独立机器用 Asset Importer 分栋试放，保留构建号、预设、日志和同镜日夜截图，检查原生窗、切档、平地及坡地接地、道路入口、碰撞、保存及重开。任一项异常时保留原始目录作为对照。参见仓库 `_offline-import/20261203/editor-acceptance-receipt.md`。
