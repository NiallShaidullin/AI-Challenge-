#!/usr/bin/env python3
import csv, json, sys, re
from pathlib import Path

HEX = set("0123456789abcdef")

MAC_RE_HEX = re.compile(r"^[0-9A-Fa-f]{12}$")
SEP_RE = re.compile(r"[^0-9A-Fa-f]")  # anything that's not hex is treated as a separator to remove

def normalize_mac(raw):
    """
    Return (normalized_mac, valid_flag, reason_if_invalid or 'ok').
    Normalized format: aa:bb:cc:dd:ee:ff (lowercase)
    """
    if raw is None:
        return ("", False, "missing")
    s = str(raw).strip()
    if not s:
        return ("", False, "empty")

    # Strip common separators (colon, dash, dot, spaces, etc.)
    hexonly = SEP_RE.sub("", s).lower()

    # Cisco-style 'aabb.ccdd.eeff' becomes 12 hex chars after stripping; same for 'aa-bb-...'
    if not MAC_RE_HEX.match(hexonly):
        return (s, False, "not_12_hex")

    # Normalize to aa:bb:cc:dd:ee:ff
    parts = [hexonly[i:i+2] for i in range(0, 12, 2)]
    normalized = ":".join(parts)

    # Reject all-zero and broadcast
    if hexonly == "000000000000":
        return (normalized, False, "all_zero")
    if hexonly == "ffffffffffff":
        return (normalized, False, "broadcast")

    return (normalized, True, "ok")

def process(input_csv, output_csv, anomalies_json):
    p = Path(input_csv)
    if not p.exists():
        raise FileNotFoundError(f"Input not found: {input_csv}")

    with p.open(newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or [])

    # Ensure columns exist
    needed = ["mac", "mac_valid"]
    for col in needed:
        if col not in fieldnames:
            fieldnames.append(col)

    anomalies = []

    for row in rows:
        raw_mac = row.get("mac", "")
        mac_norm, ok, reason = normalize_mac(raw_mac)

        row["normalization_steps"] = (row.get("normalization_steps") or "")
        if ok:
            if mac_norm != (str(raw_mac).strip().lower()):
                row["normalization_steps"] += "|mac_normalized"
        else:
            row["normalization_steps"] += "|mac_invalid"

        if ok:
            row["mac"] = mac_norm
            row["mac_valid"] = "true"
        else:
            # keep original visible if present, but mark invalid
            row["mac"] = str(raw_mac).strip()
            row["mac_valid"] = ""

            anomalies.append({
                "row_id": row.get("source_row_id"),
                "field": "mac",
                "issue_type": "invalid_mac",
                "reason": reason,
                "recommended_action": "Use 12 hex digits; output format aa:bb:cc:dd:ee:ff"
            })

    # Write back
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
    print("✅ MAC normalization complete.")
