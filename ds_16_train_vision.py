import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, RandomFlip, RandomRotation, RandomZoom, Input, Rescaling
from tensorflow.keras.models import Model
import os

def train_vision_engine():
    print("🧠 Inicjalizacja treningu Computer Vision v3.0 (Sticker Engine)...")
    
    dataset_dir = 'vision_dataset'
    if not os.path.exists(dataset_dir):
        print("❌ BŁĄD: Brak folderu 'vision_dataset'.")
        return

    print("📦 Ładowanie zdjęć z dysku...")
    train_dataset = tf.keras.preprocessing.image_dataset_from_directory(
        dataset_dir,
        image_size=(224, 224),
        batch_size=16,
        label_mode='categorical',
        class_names=["CHASE", "NONE", "SPECIAL_EDITION"] # <--- DODAJ TĘ LINIJKĘ! Wymusza kolejność: 0, 1, 2.
    )

    class_names = train_dataset.class_names
    print(f"🏷️ Wykryte klasy: {class_names} (Zapamiętaj tę kolejność!)")

    AUTOTUNE = tf.data.AUTOTUNE
    train_dataset = train_dataset.cache().shuffle(1000).prefetch(buffer_size=AUTOTUNE)

    # Augmentacja (bez zmian)
    data_augmentation = tf.keras.Sequential([
        RandomFlip("horizontal"),
        RandomRotation(0.1),
        RandomZoom(0.1),
    ])

    print("🏗️ Budowanie Architektury...")
    inputs = Input(shape=(224, 224, 3))
    x = data_augmentation(inputs)
    x = Rescaling(scale=1./127.5, offset=-1.0)(x)

    base_model = MobileNetV2(input_shape=(224, 224, 3), include_top=False, weights='imagenet')
    base_model.trainable = False
    x = base_model(x, training=False)
    
    x = GlobalAveragePooling2D()(x)
    x = Dense(128, activation='relu')(x)
    
    # <--- ZMIANA: 3 klasy i aktywacja Softmax
    predictions = Dense(3, activation='softmax')(x) 

    model = Model(inputs=inputs, outputs=predictions)

    print("⚙️ Kompilowanie architektury sieci...")
    # <--- ZMIANA: Categorical Crossentropy dla wielu klas
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

    print("🚀 Rozpoczynam trening (20 Epok)...")
    model.fit(train_dataset, epochs=20)

    # Zapisujemy pod nową nazwą!
    model.save('funko_vision_v3.keras')
    print("✅ SUKCES! Zapisano Sticker Engine jako 'funko_vision_v3.keras'.")

if __name__ == "__main__":
    train_vision_engine()