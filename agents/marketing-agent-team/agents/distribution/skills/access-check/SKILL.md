---
name: access-check
description: Confirm that a post's call-to-action destination works, shows the correct price and offer, and that the demo or trial is available, before the post goes live. Use this before every scheduled post and whenever a link, price, or trial may have changed. Trigger on questions about whether a link works or whether an offer is still valid.
---

# Access Check

## Purpose

A post that sends viewers to a broken page or a wrong price damages trust and wastes the attention the video earned. This check runs before scheduling and again just before publishing.

## Procedure

1. Read the CTA destination from the package: `trial`, `demo`, `waitlist`, `purchase`, or `comment_keyword`.
2. Fetch the destination URL from `config/product-brief.yaml` (`waitlist.url` for `waitlist`, `purchase_url` for `purchase`). The check passes when:
   - the response is a success status (2xx), without redirects to an unknown domain
   - for `trial`/`demo`/`purchase`, the price or trial text on the page matches the product brief
   - for `waitlist`, the signup form renders and matches the pre-launch offer in the brief
   - for `demo`, the test account can sign in and the demo flow starts
3. For `comment_keyword`, check that the keyword is not already used by another active post.
4. Record the result in the store with the time of the check.

## Failure handling

- If the destination fails, remove the CTA from the post, use a neutral call to action (for example, "follow for the next part"), and create a task with the broken URL and the error.
- If the price on the page differs from the brief, do not publish a sales CTA. Create a task so the owner updates either the page or the brief.
- If a check cannot run because the network is unreachable, retry once after a short delay. If it still fails, do not publish a sales CTA until a check passes.

## Rules

- Never follow a link that is not listed in the product brief.
- Never log in with real customer credentials. Only the seeded test account is allowed.
