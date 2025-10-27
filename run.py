#!/usr/bin/env python3
# Simple runner to produce baseline outputs.
# Extend this to call your own normalization/classification steps.

import subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent

def main():
    # Step 1: IPv4 normalization (example starter)
    subprocess.check_call([sys.executable, str(HERE / "run_ipv4_validation.py"), str(HERE / "inventory_raw.csv")])
    print("IPv4 normalization complete. Next: add your steps to reach full target schema.")

    # Step 2: Hostname and FQDN normalization
    subprocess.check_call([sys.executable, str(HERE / "run_hostname_fqdn_normalization.py"), str(HERE / "inventory_clean.csv")])
    print("Step 2: Hostname & FQDN normalization complete. inventory_clean.csv is updated")

    # Step 3: MAC normalization
    subprocess.check_call([sys.executable, str(HERE / "run_mac_normalization.py"), str(HERE / "inventory_clean.csv")])
    print("Step 3: MAC normalization complete")

    # Step 4: Owner enrichment
    subprocess.check_call([sys.executable, str(HERE / "run_owner_enrichment.py"), str(HERE / "inventory_clean.csv")])
    print("Step 4: Owner enrichment complete")

    # Step 5: Device type classification
    subprocess.check_call(
        [sys.executable, str(HERE / "run_device_type_classify.py"), str(HERE / "inventory_clean.csv")])
    print("Step 5: Device type classification complete")

    # Step 6: Site normalization
    subprocess.check_call([sys.executable, str(HERE / "run_site_normalization.py"), str(HERE / "inventory_clean.csv")])
    print("Step 6: Site normalization complete")


if __name__ == "__main__":
    main()
