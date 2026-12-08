import numpy as np
import openvino_genai as ov_genai
from openwakeword.vad import VAD
from variables import config

# Loads Whisper onto the Intel GPU. The first run compiles the model (~20s);
# after that the compiled model is read from CACHE_DIR and loads in ~2s.
pipe = ov_genai.WhisperPipeline(config.whisper_path, config.whisper_device, CACHE_DIR=config.whisper_cache)


class WhisperListener:
    """Collects audio after the wake word until you stop talking, then transcribes it."""

    def __init__(self):
        self.vad = VAD()
        self.reset()

    def reset(self):
        self.chunks = []
        self.heard_speech = False
        self.silent_samples = 0
        self.total_samples = 0
        self.vad.reset_states()

    def feed(self, data):
        """Feed one raw int16 audio chunk.
        Returns the transcript once you stop talking, otherwise None."""
        audio = np.frombuffer(data, dtype=np.int16)
        self.chunks.append(audio)
        self.total_samples += len(audio)

        if self.vad.predict(audio, frame_size=len(audio)) > config.vad_threshold:
            self.heard_speech = True
            self.silent_samples = 0
        else:
            self.silent_samples += len(audio)

        done_talking = self.heard_speech and self.silent_samples > config.silence_timeout * config.sr
        too_long = self.total_samples > config.max_utterance * config.sr
        if done_talking or too_long:
            return self.transcribe()
        return None

    def transcribe(self):
        heard_speech = self.heard_speech
        audio = np.concatenate(self.chunks).astype(np.float32) / 32768.0
        self.reset()
        if not heard_speech:
            return ""  # Whisper invents text ("Thank you.") when given only silence
        result = pipe.generate(audio, language="<|en|>", task="transcribe")
        return str(result).strip()
