# Free Trend Sources & Access Errors

Reference for configuring `trend_sources` in `config/market.yaml` without paid APIs, and for handling common blocks or rate limits during `trend-scan`.

For keyless sources, use the bundled stdlib-only fetcher at `scripts/fetch_trends.py` (supports daily caching via `--cache-dir`, 14-day filtering, deduplication, and backoff on `429`/`5xx`).

## Recommended free sources

The Trend Scout runs once daily with 3–5 queries, so free tiers and lightweight public feeds cover the workload without scraping restricted endpoints.

| Source | Type | Cost / Auth | Live test status | Best for | Notes |
|---|---|---|---|---|---|
| **Google News RSS** | `https://news.google.com/rss/search?q=<QUERY>&hl=<LANG>&gl=<CC>&ceid=<CC>:<LANG>` | Free, no key | **200 OK** (verified) | Keyword-filtered niche topics across languages/regions | Add `when:14d` to queries; strongest signal in testing for niche products. Note Google's RSS terms are intended for personal/reader use. |
| **Google Trends Trending RSS** | `https://trends.google.com/trending/rss?geo=<CC>` | Free, no key | **200 OK** (verified) | Broad daily rising search topics by country | Cache daily output locally. Often noisy (celebrities/sports) for niche products. |
| **Google Trends BigQuery** | `bigquery-public-data.google_trends` | Free within BigQuery's 1 TiB/month query tier | Untested (requires GCP) | Official historical & international rising terms | Filter by `refresh_date` to keep scans tiny; ~1 day behind real time. |
| **Hacker News Algolia API** | `https://hn.algolia.com/api/v1/search_by_date?query=<QUERY>&tags=story` (or `tags=front_page`) | Free, no key | **200 OK** (verified) | Tech/startup discussions & indie competitor watch | Skews English and tech-focused. |
| **Mastodon public trends** | `https://<instance>/api/v1/trends/tags` or `.../trends/links` | Free, no key | **200 OK** (verified) | Public trending hashtags and articles per instance | Scoped to each instance (e.g. `mastodon.social`); broad/noisy for niche topics. |
| **Mastodon hashtag timelines** | `https://<instance>/api/v1/timelines/tag/<tag>?limit=5` | Free, no key | **200 OK** (verified) | Niche community hashtags (e.g. `capsulewardrobe`) | Better signal than global trends when an active community hashtag exists. |
| **YouTube Data API v3** | `videos.list` (`chart=mostPopular&regionCode=<CC>`) | Free daily quota, API key | Untested (requires key) | Short-form/video trends proxy | Good automated replacement when TikTok endpoints are unavailable. |
| **Tavily AI API** | Search API (Researcher plan) | 1,000 free credits/month, no card | Untested (requires key) | General web/keyword discovery (replaces `ddgs`) | 3–5 queries/day (~90–150/month) fits well inside the free tier. |
| **Exa AI API** | Search API (Starter plan) | Free monthly starter credits, no card to start | Untested (requires key) | Semantic keyword discovery (replaces `ddgs`) | Good alternative or fallback to Tavily. |
| **Self-hosted SearXNG** | Local JSON metasearch (Docker) | 100% free, open source | Untested (requires Docker) | Zero-quota web search | Upstream engines can still rate-limit your egress IP if polled heavily. |
| **Visual platforms (manual)** | Weekly human shortlist via `shared/templates/task.md` | Free, no API | Manual workflow | Instagram, TikTok Creative Center, Pinterest trends | Covers visual/audio trends that free APIs cannot reach. |

*(Note: Brave Search API offers $5/month in free credits ≈ 1,000 requests, but requires a credit card on file.)*

## Troubleshooting common errors

| Source | Error | Cause | Free fix |
|---|---|---|---|
| **TikTok Creative Center** | `40101` (No Permission) | Internal endpoint requires authorized app scopes / linked Business Center session. | If you have a Business Center/advertiser account, authorize the app and refresh scopes. Otherwise, do not hit the internal endpoint—use **YouTube Data API v3** automatically and raise a weekly manual task from the public web UI. |
| **Reddit** | `403` (Forbidden) across `www`/`old`/`api`/`oauth` | Unauthenticated `.json` and public RSS feeds are shut down; datacenter IPs and non-approved API clients are blocked. | Drop Reddit as an automated free source. Replace it with **Hacker News**, **Mastodon** hashtag timelines, or a manual review task. |
| **Bluesky `searchPosts`** | `403` (Forbidden) unauthenticated | Live test confirmed `public.api.bsky.app/xrpc/app.bsky.feed.searchPosts` rejects unauthenticated requests with HTTP `403`. | Do not rely on unauthenticated Bluesky search. Use **Google News RSS**, **Mastodon**, or **Hacker News** unless authenticated access is explicitly configured. |
| **Google Trends** | `429` (Too Many Requests) | `pytrends` is archived and Google heavily rate-limits explore-page scraping from shared/datacenter IPs. | Switch to **Google Trends Trending RSS** with daily caching (`scripts/fetch_trends.py`), or **BigQuery `bigquery-public-data.google_trends`**. |
| **DuckDuckGo (`ddgs`)** | `202` (Accepted / Anti-bot challenge) | Soft-block on automated scraping; DuckDuckGo has no free full web-search API. | Ensure you use the renamed `ddgs` package (not deprecated `duckduckgo_search`), add backoff + jitter, and space out queries. For reliable results, switch to **Tavily free tier**, **Exa free tier**, or **self-hosted SearXNG**. |

## Weekly visual-platform manual task snippet

Because Instagram, TikTok Creative Center, and Pinterest do not offer free open APIs for visual/audio trends, create a weekly task using `shared/templates/task.md`:

- **Action required:** Open TikTok Creative Center (public web UI), Instagram Explore, and Pinterest Trends for your target hashtags/keywords (for example, `#capsulewardrobe`, `#shopyourcloset`). Copy 5–10 recurring topics or formats from the last 14 days with their public URLs.
- **Reason:** Visual/audio trend platforms have no free public API access; automated scraping is brittle and prohibited by platform terms.
- **Materials to provide:** Plain list of `{topic, source, date, format_seen, link}` lines saved to `projects/<project-id>/store/manual-trends.md`.

## Browser cookies & personal sessions

Passing personal browser session cookies to automated agents can temporarily bypass login checks, but it is **not recommended** for `trend-scout`:

- **Security:** Session cookies grant full access to the signed-in account and must not be committed, logged, or shared broadly across agent runs.
- **Account risk:** Automated traffic using a personal session can trigger CAPTCHAs, locks, or account bans under platform terms.
- **Reliability:** Cookies expire/rotate frequently and often still fail when IP or browser fingerprints differ from your desktop session.

**Preferred approach:** Use the unauthenticated/free-tier sources above. When a source genuinely requires logged-in human viewing (such as TikTok Creative Center), raise a task using `shared/templates/task.md` asking for a short list of public topic links—never raw cookies or session tokens.

## Example `market.yaml` entry

`validate_config.py` only requires `trend_sources` to be non-empty, so you can record free sources as structured items:

```yaml
trend_sources:
  - name: google_news_rss
    url: "https://news.google.com/rss/search?q={query}+when:14d&hl=en-US&gl=US&ceid=US:en"
    auth: none
    terms_checked: true
  - name: mastodon_tag
    url: "https://mastodon.social/api/v1/timelines/tag/{tag}?limit=5"
    auth: none
    terms_checked: true
  - name: tavily_search
    auth: api_key_env:TAVILY_API_KEY
    terms_checked: true
```
