#!/usr/bin/env python3
"""
Playbook 4: Newly FDA-Cleared 510(k) & PMA MedTech Device Leads
Calls corridordata/fda-510k-medtech-device-clearances and exports fda_medtech_leads.csv.
"""

import csv
import json
import os
import sys
import urllib.request

TOKEN = os.environ.get("APIFY_TOKEN", "").strip()
if not TOKEN:
    sys.exit("Error: set APIFY_TOKEN environment variable first.")


def main() -> None:
    url = "https://api.apify.com/v2/acts/corridordata~fda-510k-medtech-device-clearances/run-sync-get-dataset-items?format=json&clean=true"
    payload = {"maxItems": 30, "recordTypes": ["510k", "pma"], "daysBack": 60, "enrichApplicantDomain": True}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        items = json.loads(resp.read().decode("utf-8"))

    out_file = "fda_medtech_leads.csv"
    with open(out_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["recordType", "decisionNumber", "decisionDate", "applicant", "applicantDomain", "deviceName", "medicalSpecialty", "reviewDays", "fdaUrl"])
        for r in items:
            writer.writerow([
                r.get("recordType"), r.get("decisionNumber"), r.get("decisionDate"),
                r.get("applicant"), r.get("applicantDomain") or "", r.get("deviceName"),
                r.get("medicalSpecialty") or "", r.get("reviewDays") or "", r.get("fdaUrl"),
            ])
    print(f"Saved {len(items)} FDA 510(k)/PMA MedTech clearances to {out_file}.")


if __name__ == "__main__":
    main()
