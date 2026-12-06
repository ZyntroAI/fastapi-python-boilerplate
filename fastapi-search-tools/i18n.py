# i18n.py
from typing import Literal

Lang = Literal["en", "th", "both"]


def pick(field: dict, lang: Lang) -> dict | str:
    """Return EN, TH, or both from a bilingual field."""
    if lang == "en":
        return field.get("en", "")
    if lang == "th":
        return field.get("th", "")
    return {"en": field.get("en", ""), "th": field.get("th", "")}


def localize_doc(doc: dict, lang: Lang) -> dict:
    """Return a document localized to the requested language."""
    return {
        "id": doc["id"],
        "title": pick(doc["title"], lang),
        "text": pick(doc["text"], lang),
    }


def localize_response(data: dict, lang: Lang) -> dict:
    """Attach the language tag to any response."""
    return {"lang": lang, **data}