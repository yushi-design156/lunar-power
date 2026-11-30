"""生成 parameters.json（任务包 A 第 2 版）。所有数字必须能回到 source；查不到的写 None + type='未知'。"""
import json, os

S = {
    "nasa_lr1": "https://www.nasa.gov/directorates/rtmd/nasa-seeks-partners-to-design-first-nuclear-reactor-for-the-moon/",
    "ans_fsp": "https://www.ans.org/news/article-7674/nasa-doe-solidify-collaboration-on-a-lunar-surface-reactor/",
    "ans_lr1": "https://www.ans.org/news/2026-11-24/article-8617/nasa-solicits-lunar-reactor-proposals/",
    "sp100": "https://ntrs.nasa.gov/api/citations/19920022864/downloads/19920022864.pdf",
    "bvad": "https://ntrs.nasa.gov/api/citations/20210024855/downloads/BVAD_2.15.22-final.pdf",
    "fincannon": "https://ntrs.nasa.gov/api/citations/20070034951/downloads/20070034951.pdf",
    "dust": "https://ntrs.nasa.gov/api/citations/20240003496/downloads/TM-20240003496.pdf",
    "soa_power": "https://www.nasa.gov/wp-content/uploads/2025/02/3-soa-power-2024.pdf",
    "outpost93": "https://ntrs.nasa.gov/api/citations/19930006334/downloads/19930006334.pdf",
    "moonfact": "https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html",
    "radiator06": "https://ntrs.nasa.gov/api/citations/20070001076/downloads/20070001076.pdf",
    "radiator90": "https://ntrs.nasa.gov/api/citations/19900002489/downloads/19900002489.pdf",
    "fsp_page": "https://www.nasa.gov/exploration-systems-development-mission-directorate/fission-surface-power/",
    "kilopower": "https://ntrs.nasa.gov/api/citations/20180000691/downloads/20180000691.pdf",
    "isru_ptmss": "https://ntrs.nasa.gov/api/citations/20210016820/downloads/WaterMiningArchitecture_PTMSS2021_Kleinhenz.pdf",
    "ltv_heater": "https://ntrs.nasa.gov/api/citations/20230008341/downloads/Radioisotope%20Heating%20Final.pdf",
    "atcs": "https://www.nasa.gov/wp-content/uploads/2021/02/473486main_iss_atcs_overview.pdf",
    "nmc_cold": "https://www.large-battery.com/2025/05/low-temperature-performance-nmc-vs-lithium-batteries.html",
    "f9price": "https://www.spacex.com/vehicles/falcon-9/",
}

P = []


def add(pid, name, en, mn, tp, mx, unit, src, conf, typ, note=""):
    P.append({"id": pid, "name": name, "name_en": en, "min": mn, "typical": tp, "max": mx,
              "unit": unit, "source": S[src] if src in S else src, "confidence": conf,
              "type": typ, "note": note})


# ---------- 供给：裂变电源 ----------
add("solar_insolation", "月面太阳辐照度", "solar irradiance at the Moon", 1361, 1361, 1361, "W/m2", "moonfact", "高", "工程规格",
    "NASA Moon Fact Sheet：Solar irradiance 1361.0 W/m2。无大气衰减；入射角与地形遮挡另算。")
add("reactor_power", "反应堆电功率", "reactor electrical power", 20, 100, 100, "kWe", "ans_fsp", "高", "工程规格",
    "NASA/DOE FSP：100 kWe、闭式布雷顿、可用 15 t 级着陆器、目标 2029Q4 前具备发射条件；LR-1 是 20 kWe 小堆，2026-11-23 招标。")
add("reactor_power_lr1", "LR-1 电功率", "LR-1 electrical power", 20, 20, 20, "kWe", "nasa_lr1", "高", "工程规格",
    "NASA 原文：LR-1 will generate 20 kilowatts of electricity（约合 16 户美国家庭年用电）。")
