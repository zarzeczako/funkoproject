import asyncio
from playwright.async_api import async_playwright
import pandas as pd

async def run_scraper(search_query: str):
    async with async_playwright() as p:
        # Zostawiamy False, żebyś widział magię w tle
        browser = await p.chromium.launch(headless=False) 
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        url = f"https://www.ebay.com/sch/i.html?_nkw={search_query.replace(' ', '+')}&_sacat=0&LH_Sold=1"
        print(f"[Scraper] Wchodzę na: {url}")
        
        await page.goto(url)
        
        try:
            # ZMIANA CELOWNIKA: Szukamy głównego kontenera `.s-item`, jest bezpieczniejszy
            print("[Scraper] Czekam na wyrenderowanie listy aukcji...")
            await page.wait_for_selector(".s-item", timeout=15000)
        except Exception as e:
            print(f"\n[BŁĄD KRYTYCZNY] Ponowny problem z DOM. Zatrzymuję skrypt.")
            await browser.close()
            return pd.DataFrame()
        
        print("[Scraper] Znaleziono strukturę aukcji! Pobieranie danych...")
        
        # Zbieramy wszystkie kafelki z aukcjami
        items = await page.query_selector_all(".s-item")
        
        data = []
        for item in items:
            title_el = await item.query_selector(".s-item__title")
            price_el = await item.query_selector(".s-item__price")
            
            if title_el and price_el:
                title = await title_el.inner_text()
                price_str = await price_el.inner_text()
                
                # Ignorujemy fałszywy nagłówek, który eBay często wkleja na start
                if "Shop on eBay" in title:
                    continue
                
                try:
                    # Czyszczenie ceny - czasami bywa np. "10.00 to 15.00", bierzemy pierwszą
                    clean_price_str = price_str.lower().replace('$', '').replace('usd', '').replace(',', '').strip()
                    clean_price_str = clean_price_str.split(' to ')[0].split(' do ')[0] 
                    
                    price = float(clean_price_str.split(' ')[0])
                    data.append({"title": title, "price": price})
                except Exception:
                    # Ignorujemy dziwne formaty cen (np. licytacje w innej walucie bez dolara)
                    pass 
        
        await browser.close()
        return pd.DataFrame(data)

if __name__ == "__main__":
    print("\n--- Start Testu Ingestion Service (Playwright) ---")
    df = asyncio.run(run_scraper("Funko Pop Anime"))
    
    if not df.empty:
        print(f"\n[Scraper] Sukces! Wyciągnięto {len(df)} aukcji z eBaya bez API:")
        print(df.head(10).to_string(index=False))
    else:
        print("\n[BŁĄD] Dataframe jest pusty.")