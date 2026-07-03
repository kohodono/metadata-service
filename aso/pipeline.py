"""Propose pipeline: pull -> features -> per-locale agent propose -> engine
validate/pack -> write artifacts (proposal + reasoning trace + leak warnings).
"""

from __future__ import annotations

import json
import logging
import os
import shutil
from datetime import date
from pathlib import Path

import anyio

from aso.agent.audit import audit_locale
from aso.agent.describe import DESCRIPTION_LIMIT, Description, describe_locale
from aso.agent.inventory import build_inventory
from aso.agent.propose import Proposal, propose_locale, repair_locale
from aso.agent.tools import build_research_session
from aso.clients.asc_read import ASCReadClient
from aso.clients.asc_analytics import ASCAnalyticsClient, collect_asc_analytics_snapshot
from aso.config import REPO_ROOT, AppConfig
from aso.engine import budget
from aso.engine import locale_clusters as lc
from aso.engine.features import load_manual_inventory
from aso.engine.indexing import analyze_keywords
from aso.engine.measurement import build_measurement_plan
from aso.engine.protection import evaluate_protection
from aso.engine.policy import ensure_ranked_current_candidates
from aso.engine.validation import validate_proposal
from aso.legal import legal_labels_review_pending, strip_legal_block
from aso.locales import resolve_proposal_locales, same_language_siblings
from aso.measure import collect_keyword_evidence

log = logging.getLogger("aso.pipeline")


def run_dir(app: AppConfig) -> Path:
    d = REPO_ROOT / "runs" / app.name / date.today().isoformat()
    # One canonical run per app/day. A deliberate rerun replaces the earlier
    # attempt completely so stale locale/error artifacts cannot leak into it.
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True, exist_ok=True)
    return d


