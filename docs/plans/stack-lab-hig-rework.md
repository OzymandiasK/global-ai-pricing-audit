# Plan: Rework the Stack & Combo Lab with Apple design principles

Date: 2026-12-14. Status: done (Decision 14 in `docs/decision_log.md`).

## Goal

Make the Stack & Combo Lab tab less noisy. Follow the Apple Human Interface Guidelines design principles (https://developer.apple.com/design/human-interface-guidelines/design-principles).

## Problem (measured on 2026-12-14, 1440 px wide)

- The tab is about 5,100 px tall.
- It shows 84 coloured badges and 19 alert boxes.
- The same data shows in 3 places: stack cards, 2 SVG charts and a 20-row matrix.
- Presets use a global "Apply preset to" mode.
- Clear, Clone and Optimize have no undo.

## Principles used

- Simplicity: show only what is necessary, use concise labels, and give the monthly cost the top position.
- Agency: no modes, and an Undo for each bulk or destructive action.
- Familiarity: native controls (switches, menus, disclosure), and the same style for the same meaning.
- Flexibility: keep the open or closed state of panels after each change. Keep keyboard access and dark mode.
- Delight: no decoration that does not carry data.

## New layout (top to bottom)

1. Toolbar: global switches (YouTube in all stacks, ChatGPT Go, differences vs A, Stack C) and Reset. Put assumptions in a closed disclosure.
2. Stack cards:
   - Header: letter, name and one menu (load preset, copy to, cheapest countries, remove all).
   - Large monthly cost per user, the difference vs A and a one-line breakdown.
   - Compact plan rows. Click a row to edit it.
   - YouTube Family switch for the stack.
   - Notes (warnings and benefits) in a closed disclosure.
3. Comparison card: one simple cost bar chart and a grouped table (Cost, Credits, Included, Coding, Billing). Long lists go in a "Show full lists" section, closed by default.
4. Glossary in a closed disclosure.

## Keep

- All calculation logic in `computeStackMetrics`.
- All data, presets and the per-stack YouTube setting.

## Remove

- Curated preset chips and the "Apply preset to" mode (replaced by the per-stack menu).
- The 4-box KPI strip, coding pills, slot perk tags and the 2 SVG charts. Their data stays in the comparison table.

## Verification

- Rebuild with `python3 scripts/build_dashboard.py`.
- Test every action in the browser, in light and dark mode, with no console errors.
- Measure the new tab height and badge count.
