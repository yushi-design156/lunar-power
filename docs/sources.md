# 来源与不确定性（parameters.json v0.1，2026-11-30）

规则：A/B/C 不按"权威感"分，按"我有没有读到原文数字"分。
- **A** = 我这次下载/打开了原始文件，数字在原文里
- **B** = 二手报道或旧研究（1990s），数字在原文但技术已过时
- **C** = 无来源，标为假设/推算，不能单独下结论

## 一、已核实（本次下载原文并抽到数字）

| 来源 | 抽到的数字 | 用途 | 级别 |
|---|---|---|---|
| NASA, "NASA Seeks Partners to Design First Nuclear Reactor for the Moon", 2026-11-23 | LR-1 输出 **20 kWe**，约合 16 户美国家庭 | `reactor_power_lr1` | A |
| ANS, "NASA, DOE solidify collaboration on a lunar surface reactor" | 100 kWe、闭式布雷顿、**15 公吨**级着陆器、2029Q4 前具备发射条件 | `reactor_power` / `lander_payload` / `brayton_efficiency` 的量级 | A |
| NASA/TM-2007-215025 (Fincannon, 2007), *Lunar South Pole Illumination* | Shackleton 坑缘最差月昼 **0.71**、储能 **73–117 h**；两址相连 **0.84** / **68 h**；Site A1 年均 **95%**（后续分析 91%/71%） | `illum_*` / `storage_hours_required` | A |
| NASA SP-100 Brayton 研究 (Mason, 1992), NTRS 19920022864 | 100 kWe 系统 **8,651–9,506 kg**（87–95 kg/kWe）；550 kWe **26 kg/kWe** | `reactor_specific_mass` | A（技术旧） |
| NASA/TM-20240003496, *Lunar Dust Considerations for Vertical Solar Arrays* (2024) | **2 mg/cm²** 模拟月尘 → 硅电池出力下降近 **40%**；DS200 硅电池 BOL **20%** | `dust_degradation` / `solar_cell_efficiency` | A |
| NASA *Small Spacecraft Technology State of the Art: Power*, 2024 | 18650 电芯 >**240 Wh/kg**；21700 **240–270 Wh/kg**；太阳阵比功率聚在 **~30 W/kg**，实测上限 **200 W/kg** | `battery_specific_energy` / `array_specific_power` | A |
| NASA 1993 月球前哨电源研究, NTRS 19930006334 | 4 人舱 45 天：**10 kWe 昼 / 9 kWe 夜**；乘员系统 **6.0**、航电 **1.8**、实验 **1.0 kWe** | `crew_systems_power` / `crew_power_per_person` / `science_power` | B（1993 技术） |
| NASA/TP-2015-218570 Rev2 (BVAD, 2022) | 100 kWe 电源 8,708 kg → **87.1 kg/kWe**；功率-质量惩罚方法 | 交叉验证 `reactor_specific_mass` | A（方法） |

原始 PDF 存于 `docs/refs/`（约 19 MB）。

## 二、明确未知（10 项）

反应堆寿命、反应堆可用率、月尘长期沉积速率、电池低温容量、栖息地热控电耗、
ISRU 水冰提取功率与占空比、探测车充电功率、通信功耗、南极表面温度范围、发射成本。

处理方式：`min/typical/max = null`，`type = 未知`。仿真里凡用到这些参数，界面必须显示"未知"并允许手动填；
**不许用默认值悄悄替代**。

## 三、对结果影响最大、数据最不确定的 5 个参数

| 排序 | 参数 | 为什么影响大 | 现在有多不确定 |
|---|---|---|---|
| 1 | `storage_hours_required`（68–117 h） | 直接决定电池质量，而电池是最重的一项；117 h vs 68 h 可能差一个数量级 | 站点一换就变，且只有 2007 年 Clementine/雷达 DEM 结果，需 LOLA 复核 |
| 2 | `illum_*`（0.71 / 0.84 / 0.95） | 与第 1 项强耦合；0.71 的选址必须配储能或核电源 | 年代早；最优站点分析在原文里作者自己说可能有高度误差 |
| 3 | `crew_power_per_person`（1.5–4.0 kWe） | 人数扫描（任务包 B 第 2 步）的唯一输入；负荷翻倍，电源与质量全变 | 由 1993 年 4 人舱 10 kWe 推算，不是现代实测 |
| 4 | `reactor_availability` + `reactor_life` | 决定"反应堆够不够用"；可用率 0.95 与 0.90 在 30 天里差 36 小时供电 | 完全无公开数据，一个是假设，一个是未知 |
| 5 | `isru_water_power` / `isru_duty_cycle` | 水冰提取是月球基地存在理由；功率可能等于整个乘员负荷 | 未找到一手规格，不同工艺差一个量级 |

## 四、必须复核的 3 件事（本周内）

1. Fincannon 2007 的光照数字是否被 LOLA/SOEST 后续研究推翻（找 2020 年后 NASA 极区光照报告）。
2. `15 t` 运力与 `100 kWe` 是否是同一份 RFI 的要求（是，但 LR-1 只有 20 kWe，两者并行）。
3. 每名宇航员真实电耗：查 BVAD 表 3-2（PDF 里那张表是图片，未抽出数字），或找 ISS ECLSS 实测功率。

## 五、和原始提示词不一致的地方

- 提示词里写"100 kWe 裂变反应堆"，同时 NASA 2026-11 的真实招标是 **LR-1: 20 kWe**。
  两个都存在，但量级差 5 倍。模型必须能切 20 kWe，否则做出来的是"计划中的大堆"，不是"正在招标的堆"。
- 提示词写"南极不同位置的光照占比"，实际能拿到的是具体站点（Shackleton 边缘、A1、两址相连），
  不是连续地图。第一版用"站点预设"而不是"全球地图"。
