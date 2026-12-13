---
name: metrics-pull
description: Collect each post's performance at 72 hours (views, average watch time, shares, saves, follows, link clicks, trial starts, purchases, and refunds) from the platform and tracking data, and store it without inventing missing values. Use this for every post at its 72-hour mark, and whenever a post's metrics are needed. Trigger on questions about how a post performed.
---

# Metrics Pull

## Procedure

1. For each post at 72 hours, read `platform_post_id` and `network` from `posts`.
2. Pull platform metrics: views, average watch percentage, shares, saves, and follows.
3. Pull funnel metrics from the tracking data for the post's tracking link: link clicks, trial starts, purchases, and refunds.
4. Store one `metrics` row for the post. Each value is either a number or NULL. Use NULL for anything the source did not return.
5. If a source returns an error, retry once after a short delay. If it still fails, store the values you have, leave the rest NULL, and create a task.

## Rules

- Do not estimate, extrapolate, or fill in a missing value.
- Record the time the pull ran. Later pulls are new rows, not overwrites.
- Purchases and refunds are counted from the tracking link's data. A purchase with no tracking link is recorded as unattributed, in a separate note on the post.
- Watch time is a percentage of the video, not a number of seconds, so posts of different lengths can be compared.
