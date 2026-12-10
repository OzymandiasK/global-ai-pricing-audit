#!/usr/bin/env python3
"""
Generate EUR-only Markdown reports (Web & Apple App Store iOS only; Google Play excluded)
under Revolut Ultra FX terms:
  - reports/global_comparison.md
  - reports/subscription_modalities.md
  - reports/audit_log.md
"""

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
REPORTS_DIR = PROJECT_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

COMPANIES = ["Google", "OpenAI", "Anthropic"]
CORE_TIERS = ["Pro", "Max_5x", "Ultra_20x"]
TIER_LABELS = {
    "Pro": "Pro Tier (~€18/mo baseline)",
    "Max_5x": "Max / 5x Tier (~€92/mo baseline)",
    "Ultra_20x": "Ultra / 20x Tier (~€184/mo baseline)",
    "Pro_500_Appendix": "ChatGPT Pro 500 Appendix (~€460/mo baseline)",
}
CHANNEL_LABELS = {
    "web": "Web",
    "ios_app_store": "Apple App Store (iOS)",
}
DIM_LABELS = [
    ("billing_channels_and_markup", "1. Billing Channels & Markup Rules"),
    ("payment_methods_and_geo_validation", "2. Accepted Payment Methods & Geo-Validation"),
    ("account_and_region_locks", "3. Account & Region Locks"),
    ("vpn_geofencing_and_enforcement", "4. VPN, Geo-Fencing & Enforcement"),
    ("taxes_and_cross_border_fees", "5. Taxes & Cross-Border Fees"),
    ("family_sharing_and_multi_seat", "6. Family Sharing & Multi-Seat Rules"),
    ("cancellation_upgrades_and_proration", "7. Cancellation, Upgrades & Proration"),
]


def fmt_eur(val: Any) -> str:
    if val is None or val == "":
        return "—"
    return f"€{float(val):,.2f}"


def fmt_local(currency: str, price: Any) -> str:
    if price is None or price == "":
        return "—"
    p = float(price)
    if p >= 1000 and p.is_integer():
        return f"{currency} {int(p):,}"
    return f"{currency} {p:,.2f}"


def esc(s: Any) -> str:
    return str(s or "").replace("|", "\\|").replace("\n", " ").strip()


