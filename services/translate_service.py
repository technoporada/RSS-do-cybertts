import os
from urllib.parse import quote_plus
from urllib.request import Request, urlopen
import json

LIBRETRANSLATE_URL = os.getenv("LIBRETRANSLATE_URL", "http://127.0.0.1:5000/translate")
MYMEMORY_URL = "https://api.mymemory.translated.net/get"


def _translate_mymemory(text: str, source: str, target: str) -> str:
    src = source if source and source != "auto" else "en"
    pair = f"{quote_plus(src)}|{quote_plus(target)}"
    url = f"{MYMEMORY_URL}?q={quote_plus(text)}&langpair={pair}"
    req = Request(url, headers={"User-Agent": "RSS-do-cybertts/1.0 (+local)"})
    with urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    translated = ((data.get("responseData") or {}).get("translatedText") or "").strip()
    if not translated:
        raise RuntimeError("Brak przetłumaczonego tekstu w odpowiedzi MyMemory.")
    return translated


def _translate_libre(text: str, source: str, target: str) -> str:
    payload = {"q": text, "source": source or "auto", "target": target, "format": "text"}
    req = Request(
        LIBRETRANSLATE_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "RSS-do-cybertts/1.0 (+local)"},
    )
    with urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8", errors="replace"))
    translated = (data.get("translatedText") or "").strip()
    if not translated:
        raise RuntimeError("Brak przetłumaczonego tekstu w odpowiedzi LibreTranslate.")
    return translated


def translate_text(text: str, source: str = "auto", target: str = "pl") -> dict:
    text = (text or "").strip()[:2000]
    if not text:
        raise ValueError("Brak tekstu do tłumaczenia.")
    source = (source or "auto").strip().lower()
    target = (target or "pl").strip().lower()

    # Prefer local/private LibreTranslate when configured/available, fallback to MyMemory.
    errors = []
    try:
        return {"translated": _translate_libre(text, source, target), "provider": "libretranslate"}
    except Exception as e:
        errors.append(str(e))
    try:
        return {"translated": _translate_mymemory(text, source, target), "provider": "mymemory"}
    except Exception as e:
        errors.append(str(e))
        raise RuntimeError("; ".join(errors))
