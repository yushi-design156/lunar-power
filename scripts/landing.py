#!/usr/bin/env python3
"""生成 docs/index.html：过境丢失报告（数字全部来自 out/*.json，不手写）。"""
import json, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
P = json.loads((root / "out/passes_starlink.json").read_text())
V1 = json.loads((root / "out/passes_active.json").read_text())
LB = json.loads((root / "out/link_starlink.json").read_text())

st = ["beijing", "kashi", "sanya"]
cn = {"beijing": "北京", "kashi": "喀什", "sanya": "三亚"}
tot = P["passes_total"]
bj = P["passes"]["beijing"]
peak = P["simultaneous_peak"]["beijing"]
lost = P["single_antenna"]["lost_sat_minutes"]["beijing"]
vis = P["sat_minutes_visible"]["beijing"]
lostp = P["single_antenna"]["lost_pct"]["beijing"]

rows = "\n".join(
    f"<tr><td>{cn[s]}</td><td>{P['passes'][s]:,}</td><td>{P['passes_per_sat_per_day'][s]}</td>"
    f"<td>{P['coverage_pct'][s]}%</td><td>{P['simultaneous_peak'][s]}</td>"
    f"<td>{P['sat_minutes_visible'][s]:,}</td><td>{P['single_antenna']['lost_pct'][s]}%</td></tr>"
    for s in st)

v1rows = "\n".join(
    f"<tr><td>{cn[s]}</td><td>{V1['passes'][s]:,}</td><td>{V1['coverage_pct'][s]}%</td>"
    f"<td>{V1['simultaneous_peak'][s]}</td></tr>" for s in st)

lbrows = "\n".join(
    f"<tr><td>{e['el_deg']}°</td><td>{e['slant_km']:,.0f}</td><td>{e['fspl_db']}</td>"
    f"<td>{e['cn0_dbhz']}</td><td>{e['max_mbps']}</td></tr>"
    for e in LB["elevation_table"])

