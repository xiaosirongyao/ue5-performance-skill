[← 首页 · Home](../README.md)　/　[案例 · Examples](benchmarks.md)

# 性能复测记录 · Performance report

复制本页，填写实测结果。缺少数据请标为“未采集”。<br>
Copy this page and replace the dashes with measurements. Mark missing values as “not captured”.

**玩家遇到的现象 · Player-visible symptom**　—<br>
**目标硬件、画质和帧预算 · Target hardware, quality and frame budget**　—<br>
**结论与可信度 · Conclusion and confidence**　—

## 对照条件 · Matched conditions

| 条件 · Condition | A 对照版 · Baseline | B 修改版 · Candidate |
|---|---|---|
| 引擎、版本、构建与 RHI · UE, revision, build, RHI | — | — |
| 已包含的优化 · Optimizations already present | — | — |
| CPU / GPU / RAM / VRAM | — | — |
| 分辨率、渲染比例、画质 · Resolution, scale, quality | — | — |
| 超分、帧生成、限帧 · Upscaling, frame generation, cap | — | — |
| 场景、相机与路径 · Map, camera, route | — | — |
| 输入、AI 和随机种子 · Input, AI and seed | — | — |
| 缓存、预热和顺序 · Cache, warm-up and order | — | — |
| 本轮调整与画面代价 · Changes and visual trade-offs | — | — |

## 结果 · Results

区分相对最早可比版本的累计提升和本轮提升。每组每轮单独记录。帧间隔用毫秒，内存用 MiB。<br>
Separate gains since the earliest comparable build from this pass. Keep individual runs. Use ms for intervals and MiB for memory.

| 阶段 · Segment | 组 · Run | n | FPS | Mean ms | Median | P95 | P99 | Peak | 超预算 · Misses |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 首次 · First | A | — | — | — | — | — | — | — | — |
| 首次 · First | B | — | — | — | — | — | — | — | — |
| 稳定 · Warm | A | — | — | — | — | — | — | — | — |
| 稳定 · Warm | B | — | — | — | — | — | — | — | — |
| 全程 · Full | A | — | — | — | — | — | — | — | — |
| 全程 · Full | B | — | — | — | — | — | — | — | — |

**分项与等待 · Game / Draw / RHI / GPU and waits**　—<br>
**绘制量、内存、加载代价 · Draws, memory and loading trade-offs**　—<br>
**最慢帧位置、证据与其他解释 · Worst frame, evidence and alternatives**　—

## 验收 · Acceptance

- [ ] 同机位、反向、运动与低视角 · Matched, reverse, moving and low views
- [ ] 碰撞、交互、输入和声音 · Collision, interaction, input and audio
- [ ] 追逐、战斗、远近切换 · Chase, combat and distance transitions
- [ ] 重载、跨区与状态恢复 · Reload, streaming and state continuity
- [ ] 临时设置已恢复 · Temporary settings restored

**未测范围与回退方法 · Untested scope and rollback**　—
