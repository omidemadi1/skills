# Pipeline Flow (v1)

This document defines the order of work, the retry limits, and when an agent may create a task for you. Every agent follows these rules.

## Principles

1. No approval gates. Agents move work forward on their own. Review is a check that passes or fails, not a request for your approval.
2. Tasks are the only way you are involved. A task is created only when a blocker needs something only you can provide. Each task states the exact action, the reason, the materials, the deadline, and where to return the result. See `shared/templates/task.md`.
3. Bounded retries. Each gate allows two retries. After that, the agent tries one alternative technique or route. If the item still fails, the agent either drops the idea or creates a task, depending on whether the blocker needs your input.
4. One product per project. Every record in the store belongs to the project's single product.
5. Language comes from configuration. Agents read `market.yaml` for the content language and text direction. No agent assumes a language.

## Daily cycle (06:00, project timezone)

1. **Trend Scout** reads the cadence and the store, lists open slots for the next seven days, and writes one idea per open slot.
2. **Scriptwriter** takes each idea, chooses the content type and route, and writes a Production Package. If the route needs a real person or real footage, the Scriptwriter creates a task and continues writing with that scene marked as pending.
3. **Reviewer, gate 1 (script):** verifies claims against `references/claims.md` and product facts, and checks compliance. On failure, the Scriptwriter revises. On a second failure, the Scriptwriter tries one alternative. If it still fails, the idea is marked `rejected`.
4. **Video Producer** creates keyframes for each shot.
5. **Reviewer, gate 2a (keyframes):** checks keyframes before any video generation, to avoid spending on clips that will fail.
6. **Video Producer** generates clips, adds voice and subtitles, assembles the video, and renders it. The idea status becomes `rendered`.
7. **Reviewer, gate 2b (final render):** checks the full video. On failure, the Video Producer regenerates only the failing segments.
8. **Distribution** runs the access check, creates tracking links, adapts the post for each network, and schedules it in its cadence slot. The status becomes `scheduled`, then `published` at the slot time.
9. **Analyst** runs at published time plus 72 hours. It pulls metrics, writes a lesson, and updates baselines, hooks, and technique evidence. The status becomes `analyzed`.

## When a task is created

Create a task only when all of these are true:

- The blocker cannot be solved by an agent with the tools it has.
- The fix requires something only you can supply: footage, an account login, a product fact, a platform decision, or a payment or refund action.
- The retry and alternative steps have been used.

Tasks are stored in the `tasks` table. The task includes the agent that raised it, the exact action, the reason, the materials you need to provide, the deadline, and the return path.

## Retry and escalation summary

| Situation | Action |
|---|---|
| Gate fails, first and second time | Revise the same item |
| Gate fails after two retries | Try one alternative technique or route |
| Alternative also fails | Drop the idea, or create a task if the blocker needs your input |
| Tool or API error | Retry once with backoff, then record the error and try the alternative source |
| Data source missing (for example, no trend source configured) | Create a task to configure it. Do not guess data. |

## Cold start

Until enough posts exist, the Analyst uses seed accounts from `market.yaml` as the baseline. Trend Scout uses absolute thresholds until the baseline is reliable. Each technique is marked low confidence until it has enough samples. See `technique-evidence`.
