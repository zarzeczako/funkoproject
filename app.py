from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import text
import uvicorn
import time
import math
import random
import requests
from production_engine import FunkoArbitrageEngine
from database import init_db, get_db, EvaluationRecord, FunkoCatalog, SessionLocal
from ds_14_hype_engine import FunkoHypeEngine
from ultralytics import YOLO
from PIL import Image
from io import BytesIO
import requests
from PIL import Image
from io import BytesIO
import os
from dotenv import load_dotenv
from ebay_agent import fetch_live_opportunities
from fastapi import BackgroundTasks
# --- GLOBALNE ZMIENNE DLA MODELI ---
# Inicjujemy je jako None. Załadują się dopiero przy starcie serwera w funkcji lifespan.
engine_ml = None
hype_engine = None
HYPE_CACHE = {}
vision_model = None
load_dotenv()
SERPAPI_KEY = os.getenv("SERPAPI_KEY") 
@asynccontextmanager
async def lifespan(app: FastAPI):
    global engine_ml, hype_engine, vision_model
    
    print("⏳ Uruchamianie bazy danych...")
    init_db()
    db = SessionLocal()
    try:
        db.execute(text("ALTER TABLE evaluations ADD COLUMN yolo_status VARCHAR DEFAULT 'NONE';"))
        db.commit()
        print("✅ Dodano nową kolumnę 'yolo_status' do bazy danych!")
    except Exception:
        db.rollback() # Kolumna już istnieje, ignorujemy
    finally:
        db.close()
    print("🧠 Ładowanie silnika Hype Engine...")
    hype_engine = FunkoHypeEngine()
    
    print("🌲 Trenowanie i ładowanie modeli Machine Learning (To potrwa kilka sekund)...")
    engine_ml = FunkoArbitrageEngine()
    
    print("👁️ Ładowanie modelu Computer Vision (YOLOv8)...")
    try:
        # Zwróć uwagę na nową ścieżkę i użycie YOLO()
        vision_model = YOLO('runs/detect/train-2/weights/best.pt')
        print("✅ Model YOLO załadowany pomyślnie!")
    except Exception as e:
        print(f"⚠️ Nie znaleziono pliku best.pt. Model YOLO będzie niedostępny. Błąd: {e}")
        vision_model = None
        
    print("🚀 API gotowe do przyjmowania requestów!")
    yield
    
    print("🛑 Wyłączanie silników i czyszczenie pamięci...")
    HYPE_CACHE.clear()

# Wpinamy cykl życia do aplikacji (Dopiero TUTAJ, po zdefiniowaniu funkcji!)
app = FastAPI(title="Funko Arbitrage PRO Engine", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)
class VisionRequest(BaseModel):
    image_url: str

