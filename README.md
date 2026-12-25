<p align="center">
  <img src="https://raw.githubusercontent.com/xiaosirongyao/ue5-performance-skill/main/assets/cover.png" width="100%" alt="UE5 Performance · 三维游戏性能优化 · Codex and Claude Code">
</p>

<div align="center">

**[下载 ZIP · Download](https://github.com/xiaosirongyao/ue5-performance-skill/releases/download/v1.2.0/ue5-performance-v1.2.0.zip)**　·　[安装 · Install](#install)　·　[实测 · Benchmarks](docs/benchmarks.md)　·　[使用示例 · Prompts](docs/prompts.md)　·　[许可 · License](LICENSE)

</div>

# UE5 Performance · 3D 游戏性能优化

**一开门就掉帧，先查灯光、AI，还是资源加载？** 这个技能帮助 Codex 和 Claude Code 从玩家遇到卡顿的那一刻开始，找出值得改的地方，用相同路线复测，检查画质和玩法有没有损失。

**A door opens and the game stutters. Is it lighting, AI or asset loading?** Give Codex or Claude Code a reproducible moment in your 3D game. The skill guides it through profiling, a targeted change and a replay that checks both frame time and gameplay.

**UE5 · Blueprint + C++ · 中文 / English**　无需安装 UE 插件。可选的 CSV 工具仅使用 Python 标准库。<br>
No UE plugin is required. The optional offline CSV tool uses only the Python standard library.

## 能快多少？ · How much faster?

### 1080p 城市场景 · 3D city benchmark

**平均帧率提升 52.0%，从 58.83 跑到 89.44 FPS。** 对比城市原图和优化版，7 个固定机位中有 **5 个提升超过 45%**。变化最大的是桥下近景，从 51.97 提到 92.10 FPS。<br>
**Average FPS rose 52.0%, from 58.83 to 89.44.** Comparing the original and optimized city maps, **5 of 7 fixed views gained over 45%**. The close-up under the bridge saw the largest gain, from 51.97 to 92.10 FPS.

![街道起点、反向街道和俯瞰的同机位截图对比。Three matched views with measured FPS and frame times.](https://raw.githubusercontent.com/xiaosirongyao/ue5-performance-skill/main/assets/city-demo.gif)

**[下载 7 机位高清演示 · Download 1080p MP4](https://github.com/xiaosirongyao/ue5-performance-skill/releases/download/v1.2.0/city-benchmark-1080p.mp4)**　31 s · 8.4 MB　｜　[静态对比图 · Still chart](https://raw.githubusercontent.com/xiaosirongyao/ue5-performance-skill/main/assets/city-fps.png)

分界线左边是原图，右边是优化版。第一组里，左侧玻璃楼的反光减弱了。下方虚线是 60 FPS 的帧预算（16.67 ms）。**街道起点超时帧从 167/167 降到 0/167**，橙线是优化前，青线是优化后。画面为同机位截图，曲线与 FPS 来自引擎采样。<br>
The wipe shows the original on the left and the optimized map on the right. In the first view, the glass tower on the left loses some reflections. The dashed line marks the 16.67 ms budget for 60 FPS. **Misses at street level fell from 167/167 (orange) to 0/167 (teal).** The images are matched screenshots. Frame times and FPS come from engine captures.

我们把 946 件道具合并为 122 组局部实例，调整了分区加载、远景剔除、阴影和反射。每版合计 1,169 个稳定帧，平均每帧从 **17.00 降到 11.18 ms**，减少 **34.2%**。代价是部分远处小物更早消失，玻璃幕墙反射偏暗。这次只测场景渲染，未测跑图、AI 或战斗。<br>
We grouped 946 props into 122 local instanced meshes and tuned streaming, distance culling, shadows and reflections. Across 1,169 steady frames per version, mean frame time fell **34.2%, from 17.00 to 11.18 ms**. Some distant props disappear sooner and glass reflections are darker. This test covers static views only. Traversal, AI and combat were outside its scope.

[查看七个机位和测试条件 · See all seven views and test conditions](docs/benchmarks.md)　·　[原图数据 · Before](examples/city-before.csv)　·　[优化版数据 · After](examples/city-after.csv)

在解压后的仓库根目录复算 · Reproduce from the extracted repository with Python 3.9+

```bash
python -B ue5-performance/scripts/frame_stats.py examples/city-before.csv examples/city-after.csv
```

### 已优化项目再调一轮 · Incremental gains

开发者在以下测试前已经做过多轮优化。这里的“改前”指单轮改动前的版本。项目最初版本缺少同条件采样，因此无法计算全程累计提升。<br>
The developer had already optimized the game over several passes before the following tests. Each baseline captures the start of one pass. Comparable data from the game's first build is unavailable, so the total gain remains unknown.

![四种动作的 P95 帧耗时变化。Melee −16.9%, pickup −14.3%, door −11.0%, missed kick +0.7%.](https://raw.githubusercontent.com/xiaosirongyao/ue5-performance-skill/main/assets/actions.png)

在一款 UE 5.8 三维动作游戏中，我们把高频资源准备移到加载期，缩小交互查询范围，并减少组件重建。**近战、拾取、开门的 P95 帧耗时下降了 11.0%–16.9%**，踢空则上升了 0.7%。P95 表示约 95% 的采样帧耗时不超过该值。每次动作只重复了两遍，结果只描述这组测试。

In one UE 5.8 action game, we prepared common assets during loading, narrowed interaction queries and reduced component rebuilds. **P95 frame time fell 11.0%–16.9%** during melee, pickup and door opening. A missed kick ran 0.7% slower at P95. Each action was repeated twice. P95 is the frame time at or below which roughly 95% of samples fall.

> **少画 33%，能多跑 33% 吗？** 另一次 1080p 室内测试中，绘制调用减少 32.9%，稳定段平均帧率从 118.5 变为 119.4 FPS。约 0.7% 的差距可能落在测量波动内。<br>
> **Do 33% fewer draws mean 33% more FPS?** In a separate 1080p interior test, draw calls fell 32.9% while steady-state throughput moved from 118.5 to 119.4 FPS. The roughly 0.7% difference may be noise.

这些数据来自编写本技能之前的项目实测。技能帮助你定位瓶颈和验证改动，实际收益取决于项目。<br>
These measurements come from the project work that informed the skill. The skill helps you find bottlenecks and verify changes. Gains depend on the project.

**[完整结果、硬件和测试限制 · Results, hardware and limitations →](docs/benchmarks.md)**

<a id="install"></a>

## 安装 · Install

1. 下载并解压 [v1.2.0](https://github.com/xiaosirongyao/ue5-performance-skill/releases/tag/v1.2.0)，或使用 [仓库 ZIP](https://github.com/xiaosirongyao/ue5-performance-skill/archive/refs/heads/main.zip)。找到包含 `SKILL.md` 的 **`ue5-performance`** 文件夹。<br>
   Download and extract the release or repository ZIP. Locate the **`ue5-performance`** folder containing `SKILL.md`.
2. 选下表一行，复制该文件夹。已有同名技能时先备份。<br>
   Pick one destination below and copy the folder there. Back up any existing version first.
3. 从游戏项目根目录打开新会话，输入对应调用名和你的问题。<br>
   Start a new session at the game project root. Type the invocation followed by your question.

| 工具 · Agent | 项目内最终路径 · Final project path | 全局目录 · Personal folder | 调用 · Invoke |
|---|---|---|---|
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/ue5-performance/SKILL.md` | `~/.agents/skills/` | `$ue5-performance` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/ue5-performance/SKILL.md` | `~/.claude/skills/` | `/ue5-performance` |

`~` 表示用户主目录。若找不到技能，先排除重复嵌套目录，再检查客户端的技能设置。<br>
`~` is your home directory. If discovery fails, check for a duplicate folder level and confirm skills are enabled in your client.

### 第一次试用 · First request

```text
$ue5-performance 只读检查我的 UE5 项目。快速转身看向大厅时掉帧，
目标是 1080p 60 FPS。请列出最有证据的三个可能原因、证据位置，
以及每个原因最小的验证方法。不要启动编辑器或修改文件。
```

```text
/ue5-performance Audit this UE5 project in read-only mode. Turning toward the
lobby drops frames at 1080p. Target 60 FPS. Rank up to three likely causes,
cite the evidence and give one test per cause. Do not launch UE or write files.
```

仅有项目文件时可做静态排查。运行时结论需要性能数据。蓝图和关卡二进制内容需要可用的编辑器工具或导出记录。<br>
Project files support a static audit. Runtime findings require captures. Inspecting binary Blueprints and maps requires suitable editor tools or exports.

## 亲手找出那一帧 · Find the hitch

![332 帧中第 22 帧达到 25.77 毫秒，发生在交互前。Frame 22 crossed the 60 FPS budget before interaction.](https://raw.githubusercontent.com/xiaosirongyao/ue5-performance-skill/refs/heads/main/assets/trace.png)

[单独查看原图 · Open chart](assets/trace.png)　·　[332 帧数据 · Frame data](examples/frames.csv)

下载完整仓库，在仓库根目录执行。使用 Python 3.9+，无需联网、安装依赖或打开游戏。<br>
Run from the full repository root with Python 3.9+. No network, packages or running game required.

```bash
python -B ue5-performance/scripts/frame_stats.py examples/frames.csv --fps 60
python -B ue5-performance/scripts/frame_stats.py examples/frames.csv --fps 60 --phase interaction
```

**第 22 帧用了 25.77 ms。** 只看交互阶段，162 帧全部在预算内。下一步应该复现交互前的移动，检查加载和组件注册时间线。<br>
**Row 22 took 25.77 ms.** All 162 interaction frames met budget. Reproduce the approach and inspect loading and registration on the timeline before changing the interaction.

[复算四组动作 · Reproduce the action chart](docs/benchmarks.md)　·　[换成你的 CSV · Use your capture](docs/prompts.md)

## 适合排查什么？ · Where it helps

| 玩家遇到的现象 · Symptom | 主要检查项 · What to inspect |
|---|---|
| 转身面向大场景掉帧 · Turning toward a dense scene | 实例化、遮挡、LOD、Nanite、投影灯与反射 · Instancing, culling, LOD, Nanite, shadows and reflections |
| 首次攻击或第二次命中卡顿 · First attack or second hit hitches | 同步加载、PSO、特效池复用 · Sync loads, pipeline compilation and FX pool reuse |
| 敌人多时操作迟钝 · Sluggish input in crowds | 蓝图 Tick、感知、寻路、动画与碰撞 · Tick, perception, navigation, animation and collision |
| 跨区卡顿或贴图变糊 · Traversal stalls or blurry textures | 流送、组件注册、显存与 Mip · Streaming, registration, VRAM and mips |
| 背包排序或拖动卡顿 · Inventory and UI stalls | 隐藏页、控件重建、Slate 刷新 · Hidden tabs, widget churn and invalidation |
| 安装包太大 · Large downloads | 实际烹制体积、共享依赖与压缩 · Cooked bytes, dependencies and compression |

[查看全部 21 个主题 · Read all 21 topics](ue5-performance/SKILL.md)　·　[可复制的测试记录表 · Report template](docs/report.md)

## 授权与联系 · License and contact

**允许商业游戏开发与收费服务，限制转售技能本身。** 你可以销售自己的游戏，免费分享带许可的技能改版。销售技能、译版或把它放入付费合集需要另行书面许可。详见[自定义许可](LICENSE)。

**Commercial game development and paid services are allowed.** You can sell your games and share adaptations free of charge under the [custom license](LICENSE). Selling the skill, its translations or paid bundles containing it requires separate written permission.

### 联系作者 · Contact

**微信 · WeChat**　`sipeng8899`<br>
添加时请备注 **GitHub + 项目需求**。<br>
When adding me, please include **GitHub + a short description of your project needs**.

[提交问题 · Report an issue](https://github.com/xiaosirongyao/ue5-performance-skill/issues)　·　**邮箱 · Email**　[393869632@qq.com](mailto:393869632@qq.com)

反馈请附引擎版本、复现步骤和脱敏统计。请勿公开项目源码、账号信息或完整私有日志。<br>
Please include your UE version, reproduction steps and sanitized metrics. Keep private code, account details and raw internal logs out of public issues.

---

## 案例来源 · Behind the benchmarks

**以上优化案例均来自 Steam 单机游戏[《末日逃离》](https://store.steampowered.com/app/4594480/_/?l=schinese)的实际开发与性能优化过程，展示的是项目中的真实改动和实测结果。** 城市对比记录了开发期间的一次场景渲染测试，完整游戏的帧率还会受到战斗、AI 和资源加载的影响。

**All optimization examples above come from hands-on development and profiling of [Cataclysm Escape](https://store.steampowered.com/app/4594480/), a single-player game on Steam.** They document changes we made and the results we measured. The city comparison isolates one rendering test during development. Combat, AI and streaming also affect gameplay performance.

<p align="center">
  <a href="https://store.steampowered.com/app/4594480/"><img src="https://raw.githubusercontent.com/xiaosirongyao/ue5-performance-skill/main/assets/cataclysm-escape.jpg" width="920" alt="末日逃离 · Cataclysm Escape — View on Steam"></a>
</p>

<p align="center"><strong><a href="https://store.steampowered.com/app/4594480/">在 Steam 上查看《末日逃离》　·　View Cataclysm Escape on Steam ↗</a></strong></p>
