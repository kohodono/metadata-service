"""aso CLI."""

from __future__ import annotations

import argparse
import sys

import anyio

from aso.config import list_apps, load_app
from aso.pipeline import propose_all


def main() -> None:
    parser = argparse.ArgumentParser(prog="aso", description="App Store Optimization service")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="run a pipeline stage")
    p_run.add_argument("--app", required=True, help=f"app name ({', '.join(list_apps())})")
    p_run.add_argument("--stage", default="propose", choices=["propose"])
    p_run.add_argument("--locale", action="append", help="limit to locale(s); repeatable")
    p_run.add_argument("--model", default="sonnet", help="model for the propose step (default sonnet; opus for max judgment)")
    p_run.add_argument("--concurrency", type=int, default=4, help="locales proposed in parallel (default 4)")

    sub.add_parser("apps", help="list configured apps")

    p_web = sub.add_parser("web", help="launch the local web UI")
    p_web.add_argument("--port", type=int, default=8765)
    p_web.add_argument("--host", default="127.0.0.1")

    args = parser.parse_args()

    if args.cmd == "apps":
        print("\n".join(list_apps()))
        return

    if args.cmd == "web":
        import uvicorn

        print(f"aso web → http://{args.host}:{args.port}")
        uvicorn.run("aso.api:app", host=args.host, port=args.port, log_level="info")
        return

    if args.cmd == "run":
        app = load_app(args.app)
        if args.stage == "propose":
            anyio.run(lambda: propose_all(app, args.locale, args.model, args.concurrency))


if __name__ == "__main__":
    sys.exit(main())
