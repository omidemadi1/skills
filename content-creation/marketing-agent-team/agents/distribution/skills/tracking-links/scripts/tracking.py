#!/usr/bin/env python3
"""Build a per-post tracked URL with UTM parameters.

Usage: tracking.py build --base-url URL --network NAME --post-id N --campaign NAME [--promo-code CODE]
"""
import argparse
import re
import sys
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

SLUG_RE = re.compile(r"^[a-z0-9_-]+$")


def build_url(base_url, network, post_id, campaign, promo_code=None):
    parsed = urlparse(base_url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("base URL must be an https URL with a host")
    existing = dict(parse_qsl(parsed.query, keep_blank_values=True))
    if any(key.startswith("utm_") for key in existing):
        raise ValueError("base URL already contains UTM parameters")
    for name, value in (("network", network), ("campaign", campaign)):
        if not SLUG_RE.match(str(value)):
            raise ValueError(f"{name} must use lowercase letters, digits, '-' or '_'")
    if not isinstance(post_id, int) or post_id <= 0:
        raise ValueError("post id must be a positive integer")
    params = dict(existing)
    params.update({
        "utm_source": network,
        "utm_medium": "short_video",
        "utm_campaign": campaign,
        "utm_content": f"post_{post_id}",
    })
    if promo_code:
        if not re.match(r"^[A-Za-z0-9]{3,20}$", promo_code):
            raise ValueError("promo code must be 3 to 20 letters or digits")
        params["promo"] = promo_code
    return urlunparse(parsed._replace(query=urlencode(params)))


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--base-url", required=True)
    b.add_argument("--network", required=True)
    b.add_argument("--post-id", type=int, required=True)
    b.add_argument("--campaign", required=True)
    b.add_argument("--promo-code")
    args = parser.parse_args(argv)
    try:
        print(build_url(args.base_url, args.network, args.post_id, args.campaign, args.promo_code))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
