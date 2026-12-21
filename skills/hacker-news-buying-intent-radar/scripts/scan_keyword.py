#!/usr/bin/env python3
"""Run one Hacker News buying-intent keyword scan through the Apify Actor API.

Zero-dependency Python 3.9+ example for:
https://apify.com/benthepythondev/hacker-news-buying-intent-radar

Examples:
  python3 skills/hacker-news-buying-intent-radar/scripts/scan_keyword.py --keyword "alternative to" --dry-run
  APIFY_TOKEN=... python3 skills/hacker-news-buying-intent-radar/scripts/scan_keyword.py --keyword "alternative to" --competitor Datadog
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

ACTOR_PATH = "benthepythondev~hacker-news-buying-intent-radar"
BASE_URL = f"https://api.apify.com/v2/acts/{ACTOR_PATH}/run-sync-get-dataset-items"
ACTOR_URL = "https://apify.com/benthepythondev/hacker-news-buying-intent-radar"
DEFAULT_MAX_CHARGE_USD = 0.03
DEFAULT_MAX_ITEMS_PER_SOURCE = 40
DEFAULT_MIN_URGENCY = 6
DEFAULT_MAX_AGE_HOURS = 24
REQUEST_TIMEOUT_SECS = 330
LEAD_FIELDS = ("intentType", "urgencyScore", "painPoints", "url")


class InputError(ValueError):
    """Invalid command line input."""


def validate_args(args: argparse.Namespace) -> dict:
    keyword = (args.keyword or "").strip()
    if not keyword:
        raise InputError("--keyword must be a non-empty phrase")
    if len(keyword) > 200:
        raise InputError("--keyword must be 200 characters or fewer")
    competitor = (args.competitor or "").strip()
    if len(competitor) > 100:
        raise InputError("--competitor must be 100 characters or fewer")
    if not 1 <= args.max_age_hours <= 168:
        raise InputError("--max-age-hours must be between 1 and 168")
    if not 1 <= args.min_urgency <= 10:
        raise InputError("--min-urgency must be between 1 and 10")
    if not 1 <= args.max_items <= 500:
        raise InputError("--max-items must be between 1 and 500")
    if args.max_charge_usd < 0.01:
        raise InputError("--max-charge-usd must be at least 0.01; the scheduled run start costs $0.01")
    actor_input = {
        "keywords": [keyword],
        "maxAgeHours": args.max_age_hours,
        "minUrgencyScore": args.min_urgency,
        "onlyNew": False,
        "maxChargeUsd": round(float(args.max_charge_usd), 5),
        "maxItemsPerSource": args.max_items,
    }
    if competitor:
        actor_input["competitorNames"] = [competitor]
    return actor_input


def build_request(actor_input: dict) -> dict:
    cap = float(actor_input["maxChargeUsd"])
    url = f"{BASE_URL}?memory=512&timeout=300&clean=true&maxTotalChargeUsd={cap:.5f}"
    return {
        "method": "POST",
        "url": url,
        "headers": {
            "Authorization": "Bearer $APIFY_TOKEN",
            "Content-Type": "application/json",
        },
        "input": actor_input,
        "maxTotalChargeUsd": cap,
    }


def lead_summary(rows: list) -> list:
    leads = []
    for row in rows:
        if not isinstance(row, dict) or row.get("rowType") != "lead":
            continue
        leads.append({field: row.get(field) for field in LEAD_FIELDS})
    return leads


def run_live(actor_input: dict) -> list:
    token = os.environ.get("APIFY_TOKEN", "").strip()
    if not token:
        raise InputError("APIFY_TOKEN is not set")
    request_spec = build_request(actor_input)
    request = urllib.request.Request(
        request_spec["url"],
        data=json.dumps(actor_input).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "hacker-news-buying-intent-radar-starter/1.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECS) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise RuntimeError(f"Apify API answered HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Apify API request failed: {exc.reason}") from exc
    if not isinstance(payload, list):
        raise RuntimeError(f"unexpected Apify response: {str(payload)[:300]}")
    return payload


def parse_args(argv: list) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--keyword", required=True, help="One keyword or buying-intent phrase, for example 'alternative to'")
    parser.add_argument("--competitor", default="", help="Optional competitor or tool name to watch")
    parser.add_argument("--min-urgency", type=int, default=DEFAULT_MIN_URGENCY, help="Minimum 1-10 urgency score (default 6)")
    parser.add_argument("--max-age-hours", type=int, default=DEFAULT_MAX_AGE_HOURS, help="Only items newer than this many hours, 1-168 (default 24)")
    parser.add_argument("--max-items", type=int, default=DEFAULT_MAX_ITEMS_PER_SOURCE, help="Candidate items scanned per source, 1-500 (default 40)")
    parser.add_argument("--max-charge-usd", type=float, default=DEFAULT_MAX_CHARGE_USD, help="Hard spending cap in USD, at least 0.01 (default 0.03)")
    parser.add_argument("--dry-run", action="store_true", help="Print the request and cap without calling Apify")
    return parser.parse_args(argv)


def main(argv: list | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        actor_input = validate_args(args)
        request_spec = build_request(actor_input)
        if args.dry_run:
            print(json.dumps({
                "dryRun": True,
                "request": request_spec,
                "estimatedMaxChargeUsd": request_spec["maxTotalChargeUsd"],
                "pricingNote": (
                    "Scheduled from 2026-12-22T04:40:24Z: $0.01 run start plus $0.006 per qualified lead. "
                    "The active record on 2026-12-21 charges $0.00005 per start plus $0.0025 per result. "
                    "Check the Actor page before a larger run."
                ),
            }, indent=2))
            return 0
        rows = run_live(actor_input)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    leads = lead_summary(rows)
    for lead in leads:
        print(json.dumps(lead, ensure_ascii=False))
    if not leads:
        statuses = [row for row in rows if isinstance(row, dict) and row.get("rowType") == "source_status"]
        errors = sorted({str(row.get("errorReason")) for row in statuses if row.get("errorReason")})
        detail = f" ({'; '.join(errors)})" if errors else ""
        print(f"0 qualified leads returned{detail}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
