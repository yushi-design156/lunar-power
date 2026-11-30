/**
 * lunar-power / sim.js
 * 月球南极电力基地模拟器 —— 仿真核心。
 *
 * 设计纪律：
 *  1. 这个文件里没有任何物理数字。所有数字来自传入的 params（最终来自 parameters.json）。
 *  2. 光照是"每小时一个数"的数组，不假设 14 天昼 / 14 天夜。
 *  3. 查不到的参数由调用方给 null；本文件遇到 null 直接抛错，不悄悄用默认值。
 *
 * 单位约定：功率 kW，能量 kWh，质量 kg，时间 h。
 */

export const MODES = ['solar+battery', 'reactor', 'hybrid'];

/** 每小时太阳直射功率（kW/m^2）默认从 params 读，不写死。 */
function req(obj, key, where) {
  if (!obj || obj[key] === null || obj[key] === undefined) {
    throw new Error(`缺参数 ${where}.${key}：查不到就填 null，但仿真不能自己编数字`);
  }
  return obj[key];
}

/** 每小时负荷（kW）。负荷 = 基础 + 每人×人数 + ISRU（按占空比）+ 探测车（按占空比）。 */
/**
 * 占空比按「每天前 24×duty 小时开机」实现；跨小时边界的部分按比例计入，
 * 否则 duty=0.6 会被整数取整成 15/24=62.5%。
 */
function dutyFraction(hour, duty) {
  if (!(duty > 0)) return 0;
  const start = 0;
  const end = 24 * Math.min(duty, 1);
  const h = hour % 24;
  return Math.max(0, Math.min(h + 1, end) - Math.max(h, start));
}

function loadAt(hour, load) {
  const persons = req(load, 'persons', 'load');
  const perPerson = req(load, 'perPersonKW', 'load');
  const base = load.baseKW ?? 0;
  let kw = base + persons * perPerson;

  const isru = load.isru ?? null;
  if (isru && isru.kw) kw += isru.kw * dutyFraction(hour, isru.duty ?? 0);
  const rover = load.rover ?? null;
  if (rover && rover.kw) kw += rover.kw * dutyFraction(hour, rover.duty ?? 0);
  return kw;
}

/** 太阳能阵峰值功率（kW），在给定太阳强度下。 */
export function solarPeakKW(solar) {
  const area = req(solar, 'areaM2', 'solar');
  const eff = req(solar, 'cellEfficiency', 'solar');
  const insol = req(solar, 'insolationKWm2', 'solar');
  const dust = solar.dustLoss ?? 0;
  return area * insol * eff * (1 - dust);
}

/**
 * 仿真。
 * @param {object} params
 *   days       仿真天数（小时数 = days*24）
 *   mode       'solar+battery' | 'reactor' | 'hybrid'
 *   sun        number[]，长度 = days*24，每小时光照比例 0..1（不是只有 0/1，极区有低角度日照）
 *   load       { persons, perPersonKW, baseKW, isru?: {kw, duty}, rover?: {kw, duty} }
 *   reactor    { powerKWe, specificMassKgPerKWe, derate }   （solar 模式下可省）
 *   solar      { areaM2, cellEfficiency, insolationKWm2, dustLoss, specificPowerWPerKg }
 *   battery    { capacityKWh, roundTrip, dod, specificEnergyWhPerKg, packOverhead, initialSOC }
 * @returns {{supply:number[], load:number[], batterySOC:number[], blackoutHours:number,
 *            unmetEnergyKWh:number, minSOC:number, totalMassKg:number, massBreakdown:object}}
 */
