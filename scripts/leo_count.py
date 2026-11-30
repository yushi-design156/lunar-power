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

def parse_tle_lines(tle_text):
    """Parse TLE text, return list of (name, line1, line2) triples.
    Skips CSV headers and comment lines at the start."""
    lines = tle_text.strip().split("\n")
    satellites = []
    
    # Skip leading non-TLE lines (CSV header, comments)
    idx = 0
    while idx < len(lines) and not lines[idx].startswith("1 "):
        idx += 1
    
    i = idx
    while i < len(lines) - 2:
        line1 = lines[i].strip()
        line2 = lines[i+1].strip()
        line3 = lines[i+2].strip()
        # Each satellite = 3 consecutive lines (name, line1, line2)
        satellites.append((line1, line2, line3))
        i += 3
    return satellites

def match_constellation(name_line):
    """Match TLE name to constellation. Return operator name or None."""
    name_upper = name_line.upper().strip()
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

    satellites = parse_tle_lines(tle_text)
    total_active = len(satellites)
    
    # Count by constellation
    counts = {}  # operator -> count
    unmatched = []
    for name_line, _, _ in satellites:
        op = match_constellation(name_line)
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
