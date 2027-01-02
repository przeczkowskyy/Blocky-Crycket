# -*- coding: utf-8 -*-
"""Montaż serii „Marek ginie codziennie”, odcinek 1 „Marek przeżył”: głosy, napisy słowo po słowie, licznik, efekty i muzyka z gry.

    python -B swiat/film_patryk/montaz_m1.py <folder klatek> <folder głosów> <film.mp4> [--krok 1] [--tylko-dzwiek] [--okladka plik.jpg]
"""
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import czasy_m1 as T
import montaz as M
from montaz import BIALY, CZERW, H, SR, W, ZIEL, ZOLTY, bum, czc, sprez, wczytaj

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MUZ = os.path.join(REPO, "assets/audio/muzyka/")
A = sys.argv[1:]
KL, GLOS, FILM = A[0], A[1], A[2]
P = T.POCZ
WYS = {"lozko": .775, "okno": .775, "polnoc": .135, "cisza": .775, "dwoch": .775, "tlum": .135}          # środek napisu w pionie; reszta ujęć .165
BOK = {"m1": -210, "m3": 210}                                                 # kwestie Marków stoją pod tym, który mówi
KONIEC = {"macha": T.KIJ + .75, "tlum": T.CHRUP}
WYROZN = {"GINIE": CZERW, "GALARETĘ.": ZIEL, "KOWALA.": CZERW, "JAJKO.": ZOLTY, "NIC.": BIALY, "PRZEŻYŁEM!": ZIEL, "RADOŚCI.": CZERW, "MAREEEEEK!": CZERW}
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
# od, do, napis, środek y, siła drżenia
DUZE = [(P[u] + c + .12, P[u] + T.DL[u], M.napis([("ZGINĄŁ: %d" % n, CZERW, 120)]), .8, 10) for u, c, n in (("galareta", T.CHLUP, 215), ("kowadlo", T.LUP, 216), ("jajko", T.PLASK, 217))]
DUZE += [(P["macha"] + T.KIJ, P["macha"] + T.KIJ + .48, M.napis([("ŁUP!", BIALY, 240)]), .82, 16),
         (P["tlum"] + T.CHRUP, P["cisza"], M.napis([("CHRUP", BIALY, 280)]), .135, 18)]


def wklej(im, n, s, y, dx=0):
    m = n.resize((max(1, int(n.width * s)), max(1, int(n.height * s))), Image.BICUBIC) if abs(s - 1) > .004 else n
    x0, y0 = (W - m.width) // 2 + dx, int(H * y - m.height / 2)
    im.alpha_composite(m, (max(0, x0), max(0, y0)), (max(0, -x0), max(0, -y0)))


BLYSKI = [(P["macha"] + T.KIJ, .07), (P["tlum"] + T.CHRUP, .07)]


