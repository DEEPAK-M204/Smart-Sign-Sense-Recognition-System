from flask import Flask, render_template, request, jsonify, make_response
import os, json
from feedback import save_feedback
from flask_cors import CORS

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'static')

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
CORS(app)

def json_utf8(data, status=200):
    """Return a JSON response with proper UTF-8 encoding (no escaped Unicode)."""
    body = json.dumps(data, ensure_ascii=False)
    resp = make_response(body, status)
    resp.headers['Content-Type'] = 'application/json; charset=utf-8'
    return resp

def load_feedback():
    feedback_file = os.path.join(BASE_DIR, "data", "feedback.csv")
    if not os.path.exists(feedback_file):
        return []
    feedbacks = []
    with open(feedback_file, "r", encoding="utf-8") as f:
        for line in f.readlines()[1:]:
            parts = line.strip().split(",", 3)
            if len(parts) >= 3:
                feedbacks.append({"predicted": parts[1], "correct": parts[2]})
    return feedbacks

@app.route('/')
def home():
    feedbacks = load_feedback()
    return render_template('index.html', feedbacks=feedbacks)

@app.route('/feedback', methods=['POST'])
def feedback():
    data = request.get_json()
    predicted = data.get('predicted_label', 'Unknown')
    correct   = data.get('correct_label', '')
    notes     = data.get('notes', '')
    save_feedback(predicted, correct, notes)
    return json_utf8({'message': '✅ Feedback submitted successfully!'})

@app.route('/infer', methods=['GET'])
def infer_status():
    status_file = os.path.join(BASE_DIR, "data", "prediction.json")
    if os.path.exists(status_file):
        with open(status_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        return json_utf8(data)
    else:
        return json_utf8({"sign": "🖐 Waiting for sign..."})

@app.route('/sentence', methods=['GET'])
def get_sentence():
    sentence_file = os.path.join(BASE_DIR, "data", "sentence.json")
    if os.path.exists(sentence_file):
        with open(sentence_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        return json_utf8(data)
    else:
        return json_utf8({"words": [], "text": "", "lang": "en"})

@app.route('/clear_sentence', methods=['POST'])
def clear_sentence():
    sentence_file = os.path.join(BASE_DIR, "data", "sentence.json")
    with open(sentence_file, "w", encoding="utf-8") as f:
        json.dump({"words": [], "text": "", "lang": "en"}, f, ensure_ascii=False)
    return json_utf8({"message": "Sentence cleared"})

@app.route('/set_language', methods=['POST'])
def set_language():
    data = request.get_json()
    lang = data.get("lang", "en")
    lang_file = os.path.join(BASE_DIR, "data", "lang.json")
    with open(lang_file, "w", encoding="utf-8") as f:
        json.dump({"lang": lang}, f, ensure_ascii=False)
    return json_utf8({"message": f"Language updated to {lang}"})

if __name__ == '__main__':
    app.run(debug=True)
