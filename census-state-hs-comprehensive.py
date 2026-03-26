"""
Pull U.S. manufacturing exports to the EU by state and HS chapter (2024).

Groups HS chapters into NAICS-aligned manufacturing sectors:
  NAICS 311-312  → Food & Beverage
  NAICS 313-316  → Textiles & Apparel
  NAICS 321-323  → Wood & Paper
  NAICS 324      → Petroleum & Coal Products
  NAICS 325      → Pharmaceuticals + Chemicals (excl. pharma)
  NAICS 326      → Plastics & Rubber
  NAICS 327      → Nonmetallic Minerals (glass, stone, cement)
  NAICS 331-332  → Primary & Fabricated Metals
  NAICS 333      → Machinery
  NAICS 334-335  → Electronics
  NAICS 336      → Motor Vehicles + Aerospace + Other Transport
  NAICS 337      → Furniture (rolled into Other Manufacturing)
  NAICS 339      → Miscellaneous (rolled into Other Manufacturing)

Output: census_mfg_exports_by_state_eu_hs_comprehensive.csv

Usage:
  CENSUS_API_KEY=your_key python3 census-state-hs-comprehensive.py
"""

import csv
import json
import os
import urllib.request
import urllib.parse
from collections import defaultdict

API_KEY = os.environ.get("CENSUS_API_KEY", "")
if not API_KEY:
    raise SystemExit("ERROR: Set CENSUS_API_KEY before running.\n"
                     "  export CENSUS_API_KEY=your_key_here")

BASE_URL = "https://api.census.gov/data/timeseries/intltrade/exports/statehs"
CTY_CODE = "0003"   # EU aggregate
TIME     = "2024"   # annual; endpoint returns 12 monthly rows, we keep December

# ---------------------------------------------------------------------------
# HS chapter → NAICS-aligned group mapping
# ---------------------------------------------------------------------------

HS_GROUPS = {
    # NAICS 325 (pharma)
    "pharma":     ([30],                               "Pharmaceuticals"),
    # NAICS 325 (non-pharma chemicals)
    "chemicals":  ([28,29,31,32,33,34,35,36,37,38],   "Chemicals (excl. Pharma)"),
    # NAICS 326
    "plastics":   ([39,40],                            "Plastics & Rubber"),
    # NAICS 333
    "machinery":  ([84],                               "Machinery"),
    # NAICS 334-335
    "electronics":([85],                               "Electronics"),
    # NAICS 336 — motor vehicles
    "vehicles":   ([87],                               "Motor Vehicles"),
    # NAICS 336 — aerospace
    "aerospace":  ([88],                               "Aerospace"),
    # NAICS 334, 339 — medical/optical instruments
    "medical":    ([90],                               "Medical & Optical Equipment"),
    # NAICS 331-332
    "metals":     ([72,73,74,75,76,78,79,80,81,82,83],"Primary & Fabricated Metals"),
    # NAICS 311-312 (processed food; excludes raw ag which is covered by NAICS 11)
    "food_bev":   ([2,3,4,11,15,16,17,18,19,20,21,22,23,24], "Food & Beverage"),
    # NAICS 313-316
    "textiles":   ([41,42,43,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64],
                   "Textiles, Apparel & Leather"),
    # NAICS 321-323
    "wood_paper": ([44,46,47,48,49],                  "Wood, Paper & Printing"),
    # NAICS 324
    "petroleum":  ([27],                               "Petroleum & Coal Products"),
    # NAICS 327 (nonmetallic minerals)
    "minerals":   ([25,26,68,69,70],                  "Nonmetallic Minerals & Glass"),
    # NAICS 336 (railway, ships), 337 (furniture), 339 (misc)
    "other_mfg":  ([86,89,91,92,93,94,95,96],         "Other Manufacturing"),
}

# Collect every unique chapter we need to fetch
ALL_CHAPTERS = sorted({ch for chapters, _ in HS_GROUPS.values() for ch in chapters})

