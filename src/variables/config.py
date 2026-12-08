import queue

def rgb(r, g, b) :
    return [r, g, b]

fall = rgb(255, 90, 0)
blue = rgb(10, 20, 230)
purple = rgb(25, 8, 200)

RGBpresets = [[255, 90, 0, "Fall"], [10, 20, 230, "Blue"], [25, 8, 200, "Purple"]]

vosk_path_small = r"C:\Users\cathy\Apex\vosk-model-small-en-us-0.15"
vosk_path_lgraph = r"C:\Users\cathy\Apex\vosk-model-en-us-0.22-lgraph"
wake_path = "resources/Apex.onnx"

# --- Whisper (OpenVINO) ---
whisper_path = r"C:\Users\cathy\Apex\models\whisper-large-v3-turbo-int8-ov"
whisper_device = "GPU"          # "GPU" (Intel graphics, fastest), "CPU", or "NPU"
whisper_cache = r"C:\Users\cathy\Apex\models\ov_cache"
vad_threshold = 0.5             # Speech probability needed to count a chunk as talking
silence_timeout = 1.0           # Seconds of silence that ends a command
max_utterance = 15              # Seconds; transcribe anyway after this long
echo_cooldown = 0.7             # Seconds the mic stays muted after Apex stops talking (room echo + mic delay)

sr = 16000
blocksize = 512
q = queue.Queue(maxsize=50)
wake_period = 3
wake_threshold = .2

