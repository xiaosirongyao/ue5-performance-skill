[← 首页 · Home](../README.md)　/　[测试表 · Report](report.md)

# 拿自己的项目试一次 · Try your project

在 Codex 里用 `$ue5-performance`，在 Claude Code 里用 `/ue5-performance`。下列指令可任选一种语言，换掉开头的调用名即可。<br>
Use `$ue5-performance` in Codex or `/ue5-performance` in Claude Code. Either language works. Substitute your client's invocation at the start.

## 1　密集场景 · Dense 3D scene

```text
$ue5-performance 保持当前画质。在可用的记录中比较站在门外、开门、
看向大厅和转身四个阶段。把游戏线程、绘制提交、GPU 和等待分开。
如果没有足够数据，给我一个能区分阴影开销和蓝图开销的最小实验。
```

```text
/ue5-performance Keep current quality. Compare the approach, door opening,
lobby view and turn using existing captures. Separate game-thread work,
render submission, GPU time and waits. If evidence is missing, give me one
experiment that distinguishes shadow cost from Blueprint work.
```

## 2　第二次命中 · Second-hit hitch

```text
$ue5-performance 第二次命中敌人时卡，第一次正常。只读分析现有日志，
对齐输入、命中、特效出池、首次绘制和回收。区分设计停顿与真实长帧。
```

```text
/ue5-performance Only the second hit stutters. Read existing logs and align
input, impact, FX pool checkout, first draw and retirement. Distinguish
intentional hit stop from a long frame. Keep the project read-only.
```

## 3　群体追逐 · Crowd chase

```text
$ue5-performance 用现有采样比较敌人待机、追逐、远离和重新接近。
统计活跃角色、感知和重寻路，检查切换代理时是否可能丢失攻击或脚步。
仅提出可以回退的修改计划，先不要应用。
```

```text
/ue5-performance Compare idle, chase, retreat and re-entry in existing
captures. Count active actors, perception and repaths. Identify any risk
to hits or footsteps during proxy transitions. Propose reversible changes only.
```

## 4　显存与包体 · VRAM and downloads

```text
$ue5-performance 只读检查已有的 Cook 清单和纹理数据，分别列出包体和
运行时驻留占用最大的候选。标记共享贴图与近景文字，提出一个小范围复测。
```

```text
/ue5-performance Audit existing cook manifests and texture data. Rank
download size and runtime residency separately. Flag shared assets and
close-up text, then propose one small retest. No changes.
```

## 5　对照复测 · Matched retest

```text
$ue5-performance 比较 before.csv 和 after.csv，目标 60 FPS。
先核对两组是否可比，分别给出中位数、P95、P99、峰值和超预算帧数。
若只改善了绘制量，请明确指出。给出画面、交互和加载的回归项。
```

```text
/ue5-performance Compare before.csv and after.csv at 60 FPS. Check that
conditions match first. Report median, P95, P99, peak and budget misses.
If only draw counts improved, say so. List visual, input and loading checks.
```

## 使用自己的 CSV · Bring your own CSV

获得采样许可后，在支持控制台及 CSV Profiler 的构建中运行 `csvprofile start`，走测试路线，再执行 `csvprofile stop`。在 `Saved/Profiling/CSV/` 或日志所示目录找到新记录。<br>
With permission to capture, use `csvprofile start` in a supported build, replay the route, then run `csvprofile stop`. Look for the new file under `Saved/Profiling/CSV/` or the logged location.

在已安装的 `ue5-performance` 文件夹运行。引号内换成自己的文件路径。<br>
Run inside the installed `ue5-performance` folder. Replace the quoted file paths.

```bash
python -B scripts/frame_stats.py "before.csv" "after.csv" --fps 60
python -B scripts/frame_stats.py "custom.csv" --column frame_ms --fps 120
```

- 输入为 UTF-8、逗号分隔、第一行为列名的未压缩 CSV。默认读取 `FrameTime`，每行一个正的毫秒值。不要传入秒、FPS、时间戳或线程累计耗时。<br>
  Supply uncompressed UTF-8 CSV with a header. `FrameTime` defaults to positive frame intervals in milliseconds. Seconds, FPS, timestamps and cumulative counters require conversion first.
- `--phase` 可选，需要 `Phase` 列，区分大小写。`row` 从第一条数据记为 1，筛选阶段后保持原数据行号。<br>
  `--phase` optionally filters an exact value in a `Phase` column. Peak row numbering starts at one and preserves the original data index.
- 同时给两个文件时，先放改前版本，再放改后版本。`throughput` 是总帧数除以总秒数，`Throughput change` 是第二个文件相对第一个文件的帧率变化。`--fps` 只设定超时统计的目标。请先核对画质、路线和各阶段占比。<br>
  Pass the baseline first and the candidate second. `throughput` is total frames divided by total seconds. `Throughput change` compares the second file with the first. `--fps` sets the budget only. Verify quality, route and phase weights before interpreting the result.
- 脚本不会自动删除开场、切镜或 GC 帧。大幅波动先检查计时范围，保留全程结果。<br>
  Startup, cut and GC frames remain in the result. Inspect the timing window and retain the full run.
- 脚本离线读取 CSV，只向终端输出结果。给在线助手提供日志前先检查路径、账号和项目机密。<br>
  The script reads locally and writes to the terminal. Review paths, account details and confidential data before sharing logs with an online assistant.

### 进一步阅读 · Official references

[UE statistics](https://dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine) · [PSO precaching](https://dev.epicgames.com/documentation/en-us/unreal-engine/pso-precaching-for-unreal-engine) · [Codex skills](https://developers.openai.com/codex/skills/) · [Claude Code skills](https://code.claude.com/docs/en/skills)
