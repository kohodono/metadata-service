"""Feature inventory — the honest capability ground truth.

Built by an agent that reads the app's REAL source (see `aso/agent/inventory.py`),
not by regex/grep: deciding what a codebase ships, and judging whether a keyword
honestly maps to it, is semantic, multilingual work the agent does. This module
only holds the data structure the agent fills and the prompt block the other
agents consume. Honesty enforcement on proposals is the auditor agent
(`aso/agent/audit.py`), not a regex post-check.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class FeatureInventory:
    ships: list[str] = field(default_factory=list)        # capabilities actually present
    off_limits: list[str] = field(default_factory=list)   # capability classes the app lacks
    core: str = ""                                         # honest positioning ("what the app IS")
    seed_hints: list[str] = field(default_factory=list)    # locale-neutral head terms for discovery
    evidence: dict[str, str] = field(default_factory=dict) # capability -> file:symbol seen in source
    source_files_scanned: int = 0
    notes: list[str] = field(default_factory=list)

    def as_prompt_block(self) -> str:
        ships = "\n".join(f"- {s}" for s in self.ships) or "- (none detected)"
        off = "\n".join(f"- {o}" for o in self.off_limits) or "- (none confirmed)"
        return (
            f"## Core category (honest positioning — what the app IS)\n"
            f"{self.core or '(unspecified)'}\n\n"
            f"## Features that SHIP (honest to claim)\n{ships}\n\n"
            f"## OFF-LIMITS — capabilities the app does NOT have, never claim these\n{off}"
        )

    def as_json(self) -> dict:
        return {
            "core": self.core,
            "ships": self.ships,
            "off_limits": self.off_limits,
            "seed_hints": self.seed_hints,
            "evidence": self.evidence,
            "source_files_scanned": self.source_files_scanned,
            "notes": self.notes,
        }

    @classmethod
    def from_json(cls, d: dict | None) -> "FeatureInventory":
        d = d or {}
        return cls(
            ships=list(d.get("ships") or []),
            off_limits=list(d.get("off_limits") or []),
            core=str(d.get("core") or ""),
            seed_hints=list(d.get("seed_hints") or []),
            evidence=dict(d.get("evidence") or {}),
            source_files_scanned=int(d.get("source_files_scanned") or 0),
            notes=list(d.get("notes") or []),
        )


def load_manual_inventory(path: Path) -> FeatureInventory | None:
    """Load a hand-maintained inventory file, or None if it's missing/unreadable.

    Lets a run pin the feature inventory (and skip the inventory agent) while honesty
    gating stays agent-driven. JSON keys ignore a leading `_comment`.
    """
    if not path or not path.exists():
        return None
    try:
        return FeatureInventory.from_json(json.loads(path.read_text()))
    except (OSError, json.JSONDecodeError):
        return None