async def propose_all(
    app: AppConfig,
    locales: list[str] | None,
    model: str | None,
    concurrency: int = 4,
    out: Path | None = None,
    base_version: str | None = None,
    describe: bool = False,
) -> Path:
    out = out or run_dir(app)
    asc = ASCReadClient.for_app(app)
    asc_snapshot = asc.metadata_snapshot(app.asc_app_id, base_version)
    meta = asc_snapshot.metadata
    asc_source = asc_snapshot.source_json()
    requested_locales = locales
    locales = requested_locales or resolve_proposal_locales(app, meta)
    # en-US live description (legal block stripped) is the structure/style anchor
    # for generated descriptions; sibling text comes from the same `meta` fetch.
    exemplar = strip_legal_block((meta.get("en-US") or {}).get("description") or "")

    (out / "_run.json").write_text(
        json.dumps(
            {
                "app": app.name,
                "locales": locales,
                "requested_locales": requested_locales,
                "model": model,
                "provider": os.environ.get("ASO_LLM_PROVIDER", "anthropic"),
                "base_version": base_version,
                "asc_source": asc_source,
                "started": date.today().isoformat(),
            }
        )
    )

    log.info("run start: app=%s locales=%d %s model=%s concurrency=%d describe=%s → %s",
             app.name, len(locales), locales, model or "default", concurrency, describe, out)

    manual = None
    if app.features_path:
        fp = Path(app.features_path)
        manual = load_manual_inventory(fp if fp.is_absolute() else REPO_ROOT / fp)
    if manual is not None:
        features = manual
        log.info("feature inventory: loaded manual file %s (core=%r, %d ships, %d off-limits)",
                 app.features_path, features.core, len(features.ships), len(features.off_limits))
    else:
        log.info("building feature inventory (agent reads app source)…")
        features = await build_inventory(app, model=model)
        log.info("feature inventory: core=%r ships=%s off_limits=%s (%d files)",
                 features.core, features.ships, features.off_limits, features.source_files_scanned)
    (out / "features.json").write_text(json.dumps(features.as_json(), ensure_ascii=False, indent=2))
    (out / "features.md").write_text(
        f"# {app.name} feature inventory — {date.today()}\n\n{features.as_prompt_block()}\n"
    )
    log.info("collecting ASC analytics baseline…")
    analytics = collect_asc_analytics_snapshot(
        ASCAnalyticsClient.for_app(app),
        app.asc_app_id,
        ensure_report_request=True,
    )
    if analytics.source_errors:
        log.warning("analytics baseline had errors: %s", "; ".join(analytics.source_errors))
    (out / "analytics_baseline.json").write_text(json.dumps(analytics.as_json(), ensure_ascii=False, indent=2))

    proposed_meta: dict[str, dict] = {}
    descriptions: dict[str, Description] = {}
    results: dict[str, str] = {}  # locale -> summary row
    statuses: dict[str, str] = {}
    limiter = anyio.CapacityLimiter(concurrency)

    async def worker(locale: str) -> None:
        async with limiter:
            current = meta.get(locale, {})
            research = build_research_session(app, locale, current, features)
            log.info("[%s] ── start (initial_metadata=%s)", locale, _is_initial_metadata(current))
            try:
                p = await propose_locale(
                    app, locale, current, features, model=model,
                    asc_source=asc_source, research_session=research,
                )
            except Exception as e:  # one locale failing shouldn't kill the run
                (out / f"{locale}.error.txt").write_text(repr(e))
                results[locale] = f"| {locale} | ERROR: {e} |  |  |"
                statuses[locale] = "error"
                log.error("[%s] FAILED: %s", locale, e)
                return
            async def evaluate(candidate: Proposal):
                evidence, source_errors = await collect_keyword_evidence(
                    app, locale, research_session=research
                )
                candidate.keyword_candidates = ensure_ranked_current_candidates(
                    locale=locale,
                    current_keyword_field=current.get("keywords") or "",
                    proposed_title=candidate.title,
                    proposed_subtitle=candidate.subtitle,
                    candidates=candidate.keyword_candidates,
                    evidence=evidence,
                )
                packed = budget.pack_keywords(
                    locale, candidate.keyword_candidates, candidate.title, candidate.subtitle
                )
                analysis = analyze_keywords(locale, candidate.title, candidate.subtitle, packed.field)
                try:
                    audit = await audit_locale(
                        app, locale, features,
                        {"title": candidate.title, "subtitle": candidate.subtitle, "keywords": packed.field},
                        model=model,
                    )
                    if not audit.ok:
                        log.warning("[%s] audit flagged — title=%s keywords=%s",
                                    locale, audit.title_issues or "ok", audit.keyword_issues or "ok")
                except Exception as e:
                    audit = None
                    log.warning("[%s] audit unavailable: %s", locale, e)
                protection = evaluate_protection(
                    locale=locale,
                    current_keyword_field=current.get("keywords") or "",
                    proposed_title=candidate.title,
                    proposed_subtitle=candidate.subtitle,
                    proposed_keyword_field=packed.field,
                    evidence=evidence,
                    source_errors=source_errors,
                )
                measurement = build_measurement_plan(
                    locale=locale,
                    current_keyword_field=current.get("keywords") or "",
                    proposed_keyword_field=packed.field,
                    evidence=evidence,
                    source_errors=source_errors,
                )
                validation = validate_proposal(
                    locale=locale,
                    declared_locale=candidate.declared_locale,
                    title=candidate.title,
                    subtitle=candidate.subtitle,
                    keyword_candidates=candidate.keyword_candidates,
                    keyword_field=packed.field,
                    keyword_analysis=analysis,
                    protection=protection,
                    audit=audit,
                    is_initial_metadata=_is_initial_metadata(current),
                )
                return packed, validation, protection, measurement, audit

            packed, validation, protection, measurement, audit = await evaluate(p)
            repaired = False
            original_issues = list(validation.issues)
            if not validation.ok:
                log.warning("[%s] proposal invalid; attempting one repair: %s",
                            locale, "; ".join(validation.issues))
                try:
                    p = await repair_locale(
                        app, locale, current, features, p, validation.issues,
                        research.as_json(), model=model, asc_source=asc_source,
                    )
                    packed, validation, protection, measurement, audit = await evaluate(p)
                    repaired = True
                except Exception as e:
                    log.warning("[%s] repair unavailable: %s", locale, e)

            if validation.ok:
                proposed_meta[locale] = {"name": p.title, "subtitle": p.subtitle}
            if protection.review_required:
                log.warning("[%s] protection: review required — %s", locale, "; ".join(protection.issues()))
            if not validation.ok:
                log.warning("[%s] validation issues: %s", locale, "; ".join(validation.issues))

            # Generate a description for new locales (no live metadata) and for any
            # explicitly-requested locale (on-demand refresh). Opt-in via `describe`.
            description = None
            explicitly_requested = bool(requested_locales) and locale in requested_locales
            if validation.ok and describe and (_is_initial_metadata(current) or explicitly_requested):
                log.info("[%s] describing…", locale)
                # Draw siblings from ALL live locales (+ the run set), not just the
                # requested subset — e.g. zh-Hant's zh-Hans anchor may not be in the run.
                sibling_pool = sorted(set(meta) | set(locales))
                siblings = {s: meta.get(s, {}) for s in same_language_siblings(locale, sibling_pool)}
                try:
                    description = await describe_locale(
                        app, locale, current, features,
                        siblings=siblings,
                        exemplar=exemplar,
                        proposed={"title": p.title, "subtitle": p.subtitle, "keywords": packed.field},
                        model=model,
                    )
                    descriptions[locale] = description
                except Exception as e:  # description failure shouldn't kill the locale
                    (out / f"{locale}.describe.error.txt").write_text(repr(e))
                    log.error("[%s] describe FAILED: %s", locale, e)

            _write_locale(
                out, locale, p, packed, validation, protection, measurement, current,
                description, audit, asc_source=asc_source, research=research.as_json(),
                repaired=repaired, original_issues=original_issues,
            )
            _why = p.keywords_why or p.title_why or []
            summary_why = (" ".join(_why) if isinstance(_why, list) else str(_why))[:80]
            results[locale] = (
                f"| {locale} | {len(p.title)}/30 · {len(p.subtitle)}/30 | "
                f"{packed.length}/100 {'OK' if validation.ok else '⚠'} | {summary_why}… |"
            )
            statuses[locale] = "valid" if validation.ok else "rejected"
            log.info("[%s] ✓ done (%s)", locale, "valid" if validation.ok else "rejected")

    async with anyio.create_task_group() as tg:
        for locale in locales:
            tg.start_soon(worker, locale)

    if descriptions:
        blocks = []
        for loc in locales:
            d = descriptions.get(loc)
            if not d:
                continue
            flags = []
            if not d.within_limit:
                flags.append(f"OVER LIMIT {d.length}/{DESCRIPTION_LIMIT}")
            if legal_labels_review_pending(loc):
                flags.append("legal labels REVIEW PENDING")
            flag = ("  ⚠ " + " · ".join(flags)) if flags else ""
            blocks.append(f"## {loc} ({d.length} chars){flag}\n\n```\n{d.full}\n```")
        (out / "descriptions.md").write_text(
            f"# {app.name} generated descriptions — {date.today()}\n\n" + "\n\n".join(blocks) + "\n"
        )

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
    failed = [loc for loc in locales if statuses.get(loc) == "error"]
    rejected = [loc for loc in locales if statuses.get(loc) == "rejected"]
    valid = [loc for loc in locales if statuses.get(loc) == "valid"]
    log.info("run complete: %d valid, %d rejected, %d failed / %d locales%s → %s",
             len(valid), len(rejected), len(failed), len(locales),
             (" (failed: " + ", ".join(failed) + ")") if failed else "", out)
    return out


