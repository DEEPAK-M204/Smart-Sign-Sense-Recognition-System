"""
Multilingual translation map for detected ISL signs.
Used by infer.py to translate detected signs before display and speech.
"""

TRANSLATIONS = {
    "Hello":    {"en": "Hello",    "hi": "नमस्ते",       "ta": "வணக்கம்",          "te": "నమస్కారం",      "ml": "നമസ്കാരം",    "bn": "নমস্কার",     "mr": "नमस्कार"},
    "Yes":      {"en": "Yes",      "hi": "हाँ",          "ta": "ஆம்",              "te": "అవును",          "ml": "അതെ",         "bn": "হ্যাঁ",        "mr": "हो"},
    "No":       {"en": "No",       "hi": "नहीं",         "ta": "இல்லை",            "te": "కాదు",           "ml": "ഇല്ല",        "bn": "না",          "mr": "नाही"},
    "Thank_You":{"en": "Thank you","hi": "धन्यवाद",      "ta": "நன்றி",            "te": "ధన్యవాదాలు",     "ml": "നന്ദി",       "bn": "ধন্যবাদ",     "mr": "धन्यवाद"},
    "Please":   {"en": "Please",   "hi": "कृपया",        "ta": "தயவுசெய்து",       "te": "దయచేసి",         "ml": "ദയവായി",      "bn": "দয়া করে",    "mr": "कृपया"},
    "Want":     {"en": "Want",     "hi": "चाहिए",        "ta": "வேண்டும்",          "te": "కావాలి",         "ml": "വേണം",        "bn": "চাই",         "mr": "हवे"},
    "How":      {"en": "How",      "hi": "कैसे",         "ta": "எப்படி",            "te": "ఎలా",            "ml": "എങ്ങനെ",     "bn": "কিভাবে",      "mr": "कसे"},
    "Are":      {"en": "Are",      "hi": "हैं",          "ta": "இருக்கிறீர்கள்",    "te": "ఉన్నారు",        "ml": "ആണ്",         "bn": "আছেন",        "mr": "आहात"},
    "Fine":     {"en": "Fine",     "hi": "ठीक",          "ta": "நலம்",             "te": "బాగున్నాను",     "ml": "സുഖം",        "bn": "ভালো",        "mr": "ठीक"},
    "Sure":     {"en": "Sure",     "hi": "ज़रूर",         "ta": "நிச்சயமாக",        "te": "తప్పకుండా",      "ml": "തീർച്ചയായും", "bn": "অবশ্যই",      "mr": "नक्की"},
    "Help":     {"en": "Help",     "hi": "मदद",          "ta": "உதவி",             "te": "సహాయం",          "ml": "സഹായം",       "bn": "সাহায্য",     "mr": "मदत"},
    "Good":     {"en": "Good",     "hi": "अच्छा",        "ta": "நல்லது",           "te": "మంచిది",         "ml": "നല്ലത്",     "bn": "ভালো",        "mr": "चांगले"},
    "Bad":      {"en": "Bad",      "hi": "बुरा",         "ta": "கெட்டது",          "te": "చెడు",           "ml": "മോശം",        "bn": "খারাপ",       "mr": "वाईट"},
    "Sorry":    {"en": "Sorry",    "hi": "माफ़ कीजिए",    "ta": "மன்னிக்கவும்",     "te": "క్షమించండి",     "ml": "ക്ഷമിക്കുക", "bn": "দুঃখিত",      "mr": "माफ करा"},
    "Love":     {"en": "Love",     "hi": "प्यार",        "ta": "அன்பு",            "te": "ప్రేమ",          "ml": "സ്നേഹം",      "bn": "ভালোবাসা",    "mr": "प्रेम"},
    "I":        {"en": "I",        "hi": "मैं",          "ta": "நான்",             "te": "నేను",           "ml": "ഞാൻ",         "bn": "আমি",         "mr": "मी"},
    "You":      {"en": "You",      "hi": "आप",           "ta": "நீங்கள்",          "te": "మీరు",           "ml": "നിങ്ങൾ",     "bn": "আপনি",        "mr": "तुम्ही"},
    "Am":       {"en": "am",       "hi": "हूँ",          "ta": "இருக்கிறேன்",      "te": "ఉన్నాను",        "ml": "ആണ്",         "bn": "আছি",         "mr": "आहे"},
    "Like":     {"en": "Like",     "hi": "पसंद",         "ta": "பிடிக்கும்",       "te": "ఇష్టం",          "ml": "ഇഷ്ടം",       "bn": "পছন্দ",       "mr": "आवडते"},
    "Can":      {"en": "Can",      "hi": "सकता",         "ta": "முடியும்",          "te": "చేయగలరు",        "ml": "കഴിയും",      "bn": "পারি",        "mr": "शकतो"},
}


def translate_sign(sign_label, lang="en"):
    """Translate a sign label to the selected language. Returns original if not found."""
    entry = TRANSLATIONS.get(sign_label)
    if entry:
        return entry.get(lang, entry.get("en", sign_label))
    return sign_label


def translate_sentence(words, lang="en"):
    """Translate a list of sign words into a sentence in the target language."""
    return " ".join(translate_sign(w, lang) for w in words)
