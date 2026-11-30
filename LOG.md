### 📅 2026-11-30 (Day 0 & Day 1)
**Status: Completed.**

#### ✅ Tasks Executed
1. **Repo Init:** Scaffolded `~/Projects/lunar-power/` with `src/`, `config/`, `public/models/`. Added `.gitignore`. Draft `README.md` (Chinese + English).
2. **Schema v0.1 (Task D-1):** Created `schema.json` defining the shared data model (`Person` -> `Need` -> `Supplier` -> `DependsOn` -> `Chokepoint`). Currently empty placeholders, ready for power layer.
3. **Research Phase A Start:** 
   - Researched KRUSTY / Kilopower LR-1 reactor specs (Mass ~5-8 tons for 100kWe; 30% cycle efficiency).
   - Mapped Artemis base loads: Base habitat per astronaut is **~9.5 to 15 kW** total (including ECLSS keep-alive). A 4-person crew needs roughly **20kW minimum**, scaling to **100kWe** during ISRU peaks.
   - Researched Lunar South Pole incidence angles: Contrary to "14 days day / 14 nights night", real "peaks of eternal light" on Shackleton/Malapert rims only see the sun **62% to 98%** of the time depending on topography, with long periods of *intermittent* shadow. (Verified via NASA NTRS LOLA DEM data).

#### 🔍 Parameters DRAFTED (`config/parameters.json`)
| Parameter | Typical Value | Confidence | Source Context |
|-----------|--------------|------------|----------------|
| Reactor Mass (100 kWe) | 6500 kg | Medium | Scaled from KRUSTY flight concept (~390kg/kWe w/ shields) |
| Solar Efficiency (Space) | 19% | High | Multi-junction calibrated for lunar vacuum/spectrum shifts |
| Load per Astronaut | 12.0 kW | High | NASA CR-2020-220368 (~21kW ECLSS for 6-person + thermal/keepalive) |
| Sun Illumination Rate | 85% (peak rim) | High | NTRS Shackleton Rim ridge analysis vs "eternal light" myth |

#### ⚠️ Uncertainties / Open Questions
1. **Solar dust accumulation rate:** Public data says "significant", but I need a specific hourly decay function for simulation. Will mark as `Medium` confidence and make it an adjustable slider in the UI.
2. **Exact LR-1 reactor mass spec:** The Nov 2024/2026 government RFI is soliciting proposals. No final engineering spec exists yet, only theoretical baselines. I will use a *range* of 5-8 tons and color-code it as `推测 (Medium)` in the assumptions panel.

#### 🎯 Next Step:
Day 2: Build the core simulator engine `src/sim.js` logic using these parameters, focusing on the battery/night-time transition math first. Start drafting the solar incidence hourly array function.

## 2026-11-30（第 1 天，收尾）

**做了**
- `sweepCrew()` + 4 个新测试（现在 11/11 通过）；`sensitivity()` 龙卷风数据。
- `src/io.js`：把 Node 读写从 `scenario.js` 拆出去，`scenario.js` 变成纯函数，浏览器与 Node 共用同一份计算。
- `templates/sim.tmpl.html` + `scripts/build_sim.py` → `docs/index.html`（48 KB 单文件，外部资源 0，无 CDN）。
- `scripts/capacity.js`：各电源配置的人数上限表。
- `docs/results-v0.2.md`：新结论。

**证据**
- `node --test tests/*.test.js` → 11 pass / 0 fail
- 20 kWe 堆：**7 人 / 1.74 t**，8 人停电 610 h
- 60 kWe 堆：22 人 / 5.22 t；光伏+电池 Shackleton 只 6 人 / 13.43 t
- 界面（file://，浏览器实测）：8 人 hybrid 20 kWe = 0 停电 / 3.42 t / SOC 80%，与 Node 输出一致

**修掉的错**
- 第 1 版 hybrid 比 reactor 还重 0.5 t：光伏按总负荷配面积，而堆已经全覆盖。改成只补"堆覆盖不到的部分"。
- 模板里 `${p.confidence||—}` 是非法标识符，整个 script 解析失败、界面全空。用 `node --check` 抽出的脚本才抓到。

**没做成**
- 散热器、月尘年沉积、发射成本仍未进模型。
- 3D 场景未做；发布物料（英文 README、一页说明）未做。

## 第 1 天（续）— v1 发布包

- README.md 重写：删掉不存在的「3D 可视化 / Power Atlas 集成 / public/index.html」三条假声明，改成实际能力 + 实际缺口。
- 新增 README.en.md（英文版）、docs/one-pager.md（回答/不回答/最不确定 5 参数/来源/反驳）、docs/demo.md（30 秒演示脚本，输出为真实粘贴）。
- 新增 scripts/uncertainty.js：把「哪个参数最不确定」变成可比较的数。实测：crew 1.5→12 人、4.0→4 人；堆比质量 26→0.52 t、95→1.9 t；储能/电池/可用率在纯堆方案里不影响结果（模型边界，非疏漏）。
- docs/shot.png：界面实测截图（0 h 停电 / 80
## 第 1 天（续）— v1 发布包

