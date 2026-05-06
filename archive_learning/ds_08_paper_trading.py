import pandas as pd
import numpy as np

# Importujemy nasze fundamenty oraz model predykcyjny
from ds_01_preprocessing import load_and_inspect_data, engineer_features
from ds_03_price_prediction import train_price_predictor

class ArbitrageTradingBot:
    """
    Agent inwestycyjny symulujący handel na rynku Funko Pop w czasie.
    """
    def __init__(self, initial_capital: float = 10000.0, min_profit_margin: float = 15.0):
        self.starting_capital = initial_capital
        self.current_capital = initial_capital
        self.portfolio = []          # Lista posiadanych figurek
        self.trade_history = []      # Historia transakcji do raportu
        self.min_margin = min_profit_margin # Minimalny oczekiwany zysk, by podjąć ryzyko

    def run_simulation(self, market_data: pd.DataFrame, pricing_model, features_list):
        print(f"\n--- Start Symulacji Algorithmic Trading ---")
        print(f"Kapitał początkowy: ${self.starting_capital:,.2f}")
        print(f"Strategia: Kupuj tylko, gdy zysk z predykcji > ${self.min_margin}")
        
        # Sortujemy rynek chronologicznie (symulujemy upływ czasu)
        market_data = market_data.sort_values(by='sale_date').reset_index(drop=True)
        
        # 1. PRZYGOTOWANIE DANYCH DLA MODELU
        X_market = market_data[['age_years', 'is_exclusive']].copy()
        X_market['is_exclusive'] = X_market['is_exclusive'].astype(int)
        dummies_cond = pd.get_dummies(market_data['condition'], prefix='cond', drop_first=True)
        dummies_fran = pd.get_dummies(market_data['franchise'], prefix='fran', drop_first=True)
        X_market = pd.concat([X_market, dummies_cond, dummies_fran], axis=1)
        X_market = X_market.reindex(columns=features_list, fill_value=0)
        
        # Generujemy "Prawdziwą Wartość Rynkową" (FMV) w oczach naszego modelu
        market_data['predicted_fmv'] = pricing_model.predict(X_market)

        # 2. GŁÓWNA PĘTLA HANDLOWA (Dzień po dniu na rynku)
        for index, item in market_data.iterrows():
            ask_price = item['sale_price']
            fair_value = item['predicted_fmv']
            expected_profit = fair_value - ask_price
            
            # STRATEGIA KUPNA
            if expected_profit >= self.min_margin and self.current_capital >= ask_price:
                # Kupujemy!
                self.current_capital -= ask_price
                self.portfolio.append({
                    'item_name': item['item_name'],
                    'buy_price': ask_price,
                    'fair_value': fair_value,
                    'buy_date': item['sale_date']
                })
                self.trade_history.append({'akcja': 'KUPNO', 'cena': ask_price, 'item': item['item_name']})

        # 3. ZAMKNIĘCIE SYMULACJI (Wyprzedaż portfela)
        # Zakładamy, że po X miesiącach udało nam się sprzedać portfolio po jego "sprawiedliwej" cenie
        portfolio_liquidation_value = sum([item['fair_value'] for item in self.portfolio])
        
        self.current_capital += portfolio_liquidation_value
        
        self._generate_report()

    def _generate_report(self):
        """Generuje podsumowanie finansowe dla rekrutera/inwestora."""
        profit = self.current_capital - self.starting_capital
        roi = (profit / self.starting_capital) * 100
        
        print("\n" + "="*50)
        print("RAPORT ZYSKÓW I STRAT (P&L)")
        print("="*50)
        print(f"Ilość zakupionych figurek:  {len(self.portfolio)} szt.")
        print(f"Kapitał końcowy:            ${self.current_capital:,.2f}")
        print(f"Czysty zysk netto:          ${profit:,.2f}")
        print(f"Zwrot z inwestycji (ROI):   {roi:.2f}%")
        print("="*50)

if __name__ == "__main__":
    # 1. Przygotowujemy rurę z danymi
    raw_data = load_and_inspect_data("synthetic_funko_sales.csv")
    processed_data = engineer_features(raw_data)
    
    # 2. Trenujemy "Mózg" (Nasz Random Forest z poprzednich kroków)
    model, feature_names = train_price_predictor(processed_data)
    
    # 3. Odpalamy Agenta Finansowego
    bot = ArbitrageTradingBot(initial_capital=5000.0, min_profit_margin=15.0)
    bot.run_simulation(processed_data, model, feature_names)