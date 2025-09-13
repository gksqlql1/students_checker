# server.py
import subprocess
import signal
import atexit
import os
import sys
from app import create_app

BEACON_SCRIPT = os.path.join(os.path.dirname(__file__), "beacon_sender.py")
PY = sys.executable or "python3"

beacon_proc = None

def start_beacon_process():
    global beacon_proc
    if beacon_proc is not None:
        return
    beacon_proc = subprocess.Popen([PY, BEACON_SCRIPT], stdout=sys.stdout, stderr=sys.stderr)
    print(f"Started beacon_sender.py (pid={beacon_proc.pid})")

def stop_beacon_process():
    global beacon_proc
    if beacon_proc is None:
        return
    try:
        print("Stopping beacon process...")
        beacon_proc.send_signal(signal.SIGINT)
        beacon_proc.wait(timeout=5)
    except Exception:
        try:
            beacon_proc.terminate()
        except Exception:
            pass
    beacon_proc = None
    print("Beacon process stopped.")

def _on_exit():
    stop_beacon_process()

if __name__ == "__main__":
    start_beacon_process()
    atexit.register(_on_exit)

    app = create_app()
    app.run(host="0.0.0.0", port=8080, debug=True)