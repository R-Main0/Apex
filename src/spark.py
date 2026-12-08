import subprocess
import pystray
import os
from PIL import Image
import win32event
import win32api
import time
import sys

time.sleep(2)
mutex = win32event.CreateMutex(None, False, "ApexMutex")

if win32api.GetLastError() == 183:
    print("Already running")
    os._exit(0)

# ----------------------------
# Main tray setup
# ----------------------------
def kill(icon):
    icon.stop()
    pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    main = os.path.join(os.path.dirname(os.path.abspath(__file__)), "main.py")
    subprocess.Popen([pythonw, main],
        creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)
    os._exit(0)  # exits immediately

img = Image.open("resources/icons/Apex.ico") #ico image
icon = pystray.Icon(
    "Apex", 
    img,
    menu=pystray.Menu(
        pystray.MenuItem("Stop", kill, default=True)  # Hidden Menu, only kills program when clicked
    )
)

# --- Program Entry Point ---
icon.run_detached()