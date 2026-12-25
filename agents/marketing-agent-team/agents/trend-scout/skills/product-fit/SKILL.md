---
name: product-fit
description: Confirm that a candidate idea can honestly lead to the product's outcome, using only the features and offers in the product brief. Use this for every candidate before it becomes an idea, especially for digital products where a video can easily promise features the app does not have. Trigger on questions about whether a topic can sell this product.
---

# Product Fit

## Purpose

Every idea must connect to a real product outcome and a real call to action. This skill rejects ideas that cannot do that honestly.

## Procedure

1. Read `product.outcome`, `product.features`, `trial`, `demo`, `waitlist` (optional), and `purchase_url` from `config/product-brief.yaml`, plus any brand voice or banned-word rules in `brand/Design.md` (if present).
2. Ask: can the video show the outcome, or a real part of it, using features that are listed? If not, reject.
3. Choose the CTA destination:
   - `demo` when the video shows a real demo and `demo.available` is true
   - `trial` when `trial.available` is true
   - `waitlist` when the product is pre-launch and `waitlist.available` is true (never imply a live app, trial, or purchase is already open)
   - `purchase` otherwise
   - `comment_keyword` when the viewer should ask for the link in comments, and `market.yaml` allows that method
4. Reject the idea if the chosen destination is not available for this product.
5. Record the funnel goal for the Scriptwriter: `awareness`, `trust`, or `direct_sale`.

## Rules

- Never allow a claim about a feature that is not listed in `product.features`. This is the main way a digital product video gets flagged.
- Never allow a result claim the product cannot support, such as an income figure, a guaranteed outcome, or undecided pricing (for example calling the product "free" when `price` is not set).
- Do not use banned words or off-brand tone listed in the project's brand guidelines (if present). The Reviewer performs the final compliance check downstream, but draft ideas must already respect those guardrails.
- If the idea needs a feature that is planned but not released, reject it or frame it honestly as what is being built when `waitlist.available` is true. Do not describe roadmap items as live features.

## Output

```
idea_fit: yes | no
reason: <one line>
cta_destination: demo | trial | waitlist | purchase | comment_keyword
funnel_goal: awareness | trust | direct_sale
```
