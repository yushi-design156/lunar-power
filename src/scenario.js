/**
 * scenario.js — 把 parameters.json 变成 sim.js 能吃的参数。
 *
 * 目的：代码里不写死数字。每个数来自 parameters.json 的 typical，
 * 只有"设计选择"（哪站点、几个人、光伏按什么标准配）由调用方给，
 * 并且一律标 C、放进 assumptions 回传，界面上必须显示。
 *
 * 结构：buildScenario(raw, opts) 是纯函数，浏览器与 Node 共用同一份实现；
 * loadParameters(file, opts) 只是"读文件 + 调 buildScenario"。
 */
import { sunFromFraction, simulate } from './sim.js';

/** 对结果影响最大、数据最不确定的 5 个参数（见 docs/sources.md 第三节）。 */
export const TOP5 = [
  'storage_hours_required',
  'illum_shackleton',
  'crew_power_per_person',
  'reactor_availability',
  'isru_water_power',
];

/** 龙卷风图默认参数：parameters.json 里确实有 min/max 区间的那些。 */
export const TORNADO = [
  'crew_power_per_person',
  'storage_hours_required',
  'reactor_specific_mass',
  'radiator_specific_mass',
  'reactor_heat_ratio',
  'battery_specific_energy',
  'array_specific_power',
  'solar_cell_efficiency',
];

/** 站点预设：光照占比与所需储能小时来自 Fincannon 2007（NTRS 20070034951）。 */
export const SITES = {
  shackleton: { illum: 'illum_shackleton', storage: 'storage_hours_required', label: 'Shackleton 坑缘（单址，最差月昼 0.71）' },
  linked: { illum: 'illum_linked', storage: 'storage_hours_required', storageOverride: 68, label: 'Shackleton + 10 km 外一址（相连 0.84）' },
  best: { illum: 'illum_best_site', storage: 'storage_hours_required', storageOverride: 60, label: 'Site A1（0.95，Clementine 时代最优）' },
};

