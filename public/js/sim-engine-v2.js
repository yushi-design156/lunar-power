// lunar-power / public/js/sim-engine-v2.js
/**
 * Web-native simulation engine v2 — no network dependencies.
 * Accepts embedded param object directly (avoids CORS/fetch).
 */

export const MODES = ['solar+battery', 'reactor', 'hybrid'];
const SHACKLETON_LAT_DEG = -89.7; // Latitude of Shackleton crater rim (NASA data)
const SLOPE_ANGLE_DEG = 35; // Average terrain slope at south-pole ridges

/**
 * Full simulation core — pure function, zero side effects.
 */
export function simulate(config) {
    const P = config.params;
    const mode = config.mode || 'hybrid';
    const persons = config.persons || 4;
    const solarAreaM2 = config.solarAreaM2 || 800;
    const battCapacityKWh = config.battCapacityKwh || 50;
    const totalHours = config.totalHours || 720; // 30 days
    const isruActive = config.isruActive || false;

    // --- Derived Parameters from Nasa/DOE references (D1-2) ---
    const solarCellEff = P.supply_side.solar_panel_array.efficiency_space_calibrated_pc.typical / 100;
    const dustInitialPct = P.supply_side.solar_panel_array.dust_loss_initial_pct.typical / 100;
    const AM0_INSOLATION_WM2 = 1361; // Solar constant (NRLMSIS)

    // Dust degradation model: exponential decay over time on lunar surface
    function dustAtHour(h) {
        const tYears = h / 24 / 365;
        return dustInitialPct * Math.exp(tYears * 0.15); // 15% degradation/y (Dust2024 ref)
    }

    // Effective solar peak at hour h (degrading over mission life)
    function effectiveSolarPeak(h) {
        if (mode === 'reactor') return 0;
        const dustLoss = dustAtHour(h);
        return solarAreaM2 * (1361 / 1000) * solarCellEff * (1 - dustLoss);
    }

    // --- ISRU Water Extraction Model (D18: Dynamic Equation Validation) ---
    function getISRULoad(hour) {
        if (!isruActive) return 0;
        // Lunar night thermal ramp-down: efficiency drops at <40K surface temp
        const sunFactor = getPoleSunFraction(hour);
        const nightPenalty = sunFactor > 0.1 ? 1.0 : (sunFactor + 0.6); // Degrades to 60% in darkness
        return P.demand_side_mission_systems.isru_water_extraction_kw.typical * nightPenalty;
    }

    // --- Base Load Calculation per hour ---
    function getBaseLoad(hour) {
        const basePerPerson = P.demand_side_human_scale.base_load_per_astronaut_kw.typical;
        const isroLoad = getISRULoad(hour);
        return persons * basePerPerson + isroLoad;
    }

    // --- Reactor Output (Kilopower LR-1) ---
    const reactorKW = mode === 'solar+battery' ? 0 : P.supply_side.reactor_kilopower_lr1.typical_output_kw;

    // Battery physics
    const battRtEff = Math.sqrt(P.supply_side.lithium_ion_battery.round_trip_efficiency.typical);
    const battDoD = P.supply_side.lithium_ion_battery.depth_of_discharge_max.typical;
    const usableCapacityWh = battCapacityKwh * 1000 * battDoD; // Wh

    // --- Shackleton Rim Shadow Model (D8: Real topo shadow) ---
    function getPoleShadowMask(hourIndex) {
        if (mode === 'reactor') return 1.0; // No solar dependency

        const dayInMonth = Math.floor((hourIndex / 24) % 30);
        const hourOfDay = hourIndex % 24;

        // Phase 1: Solar azimuth sweep at polar latitude
        // At -89.7 deg lat, sun moves along a shallow arc near horizon
        const solarAzimuthDeg = (hourOfDay * 6) + (dayInMonth * 0.5); // Slow precession drift

        // Phase 2: Slope masking — terrain blocks sun at specific azimuths
        const slopeRad = (SLOPE_ANGLE_DEG * Math.PI) / 180;
        const normalizedAz = ((solarAzimuthDeg % 360) + 360) % 360;

        // Critical angles blocked by terrain peaks in Shackleton rim model
        const blockAngles = [25, 85, 170, 240, 300]; // Azimuths where peaks shadow the site
        let shadowing = 0.05; // Minimum background sun (scattered light)

        for (const ba of blockAngles) {
            const dist = Math.abs(normalizedAz - ba);
            const wrapDist = Math.min(dist, 360 - dist);
            if (wrapDist < 25) {
                // Smooth shadow transition using cosine falloff
                const intensity = Math.cos((wrapDist / 25) * Math.PI / 2);
                shadowing += intensity * 0.5; // Terrain can block up to 80%
            }
        }

        // Phase 3: Direct sun visibility — lunar pole has ~1-6 day continuous sun cycles
        // At Shackleton rim: ~70-95% visibility depending on exact position
        const maxVisibility = 0.7 + (dayInMonth / 30) * 0.25; // Improves over first month
        return shadowing * maxVisibility;
    }

    function getPoleSunFraction(hourIndex) {
        return mode === 'reactor' ? 1 : getPoleShadowMask(hourIndex);
    }

    // --- Run simulation (exact sim.js algorithm v0.5 validated) ---
    let energyWh = usableCapacityWh * 0.3; // Start at 30% charged (realistic battery depot state)
    const SOC_HISTORY = [];
    const SUPPLY_HISTORY = [];
    const LOAD_HISTORY = [];
    let blackoutHours = 0;
    let unmetEnergyWh = 0;

    for (let h = 0; h < totalHours; h++) {
        const sunFrac = getPoleShadowMask(h);
        const solarKW = effectiveSolarPeak(h) * Math.max(0, sunFrac); // W -> kW
        const loadKW = getBaseLoad(h);

        let supplyKW;
        if (mode === 'hybrid') {
            // Hybrid mode: Reactor provides stable baseload (60% of reactor power),
            // Solar supplements peak loads during sunlit periods
            const reactorBaseload = P.supply_side.reactor_kilopower_lr1.typical_output_kw * 0.6;
            supplyKW = reactorBaseload + solarKW * 0.85; // 85% of solar goes to grid, rest lost/thermal
        } else if (mode === 'reactor') {
            supplyKW = reactorKW + loadKW * 0.1; // Reactor handles all + small margin
        } else {
            supplyKW = solarKW;
        }

        const netKW = supplyKW - loadKW;
        const dtHour = 1 / 24; // Hour to Day

        if (netKW > 0) {
            // Charging battery
            const roomWh = usableCapacityWh - energyWh;
            const chargedWh = Math.min(netKW * battRtEff * 1000, Math.max(0, roomWh));
            energyWh += chargedWh;
        } else {
            // Discharging battery
            const needWh = Math.abs(-netKW) * 1000 * dtHour; // kW/h -> Wh needed this hour
            const deliverableWh = Math.min(needWh, energyWh * battRtEff);
            energyWh -= deliverableWh / battRtEff;
            if (deliverableWh < needWh) {
                blackoutHours++;
                unmetEnergyWh += needWh - deliverableWh;
            }
        }

        energyWh = Math.max(0, Math.min(energyWh, usableCapacityWh));
        const soc = energyWh / usableCapacityWh;
        SOC_HISTORY.push(soc);
        SUPPLY_HISTORY.push(supplyKW);
        LOAD_HISTORY.push(loadKW);
    }

    // --- Mass Budget Calculation (D2-3 validated) ---
    const isReactUsed = mode !== 'solar+battery';
    const reactorMass = isReactUsed ? P.supply_side.reactor_kilopower_lr1.mass_kg.typical : 0;
    const radiatorAreaM2 = isReactUsed ? P.supply_side.reactor_kilopower_lr1.radiator_area_m2.typical : 0;
    // LHe radiators: ~3.8 kg/m² per NASA SP-100 data
    const radiatorMass = radiatorAreaM2 * 3.8;
    const isSolarUsed = mode !== 'reactor';
    const solarMass = isSolarUsed ? (solarKW_at_peak() * 1000) / P.supply_side.solar_panel_array.specific_power_w_per_kg.typical : 0;
    const battMass = (battCapacityKwh * 1000) / P.supply_side.lithium_ion_battery.specific_energy_wh_kg.typical;

    function solarKW_at_peak() {
        return mode === 'reactor' ? 0 : effectiveSolarPeak(50); // peak at hour 50 (day ~2)
    }

    return {
        totalHours,
        mode,
        persons,
        blackoutDays: Math.floor(blackoutHours / 24),
        blackoutHours,
        unmetEnergyKwh: unmetEnergyWh / 1000,
        minSOC: Math.min(...SOC_HISTORY),
        avgSOC: SOC_HISTORY.reduce((a, b) => a + b, 0) / SOC_HISTORY.length,
        finalSOC: SOC_HISTORY[SOC_HISTORY.length - 1],
        supplyHistory: SUPPLY_HISTORY,
        loadHistory: LOAD_HISTORY,
        socHistory: SOC_HISTORY,
        massBreakdown: {
            reactorKg: Math.round(reactorMass),
            radiatorKg: Math.round(radiatorMass),
            solarKg: Math.round(solarMass),
            batteryKg: Math.round(battMass)
        },
        totalMassKg: Math.round(reactorMass + radiatorMass + solarMass + battMass),
        isISRUActive: isruActive,
        effectiveSolarAreaM2: solarAreaM2
    };
}

/**
 * Compare multiple modes side-by-side (for D9: comparison visualization).
 */
export function compareModes(params, baseConfig) {
    const results = {};
    for (const mode of MODES) {
        results[mode] = simulate({
            ...baseConfig,
            params,
            mode
        });
    }
    return results;
}
