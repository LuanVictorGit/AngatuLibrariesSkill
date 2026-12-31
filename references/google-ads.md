# Google Ads — campaigns, conversions and the tag on an Angatu site (R49)

Anything that touches Google Ads — reviewing or optimising a campaign, its keywords, ads or budget,
measuring conversions, putting the Google tag on a page, or diagnosing "why so few sign-ups" — runs
with Google's own Ads skills installed and loaded, and with the lessons below applied. They were paid
for in a real account (one of our products, November 2026): two days of spend with zero conversions recorded.

## 1. Install and load Google's skills (no asking)

```bash
npx -y skills add google/skills/skills/ads --agent=claude-code -y
```

It copies the whole Ads collection into the project's `.claude/skills/`. The ones that matter for a
web project:

| Skill | Use it for |
|---|---|
| `google-ads-api-account-diagnostics` | conversion loss, low lead flow, lost impression share (budget vs rank), change history, offline upload health |
| `google-ads-api-mcp-setup` | connecting the official Google Ads MCP Server, which the diagnostics run on |
| `google-ads-api-quickstart` | API access from code (developer token, OAuth, `login_customer_id`) |
| `data-manager-api-*` | uploading offline conversions or audiences, and troubleshooting those uploads |

The `google-mobile-ads-*` and `ima-*` skills are for ads **inside** a mobile app or video player; a TWA
or a website never uses them. Delete the ones the project does not use (R32 for skills: no dead weight),
and record the kept set in the project's `CLAUDE.md`.

**Read each skill before using it** — they run with the agent's full permissions.

### 1.1 Without the Google Ads MCP Server

The diagnostics skill expects the MCP tools (`search`, `list_accessible_customers`,
`get_resource_metadata`). When they are not connected (setup needs a developer token and an approved
Cloud project, which the owner provides), follow the skill's own fallback: run the same workflows by
hand in the Google Ads interface (through Claude in Chrome, on the owner's signed-in account) or give
the owner the GAQL. **Never** probe with local scripts or raw API calls without credentials.

## 2. Diagnosis order (what the skill's workflows reduce to)

1. **Are conversions recorded at all?** Goals > Conversions: status of each action ("Pending",
   "No recent conversions", "Misconfigured"). Zero conversions with real sign-ups happening means the
   measurement is broken — fix that before touching bids, keywords or budget (section 3).
2. **Traffic or conversion rate?** Clicks and impressions vs conversions per day (workflow 3 of the
   skill). A traffic drop sends you to impression share; a conversion-rate drop to device and action.
3. **Impression share.** High budget-lost IS → budget; high rank-lost IS → bid or ad quality.
4. **Search terms.** Read every search term. Intent mismatch is the usual leak (on a scheduling product: people
   looking for a *personal* diary — "minha agenda", "agenda grátis para pc" — clicking a B2B ad).
5. **Change history** (`change_event`, last 30 days) around any drop.

## 3. The tag on the site — the part that silently breaks

- **Content Security Policy.** A strict CSP blocks conversions with no visible error for the user.
  Allow exactly what Google documents for Ads conversions:
  - `script-src`: `https://www.googletagmanager.com https://www.googleadservices.com https://googleads.g.doubleclick.net https://www.google.com`
  - `connect-src` and `img-src`: add **`https://pagead2.googlesyndication.com`** (it receives the
    conversion and consent-mode pings; missing it blocked every conversion on that product), plus
    `https://www.googleadservices.com https://googleads.g.doubleclick.net https://www.google.com`
    (and `https://www.google.com.br` for images)
  - `frame-src`: `https://td.doubleclick.net https://bid.g.doubleclick.net https://www.googletagmanager.com`
  After any change, load a public page with the tag on and read the console: no "Content Security
  Policy" error, and a `pagead2.googlesyndication.com/ccm/collect` request in the network list.
- **Consent Mode v2, advanced.** Load the tag on every allowed page with everything denied
  (`gtag('consent','default',{ad_storage:'denied', ad_user_data:'denied', ad_personalization:'denied',
  analytics_storage:'denied', wait_for_update:500})`, plus `gtag('set','ads_data_redaction',true)`),
  and `gtag('consent','update', …granted)` only when the visitor accepts. Denied, nothing is stored and
  Google models the missing conversions. **Basic** mode (no tag until "Accept") loses every visitor who
  ignores the banner — on mobile, most of them. The privacy policy says this in plain words (LGPD).
- **First-party loader, no inline script** (R22/R23 CSP): a module such as `scripts/core/ads.js` reads
  the tag id and labels from `data-*` attributes the server renders; Google's script is injected after
  `load`, so Lighthouse performance stays ≥ 95.
- **Never in the admin or panel areas.** Public pages only; booking pages of a customer's business only
  when the owner allows it.
- **Everything configurable in the Master** (tag id, one label per conversion, on/off, where it runs),
  audited, as every Angatu feature. Labels are pasted as Google shows them (`AW-123/AbC…`); the server
  keeps the part after the slash and validates both.
- **Fire conversions from the moment that matters:** account created, booking made, payment approved
  (with value in BRL and the order id as `transaction_id`, so a refresh never counts twice).

## 4. Reviewing a search campaign

- **Ad (RSA):** aim for ad strength "Good" or better: 15 headlines, 4 descriptions, the most-searched
  keywords inside headlines, every claim true for the product (no "free" if anyone pays). Swap headlines
  with zero impressions for keyword-led ones; keep each ≤ 30 characters and each description ≤ 90.
- **Assets:** at least 6 sitelinks, all pointing to real pages of the site (sign-up, pricing, examples,
  guides); add structured snippets and the logo when available.
- **Keywords:** phrase match for intent ("sistema de agendamento", "agenda para clínica"), one line per
  niche the product serves; Google may refuse a phrase as protected content — drop it and move on.
- **Negatives:** a campaign-level list against the obvious wrong intent (for a B2B scheduling product:
  `pc`, `computador`, `pessoal`, `escolar`, `planner`, `calendario`, `"minha agenda"`, `"google agenda"`,
  `imprimir`, `pdf`…). Review the search terms report weekly and keep adding.
- **Bidding:** stay on "Maximize clicks" (with a CPC cap if needed) until the account records real
  conversions; move to "Maximize conversions" only after roughly 15–30 conversions in 30 days.
- **Budget:** never raised on the agent's initiative — spending money is the owner's call.

## 5. Done means

- Conversion actions show conversions arriving (or, freshly fixed, the tag verified in the browser
  with no CSP error and the collect ping present).
- The review is written down for the owner: what was found, what was changed in the account (negatives,
  keywords, ads, assets) and what is waiting on data (bidding strategy, budget).
- Any site change shipped through the normal Angatu path: tests, preview looked at (R21), Lighthouse,
  commit and deploy.
