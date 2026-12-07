"""Set up a local environment and open the app after its server is ready."""
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.request
import webbrowser

root = Path(__file__).resolve().parent
python = root / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if not python.exists():
    subprocess.run([sys.executable, "-m", "venv", str(root / ".venv")], check=True)
subprocess.run([str(python), "-m", "pip", "install", "-r", str(root / "requirements.txt")], check=True)
server = subprocess.Popen([str(python), str(root / "server.py")], cwd=root)
try:
    for _ in range(60):
        if server.poll() is not None:
            raise RuntimeError("Server could not start. Check whether another copy is using port 8765.")
        try:
            urllib.request.urlopen("http://localhost:8765/api/status", timeout=1).close()
            webbrowser.open("http://localhost:8765")
            break
        except OSError:
            time.sleep(.25)
    print("Keep this window open. Stop with Control+C.", flush=True)
    server.wait()
except KeyboardInterrupt:
    pass
finally:
    if server.poll() is None:
        server.terminate()
        server.wait(timeout=10)