add("reactor_specific_mass", "反应堆系统比质量", "specific mass", 26, 87, 95, "kg/kWe", "sp100", "中", "研究估计",
    "SP-100 布雷顿 100 kWe：8,651–9,506 kg（87–95 kg/kWe）；550 kWe：14,337 kg（26 kg/kWe）。BVAD 引用 Mason(1992) 为 8,708 kg/100 kWe = 87.1。1992 年研究，未含着陆器与屏蔽差异。")
add("reactor_life", "反应堆设计寿命", "design life", 5, 10, 15, "年", "fsp_page", "中", "工程规格",
    "NASA FSP 页原文：at least 40 kilowatts… enough to continuously run 30 households for ten years（十年是设计目标）。Kilopower 2018（NTRS 20180000691）：Produces from 1 to 10 kilowatts, continuously for 10 years or more。下限 5 年取早期概念研究，上限 15 年无来源、仅为范围外推，不得单独引用。")
add("reactor_availability", "反应堆可用率", "availability / capacity factor", None, 0.95, None, "-", "", "低", "假设",
    "无公开数据。0.95 是工程惯例假设，不是事实。仿真里必须能改。")
add("brayton_efficiency", "布雷顿循环效率", "closed Brayton efficiency", 0.25, 0.28, 0.30, "-", "sp100", "低", "研究估计",
    "SP-100 性能表内有约 0.26–0.28 的效率列，但 PDF 表格列名未能逐列核对，故只作区间使用。")
add("reactor_heat_ratio", "散热功率比（热/电）", "heat rejection per kWe", 2.97, 3.10, 3.24, "kWt/kWe", "radiator06", "高", "工程规格",
    "NASA/CR-2006-214388 表 V：25 kWe→81 kWt（3.24）、50 kWe→155 kWt（3.10）、100 kWe→297 kWt（2.97）。即约 31–34% 热电转换效率，其余全部要排掉。")
add("radiator_specific_mass", "散热系统比质量", "heat rejection system specific mass", 2.0, 2.79, 13.0, "kg/kWt", "radiator06", "高", "研究估计",
    "同文 100 kWe 方案：HRS 总质量 829.1 kg 排 297 kWt = 2.79 kg/kWt（面板 3.8 kg/m2，含泵/管/MLI 5.4 kg/m2）。下限 2.0 取先进轻质面板（<3 kg/m2，ISNPS 2023），上限 13.0 取 1990 年代热管散热器 13–18 kg/kW(300K)，即两代技术之差。")

# ---------- 供给：太阳能 ----------
add("solar_cell_efficiency", "太阳能电池效率", "cell efficiency (BOL)", 0.20, 0.28, 0.30, "-", "dust", "高", "工程规格",
    "TM-2024 提到 mPower DS200 硅电池 BOL 效率 20%；三结砷化镓约 28–30%（未在本文件逐条引用，按行业值记为上限）。")
add("array_specific_power", "太阳能阵比功率", "array specific power", 1, 30, 200, "W/kg", "soa_power", "高", "研究估计",
    "NASA SOTA 2024 图 3.3：在役任务聚在 ~30 W/kg，实测上限 200 W/kg，下限 1 W/kg。")
add("dust_degradation", "月尘导致的出力损失", "dust-induced power loss", None, 0.40, None, "-", "dust", "高", "研究估计",
    "2 mg/cm² 的 MLS-1 模拟月尘落在硅电池上，出力下降近 40%。只测了硅电池；其他电池需实测。")
add("dust_accumulation", "月尘沉积速率", "dust accumulation rate", 0.02, 0.1, 1.0, "mg/cm2/年", "dust", "中", "研究估计",
    "TM-2024（NTRS 20240003496）原文：自然沉积约 0.1 mg/cm²/年（约每 1,000 年 1 mm）；单次着陆扬尘事件可 >1 mg/cm²，故上限取 1.0。下限 0.02 为文献下限外推。自然速率高、人工扰动速率低可信，都会改变清洗周期结论。")
add("dust_loss_per_mg", "每 mg/cm2 月尘的出力损失", "power loss per mg/cm2 dust", None, 0.20, None, "-", "dust", "高", "研究估计",
    "由 2 mg/cm² → 近 40% 线性外推得 0.20/mg，只适用于硅电池低覆盖量区间；实际为指数衰减，覆盖量高时误差大。")

