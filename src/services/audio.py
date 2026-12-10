import threading
import queue
import sounddevice as sd
import soundfile as sf
from listener.sound import event
import listener.sound.tts as tts
import variables.state as state
import os
import time

# --- Setup ---
audio_queue = queue.Queue()

SOUNDS_DIR = r"C:\Users\cathy\Apex\resources\audio"

def enqueue_sound(filename, priority=False):
    audio_queue.put(("sound", filename, priority))

def enqueue_speech(text):
    audio_queue.put(("speech", text, False))

# --- Worker Thread ---
def audio_worker():
    while True:
        task_type, data, priority = audio_queue.get()

        if priority:
            clear_queue()

        try:
            if task_type == "sound":
                path = os.path.join(SOUNDS_DIR, data)
                play_sound(path)
            elif task_type == "speech":
                state.speaking = True
                tts.speak(data)
        except Exception as e:
            print(f"[Audio error: {e}]")  # Keep the worker alive so later sounds still play
        finally:
            if state.speaking:
                state.speak_end = time.time()
            event.alterAllVolumeButCurrent(1)
            state.speaking = False  # Always un-mute the mic, even if speaking failed
            audio_queue.task_done()

# --- Utility ---
def clear_queue():
    while not audio_queue.empty():
        try:
            audio_queue.get_nowait()
            audio_queue.task_done()
        except queue.Empty:
            break

# --- Start thread ---
def start_audio_engine():
    thread = threading.Thread(target=audio_worker, daemon=True)
    thread.start()
    

def play_sound(path):
    data, samplerate = sf.read(path)
    sd.play(data, samplerate)
    sd.wait()


#def clap_check():