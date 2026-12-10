from services.rss_service import RssService
from services.tts_service import TtsEngineRegistry

class BriefingService:
    def __init__(self):
        self.rss = RssService()
        self.tts = TtsEngineRegistry.get_engine("edge")

    def create_daily_briefing(self, city: str, ticker: str):
        # 1. Agregacja danych
        # Pobieramy newsy z różnych źródeł
        news_security = self.rss.get_localized_content("niebezpiecznik")
        weather = self.rss.get_weather(city)
        stocks = self.rss.get_stocks(ticker)
        
        # 2. Składanie w jeden "snobistyczny" komunikat
        full_text = (
            f"Witaj, panie. Oto Twój poranny briefing. "
            f"Najważniejsze informacje ze świata bezpieczeństwa: {news_security}. "
            f"Pogoda w Twojej lokalizacji: {weather}. "
            f"Raport giełdowy: {stocks}. "
            f"To był raport na dzisiaj. Życzę owocnego dnia."
        )
        
        # 3. TTS
        return self.tts.synthesize(full_text)
