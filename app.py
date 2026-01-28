import pygame
import sounddevice as sd
import numpy as np
import threading
import time
import requests
import os
import asyncio
import edge_tts
import uuid
import json
from datetime import datetime
from dotenv import load_dotenv
from langdetect import detect
import speech_recognition as sr
from instant_listener import listen_instant
from desi_brain import desi_brain
# ==========================
# CONFIG
# ==========================
WIDTH, HEIGHT = 800, 600
SAMPLERATE = 44100
BLOCKSIZE = 1024
BLINK_INTERVAL = (3, 6)

CHAT_FILE = "chat_history.json"
COLLEGE_DATA_FILE = "college_data.json"

barge_threshold = 25

# ==========================
# GLOBAL STATE
# ==========================
volume = 0
speaking = False
listening_state = False
interrupt_flag = False
assistant_state = "idle"

mouth_state = "closed"
blink_state = True
next_blink_time = time.time() + np.random.uniform(*BLINK_INTERVAL)

# ==========================
# PYGAME SETUP
# ==========================
pygame.init()
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Luffy AI Assistant")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 26)

def load_face(name):
    img = pygame.image.load(f"images/{name}.png").convert_alpha()
    return pygame.transform.smoothscale(img, (WIDTH, HEIGHT))
def get_time():
    return datetime.now().strftime("%I:%M %p")

def get_date():
    return datetime.now().strftime("%d %B %Y")

def get_day():
    return datetime.now().strftime("%A")

def get_time_hi():
    return datetime.now().strftime("%I:%M")

def get_date_hi():
    return datetime.now().strftime("%d %B %Y")

def get_day_hi():
    days = {
        "Monday": "सोमवार",
        "Tuesday": "मंगलवार",
        "Wednesday": "बुधवार",
        "Thursday": "गुरुवार",
        "Friday": "शुक्रवार",
        "Saturday": "शनिवार",
        "Sunday": "रविवार"
    }
    return days.get(datetime.now().strftime("%A"), "")
def get_weather_hi(city="Udaipur,IN"):
    API_KEY = os.getenv("WHETHER_API")

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    try:
        r = requests.get(url, timeout=10)
        data = r.json()

        if r.status_code != 200:
            return "माफ़ कीजिए, मौसम की जानकारी प्राप्त नहीं हो सकी।"

        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        humidity = data["main"]["humidity"]

        desc_hi = {
            "clear sky": "साफ मौसम",
            "few clouds": "हल्के बादल",
            "scattered clouds": "छिटपुट बादल",
            "broken clouds": "घने बादल",
            "shower rain": "हल्की बारिश",
            "rain": "बारिश",
            "thunderstorm": "आंधी तूफान",
            "snow": "बर्फबारी",
            "mist": "धुंध"
        }

        desc_text = desc_hi.get(desc, desc)

        return f"{city.split(',')[0]} में अभी तापमान {temp} डिग्री सेल्सियस है और मौसम {desc_text} है। नमी {humidity} प्रतिशत है।"

    except:
        return "मौसम सेवा उपलब्ध नहीं है।"


def get_weather(city="Udaipur"):
    API_KEY = os.getenv("WHETHER_API")
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    try:
        r = requests.get(url, timeout=10)
        data = r.json()

        if data["cod"] != 200:
            return "Sorry, I could not fetch the weather."

        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        humidity = data["main"]["humidity"]

        return f"The current temperature in {city} is {temp} degree Celsius with {desc}. Humidity is {humidity} percent."
    except:
        return "Weather service is currently unavailable."

faces = {
    "open_open": load_face("face_open_open"),
    "open_half": load_face("face_open_half"),
    "open_closed": load_face("face_open_closed"),
    "closed_open": load_face("face_closed_open"),
    "closed_half": load_face("face_closed_half"),
    "closed_closed": load_face("face_closed_closed"),
}

# ==========================
# AUDIO CALLBACK (BARGE-IN)
# ==========================
def audio_callback(indata, frames, time_info, status):
    global volume, speaking, interrupt_flag
    volume = np.abs(indata).mean() * 1000

    if speaking and volume > barge_threshold:
        interrupt_flag = True
        pygame.mixer.music.stop()
        speaking = False

stream = sd.InputStream(
    samplerate=SAMPLERATE,
    channels=1,
    dtype='float32',
    blocksize=BLOCKSIZE,
    callback=audio_callback
)
stream.start()

# ==========================
# GOOGLE SPEECH RECOGNITION
# ==========================
recognizer = sr.Recognizer()
microphone = sr.Microphone()

