import pygame
import sounddevice as sd
import numpy as np
import time
import random
import threading
import speech_recognition as sr
import pyttsx3
import requests
import os
from dotenv import load_dotenv

# ==========================
# CONFIG
# ==========================
WIDTH, HEIGHT = 800, 600
SAMPLERATE = 44100
BLOCKSIZE = 1024
THRESHOLD = 10
NOISE_FLOOR = 2.0

SMOOTHING = 0.9
MOUTH_SPEED = 0.02
MOUTH_HOLD_TIME = 0.4
CLOSE_DELAY_TIME = 0.3

# ==========================
# GLOBAL STATE
# ==========================
volume = 0
smoothed_volume = 0
mouth_state = "closed"
eyes_open_state = True
thinking = False
speaking = False

# ==========================
# PYGAME SETUP
# ==========================
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Talking Avatar")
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
# AUDIO INPUT (for animation)
# ==========================
def audio_callback(indata, frames, time_info, status):
    global volume
    volume = np.abs(indata).mean() * 1000

stream = sd.InputStream(
    samplerate=SAMPLERATE,
    channels=1,
    blocksize=BLOCKSIZE,
    callback=audio_callback
)
stream.start()

# ==========================
# SPEECH + TTS
# ==========================
recognizer = sr.Recognizer()
mic = sr.Microphone()

engine = pyttsx3.init()
engine.setProperty("rate", 165)

# ==========================
# GROQ FREE LLM
# ==========================

def call_llm_api(text):
    load_dotenv()
    API_KEY = os.getenv("GROQ_API_KEY")
    url = "https://api.groq.com/openai/v1/chat/completions"

    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": "You are a friendly AI assistant."},
            {"role": "user", "content": text}
        ]
    }

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    r = requests.post(url, json=payload, headers=headers, timeout=15)
    return r.json()["choices"][0]["message"]["content"]

# ==========================
# SPEAK
# ==========================
def speak(text):
    global speaking
    speaking = True
    engine.say(text)
    engine.runAndWait()
    speaking = False

# ==========================
# VOICE LOOP
# ==========================
def voice_loop():
    global thinking

    while True:
        with mic as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.4)
            print("🎤 Listening...")
            audio = recognizer.listen(source)

        try:
            user_text = recognizer.recognize_google(audio)
            print("User:", user_text)

            thinking = True
            reply = call_llm_api(user_text)
            thinking = False

            print("AI:", reply)
            speak(reply)

        except:
            thinking = False

# ==========================
# BLINK CONTROL
# ==========================
next_blink = time.time() + random.uniform(2, 5)
blink_end = 0

# ==========================
# MAIN LOOP
# ==========================
threading.Thread(target=voice_loop, daemon=True).start()

running = True
close_delay_timer = 0

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    smoothed_volume = (SMOOTHING * smoothed_volume) + ((1 - SMOOTHING) * volume)
    now = time.time()

    # ---------------- MOUTH LOGIC ----------------
    if smoothed_volume > THRESHOLD:
        mouth_state = "open"
        close_delay_timer = now + CLOSE_DELAY_TIME
    elif NOISE_FLOOR < smoothed_volume <= THRESHOLD:
        mouth_state = "half"
    elif now < close_delay_timer:
        mouth_state = "open"
    else:
        mouth_state = "closed"

    # ---------------- BLINK ----------------
    if now >= next_blink:
        eyes_open_state = False
        blink_end = now + 0.15
        next_blink = now + random.uniform(3, 6)

    if now >= blink_end:
        eyes_open_state = True

    # ---------------- FACE SELECT ----------------
    key = (
        ("open_" if eyes_open_state else "closed_") + mouth_state
    )
    face = faces[key]

    # ---------------- DRAW ----------------
    screen.fill((0, 0, 0))
    screen.blit(face, (0, 0))
    pygame.display.flip()
    clock.tick(60)

# ==========================
# CLEANUP
# ==========================
stream.stop()
stream.close()
pygame.quit()
