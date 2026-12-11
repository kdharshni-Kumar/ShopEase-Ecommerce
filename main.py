
import subprocess
import sys
import time
import webbrowser
import socket
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
URL = "http://127.0.0.1:8000/"

print("Starting ShopEase Project...")

server = subprocess.Popen(
    [sys.executable, "manage.py", "runserver"],
    cwd=BASE_DIR
)

for _ in range(30):
    try:
        with socket.create_connection(("127.0.0.1", 8000), timeout=1):
            break
    except OSError:
        time.sleep(1)

webbrowser.open(URL)

print("ShopEase opened in your browser!")

try:
    server.wait()
except KeyboardInterrupt:
    server.terminate()
