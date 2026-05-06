import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt

def load_and_inspect_data(filepath: str):
    df = pd.read_csv(filepath)
    return df

def engineer_features(df: pd.DataFrame):
    df_engineered = df.copy()
    df_engineered['age_years'] = 2026 - df_engineered['release_year']
    df_engineered['price_log'] = np.log1p(df_engineered['sale_price'])
    return df_engineered

def apply_pca(df: pd.DataFrame):
    print("\n--- Rozpoczynam Redukcję Wymiarów (PCA) ---")
    
    # 1. Wybieramy TYLKO numeryczne, bezpieczne cechy
    # Nie bierzemy samej ceny, żeby K-Means nie grupował tylko po "tanich" i "drogich"
    features_to_use = ['age_years', 'is_exclusive'] 
    
    X = df[features_to_use].copy()
    X['is_exclusive'] = X['is_exclusive'].astype(int)
    
    # KRYTYCZNE: Dodajemy zmienną 'condition' używając One-Hot Encoding
    condition_dummies = pd.get_dummies(df['condition'], prefix='cond', drop_first=True)
    X = pd.concat([X, condition_dummies], axis=1)

    print(f"Cechy wejściowe do PCA: {list(X.columns)}")

    # 2. Skalowanie danych (wymóg bezwzględny dla PCA i K-Means!)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 3. Odpalamy algorytm PCA (Zgniatamy do 2 wymiarów, żeby móc to narysować)
    pca = PCA(n_components=2)
    principal_components = pca.fit_transform(X_scaled)
    
    print("\n--- Wyniki PCA ---")
    print(f"Komponent 1 wyjaśnia: {pca.explained_variance_ratio_[0]*100:.2f}% wariancji rynku")
    print(f"Komponent 2 wyjaśnia: {pca.explained_variance_ratio_[1]*100:.2f}% wariancji rynku")
    print(f"Suma wyjaśnionej wariancji: {(pca.explained_variance_ratio_[0] + pca.explained_variance_ratio_[1])*100:.2f}%")
    print("\n--- Z czego składa się PC1? (Wagi cech) ---")
    wagi_pc1 = pd.Series(pca.components_[0], index=X.columns)
    print(wagi_pc1.sort_values(ascending=False))
    # 4. Wizualizacja (zobaczymy rynek)
    plt.figure(figsize=(10, 7))
    scatter = plt.scatter(principal_components[:, 0], principal_components[:, 1], 
                          c=df['sale_price'], cmap='viridis', alpha=0.5)
    
    plt.colorbar(scatter, label='Cena Sprzedaży (USD)')
    plt.title('Rynek Funko Pop skompresowany przez PCA do 2 wymiarów')
    plt.xlabel('Główny Komponent 1 (PC1)')
    plt.ylabel('Główny Komponent 2 (PC2)')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.show()

    return principal_components, pca

if __name__ == "__main__":
    raw_data = load_and_inspect_data("synthetic_funko_sales.csv")
    processed_data = engineer_features(raw_data)
    
    # Odpalamy nasz nowy algorytm
    pc_data, pca_model = apply_pca(processed_data)