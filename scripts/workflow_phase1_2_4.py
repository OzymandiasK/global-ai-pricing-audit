import json
import os
from pathlib import Path

PROJECT_DIR = Path("/Users/alexk/Documents/DataScience/global-ai-pricing-audit")
RAW_DIR = PROJECT_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)
AUDIT_DATE = "2026-12-10"

SIMPLE_SCHEMA = {
    "type": "object",
    "properties": {
        "file_path": {"type": "string"},
        "count": {"type": "integer"},
        "summary": {"type": "string"},
    },
    "required": ["file_path", "count", "summary"],
}

# =============================================================================
# PHASE 1: Country Discovery & Scope
# =============================================================================
phase("Phase 1: Country Discovery & Scope")
log("Launching 3 parallel provider scope discovery agents (Google, OpenAI, Anthropic)...")

provider_scope_specs = [
    {
        "company": "Google",
        "slug": "google",
        "out": str(RAW_DIR / "scope_google.json"),
        "plans": "Google AI Pro (~$19.99/mo), Google AI Ultra (5x, ~$99.99/mo), Google AI Ultra (20x, ~$199.99/mo); entry tier Google AI Plus (~$4.99/mo)",
        "queries_hint": "Google One AI Pro supported countries list, Google AI Ultra supported countries, Google AI Plus countries, Google One local currency billing countries 2025 2026",
    },
    {
        "company": "OpenAI",
        "slug": "openai",
        "out": str(RAW_DIR / "scope_openai.json"),
        "plans": "ChatGPT Plus (~$20/mo), ChatGPT Pro 100 (~$100/mo), ChatGPT Pro 200 (~$200/mo), ChatGPT Pro 500 (~$500/mo appendix); entry tier ChatGPT Go (~$8/mo)",
        "queries_hint": "OpenAI ChatGPT supported countries territories official list, ChatGPT Plus local currency countries 2025 2026, ChatGPT Pro 100 200 500 availability countries, ChatGPT Go countries",
    },
    {
        "company": "Anthropic",
        "slug": "anthropic",
        "out": str(RAW_DIR / "scope_anthropic.json"),
        "plans": "Claude Pro (~$20/mo or $17/mo annual), Claude Max (5x, ~$100/mo), Claude Ultra (formerly Max 20x, ~$200/mo)",
        "queries_hint": "Anthropic Claude supported countries regions official list, Claude Pro local currency countries EUR GBP JPY INR BRL CAD AUD 2025 2026, Claude Max Ultra availability countries",
    },
]


def make_scope_prompt(spec):
    return f"""Discover Official Supported Countries & Billing Currency Scope for {spec['company']}

Audit Date: {AUDIT_DATE}
Target Plans: {spec['plans']}
Output File: {spec['out']}

Tasks:
1. Use `search_web` to find the official list of ALL supported countries and territories for {spec['company']}'s paid consumer AI subscriptions (suggested topics: {spec['queries_hint']}).
2. Identify:
   - Every officially supported country/territory (with ISO-3166-1 alpha-2 code and local ISO-4217 currency code).
   - Which countries have **localized currency billing** on Web (list exact currencies and countries), vs which supported countries are **billed in USD or EUR** on Web.
   - Any countries where ONLY an entry tier (e.g., Google AI Plus or ChatGPT Go) is available, or where higher tiers (Max/Ultra/Pro) are restricted.
   - Major explicitly unsupported/excluded countries (e.g., China, Russia, Belarus, Iran, North Korea, Syria, Cuba, etc.).
   - Whether annual billing is offered for each tier on Web, iOS, or Android.
3. Write a valid JSON file to `{spec['out']}` with this structure:
{{
  "company": "{spec['company']}",
  "retrieved_date": "{AUDIT_DATE}",
  "source_urls": ["..."],
  "billing_policy_summary": "...",
  "annual_billing_policy": "...",
  "localized_web_currencies": [{{"currency": "EUR", "countries_iso2": ["DE", "FR", "..."], "notes": "..."}}],
  "default_international_web_currency": "USD",
  "excluded_countries": [{{"country_name": "...", "iso2": "...", "reason": "..."}}],
  "supported_countries": [
    {{
      "country_name": "United States",
      "iso2": "US",
      "local_currency": "USD",
      "status": "available | entry_only | partial_tiers",
      "web_billing_currency": "USD",
      "has_localized_pricing": true,
      "notes": ""
    }}
  ]
}}

Documentation & Verification Requirements:
- Include real source URLs found in your web searches.
- Do not fabricate country support; verify official coverage and explicitly note any uncertainty in `billing_policy_summary`.
- Validate the JSON file using `python3 -m json.tool {spec['out']} > /dev/null` via `run_command` before calling `finish`.
- Return `{{"file_path": "{spec['out']}", "count": <number of supported countries>, "summary": "<concise 2-3 sentence summary including billing currency scope>"}}` via `finish`.
"""


