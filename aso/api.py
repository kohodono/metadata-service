"""Local web API for the ASO service.

Serves the single-page frontend and exposes runs/proposals/reasoning. Triggering
a propose run launches it as a background task on the server's event loop; status
is derived from the run directory so it survives restarts.
"""

from __future__ import annotations

import asyncio
import json
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

import anyio
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from aso.config import REPO_ROOT, list_apps, load_app
from aso.locales import resolve_proposal_locales
from aso.pipeline import propose_all, run_dir

RUNS_ROOT = REPO_ROOT / "runs"
WEB_DIR = REPO_ROOT / "web"
_RUN_OPTIONS_CACHE: dict[str, dict] = {}
_ACTIVE_RUN_TASKS: dict[str, asyncio.Task] = {}
_ACTIVE_DEPLOY_TASKS: dict[str, asyncio.Task] = {}


def _locale_options(cfg, metadata: dict[str, dict]) -> list[dict]:
    return [
        {
            "locale": locale,
            "has_metadata": bool(metadata.get(locale)),
            "is_initial": not any(
                (metadata.get(locale) or {}).get(field)
                for field in ("name", "subtitle", "keywords")
            ),
        }
        for locale in resolve_proposal_locales(cfg, metadata)
    ]


def _load_run_options(app_name: str) -> dict:
    from aso.clients.asc_read import ASCReadClient

    cfg = load_app(app_name)
    client = ASCReadClient.for_app(cfg)
    versions = client.list_versions(cfg.asc_app_id)
    snapshot = client.metadata_snapshot(cfg.asc_app_id)
    default_version = snapshot.version
    metadata = snapshot.metadata
    return {
        "versions": versions,
        "latest_version": default_version,
        "default_version": default_version,
        "default_source": snapshot.source_json(),
        "locales_by_version": {default_version: _locale_options(cfg, metadata)},
    }


def _warm_run_options_cache() -> None:
    for app_name in list_apps():
        try:
            _RUN_OPTIONS_CACHE[app_name] = _load_run_options(app_name)
        except Exception as e:
            # A temporary ASC failure must not prevent the local UI from starting.
            print(f"ASC startup preload failed for {app_name}: {e}", flush=True)


@asynccontextmanager
async def lifespan(_: FastAPI):
    await anyio.to_thread.run_sync(_warm_run_options_cache)
    yield


app = FastAPI(title="aso-service", lifespan=lifespan)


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
    cached = _RUN_OPTIONS_CACHE.get(app_name)
    if not cached:
        cached = _load_run_options(app_name)
        _RUN_OPTIONS_CACHE[app_name] = cached
    return {
        "versions": cached["versions"],
        "default_version": cached.get("default_version") or cached.get("latest_version"),
    }


@app.get("/api/apps/{app_name}/locales")
def api_locales(app_name: str, base_version: str | None = None) -> dict:
    cfg = load_app(app_name)
    cached = _RUN_OPTIONS_CACHE.get(app_name)
    if not cached:
        cached = _load_run_options(app_name)
        _RUN_OPTIONS_CACHE[app_name] = cached

    version = base_version or cached.get("latest_version") or ""
    locales_by_version = cached["locales_by_version"]
    if version not in locales_by_version:
        from aso.clients.asc_read import ASCReadClient

        try:
            metadata = ASCReadClient.for_app(cfg).current_metadata(cfg.asc_app_id, base_version)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        locales_by_version[version] = _locale_options(cfg, metadata)
    return {"locales": locales_by_version[version]}


@app.get("/api/apps/{app_name}/runs")
def api_runs(app_name: str) -> dict:
    return {"runs": _runs_for(app_name)}