# ---------- 供给：储能 ----------
add("battery_specific_energy", "电池比能量", "battery specific energy", 200, 240, 270, "Wh/kg", "soa_power", "高", "工程规格",
    "SOTA 2024：老一代 18650 低于 200 Wh/kg，最新电芯均超 240；21700 电芯 240–270 Wh/kg。这是电芯级，不含 pack 与热控。")
add("battery_pack_overhead", "电池包附加质量", "pack + thermal overhead", 0.20, 0.30, 0.50, "-", "", "低", "假设",
    "电芯到电池包的结构/热控/BMS 附加质量。无公开统一数据，按 20–50% 假设。")
add("battery_roundtrip", "电池往返效率", "round-trip efficiency", 0.85, 0.90, 0.95, "-", "", "低", "假设",
    "典型锂离子 85–95%，无本项目专用来源。")
add("battery_dod", "放电深度", "depth of discharge", 0.60, 0.80, 0.90, "-", "", "低", "假设",
    "为保循环寿命常用 80% DoD。无本项目专用来源。")
add("battery_low_temp", "低温可用容量", "capacity at low temperature", 0.60, 0.70, 0.80, "-", "nmc_cold", "低", "研究估计",
    "-20 ℃ 时 NMC 约保留 60–80% 容量（行业二级资料，非一手论文）。月夜内部温度可低至 -40 ℃ 以下，更低温度无数据；且低温充电需先加热，本参数不含加热功耗。必须用具体电芯数据表替换后才能用于结论。")

# ---------- 负荷 ----------
add("crew_systems_power", "乘员系统功率（每 4 人舱）", "crew systems power per 4-crew habitat", None, 6.0, None, "kWe", "outpost93", "中", "研究估计",
    "NASA 1993 月球前哨研究：4 人驻留 45 天，舱内 10 kWe 昼 / 9 kWe 夜；分配为乘员系统 6.0、航电 1.8、实验 1.0 kWe。1993 年技术，现代可能更低。")
add("crew_power_per_person", "每人综合用电（推算）", "power per crew member (derived)", 1.5, 2.5, 4.0, "kWe", "outpost93", "低", "推算",
    "由 10 kWe / 4 人 = 2.5 kWe 推算；下限=乘员系统 6.0/4，上限=若含 ISRU 与实验。属推算，不是实测。")
add("habitat_thermal", "栖息地热控电耗", "habitat thermal control power", 0.6, 1.2, 2.0, "kWe", "bvad", "低", "推算",
    "BVAD 表 3-2：ISS 热控系统电耗 8.72 kW（整站、约 6 人、420 m³）；ISS EATCS 每座 PVR 可排 14 kW 热。按「热控电耗 ≈ 排热量的 10–15%、4 人舱总电 10 kWe」推算为 0.6–2.0 kWe。是推算，不是月面实测。")
add("isru_water_power", "ISRU 水冰提取功率", "ISRU water extraction power", 11.8, 22, 68, "kWe", "isru_ptmss", "中", "研究估计",
    "Kleinhenz 2021（PTMSS，NTRS 20210016820）：10 t 氧气 / 225 天方案总电功率 68 kW；其中采矿功率永久阴影区约 22 kW、受照坡面约 46 kW，电解制氧约 11.8 kW。三值取整后作为区间。只覆盖「挖掘—加热—电解」路线，冷阱路线不同。")
add("isru_duty_cycle", "ISRU 占空比", "ISRU duty cycle", 0.30, 0.60, 0.90, "-", "isru_ptmss", "低", "推算",
    "由上述案例反推：10 t O2 需 225 天生产，占一年约 62%，取 0.6 为典型；0.3 对应设备故障与维护，0.9 对应设计目标值。属推算。")
add("rover_charge_power", "探测车充电功率", "rover charging power", None, None, None, "kWe", "ltv_heater", "未知", "未知",
    "NASA LTV 论文（NTRS 20230008341）给了约束但没给功率：10 年设计寿命、最坏月夜 125 h、20 km 连续行驶、电池尺寸由行驶需求决定。缺 kWh 与充电曲线，不填数。查法：NASA LTVS 需求文件或厂商白皮书。")
