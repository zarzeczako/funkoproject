import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class EntityResolutionEngine:
    """
    Zaawansowany silnik NLP do mapowania brudnych danych z eBaya na czysty katalog HobbyDB.
    Wykorzystuje osadzenia wektorowe (TF-IDF) i n-gramy znakowe.
    """
    def __init__(self, catalog_df: pd.DataFrame):
        self.catalog = catalog_df.copy()
        
        # 1. Tworzymy kombinowany tekst katalogowy (to nasz wzorzec idealny)
        self.catalog['search_string'] = (
            self.catalog['franchise'] + " " + 
            self.catalog['item_name'] + " " + 
            self.catalog['exclusive_type'].fillna('')
        ).str.lower()
        
        # 2. Inicjalizacja Wektoryzatora TF-IDF
        # analyzer='char_wb', ngram_range=(2, 4) -> to jest ten trick na literówki! 
        # Rozbija słowa na małe kawałki (np. "spi", "pid", "ide")
        self.vectorizer = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 4), min_df=1)
        
        # 3. Osadzamy czysty katalog w wielowymiarowej przestrzeni wektorowej
        self.catalog_vectors = self.vectorizer.fit_transform(self.catalog['search_string'])

    def match_item(self, dirty_title: str, threshold: float = 0.3):
        """Mapuje brudny tytuł na ID w katalogu za pomocą Cosine Similarity."""
        
        # 1. Zmieniamy brudny tytuł na wektor (w tej samej przestrzeni co katalog)
        dirty_vector = self.vectorizer.transform([dirty_title.lower()])
        
        # 2. Liczymy odległość kątową (podobieństwo) do WSZYSTKICH figurek w katalogu naraz
        similarities = cosine_similarity(dirty_vector, self.catalog_vectors).flatten()
        
        # 3. Znajdujemy najbliższego sąsiada
        best_match_idx = np.argmax(similarities)
        best_score = similarities[best_match_idx]
        
        if best_score >= threshold:
            matched_item = self.catalog.iloc[best_match_idx]
            return {
                'match_found': True,
                'confidence': best_score,
                'catalog_id': matched_item['catalog_id'],
                'matched_clean_name': matched_item['item_name'],
                'franchise': matched_item['franchise']
            }
        else:
            return {'match_found': False, 'confidence': best_score, 'catalog_id': None}

def test_ai_resolution():
    print("\n--- Start AI Entity Resolution (TF-IDF Matcher) ---")
    
    # Krok A: MOCK HOBBYDB CATALOG (Czysta Prawda)
    catalog_data = [
        {'catalog_id': 101, 'franchise': 'Marvel', 'item_name': 'Spider-Man (Symbiote Suit)', 'exclusive_type': 'Chase'},
        {'catalog_id': 102, 'franchise': 'Anime', 'item_name': 'Kakashi Hatake (Lightning Blade)', 'exclusive_type': None},
        {'catalog_id': 103, 'franchise': 'Star Wars', 'item_name': 'Darth Vader', 'exclusive_type': None},
        {'catalog_id': 104, 'franchise': 'Marvel', 'item_name': 'Iron Man (Mark 43)', 'exclusive_type': 'SDCC'},
    ]
    catalog_df = pd.DataFrame(catalog_data)
    
    print("\n[Wgrywanie czystego katalogu do przestrzeni wektorowej...]")
    engine = EntityResolutionEngine(catalog_df)
    
    # Krok B: BRUDNE DANE Z EBAYA (Z literówkami i slangiem)
    dirty_ebay_titles = [
        "FUNKO POP SPIDER-MAN 03 BLACK SUIT CHASE L@@K",  # Zamiast Symbiote ktoś wpisał Black Suit
        "Naruto Shippuden Kakshai Loose OOB",            # Literówka (Kakshai) i brak nazwy techniki
        "Funko Star Wars Dart Vadr",                     # Grube literówki
        "Iron Man SDCC Exclusive Damaged Box"            # Brak Mark 43
    ]
    
    print("\n[Próba dopasowania brudnych danych z eBaya...]\n")
    results = []
    for dirty_title in dirty_ebay_titles:
        match = engine.match_item(dirty_title)
        results.append({
            'Tytuł z eBaya': dirty_title[:35] + "...",
            'Dopasowano do ID': match['catalog_id'],
            'Czysta Nazwa': match.get('matched_clean_name', 'Brak'),
            'Pewność (AI)': f"{match['confidence']*100:.1f}%"
        })
        
    df_results = pd.DataFrame(results)
    print(df_results.to_string(index=False))

if __name__ == "__main__":
    test_ai_resolution()