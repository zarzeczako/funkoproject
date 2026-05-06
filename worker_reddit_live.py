import time
import requests
import re
from worker_base import BaseMarketWorker

class RedditLiveWorker(BaseMarketWorker):
    def __init__(self):
        super().__init__(source_name="r/funkoswap")
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 FunkoArbitrage/1.0'
        }
        self.seen_posts = set()

    def fetch_latest_posts(self):
        # Pobieramy aż 25 ostatnich postów, żeby mieć większą próbkę
        url = "https://www.reddit.com/r/funkoswap/new.json?limit=25"
        
        try:
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 429:
                print(f"[{self.source_name}] ⚠️ Rate limit Reddita. Zwalniam na 30 sekund...")
                time.sleep(30)
                return []
                
            if response.status_code != 200:
                print(f"[{self.source_name}] Błąd HTTP: {response.status_code}")
                return []

            return response.json().get('data', {}).get('children', [])
            
        except Exception as e:
            print(f"[{self.source_name}] Błąd pobierania: {e}")
            return []

    def parse_reddit_post(self, title, body):
        try:
            title_lower = title.lower()
            
            # --- TWARDA CZARNA LISTA REDDITA ---
            # Odrzucamy: poszukiwania (ISO), pudełka (protectors), zbiórcze tagi, duże kolekcje
            blacklist = ["iso", "megathread", "protector", "collection", "mystery box", "w t"]
            if any(bad_word in title_lower for bad_word in blacklist):
                return None, 0.0, "Śmieci / Blacklist"
            # -----------------------------------

            text_to_search = f"{title} {body}"
            price_match = re.search(r'\$(\d+(?:\.\d{2})?)', text_to_search)
            price = float(price_match.group(1)) if price_match else 0.0
            
            clean_title = re.sub(r'\[.*?\]', '', title).replace('PayPal', '').strip()
            
            if price == 0.0:
                return clean_title, 0.0, "Brak ceny ($)"
            if len(clean_title) < 5:
                return clean_title, price, "Tytuł za krótki"
                
            return clean_title, price, "OK"
        except Exception:
            return None, 0.0, "Błąd parsowania"

    def run(self):
        print(f"🚀 Uruchamiam Live Scraper dla {self.source_name} (Metoda .json)")
        print("Nasłuchuję szarego rynku... (Włącz Dashboard w React!)\n")
        
        while True:
            posts = self.fetch_latest_posts()
            print(f"📡 [KONTROLA] Pobrano {len(posts)} postów z API Reddita.")
            
            new_posts_count = 0
            
            for post_obj in posts:
                post_data = post_obj.get('data', {})
                post_id = post_data.get('id')
                title_raw = post_data.get('title', '')
                body_raw = post_data.get('selftext', '')
                permalink = f"https://www.reddit.com{post_data.get('permalink', '')}"
                
                if post_id not in self.seen_posts:
                    self.seen_posts.add(post_id)
                    new_posts_count += 1
                    
                    title, price, status = self.parse_reddit_post(title_raw, body_raw)
                    
                    if status == "OK":
                        print(f"  🟢 ZNALEZIONO OFERTĘ: {title[:40]}... | ${price}")
                        self.send_to_engine(title, price, raw_url=permalink)
                    else:
                        print(f"  ⚪ ODRZUCAM (Powód: {status}): {title_raw[:40]}...")
            
            if new_posts_count == 0:
                print("  💤 Brak nowych postów. Czekam...")
            
            print("-" * 50)
            time.sleep(15)

if __name__ == "__main__":
    worker = RedditLiveWorker()
    worker.run()