#!/usr/bin/env python3
"""build_sim.py — 把 parameters.json + src/*.js 内联成单文件 docs/index.html。

为什么不用打包器：用户要求纯 JS、离线、不依赖 CDN。这个脚本只做三件事：
1. 去掉 ES module 语法（import/export），让 sim.js 和 scenario.js 能拼进一个 <script>；
2. 去掉只有 Node 才有的 fs/path 代码（浏览器用 buildScenario(PARAMETERS, ...)，同一份实现）；
3. 把 parameters.json 原样塞进去，界面上的每个数字都从它算出来。

校验：如果 src/*.js 里出现新的 import 或 process/fs 调用，脚本直接失败，不产出半成品。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "index.html"


def strip_node(code: str, name: str) -> str:
    code = re.sub(r"^import .*?;\s*$", "", code, flags=re.M)
    code = re.sub(r"^const ROOT = .*?$", "", code, flags=re.M)
    code = re.sub(r"^const PARAM_FILE = .*?$", "", code, flags=re.M)
    code = re.sub(r"^export ", "", code, flags=re.M)
    left = [ln for ln in code.splitlines() if re.search(r"\b(process\.|require\(|fs\.)", ln)]
    if left:
        raise SystemExit(f"{name} 里还有只能在 Node 跑的代码：\n" + "\n".join(left))
    if re.search(r"^\s*import ", code, flags=re.M):
        raise SystemExit(f"{name} 里还有 import 语句，内联会失败")
    return code.strip()


def main() -> int:
    params = json.loads((ROOT / "parameters.json").read_text())
    sim = strip_node((ROOT / "src" / "sim.js").read_text(), "src/sim.js")
    scn = strip_node((ROOT / "src" / "scenario.js").read_text(), "src/scenario.js")
    tmpl = (ROOT / "templates" / "sim.tmpl.html").read_text()

    days = 30
    unknown = sum(1 for p in params["params"] if p["type"] == "未知")
    repl = {
        "{{PARAMS_JSON}}": json.dumps(params, ensure_ascii=False, separators=(",", ":")),
        "{{SIM_JS}}": sim,
        "{{SCENARIO_JS}}": scn,
        "{{ASOF}}": params["meta"]["asof"],
        "{{COUNT}}": str(params["meta"]["count"]),
        "{{UNKNOWN}}": str(unknown),
        "{{DAYS}}": str(days),
        "{{HOURS}}": str(days * 24),
    }
    html = tmpl
    for k, v in repl.items():
        html = html.replace(k, v)

    leftover = re.findall(r"\{\{[A-Z_]+\}\}", html)
    if leftover:
        raise SystemExit(f"模板占位符没替换完：{leftover}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html)
    kb = len(html.encode()) / 1024
    print(f"OK  {OUT.relative_to(ROOT)}  {kb:.1f} KB  参数 {params['meta']['count']} 项（未知 {unknown}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
