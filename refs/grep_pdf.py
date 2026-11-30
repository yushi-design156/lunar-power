import re, sys, json
from pypdf import PdfReader

BASE = "/Users/yushi/Projects/lunar-power/docs/refs/"
KEYS = sys.argv[1:] or ["illum2007", "bvad", "dust2024", "sp100"]
PATS = {
    "illum2007": r"\d{2,3}(\.\d)?\s?%",
    "bvad": r"[0-9.]+\s?kW|kg/day|kg/crew",
    "dust2024": r"\d+(\.\d+)?\s?%",
    "sp100": r"[0-9.]+\s?kWe|kg/kWe|specific mass",
}
for k in KEYS:
    r = PdfReader(BASE + k + ".pdf")
    t = "\n".join((p.extract_text() or "") for p in r.pages)
    open("/tmp/%s.txt" % k, "w").write(t)
    print("=== %s  pages=%d chars=%d" % (k, len(r.pages), len(t)))
    seen = 0
    for m in re.finditer(PATS.get(k, r"\d"), t, re.I):
        s = max(0, m.start() - 110)
        frag = re.sub(r"\s+", " ", t[s:m.end() + 110])
        print("» " + frag)
        seen += 1
        if seen >= 14:
            break
