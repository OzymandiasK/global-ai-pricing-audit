# Decision Log & Changelog

## 2026-12-10 — Project Initialization & Canonical Tier Verification

### Decision 1: Project Directory Location
- Created standalone project at `/Users/alexk/Documents/DataScience/global-ai-pricing-audit/` in compliance with workspace rules.

### Decision 2: Live Plan Name Confirmation (December 2026)
Verified via web search before launching Phase 1/2 research agents:
- **Google:** `Google AI Pro` ($19.99/mo), `Google AI Ultra (5x)` ($99.99/mo), `Google AI Ultra (20x)` ($199.99/mo). Entry tier: `Google AI Plus` ($4.99/mo).
- **OpenAI:** `ChatGPT Plus` ($20/mo), `ChatGPT Pro 100` ($100/mo), `ChatGPT Pro 200` ($200/mo), plus `ChatGPT Pro 500` ($500/mo, recorded as `Pro_500_Appendix`). Entry tier: `ChatGPT Go` ($8/mo).
- **Anthropic:** `Claude Pro` ($20/mo or $17/mo billed annually at $200/yr), `Claude Max` (5x, $100/mo), `Claude Ultra` (formerly Max 20x, $200/mo).

### Decision 3: Annual Price Normalization Convention
- In `global_ai_pricing.csv` and `global_ai_pricing.json`, `local_price` stores the exact billed amount for the given `billing_cycle` (total annual fee when `billing_cycle == "annual"`, monthly fee when `billing_cycle == "monthly"`), while `eur_equivalent` and `usd_equivalent` normalize to **effective monthly cost** (`annual_total / 12` when `billing_cycle == "annual"`) so cross-cycle and cross-provider comparisons are apples-to-apples. The full annual charge is also preserved in `local_price` and `notes`.

### Decision 4: Billing Currency vs. Country Local Currency
- Where OpenAI, Anthropic, or Google bills a country in **USD** or **EUR** rather than the local national currency (common across Latin America, Africa, Middle East, and parts of Eastern Europe/Asia), `local_currency` reflects the **actual billed ISO-4217 currency** (e.g., `USD` or `EUR`) and `notes` explicitly records `"Billed in USD (local currency is XXX)"` so FX conversions are mathematically exact.

### Decision 5: Interactive HTML Dashboard Primary Deliverable & EUR-Only / Revolut Ultra FX Presentation (User Update)
- **Primary Deliverable:** `reports/dashboard.html` — a fully self-contained interactive HTML dashboard with filters, sortable rankings, interactive family-split calculator, channel arbitrage explorer, and 7-dimension subscription modalities guide.
- **EUR-Only Reporting & UI:** All report tables (`reports/global_comparison.md`, `reports/subscription_modalities.md`, `reports/audit_log.md`) and the interactive HTML dashboard (`reports/dashboard.html`) display converted prices strictly in **EUR** (no USD columns in reports/UI). Original local billing currency/price is retained alongside EUR equivalents for transparency. (`data/global_ai_pricing.csv` and `.json` retain the requested 18-column schema for downstream data science interoperability.)
- **FX Assumption — Revolut Ultra Terms:** EUR conversions assume payment via **Revolut Ultra** (0% FX conversion fee with unlimited weekday volume, 0% weekend markup), using live mid-market FX rates as a proxy. Reports and dashboard include an explicit methodology note that Revolut's live execution rate can carry minor spreads (typically ~0.1–0.5% on minor currencies and wider on illiquid/exotic currencies such as ARS, NGN, EGP, TRY, PKR, or UAH) relative to pure interbank mid-market rates.

### Decision 6: Exclude Google Play Channel (User Update)
- Excluded all `google_play` records from the normalized dataset (`data/global_ai_pricing.csv` / `.json`), quantitative rankings, channel-arbitrage comparisons, and interactive HTML dashboard.
- All comparisons and channel-arbitrage analysis evaluate **Web (`web`) vs. Apple App Store (`ios_app_store`)** exclusively. (Raw regional files under `data/raw/` remain untouched as audit trail; the exact count of excluded `google_play` raw rows is logged in `data/analysis_summary.json` and `reports/audit_log.md`.)

