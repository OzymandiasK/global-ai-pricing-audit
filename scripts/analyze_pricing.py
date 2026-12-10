#!/usr/bin/env python3
"""
Global Consumer AI Subscription Pricing Analysis & Sanity-Check Engine.

Reads:
  - data/countries.json
  - data/raw/prices_*.json
  - data/raw/verification_patches.json (optional, applied after Phase 5 audit)
  - data/fx_rates.json (fetched live if missing or when --refresh-fx is passed)

Writes:
  - data/fx_rates.json
  - data/global_ai_pricing.csv
  - data/global_ai_pricing.json
  - data/analysis_summary.json
  - data/phase5_targets.json
"""

import argparse
import csv
import glob
import json
import math
import sys
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"

FX_PATH = DATA_DIR / "fx_rates.json"
CSV_OUT = DATA_DIR / "global_ai_pricing.csv"
JSON_OUT = DATA_DIR / "global_ai_pricing.json"
SUMMARY_OUT = DATA_DIR / "analysis_summary.json"
TARGETS_OUT = DATA_DIR / "phase5_targets.json"
PATCHES_PATH = RAW_DIR / "verification_patches.json"

CSV_COLUMNS = [
    "country_name",
    "iso2",
    "region",
    "company",
    "tier_group",
    "plan_name",
    "channel",
    "billing_cycle",
    "local_currency",
    "local_price",
    "tax_status",
    "eur_equivalent",
    "usd_equivalent",
    "per_user_eur_6split",
    "availability_status",
    "source_url",
    "verified_date",
    "notes",
]

US_BASELINES_USD = {
    ("Google", "Pro"): 19.99,
    ("Google", "Max_5x"): 99.99,
    ("Google", "Ultra_20x"): 199.99,
    ("OpenAI", "Pro"): 20.00,
    ("OpenAI", "Max_5x"): 100.00,
    ("OpenAI", "Ultra_20x"): 200.00,
    ("OpenAI", "Pro_500_Appendix"): 500.00,
    ("Anthropic", "Pro"): 20.00,
    ("Anthropic", "Max_5x"): 100.00,
    ("Anthropic", "Ultra_20x"): 200.00,
}

ALLOWED_CHANNELS = {"web", "ios_app_store"}
CORE_TIERS = ["Pro", "Max_5x", "Ultra_20x"]
COMPANIES = ["Google", "OpenAI", "Anthropic"]


