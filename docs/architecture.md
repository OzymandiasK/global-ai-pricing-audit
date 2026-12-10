# Workflow & Pipeline Architecture

## Overview

This audit uses a 5-phase, code-orchestrated parallel research and verification workflow (`scripts/workflow_orchestrator.py` executed via `run_workflow`) coupled with a deterministic Python analytics engine (`scripts/analyze_pricing.py`).

```text
Phase 1: Country Discovery & Scope
   ├── 3 parallel provider scope agents (Google, OpenAI, Anthropic) -> official supported country lists
   └── Consolidation -> data/countries.json (grouped into 5 regions + ISO-3166-1 alpha-2 + ISO-4217)

Phase 2: Parallel Multi-Channel Price Collection
   ├── Fan-out by region/sub-region (`flash` model for high-throughput discovery)
   │   ├── Europe (Western/Northern + Central/Eastern/Southern)
   │   ├── North America
   │   ├── Latin America & Caribbean
   │   ├── Asia-Pacific (East/Southeast Asia + South Asia/Oceania)
   │   └── Middle East & Africa
   └── Each worker writes structured JSON records to data/raw/ with source URLs, channels, tax status & notes

Phase 3: Live FX Normalization & Quantitative Ranking (Python)
   ├── Fetch live mid-market FX rates -> data/fx_rates.json
   ├── Build normalized dataset -> data/global_ai_pricing.csv & data/global_ai_pricing.json
   ├── Compute EUR/USD equivalents, 1/2/4/6-user Google family splits, channel arbitrage (>10%), rankings
   └── Automated sanity checks -> flag >40% US baseline deviations & tier inversions

Phase 4: Subscription Modalities & Requirements Research (parallel with / right after Phase 2)
   ├── 3 parallel `pro` deep-research agents (Google, OpenAI, Anthropic) covering all 7 modality dimensions
   └── Outputs saved to data/raw/modalities_{google,openai,anthropic}.json

Phase 5: Verification & Self-Audit
   ├── Independent `pro` verification agents re-check Top 15 cheapest markets per brand/tier & every flagged anomaly
   ├── Reconcile verified corrections back into master dataset & re-run analyze_pricing.py
   └── Generate final reports: global_comparison.md, subscription_modalities.md, audit_log.md
```

## Subagent Documentation & Quality Contract

Every workflow agent prompt explicitly enforces:
- Recording exact source URLs, retrieval date (`2026-12-10`), and explicit tax-status classification.
- Separating `VERIFIED`, `UNVERIFIED`, and `NOT_AVAILABLE` states without estimation.
- Documenting regional notes (e.g., USD-billed markets, local currency checkout rollout dates, entry-only tiers like Google AI Plus or ChatGPT Go).