### Decision 7: Skip Phase 5 Second-Source Verification (User Update)
- Per user instruction ("No need for second source verification"), Phase 5 second-source re-verification workflow was terminated and skipped. All automated Phase 3 sanity flags (`>40%` deviations from US baseline, tier inversions, and Web vs. iOS channel gaps `>10%`) remain transparently documented in `reports/audit_log.md` and flagged inside the interactive dashboard so the reader can inspect caveats (such as Bolivia official vs. parallel BOB FX rate, Anthropic pre-VAT EU display prices vs. VAT-inclusive iOS prices, and OpenAI Pro 100 vs. Pro 200 FX-vintage spreads) directly.

### Decision 8: GitHub Pages Publishing
- Published the repository publicly to `https://github.com/OzymandiasK/global-ai-pricing-audit` with `reports/dashboard.html` mirrored to root `index.html` and `.nojekyll` enabled for static GitHub Pages hosting at `https://ozymandiask.github.io/global-ai-pricing-audit/`.

---

## 2026-12-11 — Stack & Combo Lab Tab & Plan Perks Catalog

### Decision 9: Structured Plan Perks Catalog (`data/plan_perks.json`)
- Added `data/plan_perks.json` (`schema_version: "1.0"`) cataloging verified 2026 consumer capabilities across all 10 `(company, tier_group)` keys (`Google|Pro`, `Google|Max_5x`, `Google|Ultra_20x`, `OpenAI|Pro`, `OpenAI|Max_5x`, `OpenAI|Ultra_20x`, `OpenAI|Pro_500_Appendix`, `Anthropic|Pro`, `Anthropic|Max_5x`, `Anthropic|Ultra_20x`).
- Each entry captures `family_slots`, `storage_tb`, `api_credits_usd`, `flow_credits_monthly`, `youtube_benefit`, `models_access`, `coding_tools`, `context_window_tokens`, `usage_multiplier_label`, `speed_tier`, `key_perks`, `synergy_tags`, and `source_urls`.
- In keeping with Decision 5 (EUR-only UI), `api_credits_usd` is converted dynamically to EUR in the dashboard UI using `DATA.meta.eur_per_usd` (Revolut Ultra mid-market proxy).

### Decision 10: Interactive "Stack & Combo Lab" Tab (`scripts/tab_stack_builder.py` → `scripts/build_dashboard.py`)
- Extracted the new 7th dashboard tab into a modular generator (`scripts/tab_stack_builder.py`) exporting `TAB_STACK_CSS`, `TAB_STACK_HTML`, and `TAB_STACK_JS`, integrated into `scripts/build_dashboard.py` alongside `payload["perks"]`.
- **Capabilities:** Up to 3 simultaneous multi-subscription stacks (Stack A, Stack B, Stack C) with per-slot Brand, Tier, Country (cross-border geo-arbitrage combos), Channel (`web` vs. `ios_app_store` only), Billing Cycle (`monthly` vs. `annual` effective), and Family-Split divisor (`1–6` for Google slots); 1-click curated presets; Stack cloning and delta highlights vs. Stack A; aggregated EUR/mo, EUR/yr, effective post-split EUR/mo, combined TB storage, monthly Flow credits, EUR-converted API credits, coding agent coverage, YouTube Premium tier detection, and overlap/synergy alerts.
- Both `reports/dashboard.html` and root `index.html` are rebuilt together by `scripts/build_dashboard.py` so GitHub Pages stays synchronized.





---

## 2026-12-10 — Phase 1 Reconciliation Summary (`data/countries.json`)

### Coverage Reconciliation Across Providers
Consolidated `scope_google.json`, `scope_openai.json`, and `scope_anthropic.json` into **`data/countries.json`** covering **219** unique supported countries/territories across all 5 regions and 8 subregions (`Europe`: 51 [20 west/north, 31 south/east]; `North America`: 6; `Latin America`: 42; `Asia-Pacific`: 50 [17 east/SE, 33 south/Oceania]; `Middle East & Africa`: 70 [13 middle_east, 57 africa]), plus **22** `excluded_reference` entries (universally excluded jurisdictions such as `CN`, `RU`, `BY`, `IR`, `KP`, `SY`, `CU`, `XK`, `EH`, `AQ`, `UA-OCCUPIED`, and non-standalone dependent territories omitted by Google/OpenAI):
- **All 3 providers supported:** **157** countries/territories.
- **Google:** **169** supported (**152** full `available`, **9** `partial_tiers` [Plus+Pro without Ultra, or Pro-only for `BQ`], **8** `entry_only` [Google AI Plus only]), **50** `not_available` in union. Exclusive to Google among the 3 providers: `HK`, `MO`, `VE`.
- **OpenAI:** **208** supported (`available` across Go, Plus, and Pro 100/200/500), **11** `not_available` in union (`AS`, `BQ`, `GI`, `GU`, `HK`, `MO`, `MP`, `PR`, `VE`, `VG`, `VI`). Exclusive to OpenAI among the 3 providers: `AF`, `MM`.
- **Anthropic:** **185** explicitly enumerated entries in `scope_anthropic.json` plus **28** dependent territories covered via listed parent countries (`US`, `FR`, `GB`, `DK`, `FI`, `NO`, `NL`) under Anthropic's Supported Regions Policy = **213** covered in the 219-country manifest; **6** explicitly `not_available` (`AF`, `HK`, `MM`, `MO`, `VE`, `YE`).

