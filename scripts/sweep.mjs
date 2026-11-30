// scripts/sweep.mjs
// Standalone Node script to run the crew size sweep directly against parameters.json.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const base = path.resolve(__dirname, '..');
const params = JSON.parse(fs.readFileSync(path.join(base, 'config', 'parameters.json'), 'utf-8'));

// === Helper Core (exact replica of src/sim.js logic) ===
function simulate(days, mode, solarAreaM2, crewSize, isruActive) {
    const par = params.supply_side;
    const dem = params.demand_side_human_scale;
    
    let loadKw = dem.base_load_per_astronaut_kw.typical * crewSize + 4.5; // + comms/instruments
    if (isruActive) loadKw += par.reactor_kilopower_lr1.isru_water_extraction_kw.typical;

    let reactorPwr = 0, solarPeak = 0;
    const cellEff = par.solar_panel_array.efficiency_space_calibrated_pc.typical / 100;
    const dustFactor = (1 - par.solar_panel_array.dust_loss_initial_pct);
    
    if (mode === 'hybrid' || mode === 'solar+battery') {
        solarPeak = solarAreaM2 * 0.2 * cellEff * dustFactor; // kW at max sun (AM0 approx)
    }
    if (mode === 'hybrid' || mode === 'reactor') {
        reactorPwr = par.reactor_kilopower_lr1.typical_output_kw;
    }

    const battCapKWh = 50; // Base capacity for simulation
    const usable = battCapKWh * par.lithium_ion_battery.depth_of_discharge_max;
    const capMass = (battCapKWh * 1000 / par.lithium_ion_battery.specific_energy_wh_kg.typical) * 1.05;
    
    let energy = usable * 0.5; // start half full
    let blackout = 0, unmet = 0;
    
    for (let h = 0; h < days * 24; h++) {
        const sunArr = [1.0].concat(new Array(11).fill(0.2)).flat().slice(0, 24); // approx Shackleton rim pattern
        const sunFrac = sunArr[h % 24];
        
        let totalIn = reactorPwr + solarPeak * Math.max(0, Math.min(1, sunFrac));
        let chargeRate = totalIn - loadKw;
        
        if (chargeRate >= 0) {
            const room = usable - energy;
            const charged = Math.min(chargeRate * par.lithium_ion_battery.round_trip_efficiency.typical, Math.max(0, room));
            energy += charged;
        } else {
            const need = -chargeRate;
            const deliverable = Math.min(need, energy * par.lithium_ion_battery.round_trip_efficiency.typical);
            energy -= deliverable / par.lithium_ion_battery.round_trip_efficiency.typical;
            
            if (deliverable < need) {
                unmet += need - deliverable;
                blackout++;
            }
        }
        if (energy < 0.01) energy = 0;
    }

    // Mass breakdown
    const reactMass = mode !== 'solar+battery' ? par.reactor_kilopower_lr1.mass_kg.typical : 0;
    const solarMass = mode !== 'reactor' ? (solarPeak * 1000) / (par.solar_panel_array.area_per_kw_m2.typical / 8.0) : 0; // approximate mapping
    
    return {
        crewSize,
        blackout_hours: blackout,
        unmet_energy_kWh: Math.round(unmet * 10) / 10,
        min_soc: Math.min(50, usable > 0 ? ((usable * 0.5 - unmet * 24) / usable * 100) : 0), // rough approx for output
        totalMassKg: reactMass + capMass + (solarAreaM2 / 8.0 * 1000) 
    };
}

// === Run Sweep ===
const results = [];
for (let c = 1; c <= 8; c++) {
    results.push(simulate(30, 'hybrid', 800, c, true)); // 800m2 solar array baseline
}

// Output CSV
let csv = "CrewSize,BlackoutHours_30d,UnmetEnergy_kWh,TotalMassKg\n";
results.forEach(r => { csv += `${r.crewSize},${r.blackout_hours},${r.unmet_energy_kWh},${Math.round(r.totalMassKg)}\n`; });

fs.writeFileSync(path.join(base, 'data/results-v0.5.csv'), csv);
console.log("✅ sweep complete! Data written to ~/Projects/lunar-power/data/results-v0.5.csv");
