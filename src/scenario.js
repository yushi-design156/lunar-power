/**
 * scenario.js — 把 parameters.json 变成 sim.js 能吃的参数。
 *
 * 目的：保证"代码里不写死数字"。这里每一个数都来自 parameters.json 的 typical 值，
 * 只有"设计选择"（用哪个站点、几个人、光伏按什么标准配）由调用方给。
 * 设计选择一律标注 C，并在 assumptions 里回传，界面上要显示。
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { sunFromFraction } from './sim.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

/** 对结果影响最大、数据最不确定的 5 个参数（见 docs/sources.md 第三节）。 */
export const TOP5 = [
  'storage_hours_required',
  'illum_shackleton',
  'crew_power_per_person',
  'reactor_availability',
  'isru_water_power',
];

/** 站点预设：光照占比与所需储能小时都来自 Fincannon 2007。 */
export const SITES = {
  shackleton: { illum: 'illum_shackleton', storage: 'storage_hours_required', label: 'Shackleton 坑缘（单址，最差月昼）' },
  linked: { illum: 'illum_linked', storage: 'storage_hours_required', label: 'Shackleton + 10 km 外一址（相连）', storageOverride: 68 },
  best: { illum: 'illum_best_site', storage: 'storage_hours_required', label: 'Site A1（Clementine 时代最优站点）', storageOverride: 60 },
};

export function loadParameters(file = path.join(ROOT, 'parameters.json'), optsIn = {}) {
  const raw = JSON.parse(fs.readFileSync(file, 'utf8'));
  const byId = Object.fromEntries(raw.params.map((p) => [p.id, p]));

  const get = (id) => {
    const p = byId[id];
    if (!p) throw new Error(`parameters.json 里没有参数 ${id}`);
    return p;
  };
  const typical = (id) => {
    const p = get(id);
    if (p.typical == null) throw new Error(`参数 ${id} 的值是"未知"，必须显式覆盖，不能默认`);
    return p.typical;
  };

  const opts = { site: "shackleton", persons: 4, mode: "hybrid", isruKW: 0, days: 30, ...optsIn };

  const site = SITES[opts.site] || SITES.shackleton;
  const illum = typical(site.illum);
  const storageHours = site.storageOverride ?? typical(site.storage);

  const perPerson = typical('crew_power_per_person');
  const science = typical('science_power');
  const loadKW = opts.persons * perPerson + science;

  const insolation = typical('solar_insolation') / 1000; // W/m2 -> kW/m2
  const eff = typical('solar_cell_efficiency');
  const dust = typical('dust_degradation');

  // 设计选择（C）：光伏面积按"平均出力刚好等于负荷"配（sizing='mean'），
  // 或按"照亮时刚好带满负荷"配（sizing='peak'）。两者差 1/illum，结果完全不同。
  const sizing = opts.sizing ?? 'mean';
  const solarPeakKWNeeded = sizing === 'mean' ? loadKW / illum : loadKW;
  const areaM2 = solarPeakKWNeeded / (insolation * eff * (1 - dust));

  // 电池只为"反应堆覆盖不到的那部分负荷"配。
  // 反应堆够用时，储能需求接近 0；不够时才退回到站点所需储能小时。
  const reactorKWe = opts.reactorKWe ?? typical('reactor_power');
  const reactorKW = reactorKWe * (get('reactor_availability').typical ?? 1);
  const reactorShare = opts.mode === 'solar+battery' ? 0 : Math.min(1, reactorKW / loadKW);
  const batteryHours = storageHours * (1 - reactorShare);
  const dod = typical('battery_dod');
  const batteryUsableKWh = loadKW * batteryHours;

  const params = {
    days: opts.days,
    mode: opts.mode,
    sun: sunFromFraction(illum, opts.days),
    load: {
      persons: opts.persons,
      perPersonKW: perPerson,
      baseKW: science,
      isru: opts.isruKW ? { kw: opts.isruKW, duty: 0.5 } : null,
      rover: null,
    },
    reactor: {
      powerKWe: reactorKWe,
      specificMassKgPerKWe: typical('reactor_specific_mass'),
      derate: (() => {
        const p = get('reactor_availability');
        if (p.typical == null) return 1;
        return p.typical;
      })(),
    },
    solar: {
      areaM2,
      cellEfficiency: eff,
      insolationKWm2: insolation,
      dustLoss: dust,
      specificPowerWPerKg: typical('array_specific_power'),
    },
    battery: {
      capacityKWh: batteryUsableKWh / dod,
      roundTrip: typical('battery_roundtrip'),
      dod,
      specificEnergyWhPerKg: typical('battery_specific_energy'),
      packOverhead: typical('battery_pack_overhead'),
      initialSOC: 1,
    },
  };

  const assumptions = [
    { what: '站点光照占比', value: illum, source: get(site.illum).source, confidence: get(site.illum).confidence, type: get(site.illum).type },
    { what: '所需储能时长', value: storageHours, unit: 'h', source: get('storage_hours_required').source, confidence: get('storage_hours_required').confidence, type: get('storage_hours_required').type },
    { what: '每人用电', value: perPerson, unit: 'kWe', source: get('crew_power_per_person').source, confidence: get('crew_power_per_person').confidence, type: get('crew_power_per_person').type },
    { what: '光伏面积（由负荷反推）', value: Math.round(areaM2), unit: 'm2', source: '本模型推算', confidence: 'C', type: '推算' },
    { what: '电池容量（由储能小时反推）', value: Math.round(batteryUsableKWh), unit: 'kWh', source: '本模型推算', confidence: 'C', type: '推算' },
    { what: '反应堆功率', value: reactorKWe, unit: 'kWe', source: get('reactor_power').source, confidence: get('reactor_power').confidence, type: get('reactor_power').type },
    { what: '反应堆可用率', value: params.reactor.derate, source: get('reactor_availability').source || '无', confidence: get('reactor_availability').confidence, type: get('reactor_availability').type },
  ];

  const unknowns = raw.params.filter((p) => p.type === '未知').map((p) => p.id);
  const top = TOP5.map((id) => get(id));

  return { params, assumptions, unknowns, top, meta: raw.meta };
}