def _http_get_json(url: str, timeout: int = 15) -> Dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "global-ai-pricing-audit/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_live_fx_rates(save_path: Path = FX_PATH) -> Dict[str, Any]:
    """Fetch live mid-market FX rates (USD base) with ECB cross-check and fallback."""
    primary_url = "https://open.er-api.com/v6/latest/USD"
    ecb_url = "https://api.frankfurter.dev/v1/latest?base=USD"
    fallback_url = "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/usd.json"

    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    primary = _http_get_json(primary_url)
    rates: Dict[str, float] = {k.upper(): float(v) for k, v in primary.get("rates", {}).items()}
    rates["USD"] = 1.0

    # Cross-check major currencies against ECB via Frankfurter
    ecb_check: Dict[str, Any] = {}
    try:
        ecb = _http_get_json(ecb_url)
        ecb_rates = ecb.get("rates", {})
        ecb_check = {
            "source_url": ecb_url,
            "ecb_date": ecb.get("date"),
            "eur_per_usd_ecb": ecb_rates.get("EUR"),
            "eur_per_usd_primary": rates.get("EUR"),
            "eur_diff_pct": round(
                abs(rates.get("EUR", 0) - float(ecb_rates.get("EUR", 0))) / float(ecb_rates.get("EUR", 1)) * 100, 4
            )
            if ecb_rates.get("EUR")
            else None,
        }
    except Exception as exc:
        ecb_check = {"error": str(exc)}

    # Supplement any missing minor ISO-4217 currencies from fawazahmed0 currency-api
    fallback_added = []
    try:
        fb = _http_get_json(fallback_url)
        fb_rates = fb.get("usd", {})
        for code, val in fb_rates.items():
            c = code.upper()
            if len(c) == 3 and c.isalpha() and c not in rates and isinstance(val, (int, float)) and val > 0:
                rates[c] = float(val)
                fallback_added.append(c)
    except Exception:
        pass

    payload = {
        "fetched_at_utc": fetched_at,
        "base_currency": "USD",
        "primary_source_url": primary_url,
        "primary_provider_update_utc": primary.get("time_last_update_utc"),
        "ecb_cross_check": ecb_check,
        "fallback_source_url": fallback_url,
        "fallback_currencies_added_count": len(fallback_added),
        "currency_count": len(rates),
        "rates_per_usd": dict(sorted(rates.items())),
    }
    save_path.parent.mkdir(parents=True, exist_ok=True)
    with open(save_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return payload


def load_fx_rates(refresh: bool = False) -> Dict[str, Any]:
    if refresh or not FX_PATH.exists():
        return fetch_live_fx_rates(FX_PATH)
    with open(FX_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def normalize_str(val: Any) -> str:
    if val is None:
        return ""
    return str(val).strip()


def parse_price(val: Any) -> Optional[float]:
    if val is None or val == "":
        return None
    try:
        f = float(val)
        if math.isnan(f) or math.isinf(f) or f <= 0:
            return None
        return round(f, 4)
    except (ValueError, TypeError):
        return None


def record_key(rec: Dict[str, Any]) -> Tuple[str, str, str, str, str]:
    return (
        normalize_str(rec.get("iso2")).upper(),
        normalize_str(rec.get("company")),
        normalize_str(rec.get("tier_group")),
        normalize_str(rec.get("channel")).lower(),
        normalize_str(rec.get("billing_cycle")).lower(),
    )


def load_and_merge_raw_records() -> Tuple[List[Dict[str, Any]], List[str], int]:
    raw_files = sorted(glob.glob(str(RAW_DIR / "prices_*.json")))
    merged: Dict[Tuple[str, str, str, str, str], Dict[str, Any]] = {}
    loaded_files = []
    excluded_google_play = 0

    for fp in raw_files:
        with open(fp, "r", encoding="utf-8") as f:
            data = json.load(f)
        loaded_files.append(Path(fp).name)
        recs = data.get("records", data) if isinstance(data, dict) else data
        for rec in recs:
            ch = normalize_str(rec.get("channel")).lower() or "web"
            if ch not in ALLOWED_CHANNELS:
                if ch == "google_play":
                    excluded_google_play += 1
                continue
            key = record_key(rec)
            # Prefer VERIFIED over UNVERIFIED/NOT_AVAILABLE on duplicate keys
            if key in merged:
                existing = merged[key]
                priority = {"VERIFIED": 4, "ENTRY_TIER_ONLY": 3, "NOT_AVAILABLE": 2, "UNVERIFIED": 1}
                if priority.get(rec.get("availability_status", ""), 0) > priority.get(
                    existing.get("availability_status", ""), 0
                ):
                    merged[key] = rec
            else:
                merged[key] = rec

    # Apply Phase 5 verification patches if present
    if PATCHES_PATH.exists():
        with open(PATCHES_PATH, "r", encoding="utf-8") as f:
            patches = json.load(f)
        patch_list = patches.get("patches", patches) if isinstance(patches, dict) else patches
        for p in patch_list:
            ch = normalize_str(p.get("channel")).lower() or "web"
            if ch not in ALLOWED_CHANNELS:
                continue
            key = record_key(p)
            action = p.get("action", "upsert")
            if action == "delete":
                merged.pop(key, None)
            elif key in merged:
                merged[key].update({k: v for k, v in p.items() if k != "action" and v is not None})
            else:
                new_rec = {k: v for k, v in p.items() if k != "action"}
                merged[key] = new_rec
        loaded_files.append(PATCHES_PATH.name)

    return list(merged.values()), loaded_files, excluded_google_play


def convert_and_enrich(records: List[Dict[str, Any]], fx_data: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], List[str]]:
    rates = fx_data["rates_per_usd"]
    eur_per_usd = float(rates["EUR"])
    missing_currencies = set()
    normalized = []

    for rec in records:
        iso2 = normalize_str(rec.get("iso2")).upper()
        company = normalize_str(rec.get("company"))
        tier_group = normalize_str(rec.get("tier_group"))
        channel = normalize_str(rec.get("channel")).lower() or "web"
        billing_cycle = normalize_str(rec.get("billing_cycle")).lower() or "monthly"
        currency = normalize_str(rec.get("local_currency")).upper()
        status = normalize_str(rec.get("availability_status")).upper() or "UNVERIFIED"
        local_price = parse_price(rec.get("local_price"))

        # Enforce zero-invention: only VERIFIED records carry computed FX equivalents
        usd_eq: Optional[float] = None
        eur_eq: Optional[float] = None
        per_user_6: Optional[float] = None

        if status == "VERIFIED" and local_price is not None and currency:
            rate = rates.get(currency)
            if rate is None or rate <= 0:
                missing_currencies.add(currency)
            else:
                monthly_local = local_price / 12.0 if billing_cycle == "annual" else local_price
                usd_val = monthly_local / float(rate)
                eur_val = usd_val * eur_per_usd
                usd_eq = round(usd_val, 2)
                eur_eq = round(eur_val, 2)
                if company == "Google" and tier_group in CORE_TIERS:
                    per_user_6 = round(eur_val / 6.0, 2)
        elif status != "VERIFIED":
            local_price = None

        row = {
            "country_name": normalize_str(rec.get("country_name")),
            "iso2": iso2,
            "region": normalize_str(rec.get("region")),
            "company": company,
            "tier_group": tier_group,
            "plan_name": normalize_str(rec.get("plan_name")),
            "channel": channel,
            "billing_cycle": billing_cycle,
            "local_currency": currency,
            "local_price": local_price,
            "tax_status": normalize_str(rec.get("tax_status")).lower() or "unknown",
            "eur_equivalent": eur_eq,
            "usd_equivalent": usd_eq,
            "per_user_eur_6split": per_user_6,
            "availability_status": status,
            "source_url": normalize_str(rec.get("source_url")),
            "verified_date": normalize_str(rec.get("verified_date")) or "2026-12-10",
            "notes": normalize_str(rec.get("notes")),
        }
        normalized.append(row)

    normalized.sort(key=lambda r: (r["region"], r["country_name"], r["company"], r["tier_group"], r["channel"], r["billing_cycle"]))
    return normalized, sorted(missing_currencies)


def write_master_datasets(rows: List[Dict[str, Any]]) -> None:
    with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for r in rows:
            out_r = {k: ("" if r[k] is None else r[k]) for k in CSV_COLUMNS}
            writer.writerow(out_r)

    with open(JSON_OUT, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)


def analyze(rows: List[Dict[str, Any]], fx_data: Dict[str, Any], loaded_files: List[str], missing_currencies: List[str], excluded_google_play: int = 0) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    # 1. Coverage summary
    coverage_by_company = defaultdict(lambda: defaultdict(int))
    country_set = set()
    countries_by_company_status = defaultdict(lambda: defaultdict(set))

    for r in rows:
        country_set.add(r["iso2"])
        coverage_by_company[r["company"]][r["availability_status"]] += 1
        if r["channel"] == "web" and r["billing_cycle"] == "monthly" and r["tier_group"] in CORE_TIERS:
            countries_by_company_status[r["company"]][r["availability_status"]].add(r["iso2"])

    # 2. Best official channel per (iso2, company, tier_group) across verified rows
    # Keep both monthly-only best channel and overall (including annual) best channel
    by_cct_monthly = defaultdict(list)
    by_cct_all = defaultdict(list)
    by_cct_cycle_channels = defaultdict(list)

    for r in rows:
        if r["availability_status"] == "VERIFIED" and r["eur_equivalent"] is not None:
            k = (r["iso2"], r["company"], r["tier_group"])
            by_cct_all[k].append(r)
            if r["billing_cycle"] == "monthly":
                by_cct_monthly[k].append(r)
            by_cct_cycle_channels[(r["iso2"], r["company"], r["tier_group"], r["billing_cycle"])].append(r)

    best_channel_monthly = {}
    for k, rlist in by_cct_monthly.items():
        rlist_sorted = sorted(rlist, key=lambda x: (x["eur_equivalent"], 0 if x["channel"] == "web" else 1))
        best_channel_monthly[k] = rlist_sorted[0]

    best_channel_overall = {}
    for k, rlist in by_cct_all.items():
        rlist_sorted = sorted(rlist, key=lambda x: (x["eur_equivalent"], 0 if x["channel"] == "web" else 1))
        best_channel_overall[k] = rlist_sorted[0]

    # 3. Channel Arbitrage Gaps > 10% (same country, company, tier, billing_cycle across channels)
    channel_arbitrage_gt10 = []
    for (iso2, company, tier, cycle), rlist in by_cct_cycle_channels.items():
        if len(rlist) < 2:
            continue
        rlist_sorted = sorted(rlist, key=lambda x: x["eur_equivalent"])
        cheapest = rlist_sorted[0]
        priciest = rlist_sorted[-1]
        if cheapest["eur_equivalent"] > 0:
            gap_pct = round((priciest["eur_equivalent"] - cheapest["eur_equivalent"]) / cheapest["eur_equivalent"] * 100.0, 2)
            if gap_pct > 10.0:
                channel_arbitrage_gt10.append({
                    "country_name": cheapest["country_name"],
                    "iso2": iso2,
                    "region": cheapest["region"],
                    "company": company,
                    "tier_group": tier,
                    "billing_cycle": cycle,
                    "cheapest_channel": cheapest["channel"],
                    "cheapest_local": f"{cheapest['local_currency']} {cheapest['local_price']}",
                    "cheapest_eur": cheapest["eur_equivalent"],
                    "priciest_channel": priciest["channel"],
                    "priciest_local": f"{priciest['local_currency']} {priciest['local_price']}",
                    "priciest_eur": priciest["eur_equivalent"],
                    "gap_pct": gap_pct,
                    "all_channels": [
                        {
                            "channel": x["channel"],
                            "local_currency": x["local_currency"],
                            "local_price": x["local_price"],
                            "eur_equivalent": x["eur_equivalent"],
                            "usd_equivalent": x["usd_equivalent"],
                            "source_url": x["source_url"],
                        }
                        for x in rlist_sorted
                    ],
                })
    channel_arbitrage_gt10.sort(key=lambda x: -x["gap_pct"])

    # 4. Global Top 15 Cheapest & Top 10 Most Expensive per Brand & Tier (using best official monthly channel per country)
    rankings: Dict[str, Dict[str, Any]] = {}
    top15_verify_targets = []

    for company in COMPANIES:
        rankings[company] = {}
        tiers_for_co = CORE_TIERS + (["Pro_500_Appendix"] if company == "OpenAI" else [])
        for tier in tiers_for_co:
            entries = [
                rec for (iso2, co, tg), rec in best_channel_monthly.items()
                if co == company and tg == tier
            ]
            # Sort cheapest first; tie-break by localized currency before USD-billed, then country name
            entries_asc = sorted(
                entries,
                key=lambda x: (x["eur_equivalent"], 0 if x["local_currency"] != "USD" else 1, x["country_name"]),
            )
            entries_desc = sorted(
                entries,
                key=lambda x: (-x["eur_equivalent"], x["country_name"]),
            )
            top15_cheap = entries_asc[:15]
            top10_exp = entries_desc[:10]

            # Also track localized-only rankings (excluding pure USD-billed non-US markets)
            localized_entries = [
                x for x in entries_asc
                if not (x["local_currency"] == "USD" and x["iso2"] not in ("US", "PR", "EC", "SV", "PA", "ZW", "TL", "FM", "MH", "PW"))
            ]

            rankings[company][tier] = {
                "verified_country_count": len(entries),
                "localized_country_count": len(localized_entries),
                "best_value_country": top15_cheap[0] if top15_cheap else None,
                "most_expensive_country": top10_exp[0] if top10_exp else None,
                "top_15_cheapest": top15_cheap,
                "top_10_most_expensive": top10_exp,
                "top_15_cheapest_localized": localized_entries[:15],
            }
            if tier in CORE_TIERS:
                for rank_idx, item in enumerate(top15_cheap, 1):
                    top15_verify_targets.append({
                        "rank": rank_idx,
                        "company": company,
                        "tier_group": tier,
                        "country_name": item["country_name"],
                        "iso2": item["iso2"],
                        "channel": item["channel"],
                        "billing_cycle": item["billing_cycle"],
                        "local_currency": item["local_currency"],
                        "local_price": item["local_price"],
                        "eur_equivalent": item["eur_equivalent"],
                        "usd_equivalent": item["usd_equivalent"],
                        "tax_status": item["tax_status"],
                        "source_url": item["source_url"],
                        "notes": item["notes"],
                    })

    # 5. Effective per-person cost for Google AI plans (1, 2, 4, 6 users) vs individual OpenAI/Anthropic
    family_split_comparisons = []
    # Build per-country comparison for every country with at least 1 verified Google tier
    all_iso2s = sorted({r["iso2"] for r in rows if r["availability_status"] == "VERIFIED"})
    best_brand_per_country = []

    for iso2 in all_iso2s:
        sample_row = next(r for r in rows if r["iso2"] == iso2)
        c_entry = {
            "country_name": sample_row["country_name"],
            "iso2": iso2,
            "region": sample_row["region"],
            "tiers": {},
        }
        for tier in CORE_TIERS:
            prices = {}
            for co in COMPANIES:
                rec = best_channel_monthly.get((iso2, co, tier))
                if rec:
                    prices[co] = {
                        "eur": rec["eur_equivalent"],
                        "usd": rec["usd_equivalent"],
                        "local": f"{rec['local_currency']} {rec['local_price']}",
                        "channel": rec["channel"],
                        "tax_status": rec["tax_status"],
                    }
            if prices:
                cheapest_1user_co = min(prices.keys(), key=lambda c: prices[c]["eur"])
                effective_6split = {}
                for co, p in prices.items():
                    effective_6split[co] = round(p["eur"] / 6.0, 2) if co == "Google" else p["eur"]
                cheapest_6split_co = min(effective_6split.keys(), key=lambda c: effective_6split[c])
                c_entry["tiers"][tier] = {
                    "prices": prices,
                    "best_1user_brand": cheapest_1user_co,
                    "best_1user_eur": prices[cheapest_1user_co]["eur"],
                    "best_6split_brand": cheapest_6split_co,
                    "best_6split_eur_per_user": effective_6split[cheapest_6split_co],
                }

                if "Google" in prices:
                    g_eur = prices["Google"]["eur"]
                    family_split_comparisons.append({
                        "country_name": sample_row["country_name"],
                        "iso2": iso2,
                        "region": sample_row["region"],
                        "tier_group": tier,
                        "google_1user_eur": g_eur,
                        "google_2user_eur": round(g_eur / 2.0, 2),
                        "google_4user_eur": round(g_eur / 4.0, 2),
                        "google_6user_eur": round(g_eur / 6.0, 2),
                        "openai_1user_eur": prices.get("OpenAI", {}).get("eur"),
                        "anthropic_1user_eur": prices.get("Anthropic", {}).get("eur"),
                    })
        if c_entry["tiers"]:
            best_brand_per_country.append(c_entry)

    # 6. Automated Sanity Checks
    anomalies_deviation_gt40 = []
    anomalies_tier_inversions = []

    for r in rows:
        if r["availability_status"] != "VERIFIED" or r["usd_equivalent"] is None:
            continue
        baseline = US_BASELINES_USD.get((r["company"], r["tier_group"]))
        if baseline:
            dev_pct = round((r["usd_equivalent"] - baseline) / baseline * 100.0, 2)
            if abs(dev_pct) > 40.0:
                anomalies_deviation_gt40.append({
                    "anomaly_type": "US_BASELINE_DEVIATION_GT40",
                    "country_name": r["country_name"],
                    "iso2": r["iso2"],
                    "company": r["company"],
                    "tier_group": r["tier_group"],
                    "channel": r["channel"],
                    "billing_cycle": r["billing_cycle"],
                    "local_currency": r["local_currency"],
                    "local_price": r["local_price"],
                    "usd_equivalent": r["usd_equivalent"],
                    "eur_equivalent": r["eur_equivalent"],
                    "us_baseline_usd": baseline,
                    "deviation_pct": dev_pct,
                    "source_url": r["source_url"],
                    "notes": r["notes"],
                })

    # Check tier inversions within same (iso2, company, channel, billing_cycle)
    grouped_for_inversion = defaultdict(dict)
    for r in rows:
        if r["availability_status"] == "VERIFIED" and r["usd_equivalent"] is not None:
            grouped_for_inversion[(r["iso2"], r["company"], r["channel"], r["billing_cycle"])][r["tier_group"]] = r

    for (iso2, company, channel, cycle), tmap in grouped_for_inversion.items():
        p_pro = tmap.get("Pro")
        p_max = tmap.get("Max_5x")
        p_ultra = tmap.get("Ultra_20x")
        if p_pro and p_max and p_max["usd_equivalent"] <= p_pro["usd_equivalent"]:
            anomalies_tier_inversions.append({
                "anomaly_type": "MAX_LTE_PRO",
                "country_name": p_pro["country_name"],
                "iso2": iso2,
                "company": company,
                "channel": channel,
                "billing_cycle": cycle,
                "pro_usd": p_pro["usd_equivalent"],
                "max_usd": p_max["usd_equivalent"],
            })
        if p_max and p_ultra and p_ultra["usd_equivalent"] < (1.99 * p_max["usd_equivalent"] * 0.99):
            # Flag whenever Ultra 20x costs less than ~2x Max 5x (using 1.95 threshold or exact < 2x)
            if p_ultra["usd_equivalent"] < 2.0 * p_max["usd_equivalent"] - 0.05:
                anomalies_tier_inversions.append({
                    "anomaly_type": "ULTRA_LT_2X_MAX",
                    "country_name": p_max["country_name"],
                    "iso2": iso2,
                    "company": company,
                    "channel": channel,
                    "billing_cycle": cycle,
                    "max_local": f"{p_max['local_currency']} {p_max['local_price']}",
                    "ultra_local": f"{p_ultra['local_currency']} {p_ultra['local_price']}",
                    "max_usd": p_max["usd_equivalent"],
                    "ultra_usd": p_ultra["usd_equivalent"],
                    "ratio": round(p_ultra["usd_equivalent"] / p_max["usd_equivalent"], 3),
                })

    summary = {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fx_timestamp_utc": fx_data.get("fetched_at_utc"),
        "eur_per_usd": fx_data["rates_per_usd"].get("EUR"),
        "fx_assumption": "Revolut Ultra (0% FX fee, 0% weekend markup, mid-market proxy; minor spreads possible on exotic/illiquid currencies)",
        "included_channels": sorted(ALLOWED_CHANNELS),
        "excluded_google_play_records": excluded_google_play,
        "loaded_source_files": loaded_files,
        "missing_fx_currencies": missing_currencies,
        "total_unique_countries_in_dataset": len(country_set),
        "total_records": len(rows),
        "coverage_by_company_records": {k: dict(v) for k, v in coverage_by_company.items()},
        "coverage_by_company_countries_web_monthly": {
            co: {st: len(s) for st, s in smap.items()}
            for co, smap in countries_by_company_status.items()
        },
        "rankings": rankings,
        "channel_arbitrage_gt10": channel_arbitrage_gt10,
        "family_split_comparisons": family_split_comparisons,
        "best_brand_per_country": best_brand_per_country,
        "sanity_checks": {
            "deviation_gt40_count": len(anomalies_deviation_gt40),
            "tier_inversion_count": len(anomalies_tier_inversions),
            "deviations_gt40": sorted(anomalies_deviation_gt40, key=lambda x: x["deviation_pct"]),
            "tier_inversions": anomalies_tier_inversions,
        },
    }

    phase5_targets = {
        "generated_at_utc": summary["generated_at_utc"],
        "top_15_cheapest_targets": top15_verify_targets,
        "deviations_gt40": summary["sanity_checks"]["deviations_gt40"],
        "tier_inversions": summary["sanity_checks"]["tier_inversions"],
        "channel_arbitrage_gt10": channel_arbitrage_gt10,
    }
    return summary, phase5_targets


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze global consumer AI subscription pricing.")
    parser.add_argument("--refresh-fx", action="store_true", help="Fetch fresh live mid-market FX rates.")
    parser.add_argument("--fetch-fx-only", action="store_true", help="Only fetch and save data/fx_rates.json.")
    args = parser.parse_args()

    fx_data = load_fx_rates(refresh=args.refresh_fx or args.fetch_fx_only)
    print(f"FX rates loaded: {fx_data['currency_count']} currencies (EUR/USD={fx_data['rates_per_usd'].get('EUR')}, fetched={fx_data['fetched_at_utc']})")

    if args.fetch_fx_only:
        return

    raw_records, loaded_files, excluded_gp = load_and_merge_raw_records()
    if not raw_records:
        print("No raw pricing files found in data/raw/prices_*.json.", file=sys.stderr)
        sys.exit(1)

    normalized, missing_currencies = convert_and_enrich(raw_records, fx_data)
    write_master_datasets(normalized)
    summary, phase5_targets = analyze(normalized, fx_data, loaded_files, missing_currencies, excluded_gp)

    with open(SUMMARY_OUT, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    with open(TARGETS_OUT, "w", encoding="utf-8") as f:
        json.dump(phase5_targets, f, indent=2, ensure_ascii=False)

    print(f"Merged {len(normalized)} normalized records (excluded {excluded_gp} google_play rows) across {summary['total_unique_countries_in_dataset']} countries from {len(loaded_files)} files.")
    print(f"Missing FX currencies: {missing_currencies or 'None'}")
    print(f"Channel arbitrage gaps >10%: {len(summary['channel_arbitrage_gt10'])}")
    print(f"Sanity flags -> >40% US deviations: {summary['sanity_checks']['deviation_gt40_count']}, tier inversions: {summary['sanity_checks']['tier_inversion_count']}")
    for co in COMPANIES:
        print(f"  {co} record counts: {summary['coverage_by_company_records'].get(co, {})}")
        for tier in CORE_TIERS:
            rinfo = summary["rankings"][co][tier]
            bv = rinfo["best_value_country"]
            if bv:
                print(f"    {co} {tier}: {rinfo['verified_country_count']} verified ({rinfo['localized_country_count']} localized) | Best: {bv['country_name']} ({bv['local_currency']} {bv['local_price']} = EUR {bv['eur_equivalent']}/mo via {bv['channel']})")


if __name__ == "__main__":
    main()
