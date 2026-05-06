import requests

class BaseMarketWorker:
    def __init__(self, source_name):
        self.source_name = source_name
        self.api_url = "http://127.0.0.1:8000/api/v1/evaluate"

    def send_to_engine(self, title: str, price: float, raw_url: str = ""):
        payload = {
            "title": title,
            "price": price
        }
        
        try:
            resp = requests.post(self.api_url, json=payload)
            if resp.status_code == 200:
                result = resp.json()
                print(f"[{self.source_name}] {title[:30]}... | ${price} -> AI: {result['status']}")
            else:
                # TERAZ ZOBACZYMY PRAWDĘ: Drukuje kod błędu i to, co wypluło FastAPI
                print(f"[{self.source_name}] ❌ Błąd AI API ({resp.status_code}): {resp.text}")
        except Exception as e:
            print(f"[{self.source_name}] Błąd połączenia z lokalnym API: {e}")

    def run(self):
        raise NotImplementedError("Każdy worker musi mieć własną metodę run().")