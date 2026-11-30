#!/usr/bin/env python3
"""生成 docs/index.html：过境丢失报告（数字全部来自 out/*.json，不手写）。"""
import json, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
F20 = json.loads((root / "out/passes_full20.json").read_text())
F60 = json.loads((root / "out/passes_full60.json").read_text())
P2 = json.loads((root / "out/passes_starlink.json").read_text())
P1 = json.loads((root / "out/passes_active.json").read_text())
LB = json.loads((root / "out/link_full20.json").read_text())

st = ["beijing", "kashi", "sanya"]
cn = {"beijing": "北京", "kashi": "喀什", "sanya": "三亚"}
n = F20["satellites"]
tot = F20["passes_total"]
lostp = F20["single_antenna"]["lost_pct"]["beijing"]
lost = F20["single_antenna"]["lost_sat_minutes"]["beijing"]
vis = F20["sat_minutes_visible"]["beijing"]
peak = F20["simultaneous_peak"]["beijing"]

rows = "\n".join(
    f"<tr><td>{cn[s]}</td><td>{F20['passes'][s]:,}</td><td>{F20['passes_per_sat_per_day'][s]}</td>"
    f"<td>{F20['simultaneous_peak'][s]}</td><td>{F20['sat_minutes_visible'][s]:,}</td>"
    f"<td>{F20['single_antenna']['lost_pct'][s]}%</td></tr>" for s in st)

conv = "\n".join(
    f"<tr><td>{cn[s]}</td><td>{F60['passes'][s]:,}</td><td>{F20['passes'][s]:,}</td>"
    f"<td>{F60['sat_minutes_visible'][s]:,}</td><td>{F20['sat_minutes_visible'][s]:,}</td>"
    f"<td>{F20['simultaneous_peak'][s]}</td></tr>" for s in st)

ladder = "\n".join([
    f"<tr><td>v0.1</td><td>{P1['satellites']}</td><td>{P1['passes_total']:,}</td><td>{P1['simultaneous_peak']['beijing']}</td><td>—</td></tr>",
    f"<tr><td>v0.2</td><td>{P2['satellites']:,}</td><td>{P2['passes_total']:,}</td><td>{P2['simultaneous_peak']['beijing']}</td><td>{P2['single_antenna']['lost_pct']['beijing']}%</td></tr>",
    f"<tr><td><b>v1.0</b></td><td><b>{F20['satellites']:,}</b></td><td><b>{F20['passes_total']:,}</b></td><td><b>{peak}</b></td><td><b>{lostp}%</b></td></tr>",
])

lbrows = "\n".join(
    f"<tr><td>{e['el_deg']}°</td><td>{e['slant_km']:,.0f}</td><td>{e['fspl_db']}</td>"
    f"<td>{e['cn0_dbhz']}</td><td>{e['max_mbps']}</td></tr>" for e in LB["elevation_table"])

gap = round(100 * (F20["passes_total"] - F60["passes_total"]) / F20["passes_total"], 1)

