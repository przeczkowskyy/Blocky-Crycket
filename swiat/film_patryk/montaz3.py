# -*- coding: utf-8 -*-
"""Montaż odcinka 2 „Nigdy powyżej +9”: lektor, napisy słowo po słowie, duże liczby, efekty i muzyka z gry.

    python -B swiat/film_patryk/montaz3.py <folder klatek> <folder lektora> <film.mp4> [--piosenka plik --okrzyk plik] [--krok 1] [--tylko-dzwiek] [--okladka plik.jpg]

--piosenka, --okrzyk: pliki z oryginalnymi dźwiękami TikToka, które dostarczył człowiek (nie trafiają do repozytorium). Bez nich: nasza
piosenka (piosenka.wav w folderze lektora) i nagrany okrzyk k1.
"""
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import czasy3 as T
import montaz as M
from montaz import BIALY, CZERW, H, SR, W, ZIEL, ZOLTY, bum, czc, sprez, wczytaj

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MUZ = os.path.join(REPO, "assets/audio/muzyka/")
A = sys.argv[1:]
KL, GLOS, FILM = A[0], A[1], A[2]
P = T.POCZ
GORA = {"kowala", "lawka", "koty", "wkapuscie"}
WYROZN = {"KAPUSTKA": ZIEL, "KAPUSTKĘ.": ZIEL, "KAPUŚCIE.": ZIEL, "STOP.": CZERW, "KOWALA.": CZERW, "ŁAWKĘ.": CZERW, "KOTY.": CZERW}
SAMOGLOSKI = "aąeęioóuy"


def opcja(n):
    return A[A.index(n) + 1] if n in A else None


def czytaj(p, od=0.0, dl=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % od, *(["-t", "%.3f" % dl] if dl else []), "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(r, np.float32).copy()


def rowno(x, poziom=.2):
    """Wyrównuje głośność mowy i śpiewu: średnia z głośnych miejsc zawsze ta sama."""
    return np.tanh(x * poziom / np.sqrt(np.mean(x[np.abs(x) > .05 * np.abs(x).max()] ** 2)))


def kraw(x, a=.004, b=.01):
    """Łagodny początek i koniec, żeby cięcie nie strzelało."""
    a, b = int(a * SR), int(b * SR)
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b)
    return x


def wav(k):
    p = os.path.join(GLOS, k + ".wav")
    if not os.path.isfile(p):
        return np.zeros(1, np.float32), .25 + .16 * sum(c in SAMOGLOSKI for c in T.KWESTIE[k][1].lower())
    x = czytaj(p)
    return rowno(x), len(x) / SR


MOWA = {k: wav(k) for k in T.KWESTIE}
if opcja("--okrzyk"):
    _x = kraw(rowno(czytaj(opcja("--okrzyk"), 4.28, 1.9)), .01, .12)
    MOWA["k1"] = (_x, len(_x) / SR)


def kwestie():
    for k, (g, tekst, uj, prz) in T.KWESTIE.items():
        yield k, tekst, uj, P[uj] + prz, MOWA[k][1]


# ------------------------------------------------------------------ napisy
def linie(slowa, r, szer):
    wyn, l = [], []
    for s in slowa:
        if l and czc(r).getlength(" ".join(l + [s])) > szer:
            wyn.append(l); l = []
        l.append(s)
    return wyn + [l]


def napis2(tekst, akt, gora):
    """Całe zdanie, aktualne słowo żółte i trochę większe."""
    slowa = tekst.upper().split()
    szer, r = (900 if gora else 780), 112
    while len(linie(slowa, r, szer)) > 3 or max(czc(r).getlength(s) for s in slowa) > szer:
        r -= 4
    L = linie(slowa, r, szer)
    o, wys = r // 9, int(r * 1.12)
    im = Image.new("RGBA", (szer + 120, wys * len(L) + 80))
    d = ImageDraw.Draw(im)
    f, i, rys = czc(r), 0, []
    for n, l in enumerate(L):
        x = (im.width - f.getlength(" ".join(l))) / 2
        for s in l:
            rys.append((x, 30 + n * wys, s, WYROZN.get(s) or (ZOLTY if i == akt else BIALY), i == akt))
            x += f.getlength(s + " "); i += 1
    for x, y, s, k, a in rys:
        d.text((x, y + o * .8 - 6 * a), s, font=f, fill="#1B1230", stroke_width=o, stroke_fill="#1B1230")
    for x, y, s, k, a in rys:
        d.text((x, y - 6 * a), s, font=f, fill=k, stroke_width=o, stroke_fill="#1B1230")
    return im


