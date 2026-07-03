"""Feature-inventory agent: read the app's real source, build an honest inventory.

Replaces the old regex grep. An agent lists + reads the app's source files (via
provider-neutral source tools scoped to `app.source_path`) and decides — semantically —
what the app ships, what it clearly lacks, and its honest core category. Runs once per run;
the result feeds every per-locale propose/audit agent. Provider-agnostic.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from aso.agent.propose import _parse_json
from aso.agent.provider import ToolSpec, get_provider
from aso.config import AppConfig
from aso.engine.features import FeatureInventory

log = logging.getLogger("aso.inventory")

_PROMPT = (Path(__file__).parent / "prompts" / "inventory.md").read_text()

MAX_FILES = 800
MAX_FILE_CHARS = 24_000


def _source_files(app: AppConfig) -> list[Path]:
    root = app.source_path
    out: list[Path] = []
    for glob in (app.ios_glob, app.android_glob):
        if glob:
            out.extend(p for p in root.glob(glob) if p.is_file())
    seen: set[Path] = set()
    uniq: list[Path] = []
    for p in out:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    return uniq[:MAX_FILES]


def build_source_tools(app: AppConfig) -> list[ToolSpec]:
    """Provider-neutral read-only source tools scoped to the app's source root."""
    root = app.source_path.resolve()
    rel = [str(p.resolve().relative_to(root)) for p in _source_files(app)]

    async def list_source_files(args) -> str:
        return json.dumps({"root": str(root), "count": len(rel), "files": rel}, ensure_ascii=False)

    async def read_source_file(args) -> str:
        target = (root / str(args.get("path") or "")).resolve()
        if root not in target.parents and target != root:
            return "error: path outside source root"
        if not target.is_file():
            return "error: not a file"
        try:
            return target.read_text(errors="ignore")[:MAX_FILE_CHARS]
        except OSError as e:
            return f"error: {e}"

    return [
        ToolSpec("list_source_files", "List the app's source files (relative paths). No arguments.",
                 {}, list_source_files),
        ToolSpec("read_source_file", "Read one source file by its relative path (from list_source_files).",
                 {"path": str}, read_source_file),
    ]


async def build_inventory(app: AppConfig, model: str | None = None) -> FeatureInventory:
    """Agent-built honest feature inventory (reads the app source)."""
    tools = build_source_tools(app)
    n_files = len(_source_files(app))
    prompt = (
        f"App: {app.name} (bundle {app.bundle_id}).\n"
        f"{n_files} source files are available via the tools. Explore them, then output "
        f"the honest feature inventory as the JSON block."
    )
    result = await get_provider(app).run(
        system_prompt=_PROMPT, user_prompt=prompt, tools=tools, model=model, max_turns=20, label="inventory",
    )
    try:
        data = _parse_json(result.final_text)
    except Exception as e:
        raise ValueError(f"inventory JSON parse failed: {e} | raw: {result.final_text[-400:]!r}") from e
    return build_inventory_from_json(data, source_files_scanned=n_files)


def build_inventory_from_json(data: dict, source_files_scanned: int = 0) -> FeatureInventory:
    """Pure: turn parsed agent JSON into a FeatureInventory (offline-testable)."""
    inv = FeatureInventory.from_json(data or {})
    inv.source_files_scanned = source_files_scanned or inv.source_files_scanned
    return inv