def klatka(im, t):
    im = im.convert("RGBA")
    for a, d in BLYSKI:
        if a <= t + 1e-6 < a + d:
            im = Image.blend(im, Image.new("RGBA", im.size, "white"), .7 * (1 - (t - a) / d * .6))
    for k, tekst, uj, t0, dl in kwestie():
        kon = min(t0 + dl + (.3 if k not in BOK else .12), P[uj] + KONIEC.get(uj, T.DL[uj]))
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
                _pam[kl] = napis2(" ".join(czesci[cz]), nr, True)
            s = (.7 + .3 * sprez((t - t0) / .16)) if t0 > 0 else 1
            krz = k == "k1"
            wklej(im, _pam[kl], s * (1.15 if krz else .8 if k in BOK else 1), WYS.get(uj, .165), int(10 * math.sin(t * 75)) if krz else BOK.get(k, 0))
    for a, b, n, y, dr in DUZE:
        if a <= t + 1e-6 < b - 1e-6:
            wklej(im, n, .5 + .5 * sprez((t - a) / .18, 3.0), y, int(dr * math.sin(t * 60) * math.exp(-4 * (t - a))))
    lo = P["dwoch"] + 2.7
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
    ILE = int(T.RAZEM * SR)
    fx, mw, mu = np.zeros(ILE), np.zeros(ILE), np.zeros(ILE)
    rng = np.random.default_rng(3)

    def daj(x, t, g=.5, dl=None, tempo=1.0, na=fx):
        if tempo != 1.0:
            x = np.interp(np.arange(0, len(x) - 1, tempo), np.arange(len(x)), x)
        if dl:
            x = x[:int(dl * SR)].copy()
            k = min(len(x), int(.12 * SR))
            x[-k:] *= np.linspace(1, 0, k)
        i = max(0, int(t * SR))
        x = x[:max(0, ILE - i)]
        na[i:i + len(x)] += x * g

    S = {k: wczytaj("sfx_" + k) for k in ("cios_trafiony", "galareta_plusk", "awans_poziom", "przejscie_chmury", "ryk_kolos", "unik", "cios_krytyczny", "monety", "troll_chrzakniecie")}

    def kowadlo(t, g=.4, ton=1.0):                                              # brzęk młota o kowadło
        x = np.arange(int(.7 * SR)) / SR
        daj(sum(a * np.sin(2 * np.pi * f * ton * x) * np.exp(-x * z) for f, a, z in ((880, .5, 7), (1390, .6, 9), (2230, .45, 12), (3170, .35, 16), (4650, .2, 24))), t, g)
        daj(bum(170, 70, .16), t, g * 1.1)

    def chrup(t, g=.6, dl=.22):                                                 # seria trzasków
        for _ in range(int(60 * dl)):
            m = int(rng.uniform(.004, .016) * SR)
            x = np.convolve(rng.normal(0, 1, m), np.ones(3) / 3, "same") * np.exp(-np.arange(m) / (m / 4))
            daj(x, t + rng.beta(1, 2.2) * dl, g * rng.uniform(.3, 1))

    def polyk(t, g=.5):
        daj(bum(260, 80, .13), t, g); daj(bum(150, 60, .2), t + .1, g)

    def szum(t, dl, g, k, na=fx):                                               # k: im więcej, tym ciemniejszy szum
        x = np.convolve(rng.normal(0, 1, int(dl * SR)), np.ones(k) / k, "same") * math.sqrt(k) * .2
        daj(kraw(x, min(.15, dl / 3), min(.2, dl / 3)), t, g, na=na)

    def ton(t, f, dl, g, z=0.0):
        x = np.arange(int(dl * SR)) / SR
        daj(kraw(np.sin(2 * np.pi * (f * x + z * x ** 2)), .01, .03), t, g)

    def pyk(t, g=.5):                                                           # Marek wraca do łóżka
        ton(t, 300, .09, g, 4200); daj(bum(500, 240, .06), t, g); ton(t + .08, 1400, .35, g * .12, 500); ton(t + .12, 2100, .3, g * .08, 300)

    def dzyn(t, g=.3, f=1568):                                                  # licznik śmierci
        x = np.arange(int(.5 * SR)) / SR
        daj(np.sin(2 * np.pi * f * x) * np.exp(-9 * x) + .5 * np.sin(2 * np.pi * 2.76 * f * x) * np.exp(-16 * x), t, g); chrup(t - .03, g, .03)

    def tuba(t, polton, dl, g=.4):                                              # smutna tuba: marsz żałobny (Chopin, domena publiczna)
        f0 = 116.54 * 2 ** (polton / 12)
        x = np.arange(int(dl * SR)) / SR
        f = 2 * np.pi * np.cumsum(f0 * (1 - .03 * np.exp(-x * 30) + .004 * np.sin(2 * np.pi * 5.5 * x))) / SR
        y = sum(np.sin(k * f) / k ** 1.25 * (1.3 if k in (2, 3) else 1) for k in range(1, 9))
        daj(kraw(y * (.75 + .25 * np.exp(-4 * x)), .02, min(.08, dl / 3)), t, g * .5)

    def dzwon(t, f=196.0, g=.5, dl=2.2):
        x = np.arange(int(dl * SR)) / SR
        daj(sum(a * np.sin(2 * np.pi * f * k * x) * np.exp(-x * z) for k, a, z in ((.5, .5, 1.2), (1, 1, 1.6), (1.19, .6, 2), (1.5, .4, 2.6), (2, .6, 3), (2.76, .3, 4.5), (4.1, .2, 7))), t, g * .5)

    def swierszcze(a, b, g=.035):
        for k in range(int((b - a) / .55)):
            x = np.arange(int(.3 * SR)) / SR
            daj(np.sin(2 * np.pi * 4300 * x) * (np.sin(2 * np.pi * 26 * x) > 0) * np.hanning(len(x)), a + .55 * k, g)

    q = P["macha"]
    daj(S["ryk_kolos"], q, .2, .9, 1.25); daj(S["unik"], q + T.KIJ - .2, .4, .25, .7)
    daj(bum(120, 28, .9), q + T.KIJ, 1.1); daj(S["cios_krytyczny"], q + T.KIJ, .55, None, .8); chrup(q + T.KIJ, .7, .35)
    for k in range(4):                                                          # łapa macha z dziury
        daj(S["unik"], q + T.KIJ + .6 + .14 * k, .08, .12, 1.8)
    q = P["lozko"]
    pyk(q + T.PYK, .75); dzyn(q + T.LICZ, .42)
    q = P["galareta"]
    daj(S["galareta_plusk"], q + .1, .35, .3, 1.4); ton(q + .12, 260, .45, .12, 420)
    daj(S["galareta_plusk"], q + T.CHLUP, 1.0, None, .75); daj(bum(150, 42, .4), q + T.CHLUP, .8); polyk(q + T.CHLUP + .12, .7); dzyn(q + T.CHLUP + .14, .3)
    q = P["kowadlo"]
    daj(S["unik"], q + T.LUP - .22, .35, .22, .8); kowadlo(q + T.LUP, .8, .85); daj(bum(130, 35, .5), q + T.LUP, .9); daj(S["galareta_plusk"], q + T.LUP + .02, .5, .3, 1.3); dzyn(q + T.LUP + .14, .3)
    q = P["jajko"]
    x = np.arange(int((T.PLASK + .5) * SR)) / SR                                # dudnienie toczącego się jajka
    daj(kraw(np.convolve(rng.normal(0, 1, len(x)), np.ones(160) / 160, "same") * 12 * (.6 + .4 * np.sin(2 * np.pi * 9 * x)) * np.clip(x / T.PLASK, .15, 1), .05, .3) * .25, q, .9)
    for k in range(7):
        daj(bum(200, 90, .06), q + .05 + .11 * k, .25)
    chrup(q + T.PLASK - .02, .8, .18); daj(S["galareta_plusk"], q + T.PLASK, .6, None, 1.1); daj(bum(110, 35, .5), q + T.PLASK, .9); dzyn(q + T.PLASK + .14, .3)
    for c, nuta in (("galareta", 0), ("kowadlo", 1), ("jajko", 3)):                # jedna żałobna nuta na każdą śmierć
        tuba(P[c] + {"galareta": T.CHLUP, "kowadlo": T.LUP, "jajko": T.PLASK}[c] + .3, nuta, .42, .36)
    q = P["niezginal"]
    swierszcze(q + .3, q + 2.5, .05)
    for c in (1.0, 1.45, 1.95):                                                 # Marek rozgląda się w ciszy
        ton(q + c, 500, .1, .05, 900)
    q = P["poludnie"]
    a, b = T.PUDLA
    daj(S["unik"], q + a - .2, .45, .25, .7); daj(bum(120, 28, .8), q + a, 1.0); daj(S["cios_trafiony"], q + a, .5, None, .8); chrup(q + a, .6, .25)
    ton(q + b - .45, 1500, .43, .14, -1300); kowadlo(q + b, .75, .7); daj(bum(110, 28, .8), q + b, 1.0)
    dzwon(q + 1.3, 330, .22, 1.6)
    q = P["okno"]
    swierszcze(q, q + 2.6, .035)
    for k, c in enumerate((.15, .4, .65, .8, .9, 1.1)):                         # wyrastają głowy
        daj(bum(220 - 18 * k, 120, .07), q + c, .4)
    ton(q + 1.47, 300, .12, .07, 900); daj(S["unik"], q + 2.12, .3, .25, 1.2); ton(q + 2.47, 700, .07, .08, 1500)
    q = P["polnoc"]
    swierszcze(q, q + 1.1, .03)
    for k in range(4):                                                          # tykanie
        daj(bum(900, 500, .03), q + .1 + .28 * k, .35)
    dzwon(q + T.GONG, 196, .8, 2.4); daj(S["awans_poziom"], q + T.GONG + .12, .35); daj(S["przejscie_chmury"], q + T.GONG + .05, .3, .5, 1.5)
    q = P["tlum"]
    for k in range(24):                                                         # tupot
        daj(bum(150 + 40 * (k % 3), 70, .05), q + .05 + .053 * k, .06 + .008 * k)
    daj(bum(130, 30, .9), q + T.CHRUP, 1.1); chrup(q + T.CHRUP, 1.1, .4); daj(S["cios_krytyczny"], q + T.CHRUP, .4, None, .8); ton(q + T.CHRUP + .5, 620, .3, .12, -900)
    q, e = P["cisza"] + .05, .3
    t_ = 0
    for nuta, dl in ((0, 1), (0, .75), (0, .25), (0, 1), (3, .75), (2, .25), (2, .75), (0, .25), (0, .75), (-1, .25), (0, 1.6)):
        tuba(q + t_ * e, nuta, dl * e * .94 + .02, .5)
        t_ += dl
    q = P["dwoch"]
    pyk(q + T.PYKI[0], .75); dzyn(q + .6, .35); pyk(q + T.PYKI[1], .8); ton(q + T.PYKI[1] + .1, 1900, .3, .06, 400)
    daj(S["monety"], q + 2.75, .16, .9); pyk(q + T.PYKI[2], .9); chrup(q + T.PYKI[2], .3, .1)
    ton(q + T.PYKI[2] + .2, 220, .3, .14, 260)
    szum(0, T.RAZEM, .012, 60)                                                  # cichy szum, żeby cisza nie była dziurą
    for k, tekst, uj, t0, dl in kwestie():
        daj(MOWA[k][0], t0, 1.35 if k == "k1" else 1.0, na=mw)
    for plik_m, skad, a, b, g, wyg in (("muzyka_17_bazar_psotny.mp3", 2, 0, P["niezginal"] - .05, .62, .03), ("muzyka_17_bazar_psotny.mp3", 20, P["polnoc"] + T.GONG + .1, P["tlum"] + T.CHRUP, .75, .02),
                                       ("muzyka_17_bazar_psotny.mp3", 2, P["dwoch"] + T.PYKI[1] + .1, T.RAZEM, .55, .08)):
        x = muzyka(plik_m, skad, b - a)
        daj(kraw(x, .05, wyg), a, g, na=mu)
    ob = np.convolve(np.abs(mw), np.ones(int(.12 * SR)) / int(.12 * SR), "same")
    if "--pomiar" in A:                                                         # o ile dB głos jest nad resztą
        tlo = fx * (1 - .64 * np.clip(ob / .05, 0, 1)) * .75 + mu * (1 - .74 * np.clip(ob / .05, 0, 1))
        for k, tekst, uj, t0, dl in kwestie():
            a, b = int(t0 * SR), int((t0 + dl) * SR)
            print(k, round(20 * math.log10(np.sqrt(np.mean((mw[a:b] * .95) ** 2)) / (np.sqrt(np.mean(tlo[a:b] ** 2)) + 1e-9)), 1), "dB", end=" | ")
        print()
    m = mw * .95 + fx * (1 - .64 * np.clip(ob / .05, 0, 1)) * .75 + mu * (1 - .74 * np.clip(ob / .05, 0, 1))
    m = np.tanh(m * 1.6)
    m *= .86 / np.abs(m).max()
    m[-int(.04 * SR):] *= np.linspace(1, 0, int(.04 * SR))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ac", "2", plik], input=m.astype(np.float32).tobytes(), check=True)


def okladka(plik):
    """Z bruku wystaje machająca łapa, nad nią zadowolony troll. Tytuł serii na niebie."""
    im = Image.open("%s/okladka.png" % KL).convert("RGBA").resize((W, H), Image.BICUBIC)
    wklej(im, M.napis([("MAREK GINIE", BIALY, 150), ("CODZIENNIE", CZERW, 170)]), 1, .245)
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
