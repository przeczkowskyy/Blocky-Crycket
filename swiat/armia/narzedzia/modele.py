# -*- coding: utf-8 -*-
"""Podgląd modeli gry w przeglądarce bez okna: python modele.py <szer> <wys> <plik> "<js>" ["<js>" …]
Każdy krok to jedna klatka kadry/<plik>_<nr>.jpg, np.  "return koty(null,.8,1600,1000)".
"""
import functools, http.server, io, os, sys, threading, time
from PIL import Image
from playwright.sync_api import sync_playwright
from strona import EDGE, KADRY, Serwer, Strona

ARMIA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Przegladarka:
    """with Przegladarka(1600, 1000) as s: s.evaluate(...)"""
    def __init__(self, w=1600, h=1000): self.w, self.h, self.bledy = w, h, []
    def __enter__(self):
        os.makedirs(KADRY, exist_ok=True)
        self.srv = Serwer(("127.0.0.1", 0), functools.partial(Strona, directory=ARMIA)); threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.p = sync_playwright().start(); self.b = self.p.chromium.launch(**EDGE); s = self.s = self.b.new_page(viewport={"width": self.w, "height": self.h}, device_scale_factor=1)
        s.on("pageerror", lambda e: (self.bledy.append(str(e)), print("  [BLAD] " + str(e)[:900]))); s.on("console", lambda m: m.type == "error" and "404" not in m.text and print("  [konsola] " + m.text[:400])); s.on("response", lambda r: r.status >= 400 and "favicon" not in r.url and print("  [%d] %s" % (r.status, r.url[-60:])))
        s.goto("http://127.0.0.1:%d/modele/podglad.html" % self.srv.server_address[1])
        for _ in range(100):
            if self.bledy or s.evaluate("window.gotowe===true"): break
            s.wait_for_timeout(100)
        return s
    def __exit__(self, *a): self.b.close(); self.p.stop(); self.srv.shutdown()

if __name__ == "__main__":
    A = sys.argv[1:]; w, h, wyj = int(A[0]), int(A[1]), A[2]; t0 = time.time()
    with Przegladarka(w, h) as s:
        for i, k in enumerate(A[3:]):
            r = s.evaluate("()=>{%s}" % k); r is not None and print("  ->", str(r)[:1500])
            Image.open(io.BytesIO(s.screenshot(type="png"))).convert("RGB").save(os.path.join(KADRY, "%s_%d.jpg" % (wyj, i)), quality=90)
    print("  %.1f s" % (time.time() - t0))
