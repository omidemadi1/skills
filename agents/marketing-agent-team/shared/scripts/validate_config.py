#!/usr/bin/env python3
"""Validate a project's config directory before any agent runs.

Usage: validate_config.py <config_dir>
Exit code 0 when valid, 1 when there are errors.
"""
import pathlib
import sys

import yaml

RTL_LANGUAGES = {"ar", "fa", "he", "ur", "ps", "sd", "ku", "yi"}
DIGITAL_ONLY_VERSION = "digital"
FORMATS = {"demo", "explainer", "narrative", "text_led"}
PRICE_MODELS = {"one_time", "subscription", "hybrid"}
PLACEHOLDER = "TODO"


def find_placeholders(value, path=""):
    found = []
    if isinstance(value, dict):
        for k, v in value.items():
            found += find_placeholders(v, f"{path}.{k}" if path else str(k))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            found += find_placeholders(v, f"{path}[{i}]")
    elif isinstance(value, str) and PLACEHOLDER in value:
        found.append(path)
    return found


def _require(data, keys, errors, prefix=""):
    for key in keys:
        if key not in data or data[key] in (None, ""):
            errors.append(f"{prefix}{key}: required")


def validate_market(data):
    errors = []
    _require(data, ["language", "direction", "currency", "timezone", "platforms", "trend_sources", "dedup_threshold"], errors, "market.")
    language = str(data.get("language", "")).split("-")[0].lower()
    direction = data.get("direction")
    if direction not in ("ltr", "rtl"):
        errors.append("market.direction: must be 'ltr' or 'rtl'")
    elif language and ((language in RTL_LANGUAGES) != (direction == "rtl")):
        errors.append(f"market.direction: '{direction}' does not match language '{language}'")
    threshold = data.get("dedup_threshold")
    if not isinstance(threshold, (int, float)) or not 0 <= threshold <= 1:
        errors.append("market.dedup_threshold: must be a number between 0 and 1")
    if not isinstance(data.get("platforms"), list) or not data.get("platforms"):
        errors.append("market.platforms: must list at least one network")
    return errors


def validate_product(data):
    errors = []
    product = data.get("product", {})
    _require(product, ["name", "outcome", "current_version", "platforms"], errors, "product.")
    if product.get("type") != DIGITAL_ONLY_VERSION:
        errors.append("product.type: version 1 supports digital products only")
    if not product.get("features"):
        errors.append("product.features: list at least one feature")
    price = data.get("price", {})
    _require(price, ["model", "amount", "currency"], errors, "price.")
    if price.get("model") not in PRICE_MODELS:
        errors.append("price.model: must be one_time, subscription, or hybrid")
    for section in ("trial", "demo"):
        if not isinstance(data.get(section, {}).get("available"), bool):
            errors.append(f"{section}.available: must be true or false")
    url = str(data.get("purchase_url", ""))
    if not url.startswith("https://"):
        errors.append("purchase_url: must start with https://")
    _require(data, ["refund_policy", "data_policy_url"], errors)
    return errors


def validate_cadence(data, platforms):
    errors = []
    slots = data.get("slots")
    if not isinstance(slots, list) or not slots:
        return ["cadence.slots: list at least one slot"]
    for i, slot in enumerate(slots):
        prefix = f"cadence.slots[{i}]."
        if slot.get("network") not in platforms:
            errors.append(prefix + "network: must be listed in market.platforms")
        if not isinstance(slot.get("weekday"), int) or not 0 <= slot["weekday"] <= 6:
            errors.append(prefix + "weekday: must be an integer from 0 (Monday) to 6 (Sunday)")
        time = str(slot.get("time", ""))
        parts = time.split(":")
        if len(parts) != 2 or not all(p.isdigit() for p in parts) or not (0 <= int(parts[0]) < 24 and 0 <= int(parts[1]) < 60):
            errors.append(prefix + "time: must be HH:MM")
        if slot.get("format") not in FORMATS:
            errors.append(prefix + "format: must be demo, explainer, narrative, or text_led")
    return errors


def load(path):
    if not path.exists():
        raise FileNotFoundError(str(path))
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def validate_dir(config_dir):
    config_dir = pathlib.Path(config_dir)
    errors = []
    try:
        market = load(config_dir / "market.yaml")
        product = load(config_dir / "product-brief.yaml")
        cadence = load(config_dir / "cadence.yaml")
    except FileNotFoundError as exc:
        return [f"missing file: {exc}"]
    errors += validate_market(market)
    errors += validate_product(product)
    errors += validate_cadence(cadence, market.get("platforms", []) or [])
    for name, data in (("market.yaml", market), ("product-brief.yaml", product), ("cadence.yaml", cadence)):
        for path in find_placeholders(data):
            errors.append(f"{name}: {path} still contains {PLACEHOLDER}")
    return errors


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    errors = validate_dir(argv[1])
    if errors:
        for e in errors:
            print(f"ERROR: {e}")
        return 1
    print("configuration is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
