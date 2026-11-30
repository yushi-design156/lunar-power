#!/usr/bin/env python3
"""passes.py — 用公开 TLE 算过境表，验证「星座软件栈」机会的第 1 步。

输入：CelesTrak 公开 TLE（走本地代理）、3 个中国地面站、7 天窗口、10° 仰角门限。
输出：out/passes_<group>.csv（每次过境的站/星/起止/时长/最高仰角）+ 终端摘要（含同站冲突）。
依赖：skyfield + sgp4，装在项目内 .deps（PYTHONPATH=.deps），不装全局。
"""
import csv, os, json, os, sys, urllib.request, urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".deps"))
from skyfield.api import load, wgs84, EarthSatellite  # noqa: E402

GROUP = os.environ.get("GROUP", "starlink")
LIMIT = int(os.environ.get("LIMIT", "100"))
PREFIX = os.environ.get("PREFIX", "")
DAYS = float(os.environ.get("DAYS", "7"))
MASK_DEG = float(os.environ.get("MASK", "10"))
STEP_S = float(os.environ.get("STEP", "20"))
MIN_SAMPLES = int(os.environ.get("MIN_SAMPLES", "4"))  # 少于 4 个采样点（默认 80 s）的掠过不计为一次过境
START = datetime(2026, 11, 30, tzinfo=timezone.utc)

STATIONS = [
    ("beijing", 39.90, 116.40),
    ("kashi", 39.47, 75.99),
    ("sanya", 18.25, 109.51),
]

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)
PROXY = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY") or "http://127.0.0.1:7897"


def _has_tle(txt):
    return any(l.startswith("1 ") for l in txt.replace("\r\n", "\n").split("\n"))


def fetch_tle(group, limit):
    """读 data/tle/<group>.tle 缓存；缓存不是 TLE 就重下。CelesTrak 2 小时内重复下载会 403（限流，不是故障）：
    先试 gp.php?GROUP=，再试 supplemental/sup-gp.php?FILE=。"""
    cache = ROOT / "data" / "tle" / f"{group}.tle"
    txt = None
    if cache.exists() and cache.stat().st_size > 5000:
        txt = cache.read_text(encoding="utf-8", errors="replace")
        if _has_tle(txt):
            print(f"TLE  用缓存 {cache.relative_to(ROOT)}（{cache.stat().st_size/1e6:.2f} MB）")
        else:
            print(f"TLE  缓存不是 TLE 格式（{cache.stat().st_size/1e6:.2f} MB），重下")
            txt = None
    if txt is None:
        urls = [
            f"https://celestrak.org/NORAD/elements/gp.php?GROUP={group}&FORMAT=tle",
            f"https://celestrak.org/NORAD/elements/supplemental/sup-gp.php?FILE={group}&FORMAT=tle",
        ]
        op = urllib.request.build_opener(urllib.request.ProxyHandler({"https": PROXY, "http": PROXY}))
        for url in urls:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (passes.py)"})
                with op.open(req, timeout=120) as r:
                    cand = r.read().decode("utf-8", "replace")
            except urllib.error.HTTPError as e:
                print(f"TLE  {url} → HTTP {e.code}")
                continue
            if _has_tle(cand):
                txt = cand
                cache.parent.mkdir(parents=True, exist_ok=True)
                cache.write_text(txt, encoding="utf-8")
                print(f"TLE  下载并缓存 {cache.relative_to(ROOT)}（{cache.stat().st_size/1e6:.2f} MB）")
                break
            print(f"TLE  {url} → 返回的不是 TLE：{cand[:80]!r}")
        if txt is None:
            raise SystemExit("TLE 拿不到：缓存无效且两个端点都被限流。等 2 小时后重试，或手动 curl 到 data/tle/。")
    lines = [l.strip() for l in txt.replace("\r\n", "\n").split("\n") if l.strip()]
    sats, i = [], 0
    while i + 2 < len(lines) and len(sats) < limit:
        name, l1, l2 = lines[i], lines[i + 1], lines[i + 2]
        if l1.startswith("1 ") and l2.startswith("2 "):
            if not PREFIX or name.startswith(PREFIX):
                sats.append((name, l1, l2))
            i += 3
        else:
            i += 1
    return sats


def to_seconds(delta):
    return delta.total_seconds()


