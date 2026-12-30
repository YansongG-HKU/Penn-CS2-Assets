# 宾大 | 低位剖面、台阶和屋顶

基线为草稿 `d0cdf3a9ebae7427873bd0c678e149ef553e4bab` 中各自最后一次整件重建的候选。独立试件与完整候选分别保存，这组读数没有将 Hill 北边石或 Franklin Field 看台试件叠入基线。每个导入目录只计一次，12 栋与 Quad 的 34 段合计 46 项，本次不增加初检计数。没有改动模型或包体。

[逐项结果](results.csv) · [各档输入 SHA-256](references.json) · [详细测点](measurements.json.gz) · [六项原记录](historical-records.json)

## 结果

* 40 项直接重建三档主体并核对 120 份 FBX 的 SHA-256、字节、版本、三角数、UV 数组和垂直极值。36 项还原并校验远档 BaseColor。Hill、College Hall、Penn Museum 和 Steinberg Dietrich 只有几何读数，当前可读的 PNG 差量需要另外的前件。不要用其几何投影替代游戏中的透明边界。
* 30 段 Quad 的 20、40、60 厘米踏面，在每段相同的平面网格上取各档最高踏面。共 507,600 处，三档无缺样，差异最大 0.0000034 m。三个低位截面中，远档按贴图透明度剔除后，中远档没有增失的剖线，也未测到超过 5 厘米的边缘偏移。第一截面只看几何会误计 56,356 个超过 5 厘米的方向采样。
* 窗台高处的单向剖线可能在外角转入另一面墙。如 Craig 的方向深度差达到 8.65 m，双向最近距离最大采样值为 0.042082 m。30 段共复核 457,570 个轮廓样点。Bodine、Butcher、Chestnut、Foerderer、Ward 与 McClelland 仍分别有超过 5 厘米的局部差异。最大出现在 McClelland 的 (−18.50, −9.645) 附近，约 15.93 厘米。先核对窗台和饰面深度，不移动整面墙。
* 40 项中只有 Franklin Field 在主网格上出现同一平面位置的最低点跨过 +0.05 m 且两档底部高度差大于 5 厘米。中远档影响投影约 80.28 m²，错位对照为 83.82 m²。在 (68.8184, −51.3697) 处命中中档面 2906、远档面 315，底面分别在 +0.650 与 −0.127 m。应分开检查场地、内环与看台下表面。屋顶和高位投影的差异还包括 Fisher Fine Arts 约 65.46 m²、College Hall 13.13 m²、Hill 12.89 m² 和 Irvine 10.50 m²。面积用于定位，不能直接当作孔洞或可见穿地。
* 其余 6 项回查现有 Blender 记录、近中远文件摘要和剖面证据。Claudia 的原记录有 0.097 m² 底部高差超过 5 厘米，两档较低者均高于 35 厘米。Ashhurst、Baird、Warwick 的原台阶记录最大误差小于 0.005 mm。Memorial Tower 没有同组踏面读数。Van Pelt 原透明度检查平均轮廓交并比 0.998404，同时仍有约 47.60 m² 的平均投影深度差超过 1 m。这六项没有计入新的直接读数。

## 输入限制

| 需复测 | 这次未凑齐的前件 |
| --- | --- |
| QuadAshhurst、QuadBaird | 近中档需要 8,191,875 字节分卷内的原数组。大件读取受限，未将缺失数组按零填充 |
| QuadMemorialTower、QuadWarwick | 远档依赖 Penn-six-existing-native-Win-far-source-dependency-transport.zip，7,359,040 字节，连接器返回 Transport closed |
| ClaudiaCohenHall | 远档 NA_ClaudiaCohenHall_7x5_LOD2.fbx 的原数组，前件摘要开头 4f7d2d073072。根目录为 LFS 指针 |
| VanPeltLibrary | 近中档为 132 字节 LFS 指针，现有远档前件不匹配 |

仅在有授权的环境使用完整二进制。指针和相似模型均不能替代前件。上表对应资料见 [锁定的原记录](historical-records.json)，与直接复算结果分列。

## 重放

按各自候选说明在新的根目录重建，逐个选取对应整栋文件夹。目录布局为 `$FULL/Penn/<单元>/<文件>`。从本目录用 Node.js 24 或更新版本执行。程序只读，不调用 Blender 或游戏。

```sh
node survey.mjs "$FULL"
node survey.mjs "$FULL" Penn/QuadCraig Penn/QuadMcClelland Penn/WistarInstitute Penn/HillCollegeHouse
node survey.mjs "$FULL" --pending Penn/QuadBaird
```

默认只重算有新读数的 40 项。第二条为本次在 JS 环境中用相同源文件和压缩证据重放的四项抽查。第三条需另备对应的完整输入，输出 JSON 行，不会冒充已通过的记录。完整 SHA、浮点容差与比较方法均在脚本中。

## 读数口径

* 坐标为原模型局部米制，不是海拔。N、M、F 代表近中远档。主体只计主 FBX，窗层及玻璃不作承重遮挡。体积用原整包 ZIP 字节数，远档主体和附层总三角数分别列出。空白表示未测。
* 主网格间距随包围盒在 0.036 到 0.256 m 之间选择，另用独立偏移复核。每个平面位置取最高和最低交点。threshold 要求两档均命中、最低点跨过 +0.05 m 且差大于 0.05 m。lostFoot 与 newFoot 是仅一档命中且最低点不高于 0.05 m。高位统计要求两档最高点都超过 2 m 且差大于 1 m。各类按四邻接保留面积最大的三个区块、坐标和零起算面号。
* 在 0.0157、0.0751、0.2503、1.2001 m 剖切，从 X、Y 两方向取两端最外点。透明版对远档底色双线性取样，Alpha 低于 127.5 的点跳过。1.2001 m 另在全部中远剖线上以不大于 18 mm 间隔双向量最近线段距离，透明区间以 2.5 mm 步长定位。包含内部线段，采样最大值没有连续数学上界的含义。游戏着色、视差和碰撞需另验。
* 未完成 CS2 Editor 与游戏复验，仍为 0/153。独立授权环境中同时检查日夜、平地和坡地，双向往返切换三档，检查台阶、入口、玻璃反射、阴影、碰撞和存档重载。保留草稿。
