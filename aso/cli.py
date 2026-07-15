"""aso CLI."""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys

import anyio

from aso.config import list_apps, load_app
from aso.locales import local_languages, market_mapping_gaps, resolve_proposal_locales
from aso.pipeline import propose_all


def _setup_logging(verbose: bool = False) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
        stream=sys.stderr,
    )


def main() -> None:
    parser = argparse.ArgumentParser(prog="aso", description="App Store Optimization service")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="run a pipeline stage")
    p_run.add_argument("--app", required=True, help=f"app name ({', '.join(list_apps())})")
    p_run.add_argument("--stage", default="propose", choices=["propose"])
    p_run.add_argument("--locale", action="append", help="limit to locale(s); repeatable")
    p_run.add_argument("--base-version", help="exact ASC version; default is the live version")
    p_run.add_argument("--model", default="opus", help="model for proposal, audit, and repair (default: opus)")
    p_run.add_argument("--concurrency", type=int, default=2, help="locales proposed in parallel (default 2; keep low on a subscription to respect fair-use rate limits)")
    p_run.add_argument("--describe", action="store_true", help="also generate App Store descriptions (new locales always; any --locale given)")
    p_run.add_argument("-v", "--verbose", action="store_true", help="debug logging (agent thinking, full tool inputs)")
    p_run.add_argument("--provider", choices=["anthropic", "openai"], help="LLM backend (default: anthropic / ASO_LLM_PROVIDER). openai = paid API key")

    sub.add_parser("apps", help="list configured apps")

    p_locales = sub.add_parser("locales", help="show ASC/local/resolved locales")
    p_locales.add_argument("--app", required=True, help=f"app name ({', '.join(list_apps())})")
    p_locales.add_argument("--base-version", help="ASC version string for keyword metadata")

    p_measure = sub.add_parser("measure", help="collect follow-up measurement for a proposal run")
    p_measure.add_argument("--app", required=True, help=f"app name ({', '.join(list_apps())})")
    p_measure.add_argument("--run", required=True, help="run name or path, e.g. 2026-06-26")
    p_measure.add_argument("-v", "--verbose", action="store_true", help="debug logging")

    p_applied = sub.add_parser("mark-applied", help="verify proposal is live in ASC and enable measurement")
    p_applied.add_argument("--app", required=True)
    p_applied.add_argument("--run", required=True)
    p_applied.add_argument("--locale", action="append", help="locale(s) to verify; default all")
    p_applied.add_argument("--base-version", help="exact ASC version; default live")
    p_applied.add_argument("-v", "--verbose", action="store_true")

    p_analytics = sub.add_parser("analytics", help="inspect or initialize ASC analytics reports")
    p_analytics.add_argument("--app", required=True, help=f"app name ({', '.join(list_apps())})")
    p_analytics.add_argument("--init", action="store_true", help="create an analytics report request if none exists")
    p_analytics.add_argument(
        "--access-type",
        default="ONGOING",
        choices=["ONGOING", "ONE_TIME_SNAPSHOT"],
        help="ASC report request access type for --init",
    )
    p_analytics.add_argument("--max-segments", type=int, default=500, help="segment download cap (ASC splits impressions across many segments; low caps undercount)")

    p_web = sub.add_parser("web", help="launch the local web UI")
    p_web.add_argument("--port", type=int, default=8765)
    p_web.add_argument("--host", default="127.0.0.1")

    args = parser.parse_args()
    _setup_logging(getattr(args, "verbose", False))

    if args.cmd == "apps":
        print("\n".join(list_apps()))
        return

    if args.cmd == "locales":
        app = load_app(args.app)
        from aso.clients.asc_read import ASCReadClient

        meta = ASCReadClient.for_app(app).current_metadata(app.asc_app_id, args.base_version)
        local = sorted(local_languages(app))
        resolved = resolve_proposal_locales(app, meta)
        gaps = market_mapping_gaps(app, meta)
        print("ASC metadata locales:")
        print("\n".join(sorted(meta)) or "(none)")
        print("\nLocal app languages:")
        print("\n".join(local) or "(none)")
        print("\nResolved proposal locales:")
        print("\n".join(resolved) or "(none)")
        print("\nMarket mapping gaps:")
        print("ASC without mapping: " + (", ".join(gaps["asc_without_market_mapping"]) or "none"))
        print("Local without store target: " + (", ".join(gaps["local_languages_without_store_target"]) or "none"))
        return

    if args.cmd == "web":
        import uvicorn

        print(f"aso web → http://{args.host}:{args.port}")
        uvicorn.run("aso.api:app", host=args.host, port=args.port, log_level="info")
        return

    if args.cmd == "measure":
        from aso.measure import measure_run

        app = load_app(args.app)
        out = anyio.run(lambda: measure_run(app, args.run))
        print(f"Wrote {out}")
        return

    if args.cmd == "mark-applied":
        from aso.measure import mark_run_applied

        app = load_app(args.app)
        marked = anyio.run(lambda: mark_run_applied(
            app, args.run, version=args.base_version, locales=args.locale
        ))
        print("ASC-verified applied locales: " + ", ".join(marked))
        return

    if args.cmd == "analytics":
        from aso.clients.asc_analytics import ASCAnalyticsClient, collect_asc_analytics_snapshot

        app = load_app(args.app)
        snapshot = collect_asc_analytics_snapshot(
            ASCAnalyticsClient.for_app(app),
            app.asc_app_id,
            max_segments=args.max_segments,
            ensure_report_request=args.init,
            report_request_access_type=args.access_type,
        )
        print(json.dumps(snapshot.as_json(), ensure_ascii=False, indent=2))
        return

    if args.cmd == "run":
        if args.provider:
            os.environ["ASO_LLM_PROVIDER"] = args.provider
        app = load_app(args.app)
        if args.stage == "propose":
            anyio.run(lambda: propose_all(
                app, args.locale, args.model, args.concurrency,
                base_version=args.base_version, describe=args.describe,
            ))


if __name__ == "__main__":
    sys.exit(main())
