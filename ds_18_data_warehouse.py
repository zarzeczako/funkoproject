from sqlalchemy import create_engine
import pandas as pd

def run_data_warehouse_reports():
    print("🏢 Inicjalizacja Hurtowni Danych (PostgreSQL Window Functions)...")
    
    # Twój Connection String na podstawie pliku docker-compose
    db_url = "postgresql://admin:rootpassword@localhost:5432/funko_arbitrage"
    
    try:
        # Tworzymy silnik łączący się z Dockerem
        engine = create_engine(db_url)
        print("✅ Pomyślnie połączono z kontenerem PostgreSQL!")
    except Exception as e:
        print(f"❌ Błąd połączenia z bazą: {e}")
        return

    print("\n" + "="*70)
    print("📊 RAPORT 1: Średnia Krocząca (Rolling Average) Zysków")
    print("Cel: Analiza trendu zysków z wygładzeniem skrajnych odchyleń.")
    print("="*70)
    
    query_1 = """
    SELECT 
        id,
        substr(CAST(timestamp AS TEXT), 1, 10) as date,
        matched_item,
        expected_profit,
        AVG(expected_profit) OVER (
            ORDER BY timestamp ASC 
            ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ) as rolling_avg_5_items
    FROM evaluations
    ORDER BY timestamp DESC
    LIMIT 10;
    """
    
    try:
        df1 = pd.read_sql_query(query_1, engine)
        df1['rolling_avg_5_items'] = df1['rolling_avg_5_items'].round(2)
        print(df1.to_markdown(index=False))
    except Exception as e:
        print(f"Błąd SQL w Raporcie 1: {e}")

    print("\n" + "="*70)
    print("🏆 RAPORT 2: Ranking Ofert wewnątrz Statusów (Partitioning)")
    print("Cel: Wyciągnięcie TOP 2 najlepszych ofert dla każdego statusu z osobna.")
    print("="*70)

    query_2 = """
    WITH RankedEvaluations AS (
        SELECT 
            status,
            matched_item,
            asking_price,
            expected_profit,
            RANK() OVER (
                PARTITION BY status 
                ORDER BY expected_profit DESC
            ) as profit_rank
        FROM evaluations
    )
    SELECT * FROM RankedEvaluations
    WHERE profit_rank <= 2
    ORDER BY status, profit_rank;
    """
    
    try:
        df2 = pd.read_sql_query(query_2, engine)
        print(df2.to_markdown(index=False))
    except Exception as e:
        print(f"Błąd SQL w Raporcie 2: {e}")

    print("\n✅ Generowanie raportów analitycznych zakończone.")

if __name__ == "__main__":
    run_data_warehouse_reports()