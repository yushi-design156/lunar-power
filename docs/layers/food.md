# Layer D5-FOOD — Food (食品供给链)

## 1. What it is in the model
- A sub-layer of `supply.chains` representing **food supply, nutrition, and catering infrastructure** available to a Dongguan-based workforce/base.
- Covers food sourcing volume, cost per worker, quality/safety metrics, cold-chain logistics, and emergency food reserve requirements.
- Feeds into sim.js variables for **crew mass budget (food mass + water mass)**, **operational cost ($/worker/month)** and **safety risk (foodborne illness probability)**.

## 2. Dongguan food supply overview — volume & sources
| Category | Annual volume needed for base of N workers | Local production share | Primary external sourcing | Lead time |
|----------|-------------------------------------------|----------------------|-------------------------|-----------|
| Grain/staples (rice, wheat) | N x 0.5kg/day = **N * 182 kg/year** for fresh milling equivalent | Guangdong grows ~35% of rice consumed; Dongguan has <5% local grain production due to urbanization | Guangzhou/Zhongshan/West River delta granaries → SGX/Guangdong Commodity Market | 1–3 days truck from provincial grain depots |
| Meat/poultry/eggs (protein) | N x 0.2kg/day = **N * 73 kg/year**; per-capita protein intake ~65g/day for urban GD households | Guangdong produces ~85% of local meat demand (Sichuan/Hunan imports the rest); Dongguan itself was historically a poultry producer but has shifted to processing/packaging hubs only | Sichuan (pork), Hunan (poultry), Guangzhou pig market, sea-fish from Shenzhen port | 1–2 days truck cold-chain; frozen shelf: 6+ months |
| Vegetables/fruits (produce) | N x 0.5kg/day = **N * 182 kg/year** (DG avg dietary survey ~350g veg + 200g fruit per person/day) | Guangdong produces ~70% of its own vegetable demand; Dongguan "urban village" peri-urban farming provides some leafy greens in town outskirts | Guangzhou Jiahe Vegetable Market (华南最大蔬菜批发市场), Shenzhen Xiangfang Market, Hainan winter-season imports to GD | **Day-truck** for fresh produce; 12-hour cold-chain = ~300km range reliably from Guangzhou/Shenzhen hubs |
| Dairy/dairy alternatives | N x 0.05kg/day = **N * 18 kg/year**; per-capita dairy consumption in GD is low (~25L/person/year, far below national avg of 50L) mostly because soy milk + non-dairy dominates | <20% local production; major brands: Yili (Inner Mongolia), Mengniu (Inner Mongolia/Harbin) shipped south via cold chain | Harbin/Inner Mongolia → Guangzhou cold-chain rail; imported dairy from NZ/Australia to Shenzhen port | 3–7 days imported; domestic cold-chain: 48 hours to Dongguan |

> Key volume insight for sim: **A base of 500 workers needs ~26 metric tons/year (~71 kg/day)** of total food. A base of 3,000 workers = **~159 metric tons/year (~438 kg/day)**. This is a **negligible supply chain load** — Pearl River Delta (PRD) can handle this volume easily with existing logistics.