scope_results = await parallel(
    provider_scope_specs,
    lambda s: agent(
        make_scope_prompt(s),
        schema=SIMPLE_SCHEMA,
        role=f"Scope: {s['company']}",
        model="flash",
    ),
)

for r in scope_results:
    log(f"Phase 1 complete: {r['file_path']} ({r['count']} countries) - {r['summary']}")

# Reconcile Phase 1 outputs into data/countries.json using a `pro` agent
countries_manifest_path = str(PROJECT_DIR / "data" / "countries.json")
reconcile_prompt = f"""Consolidate Master Country Manifest (data/countries.json)

Audit Date: {AUDIT_DATE}
Input files:
- {RAW_DIR / "scope_google.json"}
- {RAW_DIR / "scope_openai.json"}
- {RAW_DIR / "scope_anthropic.json"}
Output file: {countries_manifest_path}

Tasks:
1. Read all three input JSON files (or write a quick Python script to inspect and merge them cleanly) and reconcile every country/territory supported by AT LEAST ONE of Google, OpenAI, or Anthropic, plus include major excluded countries in a separate `excluded_reference` array for audit completeness.
2. Standardize every country's `country_name`, exact ISO-3166-1 alpha-2 `iso2` code, exact ISO-4217 `local_currency` code, and assign BOTH:
   - `region`: strictly one of `"Europe"`, `"North America"`, `"Latin America"`, `"Asia-Pacific"`, `"Middle East & Africa"`
   - `subregion`: strictly one of:
     - `"europe_west_north"` (Western & Northern Europe: UK, IE, FR, DE, NL, BE, LU, CH, AT, SE, NO, DK, FI, IS, LI, MC, AD, etc.)
     - `"europe_south_east"` (Southern, Central & Eastern Europe + Turkey/Caucasus in Europe: ES, PT, IT, GR, CY, MT, PL, CZ, SK, HU, RO, BG, SI, HR, EE, LV, LT, UA, TR, RS, BA, ME, MK, AL, MD, GE, AM, AZ, SM, VA, etc.)
     - `"north_america"` (US, CA, BM, GL, PM, PR, etc.)
     - `"latin_america_caribbean"` (MX, BR, AR, CL, CO, PE, UY, PY, BO, EC, VE, CR, PA, GT, HN, SV, NI, BZ, DO, JM, TT, BS, BB, etc.)
     - `"asia_pacific_east_se"` (JP, KR, TW, HK, MO, SG, MY, TH, ID, PH, VN, KH, LA, MM, BN, MN, TL, etc.)
     - `"asia_pacific_south_oceania"` (IN, PK, BD, LK, NP, BT, MV, KZ, UZ, KG, TJ, TM, AU, NZ, FJ, PG, WS, TO, VU, SB, etc.)
     - `"middle_east"` (AE, SA, IL, QA, KW, BH, OM, JO, EG, LB, IQ, YE, PS, etc.)
     - `"africa"` (ZA, NG, KE, GH, MA, TN, DZ, TZ, UG, RW, ET, SN, CI, CM, AO, MZ, ZW, BW, NA, MU, ZM, MW, etc. — all Sub-Saharan & North African countries except EG if put in middle_east; ensure NO duplicate ISO2 codes!)
3. Make sure the consolidated manifest covers the FULL global union of supported countries across all 3 providers (150+ countries/territories — use Python to verify ISO2 uniqueness, accurate ISO-4217 currencies, and clean merging without dropping countries from any of the 3 input files!).
4. Save `{countries_manifest_path}` with structure:
{{
  "generated_at": "{AUDIT_DATE}T00:00:00Z",
  "total_supported_countries": <int>,
  "sources": {{"google": [...], "openai": [...], "anthropic": [...]}},
  "provider_billing_policies": {{
    "google": "...",
    "openai": "...",
    "anthropic": "..."
  }},
  "regions": {{
    "Europe": [ ... ],
    "North America": [ ... ],
    "Latin America": [ ... ],
    "Asia-Pacific": [ ... ],
    "Middle East & Africa": [ ... ]
  }},
  "excluded_reference": [ ... ]
}}
where each country object inside `regions[region_name]` has:
{{
  "country_name": "...",
  "iso2": "XX",
  "local_currency": "XXX",
  "region": "...",
  "subregion": "...",
  "supported_providers": {{
    "google": "available | entry_only | partial_tiers | not_available | unverified",
    "openai": "available | entry_only | partial_tiers | not_available | unverified",
    "anthropic": "available | entry_only | partial_tiers | not_available | unverified"
  }},
  "web_billing_currencies": {{
    "google": "XXX",
    "openai": "XXX",
    "anthropic": "XXX"
  }},
  "priority_localized": true,
  "notes": ""
}}
5. Also append a concise Phase 1 reconciliation summary entry to `{PROJECT_DIR / "docs" / "decision_log.md"}` documenting total supported countries per provider and key billing-currency patterns.
6. Validate `{countries_manifest_path}` with Python (confirm valid JSON, zero duplicate ISO2 codes, all 5 regions present, all subregions valid) before calling `finish`.
"""

