# approach.md (Template)
Explain your pipeline (rules → LLM), constraints, and how to reproduce end‑to‑end.

1. Pipeline Overview 

The pipeline runs under run.py, processing inventory_raw.csv and producing inventory_clean.csv and anomalies.json

Execution order:
1) IPv4 validation (run_ipv4_validation.py) – trims and validates IPs using Python’s ipaddress. 
Adds flags ip_valid, subnet_cidr, reverse_ptr, and appends steps like ip_trim|ip_parse to normalization_steps.

2) Hostname/FQDN normalization (run_hostname_fqdn_normalization.py) – lowercases, trims, and checks FQDN consistency. 
Appends |hostname_normalized, |fqdn_normalized, etc.

3) MAC normalization (run_mac_normalization.py) – converts to canonical colon-separated lowercase form; flags invalids; 
appends |mac_normalized.

4) Site normalization (run_site_normalization.py) – maps site strings to standardized names; 
appends |site_normalized.

5) Owner enrichment (run_owner_enrichment.py) – standardizes names, infers team/email; 
appends |owner_normalized.

6) Device type classification (run_device_type_classify.py) –
First applies IP-based deterministic overrides
(127.0.0.0/8 → loopback, 169.254/16 → link_local, etc.).
Then runs hostname regex rules.
If still ambiguous, defers to a low-temperature LLM (temperature = 0.2).
LLM outputs JSON with device_type, confidence, rationale.


2. LLM Usage & Constraints
Used only for ambiguous device-type cases or missing-owner inference.
Temperature: 0.2.
Acceptance rule: take result only if confidence ≥ 0.6 and it doesn’t violate deterministic logic.
Otherwise: keep as unknown.
Every prompt and outcome recorded in prompts.md.

3. Reproducibility
Run everything end-to-end with:
python run.py
Outputs:
inventory_clean.csv
anomalies.json
Logs of all transformations in normalization_steps.
Environment: Python 3.10+, standard library (ipaddress, csv, json, pathlib).