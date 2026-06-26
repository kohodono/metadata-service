"""Propose pipeline: pull -> features -> per-locale agent propose -> engine
validate/pack -> write artifacts (proposal + reasoning trace + leak warnings).
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import anyio

from aso.agent.propose import Proposal, propose_locale
from aso.clients.asc_read import ASCReadClient
from aso.config import REPO_ROOT, AppConfig
from aso.engine import budget
from aso.engine import locale_clusters as lc
from aso.engine.features import build_inventory
from aso.engine.indexing import analyze_keywords


def run_dir(app: AppConfig) -> Path:
    d = REPO_ROOT / "runs" / app.name / date.today().isoformat()
    n, base = 1, d
    while d.exists() and any(d.iterdir()):
        n += 1
        d = base.parent / f"{base.name}-{n}"
    d.mkdir(parents=True, exist_ok=True)
    return d


async def propose_all(
    app: AppConfig,
    locales: list[str] | None,
    model: str | None,
    concurrency: int = 4,
    out: Path | None = None,
    base_version: str | None = None,
) -> Path:
    out = out or run_dir(app)
    locales = locales or app.locales

    (out / "_run.json").write_text(
        json.dumps(
            {
                "app": app.name,
                "locales": locales,
                "model": model,
                "base_version": base_version,
                "started": date.today().isoformat(),
            }
        )
    )

    meta = ASCReadClient.for_app(app).current_metadata(app.asc_app_id, base_version)
    features = build_inventory(app)
    (out / "features.md").write_text(
        f"# {app.name} feature inventory — {date.today()}\n\n{features.as_prompt_block()}\n"
    )

    proposed_meta: dict[str, dict] = {}
    results: dict[str, str] = {}  # locale -> summary row
    limiter = anyio.CapacityLimiter(concurrency)

    async def worker(locale: str) -> None:
        async with limiter:
            current = meta.get(locale, {})
            print(f"  proposing {locale} ...", flush=True)
            try:
                p = await propose_locale(app, locale, current, features, model=model)
            except Exception as e:  # one locale failing shouldn't kill the run
                (out / f"{locale}.error.txt").write_text(repr(e))
                results[locale] = f"| {locale} | ERROR: {e} |  |  |"
                print(f"  {locale} FAILED: {e}", flush=True)
                return
            packed = budget.pack_keywords(locale, p.keyword_candidates, p.title, p.subtitle)
            analysis = analyze_keywords(locale, p.title, p.subtitle, packed.field)
            proposed_meta[locale] = {"name": p.title, "subtitle": p.subtitle}
            _write_locale(out, locale, p, packed, analysis, current)
            _why = p.keywords_why or p.title_why or []
            summary_why = (" ".join(_why) if isinstance(_why, list) else str(_why))[:80]
            results[locale] = (
                f"| {locale} | {len(p.title)}/30 · {len(p.subtitle)}/30 | "
                f"{packed.length}/100 {'OK' if analysis.ok else '⚠'} | {summary_why}… |"
            )
            print(f"  {locale} done", flush=True)

    async with anyio.create_task_group() as tg:
        for locale in locales:
            tg.start_soon(worker, locale)

    rows = [results[loc] for loc in locales if loc in results]
    leaks = lc.leak_warnings(list(proposed_meta), proposed_meta)
    (out / "leak_warnings.md").write_text(
        "# Same-language leak check (proposed)\n\n" + ("\n".join(f"- {w}" for w in leaks) or "- none")
    )

    summary = (
        f"# {app.name} ASO proposal — {date.today()}\n\n"
        f"Source-files scanned for honesty: {features.source_files_scanned}\n\n"
        "| Locale | Title/Sub | Keywords | Rationale |\n|---|---|---|---|\n"
        + "\n".join(rows)
        + "\n\nPer-locale detail + reasoning traces in this folder. Leak check: leak_warnings.md\n"
    )
    (out / "proposal.md").write_text(summary)
    print(f"\nWrote {out}")
    return out


def _write_locale(out: Path, locale: str, p: Proposal, packed, analysis, current: dict) -> None:
    payload = {
        "locale": locale,
        "current": {k: current.get(k) for k in ("name", "subtitle", "keywords")},
        "proposed": {
            "title": p.title,
            "subtitle": p.subtitle,
            "keywords": packed.field,
            "keyword_candidates": p.keyword_candidates,
            "dropped_overflow": packed.dropped,
        },
        "reasoning": {
            "title": p.title_why,
            "subtitle": p.subtitle_why,
            "keywords": p.keywords_why,
        },
        "validation": {
            "ok": analysis.ok,
            "issues": analysis.issues(),
            "title_len": len(p.title),
            "subtitle_len": len(p.subtitle),
            "keywords_len": packed.length,
        },
        "rejected_offlimits": p.rejected_offlimits,
    }
    (out / f"{locale}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    (out / f"{locale}.reasoning.md").write_text(
        f"# {locale} — reasoning trace\n\n" + "\n\n".join(p.reasoning_trace)
    )