### Key Billing-Currency & Policy Patterns
- **Priority Localized Markets (`priority_localized: true`):** **129** countries have localized web currency billing on at least one provider, while **90** rely exclusively on non-local USD/EUR/GBP web billing.
- **Google (61 web billing currencies):** Uses Google Play / Google Payments buyer currency across 109 local-currency markets (13 USD-native incl. `PA`, 32 EUR-native, 64 other national currencies) and 60 non-local markets (48 USD, 11 EUR incl. 8 West/Central African & Icelandic USD/EUR display markets + 3 French Pacific `XPF` territories, and `GI` in `GBP`). Includes Bulgaria's transition from `BGN` to `EUR` (effective `2026-01-01`) and `AR`/`AZ`/`UZ` local-currency rollout for new subscribers (`2026-09-29`). `Google AI Plus` and `Pro` offer monthly and annual billing; `Ultra` (5x/20x) is monthly-only.
- **OpenAI (67 web billing currencies):** Supports 94 localized markets (65 non-US national currencies, US `USD`, and 28 EEA/EU-outermost `EUR` jurisdictions, plus `LI` billed in `EUR` despite `CHF` local currency) and defaults to `USD` across the remaining 114 markets. Flagged for Phase 2 check: OpenAI's Dec 2026 multi-currency table still lists `BGN` for Bulgaria despite Bulgaria's Jan 2026 Eurozone adoption. All individual consumer ChatGPT plans are strictly monthly-only.
- **Anthropic (6 confirmed web billing currencies):** Explicitly confirms web localization in `USD` (US + 182 international/territory markets incl. Japan with 10% JCT added in USD), `EUR` (26 Eurozone/EUR-using European states), `GBP` (`GB`), `CAD` (`CA`), `BRL` (`BR`), and `INR` (`IN`, added July 2026, GST-inclusive); iOS/Android app stores bill in local storefront currencies with platform markups. `Claude Pro` offers monthly and annual billing; `Max` and `Ultra` are monthly-only.
- **Bulgaria ISO-4217 Standardization:** Standardized `BG.local_currency` to `EUR` (following Jan 1, 2026 Eurozone accession) while preserving `web_billing_currencies.openai = "BGN"` for live verification in Phase 2.

---

## 2026-12-11 — Stack & Combo Lab v1.1 Updates (`data/plan_perks.json` & `scripts/tab_stack_builder.py`)