FIPS_TO_ABBR = {
    "01":"AL","02":"AK","04":"AZ","05":"AR","06":"CA","08":"CO","09":"CT",
    "10":"DE","11":"DC","12":"FL","13":"GA","15":"HI","16":"ID","17":"IL",
    "18":"IN","19":"IA","20":"KS","21":"KY","22":"LA","23":"ME","24":"MD",
    "25":"MA","26":"MI","27":"MN","28":"MS","29":"MO","30":"MT","31":"NE",
    "32":"NV","33":"NH","34":"NJ","35":"NM","36":"NY","37":"NC","38":"ND",
    "39":"OH","40":"OK","41":"OR","42":"PA","44":"RI","45":"SC","46":"SD",
    "47":"TN","48":"TX","49":"UT","50":"VT","51":"VA","53":"WA","54":"WV",
    "55":"WI","56":"WY","72":"PR","78":"VI",
}

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def fetch_chapter(hs_chapter):
    """Fetch all-state data for one HS chapter to EU, return {state_fips: val}."""
    hs_str = str(hs_chapter).zfill(2)
    params = {
        "get": "STATE,E_COMMODITY,ALL_VAL_YR",
        "CTY_CODE": CTY_CODE,
        "E_COMMODITY": hs_str,
        "time": TIME,
        "key": API_KEY,
    }
    url = BASE_URL + "?" + urllib.parse.urlencode(params)
    print(f"  HS {hs_str:>2} ... ", end="", flush=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (FREOPP research)"})
    try:
        resp = urllib.request.urlopen(req, timeout=30)
        data = json.loads(resp.read().decode("utf-8"))
        headers = data[0]
        rows = [dict(zip(headers, r)) for r in data[1:]]
        # Keep only December rows (full-year cumulative)
        dec = [r for r in rows if (r.get("time") or "").endswith("-12")]
        result = {}
        for r in dec:
            state = (r.get("STATE") or "").strip()
            if not state or state == "-":   # skip national total row
                continue
            val = int(r.get("ALL_VAL_YR") or 0)
            result[state] = result.get(state, 0) + val
        print(f"{len(dec)} states")
        return result
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:120]
        print(f"HTTP {e.code}: {body}")
        return {}
    except Exception as e:
        print(f"ERROR: {e}")
        return {}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print(f"Fetching {len(ALL_CHAPTERS)} HS chapters from Census statehs endpoint...")

    # chapter_data[hs_chapter][state_fips] = value
    chapter_data = {}
    for ch in ALL_CHAPTERS:
        chapter_data[ch] = fetch_chapter(ch)

    print("\nAggregating into NAICS-aligned groups...")

    EXCLUDE = {"PR", "VI", "DC", "-", ""}

    # Build state → group → value (STATE is already abbreviation)
    state_group_vals = defaultdict(lambda: defaultdict(int))
    for group_key, (chapters, _) in HS_GROUPS.items():
        for ch in chapters:
            for abbr, val in chapter_data.get(ch, {}).items():
                state_group_vals[abbr][group_key] += val

    all_states = sorted(
        {abbr for abbr in state_group_vals if abbr not in EXCLUDE}
    )

    group_keys = list(HS_GROUPS.keys())
    fieldnames = ["state"] + group_keys + ["total"]

    rows = []
    for abbr in all_states:
        vals = state_group_vals[abbr]
        row = {"state": abbr}
        total = 0
        for gk in group_keys:
            v = vals.get(gk, 0)
            row[gk] = v
            total += v
        row["total"] = total
        rows.append(row)

    rows.sort(key=lambda r: r["total"], reverse=True)

    out_path = "census_mfg_exports_by_state_eu_hs_comprehensive.csv"
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    print(f"\nSaved: {out_path} ({len(rows)} states)")
    print("\nTop 10 states by total manufacturing exports to EU:")
    for i, r in enumerate(rows[:10], 1):
        print(f"  {i:>2}. {r['state']}  ${r['total']/1e9:.2f}B")

    # Print group totals (national)
    print("\nNational totals by group:")
    group_totals = {gk: sum(r[gk] for r in rows) for gk in group_keys}
    for gk, (_, label) in sorted(HS_GROUPS.items(), key=lambda x: -group_totals[x[0]]):
        print(f"  {label:<40}  ${group_totals[gk]/1e9:.2f}B")
    print(f"  {'TOTAL':<40}  ${sum(group_totals.values())/1e9:.2f}B")


if __name__ == "__main__":
    main()
