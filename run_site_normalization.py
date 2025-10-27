#!/usr/bin/env python3
import csv, json, sys, re
from pathlib import Path

SITE_MAP = {
    # BLR Campus variations
    "blr campus": "BLR",
    "blr": "BLR",

    # HQ variations
    "hq": "HQ",
    "hq campus": "HQ",
    "hq bldg 1": "HQ1",
    "hq-building-1": "HQ1",

    # Lab variations
    "lab-1": "LAB1",
    "lab1": "LAB1",

    # Datacenter variations
    "dc-1": "DC1",
    "dc1": "DC1",
}

def normalize_site(raw: str) -> tuple[str, bool]:
    if raw is None:
        return ("", False)
    s = str(raw).strip().lower()
    if not s:
        return ("", False)
    canon = SITE_MAP.get(s)
    if canon:
        return (canon, True)
    # Try stripping punctuation/spaces and look again
    s2 = re.sub(r"[^a-z0-9]+", " ", s).strip()
    canon = SITE_MAP.get(s2)
    if canon:
        return (canon, True)
    return ("", False)

def process(input_csv, output_csv, anomalies_json):
    p = Path(input_csv)
    if not p.exists():
        raise FileNotFoundError(f"Input not found: {input_csv}")

    with p.open(newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or [])

    # Ensure columns
    needed = ["site", "site_normalized"]
    for col in needed:
        if col not in fieldnames:
            fieldnames.append(col)

    anomalies = []

    for row in rows:
        raw_site = row.get("site", "")
        canon, ok = normalize_site(raw_site)
        row["site"] = (str(raw_site).strip() if raw_site is not None else "")
        row["site_normalized"] = canon
        if raw_site and not ok:
            anomalies.append({
                "row_id": row.get("source_row_id"),
                "field": "site",
                "issue_type": "unknown_site",
                "reason": f"Unrecognized site value '{raw_site}'",
                "recommended_action": "Map site to canonical code (e.g., YVR, SFO, DFW)"
            })

    with open(output_csv, "w", newline="") as g:
        writer = csv.DictWriter(g, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    # Append anomalies
    old = []
    aj = Path(anomalies_json)
    if aj.exists():
        old = json.loads(aj.read_text())
    aj.write_text(json.dumps(old + anomalies, indent=2))

if __name__ == "__main__":
    in_csv = sys.argv[1] if len(sys.argv) > 1 else "inventory_clean.csv"
    out_csv = in_csv
    anomalies_json = "anomalies.json"
    process(in_csv, out_csv, anomalies_json)
    print("✅ Site normalization complete.")
