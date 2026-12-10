import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

DEFAULT_CYBER_SYGNAL_ITEMS = Path(__file__).resolve().parents[2] / "cyber-sygnal" / "data" / "items.json"
DEFAULT_CYBER_SYGNAL_API = os.getenv("CYBER_SYGNAL_API", "http://127.0.0.1:8777/api/items")


class CyberSignalService:
    def __init__(self, items_path: str | None = None, api_url: str | None = None):
        env_path = os.getenv("CYBER_SYGNAL_ITEMS_PATH")
        self.items_path = Path(items_path or env_path or DEFAULT_CYBER_SYGNAL_ITEMS)
        self.api_url = api_url or DEFAULT_CYBER_SYGNAL_API

    def _load_from_api(self, timeout: int = 5) -> list[dict]:
        req = Request(self.api_url, headers={"User-Agent": "RSS-do-cybertts/1.0 (+local)"})
        with urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8", errors="replace"))
        items = payload.get("items", payload)
        return items if isinstance(items, list) else []

    def _load_from_file(self) -> list[dict]:
        if not self.items_path.exists():
            return []
        data = json.loads(self.items_path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return data
        if isinstance(data, dict) and isinstance(data.get("items"), list):
            return data["items"]
        return []

    def get_items(self, limit: int = 10) -> list[dict]:
        # Prefer local API if cyber-sygnal is running; fallback to local JSON file.
        try:
            items = self._load_from_api()
        except Exception:
            items = self._load_from_file()
        return items[: max(0, limit)]

    def build_briefing_text(self, limit: int = 5, category: str | None = None) -> str:
        items = self.get_items(limit=50)
        if category:
            wanted = category.strip().lower()
            items = [i for i in items if str(i.get("category", "")).lower() == wanted]
        items = items[: max(0, limit)]
        if not items:
            return "Brak nowych sygnałów cyberbezpieczeństwa do odczytania."

        lines = ["Oto szybki Cyber Sygnał. Najnowsze wpisy o cyberbezpieczeństwie."]
        for idx, item in enumerate(items, start=1):
            title = str(item.get("title") or "Bez tytułu").strip()
            source = str(item.get("source") or "nieznane źródło").strip()
            cat = str(item.get("category") or "Inne").strip()
            cves = item.get("cves") or []
            cve_txt = ""
            if isinstance(cves, list) and cves:
                cve_txt = f" CVE: {', '.join(str(c) for c in cves[:3])}."
            lines.append(f"{idx}. [{cat}] {title}. Źródło: {source}.{cve_txt}")
        lines.append("Koniec briefingu.")
        return "\n".join(lines)