@app.post("/api/v1/analyze_box")
def analyze_box_image(req: VisionRequest):
    if not vision_model:
        raise HTTPException(status_code=503, detail="Model YOLO nie został jeszcze wygenerowany.")
        
    if not req.image_url:
        raise HTTPException(status_code=400, detail="Brak obrazu wejściowego")
        
    print(f"👁️ [Sticker Engine YOLO] Analiza URL: {req.image_url[:50]}...")
    
    try:
        response = requests.get(req.image_url, timeout=5)
        response.raise_for_status()
        
        # Ładujemy obraz
        img = Image.open(BytesIO(response.content)).convert('RGB')
        
        # 🚀 PRAWDZIWA MAGIA YOLO: Wrzucamy obraz, YOLO szuka obiektów
        results = vision_model(img, conf=0.10)[0] 
        
        detected_class = "NONE"
        confidence = 99.0
        
        # Jeśli YOLO narysowało przynajmniej jedną ramkę (znalazło naklejkę)
        if len(results.boxes) > 0:
            # Szukamy ramki z największą pewnością (jakby znalazł dwie na raz)
            best_box = max(results.boxes, key=lambda b: float(b.conf[0]))
            
            # Pobieramy ID klasy (0 lub 1) i zamieniamy na jej nazwę (np. 'CHASE')
            class_id = int(best_box.cls[0])
            confidence = float(best_box.conf[0]) * 100
            
            # Normalizujemy nazwę (YOLO zwraca to, co wpisałeś w makesense.ai)
            raw_name = vision_model.names[class_id]
            if "CHASE" in raw_name.upper():
                detected_class = "SPECIAL_EDITION"
            elif "SPECIAL" in raw_name.upper():
                detected_class = "CHASE"
        
        print(f"🧠 [YOLO] Wykryto: {detected_class} z pewnością: {confidence:.1f}%")
        
        # ========================================================
        # LORE DATABASE
        # ========================================================
        lore_db = {
            "CHASE": {
                "multiplier": 3.5,
                "message": "Wykryto żółtą naklejkę CHASE (Model YOLO)! Te warianty mają nakład 1/6. Rzadkość ta historycznie gwarantuje drastyczny skok wartości na rynku wtórnym i wysoką płynność.",
                "color": "text-yellow-400"
            },
            "SPECIAL_EDITION": {
                "multiplier": 1.25,
                "message": "Wykryto srebrną naklejkę Special Edition (Model YOLO). Oznacza dystrybucję zagraniczną lub ekskluzywność sieciową. Delikatnie podnosi wartość i zainteresowanie.",
                "color": "text-blue-400"
            },
            "NONE": {
                "multiplier": 1.0,
                "message": "Wersja Standardowa (Common). System YOLO nie wykrył żadnych rzadkich markerów (brak ramek detekcyjnych na pudełku). Wycena jest tożsama z bazowym FMV.",
                "color": "text-gray-400"
            }
        }
        
        result_data = lore_db.get(detected_class, lore_db["NONE"])
        
        return {
            "status": detected_class,
            "confidence": confidence,
            "message": result_data["message"],
            "multiplier": result_data["multiplier"],
            "color": result_data["color"]
        }
            
    except Exception as e:
        print(f"❌ [Vision Engine] Błąd analizy: {e}")
        raise HTTPException(status_code=500, detail=str(e))
class AuctionItem(BaseModel):
    title: str
    price: float

@app.get("/api/v1/warehouse/reports")
def get_warehouse_reports(db: Session = Depends(get_db)):
    try:
        # RAPORT 1: Wykres (Dodane sekundy dla unikalności i ROUND dla ucięcia ułamków)
        query_1 = text("""
            SELECT 
                substr(CAST(timestamp AS TEXT), 12, 8) as time,
                matched_item,
                expected_profit,
                ROUND(CAST(AVG(expected_profit) OVER (
                    ORDER BY timestamp ASC 
                    ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
                ) AS numeric), 2) as rolling_avg
            FROM evaluations
            ORDER BY timestamp DESC
            LIMIT 30;
        """)
        
        # RAPORT 2: Ranking (Priorytetyzacja HYPED)
        query_2 = text("""
            WITH UniqueItems AS (
                SELECT 
                    status,
                    matched_item,
                    MAX(asking_price) as asking_price,
                    MAX(expected_profit) as expected_profit
                FROM evaluations
                WHERE status LIKE '%BUY%'
                GROUP BY status, matched_item
            ),
            RankedEvaluations AS (
                SELECT 
                    status,
                    matched_item,
                    asking_price,
                    expected_profit,
                    RANK() OVER (
                        PARTITION BY status 
                        ORDER BY expected_profit DESC
                    ) as profit_rank
                FROM UniqueItems
            )
            SELECT * FROM RankedEvaluations
            WHERE profit_rank <= 5
            ORDER BY 
                CASE WHEN status LIKE '%HYPED%' THEN 0 ELSE 1 END, -- 🛠️ FIX: HYPED zawsze na szczycie!
                profit_rank;
        """)

        query_kpi = text("""
            SELECT 
                COUNT(*) as total_scans,
                COALESCE(SUM(CASE WHEN status LIKE '%BUY%' THEN expected_profit ELSE 0 END), 0) as total_potential_profit,
                COUNT(CASE WHEN is_anomaly = true THEN 1 END) as total_anomalies
            FROM evaluations;
        """)

        result_1 = db.execute(query_1).mappings().all()
        result_2 = db.execute(query_2).mappings().all()
        kpi_result = db.execute(query_kpi).mappings().first()

        return {
            "rolling_average": list(reversed([dict(row) for row in result_1])),
            "top_ranking": [dict(row) for row in result_2],
            "kpis": dict(kpi_result)
        }
    except Exception as e:
        print(f"❌ [Warehouse] Błąd SQL: {e}")
        raise HTTPException(status_code=500, detail="Błąd Hurtowni Danych")
