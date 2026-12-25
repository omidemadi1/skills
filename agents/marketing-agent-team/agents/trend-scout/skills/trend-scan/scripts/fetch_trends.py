#!/usr/bin/env python3
"""Fetch candidate trends from keyless free public sources with caching and backoff.

Stdlib-only helper for the trend-scan skill. Never sends cookies, never bypasses
anti-bot challenges, and reports blocked endpoints (401/403/429/202) explicitly.

Examples:
  python3 fetch_trends.py --source google_news_rss --query '"capsule wardrobe" when:14d'
  python3 fetch_trends.py --source google_trends_rss --geo US
  python3 fetch_trends.py --source hacker_news --query "wardrobe app"
  python3 fetch_trends.py --source mastodon_tag --tag capsulewardrobe
  python3 fetch_trends.py --source mastodon_trends --kind tags
"""
import argparse
import email.utils
import hashlib
import json
import pathlib
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

USER_AGENT = "MarketingAgentTrendScout/1.0 (+https://example.local)"
TIMEOUT_SECONDS = 12
DEFAULT_MAX_AGE_DAYS = 14
DEFAULT_LIMIT = 20
DEFAULT_CACHE_TTL_HOURS = 24
TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")
NON_WORD_RE = re.compile(r"[^\w\s]", re.UNICODE)


def normalize_topic(text):
    cleaned = NON_WORD_RE.sub(" ", (text or "").lower())
    return WS_RE.sub(" ", cleaned).strip()


def strip_html(text):
    cleaned = TAG_RE.sub(" ", text or "")
    return WS_RE.sub(" ", cleaned).strip()


def parse_date(raw):
    if not raw:
        return None
    raw = raw.strip()
    try:
        dt = email.utils.parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except (TypeError, ValueError):
        pass
    iso = raw.replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except ValueError:
        return None


def cache_path(cache_dir, url):
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
    return pathlib.Path(cache_dir) / f"{digest}.json"


def load_cache(cache_dir, url, ttl_hours):
    if not cache_dir or ttl_hours <= 0:
        return None
    path = cache_path(cache_dir, url)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        fetched_at = parse_date(data.get("fetched_at"))
        if fetched_at and datetime.now(timezone.utc) - fetched_at <= timedelta(hours=ttl_hours):
            return data.get("body", "").encode("utf-8")
    except (OSError, ValueError, TypeError):
        return None
    return None


