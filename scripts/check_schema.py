#!/usr/bin/env python3
"""结构校验 schema.json 与图数据文件。零依赖（只用标准库）。

用法：
    python3 scripts/check_schema.py data/leo_constellation.json
    python3 scripts/check_schema.py data/leo_constellation.json --quiet

检查项：
 1. 顶层七块齐全，meta.schema_version == 1.0，asOf 为 YYYY-MM-DD
 2. 枚举值合法（category / confidence / scoreBasis / place / service_object）
 3. 0..1 区间：share / irreplaceability / speed / rent / strength
 4. rent 必须等于 share*irreplaceability*speed（容差 0.005），防止手填
 5. 引用完整：edge 两端、need.supplier_ids、supplier.sources、chokepoint.supplier_id 都存在
 6. confidence=high 的 supplier 至少有一条 checked=true 的证据
 7. confidence!=unsourced 的 evidence 必须有 source_url
 8. edge.basis 不能空（0..1 必须有评分依据）

退出码 0 = PASS，1 = 有错误。
"""
import json
import re
import sys

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
NEED_CATS = {"electricity", "water", "food", "health", "education", "research",
             "fitness", "comms", "transport", "compute", "other"}
SUP_CATS = {"physical_base", "logistics", "manufacturing", "finance", "rules", "info", "space"}
CONF = {"high", "medium", "low", "unsourced"}
BASIS = {"data", "estimate", "unknown"}
PLACES = {"earth", "moon", "orbit", "multi", "unknown"}
SERVICE = {"human", "ai", "both", "unknown"}
TOP = ["meta", "persons", "needs", "suppliers", "edges", "chokepoints", "evidence"]


def unit_ok(v):
    return v is None or (isinstance(v, (int, float)) and 0 <= v <= 1)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    quiet = "--quiet" in sys.argv
    if not args:
        print("用法: python3 scripts/check_schema.py <graph.json>")
        return 2
    path = args[0]
    doc = json.load(open(path, encoding="utf-8"))
    errs, warns = [], []

    for k in TOP:
        if k not in doc:
            errs.append(f"缺少顶层块: {k}")
    if errs:
        print("\n".join("FAIL " + e for e in errs))
        return 1

    meta = doc["meta"]
    if meta.get("schema_version") != "1.0":
        errs.append("meta.schema_version 必须是 1.0")
    if not DATE.match(str(meta.get("asOf", ""))):
        errs.append("meta.asOf 必须是 YYYY-MM-DD")

    ev_ids = [e.get("id") for e in doc["evidence"]]
    if len(ev_ids) != len(set(ev_ids)):
        errs.append("evidence.id 有重复")
    ev = {e["id"]: e for e in doc["evidence"] if e.get("id")}
    for e in doc["evidence"]:
        if not DATE.match(str(e.get("date", ""))):
            errs.append(f"evidence {e.get('id')}: date 格式错误")
        if e.get("confidence") not in CONF:
            errs.append(f"evidence {e.get('id')}: confidence 非法")
        if e.get("confidence") != "unsourced" and not e.get("source_url"):
            errs.append(f"evidence {e.get('id')}: 非 unsourced 必须有 source_url")
        if not isinstance(e.get("checked"), bool):
            errs.append(f"evidence {e.get('id')}: checked 必须是布尔")

    sup = {s["node_id"]: s for s in doc["suppliers"] if s.get("node_id")}
    if len(sup) != len(doc["suppliers"]):
        errs.append("suppliers.node_id 有重复或缺失")
    for s in doc["suppliers"]:
        nid = s.get("node_id")
        for req in ("label", "category", "asOf", "confidence"):
            if not s.get(req):
                errs.append(f"supplier {nid}: 缺少 {req}")
        if s.get("category") not in SUP_CATS:
            errs.append(f"supplier {nid}: category 非法 {s.get('category')}")
        if s.get("confidence") not in CONF:
            errs.append(f"supplier {nid}: confidence 非法")
        if s.get("place") is not None and s["place"] not in PLACES:
            errs.append(f"supplier {nid}: place 非法")
        for f in ("share", "irreplaceability", "speed", "rent"):
            if f in s and not unit_ok(s.get(f)):
                errs.append(f"supplier {nid}: {f} 超出 0..1 或类型错")
        if s.get("parent_id") and s["parent_id"] not in sup:
            errs.append(f"supplier {nid}: parent_id {s['parent_id']} 不存在")
        sb = s.get("scoreBasis") or {}
        for f in ("share", "irreplaceability", "speed"):
            if f in sb and sb[f] not in BASIS:
                errs.append(f"supplier {nid}: scoreBasis.{f} 非法")
        for sid in s.get("sources", []):
            if sid not in ev:
                errs.append(f"supplier {nid}: sources 引用不存在的 evidence {sid}")
        if s.get("confidence") == "high":
            srcs = [ev[x] for x in s.get("sources", []) if x in ev]
            if not any(e.get("checked") for e in srcs):
                errs.append(f"supplier {nid}: confidence=high 但没有 checked=true 的证据")
        vals = [s.get("share"), s.get("irreplaceability"), s.get("speed"), s.get("rent")]
        if all(isinstance(v, (int, float)) for v in vals):
            expect = s["share"] * s["irreplaceability"] * s["speed"]
            if abs(expect - s["rent"]) > 0.005:
                errs.append(f"supplier {nid}: rent {s['rent']} != {expect:.4f} (share*i*s)")

    for nd in doc["needs"]:
        if nd.get("category") not in NEED_CATS:
            errs.append(f"need {nd.get('id')}: category 非法")
        if nd.get("service_object") and nd["service_object"] not in SERVICE:
            errs.append(f"need {nd.get('id')}: service_object 非法")
        for sid in nd.get("supplier_ids", []):
            if sid not in sup:
                errs.append(f"need {nd.get('id')}: supplier_ids 引用不存在 {sid}")

    for pe in doc["persons"]:
        if pe.get("place") not in PLACES - {"multi", "unknown"}:
            errs.append(f"person {pe.get('id')}: place 非法")

    for ed in doc["edges"]:
        for end in (ed.get("from"), ed.get("to")):
            if end not in sup:
                errs.append(f"edge {ed.get('from')}->{ed.get('to')}: 端点不存在 {end}")
        if not unit_ok(ed.get("strength")):
            errs.append(f"edge {ed.get('from')}->{ed.get('to')}: strength 超出 0..1")
        if not str(ed.get("basis", "")).strip():
            errs.append(f"edge {ed.get('from')}->{ed.get('to')}: basis 为空")

    for cp in doc["chokepoints"]:
        if cp.get("supplier_id") not in sup:
            errs.append(f"chokepoint {cp.get('id')}: supplier_id 不存在")
        if not cp.get("who_can_stop"):
            errs.append(f"chokepoint {cp.get('id')}: who_can_stop 为空")

    unsourced = [s["node_id"] for s in doc["suppliers"] if s.get("confidence") == "unsourced"]
    if unsourced:
        warns.append(f"unsourced 节点 {len(unsourced)} 个（允许，但页面必须显示成未知）")

    if not quiet:
        print(f"文件: {path}")
        print(f"persons {len(doc['persons'])} / needs {len(doc['needs'])} / "
              f"suppliers {len(doc['suppliers'])} / edges {len(doc['edges'])} / "
              f"chokepoints {len(doc['chokepoints'])} / evidence {len(doc['evidence'])}")
        for w in warns:
            print("WARN " + w)
    if errs:
        for e in errs:
            print("FAIL " + e)
        print(f"{len(errs)} 个错误")
        return 1
    print("PASS 结构、区间、引用、rent 一致性全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
