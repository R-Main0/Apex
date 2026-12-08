<h1 style="display: flex; justify-content: space-between;">Apex </h1>

Apex is a personal voice assistant for Windows that runs in the system tray. Say the wake word, then either give a command (lighting scenes, wallpapers, Xbox, sleep) or ask a question. Commands run immediately; anything else is answered out loud by a local AI model. Speech recognition, the AI and the voice all run on the PC, with no cloud services.

## Features

- **Wake word:** a custom [openWakeWord](https://github.com/dscripka/openWakeWord) model (`resources/Apex.onnx`) listens continuously and wakes Apex.
- **Speech recognition:** after the wake word, Apex records until you stop talking, then transcribes with **Whisper large-v3-turbo**, running on the Intel GPU through [OpenVINO](https://github.com/openvinotoolkit/openvino.genai) (about 0.3 s per sentence).
- **Voice commands:** the transcript is checked for keywords (whole words only) that trigger actions.
- **Local AI:** if no command matches, the question goes to **Gemma 3 4B** through [Ollama](https://ollama.com). The reply streams into the terminal and is then spoken.
- **Text to speech:** replies are spoken with [Piper](https://github.com/OHF-Voice/piper1-gpl). The mic is muted while Apex talks so it doesn't hear itself.
- **Smart home control:**
  - Govee lights over the LAN API, plus the cloud API for scenes
  - Wallpaper Engine wallpapers and playlists
  - Xbox power-on
- **Tray app:** runs in the background with a tray icon. Clicking the icon switches between active (`main.py`) and standby (`spark.py`).

## How It Works

```
mic ──► wake word ──► record until silence ──► Whisper (Intel GPU) ──► keyword?
                                                                       ├─ yes ──► run action + chime
                                                                       └─ no  ──► Gemma (Ollama) ──► print + speak (Piper)
```

1. `stream.py` reads the microphone at 16 kHz and puts audio chunks on a queue.
2. `core.py` checks each chunk for the wake word. Once awake, it passes audio to the Whisper listener.
3. The listener uses Silero voice detection to end the recording after `silence_timeout` seconds of quiet, then transcribes it.
4. The first keyword in the transcript runs its action. With no keyword, the text is sent to Gemma in a background thread, so listening continues.
5. Spoken replies go through the shared audio queue. While Apex is talking, and for `echo_cooldown` seconds after, the mic is ignored.

## Voice Commands

Keywords are defined in `src/listener/speech/recognition.py` (`KEYWORDS`) and the actions in `src/listener/actions.py`.

| Say | Action |
|---|---|
| return | Home lighting with a random color preset and wallpaper playlist |
| fade | Soft pink lighting and the "Fade" wallpaper |
| box / xbox | Blue gaming lighting and turn on the Xbox |
| night | Dim warm night lighting |
| fire | Fire lighting scene and wallpaper |
| deep | Red/blue lighting, side lights off |
| rise | Sunrise lighting scene |
| rocket | Party lighting scene |
| real | Rainbow lighting scene |
| gravity | Bright white lighting, "Interstellar" wallpaper |
| blow | Explosion sound effect |
| cycle | Loop through the lighting scenes every 10 seconds |
| wake | Turn all lights on |
| sleep | Turn the lights off one by one and put the PC to sleep |
| clear | Show the desktop |
| deactivate | Say goodbye and switch Apex to standby |

## Project Structure

```
src/
├── main.py                  Entry point: tray icon, Wi-Fi check, boot sequence, starts listening
├── spark.py                 Standby tray icon; click to restart Apex
├── listener/
│   ├── stream.py            Microphone input stream
│   ├── core.py              Main loop: wake word → Whisper → command or AI
│   ├── actions.py           Everything a command can do
│   ├── speech/
│   │   ├── wakeword.py      openWakeWord detection
│   │   ├── whisper.py       Records until silence, transcribes with Whisper (OpenVINO)
│   │   └── recognition.py   KEYWORDS table (and the old Vosk recognizer, no longer used)
│   └── sound/
│       ├── tts.py           Piper text-to-speech
│       └── event.py         Clap detection (work in progress)
├── model/
│   └── apex.py              Gemma chat through Ollama; run directly for a text-only chat
├── services/
│   ├── audio.py             Audio queue: sound effects and speech
│   ├── controller.py        Wi-Fi check and switching to standby
│   ├── wallpaper.py         Wallpaper Engine control
│   ├── xbox.py              Starts the Xbox wake script
│   └── lighting/            Govee LAN and cloud APIs
├── variables/
│   ├── config.py            Paths and tuning settings
│   └── state.py             Shared runtime state
└── 3.10_python_files/
    └── xbox_wake.py         Xbox SmartGlass wake (needs Python 3.10)
resources/                   Wake word model, icons, sound effects
models/                      Downloaded Whisper and Piper models (not in git)
```

## Setup (Windows)

**1. Python environment**

```powershell
py -3.14 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env   # then fill in GOVEE_API_KEY, XBOX_IP, LIVE_ID
```

**2. Whisper speech recognition** (about 790 MB)

```powershell
hf download OpenVINO/whisper-large-v3-turbo-int8-ov --local-dir models\whisper-large-v3-turbo-int8-ov
```

The first launch compiles the model for the GPU, which takes about 20 seconds. The compiled model is cached in `models\ov_cache`, so later launches take a few seconds.

**3. Local AI**: install [Ollama](https://ollama.com/download), then:

```powershell
ollama pull gemma3:4b
```

Ollama needs to be running (it starts with Windows by default). If it isn't, Apex still runs but prints `[Apex AI unavailable]` instead of answering questions.

**4. Piper voice**

```powershell
python -m piper_tts.download_voices en_US-lessac-medium --download-dir models\piper
```

Then set the voice path in `src/listener/sound/tts.py`. You can listen to the available voices at https://rhasspy.github.io/piper-samples/.

**5. Xbox wake (optional, needs Python 3.10)**

```powershell
py -3.10 -m venv .venv310
.venv310\Scripts\pip install -r src\3.10_python_files\requirements.txt
```

**6. Run**

```powershell
python src\main.py
```

Run it from the repo root, because some paths are relative to it.

## Configuration

Settings are in `src/variables/config.py`:

| Setting | Default | Purpose |
|---|---|---|
| `wake_threshold` | `0.2` | Wake word sensitivity (higher means fewer false wakes) |
| `wake_period` | `3` | Seconds to start talking after the wake word |
| `whisper_device` | `"GPU"` | `"GPU"` (fastest on Intel graphics), `"CPU"` or `"NPU"` |
| `silence_timeout` | `1.0` | Seconds of silence that end a command |
| `vad_threshold` | `0.5` | How sure the voice detector must be that you're talking |
| `max_utterance` | `15` | Maximum length of one recording, in seconds |
| `echo_cooldown` | `0.7` | Seconds the mic stays muted after Apex speaks |

Other settings are in the code itself:
- The AI model, system prompt and history length are in `src/model/apex.py`.
- Light IP addresses are in `src/listener/actions.py` and `src/services/lighting/`.
- The home Wi-Fi check is in `src/services/controller.py`.

## Notes

- Apex is built for one specific home. Device IPs, the Wi-Fi network name, Wallpaper Engine IDs and some file paths are hardcoded and need changing to run it elsewhere.
- The Vosk model folder (`vosk-model-en-us-0.22-lgraph`) is left over from the old recognizer. `vosk` is still imported, but the model is no longer loaded.

<img src="resources/icons/Apex.ico" width="80" alt="Apex Logo">
