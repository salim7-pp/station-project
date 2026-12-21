# -*- coding: utf-8 -*-
# نافذة سطح المكتب للبرنامج (تُحوَّل إلى exe بـ PyInstaller)
import os, sys, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import webview

PORT = 8765  # منفذ ثابت حتى تبقى البيانات المحلية محفوظة بين مرات التشغيل
APP_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "StationFuel")
os.makedirs(DATA_DIR, exist_ok=True)


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    h = functools.partial(Quiet, directory=APP_DIR)
    ThreadingHTTPServer(("127.0.0.1", PORT), h).serve_forever()


if __name__ == "__main__":
    threading.Thread(target=serve, daemon=True).start()
    webview.create_window("محطة الوقود", f"http://127.0.0.1:{PORT}/station.html",
                          width=1100, height=800)
    webview.start(storage_path=DATA_DIR, private_mode=False)
