import random
import time
import logging
from datetime import datetime

# Konfiguracja logowania dla chaosu
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ChaosEngine")

class ChaosEngine:
    """Moduł symulujący chaos i testujący stabilność systemu."""
    
    def __init__(self):
        self.active_effects = []
        self.prophecies = [
            "Twój kod się zawali o 3:00 AM",
            "Framework Cię zdradzi",
            "Bugi są cechą, nie błędem",
            "Chaos jest przyszłością",
            "Stabilność to iluzja"
        ]

    def generate_random_chaos_response(self) -> str:
        """Generuje chaotyczną odpowiedź zamiast standardowej."""
        if random.random() < 0.2:  # 20% szans na 'chaos'
            return f"[CHAOS] {random.choice(self.prophecies)}"
        return None

    def simulate_workload(self, duration=2):
        """Symuluje obciążenie (odpowiednik chaos_kernel CPU chaos)."""
        logger.info(f"Symuluję obciążenie przez {duration}s...")
        # Prosta symulacja pracy
        start = time.time()
        while time.time() - start < duration:
            _ = [i**2 for i in range(1000)]
        logger.info("Symulacja zakończona.")
        return "Obciążenie pomyślnie zasymulowane."
