#!/usr/bin/env python3
"""link_budget.py — 把「可见」变成「可用速率」。

输入：out/passes_*.csv（由 scripts/passes.py 生成，含每次过境的最高仰角）
输出：终端表格 + out/link_<group>.json

所有射频参数取自公开论文（A 级，本次下载原文）：
  Amendola et al., "Antennas and RF Front-End Technologies for the Ku and Ka Band LEO
  User Segment", Table I / Table II（Starlink 下行 100 Mbps 预算），
  本地文件 docs/refs/leo_user_terminal_review.pdf
口径：卫星 EIRP 32.71 dBW、载波 11.5 GHz、信道 250 MHz、终端 G/T 6.19 dB/K（0.7 m、30% 效率）、
      解调门限 Eb/N0 = 5.5 dB（16-APSK 3/4）、滚降 0.2、大气+雨衰 1.89 dB。
论文的 168.47 dB「路径损耗」按 550 km 高度算，**不是斜距**——本脚本用真实斜距，差值单列。
"""
import csv, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
C = 299_792_458.0
RE = 6_371_000.0
K_DBW = -228.6  # 10log10(k)，dBW/K/Hz

# ---- 论文表 II（A 级） ----
F_HZ = 11.5e9
EIRP_DBW = 32.71
GT_DBK = 6.19
EB_N0_REQ = 5.5
ROLLOFF = 0.2
ATM_RAIN_DB = 1.89
CH_BW_HZ = 250e6
# 16-APSK 3/4 → 3 bit/symbol × 3/4 = 2.25 bit/s/Hz
SPEC_EFF = 3 * 0.75
PAPER_PATHLOSS_40 = 168.47  # 论文值（550 km 高度，不是斜距）


def slant_range(h_km, el_deg):
    h = h_km * 1000.0
    e = math.radians(el_deg)
    return math.sqrt((RE + h) ** 2 - (RE * math.cos(e)) ** 2) - RE * math.sin(e)


def fspl_db(d_m, f_hz=F_HZ):
    return 20 * math.log10(4 * math.pi * d_m * f_hz / C)


def altitude_from_tle(path, prefix="STARLINK-"):
    """用 TLE 平近点角动反推平均轨道高度：a=(μ/n²)^(1/3)，h=a−Re。"""
    mu = 3.986004418e14
    mm = []
    for l in Path(path).read_text(errors="replace").replace("\r\n", "\n").split("\n"):
        if l.startswith("2 ") and len(l) > 63:
            try:
                mm.append(float(l[52:63]))
            except ValueError:
                pass
    if not mm:
        return None
    n = sum(mm) / len(mm) * 2 * math.pi / 86400.0  # rad/s
    a = (mu / n ** 2) ** (1 / 3)
    return (a - RE) / 1000.0


def max_rate_bps(d_m):
    """给定斜距，链路能支撑的最大比特率（受信道带宽与解调门限双重约束）。"""
    cn0 = EIRP_DBW + GT_DBK - fspl_db(d_m) - ATM_RAIN_DB + 228.6
    rb = 10 ** ((cn0 - EB_N0_REQ) / 10) / (1 + ROLLOFF)
    cap = CH_BW_HZ / (1 + ROLLOFF) * SPEC_EFF
    return min(rb, cap), cn0


def elevation_needed(rate_bps, h_km):
    """二分求达到某速率所需的最低仰角。"""
    lo, hi = 1.0, 90.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if max_rate_bps(slant_range(h_km, mid))[0] >= rate_bps:
            hi = mid
        else:
            lo = mid
    return hi


