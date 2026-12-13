---
name: scheduling
description: Schedule a finished post into its cadence slot, publish it at the slot time through the configured scheduler or native API, retry a failed publish once, and record the platform post ID. Use this for every post after it has passed review and access checks. Trigger on questions about when to post, scheduling, publishing, or why a post did not go live.
---

# Scheduling

## Procedure

1. Read the slot for the post's network from `config/cadence.yaml`. Convert the slot time to UTC using `market.yaml` timezone.
2. Find the next free slot on or after the earliest allowed date. A slot is free when no other post is scheduled for it.
3. Schedule the post through the provider set in `SCHEDULER_PROVIDER` in `config/.env`. Pass the caption, the tracked CTA, the video file, the cover, and the AI-disclosure flag.
4. Store the scheduled time and the provider's job ID in `posts`. Set the idea status to `scheduled`.
5. At the slot time, confirm the post is live. Store the platform post ID and set the idea status to `published`.

## Failure handling

- If scheduling fails, retry once after a short delay.
- If the second attempt fails, create a task with the provider error, unless the error is a rate limit. For a rate limit, move the post to the next free slot and log the change.
- If a publish fails at the slot, retry once within five minutes. If it still fails, create a task.

## Rules

- Never schedule two posts for the same slot on the same network.
- Never publish a post whose access check is not passed for its CTA.
- Keep the scheduler's time in the project timezone in the store, so the Analyst can measure +72 hours from the right moment.
- Do not hold a post back for a manual check. Review has already happened at gate 2b.
