import feedparser
import os
import yfinance as yf
from dotenv import load_dotenv

load_dotenv()


class RssService:
    def __init__(self):
        self.feeds = {
            "niebezpiecznik": "https://niebezpiecznik.pl/feed/",
            "zaufana_trzecia_strona": "https://zaufanatrzeciastrona.pl/feed/",
            "dobreprogramy": "https://www.dobreprogramy.pl/rss.xml",
            "spidersweb": "https://spidersweb.pl/feed"
        }
        self._model = None

    def _get_model(self):
        if self._model is not None:
            return self._model
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise RuntimeError("Brak GOOGLE_API_KEY w środowisku/.env")
        import google.generativeai as genai  # lazy import
        genai.configure(api_key=api_key)
        self._model = genai.GenerativeModel('gemini-1.5-flash')
        return self._model

    def get_localized_content(self, topic: str):
        """Pobiera RSS z predefiniowanej listy, tłumaczy/streszcza przez Gemini na polski."""
        url = self.feeds.get(topic)
        if not url:
            return "Nie znaleziono takiego źródła RSS."

        feed = feedparser.parse(url)
        entries = getattr(feed, "entries", []) or []
        if not entries:
            return f"Brak wpisów RSS dla źródła: {topic}."

        content = "\n".join(
            f"{getattr(entry, 'title', '')}: {getattr(entry, 'summary', '')}"
            for entry in entries[:3]
        ).strip()
        if not content:
            return f"Źródło {topic} nie zwróciło treści do podsumowania."

        prompt = (
            f"Jesteś asystentem bezpieczeństwa i technologii. "
            f"Stwórz krótkie, naturalnie brzmiące podsumowanie po polsku dla typu: {topic}. "
            f"Tekst źródłowy: {content}"
        )

        model = self._get_model()
        response = model.generate_content(prompt)
        return getattr(response, "text", None) or "Nie udało się wygenerować podsumowania."

    def get_weather(self, city: str):
        return f"Pogoda w {city}: Aktualnie wtyczka API jest w trybie symulacji."

    def get_stocks(self, ticker: str):
        """Pobiera dane giełdowe za pomocą yfinance."""
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="1d")
            if hist is None or hist.empty or "Close" not in hist:
                return f"Giełda {ticker}: brak danych z rynku."
            price = hist["Close"].iloc[-1]
            return f"Giełda {ticker}: Aktualna cena to {float(price):.2f}."
        except Exception as e:
            return f"Giełda {ticker}: Błąd pobierania danych: {str(e)}"
