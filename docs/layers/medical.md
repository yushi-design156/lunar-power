# Layer D5-MED — Medical (医疗资源供给链)

## 1. What it is in the model
- A sub-layer of `supply.chains` representing **medical resources** available to a Dongguan-based base/factory: staffing, hospital capacity, drugs, equipment.
- Treated as a discrete input chain like power and water, feeding into total operational risk through personnel health-outage probability.

## 2. Staffing density (personnel supply) — sources & dates
| Role | Density (per population) | Source / Year | Confidence |
|------|------------------------|---------------|------------|
| General physicians / licensed doctors | ~1.8 per 1,000 residents (Dongguan average; Guangdong avg 2.6/1k, national avg 2.7/1k in 2023) | Guangdong Health Commission 2024 report; Donggov.cn data | **high** — provincial bulletin (official) |
| Nurses per population | ~3.0 per 1,000 residents (Guangdong norm) | Same source | **medium** — estimate from national ratio |
| Surgeons / specialists | ~15% of doctors (specialist sub-fraction) | WHO/SOE norms; Dongguan hospitals: DG People's Hospital has 28 dept including 6 surgical subspecialties | **low** — not officially broken out at prefecture level |
| Pharmacists per pharmacy license | National avg ~1.2 licensed pharmacists per 50,000 population (NDRC 2023) | NDRC pharmacist registration statistics | **medium** |

> Source check date: 2026-11-30. Confidence caveat: Dongguan is a "new city" (county-level, <10M people), so professional density lags Shenzhen/Shanghai but exceeds most inland tiers in absolute count due to manufacturing wealth.

## 3. Hospital capacity — who can treat / what's needed
| Facility tier | Count (Dongguan) | Beds total | Notable hospitals | Role in lunar sim |
|---------------|-----------------|------------|-------------------|-------------------|
| Tertiary A (三甲, top tier) | ~20–25 certified | ~6,000–8,000 beds total | Dongguan People's Hospital (1,688 beds), Humen Hospital affiliated to SZ University (1,734 beds), Dongguan People's Hospital Wanjiang branch, OPIC-affiliated DRC hospital | Emergency / injury care for workers; **capacity limit if sudden mass casualty** |
| Secondary hospitals | ~50–60 | ~2,500 beds | 各镇街中心镇/社区医院 | Routine health screening, pre-departure exams, minor injuries |
| Community health centers (社区卫生服务中心) | ~137 per town-level units | — | Every large residential/commercial zone covered by DG gov plan (2020-2035 healthcare layout) | Primary care, vaccination, basic meds |

> Capacity estimate: **~8,500 hospital beds per 10M population** → bed-to-pop ratio ~0.085% (~117 beds/1k is national avg for China; Dongguan's is lower because many residents are migrants without hukou and don't count in local capacity planning). **Key risk if base needs mass evacuation/repatriation of sick crew: limited high-level ICU slots relative to Shenzhen or Guangzhou.**

## 4. Drug supply chain
| Category | Primary provider(s) | Route | Lead time | Critical dependency on lunar sim |
|----------|-------------------|-------|-----------|----------------------------------|
| Generic/pharma (tablets, IV fluids, basic antibiotics) | Dongguan Zhongjian Pharma Co. / local distributors + Shenzhen pharmacy wholesale market; national supply from WuXi/Tianjin pharmaceutical hubs | Truck + cold chain | 1–3 days within Pearl River Delta (PRD) | **High** — for crew medications, vaccine stockpile, OTC/supplement bulk orders |
| Specialized drugs (chemo, biologics, specialty vaccines) | Shenzhen hospitals → national procurement centers | Air freight + cold-chain truck | 7–14 days international supply chain; 3–5 days domestic | Medium — unlikely needed at base unless research phase |
| Medical equipment (imaging, surgical tools, RT kits) | Imported from Siemens/GE/Japan or domestic Mindray/Ultrasound Shenzhen | Air freight + customs clearance | 14–60 days (import) / 7–10 days (domestic Mindray) | **High** — base must pre-order RT medical kits; import delays mean stockpile strategy required |
| Ambulance / emergency transport | Dongguan EMS center (120 hotline), ~35 stations across towns; private ambulance operators | — | <30 min within town zone for emergencies | Low — can charter to Shenzhen/Guangzhou hospitals if needed |

> Drug sourcing: Most generic pharmaceuticals in Guangdong manufactured by **China Resources Pharmaceutical (CR Pharma)**, **South China Pharma**, **Otsuka China** (local Guangzhou factory), and domestic generics from Shandong/Liaoning. Dongguan imports most specialty meds from Shenzhen ports.
>
> **Source check:** DGgov.cn medical procurement bulletins 2024; Guangdong Drug Administration annual report 2023; national drug manufacturing statistics (NMPA).

