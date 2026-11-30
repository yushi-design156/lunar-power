> **历史版本（v0.3），数字已被 v0.4 取代，不要引用。** 当前结果见 `docs/results-v0.4.md`。

# 结果 v0.3 — 散热器接入后的质量账（2026-11-30）

一句话结论：加散热器后，20 kWe / 7 人方案从 **1.74 t 变 1.91 t**（+0.173 t，+9.9%），人数上限不变（7 人）。
但 100 kWe 方案多 0.865 t，说明**功率越大，散热器占比越重**——这是本版最重要的结构性发现。

## 1. 散热器怎么进的模型

`src/sim.js` 的 `massBreakdown` 现在有 5 项：`reactorKg / radiatorKg / solarKg / batteryKg / totalKg`。

```
散热功率  = reactorKWe × reactor_heat_ratio      （2.97–3.24 kWt/kWe，典型 3.10）
散热器质量 = 散热功率 × radiator_specific_mass    （2.0–13.0 kg/kWt，典型 2.79）
```

两个参数都来自 NASA/CR-2006-214388 表 V（A 级）：25 kWe→81 kWt、50→155、100→297；100 kWe 方案 HRS 总质量 **829.1 kg**。
复现测试见 `tests/radiator.test.js`：297 kWt × 2.79 = 828.6 kg，与 829.1 差 0.06%，3 项全过。

## 2. 实测输出（`node scripts/capacity.js shackleton mean`）

```
mode            reactor   人数上限(0停电且<=15t)   该人数质量 t   下一个 N 为什么失败
solar+battery   —         6 人                     13.43          质量 15.5 t
reactor         20 kWe    7 人                     1.91           停电 610 h
reactor         40 kWe    14 人                    3.83           停电 610 h
reactor         60 kWe    22 人                    5.74           停电 610 h
reactor         80 kWe    24 人                    7.65           到 24 人仍可行
reactor         100 kWe   24 人                    9.56           到 24 人仍可行
hybrid          20 kWe    13 人                    14.08          质量 16.2 t
hybrid          40 kWe    20 人                    14.73          质量 16.8 t
```

质量拆分（`node -e` 直接读 `massBreakdown`）：

| 配置 | 总质量 | 反应堆 | 散热器 | 电池 | 散热器占比 |
|---|---|---|---|---|---|
| 20 kWe / 7 人 | **1.913 t** | 1.740 t | **0.173 t** | 0 t | 9.0% |
| 100 kWe / 7 人 | **9.565 t** | 8.700 t | **0.865 t** | 0 t | 9.0% |

结论不是"质量涨了 10%"这么简单：**散热器质量与反应堆质量同比例增长**，因为它按 `heat_ratio × specific_mass` 算，
两者都随电功率线性放大。想减质量只能改散热器比质量（2.0 kg/kWt 的先进面板能砍一半），改不了反应堆比质量。

## 3. 散热器比质量的敏感区间（同一 20 kWe / 7 人）

| `radiator_specific_mass` | 散热器质量 | 总质量 | 相对 1.74 t |
|---|---|---|---|
| 2.0 kg/kWt（先进轻质面板） | 0.124 t | **1.86 t** | +6.9% |
| 2.79 kg/kWt（2006 NASA 基准） | 0.173 t | **1.91 t** | +9.9% |
| 13.0 kg/kWt（1990 年代热管） | 0.806 t | **2.55 t** | +46.6% |

也就是说：**散热器这一个参数，能把 20 kWe 方案的质量从 1.86 t 拉到 2.55 t**，差 0.68 t（`sensitivity` 实测 dTons=0.682），接近一台小型着陆器的余量。
选面板技术比选反应堆型号更能决定质量账。

## 4. 与本版同时完成的参数取证（任务包 A）

`parameters.json` v0.2：**34 个参数，未知从 10 项降到 1 项**（只剩探测车充电功率）。新增来源 6 份，全部下载原文后抽数：

- 反应堆寿命 10 年：NASA FSP 项目页 + Kilopower 简报双源（A）。
- 月尘长期沉积 0.1 mg/cm²/年：TM-20240003496（A）。
- ISRU 68 kW / 10 t O2 / 225 天：Kleinhenz 2021（A）。
- 南极表面温度 35–300 K：同文表格（A）。
- ISS 热控 8.72 kW、通信 2.90 kW：BVAD 表 3-2（A，整站级）。
- 发射成本 2,720 USD/kg：Falcon 9 公开价（B，2026 已涨价，待核）。

详见 `docs/sources.md`。

## 5. 仍未解决的 3 件事

1. `rover_charge_power` 没有数字——LTV 论文只给约束（125 h 月夜、20 km 行驶），没给 kWh。
2. 仿真负荷仍只有乘员 + 科研；ISRU、通信、热控三组新参数**已就位但未接入** `sim.js` 的 load。
3. 发射成本只到 LEO，月面着陆段成本无公开报价，所以"每公斤到月面多少钱"本版答不了。

## 6. 复现命令

```bash
cd ~/Projects/lunar-power
python3 scripts/make_parameters.py        # 34 params
npm test                                  # 14/14 pass
python3 scripts/build_sim.py              # docs/index.html 52.6 KB，参数 34 项（未知 1）
node scripts/capacity.js shackleton mean  # 上表
```
