import json
from pathlib import Path

SUPPORTED_LANGUAGES = ("en", "hi")
_TRANSLATIONS_DIR = Path(__file__).resolve().parent.parent / "translations"
_CACHE: dict[str, dict[str, str]] = {}


def load_translations(lang: str) -> dict[str, str]:
    if lang not in SUPPORTED_LANGUAGES:
        lang = "en"
    if lang not in _CACHE:
        path = _TRANSLATIONS_DIR / f"{lang}.json"
        if path.exists():
            _CACHE[lang] = json.loads(path.read_text(encoding="utf-8"))
        else:
            _CACHE[lang] = {}
    return _CACHE[lang]


def get_translator(lang: str):
    data = load_translations(lang)
    fallback = load_translations("en")

    def t(key: str, default: str | None = None) -> str:
        return data.get(key) or fallback.get(key) or (default if default is not None else key)

    return t
