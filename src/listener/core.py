import re
import time
import variables.state as state
import services.lighting.govee_local as govee_local
import variables.config as config
import listener.speech.recognition as recognition
import listener.speech.wakeword as wakeword
import listener.speech.whisper as whisper
import model.apex as apex
import services.audio as audio
import listener.sound.event as event

listener = whisper.WhisperListener()

def is_muted():
    """True while Apex is talking, and briefly after, so it doesn't hear itself."""
    return state.speaking or time.time() - state.speak_end < config.echo_cooldown

def find_command(text):
    """Returns the action for the first keyword said in the text, or None."""
    text = text.lower()
    matches = []
    for keyword, func in recognition.KEYWORDS.items():
        # Whole words only, so "box" doesn't match "inbox" and "real" doesn't match "really"
        match = re.search(rf"\b{keyword}\b", text)
        if match:
            matches.append((match.start(), func))
    return min(matches, key=lambda m: m[0])[1] if matches else None

def go_to_sleep():
    #print("Apex asleep")
    state.awake = False
    event.alterAllVolumeButCurrent(1)
    listener.reset()
    if not state.night:
        govee_local.brightness("192.168.1.97", 50)

# Main listening thread
def recognize_loop():

    audio.enqueue_speech("Apex online.")
    was_muted = False

    while state.running:
        data = config.q.get()

        # Ignore the mic entirely while Apex is speaking
        if is_muted():
            was_muted = True
            continue
        if was_muted:
            # Just un-muted: the mute left a gap in the audio, so don't let either
            # model join audio from before the gap to audio after it
            was_muted = False
            wakeword.model.reset()  # Clears its sliding audio window and old scores
            listener.reset()        # Drops any half-sentence recorded before the mute
            if state.awake:
                go_to_sleep()  # Apex woke just before it started talking; it talked over you, so start over

        event.check_clap(data)

        if wakeword.check_wakeword(data):
            listener.reset()  # Clears old audio

        if state.awake:
            # Collect audio until you stop talking, then transcribe it with Whisper
            text = listener.feed(data)
            event.alterAllVolumeButCurrent(.2)

            if text is not None:
                print(f"Heard: {text}")
                func = find_command(text)
                if func:
                    func()
                    audio.enqueue_sound("universfield-smooth-gadget-activation-sound-250072.wav")
                elif text:
                    apex.ask_apex_async(text)  # No command, so let Gemma answer
                go_to_sleep()

            # Timeout: only if you haven't started talking yet
            elif not listener.heard_speech and time.time() - state.wake_time > config.wake_period:
                go_to_sleep()
