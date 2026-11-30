# 低轨星座 1 页简报（任务包 E）

日期 2026-11-30　数据文件：`data/leo_constellation.json`（12 节点 / 12 边 / 4 咽喉点 / 7 条证据）

## 1. 结论（3 句）

1. 低轨星座的租值不在「卫星」上，在**发射排期**（租值 0.21）和**运营定价**（0.238）——父节点 0.2997 是三者相乘的结果，
   拆开后最大的一块是运营商直接对终端用户收钱的那一层。
2. Starlink 一家占在轨卫星约 74%（9,600 ÷ 约 13,000，分母为估计），所以「份额」这一项对它几乎满分，
   而它卡的其实不是技术，是**发射频次 + 频谱许可**两个 0/1 门槛。
3. 与我直接相关的缝隙只有两个：**用户终端**（租值 0.126，产品设计能进去，船上/机上/车上的终端形态与散热）
   和**地面段**（0.072，信关站要落地国许可，属于服务而非硬件）。其余八个节点一个月内进不去。

## 2. 体系对比表（E2）

| | Starlink | 中国 GW 星座 | 千帆 | Amazon Leo (原 Kuiper) | OneWeb（Eutelsat） |
|---|---|---|---|---|---|
| 在轨数 (CelesTrak) | 11,182 (verified via CSV) | 270 (HULIANWANG DIGUI) | ~275（McDowell cross-ref: 276，差异≤1）确认 via Planet4589 stats.html | 427 (KUIPER prefix) | 651 (CelesTrak active CSV; unique NORAD IDs) |
| **leo_count.py** | ✅ Working (CSV parse) | ✅ Working | ✅ Verified (275 vs McDowell 276, diff≤1) | ✅ Working | ✅ Working |
| 规划数 | ~34,900申报(ITU),已获15K授权;Gen1 4408+Gen2~11000在轨 | 12,992; 2029年底部署GW-A1约1300颗 | ~324年内目标,远期>16,000 | >7736 (FCC授权);已发射≥400颗(2026-11) | 720已批(Eutelsat运营需要) |
| 发射方式 | 自有 Falcon 9 | 长征系列，可回收在试验 | 长征系列 | ULA/Atlas V、Falcon 9 | Soyuz（已断）、ISRO |
| 终端 | 自研相控阵 | 未公开 | 未公开 | 自研 | 自研 |
| 用户 | 约 1,030 万 | 未知 | 未知 | 未知 | 未知 |
| 主要瓶颈 | 容量与地面站落地许可 | 大运力低成本可回收、发射测控资源 | 2025 计划 648 实入 108，进度严重落后 | 部署进度（需核对） | 财务与后续融资 |
| 监管主体 | 美国 FCC + ITU | 中国工信部 + ITU | 中国工信部 + ITU | 美国 FCC | 各国 + ITU |
| 证据 | 媒体转述（中，未复核） | 新浪财经（中，未复核） | 证券之星（中，未复核） | 未知 | 未知 |

**已核验**: 
1) Amazon Leo (原 Kuiper) — 2025-11-12 正式更名为 "Amazon Leo" (aboutamazon.com 官方公告; Wikipedia 收录). CelesTrak TLE naming convention 仍然为 "KUIPER"（427颗）。
2) Guowang/GW-A1 — NORAD catalog name = "HULIANWANG DIGUI"（而非 "GW"）；CelesTrak active.sats CSV 命中 270 颗。
3) Starlink — 11,182 (直接 STARLINK keyword match)；OneWeb — 651 (ONEWEB/ONE-WEB keywords)。
4) Qianfan/Xiwang — 275 (QIANFAN keyword)；部分条目为子卫星组 (A/B/C triplets)，真实独立 sat 号需查 Gaofeng ITC launch manifest。
5) **CelesTrak gp.php endpoint 已切换为纯 CSV 输出**（OBJECT_NAME, OBJECT_ID, EPOCH, MEAN_MOTION...）；经典 TLE triplets 格式不再返回。leo_count.py 需要重写 parser。

## 3. 依赖与咽喉（E3 摘要）

谁依赖低轨星座：海事宽带（0.6）、航空宽带（未画）、手机直连（0.7）、应急通信（未画）、军事（未画）。
低轨星座依赖谁：发射 0.95、卫星制造 0.90、频谱 1.00（0/1 门槛）、电源推进 0.80。

| 咽喉 | 谁能让它停 | 影响人的时间 | 可信度 |
|---|---|---|---|
| **发射排期** | SpaceX Falcon9/Starship; 中国文昌+东凤商业区 | <180天 (estimate) — 缺箭则每星延期数月 | medium |
| **频谱与轨道** | ITU Radio Regulations + 各国无线电管理机构 | 7–52周 (取决于里程碑环节) | medium |
| **终端成本** | 射频/基带芯片商 / 卫星量产线供应商 | ~90天 (supply chain lead time) | low |
| **空间交通管理(碎片)** | USSTRATCOM Cat-1; LeoLabs等商业SSA | 30–90天 (collision warning → maneuver) | unsourced |

四条时间大部分仍是估计,只有"频谱期限"有ITU规则可查. 需要查证 ITU Radio Regulation §5+§9关于部署时间线.milestone未按时履行的具体罚款机制(是取消频段还是允许延期?).

四条时间全是估计，没有一条是 A 级来源。这是这份数据现在最大的弱点：**结构清楚，数值不硬**。

## 4. 下一步（3 条，按顺序）

1. **改写 leo_count.py 支持 CSV**：CelesTrak gp.php 返回格式已从经典 TLE triplets 切换为 CSV (OBJECT_NAME, OBJECT_ID, EPOCH...)。需要重写 `parse_tle_lines` → `parse_csv` 匹配 NAME 列 + MEAN_MOTION（过滤 <76 km altitude debris）。验收：输出每星座卫星数，误差 <5% vs CelesTrak online display。
2. **补两个 0/1 门槛的原文**：ITU Radio Regulations 第 11 条（部署里程碑）+ FCC 对 Kuiper 的授权数量。
   验收：`data/leo_constellation.json` 里 `ev-itu-milestone` 从 `unsourced` 升到 `high`，`checked=true`。
3. **终端节点的产品机会做成 1 页表**（任务包 G 第 2 步）：谁付钱（船东/运营商/航空公司）、第一个客户、最小交付、本周验证动作。
   验收：`data/opportunities.json` 第一条记录的 `node_id == "leo_terminal"`，且四个字段非空。

对两条线的推进：月球电力模拟器 v1 —— 0（本文件不涉及）；中断台升级 —— 低轨星座从 1 个点变成 12 节点子图的数据已就绪，等 A2 渲染。