@app.get("/api/apps/{app_name}/runs/{run}")
def api_run(app_name: str, run: str) -> dict:
    p = _run_path(app_name, run)
    meta = _read_json(p / "_run.json", {})
    requested = meta.get("locales", [])
    done = []
    locales = []
    for f in sorted(p.glob("*.json")):
        if f.name == "_run.json":
            continue
        d = _read_json(f, {})
        if not d.get("locale"):
            continue
        done.append(d.get("locale", f.stem))
        v = d.get("validation", {})
        locales.append(
            {
                "locale": d.get("locale", f.stem),
                "title_len": v.get("title_len"),
                "subtitle_len": v.get("subtitle_len"),
                "keywords_len": v.get("keywords_len"),
                "ok": v.get("ok"),
                "status": d.get("status") or ("valid" if v.get("ok") else "rejected"),
            }
        )
    leaks = (p / "leak_warnings.md").read_text() if (p / "leak_warnings.md").exists() else ""
    err = (p / "_error.txt").read_text() if (p / "_error.txt").exists() else ""
    return {
        "app": app_name,
        "run": run,
        "model": meta.get("model"),
        "provider": meta.get("provider"),
        "base_version": meta.get("base_version"),
        "asc_source": meta.get("asc_source"),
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
    active = _ACTIVE_RUN_TASKS.get(app_name)
    if active is not None and not active.done():
        raise HTTPException(409, f"a run for {app_name} is already in progress")
    raw_locales = body.get("locales")
    locales = None
    if raw_locales is not None:
        if not isinstance(raw_locales, list):
            raise HTTPException(400, "locales must be an array")
        locales = list(dict.fromkeys(str(locale).strip() for locale in raw_locales if str(locale).strip()))
        if not locales:
            raise HTTPException(400, "select at least one locale")
    provider = (body.get("provider") or "anthropic").lower()
    if provider not in ("anthropic", "openai"):
        raise HTTPException(400, "provider must be 'anthropic' or 'openai'")
    # process-wide selection (local single-user tool; mirrors the CLI --provider flag)
    os.environ["ASO_LLM_PROVIDER"] = provider
    model = body.get("model") or ("gpt-5.4" if provider == "openai" else "opus")
    concurrency = int(body.get("concurrency") or 2)
    if concurrency < 1:
        raise HTTPException(400, "concurrency must be at least 1")
    base_version = body.get("base_version") or None
    out = run_dir(cfg)

    async def _go():
        try:
            await propose_all(cfg, locales, model, concurrency, out=out, base_version=base_version)
        except Exception as e:  # surface in the run dir
            (out / "_error.txt").write_text(repr(e))
        finally:
            current = asyncio.current_task()
            if _ACTIVE_RUN_TASKS.get(app_name) is current:
                _ACTIVE_RUN_TASKS.pop(app_name, None)

    task = asyncio.create_task(_go())
    _ACTIVE_RUN_TASKS[app_name] = task
    return {"app": app_name, "run": out.name, "provider": provider, "model": model}


def _mark_applied(run_path: Path) -> None:
    """Flip lifecycle.applied_to_app_store on every valid locale after a deploy."""
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for f in run_path.glob("*.json"):
        if f.name.startswith("_"):
            continue
        data = _read_json(f, {})
        if data.get("locale") and data.get("status") == "valid":
            lifecycle = data.setdefault("lifecycle", {})
            lifecycle["applied_to_app_store"] = True
            lifecycle["applied_at"] = now
            f.write_text(json.dumps(data, ensure_ascii=False, indent=2))


@app.get("/api/apps/{app_name}/runs/{run}/deploy")
def api_deploy_status(app_name: str, run: str) -> dict:
    p = _run_path(app_name, run)
    state = _read_json(p / "_deploy.json", {})
    log = p / "_deploy.log"
    if log.exists():
        state["log_tail"] = "\n".join(log.read_text().splitlines()[-40:])
    return state


@app.post("/api/apps/{app_name}/runs/{run}/deploy")
async def api_deploy(app_name: str, run: str) -> dict:
    """Deploy a run's proposals to the store: the app repo's deploy script
    regenerates the fastlane layout from the run dir and runs fastlane deliver.
    Status lives in _deploy.json/_deploy.log inside the run dir, so it survives
    server restarts the same way run progress does."""
    cfg = load_app(app_name)
    p = _run_path(app_name, run)
    active = _ACTIVE_DEPLOY_TASKS.get(app_name)
    if active is not None and not active.done():
        raise HTTPException(409, f"a deploy for {app_name} is already in progress")
    script = Path(cfg.source_path) / "analytics/aso/deploy_ios.sh"
    if not script.exists():
        raise HTTPException(400, f"deploy script not found in app repo: {script}")

    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    status_file = p / "_deploy.json"
    log_file = p / "_deploy.log"
    status_file.write_text(json.dumps({"status": "running", "started_at": started}))

    async def _go():
        result: dict = {"status": "failed", "started_at": started}
        try:
            with log_file.open("wb") as log:
                proc = await asyncio.create_subprocess_exec(
                    "bash", str(script), str(p),
                    cwd=cfg.source_path,
                    stdout=log,
                    stderr=asyncio.subprocess.STDOUT,
                )
                code = await proc.wait()
            result["exit_code"] = code
            if code == 0:
                result["status"] = "succeeded"
                _mark_applied(p)
        except Exception as e:
            result["error"] = repr(e)
        finally:
            result["finished_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            status_file.write_text(json.dumps(result))
            current = asyncio.current_task()
            if _ACTIVE_DEPLOY_TASKS.get(app_name) is current:
                _ACTIVE_DEPLOY_TASKS.pop(app_name, None)

    task = asyncio.create_task(_go())
    _ACTIVE_DEPLOY_TASKS[app_name] = task
    return {"app": app_name, "run": run, "status": "running"}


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
