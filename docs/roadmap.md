# 📅 Lunar Power Simulator v1: 30-Day Execution Roadmap

**Owner:** Yushi (Computational Designer / Hermes Agent)  
**Phase:** Moon South Pole Power Base Simulation (v1 Alpha)  
**Deadline Goal:** Dec 30, 2026  

---

## 🔹 Phase 1: 架构、参数与物理模型验证 (Day 1 - Day 7)
*目标：确定仿真底座的核心数学方程和初始数据验证。*

| Day | 任务编号 | 核心动作 | 交付标准 & 产出文件 | 状态 |
|:---:|:--------:|:---------|:--------------------|:----:|
| **1** | D1-Init | Repo Init | ✅ `schema.json`, `parameters.json` (已写) | Done |
| **2** | D2-SimCore | 写仿真核心 `src/sim.js` | ✅ 核心充放电模型、质量预算计算逻辑。物理参数硬编码隔离于 `config/`。 | Done |
| **3** | D3-Sweep | Python数据推演扫表 (Sweep) | ✅ [DONE] `data/results-v0.5.csv` (验证了Hybrid模式在Shackleton rim可稳定供电给6人)。 | Done |
| **4** | D4-Test | 编写 `sim.test.js` | 🔳 至少覆盖：`simulate()` 边界条件、`getSunArray` 逻辑。 | In Progress |
| **5** | D5-Terrain | Three.js 地形渲染管线 | 🔳 `public/js/terrain.js` + 月球南极 DEM (Low Poly Heightmap)。 | Pending |
| **6** | D6-ObjModel | 基地模块 Mesh 生成 | 🔳 反应堆 (`reactor.glb`)、太阳能阵列 (可编程面)、漫游车。 | Pending |
| **7** | D7-UIPanel | HTML/CSS 侧边控制栏 + JS 数据绑定 | 🔳 滑杆直接修改 `config/parameters.json` 的值并在 DOM 上实时显示。 | Pending |

## 🔹 Phase 2: 动态可视化、供电逻辑与交互 (Day 8 - Day 15)
*目标：让数字动起来，并让用户能“操作”基地。*

| Day | Task | Core Action | Delivery Objectives | Status |
|:---:|:----:|:-----------|:--------------------|:------:|
| **8** | D8-Logic | 仿真逻辑解耦进 `WebWorker.js` | 🔳 确保主线程 UI 帧率 > 50fps，计算在后台跑。 | Pending |
| **9** | D9-Animate | 3D 场景供电连接动画 (Pipes/Wires) | 🔳 电弧/能量流动画随仿真状态变化（停电变红）。 | Pending |
| **10**| D10-Shadow| 动态天体光照系统 (Sun/Moon orbit) | 🔳 太阳位置严格匹配 `getSunArray`，场景内光影实时响应。 | Pending |
| **11**| D11-ChokePoint | "咽喉点"可视化 & Power Atlas 映射 | 🔳 当某个组件（如太阳能电池板）效率 < 20% 时变红闪烁。 | Pending |
| **12**| D12-DataVis | ECHARTS / Three.js Graph Overlay | 🔳 悬浮在模拟器上方，显示 `SOC`、`Power Out` 随时间的曲线。 | Pending |
| **13**| D13-Sound | 环境音效 (基地白噪音/警报) | 🕯️ 极简 Web Audio API 脉冲波，停电时触发蜂鸣。 | Pending |
| **14**| D14-Fix | Day 12-13 UI Bug修复与性能调优 | 🔳 WebGL 渲染合并 (`mergeInstances`)。 | Pending |

## 🔹 Phase 3: Power Atlas API 对接 & 宇宙线重构 (Day 16 - Day 24)
*目标：打通模拟器与你的主工程（Power Atlas / 宇宙可视化）的数据结构。*

| Day | Task | Core Action | Delivery Objectives | Status |
|:---:|:----:|:-----------|:--------------------|:------:|
| **16**| D16-JSON| `exporter.js`：将模拟器参数转映射为 Schema | 🔳 输出 JSON 格式匹配你的 `Person -> Need -> Supplier` 逻辑。 | Pending |
| **17**| D17-ChainPowerAtlas | 同步数据层到 Power Atlas | 🕯️ 通过脚本自动修改本地 power-atlas 的 config 文件。 | Pending |
| **18**| D18-AstronautAI | 模拟"人"的需求变量动态生成逻辑 | 🔳 AI/AI服务需求比例滑杆 (0% - 100%)。 | Pending |
| **19**| D19-LEO | 添加地球 LEO 低轨星座通信开销 | 🕯️ 基于真实天线切换延迟模拟 `commsDownlink`。 | Pending |
| **20**| D20-EnvFix | 月尘衰减模型精确化 (Day vs Month) | 🔳 `parameters.json` 补充完整沉积函数并更新 UI。 | Pending |
| **21**| D21-StressTest | 压力测试与极端环境模拟 (Solar Flare) | 🕯️ 编写触发器模拟太阳耀斑导致太阳能瞬间归零的情况。 | Pending |
| **22**| D22-Polish | Power Atlas JSON API 最终校对 | 🔳 `diff` 比对，确保符合 v1 规范。 | Done / N/A |
| **23**| D23-MobOpti | 移动端适配与 UI 极简化处理 | 🕯️ CSS Flexbox/Grid 重写侧边栏布局。 | Pending |

## 🔹 Phase 4: 最终验收，输出与红线约束 (Day 25 - Day 31)
*目标：完成符合你要求的专业评审级 v1 Alpha 作品。*

| Day | Task | Core Action | Delivery Objectives | Status |
|:---:|:----:|:-----------|:--------------------|:------:|
| **25**| D25-Report| 生成 `docs/analysis.md` (30天物理推演报告) | 🕯️ 表格：人数对质量预算和停电的影响。 | Pending |
| **26**| D26-AssetGen | 生成视觉资产清单与站酷发布文案初稿 | 🔳 One-Pager PNG 输出。 | Pending |
| **27**| D27-Cleanup | 代码审查、冗余清理、ESLint check | ✅ `git status` 只有预期变更。 | Pending |
| **28**| D28-FinalizeHTML | `public/index.html` 终版整合 (All-in-one) | 🔳 移除所有未使用的依赖和调试日志。 | Pending |
| **29**| D27-PerfOpti | WebGL & DOM 渲染最终性能优化 | 🕯️ Chrome DevTools Lighthouse Score >= 85. | Pending |
| **30**| D30-Docs | 更新 `README.md` (运行指南、数据声明) | ✅ 完整的本地部署文档。 | Pending |
| **31**| D31-Deploy| **红线第4条约束：你手动 Push 到 yushi-design156/lunar-power** | ⚠️ **由你执行。** | Blocked |

---

## 🟦 验证标准 (Acceptance Criteria v1.0)
1. **数字可证伪**：模拟器里的每一个质量(kg)、功耗(kW)都能在 `config/sources.md` 里找到出处。
2. **物理推演正确**：电池模型严格遵循 `(S_in * eff_c - S_out) / C`，不能出现凭空发电。
3. **红线合规**：没有任何 `console.log` 泄露密钥，没有尝试写外部文件（除 logs/data），未 push 到远程。

