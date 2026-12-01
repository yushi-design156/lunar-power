/**
 * lunar-power / tests/bench.test.js
 * B6: 性能与数值连续性。node:test 写法 —— npm test 跑的是 `node --test tests/*.test.js`，
 * 这里不能 import vitest，否则整个文件在建套件阶段就崩（TypeError: reading 'config'）。
 */

import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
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

describe('B6-P1: 单次仿真耗时', () => {
  it('10 次里第 9 快 < 100 ms', () => {
    const times = [];
    for (let i = 0; i < 10; i++) {
      const start = performance.now();
      simulate(BASE());
      times.push(performance.now() - start);
    }
    times.sort((a, b) => a - b);
    assert.ok(times[8] < 100, `实测 ${times[8].toFixed(2)} ms`);
  });

  it('单次 < 50 ms', () => {
    const start = performance.now();
    simulate(BASE());
    const dt = performance.now() - start;
    assert.ok(dt < 50, `实测 ${dt.toFixed(2)} ms`);
  });
});

describe('B6-P2: 扫描预算与质量合理性', () => {
  it('sweepCrew(1, 50) 总耗时 < 5 s 且返回 50 行', () => {
    const start = performance.now();
    const result = sweepCrew(BASE(), 1, 50);
    const elapsed = performance.now() - start;
    assert.equal(result.length, 50);
    assert.ok(elapsed < 5000, `实测 ${elapsed.toFixed(0)} ms`);
  });

  it('质量全是有限正数', () => {
    const r = sweepCrew(BASE(), 1, 20);
    assert.ok(r.every((x) => Number.isFinite(x.totalMassKg)));
    assert.ok(r.every((x) => x.totalMassKg > 0));
  });

  it('人数 +1 时停电时长不出现 >10 h 的跳变（步长连续性，不是单调性）', () => {
    const r = sweepCrew(BASE(), 2, 15);
    for (let i = 1; i < r.length; i++) {
      assert.ok(r[i].blackoutHours <= r[i - 1].blackoutHours + 10,
        `${i + 1} 人 ${r[i].blackoutHours} h vs ${i} 人 ${r[i - 1].blackoutHours} h`);
    }
  });
});
