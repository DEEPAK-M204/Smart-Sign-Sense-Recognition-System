import os
import numpy as np
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.utils import to_categorical
from sklearn.model_selection import train_test_split

data_dir   = "../data/raw"
model_path = "../models/sign_model.h5"

FEATURE_LENGTH = 63

data     = []
labels   = []
gestures = sorted(os.listdir(data_dir))

print("🧠 Loading data for gestures:", gestures)

for i, gesture in enumerate(gestures):
    gesture_path = os.path.join(data_dir, gesture)
    for file in os.listdir(gesture_path):
        if file.endswith(".npy"):
            file_path = os.path.join(gesture_path, file)
            landmarks = np.load(file_path)

            if len(landmarks) >= FEATURE_LENGTH:
                landmarks = landmarks[:FEATURE_LENGTH]
            else:
                landmarks = np.pad(landmarks, (0, FEATURE_LENGTH - len(landmarks)))

            data.append(landmarks)
            labels.append(i)

data   = np.array(data)
labels = np.array(labels)

X_train, X_test, y_train, y_test = train_test_split(
    data, labels, test_size=0.2, random_state=42
)

max_val = np.max(X_train)
if max_val > 0:
    X_train = X_train / max_val
    X_test  = X_test  / max_val

y_train = to_categorical(y_train, num_classes=len(gestures))
y_test  = to_categorical(y_test,  num_classes=len(gestures))

model = Sequential([
    Dense(128, activation='relu', input_shape=(FEATURE_LENGTH,)),
    Dropout(0.3),
    Dense(64, activation='relu'),
    Dense(len(gestures), activation='softmax')
])

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

print("\n🚀 Training model...")
history = model.fit(X_train, y_train, epochs=25, validation_data=(X_test, y_test))

os.makedirs("../models", exist_ok=True)
model.save(model_path)

print(f"\n✅ Model saved successfully at {model_path}")