def build_global_comparison(summary: Dict[str, Any], rows: List[Dict[str, Any]], fx: Dict[str, Any]) -> str:
    eur_per_usd = fx["rates_per_usd"]["EUR"]
    lines: List[str] = []
    lines.append("# Global Consumer AI Subscription Pricing Comparison (EUR Only)")
    lines.append("")
    lines.append(f"> **Audit Date:** 2026-12-10 | **Channels Included:** Web & Apple App Store (iOS) only *(Google Play excluded)* | **Countries Covered:** {summary['total_unique_countries_in_dataset']} | **Normalized Records:** {summary['total_records']:,}")
    lines.append(">")
    lines.append(f"> **FX & Pricing Basis (Revolut Ultra Terms):** All converted prices are displayed strictly in **EUR (€)** assuming **Revolut Ultra** card payment (`0%` FX fee, `0%` weekend markup) using live mid-market FX rates fetched `{fx['fetched_at_utc']}` (`1 USD = €{eur_per_usd:.4f}`, `290` currencies via `open.er-api.com` cross-checked against ECB Frankfurter). **Important Note:** While Revolut Ultra removes fee markups, Revolut's live execution rate can still exhibit minor spreads (typically ~0.1–0.5% on minor currencies and wider on illiquid/exotic currencies such as `ARS`, `BOB`, `EGP`, `NGN`, `PKR`, `TRY`, or `UAH`) relative to interbank mid-market quotes. For **Bolivia (`BOB`)**, mid-market feeds reflect market rates (~12.10 BOB/USD) rather than the legacy official peg (6.91 BOB/USD); actual card settlement depends on Visa/Mastercard/Revolut settlement rails.")
    lines.append(">")
    lines.append("> **Interactive Dashboard:** Open [dashboard.html](dashboard.html) for live filters, sortable tables, interactive 1–6 user family-split calculator, Web vs. iOS arbitrage explorer, and full subscription modalities.")
    lines.append("")

    # 1. Best-Value Country Summary Matrix
    lines.append("## 1. Best-Value & Most Expensive Markets Summary Matrix")
    lines.append("")
    lines.append("Best official monthly channel (Web or Apple App Store iOS) per country, converted to **EUR/mo**:")
    lines.append("")
    lines.append("| Brand | Tier | Verified Markets (Localized) | Cheapest Market | Local Billed | Best EUR/mo | Channel | Tax Status | Most Expensive Market | Highest EUR/mo |")
    lines.append("| :--- | :--- | :---: | :--- | :--- | :---: | :--- | :--- | :--- | :---: |")
    for co in COMPANIES:
        tiers = CORE_TIERS + (["Pro_500_Appendix"] if co == "OpenAI" else [])
        for tier in tiers:
            rinfo = summary["rankings"][co][tier]
            bv = rinfo["best_value_country"]
            mx = rinfo["most_expensive_country"]
            if not bv or not mx:
                continue
            lines.append(
                f"| **{co}** | {tier} | {rinfo['verified_country_count']} ({rinfo['localized_country_count']}) "
                f"| {esc(bv['country_name'])} ({bv['iso2']}) | {fmt_local(bv['local_currency'], bv['local_price'])} "
                f"| **{fmt_eur(bv['eur_equivalent'])}** | {CHANNEL_LABELS.get(bv['channel'], bv['channel'])} | `{bv['tax_status']}` "
                f"| {esc(mx['country_name'])} ({mx['iso2']}) | {fmt_eur(mx['eur_equivalent'])} |"
            )
    lines.append("")

    # 2. Global Top 15 Cheapest & Top 5 Most Expensive per Brand & Tier
    lines.append("## 2. Global Top 15 Cheapest & Top 5 Most Expensive Markets by Brand and Tier")
    lines.append("")
    lines.append("*Note on tax comparability:* Rows marked `tax_exclusive` (such as Anthropic's €18 / €90 / €180 Eurozone web display prices or US/Canada pre-tax prices) incur local VAT/sales tax at checkout (e.g., 19–27% EU VAT), whereas `tax_inclusive` rows represent final out-the-door prices.")
    lines.append("")

    for co in COMPANIES:
        lines.append(f"### {co}")
        lines.append("")
        for tier in CORE_TIERS:
            rinfo = summary["rankings"][co][tier]
            lines.append(f"#### {co} — {TIER_LABELS[tier]}")
            lines.append("")
            lines.append("**Top 15 Cheapest Countries (Best Official Monthly Channel):**")
            lines.append("")
            if co == "Google":
                lines.append("| # | Country | Region | Channel | Local Billed | EUR / mo | 6-User Split (€/user) | Tax Status | Notes |")
                lines.append("| :-: | :--- | :--- | :--- | :--- | :-: | :-: | :--- | :--- |")
            else:
                lines.append("| # | Country | Region | Channel | Local Billed | EUR / mo | Tax Status | Notes |")
                lines.append("| :-: | :--- | :--- | :--- | :--- | :-: | :--- | :--- |")
            for idx, item in enumerate(rinfo["top_15_cheapest"], 1):
                note_short = esc(item["notes"])[:95] + ("…" if len(item["notes"]) > 95 else "")
                if co == "Google":
                    lines.append(
                        f"| {idx} | {esc(item['country_name'])} ({item['iso2']}) | {item['region']} "
                        f"| {CHANNEL_LABELS.get(item['channel'], item['channel'])} | {fmt_local(item['local_currency'], item['local_price'])} "
                        f"| **{fmt_eur(item['eur_equivalent'])}** | {fmt_eur(item['per_user_eur_6split'])} | `{item['tax_status']}` | {note_short} |"
                    )
                else:
                    lines.append(
                        f"| {idx} | {esc(item['country_name'])} ({item['iso2']}) | {item['region']} "
                        f"| {CHANNEL_LABELS.get(item['channel'], item['channel'])} | {fmt_local(item['local_currency'], item['local_price'])} "
                        f"| **{fmt_eur(item['eur_equivalent'])}** | `{item['tax_status']}` | {note_short} |"
                    )
            lines.append("")
            lines.append("**Top 5 Most Expensive Countries (Best Official Monthly Channel):**")
            lines.append("")
            lines.append("| # | Country | Region | Channel | Local Billed | EUR / mo | Tax Status |")
            lines.append("| :-: | :--- | :--- | :--- | :--- | :-: | :--- |")
            for idx, item in enumerate(rinfo["top_10_most_expensive"][:5], 1):
                lines.append(
                    f"| {idx} | {esc(item['country_name'])} ({item['iso2']}) | {item['region']} "
                    f"| {CHANNEL_LABELS.get(item['channel'], item['channel'])} | {fmt_local(item['local_currency'], item['local_price'])} "
                    f"| **{fmt_eur(item['eur_equivalent'])}** | `{item['tax_status']}` |"
                )
            lines.append("")

    # OpenAI Pro 500 Appendix
    p500 = summary["rankings"]["OpenAI"]["Pro_500_Appendix"]
    lines.append("### Appendix: OpenAI ChatGPT Pro 500")
    lines.append("")
    lines.append(f"Verified across **{p500['verified_country_count']}** countries ({p500['localized_country_count']} localized). Top 10 cheapest markets (best monthly channel, Web or iOS):")
    lines.append("")
    lines.append("| # | Country | Channel | Local Billed | EUR / mo | Tax Status |")
    lines.append("| :-: | :--- | :--- | :--- | :-: | :--- |")
    for idx, item in enumerate(p500["top_15_cheapest"][:10], 1):
        lines.append(
            f"| {idx} | {esc(item['country_name'])} ({item['iso2']}) | {CHANNEL_LABELS.get(item['channel'], item['channel'])} "
            f"| {fmt_local(item['local_currency'], item['local_price'])} | **{fmt_eur(item['eur_equivalent'])}** | `{item['tax_status']}` |"
        )
    lines.append("")

    # 3. Channel Arbitrage Report (Web vs. Apple App Store iOS only)
    arb = summary["channel_arbitrage_gt10"]
    arb_by_co = Counter(x["company"] for x in arb)
    web_cheaper = sum(1 for x in arb if x["cheapest_channel"] == "web")
    ios_cheaper = sum(1 for x in arb if x["cheapest_channel"] == "ios_app_store")

    lines.append("## 3. Channel Arbitrage Report (Web vs. Apple App Store iOS)")
    lines.append("")
    lines.append(f"Detected **{len(arb)}** country-brand-tier pairs where Web and Apple App Store (iOS) diverge by **>10%** (Google Play excluded):")
    lines.append(f"- **By Brand:** Anthropic (`{arb_by_co['Anthropic']}`), OpenAI (`{arb_by_co['OpenAI']}`), Google (`{arb_by_co['Google']}`)")
    lines.append(f"- **Direction:** Web cheaper in **{web_cheaper}** cases; Apple App Store (iOS) cheaper in **{ios_cheaper}** cases (typically where App Store uses lagged local FX tiers or excludes local digital tax markups while Web bills in USD or updated local rates).")
    lines.append("- **Structural Driver for Anthropic:** Anthropic passes Apple's ~30% IAP fee onto iOS users for Max and Ultra (e.g., €149.99 / €299.99 VAT-inclusive on Eurozone iOS vs. €90 / €180 ex-VAT on Web — creating ~35–40% real post-VAT savings and ~67% headline pre-VAT spreads on Web).")
    lines.append("")
    lines.append("### Top 25 Largest Web vs. iOS Arbitrage Gaps (>10%)")
    lines.append("")
    lines.append("| Country | Brand | Tier | Cycle | Cheaper Channel | Cheaper (Local / EUR) | Pricier Channel | Pricier (Local / EUR) | Spread % |")
    lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :-: |")
    for x in arb[:25]:
        lines.append(
            f"| {esc(x['country_name'])} ({x['iso2']}) | {x['company']} | {x['tier_group']} | {x['billing_cycle']} "
            f"| **{CHANNEL_LABELS.get(x['cheapest_channel'], x['cheapest_channel'])}** | {x['cheapest_local']} ({fmt_eur(x['cheapest_eur'])}) "
            f"| {CHANNEL_LABELS.get(x['priciest_channel'], x['priciest_channel'])} | {x['priciest_local']} ({fmt_eur(x['priciest_eur'])}) "
            f"| **+{x['gap_pct']:.1f}%** |"
        )
    lines.append("")

    # Also highlight top cases where iOS is cheaper than Web
    ios_wins = [x for x in arb if x["cheapest_channel"] == "ios_app_store"][:15]
    if ios_wins:
        lines.append("### Notable Markets Where Apple App Store (iOS) Beats Web by >10%")
        lines.append("")
        lines.append("| Country | Brand | Tier | iOS Price (Local / EUR) | Web Price (Local / EUR) | Web Premium vs. iOS |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :-: |")
        for x in ios_wins:
            lines.append(
                f"| {esc(x['country_name'])} ({x['iso2']}) | {x['company']} | {x['tier_group']} "
                f"| {x['cheapest_local']} ({fmt_eur(x['cheapest_eur'])}) | {x['priciest_local']} ({fmt_eur(x['priciest_eur'])}) | **+{x['gap_pct']:.1f}%** |"
            )
        lines.append("")

    # 4. 1-User vs. 6-User Household Economics
    lines.append("## 4. Household Economics: Google AI Family Split (1 / 2 / 4 / 6 Users) vs. Individual OpenAI & Anthropic")
    lines.append("")
    lines.append("Google AI Pro and Google AI Ultra (5x & 20x) natively support **Google Family Group sharing for up to 6 members** in the same country (including pooled 5 TB / 20 TB / 30 TB Google One storage and YouTube Premium Family on Ultra). Neither OpenAI nor Anthropic offers consumer family sharing—every household member requires a separate paid seat (or a Business/Team workspace).")
    lines.append("")
    benchmark_iso2s = ["US", "DE", "FR", "GB", "CH", "BR", "JP", "IN", "ID", "PH", "TR", "CA", "AU", "BO", "BD"]
    fsc_map = {(x["iso2"], x["tier_group"]): x for x in summary["family_split_comparisons"]}
    for tier in CORE_TIERS:
        lines.append(f"### {TIER_LABELS[tier]} — Benchmark Markets (EUR / user / month)")
        lines.append("")
        lines.append("| Country | Google 1-User | Google 2-Split | Google 4-Split | Google 6-Split | OpenAI (1-User) | Anthropic (1-User) | 6-User Household Monthly Savings vs. 6x OpenAI |")
        lines.append("| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |")
        for iso in benchmark_iso2s:
            row = fsc_map.get((iso, tier))
            if not row:
                continue
            oa = row.get("openai_1user_eur")
            an = row.get("anthropic_1user_eur")
            savings = f"**{fmt_eur(oa * 6 - row['google_1user_eur'])}/mo**" if oa is not None else "—"
            lines.append(
                f"| {esc(row['country_name'])} ({iso}) | {fmt_eur(row['google_1user_eur'])} | {fmt_eur(row['google_2user_eur'])} "
                f"| {fmt_eur(row['google_4user_eur'])} | **{fmt_eur(row['google_6user_eur'])}** "
                f"| {fmt_eur(oa)} | {fmt_eur(an)} | {savings} |"
            )
        lines.append("")

    # 5. Best-Value Brand per Country (All Verified Markets)
    lines.append("## 5. Best-Value Brand per Country Across All Verified Markets")
    lines.append("")
    lines.append("Summary of the lowest monthly EUR price (best official Web/iOS channel) per country across all 219 verified markets. *(Google wins 6-user household economics in 100% of countries where Google AI plans are available.)*")
    lines.append("")
    lines.append("| Country | Region | Pro Best (1-User) | Pro Google / OpenAI / Anthropic (€/mo) | Max 5x Best (1-User) | Max 5x G / O / A (€/mo) | Ultra 20x Best (1-User) | Ultra 20x G / O / A (€/mo) |")
    lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    for c in sorted(summary["best_brand_per_country"], key=lambda x: (x["region"], x["country_name"])):
        def fmt_tier_cells(t: str):
            ti = c["tiers"].get(t)
            if not ti:
                return "—", "—"
            p = ti["prices"]
            triple = " / ".join(fmt_eur(p[co]["eur"]) if co in p else "—" for co in COMPANIES)
            return f"**{ti['best_1user_brand']}** ({fmt_eur(ti['best_1user_eur'])})", triple

        p_best, p_tri = fmt_tier_cells("Pro")
        m_best, m_tri = fmt_tier_cells("Max_5x")
        u_best, u_tri = fmt_tier_cells("Ultra_20x")
        lines.append(f"| {esc(c['country_name'])} ({c['iso2']}) | {c['region']} | {p_best} | {p_tri} | {m_best} | {m_tri} | {u_best} | {u_tri} |")

    lines.append("")
    return "\n".join(lines)


