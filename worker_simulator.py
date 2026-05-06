import time
import random
import requests

API_URL = "http://127.0.0.1:8000/api/v1/evaluate"

# Zaktualizowana baza tytułów (zawiera Invincible, Fallout i pułapki)
SAMPLE_TITLES = [
    "Funko Pop Invincible Omni-Man MINT IN BOX",
    "Funko Pop Fallout Vault Boy Loose OOB",
    "Funko Pop Anime Demon Slayer Tanjiro Glow Chase",
    "Funko Pop Star Wars Darth Vader Classic Mint",
    "FAKE SCAM Funko Pop Marvel Spider-Man Cheap", # Przynęta na anomalie
    "Invincible Battle Beast Funko Pop SDCC",
    "Funko Pop Movies - John Wick Minor Damage",
    "Lot of 3 Funko Pops Star Wars no boxes",
    "Funko Pop Anime - Naruto Kakashi PERFECT"
]

def run_worker():
    print("🚀 Uruchamianie Workera Ingestion (Live Stream Simulator)...")
    print("Bot zaczyna wrzucać aukcje na radar co kilka sekund.\n")

    while True:
        title = random.choice(SAMPLE_TITLES)
        price = round(random.uniform(5.0, 85.0), 2)
        
        payload = {
            "title": title,
            "price": price
        }
        
        try:
            print(f"[Worker] Wrzucam na radar: {title} za ${price}...")
            response = requests.post(API_URL, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                status = result['status']
                profit = result.get('expected_profit', 0)
                
                if 'BUY' in status:
                    print(f"   🟢 Decyzja: {status} (Zysk: +${profit})")
                elif 'ANOMALY' in status:
                    print(f"   🔴 Decyzja: {status} (Zablokowano)")
                else:
                    print(f"   ⚪ Decyzja: {status}")
            else:
                print(f"   ❌ Błąd API: {response.status_code} - {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("   ⚠️ Brak połączenia z API. Czy FastAPI na pewno działa?")
            
        time.sleep(random.uniform(2.0, 5.0))

if __name__ == "__main__":
    run_worker()