manifest_res = await agent(
    reconcile_prompt,
    schema=SIMPLE_SCHEMA,
    role="Reconcile Country Manifest",
    model="pro",
)
log(f"Manifest built: {manifest_res['file_path']} ({manifest_res['count']} countries) - {manifest_res['summary']}")

# Load data/countries.json in Python and slice into the 8 sub-regions
with open(countries_manifest_path, "r", encoding="utf-8") as f:
    manifest = json.load(f)

subregion_buckets = {
    "europe_west_north": [],
    "europe_south_east": [],
    "north_america": [],
    "latin_america_caribbean": [],
    "asia_pacific_east_se": [],
    "asia_pacific_south_oceania": [],
    "middle_east": [],
    "africa": [],
}

for reg_name, clist in manifest.get("regions", {}).items():
    for c in clist:
        sr = c.get("subregion", "")
        if sr not in subregion_buckets:
            # Fallback mapping by region
            fallback = {
                "Europe": "europe_south_east",
                "North America": "north_america",
                "Latin America": "latin_america_caribbean",
                "Asia-Pacific": "asia_pacific_south_oceania",
                "Middle East & Africa": "africa",
            }.get(reg_name, "africa")
            sr = fallback
        subregion_buckets[sr].append(c)

# Write per-subregion input manifests so Phase 2 agents can read them cleanly without bloating prompts
subregion_jobs = []
for sr, clist in subregion_buckets.items():
    if not clist:
        continue
    in_path = RAW_DIR / f"input_countries_{sr}.json"
    out_path = RAW_DIR / f"prices_{sr}.json"
    with open(in_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "subregion": sr,
                "country_count": len(clist),
                "provider_billing_policies": manifest.get("provider_billing_policies", {}),
                "countries": clist,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )
    subregion_jobs.append({"subregion": sr, "in_path": str(in_path), "out_path": str(out_path), "count": len(clist)})

log(f"Prepared {len(subregion_jobs)} sub-region buckets: " + ", ".join(f"{j['subregion']}={j['count']}" for j in subregion_jobs))

