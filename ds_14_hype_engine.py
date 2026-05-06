from pytrends.request import TrendReq
import pandas as pd
import time

class FunkoHypeEngine:
    def __init__(self):
        # Inicjalizacja połączenia z Google Trends
        self.pytrends = TrendReq(hl='en-US', tz=360)
        print("[Hype Engine] Podłączono do Google Trends API.")

    def calculate_momentum(self, franchise_name: str) -> dict:
        """
        Pobiera dane z ostatnich 90 dni dla danej franczyzy i liczy, czy trend rośnie.
        """
        print(f"[Hype Engine] Skanowanie globalnego hype'u dla: {franchise_name}...")
        
        try:
            # Tworzymy zapytanie do Google (np. "Invincible series", "Naruto")
            self.pytrends.build_payload([franchise_name], timeframe='today 3-m')
            df = self.pytrends.interest_over_time()
            
            if df.empty:
                return {"trend_multiplier": 1.0, "status": "STAGNANT"}
            
            # Analiza matematyczna trendu
            # Dzielimy 90 dni na dwie połowy: ostatnie 14 dni vs reszta
            recent_avg = df.iloc[-14:][franchise_name].mean()
            historical_avg = df.iloc[:-14][franchise_name].mean()
            
            # Unikamy dzielenia przez zero
            if historical_avg == 0:
                historical_avg = 0.1
                
            growth_ratio = recent_avg / historical_avg
            
            # Logika decyzyjna (Katalizatory)
            if growth_ratio > 1.5:
                # Wyszukiwania skoczyły o ponad 50% (np. wyszedł zwiastun / nowy sezon)
                return {
                    "trend_multiplier": 1.4, # Zwiększamy wycenę modelu o 40%
                    "status": "🔥 HYPER-TRENDING",
                    "growth_ratio": round(growth_ratio, 2)
                }
            elif growth_ratio > 1.15:
                return {
                    "trend_multiplier": 1.15,
                    "status": "📈 UPTREND",
                    "growth_ratio": round(growth_ratio, 2)
                }
            elif growth_ratio < 0.7:
                return {
                    "trend_multiplier": 0.8, # Trend umiera, tniemy wycenę o 20%
                    "status": "📉 DOWNTREND (DYING HYPE)",
                    "growth_ratio": round(growth_ratio, 2)
                }
            else:
                return {
                    "trend_multiplier": 1.0,
                    "status": "STABLE",
                    "growth_ratio": round(growth_ratio, 2)
                }
                
        except Exception as e:
            print(f"[Hype Engine] Błąd pobierania z Google: {e}")
            return {"trend_multiplier": 1.0, "status": "UNKNOWN"}

# --- SZYBKI TEST ---
if __name__ == "__main__":
    engine = FunkoHypeEngine()
    
    # Testujemy Twoje pomysły
    test_franchises = ["Invincible", "Fallout series", "Stranger Things"]
    
    for f in test_franchises:
        result = engine.calculate_momentum(f)
        print(f"Franczyza: {f}")
        print(f"Status: {result['status']} (Wzrost zapytań: {result.get('growth_ratio', 0)}x)")
        print(f"Modyfikator Ceny dla Silnika ML: {result['trend_multiplier']}x\n")
        time.sleep(2) # Google nie lubi spamu