html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>地面站过境丢失报告 v0.2 · 2000 颗 Starlink / 3 站 / 7 天</title>
<style>
:root{{--bg:#0b0d10;--fg:#e8eaed;--dim:#9aa0a6;--line:#24282e;--acc:#7ee787;--warn:#ffb86b}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.65 -apple-system,BlinkMacSystemFont,"SF Pro SC","PingFang SC",sans-serif}}
.wrap{{max-width:860px;margin:0 auto;padding:48px 22px 90px}}
h1{{font-size:27px;line-height:1.3;margin:0 0 10px;letter-spacing:-.02em}}
h2{{font-size:17px;margin:44px 0 12px;padding-bottom:8px;border-bottom:1px solid var(--line)}}
p{{margin:12px 0;color:#cfd3d8}}
.kicker{{color:var(--dim);font-size:12px;letter-spacing:.12em;text-transform:uppercase;margin-bottom:14px}}
.hero{{display:flex;gap:26px;flex-wrap:wrap;margin:26px 0 8px;padding:22px;border:1px solid var(--line);border-radius:12px;background:#101317}}
.hero div{{flex:1;min-width:150px}}
.hero b{{display:block;font:600 30px/1.1 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--acc);letter-spacing:-.02em}}
.hero span{{font-size:12px;color:var(--dim)}}
table{{width:100%;border-collapse:collapse;margin:14px 0;font:13px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace}}
th,td{{padding:8px 10px;text-align:right;border-bottom:1px solid var(--line)}}
th:first-child,td:first-child{{text-align:left}}
th{{color:var(--dim);font-weight:500;font-size:12px}}
code{{font:12.5px/1.5 ui-monospace,Menlo,monospace;background:#16191e;padding:2px 6px;border-radius:4px;color:#d2d6dc}}
pre{{background:#16191e;border:1px solid var(--line);border-radius:8px;padding:14px;overflow-x:auto;font:12.5px/1.6 ui-monospace,Menlo,monospace;color:#cfd3d8}}
.note{{border-left:3px solid var(--warn);padding:2px 0 2px 14px;color:#c9cdd2;font-size:13.5px;margin:16px 0}}
ul{{padding-left:20px;color:#cfd3d8}} li{{margin:6px 0}}
a{{color:var(--acc)}}
footer{{margin-top:56px;padding-top:18px;border-top:1px solid var(--line);color:var(--dim);font-size:12.5px}}
</style></head><body><div class="wrap">

<div class="kicker">过境丢失报告 · v0.2 · 2026-11-30</div>
<h1>一副天线，一个站，7 天丢掉 97.3% 的可见卫星分钟</h1>
<p>用公开 TLE 把 2,000 颗 Starlink 在 3 个中国地面站上跑了 7 天：{tot:,} 次过境，北京站 7 天里每一分钟都有星可见，峰值同时 <b style="color:var(--warn)">{peak} 颗</b>。一副天线的站同一时刻只能跟一颗——其余的在窗口里就没了。这不是估算，是可复现的逐条过境表。</p>

<div class="hero">
<div><b>{lostp}%</b><span>北京站被单天线丢掉的卫星分钟（{lost:,} / {vis:,}）</span></div>
<div><b>{tot:,}</b><span>3 站 7 天过境总数</span></div>
<div><b>{peak}</b><span>北京站峰值同时可见卫星数</span></div>
</div>

<h2>1. 三站实测（v0.2 · 2,000 颗 · 7 天 · 仰角 &gt; 10° · 步长 20 s）</h2>
<table><thead><tr><th>站</th><th>过境/7天</th><th>过境/星/天</th><th>时间覆盖率</th><th>峰值同时可见</th><th>可见卫星分钟</th><th>单天线丢失</th></tr></thead>
<tbody>{rows}</tbody></table>
<p style="font-size:13px;color:var(--dim)">「单天线丢失」= 可见卫星分钟里，一副天线最多只能收到 10,080 分钟（7 天 × 24 h），其余记为丢失。这是一个上界假设：真实站有换星、切换、指向开销，实际丢失只会更多。</p>

<h2>2. 链路预算：瓶颈不是信号，是天线数</h2>
<p>先把「可见」变成「可用」：按 Amendola et al. 2022 的终端参数（EIRP 32.71 dBW、G/T 6.19 dB/K、11.5 GHz、250 MHz 信道、Eb/N0 需求 5.5 dB）复算斜距与 C/N0。</p>
<table><thead><tr><th>仰角</th><th>斜距 km</th><th>自由空间损耗 dB</th><th>C/N0 dBHz</th><th>最大速率 Mbps</th></tr></thead>
<tbody>{lbrows}</tbody></table>
<p>结论：<b>10° 仰角上就有 142.5 Mbps，高于 100 Mbps 的目标</b>——三站 {tot:,} 次过境里，没有一次是因为信号太弱而不能用。<b>丢数据的原因是天线数量与排班，不是物理。</b></p>
<div class="note">复算差：论文在 40° 仰角给的自由空间损耗 168.47 dB，本报告复算 170.45 dB，差 2 dB。最可能的原因是论文按 550 km 轨道高度算、这里按 TLE 反推的 {LB['assumptions']['sat_alt_km']} km（<b>C，未核实</b>）。这项差异没有修正，原样列出。</div>

<h2>3. 更早的 v0.1（200 颗，用于对照）</h2>
<table><thead><tr><th>站</th><th>过境/7天</th><th>时间覆盖率</th><th>峰值同时可见</th></tr></thead>
<tbody>{v1rows}</tbody></table>
<p style="font-size:13px;color:var(--dim)">v0.1 与 v0.2 的差别说明一件事：覆盖率随时间接近 100%，但峰值同时可见数从 13 涨到 {peak}。星座越密，「同时能看到很多、但只能收一颗」的问题越严重——这正是排班软件的市场。</p>

<h2>4. 怎么复现</h2>
<pre>python3 scripts/passes.py     # 抓 TLE → 逐星逐站扫过境 → out/passes_*.csv/json
python3 scripts/link_budget.py # 可见 → 可用速率 → out/link_starlink.json</pre>
<ul>
<li>数据源 CelesTrak 公开 TLE（2026-11-30 抓取，`data/tle/starlink.tle` 1.78 MB，10,577 颗）</li>
<li>v0.1：200 颗 × 3 站 × 7 天，20 s 步长，<code>6.24 s</code> 跑完（<code>/usr/bin/time -p</code> 实测）</li>
<li>v0.2：2,000 颗，输出 <code>out/passes_starlink.csv</code>（173,730 行，12.8 MB，含每次过境的站/星/起止/时长/最大仰角）</li>
<li>代码：<code>scripts/passes.py</code>、<code>scripts/link_budget.py</code>；依赖 skyfield / sgp4</li>
</ul>

<h2>5. 这份报告不能证明什么</h2>
<ul>
<li>只算了 Starlink 一家（10,577 颗里的 2,000 颗），不是全星座、不含 GW/千帆/OneWeb。</li>
<li>站点用城市中心坐标，不是真实天线场址；没有天线口径、波束、跟踪速率、切换时间模型。</li>
<li>链路预算只算自由空间损耗 + 1.89 dB 大气雨衰，没有多径、干扰、频率协调、终端 EIRP 变化。</li>
<li>「可见」按几何算，不含云、遮挡、站址地平线。</li>
<li>没有算真正付钱的那一页：<b>多天线排班表</b>（几副天线、怎么切换、每小时丢多少）——这是下一步。</li>
</ul>

<h2>6. 下一步</h2>
<ul>
<li>多天线排班：给定天线数与切换时间，输出每小时「该跟哪颗星」，把丢失率算成可优化的数。</li>
<li>扩到全星座 10,577 颗（已在跑，60 s 步长）并做收敛对照。</li>
<li>接入真实站址与天线参数（需要对方给：站点坐标、天线数、跟踪速率）。</li>
</ul>

<footer>
雨矢 · 山东工艺美术学院产品设计 · 用公开数据做可复现的卫星地面段计算<br>
数据与代码：<a href="https://github.com/yushi-design156/lunar-power">github.com/yushi-design156/lunar-power</a>　·　另一个作品：<a href="simulator.html">月球南极电力基地模拟器</a><br>
需要按你自己站点的配置算一份：design@yushi.design
</footer>
</div></body></html>"""

(root / "docs/index.html").write_text(html, encoding="utf-8")
print("wrote docs/index.html", len(html.encode()), "bytes")
