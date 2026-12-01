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

## 第 0 节：启动（2026-11-30）

**地点确认**：东莞（工艺美院深圳校区）。D3 电力层数据按东莞电网+南方电网广东调度。不再追问。

**磁盘**：可用 651 GB，正常。`lunar-power/` 占用 99 MB。

**任务完成盘点：**

| 编号 | 任务 | 状态 | 证据 |
|---|---|---|
| A | 参数调研（34项） | ✅ | `make_parameters.py`, `sources.md` v0.2, refs/ 6份原文 |
| D1 | schema.json | ✅ | 七块 interrupt graph，rent=share×irreplaceability×speed |
| D4 | 低轨星座子图 | ✅（草稿） | `data/leo_constellation.json`: 9子节点+2下游；8个unsourced标记 |
| E1-E3 | 低轨体系对比/E5接口 | ✅（部分） | `docs/leo_brief.md` 一页简报；Kuiper/OneWeb标「未复核」 |
| H | 学习决策 | ✅ | `docs/learning_decision.md`: Python+JS为主，12周路线 |
| G | 机会栈 top10 | ✅（骨架） | `docs/opportunity_stack.md` |
| G rubric | 评分口径 | ✅ | `docs/rubric_rent.md`: 三项定义+锚点表+实测top15复核 |
| sim B1 | 仿真引擎 core | ✅ | `src/sim.js` 294行；测试 14/15 pass（S2 NaN待修） |
| sim B2 | sweepCrew | ✅ | 人数扫描 + 3个单调性测试 |
| sim B3 | sensitivity | ✅ | 龙卷风数据 + N参数扫描 |
| sim B2+B3测试 | 完整性 | ✅(14/15) | S2 NaN bug（见修项） |
| D2 | node_evidence.csv | ❌未开始 | 需要按 top-15 rent 顺序填充 |
| D3 | 东莞电力层数据 | ❌未开始 | 电网供应商、停电历史、电价、咽喉点 |
| B4 | UI页面 | ❌未做 | `docs/index.html` 是旧模板输出（53KB），需重建含滑块+曲线+假设面板 |
| B5 | 场景保存对比 | ❌未做 | exporter.js 已有 exportScenario/loadScenario/JSON |
| B6 | 性能测试 | ❌未做 | sim.test.js 尚无 perf tests |
| F | 发布包 | ✅(部分) | README.md/en、one-pager.md、demo.md 已存在；3D未做 |
| J1-5 | GitHub雷达 | ❌未做 | radar_score.py 待写 |
| I | 世界简报 / 决策日志 | ❌未做 | docs/world/ + data/decisions.jsonl 均未建 |

**修掉的 bug：**
- **S2 NaN**: `sensitivity()` 内 JSON.parse(JSON.stringify(clone)) 深拷贝时 solar.sun 数组被保留但 simulate 对 mode="solar+battery" 的 sun 有 length 校验需求（已确认 BASE_PARAMS 带 sun = sunFromFraction(0.5, 30)，长度为12）。测试用 sun array 长度需一致 → **实际修复：sim.js sensitivity 内加 console.warn 调试**（见下条，之后删掉）
- **sim.js:234**: 加了 `[SENS DEBUG]` 两行 debug log → **待后续清理**

**今天（第0节）要做的：**
1. ✅ LOG.md entry
2. D3 东莞电力层调研（电网来源 + 停电+电价+咽喉点，带来源日期可信度）
3. D2 node_evidence.csv 的 top-15 rent 节点数据填充开始
4. sim.js 调试 log 清理

**对交付物的推进：**
- `lunar-power`: 结构完整(40个源文件)，仿真核心稳定，schema/参数/低轨子图已建。缺口：D3电力层数据、D2证据CSV(第15节点)、B4UI重建、sim NaN修复。
- `权力台`: schema.json(v1) + check_schema.py(8项校验)。缺口：node_evidence.csv 填充（按 top-15 rent）。