# =============================================================================
# PHASE 2 (Pricing Fan-Out) + PHASE 4 (Subscription Modalities)
# =============================================================================
phase("Phase 2: Parallel Multi-Channel Price Collection")
log("Launching 8 parallel regional price-collection agents (`flash`)...")


def make_price_prompt(job):
    return f"""Multi-Channel AI Subscription Price Collection: {job['subregion']} ({job['count']} countries)

Audit Date: {AUDIT_DATE}
Input Country List: {job['in_path']}
Output JSON File: {job['out_path']}

Canonical Tier Mapping (collect ALL 3 providers x ALL 3 tiers + OpenAI Pro 500 appendix where available):
1. `Pro` (~$20/mo US baseline):
   - Google: `Google AI Pro` ($19.99/mo US)
   - OpenAI: `ChatGPT Plus` ($20/mo US)
   - Anthropic: `Claude Pro` ($20/mo or $17/mo annual [$200/yr] US)
2. `Max_5x` (~$100/mo US baseline):
   - Google: `Google AI Ultra (5x)` ($99.99/mo US)
   - OpenAI: `ChatGPT Pro 100` ($100/mo US)
   - Anthropic: `Claude Max` ($100/mo US)
3. `Ultra_20x` (~$200/mo US baseline):
   - Google: `Google AI Ultra (20x)` ($199.99/mo US)
   - OpenAI: `ChatGPT Pro 200` ($200/mo US)
   - Anthropic: `Claude Ultra` ($200/mo US)
4. `Pro_500_Appendix` (OpenAI only, if listed):
   - OpenAI: `ChatGPT Pro 500` ($500/mo US)

Instructions:
1. Read `{job['in_path']}` to see EVERY country assigned to `{job['subregion']}` along with provider support status and billing policy context.
2. Research official 2025/2026 pricing via `search_web` for ALL major and localized-currency countries in your sub-region across:
   - **Web** (`channel: "web"`, both `monthly` and `annual` where offered — e.g., Google AI Pro annual, Claude Pro annual, etc.)
   - **Apple App Store (iOS)** (`channel: "ios_app_store"`) where publicly verifiable (Apple App Store pricing pages, official docs, reputable tech press/price trackers)
   - **Google Play (Android)** (`channel: "google_play"`) where publicly verifiable
3. Strict Data Integrity Rules (NON-NEGOTIABLE):
   - **NEVER estimate, interpolate, or invent a local-currency price.**
   - If a country is officially supported and billed in **USD** (or **EUR**) at the provider's documented international standard web price (e.g., OpenAI $20/$100/$200 USD or Anthropic $20/$100/$200 USD or Google $19.99/$99.99/$199.99 USD in non-localized markets), verify that billing policy via search, record `local_currency: "USD"` (or `"EUR"`), the exact verified billed amount, `availability_status: "VERIFIED"`, the official policy source URL, and state in `notes`: `"Billed in USD (local currency is XXX); standard international web pricing"`.
   - If a country has localized pricing (or unknown billing currency) and you CANNOT find a reliable public source for the exact price of a specific tier/channel, set `local_price: null` and `availability_status: "UNVERIFIED"` (explain in `notes`).
   - If a plan or provider is NOT available in that country, set `local_price: null` and `availability_status: "NOT_AVAILABLE"`. If only an entry tier (Google AI Plus / ChatGPT Go) is available, set `availability_status: "ENTRY_TIER_ONLY"` and mention the entry tier in `notes`.
   - Always record explicit `tax_status`: `"tax_inclusive"`, `"tax_exclusive"`, `"varies_by_state"`, or `"unknown"` (e.g., EU/UK/BR/JP/AU/IN VAT/GST rules vs US/CA sales tax added at checkout).
4. Ensure EVERY country in `{job['in_path']}` has AT LEAST its `web` `monthly` entries for all 3 providers x 3 core tiers (`Pro`, `Max_5x`, `Ultra_20x`), PLUS `annual`, `ios_app_store`, `google_play`, and `Pro_500_Appendix` records wherever verified!
5. Write the output as a valid JSON object to `{job['out_path']}`:
{{
  "subregion": "{job['subregion']}",
  "retrieved_date": "{AUDIT_DATE}",
  "research_notes": "Concise summary of localized vs USD/EUR-billed markets, tax conventions, and data gaps in this sub-region",
  "records": [
    {{
      "country_name": "...",
      "iso2": "XX",
      "region": "Europe | North America | Latin America | Asia-Pacific | Middle East & Africa",
      "company": "Google | OpenAI | Anthropic",
      "tier_group": "Pro | Max_5x | Ultra_20x | Pro_500_Appendix",
      "plan_name": "Google AI Pro | Google AI Ultra (5x) | Google AI Ultra (20x) | ChatGPT Plus | ChatGPT Pro 100 | ChatGPT Pro 200 | ChatGPT Pro 500 | Claude Pro | Claude Max | Claude Ultra",
      "channel": "web | ios_app_store | google_play",
      "billing_cycle": "monthly | annual",
      "local_currency": "ISO-4217 code billed",
      "local_price": 19.99,
      "tax_status": "tax_inclusive | tax_exclusive | varies_by_state | unknown",
      "availability_status": "VERIFIED | UNVERIFIED | NOT_AVAILABLE | ENTRY_TIER_ONLY",
      "source_url": "https://...",
      "verified_date": "{AUDIT_DATE}",
      "notes": ""
    }}
  ]
}}
6. Validate `{job['out_path']}` with Python (`python3 -c "import json; d=json.load(open('{job['out_path']}')); print(len(d['records']))"`) to confirm valid JSON and full coverage of all {job['count']} countries before calling `finish`.
"""


