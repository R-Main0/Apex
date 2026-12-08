import subprocess
import os
import sys
from services import audio

def end():
    print("Exiting...")
    pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    src = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # controller.py is in src\services\
    spark = os.path.join(src, "spark.py")
    subprocess.Popen([pythonw, spark],
        cwd=os.path.dirname(src),   # Apex\, so spark.py's "resources/..." paths work
        creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)
    os._exit(0)

def connectWifi():
    try:
        result = subprocess.check_output(
            ["netsh", "wlan", "show", "interfaces"], encoding="utf-8"
        )
        for line in result.split("\n"):
            if "SSID" in line and "BSSID" not in line:
                ssid = line.split(":", 1)[1].strip()
                return ssid == "4 Big Boys With Everything" or ssid == "MainGroupExtensionNodes"
        # If no SSID line found, not connected
        return False
    
    except subprocess.CalledProcessError:
        # Command failed, assume not connected
        return False
    
def connectBlueTooth():
    subprocess.run([r"C:\Tools\nircmd\nircmd.exe", "showsounddevices"])
    blstatus = subprocess.run([r"C:\Tools\nircmd\nircmd.exe", "setdefaultsounddevice", "SW-208"])


