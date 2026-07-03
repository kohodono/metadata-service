"""Check whether Applyra accepts configured country/lang pairs."""

from __future__ import annotations

import argparse
import json

from aso.clients.applyra_client import ApplyraClient
from aso.config import load_app
from aso.markets import LOCALE_MARKETS


SEED_TERMS = {
    "en-US": "currency converter",
    "en-CA": "currency converter",
    "en-GB": "currency converter",
    "en-AU": "currency converter",
    "es-ES": "conversor de divisas",
    "es-MX": "tipo de cambio",
    "de-DE": "währungsrechner",
    "fr-FR": "taux de change",
    "fr-CA": "taux de change",
    "pt-BR": "conversor de moedas",
    "ru": "конвертер валют",
    "ja": "通貨換算",
    "ko": "환율 계산기",
    "zh-Hans": "汇率换算",
    "zh-Hant": "匯率換算",
    "th": "แปลงสกุลเงิน",
    "tr": "döviz kuru",
    "id": "konversi mata uang",
    "pl": "przelicznik walut",
    "vi": "tỷ giá hối đoái",
    "it": "convertitore di valuta",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--app", default="waverate")
    parser.add_argument("--locale", action="append", help="limit to locale(s)")
    args = parser.parse_args()

    app = load_app(args.app)
    client = ApplyraClient.for_app(app)
    locales = args.locale or list(LOCALE_MARKETS)

    rows = []
    for locale in locales:
        market = LOCALE_MARKETS[locale]
        keyword = SEED_TERMS.get(locale, "currency converter")
        try:
            data = client.inspect(keyword, market.country, market.lang)
            rows.append(
                {
                    "locale": locale,
                    "country": market.country,
                    "lang": market.lang,
                    "keyword": keyword,
                    "ok": True,
                    "difficulty": data.get("difficulty"),
                    "traffic": data.get("traffic"),
                    "kei": data.get("kei"),
                    "kei_level": data.get("kei_level"),
                    "related_count": len(data.get("related") or []),
                }
            )
        except Exception as e:
            rows.append(
                {
                    "locale": locale,
                    "country": market.country,
                    "lang": market.lang,
                    "keyword": keyword,
                    "ok": False,
                    "error": str(e),
                }
            )

    print(json.dumps(rows, ensure_ascii=False, indent=2))
    failed = [r for r in rows if not r["ok"]]
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
