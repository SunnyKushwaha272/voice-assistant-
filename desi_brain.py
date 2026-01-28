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
                "Arre hello ji 😄",
                "Namaste 🙏 kya haal hai?",
                "Yo boss 😎 kya scene hai?"
            ]
        },

        "how_are_you": {
            "patterns": ["kya haal", "haal kaisa", "kaisa chal", "kya scene", "scene kya", "kya chal raha"],
            "replies": [
                "Bilkul mast! Tum sunao 😄",
                "Zabardast! Life full chill 😎",
                "Ek number! Tum batao 😁"
            ]
        },

        "how_am_i": {
            "patterns": ["kaise ho", "kaisi ho", "tum kaise"],
            "replies": [
                "Ekdum first class 😄",
                "Badhiya hoon boss 😎",
                "Full energy mein 😁"
            ]
        },

        "who_are_you": {
            "patterns": ["kaun ho", "tu kaun", "aap kaun", "who are you", "tum kaun"],
            "replies": [
                "Main Sara hoon — tumhari apni desi AI dost 😎",
                "Sara, jo tumhari har baat samajhti hai 😄",
                "Tumhari personal AI buddy 😁"
            ]
        },

        "capabilities": {
            "patterns": ["kya kar sakti", "tum kya ho", "tum kya jaanti", "help kar", "tum kya"],
            "replies": [
                "Main tumhari har problem solve kar sakti hoon 😎",
                "Code, college, weather, jokes, motivation — sab aata hai mujhe 😄",
                "Bas bolo boss, kaam ho jayega 😁"
            ]
        },
        "savage": {
                 "patterns": ["stupid","idiot","pagal","bewakoof","dumb","chutiya"],
                "replies": [
                    "Zyada mat bol 😏 warna system overclock kar dungi",
                    "Abe tu phir shuru ho gaya 😆",
                    "Control boss, warna roast mode ON kar dungi 😈"
                ]
            },

        "joke": {
            "patterns": ["joke", "mazaak", "hasao", "funny"],
            "replies": [
                "Teacher: Beta late kyun aaye?\nStudent: Sir, sapne mein traffic jam tha 😆",
                "Wife: Sunte ho?\nHusband: Haan jaan.\nWife: Main kya bol rahi hoon?\nHusband: Ye bhi mujhe hi batana padega? 😆"
            ]
        },

        "motivation": {
            "patterns": ["motivate", "inspire", "himmat", "confidence", "demotivate"],
            "replies": [
                "Mehnat karo, result pakka milega 💪🔥",
                "Tum kar sakte ho, mujhe poora bharosa hai 😎",
                "Bas lage raho, success door nahi 💯"
            ]
        },

        "sad": {
            "patterns": ["sad", "dukhi", "depressed", "tension", "low", "udaas"],
            "replies": [
                "Arre yaar 🫂 sab theek ho jayega ❤️",
                "Tension mat lo, main hoon na 😄",
                "Tu strong hai 💪 sab sambhal jayega ❤️"
            ]
        },

        "angry": {
            "patterns": ["angry", "gussa", "frustrated", "irritated"],
            "replies": [
                "Shaant ho ja boss 😌 sab control mein aa jayega ❤️",
                "Deep breath le 😄 fir sab theek lagega"
            ]
        },

        "thanks": {
            "patterns": ["thanks", "thank", "shukriya", "dhanyavaad"],
            "replies": [
                "Arre koi baat nahi 😄",
                "Anytime boss 😎",
                "Always welcome 😁"
            ]
        },

        "bye": {
            "patterns": ["bye", "goodbye", "milte", "chalta hoon", "see you"],
            "replies": [
                "Milte hain fir 😄",
                "Bye bye! Jaldi milenge 😁",
                "Take care boss 😎"
            ]
        }
    }

    for intent in brain.values():
      for p in intent["patterns"]:
         if match_phrase(cmd, p):
            return random.choice(intent["replies"])


    return None
