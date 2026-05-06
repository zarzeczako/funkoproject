import os
import requests
import base64
from dotenv import load_dotenv

# Ładujemy zmienne z pliku .env
load_dotenv()

CLIENT_ID = os.getenv("EBAY_CLIENT_ID")
CLIENT_SECRET = os.getenv("EBAY_CLIENT_SECRET")
ENVIRONMENT = os.getenv("EBAY_ENVIRONMENT", "SANDBOX")

def get_ebay_token():
    print(f"\n[System] Inicjalizacja połączenia z eBay API ({ENVIRONMENT} Mode)...")
    
    if not CLIENT_ID or not CLIENT_SECRET:
        raise ValueError("Brak kluczy! Sprawdź plik .env.")

    # URL autoryzacyjny różni się w zależności od środowiska
    if ENVIRONMENT == "SANDBOX":
        oauth_url = "https://api.sandbox.ebay.com/identity/v1/oauth2/token"
    else:
        oauth_url = "https://api.ebay.com/identity/v1/oauth2/token"

    # Przygotowanie nagłówków (Base64 encoding)
    credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": f"Basic {encoded_credentials}"
    }
    
    payload = "grant_type=client_credentials&scope=https://api.ebay.com/oauth/api_scope"

    print("Wysyłanie zapytania o token...")
    response = requests.post(oauth_url, headers=headers, data=payload)
    
    if response.status_code == 200:
        token = response.json().get("access_token")
        print("\n🟢 SUKCES! Serwer przyznał nam Token Dostępu.")
        print(f"Token (pierwsze 20 znaków): {token[:20]}...")
        return token
    else:
        print("\n🔴 BŁĄD AUTORYZACJI!")
        print(f"Status Code: {response.status_code}")
        print(f"Odpowiedź serwera: {response.text}")
        return None

if __name__ == "__main__":
    get_ebay_token()