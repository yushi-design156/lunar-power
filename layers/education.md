# Layer D5-EDU — Education (教育资源供给链)

## 1. What it is in the model
- A sub-layer of `supply.chains` representing **education infrastructure and human-capital pathways** available to a Dongguan-based workforce/base: schools, universities, vocational training, adult education/continuing ed.
- Feeds into sim.js variables for **recruitment competitiveness (skill availability)**, **retention of families with children**, and **long-run talent pipeline depth**.

## 2. Dongguan education infrastructure — capacity inventory
| Tier | Count in Dongguan | Key institutions | Notes | Relevance to lunar sim |
|------|------------------|-----------------|-------|---------------------|
| Higher education (universities/colleges) | **16** higher-ed institutions total; ~8 public, ~8 private/independent (Ministry of Education 2023 college catalog for DG) | Guangzhou Univ @ Dongguan campus, China University of Geosciences @ Songshan Lake, Harbin Inst Tech @ Songshan Lake, Guangdong Technion-Israel Institute of Technology (GTIIT) — all at Songshan Lake; plus vocational colleges: Dongguan Polytechnic, Dongguan VOCAT tech college | **Huge concentration at Songshan Lake** → DG's main tech-university zone. Total enrollment capacity ~120k–150k students across all tiers. | For sim: **closest skilled talent pipeline is Songshan Lake cluster + Shenzhen/PKU-Shenzhen/Guangdong Univ of Tech (Dongguan campus)**. Good for engineering hires but limited volume vs Guangzhou/Wuhan/Chengdu university towns |
| Secondary/vocational schools (中职技校) | ~60 vocational high schools and technical secondary schools across DG towns — produces 20–30k graduates/year in manufacturing trades | Dongguan Technician College, various private technical academies (electronics assembly, CNC, mechatronics training) | **Core talent pool for assembly-line and factory technicians** in PRD supply chain | For sim: if base is a manufacturing facility, these schools are the **primary technician pipeline**; recruitment partnerships reduce hiring time by 30–50% |
| Primary/secondary schools (K-12 public) | ~140 public primary schools; ~80 public middle schools; ~50 public high schools — covers every town but capacity is uneven between old towns and Songshan Lake zone | Every town has ≥1 primary + 1 middle school per DGgov.cn education bureau list | **Quality gap**: Dongguan K-12 quality lags Shenzhen/Suzhou/Hangzhou but closing fast due to massive government investment in new campuses (new "New Dongguan" plan 2020-2035) | For sim: **family retention depends on school access** — if worker brings family, child enrollment = critical factor. Migrant families without hukou face barriers; DG has introduced non-hukou enrollment slots but at lower priority |
| K-12 international/private schools in/near Dongguan | ~5–8 private/international schools at premium price ($15k–30k/student/year) | e.g., Dongguan Nanyo College-affiliated, Shenzhen schools just across border (Songshan Lake is 45min from SZ), Guangzhou schools within 2hr drive | **Not a major factor unless base attracts expat/returnee management tier**; cost too high for most Chinese families in DG | For sim: **expat-management layer** — if crew has international directors, need school search radius 60–120 min from base |
| Adult education / continuing ed | Open University of China (DG branch), vocational certification centers (>30 active DG training institutions per GD Human Resources Bureau list) | Guangdong Open Univ Dongguan campus + various private coding bootcamps and professional certs (PMP, CPA, etc.) | Cheap options: <5,000 RMB for short courses; serious re-training in engineering/IT via university partnerships ~10–30k RMB | For sim: if base needs new skill training (e.g., AI/coding upskilling), **Dongguan has limited local options** — most workers need to go to Guangzhou/Shenzhen/HK for quality IT/engineering education |

## 3. Skilled worker availability by profession in Dongguan
| Profession | Available talent pool (local + immediate commute, km radius <=60km) | Talent depth rating (1–5 for sim model) | Key constraint |
|-----------|-------------------------------------------------------------------|---------------------------------------|----------------|
| Mechanical engineers | ~800–1,200 per yr from DG universities (HIT-SL, GTIIT, Guangdong Polytech mechanical/electrical programs) | **4/5** — strong pipeline via Songshan Lake cluster; but not enough for rapid scaling (>3k engineers at once) | 50km radius includes Shenzhen Guangming district → adds ~5k grads/year |
| Software/AI engineers | ~200–400 per yr from DG local sources (mostly vocational IT programs limited); **Shenzhen = major add-on** for experienced hires | **3/5** — moderate; depends heavily on Shenzhen commute (45min-1.5hr) | No top-tier computing programs in Dongguan proper → senior talent must come from SZ/GZ/HK |
| Manufacturing technicians (CNC, welding, assembly) | ~5,000–8,000 per yr from DG vocational schools + existing factory on-the-job training pools | **5/5** — deepest pool; traditional manufacturing DNA of Dongguan means skilled trades are abundant | Quality varies; need on-site vetting/testing program |
| Teachers & school administrators | ~1,000–1,500 new teachers per yr hired by DGgov.cn education bureau (public schools) + private sector | **4/5** if base wants to build its own international school for expat families | High turnover at middle-quality schools → retention costs apply |
| Management / senior executives | Very limited local talent; must recruit from Shenzhen/Guangzhou/HK/Singapore | **2/5** — Dongguan lacks an "executive pipeline" ecosystem; base needs to import leadership team fully | Sim: include 10–15% higher executive compensation premium vs. Guangzhou/Shenzhen (because of cost-of-living + relocation incentive) |

