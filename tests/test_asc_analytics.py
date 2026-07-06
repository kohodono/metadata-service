import gzip

from aso.clients.asc_analytics import ASCAnalyticsClient, aggregate_metrics, collect_asc_analytics_snapshot, read_report_rows
from aso.config import Secrets


def test_read_report_rows_handles_gzipped_csv():
    payload = gzip.compress(b"Date,Impressions,Product Page Views,Downloads\n2026-06-01,100,20,5\n")
    rows = read_report_rows(payload)

    assert rows == [{"Date": "2026-06-01", "Impressions": "100", "Product Page Views": "20", "Downloads": "5"}]


def test_read_report_rows_handles_tsv():
    rows = read_report_rows(b"Date\tApp Store Impressions\tProduct Page Views\tApp Units\n2026-06-01\t100\t25\t10\n")

    assert rows[0]["App Store Impressions"] == "100"
    assert rows[0]["App Units"] == "10"


def test_aggregate_metrics_sums_known_columns_and_conversion():
    metrics = aggregate_metrics(
        [
            {"App Store Impressions": "100", "Product Page Views": "20", "App Units": "5"},
            {"App Store Impressions": "50", "Product Page Views": "30", "First-Time Downloads": "10"},
        ]
    )

    assert metrics["impressions"] == 150
    assert metrics["product_page_views"] == 50
    assert metrics["downloads"] == 15
    assert metrics["product_page_conversion"] == 0.3


def test_aggregate_metrics_handles_apple_analytics_dashboard_rows():
    metrics = aggregate_metrics(
        [
            {"Event": "Impression", "Counts": "1840"},
            {"Event": "Page view", "Page Type": "Product page", "Counts": "88"},
            {"Download Type": "First-time Download", "Counts": "36"},
            {"Download Type": "Redownload", "Counts": "2"},
            {"Download Type": "Manual update", "Counts": "7"},
            {"Download Type": "Auto-update", "Counts": "12"},
            {"Purchase Type": "In-app purchases", "Purchases": "7", "Proceeds in USD": "4.00", "Paying Users": "2"},
        ]
    )

    assert metrics["impressions"] == 1840
    assert metrics["product_page_views"] == 88
    assert metrics["first_time_downloads"] == 36
    assert metrics["redownloads"] == 2
    assert metrics["updates"] == 19
    assert metrics["downloads"] == 36
    assert metrics["in_app_purchases"] == 7
    assert metrics["proceeds_usd"] == 4.0
    assert metrics["paying_users"] == 2


def test_aggregate_metrics_does_not_sum_paying_users_across_rows():
    metrics = aggregate_metrics(
        [
            {"Purchase Type": "In-app purchases", "Purchases": "1", "Paying Users": "2"},
            {"Purchase Type": "In-app purchases", "Purchases": "1", "Paying Users": "3"},
        ]
    )

    assert metrics["in_app_purchases"] == 2
    assert metrics["paying_users"] == 3


def test_aggregate_metrics_returns_none_when_columns_absent():
    metrics = aggregate_metrics([{"Date": "2026-06-01"}])

    assert metrics["impressions"] is None
    assert metrics["product_page_views"] is None
    assert metrics["downloads"] is None
    assert metrics["product_page_conversion"] is None


def test_sales_and_reports_credentials_override_main_asc_credentials():
    secrets = Secrets(
        asc_issuer_id="main-issuer",
        asc_key_id="main-key",
        asc_key_pem="main-pem",
        asc_analytics_issuer_id="analytics-issuer",
        asc_analytics_key_id="analytics-key",
        asc_analytics_key_pem="analytics-pem",
    )

    assert secrets.asc_analytics_credentials() == ("analytics-issuer", "analytics-key", "analytics-pem")


def test_sales_and_reports_credentials_fall_back_to_main_asc_credentials():
    secrets = Secrets(asc_issuer_id="main-issuer", asc_key_id="main-key", asc_key_pem="main-pem")

    assert secrets.asc_analytics_credentials() == ("main-issuer", "main-key", "main-pem")


def test_create_analytics_report_request_payload(monkeypatch):
    client = ASCAnalyticsClient("issuer", "key", "pem")
    captured = {}

    def fake_post(path, payload):
        captured["path"] = path
        captured["payload"] = payload
        return {"data": {"id": "request-1", "type": "analyticsReportRequests"}}

    monkeypatch.setattr(client, "post", fake_post)

    result = client.create_analytics_report_request("1234567890")

    assert result["data"]["id"] == "request-1"
    assert captured["path"] == "/analyticsReportRequests"
    assert captured["payload"] == {
        "data": {
            "type": "analyticsReportRequests",
            "attributes": {"accessType": "ONGOING"},
            "relationships": {"app": {"data": {"type": "apps", "id": "1234567890"}}},
        }
    }


def test_collect_snapshot_can_initialize_missing_report_request():
    created_types = []

    class FakeClient:
        def analytics_report_requests(self, app_id):
            assert app_id == "1234567890"
            return {"data": []}

        def create_analytics_report_request(self, app_id, access_type="ONGOING"):
            assert app_id == "1234567890"
            created_types.append(access_type)
            return {"data": {"id": f"request-{access_type}", "type": "analyticsReportRequests"}}

        def analytics_reports(self, request_id):
            assert request_id in ("request-ONGOING", "request-ONE_TIME_SNAPSHOT")
            return {"data": []}

    snapshot = collect_asc_analytics_snapshot(FakeClient(), "1234567890", ensure_report_request=True)

    assert created_types == ["ONGOING", "ONE_TIME_SNAPSHOT"]
    assert snapshot.metrics["impressions"] is None
    assert snapshot.reports_used == []
    assert snapshot.source_notes == [
        "ONGOING report request created; report files may become available later",
        "ONE_TIME_SNAPSHOT report request created; report files may become available later",
    ]
    assert snapshot.source_errors == []
