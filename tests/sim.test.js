import test from 'node:test';
import assert from 'node:assert/strict';
import { simulate, sunFromFraction, solarPeakKW } from '../src/sim.js';

const DAYS = 30;
const HOURS = DAYS * 24;

/** 测试用基线。测试里的数字是"实验条件"，不是模型里的物理常数。 */
function base(over = {}) {
  return {
    days: DAYS,
    mode: 'solar+battery',
    sun: new Array(HOURS).fill(1),
    load: { persons: 4, perPersonKW: 2.5, baseKW: 0 },
    reactor: { powerKWe: 100, specificMassKgPerKWe: 87, derate: 1 },
    solar: {
      areaM2: 400,
      cellEfficiency: 0.28,
      insolationKWm2: 1.36,
      dustLoss: 0.4,
      specificPowerWPerKg: 30,
    },
    battery: {
      capacityKWh: 2000,
      roundTrip: 0.9,
      dod: 0.8,
      specificEnergyWhPerKg: 240,
      packOverhead: 0.3,
      initialSOC: 1,
    },
    ...over,
  };
}

test('1. 无负荷时不停电', () => {
  const p = base({ load: { persons: 0, perPersonKW: 0, baseKW: 0 } });
  p.sun = new Array(HOURS).fill(0);          // 连太阳都没有
  const r = simulate(p);
  assert.equal(r.blackoutHours, 0);
  assert.equal(r.unmetEnergyKWh, 0);
});

test('2. 电池耗尽后会停电', () => {
  const p = base({
    sun: new Array(HOURS).fill(0),
    load: { persons: 1, perPersonKW: 1, baseKW: 0 },   // 1 kW × 720 h
    battery: { capacityKWh: 2, roundTrip: 1, dod: 1, specificEnergyWhPerKg: 240, packOverhead: 0, initialSOC: 1 },
  });
  const r = simulate(p);
  assert.ok(r.blackoutHours > 0, '2 kWh 撑不住 720 小时');
  assert.ok(r.unmetEnergyKWh > 0);
  assert.equal(r.minSOC, 0);
});

test('3. 反应堆功率低于负荷时会停电', () => {
  const p = base({
    mode: 'reactor',
    reactor: { powerKWe: 1, specificMassKgPerKWe: 87, derate: 1 },
    load: { persons: 4, perPersonKW: 5, baseKW: 0 },   // 20 kW 负荷 vs 1 kW 堆
    battery: { capacityKWh: 0, roundTrip: 0.9, dod: 1, specificEnergyWhPerKg: 240, packOverhead: 0, initialSOC: 1 },
  });
  const r = simulate(p);
  assert.equal(r.blackoutHours, HOURS);
});

test('4. 光照占比为 0 时太阳能出力为 0', () => {
  const p = base({ sun: new Array(HOURS).fill(0) });
  const r = simulate(p);
  assert.ok(r.supply.every((v) => v === 0), '太阳不亮时 supply 必须全 0');
  assert.ok(solarPeakKW(p.solar) > 0, '峰值功率本身不为 0，只是没有光');
  const full = simulate(base({ sun: new Array(HOURS).fill(1) }));
  assert.ok(full.supply.every((v) => v > 0));
});

test('5. 混合方案的停电小时数不大于任一单独方案', () => {
  const sun = sunFromFraction(0.71, DAYS);   // Fincannon 2007 最差月昼
  const solarOnly = simulate(base({ mode: 'solar+battery', sun }));
  const reactorOnly = simulate(base({ mode: 'reactor', sun }));
  const hybrid = simulate(base({ mode: 'hybrid', sun }));

  assert.ok(
    hybrid.blackoutHours <= Math.min(solarOnly.blackoutHours, reactorOnly.blackoutHours),
    `hybrid=${hybrid.blackoutHours} solar=${solarOnly.blackoutHours} reactor=${reactorOnly.blackoutHours}`,
  );
  assert.ok(hybrid.totalMassKg > solarOnly.totalMassKg, '混合方案更重，这是真实代价');
});

test('6. SOC 始终在 0 到 1 之间', () => {
  const sun = sunFromFraction(0.84, DAYS);
  for (const mode of ['solar+battery', 'reactor', 'hybrid']) {
    const r = simulate(base({ mode, sun }));
    assert.equal(r.batterySOC.length, HOURS);
    for (const v of r.batterySOC) {
      assert.ok(v >= 0 && v <= 1, `SOC 越界: ${v} (mode=${mode})`);
    }
  }
});

test('7. 从 parameters.json 读参数能跑通（不写死数字的冒烟测试）', async () => {
  const { loadParameters } = await import('../src/scenario.js');
  const { params, top } = await loadParameters();
  assert.ok(top.length >= 5, '至少 5 个"最不确定"参数');
  const r = simulate(params);
  assert.equal(r.supply.length, params.days * 24);
  assert.ok(Number.isFinite(r.totalMassKg) && r.totalMassKg > 0);
  assert.ok(!JSON.stringify(r).includes('null'));
});
