# 收件人名单（3 个，邮箱已核实在公开页面）

外面还在 0 回复，缺的不是内容，是**收件人**。下面三封信可以今天发出去。
邮箱来自公开页面，抓取时间 2026-11-30，页面文本见每行后面的来源。

| # | 人 | 身份 | 邮箱 | 来源页面 |
|---|---|---|---|---|
| 1 | Salvatore Oriti | NASA Glenn，Fission Surface Power（裂变表面电源）联系人 | salvatore.m.oriti@nasa.gov | nasa.gov/glenn/research/dynamic-thermal-energy-conversion/（Contact 表第 2 行） |
| 2 | Angel Abbud-Madrid | Colorado School of Mines，空间资源中心主任 | aabbudma@mines.edu | space.mines.edu/contact-us/ |
| 3 | John H. Scott | NASA STMD，Power and Energy Storage 首席技术专家 | john.h.scott@nasa.gov | NTRS 20220005105 报告首页 |

**发之前先想清楚**：NASA 的人一天收几十封信，回你概率低；教授回的概率高一点。
所以三封一起发，但问题要能 30 秒答完——不是「请评价我的项目」。

## 一句话问题（每封信只问一个）

- 给 Oriti：**你们给 40 kWe FSP 定人数/负荷时，站级固定负荷（乘员系统、热控、通信）按多少 kW 算？** 我用的是 6.0 + 1.2 kWe 每 4 人舱，来自 BVAD 反推，是 C 级。
- 给 Abbud-Madrid：**PSR 采矿 22 kW 这个数，是不是还代表现在的水冰开采方案？** 我用 Kleinhenz 2021 的 68 kW 全流程功率。
- 给 Scott：**月球表面配电 10 km 线路损耗按多少算？** 我的模型完全没有线路损耗，可能低估 10–15%。

## 邮件草稿 1（Oriti，英文，138 词）

Subject: One number question: station overhead kW for the 40 kWe FSP concept

Dear Mr. Oriti,

I built a small open calculator for lunar south pole power bases — given a reactor size and a crew
size it returns blackout hours, mass to land, and launch cost. All 34 inputs carry a source and a
confidence grade; the code and the test suite are public.

I keep getting one number wrong because I cannot find it in a primary source: the **station-level
overhead load** (crew systems, habitat thermal control, comms) that your team assumes when sizing a
40 kWe FSP for a given crew. I currently use 6.0 kWe of crew systems and 1.2 kWe of thermal control
per 4-person module, back-derived from BVAD. That single assumption halves my crew ceiling.

Could you point me to the document or number your team uses? One line is enough — I will cite it.

Thank you,
[你的名字]
[项目链接]

## 邮件草稿 2（Abbud-Madrid，英文，132 词）

Subject: Is 22 kW still the right number for PSR ice mining?

Dear Dr. Abbud-Madrid,

I am a design student building an open lunar power-base calculator (34 sourced parameters, hourly
simulation, public code and tests). It answers one question: for a given power source, how many
people can live at the south pole without a blackout.

My ISRU load comes from Kleinhenz 2021: 68 kW for the full oxygen production chain, of which 22 kW is
PSR mining, at a 0.6 duty cycle. That load alone drops a 100 kWe base from 20 people to 4.

Is 22 kW still representative of the mining step in current concepts, or has it moved? If there is a
better reference I should cite, I would rather use it than keep an outdated number.

Thank you for your time,
[你的名字]

## 邮件草稿 3（Scott，英文，126 词）

Subject: Distribution losses for a ~10 km lunar surface grid

Dear Dr. Scott,

I am building an open calculator for lunar south pole power bases (public code, hourly simulation,
every parameter sourced and graded). One thing my model does not have at all is **distribution loss**
between the reactor and the loads.

Your "On the Moon to Stay" deck describes a ~10 km, ~100 kW architecture at the south pole. If you
have a working figure for cable and conversion loss over that distance — even a range — I would add
it as an explicit parameter with your citation instead of silently assuming zero.

If zero is close enough for a first-order estimate, that is also useful to hear.

Thank you,
[你的名字]

## 发完记什么

在 `LOG.md` 记一行：日期、收件人、问了哪个数、期望（30 天内回复/不回复都算结果）。
30 天后统计：发出 N 封，回复 M 封，其中给出可用数字 K 条。
**验收不是「发出去了」，是「有数字回来并进了 parameters.json」。**

## 不要做

- 不要群发同一封信给同一机构的多个人（一眼能看出）。
- 不要在信里附 5 个附件。第一封只给一句问题和一条链接。
- 不要写「我对你们的项目很感兴趣，希望能交流学习」。他们不回这种信。
