import json
from pathlib import Path

PROJECT_DIR = Path("/Users/alexk/Documents/DataScience/global-ai-pricing-audit")
DATA_DIR = PROJECT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
AUDIT_DATE = "2026-12-10"

SIMPLE_SCHEMA = {
    "type": "object",
    "properties": {
        "file_path": {"type": "string"},
        "verified_count": {"type": "integer"},
        "corrections_count": {"type": "integer"},
        "summary": {"type": "string"},
    },
    "required": ["file_path", "verified_count", "corrections_count", "summary"],
}

phase("Phase 5: Independent Second-Source Verification & Anomaly Audit")

# Split phase5_targets.json by company so each `pro` verifier gets a clean focused input file
with open(DATA_DIR / "phase5_targets.json", "r", encoding="utf-8") as f:
    targets = json.load(f)

with open(DATA_DIR / "analysis_summary.json", "r", encoding="utf-8") as f:
    summary = json.load(f)

verifier_jobs = []
for company, slug in [("Google", "google"), ("OpenAI", "openai"), ("Anthropic", "anthropic")]:
    co_top15 = [x for x in targets["top_15_cheapest_targets"] if x["company"] == company]
    co_dev = [x for x in targets["deviations_gt40"] if x["company"] == company]
    co_inv = [x for x in targets["tier_inversions"] if x["company"] == company]
    # Keep top 25 largest Web vs iOS channel arbitrage gaps for this company
    co_arb = [x for x in targets["channel_arbitrage_gt10"] if x["company"] == company][:25]

    in_path = RAW_DIR / f"verify_input_{slug}.json"
    out_path = RAW_DIR / f"verification_{slug}.json"

    with open(in_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "company": company,
                "audit_date": AUDIT_DATE,
                "eur_per_usd": summary.get("eur_per_usd"),
                "top_15_cheapest_targets": co_top15,
                "deviations_gt40": co_dev,
                "tier_inversions": co_inv,
                "top_channel_arbitrage_gaps": co_arb,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )
    verifier_jobs.append({
        "company": company,
        "slug": slug,
        "in_path": str(in_path),
        "out_path": str(out_path),
        "counts": {
            "top15": len(co_top15),
            "dev40": len(co_dev),
            "inversions": len(co_inv),
            "arb": len(co_arb),
        },
    })

log("Prepared Phase 5 verification inputs: " + ", ".join(f"{j['company']}({j['counts']})" for j in verifier_jobs))

