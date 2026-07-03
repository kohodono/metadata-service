"""App registry loader.

Reads `apps.toml` for non-secret config (app IDs, locales, source paths) and
resolves credentials from `.env` using a per-app prefix (e.g. WAVERATE_*).

.env lookup order per app named "waverate":
  WAVERATE_ASC_ISSUER_ID, WAVERATE_ASC_KEY_ID, WAVERATE_ASC_KEY_PATH  (or ASC_KEY inline PEM)
  ASC_SALES_AND_REPORTS_KEY_ID, ASC_SALES_AND_REPORTS_KEY  (optional App Analytics key)
  WAVERATE_APPFIGURES_PAT
  WAVERATE_APPLYRA_KEY
  SONAR_KEY (global) or WAVERATE_SONAR_KEY
  CLAUDE_CODE_OAUTH_TOKEN (global; from `claude setup-token`) — runs the agent on
    the Claude subscription instead of a paid API key

Global overrides (no app prefix) take precedence over per-app vars for ASC:
  ASC_KEY (inline PEM), ASC_KEY_ID, ASC_ISSUER_ID
"""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field, replace
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = REPO_ROOT / "apps.toml"

load_dotenv(REPO_ROOT / ".env")


@dataclass(frozen=True)
class Secrets:
    asc_issuer_id: str
    asc_key_id: str
    asc_key_path: Path | None = None
    asc_key_pem: str | None = None  # inline PEM takes precedence over path
    _appfigures_pat: str | None = field(default=None, compare=False, repr=False)
    _applyra_key: str | None = field(default=None, compare=False, repr=False)
    _sonar_key: str | None = field(default=None, compare=False, repr=False)
    # Claude subscription OAuth token (`claude setup-token`) for the agent SDK —
    # runs propose/describe on the subscription, not a paid API key.
    _claude_oauth_token: str | None = field(default=None, compare=False, repr=False)
    _openai_api_key: str | None = field(default=None, compare=False, repr=False)
    # Phase 3 write-back (App-Manager scoped key)
    asc_write_issuer_id: str | None = None
    asc_write_key_id: str | None = None
    asc_write_key_path: Path | None = None
    # Sales and Reports scoped key for App Analytics reports.
    asc_analytics_issuer_id: str | None = None
    asc_analytics_key_id: str | None = None
    asc_analytics_key_path: Path | None = None
    asc_analytics_key_pem: str | None = None

    def asc_private_key(self) -> str:
        if self.asc_key_pem:
            return self.asc_key_pem
        if self.asc_key_path:
            return Path(self.asc_key_path).read_text()
        raise RuntimeError(
            "No ASC key configured. Set ASC_KEY (inline PEM) or "
            "<APP>_ASC_KEY_PATH in .env"
        )

    def asc_analytics_private_key(self) -> str:
        if self.asc_analytics_key_pem:
            return self.asc_analytics_key_pem
        if self.asc_analytics_key_path:
            return Path(self.asc_analytics_key_path).read_text()
        return self.asc_private_key()

    def asc_analytics_credentials(self) -> tuple[str, str, str]:
        return (
            self.asc_analytics_issuer_id or self.asc_issuer_id,
            self.asc_analytics_key_id or self.asc_key_id,
            self.asc_analytics_private_key(),
        )

    def appfigures_pat(self) -> str | None:
        return self._appfigures_pat

    def applyra_key(self) -> str | None:
        return self._applyra_key

    def sonar_key(self) -> str | None:
        return self._sonar_key

    def claude_oauth_token(self) -> str | None:
        return self._claude_oauth_token

    def openai_api_key(self) -> str | None:
        return self._openai_api_key


@dataclass(frozen=True)
class AppConfig:
    name: str
    asc_app_id: str
    appfigures_product_id: str
    applyra_app_id: str
    bundle_id: str
    source_path: Path
    ios_glob: str
    android_glob: str
    locales: list[str]
    secrets: Secrets = field(repr=False)
    sonar_app_id: str = ""  # trysonar.app internal app uuid (live rank source)
    features_path: str = ""  # optional manual feature-inventory file (rel to repo root)


def _env(key: str) -> str | None:
    """Get an env var, stripping surrounding quotes if present."""
    v = os.environ.get(key)
    if v and len(v) >= 2 and v[0] in ('"', "'") and v[-1] == v[0]:
        v = v[1:-1]
    return v or None


