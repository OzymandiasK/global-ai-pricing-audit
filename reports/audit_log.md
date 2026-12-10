# Global AI Pricing Audit Log & Methodology Provenance

- **Execution Timestamp (UTC):** `2026-12-10T19:26:46Z`
- **FX Snapshot Timestamp (UTC):** `2026-12-10T18:49:16Z`
- **Included Channels:** `web`, `ios_app_store` *(Google Play `google_play` explicitly excluded: `431` raw records filtered out)*
- **FX Presentation Basis:** EUR only in reports & HTML dashboard under **Revolut Ultra** terms (`0%` FX fee, `0%` weekend markup, mid-market proxy; note minor Revolut execution spreads on illiquid/exotic currencies).
- **Phase 5 Second-Source Re-Verification:** Skipped per user instruction (`2026-12-10`). All automated Phase 3 sanity flags are preserved transparently below.

## 1. Live Mid-Market FX Provenance

- **Primary Feed:** `https://open.er-api.com/v6/latest/USD` (Provider update: `Thu, 10 Dec 2026 00:02:32 +0000`)
- **ECB Cross-Check:** `https://api.frankfurter.dev/v1/latest?base=USD` (ECB date: `2026-12-10`, `EUR/USD` primary `0.919055` vs. ECB `0.92123`, difference `0.2361%`)
- **Fallback Feed:** `https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/usd.json` (`124` additional minor currencies supplemented; total `290` currencies, `0` missing currencies)

### Selected Benchmark FX Rates (Units per 1 EUR & Units per 1 USD)

| Currency | Units per 1 EUR | Spread / Settlement Note |
| :--- | :-: | :--- |
| `USD` | `1.0881` | Major liquid currency — tight Revolut Ultra spread |
| `GBP` | `0.8342` | Major liquid currency — tight Revolut Ultra spread |
| `CHF` | `0.9295` | Major liquid currency — tight Revolut Ultra spread |
| `JPY` | `175.3073` | Major liquid currency — tight Revolut Ultra spread |
| `CAD` | `1.5536` | Major liquid currency — tight Revolut Ultra spread |
| `AUD` | `1.6497` | Major liquid currency — tight Revolut Ultra spread |
| `BRL` | `6.1910` | Emerging market — minor Revolut spread possible; IOF applies on Brazilian cards |
| `INR` | `100.8008` | Emerging market — minor Revolut spread possible |
| `IDR` | `19,981.4411` | Emerging market — minor Revolut spread possible |
| `PHP` | `69.8416` | Emerging market — minor Revolut spread possible |
| `TRY` | `55.5948` | High-volatility exotic — wider Revolut spread possible |
| `EGP` | `58.8347` | Exotic/managed currency — wider Revolut spread possible |
| `PKR` | `300.5791` | Exotic/illiquid currency — wider Revolut spread possible |
| `NGN` | `1,495.6680` | Exotic/illiquid currency — wider Revolut spread possible |
| `ARS` | `1,767.5073` | Exotic/capital-controlled — official vs. card MEP/turista rate spread |
| `BOB` | `13.1646` | CRITICAL CAVEAT: Mid-market feed (~12.10 BOB/USD) vs. legacy official peg (6.91 BOB/USD) |

## 2. Coverage Counts by Provider (Web + iOS App Store Only)

### Normalized Records by Availability Status

| Provider | VERIFIED | UNVERIFIED | NOT_AVAILABLE | ENTRY_TIER_ONLY | Total Records |
| :--- | :-: | :-: | :-: | :-: | :-: |
| **Google** | 785 | 27 | 168 | 24 | **1,004** |
| **OpenAI** | 1,297 | 150 | 43 | 0 | **1,490** |
| **Anthropic** | 1,478 | 4 | 18 | 0 | **1,500** |

### Unique Countries Covered (Core Tiers, Monthly Web/iOS Best Channel)

| Provider | Pro Verified (Localized) | Max 5x Verified (Localized) | Ultra 20x Verified (Localized) |
| :--- | :-: | :-: | :-: |
| **Google** | 159 (82) | 143 (91) | 150 (90) |
| **OpenAI** | 204 (76) | 203 (76) | 204 (76) |
| **Anthropic** | 213 (47) | 213 (40) | 213 (40) |

## 3. Automated Sanity Checks & Flagged Anomalies

- **Entries deviating >40% from US baseline:** `137`
- **Tier ratio flags (`Ultra 20x < 2x Max 5x` or `Max <= Pro`):** `63`
- **Web vs. iOS Channel Arbitrage >10%:** `515`

### Key Analytical Explanations for Flagged Clusters

