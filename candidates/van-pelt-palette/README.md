# Van Pelt Library 近中档单色 UV 局部修补

[改前后同镜图](comparison.webp) · [输入 SHA-256](source.json) · [两份修补明细](patch.json) · [Blender 回读](verified.json) · [视图统计](views.json)

此候选仅适用于 source.json 固定的独立目录。近档和中档分别只改 69,310 和 34,654 个原本以同一点采色的三角形，以及这些角的切线、副切线。保留几何、角法线、原本有面积的 UV、其他采色组、窗层、远档、贴图及 settings。近档仍余 5,892 个退化 UV 三角，中档仍余 5,820 个。尚未进行 CS2 Editor 或游戏验收。

4096 × 4096 图集上，唯一目标是以左下为原点的 (1720.375732421875, 1273.36376953125)。3 × 3 邻域的 BaseColor 灰度为 24–28，Normal 平坦，另外三张通道图无梯度。原像素内共用边长 0.5 像素的直角三角形。仍有意复用色块。以双线性网格线切分包围盒并比较各角，BaseColor 的全分辨率采样差异上界小于 0.433/255，其他四张图为 0。此界限未涵盖游戏压缩、低精度 UV 和 mip 级别。

Blender 4.3.2 回读近中档改前改后共四个主体，位置、三角和法线相同。按回读数据做同镜正交 CPU 光栅比较，采用 BaseColor 与方向漫反射，未叠加窗口或游戏着色器。两档的最大 RGB 差均为 1/255。FBX 7400 数组用 zlib 9 重压，两个主体合计 3,813,624 → 2,935,064 字节，独立文件夹 7,735,432 → 6,856,872 字节。第二次重放核对候选目录逐文件相同。

在本目录运行，参数 src 为校验过的独立 VanPeltLibrary 文件夹。需要 Linux 发行版 Blender 4.3.2 的 io_scene_fbx、Python 3.12、NumPy、Pillow 和 DejaVu Sans。请勿禁用 Python 断言。

```sh
src=/path/to/VanPeltLibrary
out="$(mktemp -d)/van"
python van_palette.py "$src" "$out"
cmp patch.json "$out/patch.json"
blender --background --factory-startup -t 2 --python-exit-code 1 --python van_verify.py -- "$src" "$out"
OPENBLAS_NUM_THREADS=1 python van_compare.py "$out"
```

结果在 `$out/after/VanPeltLibrary`。源目录和版本控制中的原件保持不变。
