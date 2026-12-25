---
name: ue5-performance
description: "Profile Unreal Engine 5 3D games, investigate FPS drops, frame spikes, stutter, CPU/GPU load, VRAM, streaming and package size in Blueprint or C++ projects. Use for read-only audits, matched benchmarks and regression checks. UE5 三维游戏性能优化、掉帧和卡顿诊断、显存与包体分析、蓝图与 C++ 复测。"
---

# UE5 Performance · 3D 游戏性能优化

Respond in the user's language. Start with the symptom the player can reproduce. Read only the relevant sections. Preserve visual intent, gameplay timing and input response.
用用户的语言回答。从玩家能复现的现象入手，按需选用下面的检查项，保留画面表现、玩法时序和输入响应。

## 01 · Scope / 工作范围

- Verify the `.uproject`, engine version, map, hardware target and any running Editor or MCP target before acting. Check local project rules. Use effective device, map, plugin and user overrides.
- **Audit** existing files and captures when the user asks for review. For strict read-only work, do not launch UE, run generators, or write reports. Treat opaque assets and missing metrics as unknown. A configuration alone cannot prove a bottleneck.
- **Measure** when authorized, using isolated saves and offline achievements. **Modify** only within scope. Start with one reversible experiment. Keep a rollback path. Never discard unsaved changes.
- 核对工程、引擎、关卡、硬件目标、运行实例及各层设置的实际值。严格只读时只查已有资料，不启动 UE 或写入文件。蓝图与关卡无法解析时标为未核实。实测隔离存档和线上成就，修改先做可回退的小样。

## 02 · Baseline / 建立基线

- Name both builds and list prior optimizations already present. Separate the earliest comparable baseline from the latest incremental change. If the original was never captured, leave cumulative gains unknown.
- 先给两个版本命名，说明改前已有的优化。区分最早可比版本与上一轮版本。没有原始采样时，把累计提升标为未知。

- Record CPU, GPU, RAM, VRAM, build, RHI, resolution, render scale, quality, upscaler, dynamic resolution, frame generation, VSync and cap. Keep camera, FOV, route, inputs, save state, AI load and seed comparable.
- Choose a target with the user or report a baseline. Budget in ms = `1000 / target FPS`. At 30, 60, 90, 120 and 144 FPS the budgets are 33.33, 16.67, 11.11, 8.33 and 6.94 ms. Use the unrounded budget to count misses.
- Separate Editor, PIE, standalone, packaged Development and Shipping. Prefer the target device. Collect first entry, first use, repeat use, warmed play, fast turns, camera cuts and streaming separately. Keep full-route metrics too. A warmed 60–120 s route is a useful starting point.
- Check background throttling, competing processes and camera takeovers. Capture screenshots outside timing windows. Retain failed runs with reasons. Do not remove genuine spikes.
- 固定硬件、构建、输出和内部分辨率、画质、超分、帧生成、限帧、镜头与敌人负载。首次使用、稳定游玩、切镜和跨区分别统计，再看全程。排查后台限速和抢占，截图与计时分开，真实慢帧要保留。

## 03 · Triage / 判断瓶颈

Use commands only where the build and platform support them. Restore temporary settings.

| Signal / 信号 | Next check / 下一步 |
|---|---|
| `stat unit`, `stat fps` | Compare Frame, Game, Draw, RHI and GPU. Inspect waits. 线程可能并行或等待，不能相加。 |
| Game | `stat game`, `stat AI`, `stat anim`, `stat gc`. Inspect costly scopes in Unreal Insights. 查蓝图、感知、动画、UI、回收。 |
| Draw / RHI | `stat scenerendering`, `stat RHI`. Check submission, resource creation and stalls. Draw 是渲染线程耗时，区别于绘制次数。 |
| GPU | `stat gpu` and an available GPU profiler. Rank passes, then vary one setting. 按实际分项耗时选择开关。 |
| First use / 首次使用 | Mark input, load, first visible response and completion. 区分同步调用、整帧阻塞与设计中的打击停顿。 |
| Repeating hitch / 周期性卡顿 | Align the longest frames with GC, timers, saves and registration. 用时间线查周期事件。 |
| VRAM / 显存 | `stat streaming` plus platform memory telemetry. 纹理池只占显存的一部分。 |

Use `csvprofile start`, reproduce, then `csvprofile stop`. Look in `Saved/Profiling/CSV/` or the log's output path. Confirm the column and units before interpreting data. Missing metrics are unavailable, never zero.
先复现，后检查 CSV 的列、单位、帧数与计时区间。持续掉帧看稳态，偶发停顿追最慢帧的前后事件。

If available, the optional [offline helper](scripts/frame_stats.py) reads positive millisecond intervals. From the skill folder run `python -B scripts/frame_stats.py capture.csv --fps 60`. Use `--column ms` for a differently named millisecond field. It prints statistics only. Do not infer causes from percentiles.
可选脚本只读本地 CSV。缺少 Python 或脚本时，仍可用现有采样和统计工具完成诊断。

