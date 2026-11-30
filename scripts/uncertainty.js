/**
 * uncertainty.js — 量化「最不确定的 5 个参数」对答案的影响。
 *
 * 用法：node scripts/uncertainty.js [site] [reactorKWe]
 * 输出：每个参数推到区间两端后，20 kWe 堆能养几个人、多少吨。
 * 目的：让"哪个数字值得去查清楚"变成可比较的数，而不是感觉。
 */
import { loadParameters } from '../src/io.js';
import { simulate } from '../src/sim.js';

const site = process.argv[2] || 'shackleton';
const reactorKWe = Number(process.argv[3] || 20);
const FILE = 'parameters.json';

function cap(overrides) {
  let best = null;
  for (let n = 1; n <= 40; n++) {
    const sc = loadParameters(FILE, {
      site, persons: n, mode: 'reactor', reactorKWe, sizing: 'mean', days: 30, overrides,
    });
    const r = simulate(sc.params);
    if (r.blackoutHours === 0 && r.totalMassKg <= 15000) {
      best = { persons: n, tonnes: +(r.totalMassKg / 1000).toFixed(2) };
    }
    if (r.blackoutHours > 0) break;
  }
  return best;
}

function show(id, values) {
  const out = values.map((v) => {
    const c = cap({ [id]: v });
    return `${v} -> ${c ? `${c.persons} 人 / ${c.tonnes} t` : '不可行'}`;
  });
  console.log(`${id.padEnd(24)} ${out.join('   |   ')}`);
}

console.log(`site=${site}  reactor=${reactorKWe} kWe  约束：0 停电 且 ≤15 t`);
const base = cap({});
console.log(`baseline                 ${base ? `${base.persons} 人 / ${base.tonnes} t` : '不可行'}`);
console.log('---');
show('crew_power_per_person', [1.5, 4.0]);
show('reactor_specific_mass', [26, 95]);
show('radiator_specific_mass', [2.0, 13.0]);
show('reactor_heat_ratio', [2.97, 3.24]);
show('storage_hours_required', [68, 117]);
show('battery_specific_energy', [200, 270]);
show('reactor_availability', [0.85, 1.0]);
console.log('---');
console.log('未知参数（无法量化，只能标出来）：isru_water_power, comms_power, habitat_thermal, dust_accumulation, launch_cost');
