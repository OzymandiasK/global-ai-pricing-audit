#!/usr/bin/env python3
"""
Build the self-contained interactive EUR-only HTML dashboard (`reports/dashboard.html`).

Features:
  - EUR-only pricing display (zero USD columns in UI), Revolut Ultra FX terms & exotic-spread note
  - Web & Apple App Store (iOS) only (Google Play excluded)
  - 7 interactive tabs:
      1. Overview & Rankings (Top 15 Cheapest / Top 10 Most Expensive, Best-Value Matrix, bar charts)
      2. Country Explorer (Best-Value Brand per Country Matrix + Full Sortable/Filterable Database + CSV Export)
      3. Interactive Family-Split Calculator (1–6 users slider, country/tier picker, global household table)
      4. Channel Arbitrage Explorer (Web vs. Apple App Store iOS gaps >10%, direction & spread filters)
      5. Subscription Modalities (7-dimension side-by-side matrix + interactive deep-dive explorer with sources)
      6. Audit & FX Methodology (FX provenance, Revolut Ultra notes, coverage breakdown, sanity flags)
      7. Stack & Combo Lab (Multi-stack side-by-side builder, geo-arbitrage combos, perks & synergy aggregator)
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from tab_stack_builder import TAB_STACK_CSS, TAB_STACK_HTML, TAB_STACK_JS  # noqa: E402

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
REPORTS_DIR = PROJECT_DIR / "reports"
OUT_HTML = REPORTS_DIR / "dashboard.html"


def build_embedded_payload() -> Dict[str, Any]:
    summary = json.load(open(DATA_DIR / "analysis_summary.json", encoding="utf-8"))
    rows = json.load(open(DATA_DIR / "global_ai_pricing.json", encoding="utf-8"))
    fx = json.load(open(DATA_DIR / "fx_rates.json", encoding="utf-8"))
    modalities = {
        slug: json.load(open(RAW_DIR / f"modalities_{slug}.json", encoding="utf-8"))
        for slug in ["google", "openai", "anthropic"]
    }
    perks = json.load(open(DATA_DIR / "plan_perks.json", encoding="utf-8"))

    # Build sanity flag lookup for subtle row badges (computed from Phase 3 automated checks)
    dev_map = {}
    for d in summary["sanity_checks"]["deviations_gt40"]:
        key = f"{d['iso2']}|{d['company']}|{d['tier_group']}|{d['channel']}|{d['billing_cycle']}"
        dev_map[key] = d["deviation_pct"]

    inv_set = set()
    for inv in summary["sanity_checks"]["tier_inversions"]:
        for tg in ("Max_5x", "Ultra_20x"):
            inv_set.add(f"{inv['iso2']}|{inv['company']}|{tg}|{inv['channel']}|{inv['billing_cycle']}")

    # Compact EUR-only record list (explicitly omitting usd_equivalent!)
    compact_records: List[Dict[str, Any]] = []
    for r in rows:
        k = f"{r['iso2']}|{r['company']}|{r['tier_group']}|{r['channel']}|{r['billing_cycle']}"
        flags = []
        if k in dev_map:
            flags.append(f"dev:{dev_map[k]:+.0f}%")
        if k in inv_set:
            flags.append("tier_ratio<2x")
        compact_records.append({
            "c": r["country_name"],
            "i": r["iso2"],
            "r": r["region"],
            "co": r["company"],
            "t": r["tier_group"],
            "p": r["plan_name"],
            "ch": r["channel"],
            "cy": r["billing_cycle"],
            "cur": r["local_currency"],
            "lp": r["local_price"],
            "tx": r["tax_status"],
            "eur": r["eur_equivalent"],
            "s6": r["per_user_eur_6split"],
            "st": r["availability_status"],
            "u": r["source_url"],
            "n": r["notes"],
            "fl": flags,
        })

    # Compact arbitrage rows (EUR-only, Web vs iOS)
    arb_rows = []
    for x in summary["channel_arbitrage_gt10"]:
        web_ch = next((c for c in x["all_channels"] if c["channel"] == "web"), None)
        ios_ch = next((c for c in x["all_channels"] if c["channel"] == "ios_app_store"), None)
        if not web_ch or not ios_ch:
            continue
        # Look up tax status from records
        web_rec = next((r for r in rows if r["iso2"] == x["iso2"] and r["company"] == x["company"] and r["tier_group"] == x["tier_group"] and r["billing_cycle"] == x["billing_cycle"] and r["channel"] == "web"), {})
        ios_rec = next((r for r in rows if r["iso2"] == x["iso2"] and r["company"] == x["company"] and r["tier_group"] == x["tier_group"] and r["billing_cycle"] == x["billing_cycle"] and r["channel"] == "ios_app_store"), {})
        arb_rows.append({
            "country": x["country_name"],
            "iso2": x["iso2"],
            "region": x["region"],
            "company": x["company"],
            "tier": x["tier_group"],
            "cycle": x["billing_cycle"],
            "web_local": f"{web_ch['local_currency']} {web_ch['local_price']}",
            "web_eur": web_ch["eur_equivalent"],
            "web_tax": web_rec.get("tax_status", "unknown"),
            "ios_local": f"{ios_ch['local_currency']} {ios_ch['local_price']}",
            "ios_eur": ios_ch["eur_equivalent"],
            "ios_tax": ios_rec.get("tax_status", "unknown"),
            "cheaper": x["cheapest_channel"],
            "diff_eur": round(abs(web_ch["eur_equivalent"] - ios_ch["eur_equivalent"]), 2),
            "gap_pct": x["gap_pct"],
        })

    # Compact best-brand-per-country (EUR-only)
    best_per_country = []
    for c in summary["best_brand_per_country"]:
        tiers_clean = {}
        for tg, ti in c["tiers"].items():
            tiers_clean[tg] = {
                "prices": {
                    co: {
                        "eur": pv["eur"],
                        "local": pv["local"],
                        "channel": pv["channel"],
                        "tax": pv["tax_status"],
                    }
                    for co, pv in ti["prices"].items()
                },
                "w1": ti["best_1user_brand"],
                "w1_eur": ti["best_1user_eur"],
                "w6": ti["best_6split_brand"],
                "w6_eur": ti["best_6split_eur_per_user"],
            }
        best_per_country.append({
            "country": c["country_name"],
            "iso2": c["iso2"],
            "region": c["region"],
            "tiers": tiers_clean,
        })

    # Compact benchmark FX table (units per 1 EUR)
    eur_per_usd = float(fx["rates_per_usd"]["EUR"])
    fx_benchmarks = []
    for code, note in [
        ("USD", "Major liquid currency — tight Revolut Ultra spread"),
        ("GBP", "Major liquid currency — tight Revolut Ultra spread"),
        ("CHF", "Major liquid currency — tight Revolut Ultra spread"),
        ("JPY", "Major liquid currency — tight Revolut Ultra spread"),
        ("CAD", "Major liquid currency — tight Revolut Ultra spread"),
        ("AUD", "Major liquid currency — tight Revolut Ultra spread"),
        ("BRL", "Emerging market — minor Revolut spread possible; IOF on local cards"),
        ("INR", "Emerging market — minor Revolut spread possible"),
        ("IDR", "Emerging market — minor Revolut spread possible"),
        ("PHP", "Emerging market — minor Revolut spread possible"),
        ("TRY", "High-volatility exotic — wider Revolut spread possible"),
        ("EGP", "Managed/exotic currency — wider Revolut spread possible"),
        ("PKR", "Exotic/illiquid currency — wider Revolut spread possible"),
        ("NGN", "Exotic/illiquid currency — wider Revolut spread possible"),
        ("ARS", "Capital-controlled — official vs. card settlement spread"),
        ("BOB", "Caveat: mid-market feed (~12.10 BOB/USD) vs. legacy official peg (6.91)"),
    ]:
        ru = fx["rates_per_usd"].get(code)
        if ru:
            fx_benchmarks.append({"code": code, "per_eur": round(ru / eur_per_usd, 4), "note": note})

    # Compact sanity flags (EUR-only display)
    sanity_devs = [
        {
            "country": d["country_name"],
            "iso2": d["iso2"],
            "company": d["company"],
            "tier": d["tier_group"],
            "channel": d["channel"],
            "cycle": d["billing_cycle"],
            "local": f"{d['local_currency']} {d['local_price']}",
            "eur": d["eur_equivalent"],
            "dev_pct": d["deviation_pct"],
            "notes": d["notes"],
        }
        for d in summary["sanity_checks"]["deviations_gt40"]
    ]
    sanity_invs = [
        {
            "country": inv["country_name"],
            "iso2": inv["iso2"],
            "company": inv["company"],
            "channel": inv["channel"],
            "cycle": inv["billing_cycle"],
            "type": inv["anomaly_type"],
            "max_local": inv.get("max_local", ""),
            "ultra_local": inv.get("ultra_local", ""),
            "ratio": inv.get("ratio"),
        }
        for inv in summary["sanity_checks"]["tier_inversions"]
    ]

    return {
        "meta": {
            "generated_at": summary["generated_at_utc"],
            "fx_timestamp": fx["fetched_at_utc"],
            "fx_primary_source": fx["primary_source_url"],
            "fx_ecb_check": fx.get("ecb_cross_check", {}),
            "fx_currency_count": fx["currency_count"],
            "eur_per_usd": round(eur_per_usd, 6),
            "total_countries": summary["total_unique_countries_in_dataset"],
            "total_records": summary["total_records"],
            "excluded_google_play": summary["excluded_google_play_records"],
            "coverage_records": summary["coverage_by_company_records"],
        },
        "records": compact_records,
        "best_per_country": best_per_country,
        "arbitrage": arb_rows,
        "modalities": modalities,
        "perks": perks,
        "fx_benchmarks": fx_benchmarks,
        "sanity": {
            "deviations": sanity_devs,
            "inversions": sanity_invs,
        },
    }


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Global AI Subscription Pricing Audit (EUR · 2026)</title>
<style>
  :root {
    --bg: #f6f8fb;
    --surface: #ffffff;
    --surface-2: #f1f5f9;
    --border: #e2e8f0;
    --text: #0f172a;
    --text-muted: #475569;
    --text-subtle: #64748b;
    --accent: #2563eb;
    --accent-soft: #eff6ff;
    --google: #2563eb;
    --google-soft: #dbeafe;
    --openai: #059669;
    --openai-soft: #d1fae5;
    --anthropic: #d97706;
    --anthropic-soft: #fef3c7;
    --danger: #dc2626;
    --danger-soft: #fee2e2;
    --warn: #b45309;
    --warn-soft: #fef3c7;
    --ok: #15803d;
    --ok-soft: #dcfce7;
    --shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
    --radius: 12px;
  }
  [data-theme="dark"] {
    --bg: #0b1120;
    --surface: #111827;
    --surface-2: #1e293b;
    --border: #263246;
    --text: #f1f5f9;
    --text-muted: #cbd5e1;
    --text-subtle: #94a3b8;
    --accent: #60a5fa;
    --accent-soft: #172554;
    --google: #60a5fa;
    --google-soft: #1e3a5f;
    --openai: #34d399;
    --openai-soft: #064e3b;
    --anthropic: #fbbf24;
    --anthropic-soft: #451a03;
    --danger: #f87171;
    --danger-soft: #450a0a;
    --warn: #fbbf24;
    --warn-soft: #451a03;
    --ok: #4ade80;
    --ok-soft: #052e16;
    --shadow: 0 2px 6px rgba(0, 0, 0, 0.35);
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
  }
  .num { font-variant-numeric: tabular-nums; }
  header {
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    position: sticky;
    top: 0;
    z-index: 40;
    box-shadow: var(--shadow);
  }
  .header-inner {
    max-width: 1440px;
    margin: 0 auto;
    padding: 14px 20px 0;
  }
  .top-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 12px;
  }
  .brand-title {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .logo-badge {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: linear-gradient(135deg, #2563eb, #059669 60%, #d97706);
    color: #fff;
    font-weight: 800;
    font-size: 16px;
    display: grid;
    place-items: center;
    flex-shrink: 0;
  }
  h1 {
    font-size: 19px;
    margin: 0;
    letter-spacing: -0.02em;
  }
  .subtitle {
    font-size: 12.5px;
    color: var(--text-subtle);
    margin: 2px 0 0;
  }
  .header-pills {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }
  .pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    font-weight: 600;
    padding: 5px 10px;
    border-radius: 999px;
    background: var(--surface-2);
    color: var(--text-muted);
    border: 1px solid var(--border);
  }
  .pill-accent {
    background: var(--accent-soft);
    color: var(--accent);
    border-color: transparent;
  }
  .theme-btn {
    cursor: pointer;
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text);
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 12px;
    font-weight: 600;
  }
  .tabs {
    display: flex;
    gap: 4px;
    overflow-x: auto;
    scrollbar-width: none;
  }
  .tabs::-webkit-scrollbar { display: none; }
  .tab-btn {
    border: none;
    background: transparent;
    color: var(--text-subtle);
    font-size: 13.5px;
    font-weight: 600;
    padding: 10px 14px;
    cursor: pointer;
    border-bottom: 2.5px solid transparent;
    white-space: nowrap;
    transition: color 0.15s, border-color 0.15s;
  }
  .tab-btn:hover { color: var(--text); }
  .tab-btn.active {
    color: var(--accent);
    border-bottom-color: var(--accent);
  }
  main {
    max-width: 1440px;
    margin: 0 auto;
    padding: 20px;
  }
  .fx-banner {
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 4px solid var(--accent);
    border-radius: var(--radius);
    padding: 12px 16px;
    margin-bottom: 18px;
    font-size: 12.8px;
    color: var(--text-muted);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    box-shadow: var(--shadow);
  }
  .fx-banner strong { color: var(--text); }
  .panel { display: none; }
  .panel.active { display: block; }
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 14px;
    margin-bottom: 18px;
  }
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 18px;
    box-shadow: var(--shadow);
  }
  .card-title {
    font-size: 15px;
    font-weight: 700;
    margin: 0 0 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .kpi-label { font-size: 12px; font-weight: 600; color: var(--text-subtle); text-transform: uppercase; letter-spacing: 0.04em; }
  .kpi-val { font-size: 26px; font-weight: 800; margin: 4px 0 2px; letter-spacing: -0.02em; }
  .kpi-sub { font-size: 12px; color: var(--text-subtle); }
  .controls {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
    margin-bottom: 16px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 12px 14px;
    box-shadow: var(--shadow);
  }
  .control-group {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
  }
  .control-label {
    font-size: 11.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--text-subtle);
    margin-right: 2px;
  }
  .seg-btn {
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text-muted);
    font-size: 12.5px;
    font-weight: 600;
    padding: 6px 11px;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.12s;
  }
  .seg-btn:hover { border-color: var(--accent); color: var(--text); }
  .seg-btn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  .seg-btn.active.co-Google { background: var(--google); border-color: var(--google); }
  .seg-btn.active.co-OpenAI { background: var(--openai); border-color: var(--openai); }
  .seg-btn.active.co-Anthropic { background: var(--anthropic); border-color: var(--anthropic); }
  select, input[type="text"], input[type="search"] {
    background: var(--surface-2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 13px;
    outline: none;
  }
  select:focus, input:focus { border-color: var(--accent); }
  .grid-2 {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(520px, 1fr));
    gap: 16px;
    margin-bottom: 18px;
  }
  .grid-3 {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 14px;
    margin-bottom: 18px;
  }
  .table-wrap {
    overflow-x: auto;
    border: 1px solid var(--border);
    border-radius: 10px;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
  }
  thead th {
    background: var(--surface-2);
    color: var(--text-subtle);
    font-size: 11.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    padding: 9px 10px;
    text-align: left;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
    user-select: none;
  }
  thead th.sortable { cursor: pointer; }
  thead th.sortable:hover { color: var(--accent); }
  thead th.sort-asc::after { content: " ▲"; font-size: 10px; color: var(--accent); }
  thead th.sort-desc::after { content: " ▼"; font-size: 10px; color: var(--accent); }
  tbody td {
    padding: 8px 10px;
    border-bottom: 1px solid var(--border);
    vertical-align: middle;
  }
  tbody tr:last-child td { border-bottom: none; }
  tbody tr:hover { background: var(--surface-2); }
  .badge {
    display: inline-block;
    font-size: 11px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    white-space: nowrap;
  }
  .b-Google { background: var(--google-soft); color: var(--google); }
  .b-OpenAI { background: var(--openai-soft); color: var(--openai); }
  .b-Anthropic { background: var(--anthropic-soft); color: var(--anthropic); }
  .b-web { background: var(--surface-2); color: var(--text-muted); border: 1px solid var(--border); }
  .b-ios { background: #ede9fe; color: #6d28d9; }
  [data-theme="dark"] .b-ios { background: #2e1065; color: #c4b5fd; }
  .b-inc { background: var(--ok-soft); color: var(--ok); }
  .b-exc { background: var(--warn-soft); color: var(--warn); }
  .b-unk { background: var(--surface-2); color: var(--text-subtle); }
  .b-flag { background: var(--danger-soft); color: var(--danger); cursor: help; margin-left: 4px; }
  .b-Low { background: var(--ok-soft); color: var(--ok); }
  .b-Medium { background: var(--accent-soft); color: var(--accent); }
  .b-High { background: var(--warn-soft); color: var(--warn); }
  .b-VeryHigh { background: var(--danger-soft); color: var(--danger); }
  .bar-cell {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 130px;
  }
  .bar-track {
    flex: 1;
    height: 7px;
    background: var(--surface-2);
    border-radius: 99px;
    overflow: hidden;
  }
  .bar-fill {
    height: 100%;
    border-radius: 99px;
  }
  .btn {
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text);
    padding: 6px 12px;
    border-radius: 8px;
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
  }
  .btn:hover { border-color: var(--accent); color: var(--accent); }
  .btn-primary { background: var(--accent); color: #fff; border-color: var(--accent); }
  .btn-primary:hover { opacity: 0.92; color: #fff; }
  .pagination {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 12px;
    font-size: 12.5px;
    color: var(--text-subtle);
    flex-wrap: wrap;
    gap: 10px;
  }
  .calc-box {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
    gap: 16px;
    margin: 16px 0;
  }
  .calc-card {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: var(--radius);
    padding: 18px;
    position: relative;
  }
  .calc-card.winner { border-color: var(--ok); box-shadow: 0 0 0 2px var(--ok-soft); }
  .calc-price-big { font-size: 30px; font-weight: 800; letter-spacing: -0.02em; margin: 6px 0 2px; }
  .slider-wrap { display: flex; align-items: center; gap: 12px; }
  input[type="range"] { accent-color: var(--accent); cursor: pointer; }
  .quick-chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
  .chip {
    font-size: 11.5px;
    font-weight: 600;
    padding: 4px 9px;
    border-radius: 999px;
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text-muted);
    cursor: pointer;
  }
  .chip:hover, .chip.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  .mod-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 18px;
    margin-bottom: 14px;
    box-shadow: var(--shadow);
  }
  .mod-card h4 { margin: 0 0 8px; font-size: 14.5px; display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .mod-card ul { margin: 8px 0 0; padding-left: 18px; color: var(--text-muted); font-size: 13px; }
  .mod-card li { margin-bottom: 5px; }
  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }
  .muted { color: var(--text-subtle); font-size: 12px; }
  @media (max-width: 720px) {
    .grid-2 { grid-template-columns: 1fr; }
    main { padding: 12px; }
  }
__STACK_CSS__
</style>
</head>
<body>
<header>
  <div class="header-inner">
    <div class="top-row">
      <div class="brand-title">
        <div class="logo-badge">€</div>
        <div>
          <h1>Global Consumer AI Subscription Pricing Audit</h1>
          <p class="subtitle">Google (Gemini) · OpenAI (ChatGPT) · Anthropic (Claude) — Pro, Max (5x) &amp; Ultra (20x) · Audit Date: 2026-12-10</p>
        </div>
      </div>
      <div class="header-pills">
        <span class="pill pill-accent">EUR Only · Revolut Ultra FX (0% Fee / 0% Weekend)</span>
        <span class="pill">Web &amp; Apple App Store (iOS) Only</span>
        <button class="theme-btn" id="themeToggle">Dark Mode</button>
      </div>
    </div>
    <nav class="tabs" id="mainTabs">
      <button class="tab-btn active" data-tab="overview">Overview &amp; Rankings</button>
      <button class="tab-btn" data-tab="explorer">Country Explorer</button>
      <button class="tab-btn" data-tab="family">Family-Split Calculator</button>
      <button class="tab-btn" data-tab="arbitrage">Channel Arbitrage (Web vs iOS)</button>
      <button class="tab-btn" data-tab="modalities">Subscription Modalities</button>
      <button class="tab-btn" data-tab="audit">Audit &amp; FX Methodology</button>
      <button class="tab-btn" data-tab="stacks">Stack &amp; Combo Lab</button>
    </nav>
  </div>
</header>

<main>
  <div class="fx-banner">
    <div>
      <strong>FX Basis (Revolut Ultra Terms):</strong> All prices converted strictly to <strong>EUR (€)</strong> assuming <code>0%</code> FX fee &amp; <code>0%</code> weekend markup using live mid-market proxy rates (fetched <code id="fxTime"></code>, <code id="fxRateInfo"></code>). <em>Note:</em> Minor Revolut execution spreads (~0.1–0.5% on minor currencies, wider on exotic/illiquid currencies like <code>ARS</code>, <code>BOB</code>, <code>EGP</code>, <code>NGN</code>, <code>PKR</code>, <code>TRY</code>) may apply relative to interbank mid-market quotes.
    </div>
    <div class="muted"><strong>Scope:</strong> Google Play excluded (<span id="gpExcluded"></span> raw rows filtered).</div>
  </div>

  <!-- TAB 1: OVERVIEW & RANKINGS -->
  <section class="panel active" id="tab-overview">
    <div class="kpi-grid" id="overviewKpis"></div>

    <div class="card" style="margin-bottom: 18px;">
      <div class="card-title">
        <span>Best-Value &amp; Most Expensive Summary Matrix (Best Official Monthly Channel, EUR/mo)</span>
        <span class="muted">Click any row to load its full Top 15 / Top 10 rankings below</span>
      </div>
      <div class="table-wrap">
        <table id="summaryMatrixTable">
          <thead>
            <tr>
              <th>Brand</th>
              <th>Tier</th>
              <th>Verified Markets</th>
              <th>Cheapest Market</th>
              <th>Local Billed</th>
              <th>Best EUR / mo</th>
              <th>Channel</th>
              <th>Tax</th>
              <th>Most Expensive</th>
              <th>Highest EUR / mo</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>

    <div class="controls" id="rankControls">
      <div class="control-group">
        <span class="control-label">Brand</span>
        <button class="seg-btn active co-Google" data-rank-co="Google">Google</button>
        <button class="seg-btn" data-rank-co="OpenAI">OpenAI</button>
        <button class="seg-btn" data-rank-co="Anthropic">Anthropic</button>
      </div>
      <div class="control-group">
        <span class="control-label">Tier</span>
        <button class="seg-btn active" data-rank-tier="Pro">Pro (~€18)</button>
        <button class="seg-btn" data-rank-tier="Max_5x">Max 5x (~€92)</button>
        <button class="seg-btn" data-rank-tier="Ultra_20x">Ultra 20x (~€184)</button>
        <button class="seg-btn" data-rank-tier="Pro_500_Appendix" id="btnPro500" style="display:none;">Pro 500 Appendix</button>
      </div>
      <div class="control-group">
        <span class="control-label">Cycle</span>
        <select id="rankCycle">
          <option value="monthly" selected>Monthly</option>
          <option value="annual">Annual (eff. €/mo)</option>
        </select>
      </div>
      <div class="control-group">
        <span class="control-label">Market Scope</span>
        <select id="rankScope">
          <option value="all" selected>All Verified Markets</option>
          <option value="localized">Localized Currencies Only</option>
        </select>
      </div>
      <div class="control-group">
        <span class="control-label">Tax</span>
        <select id="rankTax">
          <option value="all" selected>All Tax Types</option>
          <option value="tax_inclusive">Tax Inclusive Only</option>
          <option value="tax_exclusive">Tax Exclusive Only</option>
        </select>
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="card-title">
          <span id="cheapTitle">Top 15 Cheapest Countries</span>
          <span class="muted" id="cheapMeta"></span>
        </div>
        <div class="table-wrap">
          <table id="cheapTable">
            <thead>
              <tr>
                <th class="sortable" data-sort="rank">#</th>
                <th class="sortable" data-sort="c">Country</th>
                <th class="sortable" data-sort="ch">Channel</th>
                <th>Local Billed</th>
                <th class="sortable sort-asc" data-sort="eur">EUR / mo</th>
                <th id="cheapSplitHead" class="sortable" data-sort="s6">6-Split</th>
                <th class="sortable" data-sort="tx">Tax</th>
              </tr>
            </thead>
            <tbody></tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <div class="card-title">
          <span id="expTitle">Top 10 Most Expensive Countries</span>
          <span class="muted" id="expMeta"></span>
        </div>
        <div class="table-wrap">
          <table id="expTable">
            <thead>
              <tr>
                <th class="sortable" data-sort="rank">#</th>
                <th class="sortable" data-sort="c">Country</th>
                <th class="sortable" data-sort="ch">Channel</th>
                <th>Local Billed</th>
                <th class="sortable sort-desc" data-sort="eur">EUR / mo</th>
                <th class="sortable" data-sort="tx">Tax</th>
              </tr>
            </thead>
            <tbody></tbody>
          </table>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 2: COUNTRY EXPLORER -->
  <section class="panel" id="tab-explorer">
    <div class="controls">
      <div class="control-group">
        <span class="control-label">View Mode</span>
        <button class="seg-btn active" data-exp-mode="matrix">Best-Value Brand per Country</button>
        <button class="seg-btn" data-exp-mode="all">All Detailed Records (Web &amp; iOS)</button>
      </div>
      <input type="search" id="expSearch" placeholder="Search country, ISO2, currency..." style="min-width: 220px;" />
      <select id="expRegion">
        <option value="all">All Regions</option>
        <option value="Europe">Europe</option>
        <option value="North America">North America</option>
        <option value="Latin America">Latin America</option>
        <option value="Asia-Pacific">Asia-Pacific</option>
        <option value="Middle East & Africa">Middle East &amp; Africa</option>
      </select>
      <select id="expTier">
        <option value="Pro">Pro Tier</option>
        <option value="Max_5x">Max / 5x Tier</option>
        <option value="Ultra_20x">Ultra / 20x Tier</option>
        <option value="all">All Tiers (Detailed mode)</option>
        <option value="Pro_500_Appendix">Pro 500 Appendix</option>
      </select>
      <select id="expCompany" style="display:none;">
        <option value="all">All Brands</option>
        <option value="Google">Google</option>
        <option value="OpenAI">OpenAI</option>
        <option value="Anthropic">Anthropic</option>
      </select>
      <select id="expChannel" style="display:none;">
        <option value="all">Web &amp; iOS</option>
        <option value="web">Web Only</option>
        <option value="ios_app_store">Apple App Store (iOS)</option>
      </select>
      <select id="expCycle" style="display:none;">
        <option value="all">Monthly &amp; Annual</option>
        <option value="monthly">Monthly</option>
        <option value="annual">Annual</option>
      </select>
      <select id="expStatus" style="display:none;">
        <option value="VERIFIED">Verified Only</option>
        <option value="all">All Statuses</option>
        <option value="UNVERIFIED">Unverified</option>
        <option value="NOT_AVAILABLE">Not Available</option>
        <option value="ENTRY_TIER_ONLY">Entry Tier Only</option>
      </select>
      <label id="expFlagWrap" style="display:none; font-size:12.5px; align-items:center; gap:5px; cursor:pointer;">
        <input type="checkbox" id="expOnlyFlagged" /> Flagged only
      </label>
      <button class="btn btn-primary" id="exportCsvBtn">Export Filtered CSV (EUR)</button>
    </div>

    <div class="card">
      <div class="card-title">
        <span id="explorerHeading">Best-Value Brand per Country</span>
        <span class="muted" id="explorerCount"></span>
      </div>
      <div class="table-wrap">
        <table id="explorerTable">
          <thead></thead>
          <tbody></tbody>
        </table>
      </div>
      <div class="pagination" id="explorerPagination"></div>
    </div>
  </section>

  <!-- TAB 3: FAMILY-SPLIT CALCULATOR -->
  <section class="panel" id="tab-family">
    <div class="card" style="margin-bottom: 18px;">
      <div class="card-title">
        <span>Interactive Household Economics &amp; Family-Split Calculator (EUR/mo)</span>
        <span class="muted">Google Family Group shares 1 plan across up to 6 same-country members; OpenAI &amp; Anthropic require 1 seat per person</span>
      </div>
      <div class="controls" style="box-shadow:none; margin-bottom: 8px;">
        <div class="control-group">
          <span class="control-label">Country</span>
          <select id="famCountry" style="min-width: 220px;"></select>
        </div>
        <div class="control-group">
          <span class="control-label">Tier</span>
          <button class="seg-btn active" data-fam-tier="Pro">Pro (~€18)</button>
          <button class="seg-btn" data-fam-tier="Max_5x">Max 5x (~€92)</button>
          <button class="seg-btn" data-fam-tier="Ultra_20x">Ultra 20x (~€184)</button>
        </div>
        <div class="control-group slider-wrap">
          <span class="control-label">Household Members</span>
          <input type="range" id="famUsers" min="1" max="6" value="6" />
          <strong class="num" id="famUsersLabel" style="font-size: 16px; min-width: 72px;">6 users</strong>
        </div>
      </div>
      <div class="quick-chips" id="famQuickChips"></div>
      <div class="calc-box" id="famCards"></div>
      <div id="famSavingsSummary" class="fx-banner" style="margin: 8px 0 0; border-left-color: var(--ok);"></div>
    </div>

    <div class="card">
      <div class="card-title">
        <span>Global 1 / 2 / 4 / 6-User Split Comparison Table (EUR / user / month)</span>
        <span class="muted" id="famTableMeta"></span>
      </div>
      <div class="table-wrap">
        <table id="famGlobalTable">
          <thead>
            <tr>
              <th class="sortable" data-fsort="country">Country</th>
              <th class="sortable" data-fsort="region">Region</th>
              <th class="sortable" data-fsort="g1">Google 1-User</th>
              <th class="sortable" data-fsort="g2">Google 2-Split</th>
              <th class="sortable" data-fsort="g4">Google 4-Split</th>
              <th class="sortable sort-asc" data-fsort="g6">Google 6-Split</th>
              <th class="sortable" data-fsort="o1">OpenAI (1-User)</th>
              <th class="sortable" data-fsort="a1">Anthropic (1-User)</th>
              <th class="sortable" data-fsort="sav6">6-User Savings vs 6×OpenAI</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 4: CHANNEL ARBITRAGE -->
  <section class="panel" id="tab-arbitrage">
    <div class="kpi-grid" id="arbKpis"></div>
    <div class="controls">
      <input type="search" id="arbSearch" placeholder="Search country..." />
      <select id="arbCompany">
        <option value="all">All Brands</option>
        <option value="Anthropic">Anthropic</option>
        <option value="OpenAI">OpenAI</option>
        <option value="Google">Google</option>
      </select>
      <select id="arbTier">
        <option value="all">All Tiers</option>
        <option value="Pro">Pro</option>
        <option value="Max_5x">Max 5x</option>
        <option value="Ultra_20x">Ultra 20x</option>
        <option value="Pro_500_Appendix">Pro 500 Appendix</option>
      </select>
      <select id="arbDir">
        <option value="all">All Directions</option>
        <option value="web">Web Cheaper than iOS</option>
        <option value="ios_app_store">iOS App Store Cheaper than Web</option>
      </select>
      <div class="control-group slider-wrap">
        <span class="control-label">Min Spread</span>
        <input type="range" id="arbMinGap" min="10" max="70" value="10" />
        <strong class="num" id="arbMinGapLabel">≥ 10%</strong>
      </div>
    </div>

    <div class="card">
      <div class="card-title">
        <span>Web vs. Apple App Store (iOS) Price Gaps (&gt;10%)</span>
        <span class="muted" id="arbCount"></span>
      </div>
      <div class="table-wrap">
        <table id="arbTable">
          <thead>
            <tr>
              <th class="sortable" data-asort="country">Country</th>
              <th class="sortable" data-asort="company">Brand</th>
              <th class="sortable" data-asort="tier">Tier</th>
              <th class="sortable" data-asort="web_eur">Web (Local / EUR)</th>
              <th class="sortable" data-asort="ios_eur">Apple iOS (Local / EUR)</th>
              <th class="sortable" data-asort="cheaper">Cheaper Channel</th>
              <th class="sortable" data-asort="diff_eur">Savings (€/mo)</th>
              <th class="sortable sort-desc" data-asort="gap_pct">Spread %</th>
              <th>Tax Comparison (Web vs iOS)</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- TAB 5: SUBSCRIPTION MODALITIES -->
  <section class="panel" id="tab-modalities">
    <div class="card" style="margin-bottom: 18px;">
      <div class="card-title">
        <span>Side-by-Side Friction &amp; Subscription Requirements Matrix</span>
        <span class="muted">7 operational, payment, region-lock, enforcement, tax, family &amp; proration dimensions</span>
      </div>
      <div class="table-wrap">
        <table id="modMatrixTable">
          <thead>
            <tr>
              <th style="width: 19%;">Dimension</th>
              <th style="width: 27%;">Google (Gemini / Google One)</th>
              <th style="width: 27%;">OpenAI (ChatGPT)</th>
              <th style="width: 27%;">Anthropic (Claude)</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>

    <div class="controls">
      <div class="control-group">
        <span class="control-label">Provider</span>
        <button class="seg-btn active" data-mod-co="all">All 3 Providers</button>
        <button class="seg-btn co-Google" data-mod-co="google">Google</button>
        <button class="seg-btn co-OpenAI" data-mod-co="openai">OpenAI</button>
        <button class="seg-btn co-Anthropic" data-mod-co="anthropic">Anthropic</button>
      </div>
      <div class="control-group">
        <span class="control-label">Dimension</span>
        <select id="modDimSelect">
          <option value="all">All 7 Dimensions</option>
          <option value="billing_channels_and_markup">1. Billing Channels &amp; Markup Rules</option>
          <option value="payment_methods_and_geo_validation">2. Payment Methods &amp; Geo-Validation</option>
          <option value="account_and_region_locks">3. Account &amp; Region Locks</option>
          <option value="vpn_geofencing_and_enforcement">4. VPN, Geo-Fencing &amp; Enforcement</option>
          <option value="taxes_and_cross_border_fees">5. Taxes &amp; Cross-Border Fees</option>
          <option value="family_sharing_and_multi_seat">6. Family Sharing &amp; Multi-Seat Rules</option>
          <option value="cancellation_upgrades_and_proration">7. Cancellation, Upgrades &amp; Proration</option>
        </select>
      </div>
    </div>

    <div id="modDeepDive"></div>
  </section>

  <!-- TAB 6: AUDIT & FX METHODOLOGY -->
  <section class="panel" id="tab-audit">
    <div class="grid-2">
      <div class="card">
        <div class="card-title"><span>Live FX Provenance &amp; Revolut Ultra Terms</span></div>
        <div id="auditFxMeta" class="muted" style="margin-bottom: 12px; line-height: 1.7;"></div>
        <div class="table-wrap">
          <table id="fxBenchTable">
            <thead>
              <tr><th>Currency</th><th>Units per 1 EUR</th><th>Revolut Ultra Spread / Settlement Note</th></tr>
            </thead>
            <tbody></tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <div class="card-title"><span>Dataset Coverage &amp; Scope Audit (Web + iOS Only)</span></div>
        <div class="table-wrap" style="margin-bottom: 16px;">
          <table id="coverageTable">
            <thead>
              <tr><th>Provider</th><th>Verified</th><th>Unverified</th><th>Not Available</th><th>Entry Only</th><th>Total</th></tr>
            </thead>
            <tbody></tbody>
          </table>
        </div>
        <div class="muted" style="line-height: 1.65;">
          <p><strong>Zero-Invention Policy:</strong> Missing or unverified local prices are never interpolated or estimated. Unavailable plans are marked <code>NOT_AVAILABLE</code>; unconfirmed localized prices remain <code>UNVERIFIED</code>.</p>
          <p><strong>Google Play Exclusion:</strong> Per user directive, <code>google_play</code> records (<span id="auditGpCount"></span> raw rows) were filtered out prior to normalization, rankings, channel arbitrage, and dashboard generation.</p>
          <p><strong>Phase 5 Second-Source Re-Verification:</strong> Skipped per user instruction; all automated Phase 3 sanity flags (deviations &gt;40% from US baseline and tier ratios &lt;2x) are surfaced below and flagged inline in ranking tables.</p>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-title">
        <span>Automated Sanity-Check Flags Explorer</span>
        <div class="control-group">
          <button class="seg-btn active" data-san-tab="devs">&gt;40% Baseline Deviations (<span id="sanDevCount"></span>)</button>
          <button class="seg-btn" data-san-tab="invs">Tier Ratio &lt;2x Flags (<span id="sanInvCount"></span>)</button>
        </div>
      </div>
      <div class="table-wrap">
        <table id="sanityTable">
          <thead></thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </section>

__STACK_HTML__
</main>

<script id="audit-data" type="application/json">__EMBEDDED_JSON__</script>
<script>
const DATA = JSON.parse(document.getElementById('audit-data').textContent);

const fmtEur = (v) => v == null || v === '' ? '—' : '€' + Number(v).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const fmtLocal = (cur, p) => {
  if (p == null || p === '') return '—';
  const n = Number(p);
  return `${cur} ${n >= 1000 && Number.isInteger(n) ? n.toLocaleString('en-US') : n.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
};
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, m => ({ '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;' }[m]));
const chBadge = (ch) => ch === 'ios_app_store' ? '<span class="badge b-ios">Apple iOS</span>' : '<span class="badge b-web">Web</span>';
const coBadge = (co) => `<span class="badge b-${co}">${co}</span>`;
const taxBadge = (tx) => {
  if (tx === 'tax_inclusive') return '<span class="badge b-inc">Tax Incl.</span>';
  if (tx === 'tax_exclusive') return '<span class="badge b-exc">Tax Excl.</span>';
  if (tx === 'varies_by_state') return '<span class="badge b-exc">State Tax</span>';
  return '<span class="badge b-unk">Unknown</span>';
};
const flagBadge = (fl) => (!fl || !fl.length) ? '' : `<span class="badge b-flag" title="Automated Phase 3 sanity flag: ${esc(fl.join(', '))}">⚠</span>`;
const coColor = (co) => co === 'Google' ? 'var(--google)' : co === 'OpenAI' ? 'var(--openai)' : 'var(--anthropic)';
const USD_NATIVE = new Set(['US','PR','EC','SV','PA','ZW','TL','FM','MH','PW','AS','GU','MP','VI']);

// Theme toggle
const themeBtn = document.getElementById('themeToggle');
themeBtn.onclick = () => {
  const dark = document.documentElement.getAttribute('data-theme') === 'dark';
  document.documentElement.setAttribute('data-theme', dark ? '' : 'dark');
  themeBtn.textContent = dark ? 'Dark Mode' : 'Light Mode';
};

// Header meta
document.getElementById('fxTime').textContent = DATA.meta.fx_timestamp;
document.getElementById('fxRateInfo').textContent = `1 USD = €${DATA.meta.eur_per_usd.toFixed(4)} (${DATA.meta.fx_currency_count} currencies)`;
document.getElementById('gpExcluded').textContent = DATA.meta.excluded_google_play;
document.getElementById('auditGpCount').textContent = DATA.meta.excluded_google_play;

// Tabs
document.querySelectorAll('.tab-btn').forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('tab-' + btn.dataset.tab).classList.add('active');
  };
});

// Helper: get best channel per country for (company, tier, cycle, scope, tax)
function getCountryRankRows(company, tier, cycle = 'monthly', scope = 'all', tax = 'all') {
  const byCountry = new Map();
  for (const r of DATA.records) {
    if (r.st !== 'VERIFIED' || r.eur == null) continue;
    if (r.co !== company || r.t !== tier || r.cy !== cycle) continue;
    if (tax !== 'all' && r.tx !== tax) continue;
    if (scope === 'localized' && r.cur === 'USD' && !USD_NATIVE.has(r.i)) continue;
    const prev = byCountry.get(r.i);
    if (!prev || r.eur < prev.eur || (r.eur === prev.eur && r.ch === 'web' && prev.ch !== 'web')) {
      byCountry.set(r.i, r);
    }
  }
  return Array.from(byCountry.values());
}

// ======================= TAB 1: OVERVIEW & RANKINGS =======================
const rankState = { co: 'Google', tier: 'Pro', cycle: 'monthly', scope: 'all', tax: 'all', cheapSort: { k: 'eur', dir: 1 }, expSort: { k: 'eur', dir: -1 } };

function renderOverviewKpis() {
  const verifiedTotal = DATA.records.filter(r => r.st === 'VERIFIED').length;
  const arbTotal = DATA.arbitrage.length;
  const gProBest = getCountryRankRows('Google', 'Pro', 'monthly').sort((a,b) => a.eur - b.eur)[0];
  document.getElementById('overviewKpis').innerHTML = `
    <div class="card"><div class="kpi-label">Supported Markets</div><div class="kpi-val num">${DATA.meta.total_countries}</div><div class="kpi-sub">5 regions · ISO-3166 &amp; ISO-4217</div></div>
    <div class="card"><div class="kpi-label">Verified Web &amp; iOS Rows</div><div class="kpi-val num">${verifiedTotal.toLocaleString()}</div><div class="kpi-sub">of ${DATA.meta.total_records.toLocaleString()} total (${DATA.meta.excluded_google_play} Play excluded)</div></div>
    <div class="card"><div class="kpi-label">Web vs iOS Gaps &gt;10%</div><div class="kpi-val num">${arbTotal}</div><div class="kpi-sub">Max spread +${DATA.arbitrage[0]?.gap_pct.toFixed(1)}% (${esc(DATA.arbitrage[0]?.country)})</div></div>
    <div class="card"><div class="kpi-label">Lowest 6-Split Pro Seat</div><div class="kpi-val num" style="color:var(--ok)">${gProBest ? fmtEur(gProBest.s6) : '—'}</div><div class="kpi-sub">${gProBest ? `${esc(gProBest.c)} Google AI Pro (6-user family)` : ''}</div></div>
  `;
}

function renderSummaryMatrix() {
  const tbody = document.querySelector('#summaryMatrixTable tbody');
  const combos = [
    ['Google', 'Pro'], ['Google', 'Max_5x'], ['Google', 'Ultra_20x'],
    ['OpenAI', 'Pro'], ['OpenAI', 'Max_5x'], ['OpenAI', 'Ultra_20x'], ['OpenAI', 'Pro_500_Appendix'],
    ['Anthropic', 'Pro'], ['Anthropic', 'Max_5x'], ['Anthropic', 'Ultra_20x'],
  ];
  tbody.innerHTML = combos.map(([co, tier]) => {
    const all = getCountryRankRows(co, tier, 'monthly', 'all', 'all');
    const locCount = getCountryRankRows(co, tier, 'monthly', 'localized', 'all').length;
    all.sort((a, b) => a.eur - b.eur || a.c.localeCompare(b.c));
    const low = all[0], high = all[all.length - 1];
    if (!low || !high) return '';
    return `<tr style="cursor:pointer" data-jump-co="${co}" data-jump-tier="${tier}">
      <td>${coBadge(co)}</td>
      <td><strong>${tier.replace('_', ' ')}</strong></td>
      <td class="num">${all.length} <span class="muted">(${locCount} loc.)</span></td>
      <td><strong>${esc(low.c)}</strong> <span class="muted">(${low.i})</span>${flagBadge(low.fl)}</td>
      <td class="num">${fmtLocal(low.cur, low.lp)}</td>
      <td class="num"><strong style="color:var(--ok)">${fmtEur(low.eur)}</strong></td>
      <td>${chBadge(low.ch)}</td>
      <td>${taxBadge(low.tx)}</td>
      <td>${esc(high.c)} <span class="muted">(${high.i})</span></td>
      <td class="num"><strong style="color:var(--danger)">${fmtEur(high.eur)}</strong></td>
    </tr>`;
  }).join('');

  tbody.querySelectorAll('tr').forEach(tr => {
    tr.onclick = () => {
      rankState.co = tr.dataset.jumpCo;
      rankState.tier = tr.dataset.jumpTier;
      syncRankControls();
      renderRankTables();
      document.getElementById('rankControls').scrollIntoView({ behavior: 'smooth', block: 'start' });
    };
  });
}

function syncRankControls() {
  document.querySelectorAll('[data-rank-co]').forEach(b => b.classList.toggle('active', b.dataset.rankCo === rankState.co));
  document.getElementById('btnPro500').style.display = rankState.co === 'OpenAI' ? 'inline-block' : 'none';
  if (rankState.co !== 'OpenAI' && rankState.tier === 'Pro_500_Appendix') rankState.tier = 'Pro';
  document.querySelectorAll('[data-rank-tier]').forEach(b => b.classList.toggle('active', b.dataset.rankTier === rankState.tier));
}

function renderRankTables() {
  const rows = getCountryRankRows(rankState.co, rankState.tier, rankState.cycle, rankState.scope, rankState.tax);
  const asc = [...rows].sort((a, b) => a.eur - b.eur || a.c.localeCompare(b.c));
  const desc = [...rows].sort((a, b) => b.eur - a.eur || a.c.localeCompare(b.c));
  const top15 = asc.slice(0, 15).map((r, i) => ({ ...r, rank: i + 1 }));
  const top10 = desc.slice(0, 10).map((r, i) => ({ ...r, rank: i + 1 }));
  const maxEur = desc[0]?.eur || 1;
  const isGoogle = rankState.co === 'Google';

  document.getElementById('cheapTitle').textContent = `${rankState.co} ${rankState.tier.replace('_', ' ')} — Top 15 Cheapest`;
  document.getElementById('expTitle').textContent = `${rankState.co} ${rankState.tier.replace('_', ' ')} — Top 10 Most Expensive`;
  document.getElementById('cheapMeta').textContent = `${rows.length} verified markets (${rankState.cycle})`;
  document.getElementById('expMeta').textContent = rows.length ? `Median: ${fmtEur(asc[Math.floor(asc.length / 2)].eur)}` : 'No matching rows';
  document.getElementById('cheapSplitHead').style.display = isGoogle ? '' : 'none';

  const sortFn = (st) => (a, b) => {
    const av = a[st.k] ?? '', bv = b[st.k] ?? '';
    return typeof av === 'number' ? (av - bv) * st.dir : String(av).localeCompare(String(bv)) * st.dir;
  };
  top15.sort(sortFn(rankState.cheapSort));
  top10.sort(sortFn(rankState.expSort));

  document.querySelector('#cheapTable tbody').innerHTML = top15.length ? top15.map(r => `
    <tr>
      <td class="num muted">${r.rank}</td>
      <td><strong>${esc(r.c)}</strong> <span class="muted">(${r.i})</span>${flagBadge(r.fl)}</td>
      <td>${chBadge(r.ch)}</td>
      <td class="num">${fmtLocal(r.cur, r.lp)}</td>
      <td class="num"><div class="bar-cell"><strong style="min-width:62px">${fmtEur(r.eur)}</strong><div class="bar-track"><div class="bar-fill" style="width:${Math.min(100, r.eur / maxEur * 100)}%;background:${coColor(r.co)}"></div></div></div></td>
      ${isGoogle ? `<td class="num" style="color:var(--ok);font-weight:700">${fmtEur(r.s6)}</td>` : ''}
      <td>${taxBadge(r.tx)}</td>
    </tr>`).join('') : `<tr><td colspan="${isGoogle ? 7 : 6}" class="muted" style="text-align:center;padding:24px;">No verified ${rankState.cycle} plans match this filter (note: only Google AI Pro and Claude Pro offer annual billing).</td></tr>`;

  document.querySelector('#expTable tbody').innerHTML = top10.length ? top10.map(r => `
    <tr>
      <td class="num muted">${r.rank}</td>
      <td><strong>${esc(r.c)}</strong> <span class="muted">(${r.i})</span>${flagBadge(r.fl)}</td>
      <td>${chBadge(r.ch)}</td>
      <td class="num">${fmtLocal(r.cur, r.lp)}</td>
      <td class="num"><div class="bar-cell"><strong style="min-width:62px">${fmtEur(r.eur)}</strong><div class="bar-track"><div class="bar-fill" style="width:${Math.min(100, r.eur / maxEur * 100)}%;background:var(--danger)"></div></div></div></td>
      <td>${taxBadge(r.tx)}</td>
    </tr>`).join('') : `<tr><td colspan="6" class="muted" style="text-align:center;padding:24px;">No matching rows.</td></tr>`;
}

document.querySelectorAll('[data-rank-co]').forEach(b => b.onclick = () => { rankState.co = b.dataset.rankCo; syncRankControls(); renderRankTables(); });
document.querySelectorAll('[data-rank-tier]').forEach(b => b.onclick = () => { rankState.tier = b.dataset.rankTier; syncRankControls(); renderRankTables(); });
['rankCycle', 'rankScope', 'rankTax'].forEach(id => document.getElementById(id).onchange = () => {
  rankState.cycle = document.getElementById('rankCycle').value;
  rankState.scope = document.getElementById('rankScope').value;
  rankState.tax = document.getElementById('rankTax').value;
  renderRankTables();
});
document.querySelectorAll('#cheapTable th.sortable').forEach(th => th.onclick = () => {
  const k = th.dataset.sort;
  rankState.cheapSort = { k, dir: rankState.cheapSort.k === k ? -rankState.cheapSort.dir : 1 };
  renderRankTables();
});
document.querySelectorAll('#expTable th.sortable').forEach(th => th.onclick = () => {
  const k = th.dataset.sort;
  rankState.expSort = { k, dir: rankState.expSort.k === k ? -rankState.expSort.dir : -1 };
  renderRankTables();
});

// ======================= TAB 2: COUNTRY EXPLORER =======================
const expState = { mode: 'matrix', page: 1, pageSize: 50, sortK: 'country', sortDir: 1 };

function getFilteredExplorerData() {
  const q = document.getElementById('expSearch').value.trim().toLowerCase();
  const reg = document.getElementById('expRegion').value;
  const tier = document.getElementById('expTier').value;
  if (expState.mode === 'matrix') {
    const tUse = (tier === 'all' || tier === 'Pro_500_Appendix') ? 'Pro' : tier;
    let list = DATA.best_per_country.map(c => {
      const ti = c.tiers[tUse] || {};
      const p = ti.prices || {};
      return {
        country: c.country, iso2: c.iso2, region: c.region,
        g: p.Google?.eur ?? null, g_loc: p.Google?.local ?? '',
        o: p.OpenAI?.eur ?? null, o_loc: p.OpenAI?.local ?? '',
        a: p.Anthropic?.eur ?? null, a_loc: p.Anthropic?.local ?? '',
        w1: ti.w1 || '—', w1_eur: ti.w1_eur ?? null,
        g6: p.Google ? +(p.Google.eur / 6).toFixed(2) : null,
        w6: ti.w6 || '—', w6_eur: ti.w6_eur ?? null,
      };
    }).filter(x => (reg === 'all' || x.region === reg) && (!q || x.country.toLowerCase().includes(q) || x.iso2.toLowerCase().includes(q)));
    list.sort((x, y) => {
      const xv = x[expState.sortK], yv = y[expState.sortK];
      if (xv == null && yv == null) return 0;
      if (xv == null) return 1;
      if (yv == null) return -1;
      return typeof xv === 'number' ? (xv - yv) * expState.sortDir : String(xv).localeCompare(String(yv)) * expState.sortDir;
    });
    return { tUse, list };
  } else {
    const co = document.getElementById('expCompany').value;
    const ch = document.getElementById('expChannel').value;
    const cy = document.getElementById('expCycle').value;
    const st = document.getElementById('expStatus').value;
    const onlyFl = document.getElementById('expOnlyFlagged').checked;
    let list = DATA.records.filter(r =>
      (reg === 'all' || r.r === reg) &&
      (tier === 'all' || r.t === tier) &&
      (co === 'all' || r.co === co) &&
      (ch === 'all' || r.ch === ch) &&
      (cy === 'all' || r.cy === cy) &&
      (st === 'all' || r.st === st) &&
      (!onlyFl || (r.fl && r.fl.length > 0)) &&
      (!q || r.c.toLowerCase().includes(q) || r.i.toLowerCase().includes(q) || r.cur.toLowerCase().includes(q))
    );
    list.sort((x, y) => {
      const xv = x[expState.sortK], yv = y[expState.sortK];
      if (xv == null && yv == null) return 0;
      if (xv == null) return 1;
      if (yv == null) return -1;
      return typeof xv === 'number' ? (xv - yv) * expState.sortDir : String(xv).localeCompare(String(yv)) * expState.sortDir;
    });
    return { tUse: tier, list };
  }
}

function renderExplorer() {
  const isMatrix = expState.mode === 'matrix';
  ['expCompany', 'expChannel', 'expCycle', 'expStatus'].forEach(id => document.getElementById(id).style.display = isMatrix ? 'none' : '');
  document.getElementById('expFlagWrap').style.display = isMatrix ? 'none' : 'inline-flex';
  const { tUse, list } = getFilteredExplorerData();
  const totalPages = Math.max(1, Math.ceil(list.length / expState.pageSize));
  if (expState.page > totalPages) expState.page = 1;
  const slice = list.slice((expState.page - 1) * expState.pageSize, expState.page * expState.pageSize);

  const thead = document.querySelector('#explorerTable thead');
  const tbody = document.querySelector('#explorerTable tbody');

  if (isMatrix) {
    document.getElementById('explorerHeading').textContent = `Best-Value Brand per Country — ${tUse.replace('_', ' ')} Tier (Monthly Best Channel, EUR/mo)`;
    document.getElementById('explorerCount').textContent = `${list.length} countries`;
    const cols = [
      ['country', 'Country'], ['region', 'Region'], ['g', 'Google (€/mo)'], ['o', 'OpenAI (€/mo)'],
      ['a', 'Anthropic (€/mo)'], ['w1', 'Best 1-User'], ['g6', 'Google 6-Split'], ['w6', 'Best 6-User']
    ];
    thead.innerHTML = '<tr>' + cols.map(([k, l]) => `<th class="sortable ${expState.sortK===k?(expState.sortDir>0?'sort-asc':'sort-desc'):''}" data-esort="${k}">${l}</th>`).join('') + '</tr>';
    tbody.innerHTML = slice.map(r => `<tr>
      <td><strong>${esc(r.country)}</strong> <span class="muted">(${r.iso2})</span></td>
      <td class="muted">${esc(r.region)}</td>
      <td class="num" title="${esc(r.g_loc)}">${fmtEur(r.g)}</td>
      <td class="num" title="${esc(r.o_loc)}">${fmtEur(r.o)}</td>
      <td class="num" title="${esc(r.a_loc)}">${fmtEur(r.a)}</td>
      <td>${r.w1 !== '—' ? coBadge(r.w1) + ' <span class="num muted">' + fmtEur(r.w1_eur) + '</span>' : '—'}</td>
      <td class="num" style="color:var(--ok);font-weight:700">${fmtEur(r.g6)}</td>
      <td>${r.w6 !== '—' ? coBadge(r.w6) + ' <span class="num muted">' + fmtEur(r.w6_eur) + '</span>' : '—'}</td>
    </tr>`).join('');
  } else {
    document.getElementById('explorerHeading').textContent = 'All Detailed Pricing Records (Web & Apple App Store iOS, EUR Only)';
    document.getElementById('explorerCount').textContent = `${list.length.toLocaleString()} matching records`;
    const cols = [
      ['c', 'Country'], ['co', 'Brand'], ['t', 'Tier'], ['ch', 'Channel'], ['cy', 'Cycle'],
      ['lp', 'Local Billed'], ['eur', 'EUR / mo'], ['s6', '6-Split'], ['tx', 'Tax'], ['st', 'Status'], ['u', 'Source']
    ];
    thead.innerHTML = '<tr>' + cols.map(([k, l]) => `<th class="sortable ${expState.sortK===k?(expState.sortDir>0?'sort-asc':'sort-desc'):''}" data-esort="${k}">${l}</th>`).join('') + '</tr>';
    tbody.innerHTML = slice.map(r => `<tr>
      <td><strong>${esc(r.c)}</strong> <span class="muted">(${r.i})</span>${flagBadge(r.fl)}</td>
      <td>${coBadge(r.co)}</td>
      <td>${esc(r.t.replace('_',' '))}</td>
      <td>${chBadge(r.ch)}</td>
      <td class="muted">${r.cy}</td>
      <td class="num">${fmtLocal(r.cur, r.lp)}</td>
      <td class="num"><strong>${fmtEur(r.eur)}</strong></td>
      <td class="num" style="color:var(--ok)">${fmtEur(r.s6)}</td>
      <td>${taxBadge(r.tx)}</td>
      <td><span class="badge ${r.st==='VERIFIED'?'b-inc':'b-unk'}">${r.st}</span></td>
      <td>${r.u ? `<a href="${esc(r.u)}" target="_blank" rel="noopener">Link ↗</a>` : '<span class="muted">—</span>'}</td>
    </tr>`).join('');
  }

  thead.querySelectorAll('th.sortable').forEach(th => th.onclick = () => {
    const k = th.dataset.esort;
    expState.sortDir = expState.sortK === k ? -expState.sortDir : 1;
    expState.sortK = k;
    renderExplorer();
  });

  document.getElementById('explorerPagination').innerHTML = `
    <span>Showing ${list.length ? (expState.page-1)*expState.pageSize+1 : 0}–${Math.min(list.length, expState.page*expState.pageSize)} of ${list.length.toLocaleString()}</span>
    <div class="control-group">
      <button class="btn" ${expState.page<=1?'disabled':''} id="pgPrev">← Prev</button>
      <span>Page ${expState.page} / ${totalPages}</span>
      <button class="btn" ${expState.page>=totalPages?'disabled':''} id="pgNext">Next →</button>
    </div>`;
  document.getElementById('pgPrev').onclick = () => { if (expState.page > 1) { expState.page--; renderExplorer(); } };
  document.getElementById('pgNext').onclick = () => { if (expState.page < totalPages) { expState.page++; renderExplorer(); } };
}

document.querySelectorAll('[data-exp-mode]').forEach(b => b.onclick = () => {
  document.querySelectorAll('[data-exp-mode]').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
  expState.mode = b.dataset.expMode;
  expState.sortK = expState.mode === 'matrix' ? 'country' : 'eur';
  expState.sortDir = 1;
  expState.page = 1;
  renderExplorer();
});
['expSearch','expRegion','expTier','expCompany','expChannel','expCycle','expStatus','expOnlyFlagged'].forEach(id => {
  document.getElementById(id).addEventListener(id === 'expSearch' ? 'input' : 'change', () => { expState.page = 1; renderExplorer(); });
});
document.getElementById('exportCsvBtn').onclick = () => {
  const { list } = getFilteredExplorerData();
  let csv = '';
  if (expState.mode === 'matrix') {
    csv = 'country,iso2,region,google_eur_mo,openai_eur_mo,anthropic_eur_mo,best_1user_brand,google_6split_eur,best_6user_brand\n' +
      list.map(r => `"${r.country}",${r.iso2},"${r.region}",${r.g??''},${r.o??''},${r.a??''},${r.w1},${r.g6??''},${r.w6}`).join('\n');
  } else {
    csv = 'country,iso2,region,company,tier,channel,billing_cycle,local_currency,local_price,eur_equivalent,per_user_eur_6split,tax_status,availability_status,source_url\n' +
      list.map(r => `"${r.c}",${r.i},"${r.r}",${r.co},${r.t},${r.ch},${r.cy},${r.cur},${r.lp??''},${r.eur??''},${r.s6??''},${r.tx},${r.st},"${r.u}"`).join('\n');
  }
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `global_ai_pricing_eur_${expState.mode}.csv`;
  a.click();
};

// ======================= TAB 3: FAMILY-SPLIT CALCULATOR =======================
const famState = { iso2: 'FR', tier: 'Pro', users: 6, sortK: 'g6', sortDir: 1 };
const QUICK_ISO2S = ['FR','DE','GB','CH','US','CA','BR','JP','IN','ID','PH','TR','BO'];

function initFamilyCalc() {
  const sel = document.getElementById('famCountry');
  const sorted = [...DATA.best_per_country].sort((a, b) => a.country.localeCompare(b.country));
  sel.innerHTML = sorted.map(c => `<option value="${c.iso2}" ${c.iso2===famState.iso2?'selected':''}>${esc(c.country)} (${c.iso2})</option>`).join('');
  sel.onchange = () => { famState.iso2 = sel.value; renderFamilyCalc(); };

  document.getElementById('famQuickChips').innerHTML = QUICK_ISO2S.map(iso => {
    const c = DATA.best_per_country.find(x => x.iso2 === iso);
    return c ? `<button class="chip ${iso===famState.iso2?'active':''}" data-fiso="${iso}">${esc(c.country)}</button>` : '';
  }).join('');
  document.querySelectorAll('[data-fiso]').forEach(ch => ch.onclick = () => {
    famState.iso2 = ch.dataset.fiso;
    sel.value = famState.iso2;
    renderFamilyCalc();
  });
  document.querySelectorAll('[data-fam-tier]').forEach(b => b.onclick = () => {
    document.querySelectorAll('[data-fam-tier]').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    famState.tier = b.dataset.famTier;
    renderFamilyCalc();
  });
  document.getElementById('famUsers').oninput = (e) => {
    famState.users = Number(e.target.value);
    document.getElementById('famUsersLabel').textContent = `${famState.users} ${famState.users===1?'user':'users'}`;
    renderFamilyCalc();
  };
  document.querySelectorAll('#famGlobalTable th.sortable').forEach(th => th.onclick = () => {
    const k = th.dataset.fsort;
    famState.sortDir = famState.sortK === k ? -famState.sortDir : 1;
    famState.sortK = k;
    renderFamilyTable();
  });
}

function renderFamilyCalc() {
  document.querySelectorAll('[data-fiso]').forEach(x => x.classList.toggle('active', x.dataset.fiso === famState.iso2));
  const c = DATA.best_per_country.find(x => x.iso2 === famState.iso2) || DATA.best_per_country[0];
  const p = c?.tiers?.[famState.tier]?.prices || {};
  const u = famState.users;

  const gTot = p.Google ? p.Google.eur : null;
  const gPer = gTot != null ? gTot / u : null;
  const oPer = p.OpenAI ? p.OpenAI.eur : null;
  const oTot = oPer != null ? oPer * u : null;
  const aPer = p.Anthropic ? p.Anthropic.eur : null;
  const aTot = aPer != null ? aPer * u : null;

  const perList = [['Google', gPer], ['OpenAI', oPer], ['Anthropic', aPer]].filter(x => x[1] != null).sort((a,b) => a[1]-b[1]);
  const winCo = perList[0]?.[0];

  const perkText = famState.tier === 'Pro'
    ? 'Includes 5 TB shared Google One cloud storage + 1,000 Flow credits/mo.'
    : famState.tier === 'Max_5x'
    ? 'Includes 20 TB shared storage + YouTube Premium Family (up to 6 members) + 10,000 Flow credits/mo.'
    : 'Includes 30 TB shared storage + YouTube Premium Family (up to 6 members) + 25,000 Flow credits/mo.';

  const makeCard = (co, perUser, total, info, subNote) => `
    <div class="calc-card ${winCo===co?'winner':''}">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        ${coBadge(co)}
        ${winCo===co ? '<span class="badge b-inc">Lowest €/user</span>' : ''}
      </div>
      <div class="calc-price-big num">${fmtEur(perUser)}<span style="font-size:14px;font-weight:500;color:var(--text-subtle)"> / user / mo</span></div>
      <div style="font-size:13.5px;margin-bottom:8px;">Total for ${u} ${u===1?'user':'users'}: <strong class="num">${fmtEur(total)} / mo</strong></div>
      <div class="muted">${info ? `Best channel: ${info.channel==='ios_app_store'?'Apple iOS':'Web'} (${esc(info.local)}, ${info.tax})` : 'Not verified / unavailable in this country'}</div>
      <div class="muted" style="margin-top:6px;">${subNote}</div>
    </div>`;

  document.getElementById('famCards').innerHTML =
    makeCard('Google', gPer, gTot, p.Google, `<strong>Native Family Sharing (up to 6):</strong> ${perkText}`) +
    makeCard('OpenAI', oPer, oTot, p.OpenAI, `No consumer family sharing — requires ${u} separate subscriptions (or ChatGPT Business multi-seat).`) +
    makeCard('Anthropic', aPer, aTot, p.Anthropic, `No consumer family sharing — requires ${u} separate subscriptions (or Claude Team, 2–150 seats).`);

  const savO = (gTot != null && oTot != null) ? oTot - gTot : null;
  const savA = (gTot != null && aTot != null) ? aTot - gTot : null;
  document.getElementById('famSavingsSummary').innerHTML = gTot != null
    ? `<div><strong>${esc(c.country)} (${famState.tier.replace('_',' ')}, ${u}-User Household):</strong> Splitting 1 Google AI plan saves <strong style="color:var(--ok)">${savO != null ? fmtEur(savO) + '/mo (' + fmtEur(savO*12) + '/yr)' : '—'}</strong> vs. ${u}× OpenAI and <strong style="color:var(--ok)">${savA != null ? fmtEur(savA) + '/mo (' + fmtEur(savA*12) + '/yr)' : '—'}</strong> vs. ${u}× Anthropic.</div>`
    : `<div>Google AI ${famState.tier.replace('_',' ')} is not verified/available in ${esc(c.country)}.</div>`;

  renderFamilyTable();
}

function renderFamilyTable() {
  const rows = DATA.best_per_country.map(c => {
    const p = c.tiers?.[famState.tier]?.prices;
    if (!p || !p.Google) return null;
    const g1 = p.Google.eur;
    const o1 = p.OpenAI?.eur ?? null;
    const a1 = p.Anthropic?.eur ?? null;
    return {
      country: c.country, iso2: c.iso2, region: c.region,
      g1, g2: +(g1/2).toFixed(2), g4: +(g1/4).toFixed(2), g6: +(g1/6).toFixed(2),
      o1, a1, sav6: o1 != null ? +(o1*6 - g1).toFixed(2) : null
    };
  }).filter(Boolean);

  rows.sort((a, b) => {
    const av = a[famState.sortK], bv = b[famState.sortK];
    if (av == null && bv == null) return 0;
    if (av == null) return 1;
    if (bv == null) return -1;
    return typeof av === 'number' ? (av - bv) * famState.sortDir : String(av).localeCompare(String(bv)) * famState.sortDir;
  });

  document.getElementById('famTableMeta').textContent = `${rows.length} countries with verified Google ${famState.tier.replace('_',' ')} pricing`;
  document.querySelector('#famGlobalTable tbody').innerHTML = rows.slice(0, 60).map(r => `
    <tr style="cursor:pointer" data-pick-iso="${r.iso2}">
      <td><strong>${esc(r.country)}</strong> <span class="muted">(${r.iso2})</span></td>
      <td class="muted">${esc(r.region)}</td>
      <td class="num">${fmtEur(r.g1)}</td>
      <td class="num">${fmtEur(r.g2)}</td>
      <td class="num">${fmtEur(r.g4)}</td>
      <td class="num" style="color:var(--ok);font-weight:700">${fmtEur(r.g6)}</td>
      <td class="num">${fmtEur(r.o1)}</td>
      <td class="num">${fmtEur(r.a1)}</td>
      <td class="num" style="color:var(--ok);font-weight:700">${r.sav6 != null ? fmtEur(r.sav6) + '/mo' : '—'}</td>
    </tr>`).join('');
  document.querySelectorAll('[data-pick-iso]').forEach(tr => tr.onclick = () => {
    famState.iso2 = tr.dataset.pickIso;
    document.getElementById('famCountry').value = famState.iso2;
    renderFamilyCalc();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });
}

// ======================= TAB 4: CHANNEL ARBITRAGE =======================
const arbState = { sortK: 'gap_pct', sortDir: -1 };

function renderArbitrage() {
  const q = document.getElementById('arbSearch').value.trim().toLowerCase();
  const co = document.getElementById('arbCompany').value;
  const tier = document.getElementById('arbTier').value;
  const dir = document.getElementById('arbDir').value;
  const minGap = Number(document.getElementById('arbMinGap').value);
  document.getElementById('arbMinGapLabel').textContent = `≥ ${minGap}%`;

  const all = DATA.arbitrage;
  const webCnt = all.filter(x => x.cheaper === 'web').length;
  const iosCnt = all.filter(x => x.cheaper === 'ios_app_store').length;
  const topGap = all[0];
  document.getElementById('arbKpis').innerHTML = `
    <div class="card"><div class="kpi-label">Total Gaps &gt;10% (Web vs iOS)</div><div class="kpi-val num">${all.length}</div><div class="kpi-sub">Google Play excluded</div></div>
    <div class="card"><div class="kpi-label">Web Beats Apple iOS</div><div class="kpi-val num" style="color:var(--accent)">${webCnt}</div><div class="kpi-sub">Driven mainly by Anthropic ~30% iOS markup + EU VAT</div></div>
    <div class="card"><div class="kpi-label">Apple iOS Beats Web</div><div class="kpi-val num" style="color:var(--ok)">${iosCnt}</div><div class="kpi-sub">Lagged Apple FX brackets vs. USD/updated Web</div></div>
    <div class="card"><div class="kpi-label">Largest Channel Spread</div><div class="kpi-val num" style="color:var(--danger)">+${topGap?.gap_pct.toFixed(1)}%</div><div class="kpi-sub">${esc(topGap?.country)} · ${topGap?.company} ${topGap?.tier.replace('_',' ')}</div></div>
  `;

  let list = all.filter(x =>
    (co === 'all' || x.company === co) &&
    (tier === 'all' || x.tier === tier) &&
    (dir === 'all' || x.cheaper === dir) &&
    x.gap_pct >= minGap &&
    (!q || x.country.toLowerCase().includes(q) || x.iso2.toLowerCase().includes(q))
  );
  list.sort((a, b) => {
    const av = a[arbState.sortK], bv = b[arbState.sortK];
    return typeof av === 'number' ? (av - bv) * arbState.sortDir : String(av).localeCompare(String(bv)) * arbState.sortDir;
  });

  document.getElementById('arbCount').textContent = `${list.length} matching pairs`;
  document.querySelector('#arbTable tbody').innerHTML = list.slice(0, 150).map(x => `
    <tr>
      <td><strong>${esc(x.country)}</strong> <span class="muted">(${x.iso2})</span></td>
      <td>${coBadge(x.company)}</td>
      <td>${esc(x.tier.replace('_',' '))} <span class="muted">(${x.cycle})</span></td>
      <td class="num"><strong>${fmtEur(x.web_eur)}</strong> <div class="muted">${esc(x.web_local)}</div></td>
      <td class="num"><strong>${fmtEur(x.ios_eur)}</strong> <div class="muted">${esc(x.ios_local)}</div></td>
      <td>${chBadge(x.cheaper)}</td>
      <td class="num" style="color:var(--ok);font-weight:700">${fmtEur(x.diff_eur)}</td>
      <td class="num"><strong style="color:var(--danger)">+${x.gap_pct.toFixed(1)}%</strong></td>
      <td>${taxBadge(x.web_tax)} vs ${taxBadge(x.ios_tax)}</td>
    </tr>`).join('');
}

['arbSearch','arbCompany','arbTier','arbDir','arbMinGap'].forEach(id => {
  document.getElementById(id).addEventListener(id === 'arbSearch' || id === 'arbMinGap' ? 'input' : 'change', renderArbitrage);
});
document.querySelectorAll('#arbTable th.sortable').forEach(th => th.onclick = () => {
  const k = th.dataset.asort;
  arbState.sortDir = arbState.sortK === k ? -arbState.sortDir : -1;
  arbState.sortK = k;
  renderArbitrage();
});

// ======================= TAB 5: SUBSCRIPTION MODALITIES =======================
const DIM_LIST = [
  ['billing_channels_and_markup', '1. Billing Channels & Markup Rules'],
  ['payment_methods_and_geo_validation', '2. Payment Methods & Geo-Validation'],
  ['account_and_region_locks', '3. Account & Region Locks'],
  ['vpn_geofencing_and_enforcement', '4. VPN, Geo-Fencing & Enforcement'],
  ['taxes_and_cross_border_fees', '5. Taxes & Cross-Border Fees'],
  ['family_sharing_and_multi_seat', '6. Family Sharing & Multi-Seat Rules'],
  ['cancellation_upgrades_and_proration', '7. Cancellation, Upgrades & Proration'],
];
const modState = { co: 'all', dim: 'all' };

function fricBadge(r) {
  const cls = r === 'Very High' ? 'b-VeryHigh' : r === 'High' ? 'b-High' : r === 'Medium' ? 'b-Medium' : 'b-Low';
  return `<span class="badge ${cls}">Friction: ${esc(r)}</span>`;
}

function renderModalities() {
  document.querySelector('#modMatrixTable tbody').innerHTML = DIM_LIST.map(([dk, title]) => {
    const cells = ['google','openai','anthropic'].map(slug => {
      const d = DATA.modalities[slug].dimensions[dk];
      const first = (d.summary || '').split('. ')[0] + '.';
      return `<td><div style="margin-bottom:5px">${fricBadge(d.friction_rating)}</div><div class="muted" style="color:var(--text-muted)">${esc(first)}</div></td>`;
    }).join('');
    return `<tr><td><strong>${esc(title)}</strong></td>${cells}</tr>`;
  }).join('');

  const slugs = modState.co === 'all' ? ['google','openai','anthropic'] : [modState.co];
  const dims = modState.dim === 'all' ? DIM_LIST : DIM_LIST.filter(x => x[0] === modState.dim);
  const coNames = { google: 'Google', openai: 'OpenAI', anthropic: 'Anthropic' };

  let html = '';
  for (const [dk, title] of dims) {
    html += `<h3 style="margin:18px 0 10px;font-size:16px;">${esc(title)}</h3><div class="grid-3">`;
    for (const slug of slugs) {
      const d = DATA.modalities[slug].dimensions[dk];
      const srcs = (d.source_urls || []).slice(0, 6).map((u, i) => `<a href="${esc(u)}" target="_blank" rel="noopener">[${i+1}]</a>`).join(' ');
      html += `<div class="mod-card">
        <h4><span>${coBadge(coNames[slug])}</span>${fricBadge(d.friction_rating)}</h4>
        <p style="font-size:13px;margin:0 0 8px;">${esc(d.summary)}</p>
        <ul>${(d.details || []).map(b => `<li>${esc(b)}</li>`).join('')}</ul>
        ${srcs ? `<div class="muted" style="margin-top:8px;"><strong>Sources:</strong> ${srcs}</div>` : ''}
      </div>`;
    }
    html += '</div>';
  }
  document.getElementById('modDeepDive').innerHTML = html;
}

document.querySelectorAll('[data-mod-co]').forEach(b => b.onclick = () => {
  document.querySelectorAll('[data-mod-co]').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
  modState.co = b.dataset.modCo;
  renderModalities();
});
document.getElementById('modDimSelect').onchange = (e) => { modState.dim = e.target.value; renderModalities(); };

// ======================= TAB 6: AUDIT & FX =======================
let sanTab = 'devs';

function renderAudit() {
  const ecb = DATA.meta.fx_ecb_check || {};
  document.getElementById('auditFxMeta').innerHTML = `
    <div><strong>FX Snapshot (UTC):</strong> <code>${esc(DATA.meta.fx_timestamp)}</code> (${DATA.meta.fx_currency_count} currencies, 0 missing)</div>
    <div><strong>Primary Feed:</strong> <code>${esc(DATA.meta.fx_primary_source)}</code> · <strong>ECB Cross-Check:</strong> diff <code>${ecb.eur_diff_pct ?? '0'}%</code> (date <code>${esc(ecb.ecb_date || '')}</code>)</div>
    <div><strong>Revolut Ultra Terms:</strong> 0% FX conversion fee, 0% weekend markup, mid-market proxy. Exotic/illiquid currencies can still carry modest execution spreads relative to interbank mid-market rates.</div>
  `;
  document.querySelector('#fxBenchTable tbody').innerHTML = DATA.fx_benchmarks.map(f => `
    <tr><td><strong>${f.code}</strong></td><td class="num">${f.per_eur.toLocaleString('en-US',{minimumFractionDigits:4,maximumFractionDigits:4})}</td><td class="muted">${esc(f.note)}</td></tr>
  `).join('');

  document.querySelector('#coverageTable tbody').innerHTML = ['Google','OpenAI','Anthropic'].map(co => {
    const c = DATA.meta.coverage_records[co] || {};
    const v = c.VERIFIED||0, u = c.UNVERIFIED||0, na = c.NOT_AVAILABLE||0, et = c.ENTRY_TIER_ONLY||0;
    return `<tr><td>${coBadge(co)}</td><td class="num"><strong>${v.toLocaleString()}</strong></td><td class="num">${u}</td><td class="num">${na}</td><td class="num">${et}</td><td class="num"><strong>${(v+u+na+et).toLocaleString()}</strong></td></tr>`;
  }).join('');

  document.getElementById('sanDevCount').textContent = DATA.sanity.deviations.length;
  document.getElementById('sanInvCount').textContent = DATA.sanity.inversions.length;
  renderSanityTable();
}

function renderSanityTable() {
  const thead = document.querySelector('#sanityTable thead');
  const tbody = document.querySelector('#sanityTable tbody');
  if (sanTab === 'devs') {
    thead.innerHTML = '<tr><th>Country</th><th>Brand</th><th>Tier</th><th>Channel</th><th>Local Billed</th><th>EUR / mo</th><th>Deviation vs US</th><th>Notes</th></tr>';
    tbody.innerHTML = DATA.sanity.deviations.map(d => `<tr>
      <td><strong>${esc(d.country)}</strong> <span class="muted">(${d.iso2})</span></td>
      <td>${coBadge(d.company)}</td>
      <td>${esc(d.tier.replace('_',' '))}</td>
      <td>${chBadge(d.channel)}</td>
      <td class="num">${esc(d.local)}</td>
      <td class="num"><strong>${fmtEur(d.eur)}</strong></td>
      <td class="num"><strong style="color:${d.dev_pct<0?'var(--ok)':'var(--danger)'}">${d.dev_pct>0?'+':''}${d.dev_pct.toFixed(1)}%</strong></td>
      <td class="muted">${esc((d.notes||'').slice(0,100))}</td>
    </tr>`).join('');
  } else {
    thead.innerHTML = '<tr><th>Country</th><th>Brand</th><th>Channel</th><th>Flag Type</th><th>Max 5x Local</th><th>Ultra 20x Local</th><th>Ultra / Max Ratio</th></tr>';
    tbody.innerHTML = DATA.sanity.inversions.map(d => `<tr>
      <td><strong>${esc(d.country)}</strong> <span class="muted">(${d.iso2})</span></td>
      <td>${coBadge(d.company)}</td>
      <td>${chBadge(d.channel)}</td>
      <td><span class="badge b-exc">${esc(d.type)}</span></td>
      <td class="num">${esc(d.max_local)}</td>
      <td class="num">${esc(d.ultra_local)}</td>
      <td class="num"><strong>${d.ratio != null ? d.ratio.toFixed(2) + '×' : '—'}</strong></td>
    </tr>`).join('');
  }
}

document.querySelectorAll('[data-san-tab]').forEach(b => b.onclick = () => {
  document.querySelectorAll('[data-san-tab]').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
  sanTab = b.dataset.sanTab;
  renderSanityTable();
});

// Boot all views
renderOverviewKpis();
renderSummaryMatrix();
syncRankControls();
renderRankTables();
renderExplorer();
initFamilyCalc();
renderFamilyCalc();
renderArbitrage();
renderModalities();
renderAudit();
__STACK_JS__
</script>
</body>
</html>
"""


def main() -> None:
    payload = build_embedded_payload()
    # Escape </script> safely inside embedded JSON
    json_str = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (
        HTML_TEMPLATE.replace("__STACK_CSS__", TAB_STACK_CSS)
        .replace("__STACK_HTML__", TAB_STACK_HTML)
        .replace("__STACK_JS__", TAB_STACK_JS)
        .replace("__EMBEDDED_JSON__", json_str)
    )
    OUT_HTML.write_text(html, encoding="utf-8")
    (PROJECT_DIR / "index.html").write_text(html, encoding="utf-8")
    print(f"Built self-contained EUR-only interactive HTML dashboard: {OUT_HTML} & index.html ({OUT_HTML.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
