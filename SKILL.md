---
name: grok-money-radar
description: Find real willingness-to-pay side-hustle & micro-product demands across X (via Grok free web), Reddit, and YouTube (via Free Social API), filter out seller ads / giant platforms / freebie hunters, and turn top complaints into a shippable digital product.
---

# Grok Money Radar Skill

## When to Use
Use this skill when the user wants to:
- Discover real paid user demands instead of generic AI side-hustle brainstorming;
- Mine Reddit & YouTube complaints/tutorials for high-intent micro-products (Excel/Notion templates, study packs, single-purpose micro-tools);
- Filter raw comments through the 3-cut fake-demand gate and compile a concrete Product Spec + downloadable `.xlsx` MVP.

## Workflow (5 Steps)
1. **Collect Real Pain Signals**:
   - **X (Twitter)**: Use `prompts/01_grok_pain_finder.md` in Grok free web (NEVER attach third-party scrapers to the user's X account; Free Social API has 0 free X endpoints).
   - **Reddit & YouTube**: Run `scripts/find_real_demand.py` with short 2-word queries (e.g., `notion template`, `adobe alternative`), `--seen-file seen.json`, and `--max-calls 12`. The script queries `/free/reddit/search` + `/free/youtube/search` + HackerNews, and falls back to TinyFish `/free/search` if social endpoints error during peak load.
2. **Apply 3-Cut Fake-Demand Filter (`prompts/02_filter_and_product_spec.md`)**:
   - Cut 1: Seller ads posing as buyer questions (`Would anyone buy...`, `DM me`, promo links).
   - Cut 2: Giant platforms impossible for 1 person to prototype in 1 week (e.g., live-TV sports rights, full Adobe CC).
   - Cut 3: Zero-budget freebie hunters (`100% free only`, `no paid tools`).
3. **Ship Real Deliverable (`prompts/03_generate_excel_product.md`)**:
   - Do not stop at text outlines — generate a real downloadable `.xlsx` / template / micro-tool fixing the exact top 3 complaints (see `examples/2027_ZeroError_Budget_Template.xlsx`).
   - Run 5-minute QA: verify dropdowns, live formulas, and zero `#VALUE! / #NAME? / #REF!` errors.
4. **Compliant 48-Hour First-Sale Validation**:
   - Start low-friction (e.g., Xianyu ¥9.9 early-bird for first 5 orders → ¥19.9; Xiaohongshu Personal Selling product cards — NEVER drop WeChat/external links in comments or DMs).
   - 48h gate: `>=10` saves/inquiries or `>=1` sale → iterate & raise price; `0` inquiries → stop loss (2 hours, ¥0 spent) and pick next pain point.
5. **Security & Honesty Guardrails**:
   - Read `MONID_API_KEY` from environment variables only; NEVER hardcode or echo API keys into files or logs.
   - Never fabricate sales screenshots or revenue figures.
