# Mega TTS/Automation Hub

Mały, modularny hub API (FastAPI) do:
- generowania mowy (TTS),
- briefingu audio (RSS + giełda + „pogoda”),
- prostych zapytań OSINT (DuckDuckGo/Whois),
- lekkiego modułu „chaos” do testów odpowiedzi.

Projekt jest prosty celowo: ma być łatwy do odpalenia i rozbudowy.

## Co tu poprawiłem / dopracowałem

- Naprawiony bug `EdgeTTS` w kontekście async FastAPI (`asyncio.run()` w running loop).
- Lazy importy dla opcjonalnych zależności (TTS/Gemini) — mniejsze ryzyko wywalenia przy imporcie.
- Bezpieczniejsze OSINT: URL-encoding zapytań/domen, `raise_for_status()`, odporniejsze parsowanie wyników.
- RSS/briefing: obsługa braku `GOOGLE_API_KEY`, pustych feedów i pustych danych giełdowych.
- API: walidacja pustych danych, zwracanie `audio_url`, endpoint do pobrania audio, health/feeds/whois.
- CORS konfigurowalny przez env (`CORS_ORIGINS`).
- Dodane `.env.example` i `.gitignore`.

## Szybki start (Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # uzupełnij GOOGLE_API_KEY jeśli chcesz briefing RSS+AI
python main.py
```

Aplikacja: `http://127.0.0.1:8000`  
Swagger/OpenAPI: `http://127.0.0.1:8000/docs`

## Szybki start (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python .\main.py
```

## Konfiguracja (`.env`)

```env
GOOGLE_API_KEY=twoj_klucz_gemini_tutaj
# CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

- `GOOGLE_API_KEY` jest potrzebny do `GET /api/v1/get-briefing` (podsumowanie RSS przez Gemini).
- Bez klucza inne endpointy (np. TTS/OSINT/health) mogą działać normalnie.

## Endpointy API

- `GET /` — status serwisu
- `GET /api/v1/health` — prosty healthcheck
- `GET /api/v1/feeds` — lista dostępnych źródeł RSS
- `POST /api/v1/generate-speech` — TTS (Edge TTS), body: `{ "text": "..." }`
- `GET /api/v1/get-briefing?city=Warszawa&ticker=AAPL` — briefing audio
- `GET /api/v1/cyber-signal/items?limit=10&category=Podatności` — pobiera wpisy z lokalnego `cyber-sygnal` (API lub `data/items.json`)
- `GET /api/v1/cyber-signal/briefing?limit=5&category=Wycieki` — robi briefing TTS z wpisów `cyber-sygnal`
- `GET /api/v1/osint-search?query=...` — szybkie wyszukiwanie DuckDuckGo (scrape HTML)
- `GET /api/v1/whois?domain=example.com` — prosty whois (scrape)
- `POST /api/v1/process-command` — demo komenda/chaos response
- `GET /api/v1/audio/{filename}` — pobranie wygenerowanego pliku audio
- `GET /audio/{filename}` — statyczny mount katalogu audio

## Przykłady

```bash
# TTS
curl -X POST http://127.0.0.1:8000/api/v1/generate-speech \
  -H 'Content-Type: application/json' \
  -d '{"text":"Cześć, to test systemu."}'

# OSINT
curl "http://127.0.0.1:8000/api/v1/osint-search?query=otwartezrodla+cybersecurity"

# WHOIS
curl "http://127.0.0.1:8000/api/v1/whois?domain=example.com"

# Briefing
curl "http://127.0.0.1:8000/api/v1/get-briefing?city=Warszawa&ticker=AAPL"
```

Odpowiedzi TTS/briefing zwracają `audio_url` (np. `/audio/tts_xxx.mp3`).

## Struktura

- `main.py` — FastAPI app + CORS + static audio
- `api/routes.py` — endpointy
- `services/tts_service.py` — silniki TTS (Edge/Piper/pyttsx3)
- `services/rss_service.py` — RSS + Gemini + dane rynkowe
- `services/briefing_service.py` — składanie briefingu
- `services/osint_service.py` — proste OSINT (DuckDuckGo/Whois)
- `services/chaos_engine.py` — losowe odpowiedzi/chaos

## Integracja z cyber-sygnal

Oba projekty mogą działać razem:

- `cyber-sygnal` (`127.0.0.1:8777`) zbiera newsy RSS/cyber i ma UI.
- `RSS--do-cybertts` (`127.0.0.1:8000`) robi TTS/briefingi.

W `cyber-sygnal` przy każdym wpisie jest przycisk **„Czytaj (hub)”** — wysyła tekst do lokalnego `RSS--do-cybertts` i odtwarza audio.
`RSS--do-cybertts` ma też endpointy:

```bash
# wpisy z cyber-sygnal
curl "http://127.0.0.1:8000/api/v1/cyber-signal/items?limit=5"

# briefing audio z cyber-sygnal
curl "http://127.0.0.1:8000/api/v1/cyber-signal/briefing?limit=5&category=Podatności"
```

Opcjonalnie możesz wskazać ścieżkę/API:

```env
CYBER_SYGNAL_ITEMS_PATH=/home/h5n1/Projekty/Projekty-Technoporada/cyber-sygnal/data/items.json
CYBER_SYGNAL_API=http://127.0.0.1:8777/api/items
```

## Pomysły na kolejne kroki (sensowne)

- Dodać cache dla RSS/OSINT/briefingów (mniej requestów, szybsze odpowiedzi).
- Dodać normalne logowanie + `request_id` (łatwiejszy debug).
- Dodać testy (`pytest`) dla endpointów i serwisów (mock HTTP/AI).
- Oddzielić „pogodę” na prawdziwy provider API (teraz jest placeholder).
- Dodać kolejkę zadań (np. briefing w tle) i TTL/czyszczenie starych plików audio.
- Dodać auth/token dla endpointów, jeśli ma to wyjść poza localhost.
- Dodać Dockerfile + docker-compose dla szybkiego deployu.

## Uwaga

OSINT opiera się na prostym scrapingu HTML (DuckDuckGo/Whois) — układ stron może się zmienić. Do stabilnego użycia lepiej podpiąć oficjalne API/providerów.

---
**Autor:** Arek h5n1@dr.com
