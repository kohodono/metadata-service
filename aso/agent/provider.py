"""Provider-neutral agent interface.

Lets the propose/inventory/audit/describe agents run on either backend:
- Anthropic `claude_agent_sdk` (runs the bundled CLI on the Claude subscription — free),
- OpenAI `openai-agents` (paid API key).

Each provider drives its OWN native agentic SDK; this module only defines the seam:
a provider-neutral ToolSpec, a result type, and an AgentProvider base that owns the
bounded transient-retry loop. Tool definitions (aso/agent/tools.py, inventory.py) and the
JSON parsing in the callers are unchanged across providers.
"""

from __future__ import annotations

import logging
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Awaitable, Callable

import anyio

log = logging.getLogger("aso.agent")

# Transient upstream errors worth retrying (rate-limit / overload / 5xx), shared by both
# providers (the Anthropic CLI reports these as api_error_status; OpenAI raises typed errors).
TRANSIENT_STATUSES = {429, 500, 502, 503, 504, 529}
MAX_ATTEMPTS = 3
RETRY_BASE_SECONDS = 5


class TransientAgentError(RuntimeError):
    """Agent run failed with a retryable upstream error (429/5xx)."""

    def __init__(self, status: int | None, detail: str):
        self.status = status
        super().__init__(detail)


@dataclass
class ToolSpec:
    """A provider-neutral tool. Handler takes the parsed args dict, returns a text payload.

    `params` maps arg name -> python type ({} = no args); each provider builds its own
    schema from it (Anthropic @tool dict, OpenAI JSON schema).
    """
    name: str
    description: str
    params: dict[str, type]
    handler: Callable[[dict], Awaitable[str]]


@dataclass
class AgentResult:
    final_text: str
    trace: list[str] = field(default_factory=list)


def short(text, n: int = 160) -> str:
    text = str(text).replace("\n", " ")
    return text if len(text) <= n else text[:n] + "…"


class AgentProvider(ABC):
    """Base provider: owns the retry loop; subclasses implement a single attempt."""

    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    async def _run_once(
        self, *, system_prompt: str, user_prompt: str, tools: list[ToolSpec],
        model: str | None, max_turns: int, label: str,
    ) -> AgentResult: ...

    async def run(
        self, *, system_prompt: str, user_prompt: str, tools: list[ToolSpec] | None = None,
        model: str | None = None, max_turns: int = 8, label: str = "agent",
    ) -> AgentResult:
        tools = tools or []
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                log.info("[%s] %s agent attempt %d/%d", label, self.name, attempt, MAX_ATTEMPTS)
                return await self._run_once(
                    system_prompt=system_prompt, user_prompt=user_prompt, tools=tools,
                    model=model, max_turns=max_turns, label=label,
                )
            except TransientAgentError as e:
                if attempt >= MAX_ATTEMPTS:
                    log.error("[%s] giving up after %d attempts: %s", label, MAX_ATTEMPTS, e)
                    raise
                delay = RETRY_BASE_SECONDS * 2 ** (attempt - 1)
                log.warning("[%s] transient error (status=%s); retry %d/%d in %ds",
                            label, e.status, attempt + 1, MAX_ATTEMPTS, delay)
                await anyio.sleep(delay)
        raise AssertionError("unreachable")  # loop returns or raises


def get_provider(app) -> AgentProvider:
    """Select the agent backend from ASO_LLM_PROVIDER (default 'anthropic', the free path).

    Lazy-imports the chosen provider so only the selected SDK must be installed.
    """
    name = (os.environ.get("ASO_LLM_PROVIDER") or "anthropic").strip().lower()
    if name in ("openai", "oai", "gpt"):
        from aso.agent.providers.openai import OpenAIProvider
        return OpenAIProvider(app)
    from aso.agent.providers.anthropic import AnthropicProvider
    return AnthropicProvider(app)
