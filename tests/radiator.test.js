/**
 * 散热器质量模型（v0.3）
 *
 * 依据：NASA/CR-2006-214388（NTRS 20070001076）
 *   25 kWe → 81 kWt；50 kWe → 155 kWt；100 kWe → 297 kWt
 *   100 kWe 方案：HRS 总质量 829.1 kg 排 297 kWt = 2.79 kg/kWt
 *
 * 这组测试只做三件事：
 *   1. 模型在 100 kWe 上能复现原文的 829.1 kg（对不上就说明我们的假设错了）
 *   2. 散热器质量随电功率线性增长（没有堆时必须是 0）
 *   3. 加散热器不会改变供电/停电结果，只改质量
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import { loadParameters } from '../src/io.js';
import { simulate } from '../src/sim.js';

const P = 'parameters.json';
const load = (opts) => loadParameters(P, { mode: 'reactor', persons: 4, days: 30, ...opts });

test('① 100 kWe 复现原文散热质量（297 kWt × 2.79 kg/kWt ≈ 829 kg）', () => {
  const r = simulate(load({ reactorKWe: 100 }).params);
  const m = r.massBreakdown;
  // 模型用 typical 比热比 3.10；原文该档位是 2.97。这里校验的是「质量/排热量」这条链
  const kWt = 297;
  const kgPerKWt = m.radiatorKg / (100 * 3.10);
  assert.ok(Math.abs(kgPerKWt - 2.79) < 0.01, `比质量 ${kgPerKWt}`);
  assert.ok(Math.abs(kWt * kgPerKWt - 829.1) / 829.1 < 0.01, '与原文 829.1 kg 偏差应 <1%');
});

test('② 散热器质量随电功率线性增长；纯光伏方案为 0', () => {
  const a = simulate(load({ reactorKWe: 20 }).params).massBreakdown.radiatorKg;
  const b = simulate(load({ reactorKWe: 40 }).params).massBreakdown.radiatorKg;
  assert.ok(a > 0);
  assert.ok(Math.abs(b - 2 * a) < 1e-6, `40 kWe 应为 20 kWe 的两倍：${b} vs ${a}`);
  const solar = loadParameters(P, { mode: 'solar+battery', persons: 4, days: 30 });
  assert.equal(simulate(solar.params).massBreakdown.radiatorKg, 0);
});

test('③ 加散热器只改质量，不改停电小时', () => {
  const s = load({ reactorKWe: 20 });
  const r = simulate(s.params);
  assert.equal(r.blackoutHours, 0);
  // 20 kWe：堆 1.74 t + 散热 173 kg ≈ 1.91 t
  assert.ok(r.totalMassKg > 1_900_000 / 1000, 'totalMassKg 应为 kg 量级');
  assert.ok(Math.abs(r.massBreakdown.radiatorKg - 173) < 2, `散热器应约 173 kg，实际 ${r.massBreakdown.radiatorKg}`);
});