_pam = {}
H10, H11 = P["dziesiec"] + .32, P["jedenascie"] + .42
# od, do, napis, środek y, siła drżenia
DUZE = [(P["plusy"] + T.CIOSY[0], P["plusy"] + T.CIOSY[1], M.napis([("+1", ZOLTY, 230)]), .74, 0),
        (P["plusy"] + T.CIOSY[1], P["plusy"] + T.CIOSY[2], M.napis([("+5", ZOLTY, 290)]), .74, 4),
        (P["plusy"] + T.CIOSY[2], P["plusy"] + T.DL["plusy"], M.napis([("+9", ZOLTY, 360)]), .74, 8),
        (H10, H10 + 1.05, M.napis([("+10", CZERW, 430)]), .74, 16),
        (P["papa"] + .12, P["papa"] + T.CHRUP, M.napis([("PAPA FRITAS!", CZERW, 160)]), .15, 6),
        (P["papa"] + T.CHRUP, P["papa"] + T.CHRUP + .55, M.napis([("CHRUP", BIALY, 250)]), .74, 14),
        (H11, H11 + .58, M.napis([("+11", CZERW, 470)]), .74, 22)]


def wklej(im, n, s, y, dx=0):
    m = n.resize((max(1, int(n.width * s)), max(1, int(n.height * s))), Image.BICUBIC) if abs(s - 1) > .004 else n
    x0, y0 = (W - m.width) // 2 + dx, int(H * y - m.height / 2)
    im.alpha_composite(m, (max(0, x0), max(0, y0)), (max(0, -x0), max(0, -y0)))


BLYSKI = [(H10, .07), (H11, .10)]


