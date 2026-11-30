# 30 秒演示脚本

给面试、发帖、路演用。四步，每一步都有可核对输出。

## 第 1 步（5 秒）：打开界面

```bash
open ~/Projects/lunar-power/docs/index.html
```

看到 4 个数字：**0 h 停电 / 0 kWh 未供电 / 80% 最低 SOC / 3.42 t 总质量**。
默认是 8 人、混合方案、20 kWe 堆、Shackleton。

## 第 2 步（10 秒）：把人数从 8 调到 20

界面里人数输入框改成 20。停电小时从 0 变成四位数，质量上升到十几吨。

## 第 3 步（10 秒）：命令行证明它不是画出来的

```bash
cd ~/Projects/lunar-power
node scripts/capacity.js shackleton mean
```

输出（真实输出，未删行）：

```
站点 shackleton / 配法 mean / 着陆器上限 15 t

mode            reactor   人数上限(0停电且<=15t)   该人数质量 t   下一个 N 为什么失败
solar+battery   —         6 人                     13.43          质量 15.5 t
reactor         20 kWe    7 人                     1.74           停电 610 h
reactor         40 kWe    14 人                    3.48           停电 610 h
reactor         60 kWe    22 人                    5.22           停电 610 h
reactor         80 kWe    24 人                    6.96           到 24 人仍可行
hybrid          20 kWe    13 人                    13.91          质量 16.0 t
hybrid          40 kWe    20 人                    14.39          质量 16.5 t
```

一句话念出来：**"20 kWe 堆刚好够 7 个人；第 8 个人开始停电 610 小时；想上 22 人，把堆换到 60 kWe 只要 5.22 吨，比光伏方案轻一半还多。"**

## 第 4 步（5 秒）：说清它不信自己哪里

```bash
node scripts/uncertainty.js shackleton 20
```

```
crew_power_per_person    1.5 -> 12 人 / 1.74 t   |   4 -> 4 人 / 1.74 t
reactor_specific_mass    26 -> 7 人 / 0.52 t   |   95 -> 7 人 / 1.9 t
```

一句话：**"最脆的一环是每人用电 2.5 kWe，那是从 1993 年的舱段反推的；它一错，人数上限直接除以 1.6。这个数字我标了 C 级，没藏。"**

## 常见追问与答法

| 追问 | 答 |
|---|---|
| 为什么不做 3D？ | 3D 不改变任何一个数字。先把能算对的算对。 |
| 数据哪来的？ | 31 个参数每个带 URL 和可信度，`docs/sources.md`。抽不出来的（BVAD 表是图片）写"未知"，不编。 |
| 这些数字能信吗？ | 能信的是排序和量级，不能信的是绝对值。散热器没建模，可能再加 2–5 t。 |
| 下一步做什么？ | 补散热器质量模型 + 月尘年沉积，然后才是第二个站点的人群。 |
