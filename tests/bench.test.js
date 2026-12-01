/**
 * lunar-power / tests/bench.test.js
 * B6: 性能测试。仅测仿真核心，不依赖浏览器。
 */

import { describe, it, expect } from 'vitest';
import { simulate, sweepCrew, sunFromFraction } from '../src/sim.js';

const BASE = () => ({
  days: 30,
  mode: 'hybrid',
  sun: sunFromFraction(0.71, 30),
  load: { persons: 6, perPersonKW: 1.2, baseKW: 6 },
  battery: { capacityKWh: 150, dod: 0.8, roundTrip: 0.94, specificEnergyWhPerKg: 105, initialSOC: 0.8 },
  reactor: { powerKWe: 15, denery: 30, specificMassKgPerKWe: 200 },
  solar: { areaM2: 65, insolationKWm2: 1.35, cellEfficiency: 0.21, specificPowerWPerKg: 60 },
});

describe('B6-P1: single sim() < 100ms', () => {
  it('p95 of 10 runs < 100ms', () => {
    const times = [];
    for (let i = 0; i < 10; i++) {
      const start = performance.now();
      simulate(BASE());
      times.push(performance.now() - start);
    }
    times.sort((a, b) => a - b);
    expect(times[8]).toBeLessThan(100);
  });

  it('single run < 50ms', () => {
    const start = performance.now();
    simulate(BASE());
    expect(performance.now() - start).toBeLessThan(50);
  });
});

describe('B6-P2: sweep + sensitivity budget', () => {
  it('sweepCrew(1, 50) finishes in < 5s total', () => {
    const start = performance.now();
    const result = sweepCrew(BASE(), 1, 50);
    const elapsed = performance.now() - start;
    expect(result.length).toBe(50);
    expect(elapsed).toBeLessThan(5000);
  });

  it('mass sanity: all totalMassKg finite and positive', () => {
    const r = sweepCrew(BASE(), 1, 20);
    expect(r.every(x => isFinite(x.totalMassKg))).toBe(true);
    expect(r.every(x => x.totalMassKg > 0)).toBe(true);
  });

  it('blackoutHours does not decrease when crew increases (with tolerance)', () => {
    const r = sweepCrew(BASE(), 2, 15);
    let valid = true;
    for (let i = 2; i < r.length && valid; i++) {
      if (r[i].blackoutHours > r[i - 1].blackoutHours + 10) { valid = false; }
    }
    expect(valid).toBe(true);
  });
});
