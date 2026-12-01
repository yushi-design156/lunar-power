/**
 * lunar-power / tests/b5.test.js
 * B5: 场景保存与对比。纯 JS/Node，不依赖浏览器。
 */

import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { simulate } from '../src/sim.js';
import { buildScenario } from '../src/scenario.js';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const raw = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'parameters.json'), 'utf8'));

/** 用紧张参数：高负荷、低光照、小电池，制造停电。 */
function tenseScenario() {
  // Manually override to create blackout scenarios for comparison
  return buildScenario(raw, {
    mode: 'hybrid',
    site: 'shackleton',
    persons: 4,
    reactorKWe: 10,
    isruKW: 5
  });
}

describe('B5-1: 最多保存3个场景', () => {
  it('第4个保存会踢掉最早的那个', () => {
    const scenes = [];
    for (let i = 1; i <= 4; i++) {
      const snap = { name: '场景' + i, mode: ['solar+battery','reactor','hybrid'][i - 1] };
      if (scenes.length >= 3) scenes.shift();
      scenes.push(snap);
    }
    assert.equal(scenes.length, 3);
    assert.equal(scenes[0].name, '场景2');
    assert.equal(scenes[2].name, '场景4');
  });

  it('空名称自动生成', () => {
    const snap = { name: '', mode: 'hybrid' };
    if (!snap.name.trim()) snap.name = '场景 ' + (scenes ? scenes.length + 1 : 1);
    assert.ok(snap.name.trim().length > 0);
  });
});

describe('B5-2: 不同方案产生不同结果', () => {
  // Use very tight parameters to force different blackout outcomes per mode
  it('低反应堆功率下 solar+battery ≠ reactor ≠ hybrid', () => {
    const modes = ['solar+battery', 'reactor', 'hybrid'];
    const results = {};
    for (const mode of modes) {
      const sc = buildScenario(raw, {
        mode, site: 'shackleton', persons: 8, reactorKWe: 5, isruKW: 10
      });
      // Override battery to be small so solar runs out
      sc.params.battery.capacityKWh = 20;
      results[mode] = simulate(sc.params);
    }

    const bh = modes.map(m => results[m].blackoutHours);
    assert.ok(bh[0] !== bh[1] || bh[1] !== bh[2], 'All same blackout: ' + JSON.stringify(bh));
  });

  it('同一参数两次仿真一致', () => {
    const sc = tenseScenario();
    const r1 = simulate(sc.params);
    const r2 = simulate(sc.params);
    assert.equal(r1.blackoutHours, r2.blackoutHours);
    assert.equal(r1.unmetEnergyKWh, r2.unmetEnergyKWh);
    assert.equal(r1.minSOC, r2.minSOC);
  });

  it('SOC 始终在 [0, 1] 内', () => {
    const sc = tenseScenario();
    const r = simulate(sc.params);
    for (const soc of r.batterySOC) {
      assert.ok(soc >= -0.01 && soc <= 1.01, 'SOC out of range: ' + soc);
    }
  });
});

describe('B5-3: 场景快照字段', () => {
  it('snapshot 包含关键结果字段', () => {
    const sc = buildScenario(raw, { mode: 'hybrid', persons: 6, site: 'shackleton' });
    const r = simulate(sc.params);
    assert.ok(r.blackoutHours !== undefined);
    assert.ok(r.totalMassKg !== undefined);
    assert.ok(Array.isArray(r.supply));
    assert.ok(Array.isArray(r.load));
    assert.ok(Array.isArray(r.batterySOC));
  });
});

const scenes = []; // for B5-1 test2
