# aso-service

Multi-app App Store Optimization service. Research keywords per locale, propose
metadata, and show a reviewable diff — with the
mechanical correctness (dedup, char budgeting, locale clustering, feature
honesty) enforced in code and the per-locale strategy decided by an agent whose
reasoning is surfaced.

Local-first, Python. Apps are configured in `apps.toml`; the agent reads each
app's source (`source_path`) to build an honest feature inventory.

## Status

**Current — read/research/propose/review; no App Store write-back yet**

Built & verified against live Waverate data:
- `aso/config.py` — app registry + secret resolution (`apps.toml`).
- `aso/clients/asc_read.py` — read-only App Store Connect client (GET-only).
- `aso/clients/appfigures_client.py` — rank discovery (ranked terms + 14d delta).
- `aso/clients/sonar_client.py` — Sonar keyword research plus explicitly separated
  ranked-search and tracked-only terms. Neither is treated as installed metadata.
- `aso/engine/indexing.py` — Apple's indexed surface as enforced rules:
  title/subtitle overlap, singular/plural stem dupes, multi-word waste, char
  cap. Snowball stemming for Latin/Cyrillic; substring/exact for CJK; guarded
  against over-stemming.
- `aso/engine/locale_clusters.py` — same-language clustering + leak detection
  (catches niche copy in one variant, e.g. en-CA "CAD & USD", leaking to that
  language's users in other storefronts).
- `aso/engine/budget.py` — keyword-field packer (dedupe + priority-ordered best-fit).

- `aso/engine/discovery.py` — balanced per-locale candidate universe from ASC
  metadata, honest feature seeds, explicit exploration, and Sonar suggestions.
- Judgment-first agent flow (Opus by default; strong OpenAI model selectable):
  propose → deterministic policy/audit/validation → one repair → valid or rejected.
  Invalid proposals remain visible for diagnosis but cannot be copied from the UI.
- App Store Connect baselines record the exact version/state. With no explicit
  `--base-version`, the live version is selected; drafts require an explicit choice.
- `aso/pipeline.py` + `aso/cli.py` — `aso run --app waverate --stage propose`.

Later phases: guarded write-back (needs App-Manager ASC key), applied-change lifecycle,
production measurement, server deploy, Android.

## Dev

```bash
uv venv && uv pip install -e ".[dev]"
uv run pytest -q
```

## Agent auth (subscription, no paid API)

The propose/describe steps run the official **Claude Agent SDK**, which spawns the
bundled official `claude` CLI on your **Claude subscription** (Pro/Max) — not a
paid API key. Set it up once:

```bash
claude setup-token        # in a plain terminal, logged into your subscription
# copy the token into .env (gitignored):
#   CLAUDE_CODE_OAUTH_TOKEN=...
```

With that set, `aso run` / `aso web` authenticate on the subscription from any
shell. Without it, the SDK falls back to your ambient `claude` login — which works
from a **plain terminal** but **fails with HTTP 401 inside a Claude Code session**
(nested OAuth handshake). Either way, do **not** set `ANTHROPIC_API_KEY` unless you
want paid per-token billing.

Ban-safety: this uses the *official* SDK + CLI (the sanctioned "OAuth with Claude
Code itself" path), so the integration type is fine; the only real risk is
fair-use **volume**. Keep `--concurrency` low (default 2) and run on demand, not in
a tight loop.
