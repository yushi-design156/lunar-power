#!/usr/bin/env python3
"""scaling_page.py — 200 / 2,000 / 10,577 颗三档对比页（单文件离线 HTML）。

用法：python3 scripts/scaling_page.py
输入：out/passes_active.json（200）、out/passes_starlink_2000.json、out/passes_full20.json
输出：out/scaling.html
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETS = [
    ("200", "out/passes_active.json"),
    ("2,000", "out/passes_starlink_2000.json"),
    ("10,577", "out/passes_full20.json"),
]
STATIONS = [("beijing", "北京"), ("kashi", "喀什"), ("sanya", "三亚")]

rows = []
for label, rel in SETS:
    d = json.loads((ROOT / rel).read_text())
    sm, cov, peak = d["sat_minutes_visible"], d["coverage_pct"], d["simultaneous_peak"]
    rows.append({
        "label": label, "sats": d["satellites"], "step": d["step_s"],
        "total": d["passes_total"], "median": d["median_dur_s"],
        "peak": peak, "cov": cov,
        "conc": {s: round(sm[s] / (d["window_days"] * 1440), 1) for s in sm},
        "per_sat": {s: round(d["passes"][s] / (d["satellites"] * d["window_days"]), 2) for s in d["passes"]},
        "lost": {s: round(100 * (1 - (d["single_antenna"]["covered_minutes"][s] if "single_antenna" in d
                                      else cov[s] / 100 * d["window_days"] * 1440) / (sm[s] or 1)), 1) for s in sm},
    })

maxconc = max(max(r["conc"].values()) for r in rows)


def bar(v, color="#7cc4ff"):
    w = 0 if not v else max(2, round(560 * v / maxconc))
    return f'<svg width="580" height="14"><rect x="0" y="2" width="{w}" height="10" rx="3" fill="{color}"/></svg>'


cards = []
for r in rows:
    st = "".join(
        f"<tr><td>{cn}</td><td>{r['peak'][s]}</td><td>{r['conc'][s]}</td>"
        f"<td>{r['cov'][s]:.1f}%</td><td>{r['lost'][s]}%</td><td>{bar(r['conc'][s])}</td></tr>"
        for s, cn in STATIONS)
    cards.append(f"""
  <section class="card">
    <div class="k">{r['label']} 颗（步长 {r['step']:.0f} s）</div>
    <div class="big">{r['total']:,} 次过境 / 7 天</div>
    <div class="sub">中位时长 {r['median']} s · 平均同时在轨 = 卫星分钟 ÷ 10,080</div>
    <table><thead><tr><th>站</th><th>峰值同时可见</th><th>平均同时可见</th><th>覆盖率</th><th>单天线丢失</th><th></th></tr></thead>
    <tbody>{st}</tbody></table>
  </section>""")

last = rows[-1]
last_total = last["total"]
per_sat = last["per_sat"]["beijing"]
html = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>收敛检查 · 200 / 2,000 / 10,577 颗</title>
<style>
:root{{color-scheme:dark}}
body{{margin:0;background:#080b10;color:#e8eef7;font:15px/1.6 -apple-system,"PingFang SC",system-ui,sans-serif}}
main{{max-width:760px;margin:0 auto;padding:28px 18px 60px}}
h1{{font-size:20px;font-weight:600;margin:0 0 6px}}
.lead{{color:#8b9bb0;font-size:13px;margin:0 0 22px}}
.card{{background:#111721;border:1px solid #1e2733;border-radius:12px;padding:16px 18px;margin:0 0 14px}}
.k{{color:#7cc4ff;font-size:12px;letter-spacing:.04em}}
.big{{font-size:24px;font-weight:600;margin:4px 0 2px}}
.sub{{color:#8b9bb0;font-size:12.5px;margin-bottom:10px}}
table{{width:100%;border-collapse:collapse;font-size:12.5px}}
th{{text-align:left;color:#7d8ea3;font-weight:500;border-bottom:1px solid #1e2733;padding:4px 6px 4px 0}}
td{{padding:5px 6px 5px 0;border-bottom:1px solid #161d27;white-space:nowrap}}
td:last-child{{width:590px}}
.note{{color:#8b9bb0;font-size:12px;border-top:1px solid #1e2733;margin-top:20px;padding-top:12px}}
</style></head><body><main>
<h1>卫星数量从 200 扩到 10,577：覆盖是否收敛</h1>
<p class="lead">同一套 TLE（CelesTrak starlink 组，2026-11-30 快照）、同一组地面站、同一 7 天窗口、仰角门限 10°，步长 20 s。数据只来自公开 TLE，无估计值。</p>
{''.join(cards)}
<div class="note">
<b>读法</b>：峰值与平均同时可见数随卫星数近似线性上涨（10,577 颗时北京平均 209 颗同时在空），覆盖率在 2,000 颗就饱和到 100%。
单天线一次只能对准一颗卫星，所以丢失比例从 200 颗的 69% 涨到 99.5%——<b>卫星越多，排班和天线数越是瓶颈，而不是可见性</b>。
10,577 颗时过境总数 {last_total:,} 次（7 天），平均每颗卫星每天对北京 {per_sat:.1f} 次过境。<br>
不能证明的事：这是几何可见，不含链路预算、天气、遮挡、频率协调、终端成本；也不代表任何一家公司实际提供的服务。
</div>
</main></body></html>"""

out = ROOT / "out" / "scaling.html"
out.write_text(html)
print(f"wrote {out} {out.stat().st_size:,} B")