def build_subscription_modalities(modalities: Dict[str, Dict[str, Any]], fx: Dict[str, Any]) -> str:
    eur_per_usd = fx["rates_per_usd"]["EUR"]
    lines: List[str] = []
    lines.append("# Consumer AI Subscription Modalities & Operational Requirements (2026)")
    lines.append("")
    lines.append(f"> **Audit Date:** 2026-12-10 | **Providers Covered:** Google (Gemini / Google One), OpenAI (ChatGPT), Anthropic (Claude)")
    lines.append(f"> **FX & Scope Note:** Pricing examples are shown in **EUR** under **Revolut Ultra** terms (`0%` FX fee, `0%` weekend markup, mid-market proxy `1 USD = €{eur_per_usd:.4f}`; minor Revolut spreads may apply on exotic currencies). While Google's web billing infrastructure shares Google Play/Google Payments rails under the hood, channel-comparison scope focuses on **Web vs. Apple App Store (iOS)** per project configuration.")
    lines.append("")

    # Side-by-side comparison matrix
    lines.append("## 1. Side-by-Side Friction & Requirements Comparison")
    lines.append("")
    lines.append("| Dimension | Google (Gemini / Google One) | OpenAI (ChatGPT) | Anthropic (Claude) |")
    lines.append("| :--- | :--- | :--- | :--- |")
    for dim_key, dim_title in DIM_LABELS:
        row_cells = []
        for slug in ["google", "openai", "anthropic"]:
            dim = modalities[slug]["dimensions"][dim_key]
            rating = dim.get("friction_rating", "Medium")
            summ = esc(dim.get("summary", ""))
            # Keep concise first sentence for side-by-side matrix
            first_sent = summ.split(". ")[0] + ("." if not summ.split(". ")[0].endswith(".") else "")
            row_cells.append(f"**[{rating}]** {first_sent}")
        lines.append(f"| **{dim_title}** | {row_cells[0]} | {row_cells[1]} | {row_cells[2]} |")
    lines.append("")

    # Quick operational matrix
    lines.append("### Operational Quick-Reference Matrix")
    lines.append("")
    lines.append("| Attribute | Google | OpenAI | Anthropic |")
    lines.append("| :--- | :--- | :--- | :--- |")
    quick_rows = [
        ("Supported Countries", "169 (152 full-tier, 9 partial, 8 Plus-only)", "208 unified allowlist", "185 enumerated (+28 parent territories = 213)"),
        ("Web Payment Processor", "Google Payments / Google Play SKU billing", "Stripe (OpenAI Ireland / OpenAI LLC)", "Stripe (Anthropic Ireland / Anthropic PBC)"),
        ("Annual Consumer Billing", "Yes on Plus & Pro (~16.7% off); Monthly-only on Ultra 5x/20x", "No (all consumer plans strictly monthly)", "Yes on Claude Pro (~15% off); Monthly-only on Max & Ultra"),
        ("Apple App Store (iOS) Markup", "Parity in ~78% of pairs; +10–25% in select markets or USD/EUR fallback", "Near-parity in US/EU/UK/BR/JP; +10–25% in select EM markets", "0% on Pro monthly (US); ~+25–30% IAP markup on Max & Ultra"),
        ("Local Web Payment Rails", "Cards, PayPal, carrier billing, UPI, PIX, local wallets (country-locked)", "Cards, Apple Pay, Link, PIX (BR), UPI (IN), GoPay (ID), SEPA/local", "Credit & debit cards only on Web (no PayPal/PIX/UPI/SEPA)"),
        ("Region Switch Cooldown", "12-month hard lock on Google Play/Payments country", "No formal cooldown; dynamic IP + billing address + card BIN checks", "Strict supported-region + SMS phone verification gate"),
        ("VPN & Arbitrage Posture", "Very High enforcement (KYC verification, gift card locks, declines)", "Very High enforcement (Cloudflare/VPN blocks, Stripe Radar declines)", "Very High enforcement (continuous IP checks, account bans)"),
        ("Native Family Sharing", "Yes — up to 6 same-country members (storage + YT Premium Family on Ultra)", "None (use ChatGPT Business, 2+ seats)", "None (use Claude Team, 2–150 seats)"),
        ("Bundled Ecosystem Perks", "5–30 TB Cloud Storage, Flow credits, YouTube Premium Family (Ultra)", "Matching monthly API credits on Pro 100/200/500 (Web/eligible)", "Claude Code, Chrome/M365 integrations, bundled usage/API credits"),
    ]
    for label, g, o, a in quick_rows:
        lines.append(f"| **{label}** | {g} | {o} | {a} |")
    lines.append("")

    # Company-by-company deep dives
    for company_title, slug in [("Google (Gemini / Google One)", "google"), ("OpenAI (ChatGPT)", "openai"), ("Anthropic (Claude)", "anthropic")]:
        mod = modalities[slug]
        lines.append(f"## 2.{['google','openai','anthropic'].index(slug)+1} {company_title}")
        lines.append("")
        for dim_key, dim_title in DIM_LABELS:
            dim = mod["dimensions"][dim_key]
            lines.append(f"### {dim_title} — Friction: `{dim.get('friction_rating', 'N/A')}`")
            lines.append("")
            lines.append(dim.get("summary", ""))
            lines.append("")
            for bullet in dim.get("details", []):
                lines.append(f"- {bullet}")
            srcs = dim.get("source_urls", [])
            if srcs:
                src_links = ", ".join(f"[{i+1}]({u})" for i, u in enumerate(srcs[:8]))
                lines.append(f"- **Primary Sources:** {src_links}")
            lines.append("")

    return "\n".join(lines)


