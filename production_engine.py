import pandas as pd
import numpy as np
import math
# Importujemy WSZYSTKIE nasze wcześniejsze klocki
from archive_learning.ds_01_preprocessing import load_and_inspect_data, engineer_features
from archive_learning.ds_03_price_prediction import train_price_predictor
from archive_learning.ds_05_anomaly_detection import build_anomaly_detector
from archive_learning.ds_06_nlp_parser import FunkoTitleParser
from archive_learning.ds_07_entity_resolution import EntityResolutionEngine

class FunkoArbitrageEngine:
    """
    Produkcyjny Silnik Arbitrażowy. 
    Integruje NLP, Entity Resolution, Predykcję Ceny i Detekcję Anomalii w jeden rurociąg.
    """
    def __init__(self, data_path: str = "synthetic_funko_sales.csv"):
        print("[System] Inicjalizacja Funko Arbitrage Engine v1.0...")
        
        # 1. Ładowanie i czyszczenie bazy (Nasza "pamięć" o rynku)
        self.market_data = engineer_features(load_and_inspect_data(data_path))
        
        # 2. Inicjalizacja Parsera NLP (rozumienie języka z eBaya)
        self.nlp_parser = FunkoTitleParser()
        
        # 3. Zbudowanie wirtualnego katalogu HobbyDB na potrzeby AI Matchera
        catalog_df = self.market_data[['franchise', 'item_name', 'is_exclusive']].drop_duplicates().reset_index()
        catalog_df['catalog_id'] = catalog_df.index
        catalog_df['exclusive_type'] = catalog_df['is_exclusive'].apply(lambda x: 'Exclusive' if x else None)
        self.entity_engine = EntityResolutionEngine(catalog_df)
        
        # 4. Trenowanie Modeli AI (Mózg)
        self.pricing_model, self.model_features = train_price_predictor(self.market_data)
        self.anomaly_detector = build_anomaly_detector(self.market_data)
        
        print("\n[System] Wszystkie moduły załadowane. Silnik gotowy do przyjmowania strumienia z eBaya!\n")

    def evaluate_live_auction(self, raw_ebay_title: str, asking_price: float) -> dict:
        """
        Główna metoda przyjmująca pojedynczą aukcję i podejmująca decyzję finansową.
        """
        # KROK 1: Zrozumienie tekstu (Feature Extraction)
        parsed_features = self.nlp_parser.extract_features(raw_ebay_title)
        
        # KROK 2: Dopasowanie do katalogu (AI Matcher)
        match = self.entity_engine.match_item(raw_ebay_title, threshold=0.3)
        if not match['match_found']:
            return {"status": "REJECT", "reason": "Nie rozpoznano figurki w katalogu."}
        
        # Budujemy wektor cech dla wyłapanej figurki
        # (Zauważ, że bierzemy "wiek" z dzisiejszej daty na podstawie wyłapanej z katalogu franczyzy itd. - 
        # tu dla uproszczenia estymujemy średni wiek dla danej franczyzy, normalnie bralibyśmy z katalogu)
        avg_age = self.market_data[self.market_data['franchise'] == match['franchise']]['age_years'].mean()
        
        item_vector = pd.DataFrame([{
            'age_years': avg_age,
            'is_exclusive': parsed_features['is_exclusive'],
            'condition': parsed_features['condition'],
            'franchise': match['franchise'],
            'sale_price': asking_price # Dodajemy cenę, by sprawdzić anomalię
        }])

        # Przygotowanie zmiennych kategorycznych (Dummy encoding tak jak podczas treningu)
        X_item = item_vector[['age_years', 'is_exclusive']].copy()
        X_item['is_exclusive'] = X_item['is_exclusive'].astype(int)
        
        cond_dummies = pd.get_dummies(item_vector['condition'], prefix='cond')
        fran_dummies = pd.get_dummies(item_vector['franchise'], prefix='fran')
        X_item = pd.concat([X_item, cond_dummies, fran_dummies], axis=1)
        X_item = X_item.reindex(columns=self.model_features, fill_value=0)

        # KROK 3: Predykcja Ceny (Wycena)
        predicted_fmv = self.pricing_model.predict(X_item)[0]
        expected_profit = predicted_fmv - asking_price

        # KROK 4: Detekcja Anomalii (Czy to scam?)
        # Używamy całego wektora z dodaną ceną
        anomaly_flag = self.anomaly_detector.predict(item_vector)[0]
        is_safe = (anomaly_flag == 1) # 1 to norma, -1 to anomalia

        # KROK 5: Decyzja Biznesowa
        decision = "BUY" if (expected_profit > 15.0 and is_safe) else "PASS"
        
        return {
            "status": decision,
            "raw_title": raw_ebay_title,
            "matched_item": match['matched_clean_name'],
            "asking_price": asking_price,
            "predicted_fmv": round(predicted_fmv, 2),
            "expected_profit": round(expected_profit, 2),
            "is_anomaly": not is_safe,
            "reason": f"Zysk: ${expected_profit:.2f}. Anomalia: {not is_safe}"
        }

if __name__ == "__main__":
    # Inicjalizacja Silnika (Symuluje włączenie serwera backendowego)
    engine = FunkoArbitrageEngine()
    
    # SYMULACJA STRUMIENIA Z EBAYA W CZASIE RZECZYWISTYM (Live Stream)
    incoming_auctions = [
        # Scam z Chin: Niesamowicie niska cena za Exclusive'a
        {"title": "Funko Pop Anime Kakashi Lightning SDCC EXCLUSIVE MINT", "price": 4.50},
        
        # Prawdziwa Okazja: Ktoś nie wie co ma
        {"title": "Naruto Shippuden Kakashi Hatake Loose figure", "price": 10.00},
        
        # Normalna rynkowa wycena
        {"title": "Funko Pop Marvel Spider-Man Symbiote Chase NIB", "price": 42.00}
    ]
    
    print("\n[Nasłuchiwanie eBaya w poszukiwaniu okazji...]")
    print("-" * 60)
    for auction in incoming_auctions:
        result = engine.evaluate_live_auction(auction['title'], auction['price'])
        
        # Interfejs powiadomień
        color = "🟢" if result['status'] == 'BUY' else "🔴"
        print(f"{color} ZNALEZIONO AUKCJĘ: {result['raw_title']} (Kup Teraz: ${result['asking_price']})")
        print(f"   Dopasowano jako: {result['matched_item']}")
        print(f"   Wycena Modelu (FMV): ${result['predicted_fmv']}")
        print(f"   Decyzja Silnika: {result['status']} ({result['reason']})")
        print("-" * 60)