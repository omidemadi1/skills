---
name: compliance-check
description: Check a script, caption, or rendered video against platform rules, AI-disclosure requirements, pricing accuracy, privacy rules, and result-claim rules for a digital product. Use this at script review and at final render review, and whenever content may need a disclosure or may breach platform policy. Trigger on questions about whether content is allowed, labeled correctly, or safe to publish.
---

# Compliance Check

## Purpose

Catch problems that are not about facts but still stop a post from running or get the account restricted.

## Checks

1. **AI disclosure.** If `market.yaml` sets `ai_disclosure_required: true`, or the post contains generated people, voices, or scenes, the package must set `compliance.ai_disclosure: true`. The disclosure label is applied in the post settings by Distribution. Check that the flag is set.
2. **Price accuracy.** Every price in the script, caption, and CTA matches `product-brief.yaml`, including currency and billing model.
3. **Result claims.** Reject statements about income, guaranteed outcomes, or health and financial results unless the brief includes a verified source.
4. **Privacy in demos.** The captured or generated screen must not show real personal data, real emails, tokens, API keys, or a real customer's name. Use only the seeded test account.
5. **Misleading urgency.** Reject countdowns, "last chance", or stock warnings unless the offer is real and active.
6. **Platform policy.** If `market.yaml` lists a policy file for a platform, check against it. If no policy is listed, flag the post with a note asking the owner to add one, and continue with the rest of the checks.
7. **Music and assets.** Any music, font, or stock asset must have a license recorded in `references/assets.md`. Without a record, the asset is a fail.

## Output

```
check: ai_disclosure
result: fail
note: generated voiceover is present, but compliance.ai_disclosure is false.
```

## Rules

- A failed compliance check is always a fail, even when the rest of the review passes.
- Do not decide whether a law applies. Apply the written rules and create a task for the owner when a legal question is unclear.