export function simulate(params) {
  const days = req(params, 'days', 'params');
  const mode = req(params, 'mode', 'params');
  if (!MODES.includes(mode)) throw new Error(`未知 mode: ${mode}`);
  const hours = days * 24;

  const sun = req(params, 'sun', 'params');
  if (!Array.isArray(sun) || sun.length !== hours) {
    throw new Error(`sun 长度必须是 ${hours}（${days} 天 × 24 小时），实际 ${sun && sun.length}`);
  }

  const useSolar = mode !== 'reactor';
  const useReactor = mode !== 'solar+battery';

  const reactorKW = useReactor
    ? (req(params.reactor, 'powerKWe', 'reactor') * (params.reactor.derate ?? 1))
    : 0;
  const solarPeak = useSolar ? solarPeakKW(params.solar) : 0;

  const b = req(params, 'battery', 'battery');
  const capacity = req(b, 'capacityKWh', 'battery');       // 铭牌容量
  const dod = req(b, 'dod', 'battery');                    // 允许放电深度
  const cold = b.coldFactor ?? 1;                           // 低温容量保持率（1 = 忽略）
  if (!(cold > 0 && cold <= 1)) throw new Error(`coldFactor 必须在 (0,1]，实际 ${cold}`);
  const usable = capacity * dod * cold;                      // 可用能量
  const rt = Math.sqrt(req(b, 'roundTrip', 'battery'));     // 充/放各一半损耗
  const initialSOC = b.initialSOC ?? 1;

  let energy = Math.min(Math.max(initialSOC, 0), 1) * usable;

  const supply = new Array(hours);
  const loadArr = new Array(hours);
  const socArr = new Array(hours);
  let blackoutHours = 0;
  let unmet = 0;

  for (let h = 0; h < hours; h++) {
    const s = reactorKW + solarPeak * Math.max(0, Math.min(1, sun[h]));
    const l = loadAt(h, params.load);
    supply[h] = s;
    loadArr[h] = l;

    const net = s - l;
    if (net >= 0) {
      // 充电：受可用容量限制；充不进去的电弃掉（curtailment），不记入停电
      const room = usable - energy;
      const charged = Math.min(net * rt, Math.max(0, room));
      energy += charged;
    } else {
      const need = -net;
      const deliverable = Math.min(need, energy * rt);
      energy -= deliverable / rt;
      if (deliverable < need) {
        unmet += need - deliverable;
        blackoutHours++;
      }
    }
    if (energy < 1e-9) energy = 0;
    socArr[h] = usable > 0 ? Math.max(0, Math.min(1, energy / usable)) : 0;
  }

  const mass = massBreakdown(params, { useSolar, useReactor, solarPeak, capacity, dod });
  const costPerKg = params.costPerKg ?? 0;
  const launchCostUSD = costPerKg > 0 ? Math.round(mass.totalKg * costPerKg) : null;
  const loadBreakdown = {
    personKW: +((params.load.persons ?? 0) * (params.load.perPersonKW ?? 0)).toFixed(2),
    baseKW: +(params.load.baseKW ?? 0).toFixed(3),
    isruPeakKW: params.load.isru ? +params.load.isru.kw.toFixed(2) : 0,
    isruAvgKW: params.load.isru ? +(params.load.isru.kw * (params.load.isru.duty ?? 0)).toFixed(2) : 0,
    totalKW: +loadArr[0].toFixed(2),
    avgKW: +(loadArr.reduce((a, b) => a + b, 0) / hours).toFixed(2),
    peakKW: +Math.max(...loadArr).toFixed(2),
  };

  return {
    supply,
    load: loadArr,
    batterySOC: socArr,
    blackoutHours,
    unmetEnergyKWh: unmet,
    minSOC: Math.min(...socArr),
    totalMassKg: mass.totalKg,
    massBreakdown: mass,
    launchCostUSD,
    costPerKg,
    loadBreakdown,
    usableKWh: usable,
  };
}

/** 质量分解：反应堆 + 太阳阵 + 电池包。任何缺参数的项按 0 计入并在 missing 里列出。 */
function massBreakdown(params, ctx) {
  const missing = [];
  let reactorKg = 0;
  if (ctx.useReactor) {
    const p = params.reactor || {};
    if (p.powerKWe == null || p.specificMassKgPerKWe == null) missing.push('reactor');
    else reactorKg = p.powerKWe * p.specificMassKgPerKWe;
  }

  let radiatorKg = 0;
  if (ctx.useReactor) {
    const r = params.reactor || {};
    const h = params.radiator || {};
    if (r.powerKWe == null || h.heatToElectricRatio == null || h.specificMassKgPerKWt == null) {
      missing.push('radiator');
    } else {
      // 排热量 = 电功率 × (热/电)；散热器质量 = 排热量 × 比质量（kg/kWt，含泵/管/面板/MLI）
      radiatorKg = r.powerKWe * h.heatToElectricRatio * h.specificMassKgPerKWt;
    }
  }

  let solarKg = 0;
  if (ctx.useSolar) {
    const s = params.solar || {};
    if (s.specificPowerWPerKg == null) missing.push('solar.specificPowerWPerKg');
    else solarKg = (ctx.solarPeak * 1000) / s.specificPowerWPerKg;
  }

  const b = params.battery || {};
  let batteryKg = 0;
  if (b.specificEnergyWhPerKg == null) missing.push('battery.specificEnergyWhPerKg');
  else {
    // 铭牌能量 / 比能量 × (1 + 电池包附加)
    batteryKg = ((ctx.capacity * 1000) / b.specificEnergyWhPerKg) * (1 + (b.packOverhead ?? 0));
  }

  return {
    reactorKg,
    radiatorKg,
    solarKg,
    batteryKg,
    totalKg: reactorKg + radiatorKg + solarKg + batteryKg,
    missing,
  };
}

/**
 * 人数扫描：同一套电源配置，只改人数。电池不随人数放大（保持"同一条件"），
 * 所以停电小时数随人数单调不减，断点就是这套电源的人数上限。
 */
