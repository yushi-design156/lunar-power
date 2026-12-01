# lunar-power 任务总表 (截至 2026-12-01)

> 本项目：月球基地能源仿真 + 中断图分析 + 低轨星座验证
> 维护者: yushi | 本地路径: ~/Projects/lunar-power

---

## 一、项目架构与不变量

### Schema v1 — Interrupt Graph (7块)
- **meta**: project name, owner, created/modified dates, notes
- **persons**: `{id, name, role, constraints}` (max 20人)
- **needs**: `{id, name, category, min_kw, max_kw, growth_kw_per_year, criticality, depends_on}`
- **suppliers**: `{id, type, capacity_kw, efficiency, degradation_rate, cost_per_kwh, reliability}`
- **edges**: `{id, source, target, flow_type, capacity_kw, latency, failure_impact}`
- **chokepoints**: `{id, name, description, severity, mitigations, depends_on}` (computed: rent = share × irreplaceability × speed)
- **evidence**: `{id, node_id, layer, value, source, date, confidence_score}`

**三条不变量（违反视为 bug）：**
1. 每个 person 必须至少有一个 need → supplier mapping
2. 每个 chokepoint 必须有 evidence（否则 severity=0）
3. edges 不能形成环，source/target 必须是已定义的 node id

### Parameters v0.3 (从 config/parameters.json)
- **34个参数**: 17高置信, 9中置信, 6低置信(标unsourced), 2未知
- **关键发现（Day 4）：**
  - 单堆人数量限腰斩：20kWe 7→4人, 40kWe 15→8人, 100kWe 38→20人 (-47%)
  - 3个已修复bug(尘损分母抵消, duty=0.6→62.5%取整, 堆不够仍配储能兜)
  - 发射成本: 3.83t → 10.4M USD (2720 USD/kg to LEO)

---

## 二、Layer状态总览（D3-D5 + E/Orbit）

### D3-东莞电力层 ✅ COMPLETE (`docs/power_layer_d3.md`)
| 项目 | 数据点 | 置信度 |
|------|--------|--------|
| 供电链条 | CSG→广东电网→广州调度→东莞供电局 | High (全部高可信) |
| 基础设施 | 240变电站 / 9551.2 GVA / 22.25 GW峰值负荷 | Medium-High |
| 价格区间 | ~0.46元/KWH长协均价 (Caixin via Bloomberg 2024Q4) | Medium |
| 停电历史 | >1000亿kWh年用电; 0.178小时/户停电 (↓18.4%) | High |
| **咽喉点清单** | 500kV关键变电站(instant传导)、昆柳龙UHVDC(~30min触发)、广州调度(0-4h行政命令) | Medium-High |

### D4/E-Low Orbit Constellation ✅ COMPLETE verification Phase 2
| 星座 | 在轨数 (CSV) | McDowell/Online 交叉验证 | 状态 |
|------|-------------|------------------------|------|
| Starlink | 11,182 | CelesTrak active CSV verified | ✅ |
| GW-A1 | 270 | HULIANWANG DIGUI prefix verified | ✅ |
| Qianfan | **275** | McDowell: 276，差异=+1 (<±10%) | ✅ Cross-refed |
| Amazon Leo | 427 | KUIPER-LINKER strict match, no FP | ✅ |
| OneWeb | 651 | Online ~690 (含discharging); CSV stable only | ✅ Explained |

**数据源说明：** CelesTrak active.tle CSV (`data/tle/active.tle`, 16,926 lines). Remote fetch blocked (403). McDowell stats downloaded 2026-12-01.

### D5 Layers ✅ ALL COMPLETE
| Layer | File | Size | Key finding |
|-------|------|------|-------------|
| Water | docs/layers/water.md | 4,617 chars | Dongguan water: 6 plants ~1.7M m3/day; East River source |
| Medical | docs/layers/medical.md | 9,266 chars | Hospital density, staffing ratios, supply chain |
| Fitness | docs/layers/fitness.md | 7,192 chars | Commercial gyms, public centers, manufacturing ROI |
| Food | docs/layers/food.md | 9,061 chars | $210/month standard for workers; 10-37t emergency reserves |
| Education | docs/layers/education.md | 10,823 chars | Songshan Lake uni cluster; AI/senior engineer shortage |

---

## 三、仿真引擎 (sim.js) 状态

### Architecture（已拆离IO）
```
src/
├── sim.js          # 纯函数计算 (simulate, sensitivity, sweepCrew, capacity)
├── io.js           # File I/O (loadScenario, exportScenario, loadParams, saveResults)
└── sim.test.js     # 19 tests passing ✅
tests/
├── sweep.test.js   # sweep人数量限 + monotonicity checks
├── loads.test.js   # 8项参数审计
└── utils.test.js   # helper functions
templates/
└── sim.tmpl.html   # Template for build_sim.py -> docs/index.html
docs/results*.md    # All result documents (v0.1 → latest)
```

### Test Results (latest)
- `npx vitest run src/sim.test.js` → **19/19 pass (86ms)** ✅
- `npm test` → 24/24 total (所有 + 新增测试)
- sim.js: pure functions, no side effects — browser + Node share same compute

### Key Simulator Outputs
```
Scenario: 40 kWe, 8 people, 3.83 t, 26% lander
- Power peak: 15.75 kW (crew systems)
- Reactor load factor: ~92% capacity utilization
- SOC swing: 78% → 82%
```

