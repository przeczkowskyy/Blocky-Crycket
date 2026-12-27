# -*- coding: utf-8 -*-
"""Drugi świat (łazienka) → pliki do Robloxa, bez ruszania modeli kuchni i kotów. Uruchomić: python -B lazienka.py [wrogowie] [swiat] [ikony] [obrazki]

wrogowie: modele/lazienka_wrogowie.js → wynik/armia/armia_wrogowie2.glb   (siatki r2_<rzecz>_<część>)
swiat   : modele/lazienka_swiat.js    → wynik/armia/armia_swiat2.glb      (siatki u2_<rzecz>_Rzecz)
ikony   : wynik/armia/ikony6.png (wrogowie z IKONY niżej)
obrazki : kafelki podłogi, toru i ścian łazienki
Po każdym kroku powstaje gra/klient/DaneLazienki.luau. Kolory TYLKO z palety kuchni (paleta.json, jest już w grze);
obcy kolor zamieniamy na najbliższy z tej samej klasy i wypisujemy, na jaki.
"""
import base64, io, json, os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from eksport import Glb, KOM, SZER, WYNIK, KLIENT, luau, rgb, Przegladarka

Q = {"wrogowie": .66, "swiat": .62}
Q_RZECZY = {"tron": .8, "pralka": .72}
IKONY = ["kaczka", "pasta", "suszarka", "prysznic", "rolka", "banki", "pralka", "tron", "kaczuszka", "krab"]
P = {k: i for i, k in enumerate(json.load(open(os.path.join(WYNIK, "paleta.json"), encoding="utf-8")))}
PLIK = os.path.join(WYNIK, "dane_lazienka.json")
DANE = json.load(open(PLIK, encoding="utf-8")) if os.path.isfile(PLIK) else {"rzeczy": {}, "kuchnia": {}, "ikony": {}}
zamiany = {}


def numer(k):
    """numer koloru w palecie; obcy → najbliższy z tej samej klasy (matt i fur liczymy razem)"""
    if k in P: return P[k]
    kl = {"matt": ("matt", "fur"), "fur": ("fur", "matt")}.get(k[6:], (k[6:],)); c = rgb(k[:6])
    naj = min((q for q in P if q[6:] in kl), key=lambda q: float(((rgb(q[:6]) - c) * np.array([.55, .75, .4]) * 1.0) @ (rgb(q[:6]) - c)))
    zamiany["#" + k] = "#" + naj; return P[naj]


def siatki(co):
    t0 = time.time(); zb, plik, pre = ("rzeczy", "armia_wrogowie2.glb", "r2") if co == "wrogowie" else ("kuchnia", "armia_swiat2.glb", "u2"); G, spis = Glb(), {}
    DANE[zb] = {}
    with Przegladarka(400, 300) as s:
        for id in s.evaluate("listy()")["wrogowie2" if co == "wrogowie" else "swiat2"]:
            o = s.evaluate("([i,q])=>eksportRzeczy(i,q)", [id, Q_RZECZY.get(id, Q[co])]); W, tr = {}, 0
            for cz, c in o["cz"].items():
                p, nn, I, F = np.array(c["P"], "f8").reshape(-1, 3), np.array(c["N"], "f8").reshape(-1, 3), np.array(c["I"], "u4"), np.array(c["F"], "f8"); uv = np.zeros((len(p), 2))
                for a, b, k in c["K"]: i = numer(k); uv[a:b, 0] = ((i % SZER) + .5) / SZER; uv[a:b, 1] = ((i // SZER) * KOM + 1.5 + (1 - np.clip(F[a:b], .4, 1)) / .6 * (KOM - 3)) / (SZER * KOM)
                n = "%s_%s_%s" % (pre, id, cz); G.dodaj(n, p, nn, uv, I); W[cz] = [n, *c["o"], *c["r"]]; tr += len(I) // 3
            d = {"cz": W}
            if o.get("kosci"):
                q = {n: v for n, v in o["kosci"].items() if n not in W or any(v[1:]) or v[0]}
                if q: d["kosci"] = q
            DANE[zb][id] = d; spis[id] = tr
    roz = G.zapisz(os.path.join(WYNIK, plik))
    print("  %s: %d rzeczy, %d siatek, %.1f MB, %.0f s" % (plik, len(spis), len(G.ms), roz / 1e6, time.time() - t0)); print("  trójkąty:", " ".join("%s %d" % x for x in spis.items()))
    if zamiany: print("  obce kolory → z palety:", ", ".join("%s→%s" % x for x in zamiany.items()))


def ikony():
    kom, na = 256, 4; ark = Image.new("RGBA", (kom * na, kom * na)); DANE["ikony"] = {}
    with Przegladarka(400, 300) as s:
        sa = s.evaluate("listy()")["wrogowie2"]
        for nr, id in enumerate(i for i in IKONY if i in sa):
            im = Image.open(io.BytesIO(base64.b64decode(s.evaluate("([t,i,p,o])=>ikona(t,i,p,o)", ["rzecz", id, 640, {"ry": -.42, "pelnia": .84}]).split(",")[1]))).convert("RGBA").resize((kom - 8, kom - 8), Image.LANCZOS)
            pl = Image.new("RGBA", (kom, kom)); pl.alpha_composite(im, (4, 4)); a = pl.getchannel("A"); obr = a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.1))
            w = Image.new("RGBA", (kom, kom), (38, 22, 34, 0)); w.putalpha(obr); w.alpha_composite(pl); x, y = nr % na * kom, nr // na * kom; ark.paste(w, (x, y)); DANE["ikony"][id] = [6, x, y]
    ark.save(os.path.join(WYNIK, "ikony6.png")); print("  ikony:", len(DANE["ikony"]))



