import test from 'node:test';
import assert from 'node:assert/strict';
import { simulate, sweepCrew } from '../src/sim.js';
import { loadParameters, sensitivity } from '../src/io.js';
import { TORNADO } from '../src/scenario.js';

const scn = (mode, extra = {}) => loadParameters(undefined, { site: 'shackleton', mode, persons: 4, ...extra }).params;

test('8. 人数扫描：人数增加，停电小时数不减少（同一电源配置）', () => {
  const rows = sweepCrew(scn('reactor', { reactorKWe: 20 }), 1, 12);
  for (let i = 1; i < rows.length; i++) {
    assert.ok(
      rows[i].blackoutHours >= rows[i - 1].blackoutHours,
      `N=${rows[i].persons} 停电 ${rows[i].blackoutHours} 反而少于 N=${rows[i - 1].persons} 的 ${rows[i - 1].blackoutHours}`,
    );
  }
  assert.ok(rows.at(-1).peakLoadKW > rows[0].peakLoadKW, '负荷必须随人数上升');
});

test('9. 人数扫描：N=0 时只剩基础负荷，且不停电', () => {
  const rows = sweepCrew(scn('reactor', { reactorKWe: 20 }), 0, 0);
  const r = rows[0];
  assert.equal(r.persons, 0);
  assert.equal(r.blackoutHours, 0);
  assert.ok(r.peakLoadKW > 0, '科研等基础负荷仍在');
});

test('10. 人数扫描与单次仿真结果一致', () => {
  const p = scn('hybrid');
  const direct = simulate({ ...p, load: { ...p.load, persons: 7 } });
  const row = sweepCrew(p, 7, 7)[0];
  assert.equal(row.blackoutHours, direct.blackoutHours);
  assert.equal(row.totalMassKg, direct.totalMassKg);
});

test('11. 敏感性：每个参数在 min/max 间推动时输出可比较的区间，未知参数被跳过', () => {
  const s = sensitivity({ site: 'shackleton', mode: 'reactor', persons: 4 }, [...TORNADO, 'rover_charge_power']);
  assert.ok(s.rows.length >= 4, `只算了 ${s.rows.length} 个参数`);
  for (const r of s.rows) {
    assert.ok(Number.isFinite(r.low.tons) && Number.isFinite(r.high.tons));
    assert.ok(r.dTons >= 0);
  }
  assert.ok(s.skipped.includes('rover_charge_power'), '未知参数必须被跳过并点名');
  assert.deepEqual(TORNADO.slice(0, 2), ['crew_power_per_person', 'storage_hours_required']);
  // 排序：质量差最大的排第一
  for (let i = 1; i < s.rows.length; i++) {
    assert.ok(s.rows[i - 1].dTons >= s.rows[i].dTons);
  }
});
