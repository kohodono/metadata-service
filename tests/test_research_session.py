from types import SimpleNamespace

import anyio

from aso.agent import tools
from aso.config import load_app
from aso.engine.features import FeatureInventory


class FakeAppfigures:
    def __init__(self):
        self.calls = 0

    def ranked_terms(self, country):
        self.calls += 1
        return [SimpleNamespace(
            term="курс", position=4, popularity=60, delta=2
        )]


class FakeSonar:
    def __init__(self):
        self.calls = 0

    def ranked_terms(self, app_id, country, include_unranked=False):
        self.calls += 1
        assert include_unranked is True
        return [
            SimpleNamespace(term="курс", rank=5, kei=1.2, difficulty=50, popularity=60, delta=1),
            SimpleNamespace(term="usd", rank=None, kei=2.0, difficulty=40, popularity=80, delta=None),
        ]

    def keyword_search(self, *args, **kwargs):
        return []


def test_agent_and_validator_share_one_performance_snapshot(monkeypatch):
    af, sonar = FakeAppfigures(), FakeSonar()
    monkeypatch.setattr(tools.AppfiguresClient, "for_app", classmethod(lambda cls, app: af))
    monkeypatch.setattr(tools.SonarClient, "for_app", classmethod(lambda cls, app: sonar))
    session = tools.build_research_session(
        load_app("waverate"), "ru", {"keywords": "курс,usd"}, FeatureInventory()
    )

    async def run():
        payload = await session.performance_payload()
        evidence, errors = await session.evidence()
        return payload, evidence, errors

    payload, evidence, errors = anyio.run(run)

    assert '"kind": "ranked_search_terms"' in payload
    assert af.calls == 1 and sonar.calls == 1
    assert {e.source for e in evidence} == {"appfigures_ranked", "sonar_ranked", "sonar_tracked"}
    assert errors == []


def test_research_tool_failure_returns_evidence_error_instead_of_killing_agent(monkeypatch):
    af, sonar = FakeAppfigures(), FakeSonar()
    monkeypatch.setattr(tools.AppfiguresClient, "for_app", classmethod(lambda cls, app: af))
    monkeypatch.setattr(tools.SonarClient, "for_app", classmethod(lambda cls, app: sonar))
    session = tools.build_research_session(
        load_app("waverate"), "ru", {}, FeatureInventory()
    )

    class BrokenResearch:
        def inspect(self, *args, **kwargs):
            raise RuntimeError("quota exhausted")

    session.research = BrokenResearch()
    specs = tools.build_engine_tools(
        session.app, "ru", current={}, features=FeatureInventory(), session=session
    )
    inspect = next(spec for spec in specs if spec.name == "inspect_keyword")
    payload = anyio.run(lambda: inspect.handler({"keyword": "курс"}))

    assert '"kind": "research_error"' in payload
    assert "quota exhausted" in payload
    assert any("inspect_keyword unavailable" in error for error in session.source_errors)
