# 🚀 Funko Arbitrage PRO Engine v2.1

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-18.0-61DAFB.svg?logo=react&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15.0-336791.svg?logo=postgresql&logoColor=white)
![YOLOv8](https://img.shields.io/badge/Computer_Vision-YOLOv8-FF9900.svg?logo=ultralytics&logoColor=white)

## 📌 O Projekcie
**Funko Arbitrage PRO Engine** to zaawansowany system typu *Market Intelligence* przeznaczony do automatycznego wykrywania okazji arbitrażowych na rynku kolekcjonerskim Funko Pop. Projekt łączy w sobie technologie **Computer Vision (YOLOv8)**, **Machine Learning**, **Big Data (SQL Window Functions)** oraz integrację z **eBay API** w czasie rzeczywistym.

System nie tylko monitoruje ceny, ale „widzi” rzadkie warianty (naklejki Chase/Special Edition) i analizuje globalne trendy (Hype Engine), aby dostarczyć precyzyjną rekomendację: **BUY**, **PASS** lub **SCAM**.

<p align="center">
  <img src="assets/dashboard_live_radar.png" alt="Live Radar Dashboard" width="850">
  <br>
  <em>Główny panel Live Radar z uaktualnianym na żywo strumieniem okazji z eBaya.</em>
</p>

---

## 🛠️ Kluczowe Funkcjonalności (The "WOW" Factor)

### 👁️ Vision Engine (YOLOv8)
Zaimplementowany model detekcji obiektów **YOLOv8**, wytrenowany na autorskim zbiorze danych, który w ułamku sekundy analizuje zdjęcia z aukcji eBay. 
* **Detekcja Naklejek:** System automatycznie rozpoznaje warianty **CHASE** oraz **SPECIAL EDITION**.
* **Dynamiczna Wycena:** Wykrycie naklejki automatycznie modyfikuje mnożnik wartości (np. x3.5 dla Chase), co pozwala wyłapać okazje niedostępne dla zwykłych algorytmów tekstowych.

<p align="center">
  <img src="assets/yolo_detection.png" alt="YOLOv8 Sticker Detection" width="600">
  <br>
  <em>System analizuje obrazek wejściowy i identyfikuje naklejkę CHASE, omijając pułapki tekstowe sprzedawców.</em>
</p>

### 📊 Data Warehouse & Window Functions
Zaawansowany moduł analityczny oparty na **PostgreSQL**, wykorzystujący funkcje okna (Window Functions) do głębokiej analizy danych:
* **Rolling Profit Average:** 5-okresowa średnia krocząca zysków, pozwalająca na analizę trendu skuteczności bota w czasie.
* **Competitive Ranking:** Wykorzystanie `RANK() OVER (PARTITION BY status ORDER BY expected_profit DESC)` do generowania dynamicznych list Top 5 okazji w każdej kategorii statusowej.
* **Executive Dashboard:** Integracja z React (Recharts) oraz generator raportów **PDF** (High-fidelity).

<p align="center">
  <img src="assets/data_warehouse.png" alt="Executive Data Warehouse" width="850">
  <br>
  <em>Panel analityczny generujący raporty w czasie rzeczywistym i umożliwiający natywny eksport do PDF.</em>
</p>

### 📡 eBay Real-time Agent & Auto-Discovery
Autorski bot integrujący się z **eBay Browse API (OAuth 2.0)**.
* **Live Stream:** Skanowanie nowo wystawionych aukcji "Kup Teraz" (Fixed Price) z wbudowanym mechanizmem *Throttlingu*.
* **Auto-Discovery (SerpApi):** Jeśli system napotka figurkę, której nie ma w bazie, automatycznie uderza do Google Shopping przez SerpApi, przeprowadza rekonesans cenowy i „uczy” się nowej figurki w locie, rozbudowując własny słownik.

### 🔥 Hype Engine
Algorytm analizujący momentum poszczególnych franczyz (np. Star Wars, Marvel, Anime). Wykorzystuje dane o wolumenie i zmianach cen, aby przewidzieć przyszłą wartość kolekcjonerską.

---

## 🏗️ Architektura Systemu (High-Level)

* **Backend:** FastAPI (Python) – asynchroniczny silnik obsługujący rurociąg danych (Pipeline).
* **Frontend:** React 18 + Tailwind CSS – interfejs typu Dark Mode z podglądem telemetrycznym modeli ML.
* **Baza Danych:** PostgreSQL (Docker) – skalowalna hurtownia danych.
* **Machine Learning:** * **Random Forest:** Estymacja bazowej wartości rynkowej (FMV).
    * **Isolation Forest:** Detekcja anomalii i prób oszustw (Scam Prevention).
    * **YOLOv8:** Detekcja wizualna rzadkich wariantów i naklejek.
* **DevOps/MLOps:** Integracja z `.env` dla bezpieczeństwa kluczy API, Background Tasks dla przepływu danych w tle bez blokowania wątków.

---

## 🚀 Instalacja i Uruchomienie

1.  **Sklonuj repozytorium:**
    ```bash
    git clone [https://github.com/twoj-profil/funko-arbitrage-pro.git](https://github.com/twoj-profil/funko-arbitrage-pro.git)
    ```
2.  **Skonfiguruj środowisko:**
    Utwórz plik `.env` i uzupełnij klucze:
    ```env
    EBAY_CLIENT_ID=xxx
    EBAY_CLIENT_SECRET=xxx
    SERPAPI_KEY=xxx
    DATABASE_URL=postgresql://admin:password@localhost:5432/funko_arbitrage
    ```
3.  **Uruchom infrastrukturę (Docker):**
    ```bash
    docker-compose up -d
    ```
4.  **Odpal silnik Backend:**
    ```bash
    uvicorn app:app --reload
    ```
5.  **Odpal Frontend:**
    ```bash
    npm run dev
    ```

---

## 📈 Roadmap & MLOps
- [x] Integracja YOLOv8 z eBay Live Stream.
- [x] Implementacja SQL Window Functions dla modułu Business Intelligence.
- [x] Rurociąg Data Ingestion z użyciem Background Tasks.
- [ ] Automatyczne dotrenowywanie modeli na zwalidowanych logach z bazy (Continuous Learning).
- [ ] Integracja powiadomień Push/Email dla okazji "Chase Jackpot".

---
*Projekt stworzony z pasji do danych, inżynierii i nowoczesnych architektur systemowych.*