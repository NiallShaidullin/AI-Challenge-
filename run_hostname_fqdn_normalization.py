#!/usr/bin/env python3
import csv, json, sys, re
from pathlib import Path

# regex: lowercase letters, digits, no leading or trailing -
HOSTNAME_RE = re.compile(r"^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$")
LABEL_RE    = re.compile(r"^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?$")

# strip and lower the hostname value
def normalize_hostname(value):
    if value is None:
        return ""
    return str(value).strip().lower()

# ensure no dots in the hostname value
def validate_hostname(h):
    if not h or "." in h:
        return False
    return HOSTNAME_RE.match(h) is not None

# strip and lower FQDN value
def normalize_fqdn(value):
    if value is None:
        return ""
    s = str(value).strip().lower()
    s = re.sub(r"\.+", ".", s)
    s = s.strip(".")
    return s

# validate FQDN has valid labels
def validate_fqdn(fqdn):
    if not fqdn or "." not in fqdn:
        return False
    labels = fqdn.split(".")
    if len(labels) < 2:
        return False
    return all(LABEL_RE.match(lbl) for lbl in labels)


def hostname_from_fqdn(fqdn):
    return fqdn.split(".", 1)[0] if "." in fqdn else ""

# compare if leftmost label of the FQDN = hostname
def fqdn_consistency(hostname, fqdn):
    if not hostname or not fqdn:
        return None
    return hostname_from_fqdn(fqdn) == hostname

def process(input_csv, output_csv, anomalies_json):
    anomalies = []

    with open(input_csv, newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)
    needed = ["hostname", "hostname_valid", "fqdn", "fqdn_consistent"]
    for col in needed:
        if col not in fieldnames:
            fieldnames.append(col)

    for row in rows:
        raw_hostname = row.get("hostname", "")
        raw_fqdn     = row.get("fqdn", "")

        host_norm = normalize_hostname(raw_hostname)
        fqdn_norm = normalize_fqdn(raw_fqdn)

        host_valid = "true" if validate_hostname(host_norm) else "false"
        fqdn_valid_flag = validate_fqdn(fqdn_norm)

        cons = fqdn_consistency(host_norm if host_valid == "true" else "", fqdn_norm if fqdn_valid_flag else "")
        if cons is True:
            fqdn_consistent = "true"
        elif cons is False:
            fqdn_consistent = "false"
        else:
            fqdn_consistent = ""

        if host_norm and host_valid == "false":
            anomalies.append({
                "row_id": row.get("source_row_id"),
                "field": "hostname",
                "issue_type": "invalid_hostname",
                "reason": "Contains invalid characters or format",
                "recommended_action": "Use RFC-compliant hostname (e.g., web01)"
            })

        if fqdn_norm and not fqdn_valid_flag:
            anomalies.append({
                "row_id": row.get("source_row_id"),
                "field": "fqdn",
                "issue_type": "invalid_fqdn",
                "reason": "FQDN labels contain invalid characters or structure",
                "recommended_action": "Use format host.site.domain"
            })

        if fqdn_consistent == "false":
            anomalies.append({
                "row_id": row.get("source_row_id"),
                "field": "fqdn",
                "issue_type": "hostname_fqdn_mismatch",
                "reason": f"Left label '{hostname_from_fqdn(fqdn_norm)}' does not match hostname '{host_norm}'",
                "recommended_action": "Align hostname and leftmost FQDN label"
            })

        row["hostname"] = host_norm
        row["hostname_valid"] = host_valid
        row["fqdn"] = fqdn_norm
        row["fqdn_consistent"] = fqdn_consistent

        # ✚ append normalization provenance
        row["normalization_steps"] = (row.get("normalization_steps") or "")

        # hostname step(s)
        if host_norm and host_norm != str(raw_hostname).strip().lower():
            row["normalization_steps"] += "|hostname_normalized"
        if host_norm and host_valid == "false":
            row["normalization_steps"] += "|hostname_invalid"

        # fqdn step(s)
        if fqdn_norm and fqdn_norm != str(raw_fqdn).strip().lower().strip("."):
            row["normalization_steps"] += "|fqdn_normalized"
        if fqdn_norm and not fqdn_valid_flag:
            row["normalization_steps"] += "|fqdn_invalid"

        # consistency note (optional but useful)
        if fqdn_consistent == "false":
            row["normalization_steps"] += "|fqdn_inconsistent"

    with open(output_csv, "w", newline="") as g:
        writer = csv.DictWriter(g, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    old = []
    if Path(anomalies_json).exists():
        old = json.loads(Path(anomalies_json).read_text())
    (Path(anomalies_json)).write_text(json.dumps(old + anomalies, indent=2))

    print("Hostname / FQDN normalization complete.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        in_csv = "inventory_clean.csv"
    else:
        in_csv = sys.argv[1]
    out_csv = in_csv
    anomalies_json = "anomalies.json"
    process(in_csv, out_csv, anomalies_json)
    print("Hostname / FQDN normalization complete.")