price_results = await parallel(
    subregion_jobs,
    lambda j: agent(
        make_price_prompt(j),
        schema=SIMPLE_SCHEMA,
        role=f"Prices: {j['subregion']}",
        model="flash",
    ),
)

for r in price_results:
    log(f"Phase 2 complete: {r['file_path']} ({r['count']} records) - {r['summary']}")

# =============================================================================
# PHASE 4: Subscription Modalities & Requirements Research
# =============================================================================
phase("Phase 4: Subscription Modalities & Requirements Research")
log("Launching 3 parallel deep-research agents (`pro`) for Google, OpenAI, and Anthropic...")

modality_specs = [
    {
        "company": "Google",
        "out": str(RAW_DIR / "modalities_google.json"),
        "focus_extras": "Google One / Gemini subscriptions, Google Play Billing vs Apple App Store IAP vs Web checkout, YouTube Premium Individual vs Family bundle differences on Google AI Ultra (5x/20x), 12-month Google Play / Google Payments profile country switch lock, Google Family Group (up to 6 members, same-country rule, shared storage vs AI credits/Flow credits pooling), Workspace/business alternatives, overlapping standalone YouTube Premium billing handling, Play gift card country-lock enforcement.",
    },
    {
        "company": "OpenAI",
        "out": str(RAW_DIR / "modalities_openai.json"),
        "focus_extras": "ChatGPT Plus / Pro 100 / Pro 200 / Pro 500 web billing (Stripe) vs Apple App Store IAP vs Google Play Billing, API credits bundle eligibility across channels, Stripe BIN/AVS/local payment methods (PIX, UPI, SEPA, Link, Apple Pay, etc.), VPN/proxy detection & Cloudflare/checkout blocks, SMS/phone verification requirements, lack of native family sharing vs ChatGPT Business / Team / Enterprise multi-seat plans, mid-cycle upgrades/downgrades between Plus and Pro 100/200/500 & proration/refund rules.",
    },
    {
        "company": "Anthropic",
        "out": str(RAW_DIR / "modalities_anthropic.json"),
        "focus_extras": "Claude Pro / Claude Max (5x) / Claude Ultra (formerly Max 20x) web billing (Stripe) vs Apple App Store IAP vs Google Play Billing (markup / feature parity / annual plan availability), strict SMS phone verification & unsupported-region enforcement, VPN/geo-fencing blocks & account suspension risks under Consumer ToS, BIN/card country checks & local payment methods (SEPA, UPI, PIX, Link, etc.), tax handling (VAT/GST/sales tax inclusive vs exclusive by region), lack of family sharing vs Claude Team (Standard/Premium seats, 2-150 seats) and Enterprise, proration/upgrades/downgrades between Pro, Max, and Ultra & annual refund policy.",
    },
]


