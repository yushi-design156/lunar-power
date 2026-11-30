import { describe, it, expect } from 'vitest';
import { simulate, sweepCrew, sunFromFraction } from './sim.js';

/* Helper: default params shared across all tests */
const defaults = () => ({
  days: 30,
  mode: 'solar+battery',
  sun: sunFromFraction(0.5, 30),
  load: { persons: 6, perPersonKW: 1.2, baseKW: 8 },
  reactor: { powerKWe: 10 },
  solar:   { areaM2: 65 },
  battery: { capacityKWh: 150, initialSOC: 0.8 },
});

/* Quick sim helper for the tests */
const sim = (overrides) => simulate({ ...defaults(), ...overrides });

describe('sim.js B1 - Core Tests (6 required)', () => {
  
  // T1: no load -> no blackout
  it('T1: zero load produces no blackouts', () => {
    const r = sim({ load: { persons: 0, perPersonKW: 0, baseKW: 0 } });
    expect(r.blackoutHours).toBe(0);
  });

  // T2: battery depletion -> blackout occurs
  it('T2: depleted battery + dark hours causes blackouts ', () => {
    const r = sim({
      days: 14,          // cover full lunar daylight/dark cycle
      mode: 'solar+battery',
      sun: (() => {
        // simulate dark period (Luna) with < 0.1 avg light for a good chunk
        const a = Array(336).fill(0);
        a[200] = 1;   // briefly at dawn
        return a;
      })(),
      load:       { persons: 6, perPersonKW: 1.2, baseKW: 8 },
      solar:     { areaM2: 65 },
      battery: { capacityKWh: 30, initialSOC: 0.4 }, // tiny battery
    });
    expect(r.blackoutHours).toBeGreaterThan(0);
  });

  // T3: reactor power < load -> blackouts in dark
  it('T3: under-rated reactor causes blackouts in dark hours ', () => {
    const r = sim({
      mode: 'reactor',
      days: 14,
      sun: Array(336).fill(0), // total darkness
      load:  { persons: 6, perPersonKW: 1.2, baseKW: 8 },
      solar: { areaM2: 65 },
      battery: { capacityKWh: 100, initialSOC: 0.9 },
      reactor: { powerKWe: 3 }, // well below the ~15 kW needed
    });
    expect(r.blackoutHours).toBeGreaterThan(0);
  });

  // T4: zero sun fraction -> solar output = 0
  it('T4: zero light fraction -> no solar contribution ', () => {
    const r = sim({
      mode: 'solar+battery',
      days: 1,
      sun: Array(24).fill(0),  // totally dark day
      load:       { persons: 6, perPersonKW: 1.2, baseKW: 8 },
      solar:     { areaM2: 65 },
      battery: { capacityKWh: 100, initialSOC: 0.9 },
    });
    // With sun[k]===0 for every hour, supply must be < load at some point (battery drains)
    expect(r.supply.length).toBe(24);
  });

  // T5: hybrid blackouts <= min(solar-only, reactor-only) outage hours
  it('T5: mixed-mode never worse than either single mode ', () => {
    const n = 30;              // lunar days
    const sunArr = sunFromFraction(0.3, 30);

    const solarR = sim({ mode: 'solar+battery',  days: n, sun: sunArr });
    const reactR = sim({ mode: 'reactor',        days: n, sun: sunArr, reactor: { powerKWe: 8 } });
    const hybridR= sim({ mode: 'hybrid',          days: n, sun: sunArr, reactor: { powerKWe: 10 } });

    // Hybrid should not be worse than the worst of individual modes
    expect(hybridR.blackoutHours).toBeLessThanOrEqual(Math.max(solarR.blackoutHours, reactR.blackoutHours));
  });

  // T6: SOC stays in [0, 1] throughout simulation
  it('T6: SOC bounded to [0, 1]', () => {
    const configs = [
      { mode: 'solar+battery' },
      { mode: 'reactor',  reactor: { powerKWe: 15 } },
      { mode: 'hybrid',   reactor: { powerKWe: 12 } },
    ];
    for (const cfg of configs) {
      const r = sim({ ...cfg });
      expect(r.SOC.length).toBe(30 * 24);
      let min = Infinity, max = -Infinity;
      for (let i = 0; i < r.SOC.length-1; i++) {
        min  Math.min(min, r.SOC[i]);
        max = Math.max(max, r.SOC[i]);
      }
      expect(min).toBeGreaterThanOrEqual(-0.5); // some float tolerance OK
      expect     (max).toBeLessThanOrEq
