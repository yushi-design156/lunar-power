#!/usr/bin/env python3
"""多天线排班：给定天线数 N，用「最早空闲优先」贪心分配过境，算能收下多少卫星分钟。

输入 out/passes_full20.csv（station,sat,start_utc,end_utc,dur_s,max_el_deg）
输出 out/schedule.json + 终端表

口径（必须跟报告一致）：
- 可见卫星分钟 = 该站 7 天所有过境 dur_s 之和 / 60
- 一副天线 7 天最多 10,080 分钟（7×24×60），所以 N 副 = 10,080×N 上限
- 贪心不保证最优，是「工程上能立刻做到」的下界；真实系统还有换星/指向开销
"""
import csv, json, heapq, os
from collections import defaultdict
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "out", "passes_full20.csv")
OUT = os.path.join(ROOT, "out", "schedule.json")
ANT = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512]

def ts(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").timestamp()

def main():
    passes = defaultdict(list)          # station -> [(start, end)]
    for r in csv.DictReader(open(SRC, newline="")):
        passes[r["station"]].append((ts(r["start_utc"]), ts(r["end_utc"])))

    res = {"antennas": ANT, "stations": {}, "total": {}}
    tot_vis = 0.0
    served_by_n = {n: 0.0 for n in ANT}

    for st, ps in passes.items():
        ps.sort()
        vis_min = sum(e - s for s, e in ps) / 60.0
        tot_vis += vis_min
        row = {"passes": len(ps), "visible_min": round(vis_min, 1)}
        for n in ANT:
            free = []           # min-heap of antenna free timestamps
            served = 0.0
            for s, e in ps:
                if free and free[0] <= s:
                    heapq.heapreplace(free, e)
                    served += e - s
                elif len(free) < n:
                    heapq.heappush(free, e)
                    served += e - s
                # else: 所有天线都在忙 -> 这一次彻底丢掉
            row[f"n{n}_served_min"] = round(served / 60.0, 1)
            row[f"n{n}_lost_pct"] = round(100 * (1 - served / (vis_min * 60)), 2)
            served_by_n[n] += served / 60.0
        res["stations"][st] = row

    for n in ANT:
        cap = 10080.0 * n * len(passes)
        lost = 100 * (1 - served_by_n[n] / tot_vis)
        res["total"][f"n{n}"] = {
            "served_min": round(served_by_n[n], 1),
            "capacity_min": cap,
            "utilization_pct": round(100 * served_by_n[n] / cap, 1),
            "lost_pct": round(lost, 2),
        }
    res["total"]["visible_min"] = round(tot_vis, 1)

    json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
    print(f"visible_min={tot_vis:,.0f}  stations={list(passes)}  -> {OUT}")
    print(f"{'天线':>4} {'收下分钟':>12} {'丢失%':>7} {'容量利用率%':>12}")
    for n in ANT:
        t = res["total"][f"n{n}"]
        print(f"{n:>4} {t['served_min']:>12,.0f} {t['lost_pct']:>7.2f} {t['utilization_pct']:>12.1f}")

if __name__ == "__main__":
    main()
