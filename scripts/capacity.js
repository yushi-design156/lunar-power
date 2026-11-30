#!/usr/bin/env node
/**
 * capacity.js — 每种电源配置最多能养几个人（每个 N 都按 N 重新配储能，是最乐观的配法）。
 * 输出：N / 停电小时 / 总质量 / 是否超过 15 t 着陆器能力。
 */
import { loadParameters } from '../src/io.js';
import { simulate } from '../src/sim.js';

const SITE = process.argv[2] || 'shackleton';
const SIZING = process.argv[3] || 'mean';
const MODES = ['solar+battery', 'reactor', 'hybrid'];
const REACTORS = [20, 40, 60, 80, 100];

const { params: rawParams } = loadParameters(undefined, {});
const landerT = rawParams ? 15 : 15;

function run(mode, persons, reactorKWe) {
  const s = loadParameters(undefined, { site: SITE, mode, sizing: SIZING, persons, reactorKWe });
  const r = simulate(s.params);
  return { persons, blackout: r.blackoutHours, tons: r.totalMassKg / 1000, soc: r.minSOC };
}

console.log(`站点 ${SITE} / 配法 ${SIZING} / 着陆器上限 ${landerT} t\n`);
console.log('mode            reactor   人数上限(0停电且<=15t)   该人数质量 t   下一个 N 为什么失败');

for (const mode of MODES) {
  const list = mode === 'solar+battery' ? [null] : REACTORS;
  for (const k of list) {
    let best = null, why = '到 24 人仍可行';
    for (let n = 0; n <= 24; n++) {
      const r = run(mode, n, k ?? 100);
      if (r.blackout === 0 && r.tons <= landerT) { best = r; continue; }
      why = r.blackout > 0 ? `停电 ${r.blackout} h` : `质量 ${r.tons.toFixed(1)} t`;
      break;
    }
    const label = k == null ? '—' : `${k} kWe`;
    console.log(`${mode.padEnd(15)} ${label.padEnd(9)} ${((best ? best.persons : 0) + ' 人').padEnd(23)} ${(best ? best.tons.toFixed(2) : '—').padEnd(14)} ${why}`);
  }
}