1. **Anthropic iOS App Store +40% to +77% Flags (127 of 137 >40% deviations):** Anthropic passes Apple's ~30% IAP fee onto iOS users for Claude Max and Claude Ultra, and App Store prices are VAT-inclusive (e.g., €149.99 / €299.99 in Eurozone vs. €90 / €180 ex-VAT on Web). These flags represent genuine structural App Store markups + VAT compounding rather than scraping bugs.
2. **Bolivia Google AI (`BOB 139.99` / `BOB 1,399.99`, -42% vs. US):** Google prices Bolivia near the official pegged rate (`~6.91 BOB/USD`), whereas open mid-market FX feeds reflect market stress (~`12.10 BOB/USD`). Realized EUR cost via Revolut Ultra depends on whether card settlement clears at the official central bank rate or market FX.
3. **OpenAI Pro 100 vs. Pro 200 Ratios < 2.0x (Japan, India, Philippines, Indonesia, Pakistan, Vietnam, South Korea, etc.):** OpenAI launched ChatGPT Pro 200 earlier at older FX brackets (e.g., `JPY 30,000`, `INR 19,900`, `PHP 9,990`) and subsequently introduced Pro 100 in 2026 at updated/stronger-dollar FX tiers (`JPY 16,800`, `INR 10,699`, `PHP 6,490`), producing genuine ratios between `1.54x` and `1.94x`.
4. **South Asia Google AI Ultra 5x (Bangladesh `BDT 8,100`, Sri Lanka `LKR 22,875`, India `INR 6,500`, Pakistan `PKR 21,999`):** Note that Phase 5 second-source verification was skipped per user instruction; confirm at checkout whether Google displays an introductory promotional discount (e.g., 3-month promo) vs. ongoing standard renewal pricing in South Asian markets.
5. **Colombia OpenAI (`COP 99,900` / `COP 999,900`, +42.8%) & Kenya Google (`KES 3,700` / `KES 37,000`, +42.3%):** Reflect local FX appreciation since static local SKU prices were set plus local VAT inclusion (19% Colombia IVA / 16% Kenya VAT).

### Sample Flagged >40% Deviations (Extreme Low & Extreme High)

| Country | Brand | Tier | Channel | Local Billed | EUR / mo | Deviation vs. US Baseline |
| :--- | :--- | :--- | :--- | :--- | :-: | :-: |
| Bolivia (BO) | Google | Ultra_20x | Web | BOB 1,399.99 | €106.34 | **-42.1%** |
| Bolivia (BO) | Google | Pro | Web | BOB 139.99 | €10.63 | **-42.1%** |
| Brazil (BR) | Anthropic | Max_5x | Apple App Store (iOS) | BRL 799.90 | €129.20 | **+40.6%** |
| Kenya (KE) | Google | Ultra_20x | Web | KES 37,000 | €261.43 | **+42.2%** |
| Romania (RO) | Anthropic | Max_5x | Apple App Store (iOS) | RON 699.99 | €130.79 | **+42.3%** |
| Kenya (KE) | Google | Pro | Web | KES 3,700 | €26.14 | **+42.3%** |
| Colombia (CO) | Anthropic | Pro | Apple App Store (iOS) | COP 99,900 | €26.25 | **+42.8%** |
| Colombia (CO) | OpenAI | Pro | Apple App Store (iOS) | COP 99,900 | €26.25 | **+42.8%** |
| Colombia (CO) | OpenAI | Pro | Web | COP 99,900 | €26.25 | **+42.8%** |
| Colombia (CO) | OpenAI | Ultra_20x | Apple App Store (iOS) | COP 999,900 | €262.72 | **+42.9%** |
| Slovakia (SK) | Anthropic | Ultra_20x | Apple App Store (iOS) | EUR 299.99 | €299.99 | **+63.2%** |
| Slovenia (SI) | Anthropic | Ultra_20x | Apple App Store (iOS) | EUR 299.99 | €299.99 | **+63.2%** |
| Spain (ES) | Anthropic | Ultra_20x | Apple App Store (iOS) | EUR 299.99 | €299.99 | **+63.2%** |
| Mayotte (YT) | Anthropic | Ultra_20x | Apple App Store (iOS) | EUR 299.99 | €299.99 | **+63.2%** |
| Réunion (RE) | Anthropic | Ultra_20x | Apple App Store (iOS) | EUR 299.99 | €299.99 | **+63.2%** |
| South Korea (KR) | Anthropic | Ultra_20x | Apple App Store (iOS) | KRW 449,000 | €312.79 | **+70.2%** |
| Colombia (CO) | Anthropic | Max_5x | Apple App Store (iOS) | COP 599,900 | €157.62 | **+71.5%** |
| Colombia (CO) | Anthropic | Ultra_20x | Apple App Store (iOS) | COP 1,199,900 | €315.27 | **+71.5%** |
| Peru (PE) | Anthropic | Max_5x | Apple App Store (iOS) | PEN 599.90 | €159.08 | **+73.1%** |
| Hungary (HU) | Anthropic | Max_5x | Apple App Store (iOS) | HUF 59,990 | €163.04 | **+77.4%** |

## 4. Remaining Data Gaps & Limitations

- **Unverified Entries:** Where no authoritative public source confirmed an exact localized Web or iOS App Store price (principally OpenAI Pro 100/200/500 in a subset of newly localized markets, totaling `150` OpenAI, `27` Google, and `4` Anthropic rows), values remain strictly `UNVERIFIED` with zero interpolation.
- **Pre-Tax vs. Tax-Inclusive Checkout Variance:** US (`varies_by_state`), Canada (`tax_exclusive`), and Anthropic Eurozone Web (`€18 / €90 / €180`, `tax_exclusive`) add local sales tax / VAT at checkout. Always factor local VAT (e.g., 19–27% in the EU) when comparing pre-VAT Web rows against `tax_inclusive` localized markets.
- **Loaded Source Files:** `prices_africa.json`, `prices_asia_pacific_east_se.json`, `prices_asia_pacific_south_oceania.json`, `prices_europe_south_east.json`, `prices_europe_west_north.json`, `prices_latin_america_caribbean.json`, `prices_middle_east.json`, `prices_north_america.json`