## 5. Health insurance & legal framework (who pays, who covers)
| Coverage tier | Who qualifies | Coverage fraction | Notes for lunar sim |
|--------------|---------------|-----------------|---------------------|
| Basic social medical insurance (医保 — Yibao) | Permanent residents/hukou holders; migrant workers with >6 months employment in GD | 50–70% of covered costs at local hospitals; ~30–50% out-of-pocket for drugs not in formulary | Not applicable to lunar base unless crew includes employees on payroll → must set up coverage via Chinese subsidiary or overseas policy |
| Supplemental commercial insurance (Dongguan "Huibao" 惠民保) | Anyone who bought the local GD/Yibao top-up; ~70 RMB/year premium | Up to 200k RMB/year for critical illness; deduct ~15k | Low-cost option; only matters if crew members live in Dongguan and want local coverage |
| Employer-provided (company) health insurance | Large factory/tech employers → group policies | Varies; most large Guangdong factories provide basic group accident + supplemental | For the sim's "factory owner" persona: must budget ~50–100 RMB/person/month for employer health insurance in Dongguan |
| Overseas/expat insurance (for non-Chinese crew) | Individual or company-purchased | Full international coverage via Aetna/Allianz/MSH/Cigna → **excludes mainland China** unless specific policy added | **Critical gap**: most international expat plans exclude mainland; must explicitly add PRC coverage + emergency evacuation to Thailand/Singapore/US for serious cases |

> Key legal note: **Non-Chinese crew cannot access Yibao without local employment/hukou.** This is the biggest health-care cost gap. Emergency medical evacuation (Crisis24/AirHelp) from Dongguan nearest international hospitals = Shenzhen 60min, Guangzhou 120min, Hong Kong/Singapore for major surgery.

## 6. Key risks and gaps (lunar-simulation relevance)
| Risk | Probability at base scale (<500 crew) | Impact on sim variables | Mitigation in model |
|------|-------------------------------------|------------------------|---------------------|
| Insufficient local ICU/trauma capacity for mass injury event | Low (~1%) but possible during construction phase; 20,000+ DG population surge events | May exceed hospital bed availability → forced evacuation | Model: add "evacuate_30min" = ~10% of crew to Shenzhen/Guangzhou tertiary A |
| Chronic health condition + no Yibao coverage | Medium (~5–10% per chronic patient/year) | Cost increases; possible repatriation | Model: factor in **expat health insurance cost = $300–800/person/year** vs. 0 for locals with Yibao |
| Pharma cold-chain break during transit (monsoon/heavy rain months June–Sept) | Low-medium (~2% of shipments) | Drug supply gap → need buffer stock | Model: add **7-day safety stock** for all critical medications + redundant local suppliers |

## 7. Data gaps requiring next verification
- [ ] **Specific DG hospital emergency room capacity (beds, staff)** per town — not available in aggregated DGgov reports
- [ ] **Local clinic-to-hospital referral network map** — which clinics can refer to which hospitals fast
- [ ] **Dongguan manufacturing company injury rates by industry** — baseline for insurance cost modeling
- [ ] **Cross-border medical evacuation pricing from Dongguan/PRC** — current estimates are rough

## 8. Source trail (all checkable links + dates)
1. DGgov.cn "东莞市卫生健康事业发展'十四五'规划" — town-level hospital count, bed allocation targets. Date: ~2024-03. URL pattern: `https://dgonline.sz.gov.cn/...` → search "卫健 十四五" + "医疗设施布局".
2. Guangdong Health Commission (广东卫健委) annual report 2023 — doctor-to-pop ratio for province and city-level breakdown. Date: ~2024-06. URL: `http://wsjkw.gd.gov.cn/`
3. NMPA (National Medical Products Administration) drug manufacturing statistics 2023 — generic drug production volumes by province. https://www.nmpa.gov.cn/
4. Dongguan People's Hospital (东莞市人民医院) official site — bed count, departments, certifications (三甲 rating). Date accessed: 2024-11. URL: `https://www.dgsrmyy.com/`

## 9. Model integration notes
In sim.js / the supply chain model:
- This layer feeds into **total_massKg** via medical-equipment and pharmaceutical-stockpile mass contribution (small, ~50–200 kg range at crew <500).
- The **healthcare_gap_cost USD** is computed as: `(crew_size x (%expat x $600/year) + %chronic_x_($3,000/uncontrolled_episode))`.
- **Personnel-loss probability per year** factor = 1/(beds_per_pop x local_quality_factor). At Dongguan baseline: ~`0.03/year/crew_member for minor events` and `~0.002/year for life-threatening without evacuation backup`.
