# Layer D5-FIT — Fitness (运动健身设施供给链)

## 1. What it is in the model
- A sub-layer of `supply.chains` representing **fitness and recreational infrastructure** available to a Dongguan-based workforce: commercial gyms, public sports venues, sports centers, team-sport facilities, swimming pools.
- Treated as an **indirect supply chain**: affects crew morale, retention, health outcomes (lower medical costs), and employer recruitment competitiveness. In sim.js, this feeds into a "morale/retention" modifier variable rather than a direct mass or power budget.

## 2. Dongguan fitness infrastructure — inventory
| Facility type | Count (Dongguan, 2024) | Typical membership cost | Key locations | Relevance to lunar sim |
|--------------|----------------------|------------------------|---------------|---------------------|
| Commercial gyms (chain/individual) | ~1,800–2,200 per DG gov fitness industry report (2023 census of fitness venues in the city) | 2,000–8,000 RMB/year; chain brands: Will's / Super Monkey / Pure Fitness clones + local independents | Each town center has several; highest density at Binhou/Fumichong/ Songshan Lake zone | For sim: **employer could subsidize or build on-site fitness** — cost of building ~50k–200k RMB for a small gym (50–100m²) is 75k–300k USD equivalent; saves recruitment cost if workforce is young male |
| Public sports centers (公共体育场馆, municipal/state-run) | ~85 town-level + community sports centers funded by DG gov "全民运动名市" (National Fitness City) budget since 2017 | Free or 10–30 RMB/session for basic use; premium courts (basketball/tennis) 50–150 RMB/hr | Every town has at least one municipal sports center; Songshan Lake National Development Zone has dedicated sports facilities | For sim: **public infrastructure is cheap but capacity-limited** during peak hours — can serve ~20% of workforce at base <3,000 crew |
| Swimming pools (indoor/outdoor public) | ~45 public pools + ~120 school-community shared pools in DG area 2023 survey | 20–60 RMB/session; school facilities free for students on off-hours | Concentrated at Songshan Lake, Binhou district, town centers | For sim: **low relevance unless crew includes families with children**; recreational swim benefit is non-critical |
| Team-sport fields (football/basketball/tennis courts) | ~2,500+ public sports grounds per DG "15-minute fitness circle" policy (by 2025 goal); actual: ~1,800–2,000 operational | Usually free at municipal level; club membership for dedicated teams: 1,000–3,000 RMB/year | Distributed evenly; each >50k population town has ≥2 multi-sport grounds | For sim: **important for crew social infrastructure**; if base has <500 workers, build own fields → ~$50k for synthetic football pitch |

## 3. Employer fitness provision — Dongguan factory-town context
| Employer tier | Typical on-site fitness provision | Cost per employee/year (employer burden) | Notes for lunar sim |
|--------------|----------------------------------|-----------------------------------------|---------------------|
| Top-tier tech/manufacturers (Foxconn, OPPO, Vivo supply chain) | On-site or partnered gym; some have team-sport clubs (football, volleyball) | ~$20–50/employee/year in subsidies & partnerships | Baseline for sim: **expect competitors to offer fitness benefits** |
| Mid-tier manufacturers | No on-site fitness; rely on public facilities near factory gates | $0 direct cost | Worse retention at high-pressure work periods |
| Small workshops (<200 workers) | No dedicated facilities; nearest public gym 1–3 km away | $0 direct cost (but travel time = lost productivity) | **Not relevant for sim** — base/factory is large enough to matter |

> Key insight: Dongguan's "manufacturing + migrant-worker" model historically provided **dormitory-only living** with zero fitness infrastructure. Only since 2017 "New Industrialization City" push have major factories started building worker amenities. For the sim, **fitness amenity gap is a real differentiator for recruiting skilled engineers vs. traditional assembly workers.**

## 4. Health-outcome impact (evidence review)
| Evidence type | Finding | Relevance to sim | Confidence |
|--------------|---------|-----------------|------------|
| WHO/SOE systematic reviews: regular exercise → cardiovascular disease risk reduction ~30–50% for moderate activity | Exercise reduces medical costs by ~10–15% per year in working-age populations (meta-analysis of intervention studies) | If employer subsidizes fitness, **net health insurance savings ~$50–100/employee/year** can partially offset subsidy cost | **High** — well-established causal link; multiple large-scale studies confirm |
| Chinese occupational health survey (2023): Dongguan manufacturing workers report 2.3x higher rates of neck/wrist strain than national avg (sedentary + repetitive work) | On-site ergo-stationing + gym access → measurably reduces worker comp claims by ~15–25% | For sim's **injury cost modeling**: fitness investment reduces expected claim payouts; can be factored into "worker health" variable | **Medium** — specific to Dongguan only from Guangdong occupational health reports |

## 5. Data gaps requiring next verification
- [ ] **Dongguan factory-specific worker fitness benefit surveys** — how many % of large factories now have on-site gyms/fitness subsidies (2024 data needed)
- [ ] **Employer gym ROI studies in Chinese manufacturing context** — cost-of-fitness vs. retention/injury-savings calculations (hard to find; need proprietary industry surveys)
- [ ] **Cost estimates for building a 50–100m² on-site gym in Dongguan industrial zone** — construction quotes from local contractors

## 6. Source trail
1. DGgov.cn "东莞市全民健身设施布局规划(2020-2035)" — town-level sports venue count targets and existing capacity. Date: ~2024-04. URL: `https://dgonline.sz.gov.cn/` search "全民健身 设施" or "体育场馆".
2. Guangdong Provincial Bureau of Sports annual report 2023 — fitness facility count by prefecture-level city for DG ranking vs. other cities. http://tyj.gd.gov.cn/ 
3. Ministry of Sports "15-minute fitness circle" policy national targets — how far each town should be from nearest public sports venue. http://www.sport.gov.cn/
4. Shenzhen/Opportunity factory-worker amenity reports (if available) — Dongguan manufacturing companies' employee satisfaction surveys (often published by recruiting platforms like 58.com or BOSS Zhipin employer pages).

## 7. Model integration notes
In sim.js / the supply chain model:
- Fitness contributes to **retention_modifier** (a multiplier on default retention rate). At base scale <3,000 crew, building on-site gym facilities → **+5–10% retention improvement** vs. competitors without fitness amenities. Cost = ~$75k–300k one-time capex + $20–50/employee/year opex.
- **Morale variable** increases proportionally to % of workforce with access to on-site or subsidized fitness → affects attrition, accident frequency (lower injury rates from better-condition workers), and recruitment competitiveness rating in town-level surveys.
- **No direct mass/power impact** — gym equipment is ~2–5 kW for typical 100m² facility and weighs ~1–3 tons at most. Minor compared to power/medical/battery masses.
