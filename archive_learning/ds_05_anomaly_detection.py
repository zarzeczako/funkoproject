import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder

# Nasze narzędzia do wczytania danych
from .ds_01_preprocessing import load_and_inspect_data, engineer_features

def build_anomaly_detector(df: pd.DataFrame):
    print("\n--- Budowa Produkcyjnego Silnika Detekcji Anomalii ---")

    # 1. Definiujemy, które kolumny są jakiego typu
    numeric_features = ['age_years', 'sale_price']
    # is_exclusive traktujemy jako kategorie, obok stanu i franczyzy
    categorical_features = ['condition', 'franchise', 'is_exclusive']

    # 2. Tworzymy Transformatory (ColumnTransformer) - STANDARD PRODUKCYJNY (150%)
    # Zamiast ręcznie zmieniać dane, tworzymy rurę (pipeline), która robi to sama.
    # handle_unknown='ignore' ratuje życie! Jeśli z eBaya wpadnie nowa, nieznana franczyza, 
    # system nie wyrzuci błędu 500, tylko zignoruje nową kategorię.
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ])

    # 3. Definiujemy cały Pipeline
    # Najpierw dane przejdą przez preprocessor, a potem trafią do Isolation Forest.
    # contamination=0.03 oznacza, że ZAKŁADAMY, iż na rynku eBaya około 3% to scamy/pomyłki cenowe.
    anomaly_pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('model', IsolationForest(n_estimators=200, contamination=0.03, random_state=42, n_jobs=-1))
    ])

    # 4. Trenujemy cały rurociąg
    print("Trenowanie modelu Isolation Forest...")
    # Model uczy się na wszystkich dostępnych dla niego danych
    anomaly_pipeline.fit(df)

    # 5. Wykrywanie anomalii w naszych danych
    # Wynik: 1 to norma, -1 to anomalia
    df['anomaly_score'] = anomaly_pipeline.predict(df)
    
    # isolation forest pozwala też sprawdzić "jak bardzo" coś jest anomalią (mniejsze wartości = gorzej)
    df['anomaly_strength'] = anomaly_pipeline.decision_function(df)

    # 6. Biznesowa Filtracja (Szukamy igły w stogu siana)
    anomalies = df[df['anomaly_score'] == -1].copy()
    
    print(f"\nZnaleziono {len(anomalies)} twardych anomalii rynkowych na {len(df)} transakcji.")

    # Rozdzielmy anomalie na dwa typy biznesowe:
    # A. Potencjalne Okazje / Scamy (Ekstremalnie tanie w stosunku do swoich cech)
    # B. Zawyżone ceny / Pralnie brudnych pieniędzy (Absurdalnie drogie)
    
    # Żeby to zrobić szybko, porównamy cenę anomalii z medianą rynkową dla danego stanu
    median_prices = df.groupby('condition')['sale_price'].median()
    anomalies['market_median'] = anomalies['condition'].map(median_prices)
    
    # Sortujemy od najbardziej odstających (najbardziej negatywny wynik strength)
    anomalies = anomalies.sort_values(by='anomaly_strength')

    cols_to_show = ['item_name', 'condition', 'age_years', 'sale_price', 'market_median', 'anomaly_strength']

    print("\n🚨 TOP 3 Anomalie typu 'Podejrzanie Niskie Ceny' (Okazja albo Scam / Podróbka):")
    cheap_anomalies = anomalies[anomalies['sale_price'] < anomalies['market_median']]
    print(cheap_anomalies[cols_to_show].head(3).to_string(index=False))

    print("\n💸 TOP 3 Anomalie typu 'Absurdalnie Drogie' (Nierealne oczekiwania sprzedawcy):")
    expensive_anomalies = anomalies[anomalies['sale_price'] > (anomalies['market_median'] * 2)]
    print(expensive_anomalies[cols_to_show].head(3).to_string(index=False))

    return anomaly_pipeline

if __name__ == "__main__":
    # Wczytujemy dane
    raw_data = load_and_inspect_data("synthetic_funko_sales.csv")
    processed_data = engineer_features(raw_data)
    
    # Odpalamy wykrywacz
    detector_model = build_anomaly_detector(processed_data)