import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { loadParameters } from '../src/io.js';
import { simulate } from '../src/sim.js';

const run = (opts = {}) => {
  const sc = loadParameters(undefined, { persons: 4, ...opts });
  return { sc, r: simulate(sc.params) };
};

test('固定负荷：默认 full，按 4 人舱分舱累加，不随人数线性增长', () => {
  const a = run({ persons: 4 }).sc.overhead;
  const b = run({ persons: 8 }).sc.overhead;
  const c = run({ persons: 30 }).sc.overhead;
  assert.equal(a.kw, 8.55);   // 科研 1.0 + 乘员系统 6.0 + 通信 0.35 + 热控 1.2
  assert.equal(b.kw, 15.75);  // 科研 1.0 + 6.0×2 + 通信 0.35 + 1.2×2
  assert.equal(c.kw, 58.95);  // ceil(30/4)=8 舱
  assert.equal(b.items.find((i) => i.id === 'comm_s_power' || i.id === 'comms_power').mult, 1);
});

test('固定负荷：overhead=none 复现 v0.3 口径（只有科研电）', () => {
  const { r } = run({ overhead: 'none' });
  assert.equal(r.loadBreakdown.baseKW, 0);
  assert.equal(r.loadBreakdown.totalKW, 10); // 4 × 2.5
});

test('负荷分解：ISRU 占空比是「每天开 60% 时间」，峰值 68 kW、平均 40.8 kW', () => {
  const sc68 = loadParameters(undefined, { persons: 4, isruKW: 68 });
  const { r } = run({ persons: 4, isruKW: 68 });
  const lb = r.loadBreakdown;
  assert.equal(lb.personKW, 10);
  assert.equal(lb.baseKW, 8.55);
  assert.equal(lb.isruPeakKW, 68);
  assert.equal(lb.isruAvgKW, +(68 * sc68.params.load.isru.duty).toFixed(2));
  assert.equal(lb.peakKW, +(10 + 8.55 + 68).toFixed(2));
  assert.ok(Math.abs(lb.avgKW - (18.55 + 40.8)) < 0.6, `平均 ${lb.avgKW}`);
  assert.equal(r.load[0], lb.peakKW, '第 0 小时应在占空比窗口内');
});

test('月尘：时间模型 12 月 2%、120 月 20%，fixed 模式 40%', () => {
  assert.equal(run({ months: 12 }).sc.dustLoss, 0.02);
  assert.equal(run({ months: 120 }).sc.dustLoss, 0.2);
  assert.equal(run({ dustModel: 'fixed' }).sc.dustLoss, 0.4);
  assert.equal(run({ months: 1200 }).sc.dustLoss, 0.8); // 封顶
});

test('低温电池：可用容量按 battery_low_temp 打折，关闭后回到铭牌', () => {
  const cold = run({ mode: 'solar+battery', persons: 6 });
  const warm = run({ mode: 'solar+battery', persons: 6, coldBattery: false });
  const k = cold.sc.params.battery.coldFactor;
  assert.ok(k > 0 && k < 1, `coldFactor=${k}`);
  const ratio = cold.r.usableKWh / warm.r.usableKWh;
  assert.ok(Math.abs(ratio - k) < 1e-9, `${ratio} vs ${k}`);
  // 电池包按储能小时定容，低温只改变「能放出多少」，所以质量不变、停电风险变大。
  assert.equal(warm.r.totalMassKg, cold.r.totalMassKg);
  assert.ok(warm.r.blackoutHours <= cold.r.blackoutHours, '忽略低温不应更糟');
  assert.ok(warm.r.unmetEnergyKWh <= cold.r.unmetEnergyKWh, '忽略低温不应多丢电');
});

test('发射成本 = 总质量 × launch_cost', () => {
  const { sc, r } = run();
  assert.equal(r.costPerKg, sc.params.costPerKg);
  assert.equal(r.launchCostUSD, Math.round(r.totalMassKg * sc.params.costPerKg));
});

test('边界：反应堆 20 kWe 单堆模式 4 人不停电、5 人停电', () => {
  const ok = run({ persons: 4, reactorKWe: 20, mode: 'reactor' });
  const bad = run({ persons: 5, reactorKWe: 20, mode: 'reactor' });
  assert.equal(ok.r.blackoutHours, 0);
  assert.ok(bad.r.blackoutHours > 0, `5 人应停电，实际 ${bad.r.blackoutHours}`);
});

test('参数审计：47 个参数要么被代码引用，要么在 docs/param_usage.md 标为报告用/渲染用', () => {
  const raw = JSON.parse(readFileSync(new URL('../parameters.json', import.meta.url)));
  const usage = readFileSync(new URL('../docs/param_usage.md', import.meta.url), 'utf8');
  // 「报告用」「渲染用」都不进功率/质量/成本公式，都算已交代
  const reportOnly = new Set(
    [...usage.matchAll(/^\|\s*`([a-z0-9_]+)`\s*\|[^|]*\|\s*(?:报告用|渲染用)/gm)].map((m) => m[1]),
  );
  const files = ['src/sim.js', 'src/scenario.js', 'src/io.js', 'src/exporter.js', 'src/scene/3d.js', 'templates/sim.tmpl.html'];
  const blob = files.map((f) => readFileSync(new URL(`../${f}`, import.meta.url), 'utf8')).join('\n');
  const missing = raw.params
    .map((p) => p.id)
    .filter((id) => !blob.includes(id) && !reportOnly.has(id));
  assert.deepEqual(missing, [], `这些参数既没进模型也没在 param_usage.md 标报告用：${missing.join(', ')}`);
});

test('单堆方案不配储能：质量不随人数变，堆不够大就是全月停电', () => {
  const a = run({ persons: 8, reactorKWe: 40, mode: 'reactor' });
  const b = run({ persons: 20, reactorKWe: 40, mode: 'reactor' });
  assert.equal(a.r.totalMassKg, b.r.totalMassKg, '单堆质量只由堆功率决定');
  assert.equal(b.sc.params.battery.capacityKWh, 0, '单堆不应有储能');
  assert.equal(b.r.blackoutHours, b.sc.params.days * 24, '负荷超过堆功率应全时段停电，而不是靠电池兜住');
});

test('overrides 必须真的进模型：可用率 0.85 会让 40 kWe 从 8 人掉到 7 人', () => {
  const at = (v) => {
    let best = 0;
    for (let n = 0; n <= 40; n++) {
      const sc = loadParameters(undefined, { persons: n, mode: 'reactor', reactorKWe: 40, overrides: { reactor_availability: v } });
      const r = simulate(sc.params);
      if (r.blackoutHours === 0) best = n; else break;
    }
    return best;
  };
  assert.equal(at(0.95), 8);
  assert.equal(at(0.85), 7, '覆盖可用率后应少一个人，否则参数没被读');
});
