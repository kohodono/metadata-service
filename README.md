# aso-service

Multi-app App Store Optimization service. Research keywords per locale, propose
metadata, show a diff, and (on approval) push it to App Store Connect — with the
mechanical correctness (dedup, char budgeting, locale clustering, feature
honesty) enforced in code and the per-locale strategy decided by an agent whose
reasoning is surfaced.

Local-first, Python. Apps are configured in `apps.toml`; the agent reads each
app's source (`source_path`) to build an honest feature inventory.

## Status

**Phase 1 — engine + read clients (in progress)**

Built & verified against live Waverate data:
- `aso/config.py` — app registry + secret resolution (`apps.toml`).
- `aso/clients/asc_read.py` — read-only App Store Connect client (GET-only).
- `aso/clients/appfigures_client.py` — rank discovery (ranked terms + 14d delta).
- `aso/engine/indexing.py` — Apple's indexed surface as enforced rules:
  title/subtitle overlap, singular/plural stem dupes, multi-word waste, char
  cap. Snowball stemming for Latin/Cyrillic; substring/exact for CJK; guarded
  against over-stemming.
- `aso/engine/locale_clusters.py` — same-language clustering + leak detection
  (catches niche copy in one variant, e.g. en-CA "CAD & USD", leaking to that
  language's users in other storefronts).
- `aso/engine/budget.py` — keyword-field packer (dedupe + KEI-ordered best-fit).

Remaining in Phase 1:
- `aso/engine/candidates.py` — per-locale candidate universe (features + Appfigures
  discovery + competitors), scored by Applyra KEI.
- Agent reasoning step (Claude Agent SDK, subscription auth) — calls Applyra via
  MCP for KEI, decides title/subtitle framing per locale, emits reasoning traces.
- `aso/pipeline.py` + `aso/cli.py` — `aso run --app waverate --stage propose`.

Later phases: web UI, write-back (needs App-Manager ASC key), tracking/measurement,
server deploy, Android.

## Dev

```bash
uv venv && uv pip install -e ".[dev]"
uv run pytest -q
```