EXTRA_CHECKS = {
    "Google": """Critical Google-specific audit checks:
- Check **regular ongoing monthly price vs introductory 3-month promotional discount** (Google frequently runs 50% off 3-month promos on Google AI Ultra 5x/20x!). Specifically verify Bangladesh (BDT 8,100), Sri Lanka (LKR 22,875), India (INR 6,500), Pakistan (PKR 21,999), Indonesia (IDR 1,579,000 / 3,399,000), Vietnam (VND 2,250,000), Nigeria (NGN 120,000), Chile (CLP 89,990), Thailand (THB 3,500 vs 5,200), Brazil (BRL 96.90 / Ultra 5x / Ultra 20x BRL 999.90), Türkiye (TRY 999.99 / 4,749.99 / 8,999.99), Egypt, Iraq, Tanzania, Algeria, Japan, South Korea, Taiwan, Philippines, Argentina, New Zealand, Saudi Arabia, Canada.
- Check **Bolivia (BOB 139.99 / 1,399.99)**: verify the actual Google One/Gemini Bolivia price AND note the official BOB/USD peg (~6.91) vs market/parallel BOB rate (~12.10) — explain how card networks/Revolut settle BOB transactions!
- Check **Zimbabwe (USD 149.99 on iOS for Ultra 20x)** and **Kenya (KES 3,700 / 37,000)** and **Czechia (CZK 3,000 vs 5,500)**!
- If ANY entry is actually a promotional discount or wrong tier (e.g., Ultra 5x price accidentally recorded for Ultra 20x, or old $249.99 pricing vs new $99.99/$199.99 pricing), output a patch in `patches` with the true regular ongoing price (or `UNVERIFIED` if no reliable second source confirms it)!""",
    "OpenAI": """Critical OpenAI-specific audit checks:
- Verify EVERY Top 15 cheapest entry for ChatGPT Plus, ChatGPT Pro 100, and ChatGPT Pro 200 against a second primary/authoritative source (official OpenAI Help Center, Apple App Store regional pages `apps.apple.com/<cc>/app/chatgpt/id6448311069`, verified 2026 tech press).
- Specifically verify:
  * **Philippines** (`PHP 999` Plus iOS, `PHP 6,490` Pro 100 iOS, `PHP 9,990` Pro 200 Web/iOS — confirm why Pro 100 is >50% of Pro 200!).
  * **Brazil** (`BRL 99.90` Plus Web, `BRL 524.90` Pro 100 iOS, `BRL 999.90` Pro 200 Web).
  * **Canada** (`CAD 24.99` Plus iOS, `CAD 249.00` Pro 200 iOS — confirm regular price & tax_exclusive!).
  * **French Guiana / Guadeloupe / Martinique / Saint Martin (`EUR 85.00` ex-VAT)** vs **Eurozone mainland (`EUR 100` / `EUR 109` / `EUR 85` ex-VAT)** — check consistency across EU/EEA OpenAI Pro 100 web pricing!
  * **Montenegro (`EUR 84.99` Pro 100 iOS)**, **Israel (`ILS 309.90` Pro 100 iOS)**, **Switzerland (`CHF 83.00` Pro 100 iOS)**, **Thailand (`THB 3,350` Pro 100 iOS)**, **Mexico (`MXN 1,972` Pro 100 Web)**, **Egypt (`EGP 999.99 / 5,400 / 9,999.99`)**, **Pakistan (`PKR 4,900 / 27,999 / 49,900`)**, **Qatar (`QAR 70 / 365 / 700`)**, **Japan (`JPY 3,000 / 16,800 / 30,000`)**, **India (`INR 1,999 / 10,699 / 19,900`)**, **Indonesia (`IDR 349,000 / 1,889,000 / 3,499,000`)**, **Vietnam**, **Chile**, **Türkiye**, **Australia**, **Colombia (`COP 99,900 / 999,900` — flagged +42.8% above US!)**.
- Confirm whether Pro 100 < 0.5x Pro 200 inversions (e.g., Japan 16,800 vs 30,000, India 10,699 vs 19,900, Philippines 6,490 vs 9,990) are GENUINE OpenAI FX-vintage pricing quirks (Pro 200 priced earlier vs Pro 100 introduced in 2026) or data errors!""",
    "Anthropic": """Critical Anthropic-specific audit checks:
- Verify Anthropic's **EU / Eurozone web pricing (`EUR 18 / EUR 90 / EUR 180` ex-VAT vs VAT-inclusive)** AND **Apple App Store iOS pricing** (`EUR 22.99 / EUR 149.99 / EUR 299.99` or `EUR 119.99 / EUR 229.99`?). Specifically verify via `apps.apple.com` listings for Claude (`id6473753684`) across DE, FR, ES, IT, UK, US, HU, RO, SE, BR, KR, CO, PE, ZA, IN, SG, PH, JP, PK, EG, QA, TR, ID!
- Crucial check: Did our Phase 2 agents correctly record Apple App Store's actual Claude Max (`$129.99` US / `€149.99` EU?) and Claude Ultra (`$249.99` US / `€299.99` EU?) markups, OR were some countries extrapolated? If any iOS price was estimated or wrong (e.g. Hungary `HUF 59,990`, Peru `PEN 599.90`, Colombia `COP 599,900 / 1,199,900`, South Korea `KRW 449,000`, Eurozone `EUR 149.99 / 299.99`), verify the EXACT real Apple App Store IAP prices and patch any inaccurate ones!
- Verify **Brazil (`BRL 110 / 550 / 1,100` Web)** — confirm whether tax-inclusive and exact 2026 amounts!
- Verify **Pakistan (`PKR 4,900` iOS)**, **Egypt (`EGP 999.99` iOS)**, **Japan (`JPY 3,000` iOS)**, **Indonesia (`IDR 349,000` iOS)**, **Qatar (`QAR 69.99` iOS)**, **Türkiye (`TRY 999.99` iOS)**, and **Andorra (`EUR 18 / 90 / 180`)**.
- Also check whether Anthropic charges VAT on top of `EUR 18 / 90 / 180` on web for EU consumers (and document the exact tax_status = `tax_exclusive` so our dashboard/reports clearly flag pre-VAT vs VAT-inclusive comparisons!).""",
}


