# 待回信台账（外部信号追踪）

发出 ≠ 验收。这张表只记一件事：**有哪个数字回来了，进了 `parameters.json`。**

| # | 发出日 | 收件人 | 问的那个数 | 对应参数 | 状态 | 回信里的数 |
|---|---|---|---|---|---|---|
| 1 | 2026-11-30 | salvatore.m.oriti@nasa.gov（NASA Glenn, FSP） | 40 kWe 站级固定负荷按多少 kW | `crew_systems_power`、`habitat_thermal` | 等回复 | — |
| 2 | 2026-11-30 | aabbudma@mines.edu（Mines 空间资源中心） | PSR 采矿 22 kW 是否仍是当前口径 | `isru_water_power` | 等回复 | — |
| 3 | 2026-11-30 | john.h.scott@nasa.gov（NASA STMD 配电） | 10 km 表面配电损耗几个点 | 新参数 `distribution_loss`（现按 0） | 等回复 | — |

统计：发出 **3** 封 / 回复 **0** 封 / 可用数字 **0** 条。复核日 **2026-12-30**。

## 回信到了怎么处理（一次 15 分钟）

1. 数字写进 `parameters.json`：改 `typical`，`source` 填「private communication, <姓名>, <日期>」，`confidence` 视情况给「中」。
2. `npm test` → `python3 scripts/build_sim.py` → 看人数上限变没变（`node scripts/capacity.js shackleton mean`）。
3. 如果结论变了，改 `docs/results-v0.4.md` 对应行，并在 `LOG.md` 记一行。
4. 三天内回一封谢信，只说一句「用了你这个数，结果从 X 变 Y」——这比任何客套都能换来下一次回应。

## 30 天后（2026-12-30）没有回复怎么办

- 0 回复是常态，不是失败判断。它是**下一个地址**的信号：换第二圈人（ESA、JAXA、高校博士生、做同类模型的独立开发者）。
- 但先问一句：这 3 个数里，哪一个真的改变结论？只有 `crew_systems_power`（人数上限 15→8）和 `distribution_loss`（可能 +10–15% 质量）会。其余可以继续挂着。
- 不要把「又写了更多文档」当成对 0 回复的应对。
