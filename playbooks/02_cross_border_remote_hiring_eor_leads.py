#!/usr/bin/env python3
"""
Playbook 2: Cross-Border Remote Hiring Companies Scored for EOR & Staffing Outbound
Calls corridordata/global-remote-hiring-signals and outputs remote_hiring_eor_leads.csv.
"""

import csv
import json
import os
import sys
import urllib.request

TOKEN = os.environ.get("APIFY_TOKEN", "").strip()
if not TOKEN:
    sys.exit("Error: set APIFY_TOKEN environment variable first.")


def score_icp(rec: dict) -> int:
    score = 0
    if rec.get("domain"):
        score += 30
    if rec.get("isCrossBorderRemote"):
        score += 25
    roles = int(rec.get("openRolesCount") or 1)
    score += 25 if roles >= 5 else 15 if roles >= 2 else 5
    if rec.get("salaryRange") or rec.get("salaryMax"):
        score += 10
    if any(r in (rec.get("targetRegions") or []) for r in ("Worldwide", "Europe", "LATAM", "APAC", "EMEA")):
        score += 10
    return min(100, score)


def main() -> None:
    url = "https://api.apify.com/v2/acts/corridordata~global-remote-hiring-signals/run-sync-get-dataset-items?format=json&clean=true"
    payload = {
        "maxItems": 40,
        "crossBorderOnly": True,
        "postedWithinDays": 14,
        "enrichCompanyDomain": True,
        "deduplicateByCompany": True,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        items = json.loads(resp.read().decode("utf-8"))

    ranked = sorted(((score_icp(x), x) for x in items), key=lambda pair: -pair[0])
    out_file = "remote_hiring_eor_leads.csv"
    with open(out_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["icpScore", "company", "domain", "role", "openRolesCount", "targetRegions", "salaryRange", "careersUrl"])
        for score, rec in ranked:
            writer.writerow([
                score,
                rec.get("company") or "",
                rec.get("domain") or "",
                rec.get("role") or "",
                rec.get("openRolesCount") or 1,
                ", ".join(rec.get("targetRegions") or []),
                rec.get("salaryRange") or "Undisclosed",
                rec.get("careersUrl") or "",
            ])
    print(f"Saved {len(ranked)} scored cross-border hiring leads to {out_file}.")


if __name__ == "__main__":
    main()
