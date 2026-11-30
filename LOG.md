# Lunar Power Base Simulator Log

## 2026-11-30 (Day 1)
### Completed Tasks
1. **Project Initialization**: Created `~/Projects/lunar-power`. Initialized Git.
2. **Documentation**: Wrote `README.md` outlining the project's core objectives and structure.
3. **Task A: Research Initiation**: 
   - Defined the goal: Collect parameters for a realistic lunar south pole power simulation.
   - Verified initial context from "Hermes" prompt: Focus on 100 kWe reactor, solar+battery, and hybrid modes.
   - Identified key research areas: NASA/DOE Lunar Reactor specs, Solar efficiency at south pole, Battery constraints (lithium-ion vs. others in extreme cold).

### Next Steps
- Deep dive into NASA's LR-1 solicitation and ANS reports for reactor specs.
- Research solar incidence angles at lunar south pole (Perpetual Moonlight peaks vs. shadowed craters).
- Compile `parameters.json`.

## 2026-11-30（第 1 天，续）

**做了**
- `src/sim.js`（仿真核心，逐小时，光照数组，无硬编码数字）、`src/scenario.js`（从 parameters.json 构造场景，设计选择标 C）。
- `tests/sim.test.js` 7 个测试（提示词要求的 6 个 + 1 个"从 parameters.json 跑通"冒烟测试）。
- `scripts/run_modes.js` 跑 3 站点 × 3 方案 × 2 种光伏配法；结果写入 `docs/results-v0.1.md`。

**证据**
- `node --test tests/*.test.js` → `# pass 7 # fail 0`
- 100 kWe 堆 8.70 t / **20 kWe 堆 1.74 t** / Site A1 光伏 4.85 t（负荷 11 kWe，4 人）
- Shackleton 同址两种配法：0 h 停电（9.23 t）vs **338 h 停电**（9.08 t）

**没做成**
- 散热器质量未计入总质量（100 kWe 堆约需排 300 kW 热）。
- 人数扫描、敏感性分析、界面未做。
