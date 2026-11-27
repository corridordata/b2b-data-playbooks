#!/usr/bin/env node
/**
 * Playbook 5: Multilateral Public Tenders Digest (World Bank, UNGM, UNDP & EU TED)
 * Calls corridordata/multilateral-development-tenders and prints a clean Markdown table.
 */

const TOKEN = (process.env.APIFY_TOKEN || "").trim();
if (!TOKEN) {
  console.error("Error: set APIFY_TOKEN environment variable first.");
  process.exit(1);
}

const keywords = (process.env.TENDER_KEYWORDS || "software,cloud,cybersecurity,data").split(",").map((s) => s.trim()).filter(Boolean);

const res = await fetch(
  "https://api.apify.com/v2/acts/corridordata~multilateral-development-tenders/run-sync-get-dataset-items?format=json&clean=true",
  {
    method: "POST",
    headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify({ maxItems: 25, recordMode: "open_tenders", sources: ["worldbank", "ungm", "undp", "ted_eu"], keywords }),
  }
);
if (!res.ok) throw new Error(`Apify HTTP ${res.status}`);
const tenders = await res.json();

console.log(`| Source | Country | Deadline | Notice |\n| :--- | :--- | :--- | :--- |`);
for (const t of tenders) {
  console.log(`| ${t.source || ""} | ${t.country || "Global"} | ${t.deadlineDate || "See notice"} | [${(t.title || "").slice(0, 75)}](${t.url || ""}) |`);
}
