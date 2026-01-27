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

# ==========================
# CONFIG
# ==========================
WIDTH, HEIGHT = 800, 600
SAMPLERATE = 44100
BLOCKSIZE = 1024
THRESHOLD = 10
BLINK_INTERVAL = (3, 6)  # slow random blinking

CHAT_FILE = "chat_history.json"
VOICE_EXPIRY_SECONDS = 600
COLLEGE_DATA_FILE = "college_data.json"

# ==========================
# GLOBAL STATE
# ==========================
volume = 0
speaking = False
listening_state = False
last_interaction_time = 0
mouth_state = "closed"
blink_state = True
next_blink_time = time.time() + np.random.uniform(*BLINK_INTERVAL)
idle_state = True

# ==========================
# PYGAME SETUP
# ==========================
pygame.init()
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.mixer.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Luffy AI Assistant")
clock = pygame.time.Clock()

def load_face(name):
    img = pygame.image.load(f"images/{name}.png").convert_alpha()
    return pygame.transform.smoothscale(img, (WIDTH, HEIGHT))

faces = {
    "open_open": load_face("face_open_open"),
    "open_half": load_face("face_open_half"),
    "open_closed": load_face("face_open_closed"),
    "closed_open": load_face("face_closed_open"),
    "closed_half": load_face("face_closed_half"),
    "closed_closed": load_face("face_closed_closed"),
}

# ==========================
# AUDIO INPUT
# ==========================
def audio_callback(indata, frames, time_info, status):
    global volume
    volume = np.abs(indata).mean() * 1000

stream = sd.InputStream(samplerate=SAMPLERATE, channels=1, blocksize=BLOCKSIZE, callback=audio_callback)
stream.start()

# ==========================
# GOOGLE SPEECH
# ==========================
recognizer = sr.Recognizer()
microphone = sr.Microphone()
def listen_google():
    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
    try:
        text = recognizer.recognize_google(audio, language="en-IN")
        return text
    except:
        return ""

# ==========================
# LANGUAGE DETECTION
# ==========================
def detect_language(text):
    try:
        return "hindi" if detect(text) == "hi" else "english"
    except:
        return "english"

# ==========================
# EDGE TTS
# ==========================
def get_voice(lang):
    return "hi-IN-SwaraNeural" if lang=="hindi" else "en-IN-PrabhatNeural"

async def edge_speak_async(text, lang):
    global speaking
    speaking = True
    filename = f"voice_{uuid.uuid4().hex}.mp3"
    await edge_tts.Communicate(text, get_voice(lang)).save(filename)
    pygame.mixer.music.load(filename)
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        await asyncio.sleep(0.05)
    pygame.mixer.music.unload()
    speaking = False

def speak(text, lang):
    asyncio.run(edge_speak_async(text, lang))

# ==========================
# CHAT STORAGE
# ==========================
def load_chat():
    if os.path.exists(CHAT_FILE):
        with open(CHAT_FILE, "r", encoding="utf-8") as f:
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
    with open(CHAT_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

# ==========================
# COLLEGE DATA
# ==========================
def is_college_query(text):
    keywords = ["college","gitanjali achievement","bootcamps","geetanjali bootcamp",
                "gits boot camp","sih","gits sih","institute","gits","geetanjali",
                "placement","hackathon","courses","campus","faculty","naac","rtu"]
    text = text.lower()
    return any(k in text for k in keywords)

def load_college_data():
    with open(COLLEGE_DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

# ==========================
# GROQ LLM / JSON RESPONSE WITH USER INPUT + OUTPUT DEBUG
# ==========================
import requests
from requests.exceptions import RequestException, ReadTimeout

def call_llm_api(user_text, lang):
    load_dotenv()
    API_KEY = os.getenv("GROQ_API_KEY")
    is_college = is_college_query(user_text)

    if is_college:
        college_data = load_college_data()
        system_prompt = (
            "You are an AI assistant for a specific college.\n"
            "Answer ONLY using the college data below.\n"
            "Do NOT add external information.\n"
            "If information is missing, say you do not have that data.\n\n"
            "Your answer must be concise and strictly between 100 to 150 words.\n\n"
            f"{json.dumps(college_data, indent=2)}"
        )
    else:
        system_prompt = (
            "If the input is a greeting, reply with greeting only.\n"
            "Otherwise, answer strictly between 150 and 200 words."
        )

    payload = {
        "model":"llama-3.1-8b-instant",
        "max_tokens":400,
        "messages":[
            {"role":"system","content":system_prompt},
            {"role":"user","content":f"Reply in {lang}: {user_text}"}
        ]
    }

    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {API_KEY}",
                     "Content-Type":"application/json"},
            json=payload, timeout=30
        )
        r.raise_for_status()
        reply = r.json()["choices"][0]["message"]["content"]

        # Show only user input and LLM output in debug
        print(f"[DEBUG::USER_INPUT] {user_text}")
        print(f"[DEBUG::LLM_OUTPUT] {reply}\n")

        save_chat(user_text, reply, lang)
        return reply
    except ReadTimeout:
        return "Sorry, my response is taking too long. Please try again."
    except RequestException as e:
        return "I'm having trouble reaching my server right now."

# ==========================
# VOICE LOOP
# ==========================
def voice_loop():
    global listening_state, speaking, last_interaction_time, idle_state
    while True:
        wake = listen_instant()
        if "hey luffy" in wake.lower() or "hello" in wake.lower():
            idle_state = False
            listening_state = True
            speak("Yes, I am listening.", "english")
            last_interaction_time = time.time()
            command = listen_google()
            listening_state = False
            if not command:
                speak("I did not catch that.", "english")
                idle_state = True
                continue
            lang = detect_language(command)
            speaking = True
            reply = call_llm_api(command, lang)
            speak(reply, lang)
            last_interaction_time = time.time()
            speaking = False

threading.Thread(target=voice_loop, daemon=True).start()

# ==========================
# MAIN LOOP WITH SLOW BLINK & ANIMATION STATES
# ==========================
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    current_time = time.time()

    # Slow random blinking
    if current_time > next_blink_time:
        blink_state = not blink_state
        next_blink_time = current_time + np.random.uniform(*BLINK_INTERVAL)

    # Mouth and eyes state logic
    if speaking:
        mouth_state = "open"
        eyes_state = "open" if blink_state else "closed"
    elif listening_state:
        mouth_state = "half"
        eyes_state = "open" if blink_state else "closed"
    elif last_interaction_time and current_time - last_interaction_time < 5:
        mouth_state = "half"
        eyes_state = "open" if blink_state else "closed"
    elif last_interaction_time and 5 <= current_time - last_interaction_time < 7:
        mouth_state = "closed"
        eyes_state = "closed"
    else:
        mouth_state = "closed"
        eyes_state = "open" if blink_state else "closed"
        idle_state = True

    key = f"{eyes_state}_{mouth_state}"
    face = faces.get(key, faces["closed_closed"])

    screen.fill((0,0,0))
    screen.blit(face,(0,0))
    pygame.display.flip()
    clock.tick(60)

stream.stop()
stream.close()
pygame.quit()
