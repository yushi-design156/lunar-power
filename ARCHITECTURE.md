# ARCHITECTURE.md — lunar-power 现有代码结构（只读盘点，A0）

生成日期 2026-11-30。盘点方式：`wc -l` + `grep "^export"` + 实际跑测试，未改任何代码。

## 一句话

单仓库、纯前端 ESM、零运行时依赖。参数在 `parameters.json`，场景在 `src/scenario.js` 组合，
仿真在 `src/sim.js`，页面由 `scripts/build_sim.py` 把 `templates/sim.tmpl.html` 与代码内联成
单文件 `docs/index.html`。没有任何服务器逻辑。

## 文件地图（行数为实测）

| 文件 | 行数 | 职责 | 上游 | 下游 |
|---|---|---|---|---|
| `parameters.json` | — | 33 个参数的唯一真相源 | `scripts/make_parameters.py` | `src/io.js` |
| `src/io.js` | 23 | 读参数、组装默认场景、暴露 `sensitivity()` | `parameters.json`、`scenario.js` | 页面、脚本 |
| `src/scenario.js` | 169 | 站点预设（`SITES`）、模式、`TORNADO`、`TOP5`、`buildScenario()` | `io.js` | `sim.js`、页面 |
| `src/sim.js` | 220 | `simulate()` 小时级仿真、`sweepCrew()`、`sunFromFraction()` | `scenario.js` | 页面、测试、`scripts/*` |
| `src/exporter.js` | 50 | 仿真结果 → 中断台节点/边（`mapToPowerAtlas`） | `sim.js` | 三条线的接口 |
| `templates/sim.tmpl.html` | 436 | 页面模板（滑块、曲线、假设面板） | — | `build_sim.py` |
| `scripts/build_sim.py` | 67 | 内联模板+代码 → `docs/index.html` | 上面两者 | 发布物 |
| `scripts/make_parameters.py` | 121 | 生成 `parameters.json`（含 `SOURCES` 表） | — | `parameters.json` |
| `scripts/capacity.js` | 39 | 给定站点与配置，算人数上限 | `sim.js` | 人读 |
| `scripts/uncertainty.js` | 50 | 龙卷风图数据 | `scenario.js` | 文档 |
| `tests/sim.test.js` | 107 | 6 个仿真不变量 | `sim.js` | — |
| `tests/sweep.test.js` | 49 | 3 个人数扫描性质 | `sim.js` | — |
| `tests/radiator.test.js` | 47 | 3 个散热器质量模型 | `sim.js` | — |
| `schema.json` | — | 三条线共用数据模型（1.0） | — | `check_schema.py`、中断台 |
| `scripts/check_schema.py` | — | 零依赖图数据校验（rent 一致性、引用完整性） | `schema.json` | 图数据 |

## 数据流

    make_parameters.py ──> parameters.json
                                 │
                        io.loadParameters()  {params, opts, assumptions, result}
                                 │
                        scenario.buildScenario()  → params{mode, site, crew, radiator…}
                                 │
                        sim.simulate(params) → { supply[], load[], batterySOC[],
                                                 blackoutHours, unmetEnergyKWh,
                                                 minSOC, massBreakdown{reactorKg,
                                                 radiatorKg, solarKg, batteryKg, totalKg},
                                                 missing[] }
                                 │
                 ┌───────────────┼───────────────┬────────────────┐
          build_sim.py      capacity.js     uncertainty.js    exporter.js
          → docs/index.html  → 人数上限      → 龙卷风图        → 中断台节点/边

## 三条不变量（改代码时必须守住）

1. **代码里不写死数字。** 任何物理量必须来自 `parameters.json`；缺参数时 `simulate()` 把名字塞进
   `missing[]`，不许给默认值蒙过去。
2. **测试是门禁。** `npm test` 必须 `# pass 14 / # fail 0` 才允许构建页面。
3. **光照不写死。** 用 `sunFromFraction()` 生成的每小时 0/1 数组，不出现「14 天昼 14 天夜」常量。

## 加一个参数的三处改动（照做即可）

1. `scripts/make_parameters.py`：在 `SOURCES` 加来源，再 `add(name, min, typical, max, unit, source, confidence, type)`；
   跑 `python3 scripts/make_parameters.py` 重建 `parameters.json`（先备份）。
2. `src/scenario.js`：在 `buildScenario()` 里 `typical('新参数名')` 接进返回对象；要进敏感性就把名字加进 `TORNADO`。
3. `tests/`：加一个断言——用论文或官方文件的原始数字算一遍，误差阈值写进测试。

## 门禁命令与预期输出

    npm test
    # pass 14
    # fail 0

    python3 scripts/check_schema.py data/leo_constellation.json
    PASS 结构、区间、引用、rent 一致性全部通过

    python3 scripts/build_sim.py && ls -l docs/index.html
    docs/index.html  <字节数>

## 已知缺口（不改就是债）

| 缺口 | 后果 | 处理 |
|---|---|---|
| `docs/index.html` 在散热器改动后未重建 | 页面质量数与代码不一致 | 下次构建前先跑一次 `build_sim.py` |
| `docs/results-v0.3.md` 未写 | 版本记录断档 | 写「堆质量变化 X t / 对比 1.74 t」 |
| `docs/refs/radiator_mw2022.pdf` 只有 40 B | 坏文件，不能引用 | 删除或重下 |
| `radiator90`（NTRS 19900002489）未下载验证 | 第二来源不可用 | 下 PDF 后抽表 |
| 33 个参数中约 10 个为「未知」 | 模型精度上限 | 页面假设面板必须显示为未知，不许补数 |
| `src/sim.test.js` 与 `tests/sim.test.js` 并存 | 有重复测试的可能 | 查内容后合并，保留 `tests/` |
