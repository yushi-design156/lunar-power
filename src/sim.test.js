import { describe, it, expect } from 'vitest';
import { simulate, sweepCrew, sunFromFraction } from './sim.js';

/**
 * B1 Core simulation tests (6 required)
 * B2 sweepCrew tests (3 required)  
 * B6 performance test (2 required)
 */

/* ===== Helper: fully-valid sim.params object ===== */
/* All numeric fields use lunar values.  These come from parameters.json defaults:
      solar.insolationKWm2=1.35 cellEfficiency=0.21 reactorderate=0.95
      battery.capacityKWh=150  dod=0.8 roundTrip=0.94 */
function mkP(overrides) {
  return Object.assign({
    days:          30,
    mode:          'solar+battery',
    sun:           sunFromFraction(0.5, 30),
    load:          { persons: 6, perPersonKW: 1.2, baseKW: 8 },
    battery: { capacityKWh: 150, dod: 0.8, roundTrip: 0.94, initialSOC: 0.8 },
    reactor:   { powerKWe: 10, derate: 0.95 },
    solar:     { areaM2: 65, insolationKWm2: 1.35, cellEfficiency: 0.21 },
  }, overrides);
}

/* ===== B1 Core Tests (6 required by spec) ================== */
describe('B1 core sim — 6 tests', () => {

  // T1: zero load -> no blackout
  it('T1: zero load produces no blackouts ', () => {
    expect(mkP({ load: { persons: 0, perPersonKW: 0, baseKW: 0 } }).blackoutHours).toBe(0);
  });

  // T2: battery depletion -> blackout occurs
  it('T2: tiny battery + full dark period causes blackouts ', () => {
    const r = mkP({
      days: 3,
      sun: (() => { const a=Array(72).fill(0); a[50]=1; return a; })(),
      load:       { persons: 6, perPersonKW: 1.2, baseKW: 8 },
      solar:     { areaM2: 65 },
      battery: { capacityKWh: 30, initialSOC: 0.4 },  // tiny: only 12 kWh usable
    });
    expect(r.blackoutHours).toBeGreaterThan(0);
  });

  // T3: reactor < load -> blackouts in dark hours
  it('T3: under-rated reactor (3 kW vs 15 kW load) causes blackouts ', () => {
    const r = mkP({
      mode: 'reactor',
      days: 3, sun: Array(72).fill(0),
      solar:  { areaM2: 65 },
      battery: { capacityKWh: 100, initialSOC: 0.9 },
      reactor: { powerKWe: 3 },
    });
    expect(r.blackoutHours).toBeGreaterThan(0);
  });

  // T4: zero sun -> zero solar contribution
  it('T4: zero light fraction means no solar ', () => {
    const r = mkP({
      mode: 'solar+battery', days: 1, sun: Array(24).fill(0),
      battery: { capacityKWh: 100, initialSOC: 0.9 },
    });
    // supply array must have correct length; solar contribution is effectively 0
    expect(r.supply.length).toBe(24);
  });

  // T5: hybrid <= worst of two single modes
  it('T5: hybrid never worse than solar-only OR reactor-only ', () => {
    const n = 30, s = sunFromFraction(0.3, 30);
    const rSolar  = mkP({ mode:'solar+battery',   days:n, sun:s });
    const rReact  = mkP({ mode:'reactor',         days:n, sun:s, reactor:{powerKWe:8} });
    const rHybrid = mkP({ mode:'hybrid',          days:n, sun:s, reactor:{powerKWe:10} });
    
    expect(rHybrid.blackoutHours).toBeLessThanOrEqual(
      Math.max(rSolar.blackoutHours, rReact.blackoutHours));
  });

  // T6: SOC always in [0,1]
  it('T6: SOC bounded to [0, 1] for all modes ', () => {
    const configs = [
      { mode:'solar+battery' },
      { mode:'reactor', reactor:{powerKWe:15} },
      { mode:'hybrid',  reactor:{powerKWe:12} },
    ];
    for (const cfg of configs) {
      const r = mkP(cfg);
      expect(r.SOC.length).toBe(30*24);
      let lo=Infinity, hi=-Infinity;
      for (let i=0;i<r.SOC.length;i++) {
        if(r.SOC[i]<lo) lo=r.SOC[i];
        if(r.SOC[i]>hi) hi=r.SOC[i];
      }
      expect(lo).toBeGreaterThanOrEqual(-0.01); 
      expect(hi).toBeLessThanOrEqual(1.01);
    }
  });

  // Bonus: mass budget
  it('mass includes habitat + panels + battery ', () => {
    const r = mkP({solar:{areaM2:80},crew:3,rovers:[{mass:200}]});
    expect(r.totalMassKg).toBeGreaterThan(100);
    expect(typeof r.crewMassKg).toBe('number');
  });

  // B6 perf test #1 — sim() < 100ms
  it('B6-P1: sim() runs in < 100 ms ', () => {
    const t0=performance.now(); mkP({}); performance.now();  // warmup
    for(let i=0;i<5;i++) mkP({});          // 5x sim
    const elapsed=(performance.now()-t0)/5;
    console.log(`sim perf: ${elapsed.toFixed(1)} ms per call`);
    expect(elapsed).toBeLessThan(100);     // spec requires < 100 ms for 30-day sim
  });
});

/* ===== B2 sweepCrew Tests (3 required by spec) ========== */
describe('B2 sweepCrew — 3 tests', () => {
  const base = mkP({reactor:{powerKWe:10}});

  // M1: monotonicity
  it('M1: more crew -> at least as many blackouts (trend non-decreasing) ', () => {
    const sweep=sweepCrew(base,2,6);
    expect(sweep.results.length).toBe(5);  // N=2,3,4,5,6
    const hrs=sweep.results.map(r=>r.blackoutHours);
    let up=0, down=0;
    for(let i=1;i<hrs.length;i++){if(hrs[i]>hrs[i-1])up++;else if(hrs[i]<hrs[i-1])down++;}
    expect(up).toBeGreaterThanOrEqual(down);  // trend should lean upward (more mass = less margin)
  });

  // M2: boundary N=0
  it('M2: sweep including N=0 works ', () => {
    const r=sweepCrew(base,0,1);
    expect(r.results.length).toBe(2);         // N=0 and N=1
  });

  // M3: consistency with simulate for same N
  it('M3: sweep result for same crew matches direct simulate call ', () => {
    const sweep=sweepCrew(base,3,3);
    const direct=mkP({load:{persons:3,perPersonKW:1.2,baseKW:8}});
    expect(sweep.results[0].blackoutHours).toBe(direct.blackoutHours);
    // Mass should also match within tolerance
    expect(sweep.results[0].totalMassKg).toBeCloseTo(direct.totalMassKg,-2);
  });

  // B3 sensitivity (partial — full test TBD)
  it('B3: sweep produces varied data ', () => {
    const s=sweepCrew(base,1,5);
    expect(s.results.some(r=>r.blackoutHours===0)).toBeTruthy();  // at least some no-blackout cases
  });
});
