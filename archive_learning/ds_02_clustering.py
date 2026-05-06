import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

# 1. Importujemy nasze własne funkcje z pierwszego skryptu!
# (Wymaga, aby plik ds_01_preprocessing.py był w tym samym folderze)
from archive_learning.ds_01_preprocessing import load_and_inspect_data, engineer_features

def apply_kmeans(df: pd.DataFrame):
    print("\n--- Rozpoczynam Klastrowanie Algorytmem K-Means ---")

    # 2. Wybieramy cechy do algorytmu
    # TYM RAZEM dorzucamy cenę! (Zlogarytmowaną, żeby pojedyncze drogie figurki nie zepsuły modelu).
    # Chcemy, by K-Means widział, ile co kosztuje.
    features = ['age_years', 'is_exclusive', 'price_log']
    
    # 3. Kopiujemy dane (Dobra praktyka inżynierska - nie pracujemy na oryginale)
    X = df[features].copy()
    X['is_exclusive'] = X['is_exclusive'].astype(int) # True/False na 1/0
    
    # 4. One-Hot Encoding (zamiana kategorii tekstowych na numeryczne)
    # drop_first=True zapobiega problemowi współliniowości (tzw. Dummy Variable Trap)
    condition_dummies = pd.get_dummies(df['condition'], prefix='cond', drop_first=True)
    X = pd.concat([X, condition_dummies], axis=1)

    # 5. Skalowanie danych (ABSOLUTNIE KRYTYCZNE DLA K-MEANS)
    # K-Means liczy "odległość" między punktami linijką. 
    # Bez skalowania, cena rzędu 500 USD zdominowałaby wiek rzędu 10 lat.
    # StandardScaler "spłaszcza" każdą kolumnę do średniej 0 i odchylenia standardowego 1.
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # 6. Inicjalizacja modelu K-Means
    # Zlecamy algorytmowi znalezienie dokładnie 4 klastrów biznesowych (koszyków inwestycyjnych).
    # random_state=42 gwarantuje, że przy każdym odpaleniu dostaniesz te same wyniki.
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)

    # 7. Trening i etykietowanie (MIAŻDŻĄCY MOMENT)
    # Model uczy się na danych skalowanych (X_scaled),
    # ale etykiety zapisujemy do naszego ORYGINALNEGO DataFrame'u (df)
    df['cluster'] = kmeans.fit_predict(X_scaled)
    
    print("✓ Model zidentyfikował 4 klastry na rynku.")

    # 8. Profilowanie Klastrów (Tworzymy Wartość Biznesową)
    # Zgrupujmy rynek po nowej kolumnie 'cluster' i policzmy średnie,
    # żeby zrozumieć, CZYM SĄ te grupy.
    cluster_summary = df.groupby('cluster').agg(
        rozmiar_klastra=('sale_price', 'count'),          # Ile figurek w klastrze
        srednia_cena=('sale_price', 'mean'),              # Jaka jest średnia cena
        sredni_wiek=('age_years', 'mean'),                # Jak stare są te figury
        procent_exclusive=('is_exclusive', 'mean'),        # Jaki ułamek to edycje limitowane
        najczestszy_stan=('condition', lambda x: x.mode()[0])
    ).round(2)

    print("\n--- Profil Biznesowy Klastrów ---")
    print(cluster_summary)

    return df, kmeans

if __name__ == "__main__":
    # Wczytujemy czyste dane korzystając z Twojej pracy z pliku ds_01
    raw_data = load_and_inspect_data("synthetic_funko_sales.csv")
    processed_data = engineer_features(raw_data)
    
    # Odpalamy K-Means
    clustered_data, kmeans_model = apply_kmeans(processed_data)