def klatka(im, t):
    im = im.convert("RGBA")
    for a, d in BLYSKI:
        if a <= t + 1e-6 < a + d:
            im = Image.blend(im, Image.new("RGBA", im.size, "white"), .7 * (1 - (t - a) / d * .6))
    for k, tekst, uj, t0, dl in kwestie():
        if k[0] == "b":                                                        # mają własne duże liczby (DUZE)
            continue
        kon = min(t0 + dl + .3, P[uj] + T.DL[uj])
        if t0 <= t + 1e-6 < kon - 1e-6:
            czesci = [c.split() for c in tekst.split("|")]
            dlug = np.cumsum([len(s) + 2 for c in czesci for s in c])
            akt = int(np.searchsorted(dlug / dlug[-1], min(.999, (t - t0) / dl), side="right")) if t < t0 + dl else -1
            nr, cz = akt, len(czesci) - 1
            if akt >= 0:
                for cz, c in enumerate(czesci):
                    if nr < len(c):
                        break
                    nr -= len(c)
            kl = (k, akt)
            if kl not in _pam:
                _pam[kl] = napis2(" ".join(czesci[cz]), nr, uj in GORA)
            s = (.7 + .3 * sprez((t - t0) / .16)) if t0 > 0 else 1
            krz = k == "k1"
            wklej(im, _pam[kl], s * (1.15 if krz else 1), .165 if uj in GORA else .735, int(10 * math.sin(t * 75)) if krz else 0)
    for a, b, n, y, dr in DUZE:
        if a <= t + 1e-6 < b - 1e-6:
            wklej(im, n, .5 + .5 * sprez((t - a) / .18, 3.0), y, int(dr * math.sin(t * 60) * math.exp(-4 * (t - a))))
    lo = P["wkapuscie"] + 2.75
    if t >= lo:
        wklej(im, M._L, .5 + .5 * sprez((t - lo) / .25), .165)
        if t > lo + .2:
            if "graj" not in _pam:
                _pam["graj"] = M.napis([("GRAJ ZA DARMO NA ROBLOX", BIALY, 54)])
            n = _pam["graj"]
            im.alpha_composite(n, ((W - n.width) // 2, int(H * .165) + M._L.height // 2 - 26))
    return im.convert("RGB")


# ------------------------------------------------------------------ dźwięk
def muzyka(n, od_s, dl):
    x = czytaj(MUZ + n, od_s, dl)
    x *= .12 / (np.sqrt(np.mean(x ** 2)) + 1e-9)
    return x


def dzwiek(plik):
    n = int(T.RAZEM * SR)
    fx, mw, mu = np.zeros(n), np.zeros(n), np.zeros(n)
    rng = np.random.default_rng(3)

    def daj(x, t, g=.5, dl=None, tempo=1.0, na=fx):
        if tempo != 1.0:
            x = np.interp(np.arange(0, len(x) - 1, tempo), np.arange(len(x)), x)
        if dl:
            x = x[:int(dl * SR)].copy()
            k = min(len(x), int(.12 * SR))
            x[-k:] *= np.linspace(1, 0, k)
        i = max(0, int(t * SR))
        x = x[:max(0, n - i)]
        na[i:i + len(x)] += x * g

    S = {k: wczytaj("sfx_" + k) for k in ("cios_trafiony", "galareta_plusk", "awans_poziom", "przejscie_chmury", "ryk_kolos", "unik", "cios_krytyczny", "blok_tarcza", "monety", "ogluszenie",
                                          "umiejetnosc_rzut", "troll_chrzakniecie", "kula_ognia")}

    def kowadlo(t, g=.4, ton=1.0):                                              # brzęk młota o kowadło
        x = np.arange(int(.7 * SR)) / SR
        daj(sum(a * np.sin(2 * np.pi * f * ton * x) * np.exp(-x * z) for f, a, z in ((880, .5, 7), (1390, .6, 9), (2230, .45, 12), (3170, .35, 16), (4650, .2, 24))), t, g)
        daj(bum(170, 70, .16), t, g * 1.1)

    def chrup(t, g=.6, dl=.22):                                                 # seria trzasków
        for _ in range(int(60 * dl)):
            m = int(rng.uniform(.004, .016) * SR)
            x = np.convolve(rng.normal(0, 1, m), np.ones(3) / 3, "same") * np.exp(-np.arange(m) / (m / 4))
            daj(x, t + rng.beta(1, 2.2) * dl, g * rng.uniform(.3, 1))

    def kes(t, g=.7):                                                           # kłap paszczy
        daj(bum(150, 42, .4), t, g); chrup(t, g * .7); daj(S["galareta_plusk"], t, g * .6, None, .8)

    def polyk(t, g=.5):
        daj(bum(260, 80, .13), t, g); daj(bum(150, 60, .2), t + .1, g)

    for i, c in enumerate((.45, 1.05, 1.65)):                                   # kuźnia: trzy ciosy
        daj(S["unik"], c - .16, .16, .2, 1.3); kowadlo(c, .32, 1 + .06 * i)
    daj(S["ogluszenie"], 1.66, .22, .5); daj(S["awans_poziom"], .5, .1, .5, 1.3); daj(S["awans_poziom"], 1.1, .1, .5, 1.45)
    daj(S["galareta_plusk"], P["plusy"] + 1.0, .25, None, 1.3)
    for i, c in enumerate(T.CIOSY):
        kowadlo(P["plusy"] + c, .36 + .05 * i, 1 - .08 * i); daj(S["awans_poziom"], P["plusy"] + c + .04, .2 + .05 * i, .6, 1.25 - .12 * i); daj(S["galareta_plusk"], P["plusy"] + c + .05, .3, None, 1.2 - .2 * i)
    daj(S["unik"], P["stop"], .3, .4); daj(bum(110, 50, .3), P["stop"] + .27, .5)
    daj(S["blok_tarcza"], P["nic"] + 1.15, .22, .35, 1.5); daj(S["unik"], P["nic"] + 1.35, .16, .4, .8)        # cisza, tylko młot wychodzi z ręki
    daj(S["unik"], H10 - .2, .4, .3); kowadlo(H10, .5, .7); daj(S["cios_krytyczny"], H10, .55, None, .85); daj(bum(130, 34, .8), H10, .8)
    for k in range(9):                                                          # kapustka drży
        daj(S["galareta_plusk"], H10 + .12 + .045 * k, .13, .12, 1.4 + .05 * k)
    daj(S["umiejetnosc_rzut"], P["dziesiec"] + .78, .25, .3, 1.7); daj(S["ryk_kolos"], P["dziesiec"] + 1.15, .42, .95, 1.15)
    daj(S["przejscie_chmury"], P["kowala"], .3, .5, 1.4); kes(P["kowala"] + .52, .8); polyk(P["kowala"] + 1.1)
    for k in range(5):
        daj(S["galareta_plusk"], P["kowala"] + .6 + .09 * k, .16, .1, 1.5)
    daj(bum(120, 45, .35), P["lawka"] + .26, .55); chrup(P["lawka"] + .5, .35, .08); kes(P["lawka"] + .74, .8); chrup(P["lawka"] + .76, .8, .35)
    for k in range(3):
        daj(bum(95, 42, .25), P["koty"] + .17 + .33 * k, .45)
    for k in range(9):
        x = np.convolve(rng.normal(0, 1, int(.03 * SR)), np.ones(9) / 9, "same") * np.hanning(int(.03 * SR)); daj(x, P["koty"] + .1 * k, .35)
    kes(P["koty"] + .95, .9); polyk(P["koty"] + 1.15)
    ch = P["papa"] + T.CHRUP
    daj(S["ryk_kolos"], P["papa"] + 1.5, .22, .7, .8); kes(ch, 1.0); chrup(ch, .9, .3)
    for k in (.42, .84):
        chrup(ch + k, .25, .1)
    x = np.arange(int(.05 * SR)) / SR
    daj(np.sin(2 * np.pi * 900 * x) * np.exp(-x * 90), ch + .93, .3); daj(np.sin(2 * np.pi * 760 * x) * np.exp(-x * 90), ch + 1.03, .18)                  # frytka stuka o bruk
    sz = np.convolve(rng.normal(0, 1, int(2.0 * SR)), np.ones(40) / 40, "same") * 3.2                        # wiatr w stronę paszczy
    daj(sz * (1 + .4 * np.sin(np.arange(len(sz)) / SR * 21)) * np.minimum(1, np.arange(len(sz)) / SR / .2), P["krzyk"], .22, 2.0); daj(S["przejscie_chmury"], P["krzyk"] + 1.7, .4, .5, 1.5)
    for t0 in (.1, .45, .8, 1.12, 1.42, 1.7, 1.95):
        daj(bum(62, 38, .22), P["zrozumial"] + t0, .38)
    daj(S["kula_ognia"], P["zrozumial"] + 1.85, .22, .45)
    daj(S["unik"], P["jedenascie"] + .05, .45, None, .8); kowadlo(H11, .5, .55); daj(S["cios_krytyczny"], H11, .7, None, .7); daj(bum(140, 28, 1.1), H11, 1.0)
    t = np.arange(int(1.9 * SR)) / SR                                           # cisza, potem narastający pomruk i kłap
    daj(np.sin(2 * np.pi * (34 * t + 11 * t ** 2)) * np.clip(t / 1.6, 0, 1) ** 1.3, P["rosnie"] + .3, .42)
    daj(S["ryk_kolos"], P["rosnie"] + 1.35, .5, .9, .65); kes(P["rosnie"] + 2.2, 1.0)
    for k in range(8):                                                          # wnętrze: kowal kuje dalej
        if .5 + .62 * k < 4.7:
            kowadlo(P["wkapuscie"] + .5 + .62 * k, .09, 1.1)
    daj(S["monety"], P["wkapuscie"] + 2.8, .2, .9)
    zar = np.convolve(rng.normal(0, 1, int((P["dziesiec"] + .5 - P["stop"]) * SR)), np.ones(60) / 60, "same") * .05                # cichy szum paleniska, żeby cisza nie była dziurą
    daj(kraw(zar, .2, .15), P["stop"], .55)
    for c in (.35, 1.9, 2.25, 3.0):
        chrup(P["stop"] + c, .05, .06)
    for k, tekst, uj, t0, dl in kwestie():
        daj(MOWA[k][0], t0, 1.0, na=mw)
    for k in ("a6", "a9"):
        daj(bum(70, 32, .8), P[T.KWESTIE[k][2]] + T.KWESTIE[k][3], .3)
    pios, skad = (opcja("--piosenka"), .2) if opcja("--piosenka") else (os.path.join(GLOS, "piosenka.wav"), 0.0)
    daj(kraw(rowno(czytaj(pios, skad, T.CHRUP)), .004, .006), P["papa"], 1.0, na=mw)                        # ucięta w pół słowa
    kon = czytaj(pios, *((2.05, 1.85) if opcja("--piosenka") else (1.0, 2.0)))                              # i dokończona w kapuście
    daj(kraw(rowno(kon), .006, .05), P["wkapuscie"] + 2.72, .95, na=mw)
    for plik_m, skad, a, b, g, wyg in (("muzyka_17_bazar_psotny.mp3", 2, 0, P["nic"], .6, .05), ("muzyka_14_walka_straznik.mp3", 20, P["dziesiec"] + .75, P["papa"], .75, .1),
                                       ("muzyka_13_walka.mp3", 20, P["krzyk"], P["zrozumial"], .55, .1), ("muzyka_17_bazar_psotny.mp3", 20, P["wkapuscie"] + .1, P["wkapuscie"] + 2.7, .5, .15)):
        x = muzyka(plik_m, skad, b - a)
        daj(kraw(x, .05, wyg), a, g, na=mu)
    ob = np.convolve(np.abs(mw), np.ones(int(.12 * SR)) / int(.12 * SR), "same")
    m = mw * .95 + fx * (1 - .45 * np.clip(ob / .05, 0, 1)) * .75 + mu * (1 - .6 * np.clip(ob / .05, 0, 1))
    m = np.tanh(m * 1.6)
    m *= .86 / np.abs(m).max()
    m[-int(.04 * SR):] *= np.linspace(1, 0, int(.04 * SR))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ac", "2", plik], input=m.astype(np.float32).tobytes(), check=True)


def okladka(plik):
    """Patryk z młotem przed otwartą paszczą, tytuł na dole (górę zajmują oczy kapustki)."""
    im = Image.open("%s/k%04d.png" % (KL, round((P["zrozumial"] + 2.13) * T.FPS))).convert("RGBA").resize((W, H), Image.BICUBIC)
    wklej(im, M.napis([("NIGDY POWYŻEJ", BIALY, 150)]), 1, .665)
    wklej(im, M.napis([("+9", CZERW, 360)]), 1, .8)
    im.convert("RGB").save(plik, quality=93)


def main():
    if opcja("--okladka"):
        okladka(opcja("--okladka"))
        return
    krok = int(opcja("--krok") or 1)
    w = FILM[:-4] + "_dzwiek.wav"
    dzwiek(w)
    if "--tylko-dzwiek" in A:
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(T.FPS / krok), "-i", "-", "-i", w,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(T.FPS), "-color_primaries", "bt709", "-color_trc", "bt709",
                          "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", FILM], stdin=subprocess.PIPE)

    def jedna(f):
        im = Image.open("%s/k%04d.png" % (KL, f)).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.BICUBIC)
        return klatka(im, f / T.FPS).tobytes()
    with ThreadPoolExecutor(4) as pula:                                         # po 24 klatki, żeby nie trzymać całego filmu w pamięci
        for a in range(0, T.N, 24 * krok):
            for b in pula.map(jedna, range(a, min(T.N, a + 24 * krok), krok)):
                p.stdin.write(b)
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg: błąd")
    os.remove(w)
    print("GOTOWE", FILM, os.path.getsize(FILM) // 1024, "KB")


if __name__ == "__main__":
    main()
