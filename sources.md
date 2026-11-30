# 来源与不确定性（parameters.json v0.2，2026-11-30）

规则：A/B/C 不按"权威感"分，按"我有没有读到原文数字"分。
- **A** = 我这次下载/打开了原始文件，数字在原文里
- **B** = 二手报道或旧研究（1990s），数字在原文但技术已过时
- **C** = 无来源，标为假设/推算，不能单独下结论

v0.2 变化：34 个参数，**未知从 10 项降到 1 项**（只剩探测车充电功率）。置信度分布：高 14 / 中 9 / 低 10 / 未知 1。
关键原则没变：**低置信度不等于可以用**。标"低"的参数界面必须显示估算依据，结论页不得只用它们。

## 一、已核实（本次下载原文并抽到数字）

| 来源 | 抽到的数字 | 用途 | 级别 |
|---|---|---|---|
| NASA, "NASA Seeks Partners to Design First Nuclear Reactor for the Moon", 2026-11-23 | LR-1 输出 **20 kWe**，约合 16 户美国家庭 | `reactor_power_lr1` | A |
| ANS, "NASA, DOE solidify collaboration on a lunar surface reactor" | 100 kWe、闭式布雷顿、**15 公吨**级着陆器、2029Q4 前具备发射条件 | `reactor_power` / `lander_payload` | A |
| NASA Fission Surface Power 项目页（nasa.gov） | 原文："at least 40 kilowatts… enough to continuously run 30 households for **ten years**" | `reactor_life` = 10 年（设计目标） | A |
| NASA Kilopower 项目简报（NTRS 20180000691） | "Produces from 1 to 10 kilowatts, **continuously for 10 years or more**"；1 kW 约 400 kg、10 kW 约 1,500 kg | `reactor_life` 交叉验证 | A |
| NASA/TM-2007-215025 (Fincannon, 2007), *Lunar South Pole Illumination* | Shackleton 坑缘最差月昼 **0.71**、储能 **73–117 h**；两址相连 **0.84** / **68 h**；Site A1 年均 **95%**（后续分析 91%/71%） | `illum_*` / `storage_hours_required` | A |
| NASA SP-100 Brayton 研究 (Mason, 1992), NTRS 19920022864 | 100 kWe 系统 **8,651–9,506 kg**（87–95 kg/kWe）；550 kWe **26 kg/kWe** | `reactor_specific_mass` | A（技术旧） |
| NASA/TM-20240003496《月尘对垂直太阳阵的影响》(2024) | **2 mg/cm²** 模拟月尘 → 硅电池出力下降近 **40%**；自然沉积 **0.1 mg/cm²/年**（约 1,000 年 1 mm）；单次着陆扬尘 **>1 mg/cm²**；DS200 硅电池 BOL **20%** | `dust_degradation` / `dust_accumulation` / `solar_cell_efficiency` | A |
| NASA *Small Spacecraft Technology State of the Art: Power*, 2024 | 18650 电芯 >**240 Wh/kg**；21700 **240–270 Wh/kg**；太阳阵比功率 **~30 W/kg**（上限 200） | `battery_specific_energy` / `array_specific_power` | A |
| NASA 1993 月球前哨电源研究, NTRS 19930006334 | 4 人舱 45 天：**10 kWe 昼 / 9 kWe 夜**；乘员系统 **6.0**、航电 **1.8**、实验 **1.0 kWe** | `crew_systems_power` / `crew_power_per_person` / `science_power` | B（1993 技术） |
| NASA/TP-2015-218570 Rev2 (BVAD, 2022) 表 3-2 | ISS 热控系统 **8.72 kW**；ECLSS 5.31；通信与跟踪 **2.90 kW**；C&DH 4.08（整站、约 6 人） | `habitat_thermal` / `comms_power` 的锚点 | A |
| NASA ISS ATCS Overview（nasa.gov） | 每座光伏散热器（PVR）可排 **14 kW** 热；EATCS 氨回路 | 热控电耗比例推算 | A |
| Kleinhenz et al., PTMSS 2021, NTRS 20210016820 | 10 t 氧气 / 225 天方案总电功率 **68 kW**；采矿 **22 kW**（PSR）/ **46 kW**（受照坡面）；电解 **11.8 kW**；PSR 温度 50/120/85 K、坡面 100/300/152 K | `isru_water_power` / `isru_duty_cycle` / `surface_temp_range` | A |
| NASA NTRS 20230008341（月面车同位素加热研究） | LTV **10 年**设计寿命、最坏月夜 **125 h**、**20 km** 连续行驶；电池尺寸由行驶需求决定（未给 kWh） | `rover_charge_power` 仍未知的依据 | A |

原始 PDF 存于 `docs/refs/`（约 25 MB）。

