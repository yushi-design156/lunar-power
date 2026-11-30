/** 三种供电方式 × 三个站点，打印停电小时数与总质量。数字全部来自 parameters.json。 */
import { SITES } from '../src/scenario.js';
import { loadParameters } from '../src/io.js';
import { simulate } from '../src/sim.js';

const modes = ['solar+battery', 'reactor', 'hybrid'];
const sizings = ['mean', 'peak'];
const rows = [];

for (const site of Object.keys(SITES)) {
  for (const sizing of sizings) {
  for (const mode of modes) {
    const { params, assumptions } = loadParameters(undefined, { site, mode, persons: 4, sizing });
    const r = simulate(params);
    rows.push({
      site,
      mode,
      sizing,
      blackoutHours: r.blackoutHours,
      unmetKWh: Math.round(r.unmetEnergyKWh),
      minSOC: +r.minSOC.toFixed(3),
      tons: +(r.totalMassKg / 1000).toFixed(2),
      parts: {
        reactor: +(r.massBreakdown.reactorKg / 1000).toFixed(2),
        solar: +(r.massBreakdown.solarKg / 1000).toFixed(2),
        battery: +(r.massBreakdown.batteryKg / 1000).toFixed(2),
      },
      missing: r.massBreakdown.missing,
      loadKW: params.load.persons * params.load.perPersonKW + params.load.baseKW,
      assumptions: assumptions.length,
    });
  }
  }
}

console.log('4 人 / 30 天 / 站点光照按 Fincannon 2007 逐年平均形状近似\n');
console.log('site      sizing  mode            blackout_h  unmet_kWh  minSOC  total_t  (reactor/solar/battery)');
for (const r of rows) {
  console.log(
    r.site.padEnd(10),
    r.sizing.padEnd(7),
    r.mode.padEnd(15),
    String(r.blackoutHours).padStart(10),
    String(r.unmetKWh).padStart(10),
    String(r.minSOC).padStart(7),
    String(r.tons).padStart(8),
    `  (${r.parts.reactor}/${r.parts.solar}/${r.parts.battery})`,
  );
}
console.log('\n负荷 =', rows[0].loadKW, 'kWe（4 人 × 每人用电 + 科研）');