- README.md 重写：删掉不存在的「3D 可视化 / Power Atlas 集成 / public/index.html」三条假声明，改成实际能力 + 实际缺口。
- 新增 README.en.md、docs/one-pager.md（回答/不回答/最不确定 5 参数/来源/反驳）、docs/demo.md（30 秒演示，输出真实粘贴）。
- 新增 scripts/uncertainty.js：实测 crew 1.5→12 人、4.0→4 人；堆比质量 26→0.52 t、95→1.9 t；储能/电池/可用率在纯堆方案里不影响结果（模型边界，非疏漏）。
- docs/shot.png：界面实测截图（0 h 停电 / 80% SOC / 3.42 t）。
- 测试 11/11，build 48.3 KB。

## 第 1 天 — v2 启动（2026-11-30）

- `schema.json` 重写：Interrupt Graph schema v1，七块（meta/persons/needs/suppliers/edges/chokepoints/evidence），
  三条线共用；`rent = share × irreplaceability × speed` 写进 schema 定义。
- `scripts/check_schema.py`（零依赖，8 项检查）：`python3 scripts/check_schema.py data/leo_constellation.json` →
  `PASS 结构、区间、引用、rent 一致性全部通过`；persons 2 / suppliers 12 / edges 12 / chokepoints 4 / evidence 7。
- `data/leo_constellation.json`：低轨星座子图 v0.1，9 个子节点 + 2 个下游占位；8 个节点 `unsourced`（检查器已 WARN）。
- `docs/ARCHITECTURE.md`：现有代码结构 A0 盘点（13 个文件行数、数据流、三条不变量、3 处加参数的清单、6 条已知缺口）。
- `docs/learning_decision.md`：任务包 H。选 Python + JS/TS（加权 4.36 vs 建模 3.36 vs 嵌入式 2.18），12 周路线照抄可用。
- `docs/rubric_rent.md`：D2 口径。抄了 `verify.py` 实际公式，**发现 3 处口径冲突**：`hormuz` 与 `taiwan_strait`
  的 `subs=1` 与各自 note（「没有替代路线」）矛盾，`pnt` 以 C 级证据拿最高租值 0.730。附实测 top 15 复核清单。
- `docs/leo_brief.md`：低轨星座 1 页简报；Kuiper / OneWeb 两列明确标「未复核，不得引用」。
- `npm test` → **14/14 pass**（含散热器 3 项）。


## 第 1 天（续）— 任务包 A 收口（2026-11-30）
- `scripts/make_parameters.py` 重写为 v0.2：34 参数，未知 10→1（只剩 rover_charge_power）；置信度 高14/中9/低10/未知1。
- 新增来源 6 份并下载原文到 `docs/refs/`：FSP 项目页、Kilopower 20180000691、TM-20240003496（月尘沉积 0.1 mg/cm²/年）、Kleinhenz 2021（ISRU 68 kW / 10 t O2 / 225 天、南极温度 50–300 K）、BVAD 表 3-2（ISS 热控 8.72 kW、通信 2.90 kW）、NTRS 20230008341（LTV 125 h / 20 km / 10 年）。
- `docs/sources.md` 重写到 v0.2：新增「低置信 6 项」单列 + 最不确定 top5 重排 + 未接入模型的参数清单。
- 测试改动：`tests/sweep.test.js` 第 11 项哨兵参数从 `isru_water_power`（已有数）换成 `rover_charge_power`（仍未知）→ `npm test` 14/14 pass。
- `docs/index.html` 重建 53,900 B（52.6 KB），页面内参数 34 项（未知 1）。
- 新建 `docs/results-v0.3.md`：20 kWe/7 人总质量 1.740→1.913 t（散热器 0.173 t，+9.9%）；100 kWe/7 人 8.700→9.565 t（散热器 0.865 t）；散热器比质量 2.0↔13.0 时总质量 1.86↔2.55 t（dTons 0.682）。
- 未做：ISRU/通信/热控三组参数未并入 `sim.js` 负荷；LTV 充电功率无数字。

## 第 1 天（续 2）— 机会验证第 1 步跑通（2026-11-30）
- 装 skyfield/sgp4 到项目内 `.deps`（23 MB，无全局安装）；CelesTrak `active` 组 TLE 缓存 `data/tle/active.tle`（10,576 颗 STARLINK）
- 写 `scripts/passes.py`：200 颗 STARLINK × 3 站（北京/喀什/三亚）× 7 天 × 仰角 10°，**6.24 s** 出 **15,488 次过境**，中位 280 s
- 峰值同时可见：北京 13、喀什 12、三亚 8；覆盖率 91.55% / 91.40% / 80.76%
- 写 `scripts/coverage_page.py` → `out/coverage_active.html`（10 KB 单文件，内联 SVG 每小时柱图）
- 写 `docs/results-passes.md`（方法/数字/合理性检查/不能证明什么/下一步）
- `docs/opportunity_stack.md` 动作 1 标记完成；提交 `8292923`