def _write_locale(
    out: Path,
    locale: str,
    p: Proposal,
    packed,
    validation,
    protection,
    measurement,
    current: dict,
    description: Description | None = None,
    audit=None,
    *,
    asc_source: dict | None = None,
    research: dict | None = None,
    repaired: bool = False,
    original_issues: list[str] | None = None,
) -> None:
    payload = {
        "locale": locale,
        "status": "valid" if validation.ok else "rejected",
        "lifecycle": {
            "stage": "proposed" if validation.ok else "rejected",
            "applied_to_app_store": False,
            "measurement_eligible": False,
        },
        "asc_source": asc_source or {},
        "research_sources": research or {},
        "repair": {
            "attempted": repaired,
            "original_issues": original_issues or [],
        },
        "declared_locale": p.declared_locale,
        "is_initial_metadata": _is_initial_metadata(current),
        "current": {k: current.get(k) for k in ("name", "subtitle", "keywords")},
        "proposed": {
            "title": p.title,
            "subtitle": p.subtitle,
            "keywords": packed.field,
            "keyword_candidates": p.keyword_candidates,
            "dropped_overflow": packed.dropped,
            "description": description.full if description else None,
        },
        "reasoning": {
            "title": p.title_why,
            "subtitle": p.subtitle_why,
            "keywords": p.keywords_why,
            "description": description.why if description else [],
        },
        "description_meta": {
            "length": description.length,
            "within_limit": description.within_limit,
            "legal_labels_review_pending": legal_labels_review_pending(locale),
        } if description else None,
        "validation": {
            "ok": validation.ok,
            "issues": validation.issues,
            "hard_blockers": validation.hard_blockers,
            "review_required": validation.review_required,
            "warnings": validation.warnings,
            "title_len": validation.title_len,
            "subtitle_len": validation.subtitle_len,
            "keywords_len": validation.keywords_len,
        },
        "protection": protection.as_json(),
        "measurement": measurement.as_json(),
        "audit": audit.as_json() if audit else None,
        "rejected_offlimits": p.rejected_offlimits,
    }
    (out / f"{locale}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    (out / f"{locale}.reasoning.md").write_text(
        f"# {locale} — reasoning trace\n\n" + "\n\n".join(p.reasoning_trace)
    )


def _is_initial_metadata(current: dict) -> bool:
    return not any(current.get(k) for k in ("name", "subtitle", "keywords"))
