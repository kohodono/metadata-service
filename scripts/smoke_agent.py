"""Smoke test: trimmed Applyra REST client.

This intentionally does not launch the external Applyra MCP server. The service
uses REST and trims responses before the agent sees them, which avoids replaying
large ranking/icon payloads through the transcript.
"""

from aso.clients.applyra_client import ApplyraClient
from aso.config import load_app
from aso.markets import market_for


def main() -> None:
    app = load_app("waverate")
    market = market_for("en-US")
    client = ApplyraClient.for_app(app)
    row = client.inspect("currency calculator", market.country, market.lang)
    print(
        "currency calculator:",
        f"difficulty={row.get('difficulty')}",
        f"traffic={row.get('traffic')}",
        f"kei={row.get('kei')}",
        f"kei_level={row.get('kei_level')}",
    )


if __name__ == "__main__":
    main()
