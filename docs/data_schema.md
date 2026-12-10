# Data Schema Specification

## 1. Master Country Manifest (`data/countries.json`)

```json
{
  "generated_at": "2026-12-10T00:00:00Z",
  "total_supported_countries": 219,
  "sources": {
    "google": ["..."],
    "openai": ["..."],
    "anthropic": ["..."]
  },
  "provider_billing_policies": {
    "google": "...",
    "openai": "...",
    "anthropic": "..."
  },
  "regions": {
    "Europe": [
      {
        "country_name": "Germany",
        "iso2": "DE",
        "local_currency": "EUR",
        "region": "Europe",
        "subregion": "europe_west_north",
        "supported_providers": {
          "google": "available | entry_only | partial_tiers | not_available | unverified",
          "openai": "available | entry_only | partial_tiers | not_available | unverified",
          "anthropic": "available | entry_only | partial_tiers | not_available | unverified"
        },
        "web_billing_currencies": {
          "google": "EUR",
          "openai": "EUR",
          "anthropic": "EUR"
        },
        "priority_localized": true,
        "notes": ""
      }
    ]
  },
  "excluded_reference": [
    {
      "country_name": "China (Mainland)",
      "iso2": "CN",
      "local_currency": "CNY",
      "region": "Asia-Pacific",
      "subregion": "asia_pacific_east_se",
      "excluded_by": ["google", "openai", "anthropic"],
      "reason": "..."
    }
  ]
}
```

## 2. Live FX Rates (`data/fx_rates.json`)

```json
{
  "fetched_at_utc": "2026-12-10T18:46:20Z",
  "base_currency": "USD",
  "source_url": "https://open.er-api.com/v6/latest/USD",
  "secondary_source_url": "...",
  "rates_per_usd": {
    "USD": 1.0,
    "EUR": 0.92
  }
}
```

## 3. Master Pricing Dataset (`data/global_ai_pricing.csv` & `.json`)

Exact 18 required columns:

| Column | Type | Allowed Values / Format |
| :--- | :--- | :--- |
| `country_name` | string | Standard English country/territory name |
| `iso2` | string | ISO-3166-1 alpha-2 uppercase code (e.g., `US`, `BR`, `JP`) |
| `region` | string | `Europe`, `North America`, `Latin America`, `Asia-Pacific`, `Middle East & Africa` |
| `company` | string | `Google`, `OpenAI`, `Anthropic` |
| `tier_group` | string | `Pro`, `Max_5x`, `Ultra_20x`, `Pro_500_Appendix` |
| `plan_name` | string | Canonical plan name (e.g., `Google AI Pro`, `ChatGPT Plus`, `Claude Ultra`) |
| `channel` | string | `web`, `ios_app_store`, `google_play` |
| `billing_cycle` | string | `monthly`, `annual` |
| `local_currency` | string | ISO-4217 currency code actually billed (e.g., `BRL`, `EUR`, `USD`) |
| `local_price` | float / empty | Numeric price billed per cycle (empty when `NOT_AVAILABLE` or `UNVERIFIED`) |
| `tax_status` | string | `tax_inclusive`, `tax_exclusive`, `varies_by_state`, `unknown` |
| `eur_equivalent` | float / empty | Monthly EUR equivalent (annual prices normalized to monthly `/ 12` for comparability, with full annual total noted) |
| `usd_equivalent` | float / empty | Monthly USD equivalent (annual prices normalized to monthly `/ 12`) |
| `per_user_eur_6split` | float / empty | For Google AI plans eligible for 6-member Google Family sharing: `eur_equivalent / 6`; empty for non-shareable individual OpenAI/Anthropic plans |
| `availability_status` | string | `VERIFIED`, `UNVERIFIED`, `NOT_AVAILABLE`, `ENTRY_TIER_ONLY` |
| `source_url` | string | Direct verifiable source URL (or `""` if none) |
| `verified_date` | string | `YYYY-MM-DD` (e.g., `2026-12-10`) |
| `notes` | string | Billing currency remarks, entry-tier availability, bundled perks, or Phase 5 verification notes |
