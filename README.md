# 月球电力基地模拟器 v1（Lunar Power Base Simulator）

一句话：**给定一团电力配置和人数，按小时算 30 天，告诉你停几小时电、要往月面送几吨。**

不是 3D 游戏，不是概念图。是一个可复现的计算器：参数全部带来源，代码里没有一个写死的数字，11 个测试全过。

![界面](docs/shot.png)

## 它回答什么

- 20 kWe 裂变堆够养活几个人？→ **7 人，1.74 t**；第 8 个人开始 **610 h 停电**。
- 超过 7 人怎么办？→ 加光伏比换堆贵：60 kWe 堆养 **22 人 5.22 t**，光伏+电池在 Shackleton 养 6 人就要 **13.43 t**。
- 换选址有用吗？→ Site A1 让光伏从 6 人变 13 人，但对核堆**零影响**（核堆质量不随光照变）。
- 哪个参数最值得去查清楚？→ **反应堆比质量**（26 vs 95 kg/kWe 差 6.9 t），不是每人用电。

## 它不回答什么

- 医疗、食物、健身、水循环（本项目只做电力，其他属于别的任务包）。
- 成本、发射窗口、政治、人因。发射成本是 10 个"未知"之一，没有数据就不编。
- 3D、地形、飞船外形。这些不改变上面任何一个数字。

## 怎么跑

```bash
cd ~/Projects/lunar-power
npm test                                  # 11 个测试
node scripts/capacity.js shackleton mean   # 各配置人数上限表
node scripts/run_modes.js                  # 三方案对比
python3 scripts/build_sim.py               # 重新生成 docs/index.html
open docs/index.html                       # 单文件界面，离线可用
```

`docs/index.html` 是一个 48 KB 的单文件，没有任何外部请求（不用 CDN、不联网），双击就能开。

## 结构

```
parameters.json          31 个参数，每个带 min/typical/max、单位、来源 URL、可信度、类型
src/sim.js               仿真核心：逐小时 supply/load/SOC/停电，sweepCrew 扫人数
src/scenario.js          纯函数：buildScenario / sensitivity / SITES / sizing
src/io.js                只给 Node 用的读写层（浏览器不加载）
templates/sim.tmpl.html  界面模板
scripts/build_sim.py     把 JSON + JS 内联成单文件 HTML
scripts/capacity.js      求每种电源配置的人数上限
docs/index.html          构建产物（离线单文件）
docs/results-v0.2.md     结果表：人数上限、三方案、敏感性
docs/sources.md          来源清单
docs/refs/               原始 PDF（NASA NTRS）
tests/                   11 个测试
```

## 设计原则

1. **数字和代码分离**：所有数字在 `parameters.json`。`req()` / `typical()` 遇到 `null` 直接抛错，绝不悄悄用默认值兜底。
2. **查不到就写"未知"**：31 项里有 10 项是 `null` + `type:"未知"`（ISRU 功率、热控电耗、通信、探测车、电池低温、温度范围、发射成本、反应堆寿命、月尘年沉积率、ISRU 占空比）。它们不进计算，也不被假装成 0。
3. **设计选择单独标出来**：站点、人数、光伏配法（mean vs peak）不是事实，是选择，标 C 级并回传 `assumptions`。
4. **测试即验收**：`npm test` 不过就是没做完。

## 状态（2026-11-30）

- [x] 31 参数 + 来源 + 可信度
- [x] 逐小时仿真 30 天，三方案
- [x] 人数扫描 + 参数敏感性
- [x] 单文件离线界面（48 KB，0 外部请求）
- [x] 容量边界表（15 t 着陆器硬约束）
- [x] 11/11 测试通过
- [ ] 散热器质量模型（100 kWe 堆要排约 300 kW 热，可能 2–5 t）
- [ ] 月尘年沉积、发射成本（缺数据）
- [ ] 英文版说明

## 已知会被推翻的地方

- **每人 2.5 kWe 是 C 级**：1993 年 4 人舱 10 kWe 反推。若真实 4 kWe，所有人数上限除以 1.6。
- **散热器没算**：会同时压核堆和光伏，但核堆压得更狠。
- **光伏按平均出力配**：换成 peak 配法，同址 338 h 停电。配法比选址影响更大。
- **可用率 0.95 是假设**：月球裂变堆没有长期实测数据。

详细的反驳清单在 `docs/results-v0.2.md` 最后一节。