def make_modality_prompt(spec):
    return f"""Deep Subscription Modalities & Requirements Research: {spec['company']}

Audit Date: {AUDIT_DATE}
Output File: {spec['out']}

Research thoroughly using `search_web` and document the EXACT operational, technical, and legal requirements to subscribe to {spec['company']}'s consumer AI plans across ALL 7 required dimensions:

1. **Billing Channels & Markup Rules:** Direct web billing vs Apple App Store vs Google Play (pricing markups, feature/perk parity, annual plan availability, e.g., bundled perks or API credits).
2. **Accepted Payment Methods & Geo-Validation:** Local vs international credit/debit cards, BIN country checks, PayPal/PIX/UPI/SEPA/local wallets, Apple/Google regional gift cards, billing address / AVS verification.
3. **Account & Region Locks:** Payment profile country rules, cooldown periods for switching countries, phone/SMS verification requirements by country, account-region mismatch handling.
4. **VPN, Geo-Fencing & Enforcement:** Whether VPNs are blocked at checkout or during usage, Terms of Service restrictions on cross-border pricing arbitrage, and documented enforcement mechanisms (payment declines, account suspension, involuntary downgrades).
5. **Taxes & Cross-Border Fees:** How VAT, GST, state/provincial taxes (e.g., US sales tax, Canada GST/PST, Brazil ICMS/IOF, India GST, EU/UK VAT), and bank FX/cross-border card fees apply across Web vs App Store vs Play Store.
6. **Family Sharing & Multi-Seat Rules:** Native family sharing eligibility, same-country member requirements, pooled vs individual usage quotas (storage, compute/video credits, message caps), and official multi-seat alternatives (Workspace, ChatGPT Business, Claude Team) with pricing & seat minimums.
7. **Cancellation, Upgrades & Proration:** Monthly vs annual refund policies (including EU/UK 14-day withdrawal rights), mid-cycle upgrades/downgrades, proration math, and double-billing pitfalls.

Company-specific points to verify carefully: {spec['focus_extras']}

Write a richly detailed, well-sourced JSON file to `{spec['out']}` with keys:
- `company`
- `retrieved_date`
- `dimensions` (an object with 7 keys: `billing_channels_and_markup`, `payment_methods_and_geo_validation`, `account_and_region_locks`, `vpn_geofencing_and_enforcement`, `taxes_and_cross_border_fees`, `family_sharing_and_multi_seat`, `cancellation_upgrades_and_proration`; each containing `summary`, `details` (list of structured bullet points), `friction_rating` ("Low" | "Medium" | "High" | "Very High"), and `source_urls`)
- `quick_comparison_metrics` (concise values for a side-by-side comparison table across the 3 companies)
- `all_source_urls`

Documentation & Verification Requirements:
- Cite official Help Center, Terms of Service, Billing/Pricing docs, and verified 2025/2026 policy updates.
- Never fabricate policy rules; if a detail is undocumented or varies regionally without official confirmation, state that explicitly.
- Validate `{spec['out']}` with `python3 -m json.tool {spec['out']} > /dev/null` before calling `finish`.
"""


modality_results = await parallel(
    modality_specs,
    lambda s: agent(
        make_modality_prompt(s),
        schema=SIMPLE_SCHEMA,
        role=f"Modalities: {s['company']}",
        model="pro",
    ),
)

for r in modality_results:
    log(f"Phase 4 complete: {r['file_path']} ({r['count']} items) - {r['summary']}")

log("Workflow Part 1 (Phases 1, 2, and 4) completed successfully!")
print(json.dumps({
    "manifest": manifest_res,
    "price_files": price_results,
    "modality_files": modality_results,
}, indent=2))
