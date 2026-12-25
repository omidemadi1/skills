---
name: claim-verification
description: Verify every factual claim, feature, price, and result statement in a Production Package against the verified claims list and the product brief, and remove any claim that cannot be verified. Use this at script review, before any video is produced, and whenever a script or caption states a fact about the product. Trigger on questions about whether a statement is accurate.
---

# Claim Verification

## Purpose

Stop false or unverified product claims before they cost production time or reach the audience.

## Procedure

1. List every claim in the package. Include claims in the voiceover, on-screen text, caption, and CTA. Use the package's `claims` field as the starting point, then scan all text for claims the list may have missed. Typical misses are numbers, comparisons ("faster than"), time ("in one minute"), and absolute words ("always", "never", "only").
2. For each claim, look for a match:
   - in `references/claims.md`, by meaning, not by exact words
   - in `product-brief.yaml`, in `features`, `outcome`, `price`, or `refund_policy`
3. Give each claim one verdict:
   - `verified`: matches a listed source
   - `unverified`: no source found
   - `contradicted`: a source says otherwise
4. For `unverified` and `contradicted` claims, return a note with the claim ID and the shot IDs where it appears.
5. Count the claim as failed when any claim is `contradicted`, or when an `unverified` claim is in the voiceover or on-screen text.

## Rules

- A paraphrase that keeps the same meaning counts as verified. A stronger version does not. "Fast" is not verified by "under 2 seconds" unless the measurement exists.
- Comparisons with competitors are unverified unless the brief includes the comparison.
- Result claims (income, time saved, success rate) are unverified unless the brief includes a measured source.
- Check that the price, currency, and refund terms match the brief exactly.

## Output

```
claim_id: c3
verdict: unverified
shots: s2, s4
note: "saves 40 percent of setup time" has no source. Remove the claim or give the measurement.
```
