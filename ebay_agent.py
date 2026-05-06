import os
import requests
from dotenv import load_dotenv

# Ładujemy klucze z .env
load_dotenv()
EBAY_CLIENT_ID = os.getenv("EBAY_CLIENT_ID")
EBAY_CLIENT_SECRET = os.getenv("EBAY_CLIENT_SECRET")

# Używamy środowiska PRODUCTION, bo szukamy prawdziwych okazji, a nie testowych!
AUTH_URL = "https://api.ebay.com/identity/v1/oauth2/token"
BROWSE_API_URL = "https://api.ebay.com/buy/browse/v1/item_summary/search"

def get_ebay_token():
    """Pobiera token dostępu do eBaya (ważny 2 godziny)."""
    if not EBAY_CLIENT_ID or not EBAY_CLIENT_SECRET:
        print("❌ BŁĄD: Brak kluczy eBaya w pliku .env!")
        return None
        
    payload = {
        "grant_type": "client_credentials",
        "scope": "https://api.ebay.com/oauth/api_scope"
    }
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    
    try:
        resp = requests.post(AUTH_URL, auth=(EBAY_CLIENT_ID, EBAY_CLIENT_SECRET), data=payload, headers=headers)
        resp.raise_for_status()
        return resp.json().get("access_token")
    except Exception as e:
        print(f"❌ [eBay Agent] Błąd autoryzacji: {e}")
        return None

def fetch_live_opportunities(search_term="Funko Pop", limit=10):
    """
    Pobiera NAJNOWSZE aukcje Kup Teraz (FIXED_PRICE), a nie historyczne.
    To jest klucz do arbitrażu!
    """
    token = get_ebay_token()
    if not token:
        return []

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 🛠️ FILTRY ARBITRAŻOWE:
    # buyingOptions:{FIXED_PRICE} -> Tylko "Kup Teraz" (żadnych licytacji, na których trzeba czekać)
    # price:[5..100] -> Odrzucamy śmieci poniżej $5 i fałszywe oferty za $1000
    params = {
        "q": search_term,
        "filter": "buyingOptions:{FIXED_PRICE},price:[5..100],priceCurrency:USD",
        "limit": limit,
        "sort": "newlyListed" # 🚀 Najważniejsze: sortujemy od najświeższych!
    }

    print(f"📡 [eBay Agent] Skanowanie rynku: Szukam najnowszych aukcji '{search_term}'...")
    
    try:
        response = requests.get(BROWSE_API_URL, headers=headers, params=params)
        response.raise_for_status()
        
        items = response.json().get("itemSummaries", [])
        results = []
        
        for item in items:
            title = item.get("title", "")
            price = float(item.get("price", {}).get("value", 0))
            # Wyciągamy URL obrazka dla YOLO!
            image_url = item.get("image", {}).get("imageUrl", "")
            
            if price > 0 and title:
                results.append({
                    "title": title,
                    "price": price,
                    "image_url": image_url,
                    "item_id": item.get("itemId")
                })
                
        print(f"✅ [eBay Agent] Znaleziono {len(results)} świeżych okazji.")
        return results
        
    except Exception as e:
        print(f"❌ [eBay Agent] Błąd pobierania danych: {e}")
        return []