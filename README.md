# RSS-do-cybertts

**Lokalny hub FastAPI** do briefingu audio, TTS i prostych narzędzi OSINT — zaprojektowany tak, żeby działał razem z [Cyber Sygnał](https://github.com/technoporada/cyber-sygnal).

> Jeden lokalny serwer. Proste API. Audio na żądanie.

---

## Co robi ten projekt

| Obszar | Możliwości |
|---|---|
| **TTS** | Zamiana tekstu na mowę (Edge TTS), zwrot pliku audio + URL |
| **Cyber briefing** | Briefing audio z wpisów z Cyber Sygnał (`/api/v1/cyber-signal/briefing`) |
| **Integracja Cyber Sygnał** | Pobieranie wpisów z lokalnego API lub `data/items.json` |
| **RSS / AI (opcjonalnie)** | Podsumowania RSS z użyciem Gemini (`GOOGLE_API_KEY`) |
| **OSINT helpers** | Proste endpointy DuckDuckGo / Whois (scrape) |
| **Audio delivery** | Serwowanie wygenerowanych plików przez `/audio/*` |

## Architektura (2 projekty, 1 flow)

```text
┌──────────────────────────────┐                    ┌──────────────────────────────┐
│        Cyber Sygnał          │   GET /api/items   │       RSS-do-cybertts        │
│  localhost:8777              │ ◀────────────────  │  localhost:8000              │
│  RSS + kategorie + CVE + UI  │                    │  FastAPI + TTS + briefing    │
│                              │  POST /generate-   │                              │
│  przycisk "Czytaj (hub)" ────┼──── speech ─────▶  │  Edge TTS → MP3              │
│                              │ ◀──── audio_url ───┼── /audio/tts_*.mp3           │
└──────────────────────────────┘                    └──────────────────────────────┘
```

## Szybki start (Linux)

```bash
git clone https://github.com/technoporada/RSS-do-cybertts.git
cd RSS-do-cybertts
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # opcjonalnie: GOOGLE_API_KEY
python main.py
```

- App: <http://127.0.0.1:8000>
- Swagger / OpenAPI: <http://127.0.0.1:8000/docs>

## Szybki start (Windows PowerShell)

```powershell
git clone https://github.com/technoporada/RSS-do-cybertts.git
cd RSS-do-cybertts
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python .\main.py
```

## Konfiguracja (`.env`)

```env
GOOGLE_API_KEY=twoj_klucz_gemini_tutaj

# CORS (opcjonalnie)
# CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Integracja z cyber-sygnal (opcjonalnie)
# CYBER_SYGNAL_ITEMS_PATH=/home/h5n1/Projekty/Projekty-Technoporada/cyber-sygnal/data/items.json
# CYBER_SYGNAL_API=http://127.0.0.1:8777/api/items
```

- `GOOGLE_API_KEY` jest potrzebny do endpointu briefingu RSS+AI (`/api/v1/get-briefing`).
- Bez klucza działają m.in. TTS, OSINT, health, integracja z Cyber Sygnał.

## API (najważniejsze endpointy)

- `GET /` — status serwisu
- `GET /api/v1/health` — healthcheck
- `GET /api/v1/feeds` — dostępne źródła RSS (lokalne)
- `POST /api/v1/generate-speech` — TTS, body: `{ "text": "..." }`
- `GET /api/v1/get-briefing?city=Warszawa&ticker=AAPL` — briefing audio (RSS+AI)
- `GET /api/v1/cyber-signal/items?limit=10&category=Podatności` — wpisy z Cyber Sygnał
- `GET /api/v1/cyber-signal/briefing?limit=5&category=Wycieki` — briefing audio z Cyber Sygnał
- `GET /api/v1/osint-search?query=...` — szybkie wyszukiwanie DuckDuckGo
- `GET /api/v1/whois?domain=example.com` — prosty whois
- `POST /api/v1/process-command` — demo endpoint komend/chaos
- `POST /api/v1/translate` — tłumaczenie tekstu (`text`, `source`, `target`; LibreTranslate lokalnie lub fallback MyMemory)
- `GET /api/v1/audio/{filename}` — pobranie audio
- `GET /audio/{filename}` — statyczny mount audio

## Przykłady

```bash
# TTS
curl -X POST http://127.0.0.1:8000/api/v1/generate-speech \
  -H 'Content-Type: application/json' \
  -d '{"text":"Cześć, to test systemu Cyber Sygnał."}'

# Wpisy z Cyber Sygnał
curl "http://127.0.0.1:8000/api/v1/cyber-signal/items?limit=5"

# Briefing audio z Cyber Sygnał
curl "http://127.0.0.1:8000/api/v1/cyber-signal/briefing?limit=5&category=Podatności"

# OSINT
curl "http://127.0.0.1:8000/api/v1/osint-search?query=otwartezrodla+cybersecurity"
```

Odpowiedzi TTS/briefing zwracają `audio_url` (np. `/audio/tts_xxx.mp3`).

## Integracja z Cyber Sygnał (2 min)

1. Uruchom **Cyber Sygnał** na `127.0.0.1:8777`
2. Uruchom **RSS-do-cybertts** na `127.0.0.1:8000`
3. W Cyber Sygnał kliknij **„Czytaj (hub)”** przy wpisie

Efekt: Cyber Sygnał dostarcza treść, a RSS-do-cybertts generuje i odtwarza audio.

## Struktura projektu

```text
.
├── main.py                        # FastAPI app + CORS + static audio
├── api/routes.py                  # endpointy API
├── services/
│   ├── tts_service.py             # Edge/Piper/pyttsx3
│   ├── rss_service.py             # RSS + Gemini + dane rynkowe
│   ├── briefing_service.py        # składanie briefingu
│   ├── cyber_signal_service.py    # integracja z Cyber Sygnał
│   ├── osint_service.py           # DuckDuckGo / Whois
│   └── chaos_engine.py            # tryb chaos/demo
├── .env.example
└── requirements.txt
```

## Uwagi

- OSINT opiera się na prostym scrapingu HTML (DuckDuckGo/Whois) — układ stron może się zmienić.
- TTS wymaga dostępu do wybranego silnika (np. Edge TTS online). 
- To projekt lokalny/hobbystyczny — przed wystawieniem publicznie warto dodać auth, limity i cache.

## Roadmap (pomysły)

- Cache RSS/OSINT/briefingów
- Request ID + lepsze logowanie
- Testy `pytest` z mockami
- Prawdziwy provider pogody
- Kolejka zadań + TTL dla plików audio
- Dockerfile / docker-compose

---
**Autor:** Arek (h5n1@dr.com)
