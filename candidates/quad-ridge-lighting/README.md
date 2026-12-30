# 宾大 Quad 30 段的远档受光与两段近中档 UV 修复

**离线模型候选，尚未通过 CS2 Editor 或游戏测试。** [逐段表](evidence/segments.csv) · [30 段同镜图](evidence/lighting.webp) · [两段近中档同镜图](evidence/palette.webp)

## 基线和适用范围

草稿 PR 1 在取证时为 `0afdaf33f6081e7e65ec5395e8cffd1b1a9c6c2f`。旧 split 远档曾缺烟囱，本次使用两个后续分支中的真实文件，避免重复加建。

- `model-qa/20261224-0500` 固定 `2eeab62887cde26728b8113d2cdc7b12d813b2c8`，使用 28 段重建资料和独立的 Ashhurst、Baird public-baseline 模型与原补丁。
- `model-qa/20261224-shared-textures` 固定 `2b4d7993b8e481ac3984e2cf23857b9e95e8d138`。八组源档逐一校验 SHA-256，以 consolidated 的 CANDIDATE-MEMBERS.json 选择命中的 FBX、贴图和别名，缺少的原贴图只读取已核对摘要的本仓 Git LFS 对象。范围限 batch01、04、06 中的 Quad。McClelland、Memorial Tower、Ward、Warwick 使用不同模型，未套用。
- 每段独立目录含 6 个 FBX、10 张 PNG、1 个 settings.json。跨目录贴图按摘要还原到本段，LOD1 仍复用近档贴图。改前与改后均按同一独立目录口径计算。未修改合并包、LFS 原件或其他版本。

## 实测结果

| 检查项 | 离线结果 |
|---|---|
| 三档轮廓 | 50 座既有烟囱在近、中、改前远、改后远共 5,000 次顶面命中。井身侧面和相邻坡顶射线确认相接，井身底部低于相邻坡顶至少 0.091 米。保留原轮廓。 |
| 受光 | 30 段均有屋面和立墙错误共用平滑法线。逐段选 4 个坡顶、4 个山墙与 8 个墙面三角，调整 1,440 处角法线，6 个含显式切线的主体随之调整切线。最小点积从 0.248537 提至 0.99999990。 |
| 跨档抽样 | 近中档与改前、改后远档共用 14,251 组外部射线。每个被改三角均至少 9 组匹配。要求近中档命中点距远档目标不超过 0.12 米，面法线和目标方向点积大于等于 0.99995，角法线点积大于等于 0.9999。 |
| 近中档 UV | Ashhurst 9,828 个、Baird 8,904 个三角各自集中在两种点采色。每种改用原像素内边长 0.6 像素的直角三角形，保留共享采色，重算对应切线。原本正常的 UV 未动。全分辨率双线性 BaseColor 漂移上界 1.687/255，其他四通道贴图无采色变化。仍有意复用色块，不宣称独立光照 UV 或所有 mip 级别不变。 |
| 回导 | Blender 4.3.2 读回 180 个候选及 34 个被改原件，候选共 640,016 三角，面积和 UV 退化均为 0。FBX 7400 和位置、三角、材质、相对贴图引用、完整窗口层均保留。改前后所有 PNG 字节完全相同。 |
| 体积 | 219,728,264 → 219,885,480 字节，增加 157,216 字节。单段 6.15–15.18 MB，含全部独立依赖，不含检查图和清单。 |

## 重放

使用带 Blender 4.3.2 的 Linux，系统 Python 3.12、NumPy、Pillow、DejaVu Sans。脚本使用发行版的 `/usr/share/blender/scripts/addons_core/io_scene_fbx`，需关闭 Python 优化模式。确保源仓保留所列两个固定提交，且已用 Git LFS 拉取真实 Quad 贴图。输出须是新目录，脚本不会从网络自行取材。

```sh
# 在宾大仓库根目录运行
git fetch origin model-qa/20261224-0500 model-qa/20261224-shared-textures
git lfs pull -I 'Quad*/textures/*.png' origin
repo="$PWD"
out="$(mktemp -d)/quad"
cd candidates/quad-ridge-lighting
python stage.py "$repo" "$out"
python repair.py "$out"
python check.py "$out"
blender --background --factory-startup -t 3 --python-exit-code 1 --python verify.py -- "$out"
OPENBLAS_NUM_THREADS=1 python compare.py "$out"
```

输出的 `before` 留作对照，`after` 是 30 个可独立移走的目录。已在第二个空路径重复生成，两套改后目录 510 份文件逐字节一致。若源哈希或真实对象不符则停止。候选请以 [source.json](evidence/source.json) 中的目录摘要为底，仅用 [patch.json](evidence/patch.json) 内的 34 个新 SHA 替换旧条目。check.py 用存档证据逐个校验两组各 510 份文件。

[回读记录](evidence/verified.json) 保存尺寸、引用、近中远命中与误差。[图像统计](evidence/views.json) 来自 Blender 回读网格的同镜正交 CPU 光栅化，按 BaseColor 和固定方向漫反射显示主体，左右为改前、改后。两段近中档的屏幕 RGB 最大差值为 2/255。图中未模拟原生窗着色、阴影和夜间。位置与高度均为模型内值，未作现场测绘。实际 Editor 仍需检查导入、色块在远距和压缩下的表现、日夜窗层、地形接缝、碰撞、切档和存档重载。未提交模型二进制或空指针。
