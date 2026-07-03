"""OpenAI provider — runs the agent on OpenAI's `openai-agents` SDK (paid API key).

ToolSpecs become custom `FunctionTool`s; the agent loop is `Runner.run(..., max_turns)`.
Auth is OPENAI_API_KEY (this path is pay-per-token — see provider.get_provider; Anthropic
is the free default). Model defaults to an economy/mini tier, overridable via
ASO_OPENAI_MODEL.
"""

from __future__ import annotations

import json
import logging
import os
import re

import openai
from agents import Agent, FunctionTool, ModelSettings, Runner
from agents.exceptions import MaxTurnsExceeded, ModelBehaviorError, ModelRefusalError
from agents.items import ItemHelpers

try:  # reasoning-summary settings (optional)
    from openai.types.shared import Reasoning
except Exception:  # pragma: no cover
    Reasoning = None

from aso.agent.provider import (
    TRANSIENT_STATUSES,
    AgentProvider,
    AgentResult,
    ToolSpec,
    TransientAgentError,
    short,
)
from aso.config import AppConfig

try:  # available in recent openai-agents; optional
    from agents import set_default_openai_key as _set_default_openai_key
except Exception:  # pragma: no cover
    _set_default_openai_key = None

log = logging.getLogger("aso.agent")

DEFAULT_OPENAI_MODEL = "gpt-5.4"  # judgment-first default; override with ASO_OPENAI_MODEL
_CLAUDE_ALIASES = {"sonnet", "opus", "haiku"}  # passed-through Claude aliases to ignore

_JSON_TYPE = {str: "string", int: "integer", float: "number", bool: "boolean"}


def _is_reasoning(model: str) -> bool:
    """True for OpenAI reasoning models (gpt-5* non-chat, o-series) — they emit a
    reasoning summary we can capture as THINK. gpt-4.1/4o do NOT reason."""
    m = (model or "").lower()
    if "chat" in m:  # gpt-5*-chat-latest are non-reasoning chat variants
        return False
    return m.startswith("gpt-5") or bool(re.match(r"^o[1-9]", m))


def _reasoning_text(raw) -> str:
    parts = []
    for s in (getattr(raw, "summary", None) or []):
        if getattr(s, "text", None):
            parts.append(s.text)
    for c in (getattr(raw, "content", None) or []):
        if getattr(c, "text", None):
            parts.append(c.text)
    return " ".join(parts).strip()


def _trace_from_items(items) -> list[str]:
    """Reconstruct a reasoning/tool trace from the run's items.

    Captures reasoning (o-series only), tool calls + args, and intermediate assistant
    text — but drops the trailing final-answer message (it's stored as raw_text).
    """
    trace: list[str] = []
    for it in items or []:
        t = getattr(it, "type", "")
        if t == "reasoning_item":
            txt = _reasoning_text(getattr(it, "raw_item", None))
            if txt:
                trace.append("THINK: " + txt)
        elif t == "tool_call_item":
            raw = getattr(it, "raw_item", None)
            name = getattr(raw, "name", "tool")
            args = getattr(raw, "arguments", "") or ""
            trace.append(f"TOOL: {name} {args}")
        elif t == "message_output_item":
            txt = (ItemHelpers.text_message_output(it) or "").strip()
            if txt:
                trace.append("TEXT: " + txt)
    if trace and trace[-1].startswith("TEXT: "):
        trace.pop()  # the final answer message — already kept as final_text
    return trace


def _params_schema(params: dict[str, type]) -> dict:
    """Strict JSON schema from {name: pytype}. All props required, no extras (SDK requires it)."""
    props = {name: {"type": _JSON_TYPE.get(t, "string")} for name, t in params.items()}
    return {
        "type": "object",
        "properties": props,
        "required": list(params.keys()),
        "additionalProperties": False,
    }


class OpenAIProvider(AgentProvider):
    def __init__(self, app: AppConfig):
        self.app = app

    @property
    def name(self) -> str:
        return "openai"

    def _model(self, requested: str | None = None) -> str:
        # honor a run-passed OpenAI model (e.g. from the web UI); ignore Claude aliases
        if requested and requested.lower() not in _CLAUDE_ALIASES and not requested.lower().startswith("claude"):
            return requested
        return os.environ.get("ASO_OPENAI_MODEL") or DEFAULT_OPENAI_MODEL

    def _ensure_auth(self) -> None:
        key = self.app.secrets.openai_api_key() or os.environ.get("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("OPENAI_API_KEY not set (required for ASO_LLM_PROVIDER=openai)")
        os.environ["OPENAI_API_KEY"] = key
        if _set_default_openai_key:
            _set_default_openai_key(key)

    def _function_tool(self, spec: ToolSpec, label: str) -> FunctionTool:
        async def on_invoke(_ctx, args_str: str):
            try:
                args = json.loads(args_str) if args_str else {}
            except json.JSONDecodeError:
                args = {}
            log.info("[%s] tool → %s %s", label, spec.name, short(args_str))
            return await spec.handler(args)

        return FunctionTool(
            name=spec.name,
            description=spec.description,
            params_json_schema=_params_schema(spec.params),
            on_invoke_tool=on_invoke,
            strict_json_schema=True,
        )

    async def _run_once(self, *, system_prompt, user_prompt, tools, model, max_turns, label) -> AgentResult:
        self._ensure_auth()
        model_id = self._model(model)
        ft = [self._function_tool(t, label) for t in tools]
        # Batch tool calls in one turn (like Claude); ask reasoning models for a summary.
        reasoning = Reasoning(summary="auto") if (_is_reasoning(model_id) and Reasoning) else None
        ms = ModelSettings(parallel_tool_calls=True, reasoning=reasoning)
        agent = Agent(name=label, instructions=system_prompt, tools=ft, model=model_id, model_settings=ms)

        try:
            result = await Runner.run(agent, user_prompt, max_turns=max_turns)
        except MaxTurnsExceeded as e:
            raise RuntimeError(f"openai agent hit max_turns={max_turns}: {e}") from e
        except (openai.RateLimitError, openai.InternalServerError,
                openai.APITimeoutError, openai.APIConnectionError) as e:
            raise TransientAgentError(getattr(e, "status_code", None), f"openai transient: {e}") from e
        except openai.APIStatusError as e:
            status = getattr(e, "status_code", None)
            if status in TRANSIENT_STATUSES:
                raise TransientAgentError(status, f"openai {status}: {e}") from e
            raise RuntimeError(f"openai api error {status}: {e}") from e
        except (ModelBehaviorError, ModelRefusalError) as e:
            raise RuntimeError(f"openai model error: {e}") from e

        final = str(result.final_output or "")
        trace = _trace_from_items(getattr(result, "new_items", None))
        n_tools = sum(1 for t in trace if t.startswith("TOOL: "))
        log.info("[%s] agent finished: tools=%s steps=%s model=%s", label, n_tools, len(trace), model_id)
        return AgentResult(final_text=final, trace=trace)
