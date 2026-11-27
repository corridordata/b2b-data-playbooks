#!/usr/bin/env python3
"""
Playbook 1: Newly Funded US Startups (SEC Form D) Missing SOC 2 Trust Centers
Chains two zero-proxy Corridor Data Apify Actors:
  1. corridordata/sec-form-d-startup-funding-leads
  2. corridordata/b2b-trust-soc2-dns-stack-scanner
Outputs: funded_startups_compliance_gaps.csv (ready for Clay / HubSpot / Smartlead)
"""

import csv
import json
import os
import sys
import urllib.request

TOKEN = os.environ.get("APIFY_TOKEN", "").strip()
if not TOKEN:
    sys.exit("Error: set APIFY_TOKEN environment variable first.")


def run_actor(slug: str, payload: dict) -> list[dict]:
    url = f"https://api.apify.com/v2/acts/corridordata~{slug}/run-sync-get-dataset-items?format=json&clean=true"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    print("1/2 Fetching newly funded SEC Form D startups ($1M+, last 7 days)...")
    startups = run_actor(
        "sec-form-d-startup-funding-leads",
        {
            "maxItems": 25,
            "filedWithinDays": 7,
            "excludePooledFundsAndRealEstate": True,
            "minAmountRaisedUsd": 1000000,
        },
    )
    domains = sorted({s["domain"].lower().strip() for s in startups if s.get("domain")})
    print(f"    Found {len(startups)} funded startups ({len(domains)} with resolved root domains).")

    scan_by_domain = {}
    if domains:
        print("2/2 Auditing root domains for SOC 2 Trust Centers & DNS SaaS stack...")
        scans = run_actor(
            "b2b-trust-soc2-dns-stack-scanner",
            {"domains": domains[:25], "probeTrustSubdomains": True},
        )
        scan_by_domain = {str(x.get("domain", "")).lower().strip(): x for x in scans}

    out_file = "funded_startups_compliance_gaps.csv"
    with open(out_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "company", "domain", "amountSoldUsd", "industryGroup", "filingDate",
            "executives", "hasTrustCenter", "trustCenterProvider", "dmarcPolicy", "detectedSaaS", "edgarUrl",
        ])
        gap_count = 0
        for s in startups:
            dom = str(s.get("domain") or "").lower().strip()
            scan = scan_by_domain.get(dom, {})
            has_tc = bool(scan.get("hasTrustCenter") or scan.get("trustCenterUrl"))
            if dom and not has_tc:
                gap_count += 1
            writer.writerow([
                s.get("company") or s.get("entityName") or "",
                dom,
                s.get("amountSoldUsd") or 0,
                s.get("industryGroup") or "",
                s.get("filingDate") or "",
                "; ".join(s.get("executives") or []),
                has_tc,
                scan.get("trustCenterProvider") or "None",
                scan.get("dmarcPolicy") or "unknown",
                ", ".join((scan.get("detectedSaaS") or [])[:8]),
                s.get("edgarUrl") or "",
            ])
    print(f"Done! Saved {len(startups)} rows to {out_file} ({gap_count} funded startups with no public SOC 2 Trust Center).")


if __name__ == "__main__":
    main()
