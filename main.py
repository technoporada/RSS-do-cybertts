from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from api.routes import router as api_router
from services.tts_service import AUDIO_FILES_DIR
import os
import uvicorn

# Inicjalizacja "Mega TTS/Automation Hub"
app = FastAPI(
    title="Mega TTS Automation Hub",
    description="Profesjonalna platforma TTS i automatyzacji zintegrowana z chaos-engine.",
    version="2.0.0"
)

# Konfiguracja CORS (domyślnie otwarte dla lokalnego dev; w produkcji ustaw CORS_ORIGINS)
cors_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",") if o.strip()]
allow_credentials = cors_origins != ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins or ["*"],
    allow_credentials=allow_credentials,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs(AUDIO_FILES_DIR, exist_ok=True)
app.mount("/audio", StaticFiles(directory=AUDIO_FILES_DIR), name="audio")

# Rejestracja modułów API
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "status": "online",
        "system": "Mega TTS/Automation Hub",
        "description": "System gotowy do pracy. Dostępne API w /api/v1"
    }


if __name__ == "__main__":
    print("=== Uruchamiam Mega TTS/Automation Hub ===")
    uvicorn.run(app, host="127.0.0.1", port=8000)
