import pandas as pd

# Importujemy nasz silnik AI (Mózg)
from production_engine import FunkoArbitrageEngine

# Importujemy kod dostarczony na początku (Ręce pobierające dane)
from ebay_sold_items_fetcher import FunkoPopFetcher

def run_live_arbitrage_radar():
    print("\n" + "="*70)
    print("🔥 URUCHAMIANIE: FUNKO POP LIVE ARBITRAGE RADAR 🔥")
    print("="*70)
    
    # 1. Inicjalizacja sztucznej inteligencji
    engine = FunkoArbitrageEngine()
    
    # 2. Inicjalizacja połączenia z API eBaya
    try:
        fetcher = FunkoPopFetcher()
        print("[System] Połączono z eBay API pomyślnie.")
    except ValueError as e:
        print(f"\n[BŁĄD KRYTYCZNY] Konfiguracja eBay: {e}")
        print("Upewnij się, że masz plik .env z kluczami!")
        return

    # 3. Zaczynamy nasłuch rynku
    search_query = "Funko Pop Anime"
    print(f"\n[Odpytywanie eBay API o najnowsze aukcje dla: '{search_query}']...")
    
    # Pobieramy 15 ostatnich zakończonych aukcji
    df_ebay = fetcher.fetch_funko_pops(search_term=search_query, limit=15)

    if df_ebay.empty:
        print("\n[Wynik] Brak danych z eBay. Pamiętaj, że Sandbox może być pusty o tej porze!")
        print("Gdy konto zostanie zatwierdzone, zmień EBAY_ENVIRONMENT w pliku .env na PRODUCTION.")
        return

    print(f"[Wynik] Pobrano {len(df_ebay)} surowych aukcji z eBay. Przekazywanie do silnika AI...\n")
    print("-" * 70)
    
    # 4. Ewaluacja każdej pobranej aukcji w czasie rzeczywistym
    for index, row in df_ebay.iterrows():
        title = row['Item Title']
        price = row['Sale Price']
        
        # Odrzucamy aukcje bez zdefiniowanej ceny (czasem Sandbox wypluwa takie śmieci)
        if pd.isna(price) or price <= 0:
            continue

        # MAGIA: Przepuszczamy brudny tytuł i cenę przez nasz cały rurociąg
        result = engine.evaluate_live_auction(title, price)
        
        # Wyświetlanie wyników biznesowych
        color = "🟢 BUY " if result['status'] == 'BUY' else "🔴 PASS"
        
        print(f"{color} | CENA: ${result['asking_price']:>6.2f} | TYTUŁ: {result['raw_title'][:45]}...")
        
        if result['status'] == 'BUY':
            print(f"   => Rozpoznano jako: {result['matched_item']}")
            print(f"   => Wycena AI: ${result['predicted_fmv']} | Potencjalny Zysk: ${result['expected_profit']}")
            print(f"   => {result['reason']}")
            
        print("-" * 70)

if __name__ == "__main__":
    run_live_arbitrage_radar()