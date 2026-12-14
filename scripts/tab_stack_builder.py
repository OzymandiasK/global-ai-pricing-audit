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
  /* ===== Stack & Combo Lab v2 (Apple HIG design principles: simplicity, hierarchy, consistency) ===== */
  #tab-stacks { --sl-a: var(--accent); --sl-b: var(--openai); --sl-c: var(--anthropic); }
  .sl-toolbar {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 12px 24px;
    flex-wrap: wrap;
    margin: 4px 0 6px;
  }
  .sl-heading h2 { margin: 0; font-size: 22px; font-weight: 700; letter-spacing: -0.01em; color: var(--text); }
  .sl-heading p { margin: 2px 0 0; font-size: 13px; color: var(--text-subtle); }
  .sl-settings { display: flex; align-items: center; gap: 8px 18px; flex-wrap: wrap; }
  .sl-switch {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    color: var(--text);
    cursor: pointer;
    user-select: none;
  }
  .sl-switch input {
    appearance: none;
    -webkit-appearance: none;
    width: 34px;
    height: 20px;
    margin: 0;
    border-radius: 999px;
    background: var(--border);
    position: relative;
    cursor: pointer;
    flex-shrink: 0;
    transition: background 0.2s ease;
  }
  .sl-switch input::after {
    content: '';
    position: absolute;
    top: 2px;
    left: 2px;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: #fff;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.25);
    transition: transform 0.2s ease;
  }
  .sl-switch input:checked { background: var(--ok); }
  .sl-switch input:checked::after { transform: translateX(14px); }
  .sl-switch input:indeterminate { background: var(--text-subtle); }
  .sl-switch input:indeterminate::after { transform: translateX(7px); }
  #tab-stacks :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
  .sl-btn {
    font: inherit;
    font-size: 13px;
    font-weight: 500;
    color: var(--accent);
    background: transparent;
    border: none;
    padding: 4px 6px;
    border-radius: 6px;
    cursor: pointer;
  }
  .sl-btn:hover { background: var(--accent-soft); }
  .sl-btn.sl-btn-danger { color: var(--danger); }
  .sl-btn.sl-btn-danger:hover { background: var(--danger-soft); }

  .sl-disclosure { margin: 6px 0 16px; font-size: 13px; color: var(--text-muted); }
  .sl-disclosure > summary {
    cursor: pointer;
    color: var(--text-subtle);
    list-style: none;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    border-radius: 6px;
  }
  .sl-disclosure > summary::-webkit-details-marker { display: none; }
  .sl-disclosure > summary::before {
    content: '›';
    display: inline-block;
    width: 10px;
    font-size: 16px;
    line-height: 1;
    transition: transform 0.15s ease;
  }
  .sl-disclosure[open] > summary::before { transform: rotate(90deg); }
  .sl-disclosure > summary:hover { color: var(--text); }
  .sl-assumptions-body {
    margin-top: 8px;
    padding: 12px 14px;
    background: var(--surface-2);
    border-radius: 10px;
    line-height: 1.55;
  }
  .sl-assumptions-body p { margin: 0 0 6px; }
  .sl-assumptions-body p:last-child { margin: 0; }
  .sl-assumptions-body strong { color: var(--text); font-weight: 600; }

  .sl-cards {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
    gap: 16px;
    margin-bottom: 20px;
    align-items: start;
  }
  .sl-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    min-width: 0;
  }
  .sl-card-head { display: flex; align-items: center; gap: 10px; }
  .sl-letter {
    width: 24px;
    height: 24px;
    border-radius: 7px;
    display: inline-grid;
    place-items: center;
    color: #fff;
    font-size: 12px;
    font-weight: 700;
    flex-shrink: 0;
  }
  .sl-letter-A { background: var(--sl-a); }
  .sl-letter-B { background: var(--sl-b); }
  .sl-letter-C { background: var(--sl-c); }
  #tab-stacks .sl-name {
    flex: 1;
    min-width: 0;
    font: inherit;
    font-size: 15px;
    font-weight: 600;
    color: var(--text);
    background: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 3px 6px;
    margin-left: -4px;
  }
  #tab-stacks .sl-name:hover { border-color: var(--border); }
  #tab-stacks .sl-name:focus { outline: none; border-color: var(--accent); background: var(--surface-2); }
  .sl-menu {
    font: inherit;
    font-size: 13px;
    color: var(--text-muted);
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 4px 6px;
    cursor: pointer;
    max-width: 110px;
  }
  .sl-total { display: flex; flex-direction: column; gap: 3px; }
  .sl-total-val { font-size: 30px; font-weight: 700; letter-spacing: -0.02em; line-height: 1.1; color: var(--text); }
  .sl-total-val small { font-size: 13px; font-weight: 500; color: var(--text-subtle); letter-spacing: 0; margin-left: 4px; }
  .sl-total-delta { font-size: 13px; font-weight: 500; min-height: 18px; }
  .sl-total-sub { font-size: 12.5px; color: var(--text-subtle); }
  .sl-better { color: var(--ok); }
  .sl-worse { color: var(--danger); }
  .sl-same { color: var(--text-subtle); }
  .sl-tag-best {
    display: inline-block;
    font-size: 11px;
    font-weight: 600;
    color: var(--ok);
    background: var(--ok-soft);
    border-radius: 999px;
    padding: 1px 8px;
    margin-left: 8px;
    vertical-align: 4px;
    letter-spacing: 0;
  }

  .sl-plans { display: flex; flex-direction: column; border-top: 1px solid var(--border); }
  .sl-row { border-bottom: 1px solid var(--border); }
  .sl-row-main {
    width: 100%;
    display: grid;
    grid-template-columns: 4px minmax(0, 1fr) auto 12px;
    align-items: center;
    gap: 10px;
    padding: 10px 4px;
    background: none;
    border: none;
    font: inherit;
    color: inherit;
    text-align: left;
    cursor: pointer;
    border-radius: 6px;
  }
  .sl-row-main:hover { background: var(--surface-2); }
  .sl-dot { width: 4px; height: 30px; border-radius: 2px; }
  .sl-dot.co-Google { background: var(--google); }
  .sl-dot.co-OpenAI { background: var(--openai); }
  .sl-dot.co-Anthropic { background: var(--anthropic); }
  .sl-row-text { min-width: 0; }
  .sl-row-title, .sl-row-meta { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .sl-row-title { font-size: 14px; font-weight: 600; color: var(--text); }
  .sl-row-meta { font-size: 12.5px; color: var(--text-subtle); }
  .sl-row-price { font-size: 14px; font-weight: 600; text-align: right; white-space: nowrap; color: var(--text); }
  .sl-row-price small { display: block; font-size: 11.5px; font-weight: 400; color: var(--text-subtle); }
  .sl-chev { color: var(--text-subtle); font-size: 15px; line-height: 1; transition: transform 0.15s ease; }
  .sl-row.open .sl-chev { transform: rotate(90deg); }
  .sl-row-hint {
    padding: 0 4px 9px 18px;
    margin-top: -4px;
    font-size: 12.5px;
    color: var(--text-muted);
    display: flex;
    gap: 4px;
    align-items: center;
    flex-wrap: wrap;
  }
  .sl-row-hint .sl-btn { padding: 1px 4px; font-size: 12.5px; }
  .sl-row-hint.warn { color: var(--warn); }
  .sl-editor {
    padding: 2px 4px 12px 18px;
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px 10px;
  }
  .sl-field { display: flex; flex-direction: column; gap: 3px; min-width: 0; }
  .sl-field label { font-size: 11.5px; color: var(--text-subtle); }
  .sl-field select {
    font: inherit;
    font-size: 13px;
    padding: 5px 6px;
    border: 1px solid var(--border);
    border-radius: 8px;
    background: var(--surface);
    color: var(--text);
    min-width: 0;
    width: 100%;
  }
  .sl-field select:disabled { color: var(--text-subtle); background: var(--surface-2); }
  .sl-editor-foot {
    grid-column: 1 / -1;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
    padding-top: 2px;
  }
  .sl-editor-foot .sl-local { font-size: 12px; color: var(--text-subtle); }
  .sl-empty { font-size: 13px; color: var(--text-subtle); padding: 14px 4px; border-bottom: 1px solid var(--border); }
  .sl-add { align-self: flex-start; margin-top: -6px; }

  .sl-yt {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 10px 12px;
    background: var(--surface-2);
    border-radius: 10px;
    cursor: pointer;
  }
  .sl-yt-text { font-size: 13px; color: var(--text); }
  .sl-yt-text small { display: block; font-size: 12px; color: var(--text-subtle); }
  .sl-yt-text small.warn { color: var(--warn); }

  .sl-card .sl-disclosure { margin: 0; }
  .sl-note-list { list-style: none; margin: 10px 0 0; padding: 0; display: flex; flex-direction: column; gap: 10px; }
  .sl-note { display: grid; grid-template-columns: 14px minmax(0, 1fr); gap: 6px; line-height: 1.45; font-size: 12.5px; }
  .sl-note-icon { font-weight: 700; text-align: center; }
  .sl-note.warn .sl-note-icon { color: var(--warn); }
  .sl-note.good .sl-note-icon { color: var(--ok); }
  .sl-note strong { display: block; color: var(--text); font-weight: 600; font-size: 13px; }
  .sl-note-body { color: var(--text-muted); }

  .sl-compare {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 18px 18px 8px;
    margin-bottom: 16px;
  }
  .sl-compare h3 { margin: 0; font-size: 17px; font-weight: 600; color: var(--text); }
  .sl-compare .sl-sub { margin: 2px 0 14px; font-size: 12.5px; color: var(--text-subtle); }
  .sl-legend { display: flex; gap: 16px; font-size: 12px; color: var(--text-subtle); margin: 0 0 10px; }
  .sl-legend i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 6px; vertical-align: -1px; }
  .sl-legend i.ai { background: linear-gradient(90deg, var(--sl-a), var(--sl-b), var(--sl-c)); }
  .sl-legend i.yt, .sl-bar-seg.yt { background: var(--text-subtle); opacity: 0.4; }
  .sl-bars { display: flex; flex-direction: column; gap: 10px; margin-bottom: 18px; }
  .sl-bar-row {
    display: grid;
    grid-template-columns: minmax(120px, 220px) minmax(0, 1fr) minmax(170px, auto);
    gap: 12px;
    align-items: center;
    font-size: 13px;
  }
  .sl-bar-label { display: flex; align-items: center; gap: 8px; min-width: 0; }
  .sl-bar-label span:last-child { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: var(--text); }
  .sl-bar-label .sl-letter { width: 20px; height: 20px; font-size: 11px; border-radius: 6px; }
  .sl-bar-track { height: 12px; background: var(--surface-2); border-radius: 6px; overflow: hidden; display: flex; }
  .sl-bar-seg { height: 100%; }
  .sl-bar-val { font-weight: 600; white-space: nowrap; text-align: right; color: var(--text); }
  .sl-bar-val small { font-weight: 400; color: var(--text-subtle); }

  .sl-table { width: 100%; border-collapse: collapse; font-size: 13px; }
  .sl-table th, .sl-table td { padding: 9px 10px; text-align: left; vertical-align: top; border-bottom: 1px solid var(--border); }
  .sl-table thead th { font-size: 13px; font-weight: 600; color: var(--text); background: var(--surface); white-space: nowrap; text-transform: none; letter-spacing: 0; }
  .sl-table thead th .sl-letter { width: 20px; height: 20px; font-size: 11px; border-radius: 6px; margin-right: 6px; vertical-align: -5px; }
  .sl-table tbody td:first-child { color: var(--text-muted); width: 22%; }
  .sl-table tbody td { color: var(--text); }
  .sl-table tr.sl-group td {
    padding: 18px 10px 6px;
    font-size: 11.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--text-subtle);
  }
  .sl-table .sl-best { color: var(--ok); font-weight: 600; }
  .sl-table .sl-cell-sub { display: block; font-size: 12px; color: var(--text-subtle); margin-top: 2px; }
  .sl-table .sl-delta { font-size: 12px; margin-left: 6px; }
  .sl-table .sl-long { font-size: 12px; color: var(--text-muted); line-height: 1.55; }
  .sl-table tr.sl-more td { border-bottom: none; padding: 12px 6px; }
  .sl-muted { color: var(--text-subtle); }

  .sl-glossary { margin-top: 4px; }
  .sl-glossary > summary { font-size: 14px; font-weight: 500; }
  .sl-glossary-body { margin-top: 12px; }

  .sl-toast {
    position: fixed;
    left: 50%;
    bottom: 24px;
    transform: translate(-50%, 16px);
    background: var(--text);
    color: var(--bg);
    padding: 10px 10px 10px 16px;
    border-radius: 12px;
    font-size: 13px;
    display: flex;
    align-items: center;
    gap: 12px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.22);
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.2s ease, transform 0.2s ease;
    z-index: 60;
  }
  .sl-toast.show { opacity: 1; transform: translate(-50%, 0); pointer-events: auto; }
  .sl-toast button {
    font: inherit;
    font-weight: 600;
    color: var(--accent-soft);
    background: none;
    border: none;
    cursor: pointer;
    padding: 4px 8px;
    border-radius: 6px;
  }
  @media (prefers-reduced-motion: reduce) {
    .sl-switch input, .sl-switch input::after, .sl-chev, .sl-toast, .sl-disclosure > summary::before { transition: none; }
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
    .sl-editor { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .sl-bar-row { grid-template-columns: minmax(0, 1fr); gap: 4px; }
    .sl-bar-val { text-align: left; }
    .sl-total-val { font-size: 26px; }
    .glossary-grid { grid-template-columns: 1fr; }
  }
"""

TAB_STACK_HTML = r"""
  <!-- TAB 7: STACK & COMBO LAB (v2: Apple HIG design principles) -->
  <section class="panel" id="tab-stacks">
    <div class="sl-toolbar">
      <div class="sl-heading">
        <h2>Compare stacks</h2>
        <p>Monthly cost per user in EUR, after family split. Click a plan to change it.</p>
      </div>
      <div class="sl-settings" role="group" aria-label="Settings for all stacks">
        <label class="sl-switch" title="Count the Poland YouTube Premium Family (PLN 59.99/mo = €13.49/mo) in all stacks. Each stack also has its own switch.">
          <input type="checkbox" role="switch" id="stackStandingYtToggle" checked />
          YouTube Family in all stacks
        </label>
        <label class="sl-switch" title="Count the ChatGPT Go plan included in Revolut Ultra (€8.00/mo value at €0 cost). A paid OpenAI plan in a stack replaces it.">
          <input type="checkbox" role="switch" id="stackRevolutGoToggle" checked />
          ChatGPT Go (Revolut)
        </label>
        <label class="sl-switch" title="Show how much more or less Stack B and Stack C cost than Stack A">
          <input type="checkbox" role="switch" id="stackDeltaToggle" checked />
          Differences vs A
        </label>
        <label class="sl-switch" title="Show a third stack">
          <input type="checkbox" role="switch" id="stackShowC" checked />
          Stack C
        </label>
        <button class="sl-btn" id="stackResetBtn" title="Restore the three example stacks">Reset</button>
      </div>
    </div>

    <details class="sl-disclosure" id="stackAssumptions">
      <summary>Assumptions</summary>
      <div class="sl-assumptions-body" id="stackAssumptionsBody"></div>
    </details>

    <div class="sl-cards" id="stackColumns"></div>

    <div class="sl-compare">
      <h3>Comparison</h3>
      <p class="sl-sub" id="stackMatrixMeta">Green marks the best value in each row.</p>
      <div class="sl-legend" aria-hidden="true">
        <span><i class="ai"></i>AI plans</span>
        <span><i class="yt"></i>YouTube Family</span>
      </div>
      <div class="sl-bars" id="stackBars"></div>
      <div class="table-wrap">
        <table class="sl-table" id="stackMatrixTable">
          <thead></thead>
          <tbody></tbody>
        </table>
      </div>
    </div>

    <details class="sl-disclosure sl-glossary" id="stackGlossaryCard">
      <summary>Glossary of features and perks</summary>
      <div class="sl-glossary-body">
        <div class="glossary-controls">
          <input type="search" id="glossarySearch" placeholder="Search terms, e.g. Duet, Dots, Flow, Codex" style="min-width: 260px; flex: 1;" />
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
          <button class="sl-btn" id="glossaryResetBtn">Clear</button>
          <span class="sl-muted" id="glossaryCount" style="font-size:12.5px;"></span>
        </div>
        <div class="glossary-grid" id="stackGlossaryGrid"></div>
      </div>
    </details>

    <div class="sl-toast" id="stackToast" role="status" aria-live="polite">
      <span id="stackToastMsg"></span>
      <button type="button" id="stackToastUndo">Undo</button>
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
    openRows: new Set(),
    openNotes: new Set(),
    showFullLists: false,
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
        warnings.push(`YouTube Paid Twice (${STANDING_YT.iso2}): Google AI Ultra billed in ${STANDING_YT.country} includes YouTube Premium Family (${STANDING_YT.familySlots}p) and can replace your ${STANDING_YT.service} (${ytCostStr}). Turn off YouTube Family in this stack to drop it.`);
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

  // ---------- v2 rendering (Apple HIG: simplicity, hierarchy, consistency) ----------
  const COUNTRY_NAME = new Map(COUNTRIES.map(c => [c.i, c.c]));
  const visibleIdx = () => (state.showC ? [0, 1, 2] : [0, 1]);
  const planName = (co, tier) => {
    const p = PERKS[`${co}|${tier}`];
    return p ? p.plan_name : `${co} ${tier.replace('_Appendix', '').replace('_', ' ')}`;
  };
  const chLabel = (ch) => (ch === 'ios_app_store' ? 'iOS' : 'Web');
  const cyLabel = (cy) => (cy === 'annual' ? 'Annual' : 'Monthly');
  const taxLabel = (tx) => ({
    tax_inclusive: 'Tax included',
    tax_exclusive: 'Tax not included',
    varies_by_state: 'Tax varies by state'
  }[tx] || 'Tax unknown');
  const plural = (n, one, many) => `${n} ${n === 1 ? one : many}`;

  function splitNote(text) {
    const i = text.indexOf(': ');
    return (i > 0 && i < 90) ? [text.slice(0, i), text.slice(i + 2)] : ['', text];
  }

  function deltaSentence(val, base) {
    if (!state.showDelta || base == null || val == null) return '';
    const diff = +(val - base).toFixed(2);
    if (Math.abs(diff) < 0.01) return '<span class="sl-same">Same as A</span>';
    return diff < 0
      ? `<span class="sl-better">${fmtEur(-diff)} less than A</span>`
      : `<span class="sl-worse">${fmtEur(diff)} more than A</span>`;
  }

  function deltaShort(val, base, higherIsBetter = false) {
    if (!state.showDelta || base == null || val == null) return '';
    const diff = +(val - base).toFixed(2);
    if (Math.abs(diff) < 0.01) return '';
    const better = higherIsBetter ? diff > 0 : diff < 0;
    return `<span class="sl-delta ${better ? 'sl-better' : 'sl-worse'}">${diff > 0 ? '+' : '−'}${fmtEur(Math.abs(diff))}</span>`;
  }

  function renderSlotRow(item, stackIdx, slotIdx) {
    const { slot, rec, verified, split, rawEur, effEur, channelTip, fallbackRec } = item;
    const key = `${stackIdx}:${slotIdx}`;
    const open = state.openRows.has(key);
    const ids = `data-stack="${stackIdx}" data-slot="${slotIdx}"`;

    const meta = [COUNTRY_NAME.get(slot.iso2) || slot.iso2, chLabel(slot.ch), cyLabel(slot.cy)];
    if (split > 1) meta.push(`shared by ${split}`);
    const price = verified
      ? `${fmtEur(effEur)}${split > 1 ? `<small>of ${fmtEur(rawEur)}</small>` : ''}`
      : '<span class="sl-worse">No price</span>';

    let hint = '';
    if (!verified) {
      hint = `<div class="sl-row-hint warn">No verified price for this choice.${fallbackRec
        ? ` <button class="sl-btn" data-action="fix-slot" ${ids} data-ch="${fallbackRec.ch}" data-cy="${fallbackRec.cy}">Use ${chLabel(fallbackRec.ch)} ${cyLabel(fallbackRec.cy).toLowerCase()} (${fmtEur(fallbackRec.eur)})</button>`
        : ''}</div>`;
    } else if (channelTip) {
      hint = `<div class="sl-row-hint">${fmtEur(channelTip.save)} cheaper on ${chLabel(channelTip.ch)}. <button class="sl-btn" data-action="use-alt-ch" ${ids} data-ch="${channelTip.ch}">Switch</button></div>`;
    }

    let editor = '';
    if (open) {
      const opt = (v, cur, label) => `<option value="${esc(v)}" ${v === cur ? 'selected' : ''}>${esc(label)}</option>`;
      const priceHint = (ch, cy) => {
        const r = recMap.get(`${slot.co}|${slot.tier}|${slot.iso2}|${ch}|${cy}`);
        return (r && r.st === 'VERIFIED') ? ` · ${fmtEur(r.eur)}` : ' · no price';
      };
      const tierOpts = getTiersForBrand(slot.co).map(t => opt(t, slot.tier, planName(slot.co, t))).join('');
      const countryOpts = COUNTRIES.map(c => opt(c.i, slot.iso2, c.c)).join('');
      const splitSel = slot.co === 'Google'
        ? `<select id="sl-f-${key}-split" data-sfield="split" ${ids}>${[1, 2, 3, 4, 5, 6].map(n => opt(String(n), String(split), n === 1 ? 'Just me' : `${n} people`)).join('')}</select>`
        : `<select id="sl-f-${key}-split" disabled title="Only Google AI plans can be shared with family"><option>Just me</option></select>`;
      const flag = rec && rec.fl && rec.fl.length ? ` · <span title="Automated sanity flag: ${esc(rec.fl.join(', '))}">check price ⚠</span>` : '';
      editor = `
        <div class="sl-editor">
          <div class="sl-field"><label for="sl-f-${key}-co">Provider</label>
            <select id="sl-f-${key}-co" data-sfield="co" ${ids}>${['Google', 'OpenAI', 'Anthropic'].map(b => opt(b, slot.co, b)).join('')}</select></div>
          <div class="sl-field"><label for="sl-f-${key}-tier">Plan</label>
            <select id="sl-f-${key}-tier" data-sfield="tier" ${ids}>${tierOpts}</select></div>
          <div class="sl-field"><label for="sl-f-${key}-iso2">Country</label>
            <select id="sl-f-${key}-iso2" data-sfield="iso2" ${ids}>${countryOpts}</select></div>
          <div class="sl-field"><label for="sl-f-${key}-ch">Store</label>
            <select id="sl-f-${key}-ch" data-sfield="ch" ${ids}>${opt('web', slot.ch, 'Web' + priceHint('web', slot.cy))}${opt('ios_app_store', slot.ch, 'Apple iOS' + priceHint('ios_app_store', slot.cy))}</select></div>
          <div class="sl-field"><label for="sl-f-${key}-cy">Billing</label>
            <select id="sl-f-${key}-cy" data-sfield="cy" ${ids}>${opt('monthly', slot.cy, 'Monthly' + priceHint(slot.ch, 'monthly'))}${opt('annual', slot.cy, 'Annual' + priceHint(slot.ch, 'annual'))}</select></div>
          <div class="sl-field"><label for="sl-f-${key}-split">Shared by</label>${splitSel}</div>
          <div class="sl-editor-foot">
            <span class="sl-local num">${verified ? `${esc(fmtLocal(rec.cur, rec.lp))} · ${taxLabel(rec.tx)}${flag}` : (rec ? esc(rec.st) : 'No record')}</span>
            <span>
              <button class="sl-btn" data-action="cheapest-slot" ${ids} title="Pick the cheapest verified country and store for this plan">Cheapest country</button>
              <button class="sl-btn sl-btn-danger" data-action="remove-slot" ${ids}>Remove</button>
            </span>
          </div>
        </div>`;
    }

    return `
      <div class="sl-row${open ? ' open' : ''}">
        <button class="sl-row-main" data-action="toggle-row" ${ids} aria-expanded="${open}">
          <span class="sl-dot co-${esc(slot.co)}" aria-hidden="true"></span>
          <span class="sl-row-text">
            <div class="sl-row-title">${esc(planName(slot.co, slot.tier))}</div>
            <div class="sl-row-meta">${esc(meta.join(' · '))}</div>
          </span>
          <span class="sl-row-price num">${price}</span>
          <span class="sl-chev" aria-hidden="true">›</span>
        </button>
        ${hint}
        ${editor}
      </div>`;
  }

  function renderStackColumns(metricsList) {
    const container = document.getElementById('stackColumns');
    const vis = visibleIdx();
    const baseEff = metricsList[0] ? metricsList[0].effMonthlyEur : null;
    const fullyPriced = (m) => m.verifiedCount > 0 && m.unverifiedCount === 0;
    const priced = vis.filter(i => fullyPriced(metricsList[i]));
    const minEff = priced.length > 1 ? Math.min(...priced.map(i => metricsList[i].effMonthlyEur)) : null;

    container.innerHTML = vis.map(idx => {
      const stack = state.stacks[idx];
      const m = metricsList[idx];
      const isBest = minEff != null && fullyPriced(m) && m.effMonthlyEur === minEff;
      const copyTargets = vis.filter(j => j !== idx);

      const menu = `
        <select class="sl-menu" data-stack-menu="${idx}" aria-label="Actions for Stack ${stack.id}">
          <option value="">Actions</option>
          <optgroup label="Load a preset">
            ${PRESETS.map(p => `<option value="preset:${p.id}">${esc(p.short)}</option>`).join('')}
          </optgroup>
          <optgroup label="This stack">
            ${copyTargets.map(j => `<option value="copy:${j}">Copy to Stack ${state.stacks[j].id}</option>`).join('')}
            <option value="optimize">Use cheapest countries</option>
            <option value="clear">Remove all plans</option>
          </optgroup>
        </select>`;

      const sub = [`${fmtEur(m.effAnnualEur)}/yr`];
      if (m.includeYt) sub.push(`AI ${fmtEur(m.aiEffMonthlyEur)} + YouTube ${fmtEur(m.baselineAppliedEur)}`);
      if (m.unverifiedCount) sub.push(plural(m.unverifiedCount, 'plan without price', 'plans without price'));

      let ytSmall;
      if (m.includeYt) {
        ytSmall = m.ytFamilyInPl
          ? '<small class="warn">Your Google AI Ultra in Poland already includes it.</small>'
          : `<small>${esc(STANDING_YT.localCurrency)} ${STANDING_YT.localPrice.toFixed(2)}/mo · ${STANDING_YT.familySlots} seats</small>`;
      } else {
        ytSmall = m.ytFamilyInPl
          ? '<small>Covered by Google AI Ultra (Poland).</small>'
          : '<small>Not counted in this stack.</small>';
      }

      const notes = [
        ...m.warnings.map(t => ({ t, kind: 'warn' })),
        ...m.synergies.map(t => ({ t, kind: 'good' }))
      ];
      const noteSummary = [
        m.warnings.length ? plural(m.warnings.length, 'warning', 'warnings') : '',
        m.synergies.length ? plural(m.synergies.length, 'benefit', 'benefits') : ''
      ].filter(Boolean).join(' · ');
      const notesHtml = notes.length ? `
        <details class="sl-disclosure" data-notes="${idx}" ${state.openNotes.has(idx) ? 'open' : ''}>
          <summary>${noteSummary}</summary>
          <ul class="sl-note-list">
            ${notes.map(n => {
              const [title, body] = splitNote(n.t);
              return `<li class="sl-note ${n.kind}"><span class="sl-note-icon" aria-hidden="true">${n.kind === 'warn' ? '!' : '✓'}</span><span>${title ? `<strong>${esc(title)}</strong>` : ''}<span class="sl-note-body">${esc(body)}</span></span></li>`;
            }).join('')}
          </ul>
        </details>` : '';

      return `
        <article class="sl-card" aria-label="Stack ${stack.id}">
          <div class="sl-card-head">
            <span class="sl-letter sl-letter-${stack.id}" aria-hidden="true">${stack.id}</span>
            <input type="text" class="sl-name" data-stack-name="${idx}" value="${esc(stack.name)}" aria-label="Stack ${stack.id} name" />
            ${menu}
          </div>

          <div class="sl-total">
            <div class="sl-total-val num">${fmtEur(m.effMonthlyEur)}<small>/mo per user</small>${isBest ? '<span class="sl-tag-best">Lowest</span>' : ''}</div>
            <div class="sl-total-delta">${idx > 0 ? deltaSentence(m.effMonthlyEur, baseEff) : ''}</div>
            <div class="sl-total-sub num">${sub.join(' · ')}</div>
          </div>

          <div class="sl-plans">
            ${m.resolved.length
              ? m.resolved.map((item, sIdx) => renderSlotRow(item, idx, sIdx)).join('')
              : '<div class="sl-empty">No plans yet. Add a plan, or load a preset from Actions.</div>'}
          </div>
          <button class="sl-btn sl-add" data-action="add-slot" data-stack="${idx}">+ Add plan</button>

          <label class="sl-yt">
            <span class="sl-yt-text">YouTube Premium Family (PL) · ${fmtEur(m.baselineFullEur)}/mo${ytSmall}</span>
            <span class="sl-switch"><input type="checkbox" role="switch" data-yt-switch="${idx}" ${m.includeYt ? 'checked' : ''} aria-label="Count YouTube Premium Family in Stack ${stack.id}" /></span>
          </label>

          ${notesHtml}
        </article>`;
    }).join('');
  }

  function renderComparison(metricsList) {
    const vis = visibleIdx();
    const active = vis.map(i => ({ idx: i, stack: state.stacks[i], m: metricsList[i] }));
    const mA = metricsList[0];
    const fullyPriced = (m) => m.verifiedCount > 0 && m.unverifiedCount === 0;
    const priced = active.filter(x => fullyPriced(x.m));
    const best = (getter, mode) => {
      if (priced.length < 2) return null;
      const vals = priced.map(x => getter(x.m));
      if (vals.every(v => v === vals[0])) return null; // a tie everywhere is not a signal
      const v = mode === 'min' ? Math.min(...vals) : Math.max(...vals);
      return (mode === 'max' && v <= 0) ? null : v;
    };
    const mark = (x, v, bestV, html) => (bestV != null && fullyPriced(x.m) && v === bestV)
      ? `<span class="sl-best">${html}</span>` : html;
    const sub = (t) => (t ? `<span class="sl-cell-sub">${t}</span>` : '');

    // At-a-glance bars
    const maxV = Math.max(1, ...active.map(x => x.m.effMonthlyEur));
    document.getElementById('stackBars').innerHTML = active.map(x => {
      const wAi = (x.m.aiEffMonthlyEur / maxV) * 100;
      const wYt = (x.m.baselineAppliedEur / maxV) * 100;
      return `
        <div class="sl-bar-row">
          <div class="sl-bar-label"><span class="sl-letter sl-letter-${x.stack.id}" aria-hidden="true">${x.stack.id}</span><span>${esc(x.stack.name)}</span></div>
          <div class="sl-bar-track" role="img" aria-label="Stack ${x.stack.id}: ${fmtEur(x.m.effMonthlyEur)} per month">
            <div class="sl-bar-seg" style="width:${wAi}%;background:var(--sl-${x.stack.id.toLowerCase()})"></div>
            <div class="sl-bar-seg yt" style="width:${wYt}%"></div>
          </div>
          <div class="sl-bar-val num">${fmtEur(x.m.effMonthlyEur)}<small> /mo · ${fmtEur(x.m.combinedCreditsEur)} credits</small></div>
        </div>`;
    }).join('');

    const minEff = best(m => m.effMonthlyEur, 'min');
    const minAi = best(m => m.aiEffMonthlyEur, 'min');
    const minNet = best(m => m.netAfterCreditsEur, 'min');
    const maxGcp = best(m => m.gcpCreditsEur, 'max');
    const maxApi = best(m => m.apiCreditsEur, 'max');
    const maxSto = best(m => m.storageTb, 'max');
    const maxFlow = best(m => m.flowCredits, 'max');
    const maxSeats = best(m => m.maxFamilySeats, 'max');
    const maxCod = best(m => m.codingCovered, 'max');
    const maxCtx = best(m => m.maxContextTokens, 'max');
    const ctxLabel = (n) => (n ? (n >= 1000000 ? `${+(n / 1000000).toFixed(1)}M tokens` : `${Math.round(n / 1000)}K tokens`) : '—');

    const groups = [
      ['Cost per user', [
        ['Per month', x => mark(x, x.m.effMonthlyEur, minEff, fmtEur(x.m.effMonthlyEur)) + (x.idx > 0 ? deltaShort(x.m.effMonthlyEur, mA.effMonthlyEur) : '')],
        ['Per year', x => fmtEur(x.m.effAnnualEur)],
        ['AI plans', x => mark(x, x.m.aiEffMonthlyEur, minAi, fmtEur(x.m.aiEffMonthlyEur)) +
          sub(x.m.aiRawMonthlyEur !== x.m.aiEffMonthlyEur ? `${fmtEur(x.m.aiRawMonthlyEur)} before family split` : '')],
        ['YouTube Family (PL)', x => x.m.includeYt ? fmtEur(x.m.baselineAppliedEur) : '<span class="sl-muted">Not counted</span>']
      ]],
      ['Credits (EUR per month, equivalent)', [
        ['Google Cloud', x => mark(x, x.m.gcpCreditsEur, maxGcp, fmtEur(x.m.gcpCreditsEur))],
        ['AI API', x => {
          const parts = ['Anthropic', 'OpenAI'].filter(c => x.m.apiBreakdown[c] > 0).map(c => `${c} ${fmtEur(x.m.apiBreakdown[c] * EUR_PER_USD)}`);
          return mark(x, x.m.apiCreditsEur, maxApi, fmtEur(x.m.apiCreditsEur)) + sub(parts.join(' + '));
        }],
        ['Cost after credits', x => mark(x, x.m.netAfterCreditsEur, minNet, fmtSignedEur(x.m.netAfterCreditsEur)) + (x.idx > 0 ? deltaShort(x.m.netAfterCreditsEur, mA.netAfterCreditsEur) : '')]
      ]],
      ['Included', [
        ['Plans', x => x.m.resolved.length
          ? x.m.resolved.map(r => `<div>${esc(planName(r.slot.co, r.slot.tier))} <span class="sl-muted">· ${esc(r.slot.iso2)} · ${r.verified ? fmtEur(r.effEur) : 'no price'}</span></div>`).join('')
          : '<span class="sl-muted">No plans</span>'],
        ['Cloud storage', x => mark(x, x.m.storageTb, maxSto, `${x.m.storageTb} TB`) + sub(x.m.googleSlotCount > 1 ? 'Split across Google accounts' : '')],
        ['Flow video credits', x => mark(x, x.m.flowCredits, maxFlow, `${x.m.flowCredits.toLocaleString()}/mo`) + sub(x.m.hasVeoLiteFree ? 'Plus Veo 3.1 Lite at 0 credits' : '')],
        ['Family seats', x => mark(x, x.m.maxFamilySeats, maxSeats, x.m.maxFamilySeats > 1 ? `Up to ${x.m.maxFamilySeats}` : '1')],
        ['Context window', x => mark(x, x.m.maxContextTokens, maxCtx, ctxLabel(x.m.maxContextTokens))],
        ['YouTube', x => {
          if (x.m.includeYt) return x.m.ytFamilyInPl ? 'PL Family <span class="sl-cell-sub">Also in Google AI Ultra (PL)</span>' : 'PL Family';
          if (x.m.ytBest === 'yt_premium_family_6p') return 'Family, from Google plan';
          if (x.m.ytBest === 'yt_premium_lite_1p') return 'Lite (1 person), from Google plan';
          return '<span class="sl-muted">None</span>';
        }],
        ['ChatGPT Go (Revolut)', x => ({
          active_free: `Active · ${fmtEur(REVOLUT_GO.eurValue)} value`,
          superseded: '<span class="sl-muted">Replaced by paid OpenAI plan</span>',
          excluded: '<span class="sl-muted">Not counted</span>'
        }[x.m.revolutGoStatus])]
      ]],
      ['Coding', [
        ['Coding agents', x => {
          const names = [['Anthropic', 'Claude Code'], ['OpenAI', 'Codex'], ['Google', 'Antigravity']]
            .filter(([co]) => x.m.brandBestTier[co]).map(([, n]) => n);
          return mark(x, x.m.codingCovered, maxCod, `${x.m.codingCovered} of 3`) + sub(names.join(', '));
        }],
        ['Background agents', x => [x.m.hasClaudeDuet ? 'Claude Duet' : '', x.m.hasChatgptDots ? 'ChatGPT Dots' : ''].filter(Boolean).join(', ') || '<span class="sl-muted">None</span>']
      ]],
      ['Billing', [
        ['Tax', x => {
          const tc = x.m.taxCounts;
          const bits = [];
          if (tc.inc) bits.push(`${tc.inc} included`);
          if (tc.exc) bits.push(`<span class="sl-worse">${tc.exc} not included</span>`);
          if (tc.state) bits.push(`<span class="sl-worse">${tc.state} by state</span>`);
          if (tc.unk) bits.push(`${tc.unk} unknown`);
          return bits.join(' · ') || '<span class="sl-muted">—</span>';
        }],
        ['Cheaper store', x => x.m.channelSavings >= 0.5 ? `Save ${fmtEur(x.m.channelSavings)}/mo` : '<span class="sl-muted">—</span>']
      ]]
    ];

    const fullLists = ['Full lists', [
      ['Models', x => `<div class="sl-long">${x.m.modelsList.length ? esc(x.m.modelsList.join(', ')) : '—'}</div>`],
      ['Coding tools', x => `<div class="sl-long">${x.m.codingToolsList.length ? esc(x.m.codingToolsList.join(', ')) : '—'}</div>`],
      ['Features', x => `<div class="sl-long">${x.m.productFeaturesList.length ? esc(x.m.productFeaturesList.join(' · ')) : '—'}</div>`],
      ['Perks', x => `<div class="sl-long">${esc(SYNERGY_VOCAB.filter(t => x.m.synergyTags.has(t)).map(t => TAG_LABELS[t] || t).join(', ')) || '—'}</div>`]
    ]];

    const cols = active.length + 1;
    const groupHtml = ([title, rows]) => `
      <tr class="sl-group"><td colspan="${cols}">${esc(title)}</td></tr>
      ${rows.map(([label, render]) => `<tr><td>${esc(label)}</td>${active.map(x => `<td class="num">${render(x)}</td>`).join('')}</tr>`).join('')}`;

    document.querySelector('#stackMatrixTable thead').innerHTML = `<tr><th scope="col"><span class="sl-muted" style="font-weight:500;">Stack</span></th>${active.map(x =>
      `<th scope="col"><span class="sl-letter sl-letter-${x.stack.id}" aria-hidden="true">${x.stack.id}</span>${esc(x.stack.name)}</th>`).join('')}</tr>`;
    document.querySelector('#stackMatrixTable tbody').innerHTML =
      groups.map(groupHtml).join('') +
      `<tr class="sl-more"><td colspan="${cols}"><button class="sl-btn" data-action="toggle-lists" aria-expanded="${state.showFullLists}">${state.showFullLists ? 'Hide full lists' : 'Show full lists (models, tools, features, perks)'}</button></td></tr>` +
      (state.showFullLists ? groupHtml(fullLists) : '');
  }

  function renderAssumptions() {
    const el = document.getElementById('stackAssumptionsBody');
    if (!el) return;
    el.innerHTML = `
      <p><strong>YouTube Premium Family (Poland):</strong> ${esc(STANDING_YT.localCurrency)} ${STANDING_YT.localPrice.toFixed(2)}/mo = ${fmtEur(STANDING_YT.eurEquivalent)}/mo, ${STANDING_YT.familySlots} seats. ${esc(STANDING_YT.reason)}</p>
      <p><strong>ChatGPT Go via Revolut Ultra:</strong> ${fmtEur(REVOLUT_GO.eurValue)}/mo value at €0 cost (${REVOLUT_GO.promoDurationMonths}-month offer). A paid OpenAI plan in the stack replaces it.</p>
      <p><strong>Prices:</strong> verified Web and Apple iOS list prices, converted to EUR at Revolut Ultra rates (0% fee). Google plans can be shared by up to 6 family members; the cost per user divides by that number.</p>
      <p><strong>Credits:</strong> Google Cloud and AI API credits show as EUR per month equivalents. They are not cash and do not reduce the bill.</p>`;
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

  // Keep keyboard focus on the same control after a re-render (Apple HIG: preserve context).
  function focusSelector(el) {
    if (!el || !el.dataset) return null;
    const d = el.dataset;
    if (d.sfield) return `[data-sfield="${d.sfield}"][data-stack="${d.stack}"][data-slot="${d.slot}"]`;
    if (d.ytSwitch) return `[data-yt-switch="${d.ytSwitch}"]`;
    if (d.stackMenu) return `[data-stack-menu="${d.stackMenu}"]`;
    if (d.action === 'toggle-row') return `[data-action="toggle-row"][data-stack="${d.stack}"][data-slot="${d.slot}"]`;
    if (d.action === 'toggle-lists') return '[data-action="toggle-lists"]';
    return null;
  }

  function syncControls() {
    syncYtMasterToggle();
    const showC = document.getElementById('stackShowC');
    if (showC) showC.checked = state.showC;
    const rg = document.getElementById('stackRevolutGoToggle');
    if (rg) rg.checked = state.includeRevolutGo;
    const dl = document.getElementById('stackDeltaToggle');
    if (dl) dl.checked = state.showDelta;
  }

  function renderAll(skipColumns = false) {
    const sel = focusSelector(document.activeElement);
    syncControls();
    renderAssumptions();
    const metricsList = state.stacks.map(computeStackMetrics);
    if (!skipColumns) renderStackColumns(metricsList);
    renderComparison(metricsList);
    if (sel && !skipColumns) {
      const again = document.querySelector(`#tab-stacks ${sel}`);
      if (again) again.focus({ preventScroll: true });
    }
  }

  // Undo for bulk and destructive actions (Apple HIG: help people recover from mistakes).
  const toastEl = document.getElementById('stackToast');
  const toastMsgEl = document.getElementById('stackToastMsg');
  let undoSnap = null;
  let toastTimer = null;
  function hideToast() {
    toastEl.classList.remove('show');
    undoSnap = null;
  }
  function withUndo(message, fn) {
    const snap = JSON.stringify({ stacks: state.stacks, showC: state.showC, includeRevolutGo: state.includeRevolutGo });
    fn();
    state.openRows.clear();
    renderAll();
    undoSnap = snap;
    toastMsgEl.textContent = message;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(hideToast, 8000);
  }
  document.getElementById('stackToastUndo').onclick = () => {
    if (!undoSnap) return;
    const s = JSON.parse(undoSnap);
    state.stacks = s.stacks;
    state.showC = s.showC;
    state.includeRevolutGo = s.includeRevolutGo;
    state.openRows.clear();
    clearTimeout(toastTimer);
    hideToast();
    renderAll();
  };

  document.getElementById('stackStandingYtToggle').onchange = (e) => {
    for (const st of state.stacks) st.includeYt = e.target.checked;
    renderAll();
  };
  document.getElementById('stackRevolutGoToggle').onchange = (e) => {
    state.includeRevolutGo = e.target.checked;
    renderAll();
  };
  document.getElementById('stackDeltaToggle').onchange = (e) => {
    state.showDelta = e.target.checked;
    renderAll();
  };
  document.getElementById('stackShowC').onchange = (e) => {
    state.showC = e.target.checked;
    renderAll();
  };
  document.getElementById('stackResetBtn').onclick = () => {
    withUndo('Stacks reset to the examples.', () => {
      state.showC = true;
      state.includeRevolutGo = REVOLUT_GO.enabledByDefault;
      state.stacks[0] = { id: 'A', name: 'BR Polyglot Dev', slots: cloneSlots(presetById('br_polyglot').slots), includeYt: true };
      state.stacks[1] = { id: 'B', name: '6-Way Family + Solo Coder', slots: cloneSlots(presetById('family_coder').slots), includeYt: true };
      state.stacks[2] = { id: 'C', name: 'EU Home Baseline (FR)', slots: cloneSlots(presetById('eu_baseline').slots), includeYt: true };
    });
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
    state.stacks[Number(inp.dataset.stackName)].name = inp.value;
    renderAll(true);
  });

  // Remember which note lists are open ('toggle' does not bubble, so listen in the capture phase).
  colsEl.addEventListener('toggle', (e) => {
    const d = e.target;
    if (!d.matches || !d.matches('[data-notes]')) return;
    const idx = Number(d.dataset.notes);
    if (d.open) state.openNotes.add(idx); else state.openNotes.delete(idx);
  }, true);

  colsEl.addEventListener('change', (e) => {
    const yt = e.target.closest('[data-yt-switch]');
    if (yt) {
      state.stacks[Number(yt.dataset.ytSwitch)].includeYt = yt.checked;
      renderAll();
      return;
    }

    const menu = e.target.closest('[data-stack-menu]');
    if (menu) {
      const idx = Number(menu.dataset.stackMenu);
      const st = state.stacks[idx];
      const [act, arg] = menu.value.split(':');
      menu.value = '';
      if (act === 'preset') {
        const preset = presetById(arg);
        withUndo(`Stack ${st.id} now uses “${preset.short}”.`, () => {
          st.name = preset.short;
          st.slots = cloneSlots(preset.slots);
        });
      } else if (act === 'copy') {
        const to = state.stacks[Number(arg)];
        withUndo(`Stack ${st.id} copied to Stack ${to.id}.`, () => {
          to.name = st.name + ' (copy)';
          to.slots = cloneSlots(st.slots);
          to.includeYt = ytIncluded(st);
        });
      } else if (act === 'optimize') {
        withUndo(`Stack ${st.id} now uses the cheapest countries.`, () => {
          for (const slot of st.slots) {
            const best = findCheapestGlobal(slot.co, slot.tier, slot.cy);
            if (best) { slot.iso2 = best.i; slot.ch = best.ch; slot.cy = best.cy; }
          }
        });
      } else if (act === 'clear') {
        withUndo(`All plans removed from Stack ${st.id}.`, () => { st.slots = []; });
      }
      return;
    }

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
    }
    if (field === 'co' || field === 'tier') {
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
    const stIdx = Number(btn.dataset.stack);
    const slIdx = Number(btn.dataset.slot);
    const stack = state.stacks[stIdx];

    if (act === 'toggle-row') {
      const key = `${stIdx}:${slIdx}`;
      if (state.openRows.has(key)) state.openRows.delete(key); else state.openRows.add(key);
      renderAll();
    } else if (act === 'add-slot') {
      const present = new Set(stack.slots.map(s => s.co));
      const nextCo = ['Google', 'OpenAI', 'Anthropic'].find(c => !present.has(c)) || 'Anthropic';
      const best = findCheapestGlobal(nextCo, 'Pro', 'monthly');
      stack.slots.push({
        co: nextCo,
        tier: 'Pro',
        iso2: best ? best.i : 'BR',
        ch: best ? best.ch : 'web',
        cy: best ? best.cy : 'monthly',
        split: 1
      });
      state.openRows.add(`${stIdx}:${stack.slots.length - 1}`);
      renderAll();
    } else if (act === 'remove-slot') {
      const name = planName(stack.slots[slIdx].co, stack.slots[slIdx].tier);
      withUndo(`${name} removed from Stack ${stack.id}.`, () => { stack.slots.splice(slIdx, 1); });
    } else if (act === 'cheapest-slot') {
      const slot = stack.slots[slIdx];
      const best = findCheapestGlobal(slot.co, slot.tier, slot.cy);
      if (best) { slot.iso2 = best.i; slot.ch = best.ch; slot.cy = best.cy; }
      renderAll();
    } else if (act === 'use-alt-ch') {
      stack.slots[slIdx].ch = btn.dataset.ch;
      renderAll();
    } else if (act === 'fix-slot') {
      stack.slots[slIdx].ch = btn.dataset.ch;
      stack.slots[slIdx].cy = btn.dataset.cy;
      renderAll();
    }
  });

  document.getElementById('stackMatrixTable').addEventListener('click', (e) => {
    const btn = e.target.closest('[data-action="toggle-lists"]');
    if (!btn) return;
    state.showFullLists = !state.showFullLists;
    renderAll(true);
    const again = document.querySelector('#stackMatrixTable [data-action="toggle-lists"]');
    if (again) again.focus({ preventScroll: true });
  });

  renderAll();
  renderGlossary();
})();
"""
