from database import SessionLocal, FunkoCatalog
from sqlalchemy.exc import IntegrityError

# Zaktualizowana pigułka ze złotymi danymi - teraz pokrywa nasz nowy model ML
GOLDEN_RECORDS = [
    {
        "hobbydb_id": "FUNKO-INV-001",
        "official_title": "Funko Pop Invincible - Omni-Man",
        "franchise": "Invincible",
        "estimated_value": 45.00,
        "image_url": "https://m.media-amazon.com/images/I/61H0P1r0VcL._AC_SL1500_.jpg"
    },
    {
        "hobbydb_id": "FUNKO-INV-002",
        "official_title": "Funko Pop Invincible - Battle Beast",
        "franchise": "Invincible",
        "estimated_value": 75.00,
        "image_url": "https://m.media-amazon.com/images/I/71pB2IuW3iL._AC_SL1500_.jpg"
    },
    {
        "hobbydb_id": "FUNKO-FAL-001",
        "official_title": "Funko Pop Fallout - Vault Boy",
        "franchise": "Fallout",
        "estimated_value": 25.00,
        "image_url": "https://m.media-amazon.com/images/I/51uI4W+mDkL._AC_SL1000_.jpg"
    },
    {
        "hobbydb_id": "FUNKO-ANI-003",
        "official_title": "Funko Pop Anime - Demon Slayer Tanjiro",
        "franchise": "Demon Slayer",
        "estimated_value": 35.00,
        "image_url": "https://m.media-amazon.com/images/I/71N-Wq0Y5bL._AC_SL1500_.jpg"
    },
    {
        "hobbydb_id": "FUNKO-ANI-001",
        "official_title": "Funko Pop Anime - Naruto Kakashi",
        "franchise": "Anime",
        "estimated_value": 35.00,
        "image_url": "https://m.media-amazon.com/images/I/61k1qH-b3aL._AC_SL1500_.jpg"
    },
    {
        "hobbydb_id": "FUNKO-SW-001",
        "official_title": "Funko Pop Star Wars - Darth Vader",
        "franchise": "Star Wars",
        "estimated_value": 155.00,
        "image_url": "https://m.media-amazon.com/images/I/71P4v0s9c1L._AC_SL1500_.jpg"
    }
]

def seed_database():
    print("🌱 Rozpoczynam wstrzykiwanie Złotych Rekordów do bazy PostgreSQL...")
    db = SessionLocal()
    added = 0
    
    for record in GOLDEN_RECORDS:
        try:
            db_item = FunkoCatalog(
                hobbydb_id=record["hobbydb_id"],
                official_title=record["official_title"],
                franchise=record["franchise"],
                estimated_value=record["estimated_value"],
                image_url=record["image_url"]
            )
            db.add(db_item)
            db.commit()
            print(f"  ✅ Dodano do bazy: {record['official_title']}")
            added += 1
        except IntegrityError:
            db.rollback()
            print(f"  ⚠️ Rekord już istnieje: {record['official_title']}")
        except Exception as e:
            db.rollback()
            print(f"  ❌ Błąd: {str(e)}")
            
    db.close()
    print(f"\n🎉 Operacja zakończona! Wstrzyknięto {added} rekordów.")

if __name__ == "__main__":
    seed_database()