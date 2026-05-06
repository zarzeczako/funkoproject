import pandas as pd
import re

class FunkoTitleParser:
    """
    Produkcyjny parser NLP do wyciągania ustrukturyzowanych cech z brudnych tytułów aukcji.
    """
    def __init__(self):
        # Słowniki mapujące brudny slang z eBaya na nasze czyste, biznesowe kategorie
        
        # Stan pudełka
        self.condition_map = {
            r'\b(mint|nib|new in box|perfect)\b': 'Mint',
            r'\b(oob|out of box|loose|no box)\b': 'Out of Box',
            r'\b(damaged|crease|tear|minor flaw|flawed|worn)\b': 'Minor Damage'
        }
        
        # Tagi ekskluzywności
        self.exclusive_tags = [r'\b(chase)\b', r'\b(exclusive)\b', r'\b(sdcc)\b', r'\b(nycc)\b', r'\b(limited)\b']
        
        # Słownik franczyz do wyłapania
        self.franchises = ['marvel', 'anime', 'star wars', 'dc', 'disney', 'movies', 'sports', 'gaming']

    def _normalize_text(self, text: str) -> str:
        """Zmienia tekst na małe litery i usuwa śmieciowe znaki (zostawia litery i cyfry)."""
        text = str(text).lower()
        # Usuwamy gwiazdki, wykrzykniki i inne znaki, ale zostawiamy myślniki i spacje
        text = re.sub(r'[^\w\s\-#]', '', text)
        return text

    def extract_features(self, raw_title: str) -> dict:
        """Główny silnik parsujący pojedynczy tytuł."""
        clean_text = self._normalize_text(raw_title)
        
        # 1. Szukamy Stanu Pudełka (Condition)
        condition = 'Minor Damage'  # Zakładamy domyślnie, że jeśli ktoś nie pisze "Mint", to ryzykujemy uszkodzenie
        for pattern, clean_value in self.condition_map.items():
            if re.search(pattern, clean_text):
                condition = clean_value
                break
                
        # 2. Szukamy Ekskluzywności (Boolean)
        is_exclusive = False
        for tag in self.exclusive_tags:
            if re.search(tag, clean_text):
                is_exclusive = True
                break
                
        # 3. Szukamy Franczyzy
        franchise = 'Unknown'
        for f in self.franchises:
            if f in clean_text:
                # Formatujemy z powrotem na ładny tekst (np. "star wars" -> "Star Wars")
                franchise = f.title() 
                break
                
        # 4. Wyciąganie Numeru Figurki (RegEx: Szuka hashtagu z cyframi LUB samych cyfr na końcu/po spacji)
        number_match = re.search(r'#(\d+)', clean_text) or re.search(r'\b(\d{2,4})\b', clean_text)
        figure_number = number_match.group(1) if number_match else 'Unknown'

        # Zwracamy czysty słownik gotowy pod Machine Learning
        return {
            'raw_title': raw_title,
            'clean_title': clean_text,
            'franchise': franchise,
            'figure_number': figure_number,
            'condition': condition,
            'is_exclusive': is_exclusive
        }

def test_our_dirty_database():
    print("\n--- Testowanie Parsera NLP na 'brudnych' danych z eBaya ---")
    
    # Nasza brudna, testowa baza danych (dokładnie tak to wygląda na eBayu!)
    dirty_ebay_titles = [
        "FUNKO POP SPIDER-MAN #03 MINT NIB CHASE EXCLUSIVE RARE L@@K!!!",
        "Funko Pop! Star Wars Darth Vader 01 (Minor Flaw on box)",
        "Naruto Shippuden Kakashi Funko Loose OOB",
        "*** Disney Mickey Mouse 01 *** PERFECT COND",
        "Funko Pop Marvel Iron Man SDCC Exclusive Damaged",
        "Just a normal Funko Pop 123", # Test krawędziowy - brak info o stanie
    ]
    
    # Inicjalizacja parsera
    parser = FunkoTitleParser()
    
    # Przemielenie bazy
    parsed_results = [parser.extract_features(title) for title in dirty_ebay_titles]
    
    # Wyświetlenie wyników w ładnej tabeli Pandas
    df_results = pd.DataFrame(parsed_results)
    
    # Wyświetlamy najważniejsze kolumny biznesowe
    cols_to_show = ['raw_title', 'franchise', 'figure_number', 'condition', 'is_exclusive']
    print(df_results[cols_to_show].to_string(index=False))

if __name__ == "__main__":
    test_our_dirty_database()