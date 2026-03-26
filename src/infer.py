import cv2
import numpy as np
import os
import time
import threading
import queue
from collections import deque
from tensorflow.keras.models import load_model
import mediapipe as mp
import json
import tempfile

# ----------------- File Paths -----------------
BASE_DIR    = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DATA_DIR    = os.path.join(BASE_DIR, 'data')
STATUS_FILE = os.path.join(DATA_DIR, 'prediction.json')
LANG_FILE   = os.path.join(DATA_DIR, 'lang.json')
SENTENCE_FILE = os.path.join(DATA_DIR, 'sentence.json')

os.makedirs(DATA_DIR, exist_ok=True)

# Import translations
from translations import translate_sign, translate_sentence

# -------------------------------------------------

def get_selected_lang():
    try:
        if os.path.exists(LANG_FILE):
            with open(LANG_FILE, "r", encoding="utf-8") as f:
                return json.load(f).get("lang", "en")
    except Exception:
        pass
    return "en"


def update_status(sign_text, ts=None):
    try:
        with open(STATUS_FILE, "w", encoding="utf-8") as f:
            json.dump({"sign": sign_text, "ts": ts if ts else time.time()}, f, ensure_ascii=False)
    except Exception as e:
        print("Status update error:", e)


def update_sentence(words, lang):
    """Write the accumulated sentence to sentence.json for the frontend."""
    try:
        translated_text = translate_sentence(words, lang)
        with open(SENTENCE_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "words": words,
                "text": translated_text,
                "lang": lang,
            }, f, ensure_ascii=False)
    except Exception as e:
        print("Sentence update error:", e)


# ── Speech queue — dedicated worker thread ──
speech_queue = queue.Queue()


def _boost_and_play(tmp_path):
    """Boost MP3 volume using pydub/ffmpeg, then play with system player."""
    import subprocess, platform

    boosted_path = tmp_path  # default: play original

    # Try boosting volume with pydub (needs ffmpeg)
    try:
        from pydub import AudioSegment
        audio = AudioSegment.from_mp3(tmp_path)
        # Boost by +12 dB for much louder output
        louder = audio + 12
        boosted_path = tmp_path.replace(".mp3", "_loud.mp3")
        louder.export(boosted_path, format="mp3")
        print(f"🔊 Volume boosted +12dB → {boosted_path}")
    except Exception as e:
        print(f"pydub boost skipped ({e}), trying ffmpeg directly...")
        # Fallback: use raw ffmpeg to boost
        try:
            boosted_path = tmp_path.replace(".mp3", "_loud.mp3")
            subprocess.run([
                "ffmpeg", "-y", "-i", tmp_path,
                "-filter:a", "volume=3.0",
                boosted_path
            ], timeout=10, capture_output=True)
            if not os.path.exists(boosted_path) or os.path.getsize(boosted_path) == 0:
                boosted_path = tmp_path
        except Exception:
            boosted_path = tmp_path

    # Play the (boosted) file
    system = platform.system()
    try:
        if system == "Windows":
            # Use Windows Media Player COM via PowerShell for reliable loud playback
            ps_script = f'''
Add-Type -AssemblyName presentationCore
$mp = New-Object System.Windows.Media.MediaPlayer
$mp.Open([Uri]::new("{boosted_path}"))
$mp.Volume = 1.0
$mp.Play()
Start-Sleep -Seconds 5
$mp.Close()
'''
            subprocess.run(["powershell", "-Command", ps_script], timeout=15)
        elif system == "Darwin":
            subprocess.run(["afplay", "-v", "2", boosted_path], timeout=15)
        else:
            # Linux: try mpg123 with gain, or aplay
            subprocess.run(["mpg123", "-g", "200", boosted_path], timeout=15)
    except Exception as play_err:
        print(f"System player error: {play_err}")

    # Cleanup boosted file
    if boosted_path != tmp_path and os.path.exists(boosted_path):
        try:
            os.remove(boosted_path)
        except Exception:
            pass


def speech_worker():
    """Single dedicated thread that handles all speech requests."""
    while True:
        item = speech_queue.get()
        if item is None:
            break
        text, lang = item
        tmp_path = None
        try:
            from gtts import gTTS

            # Map language codes to gTTS codes
            gtts_lang_map = {
                "en": "en", "hi": "hi", "ta": "ta",
                "te": "te", "ml": "ml", "bn": "bn", "mr": "mr",
            }
            gtts_lang = gtts_lang_map.get(lang, "en")

            print(f"🔊 Speaking '{text}' in lang: {gtts_lang}")

            tts = gTTS(text=text, lang=gtts_lang, slow=False)
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as fp:
                tmp_path = fp.name
            tts.save(tmp_path)

            _boost_and_play(tmp_path)

        except Exception as e:
            print(f"gTTS error: {e}")
            # Fallback to pyttsx3
            try:
                import pyttsx3
                engine = pyttsx3.init()
                engine.setProperty('rate', 160)
                engine.setProperty('volume', 1.0)

                # Try to set voice for the language
                voices = engine.getProperty('voices')
                for voice in voices:
                    voice_langs = getattr(voice, 'languages', [])
                    if lang in str(voice_langs) or lang in voice.id.lower():
                        engine.setProperty('voice', voice.id)
                        break

                engine.say(text)
                engine.runAndWait()
            except Exception as e2:
                print(f"pyttsx3 fallback error: {e2}")
        finally:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    time.sleep(0.5)
                    os.remove(tmp_path)
                except Exception:
                    pass
        speech_queue.task_done()


