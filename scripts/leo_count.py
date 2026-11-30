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

def download_celestrak():
    """Download active satellites TLE from CelesTrak."""
    print(f"Fetching from {CELESTRAK_URL}...", file=sys.stderr)
    try:
        req = urllib.request.Request(CELESTRAK_URL, headers={"User-Agent": "leo_count/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.read().decode("utf-8")
    except Exception as e:
        print(f"ERROR fetching CelesTrak: {e}", file=sys.stderr)
        sys.exit(1)

def parse_tle_triples(text):
    """Parse classical TLE text (NAME/TLE1/TLE2 triplets).
    
    Format per satellite:
      Line N+1: Satellite name (OBJECT_NAME, left-trimmed)
      Line N+2: TLE line 1 (starts with '1 ')
      Line N+3: TLE line 2 (starts with '2 ')
    
    Returns list of (name, tle_line1_num, tle_line2_num, norad_id).
    """
    raw = text.strip().split("\n")
    satellites = []
    i = 0
    while i < len(raw) - 2:
        name = raw[i].strip()
        l1 = raw[i+1].strip()
        l2 = raw[i+2].strip()
        
        # Validate this is a proper TLE triplet
        if (l1.startswith('1 ') and l2.startswith('2 ') 
            and len(name) > 0):
            norad_id = int(l1[2:7])
            satellites.append((name, l1, l2, norad_id))
        i += 3  # Always advance by 1 sat (even if format is malformed)
    
    return satellites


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
    
    # Load TLE data
    if refresh or not os.path.exists(TLE_PATH):
        tle_text = download_celestrak()
        os.makedirs(os.path.dirname(TLE_PATH), exist_ok=True)
        with open(TLE_PATH, "w") as f:
            f.write(tle_text)
        print(f"Saved to {TLE_PATH}", file=sys.stderr)
    else:
        with open(TLE_PATH, "r") as f:
            tle_text = f.read()

    satellites = parse_tle_triples(tle_text)
    total_active = len(satellites)
    
    # Count by constellation
    counts = {}  # operator -> count
    for name, _, _, _ in satellites:
        op = match_constellation(name)
        if op:
            counts[op] = counts.get(op, 0) + 1
        else:
            # Only track first few unmatched to avoid spam
            if len(unmatched) < 5:
                unmatched.append(name_line.strip())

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

    if unmatched:
        print(f"\n# First {len(unmatched)} unmatched names:", file=sys.stderr)
        for n in unmatched:
            print(f"#   {n}", file=sys.stderr)
    
    print(f"\n# Unmatched satellite categories to add: check CelesTrak 'active' group directly", file=sys.stderr)

if __name__ == "__main__":
    main()