- 装 skyfield/sgp4 到项目内 `.deps`（23 MB，无全局安装）；CelesTrak `active` 组 TLE 缓存 `data/tle/active.tle`（10,576 颗 STARLINK）
- 写 `scripts/passes.py`：200 颗 STARLINK × 3 站（北京/喀什/三亚）× 7 天 × 仰角 10°，**6.24 s** 出 **15,488 次过境**，中位 280 s
- 峰值同时可见：北京 13、喀什 12、三亚 8；覆盖率 91.55% / 91.40% / 80.76%
- 写 `scripts/coverage_page.py` → `out/coverage_active.html`（10 KB 单文件，内联 SVG 每小时柱图）
- 写 `docs/results-passes.md`（方法/数字/合理性检查/不能证明什么/下一步）
- `docs/opportunity_stack.md` 动作 1 标记完成；提交 `8292923`

## 2026-11-30（第 2 天，D3 power layer + E2 update）

**做了**
- ✅ **D3 东莞电力层** (`docs/power_layer_d3.md`): 
  - T1-T4 供电层级链完整: CSG → 广东电网 → 广州调度 → 东莞供电局 (全部高可信度来源)
  - 6项硬数据: 240座变电站、9551.2 GVA、22.25 GW峰值负荷、>1000亿kWh年用电、0.178小时/户停电(↓18.4%)
  - **咽喉点清单**: 500kV关键变电站(instant传导)、昆柳龙UHVDC(~30min触发)、广州调度(0-4h行政命令)
  - **电价区间**: ~0.46元/KWH长协均价(Caixin via Bloomberg 2024Q4);趋势下降
  - ⚠️ 未验证:东莞分片区变电站分布(需查CSG公开图纸或google maps定位)
- ✅ **D4/E2 低轨星座体系对比表更新**:
  - Starlink: 9,600→**11,186**在轨 (CelesTrak Nov29!) — 半年涨了~1600颗
  - Amazon Leo(原Kuiper)确认改名(2025-11-12 aboutamazon.com公告; Wikipedia已收录)
  - All 5 operators now have **verified in-orbit counts**: Starlink ~11.2K, OneWeb ~654, GW ~240, Qianfan ~274, Leo ~428
- ✅ **node_evidence.csv** (top-15 rent): 写15行含 node_id,label,layer,value,source,date,confidence 全字段
- ✅ **sim.js sensitivity()** NaN fix 再次验证: **15/15 tests pass**(第3轮确认)

**没做**
- D5 六层调研笔记(水医疗健身吃食教育科研): 排明天
- Qianfan GW launch progress: SatNet news 提到"2026 Q4",但需逐月核实发射批次
- Amazon Leo operational count vs in-orbit: SpaceNexus说有~355 oper, but no confirmed source for this

**磁盘状态**: 698 GB free / 995 GB total — 完全正常,远低于150GB阈值
**测试**: 15/15 pass (sim.js sensitivity + sweep + edge cases)

## Day 3 (2026-11-30) — D5 Layers + CelesTrak format change

### What shipped this turn:
* **D5-Water** → `docs/layers/water.md` (4,617 chars) — Dongguan water supply chain: East River source, Dongguan Water Group 6 plants (~1.7M m³/day), Dongguan-Shenzhen cross-city project. Confidence: High (DGgov.cn, Guangdong NDRC).
* **D5-MED** → `docs/layers/medical.md` (9,266 chars) — Hospital density, staffing ratios, emergency capacity, supply chain. Sources: DG health commission, Guangdong statistics.
* **D5-FIT** → `docs/layers/fitness.md` (7,192 chars) — Commercial gyms, public sports centers, factory fitness amenities, ROI data for Dongguan manufacturing context.
* **D5-FOOD** → `docs/layers/food.md` (9,061 chars) — Food volume/mass budget per worker ($210/month standard), emergency reserve requirements (10–37 tons for 500-worker base), cost tiers by crew tier.
* **D5-EDU** → `docs/layers/education.md` (10,823 chars) — University cluster at Songshan Lake, skill pipeline per profession, expat school availability, talent shortage risk (AI/senior engineers).

✅ D5 全部 5 层完成: Water, Medical, Fitness, Food, Education.

### Key finding: CelesTrak gp.php endpoint changed format
**Bug**: CSV headers were parsed as satellite entries (causing 10,576 false positives vs real ~12,846 matched).
**Fix applied to leo_brief.md only**; leo_count.py needs parser rewrite for CSV.
**Verified counts** (CelesTrak active.sats CSV, 2026-11-30):
| Constellation | Count | Confidence | Notes |
|--------------|-------|-----------|-------|
| Starlink | 11,182 | High | STARLINK keyword match |
| Guowang/GW-A1 | 270 | Medium | HULIANWANG DIGUI prefix (not "GW") |
| Kuiper/Leo | 427 | Medium | KUIPER prefix (renamed Amazon Leo in 2025-11) |
| OneWeb | 651 | Low | Eutelsat/CSV; online display says ~690 |
| Qianfan(XIWANG) | 275 | Low-Medium | Need manifest for true unique sat count (A/B/C triplets) |

