#!/usr/bin/env python3
"""
Self-contained UI module for the "Stack & Combo Lab" tab in `reports/dashboard.html`.

Exports:
    TAB_STACK_CSS  -- CSS styles using existing dashboard theme variables (Light & Dark mode)
    TAB_STACK_HTML -- HTML markup for `<section class="panel" id="tab-stacks">`
    TAB_STACK_JS   -- Self-initializing JS IIFE wired to `DATA.records`, `DATA.perks`,
                      `DATA.meta.eur_per_usd`, and existing helpers (`fmtEur`, `fmtLocal`,
                      `esc`, `chBadge`, `coBadge`, `taxBadge`, `flagBadge`, `coColor`).

Integration in `scripts/build_dashboard.py`:
    1. Load `data/plan_perks.json` into `payload["perks"]`.
    2. Inject `TAB_STACK_CSS` before `</style>`.
    3. Add `<button class="tab-btn" data-tab="stacks">Stack &amp; Combo Lab</button>` inside `#mainTabs`.
    4. Inject `TAB_STACK_HTML` inside `<main>` after `#tab-audit`.
    5. Inject `TAB_STACK_JS` inside `<script>` after `renderAudit();`.
"""

TAB_STACK_CSS = r"""
  /* ======================= STACK & COMBO LAB ======================= */
  .stack-preset-bar {
    display: flex;
    flex-direction: column;
    gap: 10px;
    margin-bottom: 16px;
  }
  .stack-preset-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .stack-columns {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
    gap: 16px;
    margin-bottom: 18px;
    align-items: start;
  }
  .stack-card {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: var(--radius);
    padding: 15px;
    box-shadow: var(--shadow);
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .stack-card.stack-A { border-top: 3px solid var(--accent); }
  .stack-card.stack-B { border-top: 3px solid var(--openai); }
  .stack-card.stack-C { border-top: 3px solid var(--anthropic); }
  .stack-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
  }
  .stack-yt-toggle {
    margin-top: 6px;
  }
  .btn-xs.btn-suggest {
    border-color: var(--warn);
    color: var(--warn);
    font-weight: 700;
  }
  .stack-head-left {
    display: flex;
    align-items: center;
    gap: 8px;
    flex: 1;
    min-width: 180px;
  }
  .stack-letter {
    width: 26px;
    height: 26px;
    border-radius: 8px;
    font-size: 12.5px;
    font-weight: 800;
    display: grid;
    place-items: center;
    flex-shrink: 0;
    color: #fff;
  }
  .stack-letter-A { background: var(--accent); }
  .stack-letter-B { background: var(--openai); }
  .stack-letter-C { background: var(--anthropic); }
  .stack-title-input {
    flex: 1;
    min-width: 120px;
    font-size: 14px;
    font-weight: 700;
    background: var(--surface-2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 5px 9px;
  }
  .stack-actions {
    display: flex;
    align-items: center;
    gap: 5px;
    flex-wrap: wrap;
  }
  .btn-xs {
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text-muted);
    padding: 4px 8px;
    border-radius: 7px;
    font-size: 11.5px;
    font-weight: 600;
    cursor: pointer;
    white-space: nowrap;
  }
  .btn-xs:hover { border-color: var(--accent); color: var(--accent); }
  .btn-xs.btn-danger:hover { border-color: var(--danger); color: var(--danger); }
  .stack-kpi-strip {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
  }
  .stack-kpi-box {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 8px 10px;
    min-width: 0;
  }
  .stack-kpi-box .badge {
    white-space: normal;
    max-width: 100%;
    line-height: 1.3;
    text-align: left;
    overflow-wrap: break-word;
  }
  .stack-kpi-label {
    font-size: 10.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--text-subtle);
  }
  .stack-kpi-val {
    font-size: 17px;
    font-weight: 800;
    margin-top: 2px;
    display: flex;
    align-items: baseline;
    gap: 6px;
    flex-wrap: wrap;
  }
  .stack-kpi-sub {
    font-size: 11px;
    color: var(--text-subtle);
    margin-top: 1px;
  }
  .delta-pill {
    font-size: 11px;
    font-weight: 700;
    padding: 1px 6px;
    border-radius: 999px;
  }
  .delta-cheaper { background: var(--ok-soft); color: var(--ok); }
  .delta-pricier { background: var(--danger-soft); color: var(--danger); }
  .delta-same { background: var(--surface); color: var(--text-subtle); border: 1px solid var(--border); }
  .stack-slots {
    display: flex;
    flex-direction: column;
    gap: 9px;
  }
  .stack-slot {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-left-width: 3.5px;
    border-radius: 10px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 7px;
  }
  .stack-slot.co-Google { border-left-color: var(--google); }
  .stack-slot.co-OpenAI { border-left-color: var(--openai); }
  .stack-slot.co-Anthropic { border-left-color: var(--anthropic); }
  .slot-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .slot-title {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
    font-size: 12.5px;
    font-weight: 700;
  }
  .slot-price-group {
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .slot-price {
    font-size: 14px;
    font-weight: 800;
    text-align: right;
  }
  .slot-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 6px;
  }
  .slot-field {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .slot-field label {
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    color: var(--text-subtle);
  }
  .slot-field select {
    width: 100%;
    padding: 4px 6px;
    font-size: 12px;
    background: var(--surface);
    border-radius: 7px;
  }
  .slot-meta {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 5px;
    font-size: 11.5px;
  }
  .perk-tag {
    font-size: 10.5px;
    font-weight: 600;
    padding: 1px 6px;
    border-radius: 6px;
    background: var(--surface);
    color: var(--text-muted);
    border: 1px solid var(--border);
  }
  .slot-tip-btn {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 6px;
    border: 1px solid var(--ok);
    background: var(--ok-soft);
    color: var(--ok);
    cursor: pointer;
  }
  .slot-fix-btn {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 6px;
    border: 1px solid var(--warn);
    background: var(--warn-soft);
    color: var(--warn);
    cursor: pointer;
  }
  .coding-meter {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 9px 10px;
  }
  .coding-meter-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 11.5px;
    font-weight: 700;
    margin-bottom: 6px;
  }
  .coding-pills {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 5px;
  }
  .coding-pill {
    font-size: 11px;
    padding: 4px 6px;
    border-radius: 7px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text-subtle);
    text-align: center;
    font-weight: 600;
  }
  .coding-pill.covered {
    background: var(--ok-soft);
    color: var(--ok);
    border-color: transparent;
  }
  .stack-alerts {
    display: flex;
    flex-direction: column;
    gap: 5px;
  }
  .stack-alert {
    font-size: 11.5px;
    padding: 6px 8px;
    border-radius: 8px;
    line-height: 1.38;
  }
  .stack-alert.synergy {
    background: var(--ok-soft);
    color: var(--ok);
  }
  .stack-alert.warn {
    background: var(--warn-soft);
    color: var(--warn);
  }
  .stack-alert.danger {
    background: var(--danger-soft);
    color: var(--danger);
  }
  .stack-viz-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(460px, 1fr));
    gap: 16px;
    margin-bottom: 18px;
  }
  .stack-svg-wrap {
    width: 100%;
    overflow-x: auto;
  }
  .stack-svg-wrap svg {
    width: 100%;
    height: auto;
    display: block;
  }
  .chk-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
  }
  .chk-pill {
    font-size: 10.5px;
    font-weight: 600;
    padding: 2px 6px;
    border-radius: 6px;
    border: 1px solid var(--border);
    background: var(--surface-2);
    color: var(--text-subtle);
  }
  .chk-pill.on {
    background: var(--ok-soft);
    color: var(--ok);
    border-color: transparent;
  }
  .matrix-best {
    outline: 1.5px solid var(--ok);
    outline-offset: -2px;
    background: var(--ok-soft);
  }
  .stack-baseline-banner {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 6px;
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-left: 3.5px solid var(--warn);
    border-radius: 9px;
    padding: 8px 11px;
    font-size: 12px;
    color: var(--text-muted);
  }
  .stack-baseline-item {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .stack-baseline-item + .stack-baseline-item {
    padding-top: 6px;
    border-top: 1px dashed var(--border);
  }
  .stack-perk-line {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 4px;
    width: 100%;
    min-width: 0;
  }
  .stack-baseline-banner strong { color: var(--text); }
  .stack-cost-breakdown {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    color: var(--text-subtle);
    margin-top: 3px;
  }
  .perk-tag.perk-proactive {
    background: var(--accent-soft);
    color: var(--accent);
    border-color: transparent;
  }
  .perk-tag.perk-redundant {
    background: var(--warn-soft);
    color: var(--warn);
    border-color: transparent;
  }
  .proactive-pills {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 5px;
    margin-top: 6px;
  }
  .glossary-controls {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    margin-bottom: 14px;
  }
  .glossary-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    gap: 12px;
  }
  .glossary-card {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px 14px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .glossary-card.co-Google { border-top: 2.5px solid var(--google); }
  .glossary-card.co-OpenAI { border-top: 2.5px solid var(--openai); }
  .glossary-card.co-Anthropic { border-top: 2.5px solid var(--anthropic); }
  .glossary-head {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
  }
  .glossary-term {
    font-size: 14px;
    font-weight: 800;
    color: var(--text);
  }
  .glossary-tiers {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
  }
  .glossary-summary {
    font-size: 12.5px;
    color: var(--text-muted);
    line-height: 1.45;
    margin: 0;
  }
  .glossary-note {
    font-size: 11.5px;
    color: var(--text-subtle);
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 7px 9px;
    line-height: 1.4;
    margin-top: auto;
  }
  .glossary-note strong { color: var(--text-muted); }
  @media (max-width: 720px) {
    .stack-columns { grid-template-columns: 1fr; }
    .stack-viz-grid { grid-template-columns: 1fr; }
    .slot-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .proactive-pills { grid-template-columns: 1fr; }
    .glossary-grid { grid-template-columns: 1fr; }
  }
"""

TAB_STACK_HTML = r"""
  <!-- TAB 7: STACK & COMBO LAB -->
  <section class="panel" id="tab-stacks">
    <div class="controls stack-preset-bar">
      <div class="stack-preset-row">
        <div class="control-group">
          <span class="control-label">Apply Preset To</span>
          <button class="seg-btn active" data-preset-target="0">Stack A</button>
          <button class="seg-btn" data-preset-target="1">Stack B</button>
          <button class="seg-btn" data-preset-target="2" id="presetTargetC">Stack C</button>
        </div>
        <div class="control-group">
          <label style="display:inline-flex;align-items:center;gap:6px;font-size:12.5px;font-weight:600;cursor:pointer;" title="Add or remove the Poland YouTube Premium Family (PLN 59.99/mo = €13.49/mo) in all stacks at once. To change one stack only, use the PL YT Family button in that stack card.">
            <input type="checkbox" id="stackStandingYtToggle" checked />
            PL YT Family in all stacks (€13.49/mo)
          </label>
          <label style="display:inline-flex;align-items:center;gap:6px;font-size:12.5px;font-weight:600;cursor:pointer;" title="Automatically account for fixed Revolut Ultra ChatGPT Go perk (€8.00/mo value at €0 extra cost; superseded if stack includes a paid OpenAI plan)">
            <input type="checkbox" id="stackRevolutGoToggle" checked />
            Include Revolut Ultra ChatGPT Go (€8/mo perk)
          </label>
          <label style="display:inline-flex;align-items:center;gap:6px;font-size:12.5px;font-weight:600;cursor:pointer;">
            <input type="checkbox" id="stackDeltaToggle" checked />
            Delta vs Stack A
          </label>
          <button class="btn" id="stackToggleC">Hide Stack C</button>
          <button class="btn" id="stackResetBtn">Reset Demo Stacks</button>
        </div>
      </div>
      <div class="stack-preset-row">
        <div class="control-group" style="gap:6px;">
          <span class="control-label">Curated Presets</span>
          <div class="quick-chips" id="stackPresetChips" style="margin-top:0;"></div>
        </div>
      </div>
      <div class="stack-baseline-banner" id="stackBaselineNote"></div>
    </div>

    <div class="stack-columns" id="stackColumns"></div>

    <div class="stack-viz-grid">
      <div class="card">
        <div class="card-title">
          <span>Monthly Out-of-Pocket vs. Dev &amp; Cloud Credits (EUR / mo)</span>
          <span class="muted">Revolut Ultra FX · EUR only</span>
        </div>
        <div class="stack-svg-wrap" id="stackCostSvg"></div>
      </div>
      <div class="card">
        <div class="card-title">
          <span>Normalized Capability &amp; Resource Coverage</span>
          <span class="muted">Coding · Storage · Flow · Cloud+API Credits · Family Seats</span>
        </div>
        <div class="stack-svg-wrap" id="stackCapSvg"></div>
      </div>
    </div>

    <div class="card">
      <div class="card-title">
        <span>Side-by-Side Stack Comparison Matrix (EUR Only)</span>
        <span class="muted" id="stackMatrixMeta">Stack A vs Stack B vs Stack C</span>
      </div>
      <div class="table-wrap">
        <table id="stackMatrixTable">
          <thead></thead>
          <tbody></tbody>
        </table>
      </div>
    </div>

    <div class="card" style="margin-top: 18px;" id="stackGlossaryCard">
      <div class="card-title">
        <span>AI Features &amp; Perks Glossary</span>
        <span class="muted" id="glossaryCount"></span>
      </div>
      <div class="glossary-controls">
        <input type="search" id="glossarySearch" placeholder="Search terms (e.g. Duet, Dots, Cloud, Flow, CCU, Codex)..." style="min-width: 260px; flex: 1;" />
        <div class="control-group" id="glossaryProviderBtns">
          <span class="control-label">Provider</span>
          <button class="seg-btn active" data-gl-provider="all">All</button>
          <button class="seg-btn co-Anthropic" data-gl-provider="Anthropic">Anthropic</button>
          <button class="seg-btn co-OpenAI" data-gl-provider="OpenAI">OpenAI</button>
          <button class="seg-btn co-Google" data-gl-provider="Google">Google</button>
        </div>
        <div class="control-group">
          <span class="control-label">Category</span>
          <select id="glossaryCategory"></select>
        </div>
        <button class="btn" id="glossaryResetBtn">Clear</button>
      </div>
      <div class="glossary-grid" id="stackGlossaryGrid"></div>
    </div>
  </section>
"""