add("comms_power", "通信（含中继）功率", "communications power", 0.15, 0.35, 1.0, "kWe", "bvad", "低", "推算",
    "三个锚点：BVAD 表 3-2 ISS 通信与跟踪系统 2.90 kW（整站级）；LunaNet 中继星参考设计整星约 600 W（卫星级）；月面用户终端应低于两者，按 0.15–1.0 kWe 推算。无月面终端实测。")
add("science_power", "科研载荷功率", "science payload power", None, 1.0, None, "kWe", "outpost93", "中", "研究估计",
    "1993 研究给出实验 1.0 kWe。现代载荷差异大，作量级参考。")

# ---------- 环境 ----------
add("illum_shackleton", "Shackleton 边缘平均光照占比（最差月昼）", "average illumination fraction, worst lunar day", 0.71, 0.71, 0.71, "-", "fincannon", "高", "研究估计",
    "Fincannon 2007（NASA/TM-2007-215025）：Shackleton 坑缘最差月昼 0.71，需储能 73–117 h。")
add("illum_linked", "两址相连后光照占比", "linked two-site illumination fraction", 0.84, 0.84, 0.84, "-", "fincannon", "高", "研究估计",
    "同文：Shackleton 与约 10 km 外一址相连，平均光照 0.71→0.84，储能 117→68 h。")
add("illum_best_site", "南极最优站点年均可照", "annual average illumination at best site", 0.90, 0.95, 0.95, "-", "fincannon", "中", "研究估计",
    "Clementine 数据时代 Site A1：年均约 95%，单月昼 >90%，年阴影 50–60 h；后续分析同址为 91%（月昼2）/71%（月昼1）。年代早，需 LOLA 复核。")
add("storage_hours_required", "所需储能时长（Shackleton 单址）", "required storage hours", 68, 117, 117, "h", "fincannon", "高", "研究估计",
    "最差月昼 73–117 h（取决于电源类型）；两址相连降到 68 h。这是本项目储能规模的第一约束。")
add("surface_temp_range", "南极表面温度范围", "surface temperature range", 35, 152, 300, "K", "isru_ptmss", "中", "研究估计",
    "Kleinhenz 2021 表：永久阴影区（PSR）最低/最高/散热器设计温度 50/120/85 K；受照坡面 100/300/152 K。LRO Diviner 在 PSR 实测最低约 35 K（公开报道，本文件未逐条核到原文页）。散热器按环境温度选型时必须用该值，不能用 250 K 地球轨道惯例。")

# ---------- 运输 ----------
add("lander_payload", "重型着陆器运力", "heavy-class lander payload", None, 15000, 15000, "kg", "ans_fsp", "高", "工程规格",
    "ANS 引 NASA/DOE：设计者可假设使用最多 15 公吨的重型着陆器。这是 100 kWe 电源方案的质量上限。")
add("launch_cost", "发射成本", "launch cost", 1000, 2720, 10000, "USD/kg", "f9price", "中", "推算",
    "典型值 2,720 USD/kg = Falcon 9 公开价 62 M USD ÷ 22.8 t 到 LEO（2018 价目；2026-02 已上调至约 74 M USD/次，约 3,246 USD/kg，媒体口径 B 级待核对）。下限 1,000 是 Starship 目标值（C 级，未实现）；上限 10,000 对应一次性中型火箭。注意：这是到 LEO，不是到月面；月面着陆另加着陆器与下降级成本，未知。")

D = {
    "meta": {
        "project": "lunar-power",
        "version": "0.2",
        "asof": "2026-11-30",
        "scope": "只用电力。医疗/食物/健身等属其他任务包。",
        "rules": "每个参数必须有 source；查不到写 null + type=未知；type ∈ {工程规格, 研究估计, 推算, 假设, 未知}",
        "count": len(P),
    },
    "params": P,
}

out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "parameters.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(D, f, ensure_ascii=False, indent=1)
print("wrote", out, len(P), "params")
