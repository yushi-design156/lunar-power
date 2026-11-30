/**
 * src/exporter.js (Day 16-18)
 * Exporter / PowerAtlas Mapping Logic.
 * Converts raw simulator results into the `Person -> Need -> Supplier` structure 
 * required by the main power-atlas engine for cross-platform analysis.
 */

export function mapToPowerAtlas(simResult, config) {
    // 1. Map Person (Human load)
    const persons = config.persons;
    const perPersonLoad = simResult.load.slice(0, 24).reduce((a,b)=>a+b) / 24 / persons;

    // 2. Map Need (Electrical needs for ECLSS + Housing + ISRU)
    const needs = [];
    if (config.isruActive) needs.push({ type: 'isru_water_extraction_kw', kw: simResult.load.reduce((a,b)=>Math.max(a, b)) - (perPersonLoad * persons), base: true });
    needs.push({ type: 'eclss_keepalive_kw', kw: perPersonLoad * 0.4 * persons, base: true });
    needs.push({ type: 'habitats_heating_kw', kw: perPersonLoad * 0.3 * persons, base: true });

    // 3. Map Supplier & Chokepoints (Reactors/Solar arrays vs Battery)
    const suppliers = [];
    
    // Core chokepoint detection (Day 15/25 analysis logic)
    let isCriticalBlackout = simResult.blackoutHours > 0;

    if (!isCriticalBlackout && config.mode === 'hybrid') {
        suppliers.push({ id: 'reactor-Kilopower-LR1', type: 'nuclear_reactor', baseline_kw: 100 });
        suppliers.push({ id: 'solar-array-800m2', type: 'photovoltaic', initial_area_m2: 800 });
    } else if (config.mode === 'solar+battery') {
        suppliers.push({ id: 'reactor-Kilopower-LR1', type: 'nuclear_reactor', baseline_kw: 0 }); // Depricated/Idle in this mode
        suppliers.push({ id: 'solar-array-800m2', type: 'photovoltaic', initial_area_m2: 800, isPrimaryChokepoint: true });
    }

    return {
        baseConfig: config,
        powerBudget: { totalMassKg: simResult.totalMassKg, batteryCapacityKwh: 50 }, // Use actual battery cap calculation here if needed
        suppliers,
        needs,
        constraints: [
            `blackout_hours_${simResult.blackoutHours > 60 ? 'FAIL' : 'PASS'}`,
            `total_mass_${simResult.totalMassKg}_kg`,
            `min_soc_${Math.floor(simResult.minSOC * 100)}%`
        ]
    };
}

/** Utility: Format as a Power Atlas compatible JSON object for import via atlas import CLI */
export function exportAtlasJSON(simResult, config) {
    const data = mapToPowerAtlas(simResult, config);
    return JSON.stringify(data, null, 2);
}