# Start the dedicated speech thread once
speech_thread = threading.Thread(target=speech_worker, daemon=True)
speech_thread.start()


def speak_async(text, lang="en"):
    """Add to speech queue — non-blocking."""
    # Clear queue first to avoid backlog
    while not speech_queue.empty():
        try:
            speech_queue.get_nowait()
        except Exception:
            pass
    speech_queue.put((text, lang))


# ----------------- Configuration -----------------
SMOOTHING_WINDOW     = 8
MAJORITY_THRESHOLD   = 5
CONFIDENCE_THRESHOLD = 0.80
REPEAT_INTERVAL      = 2.0     # ← reduced from 5s so signs can be added faster in sequence
SENTENCE_TIMEOUT     = 8.0     # ← increased from 4s — gives user more time between signs
# -------------------------------------------------

MODEL_PATH = os.path.join(BASE_DIR, "models", "sign_model.h5")
model = load_model(MODEL_PATH)

DATA_RAW = os.path.join(DATA_DIR, "raw")
labels   = sorted(os.listdir(DATA_RAW))
print("Loaded gestures:", labels)

mp_hands = mp.solutions.hands
mp_draw  = mp.solutions.drawing_utils
hands    = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.5
)

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise RuntimeError("Could not open webcam.")

print("Smart Sign Sense: Live Prediction Started\nPress 'q' to quit.")

pred_buffer        = deque(maxlen=SMOOTHING_WINDOW)
conf_buffer        = deque(maxlen=SMOOTHING_WINDOW)
last_written_label = None
last_written_time  = 0.0

# Sentence accumulation
sentence_words     = []
last_detection_time = 0.0

# Initialize with English as default
lang_file = LANG_FILE
if not os.path.exists(lang_file):
    with open(lang_file, "w", encoding="utf-8") as f:
        json.dump({"lang": "en"}, f, ensure_ascii=False)

update_status("Waiting for detection...")
update_sentence([], "en")

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame  = cv2.flip(frame, 1)
        rgb    = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        display_text = "No hand detected"
        now = time.time()

        # Check sentence timeout — finalize if no detection for a while
        if sentence_words and (now - last_detection_time > SENTENCE_TIMEOUT):
            lang = get_selected_lang()
            full_sentence = translate_sentence(sentence_words, lang)
            print(f"📝 Sentence finalized: {full_sentence} (lang={lang})")
            speak_async(full_sentence, lang)
            sentence_words = []
            update_sentence([], lang)

        if result.multi_hand_landmarks:
            hand_landmarks = result.multi_hand_landmarks[0]
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            landmarks  = np.array([[lm.x, lm.y, lm.z]
                                    for lm in hand_landmarks.landmark]).flatten()
            preds      = model.predict(np.expand_dims(landmarks, axis=0), verbose=0)
            class_id   = int(np.argmax(preds))
            confidence = float(np.max(preds))
            predicted_label = labels[class_id] if class_id < len(labels) else "Unknown"

            pred_buffer.append(predicted_label)
            conf_buffer.append(confidence)

            counts             = {p: pred_buffer.count(p) for p in pred_buffer}
            most_common, votes = max(counts.items(), key=lambda x: x[1])
            avg_conf           = np.mean(conf_buffer)

            if votes >= MAJORITY_THRESHOLD and avg_conf >= CONFIDENCE_THRESHOLD:
                lang = get_selected_lang()
                translated = translate_sign(most_common, lang)
                display_text = f"{translated} ({avg_conf*100:.1f}%)"

                if (most_common != last_written_label) or (now - last_written_time >= REPEAT_INTERVAL):
                    last_written_label = most_common
                    last_written_time  = now
                    last_detection_time = now

                    # Add to sentence
                    sentence_words.append(most_common)
                    update_sentence(sentence_words, lang)

                    print(f"✋ Sign: {most_common} → {translated} | Lang: {lang}")
                    update_status(translated, now)

            else:
                display_text = f"Unsure: {predicted_label} ({confidence*100:.1f}%)"
                update_status("Unsure")
        else:
            update_status("No hand detected")

        cv2.putText(frame, display_text, (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Smart Sign Sense - Live Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    # Finalize any remaining sentence
    if sentence_words:
        lang = get_selected_lang()
        full_sentence = translate_sentence(sentence_words, lang)
        speak_async(full_sentence, lang)

    speech_queue.put(None)  # Stop speech worker
    update_status("Stopped")
    cap.release()
    cv2.destroyAllWindows()
    hands.close()
    print("Exiting Live Detection...")
