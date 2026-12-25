---
name: trend-scan
description: Find candidate trends for a short-form video project in the market language, using only approved trend sources listed in market.yaml. Use this whenever the Trend Scout needs candidate topics for open cadence slots, even if the user only asks for "what's trending" in general.
---

# Trend Scan

## When to use

Run this skill for the earliest open slot each time the Trend Scout starts a run. It returns a short list of candidate trends. It does not choose among them.

## Inputs

- `keywords` and `trend_sources` from `config/market.yaml`
- The open slot (network, format)
- Pillar names from `config/pillars.yaml`, used only to rank candidates

## Procedure

1. Read `trend_sources`. Use only sources listed there. If the list is empty, stop and create a configuration task. Do not search the open web for "viral videos" as a substitute.
2. Build 3 to 5 queries. Each query combines one market keyword with one pillar name or format. Write the queries in the market language.
3. Run each query against each approved source. For keyless free sources, use `scripts/fetch_trends.py` (stdlib-only, with `--cache-dir` for daily caching and built-in backoff + jitter on `429`/`5xx`).
4. For each result, record: topic in one line, source name, date, the format it used (short video, carousel, text), and a link.
5. Remove duplicates by topic. Keep at most 20 candidates. Sort by recency first, then by how many sources report the trend.
6. Return the list. Do not score candidates for virality. Use the scores only to sort.

## Handling blocked, rate-limited, or visual-only sources

When a configured source returns an error (such as `40101`, `403`, `429`, or `202`), or when a target platform has no free public trend API (Instagram, TikTok, Pinterest):

1. Do not bypass anti-bot challenges, scrape restricted endpoints, or fall back to unapproved sources.
2. Consult `references/free-sources.md` for live-tested free replacements, source-specific fixes (for example, Google News RSS with `when:14d` for niche topics, Tavily/Exa free tiers or self-hosted SearXNG instead of `ddgs`, and Mastodon/HN instead of Reddit), and notes on blocked endpoints (including Bluesky `searchPosts` returning `403` unauthenticated).
3. For visual/audio platforms with no free API (Instagram, TikTok, Pinterest), raise a weekly task using `shared/templates/task.md` asking for a brief manual shortlist of public trend topics and URLs (see the template snippet in `references/free-sources.md`).
4. If no working approved source remains, create a task naming the exact source change needed.

## Limits

- Recency matters. Discard any candidate older than 14 days unless it is evergreen (a recurring question or habit that people search for every week).
- Do not copy captions, scripts, or hooks from other creators. Record the topic and the format only.
- Platform terms may prohibit scraping. If a source requires a scraper, use it only when `market.yaml` lists it under `trend_sources` with `terms_checked: true`. Otherwise create a task.
- Do not request, store, or pass personal browser session cookies into automated runs. When human-only access is needed, request a manual shortlist of public topic links via a task instead (see `references/free-sources.md`).

## Output

A list in this form:

```
- topic: <one line, in the market language>
  source: <name>
  date: <YYYY-MM-DD>
  format_seen: <short video | carousel | text>
  link: <url>
```
