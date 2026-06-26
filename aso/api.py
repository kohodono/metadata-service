"""Local web API for the ASO service.

Serves the single-page frontend and exposes runs/proposals/reasoning. Triggering
a propose run launches it as a background task on the server's event loop; status
is derived from the run directory so it survives restarts.
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from aso.config import REPO_ROOT, list_apps, load_app
from aso.pipeline import propose_all, run_dir

RUNS_ROOT = REPO_ROOT / "runs"
WEB_DIR = REPO_ROOT / "web"

app = FastAPI(title="aso-service")


def _runs_for(app_name: str) -> list[str]:
    base = RUNS_ROOT / app_name
    if not base.exists():
        return []
    return sorted((p.name for p in base.iterdir() if p.is_dir()), reverse=True)


def _run_path(app_name: str, run: str) -> Path:
    p = RUNS_ROOT / app_name / run
    if not p.exists() or not p.is_dir():
        raise HTTPException(404, f"run {app_name}/{run} not found")
    return p


@app.get("/api/apps")
def api_apps() -> dict:
    return {"apps": list_apps()}


@app.get("/api/apps/{app_name}/versions")
def api_versions(app_name: str) -> dict:
    cfg = load_app(app_name)
    from aso.clients.asc_read import ASCReadClient

    return {"versions": ASCReadClient.for_app(cfg).list_versions(cfg.asc_app_id)}


@app.get("/api/apps/{app_name}/runs")
def api_runs(app_name: str) -> dict:
    return {"runs": _runs_for(app_name)}


@app.get("/api/apps/{app_name}/runs/{run}")
def api_run(app_name: str, run: str) -> dict:
    p = _run_path(app_name, run)
    meta = _read_json(p / "_run.json", {})
    requested = meta.get("locales", [])
    done = sorted(f.stem for f in p.glob("*.json") if f.name not in ("_run.json",))
    locales = []
    for f in sorted(p.glob("*.json")):
        if f.name == "_run.json":
            continue
        d = _read_json(f, {})
        v = d.get("validation", {})
        locales.append(
            {
                "locale": d.get("locale", f.stem),
                "title_len": v.get("title_len"),
                "subtitle_len": v.get("subtitle_len"),
                "keywords_len": v.get("keywords_len"),
                "ok": v.get("ok"),
            }
        )
    leaks = (p / "leak_warnings.md").read_text() if (p / "leak_warnings.md").exists() else ""
    err = (p / "_error.txt").read_text() if (p / "_error.txt").exists() else ""
    return {
        "app": app_name,
        "run": run,
        "model": meta.get("model"),
        "base_version": meta.get("base_version"),
        "requested": requested,
        "done": [d for d in done],
        "finished": (p / "proposal.md").exists(),
        "error": err,
        "locales": locales,
        "leaks": leaks,
    }


@app.get("/api/apps/{app_name}/runs/{run}/locales/{locale}")
def api_locale(app_name: str, run: str, locale: str) -> dict:
    p = _run_path(app_name, run)
    f = p / f"{locale}.json"
    if not f.exists():
        raise HTTPException(404, f"locale {locale} not in run")
    data = _read_json(f, {})
    rf = p / f"{locale}.reasoning.md"
    data["reasoning_trace"] = rf.read_text() if rf.exists() else ""
    return data


@app.post("/api/apps/{app_name}/runs")
async def api_start_run(app_name: str, body: dict | None = None) -> dict:
    body = body or {}
    cfg = load_app(app_name)  # validates app exists
    out = run_dir(cfg)
    locales = body.get("locales") or None
    model = body.get("model") or "sonnet"
    concurrency = int(body.get("concurrency") or 4)
    base_version = body.get("base_version") or None

    async def _go():
        try:
            await propose_all(cfg, locales, model, concurrency, out=out, base_version=base_version)
        except Exception as e:  # surface in the run dir
            (out / "_error.txt").write_text(repr(e))

    asyncio.create_task(_go())
    return {"app": app_name, "run": out.name}


# --- static frontend (mounted last so /api wins) --------------------------------

@app.get("/")
def index() -> FileResponse:
    return FileResponse(
        WEB_DIR / "index.html",
        headers={"Cache-Control": "no-store"},
    )


if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


def _read_json(path: Path, default):
    try:
        return json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return default
