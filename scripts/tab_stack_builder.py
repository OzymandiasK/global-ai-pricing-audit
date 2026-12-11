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
  @media (max-width: 720px) {
    .stack-columns { grid-template-columns: 1fr; }
    .stack-viz-grid { grid-template-columns: 1fr; }
    .slot-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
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
    </div>

    <div class="stack-columns" id="stackColumns"></div>

    <div class="stack-viz-grid">
      <div class="card">
        <div class="card-title">
          <span>Monthly Cost vs. API Credit Offset (EUR / mo)</span>
          <span class="muted">Revolut Ultra FX · EUR only</span>
        </div>
        <div class="stack-svg-wrap" id="stackCostSvg"></div>
      </div>
      <div class="card">
        <div class="card-title">
          <span>Normalized Capability &amp; Resource Coverage</span>
          <span class="muted">Coding · Storage · Flow · API Credits · Family Seats</span>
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
  const SYNERGY_VOCAB = (DATA.perks && DATA.perks.metadata && DATA.perks.metadata.synergy_tag_vocab) || [
    'storage', 'video_gen', 'api_credits', 'yt_bundle', 'coding_agent',
    'family_share', 'deep_research', 'ultrafast', 'workspace_ai', 'desktop_cowork'
  ];
  const TAG_LABELS = {
    storage: 'Cloud Storage',
    video_gen: 'Flow / Video Gen',
    api_credits: 'API Credits',
    yt_bundle: 'YouTube Bundle',
    coding_agent: 'Coding Agent',
    family_share: 'Family Share (6p)',
    deep_research: 'Deep Research',
    ultrafast: 'Ultrafast Mode',
    workspace_ai: 'Workspace AI',
    desktop_cowork: 'Desktop Cowork'
  };
  const EUR_PER_USD = Number(DATA.meta?.eur_per_usd || 0.9191);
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
    stacks: [
      { id: 'A', name: 'BR Polyglot Dev', slots: cloneSlots(presetById('br_polyglot').slots) },
      { id: 'B', name: '6-Way Family + Solo Coder', slots: cloneSlots(presetById('family_coder').slots) },
      { id: 'C', name: 'EU Home Baseline (FR)', slots: cloneSlots(presetById('eu_baseline').slots) }
    ]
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
    let rawMonthlyEur = 0;
    let effMonthlyEur = 0;
    let verifiedCount = 0;
    let unverifiedCount = 0;
    let storageTb = 0;
    let flowCredits = 0;
    let hasVeoLiteFree = false;
    let apiCreditsUsd = 0;
    const apiBreakdown = { Google: 0, OpenAI: 0, Anthropic: 0 };
    let ytBest = 'none';
    let ytSlotCount = 0;
    let googleSlotCount = 0;
    let maxFamilySeats = 1;
    let maxContextTokens = 0;
    const brandCounts = { Google: 0, OpenAI: 0, Anthropic: 0 };
    const brandBestTier = { Google: null, OpenAI: null, Anthropic: null };
    const tierRank = { Pro: 1, Max_5x: 2, Ultra_20x: 3, Pro_500_Appendix: 4 };
    const modelsSet = new Set();
    const codingToolsSet = new Set();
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
        rawMonthlyEur += rawEur;
        effMonthlyEur += effEur;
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
        if (perk.api_credits_usd) {
          apiCreditsUsd += Number(perk.api_credits_usd);
          apiBreakdown[slot.co] = (apiBreakdown[slot.co] || 0) + Number(perk.api_credits_usd);
        }
        if (perk.youtube_benefit && perk.youtube_benefit !== 'none') {
          ytSlotCount += 1;
          if (YT_RANK[perk.youtube_benefit] > YT_RANK[ytBest]) ytBest = perk.youtube_benefit;
        }
        if ((perk.family_slots || 1) > maxFamilySeats) maxFamilySeats = perk.family_slots;
        if ((perk.context_window_tokens || 0) > maxContextTokens) maxContextTokens = perk.context_window_tokens;
        for (const m of (perk.models_access || [])) modelsSet.add(m);
        for (const ct of (perk.coding_tools || [])) codingToolsSet.add(ct);
        for (const tg of (perk.synergy_tags || [])) synergyTags.add(tg);
      }
    }

    rawMonthlyEur = +rawMonthlyEur.toFixed(2);
    effMonthlyEur = +effMonthlyEur.toFixed(2);
    const rawAnnualEur = +(rawMonthlyEur * 12).toFixed(2);
    const effAnnualEur = +(effMonthlyEur * 12).toFixed(2);
    const apiCreditsEur = +(apiCreditsUsd * EUR_PER_USD).toFixed(2);
    const netAfterApiEur = +(effMonthlyEur - apiCreditsEur).toFixed(2);
    const codingCovered = ['Anthropic', 'OpenAI', 'Google'].filter(c => brandCounts[c] > 0).length;

    // Generate Redundancy & Synergy Alerts
    const synergies = [];
    const warnings = [];

    if (codingCovered === 3) {
      synergies.push('Tri-Ecosystem Coding Trifecta: Claude Code + Codex + Antigravity IDE / Gemini CLI all active with zero single-vendor lockout.');
    } else if (codingCovered === 2) {
      synergies.push('Dual-Engine Coding Coverage: 2 of 3 major agent ecosystems active.');
    }
    if (googleSlotCount >= 1 && resolved.some(x => x.slot.co === 'Google' && x.split > 1) && (brandCounts.Anthropic > 0 || brandCounts.OpenAI > 0)) {
      synergies.push('Family + Solo Power Synergy: Splitting Google across household seats cuts shared AI/storage cost while funding solo power coding.');
    }
    if (countriesUsed.size >= 2) {
      synergies.push(`Cross-Border Geo-Arbitrage: Sourced across ${countriesUsed.size} countries (${Array.from(countriesUsed).join(', ')}) to capture per-brand local minima.`);
    }
    if (apiCreditsEur > 0 && effMonthlyEur > 0) {
      const pct = Math.round((apiCreditsEur / effMonthlyEur) * 100);
      if (pct >= 80) {
        synergies.push(`API Credit Rebate Offset: Bundled monthly API credits equal ${pct}% of effective stack cost (${fmtEur(apiCreditsEur)}/mo eq.; expires monthly).`);
      } else {
        synergies.push(`Developer API Bonus: ${fmtEur(apiCreditsEur)}/mo eq. in bundled Console/Cloud credits (no rollover).`);
      }
    }
    if (ytBest === 'yt_premium_family_6p' && storageTb >= 20) {
      synergies.push(`Household Media & Cloud Bundle: ${storageTb} TB shared storage + YouTube Premium Family (up to 6 members) + ${flowCredits.toLocaleString()} Flow credits/mo.`);
    }

    if (googleSlotCount > 1) {
      warnings.push(`Google Overlap (${googleSlotCount} slots): Google One storage (${storageTb} TB raw) and YouTube Premium benefits do NOT stack on one Google Account — separate accounts required.`);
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
      rawMonthlyEur,
      effMonthlyEur,
      rawAnnualEur,
      effAnnualEur,
      verifiedCount,
      unverifiedCount,
      storageTb,
      flowCredits,
      hasVeoLiteFree,
      apiCreditsUsd,
      apiCreditsEur,
      apiBreakdown,
      netAfterApiEur,
      ytBest,
      ytSlotCount,
      googleSlotCount,
      maxFamilySeats,
      maxContextTokens,
      brandCounts,
      brandBestTier,
      codingCovered,
      modelsList: Array.from(modelsSet),
      codingToolsList: Array.from(codingToolsSet),
      synergyTags,
      taxCounts,
      countriesUsed: Array.from(countriesUsed),
      channelSavings: +channelSavings.toFixed(2),
      synergies,
      warnings
    };
  }

  function ytDisplay(ytBest, ytSlotCount) {
    const dup = ytSlotCount > 1 ? ' <span class="badge b-exc">Overlap</span>' : '';
    if (ytBest === 'yt_premium_family_6p') return '<span class="badge b-inc">YT Premium Family (6p)</span>' + dup;
    if (ytBest === 'yt_premium_lite_1p') return '<span class="badge b-Medium">YT Premium Lite (1p)</span>' + dup;
    return '<span class="muted">None</span>';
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
      if (perk.storage_tb > 0) perkTags.push(`${perk.storage_tb} TB`);
      if (perk.flow_credits_monthly > 0) perkTags.push(`${perk.flow_credits_monthly.toLocaleString()} Flow`);
      if (perk.api_credits_usd) perkTags.push(`${fmtEur(perk.api_credits_usd * EUR_PER_USD)} API eq.`);
      if (perk.youtube_benefit === 'yt_premium_family_6p') perkTags.push('YT Family 6p');
      else if (perk.youtube_benefit === 'yt_premium_lite_1p') perkTags.push('YT Lite 1p');
      perkTags.push(perk.context_window_tokens >= 1000000 ? '1M ctx' : `${Math.round(perk.context_window_tokens / 1000)}K ctx`);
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
          ${perkTags.map(t => `<span class="perk-tag">${esc(t)}</span>`).join('')}
          ${channelTip ? `<button class="slot-tip-btn" data-action="use-alt-ch" data-stack="${stackIdx}" data-slot="${slotIdx}" data-ch="${channelTip.ch}">💡 Save ${fmtEur(channelTip.save)} on ${channelTip.ch === 'web' ? 'Web' : 'iOS'}</button>` : ''}
          ${!verified && fallbackRec ? `<button class="slot-fix-btn" data-action="fix-slot" data-stack="${stackIdx}" data-slot="${slotIdx}" data-ch="${fallbackRec.ch}" data-cy="${fallbackRec.cy}">Fix → ${fallbackRec.ch === 'web' ? 'Web' : 'iOS'} ${fallbackRec.cy} (${fmtEur(fallbackRec.eur)})</button>` : ''}
        </div>
      </div>
    `;
  }

  function renderStackColumns(metricsList) {
    const container = document.getElementById('stackColumns');
    const baseEff = metricsList[0]?.effMonthlyEur ?? null;
    const baseApi = metricsList[0]?.apiCreditsEur ?? null;

    const visibleIndices = state.showC ? [0, 1, 2] : [0, 1];
    container.innerHTML = visibleIndices.map(idx => {
      const stack = state.stacks[idx];
      const m = metricsList[idx];
      const cloneTargets = [0, 1, 2].filter(j => j !== idx && (j !== 2 || state.showC));
      const cloneBtns = cloneTargets.map(j =>
        `<button class="btn-xs" data-action="clone-stack" data-from="${idx}" data-to="${j}" title="Clone Stack ${stack.id} into Stack ${state.stacks[j].id}">Clone → ${state.stacks[j].id}</button>`
      ).join('');

      const deltaHtml = idx > 0 ? deltaBadgeHtml(m.effMonthlyEur, baseEff, false) : '';
      const apiDeltaHtml = idx > 0 ? deltaBadgeHtml(m.apiCreditsEur, baseApi, true) : '';

      const codingItems = [
        ['Anthropic', 'Claude Code', m.brandBestTier.Anthropic],
        ['OpenAI', 'Codex', m.brandBestTier.OpenAI],
        ['Google', 'Antigravity', m.brandBestTier.Google]
      ].map(([co, name, tier]) => {
        const covered = !!tier;
        const sub = covered ? esc(tier.replace('_Appendix', '').replace('_', ' ')) : 'Not in stack';
        return `<div class="coding-pill ${covered ? 'covered' : ''}"><div>${name}</div><div style="font-size:10px;opacity:0.85">${sub}</div></div>`;
      }).join('');

      const alertsHtml = [
        ...m.synergies.map(s => `<div class="stack-alert synergy">✓ ${esc(s)}</div>`),
        ...m.warnings.map(w => `<div class="stack-alert warn">⚠ ${esc(w)}</div>`)
      ].join('');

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
              <div class="stack-kpi-label">Effective Cost</div>
              <div class="stack-kpi-val num"><span>${fmtEur(m.effMonthlyEur)}</span><span class="muted" style="font-size:11px;font-weight:600">/mo</span>${deltaHtml}</div>
              <div class="stack-kpi-sub num">${fmtEur(m.effAnnualEur)}/yr · Raw ${fmtEur(m.rawMonthlyEur)}/mo</div>
            </div>
            <div class="stack-kpi-box">
              <div class="stack-kpi-label">Dev / API Credits</div>
              <div class="stack-kpi-val num"><span>${fmtEur(m.apiCreditsEur)}</span><span class="muted" style="font-size:11px;font-weight:600">/mo eq.</span>${apiDeltaHtml}</div>
              <div class="stack-kpi-sub num">Net if 100% used: <strong>${fmtEur(m.netAfterApiEur)}/mo</strong></div>
            </div>
            <div class="stack-kpi-box">
              <div class="stack-kpi-label">Storage &amp; Video</div>
              <div class="stack-kpi-val num">${m.storageTb} TB <span class="muted" style="font-size:12px;font-weight:600">· ${m.flowCredits.toLocaleString()} Flow</span></div>
              <div class="stack-kpi-sub">${m.hasVeoLiteFree ? '+ Unlimited 0-credit Veo 3.1 Lite' : (m.flowCredits > 0 ? 'Monthly Flow/Veo studio credits' : 'No cloud storage / Flow included')}</div>
            </div>
            <div class="stack-kpi-box">
              <div class="stack-kpi-label">YouTube &amp; Seats</div>
              <div class="stack-kpi-val" style="font-size:13px;">${ytDisplay(m.ytBest, m.ytSlotCount)}</div>
              <div class="stack-kpi-sub">${m.maxFamilySeats > 1 ? `Up to ${m.maxFamilySeats} Google family seats` : '1 seat per subscription'} · ${m.countriesUsed.length || 0} geo(s)</div>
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
              <span>Coding Agents Coverage</span>
              <span class="badge ${m.codingCovered === 3 ? 'b-inc' : (m.codingCovered >= 2 ? 'b-Medium' : 'b-unk')}">${m.codingCovered} / 3 Ecosystems</span>
            </div>
            <div class="coding-pills">${codingItems}</div>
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

    // 1. Cost vs API Credits Grouped Horizontal Bar Chart
    const maxCost = Math.max(50, ...active.flatMap(x => [x.m.rawMonthlyEur, x.m.effMonthlyEur, x.m.apiCreditsEur]));
    const rowH = 74;
    const svgH1 = 28 + active.length * rowH + 22;
    const labelW = 195;
    const plotW = 330;
    const valW = 135;
    const totalW = labelW + plotW + valW;

    let bars1 = '';
    active.forEach((x, idx) => {
      const y0 = 26 + idx * rowH;
      const wRaw = Math.max(2, (x.m.rawMonthlyEur / maxCost) * plotW);
      const wEff = Math.max(2, (x.m.effMonthlyEur / maxCost) * plotW);
      const wApi = Math.max(2, (x.m.apiCreditsEur / maxCost) * plotW);
      const titleStr = `Stack ${x.stack.id}: ${truncText(x.stack.name, 20)}`;
      bars1 += `
        <text x="4" y="${y0 + 18}" font-size="11.5" font-weight="700" fill="var(--text)">${esc(titleStr)}</text>
        <text x="4" y="${y0 + 34}" font-size="10.5" fill="var(--text-subtle)">${x.stack.slots.length} slot(s) · ${esc(truncText(x.m.countriesUsed.join('/') || '—', 22))}</text>
        <rect x="${labelW}" y="${y0 + 4}" width="${wRaw.toFixed(1)}" height="12" rx="4" fill="var(--text-subtle)" opacity="0.45"></rect>
        <text x="${labelW + wRaw + 6}" y="${y0 + 14}" font-size="10.5" fill="var(--text-muted)">Raw ${fmtEur(x.m.rawMonthlyEur)}</text>
        <rect x="${labelW}" y="${y0 + 21}" width="${wEff.toFixed(1)}" height="14" rx="4" fill="${colors[x.stack.id]}"></rect>
        <text x="${labelW + wEff + 6}" y="${y0 + 32}" font-size="11" font-weight="700" fill="var(--text)">Eff. ${fmtEur(x.m.effMonthlyEur)}</text>
        <rect x="${labelW}" y="${y0 + 40}" width="${wApi.toFixed(1)}" height="12" rx="4" fill="var(--ok)"></rect>
        <text x="${labelW + wApi + 6}" y="${y0 + 50}" font-size="10.5" font-weight="600" fill="var(--ok)">API ${fmtEur(x.m.apiCreditsEur)}</text>
        <line x1="0" y1="${y0 + 64}" x2="${totalW}" y2="${y0 + 64}" stroke="var(--border)" stroke-dasharray="3,3"></line>
      `;
    });

    document.getElementById('stackCostSvg').innerHTML = `
      <svg viewBox="0 0 ${totalW} ${svgH1}" role="img" aria-label="Monthly Cost vs API Credits Chart">
        <g font-size="10.5" fill="var(--text-subtle)">
          <rect x="${labelW}" y="4" width="10" height="10" rx="2" fill="var(--text-subtle)" opacity="0.45"></rect>
          <text x="${labelW + 14}" y="13">Raw €/mo</text>
          <rect x="${labelW + 84}" y="4" width="10" height="10" rx="2" fill="var(--accent)"></rect>
          <text x="${labelW + 98}" y="13">Effective €/mo (after split)</text>
          <rect x="${labelW + 245}" y="4" width="10" height="10" rx="2" fill="var(--ok)"></rect>
          <text x="${labelW + 259}" y="13">API Credits €/mo eq.</text>
        </g>
        ${bars1}
      </svg>
    `;

    // 2. Normalized Capability & Resource Bars (0-100%)
    const dims = [
      { label: 'Coding Agents (/3)', fn: m => (m.codingCovered / 3) * 100, fmt: m => `${m.codingCovered}/3` },
      { label: 'Cloud Storage (30 TB)', fn: m => Math.min(100, (m.storageTb / 30) * 100), fmt: m => `${m.storageTb} TB` },
      { label: 'Flow Credits (25K)', fn: m => Math.min(100, (m.flowCredits / 25000) * 100), fmt: m => m.flowCredits.toLocaleString() },
      { label: 'API Credits (€500 eq.)', fn: m => Math.min(100, (m.apiCreditsEur / (500 * EUR_PER_USD)) * 100), fmt: m => fmtEur(m.apiCreditsEur) },
      { label: 'Family Seats (/6)', fn: m => (m.maxFamilySeats / 6) * 100, fmt: m => `${m.maxFamilySeats} seats` }
    ];
    const dRowH = 44;
    const svgH2 = 28 + dims.length * dRowH + 10;
    const dLabelW = 148;
    const dPlotW = 242;
    const dValW = 270;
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
    const maxSto = bestMax(m => m.storageTb);
    const maxFlow = bestMax(m => m.flowCredits);
    const maxApi = bestMax(m => m.apiCreditsEur);
    const maxCod = bestMax(m => m.codingCovered);
    const minNet = bestMin(m => m.netAfterApiEur);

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
        label: 'Raw Monthly Cost (EUR/mo)',
        render: x => `<strong class="num">${fmtEur(x.m.rawMonthlyEur)}</strong> <span class="muted">(${fmtEur(x.m.rawAnnualEur)}/yr)</span>${x.idx > 0 ? ' ' + deltaBadgeHtml(x.m.rawMonthlyEur, mA.rawMonthlyEur, false) : ''}`
      },
      {
        label: 'Effective Monthly Cost (After Family Split)',
        cls: x => (x.m.verifiedCount > 0 && x.m.effMonthlyEur === minEff && active.length > 1) ? 'matrix-best' : '',
        render: x => `<strong class="num" style="font-size:14.5px;color:var(--ok)">${fmtEur(x.m.effMonthlyEur)}</strong> <span class="muted">/ mo</span>${x.idx > 0 ? ' ' + deltaBadgeHtml(x.m.effMonthlyEur, mA.effMonthlyEur, false) : ''}`
      },
      {
        label: 'Effective Annualized Cost (EUR/yr)',
        render: x => `<strong class="num">${fmtEur(x.m.effAnnualEur)}</strong> <span class="muted">/ yr</span>`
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
        label: 'Developer / API Credits (EUR/mo eq.)',
        cls: x => (maxApi > 0 && x.m.apiCreditsEur === maxApi) ? 'matrix-best' : '',
        render: x => {
          const parts = ['Anthropic', 'OpenAI', 'Google']
            .filter(c => x.m.apiBreakdown[c] > 0)
            .map(c => `${c}: ${fmtEur(x.m.apiBreakdown[c] * EUR_PER_USD)}`);
          return `<strong class="num">${fmtEur(x.m.apiCreditsEur)}</strong> <span class="muted">/ mo eq.</span>${x.idx > 0 ? ' ' + deltaBadgeHtml(x.m.apiCreditsEur, mA.apiCreditsEur, true) : ''}` +
            (parts.length ? `<div class="muted" style="font-size:11px;">${esc(parts.join(' + '))} (live FX, no rollover)</div>` : '');
        }
      },
      {
        label: 'Net Effective Cost (If 100% API Credits Used)',
        cls: x => (x.m.verifiedCount > 0 && x.m.netAfterApiEur === minNet && active.length > 1) ? 'matrix-best' : '',
        render: x => `<strong class="num">${fmtEur(x.m.netAfterApiEur)}</strong> <span class="muted">/ mo</span>`
      },
      {
        label: 'YouTube Premium Status',
        render: x => ytDisplay(x.m.ytBest, x.m.ytSlotCount)
      },
      {
        label: 'Coding Agents Covered',
        cls: x => (maxCod > 0 && x.m.codingCovered === maxCod) ? 'matrix-best' : '',
        render: x => `<div><strong>${x.m.codingCovered} / 3</strong> <span class="muted">(${x.m.codingToolsList.length} tools)</span></div><div class="muted" style="font-size:11px;">${x.m.codingToolsList.length ? esc(x.m.codingToolsList.join(' · ')) : '—'}</div>`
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

  function renderAll(skipColumns = false) {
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
    document.getElementById('stackToggleC').textContent = 'Hide Stack C';
    state.stacks[0] = { id: 'A', name: 'BR Polyglot Dev', slots: cloneSlots(presetById('br_polyglot').slots) };
    state.stacks[1] = { id: 'B', name: '6-Way Family + Solo Coder', slots: cloneSlots(presetById('family_coder').slots) };
    state.stacks[2] = { id: 'C', name: 'EU Home Baseline (FR)', slots: cloneSlots(presetById('eu_baseline').slots) };
    renderAll();
  };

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
      renderAll();
    } else if (act === 'clear-stack') {
      const stIdx = Number(btn.dataset.stack);
      state.stacks[stIdx].slots = [];
      renderAll();
    }
  });

  renderAll();
})();
"""