### Decision 11: Standing Poland YouTube Premium Family Baseline, Google Cloud Credits, Proactive Agents & Glossary
- **Standing YouTube Premium Family Baseline (Poland):** Added `standing_baseline` to `data/plan_perks.json` (`schema_version: "1.1"`) for the user's non-removable Poland-based YouTube Premium Family subscription (`PLN 59.99/mo = €13.49/mo` via `fx_rates.json`). The Stack & Combo Lab tab automatically adds `€13.49/mo` to every stack's total out-of-pocket cost (`AI Plans Subtotal` + `Standing YT PL Family`), annualized EUR cost, effective per-user cost, and Cost SVG chart (with a toggle defaulting to ON), and flags Google AI Pro/Ultra YouTube perks as `€0` incremental savings since separate-country Google accounts cannot replace a Poland family group.
- **Google Cloud Credits Inclusion:** Populated numeric `gcp_credits_usd` on Google plans (`$10/mo` Pro, `$40/mo` Ultra 5x, `$100/mo` Ultra 20x; `0` on non-Google plans) alongside `api_credits_usd` (`0` on Google/Pro tiers, `$100`/`$200`/`$500` on OpenAI & Anthropic higher tiers). The dashboard converts both to EUR via `DATA.meta.eur_per_usd` and surfaces Google Cloud Credits, AI API Credits, Combined Dev & Cloud Credits, and Net Effective Cost After Credits.
- **Removal of Retired Jules & Addition of Proactive Agents:** Removed all references to retired Google `Jules` across `data/plan_perks.json`, `scripts/tab_stack_builder.py`, and rebuilt HTML outputs. Added **Claude Duet** across Anthropic tiers (`Pro`, `Max_5x`, `Ultra_20x`) and **ChatGPT Dots** across OpenAI tiers (`Pro`, `Max_5x`, `Ultra_20x`, `Pro_500_Appendix`) in `coding_tools`, `product_features`, `key_perks`, and UI badges/comparison rows.
- **Interactive Features & Perks Glossary:** Added an 11-entry `glossary` array in `data/plan_perks.json` and rendered a searchable, provider/category-filterable Glossary panel inside the Stack & Combo Lab tab covering Claude Duet, ChatGPT Dots, Claude Code, Codex/Codex CLI, Antigravity IDE, Gemini CLI, Google Cloud/Developer Program Credits, Flow/Veo Credits, Colab CCUs, OpenAI API Credit Offset, and YouTube Premium Lite vs. Family.
- **Rebuild Verified:** Re-ran `scripts/build_dashboard.py` to rebuild identical `reports/dashboard.html` and `index.html` (`2,274,528` bytes, `node --check` exit `0`, zero `Jules` references).

---

## 2026-12-11 — Stack & Combo Lab v1.2 Updates (`Revolut Ultra ChatGPT Go` Fixed Perk)

### Decision 12: Revolut Ultra ChatGPT Go Fixed Perk (€8.00/mo Value, €0 Incremental Cost) & Overlap Handling
- **Catalog & Glossary (`data/plan_perks.json`):** Added `fixed_perks.revolut_chatgpt_go` (`eur_value: 8.0`, `incremental_cost_eur: 0.0`, `enabled_by_default: true`, `promo_duration_months: 12`, `guest_pass_months: 12`, `superseding_tiers: ["Pro", "Max_5x", "Ultra_20x", "Pro_500_Appendix"]`) documenting GPT-6 Instant everyday chat, capped light GPT-6 reasoning, 10x Free file uploads/data analysis (~4 GB), expanded image generation, Projects/Custom GPTs/Memory, and exclusion of ChatGPT Dots, full Codex CLI/Cloud, and high-depth Deep Research. Added a matching `"ChatGPT Go (Revolut Ultra Perk)"` entry to `glossary`.
- **Overlap & Synergy Logic (`scripts/tab_stack_builder.py`):** Added `#stackRevolutGoToggle` (checked by default) and updated `#stackBaselineNote` alongside the standing Poland YouTube Premium Family baseline. In `computeStackMetrics(stack)`:
  - **No paid OpenAI slot (`brandCounts.OpenAI === 0`):** Sets `revolutGoStatus = 'active_free'` (`revolutGoValueEur = 8.00`, `revolutGoOverlapEur = 0`), adds a green synergy alert noting €8.00/mo value at €0 extra cost, and surfaces ChatGPT Go's models/features tagged as `ChatGPT Go (Revolut)` without falsely attributing paid Dots/Codex.
  - **Paid OpenAI slot included (`brandCounts.OpenAI > 0`):** Sets `revolutGoStatus = 'superseded'` (`revolutGoValueEur = 0`, `revolutGoOverlapEur = 8.00`) and emits an amber overlap warning explaining that OpenAI does not discount Plus/Pro by €8.00/mo at checkout.
  - **Toggle OFF:** Sets `revolutGoStatus = 'excluded'` (`0` value, `0` overlap).
- **UI & Curated Preset:** Surfaced Revolut ChatGPT Go status in each Stack Card's KPI strip and a dedicated `Revolut Ultra Perk (ChatGPT Go)` row in the Side-by-Side Comparison Matrix, plus added the `revolut_go_zero_openai` curated preset to compare zero-OpenAI-spend stacks against paid ChatGPT Plus/Pro stacks.
- **Rebuild Verified:** Re-ran `scripts/build_dashboard.py` producing byte-identical `reports/dashboard.html` and `index.html` (`2,284,237` bytes, `diff -q` exit `0`, extracted JS `node --check` exit `0`).



