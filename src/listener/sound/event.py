import numpy as np
from variables import config, state
from pycaw.pycaw import AudioUtilities, ISimpleAudioVolume


Debug = 0
pthresh = 100


devices = AudioUtilities.GetSpeakers()
volume = devices.EndpointVolume
sessions = AudioUtilities.GetAllSessions()

# 1 = 100%, .2 = 20%
def alterAllVolumeButCurrent(level):
    for session in sessions:
        volume = session._ctl.QueryInterface(ISimpleAudioVolume)
        if session.Process and session.Process.name() != "pythonw.exe":
            volume.SetMasterVolume(level, None)


def check_clap(data): 
    #--- +-32768 Max/Min ---
    samples = np.frombuffer(data, dtype=np.int16).astype(np.float32)
    #Energy Quantity
    rms = np.sqrt(np.mean(samples**2))
    peak = np.max(np.abs(samples))
    if (peak > pthresh):
        spectrum, frequencies = analyze(samples)
        if (Debug): print(f"Peak: {peak}  RMS: {rms}")

def analyze(samples):
    samples -= np.mean(samples)
    window = np.hanning(len(samples))
    spectrum = np.abs(np.fft.rfft(samples * window))
    frequencies = np.fft.rfftfreq(len(samples), 1 / config.sr)


    return spectrum, frequencies


