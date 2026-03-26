# 🧠 Smart Sign Sense

A real-time **Hand Sign & Sign Language Recognition System** that detects gestures using a webcam and converts them into **meaningful text and voice output**.

---

## 🚀 Features

- ✋ Real-time hand gesture recognition
- 🧠 Uses pretrained local model (no user training required)
- 🔤 Converts gestures into text
- 🔊 Generates voice output (Text-to-Speech)
- 🔁 Detects sequence of gestures → forms sentences
- 📚 Learning module for sign language
- ⚡ Fast and low-latency performance
- 📱 Simple and user-friendly interface

---

## 🏗️ Project Structure

```
Smart-Sign-Sense/
│
├── data/
│   ├── raw/
│   ├── processed/
│   ├── prediction.json
│   ├── sentence.json
│   └── lang.json
│
├── models/
│   └── sign_model.h5
│
├── src/
│   └── infer.py
│
├── static/
│   ├── script.js
│   └── style.css
│
├── templates/
│   └── index.html
│
├── venv/
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### 1. Clone the repository

```
git clone <your-repo-link>
cd Smart-Sign-Sense
```

### 2. Create virtual environment (optional but recommended)

```
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```
pip install -r requirements.txt
```

---

## ▶️ Run the Project

```
python src/infer.py
```

- Press **q** to quit
- Ensure webcam is connected

---

## 🧠 How It Works

1. Captures hand gestures using webcam
2. Detects hand landmarks using MediaPipe
3. Uses trained model to classify gestures
4. Maintains sequence of gestures
5. Converts sequence → meaningful sentence
6. Outputs:
   - Text on screen
   - Voice using Text-to-Speech

---

## 📚 Learning Module

- Displays predefined sign gestures
- Helps users learn sign language
- Includes simple practice support

---

## 🌐 Language Support

- Supports multiple languages (via `lang.json`)
- Automatically translates:
  - Individual signs
  - Full sentences

---

## 🛠️ Technologies Used

- Python
- OpenCV
- MediaPipe
- TensorFlow / Keras
- gTTS / pyttsx3
- HTML, CSS, JavaScript

---

## 📌 Notes

- Uses a **local pretrained dataset** for fast detection
- No retraining required for standard gestures
- Developer can extend dataset if needed

---

## 🤝 Contribution

Feel free to fork and improve the project.

---

## 📄 License

This project is for educational purposes.
