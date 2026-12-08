import threading
import ollama
import services.audio as audio
import variables.state as state

model = "gemma3:4b"
system = {"role": "system", "content": "You are Apex, a concise home assistant for Ryan. Keep replies to a shorter length. Do not include any extra symbols or lists using numbers in your response."}
history = []
max_history = 20        # Messages kept (10 back-and-forths); older ones are forgotten
lock = threading.Lock() # One question at a time, so replies and history don't get mixed up

def warm_up():
    """Loads the model into memory so the first question isn't slow."""
    try:
        ollama.generate(model=model, prompt="", keep_alive="30m")
    except Exception as e:
        print(f"[Apex AI unavailable: {e}]")

def ask_apex(prompt):
    with lock:
        del history[:-max_history]  # Keep only the last 20 messages
        history.append({"role": "user", "content": prompt})
        reply = ""

        try:
            for chunk in ollama.chat(model=model, messages=[system] + history, stream=True, keep_alive="30m"):
                piece = chunk["message"]["content"]
                print(piece, end="", flush=True)
                reply += piece
            print()
        except Exception as e:
            print(f"\n[Apex AI error: {e}]")
            history.pop()  # Forget the question that got no answer
            return ""

        audio.enqueue_speech(reply)
        history.append({"role": "assistant", "content": reply})
        return reply

def ask_apex_async(prompt):
    """Answers in a background thread so the mic keeps listening while Gemma thinks."""
    threading.Thread(target=ask_apex, args=(prompt,), daemon=True).start()

if __name__ == "__main__":
    warm_up()
    while True:
        ask_apex(input("> "))
else:
    threading.Thread(target=warm_up, daemon=True).start()
