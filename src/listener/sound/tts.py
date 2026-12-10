import sounddevice as sd
from piper_tts import PiperVoice, SynthesisConfig

voice = PiperVoice.load(r"C:\Users\cathy\Apex\models\piper\en_GB-northern_english_male-medium.onnx")
style = SynthesisConfig(length_scale=.9, volume=1.0)

def speak(text):
    # "with" starts the stream on entry and stops/closes it when speaking is done
    with sd.OutputStream(samplerate=voice.config.sample_rate, channels=1, dtype="int16") as outputStream:
        for chunk in voice.synthesize(text, syn_config=style):
            outputStream.write(chunk.audio_int16_array)
