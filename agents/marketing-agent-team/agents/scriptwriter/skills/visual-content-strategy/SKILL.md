---
name: visual-content-strategy
description: Evidence-backed visual scriptwriting, short-form video hook engineering, Story-selling, DM pricing psychology, brand humanization, and full-funnel content strategy engine powered by 433 analyzed real-world frameworks (Reels, TikToks, Shorts, Stories, DM sales). Use this skill whenever the user asks to write or rewrite a Reel/TikTok/Short/Story script, craft stronger hooks (curiosity gaps, Near Miss, identity labeling, 3-tier escalation), plan a content calendar or funnel strategy, diagnose low views/watch-time/skip rates, handle DM pricing objections, humanize a "boring" niche brand, design viral comedy skits or challenges, or audit why a piece of content underperformed—even if they don't explicitly mention "framework" or "content strategy."
---

# Visual Content Strategy

A token-efficient, reference-backed scriptwriting and content-strategy router distilled from **433 analyzed creator breakdowns** (`149` from `mmahdi.mirzaei/analysis` + `284` from `ameliagonzamonte/analysis`), normalized into unified English with all real-world case studies, handles, metrics, multipliers, before/after examples, and visual-verbal sync rules preserved intact.

## Core Execution Rule: Zero-Bloat Progressive Disclosure

Never bulk-read directories or open `references/catalog.json` directly. Every reference `.md` file is capped strictly under **~3.6K tokens** (`<= 14 KB`, `<= 120 lines`) so a full workflow stays around **6K–12K tokens total**:

1. **Search First (~300–600 tokens):** Run [`scripts/lookup.py`](scripts/lookup.py) to shortlist **1–3 matching Framework IDs**:
   ```bash
   python3 agents/scriptwriter/skills/visual-content-strategy/scripts/lookup.py "<goal or keywords>" --limit 8
   ```
   *(If no terminal is available, open the single matching compact pillar index in [`references/indexes/overview.md`](references/indexes/overview.md) — each index is `~1.5–3.2K` tokens.)*
2. **Load Only the Selected Atomic Framework(s) (~2K tokens each):** Open ONLY the `references/frameworks/<pillar>/<ID>.md` files returned by `lookup.py` (max 1–3 per request). Each file contains the full `Core Technique`, `Real-World Case Study (Before vs. After)`, `Structural Blueprint`, `Replication Steps & Visual Sync Rules`, `Fill-in-the-Blank Template`, and `Quality Checklist`.
3. **Audit Against Anti-Patterns (~1K tokens):** Open [`references/anti-patterns/overview.md`](references/anti-patterns/overview.md) to verify your draft avoids the matching failure rule (`AP-01`–`AP-08`). Load a specific chunked `AP-0X_*.md` table only when you need verbatim losing quotes.

---

## Strategic Routing Matrix

Map `[User Goal + Format]` → `[Pillar Code + Compact Index]` (use `--pillar <code>` in `lookup.py`):

