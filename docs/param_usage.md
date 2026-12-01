# 47 个参数的去向（v0.4 + 3D 外形尺寸）

一个参数进了 `parameters.json`，就必须有人用它；没人用的要在这里写清楚「只用于报告」，
否则页面上会出现「参数 47 项」但模型只吃 34 项的假象。`tests/loads.test.js` 第 9 项会检查这张表。

判定口径：
- **模型**：被 `src/*.js` 或页面模板读进公式，改它数字会变。
- **报告用**：只出现在文档/页面文字里做交叉校验或说明，不进公式。

| 参数 | 用在哪 | 类型 |
|---|---|---|
| `solar_insolation` | 光伏峰值 = 面积 × 效率 × 光照（`scenario.js` sizing） | 模型 |
| `reactor_power` | 反应堆默认功率（页面滑块初值） | 模型 |
| `reactor_power_lr1` | 只作文档基准：NASA LR-1 = 20 kWe，对照用户可选的 20–100 kWe | 报告用 |
| `reactor_specific_mass` | 质量 = 功率 × 87 kg/kWe（`massBreakdown`） | 模型 |
| `reactor_life` | 只用于「10 年寿命 / 换堆次数」说明；不改变单次任务质量 | 报告用 |
| `reactor_availability` | 供电 = 额定 × 0.95 derate | 模型 |
| `brayton_efficiency` | 只作交叉校验：0.28 效率 → 堆热/电 = 2.57，与 A 级 3.10 差 17%；散热器质量仍用 `reactor_heat_ratio` | 报告用 |
| `reactor_heat_ratio` | 散热器排热量 = 电功率 × 3.10 kWt/kWe | 模型 |
| `radiator_specific_mass` | 散热器质量 = 排热量 × 2.79 kg/kWt | 模型 |
| `solar_cell_efficiency` | 光伏峰值 | 模型 |
| `array_specific_power` | 光伏质量 = 峰值 / 比功率 | 模型 |
| `dust_degradation` | 只在 `dustModel:'fixed'` 时用，复现 v0.3 的 40% 常数损失 | 模型 |
| `dust_accumulation` | 时间模型：损失 = 沉积率 × 月数/12 × 每 mg 损失 | 模型 |
| `dust_loss_per_mg` | 同上 | 模型 |
| `battery_specific_energy` | 电池包质量 = 容量 / 比能量 | 模型 |
| `battery_pack_overhead` | 电池包质量 × (1 + 1.15) | 模型 |
| `battery_roundtrip` | 充放各一半损失（`sqrt(rt)`） | 模型 |
| `battery_dod` | 可用容量 = 铭牌 × DoD | 模型 |
| `battery_low_temp` | 可用容量再乘 0.7（月夜低温容量保持率）；页面可关 | 模型 |
| `crew_systems_power` | 固定负荷，每 4 人舱 6.0 kWe × ceil(人数/4) | 模型 |
| `crew_power_per_person` | 负荷 = 人数 × 2.5 kWe | 模型 |
| `habitat_thermal` | 固定负荷，每 4 人舱 1.2 kWe × ceil(人数/4) | 模型 |
| `isru_water_power` | ISRU 滑块上限与 22/68 kW 预设 | 模型 |
| `isru_duty_cycle` | ISRU 净负荷 = 功率 × 0.6 | 模型 |
| `rover_charge_power` | 未知；月球车充电未建模，参数保留为空 | 报告用 |
| `comms_power` | 固定负荷 0.35 kWe（整站，不随人数变） | 模型 |
| `science_power` | 固定负荷 1.0 kWe | 模型 |
| `illum_shackleton` | 站点光照占比（Shackleton 最差月昼 0.71） | 模型 |
| `illum_linked` | 两址相连光照占比 | 模型 |
| `illum_best_site` | Site A1 光照占比 | 模型 |
| `storage_hours_required` | 电池容量 = 负荷 × 储能小时 / DoD | 模型 |
| `surface_temp_range` | 只用于散热器选型说明（受照坡面 100–300 K、设计点 152 K）；不改变 kg 数 | 报告用 |
| `lander_payload` | 质量条与着陆器占比（15 t） | 模型 |
| `launch_cost` | 发射成本 = 总质量 × 2,720 USD/kg（到 LEO，不含着陆器） | 模型 |

## v0.4 两处口径修正

1. **固定负荷**：v0.3 的 `baseKW` 只有科研 1.0 kWe，乘员系统、通信、热控三个参数写了却没进公式。
   v0.4 按「每 4 人舱」分舱累加：4 人 = 8.55 kWe，8 人 = 15.75 kWe，30 人 = 58.95 kWe。
   后果：20 kWe 单堆满功率可支撑人数从 7 人降到 **4 人**，100 kWe 从 38 人降到 **20 人**（两列同一套代码、同一份参数实测，唯一差别是 `overhead` 开关）。
2. **月尘**：v0.3 把「2 mg/cm² 沉积 → 出力降 40%」当每年轻失常数；
   自然沉积只有 0.1 mg/cm²/年，等于把 20 年的尘压到第一年，光伏面积被高估。
   v0.4 改为时间模型（12 个月 = 2%），`dustModel:'fixed'` 可回退对照。

## 仍然没有数字的

`rover_charge_power`：LTV 只有「125 h / 20 km / 10 年」，没有充电功率原文，继续留空。
不编一个数填进去。
| `habitat_diameter` | 3D 场景外形：栖息舱直径（m），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
| `habitat_height` | 3D 场景外形：栖息舱高度（m），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
| `lander_diameter` | 3D 场景外形：着陆器直径（m），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
| `lander_height` | 3D 场景外形：着陆器高度（m），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
| `radiator_panel_length` | 3D 场景外形：散热板单面板长（m），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
| `radiator_panel_width` | 3D 场景外形：散热板单面板宽（m），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
| `reactor_core_diameter` | 3D 场景外形：反应堆核心直径（m），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
| `rover_height` | 3D 场景外形：探测车高度（m），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
| `rover_length` | 3D 场景外形：探测车长度（m），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
| `rover_width` | 3D 场景外形：探测车宽度（m），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
| `solar_array_panel_length` | 3D 场景外形：太阳能板单面板长（m），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
| `solar_array_panel_width` | 3D 场景外形：太阳能板单面板宽（m），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
| `sun_angle_shackleton` | 3D 场景外形：Shackleton坑缘年均太阳天顶角（度），渲染几何，改它只改画面尺寸，不影响功率/质量/成本 | 渲染用 |
