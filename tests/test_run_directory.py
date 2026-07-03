import asyncio
from types import SimpleNamespace

import anyio
import pytest
from fastapi import HTTPException

from aso import api, pipeline


def test_run_dir_reuses_daily_path_and_removes_stale_artifacts(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "REPO_ROOT", tmp_path)
    app = SimpleNamespace(name="demo")

    first = pipeline.run_dir(app)
    (first / "old-locale.json").write_text("old")
    nested = first / "stale"
    nested.mkdir()
    (nested / "trace.txt").write_text("old")

    second = pipeline.run_dir(app)

    assert second == first
    assert second.name == pipeline.date.today().isoformat()
    assert list(second.iterdir()) == []


def test_web_rejects_second_run_while_first_is_active():
    async def scenario():
        blocker = asyncio.Event()
        task = asyncio.create_task(blocker.wait())
        api._ACTIVE_RUN_TASKS["waverate"] = task
        try:
            with pytest.raises(HTTPException) as exc:
                await api.api_start_run("waverate", {"locales": ["ru"]})
            assert exc.value.status_code == 409
        finally:
            blocker.set()
            await task
            api._ACTIVE_RUN_TASKS.pop("waverate", None)

    anyio.run(scenario)