def obrazki():
    """podloga_l, tor_l, sciana_l (kafelki) i tapeta_l; każdy 1024×1024, bez szwu przy powtarzaniu"""
    r = np.random.default_rng(5); hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    def kafle(nazwa, n, A, B, fuga, px=1024, blask=.2):
        im = Image.new("RGB", (px, px), hx(fuga)); s = px // n; yy, xx = np.mgrid[0:s, 0:s] / s; gr = 4 if px >= 1024 else 3
        for y in range(n):
            for x in range(n):
                c = np.array(hx(A if (x + y) % 2 == 0 else B), "f8") * (1 + r.uniform(-.025, .025)); q = (xx + yy) / 2; k = c * (1 + (.5 - q) * blask)[..., None]; k += np.clip(1 - np.abs(q - .26) * 9, 0, 1)[..., None] * 9
                t = Image.fromarray(np.clip(k, 0, 255).astype("uint8")); m = Image.new("L", (s, s)); ImageDraw.Draw(m).rounded_rectangle([gr, gr, s - gr - 1, s - gr - 1], s // 14, fill=255); im.paste(t, (x * s, y * s), m)
                d = ImageDraw.Draw(im); d.line([(x * s + gr + 10, y * s + gr + 4), (x * s + s - gr - 14, y * s + gr + 4)], fill=tuple(int(min(255, v * 1.09)) for v in c), width=3)
        im.save(os.path.join(WYNIK, "%s.png" % nazwa))
    kafle("podloga_l", 4, "#FFF7F9", "#F8D3DF", "#E3B1C4", blask=.14); kafle("tor_l", 4, "#EAF6FF", "#79C3F5", "#4E9AD3"); kafle("sciana_l", 8, "#A9E9EA", "#8FDDE1", "#E6FAFA", blask=.24)
    # tapeta: pasy, łapki i bańki; rysowane 4× większe i zmniejszone, żeby brzegi były gładkie
    q = 4; im = Image.new("RGB", (1024 * q, 1024 * q), hx("#DDF3FD")); d = ImageDraw.Draw(im)
    def kolo(x, y, rx, ry, c, gr=0):
        for ox in (-1024, 0, 1024):
            for oy in (-1024, 0, 1024): d.ellipse([(x + ox - rx) * q, (y + oy - ry) * q, (x + ox + rx) * q - 1, (y + oy + ry) * q - 1], **({"outline": hx(c), "width": int(gr * q)} if gr else {"fill": hx(c)}))
    for x in range(0, 1024, 128): d.rectangle([x * q, 0, (x + 64) * q - 1, 1024 * q], fill=hx("#CFEBFA"))
    for x, y in [(96, 128), (352, 384), (608, 128), (864, 384), (96, 640), (352, 896), (608, 640), (864, 896)]:
        for ex, ey, rx, ry in [(0, 14, 28, 22), (-32, -12, 10, 13), (-12, -30, 11, 15), (12, -30, 11, 15), (32, -12, 10, 13)]: kolo(x + ex, y + ey, rx, ry, "#AEDCF4")
    for x, y, a in [(352, 118, 34), (306, 182, 15), (864, 140, 26), (910, 84, 12), (96, 372, 26), (146, 428, 12), (608, 400, 36), (556, 338, 14), (352, 636, 26), (398, 574, 13), (864, 640, 36), (812, 704, 15), (96, 890, 36), (44, 826, 14), (608, 884, 26), (658, 942, 12)]:
        kolo(x, y, a, a, "#EDF9FF"); kolo(x, y, a, a, "#B2DDF4", max(2.5, a * .12)); kolo(x - a * .34, y - a * .36, a * .24, a * .17, "#FFFFFF")
    im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(WYNIK, "tapeta_l.png")); print("  obrazki: podloga_l, tor_l, sciana_l, tapeta_l")


def zapisz():
    json.dump(DANE, open(PLIK, "w", encoding="utf-8"), indent=0)
    with open(os.path.join(KLIENT, "DaneLazienki.luau"), "w", encoding="utf-8", newline="\n") as f:
        f.write("--!nocheck\n-- Wygenerowane: narzedzia/lazienka.py. Nie edytować ręcznie. Układ jak w DaneModeli i DaneIkon.\nreturn {\n")
        for zb in ("rzeczy", "kuchnia"):
            f.write("\t%s = {\n" % zb)
            for id, v in DANE[zb].items(): f.write("\t\t%s = {\n%s\t\t},\n" % (id, "".join("\t\t\t%s = %s,\n" % (n, luau(x)) for n, x in v.items())))
            f.write("\t},\n")
        f.write("\tikony = %s,\n}\n" % luau(DANE["ikony"]))


if __name__ == "__main__":
    for c in sys.argv[1:] or ["wrogowie", "swiat", "ikony"]:
        print(c); siatki(c) if c in Q else ikony() if c == "ikony" else obrazki() if c == "obrazki" else None
    zapisz()
