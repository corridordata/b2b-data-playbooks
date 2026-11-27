# Corridor Data — B2B Data & GTM Engineering Playbooks

Ready-to-run, zero-dependency **Python 3** and **Node.js 20+** scripts for **GTM engineers, RevOps teams, B2B SDRs, competitive intelligence analysts, and AI agents** powered by [**Corridor Data's 20 Pay-Per-Event Apify Actors**](https://apify.com/corridordata) and [`@corridordata/mcp-server`](https://www.npmjs.com/package/@corridordata/mcp-server).

Every script runs in **1–4 seconds** (`128 MB` cloud containers, zero residential proxies) and exports clean **CSV / JSON** ready for **Clay, HubSpot, Salesforce, Smartlead, or Slack**.

## Quick Start

1. Get a free or paid Apify API token (`$5/month` free credits included): [`https://console.apify.com/settings/integrations`](https://console.apify.com/settings/integrations)
2. Export your token and run any playbook:

```bash
export APIFY_TOKEN="your_apify_token_here"
```

## Included Playbooks

| # | Script | Use Case | Apify Actor(s) Used |
| :--- | :--- | :--- | :--- |
| **1** | [`01_funded_startups_missing_soc2.py`](playbooks/01_funded_startups_missing_soc2.py) | Find US startups that raised `$1M+` in SEC Form D filings this week **without** a Vanta/Drata SOC 2 Trust Center yet → CSV | `sec-form-d-startup-funding-leads` + `b2b-trust-soc2-dns-stack-scanner` |
| **2** | [`02_cross_border_remote_hiring_eor_leads.py`](playbooks/02_cross_border_remote_hiring_eor_leads.py) | Extract deduplicated B2B companies hiring cross-border remote roles across 6 boards, scored `0–100` for EOR/staffing outbound → CSV | `global-remote-hiring-signals` |
| **3** | [`03_competitor_saas_pricing_diff.mjs`](playbooks/03_competitor_saas_pricing_diff.mjs) | Snapshot competitor SaaS `/pricing` pages into structured JSON tiers & detect price/packaging changes vs. previous run | `saas-pricing-page-structured-extractor` |
| **4** | [`04_fda_510k_medtech_commercial_leads.py`](playbooks/04_fda_510k_medtech_commercial_leads.py) | Pull newly FDA-cleared 510(k) & PMA medical devices with resolved applicant domains and review cycle days → CSV | `fda-510k-medtech-device-clearances` |
| **5** | [`05_global_public_tenders_alert.mjs`](playbooks/05_global_public_tenders_alert.mjs) | Query live World Bank, UNGM, UNDP & EU TED procurement tenders by keyword/country → JSON/Markdown digest | `multilateral-development-tenders` |

## Use Directly Inside Claude Desktop, Cursor & Windsurf (MCP)

Prefer natural language over scripts? Install our official MCP server (`20` typed B2B tools):

```json
{
  "mcpServers": {
    "corridordata": {
      "command": "npx",
      "args": ["-y", "@corridordata/mcp-server"],
      "env": {
        "APIFY_TOKEN": "YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

- **npm:** [`@corridordata/mcp-server`](https://www.npmjs.com/package/@corridordata/mcp-server)
- **GitHub:** [`corridordata/mcp-server`](https://github.com/corridordata/mcp-server)
- **Full 20-Actor Catalog:** [`https://apify.com/corridordata`](https://apify.com/corridordata)

## License
MIT © [Corridor Data](https://apify.com/corridordata)