---

## 2026-12-14 — Stack & Combo Lab v1.3 Update (Per-Stack PL YouTube Premium Family)

### Decision 13: Make the PL YouTube Premium Family a Per-Stack Setting
- **User request:** Add or remove the PL YouTube Premium Family for one stack only. The use case is a stack with Google AI Ultra billed in Poland, which includes YouTube Premium Family. The YouTube price was not researched again.
- **State (`scripts/tab_stack_builder.py`):** Removed the global `state.includeStandingYt`. Each stack now has `includeYt` (default `true`). `computeStackMetrics(stack)` adds `€13.49/mo` only when `includeYt` is `true`, and returns `includeYt` and `ytFamilyInPl`.
- **Controls:** Each stack card has a `toggle-yt` button ("✕ Remove PL YT Family" or "+ Add PL YT Family (€13.49)"). The top checkbox `#stackStandingYtToggle` now sets all stacks at once. It shows a mixed (indeterminate) state when the stacks differ.
- **Alerts:** A stack with a Google AI Ultra slot billed in `PL` and the YT Family still included gets a "YouTube Paid Twice (PL)" warning, and its button is highlighted. After removal it gets a "PL YT Family Replaced" synergy. A removal without such a slot gets a "Removed Without Replacement" warning.
- **Other changes:** Clone copies `includeYt`. Reset sets all stacks to `true`. The banner, matrix rows and slot perk tags show the per-stack state. `data/plan_perks.json` `standing_baseline.removable` is now `true`, with an updated `reason`.
- **Rebuild verified:** `python3 scripts/build_dashboard.py` built identical `reports/dashboard.html` and `index.html` (`2,288,613` bytes). A browser test on `localhost:8765` passed with no console errors.

---

## 2026-12-14 — Stack & Combo Lab v2.0 (Redesign with Apple HIG Design Principles)

### Decision 14: Rework the Stack & Combo Lab to Reduce Noise
- **User request:** Make the comparison tab less noisy. Follow the Apple Human Interface Guidelines design principles (https://developer.apple.com/design/human-interface-guidelines/design-principles).
- **Principles used:** Simplicity (only what is necessary, concise labels, clear hierarchy), Agency (no modes, undo), Familiarity (native switches, menus and disclosures, consistent style), Flexibility (keep context and keyboard focus) and Delight (no decoration without data).
- **Removed:** the "Apply preset to" mode and preset chips, the 4-box KPI strip, coding pills, perk tags on each plan, the 2 SVG charts, and the coloured badges in the table. Their data stays in the comparison table.
- **New layout (`scripts/tab_stack_builder.py`, `sl-` CSS classes):**
  - Toolbar with 4 switches (YouTube in all stacks, ChatGPT Go, differences vs A, Stack C) and Reset. Assumptions are in a closed disclosure.
  - Each stack card shows a large monthly cost per user, the difference vs A and a one-line breakdown. "Lowest" marks the cheapest fully priced stack.
  - Plans are compact rows. Click a row to edit it. Each card has one Actions menu (load preset, copy, cheapest countries, remove all) and a YouTube Family switch.
  - Warnings and benefits are in a closed disclosure ("2 warnings · 3 benefits").
  - The comparison shows one cost bar chart and a table in 5 groups (Cost per user, Credits, Included, Coding, Billing). Long lists are behind "Show full lists".
  - The glossary is in a closed disclosure.
- **Undo:** Preset, copy, cheapest countries, remove all, remove plan and reset show a toast with Undo for 8 seconds.
- **Best-value rule:** Green marks the best value only when stacks differ, and only for stacks where every plan has a verified price.
- **Unchanged:** `computeStackMetrics` (all calculations), data, presets and the per-stack YouTube setting. Totals before and after are identical (A €131.53, B €129.80, C €76.48).
- **Measured result (1440 px wide):** tab height 5,134 px → 1,966 px; coloured badges 84 → 0 visible; alert boxes 19 → 0 visible (in closed disclosures).
- **Rebuild verified:** `reports/dashboard.html` and `index.html` are identical (`2,274,822` bytes). Extracted JS `node --check` passed. The browser test passed in light mode, dark mode and at 375 px, with no console errors.
