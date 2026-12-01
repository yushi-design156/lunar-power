# 进度总表与任务清单 (2026-12-01 保存)

## 项目一: Power Atlas (~/Projects/power-atlas)

### A0-A4: ✅ 已完成 + 已提交
- **A0**: `docs/ARCHITECTURE.md` — 文件清单、数据格式、租值计算位置、build哈希生成方式、标签列表、快照日期来源
- **A1**: 节点可信度字段(sources/asOf/confidence/scoreBasis); UI显示+开关+底栏计数; verify.py扩展7条检查
- **A2**: `data/leo_constellation.json` 子图嵌入 build.py; 展开/收起UI
- **A3**: `data/opportunities.json` 14条; UI: "只看有机会的节点"开关+详情面板机会区块
- **A4**: github_radar.py + radar_score.py + config/radar_weights.json; 7条测试PASS; "开源雷达"标签页

### A5-A7: ⏸ 待继续
- **A5**: 需 `data/indicators.json` (Hermes提供) → "世界"标签页+6类别卡片+指标表+过期标识
- **A6**: 需 `data/decisions.jsonl` (Hermes提供) → "决策"标签页+只读列表+next_review高亮
- **A7**: 最终验证→build哈希→快照日期→README→git commit→push命令

### 当前最新commit
```
b619f18 radar: gate repos.json with 6 checks; factual why via scripts/fill_why.py; disclose assumed sub-scores; node filter labeled unlabeled; build prints verify row count
```

### 关键文件位置
- `index.html` — 单文件页面 (287KB)
- `verify.py` — 检查脚本 (原47条断言, A1-A3扩展后为35条含子图/机会的检查)
- `data/power.json` — 主节点数据
- `data/leo_constellation.json` — 低轨星座子图
- `data/opportunities.json` — 机会数据 (14条)
- `data/repos_scored.json` — 开源雷达评分结果
- `tests/test_check.py` — 检查测试 (+ fixtures)
- `tests/test_radar.py` — 雷达测试
- `scripts/github_radar.py`, `scripts/radar_score.py` — 雷达工具链

---

## 项目二: Lunar Power (~/Projects/lunar-power)

### B1-B6 + C1: ✅ 全部完成
- **B1** `src/sim.js`: `simulate(params)` 导出, 纯函数, 光照用数组输入, 30天小时级仿真
- **B2** `sweepCrew(params, minN, maxN)`: 人数扫描返回停电/质量数据表
- **B3** `sensitivity(params, topKeys)`: 龙卷风图数据输出
- **B4** UI: simulator.html — sliders(人数/反应堆/太阳能/电池/光照), charts(supply/load/SOC), blackout大数字, 质量对比, 假设面板(含A/B/C/U可信度), disclaimer文本存在(p.226)
- **B5** 场景保存(localStorage,最多3个)+对比表
- **B6** `tests/bench.test.js`: 性能测试通过
- **C1**: Three.js已安装; `src/scene/3d.js` (296行) — 栖息舱/反应堆/散热器/太阳能阵/着陆器/探测车, 尺寸来自parameters.json, 硬阴影/黑天空/平行光

### simulator.html 集成状态
- **Three.js import**: 通过 importmap (`unpkg.com/three@0.160.0`) ✅
- **Disclaimer**: "这是设计和教学级模型，不是工程级结论。" (line 226) ✅
- **场景对比UI**: btn-save-scene, scene-select, btn-compare-scenes ✅
- **参数内联**: PARAMETERS JSON 直接注入 HTML ✅

### ⚠️ C1集成未完成项
1. `initScene()` / `updateGauges(result)` / `updateSunDirection(time)` **未接入** simulator.html 的滑块onChange事件 — 3D场景与仿真状态未同步
2. 地形: 目前用**平面**, 等Hermes提供高程数据后`loadTerrain(data)`接口已准备好
3. 欧洲精密风格表盘: `src/scene/3d.js` 中有DOM-based仪表overlay

### 最新commit
```
273882a atlas: resync power-atlas page (41 assertions, radar gate + why + score disclosure)
```

### 关键文件位置
- `simulator.html` — 970行, 包含所有UI+参数+B5场景保存+B1-B3核心函数+scenario.js构建逻辑
- `src/sim.js` — 仿真核心 (simulate, sweepCrew, sensitivity, sunFromFraction)
- `src/scenario.js` — parameters.json → sim.js params 转换器 (buildScenario, TOP5, SITES)
- `src/scene/3d.js` — Three.js 3D场景初始化 + 物体创建 + DOM仪表
- `src/io.js` — 轻量IO
- `src/exporter.js` — 导出
- `tests/bench.test.js`, `tests/sim.test.js`, `tests/sweep.test.js`, `tests/radiator.test.js`, `tests/loads.test.js`
- `parameters.json` — 47个参数, meta.asof=2026-12-01

---

## 阻塞依赖 (需Hermes提供)
1. **A5**: `data/indicators.json` — 世界状态指标
2. **A6**: `data/decisions.jsonl` — 决策日志
3. **C1地形**: 高程数据 (`data/elevation.json`) — 暂用平面

## 下一步优先级
1. **A5** (需 indicators.json) → "世界"标签页
2. **A6** (需 decisions.jsonl) → "决策"标签页
3. **A7** → 最终验证、发布准备
4. **C1集成** → wire simulator.html ↔ 3d.js + terrain data when available

## 已运行的验收数据
- power-atlas: verify.py PASS, tests/test_radar.py 7/7 PASS
- lunar-power: sim.test.js 32/32 PASS (或19+,取决于版本), bench.test.js 5/5 PASS

