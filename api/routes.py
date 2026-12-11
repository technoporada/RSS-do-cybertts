from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from services.briefing_service import BriefingService
from services.chaos_engine import ChaosEngine
from services.osint_service import OSINTService
from services.rss_service import RssService
from services.tts_service import AUDIO_FILES_DIR, TtsEngineRegistry

from services.cyber_signal_service import CyberSignalService
from services.translate_service import translate_text


router = APIRouter()
chaos_engine = ChaosEngine()
briefing_service = BriefingService()
osint_service = OSINTService()
rss_service = RssService()
cyber_signal_service = CyberSignalService()


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)


class CommandRequest(BaseModel):
    command: str = Field(..., min_length=1, max_length=500)


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)
    source: str = Field("auto", max_length=16)
    target: str = Field("pl", max_length=16)


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/feeds")
async def list_feeds():
    return {"success": True, "feeds": sorted(rss_service.feeds.keys())}


@router.get("/osint-search")
async def osint_search(query: str):
    try:
        q = (query or "").strip()
        if not q:
            raise HTTPException(status_code=400, detail="Brak parametru query.")
        results = osint_service.search_duckduckgo(q)
        return {"success": True, "query": q, "results": results}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/whois")
async def whois_lookup(domain: str):
    try:
        d = (domain or "").strip()
        if not d:
            raise HTTPException(status_code=400, detail="Brak parametru domain.")
        result = osint_service.check_whois(d)
        return {"success": True, "domain": d, "result": result}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/get-briefing")
async def get_briefing(city: str = "Warszawa", ticker: str = "AAPL"):
    try:
        filename = briefing_service.create_daily_briefing(city.strip() or "Warszawa", ticker.strip() or "AAPL")
        return {
            "success": True,
            "audio_filename": filename,
            "audio_url": f"/audio/{filename}",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/cyber-signal/items")
async def cyber_signal_items(limit: int = 10, category: str | None = None):
    try:
        limit = max(1, min(int(limit), 50))
        items = cyber_signal_service.get_items(limit=50)
        if category:
            wanted = category.strip().lower()
            items = [i for i in items if str(i.get("category", "")).lower() == wanted]
        return {"success": True, "count": len(items[:limit]), "items": items[:limit]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cyber-signal/briefing")
async def cyber_signal_briefing(limit: int = 5, category: str | None = None):
    try:
        limit = max(1, min(int(limit), 20))
        text = cyber_signal_service.build_briefing_text(limit=limit, category=category)
        engine = TtsEngineRegistry.get_engine("edge")
        filename = engine.synthesize(text)
        return {
            "success": True,
            "audio_filename": filename,
            "audio_url": f"/audio/{filename}",
            "text": text,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/audio/{filename}")
async def get_audio(filename: str):
    # Serwowanie tylko bezpiecznych nazw plików z katalogu audio_files.
    safe_name = Path(filename).name
    if safe_name != filename or not safe_name.startswith("tts_"):
        raise HTTPException(status_code=400, detail="Nieprawidłowa nazwa pliku.")
    path = Path(AUDIO_FILES_DIR) / safe_name
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Plik audio nie istnieje.")
    media = "audio/mpeg" if path.suffix.lower() == ".mp3" else "audio/wav"
    return FileResponse(path, media_type=media, filename=safe_name)


@router.post("/generate-speech")
async def generate_speech(request: TTSRequest):
    try:
        text = (request.text or "").strip()
        if not text:
            raise HTTPException(status_code=400, detail="Brak tekstu do syntezy.")
        engine = TtsEngineRegistry.get_engine("edge")
        filename = engine.synthesize(text)
        return {
            "success": True,
            "audio_filename": filename,
            "audio_url": f"/audio/{filename}",
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process-command")
async def handle_command(request: CommandRequest):
    try:
        command = (request.command or "").strip()
        if not command:
            raise HTTPException(status_code=400, detail="Brak komendy.")
        # Sprawdź czy chaos engine ma coś do powiedzenia
        chaos_response = chaos_engine.generate_random_chaos_response()
        if chaos_response:
            return {"success": True, "response": chaos_response, "mode": "chaos"}
        return {"success": True, "response": f"Przetworzono: {command}", "mode": "normal"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/translate")
async def translate(request: TranslateRequest):
    try:
        result = translate_text(request.text, source=request.source, target=request.target)
        return {"success": True, **result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