@app.get("/health")
async def health():
    return {"status": "running"}
@app.post("/api/v1/evaluate")
def evaluate_auction(item: AuctionItem, db: Session = Depends(get_db)):
    if not engine_ml or not hype_engine:
        raise HTTPException(status_code=503, detail="Silniki ML jeszcze się ładują.")

    try:
        # 1. Nasz lokalny silnik ML
        result = engine_ml.evaluate_live_auction(item.title, item.price)
        matched_name = result.get('matched_item')
        base_fmv = result.get('predicted_fmv', 0.0)
        
        # 2. Szukamy w Złotym Katalogu
        catalog_entry = None
        if matched_name:
            catalog_entry = db.query(FunkoCatalog).filter(FunkoCatalog.official_title == matched_name).first()

        franchise = catalog_entry.franchise if catalog_entry else "General"
        official_img = catalog_entry.image_url if catalog_entry else None

        # =====================================================================
        # 🚀 NOWOŚĆ: MODUŁ AUTO-DISCOVERY (FALLBACK DO PRAWDZIWEGO INTERNETU)
        # =====================================================================
        if not matched_name or base_fmv == 0:
            print(f"⚠️ [Auto-Discovery] Model nie zna '{item.title}'. Szukam w Google Shopping...")
            try:
                resp = requests.get("https://serpapi.com/search", params={
                    "engine": "google",
                    "tbm": "shop",
                    "q": f"Funko Pop {item.title}",
                    "api_key": SERPAPI_KEY}, timeout=15)
                
                search_data = resp.json()
                
                if "shopping_results" in search_data and len(search_data["shopping_results"]) > 0:
                    # Bierzemy średnią cenę z 3 pierwszych wyników, żeby odrzucić skrajności
                    top_results = search_data["shopping_results"][:3]
                    prices = []
                    for res in top_results:
                        p_raw = res.get("extracted_price", 0)
                        if p_raw > 0: prices.append(p_raw)
                    
                    if prices:
                        base_fmv = sum(prices) / len(prices)
                        matched_name = top_results[0].get("title", item.title)
                        official_img = top_results[0].get("thumbnail", "https://placehold.co/400x400/111111/444444?text=Found+No+Image")
                        
                        print(f"  ✅ [Auto-Discovery] Znaleziono: {matched_name} za ~${base_fmv:.2f}")
                        
                        # (Opcjonalnie) Zapis w locie do bazy, żeby system się uczył
                        # Można to zakomentować, jeśli nie chcesz zaśmiecać bazy
                        new_catalog_entry = FunkoCatalog(
                            hobbydb_id=str(hash(matched_name)),
                            official_title=matched_name,
                            franchise="Auto-Discovered",
                            estimated_value=base_fmv,
                            image_url=official_img
                        )
                        try:
                            db.add(new_catalog_entry)
                            db.commit()
                        except IntegrityError:
                            db.rollback() # <--- TO NAPRAWIA BŁĄD 500!
                            print("  ⚠️ [Auto-Discovery] Figurka już jest w bazie. Pomijam duplikat.")
                        except Exception as e:
                            db.rollback()
                            print(f"  ❌ [Auto-Discovery] Błąd zapisu do bazy: {e}")
            except Exception as e:
                print(f"  ❌ [Auto-Discovery] Błąd: {e}")
        # =====================================================================

        # Jeśli auto-discovery też zawiodło, dajemy twardy fallback obrazka
        if not official_img:
            official_img = "https://placehold.co/400x400/111111/444444?text=Unrecognized+Asset"

        # 3. DYNAMICZNY HYPE ENGINE
        if franchise not in HYPE_CACHE:
            HYPE_CACHE[franchise] = hype_engine.calculate_momentum(franchise)
        
        momentum = HYPE_CACHE[franchise]
        final_fmv = round(base_fmv * momentum['trend_multiplier'], 2)
        profit = round(final_fmv - item.price, 2)

        # 4. ŁATANIE BŁĘDÓW ML (NaN)
        raw_conf = result.get('confidence', 0.0)
        safe_conf = 0.0 if isinstance(raw_conf, float) and math.isnan(raw_conf) else float(raw_conf)
        
        # Przy Auto-Discovery podbijamy pewność (bo mamy dowód z rynku)
        if franchise == "Auto-Discovered":
            safe_conf = 0.85

        safe_result = {
            'raw_title': item.title,
            'matched_item': matched_name or "Unrecognized Asset",
            'asking_price': item.price,
            'predicted_fmv': final_fmv,
            'expected_profit': profit,
            'is_anomaly': result.get('is_anomaly', False),
            'status': "BUY" if profit > 15 else "PASS", 
            'image': official_img,
            'momentum_status': momentum['status'] if matched_name else "UNKNOWN",
            'confidence': round(safe_conf * 100, 1)
        }

        # Podbicie statusu przy super trendzie
        if matched_name and momentum['trend_multiplier'] > 1.2 and safe_result['status'] == "BUY":
            safe_result['status'] = f"🔥 BUY (HYPED)"
            
        if not matched_name:
            safe_result['status'] = "PASS (Unrecognized)"

        # 5. ZAPIS DO HISTORII (Omijamy śmieci)
        if matched_name:
            db_record = EvaluationRecord(
                raw_title=str(safe_result['raw_title']),
                matched_item=str(safe_result['matched_item']),
                asking_price=float(safe_result['asking_price']),
                predicted_fmv=float(safe_result['predicted_fmv']),
                expected_profit=float(safe_result['expected_profit']),
                is_anomaly=bool(safe_result['is_anomaly']),
                status=str(safe_result['status'])
            )
            db.add(db_record)
            db.commit()

        return safe_result

    except Exception as e:
        print(f"💥 CRITICAL ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal Engine Error")
