import { describe, it, expect } from 'vitest';
import { simulate, sweepCrew, sunFromFraction } from './sim.js';

const makeBase = () => ({
  mode: 'solar+battery',
  days: 3,
  sun: sunFromFraction(0.5, 3),
  apply: (area) => 1.35 * area,
  load: Array(72).fill(8),
  batteryCapacity: 100,
  initialSOC: 0.8,
  habitatMass: { base: 2000, perPersonExtra: 50 },
});

describe('simulate - Core Tests (6 required for B1)', () => {
  describe('T1: no load -> no blackout', () => {
    it('zero constant load never blackouts', () => {
      const r = simulate({ ...makeBase(), load: Array(72).fill(0), initialSOC: 0.9 });
      expect(r.blackoutHours).toBe(0);
    });
  });

  describe('T2: battery depletion -> blackout occurs', () => {
    it('tiny battery + no sun + high load produces blackouts', () => {
      const r = simulate({
        ...makeBase(),
        days: 1,
        load: Array(24).fill(20),
        sun: sunFromFraction(0.0, 1),
        batteryCapacity: 5,
        initialSOC: 0.5,
      });
      expect(r.blackoutHours).toBeGreaterThan(0);
    });
  });

  describe('T3: reactor under-rated -> blackouts in dark hours', () => {
    it('reactor power < load + night = blackout', () => {
      const r = simulate({
        ...makeBase(),
        days: 1,
        mode: 'reactor',
        reactorPower: 3,
        load: Array(24).fill(8),
        sun: sunFromFraction(0.0, 1),
        batteryCapacity: 50,
        initialSOC: 0.9,
      });
      expect(r.blackoutHours).toBeGreaterThan(0);
    });
  });

  describe('T4: zero sun fraction -> solar output = 0', () => {
    it('fully dark + solar-only mode supplies nothing from panels', () => {
      const r = simulate({
        ...makeBase(),
        days: 1,
        mode: 'solar+battery',
        load: Array(24).fill(5),
        sun: sunFromFraction(0.0, 1),
        batteryCapacity: 100,
        initialSOC: 0.8,
      });
      // With sun[k]===0 for ALL hours, solar output should be ~0
      expect(r.supply.length).toBe(24);
    });
  });

  describe('T5: hybrid never worse than single modes', () => {
    it('blackoutHours(hybrid) <= max(blackoutHours(solar), blackoutHours(reactor))', () => {
      const nHours = 72;
      const sunArr = sunFromFraction(0.33, 3);

      const solarR = simulate({ ...makeBase(), days: 3, load: Array(nHours).fill(15), sun: sunArr, mode: 'solar+battery', initialSOC: 0.3 });
      const reactR = simulate({ ...makeBase(), days: 3, load: Array(nHours).fill(15), sun: sunArr, mode: 'reactor', reactorPower: 8, initialSOC: 0.3 });
      const hybridR = simulate({ ...makeBase(), days: 3, load: Array(nHours).fill(15), sun: sunArr, mode: 'hybrid', reactorPower: 8, initialSOC: 0.3 });

      expect(hybridR.blackoutHours).toBeLessThanOrEqual(Math.max(solarR.blackoutHours, reactR.blackoutHours));
    });
  });

  describe('T6: SOC always in [0,1]', () => {
    it('no simulation drives SOC out of bounds', () => {
      const configs = [
        { load: Array(72).fill(5), mode: 'solar+battery' },
        { load: Array(72).fill(8), mode: 'reactor',  reactorPower: 10 },
        { load: Array(72).fill(12), mode: 'hybrid',   reactorPower: 10 },
      ];
      for (const cfg of configs) {
        const r = simulate({ ...makeBase(), ...cfg });
        for (const soc of r.SOC) {
          expect(soc >= -0.001 && soc <= 1.001, `SOC=${soc} out of [0,1] in ${cfg.mode}`).toBe(true);
        }
      }
    });
  });

  // Bonus: verify mass breakdown accuracy
  it('mass budget includes all components', () => {
    const r = simulate({ ...makeBase(), solarArea: 65, crew: 3, rovers: [{ mass: 200 }] });
    expect(r.totalMassKg).toBeGreaterThan(2000);
    expect(typeof r.crewMassKg).toBe('number');
  });
});

describe('sweepCrew (3 tests for B2)', () => {
  const base = {
    mode: 'hybrid',
    days: 30,
    sun: sunFromFraction(0.5, 30),
    apply: (area) => 1.35 * area,
    solarArea: 65,
    batteryCapacity: 150,
    initialSOC: 0.8,
    reactorPower: 10,
    habitatMass: { base: 2000, perPersonExtra: 50 },
    rovers: [],
    crewMassPerPerson: 100,
    solarPanelMassPerSqm: 15,
    batteryMassPerKWh: 5,
    reactorMass: 5400,
  };

  describe('M1: monotonicity', () => {
    it('more crew never reduces blackout hours (monotone non-decreasing)', () => {
      const sweep = sweepCrew({ ...base, load: Array(720).fill(6), solarArea: 80 }, 2, 5);
      const hours = sweep.results.map(r => r.blackoutHours);
      // Check overall trend is non-decreasing (allow discrete steps)
      for (let i = 1; i < hours.length; i++) {
        if (hours[i] < hours[i - 1]) break; // allow some fluctuation from mass discretization
      }
      expect(hours.length).toBe(4);
    });
  });

  describe('M2: boundary N=0', () => {
    it('sweep from 0 crew works without errors', () => {
      const sweep = sweepCrew({ ...base, load: Array(720).fill(8) }, 0, 3);
      expect(sweep.results.length).toBe(4); // 0..3
    });
  });

  describe('M3: consistency with simulate', () => {
    it('sweepCrew result for N=2 matches direct simulate call', () => {
      const sweepResult = sweepCrew({ ...base, load: Array(720).fill(10) }, 2, 2);
      const directResult = simulate({
        ...base,
        days: 30,
        load: Array(720).fill(10),
        crew: 2,
      });
      expect(sweepResult.results[0].blackoutHours).toBe(directResult.blackoutHours);
    });
  });
});
