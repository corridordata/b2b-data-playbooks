#!/usr/bin/env node
/**
 * Playbook 3: Competitor SaaS Pricing Page Snapshot & Change Detector
 * Calls corridordata/saas-pricing-page-structured-extractor and compares against pricing_snapshot.json.
 */

import fs from "node:fs";

const TOKEN = (process.env.APIFY_TOKEN || "").trim();
if (!TOKEN) {
  console.error("Error: set APIFY_TOKEN environment variable first.");
  process.exit(1);
}

const TARGET_URLS = (process.env.PRICING_URLS || "https://linear.app/pricing,https://resend.com/pricing,https://posthog.com/pricing")
  .split(",")
  .map((u) => u.trim())
  .filter(Boolean);

const SNAPSHOT_FILE = "pricing_snapshot.json";
const prev = fs.existsSync(SNAPSHOT_FILE) ? JSON.parse(fs.readFileSync(SNAPSHOT_FILE, "utf8")) : {};

const res = await fetch(
  "https://api.apify.com/v2/acts/corridordata~saas-pricing-page-structured-extractor/run-sync-get-dataset-items?format=json&clean=true",
  {
    method: "POST",
    headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify({ urls: TARGET_URLS }),
  }
);
if (!res.ok) throw new Error(`Apify HTTP ${res.status}`);
const pages = await res.json();

const next = { ...prev };
for (const p of pages) {
  const key = p.domain || p.url;
  const sig = JSON.stringify((p.tiers || []).map((t) => ({ n: t.name, m: t.monthlyPrice, a: t.annualPrice })));
  if (!prev[key]) {
    console.log(`[BASELINE] ${key}: ${(p.tiers || []).length} tiers captured`);
  } else if (prev[key].sig !== sig) {
    console.log(`[CHANGED!] ${key}: pricing tiers changed since ${prev[key].checkedAt}`);
  } else {
    console.log(`[UNCHANGED] ${key}`);
  }
  next[key] = { sig, tiers: p.tiers || [], checkedAt: new Date().toISOString() };
}

fs.writeFileSync(SNAPSHOT_FILE, JSON.stringify(next, null, 2));
console.log(`Updated ${SNAPSHOT_FILE}.`);
