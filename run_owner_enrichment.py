#!/usr/bin/env python3
import csv, json, sys, re
from pathlib import Path

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")

def extract_email(s: str | None) -> str:
    if not s:
        return ""
    m = EMAIL_RE.search(str(s))
    return m.group(0).lower() if m else ""

def display_name_from_email(email: str) -> str:
    if not email: return ""
    # "john.doe@company.com" -> "John Doe"
    local = email.split("@", 1)[0]
    parts = re.split(r"[._\-]+", local)
    parts = [p for p in parts if p]
    return " ".join(w.capitalize() for w in parts) if parts else ""

def team_from_email(email: str) -> str:
    if not email: return ""
    # Try subdomain or local-prefix cues
    dom = email.split("@")[-1].lower()
    subparts = dom.split(".")
    # Prefer leftmost subdomain that's not the company TLD parts
    if len(subparts) > 2:
        return subparts[0]  # e.g., "netops.company.com" -> "netops"
    # Fallback: first token of local part (e.g., "netops-alerts@...")
    return email.split("@",1)[0].split("-",1)[0].split(".",1)[0]

def process(input_csv, output_csv, anomalies_json):
    p = Path(input_csv)
    if not p.exists():
        raise FileNotFoundError(f"Input not found: {input_csv}")

    with p.open(newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or [])

    # Ensure columns
    needed = ["owner", "owner_email", "owner_team"]
    for col in needed:
        if col not in fieldnames:
            fieldnames.append(col)

    anomalies = []

    for row in rows:
        raw_owner      = (row.get("owner") or "").strip()
        raw_owner_mail = (row.get("owner_email") or "").strip()
        # Try to find any email in either field (owner or owner_email)
        email = extract_email(raw_owner_mail) or extract_email(raw_owner)

        if email:
            row["owner_email"] = email
            # If owner display name is blank or looks like an email, synthesize a decent display name
            if not raw_owner or EMAIL_RE.fullmatch(raw_owner):
                row["owner"] = display_name_from_email(email)
            else:
                row["owner"] = raw_owner
            row["owner_team"] = team_from_email(email)
        else:
            # No email found; keep owner as-is (trimmed), leave team blank, log anomaly if owner missing
            row["owner"] = raw_owner
            row["owner_email"] = ""
            row["owner_team"] = ""
            if not raw_owner:
                anomalies.append({
                    "row_id": row.get("source_row_id"),
                    "field": "owner",
                    "issue_type": "missing_owner",
                    "reason": "No owner or owner_email present",
                    "recommended_action": "Provide owner_email (preferred) or owner name"
                })

    # Write CSV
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
    print("✅ Owner enrichment complete.")
