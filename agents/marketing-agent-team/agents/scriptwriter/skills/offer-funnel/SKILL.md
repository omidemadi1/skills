---
name: offer-funnel
description: Set the funnel goal, the call to action, and the tracked destination for a post, so each video moves viewers toward a sale of a digital product. Use this for every script, and whenever a CTA, trial, demo link, purchase link, or comment keyword is chosen. Trigger on questions about how a video should lead to a purchase.
---

# Offer Funnel

## Purpose

Every post exists to move viewers toward a sale. This skill makes the path explicit: which step the post targets, which step the CTA leads to, and how the click is tracked.

## The funnel for a digital product

```
view -> interest (watch, save, share) -> action (click demo or trial) -> purchase -> activation
```

Each post targets one step:

| Funnel goal | Target | CTA destination |
|---|---|---|
| `awareness` | Views and follows | `demo`, `waitlist`, or a soft follow prompt |
| `trust` | Saves, shares, and comments | `demo` or `waitlist` |
| `direct_sale` | Trial starts, waitlist signups, and purchases | `trial`, `waitlist`, or `purchase` |

## Procedure

1. Read the funnel goal from `route-selection` or `product-fit`. If it is missing, use `trust`.
2. Read the CTA destination from `product-fit`. Confirm it is available in `product-brief.yaml`.
3. Write one CTA sentence in the market language. Keep it short, and state the next step, not the benefit.
4. Mark the CTA as tracked. The Distribution agent creates the tracking link after the package is approved.
5. If the destination is `comment_keyword`, write the keyword and the reply the Distribution agent will send. The keyword must be unique to the post.

## Rules

- One CTA per post.
- Never send traffic to a link that is not in the product brief.
- Never state a discount, price, or limited offer unless the product brief lists it and it is currently active.
- The `waitlist` CTA is allowed only when `waitlist.available` is true and `waitlist.url` is set.
- The `purchase` CTA is allowed only when `purchase_url` is set and the product has been tested for purchase.
- For `direct_sale`, the first CTA should be the trial or demo when one exists. A purchase CTA with no earlier step usually converts poorly for software.

## Output

```
funnel_goal: awareness | trust | direct_sale
cta:
  text: <market language>
  destination: trial | demo | waitlist | purchase | comment_keyword
  tracked: true
  keyword: <only for comment_keyword>
```
