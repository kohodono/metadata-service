"""Deterministic feature inventory — the honesty gate.

Greps the app's real source for capability signals and confirms which off-limits
classes are genuinely absent. This is fed to the agent as ground truth so it
cannot propose keywords for features the app doesn't ship, and a post-check
rejects any that slip through.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from aso.config import AppConfig

# signal -> regex that, if found in source, means the feature ships
_SHIPS = {
    "offline mode": r"\boffline\b",
    "calculator": r"[Cc]alculator",
    "rate history charts": r"\b(chart|history|sparkline)\b",
    "customizable currency list": r"\b(SavedCurrency|favorite|reorder)\b",
    "premium / subscription": r"\b(subscription|paywall|premium)\b",
}

# class -> regex; if NONE found, the class is confirmed off-limits
_OFF_LIMITS = {
    "crypto / bitcoin": r"\b(crypto|bitcoin|btc|ethereum)\b",
    "forex / trading / stocks": r"\b(forex|trading|stocks?|invest)\b",
    "money transfer / remittance": r"\b(remittance|wire transfer|send money|transfer money)\b",
    "widgets": r"\bWidgetKit\b|\bWidget\b",
    "watch app": r"\bWKInterface|watchOS\b",
    "push alerts / notifications": r"\bUNUserNotification|UNNotification\b",
}


@dataclass
class FeatureInventory:
    ships: list[str] = field(default_factory=list)
    off_limits: list[str] = field(default_factory=list)
    source_files_scanned: int = 0

    def as_prompt_block(self) -> str:
        ships = "\n".join(f"- {s}" for s in self.ships) or "- (none detected)"
        off = "\n".join(f"- {o}" for o in self.off_limits) or "- (none confirmed)"
        return (
            f"## Features that SHIP (honest to claim)\n{ships}\n\n"
            f"## OFF-LIMITS — verified absent, never propose keywords for these\n{off}"
        )


def build_inventory(app: AppConfig) -> FeatureInventory:
    files = _source_files(app)
    blob = "\n".join(_read(f) for f in files)
    ships = [name for name, pat in _SHIPS.items() if re.search(pat, blob)]
    off_limits = [name for name, pat in _OFF_LIMITS.items() if not re.search(pat, blob, re.IGNORECASE)]
    return FeatureInventory(ships=ships, off_limits=off_limits, source_files_scanned=len(files))


def _source_files(app: AppConfig) -> list[Path]:
    root = app.source_path
    if not app.ios_glob:
        return []
    return [p for p in root.glob(app.ios_glob) if p.is_file()][:600]


def _read(p: Path) -> str:
    try:
        return p.read_text(errors="ignore")
    except OSError:
        return ""
