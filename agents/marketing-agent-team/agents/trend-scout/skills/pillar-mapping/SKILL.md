---
name: pillar-mapping
description: Match a candidate trend to one of the project's content pillars, or reject it. Use this for every candidate trend before it becomes an idea, so that the content stays on-brand and does not chase every trend. Trigger on any question about whether a topic fits the brand or the content map.
---

# Pillar Mapping

## Purpose

Keep content on-brand. A trend earns a slot only when it fits one of the pillars in `config/pillars.yaml`.

## Procedure

1. For each candidate, compare its topic with every pillar's `description` and `example_topics`.
2. If a pillar matches, return its `id`. Also return the matching reason in one line.
3. If no pillar matches directly, try one reframe: find a way to connect the trend to a pillar's description without forcing it. Distinguish between **endorsing** an off-brand trend (reject) and **inverting it into a counter-angle** that directly serves a pillar (reframe = yes — for example, countering a "buy 9 staples under $100" shopping list with a "build it from what you already own first" take). Keep the reframe only if you can state the connection in one sentence that a reader would accept and that does not violate brand positioning.
4. If the reframe does not work, reject the candidate and record the reason.
5. Check `excluded_topics`. A candidate that matches an excluded topic is rejected, even if it matches a pillar or could be counter-framed.

## Rules

- Each candidate gets one pillar, or none.
- Never create a new pillar. If several candidates have no pillar, report that to the Analyst through a lesson so the owner can review the Content Map through a task.
- Pillar matching is done on meaning, not on exact words. Pillar names and topics are written in English, and candidates are in the market language, so translate the candidate in your head before comparing.

## Output

```
candidate: <topic>
pillar_id: <id or none>
reframed: <yes or no>
reason: <one line>
```