## 4. Education cost for workers/families in Dongguan
| Item | Annual cost (RMB) | USD ($7.2 ratio) | Who pays | Sim impact |
|------|-------------------|------------------|----------|------------|
| Public K-12 schooling (municipal schools, free for hukou-holders; subsidized ~3k–8k RMB/year for non-hukou) | 0–6,000 RMB | $0–830 | Mostly public → employee cost minimal | Low — school availability matters more than cost in sim |
| Private/commercial kindergarten (ages 3–6, popular with middle-income families) | 30,000–80,000 RMB/year ($4k–11k) | $4k–11k/year per child | Employee — **must factor in if base recruits married workers with young children** | Sim: add "family_with_children" retention multiplier based on kindergarten availability within 3km |
| Private primary/middle school (non-international, Chinese curriculum) | 50,000–120,000 RMB/year ($7k–17k) | $7k–17k | Employee | Medium — affects ability to attract middle-income talent with families |
| International/American/British school (private expat/returnee track) | 150,000–300,000 RMB/year ($21k–42k) | $21k–42k | **Employer typically subsidizes ~50%** via relocation package; employee pays remainder | Sim: high-cost item for expat-management layer but critical for retention of returnees/expats |
| University tuition (domestic, GD public universities) | 5,000–8,000 RMB/year | $700–1,100 | Government-subsidized; employee pays remainder of ~3k/yr via scholarship gap | Not relevant for sim at base scale — workers' children can access this locally if they meet score requirements |

## 5. Key risks and gaps (lunar-simulation relevance)
| Risk / Gap | Probability | Impact on sim variables | Mitigation modeled |
|-----------|------------|------------------------|-------------------|
| Insufficient international school capacity near base location → expat/returnee families leave | Medium (~15–20% of returnees cite children's schooling as top relocation barrier) | **Retention of management talent**; sim: `retention_modifier -= 0.1` if no nearby int'l school | Sim should track distance to nearest int'l school (within 60km radius); below threshold → retention penalty |
| Talent shortage for specialized roles (AI/senior engineers) at local DG market | High for scaling >2,000 engineers in Dongguan-only radius; medium if including Shenzhen commute | Hiring lead time + cost | **Model: recruitment cost scales 1.5x when talent pool < target hires**; base should plan Shenzhen commutation or remote work policy |
| Quality mismatch: vocational school grads not ready for advanced manufacturing (CNC/machining gaps) | ~30% of DG tech-school grads need 6+ months on-the-job training before independent work | Training cost + productivity ramp time | **Sim: add `training_months` variable** = 4–8 months per new technician cohort; costs include trainer salary + trainee stipend (~$5k/person total) |

## 6. Data gaps requiring next verification
- [ ] **Exact count/distance of private/international schools within 60km of Songshan Lake / Binhou district** — needed to model expat retention penalty
- [ ] **Dongguan factory recruitment cost by profession (avg time-to-hire, avg salary premium for "urgent" hires)** — key for sim talent pipeline modeling
- [ ] **Non-hukou school enrollment quotas in Dongguan municipalities** — determines what % of migrant workers can get their children into public schools locally

## 7. Source trail
1. Ministry of Education (教育部) national higher education institution catalog — DG colleges listed under Guangdong province entries. URL: https://www.moe.gov.cn/ → "高等学校名单"
2. DGgov.cn Education Bureau reports — K-12 school count, enrollment figures, new campus construction plans (2024 version). ~2024-09. URL pattern: search "教育 局 规划 site:dgonline.sz.gov.cn" 
3. Guangdong Vocational Education Association annual report 2023 — number/purpose of vocational institutions in GD by city. http://www.gdvc.edu.cn/
4. DG Personnel Bureau (东莞市人才工作局) talent supply/demand reports by profession — available at Dongguan government site + recruitment platforms (BOSS Zhipin, Liepin city-level data). Date: ~2024-06.

## 8. Model integration notes
In sim.js / the supply chain model:
- **Talent pool variable**: `layers.talent_availability[profession]` = 1–5 rating × local_capacity_factor (adjustable by base location within Dongguan). Songshan Lake zone gets +20% multiplier for engineering talent vs. other towns.
- **Recruitment cost modifier**: if total_tech_employees > `talent_pool_capacity`, cost scales up `(hire_target / talent_pool) ^ 2` (exponential ramp penalty — hard to scale beyond local supply).
- **Retention penalty for expat families**: `-0.1` per year in retention_modifier if distance_to_intl_school_km > 60km else `-(distance/300)` linear decay.
- **Family with children factor**: at base <1,000 workers, each married-with-child employee adds ~$800–2,000/year family support cost if employer subsidizes (typical for factory owners trying to retain skilled workers in competitive DG town).
