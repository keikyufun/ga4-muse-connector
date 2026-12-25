#!/usr/bin/env python3
"""Read-only GA4 report via the Analytics Data API (REST).

Usage:
  python3 ga_report.py --property 123456789 --start 7daysAgo --end today \
      --dimensions date --metrics sessions,totalUsers,screenPageViews

Credentials come only from adc.json in this folder (created by
exchange_code.py). Never put a token or secret in arguments, chat, or logs.

Days with no traffic return no row. A missing date means zero sessions
for that date, not a failed read.
"""
import argparse
import json
import urllib.request

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--property", required=True, help="GA4 property ID, e.g. 123456789")
    parser.add_argument("--start", default="7daysAgo")
    parser.add_argument("--end", default="today")
    parser.add_argument("--dimensions", default="date")
    parser.add_argument("--metrics", default="sessions,totalUsers,screenPageViews")
    parser.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()

    with open("adc.json") as f:
        adc = json.load(f)
    creds = Credentials(
        token=None,
        refresh_token=adc["refresh_token"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=adc["client_id"],
        client_secret=adc["client_secret"],
        scopes=["https://www.googleapis.com/auth/analytics.readonly"],
    )
    creds.refresh(Request())

    body = json.dumps({
        "dimensions": [{"name": d.strip()} for d in args.dimensions.split(",") if d.strip()],
        "metrics": [{"name": m.strip()} for m in args.metrics.split(",") if m.strip()],
        "dateRanges": [{"startDate": args.start, "endDate": args.end}],
        "limit": args.limit,
    }).encode()
    req = urllib.request.Request(
        f"https://analyticsdata.googleapis.com/v1beta/properties/{args.property}:runReport",
        data=body,
        headers={"Authorization": f"Bearer {creds.token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        print(json.dumps(json.load(resp), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
