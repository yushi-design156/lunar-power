#!/usr/bin/env python3
"""coverage_page.py — 把 out/passes_*.csv + json 变成单文件 HTML（离线、手机可开）。

用法：python3 scripts/coverage_page.py out/passes_active.csv
输出：out/coverage_active.html
不引入任何外部库或 CDN；图是内联 SVG。
"""
import csv, json, sys, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "out" / "passes_active.csv"
sum_path = csv_path.with_suffix(".json")
sm = json.loads(sum_path.read_text())
rows = list(csv.DictReader(csv_path.open()))
stations = sm["stations"]

# 每小时（北京时间 UTC+8）起始过境数
hours = {s: [0] * 24 for s in stations}
for r in rows:
    h = (int(r["start_utc"][11:13]) + 8) % 24
    hours[r["station"]][h] += 1

durs = sorted(int(r["dur_s"]) for r in rows)
median_dur = durs[len(durs) // 2] if durs else 0

W, H, PAD = 720, 150, 26


def bars(vals):
    mx = max(vals) or 1
    bw = (W - 2 * PAD) / 24
    out = []
    for i, v in enumerate(vals):
        h = (H - 2 * PAD) * v / mx
        x = PAD + i * bw
        out.append(
            f'<rect x="{x:.1f}" y="{H-PAD-h:.1f}" width="{bw-2:.1f}" height="{h:.1f}" fill="#4fc3f7" opacity="0.75"/>'
        )
    for i in range(0, 24, 6):
        x = PAD + i * bw
        out.append(f'<text x="{x:.1f}" y="{H-8}" fill="#8899a6" font-size="10">{i}:00</text>')
    return "".join(out)


cards = []
for s in stations:
    cards.append(f"""
    <div class="card">
      <div class="k">{s}</div>
      <div class="v">{sm['passes'][s]:,} 次过境 / 7 天</div>
      <div class="s">覆盖率 {sm['coverage_pct'][s]}% · 峰值同时可见 {sm['simultaneous_peak'][s]} 颗 · 双星以上 {sm['minutes_with_2plus_sats'][s]:,} 分钟</div>
      <svg viewBox="0 0 {W} {H}" width="100%" height="150">{bars(hours[s])}</svg>
      <div class="s">横轴=北京时间 0–24 时；纵轴=该小时开始的过境数</div>
    </div>""")

html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>过境与冲突实测 · {sm['satellites']} 颗 STARLINK</title>
<style>
 body{{margin:0;background:#0b0f14;color:#e6edf3;font:14px/1.6 -apple-system,"PingFang SC",sans-serif}}
 header{{padding:28px 20px 8px;max-width:900px;margin:0 auto}}
 h1{{font-size:20px;margin:0 0 6px}}
 .sub{{color:#8899a6;font-size:12px}}
 .wrap{{max-width:900px;margin:0 auto;padding:0 20px 40px}}
 .card{{background:#121a23;border:1px solid #1f2b38;border-radius:10px;padding:14px 16px;margin:14px 0}}
 .k{{color:#4fc3f7;font-weight:600}}
 .v{{font-size:18px;margin:2px 0 4px}}
 .s{{color:#8899a6;font-size:12px}}
 table{{border-collapse:collapse;width:100%;margin:10px 0;font-size:13px}}
 td,th{{border-bottom:1px solid #1f2b38;padding:6px 4px;text-align:left}}
 .note{{color:#8899a6;font-size:12px;border-left:2px solid #2c3e50;padding-left:10px;margin:16px 0}}
 b.warn{{color:#ffb74d}}
</style></head><body>
<header>
  <h1>过境与冲突实测：{sm['satellites']} 颗 STARLINK × {len(stations)} 个中国地面站 × {int(sm['window_days'])} 天</h1>
  <div class="sub">数据：CelesTrak 公开 TLE（active 组，{sm['group']}，抓取日 2026-11-30）· 仰角门限 {sm['mask_deg']}° · 步长 {int(sm['step_s'])} s · 生成：scripts/passes.py</div>
</header>
<div class="wrap">
  {''.join(cards)}
  <div class="card">
    <table>
      <tr><th>站</th><th>过境/星/天</th><th>中位时长</th><th>可见卫星分钟</th><th>覆盖率</th></tr>
      {''.join(f"<tr><td>{s}</td><td>{sm['passes_per_sat_per_day'][s]}</td><td>{median_dur} s</td><td>{sm['sat_minutes_visible'][s]:,}</td><td>{sm['coverage_pct'][s]}%</td></tr>" for s in stations)}
    </table>
  </div>
  <div class="note">
    <b>这份数据能证明什么</b>：用公开 TLE 和公开轨道力学，就能算出「一个站每天有多少次过境、什么时候几颗星同时可见、需要几副天线」。
    这正是星座运行软件的第一个可交付物。<br>
    <b>不能证明什么</b>：①只算了 {sm['satellites']} 颗（在轨 STARLINK 的 {round(100*sm['satellites']/10576,1)}%），全星座数字会更高；
    ②没有链路预算与频谱约束，所以「可见」不等于「可用」；③仰角门限 {sm['mask_deg']}° 与步长 {int(sm['step_s'])} s 会漏掉极短过境（&lt;{int(sm['step_s'])*4} s 已剔除）。<br>
    峰值同时可见 {max(sm['simultaneous_peak'].values())} 颗 = 一个站要同时接收这么多颗，必须做排班或加天线，否则丢数据。这就是要卖的东西。
  </div>
</div></body></html>"""

out = csv_path.with_name(f"coverage_{csv_path.stem.split('_', 1)[-1]}.html")
out.write_text(html, encoding="utf-8")
print(f"wrote {out} {out.stat().st_size:,} B")