## 04 · Geometry and submission / 模型与提交

- Find fixed meshes marked Movable. Verify attachment, motion, physics, navigation and event dependencies before changing mobility. Check material slots, duplicate geometry and actual draw counts.
- Group repeated meshes by local visibility region, mesh, material overrides, mobility, collision, shadow and navigation policy. Compare ISM, HISM and the original. Large batches can hurt culling, tiny ones add components. Check original meshes are no longer drawn twice.
- Keep interactive actors independent. For breakables, batch the intact appearance and remove only the hit instance. Use stable IDs, recheck neighbours after removal. For fixed PCG decor, compare editor generation with a saved seed and inspect final components.
- 固定物先查移动依赖。按房间、走廊段或街区和兼容属性分批，比较组件数、绘制量、线程耗时与遮挡。可破坏物保留单独命中和状态。PCG 检查最终生成量与重复生成。

## 05 · Visibility, LOD and Nanite / 可见性与细节层级

- Verify bounds, frustum and occlusion first. For ordinary interior decor only, trial 10–18 m for tiny scraps, 18–30 m for table props and 35–55 m for medium objects. Adjust to screen size and sightlines. Exempt structure, cover, gameplay cues and interactables.
- Verify culling and material fade on the actual renderer. Compare Nanite and conventional LOD at the intended screen coverage, including material and shadow cost. Inspect doorways, chained windows, reverse angles and low cameras.
- 这些距离只供小样试验。检查长视线、门窗和贴地视角，避免成片跳变。几何简化、隐藏、停止逻辑和释放内存是不同的操作。

## 06 · Lighting and shadows / 灯光与阴影

- For high GPU time, test a temporary render-scale change and restore it. Compare direct lights, Lumen GI and reflections, virtual shadow maps, fog and transparent passes separately. Verify hardware tracing and MegaLights on the active path.
- Inspect overlapping local lights, excess radii, duplicate directional shadows, minor casters and cache invalidation from motion or WPO. Protect silhouettes, readable threats and dark interiors. Compare the same view in motion as well as at rest.
- 优先收紧无效照射范围和低贡献投影，检查阴影缓存失效。开关光追或灯光方案后核实是否生效，同时看运动噪声、暗部、倒影和显存。

## 07 · Materials and views / 材质与后处理

- Check shader complexity, quad overdraw, layered glass, hair, two-sided surfaces, WPO, parallax, decal area, full-screen materials and continuous scene captures. Verify suspected costs in GPU timings. Cache dynamic material instances.
- If CPU time goes to volume evaluation, prefilter bounded volumes by camera, bounds and blend distance. Retain unbound volumes, ordering and exact blending. Test teleports, cuts and secondary views.
- 区分 GPU 全屏效果和 CPU 体积遍历。优先减少透明叠层与无用捕获。局部后处理初筛需保留混合范围与优先级，避免切镜变色。

## 08 · Textures, memory and downloads / 贴图、显存与包体

- Rank cooked bytes and resident mips separately. Inspect texture groups, streaming flags, alpha, compression, hard references and cross-map reuse. Budget render targets, shadows, GI, ray tracing and skeletal resources alongside textures.
- Size from the closest real view. Trial reversible maximum sizes for small props before editing originals. Verify cooked resolution, rapid turn-in and close-up detail. Avoid masking pressure by blindly increasing the pool.
- Compare the same platform, map list, compression and symbol policy. Separate asset savings from distribution settings and total package change.
- 按最近观看距离试调 Max Texture Size，保留源图。核对成品 Mip 和跨关引用。分别统计纹理池、显存、系统内存及包体，不把下载量下降当作提帧。

## 09 · Blueprint and interaction / 蓝图与交互

- Count active ticks, traces and global queries while idle, approaching, using and leaving. Register local candidates by event, filter by state and distance before expensive traces or inventory checks. Cache valid references and remove stale ones.
- 验证传送、换角色、离开与销毁后的注册。把空闲对象的轮询改为按需更新，检查最坏情况下是否把大量工作挤到同一帧。

## 10 · Collision and navigation / 碰撞与寻路

- Simplify unnecessary collision and overlap on decor. Combine continuous hulls where openings survive. Inspect sleeping bodies, out-of-bounds navigation, dirty tiles, rebuild spikes, agent dimensions and dynamic obstacles.
- 保留承重面、通道、实际胶囊与镜头阻挡。实走门口、楼梯、可推物和 AI 路线。动态修改器能否满足需求取决于是否要新增可走表面。

## 11 · Crowds and AI / 群体与 AI

- Stagger spawning, perception, EQS and repathing. Consider pooled actors nearby and light proxies, Mass or vertex animation at range. Use hysteresis and count all managers together. Preserve health, target memory, cooldowns, pose and attack authority.
- 近处保留战斗响应，远处按重要性降频。测离开后返回、攻击中切换和多个管理器同时激活，验证不会重复扣血或丢失追踪。