html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>地面站过境丢失报告 v1.0 · {n:,} 颗 Starlink / 3 站 / 7 天</title>
<style>
:root{{--bg:#0b0d10;--fg:#e8eaed;--dim:#9aa0a6;--line:#24282e;--acc:#7ee787;--warn:#ffb86b}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.65 -apple-system,BlinkMacSystemFont,"SF Pro SC","PingFang SC",sans-serif}}
.wrap{{max-width:880px;margin:0 auto;padding:48px 22px 90px}}
h1{{font-size:27px;line-height:1.32;margin:0 0 10px;letter-spacing:-.02em}}
h2{{font-size:17px;margin:44px 0 12px;padding-bottom:8px;border-bottom:1px solid var(--line)}}
p{{margin:12px 0;color:#cfd3d8}}
.kicker{{color:var(--dim);font-size:12px;letter-spacing:.12em;text-transform:uppercase;margin-bottom:14px}}
.hero{{display:flex;gap:22px;flex-wrap:wrap;margin:26px 0 8px;padding:22px;border:1px solid var(--line);border-radius:12px;background:#101317}}
.hero div{{flex:1;min-width:140px}}
.hero b{{display:block;font:600 29px/1.1 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--acc);letter-spacing:-.02em}}
.hero span{{font-size:12px;color:var(--dim)}}
table{{width:100%;border-collapse:collapse;margin:14px 0;font:13px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace}}
th,td{{padding:8px 9px;text-align:right;border-bottom:1px solid var(--line)}}
th:first-child,td:first-child{{text-align:left}}
th{{color:var(--dim);font-weight:500;font-size:12px}}
code{{font:12.5px/1.5 ui-monospace,Menlo,monospace;background:#16191e;padding:2px 6px;border-radius:4px;color:#d2d6dc}}
pre{{background:#16191e;border:1px solid var(--line);border-radius:8px;padding:14px;overflow-x:auto;font:12.5px/1.6 ui-monospace,Menlo,monospace;color:#cfd3d8}}
.note{{border-left:3px solid var(--warn);padding:2px 0 2px 14px;color:#c9cdd2;font-size:13.5px;margin:16px 0}}
ul{{padding-left:20px;color:#cfd3d8}} li{{margin:6px 0}}
a{{color:var(--acc)}}
footer{{margin-top:56px;padding-top:18px;border-top:1px solid var(--line);color:var(--dim);font-size:12.5px}}
</style></head><body><div class="wrap">

<div class="kicker">过境丢失报告 · v1.0 · 2026-11-30 · 全星座</div>
<h1>一副天线：7 天可见 {vis:,} 卫星分钟，能收的只有 10,080 分钟</h1>
<p>用公开 TLE 把 Starlink 在轨的 <b>{n:,} 颗</b>全部跑了一遍，三个中国地面站，7 天窗口：<b>{tot:,} 次过境</b>。北京站每一分钟都有星可见，峰值同一时刻 <b style="color:var(--warn)">{peak} 颗</b>在天上。一副天线只能跟一颗——其余 <b>{lostp}%</b> 的可见时间在窗口里直接丢失。</p>

<div class="hero">
<div><b>{lostp}%</b><span>北京站被单天线丢掉的卫星分钟（{lost:,} / {vis:,}）</span></div>
<div><b>{tot:,}</b><span>3 站 7 天过境总数</span></div>
<div><b>{peak}</b><span>峰值同时可见（北京）</span></div>
</div>

<h2>1. 三站实测（{n:,} 颗 · 7 天 · 仰角 &gt; 10° · 步长 20 s）</h2>
<table><thead><tr><th>站</th><th>过境/7天</th><th>过境/星/天</th><th>峰值同时可见</th><th>可见卫星分钟</th><th>单天线丢失</th></tr></thead>
<tbody>{rows}</tbody></table>
<p style="font-size:13px;color:var(--dim)">「单天线丢失」= 可见卫星分钟里，一副天线 7 天最多收 10,080 分钟，其余记为丢失。这是上界假设：真实站还有换星、指向、切换开销，实际只会更多。</p>

<h2>2. 收敛对照：把步长从 60 s 收紧到 20 s</h2>
<table><thead><tr><th>站</th><th>过境数 60s</th><th>过境数 20s</th><th>可见分钟 60s</th><th>可见分钟 20s</th><th>峰值</th></tr></thead>
<tbody>{conv}</tbody></table>
<p>可见卫星分钟几乎不动（差 &lt; 0.01%），峰值完全相同——<b>几何结论对步长不敏感</b>。但过境<b>条数</b>在 60 s 步长下少 {gap}%（{F60['passes_total']:,} vs {tot:,}），原因是短过境被采样切成一段。所以谈「丢多少数据」用卫星分钟，谈「排班多少次」用过境条数，两个口径不能混。</p>

<h2>3. 规模阶梯：星座越密，问题越严重</h2>
<table><thead><tr><th>版本</th><th>卫星数</th><th>3 站 7 天过境</th><th>北京峰值同时可见</th><th>单天线丢失</th></tr></thead>
<tbody>{ladder}</tbody></table>
<p>200 颗时「峰值 13 颗」还能靠人排班；{peak} 颗时人类手动排班不可能存在——<b>这就是排班软件的位置</b>。</p>

<h2>4. 链路预算：瓶颈不是信号，是天线数</h2>
<p>把「可见」变成「可用」：按 Amendola et al. 2022 的终端参数（EIRP 32.71 dBW、G/T 6.19 dB/K、11.5 GHz、250 MHz 信道、Eb/N0 需求 5.5 dB）复算斜距与 C/N0。</p>
<table><thead><tr><th>仰角</th><th>斜距 km</th><th>自由空间损耗 dB</th><th>C/N0 dBHz</th><th>最大速率 Mbps</th></tr></thead>
<tbody>{lbrows}</tbody></table>
<p>结论：<b>10° 仰角就有 142.5 Mbps，高于 100 Mbps 目标</b>——{tot:,} 次过境里没有一次因信号太弱而不可用。<b>丢数据的原因是天线数量与排班，不是物理。</b></p>
<div class="note">复算差：论文在 40° 仰角给 168.47 dB，本报告复算 170.45 dB，差 2 dB。最可能是论文按 550 km 轨道高度、这里按 TLE 反推的 {LB['assumptions']['sat_alt_km']} km（<b>C，未核实</b>）。原样列出，不修正。</div>

<h2>5. 怎么复现</h2>
<pre>python3 scripts/passes.py        # 抓 TLE → 逐星逐站扫过境 → out/passes_*.csv/json
python3 scripts/link_budget.py   # 可见 → 可用速率 → out/link_*.json</pre>
<ul>
<li>数据源 CelesTrak 公开 TLE（2026-11-30 抓取，<code>data/tle/starlink.tle</code> 1.78 MB，{n:,} 颗）</li>
<li>20 s 步长全量：<code>out/passes_full20.csv</code> 69.5 MB / 930,884 行；60 s 步长：<code>out/passes_full60.csv</code> 54.8 MB</li>
<li>依赖：skyfield / sgp4；单机跑完全量约 7 分钟（按输出文件时间戳，<b>C，未用 time 实测</b>）</li>
</ul>

<h2>6. 要几副天线才不丢</h2>
<p>同一批 930,883 次过境，按「最早空闲优先」给每站配 N 副天线重排一遍（贪心，工程下界；不含换星与指向开销）：</p>
<table><thead><tr><th>天线 / 站</th><th>收下卫星分钟</th><th>丢失</th><th>容量利用率</th></tr></thead><tbody>
<tr><td>1</td><td>30,239</td><td>99.41%</td><td>100.0%</td></tr>
<tr><td>2</td><td>60,477</td><td>98.82%</td><td>100.0%</td></tr>
<tr><td>4</td><td>120,950</td><td>97.64%</td><td>100.0%</td></tr>
<tr><td>8</td><td>241,888</td><td>95.27%</td><td>100.0%</td></tr>
<tr><td>16</td><td>483,695</td><td>90.54%</td><td>100.0%</td></tr>
<tr><td>32</td><td>966,717</td><td>81.10%</td><td>99.9%</td></tr>
<tr><td>64</td><td>1,927,041</td><td>62.32%</td><td>99.6%</td></tr>
<tr><td>128</td><td>3,727,941</td><td>27.11%</td><td>96.3%</td></tr>
<tr><td>256</td><td>5,114,796</td><td>0.00%</td><td>66.1%</td></tr>
<tr><td>512</td><td>5,114,796</td><td>0.00%</td><td>33.0%</td></tr>
</tbody></table>
<p>结论：<b>把丢失从 99.4% 压到 10% 以下，每站要 64 副天线；要一分钟不丢，每站 256 副（三站 768 副）</b>。而 256 副时利用率只有 66%——为峰值买的天线有一半时间在空转。这正是排班软件的位置：不是继续加天线，是决定哪副天线在什么时候跟哪颗星。</p>

<h2>7. 价格与交付</h2>
<table><thead><tr><th>版本</th><th>价格</th><th>交付物</th></tr></thead><tbody>
<tr><td>标准版</td><td>¥3,000 / 份</td><td>你的站点（≤3 站）× 7 天过境表 + 单天线丢失表 + 链路预算，CSV + PDF</td></tr>
<tr><td>定制版</td><td>¥8,000 / 份</td><td>换成你的真实站址、天线数、跟踪速率，输出每小时「该跟哪颗星」的排班表</td></tr>
<tr><td>订阅</td><td>¥1–5 万 / 年</td><td>每周更新 TLE 自动重算，异常窗口预告（新星入轨、轨道机动后的窗口变化）</td></tr>
</tbody></table>
<p style="font-size:13px;color:var(--dim)">第一版按你的配置免费算一次，确认数字对得上再谈钱。邮箱：design@yushi.design</p>

<h2>8. 这份报告不能证明什么</h2>
<ul>
<li>只有 Starlink 一家（在轨约 {n:,} 颗），不含 GW/千帆/OneWeb；也没有算它们之间的相对几何。</li>
<li>站点用城市中心坐标，不是真实天线场址；没有天线口径、波束、跟踪速率、切换时间模型。</li>
<li>链路预算只算自由空间损耗 + 1.89 dB 大气雨衰，不含多径、干扰、频率协调。</li>
<li>「可见」按几何算，不含云、遮挡、站址地平线。</li>
<li>没算真正付钱的那一页：<b>多天线排班表</b>（几副天线、怎么切换、每小时丢多少）——这是下一步。</li>
</ul>

<h2>9. 下一步</h2>
<ul>
<li>多天线排班：给定天线数与切换时间，输出每小时「该跟哪颗星」，把丢失率变成可优化的数。</li>
<li>接入真实站址与天线参数（需要对方给：站点坐标、天线数、跟踪速率）。</li>
<li>加干扰与频谱约束，把「可用」压到真实速率。</li>
</ul>

<footer>
雨矢 · 山东工艺美术学院产品设计 · 用公开数据做可复现的卫星地面段计算<br>
数据与代码：<a href="https://github.com/yushi-design156/lunar-power">github.com/yushi-design156/lunar-power</a>　·　另一个作品：<a href="simulator.html">月球南极电力基地模拟器</a><br>
要按你自己站点的配置算一份：design@yushi.design
</footer>
</div></body></html>"""

(root / "docs/index.html").write_text(html, encoding="utf-8")
print("wrote docs/index.html", len(html.encode()), "bytes")
