# -*- coding: utf-8 -*-
"""Wiele scen pokazu w jednej przeglądarce i na jednej stronie, więc przy okazji sprawdza reset między scenami.
python seria.py <szer> <wys> <plik> <kolumn> <skala> "<js>" "<js>" …   → arkusz kadry/<plik>.jpg
Każdy krok js może być async i po każdym powstaje klatka. Krok zaczynający się od „!” wykonuje się bez klatki.
"""
import io, os, sys, time
from PIL import Image
from playwright.sync_api import sync_playwright
from strona import EDGE, KADRY, serwer

A = sys.argv[1:]
w, h, wyj, kol, sk, kroki = int(A[0]), int(A[1]), A[2], int(A[3]), float(A[4]), A[5:]
srv, adres = serwer()
t0 = time.time(); bl = []
with sync_playwright() as p:
    b = p.chromium.launch(**EDGE)
    try:
        s = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        s.on("console", lambda m: m.type in ("error", "warning") and "404" not in m.text and print("  [%s] %s" % (m.type, m.text[:300])))
        s.on("requestfailed", lambda r: print("  [brak] " + r.url[-60:]))
        s.on("response", lambda r: r.status >= 400 and print("  [%d] %s" % (r.status, r.url[-60:])))
        s.on("pageerror", lambda e: (bl.append(1), print("  [BLAD] %s" % str(e)[:900])))
        s.goto(adres + "#test")
        for _ in range(80):
            if bl or s.evaluate("window.ready===true"): break
            s.wait_for_timeout(120)
        im = []
        for k in kroki:
            cichy = k.startswith("!"); r = s.evaluate("async()=>{%s}" % k.lstrip("!"))
            if r is not None: print("  ->", str(r)[:700])
            if not cichy: im.append(Image.open(io.BytesIO(s.screenshot(type="jpeg", quality=88))).resize((int(w * sk), int(h * sk)), Image.LANCZOS))
        if im:
            W, H = im[0].size; a = Image.new("RGB", (W * kol, H * -(-len(im) // kol)))
            for i, x in enumerate(im): a.paste(x, ((i % kol) * W, (i // kol) * H))
            a.save(os.path.join(KADRY, wyj + ".jpg"), quality=88)
        print("  %s: %d klatek, %.1f s" % (wyj, len(im), time.time() - t0))
    finally:
        b.close(); srv.shutdown()