def main(csv_path, h_km, target_mbps=100.0):
    rows = list(csv.DictReader(open(csv_path)))
    cap, cn0_90 = max_rate_bps(slant_range(h_km, 90))
    e_req = elevation_needed(target_mbps * 1e6, h_km)

    print(f"卫星高度 {h_km:.0f} km（由 TLE 平近点角动反推）· 载波 11.5 GHz · EIRP {EIRP_DBW} dBW · G/T {GT_DBK} dB/K")
    print(f"{'仰角':>4} {'斜距 km':>9} {'自由空间损耗 dB':>14} {'C/N0 dBHz':>10} {'最大速率 Mbps':>13}")
    table = []
    for el in (10, 15, 20, 25, 30, 40, 60, 90):
        d = slant_range(h_km, el)
        r, cn0 = max_rate_bps(d)
        row = {"el_deg": el, "slant_km": round(d / 1000, 1), "fspl_db": round(fspl_db(d), 2),
               "cn0_dbhz": round(cn0, 2), "max_mbps": round(r / 1e6, 1)}
        table.append(row)
        print(f"{el:>4} {d/1000:>9.1f} {fspl_db(d):>14.2f} {cn0:>10.2f} {r/1e6:>13.1f}")

    d40 = slant_range(h_km, 40)
    print(f"\n与论文对照：40° 仰角真实斜距 {d40/1000:.0f} km → 损耗 {fspl_db(d40):.2f} dB；"
          f"论文写 {PAPER_PATHLOSS_40} dB（按 550 km 高度算）→ 差 {fspl_db(d40)-PAPER_PATHLOSS_40:+.2f} dB")
    print(f"达到 {target_mbps:.0f} Mbps 需要最低仰角 {e_req:.1f}°（论文的 40° 假设在这里等于 {max_rate_bps(d40)[0]/1e6:.0f} Mbps）")

    # 每次过境能否用、用多久
    usable, unusable, usable_min = {}, {}, {}
    for r in rows:
        st = r["station"]
        mx = float(r["max_el_deg"])
        if mx < e_req:
            unusable[st] = unusable.get(st, 0) + 1
        else:
            usable[st] = usable.get(st, 0) + 1
            # 峰值仰角以上的可见时长近似：按仰角-时长线性插值（粗算，单列说明）
            frac = (mx - e_req) / max(1e-6, mx - 10.0)
            usable_min[st] = usable_min.get(st, 0) + int(r["dur_s"]) * min(1.0, frac) / 60

    print(f"\n{'站':>10} {'过境总数':>8} {'可用(≥100Mbps)':>14} {'不可用':>7} {'可用比例':>8} {'可用分钟/天':>12}")
    for st in sorted({r["station"] for r in rows}):
        tot = usable.get(st, 0) + unusable.get(st, 0)
        print(f"{st:>10} {tot:>8} {usable.get(st,0):>14} {unusable.get(st,0):>7} "
              f"{100*usable.get(st,0)/max(1,tot):>7.1f}% {usable_min.get(st,0)/7:>12.0f}")

    out = {
        "assumptions": {
            "eirp_dbw": EIRP_DBW, "gt_dbk": GT_DBK, "freq_hz": F_HZ, "channel_mhz": CH_BW_HZ / 1e6,
            "eb_n0_req_db": EB_N0_REQ, "rolloff": ROLLOFF, "atm_rain_db": ATM_RAIN_DB,
            "sat_alt_km": round(h_km, 1), "target_mbps": target_mbps,
            "source": "Amendola et al. 2022 (Table I/II), docs/refs/leo_user_terminal_review.pdf",
        },
        "elevation_table": table,
        "elevation_needed_deg": round(e_req, 1),
        "paper_fspl_at_40_db": PAPER_PATHLOSS_40,
        "recomputed_fspl_at_40_db": round(fspl_db(d40), 2),
        "usable_passes": usable,
        "unusable_passes": unusable,
        "usable_minutes_per_day": {k: round(v / 7) for k, v in usable_min.items()},
    }
    (ROOT / "out" / f"link_{csv_path.stem.split('_', 1)[-1]}.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1))
    print(f"\nwrote out/link_{csv_path.stem.split('_',1)[-1]}.json")


if __name__ == "__main__":
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out" / "passes_active.csv"
    if len(sys.argv) > 2:
        h = float(sys.argv[2])
    else:
        h = altitude_from_tle(ROOT / "data" / "tle" / "active.tle") or 550.0
        print(f"高度自动反推：{h:.1f} km")
    main(p, h)
