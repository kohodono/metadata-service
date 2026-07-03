import json

import anyio
import pytest

from aso.agent import provider as P
from aso.agent.provider import AgentProvider, AgentResult, ToolSpec, TransientAgentError, get_provider
from aso.agent.providers.openai import OpenAIProvider, _is_reasoning, _params_schema


def test_is_reasoning_detects_reasoning_models():
    for m in ("gpt-5", "gpt-5-mini", "gpt-5.4-mini", "o4-mini", "o3"):
        assert _is_reasoning(m), m
    for m in ("gpt-4.1", "gpt-4o-mini", "gpt-5-chat-latest", "gpt-5.2-chat-latest", "sonnet"):
        assert not _is_reasoning(m), m


class _DummyApp:  # provider __init__ only stores the app; no secrets touched
    pass


def test_get_provider_defaults_to_anthropic(monkeypatch):
    monkeypatch.delenv("ASO_LLM_PROVIDER", raising=False)
    assert get_provider(_DummyApp()).name == "anthropic"


def test_get_provider_openai_when_selected(monkeypatch):
    monkeypatch.setenv("ASO_LLM_PROVIDER", "openai")
    assert get_provider(_DummyApp()).name == "openai"


def test_run_retries_transient_then_succeeds(monkeypatch):
    monkeypatch.setattr(P, "RETRY_BASE_SECONDS", 0)  # no real backoff in tests
    calls = {"n": 0}

    class Flaky(AgentProvider):
        @property
        def name(self):
            return "flaky"

        async def _run_once(self, **kw):
            calls["n"] += 1
            if calls["n"] < 3:
                raise TransientAgentError(529, "overloaded")
            return AgentResult(final_text="ok")

    res = anyio.run(lambda: Flaky().run(system_prompt="s", user_prompt="u"))
    assert res.final_text == "ok" and calls["n"] == 3


def test_run_gives_up_after_max_attempts(monkeypatch):
    monkeypatch.setattr(P, "RETRY_BASE_SECONDS", 0)

    class Always(AgentProvider):
        @property
        def name(self):
            return "always"

        async def _run_once(self, **kw):
            raise TransientAgentError(429, "rate limited")

    with pytest.raises(TransientAgentError):
        anyio.run(lambda: Always().run(system_prompt="s", user_prompt="u"))


def test_openai_params_schema_is_strict():
    s = _params_schema({"keyword": str})
    assert s == {
        "type": "object",
        "properties": {"keyword": {"type": "string"}},
        "required": ["keyword"],
        "additionalProperties": False,
    }
    empty = _params_schema({})
    assert empty["properties"] == {} and empty["required"] == [] and empty["additionalProperties"] is False


def test_openai_function_tool_invokes_handler():
    async def handler(args):
        return "got:" + args.get("x", "")

    spec = ToolSpec("t", "desc", {"x": str}, handler)
    ft = OpenAIProvider(_DummyApp())._function_tool(spec, "label")
    assert ft.name == "t"
    out = anyio.run(lambda: ft.on_invoke_tool(None, json.dumps({"x": "hi"})))
    assert out == "got:hi"