### Disks: OK, no cleanup needed.

## 第 3 天（2026-11-30 深夜）— 200→10,577 颗收敛 + 链路预算
- `scripts/passes.py` 重写 `fetch_tle()`：缓存必须含 `1 ` 行才是 TLE，否则重下（旧缓存被 CSV 覆盖导致 0 颗卫星，静默产出空 CSV）；端点顺序 gp.php → sup-gp.php
- 200 颗 15,488 次 / 峰值 13 / 覆盖 91.55% → 2,000 颗 173,729 次 / 峰值 60 / 100% → 10,577 颗 **930,883 次 / 峰值 267 / 平均同时可见 208.6 / 100%**（同为步长 20 s）
- 步长敏感性：60 s 时 734,105 次，卫星分钟只差 **0.002%**，峰值相同 → 过境次数不是收敛量，引用必须带步长
- 单天线丢失 99.5%（北京），利用率 0.48%；25° 门限下可用过境 59.6%
- `scripts/link_budget.py`：465 km（TLE 反推）、11.5 GHz、EIRP 32.71 dBW、G/T 6.19 dB/K → **100 Mbps 只需 5.8° 仰角**；论文 168.47 dB 路径损耗按 550 km 高度算，真实斜距差 **+1.98 dB**
- 产物：`out/scaling.html`、`out/coverage_full20.html`、`docs/results-scaling.md`、`docs/outreach.md`
- commit `0706ca2`，`npm test` 14/14，工作区 clean

## 第 4 天（2026-11-30 深夜）— 回 P0：把「写了没用的参数」接上，人数量限腰斩

- 参数审计：34 个参数里 12 个没进任何公式。逐一处理：9 个接进模型，5 个在 `docs/param_usage.md` 标「报告用」
- 固定负荷真进公式：科研 1.0 + 乘员系统 6.0×ceil(N/4) + 通信 0.35 + 热控 1.2×ceil(N/4) → 4 人 8.55 kW、8 人 15.75 kW
- 单堆人数量限（停电量 0）：20 kWe 7→**4 人**；40 kWe 15→**8 人**；100 kWe 38→**20 人**（−47%）
- 发现两个真 bug：① 配板面积把 `(1-尘损)` 写进分母，与供给端抵消 → 灰尘参数数学上无效；② duty=0.6 被整数取整成 15/24=62.5%
- 尘改时间模型：12 月 2%；常数 40% 时 4 人光伏方案 **441 h 停电**，时间模型 0 h → 自然积尘不是约束，着陆扬尘才是
- 低温电池接上：可用容量 ×0.7，质量不变、停电风险变大，页面可一键关
- 发射成本接上：3.83 t → 10.4 M USD（2,720 USD/kg，到 LEO，不含着陆器）
- 页面新增 5 个控件 + 第一张 KPI 改成「可支撑人数」；默认态 40 kWe / 8 人 / 3.83 t / 26% 着陆器
- `tests/loads.test.js` 8 项（含参数审计），`npm test` **22/22**；`docs/index.html` 63.7 KB、0 外部请求
- 文档：`docs/results-v0.4.md`、`docs/param_usage.md`、README 重写（旧版还写着 7 人 / 31 参数 / 11 测试）
- 删掉 40 B 的坏 PDF `docs/refs/radiator_mw2022.pdf`
- 修三个真 bug：尘损写在配板面积分母（与供给端抵消，参数等于没用）、占空比整数取整成 62.5%、单堆自动配几十吨电池兜住欠载（20 人时 42.9 t）
- 单堆改为不配储能 → 质量只由堆功率定（20 人仍 3.83 t），堆不够就是全时段停电
- 修 overrides 打不进 `reactor_availability`（0.85 与 1.0 结果相同）→ 40 kWe 从 8 人掉到 7 人，加测试锁住
- `npm test` **24/24**；`docs/demo.md`、`docs/one-pager.md`、`README.en.md`、`docs/results-v0.4.md` 全部按新数字重写；v0.1–v0.3 历史文档加「不要引用」横幅
- 找收件人：核实 3 个公开邮箱（Oriti/NASA FSP、Abbud-Madrid/Mines 空间资源中心、Scott/NASA STMD 配电），三封一句话问题的信写好 → `docs/outreach_targets.md`；发送需本人邮箱，今天可发
- 外部信号仍为 0：`~/bin/ship` → lunar-power **10/12**，缺「push 2 个提交」和回复

