# Global Consumer AI Subscription Pricing & Modality Audit (2026)

A comprehensive global audit of consumer subscription pricing, currency localization, Web vs. Apple App Store (iOS) channel arbitrage, family-sharing economics, and subscription requirements across **219 supported countries and territories** for:

- **Google (Gemini / Google One):** Google AI Pro, Google AI Ultra (5x), Google AI Ultra (20x)
- **OpenAI (ChatGPT):** ChatGPT Plus, ChatGPT Pro 100, ChatGPT Pro 200 *(plus ChatGPT Pro 500 appendix)*
- **Anthropic (Claude):** Claude Pro, Claude Max (5x), Claude Ultra *(formerly Max 20x)*

> **Audit Execution Date:** 2026-12-10
> **Live Interactive Dashboard:** https://ozymandiask.github.io/global-ai-pricing-audit/ (served from [`index.html`](index.html), synced with [`reports/dashboard.html`](reports/dashboard.html))
> **FX Basis:** Strictly **EUR (€)** in all reports and dashboard UI, assuming **Revolut Ultra** FX terms (`0%` FX fee, `0%` weekend markup, live mid-market proxy fetched `2026-12-10T18:49:16Z`; minor Revolut execution spreads may apply on exotic/illiquid currencies).
> **Channel Scope:** **Web** and **Apple App Store (iOS)** exclusively (`google_play` excluded per user directive; `431` raw Google Play rows filtered out).

---

## Project Structure

```text
global-ai-pricing-audit/
├── README.md                         # Project overview, scope & quickstart
├── docs/
│   ├── architecture.md               # Phased parallel workflow architecture
│   ├── data_schema.md                # Schemas for countries, FX rates & master CSV/JSON
│   └── decision_log.md               # Methodological decisions & user requirement updates
├── data/
│   ├── countries.json                # Master supported-country manifest (219 countries, 5 regions)
│   ├── fx_rates.json                 # Live mid-market FX rates (290 currencies, ECB cross-checked)
│   ├── raw/                          # Raw provider scopes, 8 sub-region pricing files & 3 modality JSONs
│   ├── global_ai_pricing.csv         # Normalized master dataset (3,994 Web & iOS rows, 18 columns)
│   ├── global_ai_pricing.json        # Normalized master dataset (JSON)
│   ├── plan_perks.json               # 2026 plan perks, storage, credits & synergy catalog (10 tiers)
│   └── analysis_summary.json         # Rankings, Web vs. iOS arbitrage, family splits & sanity flags
├── scripts/
│   ├── workflow_phase1_2_4.py        # Parallel research workflow (Phases 1, 2 & 4)
│   ├── analyze_pricing.py            # Live FX conversion, rankings, channel arbitrage & sanity checks
│   ├── build_reports.py              # Reproducible EUR-only Markdown report generator
│   ├── tab_stack_builder.py          # Modular UI assets for the Stack & Combo Lab dashboard tab
│   └── build_dashboard.py            # Self-contained interactive HTML dashboard generator (7 tabs)
└── reports/
    ├── dashboard.html                # PRIMARY DELIVERABLE: Interactive EUR-only HTML dashboard (incl. Stack & Combo Lab)
    ├── global_comparison.md          # Top 15 cheapest, Top 5 most expensive, matrices & household math
    ├── subscription_modalities.md    # 7-dimension company-by-company guide + side-by-side matrix
    └── audit_log.md                  # Execution timestamp, FX provenance, coverage & sanity flags
```

---

## Quick Start

1. **Open the interactive dashboard:** Open `reports/dashboard.html` directly in any browser (zero external dependencies; works offline).
2. **Re-run the full analysis & rebuild all deliverables:**

```bash
cd /Users/alexk/Documents/DataScience/global-ai-pricing-audit
python3 scripts/analyze_pricing.py
python3 scripts/build_reports.py
python3 scripts/build_dashboard.py
```

---

## Core Integrity Principles

1. **Zero Invention:** Missing or unverified local prices are never interpolated or estimated (`NOT_AVAILABLE` / `UNVERIFIED` / `ENTRY_TIER_ONLY`).
2. **Transparent Tax & Channel Tagging:** Every record tags channel (`web`, `ios_app_store`), billing cycle (`monthly`, `annual`), and tax status (`tax_inclusive`, `tax_exclusive`, `varies_by_state`, `unknown`).
3. **Audit Transparency:** Automated Phase 3 sanity flags (`>40%` deviations from US baseline and tier ratio `<2x` flags) are logged in `reports/audit_log.md` and flagged inline inside `reports/dashboard.html`. *(Phase 5 second-source re-verification was skipped per user instruction.)*