def listen_google():
    try:
        with microphone as source:
            print("[INFO] Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=12)

        print("[INFO] Recognizing...")
        text = recognizer.recognize_google(audio, language="en-IN")
        print(f"[USER]: {text}")
        return text

    except sr.WaitTimeoutError:
        print("[WARN] No speech detected (timeout).")
        return ""

    except sr.UnknownValueError:
        print("[WARN] Could not understand audio.")
        return ""

    except sr.RequestError as e:
        print(f"[ERROR] Google STT request failed: {e}")
        return ""

def listen_for_stop_word():
    try:
        with microphone as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.15)
            audio = recognizer.listen(source, timeout=1, phrase_time_limit=1)
        text = recognizer.recognize_google(audio, language="en-IN").lower()
        return any(w in text for w in ["stop","ruk","band"])
    except:
        return False

# ==========================
# LANGUAGE DETECTION
# ==========================
def detect_language(text):
    text_l = text.lower()

    # Hindi Unicode detection
    for ch in text:
        if '\u0900' <= ch <= '\u097F':
            return "hindi"

    # Hinglish detection (roman Hindi keywords)
    hinglish_words = [
        "kya","ka","ke","ki","kyu","kyon","kaise","bata","batao","kab",
        "kaunsa","kitna","chal","bolo","scene","bhai","yaar","hai","ho"
    ]
    if any(w in text_l for w in hinglish_words):
        return "hinglish"

    return "english"


def play_audio(file_path):
    try:
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            time.sleep(0.05)

    except Exception as e:
        print("Audio play error:", e)




# ==========================
# EDGE TTS (INTERRUPTIBLE)
# ==========================
def get_voice(lang):
    voices = {
        "hindi": "hi-IN-SwaraNeural",
        "hinglish": "en-IN-PrabhatNeural",
        "english": "en-IN-JennyNeural"
    }
    return voices.get(lang, "en-IN-JennyNeural")

async def edge_speak_async(text, lang):
    global speaking, assistant_state

    speaking = True
    assistant_state = "speaking"

    try:
        filename = f"voice_{uuid.uuid4().hex}.mp3"
        await edge_tts.Communicate(text, get_voice(lang)).save(filename)

        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            if listen_for_stop_word():
                pygame.mixer.music.stop()
                break
            await asyncio.sleep(0.05)

        pygame.mixer.music.unload()
        os.remove(filename)

    except Exception as e:
        print("TTS Error:", e)

    speaking = False
    assistant_state = "idle"



def desi_reply(text):
    replacements = {
        "The current time is": "Abhi time hai",
        "Today's date is": "Aaj ki date hai",
        "Today is": "Aaj",
        "The current temperature in": "Abhi temperature",
        "degree Celsius": "degree Celsius hai",
        "with": "aur",
        "Humidity is": "Humidity hai"
    }

    for k, v in replacements.items():
        text = text.replace(k, v)

    return text

def speak(text, lang):
    threading.Thread(
        target=lambda: asyncio.run(edge_speak_async(text, lang)),
        daemon=True
    ).start()

# ==========================
# CHAT MEMORY
# ==========================

def load_chat():
    if os.path.exists(CHAT_FILE):
        with open(CHAT_FILE,"r",encoding="utf-8") as f:
            return json.load(f)
    return []

def save_chat(user_text, bot_text, lang):
    history = load_chat()
    history.append({
        "time": datetime.now().isoformat(),
        "language": lang,
        "user": user_text,
        "assistant": bot_text
    })
    with open(CHAT_FILE,"w",encoding="utf-8") as f:
        json.dump(history,f,ensure_ascii=False,indent=2)

# ==========================
# COLLEGE DATA SYSTEM
# ==========================
def is_college_query(text):
    keywords = ["college","gitanjali","gits","placement","faculty","campus",
                "sih","hackathon","naac","rtu","courses","bootcamp","institute"]
    text = text.lower()
    return any(k in text for k in keywords)

def load_college_data():
    with open(COLLEGE_DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def build_chat_context(user_text, lang, limit=5):
    history = load_chat()[-limit:]
    messages = []

    for h in history:
        messages.append({"role": "user", "content": h["user"]})
        messages.append({"role": "assistant", "content": h["assistant"]})

    return messages + [{"role": "user", "content": user_text}]


def call_llm_api(user_text, lang):
    load_dotenv()
    API_KEY = os.getenv("GROQ_API_KEY")

    # ---- Language Control Prompt ----
    if lang.lower() in ["hi", "hindi"]:
        lang_prompt = (
            "Reply ONLY in simple, natural Hindi. "
            "Use easy everyday language. No complex Sanskrit words. "
            "Keep the tone friendly, short and human-like."
        )
    elif lang.lower() in ["hinglish", "en-in"]:
        lang_prompt = (
            "Reply ONLY in natural Indian Hinglish (mix of simple Hindi + English). "
            "Use friendly human-like tone. Keep sentences short and conversational."
        )
    else:
        lang_prompt = (
            "Reply clearly, naturally and briefly in simple English."
        )

    # ---- College Mode ----
    if is_college_query(user_text):
        college_data = load_college_data()
        system_prompt = (
            "You are a highly accurate college AI assistant.\n"
            "Answer ONLY using the college data provided below.\n"
            "Do NOT add external or assumed information.\n"
            "If answer is not found in the data, say:\n"
            "'Is question ka data mere paas available nahi hai.'\n\n"
            f"{json.dumps(college_data, indent=2)}"
        )
    else:
        system_prompt = (
            "You are a smart Indian voice assistant.\n"
            "Always respond in friendly, natural, conversational tone.\n"
            "Never sound robotic or formal.\n"
            "Keep answers short, clear and speakable.\n"
            f"{lang_prompt}"
        )


    payload = {
        "model": "llama-3.1-8b-instant",
        "temperature": 0.35,
        "max_tokens": 450,
        "messages": [
            {"role": "system", "content": system_prompt},
            *build_chat_context(user_text, lang)
        ]

    }

    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=30
        )

        r.raise_for_status()
        reply = r.json()["choices"][0]["message"]["content"].strip()

        save_chat(user_text, reply, lang)
        return reply

    except Exception as e:
        print("LLM ERROR:", e)
        return "Sorry yaar, server side thoda issue aa gaya hai 😕"