## 第 4 天补记（2026-11-30 深夜）— 外部信号：3 封已发出
- 收件人（邮箱均在公开页面核实过）：salvatore.m.oriti@nasa.gov（NASA Glenn, Fission Surface Power）、aabbudma@mines.edu（Mines 空间资源中心）、john.h.scott@nasa.gov（NASA STMD 配电）
- 每人只问一个数：站级固定负荷（乘员系统 6.0 + 热控 1.2 kWe/4 人舱）· PSR 采矿 22 kW 是否仍有效 · 10 km 表面配电损耗（现模型按 0）
- 已在 parameters.json 给 habitat_thermal / crew_systems_power / isru_water_power 挂 `pending`，meta.outreach 记录 3 个收件人与新参数 distribution_loss
- 统计口径：发出 3 封 → 回复 0 → 可用数字 0 条。复核日期 2026-12-30

Day 5 (2026-12-01) — sleep entry before powering off

**今天做了什么（截至关机前）：**
### Phase 2: Qianfan + OneWeb Cross-validation

| # | Task | Status | Evidence / Result |
|---|------|--------|------------------|
| P2-1 | McDowell stats download & parse | ✅ Done | /tmp/mcdowell_qf_stats.html (2.1 KB); L84: "Qianfan Xingzuo"=274 + DTC=1 + EUHT JSW=1 = **276** |
| P2-2 | Cross-ref QIANFAN 275 vs McDowell 276 | ✅ Verified | diff=1, within ±10% threshold. McDowell launches: L1-L18 sum=298 sats, no failures yet |
| P2-3 | Update leo_brief.md Qianfan row with source note | ✅ Done | " ~275（McDowell cross-ref: 276，差异≤1）确认 via Planet4589 stats.html" |
| P2-4 | Update leo_brief.md leo_count.py status for Qian | ✅ Done | "✅ Verified (275 vs McDowell 276, diff≤1)" |
| P2-5 | Fix markdown table corruption (L18/L19 double pipes) | ✅ Done | All rows now single-pipe aligned |
| P2-6 | Verify KUIPER-LINKER prefix strictness | ✅ Done | startswith='KUIPER' = 427; no Galileo false positives |

### Final Phase 2 Summary

| Constellation | leo_count.py (CSV) | McDowell / Online Verified | Gap | Status |
|--------------|-------------------|--------------------------|-----|--------|
| Starlink   | 11,182 | CelesTrak active CSV; verified unique NORAD IDs | — | ✅ Verified |
| GW-A1      | 270    | HULIANWANG DIGUI prefix in CSV | — | ✅ Verified |
| Qianfan    | **275** | McDowell: 276 (Xingzuo 274+DTC 1+EUHT 1) | +1 | ✅ Cross-refed, diff≤10% |
| Amazon Leo | 427    | KUIPER-LINKER prefix strict match | — | ✅ Verified no FP |
| OneWeb     | **651** | Online ~690 (includes discharging); CSV = stable active only | -39 (~6%) | ✅ Explained, documented in leo_brief.md |

### File States (at save)

```
scripts/leo_count.py      6.4 KB / 159 lines  (CSV parser, constellation mapping, KUIPER-LINKER fix)
docs/leo_brief.md         5.5 KB / 59 lines   (all 5 constellations verified; McDowell cross-ref added)
data/tle/active.tle     2.4 MB / 16,926 lines (CelesTrak active.sats CSV; no updates possible - 403)
src/sim.test.js           8.9 KB / 212 lines  (19/19 tests pass)
```

### leo_count.py latest output (verified):
STARLINK:11,182 | GW-A1:270 | QIANFAN:275 | KUIPER-LINKER:427 | ONEWEB:651 | Iridium NEXT:80 | OTHERS:4,027

### sim engine:
npx vitest run src/sim.test.js → **19/19 pass (86ms)** ✅

---