| User Goal / Problem | Pillar | Prefix | Compact Index | Focus |
| :--- | :--- | :--- | :--- | :--- |
| Niche discovery, comment-gap mining, category ownership, anti-copycat moats | `01a` | `IDP` | [`references/indexes/01a-ideation-positioning.md`](references/indexes/01a-ideation-positioning.md) | 35 frameworks |
| 5-day calendars, TOFU/MOFU/BOFU funnels, goal-to-format matrices, 7-11-4 | `01b` | `STR` | [`references/indexes/01b-strategy-matrices.md`](references/indexes/01b-strategy-matrices.md) | 31 frameworks |
| Watch-time diagnostics, Trial Reels, AI prompt chaining, 2K/ManyChat specs | `01c` | `OPS` | [`references/indexes/01c-analytics-ai-workflows.md`](references/indexes/01c-analytics-ai-workflows.md) | 23 frameworks |
| Curiosity gaps, Zeigarnik open loops, mystery wrappers, delayed payoff | `02a` | `HKC` | [`references/indexes/02a-hooks-curiosity-loops.md`](references/indexes/02a-hooks-curiosity-loops.md) | 36 frameworks |
| Near Miss, pattern interrupts, FOOH/CGI, Pope in the Pool, easter eggs | `02b` | `HKV` | [`references/indexes/02b-hooks-visual-adrenaline.md`](references/indexes/02b-hooks-visual-adrenaline.md) | 41 frameworks |
| 3-tier hook escalation ladder, borrowed interest, power adjectives, contrarian hooks | `02c` | `HKT` | [`references/indexes/02c-hooks-verbal-escalation.md`](references/indexes/02c-hooks-verbal-escalation.md) | 46 frameworks |
| Identity labeling, scenario/self-reference hooks, negative prohibitions, Velvet Box | `02d` | `HKI` | [`references/indexes/02d-hooks-identity-framing.md`](references/indexes/02d-hooks-identity-framing.md) | 39 frameworks |
| Personality-led expansion, Magnetic Persona, raw authority, archetypes | `03a` | `BRD` | [`references/indexes/03a-brand-persona-trust.md`](references/indexes/03a-brand-persona-trust.md) | 37 frameworks |
| Cult branding, naming your enemy, empathy/mirror neurons, NLP rapport | `03b` | `POL` | [`references/indexes/03b-polarization-community.md`](references/indexes/03b-polarization-community.md) | 38 frameworks |
| 4MAT, Promised Land, twist stories, personification, origin/packaging arcs | `04a` | `STY` | [`references/indexes/04a-storytelling-frameworks.md`](references/indexes/04a-storytelling-frameworks.md) | 28 frameworks |
| Precision/odd/tiered DM pricing, sandwich framing, loss aversion, scarcity, BYAF, Ninja CTAs | `04b` | `CNV` | [`references/indexes/04b-conversion-pricing-scripts.md`](references/indexes/04b-conversion-pricing-scripts.md) | 32 frameworks |
| Social proof flywheels, live-proof demos, authority bias, radical honesty | `04c` | `PRF` | [`references/indexes/04c-social-proof-authority.md`](references/indexes/04c-social-proof-authority.md) | 20 frameworks |
| "Types of People" skits, hyperbole, irony, self-challenges, SCAMPER, trendjacking | `05` | `COM` | [`references/indexes/05-viral-comedy-skits.md`](references/indexes/05-viral-comedy-skits.md) | 27 frameworks |
| Deduplicated map of 47 recurring framework clusters | — | — | [`references/indexes/variant-clusters.md`](references/indexes/variant-clusters.md) | 47 clusters |
| Audit a failing script / avoid universal traps (`AP-01`–`AP-08`) | — | `AP` | [`references/anti-patterns/overview.md`](references/anti-patterns/overview.md) | 433 losing cases |

## Quick `lookup.py` Recipes

```bash
# Keyword search (ranked by title + trigger + summary match)
python3 agents/scriptwriter/skills/visual-content-strategy/scripts/lookup.py "tiered pricing DM" --limit 5

# Browse one pillar or failure mode
python3 agents/scriptwriter/skills/visual-content-strategy/scripts/lookup.py --pillar 02b --limit 10
python3 agents/scriptwriter/skills/visual-content-strategy/scripts/lookup.py --ap AP-01 --limit 8

# Pull a specific ID or variant cluster
python3 agents/scriptwriter/skills/visual-content-strategy/scripts/lookup.py --id CNV-001
python3 agents/scriptwriter/skills/visual-content-strategy/scripts/lookup.py --cluster "3-Tier Hook Escalation Ladder"
```

---

## Global Output & Quality Gate

Format every script, Story sequence, DM reply, rewrite, or weekly plan using [`templates/script-output-schema.md`](templates/script-output-schema.md) and enforce:

1. **Cite Selected Framework ID(s):** Name the exact ID(s) loaded from `references/frameworks/` and why they fit the user's goal, audience, and format.
2. **Enforce Visual-Verbal Sync:** Every script block MUST specify all three synced tracks:
   - `[TIMING]` (exact second range or Story slide / DM bubble)
   - `[VISUAL / CAMERA / ON-SCREEN TEXT]` (framing, action, prop, edit/pacing, caption overlay)
   - `[AUDIO / SCRIPT]` (spoken dialogue, SFX, silence beat, or DM copy)
3. **Preserve Real-World Grounding:** Cite only real mechanics, handles, and metrics verified in the loaded framework file(s)—never invent numbers.
4. **Anti-Pattern Verification:** State which `AP-0X` failure mode from `references/anti-patterns/overview.md` was eliminated.
5. **Pre-Production Checklist:** Close with a concise checklist adapted from the loaded framework(s).

## Corpus & Size Standard

* **Corpus:** `433` frameworks (`149` `mmahdi.mirzaei` + `284` `ameliagonzamonte`), `100%` unified English (`0` Persian/Arabic remnants, `96/96` `@handles` preserved).
* **Reference Sizing Standard:** Every `.md` file in `references/` is strictly **<= 3.6K tokens** (`<= 14 KB`, `<= 120 lines`; average `~2.1K` tokens), matching single-read progressive disclosure limits (~96–98% fewer tokens loaded per request than monolithic pillar files).