def main():
    sats = fetch_tle(GROUP, LIMIT)
    if not sats:
        raise SystemExit(f"TLE 解析出 0 颗（GROUP={GROUP} PREFIX={PREFIX!r}）：缓存内容不是 TLE 或前缀写错，"
                         f"删掉 data/tle/{GROUP}.tle 后重跑。")
    print(f"TLE  {len(sats)} 颗（{GROUP}），窗口 {DAYS} 天，步长 {STEP_S}s，仰角门限 {MASK_DEG}°")
    ts = load.timescale()
    n = int(DAYS * 86400 / STEP_S) + 1
    times = ts.utc(START.year, START.month, START.day, 0, 0,
                   [i * STEP_S for i in range(n)])
    observers = {name: (wgs84.latlon(lat, lon), name) for name, lat, lon in STATIONS}

    rows, per_station = [], {name: 0 for name, _, _ in STATIONS}
    import numpy as np
    visible_count = {name: np.zeros(n, dtype=np.int16) for name, _, _ in STATIONS}
    for k, (name, l1, l2) in enumerate(sats):
        try:
            sat = EarthSatellite(l1, l2, name, ts)
        except Exception:
            continue
        for sname, (obs, _) in observers.items():
            diff = sat - obs
            alt, _, _ = diff.at(times).altaz()
            vis = alt.degrees > MASK_DEG
            if not vis.any():
                continue
            visible_count[sname] += vis.astype(np.int16)
            idx = vis.nonzero()[0]
            start = idx[0]
            for j in range(1, len(idx) + 1):
                if j == len(idx) or idx[j] != idx[j - 1] + 1:
                    end = idx[j - 1]
                    t0 = START + timedelta(seconds=int(start * STEP_S))
                    t1 = START + timedelta(seconds=int(end * STEP_S))
                    if end - start < MIN_SAMPLES:
                        if j < len(idx):
                            start = idx[j]
                        continue
                    seg = alt.degrees[start:end + 1]
                    rows.append({
                        "station": sname, "sat": name,
                        "start_utc": t0.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "end_utc": t1.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "dur_s": int((t1 - t0).total_seconds()),
                        "max_el_deg": round(float(seg.max()), 2),
                    })
                    per_station[sname] += 1
                    if j < len(idx):
                        start = idx[j]
        if (k + 1) % 25 == 0:
            print(f"  … {k+1}/{len(sats)}")

    if not rows:
        raise SystemExit("0 次过境：检查仰角门限/最短时长，不要写出空 CSV 覆盖上一次结果。")
    rows.sort(key=lambda r: (r["station"], r["start_utc"]))
    tag = os.environ.get("TAG", "")
    out = OUT / (f"passes_{GROUP}_{tag}.csv" if tag else f"passes_{GROUP}.csv")
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    total_time = DAYS * 86400
    peak = {k: int(v.max()) for k, v in visible_count.items()}
    multi = {k: int((v > 1).sum()) for k, v in visible_count.items()}
    singles = {k: int((v == 1).sum()) for k, v in visible_count.items()}
    summary = {
        "group": GROUP, "prefix": PREFIX or None, "satellites": len(sats),
        "stations": [s[0] for s in STATIONS],
        "window_days": DAYS, "mask_deg": MASK_DEG, "step_s": STEP_S,
        "passes": per_station,
        "passes_total": len(rows),
        "passes_per_sat_per_day": {k: round(v / max(1, len(sats)) / DAYS, 2) for k, v in per_station.items()},
        "sat_minutes_visible": {k: round((visible_count[k].sum() * STEP_S) / 60) for k in visible_count},
        "simultaneous_peak": peak,
        "minutes_with_2plus_sats": {k: round(multi[k] * STEP_S / 60) for k in multi},
        "coverage_pct": {k: round(100 * (singles[k] + multi[k]) / n, 2) for k in singles},
        "single_antenna": {
            "covered_minutes": {k: round((singles[k] + multi[k]) * STEP_S / 60) for k in singles},
            "lost_sat_minutes": {k: round((visible_count[k].sum() - (singles[k] + multi[k])) * STEP_S / 60) for k in singles},
            "lost_pct": {k: round(100 * float((visible_count[k].sum() - (singles[k] + multi[k])) / max(1, visible_count[k].sum())), 1) for k in singles},
        },
        "median_dur_s": sorted(r["dur_s"] for r in rows)[len(rows) // 2] if rows else None,
        "max_el_deg": max((r["max_el_deg"] for r in rows), default=None),
        "csv": str(out.relative_to(ROOT)),
    }
    out.with_suffix(".json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
