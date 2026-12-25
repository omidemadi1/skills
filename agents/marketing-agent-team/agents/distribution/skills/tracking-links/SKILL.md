---
name: tracking-links
description: Create a unique tracked link for each post, with UTM parameters and an optional promo code, so that clicks and purchases can be attributed to the post that produced them. Use this for every post with a sales CTA, before scheduling. Trigger on questions about tracking, attribution, UTM parameters, or where a click came from.
---

# Tracking Links

## Purpose

Without a per-post link, the Analyst can see views but cannot tell which video produced a trial or a purchase. Each post gets its own tracked link.

## Procedure

1. Read `purchase_url` or the trial/demo URL from the product brief.
2. Run the script:

   ```
   python3 agents/distribution/skills/tracking-links/scripts/tracking.py build \
     --base-url "<destination>" --network instagram --post-id 42 --campaign "<project-id>" [--promo-code CODE]
   ```

3. The script adds `utm_source`, `utm_medium`, `utm_campaign`, and `utm_content`, and returns the final URL. It rejects any non-https URL and any URL that already contains a UTM parameter.
4. Store the returned URL in `tracking_links` with the post ID and promo code.
5. Put only this URL in the post's CTA text and in any reply.

## Rules

- A promo code is created only if the product supports it and the brief lists it. Never invent a code.
- Use one promo code per post when codes are used at all, so sales can be attributed exactly.
- Do not shorten links with third-party shorteners. They hide the destination and can break attribution.