/** 纯函数：raw = parameters.json 解析后的对象。 */
export function buildScenario(raw, optsIn = {}) {
  const byId = Object.fromEntries(raw.params.map((p) => [p.id, p]));
  const opts = { site: 'shackleton', persons: 4, mode: 'hybrid', isruKW: 0, days: 30, ...optsIn };
  const ov = opts.overrides || {};

  const get = (id) => {
    const p = byId[id];
    if (!p) throw new Error(`parameters.json 里没有参数 ${id}`);
    return p;
  };
  const typical = (id) => {
    const p = get(id);
    const v = ov[id] !== undefined ? ov[id] : p.typical;
    if (v == null) throw new Error(`参数 ${id} 的值是"未知"，必须显式覆盖，不能默认`);
    return v;
  };

  const site = SITES[opts.site] || SITES.shackleton;
  const illum = typical(site.illum);
  const storageHours = site.storageOverride ?? typical(site.storage);

  const perPerson = typical('crew_power_per_person');

  // 站级固定负荷（不随人数变）：科研 + 乘员系统 + 通信 + 热控。
  // overhead='none' 复现 v0.3 旧口径（只有科研电），用于对照；默认 'full'。
  const overheadMode = opts.overhead ?? 'full';
  const OVERHEAD_IDS = ['science_power', 'crew_systems_power', 'comms_power', 'habitat_thermal'];
  // 乘员系统(6.0) 与热控(1.2) 的原文口径是「4 人舱」，按 ceil(人数/4) 分舱累加；
  // 科研与通信是整站固定值，不随人数变。
  const habModules = Math.max(1, Math.ceil(opts.persons / 4));
  const PER_MODULE = { crew_systems_power: habModules, habitat_thermal: habModules };
  const overheadItems = OVERHEAD_IDS.map((id) => {
    const mult = PER_MODULE[id] ?? 1;
    return {
      id, name: get(id).name, kw: +(typical(id) * mult).toFixed(3), mult,
      confidence: get(id).confidence, source: get(id).source || '无（假设）',
    };
  });
  const overheadKW = overheadMode === 'none'
    ? 0
    : overheadItems.reduce((a, b) => a + b.kw, 0);
  const baseKW = overheadKW;
  const loadKW = opts.persons * perPerson + baseKW;

  const insolation = typical('solar_insolation') / 1000; // W/m2 -> kW/m2
  const eff = typical('solar_cell_efficiency');
  // 月尘：v0.3 把「2 mg/cm² 沉积 → 出力降 40%」当成常数效率损失，
  // 但自然沉积只有 0.1 mg/cm²/年，等于把 20 年的积尘压到第一年。
  // v0.4 改为时间模型：loss = 沉积率 × 月数 × 每 mg 损失，封顶 0.8。
  const months = opts.months ?? 12;
  const dustModel = opts.dustModel ?? 'time';
  const dustAccum = typical('dust_accumulation');
  const dustPerMg = typical('dust_loss_per_mg');
  const dustFixed = get('dust_degradation').typical;
  const dust = dustModel === 'fixed'
    ? (dustFixed ?? 0)
    : Math.min(0.8, dustAccum * (months / 12) * dustPerMg);

  // 反应堆先算：混合方案里光伏只需要补"堆覆盖不到的那部分负荷"，
  // 否则会买一块永远用不上的太阳阵（第 1 版就犯了这个错：hybrid 比 reactor 还重 0.5 t）。
  const reactorParams = get('reactor_availability');
  const availability = typical('reactor_availability');   // 走 typical() 才会吃到 overrides
  const reactorKWe = opts.reactorKWe ?? typical('reactor_power');
  const reactorKW = reactorKWe * (availability == null ? 1 : availability);
  const uncoveredKW = opts.mode === 'solar+battery' ? loadKW : Math.max(0, loadKW - reactorKW);

  // 设计选择（C）：面积按"平均出力 = 需补负荷"配（mean），或按"照亮时带满"配（peak）。
  const sizing = opts.sizing ?? 'mean';
  const solarPeakKWNeeded = sizing === 'mean' ? uncoveredKW / illum : uncoveredKW;
  // 面积按「洁净板」配；积尘造成的出力损失由 solarPeakKW() 在供给端扣。
  // 若把 (1-dust) 写进分母，灰尘会被面积抵消，参数等于没用（v0.3 就是这样）。
  const areaM2 = solarPeakKWNeeded / (insolation * eff);

  // 储能只为"反应堆覆盖不到的负荷"配。
  // 单堆方案不配储能：堆停即停电（可用率 0.95 已含计划停机），否则「堆不够大」会被
  // 自动换成一块几十吨的电池兜住，质量反而随人数暴涨——那不是设计选择，是模型漏洞。
  const reactorShare = opts.mode === 'solar+battery' ? 0
    : opts.mode === 'reactor' ? 1
    : Math.min(1, reactorKW / loadKW);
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
      baseKW,
      isru: opts.isruKW ? { kw: opts.isruKW, duty: typical('isru_duty_cycle') } : null,
      rover: null,
    },
    costPerKg: typical('launch_cost'),
    reactor: {
      powerKWe: reactorKWe,
      specificMassKgPerKWe: typical('reactor_specific_mass'),
      derate: availability == null ? 1 : availability,
    },
    radiator: {
      heatToElectricRatio: typical('reactor_heat_ratio'),
      specificMassKgPerKWt: typical('radiator_specific_mass'),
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
      coldFactor: opts.coldBattery === false ? 1 : typical('battery_low_temp'),
      specificEnergyWhPerKg: typical('battery_specific_energy'),
      packOverhead: typical('battery_pack_overhead'),
      initialSOC: 1,
    },
  };

  const cov = (id) => ({ source: get(id).source || '无（假设）', confidence: get(id).confidence, type: get(id).type });
  const assumptions = [
    { what: '站点光照占比', value: illum, src: get(site.illum), ...cov(site.illum) },
    { what: '所需储能时长', value: storageHours, unit: 'h', src: get('storage_hours_required'), ...cov('storage_hours_required') },
    { what: '每人用电', value: perPerson, unit: 'kWe', src: get('crew_power_per_person'), ...cov('crew_power_per_person') },
    ...(overheadMode === 'none' ? [] : overheadItems.map((o) => ({
      what: `固定负荷·${o.name}${o.mult > 1 ? ` ×${o.mult} 舱` : ''}`, value: o.kw, unit: 'kWe', src: get(o.id), confidence: o.confidence, type: '参数',
    }))),
    { what: '固定负荷合计（科研+乘员系统+通信+热控）', value: +overheadKW.toFixed(2), unit: 'kWe', source: '本模型相加', confidence: 'C', type: '推算' },
    { what: `月尘导致的光伏出力损失（${months} 个月）`, value: +(dust * 100).toFixed(1), unit: '%', source: `沉积率 ${dustAccum} mg/cm²/年 × ${dustPerMg}/mg`, confidence: '中', type: '推算' },
    { what: '发射成本单价（到 LEO，不含着陆器）', value: typical('launch_cost'), unit: 'USD/kg', src: get('launch_cost'), ...cov('launch_cost') },
    { what: '光伏面积（由负荷反推）', value: Math.round(areaM2), unit: 'm²', source: '本模型推算', confidence: 'C', type: '推算' },
    { what: opts.mode === 'reactor' ? '电池容量（单堆方案不配储能）' : '电池容量（由储能小时反推）', value: Math.round(batteryUsableKWh), unit: 'kWh', source: '本模型推算', confidence: 'C', type: '推算' },
    { what: '反应堆功率', value: reactorKWe, unit: 'kWe', src: get('reactor_power'), ...cov('reactor_power') },
    { what: '反应堆可用率', value: params.reactor.derate, src: reactorParams, ...cov('reactor_availability') },
  ];

  const unknowns = raw.params.filter((p) => p.type === '未知').map((p) => p.id);
  const top = TOP5.map((id) => get(id));

  const launchCostUSD = null; // 由 sim.simulate 用 params.costPerKg × 总质量给出
  return {
    params, assumptions, unknowns, top, meta: raw.meta, site: opts.site, sizing,
    overhead: { mode: overheadMode, kw: +overheadKW.toFixed(2), items: overheadItems },
    loadKW: +loadKW.toFixed(2), dustLoss: +dust.toFixed(4), dustModel, months,
    launchCostUSD,
  };
}

