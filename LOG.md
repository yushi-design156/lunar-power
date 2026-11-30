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
