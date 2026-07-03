from aso.legal import (
    PRIVACY_URL,
    REVIEW_PENDING,
    TERMS_URL,
    legal_block,
    legal_labels_review_pending,
    strip_legal_block,
)

# Verbatim from the live 1.0.1 descriptions (app-store-descriptions-with-eula.md).
VERBATIM = {
    "en-US": ("Terms of Use", "Privacy Policy"),
    "es-ES": ("Términos de uso", "Política de privacidad"),
    "fr-FR": ("Conditions d'utilisation", "Politique de confidentialité"),
    "de-DE": ("Nutzungsbedingungen", "Datenschutzerklärung"),
    "pt-BR": ("Termos de Uso", "Política de Privacidade"),
    "ru": ("Условия использования", "Политика конфиденциальности"),
    "ja": ("利用規約", "プライバシーポリシー"),
    "ko": ("이용약관", "개인정보 처리방침"),
    "zh-Hans": ("使用条款", "隐私政策"),
}

NEW_LANGS = ["zh-Hant", "th", "tr", "id", "pl", "vi", "it"]


def test_legal_block_verbatim_for_known_locales():
    for loc, (terms, privacy) in VERBATIM.items():
        block = legal_block(loc)
        assert block == f"{terms}: {TERMS_URL}\n{privacy}: {PRIVACY_URL}"


def test_legal_block_falls_back_along_language():
    # es-MX -> es-ES labels, fr-CA -> fr-FR, en-CA -> en-US.
    assert legal_block("es-MX").startswith("Términos de uso: ")
    assert legal_block("fr-CA").startswith("Conditions d'utilisation: ")
    assert legal_block("en-CA").startswith("Terms of Use: ")


def test_new_languages_have_curated_labels_and_are_review_pending():
    for loc in NEW_LANGS:
        block = legal_block(loc)
        terms_line, privacy_line = block.splitlines()
        assert terms_line.endswith(TERMS_URL) and len(terms_line) > len(TERMS_URL) + 2
        assert privacy_line.endswith(PRIVACY_URL) and len(privacy_line) > len(PRIVACY_URL) + 2
        assert legal_labels_review_pending(loc) is True
        assert loc in REVIEW_PENDING


def test_reviewed_locales_not_flagged():
    assert legal_labels_review_pending("en-US") is False
    assert legal_labels_review_pending("es-MX") is False  # resolves to reviewed es-ES


def test_urls_are_constant_across_locales():
    for loc in [*VERBATIM, *NEW_LANGS, "es-MX", "fr-CA"]:
        assert TERMS_URL in legal_block(loc)
        assert PRIVACY_URL in legal_block(loc)


def test_strip_legal_block_removes_footer_only():
    body = "Hook line.\nContext.\n\n• one\n• two\n\nCTA."
    full = body + "\n\n" + legal_block("en-US")
    assert strip_legal_block(full) == body
    assert TERMS_URL not in strip_legal_block(full)
