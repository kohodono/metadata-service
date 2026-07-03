"""Anthropic provider — runs the agent on the Claude subscription via claude_agent_sdk.

This wraps the original (pre-abstraction) loop: ToolSpecs become an in-process MCP server,
auth is the subscription OAuth token (no paid API), and the trailing ResultMessage is
inspected so an upstream failure surfaces its real HTTP status. Default provider (free).
"""

from __future__ import annotations

import json
import logging

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    TextBlock,
    ThinkingBlock,
    ToolUseBlock,
    create_sdk_mcp_server,
    query,
    tool,
)

from aso.agent.provider import (
    TRANSIENT_STATUSES,
    AgentProvider,
    AgentResult,
    ToolSpec,
    TransientAgentError,
    short,
)
from aso.config import AppConfig

log = logging.getLogger("aso.agent")


def agent_env(app: AppConfig) -> dict[str, str]:
    """Subscription auth for the SDK subprocess (CLAUDE_CODE_OAUTH_TOKEN), no paid API.

    Never sets ANTHROPIC_API_KEY. Empty dict → falls back to the ambient `claude` login.
    """
    token = app.secrets.claude_oauth_token()
    return {"CLAUDE_CODE_OAUTH_TOKEN": token} if token else {}


def _error_from_result(result) -> Exception | None:
    """Map a CLI ResultMessage to a structured exception, or None if clean."""
    if not getattr(result, "is_error", False):
        return None
    status = getattr(result, "api_error_status", None)
    detail = result.result or "; ".join(result.errors or []) or result.subtype or "unknown"
    emsg = f"agent error (api_status={status}, subtype={result.subtype}): {detail}"
    if status in TRANSIENT_STATUSES:
        return TransientAgentError(status, emsg)
    return RuntimeError(emsg)


def _make_mcp_tool(spec: ToolSpec):
    @tool(spec.name, spec.description, spec.params)
    async def _t(args, _spec=spec):
        text = await _spec.handler(args)
        return {"content": [{"type": "text", "text": text}]}

    return _t


class AnthropicProvider(AgentProvider):
    def __init__(self, app: AppConfig):
        self.app = app

    @property
    def name(self) -> str:
        return "anthropic"

    async def _run_once(self, *, system_prompt, user_prompt, tools, model, max_turns, label) -> AgentResult:
        mcp_servers, allowed = {}, []
        if tools:
            mcp_servers = {"engine": create_sdk_mcp_server(
                name="engine", version="0.1.0", tools=[_make_mcp_tool(t) for t in tools]
            )}
            allowed = [f"mcp__engine__{t.name}" for t in tools]

        options = ClaudeAgentOptions(
            mcp_servers=mcp_servers,
            allowed_tools=allowed,
            permission_mode="bypassPermissions",
            system_prompt=system_prompt,
            max_turns=max_turns,
            model=model,
            env=agent_env(self.app),
        )

        trace: list[str] = []
        final_text = ""
        result: ResultMessage | None = None
        tool_calls = 0
        stream_exc: Exception | None = None

        try:
            async for msg in query(prompt=user_prompt, options=options):
                if isinstance(msg, AssistantMessage):
                    for block in msg.content:
                        if isinstance(block, ThinkingBlock):
                            trace.append("THINK: " + block.thinking.strip())
                            log.debug("[%s] thinking: %s", label, short(block.thinking, 200))
                        elif isinstance(block, ToolUseBlock):
                            tool_calls += 1
                            trace.append(f"TOOL: {block.name} {json.dumps(block.input, ensure_ascii=False)}")
                            log.info("[%s] tool → %s %s", label, block.name.split("__")[-1],
                                     short(json.dumps(block.input, ensure_ascii=False)))
                        elif isinstance(block, TextBlock):
                            final_text = block.text
                elif isinstance(msg, ResultMessage):
                    result = msg
        except Exception as e:  # ProcessError after an is_error result
            stream_exc = e

        err = _error_from_result(result) if result is not None else None
        if err is not None:
            raise err from stream_exc
        if stream_exc is not None:
            raise stream_exc

        if result is not None:
            cost = f"${result.total_cost_usd:.4f}" if result.total_cost_usd else "n/a"
            log.info("[%s] agent finished: turns=%s tools=%s cost=%s dur=%.1fs",
                     label, result.num_turns, tool_calls, cost, (result.duration_ms or 0) / 1000)
        return AgentResult(final_text=final_text, trace=trace)
