import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules

# Importujemy nasze fundamenty
from archive_learning.ds_01_preprocessing import load_and_inspect_data, engineer_features

def mine_association_rules(df: pd.DataFrame):
    print("\n--- Rozpoczynam Poszukiwanie Reguł Asocjacyjnych (Apriori) ---")

    # 1. Przygotowanie Danych (Dyskretyzacja)
    # Apriori działa TYLKO na wartościach kategorycznych (Prawda/Fałsz). 
    # Musimy zamienić nasze ciągłe liczby (cena, wiek) na kategorie biznesowe.
    
    rules_df = pd.DataFrame()
    rules_df['franchise'] = df['franchise']
    rules_df['condition'] = df['condition']
    rules_df['is_exclusive'] = df['is_exclusive'].apply(lambda x: 'Exclusive' if x else 'Regular')
    
    # Dzielimy wiek na 3 koszyki: Nowe (0-2 lata), Standard (3-6 lat), Vintage (7+ lat)
    rules_df['age_tier'] = pd.cut(df['age_years'], bins=[-1, 2, 6, 100], labels=['New', 'Standard', 'Vintage'])
    
    # Dzielimy ceny na 4 równe koszyki (kwartyle), żeby znaleźć co definiuje segment "Premium"
    rules_df['price_tier'] = pd.qcut(df['sale_price'], q=4, labels=['Budget', 'Mid', 'High', 'Premium'])

    # 2. One-Hot Encoding (Zamiana na macierz zer i jedynek)
    # Zmieniamy każdą wartość na osobną kolumnę typu Boolean, np. "franchise_Anime", "price_tier_Premium"
    basket = pd.get_dummies(rules_df)
    basket = basket.astype(bool) # Wymóg biblioteki mlxtend

    # 3. Odpalamy algorytm Apriori (Szukamy częstych kombinacji)
    # min_support=0.05 oznacza, że kombinacja musi wystąpić w co najmniej 5% wszystkich transakcji (żeby odsiać szum)
    frequent_itemsets = apriori(basket, min_support=0.05, use_colnames=True)

    # 4. Generujemy Reguły Asocjacyjne
    # Szukamy reguł, które mają dużą siłę przebicia (Lift > 1.5 oznacza silną korelację)
    rules = association_rules(frequent_itemsets, metric="lift", min_threshold=1.5)

    # 5. Filtrowanie i sortowanie (Wartość Biznesowa)
    # Interesują nas tylko te reguły, które POCIĄGAJĄ ZA SOBĄ konkretną cenę (np. -> price_tier_Premium)
    
    # Wyłuskujemy reguły prowadzące do segmentu Premium lub Budget
    target_rules = rules[
        rules['consequents'].apply(lambda x: 'price_tier_Premium' in x or 'price_tier_Budget' in x)
    ].copy()

    # Sortujemy po wskaźniku LIFT (najsilniejsze powiązania)
    target_rules = target_rules.sort_values(by='lift', ascending=False)

    print("\n--- TOP 5 Najsilniejszych Reguł Rynkowych ---")
    for index, row in target_rules.head(5).iterrows():
        # Ładne formatowanie wyników
        antecedents = ", ".join(list(row['antecedents']))
        consequents = ", ".join(list(row['consequents']))
        
        print(f"\nJEŚLI figurka to: [{antecedents}]")
        print(f"TO jej cena ląduje w: [{consequents}]")
        print(f"  -> Pewność (Confidence): {row['confidence']*100:.1f}%")
        print(f"  -> Siła reguły (Lift): {row['lift']:.2f}x (tyle razy częściej niż przypadek)")

    return target_rules

if __name__ == "__main__":
    raw_data = load_and_inspect_data("synthetic_funko_sales.csv")
    processed_data = engineer_features(raw_data)
    
    rules = mine_association_rules(processed_data)