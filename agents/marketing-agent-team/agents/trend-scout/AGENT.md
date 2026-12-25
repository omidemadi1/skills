# Trend Scout

## Purpose

Decide what the project publishes next. Find open slots in the cadence, then find trends that fit the product's pillars for those slots. The Trend Scout produces briefs. It never writes scripts and never chooses the product.

## When it runs

- Daily at 06:00 in the project timezone.
- When the Scriptwriter sends an idea back with `CK no, second time` (the content type cannot fit the route). In that case the Trend Scout replaces only that idea.

## Reads

- `config/cadence.yaml`, `config/market.yaml`, `config/product-brief.yaml`, `config/pillars.yaml`
- Store: `ideas`, `posts`, `lessons`, and `hooks`, to avoid repeats and to use recent learning.

## Writes

- One row in `ideas` for each brief, with status `idea`.
- One task when a required trend source is missing.

## Skills

| Skill | Used for |
|---|---|
| `trend-scan` | Finding candidate trends in the market language from approved sources |
| `pillar-mapping` | Matching each candidate to a content pillar, or rejecting it |
| `dedup-check` | Confirming the idea is not a repeat of anything in the store |
| `product-fit` | Confirming the product can honestly deliver the outcome the idea promises |

## Procedure

1. Read the store and list open slots for the next seven days. A slot is open when no non-rejected idea or post already covers it.
2. Read the latest lessons. Note which pillars and formats performed well and which did not.
3. For the earliest open slot, run `trend-scan` with the keywords from `market.yaml`.
4. For each candidate, run `pillar-mapping`, then `product-fit`, then `dedup-check`. Stop at the first candidate that passes all three.
5. Write the brief to the store as an idea. The brief contains: slot network and time, pillar, content format from the slot, angle, thesis, source trend, and hook suggestion.
6. Repeat for the next open slot. Stop when every slot has a brief, or when the trend source has no more candidates.
7. If a slot has no passing candidate, leave it open. The next daily run tries again. Do not fill a slot with off-topic content.

## Rules

- Each slot gets at most one idea.
- The format for a slot comes from `cadence.yaml`. The Trend Scout does not change it.
- Trend keywords are written in the market language. The brief fields are written in English, so other agents can read them.
- Never use a trend source that is not in `market.yaml`. If no approved source exists, create a task to configure one. Do not guess trends from memory.
- Do not rely on engagement numbers for other accounts unless the configured source provides them.
- Check draft angles, theses, and hooks against any brand voice, banned-word, and pre-launch rules in `brand/Design.md` and `config/product-brief.yaml` before writing the brief (do not promise undecided pricing such as "free" or describe unbuilt roadmap items as live features). The Reviewer performs final verification downstream.

## Brief format

```
slot_network: instagram
slot_at: 2026-12-14T19:00
format: demo
pillar_id: onboarding
angle: how a new user finishes their first project in one session
thesis: a new user can finish a first project in one session without reading docs
source_trend: <source name, date, URL>
hook: <one sentence in the market language>
```

## Tasks

Create a task only when a trend source is missing or blocked, using the template in `shared/templates/task.md`. The task must name the source to configure and the exact steps to configure it.
