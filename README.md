# 月球电力基地模拟器 v1.0（Lunar Power Base Simulator）

**线上直接玩**：https://yushi-design156.github.io/lunar-power/docs/ · 首页 https://yushi-design156.github.io/lunar-power/
（旁边还有一份：权力台 Earth Live Layer → https://yushi-design156.github.io/lunar-power/atlas/）

一句话：**给定电源配置和人数，按小时算 30 天，告诉你停几小时电、要往月面送几吨、发射成本多少。**

不是 3D 游戏，不是概念图。是一个可复现的计算器：34 个参数全部带来源，代码里没有写死的数字，
24 个测试全过，参数—公式—结论每一层都能单独复核。

![界面](docs/shot.png)

## 它回答什么（v0.4 实测）

- 20 kWe 裂变堆够养活几个人？→ **4 人，1.91 t，5.2 M USD**；第 5 个人开始停电。
- 要 8 人呢？→ **40 kWe，3.83 t，10.4 M USD**；20 kWe + 光伏的混合方案养 8 人要 **15.95 t**，卡在 15 t 着陆器上。
- 开 ISRU 制氧要付什么代价？→ 100 kWe 平台从 20 人掉到 **4 人**（68 kW × 0.6 占空比 ≈ 40.8 kW 平均）。
- 月尘会让光伏垮吗？→ 自然积尘 0.1 mg/cm²/年 ≈ 每年 2%，**不是设计约束**；
  但按「2 mg/cm² → 40%」的常数算，4 人光伏方案一个月停电 **441 h**。
- 哪个参数最值得查清楚？→ **反应堆比质量**（26 到 95 kg/kWe 差 6.9 t），不是每人用电。
- 光伏行不行？→ 纯光伏 4 人就要 **15.55 t**，已经超过 15 t 着陆器；而 20 kWe 核堆养 4 人只要 **1.91 t**。

## 它不回答什么

- 医疗、食物、健身、水循环（本项目只做电力）。
- 着陆器与下降级成本、月面运输成本。`launch_cost` 只到 LEO，页面写明「不含着陆器」。
- 3D、地形、飞船外形。这些不改变上面任何一个数字。
- 月尘清洗的代价（水/时间/人工），模型里没有。

## 怎么跑

```bash
cd ~/Projects/lunar-power
npm test                                  # 24 个测试：负荷、尘、低温电池、成本、参数审计
node scripts/capacity.js shackleton mean   # 各配置人数上限表
node scripts/run_modes.js                  # 三方案对比
python3 scripts/build_sim.py               # 重新生成 docs/index.html
open docs/index.html                       # 单文件界面，离线可用
```

`docs/index.html` 是 63 KB 单文件，0 个外部请求（来源 URL 只作文字显示，不加载）。

## 界面能拨的东西

| 控件 | 作用 | 为什么可拨 |
|---|---|---|
| 电源方案 | 光伏+电池 / 单堆 / 混合 | 三种真实路线，代价不同 |
| 反应堆功率 20–100 kWe | 决定人数量级与质量 | NASA LR-1 20 kWe、FSP 40 kWe 是真实提案 |
| 人数 0–40 | 负荷 = 人数 × 2.5 kWe | 每人用电是 C 级，所以做成滑块 |
| ISRU 0/22/68 kW | 制氧负荷（× 0.6 占空比） | 22 = PSR 采矿，68 = PTMSS 全流程 |
| 站级固定负荷 计入/不计 | 科研 1.0 + 乘员系统 6.0×舱 + 通信 0.35 + 热控 1.2×舱 | 关掉即 v0.3 旧口径，可对照 |
| 运行月数 1–120 | 积尘时间模型 | 自然积尘与单次着陆扬尘差 20 倍 |
| 电池低温折扣 计入/忽略 | 可用容量 × 0.7 | 二级资料，低可信度，必须可关 |

第一张 KPI 是「可支撑人数」：当前电源下停电 0 的最大人数。质量不随人数变（质量由堆定），
所以人数上限才是真结论。

## 结构

```
parameters.json          34 个参数：min/typical/max、单位、来源 URL、可信度、类型
src/sim.js               逐小时 supply/load/SOC/停电；dutyFraction 跨小时按比例
src/scenario.js          buildScenario / sensitivity / SITES / 负荷与尘模型
src/io.js                只给 Node 用的读写层（浏览器不加载）
templates/sim.tmpl.html  界面模板
scripts/build_sim.py     JSON + JS 内联成单文件 HTML
scripts/capacity.js      求每种电源配置的人数上限
docs/index.html          构建产物（63 KB 离线单文件）
docs/results-v0.4.md     当前结果表：人数量限、ISRU 代价、尘与低温电池
docs/param_usage.md      34 个参数逐个说明「进模型 / 只作报告用」
docs/sources.md          A/B/C 分级定义与已核实来源
docs/refs/               原始 PDF（NASA NTRS）
tests/                   24 个测试（含参数审计、单堆不配储能、overrides 生效）
```

## 设计原则

1. **数字和代码分离**：所有数字在 `parameters.json`。`req()` / `typical()` 遇到 `null` 直接抛错。
2. **查不到就写「未知」**：现在只剩 `rover_charge_power` 一项（月球车充电功率），不进计算。
3. **参数必须有人用**：`docs/param_usage.md` 逐条写明去向，`tests/loads.test.js` 会检查
   有没有参数既没进公式、又没标「报告用」。
4. **设计选择单独标出来**：站点、人数、光伏配法不是事实，是选择，标 C 级并回传 `assumptions`。
5. **测试即验收**：`npm test` 不过就是没做完。

## 状态（2026-11-30）

- [x] 34 参数 + 来源 + 可信度（未知 1）
- [x] 逐小时仿真 30 天，三方案
- [x] 人数扫描 + 参数敏感性 + 可支撑人数 KPI
- [x] 散热器质量模型（`reactor_heat_ratio` 3.10 kWt/kWe × `radiator_specific_mass` 2.79 kg/kWt）
- [x] 站级固定负荷（科研/乘员系统/通信/热控）与舱数分摊
- [x] 月尘时间模型 + 积尘分母 bug 修复
- [x] 低温电池容量折扣
- [x] 发射成本（2,720 USD/kg 到 LEO）
- [x] 单文件离线界面（63 KB，0 外部请求）
- [x] 24/24 测试通过
- [ ] 英文版说明
- [ ] 月球车充电功率（缺原文，未知）

## 已知会被推翻的地方

- **每人 2.5 kWe 是 C 级**：1993 年 4 人舱 10 kWe 反推。若真实 4 kWe，所有人数上限除以 1.6。
- **热控 1.2 kWe/舱是推算**：BVAD 给的是 ISS 整站 8.72 kW，按 10–15% 分摊反推。
- **固定负荷按舱数阶跃**（每 4 人一跳），真实连续；4/8/12 人边界会低估 1–2 kW。
- **可用率 0.95 是假设**：月球裂变堆没有长期实测数据。
- **光伏按平均出力配**：换 peak 配法，同址会停电；配法比选址影响更大。
- **尘模型是线性外推**：原文只有 2 mg/cm² 一个实测点，高覆盖量误差大。

详细推导与反驳清单见 `docs/results-v0.4.md`。