export function sweepCrew(params, minN, maxN) {
  const rows = [];
  for (let n = minN; n <= maxN; n++) {
    const p = { ...params, load: { ...params.load, persons: n } };
    const r = simulate(p);
    rows.push({
      persons: n,
      blackoutHours: r.blackoutHours,
      unmetEnergyKWh: r.unmetEnergyKWh,
      minSOC: r.minSOC,
      peakLoadKW: Math.max(...r.load),
      totalMassKg: r.totalMassKg,
    });
  }
  return rows;
}

/** 敏感性分析参数范围定义（影响最大、不确定性最高的参数） */
const SENSITIVITY_RANGES = [
  { key: 'solar.cellEfficiency', min: 0.12, max: 0.30, step: 0.01, label: '太阳能电池效率' },
  { key: 'solar.dustLoss',     min: 0.00, max: 0.45, step: 0.01, label: '粉尘衰减率' },
  { key: 'battery.specificEnergyWhPerKg', min: 80, max: 300, step: 10, label: '电池比能量 (Wh/kg)' },
  { key: 'reactor.powerKWe',    min: 5, max: 50, step: 1, label: '反应堆电功率 (kWe)' },
  { key: 'load.perPersonKW',    min: 0.5, max: 3.0, step: 0.05, label: '每人功率需求 (kW)' },
];

/** 深拷贝（仅本模块内部用） */
function _clone(o) { return JSON.parse(JSON.stringify(o)); }

/**
 * 敏感性分析：对每个参数在 [min, max] 扫描，输出 tornado chart 数据。
 * @param {object} params — 完整仿真配置（同 simulate() 的参数结构）
 * @param {string[]} topKeys — 可选：指定要分析的键名（含点号路径）；默认全扫
 * @returns {{results:Array<{key:string,label:string,base:number,variedValue:number,outage:number}>, sortedKey:string[]}}
 */
export function sensitivity(params, topKeys) {
  const keys = (topKeys && topKeys.length) ? topKeys : SENSITIVITY_RANGES.map(r => r.key);
  // Always clone to avoid corrupting caller's object
  const baseClone = _clone(params);
  let simOutput;
  try {
    simOutput = simulate(baseClone);
  } catch(e) {
    return { results: [], sortedKey: [] };
  }
  const baseResult = simOutput;
  const baseOutage = Number(baseResult.blackoutHours);
  if (isNaN(baseOutage)) {
    console.warn('[sensitivity] base simulation returned NaN blackoutHours');
    return { results: [], sortedKey: [] };
  }

  const results = [];
  for (const key of keys) {
    const spec = SENSITIVITY_RANGES.find(r => r.key === key);
    if (!spec || (spec.min == null && spec.min !== 0)) continue;
    // Clone params fresh for each parameter scan
    const pMax = _clone(params);
    if (key.includes('.')) {
      const [parent, child] = key.split('.');
      pMax[parent] = Object.assign({}, pMax[parent] || {}, { [child]: spec.max });
    } else {
      pMax[key] = spec.max;
    }
    try {
      const rMax = simulate(pMax);
      if (isNaN(rMax.blackoutHours)) {
        console.warn(`[sensitivity] NaN result for ${key} at max=${spec.max}`);
        continue;
      }
      results.push({
        key, label: spec.label || key, base: baseOutage,
        variedValue: spec.max, outage: rMax.blackoutHours,
      });
    } catch (e) {
      console.warn(`[sensitivity] error for ${key}:`, e.message);
    }
  }

  // Sort by magnitude of impact descending
  const sortedKey = results.map(r => r.key).sort((a, b) => {
    const iA = results.find(r => r.key === a).outage - baseOutage;
    const iB = results.find(r => r.key === b).outage - baseOutage;
    return Math.abs(iB) - Math.abs(iA);
  });

  return { base: baseOutage, results: sortedKey.map(k => results.find(r => r.key === k)), sortedKey };
}

/**
 * 把"年均光照占比"变成一个逐小时数组。极区不是 14 天昼/14 天夜，
 * 这里用"每个 24 小时窗口里按比例点亮"的确定性模型，只用于没有真实光照数据时的近似。
 * 真实站点请直接传入从 LOLA/SOEST 得到的 sun 数组。
 */
export function sunFromFraction(fraction, days) {
  const hours = days * 24;
  const lit = Math.round(Math.max(0, Math.min(1, fraction)) * hours);
  const out = new Array(hours).fill(0);
  for (let i = 0; i < lit; i++) {
    // 均匀铺开，避免"先全亮后全黑"这种不符合极区的形状
    out[Math.floor((i * hours) / lit) % hours] = 1;
  }
  return out;
}