def _load_secrets_from_env(app_name: str) -> Secrets:
    """Build a Secrets object from .env, using APP_NAME as the prefix.

    Per-app vars: <PREFIX>_ASC_ISSUER_ID, <PREFIX>_ASC_KEY_ID, <PREFIX>_ASC_KEY_PATH,
                  <PREFIX>_APPFIGURES_PAT, <PREFIX>_APPLYRA_KEY
    Global override: ASC_KEY (inline PEM), ASC_KEY_ID, ASC_ISSUER_ID
    Analytics override: ASC_SALES_AND_REPORTS_KEY/KEY_ID/KEY_PATH/ISSUER_ID
    """
    prefix = app_name.upper()

    asc_issuer = _env("ASC_ISSUER_ID") or _env(f"{prefix}_ASC_ISSUER_ID") or ""
    asc_key_id = _env("ASC_KEY_ID") or _env(f"{prefix}_ASC_KEY_ID") or ""
    asc_key_pem = _env("ASC_KEY")  # global inline PEM (from .env ASC_KEY block)
    asc_key_path_str = _env(f"{prefix}_ASC_KEY_PATH")
    analytics_key_path_str = _env("ASC_SALES_AND_REPORTS_KEY_PATH") or _env(
        f"{prefix}_ASC_SALES_AND_REPORTS_KEY_PATH"
    )

    return Secrets(
        asc_issuer_id=asc_issuer,
        asc_key_id=asc_key_id,
        asc_key_pem=asc_key_pem,
        asc_key_path=Path(asc_key_path_str) if asc_key_path_str else None,
        _appfigures_pat=_env(f"{prefix}_APPFIGURES_PAT"),
        _applyra_key=_env(f"{prefix}_APPLYRA_KEY"),
        _sonar_key=_env("SONAR_KEY") or _env(f"{prefix}_SONAR_KEY"),
        _claude_oauth_token=_env("CLAUDE_CODE_OAUTH_TOKEN") or _env(f"{prefix}_CLAUDE_CODE_OAUTH_TOKEN"),
        _openai_api_key=_env("OPENAI_API_KEY") or _env(f"{prefix}_OPENAI_API_KEY"),
        asc_analytics_issuer_id=(
            _env("ASC_SALES_AND_REPORTS_ISSUER_ID")
            or _env(f"{prefix}_ASC_SALES_AND_REPORTS_ISSUER_ID")
        ),
        asc_analytics_key_id=(
            _env("ASC_SALES_AND_REPORTS_KEY_ID") or _env(f"{prefix}_ASC_SALES_AND_REPORTS_KEY_ID")
        ),
        asc_analytics_key_path=Path(analytics_key_path_str) if analytics_key_path_str else None,
        asc_analytics_key_pem=(
            _env("ASC_SALES_AND_REPORTS_KEY") or _env(f"{prefix}_ASC_SALES_AND_REPORTS_KEY")
        ),
    )


@lru_cache(maxsize=1)
def _registry() -> dict[str, AppConfig]:
    data = tomllib.loads(REGISTRY_PATH.read_text())
    apps: dict[str, AppConfig] = {}
    for name, raw in data.items():
        if not isinstance(raw, dict) or "asc_app_id" not in raw:
            continue  # skip comment-only or non-app sections
        apps[name] = AppConfig(
            name=name,
            asc_app_id=raw["asc_app_id"],
            appfigures_product_id=raw["appfigures_product_id"],
            applyra_app_id=raw.get("applyra_app_id", ""),
            sonar_app_id=raw.get("sonar_app_id", ""),
            features_path=raw.get("features_path", ""),
            bundle_id=raw["bundle_id"],
            source_path=Path(raw["source_path"]),
            ios_glob=raw.get("ios_glob", ""),
            android_glob=raw.get("android_glob", ""),
            locales=list(raw.get("locales", [])),
            secrets=_load_secrets_from_env(name),
        )
    return apps


def load_app(name: str) -> AppConfig:
    apps = _registry()
    if name not in apps:
        raise KeyError(f"unknown app '{name}'. Known: {', '.join(sorted(apps))}")
    return apps[name]


def list_apps() -> list[str]:
    return sorted(_registry())
