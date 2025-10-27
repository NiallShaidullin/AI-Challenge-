#!/usr/bin/env python3
import csv, json, sys, re
from pathlib import Path
import ipaddress

PATTERNS = [
    # Network infra
    (re.compile(r"(?:^|[-_])sw(?:itch)?(?=[-_\d]|$)"),          ("switch",            0.95)),
    (re.compile(r"(?:^|[-_])ap(?=[-_\d]|$)"),                   ("access_point",      0.90)),  # avoids "app"
    (re.compile(r"(?:^|[-_])router(?=[-_\d]|$)|\brtr\b"),      ("router",            0.90)),
    (re.compile(r"(?:^|[-_])fw(?:irewall)?(?=[-_\d]|$)"),      ("firewall",          0.85)),

    # Servers / services
    (re.compile(r"(?:^|[-_])db(?=[-_\d]|$)|\bpostgres|mysql|mariadb|oracle\b"),
                                                               ("database",          0.85)),
    (re.compile(r"(?:^|[-_])web(?:\d+)?(?=[-_\d]|$)|\bnginx|apache\b"),
                                                               ("web_server",        0.80)),
    (re.compile(r"(?:^|[-_])srv(?=[-_\d]|$)"),                 ("server",            0.70)),

    # Peripherals / IoT
    (re.compile(r"(?:^|[-_])printer(?=[-_\d]|$)|\bprt\b"),     ("printer",           0.80)),
    (re.compile(r"(?:^|[-_])cam(?:era)?(?=[-_\d]|$)"),         ("camera",            0.75)),  # <— fixed: matches iot-cam01
    (re.compile(r"(?:^|[-_])nas(?=[-_\d]|$)"),                 ("nas",               0.70)),
]

def device_type_from_ip(ip: str | None):
    if not ip:
        return None
    s = ip.strip()

    try:
        ip4 = ipaddress.IPv4Address(s)
    except Exception:
        return None

    def hit(cidr):
        net = ipaddress.ip_network(cidr, strict=False)
        return ip4 in net

    # Deterministic mappings (confidence 1.00)
    if s == "0.0.0.0":
        return ("unspecified", 1.00, "ip:unspecified_0.0.0.0")
    if hit("127.0.0.0/8"):
        return ("loopback", 1.00, "ip:loopback_127/8")
    if hit("169.254.0.0/16"):
        return ("link_local", 1.00, "ip:link_local_169.254/16")
    if hit("224.0.0.0/4"):
        return ("multicast", 1.00, "ip:multicast_224/4")
    if s == "255.255.255.255":
        return ("broadcast", 1.00, "ip:broadcast_all_ones")
    if hit("192.0.2.0/24") or hit("198.51.100.0/24") or hit("203.0.113.0/24"):
        return ("documentation_testnet", 1.00, "ip:documentation_TEST-NET")
    if hit("198.18.0.0/15"):
        return ("benchmarking_test", 1.00, "ip:rfc2544_benchmarking_198.18/15")
    if hit("100.64.0.0/10"):
        return ("cgnat_shared", 1.00, "ip:cgnat_100.64/10")
    if hit("240.0.0.0/4"):
        return ("reserved_future", 1.00, "ip:reserved_240/4")

    # Optional: annotate private ranges with lower confidence
    if hit("10.0.0.0/8") or hit("172.16.0.0/12") or hit("192.168.0.0/16"):
        return ("private_host", 0.70, "ip:rfc1918_private")

    return None
def classify_device_type(hostname: str, fqdn: str) -> tuple[str, float, str]:
    text = f"{hostname} {fqdn}".lower()
    for rx, (label, conf) in PATTERNS:
        if rx.search(text):
            return (label, conf, f"matched:{rx.pattern}")
    # fallback categories: try to guess from generic cues
    if hostname.startswith(("pc-", "laptop-", "wkstn-", "win-")):
        return ("workstation", 0.60, "rule:workstation_prefix")
    return ("unknown", 0.10, "rule:none")

def process(input_csv, output_csv, anomalies_json):
    p = Path(input_csv)
    if not p.exists():
        raise FileNotFoundError(f"Input not found: {input_csv}")

    with p.open(newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or [])

    # Ensure columns
    needed = ["device_type", "device_type_confidence"]
    for col in needed:
        if col not in fieldnames:
            fieldnames.append(col)

    anomalies = []

    for row in rows:
        ip = (row.get("ip") or "").strip()
        hostname = (row.get("hostname") or "").strip().lower()
        fqdn = (row.get("fqdn") or "").strip().lower()

        # 1) IP-based override (wins)
        ip_override = device_type_from_ip(ip)
        if ip_override:
            label, conf, reason = ip_override
        else:
            # 2) Fall back to hostname/FQDN rules
            label, conf, reason = classify_device_type(hostname, fqdn)

        # write once
        row["device_type"] = label
        row["device_type_confidence"] = f"{conf:.2f}"

        if label == "unknown":
            anomalies.append({
                "row_id": row.get("source_row_id"),
                "field": "device_type",
                "issue_type": "could_not_classify",
                "reason": reason,
                "recommended_action": "Provide device model or naming convention hint"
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
    print("✅ Device type classification complete.")
