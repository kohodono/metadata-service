from types import SimpleNamespace

from aso.agent.provider import TransientAgentError
from aso.agent.providers.anthropic import _error_from_result


def _result(**kw):
    base = dict(is_error=False, api_error_status=None, subtype="success", result=None, errors=None)
    base.update(kw)
    return SimpleNamespace(**base)


def test_clean_result_is_not_an_error():
    assert _error_from_result(_result(is_error=False, subtype="success")) is None


def test_transient_api_status_becomes_retryable():
    for status in (429, 500, 503, 529):
        err = _error_from_result(_result(is_error=True, subtype="success", api_error_status=status))
        assert isinstance(err, TransientAgentError)
        assert err.status == status
        assert str(status) in str(err)


def test_non_transient_error_is_plain_runtime_error():
    err = _error_from_result(_result(is_error=True, subtype="error_max_turns", api_error_status=None))
    assert isinstance(err, RuntimeError)
    assert not isinstance(err, TransientAgentError)
    assert "error_max_turns" in str(err)


def test_error_detail_prefers_result_then_errors():
    err = _error_from_result(_result(is_error=True, api_error_status=400, result="bad request body"))
    assert "bad request body" in str(err)
    err2 = _error_from_result(_result(is_error=True, api_error_status=400, errors=["e1", "e2"]))
    assert "e1; e2" in str(err2)
