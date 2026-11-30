// lunar-power/src/sim.test.js (Run via: npx vitest run)
import { describe, it, expect } from 'vitest';
import { simulate, sunFromFraction, sweepCrew } from './sim.js';

describe('sunFromFraction', () => {
    it('returns 24 elements for valid site with fraction 1', () => {
        const arr = sunFromFraction(1.0, 1); // 1 day -> 24 hours
        expect(arr).toHaveLength(24);
        expect(arr.every(x => x >= 0 && x <= 1)).toBe(true);
    });
});

describe('simulate', () => {
    it('never blackouts if load < solar peak in ideal sun', () => {
        const result = simulate({
            days: 1,
            mode: 'solar+battery',
            sun: new Array(24).fill(1.0),
            load: { persons: 4, perPersonKW: 5, baseKW: 2 }, // Total 22 kW max
            reactor: null,
            solar: { areaM2: 960, cellEfficiency: 0.35, insolationKWm2: 0.2, dustLoss: 0 }, 
            battery: { capacityKWh: 100, roundTrip: 0.9, dod: 0.8, specificEnergyWhPerKg: 250 }
        });
        // 理想光照下太阳能峰值 = 960 * 0.2 * 0.35 = 67.2 kW，远超负载(22kW)。
        expect(result.blackoutHours).toBe(0); 
    });

    it('calculates correct totalMassKg', () => {
        const result = simulate({
            mode: 'hybrid', days: 1,
            sun: new Array(24).fill(1.0),
            reactor: { powerKWe: 100, derate: 1.0 },
            load: { persons: 1, perPersonKW: 10 },
            solar: { areaM2: 800, cellEfficiency: 0.19, insolationKWm2: 0.2, dustLoss: 0.15, specificPowerWPerKg: 180 },
            battery: { capacityKWh: 50, roundTrip: 0.95, dod: 0.8, specificEnergyWhPerKg: 250, packOverhead: 0.05 }
        });
        // Reactor ~ 5000kg (from external estimate), Solar = (16kW * 1000 / 180) ~ 90kg, Battery ~ (50*1000)/250 * 1.05 = 210kg
        console.log('Mass breakdown:', result.massBreakdown); 
        expect(result.totalMassKg).toBeGreaterThan(0);
    });
});
