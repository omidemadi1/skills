---
name: dedup-check
description: Check whether a proposed idea repeats something already in the content store, in any language. Use this before writing any brief, so that the project does not publish the same topic, hook, or thesis twice. Trigger whenever a new idea, hook, or thesis is about to be saved.
---

# Duplicate Check

## Purpose

Prevent duplicate content. The check compares the candidate thesis, topic, and hook with every stored idea, including rejected and published items. Rejected ideas count, because the project should not regenerate something the owner has already turned down.

## Procedure

1. Build the candidate text: `thesis + " " + hook`.
2. Load the text of all ideas and their hooks from the store.
3. Run the script:

   ```
   python3 agents/trend-scout/skills/dedup-check/scripts/dedup.py check \
     --threshold <market.dedup_threshold> \
     --candidate "<candidate text>" \
     --db <project store path>
   ```

4. If the output lists any match at or above the threshold, the idea is a duplicate. Drop the candidate and move to the next one.
5. If there is no match, the idea passes.

## How the comparison works

The script normalizes Unicode, lowercases text, and splits it into word tokens. For CJK text, which has no spaces, it uses character bigrams. It then compares token sets with Jaccard similarity. The method does not depend on any language's grammar, so it works the same way in every language.

## Limits

- The check is lexical. Two ideas that describe the same concept with completely different words may pass. When you suspect this, compare the theses directly and reject the weaker one.
- Very short candidates score unreliably. If the candidate has fewer than four tokens, add more detail to the thesis before checking.