def save_cache(cache_dir, url, body):
    if not cache_dir:
        return
    cdir = pathlib.Path(cache_dir)
    cdir.mkdir(parents=True, exist_ok=True)
    payload = {
        "url": url,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "body": body.decode("utf-8", errors="replace"),
    }
    cache_path(cache_dir, url).write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def fetch_url(url, cache_dir=None, cache_ttl_hours=DEFAULT_CACHE_TTL_HOURS, max_retries=2):
    cached = load_cache(cache_dir, url, cache_ttl_hours)
    if cached is not None:
        return cached, None, True

    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    last_error = None
    for attempt in range(max_retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
                status = getattr(resp, "status", 200)
                if status == 202:
                    return None, "HTTP 202: challenge/rate-limit response (stop and switch source)", False
                body = resp.read()
                save_cache(cache_dir, url, body)
                return body, None, False
        except urllib.error.HTTPError as exc:
            if exc.code in (401, 403):
                return None, f"HTTP {exc.code}: {exc.reason} (auth/access blocked; do not bypass)", False
            last_error = f"HTTP {exc.code}: {exc.reason}"
            if exc.code in (429, 500, 502, 503, 504) and attempt < max_retries:
                time.sleep((2 ** attempt) + random.uniform(0.5, 1.5))
                continue
            return None, last_error, False
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            if attempt < max_retries:
                time.sleep((2 ** attempt) + random.uniform(0.5, 1.5))
                continue
            return None, last_error, False
    return None, last_error, False


def parse_google_rss(body, source_name, limit):
    root = ET.fromstring(body)
    items = []
    for item in root.findall("./channel/item")[:limit]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        dt = parse_date(item.findtext("pubDate") or "")
        items.append({
            "topic": title,
            "source": source_name,
            "date": dt.strftime("%Y-%m-%d") if dt else "",
            "format_seen": "text",
            "link": link,
        })
    return items


def parse_hacker_news(body, source_name, limit):
    data = json.loads(body)
    items = []
    for hit in data.get("hits", [])[:limit]:
        dt = parse_date(hit.get("created_at") or "")
        oid = hit.get("objectID")
        link = hit.get("url") or (f"https://news.ycombinator.com/item?id={oid}" if oid else "")
        items.append({
            "topic": (hit.get("title") or "").strip(),
            "source": source_name,
            "date": dt.strftime("%Y-%m-%d") if dt else "",
            "format_seen": "text",
            "link": link,
        })
    return items


def parse_mastodon_trends(body, kind, limit):
    data = json.loads(body)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    items = []
    for entry in data[:limit]:
        if kind == "tags":
            topic = f"#{entry.get('name', '').strip()}"
            link = entry.get("url", "")
        else:
            topic = (entry.get("title") or "").strip()
            link = entry.get("url", "")
        items.append({
            "topic": topic,
            "source": f"mastodon_trends_{kind}",
            "date": today,
            "format_seen": "text",
            "link": link,
        })
    return items


def parse_mastodon_tag(body, tag, limit):
    data = json.loads(body)
    items = []
    for post in data[:limit]:
        dt = parse_date(post.get("created_at") or "")
        excerpt = strip_html(post.get("content") or "")[:160]
        if not excerpt:
            continue
        items.append({
            "topic": excerpt,
            "source": f"mastodon_tag_{tag}",
            "date": dt.strftime("%Y-%m-%d") if dt else "",
            "format_seen": "text",
            "link": post.get("url", ""),
        })
    return items


def build_url_and_parser(args):
    src = args.source
    if src == "google_news_rss":
        if not args.query:
            raise ValueError("--query is required for google_news_rss")
        ceid = args.ceid or f"{args.gl}:{args.hl.split('-')[0]}"
        url = (
            "https://news.google.com/rss/search?"
            f"q={urllib.parse.quote(args.query)}&hl={urllib.parse.quote(args.hl)}"
            f"&gl={urllib.parse.quote(args.gl)}&ceid={urllib.parse.quote(ceid)}"
        )
        return url, lambda b: parse_google_rss(b, src, args.limit)
    if src == "google_trends_rss":
        url = f"https://trends.google.com/trending/rss?geo={urllib.parse.quote(args.geo)}"
        return url, lambda b: parse_google_rss(b, src, args.limit)
    if src == "hacker_news":
        if args.query:
            url = (
                "https://hn.algolia.com/api/v1/search_by_date?"
                f"query={urllib.parse.quote(args.query)}&tags=story&hitsPerPage={args.limit}"
            )
        else:
            url = f"https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage={args.limit}"
        return url, lambda b: parse_hacker_news(b, src, args.limit)
    if src == "mastodon_trends":
        instance = args.instance.rstrip("/")
        url = f"https://{instance}/api/v1/trends/{args.kind}?limit={args.limit}"
        return url, lambda b: parse_mastodon_trends(b, args.kind, args.limit)
    if src == "mastodon_tag":
        if not args.tag:
            raise ValueError("--tag is required for mastodon_tag")
        tag = args.tag.lstrip("#")
        instance = args.instance.rstrip("/")
        url = f"https://{instance}/api/v1/timelines/tag/{urllib.parse.quote(tag)}?limit={args.limit}"
        return url, lambda b: parse_mastodon_tag(b, tag, args.limit)
    raise ValueError(f"unsupported source: {src}")


def filter_and_dedup(items, max_age_days=DEFAULT_MAX_AGE_DAYS, include_older=False, limit=DEFAULT_LIMIT, today=None):
    now = today or datetime.now(timezone.utc)
    cutoff = now.date() - timedelta(days=max_age_days)
    seen = set()
    kept = []
    dropped_old = 0
    for item in items:
        topic = (item.get("topic") or "").strip()
        if not topic:
            continue
        norm = normalize_topic(topic)
        if not norm or norm in seen:
            continue
        date_str = item.get("date") or ""
        if not include_older and date_str:
            dt = parse_date(date_str)
            if dt and dt.date() < cutoff:
                dropped_old += 1
                continue
        seen.add(norm)
        kept.append(item)
    kept.sort(key=lambda x: x.get("date") or "", reverse=True)
    return kept[:limit], dropped_old


def format_list(items):
    lines = []
    for item in items:
        lines.append(f"- topic: {item['topic']}")
        lines.append(f"  source: {item['source']}")
        lines.append(f"  date: {item['date']}")
        lines.append(f"  format_seen: {item['format_seen']}")
        lines.append(f"  link: {item['link']}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Fetch candidate trends from keyless free sources.")
    parser.add_argument(
        "--source",
        required=True,
        choices=["google_news_rss", "google_trends_rss", "hacker_news", "mastodon_trends", "mastodon_tag"],
    )
    parser.add_argument("--query", default="", help="Search query for google_news_rss or hacker_news.")
    parser.add_argument("--geo", default="US", help="ISO country code for google_trends_rss.")
    parser.add_argument("--hl", default="en-US", help="Language-region for google_news_rss.")
    parser.add_argument("--gl", default="US", help="Country code for google_news_rss.")
    parser.add_argument("--ceid", default="", help="Optional Google News ceid override (default gl:lang).")
    parser.add_argument("--instance", default="mastodon.social", help="Mastodon instance host.")
    parser.add_argument("--kind", default="tags", choices=["tags", "links"], help="Kind for mastodon_trends.")
    parser.add_argument("--tag", default="", help="Hashtag (without #) for mastodon_tag.")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help="Max candidates to return (default 20).")
    parser.add_argument("--max-age-days", type=int, default=DEFAULT_MAX_AGE_DAYS, help="Recency window (default 14).")
    parser.add_argument("--include-older", action="store_true", help="Keep candidates older than --max-age-days.")
    parser.add_argument("--cache-dir", default="", help="Directory for daily response cache.")
    parser.add_argument("--cache-ttl-hours", type=int, default=DEFAULT_CACHE_TTL_HOURS)
    parser.add_argument("--format", default="list", choices=["list", "json"])
    args = parser.parse_args(argv)

    try:
        url, parse_fn = build_url_and_parser(args)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    body, err, from_cache = fetch_url(url, cache_dir=args.cache_dir or None, cache_ttl_hours=args.cache_ttl_hours)
    if err:
        print(f"ERROR [{args.source}]: {err}", file=sys.stderr)
        return 1

    try:
        raw_items = parse_fn(body)
    except Exception as exc:
        print(f"ERROR [{args.source}]: failed to parse response: {exc}", file=sys.stderr)
        return 1

    items, dropped_old = filter_and_dedup(
        raw_items,
        max_age_days=args.max_age_days,
        include_older=args.include_older,
        limit=args.limit,
    )
    if args.format == "json":
        print(json.dumps({
            "source": args.source,
            "url": url,
            "cached": from_cache,
            "dropped_older": dropped_old,
            "items": items,
        }, indent=2, ensure_ascii=False))
    else:
        print(format_list(items))
    return 0


if __name__ == "__main__":
    sys.exit(main())
