# 宾大建筑、球场与道具

本次覆盖 46 栋建筑及 5 件道具。候选共 799 个文件，含 299 个 FBX、449 张 PNG、51 份设置。
Blender 逐一回读了 299 个 FBX。45 组带有进一步观察项。**全套尚待游戏 Editor 导入和保存重载。**

[来源版本 2b4d7993](https://github.com/YansongG-HKU/Penn-CS2-Assets/commit/2b4d7993b8e481ac3984e2cf23857b9e95e8d138) · [跟踪 #2](https://github.com/YansongG-HKU/Penn-CS2-Assets/issues/2) · [草稿 PR #3](https://github.com/YansongG-HKU/Penn-CS2-Assets/pull/3)

## 核查顺序

1. 按[来源清单](https://github.com/YansongG-HKU/Penn-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/source-ledger.json)核对纳入的文件及摘要。另校验了 136 份历史增量。旧版记录保留用于比对。
2. 查阅[模型表](https://github.com/YansongG-HKU/Penn-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/models.csv)、[窗面表](https://github.com/YansongG-HKU/Penn-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/windows.csv)、[玻璃、草地和水面表](https://github.com/YansongG-HKU/Penn-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/surfaces.csv)、[主体表面复核](https://github.com/YansongG-HKU/Penn-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/finishes.csv)、[汇总](https://github.com/YansongG-HKU/Penn-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/validation.json)。完整下载包在 `QA/` 提供相同记录。`models.csv` 中的 `directory` 给出相对路径，`observations` 给出复查项目。空表仅有表头。
3. 查看文件前后变化。建筑主体 LOD1 的三角面数严格低于主体近景的一半，LOD2 至多 500 个三角面。独立网格另列，不能把主体面数当成整件开销。道具单列。
4. 复验 Franklin Field、Quad、Penn Museum 等的曲面、镂空与 LOD 切换，核对 5 件道具的尺度、朝向和接地。按照[官方导入流程](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)选择项目、资产目录和匹配的预设。在隔离项目中保留相对目录、共享贴图和 `settings.json`。在跟踪单记录游戏版本、预设、导入日志、截图及保存重载结果。

远景窗洞与石材细节、球场构件和轮廓应在正对立面、端墙、斜俯视和远景下各看一次。检查玻璃和镂空随距离的变化，尤其留意共用贴图与半透明边缘。

## 补充视角

[分层复核](https://github.com/YansongG-HKU/Penn-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/perspectives.csv)从首轮表面修复后开始。单体共设 168 个补充视角，包括 72 个 768 像素视角。先做几何相交检查，没有同向重叠对的主体可直接排除。单体冲突采样 40 → 0。12 个层级有补修，另做 2,700 次补修前后轮廓对照，最大可见深度变化为 0.00000 毫米。 部分视角也用于方案选择，和下面的复测有重合。不要将两组数字相加。 Penn Museum 的远景主体沿相邻覆盖面的边缘收窄，保留两片原 UV 区域，主体仍为 500 个三角面。

## 数值精度与切线

[逐文件结果](https://github.com/YansongG-HKU/Penn-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/precision.csv)包含 299 份 FBX 检查，其中 0 份仅供指定组合。核对原始平滑层长度、法线和已有切线数据。局部坐标和 UV 分别模拟转为单精度，检查三角形面积和朝向。未检出坍缩或翻转。 对 2 个主体文件的 2 个角点，按当前面的 UV 和角点法线补齐原为零的切线与副切线。单独核对这一步的位置、面索引、法线和 UV，未改变这些数据。

作为敏感性检查，若进一步把 UV 直接量化到半精度，436,613 个三角面的 UV 会退化，另计 76 次朝向翻转。未确认 Editor 会做这种量化。原始 UV 保持现有精度，实机需近看小窗、细格栅和石材接缝。

## 按名称标注的地块试放

[外伸区间表](https://github.com/YansongG-HKU/Penn-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/lot-edges.csv)按每格 8 米复核近、中、远三档。有 1 栋超出以原点居中的名称尺寸。高度取边界向外 1 毫米以外的三角形区域。`X_min` 与 `X_max` 的区间沿 Z 轴，`Z_min` 与 `Z_max` 的区间沿 X 轴。保留模型原尺寸、共享坐标、设置和文件名。以下为容纳全部网格的格数下限，需在独立预设核对道路、碰撞和坡地。

McClelland 的近、中景在 Z 正侧超出约 0.10 米，标高约 0 至 0.20 米。完整包围至少需要 6 × 4 格。

### 远景窗面

1 栋楼的 `_LOD2_Win` 从 3,147 个三角面减至 2,577 个。移除的 570 片在不透明封闭构件内部。用 FBX 双精度坐标、文件坐标转单精度、世界坐标转单精度及两次舍入分别核实，并检查从内部到外部的视线。开放墙体、裁切透明贴图、局部受挡以及仅在有限角度看不见的窗面不据此删除。

保留窗面的坐标、法线及 UV 逐角相等。近中景和主体网格不随这次精简变动。[逐栋记录](https://github.com/YansongG-HKU/Penn-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/validation.json) 的 `culled_windows` 列出独立文件摘要、原始及保留面数和证据。`enclosures` 每行为精简前的窗面编号、封闭构件最小主体面编号、构件面数及四次检查得到的最小间距下界（米）。索引从 0 计。进入 Editor 后仍要核对内院、凹窗、透明过滤和夜景切换。

楼栋 | 原远景窗面 | 保留 | 剔除
--- | ---: | ---: | ---:
`NA_CollegeHall_11x7` | 3147 | 2577 | 570

## 角点法线

[逐文件测量表](https://github.com/YansongG-HKU/Penn-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/normals.csv)逐一检查了 299 个 FBX 的 3,935,844 个三角形角点，包含适用的楼群替换件。三角形的平均法线可能掩盖一个朝内的角点。按每个角点分别计算单位着色法线与所在面单位几何法线的点积。

本轮在 9 个文件中修正 1,000 个朝内角点。对曲面保留切平面内的方向，在接近 90° 时将点积下限设为 0.02，给导入误差预留超过 1° 的空间。另有 79 个原本朝外但过于接近切平面的角点作小幅调整。总计调整 1,079 个角点，重算 1,079 对已有切线与副切线。修改前后位置、三角面、UV 和材质绑定一致。

最低点积在源数组为 0.020000，单精度模拟为 0.020000，Blender 重新导入为 0.007831，均为正值。这是本次离线质量标准。请在 Editor 转动光源，检查雕塑细节、转角暗斑及远景切换。

## 表面与遮挡

主体以调整表面前的版本作对照。在 25 个 512 像素视角和 32 个 640 像素视角中检查同向、局部距离不超过 0.02 毫米的重叠三角面。桥体另看下方。检查接近可见表层的采样点，标出基础色通道差至少 12 或法线差超过 5° 的冲突。同一视角中相同像素只计一次，再按视角和主体累计。

- 共检查 153 个主体层级，修订 29 个。上述冲突采样数由 697,006 降至 0。
- 修订处另用 96 个视角复测，桥体用 144 个。加测冲突 0 次。修订前后轮廓一致，深度变化超过 1 毫米的采样为零。部分加测视角用于修订取舍。
- 窗后正向支撑在 3 米内命中 2,116,374 / 2,116,374 个探针。没有窗面时两项均为零。遮挡、背面命中、透明过滤、地基和光照仍需实机复查。

## 下载与重建

仓库保存了[增量索引](https://github.com/YansongG-HKU/Penn-CS2-Assets/blob/model-qa/20261226-strict/quality/20261226/payload/index.json)和 `changes.zip.partNNN` 分片。分片需要匹配的输入，不能直接导入。维护者可在 [GitHub Releases](https://github.com/YansongG-HKU/Penn-CS2-Assets/releases) 查看未发布的草稿文件 `CS2-Penn-20261226-r4.zip`。草稿只供有相应仓库权限的协作者使用。请选择与此版本同名的所有编号分卷和 `.parts.json`，其他版本留作回退。

从[共用工具](https://github.com/YansongG-HKU/Columbia-CS2-Assets-Next/tree/model-qa/20261226-strict/tools/cs2_models)取同一分支的脚本，以下命令在该工具目录执行。`QUALITY` 表示此仓库的 `quality/20261226` 的实际路径。校验下载包需要 Python 3.11 或更新版本。独立地从 Git 获取索引，勿以包内索引自证。

用 GitHub CLI 或从草稿下载后，在同一目录合并文件。把 `FULL_SHA256` 替换为本版草稿或 PR 所列完整 ZIP 摘要。在包含同名 ZIP 的目录中合并会被拒绝，已有完整包时从第三条命令开始。

```sh
gh release download model-qa-20261226-strict -R YansongG-HKU/Penn-CS2-Assets -p "CS2-Penn-20261226-r4.zip.*" --skip-existing -D .
python join_download.py CS2-Penn-20261226-r4.zip.parts.json FULL_SHA256
python delivery.py QUALITY CS2-Penn-20261226-r4.zip
python replay.py verify QUALITY/payload Ready/Penn
```

后两条分别校验包内文件及复核记录、解压后的模型目录。若持有来源清单所列的 `reference/` 或 `separated/` 原件，在单独环境安装 `zstandard==0.25.0`。用包含这些目录的路径替代 `INPUT`，向不存在的 `OUTPUT` 恢复。

```sh
python replay.py restore QUALITY/payload INPUT OUTPUT
```

当前记录只覆盖文件与离线几何。游戏内表现、可玩性、帧耗与发布均待验证。
