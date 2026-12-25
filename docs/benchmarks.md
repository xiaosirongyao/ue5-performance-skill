[← 首页 · Home](../README.md)　/　[用自己的数据 · Use your data](prompts.md)

# 实测案例 · Field measurements

以下案例来自 UE 5.8 单机游戏[《末日逃离》](https://store.steampowered.com/app/4594480/_/?l=schinese)的实际开发。数据来自不同实验。各项收益不能相加，换硬件、关卡或画质后需要复测。<br>
These measurements come from developing [Cataclysm Escape](https://store.steampowered.com/app/4594480/), a single-player UE 5.8 game. Each experiment answers a different question. Re-run on your own hardware, levels and quality settings.

## 01　3D 城市场景 · Original vs optimized city

**1080p，七机位合计 58.83 → 89.44 FPS，提升 52.0%。** 其中 5 个机位超过 45%。原图中低于 60 FPS 的 4 个机位，优化后都超过了 80 FPS。<br>
**At 1080p, pooled FPS rose 52.0% from 58.83 to 89.44.** Five of seven views gained over 45%. All four views that averaged below 60 FPS on the original map exceeded 80 FPS after optimization.

![城市原图与优化版的七机位对比。FPS gains range from 28.5% to 77.2% across seven views.](https://raw.githubusercontent.com/xiaosirongyao/ue5-performance-skill/main/assets/city-fps.png)

[3 机位动图 · Animated preview](../assets/city-demo.gif)　·　[下载 7 机位对比视频 · Download the full 1080p comparison](https://github.com/xiaosirongyao/ue5-performance-skill/releases/download/v1.2.0/city-benchmark-1080p.mp4)

视频与动图用同机位的游戏截图对比画面。图中每条曲线按采样顺序绘制该机位的 167 个整帧间隔。橙色表示原图，青色表示优化版。播放速度与实测 FPS 无关。<br>
The video and GIF compare matched in-engine screenshots. Each line plots all 167 frame intervals for that view in capture order. Orange shows the original, teal the optimized map. Playback speed is independent of measured FPS.

| 固定机位 · View | `--phase` | 原图 · FPS | 优化版 · FPS | 帧率变化 · Δ FPS | 超出 60 FPS 帧预算 · Misses |
|---|---|---:|---:|---:|---:|
| 起点 · Start | `spawn` | 52.85 | 83.01 | +57.1% | 167 → 0 |
| 下穿入口 · Underpass | `underpass` | 59.75 | 91.01 | +52.3% | 86 → 0 |
| 桥下近景 · Under the bridge | `detail` | 51.97 | 92.10 | +77.2% | 166 → 0 |
| 低机位 · Low angle | `low` | 61.69 | 79.24 | +28.5% | 36 → 0 |
| 反向街道 · Reverse | `reverse` | 55.21 | 85.37 | +54.6% | 165 → 0 |
| 远街 · Long view | `far` | 73.79 | 104.16 | +41.2% | 0 → 0 |
| 俯瞰 · Overhead | `aerial` | 61.71 | 95.77 | +55.2% | 33 → 0 |
| **合计 · Pooled** | — | **58.83** | **89.44** | **+52.0%** | **653 → 0** |

**帧率与帧耗时**　将每版 1,169 帧除以这批帧所用的总秒数。平均帧耗时从 17.00 降至 11.18 ms，减少 34.2%。P95 从 19.68 降至 13.20 ms。“0”表示这个采样窗口内没有一帧超过 1000/60 ms。<br>
**FPS and frame time**　Divide 1,169 frames by their total duration in seconds for each map. Mean frame time fell 34.2%, from 17.00 to 11.18 ms. P95 fell from 19.68 to 13.20 ms. Zero misses means every frame in the selected windows took at most 1000/60 ms.

### 做了哪些取舍？ · What changed?

- **重复道具与远景**　把 946 件道具分成 122 组局部静态网格体实例（ISM），按物体大小调整植被、道具与阴影的绘制距离。部分远处小物更早消失。<br>
  **Props and distance**　We grouped 946 props into 122 local instanced static mesh components. We tuned foliage, prop and shadow distances by size. Some small props disappear sooner.
- **分区加载**　该次测试用 128 米网格和 256 米加载半径。提前加载 109 个实例密集的结构，增加了启动阶段的工作量。<br>
  **Streaming**　This build used 128 m World Partition cells and a 256 m loading radius. Preloading 109 structures with high instance counts shifted work to startup.
- **灯光与反射**　去掉拍摄专用灯光层和相机，减少 Lumen 采样和粗糙表面反射开销，关闭运动模糊。逆光面和玻璃幕墙反射变暗。<br>
  **Lighting and reflections**　We removed cinematic lighting layers and cameras, reduced Lumen sampling and rough-surface reflection work, and disabled motion blur. Backlit surfaces and glass reflections became darker.

**采样方法**　2026-12-18 的一次原图与优化副本对照。Windows，UE 5.8，i5-14490F，RTX 5060 8 GB。独立 `UnrealEditor-Cmd -game` 离屏渲染，DX12，1920 × 1080，100% 渲染比例，TAA，硬件 Lumen。两版的阴影和全局光照均为高，其余常用画质组为史诗。关闭声音与垂直同步，不限帧。每个机位停留 300 帧，两版各取相同位置的 167 个稳定帧，排除切镜和截图。<br>
**Capture**　One original vs optimized map comparison on 2026-12-18. Windows, UE 5.8, i5-14490F, RTX 5060 8 GB. Standalone offscreen `UnrealEditor-Cmd -game`, DX12, 1920 × 1080 at 100% scale, TAA, hardware Lumen. Both runs used High shadows and global illumination, Epic for other common groups, audio and VSync off, uncapped. Each view lasted 300 frames. We used the same 167 steady frames per view in each run, excluding cuts and screenshots.

**适用范围**　这是场景多项改动的合并效果。跑图、AI、战斗和打包版表现需要另测。不同机位的提升为 28.5%–77.2%，无法据此推算整个游戏从开发初期至今的提升。<br>
**Scope**　These results cover a combined set of scene changes. Traversal, AI, combat and packaged builds require separate tests. Per-view gains ranged from 28.5% to 77.2%. The comparison cannot establish cumulative gains since game development began.

### 用 2,338 帧复算 · Verify with 2,338 frames

[原图 · Original](../examples/city-before.csv)　·　[优化版 · Optimized](../examples/city-after.csv)

在完整仓库根目录运行。第一行复算合计，第二行只看低机位。CSV 只保留帧间隔（毫秒）和机位标签。<br>
Run from the full repository root. The first command pools the views. The second isolates the low angle. The CSVs contain frame intervals in milliseconds and view labels only.

```bash
python -B ue5-performance/scripts/frame_stats.py examples/city-before.csv examples/city-after.csv
python -B ue5-performance/scripts/frame_stats.py examples/city-before.csv examples/city-after.csv --phase low
```

## 02　已有优化基础上的动作复测 · Incremental action tests

开发者此前已经做过多轮优化。本节和下一节的“改前”都保留各自测试之前已有的优化，只计算当轮变化。<br>
The developer had already made several optimization passes. This section and the next measure incremental changes against their respective, already optimized baselines.

![P95 before and after, with the missed kick slightly worse](https://raw.githubusercontent.com/xiaosirongyao/ue5-performance-skill/main/assets/actions.png)

**问题**　第一次用技能和接近交互物时，能否减少帧时间尖峰，同时保持攻击时序、伤害和画质？<br>
**Question**　Can we reduce slow frames around attacks and interactions while preserving combat timing, damage and visual quality?

**改动**　加载期准备高频资源和渲染管线，先筛附近交互目标，再查状态，减少不必要的组件重建。这些改动一起测量，无法分摊各自贡献。代价是加载期工作量和驻留资源可能增加。<br>
**Changes**　Prepare frequently used assets and pipelines during loading, filter interaction candidates early and avoid repeated component creation. These changes were measured together. Startup work and resident memory may increase.

| 动作 · Action | 改前帧数 · n | 改后帧数 · n | P95 改前 · ms | P95 改后 · ms | 变化 · Δ | 最慢帧 · Peak ms |
|---|---:|---:|---:|---:|---:|---:|
| 近战 · Melee | 171 | 189 | 11.86 | 9.86 | −16.9% | 15.46 → 11.32 |
| 拾取 · Pickup | 159 | 178 | 10.87 | 9.31 | −14.3% | 14.22 → 9.94 |
| 开门 · Door | 1,200 | 1,322 | 10.51 | 9.35 | −11.0% | 13.10 → 13.31 |
| 踢空 · Miss | 241 | 257 | 10.98 | 11.05 | +0.7% | 12.25 → 13.08 |

**测试条件**　Windows 11，i5-14490F，RTX 5060，DX12 SM6，打包 Development，1280 × 720，画质组 3，关闭垂直同步，不限帧。固定站位，现有 AI 行为树暂停。每版每项合并两次动作，先改前再改后。系统与驱动缓存未清空。<br>
**Setup**　Windows 11, i5-14490F, RTX 5060, DX12 SM6, packaged Development at 1280 × 720, quality groups at 3, uncapped, VSync off. Fixed positions with existing AI behavior trees paused. Two executions pooled per action per build, baseline first. OS and driver caches were retained.

**解读**　这里统计动作期间的整帧间隔。开门 P95 改善，但最慢一帧略高。四组动作的基线峰值已经低于 60 FPS 的帧预算，不能由此推断低配设备也能稳定 60 FPS。<br>
**Reading the table**　These are whole-frame intervals during each action. Door P95 improved while its peak rose slightly. Even the four baseline peaks were below the 60 FPS budget. This sample cannot establish a low-end hardware target.

### 复算图表 · Reproduce the chart

在完整仓库根目录运行。将 `melee` 替换为 `pickup`、`door` 或 `miss` 可核对其他行。<br>
Run at the repository root. Substitute `pickup`, `door` or `miss` for `melee` to verify the other rows.

```bash
python -B ue5-performance/scripts/frame_stats.py examples/actions-before.csv examples/actions-after.csv --phase melee
```

[改前 · Before](../examples/actions-before.csv)　·　[改后 · After](../examples/actions-after.csv)

只保留上述四类操作中的帧耗时和类别。不同动作间的移动已排除，各段并不连续。当前两版帧数不同，直接混合所有动作会改变各动作的权重。<br>
The files contain only frame intervals and four action labels. Travel between actions is omitted. These segments are discontinuous. Pooling every row would weight actions differently across builds.

## 03　室内场景的单轮改动 · Did fewer indoor draws help?

固定吊顶实例改用静态移动性，并在计算后处理混合前按当前相机初筛局部体积。保留原模型、材质、灯光、分辨率、阴影和视距。<br>
Fixed ceiling instances switched to static mobility. A camera-based filter reduced the number of local post-process volumes considered for blending. Meshes, materials, lighting, resolution, shadows and view distance stayed fixed.

| 稳定段均值 · Steady-state mean | 关闭 · Off | 开启 · On |
|---|---:|---:|
| 每帧绘制调用 · Draws per frame | 1,242.76 | 833.53 |
| 游戏线程 · Game thread | 1.743 ms | 1.642 ms |
| RHI 线程 · RHI thread | 2.989 ms | 2.752 ms |
| GPU | 7.527 ms | 7.485 ms |
| 整帧间隔 · Frame interval | 8.439 ms | 8.378 ms |
| 平均吞吐 · Throughput | 118.49 FPS | 119.36 FPS |

同一台电脑，带采样入口的 Shipping 构建，1920 × 1080，同一打包资源、管线缓存和随机种子。每组 12 个机位，每机位 640 帧。前 100 帧计入切镜，稳态每组共 6,480 帧。<br>
Same machine, instrumented Shipping build, 1920 × 1080, matched content, pipeline cache and seed. Each condition covered 12 cameras × 640 frames. The first 100 frames per view formed a cut segment, leaving 6,480 steady frames per condition.

**结论**　绘制调用下降 32.9%，GPU 平均只少 0.042 ms。切镜超过 60 FPS 预算的帧数由 25/1,200 变为 22/1,200，但最慢帧从 23.43 变为 24.26 ms。短测轮次波动较大，无法确认平均帧率有稳定提升。下一步应追查切镜后的慢帧。<br>
**Result**　Draws fell 32.9%. Mean GPU time fell by only 0.042 ms. During cuts, over-budget frames changed from 25/1,200 to 22/1,200, but the peak rose from 23.43 to 24.26 ms. Variability across shorter runs prevents a reliable FPS claim. Investigate the post-cut spikes next.

## 04　一次 25.77 ms 的停顿 · A 25.77 ms hitch

![A frame spike at row 22 in the transition before the interaction](https://raw.githubusercontent.com/xiaosirongyao/ue5-performance-skill/refs/heads/main/assets/trace.png)

[单独查看原图 · Open chart](../assets/trace.png)

[这 332 帧 · The 332 rows](../examples/frames.csv) 是另一次 1080p Shipping 受控测试的连续片段。前 170 帧包含脚本瞬移后的过渡，后 162 帧是实际交互。唯一超出 60 FPS 预算的帧在交互开始之前。<br>
This continuous excerpt comes from a separate controlled 1080p Shipping run. The first 170 frames cover a scripted transition following teleportation. The next 162 cover the interaction. The only miss happened before the interaction began.

> 下一次走同一条路线，用时间线核对资源、组件注册和 GC。如果正常走过去没有尖峰，就继续区分瞬移测试的影响。<br>
> Repeat on foot and inspect loading, registration and GC in the trace. If the spike disappears, isolate the effect of the scripted jump.

## 05　背包为什么越装越慢？ · Why does inventory size matter?

背包固定 30 件，仓库 70 件、货架 12 件。普通背包原来还会建立隐藏页。按需创建、复用格子和索引排序后，普通背包打开调用的中位耗时从 **51.75 降至 16.28 ms**，首次整理从 **22.71 降至 4.12 ms**。真正打开满仓仍需约 35 ms。<br>
With 30 inventory items, 70 in storage and 12 on the shelf, opening inventory also built hidden tabs. Lazy creation, cell reuse and index sorting reduced the median open call from **51.75 to 16.28 ms** and first sort from **22.71 to 4.12 ms**. Opening full storage still took about 35 ms.

此处是世界绘制关闭时的游戏线程同步调用，普通背包每边 8 次，满仓入口每边 2 次。单独看调用时间无法判断同一帧的总延迟。<br>
These are synchronous game-thread calls with world drawing disabled. Inventory had eight observations per side, storage two. The call duration alone cannot establish end-to-end latency.

## 统计方法 · Method

- 帧预算 · Frame budget = `1000 / target FPS`. Count strictly greater intervals before rounding.
- 吞吐率 · Throughput = `1000 / mean frame interval in ms`.
- 相对变化 · Relative change = `100 × (after / before − 1)`, using unrounded values.
- P95 / P99 使用排序后从零开始的最近下标，正好一半向上取整。For sorted intervals use zero-based index `floor((n − 1) × p + 0.5)` for `p = 0.95` or `0.99`. Other percentile conventions can differ on short samples.
- 城市、动作和 332 帧片段附脱敏逐帧数据。室内场景与背包提供历史汇总。Per-frame data is available for the city, actions and continuous excerpt. The indoor scene and inventory include historical summaries.
