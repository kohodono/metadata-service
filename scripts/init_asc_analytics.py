#!/usr/bin/env python
"""One-time ASC Analytics report-request initialization.

Creating analyticsReportRequests requires an **Admin-role TEAM key** — one time
per app. After the requests exist, the regular Sales-and-Reports key can read
the report files (used by the pipeline baseline and `aso measure`).

IMPORTANT: the key must be a *Team Key* (App Store Connect → Users and Access →
Integrations → App Store Connect API → Team Keys). *Individual* keys use a
different JWT format (`sub` instead of `iss`) and will get 401 here.

Usage (explicit args — no env juggling):
    uv run python scripts/init_asc_analytics.py waverate \
        --key-id ABC123DEF4 \
        --key-path /path/to/AuthKey_ABC123DEF4.p8 \
        [--issuer-id 4c0ad042-...]   # defaults to the app's configured issuer

The Issuer ID is shown at the top of the Team Keys page and is the same for
every team key. The .p8 filename must match the Key ID you pass.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from aso.config import load_app
from aso.clients.asc_analytics import ASCAnalyticsClient


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("app", nargs="?", default="waverate")
    p.add_argument("--issuer-id", help="Team issuer id (defaults to the app's configured one)")
    p.add_argument("--key-id", help="Admin team-key id (defaults to configured analytics key)")
    p.add_argument("--key-path", help="Path to AuthKey_<KEY_ID>.p8")
    args = p.parse_args()

    app = load_app(args.app)
    issuer, key_id, pem = app.secrets.asc_analytics_credentials()
    source = "configured analytics credentials"
    if args.key_id or args.key_path or args.issuer_id:
        if not (args.key_id and args.key_path):
            sys.exit("--key-id and --key-path must be provided together")
        issuer = args.issuer_id or app.secrets.asc_issuer_id
        key_id = args.key_id
        key_file = Path(args.key_path).expanduser()
        if not key_file.exists():
            sys.exit(f"key file not found: {key_file}")
        pem = key_file.read_text()
        if "PRIVATE KEY" not in pem:
            sys.exit(f"{key_file} does not look like a .p8 private key")
        source = f"cli args ({key_file})"

    print(f"using: issuer={issuer[:8]}… key_id={key_id} [{source}]")
    client = ASCAnalyticsClient(issuer, key_id, pem)

    try:
        existing = client.analytics_report_requests(app.asc_app_id).get("data", [])
    except RuntimeError as e:
        if "401" in str(e):
            print("401 NOT_AUTHORIZED — the (issuer, key id, .p8) triple does not verify. Check:")
            print("  1. The key is a TEAM key, not an Individual key (Individual keys need a")
            print("     different JWT and are not supported here — create it under Team Keys).")
            print("  2. Key ID matches the .p8 file (AuthKey_<KEY_ID>.p8, downloadable once).")
            print("  3. Issuer ID is the one shown at the top of the Team Keys page.")
            sys.exit(1)
        raise

    have = {str((r.get("attributes") or {}).get("accessType") or "").upper() for r in existing}
    print(f"existing report requests: {sorted(have) or 'none'}")

    for access_type in ("ONGOING", "ONE_TIME_SNAPSHOT"):
        if access_type in have:
            print(f"{access_type}: already exists, skipping")
            continue
        try:
            created = client.create_analytics_report_request(app.asc_app_id, access_type=access_type)
            rid = (created.get("data") or {}).get("id")
            print(f"{access_type}: created (id={rid})")
        except Exception as e:
            print(f"{access_type}: FAILED — {e}")
            if "403" in str(e):
                print("  → this key lacks the Admin role; use an Admin team key for this one-time step")

    final = client.analytics_report_requests(app.asc_app_id).get("data", [])
    print(json.dumps([
        {"id": r.get("id"), **(r.get("attributes") or {})} for r in final
    ], indent=2))


if __name__ == "__main__":
    main()
