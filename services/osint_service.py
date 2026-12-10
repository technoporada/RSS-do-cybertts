import requests
import random
from bs4 import BeautifulSoup
import re
from urllib.parse import quote_plus

class OSINTService:
    def __init__(self):
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36'
        ]

    def _get_headers(self):
        return {'User-Agent': random.choice(self.user_agents)}

    def search_duckduckgo(self, query):
        """Przeszukuje DuckDuckGo i zwraca podsumowanie."""
        try:
            url = f"https://html.duckduckgo.com/html/?q={quote_plus(str(query))}"
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            results = []
            for result in soup.find_all('div', class_='result')[:3]:  # Bierzemy tylko 3 wyniki dla TTS
                title_el = result.find('a', class_='result__a')
                snippet_el = result.find('a', class_='result__snippet')
                if not title_el or not snippet_el:
                    continue
                title = title_el.get_text(strip=True)
                snippet = snippet_el.get_text(strip=True)
                if title or snippet:
                    results.append(f"{title}: {snippet}")

            return "\n".join(results) if results else "Brak wyników."
        except Exception as e:
            return f"Błąd w DuckDuckGo: {str(e)}"

    def check_whois(self, domain):
        """Podstawowy Whois przez stronę (bezpieczniejszy niż surowe porty)."""
        try:
            safe_domain = quote_plus(str(domain).strip())
            url = f"https://www.whois.com/whois/{safe_domain}"
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            # Prosty parser danych Whois
            raw_data = soup.find('div', id='df_raw') or soup.find('pre', id='registryData')
            if raw_data:
                text = raw_data.get_text()
                # Wyciągnij proste dane
                registrar = re.search(r'Registrar:\s*(.+)', text)
                name = registrar.group(1).strip() if registrar else 'nieznanym rejestratorze'
                return f"Domena {domain} jest zarejestrowana w {name}."
            return "Brak danych Whois."
        except Exception as e:
            return f"Błąd Whois: {str(e)}"
