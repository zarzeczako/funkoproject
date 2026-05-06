import time
import requests
import os
from dotenv import load_dotenv

load_dotenv()
# Wklej swój prawdziwy klucz API z SerpApi
SERPAPI_KEY = os.getenv("SERPAPI_KEY")
API_URL = "http://127.0.0.1:8000/api/v1/evaluate"

SEARCH_QUERIES = [
    "Funko Pop Chase edition", # Tu są największe marże
    "Funko Pop collection lot", # Ludzie sprzedają całe kartony za grosze
    "Funko Pop SDCC exclusive",
    "Funko Pop Marvel glow in the dark",
    "Funko Pop Anime vaulted" # Wycofane z produkcji
]

def fetch_live_market_data():
    print("🌐 [Worker] Inicjalizacja połączenia z SerpApi...")
    
    for query in SEARCH_QUERIES:
        print(f"\n📦 Szukam: {query}")
        # Używamy stabilniejszego silnika (zwykłe wyszukiwanie Google + zakładka Zakupy)
        params = {
            "engine": "google",
            "tbm": "shop",
            "q": query,
            "api_key": SERPAPI_KEY
        }
        
        try:
            response = requests.get("https://serpapi.com/search", params=params)
            data = response.json()
            
            # --- DIAGNOSTYKA BŁĘDÓW ---
            if "error" in data:
                print(f"  ❌ Błąd SerpApi: {data['error']}")
                continue
            # --------------------------

            if "shopping_results" in data:
                for item in data["shopping_results"][:5]:
                    title = item.get("title", "Brak tytułu").lower() # Małe litery do analizy
                    price_raw = item.get("extracted_price", item.get("price", "0"))
                    merchant = item.get("source", "Sklep")
                    
                    # --- OPTYMALIZACJA NLP: Odrzucamy "Paczki" i fałszywki ---
                    blacklist = ["bundle", "lot", "collection", "mystery box", "custom", "protector only"]
                    if any(bad_word in title for bad_word in blacklist):
                        print(f"  🛑 Odrzucono (Blacklist): {item.get('title')[:35]}")
                        continue
                    try:
                        if isinstance(price_raw, (float, int)):
                            price = float(price_raw)
                        else:
                            price = float(str(price_raw).replace("$", "").replace(",", "").strip())
                    except ValueError:
                        continue
                        
                    payload = {"title": title, "price": price}
                    api_resp = requests.post(API_URL, json=payload)
                    
                    if api_resp.status_code == 200:
                        res = api_resp.json()
                        status = res['status']
                        print(f"  [{merchant}] {title[:35]}... | Cena: ${price} | AI: {status}")
                    
                    time.sleep(300) # Odstęp dla API
            else:
                # Jeśli znowu będzie pusto, zobaczymy strukturę JSON-a na własne oczy
                print(f"  ⚠️ Brak 'shopping_results'. Odpowiedź API zawiera tylko klucze: {list(data.keys())}")
                
        except Exception as e:
            print(f"  ⚠️ Błąd sieci/API: {str(e)}")

if __name__ == "__main__":
    print("🚀 Odpalanie Live Workera (Tryb Debug)")
    fetch_live_market_data()