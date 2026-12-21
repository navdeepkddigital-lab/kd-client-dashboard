"""
Pulls Google Search Console data for every client in config/clients.json
and writes it to build/data/<client-id>/gsc.json.

Needs these environment variables (GitHub Secrets in the workflow):
  GSC_CLIENT_ID, GSC_CLIENT_SECRET, GSC_REFRESH_TOKEN

The raw data is only written to the build folder. It is never committed.
"""

import json
import os
import sys
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote

import requests

ROOT = Path(__file__).resolve().parent.parent
TOKEN_URL = "https://oauth2.googleapis.com/token"
API = "https://searchconsole.googleapis.com/webmasters/v3/sites/{site}/searchAnalytics/query"

# Search Console data is usually 2-3 days behind.
DATA_LAG_DAYS = 3
HISTORY_DAYS = 486  # about 16 months, the most Search Console keeps
WINDOWS = {"7d": 7, "28d": 28, "90d": 90}
TOP_ROWS = 1000


def access_token():
    missing = [k for k in ("GSC_CLIENT_ID", "GSC_CLIENT_SECRET", "GSC_REFRESH_TOKEN") if not os.environ.get(k)]
    if missing:
        sys.exit("Missing environment variables: " + ", ".join(missing))
    r = requests.post(
        TOKEN_URL,
        data={
            "client_id": os.environ["GSC_CLIENT_ID"],
            "client_secret": os.environ["GSC_CLIENT_SECRET"],
            "refresh_token": os.environ["GSC_REFRESH_TOKEN"],
            "grant_type": "refresh_token",
        },
        timeout=30,
    )
    if r.status_code != 200:
        sys.exit(f"Could not get an access token ({r.status_code}): {r.text[:300]}")
    return r.json()["access_token"]


def query(token, site, body, retries=3):
    url = API.format(site=quote(site, safe=""))
    for attempt in range(retries):
        r = requests.post(url, json=body, headers={"Authorization": f"Bearer {token}"}, timeout=60)
        if r.status_code == 200:
            return r.json().get("rows", [])
        if r.status_code in (429, 500, 503) and attempt < retries - 1:
            time.sleep(5 * (attempt + 1))
            continue
        sys.exit(f"Search Console API error ({r.status_code}) for {site}: {r.text[:300]}")
    return []


def iso(d):
    return d.isoformat()


def pull_client(token, client):
    site = client["gsc_property"]
    end = date.today() - timedelta(days=DATA_LAG_DAYS)
    start = end - timedelta(days=HISTORY_DAYS - 1)

    # Daily totals for the whole history.
    daily_rows = query(token, site, {
        "startDate": iso(start), "endDate": iso(end),
        "dimensions": ["date"], "rowLimit": 25000, "type": "web",
    })
    daily = [
        {"date": r["keys"][0], "clicks": r["clicks"], "impressions": r["impressions"],
         "position": round(r["position"], 2)}
        for r in daily_rows
    ]

    def window_rows(dimension, days, offset):
        w_end = end - timedelta(days=offset)
        w_start = w_end - timedelta(days=days - 1)
        rows = query(token, site, {
            "startDate": iso(w_start), "endDate": iso(w_end),
            "dimensions": [dimension], "rowLimit": TOP_ROWS, "type": "web",
        })
        return {
            "start": iso(w_start), "end": iso(w_end),
            "rows": [
                {"key": r["keys"][0], "clicks": r["clicks"], "impressions": r["impressions"],
                 "position": round(r["position"], 1)}
                for r in rows
            ],
        }

    breakdowns = {}
    for dim in ("query", "page"):
        breakdowns[dim] = {}
        for name, days in WINDOWS.items():
            breakdowns[dim][name] = {
                "current": window_rows(dim, days, 0),
                "previous": window_rows(dim, days, days),
            }

    devices = window_rows("device", 28, 0)

    return {
        "client": {"id": client["id"], "name": client["name"], "website": client["website"]},
        "property": site,
        "generated": iso(date.today()),
        "data_until": iso(end),
        "daily": daily,
        "breakdowns": breakdowns,
        "devices": devices,
    }


def main():
    clients = json.loads((ROOT / "config" / "clients.json").read_text())
    token = access_token()
    for client in clients:
        data = pull_client(token, client)
        out = ROOT / "build" / "data" / client["id"]
        out.mkdir(parents=True, exist_ok=True)
        (out / "gsc.json").write_text(json.dumps(data))
        print(f"{client['name']}: {len(data['daily'])} days, data until {data['data_until']}")


if __name__ == "__main__":
    main()
