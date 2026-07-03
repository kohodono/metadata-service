import pytest

from aso.clients.asc_read import ASCReadClient


class FakeASC(ASCReadClient):
    def __init__(self, versions):
        self._versions = versions

    def app_infos(self, app_id):
        return {"data": [{"id": "info", "attributes": {"state": "READY_FOR_SALE"}}]}

    def app_info_localizations(self, app_info_id):
        return {"data": [{"attributes": {"locale": "en-US", "name": "WaveRate", "subtitle": "Rates"}}]}

    def versions(self, app_id, limit=10):
        return {"data": self._versions}

    def version_localizations(self, version_id):
        return {"data": [{"attributes": {"locale": "en-US", "keywords": f"kw-{version_id}"}}]}


def _version(version, state, id):
    return {"id": id, "attributes": {"versionString": version, "appStoreState": state}}


def test_default_snapshot_prefers_live_version_over_newer_draft():
    client = FakeASC([
        _version("2.0", "PREPARE_FOR_SUBMISSION", "draft"),
        _version("1.9", "READY_FOR_DISTRIBUTION", "live"),
    ])

    snapshot = client.metadata_snapshot("app")

    assert snapshot.version == "1.9"
    assert snapshot.version_state == "READY_FOR_DISTRIBUTION"
    assert snapshot.metadata["en-US"]["keywords"] == "kw-live"


def test_explicit_draft_is_allowed_and_unknown_version_fails_closed():
    client = FakeASC([_version("2.0", "PREPARE_FOR_SUBMISSION", "draft")])

    assert client.metadata_snapshot("app", "2.0").version_id == "draft"
    with pytest.raises(ValueError, match="not found"):
        client.metadata_snapshot("app", "9.9")


def test_default_without_live_version_requires_explicit_choice():
    client = FakeASC([_version("2.0", "PREPARE_FOR_SUBMISSION", "draft")])

    with pytest.raises(ValueError, match="choose base_version explicitly"):
        client.metadata_snapshot("app")
