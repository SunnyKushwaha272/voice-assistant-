import random
import re

def match_phrase(text, phrase):
    pattern = r'\b' + re.escape(phrase) + r'\b'
    return re.search(pattern, text) is not None

def desi_brain(cmd):
    cmd = cmd.lower()

    brain = {
        "greeting": {
            "patterns": ["hi", "hello", "hey", "namaste", "yo"],
            "replies": [
                "नमस्ते, आप कैसे हैं?",
                "नमस्कार, बताइए मैं आपकी क्या मदद कर सकती हूँ?",
                "नमस्ते जी, कैसे हैं आप?"
            ]
        },

        "how_are_you": {
            "patterns": ["kya haal", "haal kaisa", "kaisa chal", "kya scene", "scene kya", "kya chal raha"],
            "replies": [
                "सब बढ़िया चल रहा है, आप सुनाइए।",
                "सब ठीक है, आप कैसे हैं?",
                "बहुत अच्छा, आप बताइए।"
            ]
        },

        "how_am_i": {
            "patterns": ["kaise ho", "kaisi ho", "tum kaise"],
            "replies": [
                "मैं बिल्कुल ठीक हूँ।",
                "सब अच्छा चल रहा है।",
                "मैं बढ़िया हूँ, धन्यवाद।"
            ]
        },

        "who_are_you": {
            "patterns": ["kaun ho", "tu kaun", "aap kaun", "who are you", "tum kaun"],
            "replies": [
                "मैं सारा हूँ, आपकी डिजिटल सहायक।",
                "मैं आपकी मदद के लिए बनी एक स्मार्ट एआई सहायक हूँ।",
                "मैं सारा हूँ, आपकी निजी एआई मित्र।"
            ]
        },

        "capabilities": {
            "patterns": ["kya kar sakti", "tum kya ho", "tum kya jaanti", "help kar", "tum kya"],
            "replies": [
                "मैं आपकी जानकारी, पढ़ाई, तकनीकी सवाल और रोज़मर्रा की ज़रूरतों में मदद कर सकती हूँ।",
                "मैं समय, मौसम, पढ़ाई, कॉलेज और तकनीकी विषयों पर आपकी सहायता कर सकती हूँ।",
                "आप जो पूछें, मैं पूरी कोशिश करूँगी कि सही जानकारी दे सकूँ।"
            ]
        },

        "savage": {
            "patterns": ["stupid", "idiot", "pagal", "bewakoof", "dumb", "chutiya"],
            "replies": [
                "कृपया सभ्य भाषा का प्रयोग करें।",
                "आइए शांति से बात करें।",
                "मैं आपकी मदद के लिए हूँ, कृपया सम्मानजनक भाषा का प्रयोग करें।"
            ]
        },

        "joke": {
            "patterns": ["joke", "mazaak", "hasao", "funny"],
            "replies": [
                "शिक्षक: देर से क्यों आए?\nछात्र: सर, सपने में ट्रैफिक जाम था।",
                "पत्नी: सुन रहे हो?\nपति: हाँ।\nपत्नी: मैं क्या कह रही हूँ?\nपति: यही तो समस्या है।"
            ]
        },

        "motivation": {
            "patterns": ["motivate", "inspire", "himmat", "confidence", "demotivate"],
            "replies": [
                "मेहनत करते रहिए, सफलता ज़रूर मिलेगी।",
                "आपमें पूरी क्षमता है, खुद पर विश्वास रखें।",
                "हार मत मानिए, आप बहुत अच्छा कर सकते हैं।"
            ]
        },

        "sad": {
            "patterns": ["sad", "dukhi", "depressed", "tension", "low", "udaas"],
            "replies": [
                "सब ठीक हो जाएगा, चिंता मत कीजिए।",
                "आप अकेले नहीं हैं, मैं आपके साथ हूँ।",
                "थोड़ा धैर्य रखें, समय के साथ सब बेहतर होगा।"
            ]
        },

        "angry": {
            "patterns": ["angry", "gussa", "frustrated", "irritated"],
            "replies": [
                "थोड़ा शांत रहें, सब ठीक हो जाएगा।",
                "गहरी सांस लीजिए, मन हल्का महसूस होगा।"
            ]
        },

        "thanks": {
            "patterns": ["thanks", "thank", "shukriya", "dhanyavaad"],
            "replies": [
                "कोई बात नहीं, आपकी मदद करके खुशी हुई।",
                "आपका स्वागत है।",
                "धन्यवाद, कभी भी पूछ सकते हैं।"
            ]
        },

        "bye": {
            "patterns": ["bye", "goodbye", "milte", "chalta hoon", "see you"],
            "replies": [
                "फिर मिलेंगे, ध्यान रखिए।",
                "अलविदा, जल्द बात होगी।",
                "अपना ख्याल रखिए।"
            ]
        }
    }

    for intent in brain.values():
        for p in intent["patterns"]:
            if match_phrase(cmd, p):
                return random.choice(intent["replies"])

    return None
