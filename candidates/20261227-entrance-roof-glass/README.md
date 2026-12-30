# Hill College House · 平桥、种植沟与屋缘

[入口同镜](views/HillCollegeHouse-entry.webp) · [门槛三档](views/HillCollegeHouse-gate.webp) · [中庭与屋缘](views/HillCollegeHouse-aerial.webp) · [读回测点](probes.json)

- [宾大楼宇资料](https://facilities.upenn.edu/maps/locations/hill-college-house)证实主入口采用平桥和种植沟。[修缮记录](https://almanac.upenn.edu/articles/renovated-hill-college-house-preserving-original-design)及[玻璃工程案例第 2 页](https://glassandmetalalliance.com/wp-content/uploads/2022/04/GMA-Project-Case-Study-15-Hill-College-House.pdf#page=2)说明中庭上部有玻璃及钢构。现有投影证据不足以恢复玻璃围护的全部截面。中庭顶仍待核，门片为实体。
- 几何来自[历史平桥版本](../20261123-hill-house-bridge-threshold-whole-trial)对应的 12 月 3 日离线归档 `Hill-College-House-CS2-import-OFFLINE.zip`，实际 SHA-256 为 `71e5431131ad9cb6e27231a49ba9b0a6ed9cf038b767df905c8eda9896c6ddca`。未沿用旧文件命名或覆盖新窗层。现有三个窗分件和 settings 原样保留，归档无需另行下载即可用本目录差量复建。实楼尺度仍待核。以下数字均为模型米。
- 三档每档分别测 1,955 个桥面和两岸点、120 个沟底点、16 个门面点、243 个中庭底面点。宽 5.30 的桥跨过 3.60 的沟，桥面从原来的 +0.50 回到路面 0，沟底 −0.62。中庭地面 3.60，屋面 22.95。中档沿用近档 62 根尖桩，远档每根用三个三角表达，顶标高 23.95。新增远档壳闭合。210 条单侧边界分别埋在屋面和栏杆横梁内。近、中按位置合点后各有 570 条多归属边，未宣称整栋单一流形。
- 远档 498 个主体三角，独立窗层另计 540。中远档超过 2 米的轮廓投影交并比从 0.588 提至 0.989，只在中档出现的投影从 1,080.64 降至 30.06 平方米。新纳入共同投影的中庭边缘有 14.69 平方米高度差超过一米，主要是远档省略的内墙突出细节。日夜窗影和地形是否填平沟槽需进游戏实测。
- 近中归档各有四个 UV 零面积三角，另有八个半精度敏感三角。按成对草坪和缘石侧面修正。每档每个通道 120 个抽样，底色最大变化 4.75/255 以内，其他通道取整后未变。三档六个 FBX 读回后均未检出半精度零面积。保留远档夜景贴图，重新校正覆盖区切线法线，未增加材质槽。

## 复建与检查

输入为[上一版全校参考目录](../20261226-roof-reference)，锁定提交 `67f58a5ad20b2a839195848a9acaf1b94e047722`。先按前版 README 还原到 `work/ref`。每一份输出都用不存在的新目录。差量仅生成上表或本页涉及的独栋。替换时按整栋文件夹选取，其余沿用上一版。原件不变。

```sh
python delta.py apply work/ref work/changed patches
python pack.py work/changed index.json work/zips work/sizes.json
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 --python scan_blender.py -- work/changed work/cache index.json '.'
python shading_audit.py work/cache work/shading.json
```

使用 Python 3.12、NumPy、Pillow、zstandard 和 zlib 1.3.2。重建前后逐文件校验 SHA-256，压缩后重开并校验每个成员。Blender 4.3.2 禁用自动执行和图片搜索后按同目录引用重开。近中档共享图由 settings 文件解析。几何、UV、单位及法线见[逐件记录](records)，保留各文件原单位并按世界米比较。半精度列表示模拟结果，实际顶点精度和压缩策略需引擎复核。

[体积及三角数](assets.csv) · [差量清单](patches/manifest.json) · [制作记录](changes.json) · [同镜参数](cameras.json) · [制作与专项检查源码](tools)

草稿待验。按[官方导入指南](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)在获准安装 CS2 的独立测试机上导入单件，检查平地、斜坡、昼夜、近中远切换、玻璃、接缝、接地与碰撞，保存并重载。此批未进行 Editor 或游戏验收，三校仍为 0/153。