def build_audit_log(summary: Dict[str, Any], fx: Dict[str, Any], countries_manifest: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append("# Global AI Pricing Audit Log & Methodology Provenance")
    lines.append("")
    lines.append(f"- **Execution Timestamp (UTC):** `{summary['generated_at_utc']}`")
    lines.append(f"- **FX Snapshot Timestamp (UTC):** `{fx['fetched_at_utc']}`")
    lines.append(f"- **Included Channels:** `web`, `ios_app_store` *(Google Play `google_play` explicitly excluded: `{summary['excluded_google_play_records']}` raw records filtered out)*")
    lines.append(f"- **FX Presentation Basis:** EUR only in reports & HTML dashboard under **Revolut Ultra** terms (`0%` FX fee, `0%` weekend markup, mid-market proxy; note minor Revolut execution spreads on illiquid/exotic currencies).")
    lines.append(f"- **Phase 5 Second-Source Re-Verification:** Skipped per user instruction (`2026-12-10`). All automated Phase 3 sanity flags are preserved transparently below.")
    lines.append("")

    # FX Sources
    lines.append("## 1. Live Mid-Market FX Provenance")
    lines.append("")
    ecb = fx.get("ecb_cross_check", {})
    lines.append(f"- **Primary Feed:** `{fx['primary_source_url']}` (Provider update: `{fx.get('primary_provider_update_utc')}`)")
    lines.append(f"- **ECB Cross-Check:** `{ecb.get('source_url')}` (ECB date: `{ecb.get('ecb_date')}`, `EUR/USD` primary `{ecb.get('eur_per_usd_primary')}` vs. ECB `{ecb.get('eur_per_usd_ecb')}`, difference `{ecb.get('eur_diff_pct')}%`)")
    lines.append(f"- **Fallback Feed:** `{fx.get('fallback_source_url')}` (`{fx.get('fallback_currencies_added_count')}` additional minor currencies supplemented; total `{fx.get('currency_count')}` currencies, `0` missing currencies)")
    lines.append("")
    lines.append("### Selected Benchmark FX Rates (Units per 1 EUR & Units per 1 USD)")
    lines.append("")
    eur_per_usd = fx["rates_per_usd"]["EUR"]
    lines.append("| Currency | Units per 1 EUR | Spread / Settlement Note |")
    lines.append("| :--- | :-: | :--- |")
    sample_ccys = [
        ("USD", "Major liquid currency — tight Revolut Ultra spread"),
        ("GBP", "Major liquid currency — tight Revolut Ultra spread"),
        ("CHF", "Major liquid currency — tight Revolut Ultra spread"),
        ("JPY", "Major liquid currency — tight Revolut Ultra spread"),
        ("CAD", "Major liquid currency — tight Revolut Ultra spread"),
        ("AUD", "Major liquid currency — tight Revolut Ultra spread"),
        ("BRL", "Emerging market — minor Revolut spread possible; IOF applies on Brazilian cards"),
        ("INR", "Emerging market — minor Revolut spread possible"),
        ("IDR", "Emerging market — minor Revolut spread possible"),
        ("PHP", "Emerging market — minor Revolut spread possible"),
        ("TRY", "High-volatility exotic — wider Revolut spread possible"),
        ("EGP", "Exotic/managed currency — wider Revolut spread possible"),
        ("PKR", "Exotic/illiquid currency — wider Revolut spread possible"),
        ("NGN", "Exotic/illiquid currency — wider Revolut spread possible"),
        ("ARS", "Exotic/capital-controlled — official vs. card MEP/turista rate spread"),
        ("BOB", "CRITICAL CAVEAT: Mid-market feed (~12.10 BOB/USD) vs. legacy official peg (6.91 BOB/USD)"),
    ]
    for code, note in sample_ccys:
        rate_usd = fx["rates_per_usd"].get(code)
        if rate_usd:
            per_eur = rate_usd / eur_per_usd
            lines.append(f"| `{code}` | `{per_eur:,.4f}` | {note} |")
    lines.append("")

    # Coverage metrics
    lines.append("## 2. Coverage Counts by Provider (Web + iOS App Store Only)")
    lines.append("")
    lines.append("### Normalized Records by Availability Status")
    lines.append("")
    lines.append("| Provider | VERIFIED | UNVERIFIED | NOT_AVAILABLE | ENTRY_TIER_ONLY | Total Records |")
    lines.append("| :--- | :-: | :-: | :-: | :-: | :-: |")
    for co in COMPANIES:
        cdict = summary["coverage_by_company_records"].get(co, {})
        v = cdict.get("VERIFIED", 0)
        u = cdict.get("UNVERIFIED", 0)
        na = cdict.get("NOT_AVAILABLE", 0)
        et = cdict.get("ENTRY_TIER_ONLY", 0)
        lines.append(f"| **{co}** | {v:,} | {u:,} | {na:,} | {et:,} | **{v+u+na+et:,}** |")
    lines.append("")

    lines.append("### Unique Countries Covered (Core Tiers, Monthly Web/iOS Best Channel)")
    lines.append("")
    lines.append("| Provider | Pro Verified (Localized) | Max 5x Verified (Localized) | Ultra 20x Verified (Localized) |")
    lines.append("| :--- | :-: | :-: | :-: |")
    for co in COMPANIES:
        r = summary["rankings"][co]
        lines.append(
            f"| **{co}** | {r['Pro']['verified_country_count']} ({r['Pro']['localized_country_count']}) "
            f"| {r['Max_5x']['verified_country_count']} ({r['Max_5x']['localized_country_count']}) "
            f"| {r['Ultra_20x']['verified_country_count']} ({r['Ultra_20x']['localized_country_count']}) |"
        )
    lines.append("")

    # Automated sanity flags
    sc = summary["sanity_checks"]
    lines.append("## 3. Automated Sanity Checks & Flagged Anomalies")
    lines.append("")
    lines.append(f"- **Entries deviating >40% from US baseline:** `{sc['deviation_gt40_count']}`")
    lines.append(f"- **Tier ratio flags (`Ultra 20x < 2x Max 5x` or `Max <= Pro`):** `{sc['tier_inversion_count']}`")
    lines.append(f"- **Web vs. iOS Channel Arbitrage >10%:** `{len(summary['channel_arbitrage_gt10'])}`")
    lines.append("")
    lines.append("### Key Analytical Explanations for Flagged Clusters")
    lines.append("")
    lines.append("1. **Anthropic iOS App Store +40% to +77% Flags (127 of 137 >40% deviations):** Anthropic passes Apple's ~30% IAP fee onto iOS users for Claude Max and Claude Ultra, and App Store prices are VAT-inclusive (e.g., €149.99 / €299.99 in Eurozone vs. €90 / €180 ex-VAT on Web). These flags represent genuine structural App Store markups + VAT compounding rather than scraping bugs.")
    lines.append("2. **Bolivia Google AI (`BOB 139.99` / `BOB 1,399.99`, -42% vs. US):** Google prices Bolivia near the official pegged rate (`~6.91 BOB/USD`), whereas open mid-market FX feeds reflect market stress (~`12.10 BOB/USD`). Realized EUR cost via Revolut Ultra depends on whether card settlement clears at the official central bank rate or market FX.")
    lines.append("3. **OpenAI Pro 100 vs. Pro 200 Ratios < 2.0x (Japan, India, Philippines, Indonesia, Pakistan, Vietnam, South Korea, etc.):** OpenAI launched ChatGPT Pro 200 earlier at older FX brackets (e.g., `JPY 30,000`, `INR 19,900`, `PHP 9,990`) and subsequently introduced Pro 100 in 2026 at updated/stronger-dollar FX tiers (`JPY 16,800`, `INR 10,699`, `PHP 6,490`), producing genuine ratios between `1.54x` and `1.94x`.")
    lines.append("4. **South Asia Google AI Ultra 5x (Bangladesh `BDT 8,100`, Sri Lanka `LKR 22,875`, India `INR 6,500`, Pakistan `PKR 21,999`):** Note that Phase 5 second-source verification was skipped per user instruction; confirm at checkout whether Google displays an introductory promotional discount (e.g., 3-month promo) vs. ongoing standard renewal pricing in South Asian markets.")
    lines.append("5. **Colombia OpenAI (`COP 99,900` / `COP 999,900`, +42.8%) & Kenya Google (`KES 3,700` / `KES 37,000`, +42.3%):** Reflect local FX appreciation since static local SKU prices were set plus local VAT inclusion (19% Colombia IVA / 16% Kenya VAT).")
    lines.append("")

    lines.append("### Sample Flagged >40% Deviations (Extreme Low & Extreme High)")
    lines.append("")
    lines.append("| Country | Brand | Tier | Channel | Local Billed | EUR / mo | Deviation vs. US Baseline |")
    lines.append("| :--- | :--- | :--- | :--- | :--- | :-: | :-: |")
    devs = sc["deviations_gt40"]
    sample_devs = devs[:10] + devs[-10:] if len(devs) > 20 else devs
    for d in sample_devs:
        lines.append(
            f"| {esc(d['country_name'])} ({d['iso2']}) | {d['company']} | {d['tier_group']} "
            f"| {CHANNEL_LABELS.get(d['channel'], d['channel'])} | {fmt_local(d['local_currency'], d['local_price'])} "
            f"| {fmt_eur(d['eur_equivalent'])} | **{d['deviation_pct']:+.1f}%** |"
        )
    lines.append("")

    lines.append("## 4. Remaining Data Gaps & Limitations")
    lines.append("")
    lines.append("- **Unverified Entries:** Where no authoritative public source confirmed an exact localized Web or iOS App Store price (principally OpenAI Pro 100/200/500 in a subset of newly localized markets, totaling `150` OpenAI, `27` Google, and `4` Anthropic rows), values remain strictly `UNVERIFIED` with zero interpolation.")
    lines.append("- **Pre-Tax vs. Tax-Inclusive Checkout Variance:** US (`varies_by_state`), Canada (`tax_exclusive`), and Anthropic Eurozone Web (`€18 / €90 / €180`, `tax_exclusive`) add local sales tax / VAT at checkout. Always factor local VAT (e.g., 19–27% in the EU) when comparing pre-VAT Web rows against `tax_inclusive` localized markets.")
    lines.append("- **Loaded Source Files:** " + ", ".join(f"`{fn}`" for fn in summary["loaded_source_files"]))
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    summary = json.load(open(DATA_DIR / "analysis_summary.json", encoding="utf-8"))
    rows = json.load(open(DATA_DIR / "global_ai_pricing.json", encoding="utf-8"))
    fx = json.load(open(DATA_DIR / "fx_rates.json", encoding="utf-8"))
    countries = json.load(open(DATA_DIR / "countries.json", encoding="utf-8"))
    modalities = {
        slug: json.load(open(RAW_DIR / f"modalities_{slug}.json", encoding="utf-8"))
        for slug in ["google", "openai", "anthropic"]
    }

    (REPORTS_DIR / "global_comparison.md").write_text(build_global_comparison(summary, rows, fx), encoding="utf-8")
    (REPORTS_DIR / "subscription_modalities.md").write_text(build_subscription_modalities(modalities, fx), encoding="utf-8")
    (REPORTS_DIR / "audit_log.md").write_text(build_audit_log(summary, fx, countries), encoding="utf-8")

    print("Generated Markdown reports successfully:")
    for fn in ["global_comparison.md", "subscription_modalities.md", "audit_log.md"]:
        p = REPORTS_DIR / fn
        print(f"  - {p} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