@app.get("/api/v1/search_variants")
def search_variants(q: str):
    """Zwraca do 5 propozycji wariantów z Google Shopping bez pełnej analizy ML."""
    if not SERPAPI_KEY or SERPAPI_KEY == "WSTAW_TUTAJ_SWOJ_KLUCZ_Z_SERPAPI":
        raise HTTPException(status_code=500, detail="Brak klucza SerpApi")
        
    try:
        resp = requests.get("https://serpapi.com/search", params={
            "engine": "google",
            "tbm": "shop",
            "q": f"Funko Pop {q}",
            "api_key": SERPAPI_KEY
        }, timeout=15)
        
        data = resp.json()
        results = []
        
        if "shopping_results" in data:
            for item in data["shopping_results"][:5]:
                price_raw = item.get("extracted_price", 0)
                if price_raw > 0:
                    results.append({
                        "title": item.get("title"),
                        "price": price_raw,
                        "thumbnail": item.get("thumbnail", "https://placehold.co/100x100/111111/444444?text=POP")
                    })
        return {"variants": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.get("/api/v1/history", tags=["Arbitrage"])
async def get_history(db: Session = Depends(get_db)):
    """Zwraca ostatnie 10 ocen z bazy danych."""
    return db.query(EvaluationRecord).order_by(EvaluationRecord.timestamp.desc()).limit(10).all()
# To jest serce naszego systemu strumieniowego. Zwróć uwagę, że przyjmuje BackgroundTasks.
@app.post("/api/v1/trigger_ebay_sync")
def trigger_ebay_sync(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Endpoint wyzwalający ręczne (lub zautomatyzowane) pobranie świeżych danych z eBaya
    i przepchnięcie ich przez cały rurociąg analityczny.
    """
    # Uruchamiamy to w tle, żeby frontend nie czekał 10 sekund na odpowiedź z eBaya i modeli.
    background_tasks.add_task(process_ebay_pipeline, db)
    return {"status": "success", "message": "Rozpoczęto synchronizację z rynkiem eBay w tle."}

def process_ebay_pipeline(db: Session):
    """Funkcja wykonująca ciężką pracę analityczną w tle."""
    print("\n" + "="*50)
    print("🌪️ URUCHAMIANIE PIPELINE'U ARBITRAŻOWEGO")
    print("="*50)
    
    # 1. Pobierz 10 najświeższych aukcji z "Kup Teraz"
    live_items = fetch_live_opportunities(search_term="Funko Pop", limit=10)
    
    for item in live_items:
        try:
            print(f"🔄 Analiza: {item['title'][:40]}... za ${item['price']}")
            
            # --- FAZA 1: Wycena Tekstowa (NLP + SerpAPI) ---
            # Tworzymy obiekt taki, jakiego oczekuje funkcja evaluate_auction
            auction_obj = AuctionItem(title=item['title'], price=item['price'])
            
            # Używamy naszej istniejącej funkcji, która robi całą magię wyceny i zapisuje do bazy
            # (Uwaga: normalnie evaluate_auction wyciąga db z Depends, tu podajemy ręcznie)
            result = evaluate_auction(item=auction_obj, db=db)
            
            # --- FAZA 2: Detekcja Wizualna (YOLOv8) ---
            # Jeśli aukcja ma obrazek i nasza wycena NLP powiedziała, że warto się jej przyjrzeć (np. cena > $10)
            if item['image_url'] and vision_model:
                vision_req = VisionRequest(image_url=item['image_url'])
                try:
                    vision_result = analyze_box_image(vision_req)
                    
                    # 🚀 ZAPIS DO BAZY: Szukamy rekordu, który przed chwilą stworzyła Faza 1
                    db_record = db.query(EvaluationRecord).filter(EvaluationRecord.raw_title == item['title']).order_by(EvaluationRecord.id.desc()).first()
                    
                    if db_record:
                        # Wpisujemy co YOLO zobaczyło
                        db_record.yolo_status = vision_result['status']
                        
                        # Złota Zasada Arbitrażu: Jeśli to Chase, ignorujemy normalne wyliczenia, to ZAWSZE JEST BUY!
                        if vision_result['status'] in ['CHASE', 'SPECIAL_EDITION']:
                            db_record.status = f"🔥 BUY ({vision_result['status']})"
                            print(f"  🚨 [JACKPOT] YOLO znalazło rzadką naklejkę i nadpisało wycenę!")
                            
                        db.commit()
                        
                except Exception as ve:
                    print(f"  ⚠️ [YOLO] Problem ze skanowaniem obrazka: {ve}")
                    
        except Exception as e:
            print(f"❌ Błąd w przepychaniu przedmiotu przez pipeline: {e}")

        # 🚀 NOWOŚĆ: THROTTLING (Oddech dla darmowych API)
        print("  ⏳ [Throttling] Czekam 1.5s na oddech dla Google API...")
        time.sleep(1.5)

    print("✅ PIPELINE ZAKOŃCZONY.")
    
if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)