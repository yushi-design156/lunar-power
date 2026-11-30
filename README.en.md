# Lunar Power Base Simulator v1.0 (model v0.4)

**One line:** give it a power setup and a crew size; it simulates 30 days hour by hour and returns blackout hours, mass to land, and launch cost.

Not a 3D demo. A reproducible calculator: every number comes from `parameters.json` with a source URL and a confidence grade, nothing is hard-coded, 24 tests pass, and the page can be reproduced from the command line.

![UI](docs/shot.png)

## What it answers (measured, v0.4)

- How many people can a **20 kWe** fission surface power unit support? → **4 people, 1.91 t, 5.2 M USD**. The 5th person blacks out the whole 30 days.
- To support 8? → **40 kWe, 3.83 t, 10.4 M USD**. A 20 kWe + solar hybrid needs **15.95 t** for the same 8 — over the 15 t lander.
- What does ISRU oxygen cost you? → a 100 kWe base drops from **20 to 4 people** (68 kW × 0.6 duty ≈ 40.8 kW average).
- Does lunar dust kill solar? → natural deposition (0.1 mg/cm²/yr) is **2 % per year, not a design driver**; the constant "2 mg/cm² → 40 %" assumption blacks out a 4-person PV base for **441 h per month**.
- Which parameter is worth nailing down first? → **crew power per person** (1.5–4 kWe swings the crew ceiling from 10 to 5 at 40 kWe), then **reactor specific mass** (26–95 kg/kWe = 1.39 t vs 4.15 t).
- Does site selection help? → for fission, no: reactor mass is independent of illumination. For PV, sizing convention matters more than the site.

## What it does not answer

- Food, medical, water recycling, fitness — power only.
- Lander and descent stage cost. `launch_cost` is **to LEO only** (2,720 USD/kg), stated on the page.
- 3D terrain, vehicle geometry — none of it changes the numbers above.

## Run it

```bash
npm test                                    # 24 tests: loads, dust, cold battery, cost, param audit
node scripts/capacity.js shackleton mean    # crew ceiling per power option (0 blackout, ≤15 t)
node scripts/uncertainty.js shackleton 40    # one-at-a-time parameter swings
node scripts/run_modes.js                   # three power modes side by side
python3 scripts/build_sim.py                # rebuild docs/index.html
open docs/index.html                        # single file, fully offline
```

`docs/index.html` is a 64 KB single file with **zero external requests** — no CDN, no network. Source URLs appear as text only.

## What the UI lets you break

| Control | Effect | Why it is a control, not a constant |
|---|---|---|
| Power mode | PV + battery / fission / hybrid | three real architectures with different costs |
| Reactor 20–100 kWe | sets mass and crew order of magnitude | LR-1 20 kWe and FSP 40 kWe are real proposals |
| Crew 0–40 | load = crew × 2.5 kWe | crew power is grade C, so it must be dialable |
| ISRU 0/22/68 kW | oxygen plant load (× 0.6 duty) | 22 = PSR mining, 68 = full PTMSS |
| Station overhead on/off | science 1.0 + crew systems 6.0/module + comms 0.35 + thermal 1.2/module | turning it off reproduces the v0.3 baseline |
| Months 1–120 | dust time model | natural deposition vs single landing plume differ 20× |
| Cold battery on/off | usable capacity × 0.7 | secondary source, low confidence, must be switchable |

The first KPI is **sustainable crew**: the largest crew with zero blackout at the current power setup. Mass does not change with crew size — mass is set by the reactor — so the crew ceiling is the real answer.

## Layout

```
parameters.json          34 parameters: min/typical/max, unit, source URL, confidence, type
src/sim.js               hourly supply/load/SOC/blackout; dutyFraction across hour boundaries
src/scenario.js          buildScenario / sensitivity / SITES / load and dust models
src/io.js                Node-only read/write layer (not shipped to the browser)
templates/sim.tmpl.html  UI template
scripts/build_sim.py     inlines JSON + JS into one HTML file
scripts/capacity.js      crew ceiling per power option
docs/index.html          build output (64 KB, offline)
docs/results-v0.4.md     current results: crew ceilings, ISRU cost, dust, cold battery
docs/param_usage.md      all 34 parameters: in-model vs report-only
docs/sources.md          A/B/C grading and verified sources
tests/                   24 tests including a parameter audit
```

## Design rules

1. **Numbers and code are separate.** All inputs live in `parameters.json`. `req()` / `typical()` throw on `null` instead of silently defaulting.
2. **Unknown means unknown.** Exactly one parameter is `null` (`rover_charge_power`). It is shown as "unknown" and excluded from the calculation, never treated as zero.
3. **Every parameter must be used.** `docs/param_usage.md` marks each one "in model" or "report only", and `tests/loads.test.js` fails if one is neither.
4. **Design choices are labelled.** Site, crew size, solar sizing convention (mean vs peak), and "single reactor carries no battery" are decisions, graded C and returned in `assumptions`.
5. **The page must prove itself.** The reproduce command in the UI carries every option, so a reader can paste it into a terminal and get the same number.
6. **Tests are the acceptance gate.** If `npm test` fails, the version is not done.

## Status (2026-11-30)

Done: 34 sourced parameters, hourly 30-day simulation, three modes, crew sweep, one-way sensitivity,
radiator mass model, station overhead split by 4-person module, dust time model, cold-battery derate,
launch cost, offline single-file UI (64 KB), 24/24 tests.

Missing: English long-form writeup of every source; rover charge power (no primary source found).

## Known ways this gets overturned

- **2.5 kWe per person is grade C** (back-derived from a 1993 four-person, 10 kWe module). At 4 kWe, the 40 kWe ceiling drops from 8 to 5 people.
- **Habitat thermal 1.2 kWe per module is a derivation.** The source is an ISS station-wide 8.72 kW, split at 10–15 %.
- **Overhead is a step function** (one jump per 4 people); real loads are continuous, so 4/8/12-person boundaries under-count by 1–2 kW.
- **Availability 0.95 is an assumption** — there is no long-duration lunar fission data, and a single reactor carries no battery, so a reactor trip is a total blackout.
- **Solar is sized on mean output.** Peak sizing blacks out the same site — the sizing convention matters more than the site.
- **Dust model is a linear extrapolation** from a single measured point (2 mg/cm²).

Full rebuttal list: `docs/results-v0.4.md` (Chinese). Sources: `docs/sources.md`.
