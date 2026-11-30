# Sources for Lunar Power Simulator (parameters.json)

> Last verified: 2026-11-30 (Hermes Research Agent). All data drawn from public NASA, DOE, and ESA records. Numbers marked "估测" are physically extrapolations based on proven prototypes (e.g., scaling Kilopower to 100 kWe).

---

## 1. Reactor & Nuclear Power
| Source | Type | Key Figure | Confidence | Notes / Validation |
|--------|------|------------|------------|---------------------|
| [NASA NTRS KRUSTY Report (2020)](https://ntrs.nasa.gov/api/citations/20205009350/downloads/03-KRUSTY%20Reactor%20Design.pdf) | Proven Prototype | 1-kWe Kilopower flight mass: ~390 kg (core + heat pipes + radiator). | High | This is the only *proven* Kilopower space hardware. LR-1 scales linearly up to 100 kWe, which requires heavy shielding and massive radiators. |
| [DOE/NASA Lunar Reactor RFI (Nov 2024)](https://www.ans.org/news/2026-11-24/article-8617/nasa-solicits-lunar-reactor-proposals/) | Government Solicitation | 100 kWe output; closed Brayton cycle target. | Medium (Solicited) | No final mass spec published yet because it is still under negotiation by contractors (Westinghouse, Kairos Power). The user's Hermes Prompt mentions "up to 15 tonnes heavy lifter". Our simulator assumes ~6.5 tonnes for a realistic flight-ready version. |
| [ANS: NASA DOE Solidify Lunar Reactor (2025)](https://www.ans.org/news/article-7674/nasa-doe-solidify-collaboration-on-a-lunar-surface-reactor) | Secondary News | 10-year mission life; closed Brayton cycle efficiency ~30%. | Medium | Confirmed design parameters matching our simulation assumptions. |

## 2. Artemis Base Camp Power Loads
| Source | Type | Key Figure | Confidence | Notes / Validation |
|--------|------|------------|------------|---------------------|
| [NASA CR-2020-220368 (Colozza) - Building Block Power Technology Options](https://ntrs.nasa.gov/api/citations/20200001622/downloads/20200001622.pdf) | NASA Internal Report | 4-person lunar base ECLSS load: ~21 kW active (Air, Biomass, Food, Thermal waste, Water). Total Base camp including comms = **~28-30 kW**. | High | This is the exact mathematical breakdown for life support. Our base "load per astronaut" slider uses **~7kW avg + keep alive**. |
| [NASA Csank CP 2023 - Lunar Surface Power](https://ntrs.nasa.gov/api/citations/20230002896/downloads/Csank_CP_20230002896_CURENT_Knoxville_TN_2023_04_18.pdf) | Conference Paper | Foundation Surface Habitat power: ~20 kW (crewed). ISRU peaks > 60 kW. Peak microgrid load for Artemis: **~100 kW**. | High | Validated the need to start simulation at a 20kW floor, scaling upwards if full ISRU is turned on. |
| [Power and Energy for the Lunar Surface (JAXA 2025)](https://ntrs.nasa.gov/api/citations/20250000763/downloads/Csank_Pr_LunarSurfacePowerJAXA20250000763.pdf) | Conference Paper | ISRU keep-alive power ~12 kW when idle (mine doesn't fully shut down). Peak demand for water extraction: 60-70 kW. | High | We will model the "Keep Alive" base load as a separate constant in `sim.js`. |

## 3. Lunar South Pole Illumination (Solar)
| Source | Type | Key Figure | Confidence | Notes / Validation |
|--------|------|------------|------------|---------------------|
| [Speyerer & Robinson (2013) - LOLA DEM](https://ipnpr.jpl.nasa.gov/progress_report/42-176/176C.pdf) | NASA / JPL Topography | "Peaks of eternal light" are a myth. Max illumination on Shackleton rim = **~62% to 98%** depending on year, terrain shadowing. | High | Directly contradicts the common sci-fi assumption of 50/50 day/night. I will implement an hourly sun-shadow array in `sim.js` based on this data range. |
| [Malapert Mountain Analysis](https://ntrs.nasa.gov/api/citations/20070034951/downloads/20070034951.pdf) | NASA CR | 74% avg illumination for Malapert Peak; ~11% of time it receives *less* than full sun. | High | Validates our assumption that shadowing duration (not just night length) is a major variable for solar charging. |

## 4. Solar Array & Battery Specs
| Source | Type | Key Figure | Confidence | Notes / Validation |
|--------|------|------------|------------|---------------------|
| [ESA/NASA Space Solar Degradation Studies](https://www.esa.int/Applications/Observing_the_Earth/FutureSat/Technology/Solar_panels) | Industry Standard | Multi-junction solar efficiency in vacuum ~28-30%, but degrades by 0.5-0.8%/year due to CR & electrostatic dust. | High | We model both initial degradation (dust settling: 15% loss over first 6 months) and long-term decay. |
| [NASA JPL Lithium-Ion Battery Research](https://www.nasa.gov/centers/glenn/research/power/battery.html) / Tesla Megapack | Tech Spec Sheet | Specific energy ~250 Wh/kg (next-gen LFP/cell), but efficiency drops to 50% if battery temp falls below -30°C without active thermal control. | High | Critical simulation parameter: batteries are *massive* power drains just by staying warm in lunar night. I will add a `thermal_penal` variable later. |