## 二、明确未知（1 项）

| 参数 | 状态 | 为什么还不填 |
|---|---|---|
| `rover_charge_power` | `min/typical/max = null`，`type = 未知` | LTV 论文给了约束（125 h 月夜、20 km 行驶、10 年寿命）但没给 kWh 和充电功率。查法：NASA LTVS 需求文件、Venturi/Lunar Outpost 白皮书。 |

处理方式不变：仿真里凡用到该参数，界面显示"未知"并允许手动填，**不许用默认值悄悄替代**。

## 三、从"未知"改成"有数但低置信"的 6 项（最容易被误用，单列）

| 参数 | 值 | 依据 | 什么时候会翻盘 |
|---|---|---|---|
| `habitat_thermal` | 0.6 / 1.2 / 2.0 kWe | ISS 热控 8.72 kW（整站）→ 按排热量 10–15% 推算 | 拿到月面栖息地热控实测或详细设计 |
| `comms_power` | 0.15 / 0.35 / 1.0 kWe | BVAD ISS 通信 2.90 kW；LunaNet 中继星约 600 W | 拿到月面终端功率预算 |
| `isru_duty_cycle` | 0.3 / 0.6 / 0.9 | 由 10 t / 225 天反推约 62% | 拿到连续运行与维护计划 |
| `battery_low_temp` | 0.6 / 0.7 / 0.8 | 二级资料：NMC -20 ℃ 保留 60–80% | 用具体电芯数据表实测，且补 -40 ℃ |
| `launch_cost` | 1,000 / 2,720 / 10,000 USD/kg | Falcon 9 公开价 62 M ÷ 22.8 t；Starship 目标值 | 实际合同价；月面着陆成本仍未知 |
| `reactor_availability` | 0.95 | 工程惯例假设 | 任何官方可用率数据 |

## 四、对结果影响最大、数据最不确定的 5 个参数

| 排序 | 参数 | 为什么影响大 | 现在有多不确定 |
|---|---|---|---|
| 1 | `storage_hours_required`（68–117 h） | 直接决定电池质量，电池是最重一项；117 h vs 68 h 可能差一个数量级 | 站点一换就变；只有 2007 年 Clementine/雷达 DEM 结果，需 LOLA 复核 |
| 2 | `crew_power_per_person`（1.5–4.0 kWe） | 人数扫描的唯一输入；负荷翻倍，电源与质量全变 | 由 1993 年 4 人舱 10 kWe 推算，不是现代实测 |
| 3 | `illum_*`（0.71 / 0.84 / 0.95） | 与第 1 项强耦合；0.71 的选址必须配储能或核电源 | 年代早；作者自己说最优站点分析可能有高度误差 |
| 4 | `isru_water_power` / `isru_duty_cycle` | 水冰提取是月球基地存在理由；功率可能等于整个乘员负荷 | 只有一篇 2021 论文；冷阱路线差一个量级 |
| 5 | `reactor_specific_mass`（26–95 kg/kWe） | 电源质量是 1.7 t 级结果的主项 | 1992 年 SP-100 数据；现代设计与它差多少未知 |

## 五、必须复核的 3 件事（本周内）

1. Fincannon 2007 的光照数字是否被 LOLA/SOEST 后续研究推翻（找 2020 年后 NASA 极区光照报告）。
2. `15 t` 运力与 `100 kWe` 是否是同一份 RFI 的要求（是，但 LR-1 只有 20 kWe，两者并行）。
3. Falcon 9 / Starship 当前真实单价：2018 价目与 2026 涨价口径不一致，需官方价目页或合同价。

## 六、还没做的事（写清楚，避免误读）

- LTV 电池容量与充电功率：只有约束，没有数字。
- BVAD 表 3-2 是整站数值，不是月面 4 人舱实测；用它推算的部分都标了"推算"。
- 发射成本是**到 LEO**，不是到月面。月面着陆段成本无公开报价。
- `dust_accumulation` 自然速率可信，人工扰动（着陆扬尘）速率只有一个量级，清洗周期结论不稳。
- 仿真目前**没有**把 ISRU、通信、热控并入负荷计算（`sim.js` 的 load 仍是乘员 + 科研）。参数已就位，模型未改。

## 七、和原始提示词不一致的地方

- 提示词里写"100 kWe 裂变反应堆"，同时 NASA 2026-11 的真实招标是 **LR-1: 20 kWe**。
  两个都存在，但量级差 5 倍。模型必须能切 20 kWe，否则做出来的是"计划中的大堆"，不是"正在招标的堆"。
- 提示词写"南极不同位置的光照占比"，实际能拿到的是具体站点（Shackleton 边缘、A1、两址相连），
  不是连续地图。第一版用"站点预设"而不是"全球地图"。
