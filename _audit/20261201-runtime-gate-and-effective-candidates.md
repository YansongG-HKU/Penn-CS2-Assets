# Penn CS2 候选版本与合并门槛（2026-12-01）

**离线候选，不是游戏验收或发布。** 本校范围：16 个候选、16 个 ZIP、76 个 FBX、160 张主 PNG；Editor 验收 0/16，已发布 pmod 0。本清单是已验证的交付子集，不等于仓库历史库存，也不表示下表 ZIP 已上传到 GitHub。此提交只增加文本；不更新任何正式资产、Git LFS 配置或 `main`。

## 最新验证与试验顺序

2026-12-01 的 Dot 云机预检：Linux，未发现可运行的游戏与 Editor、GPU 设备不可用，工作盘约 11 GB 可用。未进入 Editor。Irvine 整栋试验包实际验证 SHA-256 与 ZIP CRC 通过。[官方最低配置](https://store.steampowered.com/app/949230/)与[官方导入流程](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/adding-custom-assets)供环境准备使用。

- Irvine Auditorium 为首次实机：使用下表 SHA 锁定的整栋低翼坡顶包，而非旧 trial 或只含局部补丁的包。近、中档独立窗网格，远档使用烘焙发光：两次 LOD 切换前后都要固定相机查夜景。只有窗网格遇到明确 FBX 版本报错才上 7400 对照，不提前改名或改导出。
- Irvine 保存并重开通过后，Ward、Warwick 先分别导入，再使用 [三模块组合交接](20261124-ward-warwick-three-module-import-kit.md) 复核共用铺地、接缝和混合视距。组装 QA 不替代两个单体的验收。下表仅列单体，不将额外组合工具包算入 16 栋。

验收需记录确切游戏版本、图形设置、升频选项、场景与时段，用同一视角捕捉近中远档及日夜；记录导入警告、比例落地、铺地/碰撞、保存后重开结果。没有日志或截图的步骤标为未验证。[12 月 2 日基础游戏免费更新](https://www.paradoxinteractive.com/games/cities-skylines-ii/news/park-adventures-free-update)包含 Editor 与显示变化，不假定会修复本候选的导入或外观问题。

## 当前文件匹配表

按 SHA-256 识别，不按文件名猜版本；多包项目须取齐同一行组。名称是待验收包名，并非仓库文件链接。

| 资产 | ZIP | 字节 | SHA-256 |
| --- | --- | ---: | --- |
| Irvine Auditorium | 宾大-Irvine-整栋及远景低翼坡顶-未游戏验收.zip | 21260995 | `484197f468746fa208eed16bc884577b2bb5829d3b65a71728f219535bbc2661` |
| Franklin Field | 宾大-Franklin-30x20便携版校验修正-未游戏验收.zip | 1087487 | `7783fb2c221a08b6e39bb217ae76aee7e1a7460883dd9c4eca59a56a7a48b2f1` |
| Penn Museum | 宾大-Penn-Museum-远景墙面与圆厅受光修复整栋-未游戏验收.zip | 9223509 | `248990cb0297988d03f3df073982cf657987782060ca1831982841efa29ce463` |
| Fisher Fine Arts Library | 宾大-Fisher-Fine-Arts-远景主塔齿形轮廓整栋-未游戏验收.zip | 20868066 | `e944c7ad9238ce5f00fca85d2992fbf4bbe1f3858762ef2bca2468d5aaecf0e6` |
| Van Pelt Library | 宾大-Van-Pelt-Library-近中景窗框贴图修复整栋-未游戏验收.zip | 5356031 | `47a0bc0aa3f5a4ada4ee13184da78646116c997b5b0580bf78c8c10204ef6486` |
| Wistar Institute | 宾大-Wistar-Institute-16x10新场地三档-未游戏验收.zip | 2479311 | `bc8b345aad1353a7f31697557b92cf7c952cec795e6776c5f898fbe50eb1dc4a` |
| Annenberg Center | 宾大-Annenberg-Center-广场入口远景薄檐整栋-未游戏验收.zip | 10799711 | `c37139597e7cec1c14f932a3cfa2c0a409128ea40191d327f32d887062998af5` |
| Houston Hall | 宾大-Houston-Hall-远景四处翼楼凸窗墙段整栋-未游戏验收.zip | 20490569 | `f3be43c13b9324c38540d1ce68b6ba34ca10b81f5ea18ba3ab7df7b55e7957de` |
| Hill College House | 宾大-Hill-College-House-平桥及近中景贴图修复整栋-未游戏验收.zip | 7527297 | `2514eda8e4dafd24fd528cd45502731f4f936720e5a3a48f7473265ccc2d5a54` |
| College Hall | 宾大-College-Hall-远景五组斜顶整栋-未游戏验收.zip | 16357734 | `0c4d27110f5d0bb3b7ab3ff2787670e6f08f711d92c7004fcbe2f7481ca5e3ed` |
| Claudia Cohen Hall | 宾大-Claudia-Cohen-Hall-坡顶闭合整栋试放-未游戏验收.zip | 17992915 | `f1bc0586dd797e8918f04a8ce27a9b2ea25cd23bec9556f224b7d44d4902e215` |
| Steinberg–Dietrich Hall | 宾大-Steinberg-Dietrich-远景四处屋面去重整栋-未游戏验收.zip | 18905871 | `aa6e34e5f95b2e8d947e26384b2a5aeee75862c201734d20888c2c87cb3ccc14` |
| Quad McClelland | 宾大-McClelland-远景栏杆开缝整段-未游戏验收.zip | 2580608 | `6e6e3127760a226dac61e572b21c0a3e570a5b73482b6f100e677b87021b827e` |
| Quad Memorial Tower | 宾大-Memorial-Tower-远景坡屋面受光修复整段-未游戏验收.zip | 8256242 | `7d7a4522245a552230a052678821fbe217b61d4481a8d0535d1fb07d161146b2` |
| Quad Ward | 宾大-Quad-Ward-连续坡顶与八角尖塔整段-未游戏验收.zip | 18736417 | `1999b0c98a1f5de0646d6b2f96dd427ed0e2c5a13def3e3a15e50a316bd1b97a` |
| Quad Warwick | 宾大-Quad-Warwick-连续坡顶与双烟囱整段-未游戏验收.zip | 7428713 | `d909725742ffeb7ecc6611f54e18034d8dacf94a9102206fa47377fc5db076a2` |

## 合并建议（非外部评审签署）

本次审查基线 `68a70a4b698435a3757e6017abeb91da68e8a0c4` → `3a7097a0ef154f454e0ce67da0b26c37c26bfed4`：GitHub 计算无合并冲突，但仍是草稿；未发现评审、行级讨论或 CI 结果。不要把可合并视作验收。现 PR 混有大量历史审计、脚本、压缩差量与试验参考，不能只看 PR 描述就当纯文档合并。

1. **不要整包合并 #1。** 保留草稿和历史证据。若需要先并仓库维护工作，从 `main` 独立拆出最小的文档/工具 PR，不带试验目录和模型；逐文件复核、运行适用 smoke test 后再审。
2. **二进制另开小批资产 PR。** 先核实 Git LFS 写入与配额，使用正常 LFS 流程；不提交孤立指针、不用 ZIP 或普通 Git blob 绕过约定。干净克隆后必须能拉取并校验真实对象，并检查近中远、贴图和目录版本一致性。
3. **第一栋 Editor 验收通过后再推进资产合并。** 仓库卫生、Git LFS 可交付性、游戏运行分别留签收；未验收的资产不标已发布，不覆盖原版本。
