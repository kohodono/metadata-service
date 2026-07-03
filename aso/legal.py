"""Deterministic App Store legal-links block.

Every live description ends with two lines — Terms of Use and Privacy Policy.
The labels are localized; the URLs are universal. This block must NEVER be
produced by the description LLM (it would hallucinate labels or URLs); the
pipeline appends it deterministically from the curated table below.

Labels for the 9 originally-live locales are verbatim from
`currency-converter/apps/ios/review/app-store-descriptions-with-eula.md`.
Labels for the 7 languages added 2026-06 are curated starting points and are
listed in `REVIEW_PENDING` — a human/native+legal review is required before
they are published.
"""

from __future__ import annotations

from aso.engine.indexing import lang_of

TERMS_URL = "https://waverate.app/legal/terms-of-service"
PRIVACY_URL = "https://waverate.app/legal/privacy-policy"

# locale/label-key -> (terms_label, privacy_label). Keyed by the canonical store
# locale; same-language storefront variants (es-MX, fr-CA, en-CA, ...) resolve to
# these via `_resolve_label_key`.
LEGAL_LABELS: dict[str, tuple[str, str]] = {
    # --- verbatim from the live 1.0.1 descriptions ---
    "en-US": ("Terms of Use", "Privacy Policy"),
    "es-ES": ("Términos de uso", "Política de privacidad"),
    "fr-FR": ("Conditions d'utilisation", "Politique de confidentialité"),
    "de-DE": ("Nutzungsbedingungen", "Datenschutzerklärung"),
    "pt-BR": ("Termos de Uso", "Política de Privacidade"),
    "ru": ("Условия использования", "Политика конфиденциальности"),
    "ja": ("利用規約", "プライバシーポリシー"),
    "ko": ("이용약관", "개인정보 처리방침"),
    "zh-Hans": ("使用条款", "隐私政策"),
    # --- curated for languages added 2026-06; REVIEW before publishing ---
    "zh-Hant": ("使用條款", "隱私政策"),  # REVIEW
    "th": ("ข้อกำหนดการใช้งาน", "นโยบายความเป็นส่วนตัว"),  # REVIEW
    "tr": ("Kullanım Koşulları", "Gizlilik Politikası"),  # REVIEW
    "id": ("Ketentuan Penggunaan", "Kebijakan Privasi"),  # REVIEW
    "pl": ("Warunki korzystania", "Polityka prywatności"),  # REVIEW
    "vi": ("Điều khoản sử dụng", "Chính sách bảo mật"),  # REVIEW
    "it": ("Termini di servizio", "Informativa sulla privacy"),  # REVIEW
}

# Locales whose labels are curated-but-unreviewed. The writer flags these so a
# human signs off before the description is submitted.
REVIEW_PENDING: set[str] = {"zh-Hant", "th", "tr", "id", "pl", "vi", "it"}


def _resolve_label_key(locale: str) -> str:
    """Map any store locale to a known label key.

    Exact match wins. Otherwise fall back along the language: es-MX -> es-ES,
    fr-CA -> fr-FR, en-CA -> en-US. Chinese never crosses script (zh-Hans vs
    zh-Hant), defaulting to Simplified only when the script is unspecified.
    English is the ultimate fallback.
    """
    if locale in LEGAL_LABELS:
        return locale
    lang = lang_of(locale)
    if lang == "zh":
        return "zh-Hant" if locale in {"zh-TW", "zh-HK", "zh-MO"} else "zh-Hans"
    for key in LEGAL_LABELS:
        if lang_of(key) == lang:
            return key
    return "en-US"


def legal_block(locale: str) -> str:
    """The two-line localized legal footer for a locale."""
    terms_label, privacy_label = LEGAL_LABELS[_resolve_label_key(locale)]
    return f"{terms_label}: {TERMS_URL}\n{privacy_label}: {PRIVACY_URL}"


def legal_labels_review_pending(locale: str) -> bool:
    """True when the resolved labels are curated-but-unreviewed."""
    return _resolve_label_key(locale) in REVIEW_PENDING


def strip_legal_block(text: str) -> str:
    """Drop the legal footer lines from a description body (for use as a style
    exemplar). Removes any line carrying the Terms/Privacy URL."""
    if not text:
        return ""
    kept = [ln for ln in text.splitlines() if TERMS_URL not in ln and PRIVACY_URL not in ln]
    return "\n".join(kept).rstrip()
