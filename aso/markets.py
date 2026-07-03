"""Locale-to-market mapping shared by ASO data sources.

App Store locales, Applyra language codes, and country/storefront codes are not
always the same string. Keeping the mapping here prevents subtle drift between
proposal, tracking sync, and future write-back code.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LocaleMarket:
    locale: str
    country: str
    lang: str


LOCALE_MARKETS: dict[str, LocaleMarket] = {
    "en-US": LocaleMarket("en-US", "US", "en-US"),
    "en-CA": LocaleMarket("en-CA", "CA", "en-CA"),
    "en-GB": LocaleMarket("en-GB", "GB", "en-GB"),
    "en-AU": LocaleMarket("en-AU", "AU", "en-AU"),
    "es-ES": LocaleMarket("es-ES", "ES", "es-ES"),
    "es-MX": LocaleMarket("es-MX", "MX", "es-MX"),
    "de-DE": LocaleMarket("de-DE", "DE", "de-DE"),
    "fr-FR": LocaleMarket("fr-FR", "FR", "fr-FR"),
    "fr-CA": LocaleMarket("fr-CA", "CA", "fr-CA"),
    "pt-BR": LocaleMarket("pt-BR", "BR", "pt-BR"),
    "ru": LocaleMarket("ru", "RU", "ru-RU"),
    "ja": LocaleMarket("ja", "JP", "ja-JP"),
    "ko": LocaleMarket("ko", "KR", "ko-KR"),
    "zh-Hans": LocaleMarket("zh-Hans", "CN", "zh-CN"),
    "zh-Hant": LocaleMarket("zh-Hant", "TW", "zh-TW"),
    "th": LocaleMarket("th", "TH", "th-TH"),
    "tr": LocaleMarket("tr", "TR", "tr-TR"),
    "id": LocaleMarket("id", "ID", "id-ID"),
    "pl": LocaleMarket("pl", "PL", "pl-PL"),
    "vi": LocaleMarket("vi", "VN", "vi-VN"),
    "it": LocaleMarket("it", "IT", "it-IT"),
}


def market_for(locale: str) -> LocaleMarket:
    try:
        return LOCALE_MARKETS[locale]
    except KeyError as e:
        raise ValueError(f"unsupported locale market mapping: {locale}") from e


def country_for(locale: str) -> str:
    return market_for(locale).country


def lang_for(locale: str) -> str:
    return market_for(locale).lang
