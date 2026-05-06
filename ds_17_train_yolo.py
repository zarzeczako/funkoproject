from ultralytics import YOLO

def train_yolo_engine():
    print("🚀 Inicjalizacja treningu YOLOv8 (Object Detection)...")
    
    # Wczytujemy najmniejszy i najszybszy model bazowy (YOLOv8 Nano)
    # Ten model już umie rozpoznawać ludzi, psy i samochody. My nauczymy go naklejek!
    model = YOLO('yolov8n.pt') 

    print("⚙️ Rozpoczynamy trening! To zajmie dosłownie kilka minut...")
    # Trening modelu na naszym zbiorze danych
    results = model.train(
        data='dataset_yolo/data.yaml',
        epochs=30,      # 30 epok powinno wystarczyć, by YOLO załapało jaskrawe naklejki
        imgsz=640,      # Standardowy rozmiar obrazu dla YOLO
        plots=True,     # Generuje super wykresy po zakończeniu!
        device='cpu'    # Wymuszamy CPU, żeby uniknąć błędów ze sterownikami w Windowsie
    )

    print("\n✅ Trening YOLO zakończony sukcesem!")
    print("🎯 Twój nowy mózg (plik best.pt) znajduje się w folderze: runs/detect/train/weights/")

if __name__ == '__main__':
    # Fix dla Windowsa, zapobiega zacięciom przy wielowątkowości
    import multiprocessing
    multiprocessing.freeze_support()
    train_yolo_engine()