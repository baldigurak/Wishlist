import webbrowser
import threading
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from waitress import serve
from app import app

def open_browser():
    time.sleep(1.5)
    webbrowser.open('http://127.0.0.1:5000')

threading.Thread(target=open_browser, daemon=True).start()

print("=" * 50)
print("🎁 WishWave запущен!")
print("📱 Открыть: http://127.0.0.1:5000")
print("❌ Для остановки нажмите Ctrl+C")
print("=" * 50)

serve(app, host='127.0.0.1', port=5000)