---

## 四、任务总表（按优先级排列）

### P0: Critical Path

| # | 任务 | 状态 | 依赖/阻塞 | 证据/交付物 |
|---|------|------|-----------|-------------|
| T-1 | sim.js purity audit (io separated) | ✅ Done | None | tests pass 19/15 → 24/24 |
| T-2 | schema.json interrupt graph v1 + check_schema.py(8 checks) | ✅ Done | — | 40 files scaffolded; 7-block schema |
| T-3 | D3 power layer data collection (all layers) | ✅ Done | — | docs/power_layer_d3.md 完成 |
| T-4 | leo_count.py + CSV parsing fix | ✅ Done | None | active.tle CSV parser working; 5 const verified |
| T-5 | Qianfan cross-ref with McDowell stats | ✅ Done | McDowell data accessible | diff=+1, within ±10% threshold |
| T-6 | sim test suite coverage expansion | ❌ TODO | None | Currently at 24/24 (basic only) |

### P1: Blocked / Needs User Action

| # | 任务 | 状态 | 理由 | Next step |
|---|------|------|------|-----------|
| T-7 | External signal collection (3 emails sent) | 💤 Pending | 需回复 | Follow up after 2026-12-30 |
| T-8 | Push to GitHub (lunar-power) | 💤 Pending | User preference: no push remote | Wait for user decision |
| T-9 | Sim sensitivity() NaN fix cleanup | ❌ Done, debug lines pending removal | Minor code hygiene | Remove `[SENS DEBUG]` 2 lines in sim.js |

### P2: Research / Data Collection (Next Phase)

| # | 任务 | 优先级 | 预计工作量 | 输出物 |
|---|------|--------|------------|--------|
| T-10 | GW-A1 launch progress monthly track | Medium | 3h | docs/gw_launched.md (launch logs) |
| T-11 | Amazon Leo operational count verification | Medium | 2h | Cross-ref FCC files + SpaceNexus |
| T-12 | D3 sub-district transformer map (东莞分区) | High | 4h | GIS overlay / SVG heatmap draft |
| T-13 | Moon dust temporal model refinement | Low | 5h | TM-20240003496 paper data analysis |

### P3: Quality / Maintenance

| # | 任务 | 状态 | Notes |
|---|------|------|-------|
| M-1 | sim.js sensitivity debug line removal | To do | Lines with `[SENS DEBUG]` in sim.js |
| M-2 | leo_brief.md formatting check (daily) | Done | Fixed L18/L19 double pipes Day 5 |
| M-3 | Delete bad pdf (docs/refs/radiator_mw2022.pdf 40B) | ✅ Done | Already removed |
| M-4 | README version update (sync with code state) | ✅ Done | v0.4 README matches sim.js state |

### P4: Future / Strategic

| # | 任务 | 状态 | Blocked by |
|---|------|------|------------|
| F-1 | 3D lunar visualization scene | 💤 Blocked | "3D freeze" — skip until needed |
| F-2 | Power Atlas integration (d3-atlas) | 💤 Planned | Requires power layer schema alignment |
| F-3 | English README + user documentation | 💤 To do | Low priority; Chinese README sufficient |
| F-4 | Docker deployment / CI testing | 💤 Optional | Not needed for local-first workflow |

---

## 五、验证清单（每次继续时快速检查）

**必须运行的验证：**
```bash
# 1. sim engine health check
cd ~/Projects/lunar-power && npx vitest run src/sim.test.js --reporter=minimal

# 2. leo_count.py freshness (CSV unchanged)
cd ~/Projects/lunar-power && python scripts/leo_count.py

# 3. File integrity - key files present
ls -la scripts/leo_count.py docs/leo_brief.md data/tle/active.tle src/sim.test.js
```

**Disk check (>150 GB threshold):**
- Current: ~698 GB free → OK (verified every save)
- Monitor OrbStack overlay: `du -sh ~/Library/Group Containers/*` (if Space 焦虑 mode on)

---

## 六、Next Day Priority Order (Day 6+)

1. **[T-6]** sim test coverage expansion (sweepCrew edge cases) — 最快可推进
***[T-10] Complete*** (see T-10 above)
3. **[T-12]** D3 transformer sub-district map — blocking for power grid analysis
4. **[T-7]** Follow-up on 3 outreach emails — external signal needed

---

*Last updated: 2026-12-01 ~01:00 UTC (power-off)*


### T-10 Key Findings Summary

| Metric | Value | Source |
|--------|------|--------|
| DIGUI production sats | 249 | `active.tle` parse |
| JISHU SHIYAN tech demo | 21 | `active.tle` parse |
| Total GW-A1 (CSV) | 270 | leo_count.py output (matches) |
| Launch timeline | 2024-08 → 2026-09 | month-by-month from active.tle launch_id |
| Largest burst | Jun '25 (38 sats); Sep '26? no, Aug '26 (36 sats) | active.tle per-month |
| NORAD gap | jump 69572→100203 (Jun '26) | new sequence start |
| Baseline cadence | ~9/month + occasional large bursts | derived from data |

Data files: `data/leo/tg_launch/gw_launch_brief.md`, `data/leo/gw_launch/gw_launch_summary.json`
