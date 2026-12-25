---
name: market-language
description: Write all audience-facing text (voiceover, on-screen text, captions, and CTAs) natively in the project's market language and text direction, using market.yaml. Use this for every piece of audience-facing text, in any language, including right-to-left languages. Trigger whenever writing for an audience in a language other than the agent's default.
---

# Market Language

## Purpose

The pipeline must work in any language. This skill makes the market language a setting, not an assumption. Read the language and direction from `config/market.yaml` every time. Do not infer them from the idea or from the examples in this document.

## Procedure

1. Read `language`, `direction`, and `currency` from `market.yaml`.
2. Write each line natively. Do not translate an English draft word by word. Rewrite the idea in the market language, using idioms and sentence rhythm that are common there.
3. Keep brand names, product names, and feature names exactly as written in the product brief. Do not translate them unless the brief gives a localized name.
4. Write numbers and currency in the format the market uses. Use the `currency` code from the brief, and apply the local number style.
5. Set the direction. For `rtl`, mark the text direction in the package. Keep English brand names and numbers in their own direction spans when they appear inside RTL text.
6. Check the cultural fit: idioms, humour, references, and any religious or historical allusions. If a reference is unclear or sensitive for the market, replace it with a neutral one.
7. Keep on-screen text short enough to read in the time the shot allows. A rule of thumb: no more than one short line per second.

## Rules

- Never assume English as the default.
- Never mix two languages in one line unless the market does so naturally, and then only for brand names.
- Captions and hashtags follow the market's conventions, not the source language's.
- The claims list in the package stays in English, so the Reviewer can check it against `references/claims.md`.

## Notes for the video producer

The text direction and font affect layout. Put the direction in `meta.direction` so the Video Producer can set the subtitle and overlay layout correctly.
