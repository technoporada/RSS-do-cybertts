import os
import uuid
import subprocess
import asyncio

# Miejsce na konfigurację katalogu audio
AUDIO_FILES_DIR = "audio_files"
os.makedirs(AUDIO_FILES_DIR, exist_ok=True)
PIPER_BIN = os.path.join("bin", "piper.exe")
PIPER_MODEL = os.path.join("bin", "pl_PL-nvoice-medium.onnx")

class TtsEngineRegistry:
    """Registry for managing different TTS engines."""
    
    @staticmethod
    def get_engine(engine_type="edge"): # Zmieniamy domyślny na edge
        if engine_type == "pyttsx3":
            return Pyttsx3Engine()
        elif engine_type == "piper":
            return PiperEngine()
        elif engine_type == "edge":
            return EdgeTtsEngine()
        else:
            raise ValueError(f"Unknown engine: {engine_type}")

class BaseTtsEngine:
    def synthesize(self, text: str) -> str:
        raise NotImplementedError

# ... (Pyttsx3Engine i PiperEngine pozostają bez zmian)
class Pyttsx3Engine(BaseTtsEngine):
    def __init__(self):
        import pyttsx3  # lazy import: optional dependency
        self.engine = pyttsx3.init()
        self._setup_voice()

    def _setup_voice(self):
        voices = self.engine.getProperty('voices')
        for voice in voices:
            if "polish" in voice.name.lower() or "pl-PL" in voice.id:
                self.engine.setProperty('voice', voice.id)
                break
        self.engine.setProperty('rate', 160)

    def synthesize(self, text: str) -> str:
        audio_filename = f"tts_{uuid.uuid4().hex}.wav"
        audio_path = os.path.join(AUDIO_FILES_DIR, audio_filename)
        self.engine.save_to_file(text, audio_path)
        self.engine.runAndWait()
        return audio_filename

class PiperEngine(BaseTtsEngine):
    def synthesize(self, text: str) -> str:
        audio_filename = f"tts_{uuid.uuid4().hex}.wav"
        audio_path = os.path.join(AUDIO_FILES_DIR, audio_filename)
        if not os.path.exists(PIPER_BIN):
            raise FileNotFoundError(f"Piper binary not found: {PIPER_BIN}")
        cmd = [PIPER_BIN, "--model", PIPER_MODEL, "--output_file", audio_path]
        process = subprocess.Popen(cmd, stdin=subprocess.PIPE, text=True)
        process.communicate(input=text)
        return audio_filename

class EdgeTtsEngine(BaseTtsEngine):
    def synthesize(self, text: str) -> str:
        audio_filename = f"tts_{uuid.uuid4().hex}.mp3"
        audio_path = os.path.join(AUDIO_FILES_DIR, audio_filename)
        # Edge-tts jest asynchroniczny; obsłuż zarówno sync jak i kontekst z działającą pętlą (FastAPI).
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            asyncio.run(self._generate_audio(text, audio_path))
        else:
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as ex:
                ex.submit(asyncio.run, self._generate_audio(text, audio_path)).result()
        return audio_filename

    async def _generate_audio(self, text, path):
        import edge_tts  # lazy import: optional dependency
        communicate = edge_tts.Communicate(text, "pl-PL-ZofiaNeural")
        await communicate.save(path)