def make_verify_prompt(job):
    return f"""Phase 5 Independent Verification & Self-Audit: {job['company']}

Audit Date: {AUDIT_DATE}
Input Targets File: {job['in_path']}
Output Verification File: {job['out_path']}

Tasks:
1. Read `{job['in_path']}` to inspect every Top 15 cheapest entry (for Pro, Max_5x, Ultra_20x), every flagged >40% US baseline deviation, every tier inversion, and the largest Web vs iOS App Store channel arbitrage gaps for {job['company']}.
2. Use `search_web` to independently re-verify these entries against a **second primary/authoritative source** (official pricing pages, official Help Center docs, Apple App Store regional listings `apps.apple.com/<cc>/...`, or independent 2026 tech/news price reports).
3. {EXTRA_CHECKS[job['company']]}
4. Produce `{job['out_path']}` with this exact JSON schema:
{{
  "company": "{job['company']}",
  "audit_date": "{AUDIT_DATE}",
  "audit_summary": "2-4 sentence summary of verification findings, systematic quirks confirmed, and errors corrected",
  "verified_entries": [
    {{
      "iso2": "XX",
      "country_name": "...",
      "tier_group": "Pro | Max_5x | Ultra_20x",
      "channel": "web | ios_app_store",
      "billing_cycle": "monthly | annual",
      "original_local_price": 0.0,
      "original_currency": "XXX",
      "verdict": "CONFIRMED | CORRECTED | DOWNGRADED_TO_UNVERIFIED | REMOVED_INVALID",
      "second_source_url": "https://...",
      "finding": "Clear explanation of what second source showed"
    }}
  ],
  "patches": [
    {{
      "action": "upsert | delete",
      "iso2": "XX",
      "country_name": "...",
      "region": "...",
      "company": "{job['company']}",
      "tier_group": "Pro | Max_5x | Ultra_20x",
      "plan_name": "...",
      "channel": "web | ios_app_store",
      "billing_cycle": "monthly | annual",
      "local_currency": "XXX",
      "local_price": 0.0,
      "tax_status": "tax_inclusive | tax_exclusive | varies_by_state | unknown",
      "availability_status": "VERIFIED | UNVERIFIED | NOT_AVAILABLE",
      "source_url": "https://...",
      "verified_date": "{AUDIT_DATE}",
      "notes": "Phase 5 verified correction: ..."
    }}
  ],
  "resolved_anomalies": [
    {{
      "anomaly_type": "...",
      "scope": "...",
      "resolution": "CONFIRMED_GENUINE | CORRECTED | EXPLAINED_TAX_OR_FX",
      "explanation": "..."
    }}
  ]
}}

Rules:
- Only include entries in `patches` that actually need correction, downgrade to `UNVERIFIED`, deletion, or note/tax_status/price updates. (If an entry is CONFIRMED as-is, record it in `verified_entries` and do NOT clutter `patches` unless updating `tax_status` or `notes`.)
- NEVER invent a price if no reliable second source confirms it — downgrade to `UNVERIFIED` with `local_price: null`!
- Validate `{job['out_path']}` with `python3 -m json.tool {job['out_path']} > /dev/null` before calling `finish`.
"""


verify_results = await parallel(
    verifier_jobs,
    lambda j: agent(
        make_verify_prompt(j),
        schema=SIMPLE_SCHEMA,
        role=f"Verify: {j['company']}",
        model="pro",
    ),
)

for r in verify_results:
    log(f"Phase 5 complete: {r['file_path']} (verified={r['verified_count']}, patches={r['corrections_count']}) - {r['summary']}")

# Combine all patches into data/raw/verification_patches.json for analyze_pricing.py
all_patches = []
for j in verifier_jobs:
    with open(j["out_path"], "r", encoding="utf-8") as f:
        vd = json.load(f)
    for p in vd.get("patches", []):
        all_patches.append(p)

combined_patches_path = RAW_DIR / "verification_patches.json"
with open(combined_patches_path, "w", encoding="utf-8") as f:
    json.dump({"generated_at": AUDIT_DATE, "patch_count": len(all_patches), "patches": all_patches}, f, indent=2, ensure_ascii=False)

log(f"Wrote combined {len(all_patches)} Phase 5 verification patches to {combined_patches_path}")
print(json.dumps({"results": verify_results, "total_patches": len(all_patches)}, indent=2))