/** 敏感性（龙卷风图）：每个参数推到 min / max，看停电小时数与总质量怎么变。 */
export function sensitivityWith(raw, optsIn = {}, ids = TORNADO) {
  const byId = Object.fromEntries(raw.params.map((p) => [p.id, p]));
  const baseRun = simulate(buildScenario(raw, optsIn).params);
  const rows = [];
  const skipped = [];

  for (const id of ids) {
    const p = byId[id];
    if (!p || p.min == null || p.max == null) { skipped.push(id); continue; }
    const run = (v) => simulate(buildScenario(raw, { ...optsIn, overrides: { ...(optsIn.overrides || {}), [id]: v } }).params);
    const lo = run(p.min);
    const hi = run(p.max);
    rows.push({
      id, name: p.name, min: p.min, max: p.max, typical: p.typical, unit: p.unit, confidence: p.confidence,
      low: { blackoutHours: lo.blackoutHours, tons: +(lo.totalMassKg / 1000).toFixed(2) },
      high: { blackoutHours: hi.blackoutHours, tons: +(hi.totalMassKg / 1000).toFixed(2) },
      dBlackout: Math.abs(hi.blackoutHours - lo.blackoutHours),
      dTons: Math.abs(hi.totalMassKg - lo.totalMassKg) / 1000,
    });
  }

  rows.sort((a, b) => (b.dTons - a.dTons) || (b.dBlackout - a.dBlackout));
  return { base: { blackoutHours: baseRun.blackoutHours, tons: +(baseRun.totalMassKg / 1000).toFixed(2) }, rows, skipped };
}

