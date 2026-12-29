# 宾大近中档墙角与门窗阴影

[68 张同镜对照](views.md) · [画面差异](lighting.json) · [FBX 回导与文件摘要](readback.json) · [逐档硬边](creases.json) · [前版本](previous.json) · [模型差量](patches/)

选取 4 件在 Blender 同镜图中出现局部异常暗斑的模型。只校正 8 份近、中档主体的顶点共享关系。近中远三档所有 26 份 FBX 共 270,344 个三角面，面数、外形、模型高程、贴图坐标和三档放置不变。PNG、设置、窗面、玻璃、特殊附层与远档文件均按前版本逐文件比对 SHA-256。组合交付包 ZIP 合计从 27,430,701 调整为 27,805,242 字节，增量 374,541 字节。

Hill 延续此前北侧路缘与接地修复，三档窗面和贴图未换。Quad Memorial Tower 仍按已有分段口径登记。

## 模型与画面

按面角原有法线索引区分共享同一坐标的点。先选原生回导时平均顶点法线与面向冲突、近乎垂直或与面角法线近反向的三角面，再包括超过[各件阈值](selection.json)的大面。阈值单位 m²，为零的资产检查全部点。对入选位置的所有相邻面，出现次数最多的法线组沿用原点，其余组分配同位置的点。这样可限制增加的顶点数。只改 Vertices、PolygonVertexIndex、Edges 三个数组，恢复三者后逐节点核验全部原始数据。

按保存版本复建后，原始与新 FBX 的逐角坐标和 UV 一致。原生 Blender 4.3.2 回导的面角法线最大夹角变化 0.0144268°。原有 FBX 面角法线背向计数前后都是 0。顶点平均法线筛查报警由 1,936 降为 0。报警按三角面计数，可能位于遮挡处。物理朝向、屏幕亮度、引擎内法线处理分别判断。FP32 及额外 FP16 模拟无面积不大于 10⁻⁹ 的 UV 三角面或精度转换翻面。

表内近中档差异为两个整体机位的均值，中远档差异为包含远档参照的机位。按近似线性光覆盖率缩到 160 像素宽，回到 8 位色域后取 RGB 平均绝对差，越小表示相邻档画面越接近。独立保留 96、160、240 像素宽的亮度结构相似度、绝对差和局部细节对照。各项指标可能不同步。带 diffuse 后缀的视角仅关闭法线贴图。Cycles 每帧 12 个采样，窗面与特殊层用固定色辨位。

| 资产 | 变更档次 | 远档主体 / 含附层 | ZIP 字节，前 → 后 | 近中档差异 | 中远档差异 | 最大连续提亮 / 变暗像素 |
|---|---|---:|---:|---:|---:|---:|
| [CollegeHall](views.md#collegehall) | 近中 | 499 / 3114 | 6,635,736 → 6,884,963 | 0.939 → 0.903 | 1.900 → 1.537 | 5,184 / 4 |
| [HillCollegeHouse](views.md#hillcollegehouse) | 近中 | 486 / 1026 | 6,598,155 → 6,653,544 | 0.595 → 0.595 | 4.762 → 3.971 | 443 / 4 |
| [PennMuseum](views.md#pennmuseum) | 近中 | 500 / 676 | 7,559,988 → 7,604,456 | 0.014 → 0.014 | 3.421 → 3.398 | 4,585 / 14 |
| [QuadMemorialTower](views.md#quadmemorialtower) | 近中 | 500 / 604 | 6,636,822 → 6,662,279 | 0.041 → 0.041 | 1.462 → 1.299 | 232 / 3 |

最大连续亮暗区按平均变化大于 22 且单通道变化超过 28 的八连通像素计。

## 复验方法

Linux x86_64、Blender 4.3.2 与[固定依赖](requirements.txt)。在当前目录运行，FULL 指向已核过哈希的 [12 月 27 日候选](../20261227-penn-window-precision/)实物根目录，下一层为 Penn。WORK 是未创建的目录。两份版本各自取自 FULL，禁止顺次叠加差量。

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1
T=../20261227-penn-window-precision
python replay.py "$FULL" "$WORK" "$T" --render
python audit.py "$WORK" "$T"
```

第二步从前版重新生成变动文件，逐字节比对。省略 --render 时只复验模型。RGB 摘要需相同渲染、浮点和版本环境。参照 [Paradox 建筑流程](https://cs2.paradoxwikis.com/Asset_Pipeline%3A_Buildings) 分列主体与含附层数。游戏导入器可能重新合并顶点或重建法线，仍需在获准的 [Editor](https://cs2.paradoxwikis.com/Assets%3A_Importing) 中核验斜坡、昼夜、切档、玻璃、碰撞和重载。三校实机 0/153。