def voice_loop():
    global assistant_state, listening_state

    while True:
        assistant_state = "idle"

        # 🎯 Wake Word Listening
        wake = listen_instant()
        if not wake:
            continue

        if "sara" in wake.lower():
            assistant_state = "listening"
            listening_state = True

            speak("Yes, I am listening.", "english")
            time.sleep(0.4)

            # 🎙 Main Command Listening
            command = listen_google()
            listening_state = False

            if not command:
                assistant_state = "idle"
                speak("I did not catch that.", "english")
                continue

            print(f"\n[USER]: {command}")
            cmd = command.lower()

            # 🔊 SOUND TRIGGER
            if "alarm" in cmd:
                play_audio("sounds/sound.mpeg")
                continue

            # 😈 DESI BRAIN (FIRST & SAFE)
            casual = desi_brain(cmd)
            if casual:
                print("[ASSISTANT]:", casual)
                speak(casual, "hinglish")
                continue

            # 🌐 LANGUAGE DETECTION (AFTER DESI BRAIN)
            lang = detect_language(command)

            # ⏰ TIME
            if "time" in cmd or "समय" in cmd or "time kya" in cmd:
                if lang == "hindi":
                    reply = f"अभी समय है {get_time_hi()}"
                elif lang == "hinglish":
                    reply = f"Abhi time hai {get_time()}"
                else:
                    reply = f"The current time is {get_time()}"
                speak(reply, lang)
                continue

            # 📅 DATE
            if "date" in cmd or "तारीख" in cmd or "date bata" in cmd:
                if lang == "hindi":
                    reply = f"आज की तारीख है {get_date_hi()}"
                elif lang == "hinglish":
                    reply = f"Aaj ki date hai {get_date()}"
                else:
                    reply = f"Today's date is {get_date()}"
                speak(reply, lang)
                continue

            # 🗓 DAY
            if "day" in cmd or "दिन" in cmd or "kaunsa din" in cmd:
                if lang == "hindi":
                    reply = f"आज {get_day_hi()} है"
                elif lang == "hinglish":
                    reply = f"Aaj {get_day_hi()} hai"
                else:
                    reply = f"Today is {get_day()}"
                speak(reply, lang)
                continue

            # 🌦 WEATHER
            if "weather" in cmd or "मौसम" in cmd or "mausam" in cmd:
                if lang == "hindi":
                    reply = get_weather_hi("Udaipur,IN")
                elif lang == "hinglish":
                    reply = hinglish_reply(get_weather("Udaipur,IN"))
                else:
                    reply = get_weather("Udaipur,IN")
                speak(reply, lang)
                continue

            # 🧠 LLM / COLLEGE ROUTING
            assistant_state = "thinking"
            reply = call_llm_api(command, lang)

            if lang == "hinglish":
                reply = desi_reply(reply)

            speak(reply, lang)

threading.Thread(target=voice_loop, daemon=True).start()


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    current_time = time.time()

    if current_time > next_blink_time:
        blink_state = not blink_state
        next_blink_time = current_time + np.random.uniform(*BLINK_INTERVAL)

    if assistant_state == "speaking":
        mouth_state = "open"
        eyes_state = "open"
    elif assistant_state == "listening":
        mouth_state = "half"
        eyes_state = "open"
    elif assistant_state == "thinking":
        mouth_state = "closed"
        eyes_state = "half"
    else:
        mouth_state = "closed"
        eyes_state = "open" if blink_state else "closed"

    key = f"{eyes_state}_{mouth_state}"
    face = faces.get(key, faces["closed_closed"])

    screen.fill((0,0,0))
    screen.blit(face,(0,0))

    status_map = {
        "idle":"Idle",
        "listening":"Listening...",
        "thinking":"Thinking...",
        "speaking":"Speaking..."
    }

    text = font.render(status_map.get(assistant_state,""),True,(0,0,0))
    screen.blit(text,(20,20))

    pygame.display.flip()
    clock.tick(30)

stream.stop()
stream.close()
pygame.quit()