TAB_STACK_JS = r"""
// ======================= TAB 7: STACK & COMBO LAB =======================
(function () {
  const recMap = new Map();
  const countryMap = new Map();
  for (const r of DATA.records) {
    recMap.set(`${r.co}|${r.t}|${r.i}|${r.ch}|${r.cy}`, r);
    if (!countryMap.has(r.i)) {
      countryMap.set(r.i, { i: r.i, c: r.c, r: r.r });
    }
  }
  const COUNTRIES = Array.from(countryMap.values()).sort((a, b) => a.c.localeCompare(b.c));
  const PERKS = (DATA.perks && DATA.perks.plans) ? DATA.perks.plans : {};
  const SB = (DATA.perks && DATA.perks.standing_baseline) ? DATA.perks.standing_baseline : {};
  const RG = (DATA.perks && DATA.perks.fixed_perks && DATA.perks.fixed_perks.revolut_chatgpt_go)
    ? DATA.perks.fixed_perks.revolut_chatgpt_go
    : {};
  const GLOSSARY = (DATA.perks && Array.isArray(DATA.perks.glossary)) ? DATA.perks.glossary : [];
  const SYNERGY_VOCAB = (DATA.perks && DATA.perks.metadata && DATA.perks.metadata.synergy_tag_vocab) || [
    'storage', 'video_gen', 'api_credits', 'yt_bundle', 'coding_agent',
    'proactive_agent', 'family_share', 'deep_research', 'ultrafast', 'workspace_ai', 'desktop_cowork'
  ];
  const TAG_LABELS = {
    storage: 'Cloud Storage',
    video_gen: 'Flow / Video Gen',
    api_credits: 'Cloud & API Credits',
    yt_bundle: 'YouTube Bundle',
    coding_agent: 'Coding Agent',
    proactive_agent: 'Duet / Dots Proactive',
    family_share: 'Family Share (6p)',
    deep_research: 'Deep Research',
    ultrafast: 'Ultrafast Mode',
    workspace_ai: 'Workspace AI',
    desktop_cowork: 'Desktop Cowork'
  };
  const EUR_PER_USD = Number(DATA.meta?.eur_per_usd || SB.fx_eur_per_usd || 0.9191);
  const STANDING_YT = {
    service: SB.service || 'YouTube Premium Family (Poland)',
    country: SB.country || 'Poland',
    iso2: SB.iso2 || 'PL',
    localCurrency: SB.local_currency || 'PLN',
    localPrice: Number(SB.local_price ?? 59.99),
    eurEquivalent: SB.eur_equivalent != null
      ? Number(SB.eur_equivalent)
      : (SB.fx_pln_per_usd ? +(59.99 * EUR_PER_USD / Number(SB.fx_pln_per_usd)).toFixed(2) : 13.49),
    familySlots: Number(SB.family_slots || 6),
    removable: Boolean(SB.removable ?? false),
    reason: SB.reason || "Shared with family in Poland; Google One's YouTube Premium Lite Individual is redundant and separate-country Google accounts cannot replace a Poland family group."
  };
  const REVOLUT_GO = {
    service: RG.service || 'ChatGPT Go (via Revolut Ultra)',
    provider: RG.provider || 'OpenAI',
    tierName: RG.tier_name || 'ChatGPT Go',
    eurValue: Number(RG.eur_value ?? 8.0),
    incrementalCostEur: Number(RG.incremental_cost_eur ?? 0.0),
    enabledByDefault: Boolean(RG.enabled_by_default ?? true),
    revolutPlan: RG.revolut_plan || 'Revolut Ultra',
    promoDurationMonths: Number(RG.promo_duration_months ?? 12),
    guestPassMonths: Number(RG.guest_pass_months ?? 12),
    supersedingTiers: Array.isArray(RG.superseding_tiers) ? RG.superseding_tiers : ['Pro', 'Max_5x', 'Ultra_20x', 'Pro_500_Appendix'],
    modelsAccess: Array.isArray(RG.models_access) ? RG.models_access : [
      'GPT-6 Instant (unlimited everyday chat)',
      'Light GPT-6 Reasoning (capped vs. Plus/Pro)'
    ],
    productFeatures: Array.isArray(RG.product_features) ? RG.product_features : [
      '10x Free file uploads & Python data analysis (~4 GB library storage)',
      'Expanded native image generation (10x Free limits)',
      'Projects, Custom GPTs & extended persistent Memory',
      'Excludes ChatGPT Dots, full Codex CLI/Cloud & high-depth Deep Research',
      '12-mo Revolut Ultra account benefit + 12-mo Buddy guest pass'
    ],
    note: RG.note || "Included as a fixed perk in the user's Revolut Ultra plan (€8.00/mo value at €0 extra cost)."
  };
  const fmtSignedEur = (v) => {
    if (v == null || v === '') return '—';
    const n = Number(v);
    return n < 0 ? '-' + fmtEur(Math.abs(n)) : fmtEur(n);
  };
  const TIER_LABELS = {
    Pro: 'Pro (~€18)',
    Max_5x: 'Max 5x (~€92)',
    Ultra_20x: 'Ultra 20x (~€184)',
    Pro_500_Appendix: 'Pro 500 (~€460)'
  };
  const YT_RANK = { none: 0, yt_premium_lite_1p: 1, yt_premium_family_6p: 2 };
  const EXOTIC_CUR = new Set(['ARS', 'BOB', 'EGP', 'NGN', 'PKR', 'TRY']);

  const PRESETS = [
    {
      id: 'br_polyglot',
      label: 'BR Polyglot Dev (Claude Max + ChatGPT Plus + Google Pro)',
      short: 'BR Polyglot Dev',
      slots: [
        { co: 'Anthropic', tier: 'Max_5x', iso2: 'BR', ch: 'web', cy: 'monthly', split: 1 },
        { co: 'OpenAI', tier: 'Pro', iso2: 'BR', ch: 'web', cy: 'monthly', split: 1 },
        { co: 'Google', tier: 'Pro', iso2: 'BR', ch: 'web', cy: 'annual', split: 1 }
      ]
    },
    {
      id: 'revolut_go_zero_openai',
      label: 'Revolut Go + BR Claude Max + BR Google Pro (Zero OpenAI Spend)',
      short: 'Revolut Go + Claude Max + Google Pro',
      slots: [
        { co: 'Anthropic', tier: 'Max_5x', iso2: 'BR', ch: 'web', cy: 'monthly', split: 1 },
        { co: 'Google', tier: 'Pro', iso2: 'BR', ch: 'web', cy: 'annual', split: 1 }
      ]
    },
    {
      id: 'family_coder',
      label: '6-Way Family + Solo Power Coder (Google 5x ID ÷6 + Claude Max BR + ChatGPT Plus PH)',
      short: '6-Way Family + Solo Coder',
      slots: [
        { co: 'Google', tier: 'Max_5x', iso2: 'ID', ch: 'web', cy: 'monthly', split: 6 },
        { co: 'Anthropic', tier: 'Max_5x', iso2: 'BR', ch: 'web', cy: 'monthly', split: 1 },
        { co: 'OpenAI', tier: 'Pro', iso2: 'PH', ch: 'ios_app_store', cy: 'monthly', split: 1 }
      ]
    },
    {
      id: 'ultra_trio',
      label: 'All-In Ultra Trio (20x Across All 3: BR Google + PH OpenAI + BR Claude)',
      short: 'All-In Ultra Trio (20x)',
      slots: [
        { co: 'Google', tier: 'Ultra_20x', iso2: 'BR', ch: 'web', cy: 'monthly', split: 1 },
        { co: 'OpenAI', tier: 'Ultra_20x', iso2: 'PH', ch: 'web', cy: 'monthly', split: 1 },
        { co: 'Anthropic', tier: 'Ultra_20x', iso2: 'BR', ch: 'web', cy: 'monthly', split: 1 }
      ]
    },
    {
      id: 'budget_dual',
      label: 'Budget Dual-Pro (BR Claude Pro Annual + ID Google Pro Web)',
      short: 'Budget Dual-Pro (BR/ID)',
      slots: [
        { co: 'Anthropic', tier: 'Pro', iso2: 'BR', ch: 'web', cy: 'annual', split: 1 },
        { co: 'Google', tier: 'Pro', iso2: 'ID', ch: 'web', cy: 'monthly', split: 1 }
      ]
    },
    {
      id: 'mixed_geo',
      label: 'Mixed-Geo Power Trifecta (BR Claude Max + BR OpenAI Pro 100 + PL Google Pro)',
      short: 'Mixed-Geo (BR+BR+PL)',
      slots: [
        { co: 'Anthropic', tier: 'Max_5x', iso2: 'BR', ch: 'web', cy: 'monthly', split: 1 },
        { co: 'OpenAI', tier: 'Max_5x', iso2: 'BR', ch: 'web', cy: 'monthly', split: 1 },
        { co: 'Google', tier: 'Pro', iso2: 'PL', ch: 'web', cy: 'annual', split: 1 }
      ]
    },
    {
      id: 'eu_baseline',
      label: 'EU Home Baseline (France Web Pro Trio)',
      short: 'EU Home Baseline (FR)',
      slots: [
        { co: 'Google', tier: 'Pro', iso2: 'FR', ch: 'web', cy: 'monthly', split: 1 },
        { co: 'OpenAI', tier: 'Pro', iso2: 'FR', ch: 'web', cy: 'monthly', split: 1 },
        { co: 'Anthropic', tier: 'Pro', iso2: 'FR', ch: 'web', cy: 'monthly', split: 1 }
      ]
    },
    {
      id: 'api_arb',
      label: 'Max API Rebate Stack (MX OpenAI Pro 500 + BR Claude Ultra + BR Google Ultra 20x)',
      short: 'Max API Rebate (500+20x)',
      slots: [
        { co: 'OpenAI', tier: 'Pro_500_Appendix', iso2: 'MX', ch: 'web', cy: 'monthly', split: 1 },
        { co: 'Anthropic', tier: 'Ultra_20x', iso2: 'BR', ch: 'web', cy: 'monthly', split: 1 },
        { co: 'Google', tier: 'Ultra_20x', iso2: 'BR', ch: 'web', cy: 'monthly', split: 1 }
      ]
    }
  ];

  const cloneSlots = (slots) => slots.map(s => ({ ...s }));
  const presetById = (id) => PRESETS.find(p => p.id === id) || PRESETS[0];

  const state = {
    presetTarget: 0,
    showDelta: true,
    showC: true,
    includeRevolutGo: REVOLUT_GO.enabledByDefault,
    stacks: [
      { id: 'A', name: 'BR Polyglot Dev', slots: cloneSlots(presetById('br_polyglot').slots), includeYt: true },
      { id: 'B', name: '6-Way Family + Solo Coder', slots: cloneSlots(presetById('family_coder').slots), includeYt: true },
      { id: 'C', name: 'EU Home Baseline (FR)', slots: cloneSlots(presetById('eu_baseline').slots), includeYt: true }
    ]
  };
  // PL YT Family is a per-stack setting. A stack without the flag includes it (default ON).
  const ytIncluded = (stack) => stack.includeYt !== false;
  const visibleStacks = () => state.stacks.filter((s, i) => i < 2 || state.showC);
  function syncYtMasterToggle() {
    const el = document.getElementById('stackStandingYtToggle');
    if (!el) return;
    const vis = visibleStacks();
    const on = vis.filter(ytIncluded).length;
    el.checked = on === vis.length;
    el.indeterminate = on > 0 && on < vis.length;
  }
  const glossaryState = {
    query: '',
    provider: 'all',
    category: 'all'
  };

  function getTiersForBrand(co) {
    return co === 'OpenAI' ? ['Pro', 'Max_5x', 'Ultra_20x', 'Pro_500_Appendix'] : ['Pro', 'Max_5x', 'Ultra_20x'];
  }

  function findBestVerifiedInCountry(co, tier, iso2, prefCy) {
    const candidates = [];
    for (const cy of [prefCy, prefCy === 'monthly' ? 'annual' : 'monthly']) {
      for (const ch of ['web', 'ios_app_store']) {
        const rec = recMap.get(`${co}|${tier}|${iso2}|${ch}|${cy}`);
        if (rec && rec.st === 'VERIFIED' && rec.eur != null) candidates.push(rec);
      }
      if (candidates.length) break;
    }
    candidates.sort((a, b) => a.eur - b.eur);
    return candidates[0] || null;
  }

  function findCheapestGlobal(co, tier, prefCy) {
    let best = null;
    for (const r of DATA.records) {
      if (r.co !== co || r.t !== tier || r.st !== 'VERIFIED' || r.eur == null) continue;
      if (prefCy && r.cy !== prefCy) continue;
      if (!best || r.eur < best.eur || (r.eur === best.eur && r.ch === 'web')) best = r;
    }
    if (!best && prefCy) return findCheapestGlobal(co, tier, null);
    return best;
  }

  function resolveSlot(slot) {
    const perk = PERKS[`${slot.co}|${slot.tier}`] || null;
    const rec = recMap.get(`${slot.co}|${slot.tier}|${slot.iso2}|${slot.ch}|${slot.cy}`) || null;
    const verified = !!(rec && rec.st === 'VERIFIED' && rec.eur != null);
    const split = slot.co === 'Google' ? Math.min(6, Math.max(1, Number(slot.split) || 1)) : 1;
    const rawEur = verified ? rec.eur : null;
    const effEur = verified ? +(rec.eur / split).toFixed(2) : null;

    const otherCh = slot.ch === 'web' ? 'ios_app_store' : 'web';
    const altRec = recMap.get(`${slot.co}|${slot.tier}|${slot.iso2}|${otherCh}|${slot.cy}`);
    let channelTip = null;
    if (verified && altRec && altRec.st === 'VERIFIED' && altRec.eur != null && altRec.eur < rawEur - 0.05) {
      channelTip = {
        ch: otherCh,
        eur: altRec.eur,
        save: +(rawEur - altRec.eur).toFixed(2)
      };
    }
    const fallbackRec = !verified ? findBestVerifiedInCountry(slot.co, slot.tier, slot.iso2, slot.cy) : null;
    return { slot, perk, rec, verified, split, rawEur, effEur, channelTip, fallbackRec };
  }

  function computeStackMetrics(stack) {
    const resolved = stack.slots.map(resolveSlot);
    let aiRawMonthlyEur = 0;
    let aiEffMonthlyEur = 0;
    let verifiedCount = 0;
    let unverifiedCount = 0;
    let storageTb = 0;
    let flowCredits = 0;
    let hasVeoLiteFree = false;
    let gcpCreditsUsd = 0;
    let apiCreditsUsd = 0;
    const gcpBreakdown = { Google: 0, OpenAI: 0, Anthropic: 0 };
    const apiBreakdown = { Google: 0, OpenAI: 0, Anthropic: 0 };
    let ytBest = 'none';
    let ytSlotCount = 0;
    const ytFamilyIsos = new Set();
    let googleSlotCount = 0;
    let maxFamilySeats = 1;
    let maxContextTokens = 0;
    const brandCounts = { Google: 0, OpenAI: 0, Anthropic: 0 };
    const brandBestTier = { Google: null, OpenAI: null, Anthropic: null };
    const tierRank = { Pro: 1, Max_5x: 2, Ultra_20x: 3, Pro_500_Appendix: 4 };
    const modelsSet = new Set();
    const codingToolsSet = new Set();
    const productFeaturesSet = new Set();
    const synergyTags = new Set();
    const taxCounts = { inc: 0, exc: 0, state: 0, unk: 0 };
    const countriesUsed = new Set();
    const exoticUsed = new Set();
    let iosGoogleLockout = 0;
    let flaggedCount = 0;
    let channelSavings = 0;

    for (const item of resolved) {
      const { slot, perk, rec, verified, rawEur, effEur, channelTip } = item;
      brandCounts[slot.co] = (brandCounts[slot.co] || 0) + 1;
      if (!brandBestTier[slot.co] || tierRank[slot.tier] > tierRank[brandBestTier[slot.co]]) {
        brandBestTier[slot.co] = slot.tier;
      }
      if (slot.co === 'Google') googleSlotCount += 1;

      if (verified) {
        verifiedCount += 1;
        aiRawMonthlyEur += rawEur;
        aiEffMonthlyEur += effEur;
        countriesUsed.add(slot.iso2);
        if (rec.tx === 'tax_inclusive') taxCounts.inc += 1;
        else if (rec.tx === 'tax_exclusive') taxCounts.exc += 1;
        else if (rec.tx === 'varies_by_state') taxCounts.state += 1;
        else taxCounts.unk += 1;
        if (EXOTIC_CUR.has(rec.cur)) exoticUsed.add(rec.cur);
        if (rec.fl && rec.fl.length) flaggedCount += 1;
        if (slot.co === 'Google' && slot.ch === 'ios_app_store') iosGoogleLockout += 1;
        if (channelTip) channelSavings += channelTip.save;
      } else {
        unverifiedCount += 1;
      }

      if (perk) {
        storageTb += Number(perk.storage_tb || 0);
        flowCredits += Number(perk.flow_credits_monthly || 0);
        if (slot.co === 'Google' && slot.tier === 'Ultra_20x') hasVeoLiteFree = true;
        if (perk.gcp_credits_usd) {
          gcpCreditsUsd += Number(perk.gcp_credits_usd);
          gcpBreakdown[slot.co] = (gcpBreakdown[slot.co] || 0) + Number(perk.gcp_credits_usd);
        }
        if (perk.api_credits_usd) {
          apiCreditsUsd += Number(perk.api_credits_usd);
          apiBreakdown[slot.co] = (apiBreakdown[slot.co] || 0) + Number(perk.api_credits_usd);
        }
        if (perk.youtube_benefit && perk.youtube_benefit !== 'none') {
          ytSlotCount += 1;
          if (YT_RANK[perk.youtube_benefit] > YT_RANK[ytBest]) ytBest = perk.youtube_benefit;
          if (perk.youtube_benefit === 'yt_premium_family_6p') ytFamilyIsos.add(slot.iso2);
        }
        if ((perk.family_slots || 1) > maxFamilySeats) maxFamilySeats = perk.family_slots;
        if ((perk.context_window_tokens || 0) > maxContextTokens) maxContextTokens = perk.context_window_tokens;
        for (const m of (perk.models_access || [])) modelsSet.add(m);
        for (const ct of (perk.coding_tools || [])) codingToolsSet.add(ct);
        for (const pf of (perk.product_features || [])) productFeaturesSet.add(pf);
        for (const tg of (perk.synergy_tags || [])) synergyTags.add(tg);
      }
    }

    aiRawMonthlyEur = +aiRawMonthlyEur.toFixed(2);
    aiEffMonthlyEur = +aiEffMonthlyEur.toFixed(2);
    const aiEffAnnualEur = +(aiEffMonthlyEur * 12).toFixed(2);
    const baselineFullEur = +STANDING_YT.eurEquivalent.toFixed(2);
    const includeYt = ytIncluded(stack);
    const ytFamilyInPl = ytFamilyIsos.has(STANDING_YT.iso2);
    const baselineAppliedEur = includeYt ? baselineFullEur : 0;
    const rawMonthlyEur = +(aiRawMonthlyEur + baselineAppliedEur).toFixed(2);
    const effMonthlyEur = +(aiEffMonthlyEur + baselineAppliedEur).toFixed(2);
    const rawAnnualEur = +(rawMonthlyEur * 12).toFixed(2);
    const effAnnualEur = +(effMonthlyEur * 12).toFixed(2);

    const gcpCreditsEur = +(gcpCreditsUsd * EUR_PER_USD).toFixed(2);
    const apiCreditsEur = +(apiCreditsUsd * EUR_PER_USD).toFixed(2);
    const combinedCreditsUsd = +(gcpCreditsUsd + apiCreditsUsd).toFixed(2);
    const combinedCreditsEur = +(combinedCreditsUsd * EUR_PER_USD).toFixed(2);
    const netAfterCreditsEur = +(effMonthlyEur - combinedCreditsEur).toFixed(2);

    const codingCovered = ['Anthropic', 'OpenAI', 'Google'].filter(c => brandCounts[c] > 0).length;
    const hasClaudeDuet = codingToolsSet.has('Claude Duet') || Array.from(productFeaturesSet).some(f => f.includes('Claude Duet'));
    const hasChatgptDots = codingToolsSet.has('ChatGPT Dots') || Array.from(productFeaturesSet).some(f => f.includes('ChatGPT Dots'));

    let revolutGoStatus = 'excluded';
    let revolutGoValueEur = 0;
    let revolutGoOverlapEur = 0;
    if (state.includeRevolutGo) {
      if (brandCounts.OpenAI === 0) {
        revolutGoStatus = 'active_free';
        revolutGoValueEur = +REVOLUT_GO.eurValue.toFixed(2);
        for (const m of REVOLUT_GO.modelsAccess) {
          modelsSet.add(`${m} [ChatGPT Go (Revolut)]`);
        }
        for (const pf of REVOLUT_GO.productFeatures) {
          if (!pf.startsWith('Excludes ')) {
            productFeaturesSet.add(`ChatGPT Go (Revolut): ${pf}`);
          }
        }
      } else {
        revolutGoStatus = 'superseded';
        revolutGoOverlapEur = +REVOLUT_GO.eurValue.toFixed(2);
      }
    }

    const codingToolsList = Array.from(codingToolsSet);
    const productFeaturesList = Array.from(productFeaturesSet);

    // Generate Redundancy & Synergy Alerts
    const synergies = [];
    const warnings = [];

    if (revolutGoStatus === 'active_free') {
      synergies.push(`Revolut Ultra ChatGPT Go Active (${fmtEur(REVOLUT_GO.eurValue)}/mo value at €0 extra): Covers light/everyday ChatGPT usage (GPT-6 Instant, light reasoning, 10x Free uploads & image gen + ${REVOLUT_GO.guestPassMonths}-mo Buddy pass) without paying for an OpenAI slot (excludes full Codex CLI/Cloud & ChatGPT Dots).`);
    }
    if (codingCovered === 3) {
      synergies.push('Tri-Ecosystem Coding Trifecta: Claude Code + Codex + Antigravity IDE / Gemini CLI all active with zero single-vendor lockout.');
    } else if (codingCovered === 2) {
      synergies.push('Dual-Engine Coding Coverage: 2 of 3 major agent ecosystems active.');
    }
    if (hasClaudeDuet && hasChatgptDots) {
      synergies.push('Dual Proactive Cloud Agents: Both Claude Duet (excl. EEA/UK/CH) and ChatGPT Dots active for asynchronous background workflows.');
    }
    if (googleSlotCount >= 1 && resolved.some(x => x.slot.co === 'Google' && x.split > 1) && (brandCounts.Anthropic > 0 || brandCounts.OpenAI > 0)) {
      synergies.push('Family + Solo Power Synergy: Splitting Google across household seats cuts shared AI/storage cost while funding solo power coding.');
    }
    if (countriesUsed.size >= 2) {
      synergies.push(`Cross-Border Geo-Arbitrage: Sourced across ${countriesUsed.size} countries (${Array.from(countriesUsed).join(', ')}) to capture per-brand local minima.`);
    }
    if (combinedCreditsEur > 0 && effMonthlyEur > 0) {
      const pct = Math.round((combinedCreditsEur / effMonthlyEur) * 100);
      const creditParts = [];
      if (gcpCreditsEur > 0) creditParts.push(`Google Cloud ${fmtEur(gcpCreditsEur)}`);
      if (apiCreditsEur > 0) creditParts.push(`AI API ${fmtEur(apiCreditsEur)}`);
      const detail = creditParts.join(' + ');
      if (pct >= 80) {
        synergies.push(`Dev & Cloud Credit Rebate Offset: Bundled credits equal ${pct}% of total out-of-pocket (${fmtEur(combinedCreditsEur)}/mo eq.: ${detail}).`);
      } else {
        synergies.push(`Dev & Cloud Credits Bonus: ${fmtEur(combinedCreditsEur)}/mo eq. (${detail}; Google Cloud 12-mo rolling manager-only, AI API monthly no-rollover).`);
      }
    }
    if (storageTb >= 20) {
      synergies.push(`Cloud Storage & Flow Bundle: ${storageTb} TB shared Google One storage + ${flowCredits.toLocaleString()} Flow credits/mo${hasVeoLiteFree ? ' + 0-credit Veo 3.1 Lite' : ''}.`);
    }

    const ytCostStr = `${STANDING_YT.localCurrency} ${STANDING_YT.localPrice.toFixed(2)}/mo = ${fmtEur(STANDING_YT.eurEquivalent)}/mo`;
    if (includeYt) {
      if (ytFamilyInPl) {
        warnings.push(`YouTube Paid Twice (${STANDING_YT.iso2}): Google AI Ultra billed in ${STANDING_YT.country} includes YouTube Premium Family (${STANDING_YT.familySlots}p) and can replace your ${STANDING_YT.service} (${ytCostStr}). Click "Remove PL YT Family" in this stack to drop it.`);
      } else if (ytBest !== 'none') {
        const planYtName = ytBest === 'yt_premium_family_6p' ? 'Google AI Ultra (YT Premium Family, billed outside PL)' : 'Google AI Pro (YT Premium Lite Individual)';
        warnings.push(`YouTube Already Covered (PL Family): ${planYtName} yields €0 incremental YouTube savings — your ${STANDING_YT.service} (${ytCostStr}) stays, because only a YT Family plan billed in ${STANDING_YT.country} can replace the PL family group.`);
      }
    } else if (ytFamilyInPl) {
      synergies.push(`PL YT Family Replaced: Google AI Ultra billed in ${STANDING_YT.country} includes YouTube Premium Family (${STANDING_YT.familySlots}p), so this stack drops the ${STANDING_YT.service} (${ytCostStr}).`);
    } else {
      warnings.push(`PL YT Family Removed Without Replacement: This stack excludes the ${STANDING_YT.service} (${ytCostStr}), but no Google AI Ultra slot billed in ${STANDING_YT.country} gives the PL family group YouTube Premium Family.`);
    }
    if (revolutGoStatus === 'superseded') {
      warnings.push(`Revolut Ultra ChatGPT Go Overlap (${fmtEur(REVOLUT_GO.eurValue)}/mo): Your paid OpenAI plan supersedes the ${fmtEur(REVOLUT_GO.eurValue)}/mo ChatGPT Go perk included in Revolut Ultra (OpenAI does not discount Plus/Pro by €8 at checkout).`);
    }
    if (googleSlotCount > 1) {
      warnings.push(`Google Overlap (${googleSlotCount} slots): Google One storage (${storageTb} TB raw) and YouTube benefits do NOT stack on one Google Account — separate accounts required.`);
    }
    if (brandCounts.OpenAI > 1) {
      warnings.push(`Duplicate OpenAI (${brandCounts.OpenAI} slots): Consumer ChatGPT seats & API credits are strictly 1-user per email.`);
    }
    if (brandCounts.Anthropic > 1) {
      warnings.push(`Duplicate Anthropic (${brandCounts.Anthropic} slots): Consumer Claude seats require separate phone-verified accounts (max 3/number).`);
    }
    if (iosGoogleLockout > 0) {
      warnings.push('Google Apple iOS Lockout: iOS-billed Google slots block AI credit top-ups, discounted YT upgrades, and direct Web upgrades to Ultra.');
    }
    if (channelSavings >= 0.5) {
      warnings.push(`Channel Arbitrage Available: Switching Web/iOS channel on flagged slot(s) saves ${fmtEur(channelSavings)}/mo in the exact same country.`);
    }
    if (taxCounts.exc > 0 || taxCounts.state > 0) {
      warnings.push(`Tax-Exclusive Exposure: ${taxCounts.exc + taxCounts.state} slot(s) exclude VAT/GST/state sales tax at list price — checkout total may be higher.`);
    }
    if (exoticUsed.size > 0) {
      warnings.push(`Exotic FX Spread Note (${Array.from(exoticUsed).join(', ')}): Revolut Ultra applies 0% fee, but minor/exotic settlement spreads may apply.`);
    }
    if (flaggedCount > 0) {
      warnings.push(`Phase 3 Sanity Flag on ${flaggedCount} slot(s): >40% US deviation or tier ratio <2× (hover ⚠ badge for details).`);
    }
    if (unverifiedCount > 0) {
      warnings.push(`${unverifiedCount} slot(s) currently N/A or UNVERIFIED for selected channel/cycle — use the orange quick-fix button inside the slot.`);
    }

    return {
      resolved,
      aiRawMonthlyEur,
      aiEffMonthlyEur,
      aiEffAnnualEur,
      baselineFullEur,
      baselineAppliedEur,
      includeYt,
      ytFamilyInPl,
      rawMonthlyEur,
      effMonthlyEur,
      rawAnnualEur,
      effAnnualEur,
      verifiedCount,
      unverifiedCount,
      storageTb,
      flowCredits,
      hasVeoLiteFree,
      gcpCreditsUsd,
      gcpCreditsEur,
      gcpBreakdown,
      apiCreditsUsd,
      apiCreditsEur,
      apiBreakdown,
      combinedCreditsUsd,
      combinedCreditsEur,
      netAfterCreditsEur,
      ytBest,
      ytSlotCount,
      googleSlotCount,
      maxFamilySeats,
      maxContextTokens,
      brandCounts,
      brandBestTier,
      codingCovered,
      hasClaudeDuet,
      hasChatgptDots,
      revolutGoStatus,
      revolutGoValueEur,
      revolutGoOverlapEur,
      modelsList: Array.from(modelsSet),
      codingToolsList,
      productFeaturesList,
      synergyTags,
      taxCounts,
      countriesUsed: Array.from(countriesUsed),
      channelSavings: +channelSavings.toFixed(2),
      synergies,
      warnings
    };
  }

  function ytDisplay(m) {
    const { ytBest, ytSlotCount, includeYt } = m;
    const baseBadge = includeYt
      ? `<span class="badge b-inc" title="${esc(STANDING_YT.reason)}">PL YT Family (${fmtEur(STANDING_YT.eurEquivalent)}/mo)</span>`
      : `<span class="badge b-unk" title="PL YT Family is removed from this stack only">PL YT Family (removed)</span>`;
    let planNote = '';
    if (ytBest === 'yt_premium_family_6p') {
      planNote = includeYt
        ? ' <span class="badge b-exc" title="Already covered by standing Poland YT Premium Family — €0 incremental YT savings">Plan YT Family: €0 extra</span>'
        : ` <span class="badge b-inc" title="The Google AI Ultra plan in this stack provides YouTube Premium Family">Plan YT Family${m.ytFamilyInPl ? ' (PL)' : ''}: active</span>`;
    } else if (ytBest === 'yt_premium_lite_1p') {
      planNote = includeYt
        ? ' <span class="badge b-exc" title="Already covered by standing Poland YT Premium Family — €0 incremental YT savings">Plan YT Lite: €0 extra</span>'
        : ' <span class="badge b-unk" title="YouTube Premium Lite Individual covers 1 person only">Plan YT Lite (1p only)</span>';
    }
    const dup = ytSlotCount > 1 ? ' <span class="badge b-exc">Multi-Google Overlap</span>' : '';
    return baseBadge + planNote + dup;
  }

  function revolutGoDisplay(m, compact = false) {
    const valStr = fmtEur(REVOLUT_GO.eurValue);
    if (m.revolutGoStatus === 'active_free') {
      const label = compact
        ? `Revolut Go: Active · ${valStr}/mo value (€0 cost)`
        : `Active · ${valStr}/mo value (€0 cost)`;
      return `<span class="badge b-inc" title="${esc(REVOLUT_GO.note)}">${esc(label)}</span>`;
    }
    if (m.revolutGoStatus === 'superseded') {
      const label = compact
        ? `Revolut Go: Superseded (${valStr} overlap)`
        : `Superseded (${valStr} overlap)`;
      return `<span class="badge b-exc" title="${esc(REVOLUT_GO.note)}">${esc(label)}</span>`;
    }
    const label = compact ? 'Revolut Go: Excluded' : 'Excluded (toggle OFF)';
    return `<span class="badge b-unk" title="Revolut Ultra ChatGPT Go toggle is currently OFF">${esc(label)}</span>`;
  }

  function deltaBadgeHtml(val, baseVal, invertGood = false) {
    if (!state.showDelta || baseVal == null || val == null) return '';
    const diff = +(val - baseVal).toFixed(2);
    if (Math.abs(diff) < 0.01) return '<span class="delta-pill delta-same">±€0.00</span>';
    const isGood = invertGood ? diff > 0 : diff < 0;
    const sign = diff > 0 ? '+' : '-';
    return `<span class="delta-pill ${isGood ? 'delta-cheaper' : 'delta-pricier'}">${sign}${fmtEur(Math.abs(diff))}/mo</span>`;
  }

  function renderSlotHtml(item, stackIdx, slotIdx) {
    const { slot, perk, rec, verified, split, rawEur, effEur, channelTip, fallbackRec } = item;
    const tiers = getTiersForBrand(slot.co);
    const planLabel = perk ? perk.plan_name : `${slot.co} ${slot.tier.replace('_', ' ')}`;

    const perkTags = [];
    if (perk) {
      if (perk.storage_tb > 0) perkTags.push({ label: `${perk.storage_tb} TB`, cls: '' });
      if (perk.flow_credits_monthly > 0) perkTags.push({ label: `${perk.flow_credits_monthly.toLocaleString()} Flow`, cls: '' });
      if (perk.gcp_credits_usd > 0) perkTags.push({ label: `${fmtEur(perk.gcp_credits_usd * EUR_PER_USD)} Cloud`, cls: '', title: 'Google Cloud / Developer Program credits (12-mo rolling, manager-only)' });
      if (perk.api_credits_usd > 0) perkTags.push({ label: `${fmtEur(perk.api_credits_usd * EUR_PER_USD)} API eq.`, cls: '', title: 'Monthly Console API credits (no rollover)' });
      if ((perk.coding_tools || []).includes('Claude Duet')) {
        perkTags.push({ label: 'Claude Duet', cls: 'perk-proactive', title: 'Proactive background cloud agent (excluded in EEA/UK/CH at Dec 2026 launch)' });
      }
      if ((perk.coding_tools || []).includes('ChatGPT Dots')) {
        perkTags.push({ label: 'ChatGPT Dots', cls: 'perk-proactive', title: 'Always-on background cloud agents' });
      }
      const stackYtOn = ytIncluded(state.stacks[stackIdx]);
      if (perk.youtube_benefit === 'yt_premium_family_6p' && !stackYtOn) {
        perkTags.push({ label: slot.iso2 === STANDING_YT.iso2 ? 'YT Family (replaces PL YT)' : 'YT Family (active)', cls: '', title: 'PL YT Family is removed from this stack. This plan provides YouTube Premium Family.' });
      } else if (perk.youtube_benefit === 'yt_premium_family_6p') {
        perkTags.push({ label: 'YT Family (€0 extra)', cls: 'perk-redundant', title: 'Already covered by standing Poland YT Premium Family — €0 incremental YT savings' });
      } else if (perk.youtube_benefit === 'yt_premium_lite_1p' && !stackYtOn) {
        perkTags.push({ label: 'YT Lite (1p)', cls: '', title: 'PL YT Family is removed from this stack. This plan provides YouTube Premium Lite for 1 person only.' });
      } else if (perk.youtube_benefit === 'yt_premium_lite_1p') {
        perkTags.push({ label: 'YT Lite (€0 extra)', cls: 'perk-redundant', title: 'Already covered by standing Poland YT Premium Family — €0 incremental YT savings' });
      }
      perkTags.push({ label: perk.context_window_tokens >= 1000000 ? '1M ctx' : `${Math.round(perk.context_window_tokens / 1000)}K ctx`, cls: '' });
    }

    const tierOpts = tiers.map(t => {
      const tp = PERKS[`${slot.co}|${t}`];
      const lbl = tp ? tp.plan_name : (TIER_LABELS[t] || t);
      return `<option value="${t}" ${slot.tier === t ? 'selected' : ''}>${esc(lbl)}</option>`;
    }).join('');

    const countryOpts = COUNTRIES.map(c =>
      `<option value="${c.i}" ${slot.iso2 === c.i ? 'selected' : ''}>${esc(c.c)} (${c.i})</option>`
    ).join('');

    const webRec = recMap.get(`${slot.co}|${slot.tier}|${slot.iso2}|web|${slot.cy}`);
    const iosRec = recMap.get(`${slot.co}|${slot.tier}|${slot.iso2}|ios_app_store|${slot.cy}`);
    const webHint = (webRec && webRec.st === 'VERIFIED') ? ` (${fmtEur(webRec.eur)})` : ' (N/A)';
    const iosHint = (iosRec && iosRec.st === 'VERIFIED') ? ` (${fmtEur(iosRec.eur)})` : ' (N/A)';

    const moRec = recMap.get(`${slot.co}|${slot.tier}|${slot.iso2}|${slot.ch}|monthly`);
    const anRec = recMap.get(`${slot.co}|${slot.tier}|${slot.iso2}|${slot.ch}|annual`);
    const moHint = (moRec && moRec.st === 'VERIFIED') ? ` (${fmtEur(moRec.eur)}/mo)` : ' (N/A)';
    const anHint = (anRec && anRec.st === 'VERIFIED') ? ` (${fmtEur(anRec.eur)}/mo)` : ' (N/A)';

    const splitHtml = slot.co === 'Google'
      ? `<select data-sfield="split" data-stack="${stackIdx}" data-slot="${slotIdx}">
          ${[1, 2, 3, 4, 5, 6].map(n => `<option value="${n}" ${split === n ? 'selected' : ''}>÷${n} ${n === 1 ? '(solo)' : 'users'}</option>`).join('')}
        </select>`
      : `<select disabled title="Only Google AI plans support 1–6 family sharing"><option>1 seat (no split)</option></select>`;

    return `
      <div class="stack-slot co-${slot.co}">
        <div class="slot-top">
          <div class="slot-title">
            ${coBadge(slot.co)}
            <span>${esc(planLabel)}</span>
          </div>
          <div class="slot-price-group">
            <div class="slot-price num">
              ${verified
                ? (split > 1
                    ? `<span style="color:var(--ok)">${fmtEur(effEur)}</span><span class="muted" style="font-size:10.5px;font-weight:500">/mo (÷${split} of ${fmtEur(rawEur)})</span>`
                    : `${fmtEur(rawEur)}<span class="muted" style="font-size:10.5px;font-weight:500">/mo</span>`)
                : '<span style="color:var(--danger);font-size:12px;">Unavailable</span>'}
            </div>
            <button class="btn-xs" title="Switch to cheapest verified country & channel globally" data-action="cheapest-slot" data-stack="${stackIdx}" data-slot="${slotIdx}">⚡</button>
            <button class="btn-xs btn-danger" title="Remove slot" data-action="remove-slot" data-stack="${stackIdx}" data-slot="${slotIdx}">✕</button>
          </div>
        </div>

        <div class="slot-grid">
          <div class="slot-field">
            <label>Brand</label>
            <select data-sfield="co" data-stack="${stackIdx}" data-slot="${slotIdx}">
              ${['Google', 'OpenAI', 'Anthropic'].map(b => `<option value="${b}" ${slot.co === b ? 'selected' : ''}>${b}</option>`).join('')}
            </select>
          </div>
          <div class="slot-field">
            <label>Tier</label>
            <select data-sfield="tier" data-stack="${stackIdx}" data-slot="${slotIdx}">${tierOpts}</select>
          </div>
          <div class="slot-field">
            <label>Country</label>
            <select data-sfield="iso2" data-stack="${stackIdx}" data-slot="${slotIdx}">${countryOpts}</select>
          </div>
          <div class="slot-field">
            <label>Channel</label>
            <select data-sfield="ch" data-stack="${stackIdx}" data-slot="${slotIdx}">
              <option value="web" ${slot.ch === 'web' ? 'selected' : ''}>Web${webHint}</option>
              <option value="ios_app_store" ${slot.ch === 'ios_app_store' ? 'selected' : ''}>Apple iOS${iosHint}</option>
            </select>
          </div>
          <div class="slot-field">
            <label>Cycle</label>
            <select data-sfield="cy" data-stack="${stackIdx}" data-slot="${slotIdx}">
              <option value="monthly" ${slot.cy === 'monthly' ? 'selected' : ''}>Monthly${moHint}</option>
              <option value="annual" ${slot.cy === 'annual' ? 'selected' : ''}>Annual${anHint}</option>
            </select>
          </div>
          <div class="slot-field">
            <label>Family Split</label>
            ${splitHtml}
          </div>
        </div>

        <div class="slot-meta">
          ${verified
            ? `<span class="num muted"><strong>${fmtLocal(rec.cur, rec.lp)}</strong></span>${chBadge(rec.ch)}${taxBadge(rec.tx)}${flagBadge(rec.fl)}`
            : `<span class="badge b-unk">${rec ? esc(rec.st) : 'NO RECORD'}</span>`}
          ${perkTags.map(t => `<span class="perk-tag ${t.cls || ''}"${t.title ? ` title="${esc(t.title)}"` : ''}>${esc(t.label)}</span>`).join('')}
          ${channelTip ? `<button class="slot-tip-btn" data-action="use-alt-ch" data-stack="${stackIdx}" data-slot="${slotIdx}" data-ch="${channelTip.ch}">💡 Save ${fmtEur(channelTip.save)} on ${channelTip.ch === 'web' ? 'Web' : 'iOS'}</button>` : ''}
          ${!verified && fallbackRec ? `<button class="slot-fix-btn" data-action="fix-slot" data-stack="${stackIdx}" data-slot="${slotIdx}" data-ch="${fallbackRec.ch}" data-cy="${fallbackRec.cy}">Fix → ${fallbackRec.ch === 'web' ? 'Web' : 'iOS'} ${fallbackRec.cy} (${fmtEur(fallbackRec.eur)})</button>` : ''}
        </div>
      </div>
    `;
  }

  function renderStackColumns(metricsList) {
    const container = document.getElementById('stackColumns');
    const baseEff = metricsList[0]?.effMonthlyEur ?? null;
    const baseCredits = metricsList[0]?.combinedCreditsEur ?? null;

    const visibleIndices = state.showC ? [0, 1, 2] : [0, 1];
    container.innerHTML = visibleIndices.map(idx => {
      const stack = state.stacks[idx];
      const m = metricsList[idx];
      const cloneTargets = [0, 1, 2].filter(j => j !== idx && (j !== 2 || state.showC));
      const cloneBtns = cloneTargets.map(j =>
        `<button class="btn-xs" data-action="clone-stack" data-from="${idx}" data-to="${j}" title="Clone Stack ${stack.id} into Stack ${state.stacks[j].id}">Clone → ${state.stacks[j].id}</button>`
      ).join('');

      const deltaHtml = idx > 0 ? deltaBadgeHtml(m.effMonthlyEur, baseEff, false) : '';
      const creditsDeltaHtml = idx > 0 ? deltaBadgeHtml(m.combinedCreditsEur, baseCredits, true) : '';

      const codingItems = [
        ['Anthropic', 'Claude Code', m.brandBestTier.Anthropic],
        ['OpenAI', 'Codex', m.brandBestTier.OpenAI],
        ['Google', 'Antigravity', m.brandBestTier.Google]
      ].map(([co, name, tier]) => {
        const covered = !!tier;
        const sub = covered ? esc(tier.replace('_Appendix', '').replace('_', ' ')) : 'Not in stack';
        return `<div class="coding-pill ${covered ? 'covered' : ''}"><div>${name}</div><div style="font-size:10px;opacity:0.85">${sub}</div></div>`;
      }).join('');

      const proactiveItems = [
        ['Claude Duet', m.hasClaudeDuet, m.hasClaudeDuet ? 'Active · excl. EEA/UK/CH' : 'Not in stack'],
        ['ChatGPT Dots', m.hasChatgptDots, m.hasChatgptDots ? 'Always-on Cloud Dots' : 'Not in stack']
      ].map(([name, covered, sub]) =>
        `<div class="coding-pill ${covered ? 'covered' : ''}"><div>${name}</div><div style="font-size:10px;opacity:0.85">${esc(sub)}</div></div>`
      ).join('');

      const alertsHtml = [
        ...m.synergies.map(s => `<div class="stack-alert synergy">✓ ${esc(s)}</div>`),
        ...m.warnings.map(w => `<div class="stack-alert warn">⚠ ${esc(w)}</div>`)
      ].join('');

      const kpiCostLabel = m.includeYt ? 'Total Out-of-Pocket (Eff./User)' : 'AI Plans Subtotal (Eff./User)';
      const ytToggleBtn = m.includeYt
        ? `<button class="btn-xs stack-yt-btn${m.ytFamilyInPl ? ' btn-suggest' : ''}" data-action="toggle-yt" data-stack="${idx}" title="Remove the PL YouTube Premium Family cost from Stack ${stack.id} only">✕ Remove PL YT Family</button>`
        : `<button class="btn-xs stack-yt-btn" data-action="toggle-yt" data-stack="${idx}" title="Add the PL YouTube Premium Family cost to Stack ${stack.id} only">+ Add PL YT Family (${fmtEur(m.baselineFullEur)})</button>`;
      const kpiCostSub = m.includeYt
        ? `<div class="stack-cost-breakdown num"><span>AI ${fmtEur(m.aiEffMonthlyEur)}</span><span>+</span><span>YT PL ${fmtEur(m.baselineAppliedEur)}</span><span>=</span><strong>${fmtEur(m.effMonthlyEur)}/mo</strong></div>
           <div class="stack-kpi-sub num">${fmtEur(m.effAnnualEur)}/yr · Raw unsplit ${fmtEur(m.rawMonthlyEur)}/mo</div>`
        : `<div class="stack-kpi-sub num">${fmtEur(m.aiEffAnnualEur)}/yr · Raw ${fmtEur(m.aiRawMonthlyEur)}/mo (PL YT ${fmtEur(m.baselineFullEur)} removed)</div>`;

      return `
        <div class="stack-card stack-${stack.id}">
          <div class="stack-head">
            <div class="stack-head-left">
              <div class="stack-letter stack-letter-${stack.id}">${stack.id}</div>
              <input type="text" class="stack-title-input" data-stack-name="${idx}" value="${esc(stack.name)}" aria-label="Stack ${stack.id} name" />
            </div>
            <div class="stack-actions">
              ${cloneBtns}
              <button class="btn-xs" data-action="optimize-stack" data-stack="${idx}" title="Pick cheapest verified country & channel globally for every slot">⚡ Optimize Geo</button>
              <button class="btn-xs btn-danger" data-action="clear-stack" data-stack="${idx}" title="Clear all slots">Clear</button>
            </div>
          </div>

          <div class="stack-kpi-strip">
            <div class="stack-kpi-box">
              <div class="stack-kpi-label">${kpiCostLabel}</div>
              <div class="stack-kpi-val num"><span>${fmtEur(m.effMonthlyEur)}</span><span class="muted" style="font-size:11px;font-weight:600">/mo</span>${deltaHtml}</div>
              ${kpiCostSub}
              <div class="stack-yt-toggle">${ytToggleBtn}</div>
            </div>
            <div class="stack-kpi-box">
              <div class="stack-kpi-label">Dev &amp; Cloud Credits</div>
              <div class="stack-kpi-val num"><span>${fmtEur(m.combinedCreditsEur)}</span><span class="muted" style="font-size:11px;font-weight:600">/mo eq.</span>${creditsDeltaHtml}</div>
              <div class="stack-kpi-sub num">Cloud ${fmtEur(m.gcpCreditsEur)} + API ${fmtEur(m.apiCreditsEur)} · Net: <strong>${fmtSignedEur(m.netAfterCreditsEur)}/mo</strong></div>
            </div>
            <div class="stack-kpi-box">
              <div class="stack-kpi-label">Storage &amp; Video</div>
              <div class="stack-kpi-val num">${m.storageTb} TB <span class="muted" style="font-size:12px;font-weight:600">· ${m.flowCredits.toLocaleString()} Flow</span></div>
              <div class="stack-kpi-sub">${m.hasVeoLiteFree ? '+ Unlimited 0-credit Veo 3.1 Lite' : (m.flowCredits > 0 ? 'Monthly Flow/Veo studio credits' : 'No cloud storage / Flow included')}</div>
            </div>
            <div class="stack-kpi-box">
              <div class="stack-kpi-label">YouTube &amp; Revolut Perks</div>
              <div class="stack-kpi-val" style="font-size:12.5px;gap:4px;">
                <div class="stack-perk-line">${ytDisplay(m)}</div>
                <div class="stack-perk-line">${revolutGoDisplay(m, true)}</div>
              </div>
              <div class="stack-kpi-sub">${m.includeYt ? (m.ytBest !== 'none' ? 'YT covered by PL Family' : `PL YT (${STANDING_YT.familySlots}p) included`) : (m.ytBest === 'yt_premium_family_6p' ? 'YT Family via Google plan' : 'No YT Family in stack')} · ${m.revolutGoStatus === 'active_free' ? 'ChatGPT Go €0 cost' : (m.revolutGoStatus === 'superseded' ? 'Paid OpenAI supersedes Go' : 'Revolut Go OFF')} · ${m.maxFamilySeats > 1 ? `Up to ${m.maxFamilySeats} Google seats` : '1 seat/sub'}</div>
            </div>
          </div>

          <div class="stack-slots">
            ${m.resolved.length
              ? m.resolved.map((item, sIdx) => renderSlotHtml(item, idx, sIdx)).join('')
              : `<div class="muted" style="text-align:center;padding:18px;border:1px dashed var(--border);border-radius:10px;">No subscriptions in Stack ${stack.id}. Click <strong>+ Add Subscription Slot</strong> or pick a Preset above.</div>`}
          </div>

          <button class="btn" style="width:100%;" data-action="add-slot" data-stack="${idx}">+ Add Subscription Slot</button>

          <div class="coding-meter">
            <div class="coding-meter-head">
              <span>Coding &amp; Proactive Agents</span>
              <span class="badge ${m.codingCovered === 3 ? 'b-inc' : (m.codingCovered >= 2 ? 'b-Medium' : 'b-unk')}">${m.codingCovered} / 3 Coding Ecosystems</span>
            </div>
            <div class="coding-pills">${codingItems}</div>
            <div class="proactive-pills">${proactiveItems}</div>
          </div>

          ${alertsHtml ? `<div class="stack-alerts">${alertsHtml}</div>` : ''}
        </div>
      `;
    }).join('');
  }

  function truncText(s, maxLen) {
    const str = String(s || '').trim();
    return str.length > maxLen ? str.slice(0, maxLen - 1).trimEnd() + '…' : str;
  }

  function renderSvgCharts(metricsList) {
    const activeIndices = state.showC ? [0, 1, 2] : [0, 1];
    const active = activeIndices.map(i => ({ stack: state.stacks[i], m: metricsList[i] }));
    const colors = { A: 'var(--accent)', B: 'var(--openai)', C: 'var(--anthropic)' };

    // 1. Out-of-Pocket (AI + Standing PL YT) vs. Dev & Cloud Credits Grouped Horizontal Bar Chart
    const maxCost = Math.max(
      50,
      ...active.flatMap(x => [
        x.m.effMonthlyEur,
        x.m.combinedCreditsEur,
        Math.max(0, x.m.netAfterCreditsEur)
      ])
    );
    const rowH = 78;
    const svgH1 = 30 + active.length * rowH + 18;
    const labelW = 180;
    const plotW = 260;
    const valW = 260;
    const totalW = labelW + plotW + valW;

    let bars1 = '';
    active.forEach((x, idx) => {
      const y0 = 28 + idx * rowH;
      const wAi = x.m.aiEffMonthlyEur > 0 ? Math.max(2, (x.m.aiEffMonthlyEur / maxCost) * plotW) : 0;
      const wYt = x.m.baselineAppliedEur > 0 ? Math.max(2, (x.m.baselineAppliedEur / maxCost) * plotW) : 0;
      const wTot = wAi + wYt;

      const wGcp = x.m.gcpCreditsEur > 0 ? Math.max(2, (x.m.gcpCreditsEur / maxCost) * plotW) : 0;
      const wApi = x.m.apiCreditsEur > 0 ? Math.max(2, (x.m.apiCreditsEur / maxCost) * plotW) : 0;
      const wCred = Math.max(2, wGcp + wApi);

      const netPos = Math.max(0, x.m.netAfterCreditsEur);
      const wNet = x.m.netAfterCreditsEur > 0 ? Math.max(2, (netPos / maxCost) * plotW) : 2;
      const titleStr = `Stack ${x.stack.id}: ${truncText(x.stack.name, 19)}`;

      const totLabel = x.m.baselineAppliedEur > 0
        ? `Total ${fmtEur(x.m.effMonthlyEur)} (AI ${fmtEur(x.m.aiEffMonthlyEur)} + YT ${fmtEur(x.m.baselineAppliedEur)})`
        : `AI ${fmtEur(x.m.aiEffMonthlyEur)} (YT excl.)`;
      const credLabel = `Credits ${fmtEur(x.m.combinedCreditsEur)} (Cloud ${fmtEur(x.m.gcpCreditsEur)} + API ${fmtEur(x.m.apiCreditsEur)})`;
      const netLabel = `Net After Credits ${fmtSignedEur(x.m.netAfterCreditsEur)}/mo`;

      bars1 += `
        <text x="4" y="${y0 + 18}" font-size="11.5" font-weight="700" fill="var(--text)">${esc(titleStr)}</text>
        <text x="4" y="${y0 + 34}" font-size="10.5" fill="var(--text-subtle)">${x.stack.slots.length} slot(s) · ${esc(truncText(x.m.countriesUsed.join('/') || '—', 20))}</text>
        ${wAi > 0 ? `<rect x="${labelW}" y="${y0 + 4}" width="${wAi.toFixed(1)}" height="14" rx="3" fill="${colors[x.stack.id]}"></rect>` : ''}
        ${wYt > 0 ? `<rect x="${(labelW + wAi).toFixed(1)}" y="${y0 + 4}" width="${wYt.toFixed(1)}" height="14" rx="3" fill="var(--warn)" opacity="0.88"></rect>` : ''}
        <text x="${(labelW + Math.max(2, wTot) + 6).toFixed(1)}" y="${y0 + 15}" font-size="10.5" font-weight="700" fill="var(--text)">${esc(totLabel)}</text>
        ${wGcp > 0 ? `<rect x="${labelW}" y="${y0 + 23}" width="${wGcp.toFixed(1)}" height="12" rx="3" fill="var(--google)"></rect>` : ''}
        ${wApi > 0 ? `<rect x="${(labelW + wGcp).toFixed(1)}" y="${y0 + 23}" width="${wApi.toFixed(1)}" height="12" rx="3" fill="var(--ok)"></rect>` : ''}
        ${wGcp === 0 && wApi === 0 ? `<rect x="${labelW}" y="${y0 + 23}" width="2" height="12" rx="1" fill="var(--border)"></rect>` : ''}
        <text x="${(labelW + wCred + 6).toFixed(1)}" y="${y0 + 33}" font-size="10.5" font-weight="600" fill="var(--ok)">${esc(credLabel)}</text>
        <rect x="${labelW}" y="${y0 + 40}" width="${wNet.toFixed(1)}" height="11" rx="3" fill="${x.m.netAfterCreditsEur <= 0 ? 'var(--ok)' : 'var(--text-subtle)'}" opacity="0.55"></rect>
        <text x="${(labelW + wNet + 6).toFixed(1)}" y="${y0 + 49}" font-size="10.5" fill="var(--text-muted)">${esc(netLabel)}</text>
        <line x1="0" y1="${y0 + 66}" x2="${totalW}" y2="${y0 + 66}" stroke="var(--border)" stroke-dasharray="3,3"></line>
      `;
    });

    document.getElementById('stackCostSvg').innerHTML = `
      <svg viewBox="0 0 ${totalW} ${svgH1}" role="img" aria-label="Monthly Out-of-Pocket vs Dev and Cloud Credits Chart">
        <g font-size="10.5" fill="var(--text-subtle)">
          <rect x="${labelW}" y="4" width="10" height="10" rx="2" fill="var(--accent)"></rect>
          <text x="${labelW + 14}" y="13">AI Subtotal</text>
          <rect x="${labelW + 86}" y="4" width="10" height="10" rx="2" fill="var(--warn)" opacity="0.88"></rect>
          <text x="${labelW + 100}" y="13">Standing PL YT</text>
          <rect x="${labelW + 194}" y="4" width="10" height="10" rx="2" fill="var(--google)"></rect>
          <text x="${labelW + 208}" y="13">Cloud Credits</text>
          <rect x="${labelW + 292}" y="4" width="10" height="10" rx="2" fill="var(--ok)"></rect>
          <text x="${labelW + 306}" y="13">AI API Credits</text>
          <rect x="${labelW + 394}" y="4" width="10" height="10" rx="2" fill="var(--text-subtle)" opacity="0.55"></rect>
          <text x="${labelW + 408}" y="13">Net After Credits</text>
        </g>
        ${bars1}
      </svg>
    `;

    // 2. Normalized Capability & Resource Bars (0-100%)
    const dims = [
      { label: 'Coding Agents (/3)', fn: m => (m.codingCovered / 3) * 100, fmt: m => `${m.codingCovered}/3` },
      { label: 'Cloud Storage (30 TB)', fn: m => Math.min(100, (m.storageTb / 30) * 100), fmt: m => `${m.storageTb} TB` },
      { label: 'Flow Credits (25K)', fn: m => Math.min(100, (m.flowCredits / 25000) * 100), fmt: m => m.flowCredits.toLocaleString() },
      { label: 'Cloud+API Credits (€735)', fn: m => Math.min(100, (m.combinedCreditsEur / (800 * EUR_PER_USD)) * 100), fmt: m => fmtEur(m.combinedCreditsEur) },
      { label: 'Family Seats (/6)', fn: m => (m.maxFamilySeats / 6) * 100, fmt: m => `${m.maxFamilySeats} seats` }
    ];
    const dRowH = 44;
    const svgH2 = 28 + dims.length * dRowH + 10;
    const dLabelW = 158;
    const dPlotW = 222;
    const dValW = 300;
    const dTotalW = dLabelW + dPlotW + dValW;
    const barH = Math.max(7, Math.floor(26 / active.length));

    let bars2 = '';
    dims.forEach((d, dIdx) => {
      const y0 = 26 + dIdx * dRowH;
      bars2 += `<text x="4" y="${y0 + 18}" font-size="11.5" font-weight="600" fill="var(--text)">${d.label}</text>`;
      bars2 += `<rect x="${dLabelW}" y="${y0 + 4}" width="${dPlotW}" height="${active.length * (barH + 2) + 2}" rx="4" fill="var(--surface-2)"></rect>`;
      active.forEach((x, sIdx) => {
        const pct = d.fn(x.m);
        const w = Math.max(2, (pct / 100) * dPlotW);
        const by = y0 + 6 + sIdx * (barH + 2);
        bars2 += `<rect x="${dLabelW}" y="${by}" width="${w.toFixed(1)}" height="${barH}" rx="3" fill="${colors[x.stack.id]}"></rect>`;
      });
      const summaryTxt = active.map(x => `${x.stack.id}:${d.fmt(x.m)}`).join(' · ');
      bars2 += `<text x="${dLabelW + dPlotW + 10}" y="${y0 + 18}" font-size="10.5" fill="var(--text-muted)">${esc(summaryTxt)}</text>`;
    });

    const legend2 = active.map((x, i) => `
      <rect x="${dLabelW + i * 95}" y="4" width="10" height="10" rx="2" fill="${colors[x.stack.id]}"></rect>
      <text x="${dLabelW + i * 95 + 14}" y="13">Stack ${x.stack.id}</text>
    `).join('');

    document.getElementById('stackCapSvg').innerHTML = `
      <svg viewBox="0 0 ${dTotalW} ${svgH2}" role="img" aria-label="Capability and Resource Coverage Chart">
        <g font-size="10.5" fill="var(--text-subtle)">${legend2}</g>
        ${bars2}
      </svg>
    `;
  }

  function renderMatrix(metricsList) {
    const activeIndices = state.showC ? [0, 1, 2] : [0, 1];
    const active = activeIndices.map(i => ({ idx: i, stack: state.stacks[i], m: metricsList[i] }));
    const mA = metricsList[0];

    document.getElementById('stackMatrixMeta').textContent = active.map(x => `Stack ${x.stack.id}: ${x.stack.name}`).join(' vs ');
    const thead = document.querySelector('#stackMatrixTable thead');
    const tbody = document.querySelector('#stackMatrixTable tbody');

    thead.innerHTML = `<tr>
      <th style="width:20%;">Comparison Metric</th>
      ${active.map(x => `<th><span class="stack-letter stack-letter-${x.stack.id}" style="display:inline-grid;width:20px;height:20px;font-size:11px;margin-right:6px;">${x.stack.id}</span>${esc(x.stack.name)}</th>`).join('')}
    </tr>`;

    // Determine best numeric winners per metric when >= 2 stacks have slots
    const bestMin = (getter) => {
      const vals = active.filter(x => x.m.verifiedCount > 0).map(x => getter(x.m));
      return vals.length ? Math.min(...vals) : null;
    };
    const bestMax = (getter) => {
      const vals = active.filter(x => x.m.verifiedCount > 0).map(x => getter(x.m));
      return vals.length ? Math.max(...vals) : null;
    };
    const minEff = bestMin(m => m.effMonthlyEur);
    const minAiEff = bestMin(m => m.aiEffMonthlyEur);
    const maxSto = bestMax(m => m.storageTb);
    const maxFlow = bestMax(m => m.flowCredits);
    const maxGcp = bestMax(m => m.gcpCreditsEur);
    const maxApi = bestMax(m => m.apiCreditsEur);
    const maxCombinedCred = bestMax(m => m.combinedCreditsEur);
    const maxCod = bestMax(m => m.codingCovered);
    const minNet = bestMin(m => m.netAfterCreditsEur);

    const rows = [
      {
        label: 'Composition & Geo Mix',
        render: x => {
          if (!x.m.resolved.length) return '<span class="muted">Empty stack</span>';
          return x.m.resolved.map(r => {
            const sp = r.split > 1 ? ` ÷${r.split}` : '';
            return `<div style="margin-bottom:3px;">${coBadge(r.slot.co)} <strong>${esc(r.slot.tier.replace('_Appendix', '').replace('_', ' '))}</strong> · ${esc(r.slot.iso2)} (${r.slot.ch === 'web' ? 'Web' : 'iOS'}, ${r.slot.cy}${sp}) <span class="num muted">${r.verified ? fmtEur(r.effEur) : 'N/A'}</span></div>`;
          }).join('');
        }
      },
      {
        label: 'AI Plans Subtotal (After Family Split)',
        cls: x => (x.m.verifiedCount > 0 && x.m.aiEffMonthlyEur === minAiEff && active.length > 1) ? 'matrix-best' : '',
        render: x => `<strong class="num">${fmtEur(x.m.aiEffMonthlyEur)}</strong> <span class="muted">/ mo (Raw ${fmtEur(x.m.aiRawMonthlyEur)})</span>${x.idx > 0 ? ' ' + deltaBadgeHtml(x.m.aiEffMonthlyEur, mA.aiEffMonthlyEur, false) : ''}`
      },
      {
        label: `Standing YT Premium Family (${STANDING_YT.iso2} · ${STANDING_YT.localCurrency} ${STANDING_YT.localPrice.toFixed(2)}/mo)`,
        render: x => x.m.includeYt
          ? `<strong class="num" style="color:var(--warn)">+ ${fmtEur(x.m.baselineAppliedEur)}</strong> <span class="muted">/ mo (${STANDING_YT.familySlots}p)</span>`
          : `<span class="muted">Removed from this stack (${fmtEur(x.m.baselineFullEur)}/mo)</span>`
      },
      {
        label: 'Total Out-of-Pocket (Effective / User)',
        cls: x => (x.m.verifiedCount > 0 && x.m.effMonthlyEur === minEff && active.length > 1) ? 'matrix-best' : '',
        render: x => {
          const formula = x.m.includeYt
            ? `<div class="muted" style="font-size:11px;">${fmtEur(x.m.aiEffMonthlyEur)} AI + ${fmtEur(x.m.baselineAppliedEur)} YT PL (Raw ${fmtEur(x.m.rawMonthlyEur)}/mo)</div>`
            : `<div class="muted" style="font-size:11px;">AI only · PL YT removed (Raw ${fmtEur(x.m.aiRawMonthlyEur)}/mo)</div>`;
          return `<strong class="num" style="font-size:14.5px;color:var(--ok)">${fmtEur(x.m.effMonthlyEur)}</strong> <span class="muted">/ mo</span>${x.idx > 0 ? ' ' + deltaBadgeHtml(x.m.effMonthlyEur, mA.effMonthlyEur, false) : ''}${formula}`;
        }
      },
      {
        label: 'Total Annualized Cost (EUR/yr)',
        render: x => `<strong class="num">${fmtEur(x.m.effAnnualEur)}</strong> <span class="muted">/ yr (Raw ${fmtEur(x.m.rawAnnualEur)}/yr)</span>`
      },
      {
        label: 'Google Cloud Credits (EUR/mo eq.)',
        cls: x => (maxGcp > 0 && x.m.gcpCreditsEur === maxGcp) ? 'matrix-best' : '',
        render: x => `<strong class="num">${fmtEur(x.m.gcpCreditsEur)}</strong> <span class="muted">/ mo eq.</span>${x.m.gcpCreditsEur > 0 ? '<div class="muted" style="font-size:11px;">Google Developer Program (12-mo rolling, manager-only)</div>' : ''}`
      },
      {
        label: 'AI API Credits (EUR/mo eq.)',
        cls: x => (maxApi > 0 && x.m.apiCreditsEur === maxApi) ? 'matrix-best' : '',
        render: x => {
          const parts = ['Anthropic', 'OpenAI']
            .filter(c => x.m.apiBreakdown[c] > 0)
            .map(c => `${c}: ${fmtEur(x.m.apiBreakdown[c] * EUR_PER_USD)}`);
          return `<strong class="num">${fmtEur(x.m.apiCreditsEur)}</strong> <span class="muted">/ mo eq.</span>` +
            (parts.length ? `<div class="muted" style="font-size:11px;">${esc(parts.join(' + '))} (monthly, no rollover)</div>` : '');
        }
      },
      {
        label: 'Combined Dev & Cloud Credits (EUR/mo eq.)',
        cls: x => (maxCombinedCred > 0 && x.m.combinedCreditsEur === maxCombinedCred) ? 'matrix-best' : '',
        render: x => `<strong class="num">${fmtEur(x.m.combinedCreditsEur)}</strong> <span class="muted">/ mo eq.</span>${x.idx > 0 ? ' ' + deltaBadgeHtml(x.m.combinedCreditsEur, mA.combinedCreditsEur, true) : ''}<div class="muted" style="font-size:11px;">Cloud ${fmtEur(x.m.gcpCreditsEur)} + API ${fmtEur(x.m.apiCreditsEur)}</div>`
      },
      {
        label: 'Net Effective Cost After Credits (EUR/mo)',
        cls: x => (x.m.verifiedCount > 0 && x.m.netAfterCreditsEur === minNet && active.length > 1) ? 'matrix-best' : '',
        render: x => `<strong class="num">${fmtSignedEur(x.m.netAfterCreditsEur)}</strong> <span class="muted">/ mo</span>${x.idx > 0 ? ' ' + deltaBadgeHtml(x.m.netAfterCreditsEur, mA.netAfterCreditsEur, false) : ''}`
      },
      {
        label: 'YouTube Premium Status',
        render: x => ytDisplay(x.m)
      },
      {
        label: 'Revolut Ultra Perk (ChatGPT Go)',
        cls: x => (active.some(a => a.m.revolutGoStatus === 'active_free') && active.some(a => a.m.revolutGoStatus === 'superseded') && x.m.revolutGoStatus === 'active_free') ? 'matrix-best' : '',
        render: x => {
          const sub = x.m.revolutGoStatus === 'active_free'
            ? `${REVOLUT_GO.promoDurationMonths}-mo Ultra + ${REVOLUT_GO.guestPassMonths}-mo Buddy pass · everyday GPT-6 (no Codex/Dots)`
            : (x.m.revolutGoStatus === 'superseded'
              ? `Superseded by paid OpenAI tier (no ${fmtEur(REVOLUT_GO.eurValue)} checkout discount)`
              : 'Toggle OFF');
          return `${revolutGoDisplay(x.m, false)}<div class="muted" style="font-size:11px;margin-top:3px;">${esc(sub)}</div>`;
        }
      },
      {
        label: 'Combined Cloud Storage',
        cls: x => (maxSto > 0 && x.m.storageTb === maxSto) ? 'matrix-best' : '',
        render: x => `<strong class="num">${x.m.storageTb} TB</strong>${x.m.googleSlotCount > 1 ? ' <span class="badge b-exc">Non-stacking</span>' : ''}`
      },
      {
        label: 'Monthly Flow / Video Credits',
        cls: x => (maxFlow > 0 && x.m.flowCredits === maxFlow) ? 'matrix-best' : '',
        render: x => `<strong class="num">${x.m.flowCredits.toLocaleString()}</strong> <span class="muted">/ mo</span>${x.m.hasVeoLiteFree ? '<div><span class="badge b-inc">+ 0-credit Veo 3.1 Lite</span></div>' : ''}`
      },
      {
        label: 'Coding Agents Covered',
        cls: x => (maxCod > 0 && x.m.codingCovered === maxCod) ? 'matrix-best' : '',
        render: x => `<div><strong>${x.m.codingCovered} / 3</strong> <span class="muted">(${x.m.codingToolsList.length} tools)</span></div><div class="muted" style="font-size:11px;">${x.m.codingToolsList.length ? esc(x.m.codingToolsList.join(' · ')) : '—'}</div>`
      },
      {
        label: 'Proactive Agents (Duet & Dots) & Features',
        render: x => {
          const duetBadge = x.m.hasClaudeDuet
            ? '<span class="badge b-Anthropic" title="Proactive cloud VM agent (excluded in EEA/UK/CH at Dec 2026 launch)">✓ Claude Duet</span>'
            : '<span class="chk-pill">— Claude Duet</span>';
          const dotsBadge = x.m.hasChatgptDots
            ? '<span class="badge b-OpenAI" title="Always-on background cloud agents">✓ ChatGPT Dots</span>'
            : '<span class="chk-pill">— ChatGPT Dots</span>';
          const otherFeatures = x.m.productFeaturesList.filter(f => !f.includes('Claude Duet') && !f.includes('ChatGPT Dots'));
          return `<div style="display:flex;flex-wrap:wrap;gap:4px;margin-bottom:4px;">${duetBadge}${dotsBadge}</div><div class="muted" style="font-size:11px;">${otherFeatures.length ? esc(otherFeatures.join(' · ')) : '—'}</div>`;
        }
      },
      {
        label: 'Reasoning & Frontier Models',
        render: x => `<div class="muted" style="font-size:11.5px;color:var(--text-muted)">${x.m.modelsList.length ? esc(x.m.modelsList.join(', ')) : '—'}</div>`
      },
      {
        label: 'Max Context Window',
        render: x => `<strong class="num">${x.m.maxContextTokens ? (x.m.maxContextTokens >= 1000000 ? '1M tokens' : `${Math.round(x.m.maxContextTokens / 1000)}K tokens`) : '—'}</strong>`
      },
      {
        label: 'Family Seats Covered',
        render: x => x.m.maxFamilySeats > 1
          ? `<span class="badge b-inc">Up to ${x.m.maxFamilySeats} seats (Google Family)</span>`
          : '<span class="muted">1 seat / subscription</span>'
      },
      {
        label: 'Tax Exposure & Billing Friction',
        render: x => {
          const tc = x.m.taxCounts;
          const bits = [];
          if (tc.inc) bits.push(`<span class="badge b-inc">${tc.inc} Tax Incl.</span>`);
          if (tc.exc) bits.push(`<span class="badge b-exc">${tc.exc} Tax Excl.</span>`);
          if (tc.state) bits.push(`<span class="badge b-exc">${tc.state} State Tax</span>`);
          if (tc.unk) bits.push(`<span class="badge b-unk">${tc.unk} Unknown</span>`);
          if (x.m.channelSavings >= 0.5) bits.push(`<span class="badge b-Medium">Save ${fmtEur(x.m.channelSavings)} via Web/iOS</span>`);
          return `<div style="display:flex;flex-wrap:wrap;gap:4px;">${bits.join('') || '<span class="muted">—</span>'}</div>`;
        }
      },
      {
        label: 'Perks & Synergy Checklist',
        render: x => `<div class="chk-grid">${SYNERGY_VOCAB.map(tag => {
          const on = x.m.synergyTags.has(tag);
          return `<span class="chk-pill ${on ? 'on' : ''}">${on ? '✓' : '—'} ${esc(TAG_LABELS[tag] || tag)}</span>`;
        }).join('')}</div>`
      }
    ];

    tbody.innerHTML = rows.map(row => `
      <tr>
        <td><strong>${esc(row.label)}</strong></td>
        ${active.map(x => `<td class="${row.cls ? row.cls(x) : ''}">${row.render(x)}</td>`).join('')}
      </tr>
    `).join('');
  }

  function renderBaselineNote() {
    const el = document.getElementById('stackBaselineNote');
    if (!el) return;
    const vis = visibleStacks();
    const ytOn = vis.filter(ytIncluded).map(s => s.id);
    const ytOff = vis.filter(s => !ytIncluded(s)).map(s => s.id);
    let ytBadge;
    if (!ytOff.length) ytBadge = `<span class="badge b-inc">In all stacks (+${fmtEur(STANDING_YT.eurEquivalent)}/mo cost)</span>`;
    else if (!ytOn.length) ytBadge = `<span class="badge b-unk">Removed from all stacks</span>`;
    else ytBadge = `<span class="badge b-inc">In ${ytOn.join(', ')} (+${fmtEur(STANDING_YT.eurEquivalent)}/mo)</span> <span class="badge b-unk">Removed from ${ytOff.join(', ')}</span>`;
    const rgBadge = state.includeRevolutGo
      ? `<span class="badge b-inc">Active (${fmtEur(REVOLUT_GO.eurValue)}/mo value · €0 extra cost)</span>`
      : `<span class="badge b-unk">Excluded (toggle OFF)</span>`;
    el.innerHTML = `
      <div class="stack-baseline-item">
        <div>
          <strong>Standing Baseline:</strong> YouTube Premium Family (PL ·
          <span class="num"><strong>${esc(STANDING_YT.localCurrency)} ${STANDING_YT.localPrice.toFixed(2)}/mo = ${fmtEur(STANDING_YT.eurEquivalent)}/mo cost</strong></span>)
          <span class="muted">— ${STANDING_YT.familySlots} seats · add or remove it in each stack card · ${esc(STANDING_YT.reason)}</span>
        </div>
        <div>${ytBadge}</div>
      </div>
      <div class="stack-baseline-item">
        <div>
          <strong>Fixed Revolut Perk:</strong> ChatGPT Go via Revolut Ultra
          (<span class="num"><strong>${fmtEur(REVOLUT_GO.eurValue)}/mo value · €0 cost</strong></span>)
          <span class="muted">— ${REVOLUT_GO.promoDurationMonths}-mo Ultra + ${REVOLUT_GO.guestPassMonths}-mo Buddy pass · covers everyday GPT-6 if no paid OpenAI slot; superseded with ${fmtEur(REVOLUT_GO.eurValue)} overlap if Plus/Pro is in stack</span>
        </div>
        <div>${rgBadge}</div>
      </div>
    `;
  }

  function renderGlossary() {
    const grid = document.getElementById('stackGlossaryGrid');
    const countEl = document.getElementById('glossaryCount');
    if (!grid) return;

    const q = glossaryState.query.trim().toLowerCase();
    const filtered = GLOSSARY.filter(item => {
      if (glossaryState.provider !== 'all' && item.provider !== glossaryState.provider) return false;
      if (glossaryState.category !== 'all' && item.category !== glossaryState.category) return false;
      if (!q) return true;
      const hay = [
        item.term,
        item.provider,
        item.category,
        item.summary,
        item.practical_note,
        ...(item.tiers || [])
      ].join(' ').toLowerCase();
      return hay.includes(q);
    });

    if (countEl) {
      countEl.textContent = `Showing ${filtered.length} of ${GLOSSARY.length} terms`;
    }

    if (!filtered.length) {
      grid.innerHTML = `<div class="muted" style="grid-column:1/-1;text-align:center;padding:24px;border:1px dashed var(--border);border-radius:10px;">No glossary entries match "${esc(glossaryState.query)}" under the selected filters. <button class="btn-xs" id="glossaryEmptyReset" style="margin-left:8px;">Reset Filters</button></div>`;
      return;
    }

    grid.innerHTML = filtered.map(item => {
      const tiersHtml = (item.tiers || []).map(t => `<span class="perk-tag">${esc(t)}</span>`).join('');
      return `
        <article class="glossary-card co-${esc(item.provider)}">
          <div class="glossary-head">
            <div class="glossary-term">${esc(item.term)}</div>
            <div style="display:flex;align-items:center;gap:5px;flex-wrap:wrap;">
              ${coBadge(item.provider)}
              <span class="perk-tag">${esc(item.category)}</span>
            </div>
          </div>
          ${tiersHtml ? `<div class="glossary-tiers">${tiersHtml}</div>` : ''}
          <p class="glossary-summary">${esc(item.summary)}</p>
          <div class="glossary-note"><strong>Practical note:</strong> ${esc(item.practical_note)}</div>
        </article>
      `;
    }).join('');
  }

  function renderAll(skipColumns = false) {
    syncYtMasterToggle();
    renderBaselineNote();
    const metricsList = state.stacks.map(computeStackMetrics);
    if (!skipColumns) renderStackColumns(metricsList);
    renderSvgCharts(metricsList);
    renderMatrix(metricsList);
  }

  // Preset buttons
  document.getElementById('stackPresetChips').innerHTML = PRESETS.map(p =>
    `<button class="chip" data-preset-id="${p.id}" title="${esc(p.label)}">${esc(p.short)}</button>`
  ).join('');

  document.getElementById('stackPresetChips').addEventListener('click', (e) => {
    const btn = e.target.closest('[data-preset-id]');
    if (!btn) return;
    const preset = presetById(btn.dataset.presetId);
    const targetIdx = state.presetTarget;
    if (targetIdx === 2 && !state.showC) {
      state.showC = true;
      document.getElementById('stackToggleC').textContent = 'Hide Stack C';
    }
    state.stacks[targetIdx].name = preset.short;
    state.stacks[targetIdx].slots = cloneSlots(preset.slots);
    renderAll();
  });

  document.querySelectorAll('[data-preset-target]').forEach(b => {
    b.onclick = () => {
      document.querySelectorAll('[data-preset-target]').forEach(x => x.classList.remove('active'));
      b.classList.add('active');
      state.presetTarget = Number(b.dataset.presetTarget);
    };
  });

  document.getElementById('stackStandingYtToggle').onchange = (e) => {
    for (const st of state.stacks) st.includeYt = e.target.checked;
    renderAll();
  };

  const rgToggleEl = document.getElementById('stackRevolutGoToggle');
  if (rgToggleEl) {
    rgToggleEl.checked = state.includeRevolutGo;
    rgToggleEl.onchange = (e) => {
      state.includeRevolutGo = e.target.checked;
      renderAll();
    };
  }

  document.getElementById('stackDeltaToggle').onchange = (e) => {
    state.showDelta = e.target.checked;
    renderAll();
  };

  document.getElementById('stackToggleC').onclick = (e) => {
    state.showC = !state.showC;
    e.target.textContent = state.showC ? 'Hide Stack C' : '+ Show Stack C (3-Way)';
    if (!state.showC && state.presetTarget === 2) {
      state.presetTarget = 0;
      document.querySelectorAll('[data-preset-target]').forEach(x => x.classList.toggle('active', x.dataset.presetTarget === '0'));
    }
    renderAll();
  };

  document.getElementById('stackResetBtn').onclick = () => {
    state.showC = true;
    state.includeRevolutGo = REVOLUT_GO.enabledByDefault;
    if (rgToggleEl) rgToggleEl.checked = state.includeRevolutGo;
    document.getElementById('stackToggleC').textContent = 'Hide Stack C';
    state.stacks[0] = { id: 'A', name: 'BR Polyglot Dev', slots: cloneSlots(presetById('br_polyglot').slots), includeYt: true };
    state.stacks[1] = { id: 'B', name: '6-Way Family + Solo Coder', slots: cloneSlots(presetById('family_coder').slots), includeYt: true };
    state.stacks[2] = { id: 'C', name: 'EU Home Baseline (FR)', slots: cloneSlots(presetById('eu_baseline').slots), includeYt: true };
    renderAll();
  };

  // Glossary controls
  const glCatSel = document.getElementById('glossaryCategory');
  if (glCatSel) {
    const categories = Array.from(new Set(GLOSSARY.map(g => g.category))).sort();
    glCatSel.innerHTML = `<option value="all">All Categories (${GLOSSARY.length})</option>` +
      categories.map(c => `<option value="${esc(c)}">${esc(c)}</option>`).join('');
    glCatSel.onchange = (e) => {
      glossaryState.category = e.target.value;
      renderGlossary();
    };
  }
  const glSearch = document.getElementById('glossarySearch');
  if (glSearch) {
    glSearch.addEventListener('input', (e) => {
      glossaryState.query = e.target.value;
      renderGlossary();
    });
  }
  document.querySelectorAll('[data-gl-provider]').forEach(btn => {
    btn.onclick = () => {
      document.querySelectorAll('[data-gl-provider]').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      glossaryState.provider = btn.dataset.glProvider;
      renderGlossary();
    };
  });
  function resetGlossaryFilters() {
    glossaryState.query = '';
    glossaryState.provider = 'all';
    glossaryState.category = 'all';
    if (glSearch) glSearch.value = '';
    if (glCatSel) glCatSel.value = 'all';
    document.querySelectorAll('[data-gl-provider]').forEach(b => b.classList.toggle('active', b.dataset.glProvider === 'all'));
    renderGlossary();
  }
  const glResetBtn = document.getElementById('glossaryResetBtn');
  if (glResetBtn) glResetBtn.onclick = resetGlossaryFilters;
  const glGrid = document.getElementById('stackGlossaryGrid');
  if (glGrid) {
    glGrid.addEventListener('click', (e) => {
      if (e.target && e.target.id === 'glossaryEmptyReset') resetGlossaryFilters();
    });
  }

  // Delegated events inside #stackColumns
  const colsEl = document.getElementById('stackColumns');

  colsEl.addEventListener('input', (e) => {
    const inp = e.target.closest('[data-stack-name]');
    if (!inp) return;
    const idx = Number(inp.dataset.stackName);
    state.stacks[idx].name = inp.value;
    renderAll(true);
  });

  colsEl.addEventListener('change', (e) => {
    const sel = e.target.closest('[data-sfield]');
    if (!sel) return;
    const stIdx = Number(sel.dataset.stack);
    const slIdx = Number(sel.dataset.slot);
    const field = sel.dataset.sfield;
    const slot = state.stacks[stIdx].slots[slIdx];
    slot[field] = field === 'split' ? Number(sel.value) : sel.value;

    if (field === 'co') {
      if (slot.co !== 'Google') slot.split = 1;
      const validTiers = getTiersForBrand(slot.co);
      if (!validTiers.includes(slot.tier)) slot.tier = 'Pro';
      const curRec = recMap.get(`${slot.co}|${slot.tier}|${slot.iso2}|${slot.ch}|${slot.cy}`);
      if (!curRec || curRec.st !== 'VERIFIED') {
        const fb = findBestVerifiedInCountry(slot.co, slot.tier, slot.iso2, slot.cy);
        if (fb) { slot.ch = fb.ch; slot.cy = fb.cy; }
      }
    } else if (field === 'tier') {
      const curRec = recMap.get(`${slot.co}|${slot.tier}|${slot.iso2}|${slot.ch}|${slot.cy}`);
      if (!curRec || curRec.st !== 'VERIFIED') {
        const fb = findBestVerifiedInCountry(slot.co, slot.tier, slot.iso2, slot.cy);
        if (fb) { slot.ch = fb.ch; slot.cy = fb.cy; }
      }
    }
    renderAll();
  });

  colsEl.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-action]');
    if (!btn) return;
    const act = btn.dataset.action;

    if (act === 'add-slot') {
      const stIdx = Number(btn.dataset.stack);
      const cur = state.stacks[stIdx].slots;
      const present = new Set(cur.map(s => s.co));
      const nextCo = ['Google', 'OpenAI', 'Anthropic'].find(c => !present.has(c)) || 'Anthropic';
      const best = findCheapestGlobal(nextCo, 'Pro', 'monthly');
      cur.push({
        co: nextCo,
        tier: 'Pro',
        iso2: best ? best.i : 'BR',
        ch: best ? best.ch : 'web',
        cy: best ? best.cy : 'monthly',
        split: 1
      });
      renderAll();
    } else if (act === 'remove-slot') {
      const stIdx = Number(btn.dataset.stack);
      const slIdx = Number(btn.dataset.slot);
      state.stacks[stIdx].slots.splice(slIdx, 1);
      renderAll();
    } else if (act === 'cheapest-slot') {
      const stIdx = Number(btn.dataset.stack);
      const slIdx = Number(btn.dataset.slot);
      const slot = state.stacks[stIdx].slots[slIdx];
      const best = findCheapestGlobal(slot.co, slot.tier, slot.cy);
      if (best) {
        slot.iso2 = best.i;
        slot.ch = best.ch;
        slot.cy = best.cy;
      }
      renderAll();
    } else if (act === 'use-alt-ch') {
      const stIdx = Number(btn.dataset.stack);
      const slIdx = Number(btn.dataset.slot);
      state.stacks[stIdx].slots[slIdx].ch = btn.dataset.ch;
      renderAll();
    } else if (act === 'fix-slot') {
      const stIdx = Number(btn.dataset.stack);
      const slIdx = Number(btn.dataset.slot);
      state.stacks[stIdx].slots[slIdx].ch = btn.dataset.ch;
      state.stacks[stIdx].slots[slIdx].cy = btn.dataset.cy;
      renderAll();
    } else if (act === 'optimize-stack') {
      const stIdx = Number(btn.dataset.stack);
      for (const slot of state.stacks[stIdx].slots) {
        const best = findCheapestGlobal(slot.co, slot.tier, slot.cy);
        if (best) {
          slot.iso2 = best.i;
          slot.ch = best.ch;
          slot.cy = best.cy;
        }
      }
      renderAll();
    } else if (act === 'clone-stack') {
      const from = Number(btn.dataset.from);
      const to = Number(btn.dataset.to);
      state.stacks[to].name = state.stacks[from].name + ' (Copy)';
      state.stacks[to].slots = cloneSlots(state.stacks[from].slots);
      state.stacks[to].includeYt = ytIncluded(state.stacks[from]);
      renderAll();
    } else if (act === 'toggle-yt') {
      const stIdx = Number(btn.dataset.stack);
      state.stacks[stIdx].includeYt = !ytIncluded(state.stacks[stIdx]);
      renderAll();
    } else if (act === 'clear-stack') {
      const stIdx = Number(btn.dataset.stack);
      state.stacks[stIdx].slots = [];
      renderAll();
    }
  });

  renderAll();
  renderGlossary();
})();
"""
