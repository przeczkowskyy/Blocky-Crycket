# -*- coding: utf-8 -*-
"""Wspólne dla prób pokazu: lokalny serwer strony, folder na zrzuty i ustawienia przeglądarki bez okna."""
import functools
import http.server
import os
import threading

TU = os.path.dirname(os.path.abspath(__file__))
POKAZ = os.path.join(os.path.dirname(TU), "pokaz")
KADRY = os.path.join(TU, "kadry")
EDGE = dict(channel="msedge", headless=True, args=["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist",
                                                   "--mute-audio", "--disable-extensions"])


class Strona(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


class Serwer(http.server.ThreadingHTTPServer):
    request_queue_size = 128   # domyślne 5 gubi połączenia, gdy strona naraz pobiera kilkanaście plików
    daemon_threads = True


def serwer():
    os.makedirs(KADRY, exist_ok=True)
    s = Serwer(("127.0.0.1", 0), functools.partial(Strona, directory=POKAZ))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, "http://127.0.0.1:%d/index.html" % s.server_address[1]
