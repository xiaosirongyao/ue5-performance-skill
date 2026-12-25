[← 首页 · Home](../README.md)　/　[用自己的数据 · Use your data](prompts.md)

# 实测案例 · Field measurements

一款 UE 5.8 三维游戏的历史测试。数据来自不同实验。各项收益不能相加，换硬件、关卡或画质后需要复测。<br>
Historical captures from one UE 5.8 game. Each experiment answers a different question. Re-run on your own hardware, levels and quality settings.

## 01　同一动作的慢帧 · Action frame times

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

## 02　场景少画了多少？ · Did fewer draws help?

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

## 03　一次 25.77 ms 的停顿 · A 25.77 ms hitch

![A frame spike at row 22 in the transition before the interaction](https://raw.githubusercontent.com/xiaosirongyao/ue5-performance-skill/main/assets/trace.png)

[这 332 帧 · The 332 rows](../examples/frames.csv) 是另一次 1080p Shipping 受控测试的连续片段。前 170 帧包含脚本瞬移后的过渡，后 162 帧是实际交互。唯一超出 60 FPS 预算的帧在交互开始之前。<br>
This continuous excerpt comes from a separate controlled 1080p Shipping run. The first 170 frames cover a scripted transition following teleportation. The next 162 cover the interaction. The only miss happened before the interaction began.

> 下一次走同一条路线，用时间线核对资源、组件注册和 GC。如果正常走过去没有尖峰，就继续区分瞬移测试的影响。<br>
> Repeat on foot and inspect loading, registration and GC in the trace. If the spike disappears, isolate the effect of the scripted jump.

## 04　背包为什么越装越慢？ · Why does inventory size matter?

背包固定 30 件，仓库 70 件、货架 12 件。普通背包原来还会建立隐藏页。按需创建、复用格子和索引排序后，普通背包打开调用的中位耗时从 **51.75 降至 16.28 ms**，首次整理从 **22.71 降至 4.12 ms**。真正打开满仓仍需约 35 ms。<br>
With 30 inventory items, 70 in storage and 12 on the shelf, opening inventory also built hidden tabs. Lazy creation, cell reuse and index sorting reduced the median open call from **51.75 to 16.28 ms** and first sort from **22.71 to 4.12 ms**. Opening full storage still took about 35 ms.

此处是世界绘制关闭时的游戏线程同步调用，普通背包每边 8 次，满仓入口每边 2 次。单独看调用时间无法判断同一帧的总延迟。<br>
These are synchronous game-thread calls with world drawing disabled. Inventory had eight observations per side, storage two. The call duration alone cannot establish end-to-end latency.

## 统计方法 · Method

- 帧预算 · Frame budget = `1000 / target FPS`. Count strictly greater intervals before rounding.
- 吞吐率 · Throughput = `1000 / mean frame interval in ms`.
- 相对变化 · Relative change = `100 × (after / before − 1)`, using unrounded values.
- P95 / P99 使用排序后从零开始的最近下标，正好一半向上取整。For sorted intervals use zero-based index `floor((n − 1) × p + 0.5)` for `p = 0.95` or `0.99`. Other percentile conventions can differ on short samples.
- 只有动作对照与 332 帧片段附脱敏逐帧数据。场景与背包提供历史汇总。Only the action comparison and the continuous excerpt include row-level data. Scene and inventory results are historical summaries.
