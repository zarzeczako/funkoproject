import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score

from .ds_01_preprocessing import load_and_inspect_data, engineer_features

def train_price_predictor(df: pd.DataFrame):
    print("\n--- Budowa Silnika Predykcji Cen (Random Forest) ---")

    # 1. Przygotowanie cech (Features)
    # Musimy zamienić WSZYSTKIE teksty na liczby (One-Hot Encoding dla stanu i franczyzy)
    X = df[['age_years', 'is_exclusive']].copy()
    X['is_exclusive'] = X['is_exclusive'].astype(int)
    
    dummies_condition = pd.get_dummies(df['condition'], prefix='cond', drop_first=True)
    dummies_franchise = pd.get_dummies(df['franchise'], prefix='fran', drop_first=True)
    
    X = pd.concat([X, dummies_condition, dummies_franchise], axis=1)
    
    # 2. Nasz cel (Target) - co chcemy przewidzieć?
    y = df['sale_price']

    # 3. Podział danych (Train / Test Split)
    # 80% na naukę, 20% na egzamin
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # 4. Trening Modelu (Uczymy Las Losowy ze 100 drzew decyzyjnych)
    print("Trenowanie modelu. To może potrwać kilka sekund...")
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # 5. Egzamin (Sprawdzamy, jak dobrze model zgaduje)
    predictions = model.predict(X_test)
    
    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)
    
    print("\n--- Wyniki Egzaminu Modelu ---")
    print(f"Błąd absolutny (MAE): pomyliliśmy się średnio o {mae:.2f} USD na figurce.")
    print(f"Skuteczność (R^2): Model wyjaśnia {r2 * 100:.2f}% ruchów cenowych na rynku.")

    # 6. WYKRYWANIE ARBITRAŻU (Mięso Biznesowe)
    # Zestawiamy oryginalne dane testowe z naszymi predykcjami
    results_df = df.loc[X_test.index].copy()
    results_df['predicted_price'] = predictions.round(2)
    
    # Obliczamy spread (przewidywana wartość minus cena z aukcji)
    results_df['arbitrage_profit'] = results_df['predicted_price'] - results_df['sale_price']
    
    # Szukamy największych okazji (gdzie prawdziwa cena była dużo niższa niż przewidywana)
    opportunities = results_df.sort_values(by='arbitrage_profit', ascending=False)
    
    print("\n--- TOP 5 Okazji Arbitrażowych (Kupuj Natychmiast) ---")
    cols_to_show = ['item_name', 'condition', 'sale_price', 'predicted_price', 'arbitrage_profit']
    print(opportunities[cols_to_show].head(5).to_string(index=False))

    return model, X.columns

if __name__ == "__main__":
    # Ładujemy i czyścimy dane z naszych poprzednich skryptów
    raw_data = load_and_inspect_data("synthetic_funko_sales.csv")
    processed_data = engineer_features(raw_data)
    
    # Odpalamy radar
    model, features = train_price_predictor(processed_data)