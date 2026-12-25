---
name: lesson-writing
description: Write a short, evidence-based lesson for each published post, covering what was observed, what it may mean, and one action for the next run, and store it so the Trend Scout and Scriptwriter can use it. Use this after metrics and baselines are computed for a post, and in the weekly review. Trigger on questions about what worked, what to change next, or what the results mean.
---

# Lesson Writing

## Purpose

Turn numbers into a rule the next run can act on. The lesson is short and specific, so that agents can read it quickly.

## Format

Write each lesson in this structure, in English, under 120 words:

```
post: <post id>, <network>, <content type>, <route>
result: <views as ratio to baseline>, <watch percent>, <funnel result>
observed: <one sentence, what happened>
may_mean: <one sentence, a careful interpretation with its limit>
next_action: <one concrete change for the next run>
baseline_source: <account or seed>
```

## Procedure

1. Read the post's metrics, baseline, and technique.
2. Write what happened, without interpretation.
3. Write what it may mean. Name the limit: one post, a seed baseline, unattributed purchases, or a short window.
4. Choose one next action. It must be something the Scriptwriter, Trend Scout, or Distribution agent can do. Examples: "try the open-loop hook with a demo shot in the first beat", "avoid the price in the first three seconds for this pillar".
5. Save the lesson to `lessons`, linked to the post.

## Rules

- Never write a lesson that claims a cause from one post.
- Never write a lesson that tells an agent to break a rule in the scenario or claims library.
- A lesson with no measurable result is still written. Record that the result was missing.
- Lessons older than 90 days are kept, but the Trend Scout reads only the most recent 20.
