"""生成 parameters.json（任务包 A 第 1 版）。所有数字必须能回到 source；查不到的写 None + type='未知'。"""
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
add("reactor_life", "反应堆设计寿命", "design life", None, None, None, "年", "ans_fsp", "未知", "未知",
    "NASA 公开材料未给运行寿命。不要用 10 年这类常见说法，除非找到原文。")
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
add("dust_accumulation", "月尘沉积速率", "dust accumulation rate", None, None, None, "mg/cm2/年", "dust", "未知", "未知",
    "TM-2024 给的是着陆扬尘模型（1 km 外 0.14–0.83 mg/cm² 单次事件），不是长期年沉积率。缺长期数据。")

# ---------- 供给：储能 ----------
add("battery_specific_energy", "电池比能量", "battery specific energy", 200, 240, 270, "Wh/kg", "soa_power", "高", "工程规格",
    "SOTA 2024：老一代 18650 低于 200 Wh/kg，最新电芯均超 240；21700 电芯 240–270 Wh/kg。这是电芯级，不含 pack 与热控。")
add("battery_pack_overhead", "电池包附加质量", "pack + thermal overhead", 0.20, 0.30, 0.50, "-", "", "低", "假设",
    "电芯到电池包的结构/热控/BMS 附加质量。无公开统一数据，按 20–50% 假设。")
add("battery_roundtrip", "电池往返效率", "round-trip efficiency", 0.85, 0.90, 0.95, "-", "", "低", "假设",
    "典型锂离子 85–95%，无本项目专用来源。")
add("battery_dod", "放电深度", "depth of discharge", 0.60, 0.80, 0.90, "-", "", "低", "假设",
    "为保循环寿命常用 80% DoD。无本项目专用来源。")
add("battery_low_temp", "低温可用容量", "capacity at low temperature", None, None, None, "-", "", "未知", "未知",
    "月夜内部温度可低至 -40 ℃ 以下，锂离子容量与充电能力显著下降，且需要加热功耗。缺本项目可用数据。")

# ---------- 负荷 ----------
add("crew_systems_power", "乘员系统功率（每 4 人舱）", "crew systems power per 4-crew habitat", None, 6.0, None, "kWe", "outpost93", "中", "研究估计",
    "NASA 1993 月球前哨研究：4 人驻留 45 天，舱内 10 kWe 昼 / 9 kWe 夜；分配为乘员系统 6.0、航电 1.8、实验 1.0 kWe。1993 年技术，现代可能更低。")
add("crew_power_per_person", "每人综合用电（推算）", "power per crew member (derived)", 1.5, 2.5, 4.0, "kWe", "outpost93", "低", "推算",
    "由 10 kWe / 4 人 = 2.5 kWe 推算；下限=乘员系统 6.0/4，上限=若含 ISRU 与实验。属推算，不是实测。")
add("habitat_thermal", "栖息地热控电耗", "habitat thermal control power", None, None, None, "kWe", "bvad", "未知", "未知",
    "BVAD 有热控质量与等效质量模型，但没给可直接用的月面电耗。需要按散热面积另算（见 radiator 参数）。")
add("isru_water_power", "ISRU 水冰提取功率", "ISRU water extraction power", None, None, None, "kWe", "", "未知", "未知",
    "未找到可引用的一手规格；不同工艺（挖掘+加热 vs 冷阱）差一个量级。必须查 NASA ISRU 项目文献后填。")
add("isru_duty_cycle", "ISRU 占空比", "ISRU duty cycle", None, None, None, "-", "", "未知", "未知",
    "同上，缺数据。")
add("rover_charge_power", "探测车充电功率", "rover charging power", None, None, None, "kWe", "", "未知", "未知",
    "缺公开规格。LTV/月球车电池容量与充电曲线需另查。")
add("comms_power", "通信（含中继）功率", "communications power", None, None, None, "kWe", "", "未知", "未知",
    "缺数据。月球中继（LCRNS/ relay）功耗与占空比需查 NASA 文档。")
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
add("surface_temp_range", "南极表面温度范围", "surface temperature range", None, None, None, "K", "fincannon", "未知", "未知",
    "永久阴影区 <40 K、受照坡面可达 200 K 以上是常见说法，但本次未在已下载文献中核到原文数字，暂记未知。")

# ---------- 运输 ----------
add("lander_payload", "重型着陆器运力", "heavy-class lander payload", None, 15000, 15000, "kg", "ans_fsp", "高", "工程规格",
    "ANS 引 NASA/DOE：设计者可假设使用最多 15 公吨的重型着陆器。这是 100 kWe 电源方案的质量上限。")
add("launch_cost", "发射成本", "launch cost", None, None, None, "USD/kg", "", "未知", "未知",
    "未找到与 15 t 级月面着陆对应的一手报价。")

D = {
    "meta": {
        "project": "lunar-power",
        "version": "0.1",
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
