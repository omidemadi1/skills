---
name: baseline-building
description: Compute each account's performance baseline from its recent posts, flag posts that greatly exceed it, and fall back to seed accounts while history is too short. Use this weekly, before evaluating any post, and whenever the "10x baseline" filter is needed. Trigger on questions about whether a post or account is performing above normal, or what counts as a viral result for this project.
---

# Baseline Building

## Purpose

A view count means little without a baseline. This skill computes a typical level for each account, so that "viral" has a measurable meaning for this project.

## Procedure

1. Collect the views of each account's recent posts from `metrics`, using the first pull for each post.
2. Run the script:

   ```
   python3 agents/analyst/skills/baseline-building/scripts/baseline.py compute \
     --input views.json --min-samples 5 --outlier-ratio 10
   ```

   The input is a JSON list of objects with `account` and `views`. The script returns each account's median, sample count, and reliability.
3. Store the results in `baselines`.
4. For a post, the outlier flag is set when its views are at least the outlier ratio times the account baseline, and the baseline is reliable.
5. While an account's baseline is not reliable, use its `seed_accounts` baseline from `market.yaml`. Record in the lesson that a seed baseline was used.

## Rules

- Use the median, not the mean. One viral post should not move the baseline.
- A baseline needs at least `min-samples` posts (default 5). Below that, it is marked unreliable.
- The outlier ratio default is 10 times the baseline, as set in the project. Change it only through the owner's configuration.
- Baselines are per account. Do not compare one account's post to another account's baseline.
