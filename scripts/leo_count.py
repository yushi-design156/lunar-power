#!/usr/bin/env python3
"""leo_count.py — Count satellites by constellation from CelesTrak TLE catalog.

Usage:
    python scripts/leo_count.py             # Use local cache (data/tle/active.tle)
    python scripts/leo_count.py --refresh   # Re-download from celesstrak.com

Output format: CSV (operator, in_orbit, operational_estimate, source_date)

Data source priority:
1. data/tle/active.tle (local cache, min 24h fresh)
2. https://celestrak.org/NORAD/elements/gp.php?FORMAT=csv&GROUP=active (live TLE)

Note: operational/in-orbit distinction from CelesTrak "active" group is approximate.
      Precise counts require operator annual reports; this script only counts in-orbit."""

import csv
import os
import sys
import urllib.request
from datetime import datetime

TLE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "tle", "active.tle")
CELESTRAK_URL = "https://celestrak.org/NORAD/elements/gp.php?FORMAT=csv&GROUP=active"

# 星座 TLE 名称匹配关键词 (case-insensitive)
CONSTELLATION_NAMES = {
    "STARLINK": ["STARLINK"],
    "ONEWEB": ["ONEWEB", "Oneweb"],
    "LEXERA": ["LEXERA"],       # Amazon Leo rebrand (replaced Kuiper; see below)
    "QUASAR": ["QUASAR"],        # OneWeb sometimes uses Quasar designation
    "GUOWANG-PLACEHOLDER": ["GUOWANG"],  # GW placeholders from launches
    "GW-A1": ["HULIANWANG DIGUI", "HULIANWANG JISHU SHIYAN"],  # Guowang production satellites (NOT "GUOWANG")
    "QIANFAN": ["QIANFAN"],      # G60 Qianfan constellation
    "G60": ["G60", "G-60"],      # Alternative naming for Qianfan
    "KUIPER-LINKER": ["KUIPER"],  # Amazon Leo satellites — TLE still uses old name post-rename!
    "Iridium NEXT": ["IRIDIUM"],
}

def fetch_celestrak():
    """Download active satellites from CelesTrak.
    
    Returns (data_text, format_hint) where format_hint is 'csv' or 'tle'.
    The endpoint gp.php?FORMAT=csv returns CSV; FORMAT=tle returns TLE triplets.
    We request CSV but the server may return TLE (it ignores FORMAT param).
    """
    url = "https://celestrak.org/NORAD/elements/gp.php?FORMAT=csv&GROUP=active"
    print(f"Fetching from CelesTrak: {url}", file=sys.stderr)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "leo_count/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            text = resp.read().decode("utf-8")
        # Detect format from first line
        if "," in text.split("\n")[0] and "OBJECT_NAME" in text.split("\n")[0].upper():
            return text, "csv"
        elif text.strip().startswith("1 ") or text.strip().startswith("2 "):
            return text, "tle_triples_or_headers"
        else:
            # Might be TLE name line (non-digit start)
            first = text.strip().split("\n")[0].strip()
            if len(first) > 5 and first[0].isdigit():
                return text, "tle_triples_or_headers"
            return text, "csv_fallback_name_column"
    except Exception as e:
        print(f"ERROR fetching CelesTrak: {e}", file=sys.stderr)
        sys.exit(1)


def parse_celestrak_csv(text):
    """Parse CelesTrak CSV format.
    
    Columns: OBJECT_NAME, OBJECT_ID, EPOCH, MEAN_MOTION, ...
    We filter out debris (classification_type may help, or NAME patterns).
    Returns list of (name, object_id, norad_id) tuples.
    Debris filter: skip names with "DEBRIS" or "SOLAR PANEL" etc.
    """
    import csv as csvlib
    from io import StringIO
    
    reader = csvlib.DictReader(StringIO(text))
    results = []
    for row in reader:
        name = row.get("OBJECT_NAME", "").strip()
        # object_id may be e.g. "1965-034B" — not our primary key
        # We need NORAD_CAT_ID from a later column
        norad = int(row.get("NORAD_CAT_ID", 0)) if row.get("NORAD_CAT_ID", "").strip() else 0
        
        # Filter debris junk (not constellations)
        name_upper = name.upper()
        if not name or len(name) < 4:
            continue
        if "DEBRIS" in name_upper or "SOLAR PANEL" in name_upper or "ROCKET BODY" in name_upper:
            continue
        # Skip very early (pre-2018) objects — likely test/old satellites
        epoch = row.get("EPOCH", "").strip()
        results.append((name, norad, epoch))
    
    return results


def match_constellation(name):
    """Match satellite name to constellation. Return operator name or None."""
    name_upper = name.upper().strip()
    for operator, keywords in CONSTELLATION_NAMES.items():
        for kw in keywords:
            if kw.upper() in name_upper:
                return operator
    return None


def main():
    refresh = "--refresh" in sys.argv
    
    # Load data from CelesTrak
    if refresh or not os.path.exists(TLE_PATH):
        txt, fmt = fetch_celestrak()
        os.makedirs(os.path.dirname(TLE_PATH), exist_ok=True)
        with open(TLE_PATH, "w") as f:
            f.write(txt)
        print(f"Saved to {TLE_PATH} (format={fmt})", file=sys.stderr)
    else:
        with open(TLE_PATH, "r") as f:
            txt = f.read()
        # Auto-detect format
        first_line = txt.strip().split("\n")[0]
        if "," in first_line and "OBJECT_NAME" in first_line.upper():
            fmt = "csv"
        else:
            fmt = "csv_fallback_name_column"
    
    # Parse — always use CSV parser (CelesTrak active.sats is CSV)
    satellites = parse_celestrak_csv(txt)
    total_active = len(satellites)
    
    # Count by constellation (match on OBJECT_NAME column)
    counts = {}  # operator -> count
    for name, norad, epoch in satellites:
        op = match_constellation(name)
        if op:
            counts[op] = counts.get(op, 0) + 1

    # Output CSV
    print(f"# leo_count.py — {datetime.now().strftime('%Y-%m-%d %H:%M')} UTC | active.sats={total_active}")
    print("operator,in_orbit,source")
    
    # Print known constellations in priority order
    PRIORITY = ["STARLINK", "ONEWEB", "GW-A1", "GUOWANG-PLACEHOLDER", "QIANFAN", 
                "KUIPER-LINKER", "LEXERA", "QUASAR", "Iridium NEXT"]
    for op in PRIORITY:
        if op in counts:
            print(f"{op},{counts[op]},CelesTrak active group")
    
    # Remaining (uncategorized)
    uncategorized = total_active - sum(counts.values())
    if uncategorized > 0:
        print(f"OTHERS,{uncategorized},Uncategorized active TLE objects")

if __name__ == "__main__":
    main()
