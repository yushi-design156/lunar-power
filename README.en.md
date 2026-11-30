# Lunar Power Base Simulator v1

**One line:** give it a power setup and a crew size; it simulates 30 days hour by hour and returns blackout hours and mass-to-land.

Not a 3D demo. A reproducible calculator: every number comes from `parameters.json` with a source URL and a confidence grade; nothing is hard-coded; 11 tests pass.

## What it answers

- How many people can a **20 kWe** fission surface power unit support? → **7 people, 1.74 t**. The 8th person costs **610 blackout hours**.
- Beyond 7? Scaling the reactor is cheaper than adding solar: **60 kWe → 22 people, 5.22 t**, while solar + battery at Shackleton supports only **6 people for 13.43 t**, which exceeds the 15 t lander limit.
- Does site selection help? → Site A1 lifts solar from 6 to 13 people; it changes **nothing** for fission (reactor mass is independent of illumination).
- Which parameter is worth nailing down first? → **reactor specific mass** (26 vs 95 kg/kWe = 6.9 t swing), not crew power per person.

## What it does not answer

- Food, medical, water recycling, fitness — power only.
- Cost, launch windows, policy, human factors. Launch cost is one of 10 unknown parameters; it is not invented.
- 3D terrain, vehicle geometry — none of it changes the numbers above.

## Run it

```bash
npm test                                  # 11 tests
node scripts/capacity.js shackleton mean   # crew-capacity table
node scripts/run_modes.js                  # three power modes
python3 scripts/build_sim.py               # rebuild docs/index.html
open docs/index.html                       # single file, fully offline
```

`docs/index.html` is a 48 KB single file with zero external requests — no CDN, no network.

## Design rules

1. **Numbers and code are separate.** All inputs live in `parameters.json`. `req()` / `typical()` throw on `null` instead of silently defaulting.
2. **Unknown means unknown.** 10 of 31 parameters are `null` with `type: "unknown"`. They are excluded from the calculation, not treated as zero.
3. **Design choices are labelled.** Site, crew size, and solar sizing convention (mean vs peak) are decisions, graded C and returned in `assumptions`.
4. **Tests are the acceptance gate.** If `npm test` fails, the version is not done.

## Status (2026-11-30)

Working: 31 sourced parameters, hourly 30-day simulation, three modes, crew sweep, one-way sensitivity, offline single-file UI, capacity boundaries under a 15 t lander limit, 11/11 tests.

Missing: radiator mass model, dust deposition rate, launch cost, English long-form writeup of every source.

## Known ways this gets overturned

- **2.5 kWe per person is grade C** (back-derived from a 1993 four-person 10 kWe module). At 4 kWe, every crew ceiling divides by 1.6.
- **Radiators are not modelled.** A 100 kWe reactor rejects ~300 kW of heat; radiators could add 2–5 t.
- **Solar is sized on mean output.** Under peak sizing the same site shows 338 blackout hours — the sizing convention matters more than the site.
- **Availability 0.95 is an assumption.** There is no long-duration lunar fission data.

Full rebuttal list: `docs/results-v0.2.md` (Chinese). Sources: `docs/sources.md`.