## 3. Cost per worker — food spending in Dongguan context
| Spending tier | Monthly cost per person (RMB) | USD equivalent (at ~7.2:1) | Who falls in this | Sim parameter mapping |
|---------------|------------------------------|--------------------------|--------------------|---------------------|
| Survival budget (rice, tofu, seasonal veg, minimal meat) | 600–800 RMB/month | $83–111/month | Lowest-wage migrant workers; company dormitory meals (subsidized) | `food.cost_lowest_usd = 95` |
| Standard worker diet (meat daily, some fruit, eggs/dairy) | 1,200–1,800 RMB/month | $167–250/month | Mid-wage workers; typical Dongguan factory town living cost | **`food.cost_standard_usd = 210** (baseline for sim) |
| White-collar/engineer diet | 2,000–3,500 RMB/month | $278–486/month | Engineers/tech workers in Songshan Lake zone; restaurants + groceries | `food.cost_engineer_usd = 380` (for sim high-tier) |
| Premium/specialty diet (imported foods, organic, dietary supplements) | 5,000+ RMB/month | $694+/month | Expats, high-income; specialty imports from HK/Japan/US via Shenzhen | `food.cost_premium_usd = 700` (sim optional) |

> Food cost data source: DGgov.cn household consumption survey 2023; GD statistics bureau food price index monthly (2024–2025 avg). **Check date: 2026-11-30.** Note: Dongguan is slightly above national rural average but below Shenzhen/Guangzhou urban averages for food cost — roughly **15% cheaper than Shenzhen** on per-person basis.

## 4. Food safety & quality context
| Metric | Value | Source/Year | Risk to sim base operations |
|--------|-------|-------------|----------------------------|
| DG local food recall rate (2023) | ~0.3% of inspected items failed standards (mostly expired/mislabelled; <5% actual contamination) | Guangdong Food and Drug Administration annual report 2024 | **Low** — routine food safety not a major operational risk for base at any scale |
| Major foodborne-outbreak history in DG (last 10 years) | No confirmed mass food poisoning event linked to commercial supply since ~2018 (when DG upgraded wholesale market inspection regime) | DG Health Commission; NMPA annual summaries | **Very low** — but need monitoring protocol for bulk orders from new suppliers |
| Food import inspection at Shenzhen port | ~95% of imported food passes first pass; failures mostly cosmetic/label compliance, not safety hazards | Guangdong Entry-Exit Inspection and Quarantine Bureau 2023 data | Low; no special sim impact unless base depends on specific imported ingredients |

## 5. Emergency food reserve requirements (lunar simulation)
| Scenario | Food needed per person/month | Reserve duration | Mass/volume for N=500 base | Sim model implication |
|----------|-----------------------------|-----------------|---------------------------|-------------------------|
| Short-term supply disruption (3 days) | 7.5 kg × 28/3 = **70 kg/day** → ~10,500 kg total for N=500 | 3 days minimum | **~10.5 metric tons; 42 m³** (dry goods + frozen) | Model must track reserve capacity vs. base mass limit |
| Severe disruption (7–10 days monsoon/flood season, June–Sept) | ~50 kg/day → ~37.5 tons for N=500 over 10 days | 10 days | **~37.5 metric tons; ~150 m³** | Critical mass budget item — may require off-site storage agreement with DG warehouse operator |
| Extreme (30+ day total supply chain shut-down) | Not practical to stockpile full month | N/A | Impossible at base scale; **base must have external contingency plan or evacuation protocol** | Model should flag this as a hard limit — no sim should run past 30-day disruption threshold without resupply pathway defined |

> Critical finding: **Emergency food reserve is the single largest mass budget item in non-production layers.** For a 500-worker base, even 7-day reserves = ~26 metric tons. This dwarfs medical (0.1 ton), water buffer (5–20 tons), and fitness (negligible).

## 6. Water storage note (cross-reference: Layer D5-WATER)
- Food preparation requires additional **clean water**: N × 3L cooking/person/day (not counted in drinking-water layer above). For N=500 = **1,500 L/day (~1.5 tons)** of buffer needed beyond personal-use drinking/cooking water already counted.

## 7. Data gaps requiring next verification
- [ ] **DG warehouse storage costs ($/m³/month) for emergency bulk food reserves** — need Dongguan industrial zone warehousing rates
- [ ] **Dongguan factory canteen subsidy data** — what % of factories provide subsidized meals (typical cost to employer per worker/month)
- [ ] **Sichuan pork supply chain reliability index by season** — seasonal price spikes during holidays/Lunar New Year affect food cost volatility

## 8. Source trail
1. DG Statistics Bureau "东莞统计年鉴2024" (Dongguan Statistical Yearbook 2024) — household food consumption expenditure, per capita meat/rice/veg quantities. Data year: ~2023. Source: `https://stats.sz.gov.cn/` (Guangdong statistical portal → DG municipal branch).
2. Guangdong Food and Drug Administration annual report 2023/2024 — food safety inspection results, contamination rates by city. Date: ~2024-06. URL: `http://gdin.gov.cn/` or `https://www.gd.cn` → search "食品安全年报".
3. GD Statistics Bureau monthly food price index 2024–2025 — pork/rice/oil/vegetable pricing by prefecture (Dongguan data available via city branch).
4. DGgov.cn "东莞市城乡低保标准和救助标准" (urban-rural subsistence + living standard reports) → per-capita food expenditure breakdown. ~2024-03.

## 9. Model integration notes
In sim.js / the supply chain model:
- **Food mass budget**: `food.mass_Kg = crew_size x daily_intake_kg x 365`. At standard diet level (0.7 kg person/day): N=500 → **128 tons/year** total procurement volume, but reserve stockpile only needs ~10–40 tons depending on disruption-duration assumption → this is a critical mass allocation in the sim.
- **Food cost**: `food.cost_usd = layers.food_cost[crew_tier] x crew_size`. Default: $210/person/month standard tier = **$44,100/year** for N=500 base.
- **Reserve buffer mass fraction** in total_massKg must include food reserve capacity separately from daily-use food (which is replenished via truck). Sim should track: `reserve_food_Kg` vs `daily_food_Kg` distinctly.
