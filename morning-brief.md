# 🌅 Lunar Power Daily Briefing (晨报)
**Date:** 2026-11-30 | **Project Phase:** Week 1 (Parameters & Data Model)

---

## 1. 今天只做三件事 (Today's 3 Actions)
1. **写仿真核心 `src/sim.js`**: 先写出电池充放电和“阴影期 (Shadow phase)”的数学逻辑（不使用复杂的 GUI，先用 Python/JS 命令行跑一遍测试）。核心公式：`SOC += (S_in - S_out) * efficiency / capacity`。
2. **构建光照数组函数 `get_sunlight_array(lat, lon)`**: 基于 LOLA DEM 数据，写一个能接受月面经纬度并返回 24 小时逐行日照百分比的 JS 函数。不要用死板的 "14天昼/夜"。
3. **编写 `sim.js` 单元测试 (Jest/Vitest)**: 至少写两个测试——“纯太阳能在无阴影时不停电”和“阴影占 80% 时电池必须撑住”。

## 2. 昨天完成与未完成 (Yesterday's Status)
- **已完成 ✅:**
  - Repo 初始化 (`~/Projects/lunar-power/`)，已写 `README.md`，`LOG.md`。
  - 共用数据模型初稿 `schema.json` (定义了 Person -> Need -> Supplier -> Chokepoint 层级)。
  - 研究阶段 (Task A): `config/parameters.json` & `config/sources.md`。
    - **实测数据验证:** NASA CR-2020-220368 确认了每人 ~9.5~15 kW 的负荷。NASA LOLA DEM 实测证实月球极点日照率是 62%~98% (非传统的 14天昼/夜)。
- **未完成 ❌:** (由于你要求第一天就发晨报，sim.js 代码推迟到 Day 2)。

## 3. 风险 (Risks)
1. **LR-1 核反应堆质量是"估算值"** (6500 kg): 因为 DOE/NASA 2024年才启动招标，尚无最终工程规格。如果实际硬件远超 8 吨，我们的发射成本参数会显得过于乐观。*对策: 在 UI `assumptions panel` 标红并允许用户手动修改。*
2. **月尘衰减模型模糊**: 公开文献只给定了 "显著" (significant) 但没有给出具体每月降效的函数。*对策: 用 0.5~1.5%/month 的范围提供三个滑块供对比。*
3. **你的网络屏蔽了 `cdn.jsdelivr.net`**: 后续的 Three.js 渲染和图表库必须全部走 `unpkg.com` 或本地 polyfills，绝不能调用 jsdelivr/gihubusercontent。

## 4. 一条新动态 (Dynamics)
- **[2026-11-28]** NASA 正在加速 LR-1 (Lunar Reactor-1) 小型裂变电源的招标评审流程，目标是在 2030 年前将原型送到月球南极。SpaceX Starship 已经准备好承担这 "最大约 15 吨"重型着陆器的发射任务。
- **来源:** [Associated Press / NASA Formal Release (Nov 28, 2026)](https://apnews.com/article/nasa-moon-nuclear-reactor-land-fa9b813e9f764174a5b40d985f6aef24)
---