## 12 · Animation and sound / 动画与声音

- Measure pose updates, skinning, hair, cloth, attachments and shadow costs. Trial skeletal LOD or update-rate controls on secondary actors. Check off-screen notifies, sockets, hit windows, footsteps and audio concurrency.
- 分项验证骨骼、附件和布料开销。不能因镜头转开就漏掉关键脚步、攻击通知或碰撞更新。

## 13 · Niagara and other FX / 特效

- Measure screen coverage, active systems, emitters, bounds, lights, collisions and CPU/GPU simulation. Cap new effects per frame and total live effects separately. Test pooling on first use, reuse, bursts and retirement.
- 同时限制单帧新增和总存活数量。检查归池后的模板、材质与事件。减少装饰效果时仍须保留伤害、交互与关键音效。

## 14 · UMG and Slate / 界面

- Time open call, first visible frame, static Slate cost, continuous input and post-close lifetime separately. Hold visible contents fixed while varying hidden tabs. Build lazily, reuse cells, refresh differences and sort lightweight indices. Preserve ties, focus and transaction results.
- 固定背包内容，仅改变隐藏仓库数据。复测首次进入延迟创建的页面，确认卡顿没有转移。检查反复开关后的对象、委托、定时器和手柄焦点。

## 15 · First-use hitches / 首次卡顿

- Check synchronous loads, forced waits, component creation, shader and PSO work, fonts, sounds and error reporting. Verify precaching support, bundled cache compatibility and runtime misses. Preload only proven hot assets, with a deadline and fallback. Measure startup and residency again.
- 首次慢查加载与管线编译，第二次才慢查对象池复用状态。结合输入和首个可见反馈定位，区分动作停顿和整帧卡死。

## 16 · Streaming / 流送

- Split I/O, decompression, adding levels, registration and first draw. Preload by speed, sightline and measured latency. Time-slice registration, delay unload and evaluate HLOD for visible distant static groups. Verify fast crossings in both directions.
- 区域边界往返测试碰撞、门、拾取、敌人、推物与声音。隐藏后检查逻辑和资源引用是否仍常驻，避免用卸载破坏玩法连续性。

## 17 · Lifetime and GC / 生命周期与回收

- Repeat combat, UI open/close and travel. Track object counts, retained references, pools and allocations across multiple cycles. Align GC events with actual stalls before changing policy.
- 先查持续累积、重复创建和残留引用，不通过禁用回收或无限延长周期掩盖尖峰。

## 18 · Device tiers / 硬件分档

- Keep visual quality fixed for the main comparison. Test scaled quality separately when needed. Verify actual overrides, fallback paths and restoration on map change. Report native render rate separately from generated display frames.
- 低配设备单独测。临时画质变更测试后恢复，不改玩家保存的设置。不同画质档保留一致的交互、关键碰撞和难度。

## 19 · Compare / 复测

- For matched viewpoints report every view and the pooled FPS (total frames divided by total seconds). State window lengths, quality trade-offs and what was excluded. Never treat a pooled change as a minimum or add percentages across passes.
- 多机位逐项列出，再用总帧数除以总秒数。说明取样窗口、画面代价与排除项。合并结果不能当作最低提升，不跨轮相加。

- Change one factor per experiment. For short comparisons alternate A–B–B–A with equivalent warm-up. Use fresh processes for first use and state cache conditions. Keep run-level variation. A combined change only supports a combined result.
- Report sample count, median, P95, P99, maximum and over-budget count for frame intervals. Report throughput as `1000 / mean interval in ms`. Distinguish a cost decrease from an FPS increase. Small or inconsistent differences are inconclusive.
- 每轮只改一个因素，首次与热缓存分开。保留所有轮次，说明分位数算法。绘制次数、线程耗时、调用耗时、整帧与 FPS 分列，不把局部收益外推到全游戏。

## 20 · Regression / 回归

- Compare matched views, then play the real route, reverse, reload and repeat interactions. Check movement, combat, appearance, audio, input and AI separately. Restore temporary settings. Keep evidence and saves. Clean only released, regenerable caches owned by this run when permitted.
- 静态同机位和实际游玩分别验收。记录未覆盖的地图、设备和构建。回退仅限本次改动。

## 21 · Deliver / 交付

Lead with the player-visible conclusion and confidence. Include test conditions, changes, evidence, trade-offs, regressions, unknowns and rollback. For an audit, rank hypotheses and give one falsifiable experiment each. Never invent an “after” value.
先说明玩家能感受到什么、证据有多强。只读时给出优先级、证据位置与能推翻假设的最小实验。按需填写实测数据。

| Scene / 场景 | Metric & unit / 指标与单位 | Before / 改前 | After / 改后 | Change / 变化 | Samples / 样本 | Evidence / 证据 |
|---|---|---|---|---|---|---|
| | | | | | | |
