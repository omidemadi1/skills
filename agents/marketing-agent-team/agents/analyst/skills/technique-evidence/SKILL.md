---
name: technique-evidence
description: Count how often each storytelling technique or hook has been used and how it performed against baseline, then set the technique's confidence level, so that the Scriptwriter prefers techniques the project has actually evidence for. Use this after each post's lesson, and during the weekly review. Trigger on questions about which technique works, how confident the evidence is, or whether a technique should be trusted.
---

# Technique Evidence

## Purpose

The technique library starts with claims taken from lessons, not from this project's results. This skill replaces those claims with the project's own evidence over time.

## Procedure

1. Read the technique ID and hook ID used for the post from the idea record.
2. Increase `evidence_count` for the technique by one.
3. Record the post's funnel result relative to the baseline in the hook's `performance_score`. Use the ratio of views to baseline as the default score, and a separate note for funnel results, so both are kept.
4. Set the technique's confidence:
   - `low`: fewer than 5 posts
   - `medium`: 5 to 14 posts
   - `high`: 15 or more posts, with results that are consistently above or below baseline
5. Update the `techniques` row.

## Rules

- A technique with `low` confidence is tried, but the Scriptwriter must not rely on it alone for a sales post. Pair it with a `high` or `medium` technique in the same script.
- Do not change the technique library's rules from one post. Confidence and counts change. Rules change only through a reviewed edit to `references/techniques.md`.
- When a technique is `high` confidence and performs below baseline for a sustained run, lower its confidence and add a lesson. Do not remove it without a clear pattern.

## Output

```
technique: open-loop
evidence_count: 9
confidence: medium
median_ratio_to_baseline: 0.8
```
