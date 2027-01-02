# -*- coding: utf-8 -*-
"""Montaż odcinka 3 „Ktoś zjada nam dom”: lektor, napisy słowo po słowie, duże napisy, efekty i muzyka z gry.

    python -B swiat/film_patryk/montaz4.py <folder klatek> <folder lektora> <film.mp4> [--piosenka plik --okrzyk plik] [--krok 1] [--tylko-dzwiek] [--okladka plik.jpg]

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
import czasy4 as T
import montaz as M
from montaz import BIALY, CZERW, H, SR, W, ZIEL, ZOLTY, bum, czc, sprez, wczytaj

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MUZ = os.path.join(REPO, "assets/audio/muzyka/")
A = sys.argv[1:]
KL, GLOS, FILM = A[0], A[1], A[2]
P = T.POCZ
WYS = {"marek": .155, "winny": .14, "noc": .77, "przeprosil": .145, "wiekszy": .12}         # środek napisu w pionie; reszta ujęć .165
KONIEC = {"marek": T.GRYZ["marek"]}                                           # napis znika razem z Markiem
WYROZN = {"KAPUŚCIE.": ZIEL, "ZJADA.": CZERW, "ŚCIANA.": CZERW, "DACH.": CZERW, "MAREK.": CZERW, "NIC.": CZERW, "WINNY.": CZERW, "CHRUPIĄCY.": CZERW, "PRZEPROSIŁ.": CZERW, "PATRYKA.": CZERW}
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
# od, do, napis, środek y, siła drżenia
DUZE = [(P[u] + T.GRYZ[u] + .02, P[u] + min(T.DL[u], T.GRYZ[u] + .62), M.napis([("CHRUP", BIALY, r)]), y, 14) for u, r, y in (("sciana", 230, .76), ("dach", 260, .78), ("marek", 290, .78), ("pada", 300, .15))]
DUZE += [(P["papa"] + T.KOP + .1, P["papa"] + 2.95, M.napis([("PAPA FRITAS!", CZERW, 160)]), .15, 8),
         (P["chrupiacy"] + T.FRYTA, P["winny"], M.napis([("CHRUP", BIALY, 200)]), .165, 8),
         (P["winny"] + T.PLUSK, P["noc"], M.napis([("PLUSK!", ZOLTY, 250)]), .15, 12),
         (P["noc"] + T.CHRUPY[0], P["noc"] + T.CHRUPY[0] + .42, M.napis([("chrup", BIALY, 150)]), .78, 5),
         (P["noc"] + T.CHRUPY[1], P["krzyk"], M.napis([("chrup chrup", BIALY, 150)]), .78, 7),
         (P["polyka"] + T.KLAP, P["brzuch"], M.napis([("CHRUP", BIALY, 330)]), .47, 24)]


def wklej(im, n, s, y, dx=0):
    m = n.resize((max(1, int(n.width * s)), max(1, int(n.height * s))), Image.BICUBIC) if abs(s - 1) > .004 else n
    x0, y0 = (W - m.width) // 2 + dx, int(H * y - m.height / 2)
    im.alpha_composite(m, (max(0, x0), max(0, y0)), (max(0, -x0), max(0, -y0)))


BLYSKI = [(P["papa"] + T.KOP, .07), (P["pada"] + T.HUK, .07)]


def klatka(im, t):
    im = im.convert("RGBA")
    for a, d in BLYSKI:
        if a <= t + 1e-6 < a + d:
            im = Image.blend(im, Image.new("RGBA", im.size, "white"), .7 * (1 - (t - a) / d * .6))
    for k, tekst, uj, t0, dl in kwestie():
        kon = min(t0 + dl + .3, P[uj] + KONIEC.get(uj, T.DL[uj]))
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
            wklej(im, _pam[kl], s * (1.15 if krz else 1), WYS.get(uj, .165), int(10 * math.sin(t * 75)) if krz else 0)
    for a, b, n, y, dr in DUZE:
        if a <= t + 1e-6 < b - 1e-6:
            wklej(im, n, .5 + .5 * sprez((t - a) / .18, 3.0), y, int(dr * math.sin(t * 60) * math.exp(-4 * (t - a))))
    lo = P["brzuch"] + .35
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

    def szum(t, dl, g, k, na=fx):                                               # k: im więcej, tym ciemniejszy szum
        x = np.convolve(rng.normal(0, 1, int(dl * SR)), np.ones(k) / k, "same") * math.sqrt(k) * .2
        daj(kraw(x, min(.15, dl / 3), min(.2, dl / 3)), t, g, na=na)

    def ton(t, f, dl, g, z=0.0):
        x = np.arange(int(dl * SR)) / SR
        daj(kraw(np.sin(2 * np.pi * (f * x + z * x ** 2)), .01, .03), t, g)

    def zuj(a, b, g, f=1.5, niski=1.0):                                         # powolne żucie w rytmie animacji (zuje w film4.py)
        k = 0
        while a + k / f < b:
            chrup(a + k / f, g, .14 * niski)
            k += .5

    chrup(.02, .55, .3); zuj(.7, P["sciana"], .1); daj(S["unik"], 1.4, .2, .35)                              # Patryk żuje za dziurą, rudy się odwraca
    q = P["sciana"]
    for c in (.15, .55):
        daj(S["unik"], q + c - .12, .12, .2, 1.3); kowadlo(q + c, .26)
    kes(q + T.GRYZ["sciana"], .85); chrup(q + T.GRYZ["sciana"], .8, .3)
    q = P["dach"]
    kes(q + T.GRYZ["dach"], .95); chrup(q + T.GRYZ["dach"], .9, .35)
    for k in range(9):                                                          # kapanie na głowę
        ton(q + .8 + .055 * k, 900 + 130 * (k * 7 % 5), .03, .12, 9000)
    q = P["marek"]
    szum(q + .05, .8, .22, 30); ton(q + .15, 92, .6, .14, -25)                  # chrapie
    kes(q + T.GRYZ["marek"], 1.05); chrup(q + T.GRYZ["marek"], 1.0, .4)
    ton(q + T.GRYZ["marek"] + .1, 900, .7, .07, -330); daj(bum(300, 120, .1), q + 1.78, .25)                # szlafmyca opada
    q = P["zebranie"]
    for k in range(7):                                                          # pomruk tłumu, potem cisza i samo żucie
        daj(S["troll_chrzakniecie"], q + .04 + .15 * k, .09, .3, .8 + .13 * (k * 3 % 5))
    zuj(q + 1.05, P["papa"], .3)
    q = P["papa"]
    daj(bum(140, 40, .5), q + T.KOP, .9); daj(S["cios_krytyczny"], q + T.KOP, .4, None, .9); chrup(q + T.KOP, .5, .2); daj(S["przejscie_chmury"], q + T.KOP + .15, .3, .5, 1.4)
    q = P["chrupiacy"]
    x = np.arange(int(.32 * SR)) / SR                                           # zdarta płyta, potem cisza
    daj(np.convolve(rng.normal(0, 1, len(x)), np.ones(4) / 4, "same") * np.abs(np.sin(2 * np.pi * (9 * x - 10 * x ** 2))) * np.exp(-x * 5), q - .03, .55)
    for k, c in enumerate((.95, 1.6, 2.2)):
        ton(q + c, 700 + 90 * k, .04, .1, 6000)                                 # pot kapie
    for c in (.55, .7, .85, 1.0):
        daj(S["unik"], q + c, .1, .22, 1.5)
    chrup(q + T.FRYTA, .9, .16); chrup(q + T.FRYTA + .28, .35, .1)
    q = P["winny"]
    szum(q, T.PLUSK, .12, 3); ton(q + .82, 240, .28, .1, 220); ton(q + 1.0, 1000, .38, .12, -900)              # olej, skrzypi deska, leci w dół
    daj(S["galareta_plusk"], q + T.PLUSK, .9, None, .8); daj(bum(180, 50, .4), q + T.PLUSK, .7); szum(q + T.PLUSK, .7, .5, 2); chrup(q + T.PLUSK + .1, .35, .5)
    q = P["noc"]
    for k in range(5):                                                          # świerszcze
        x = np.arange(int(.3 * SR)) / SR
        daj(np.sin(2 * np.pi * 4300 * x) * (np.sin(2 * np.pi * 26 * x) > 0) * np.hanning(len(x)), q + .05 + .55 * k, .035)
    for c in (.25, .6, .95, 1.25):
        chrup(q + c, .16, .09)
    for c in (T.CHRUPY[0], T.CHRUPY[1], T.CHRUPY[1] + .22):
        chrup(q + c, 1.0, .2); daj(bum(120, 60, .15), q + c, .35)
    daj(bum(90, 50, .2), P["krzyk"] - .05, .4)
    q = P["przeprosil"]
    zuj(q + .05, q + T.GULP - .3, .3); polyk(q + T.GULP, .75); daj(S["kula_ognia"], q + 2.0, .3, .6)
    q = P["pada"]
    kes(q + T.GRYZ["pada"], .9); chrup(q + T.GRYZ["pada"], 1.0, .35); ton(q + .72, 130, .42, .22, 90)
    daj(bum(120, 28, 1.0), q + T.HUK, 1.0); daj(S["cios_krytyczny"], q + T.HUK, .4, None, .6); daj(S["ryk_kolos"], q + 1.3, .25, .65, .6)
    q = P["wiekszy"]
    t = np.arange(int(3.7 * SR)) / SR                                           # pomruk olbrzyma aż do kłapnięcia
    daj(np.sin(2 * np.pi * (38 * t + 3 * t ** 2)) * np.clip(t / 3, .25, 1), q, .3)
    for k in range(6):                                                          # olbrzym żuje
        daj(bum(95, 45, .25), q + .05 + k / 2.2, .3); chrup(q + .05 + k / 2.2, .2, .25)
    q = P["polyka"]
    daj(S["ryk_kolos"], q, .55, .8, .7); kes(q + T.KLAP, 1.1); chrup(q + T.KLAP, 1.0, .35)
    q = P["brzuch"]
    polyk(q + .15, .5); daj(S["monety"], q + .4, .16, .9); szum(q, T.DL["brzuch"], .05, 60)
    t = np.arange(int(1.3 * SR)) / SR
    daj(np.sin(2 * np.pi * (34 * t + 12 * t ** 2)) * np.hanning(len(t)) ** .5, q + 1.9, .5); chrup(q + 3.3, .7, .25); daj(bum(110, 40, .28), q + 3.3, .6)      # wschodzi jeszcze większy i też gryzie
    szum(0, T.RAZEM, .012, 60)                                                  # cichy szum, żeby cisza nie była dziurą
    for k, tekst, uj, t0, dl in kwestie():
        daj(MOWA[k][0], t0, 1.0, na=mw)
    oryg = bool(opcja("--piosenka"))
    pios, skad = (opcja("--piosenka"), .2) if oryg else (os.path.join(GLOS, "piosenka.wav"), 0.0)
    a = T.KOP + .05
    daj(kraw(rowno(czytaj(pios, skad, T.STOP_PIOSENKI - a)), .004, .006), P["papa"] + a, 1.0, na=mw)          # ucięta w pół słowa
    kon = czytaj(pios, *((skad + T.STOP_PIOSENKI - a, 2.9) if oryg else (0.0, 2.9)))                          # i dokończona w brzuchu: głucho, jak zza ściany
    F_ = np.fft.rfft(kon)
    f = np.fft.rfftfreq(len(kon), 1 / SR)
    kon = np.fft.irfft(F_ / (1 + (f / 800) ** 4) ** .5, len(kon)).astype(np.float32)
    daj(kraw(rowno(kon), .03, .05), P["brzuch"] + .35, .85, na=mw)
    for plik_m, skad, a, b, g, wyg in (("muzyka_17_bazar_psotny.mp3", 2, 0, P["marek"] + T.GRYZ["marek"], .6, .05), ("muzyka_14_walka_straznik.mp3", 20, P["winny"], P["winny"] + T.PLUSK, .5, .08),
                                       ("muzyka_14_walka_straznik.mp3", 24, P["pada"] + T.HUK, P["polyka"] + T.KLAP, .6, .05)):
        x = muzyka(plik_m, skad, b - a)
        daj(kraw(x, .05, wyg), a, g, na=mu)
    ob = np.convolve(np.abs(mw), np.ones(int(.12 * SR)) / int(.12 * SR), "same")
    m = mw * .95 + fx * (1 - .45 * np.clip(ob / .05, 0, 1)) * .75 + mu * (1 - .6 * np.clip(ob / .05, 0, 1))
    m = np.tanh(m * 1.6)
    m *= .86 / np.abs(m).max()
    m[-int(.04 * SR):] *= np.linspace(1, 0, int(.04 * SR))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ac", "2", plik], input=m.astype(np.float32).tobytes(), check=True)


def okladka(plik):
    """Przyłapany Patryk z pełną gębą, obok wrzeszczący kot z lampą, tytuł na nocnym niebie."""
    im = Image.open("%s/k%04d.png" % (KL, round((P["krzyk"] + .8) * T.FPS))).convert("RGBA").resize((W, H), Image.BICUBIC)
    ImageDraw.Draw(im).ellipse((115, 315, 305, 510), fill=im.getpixel((540, 250)))                         # księżyc wystawałby między wierszami tytułu
    wklej(im, M.napis([("KTOŚ ZJADA", BIALY, 150), ("NAM DOM", CZERW, 195)]), 1, .255)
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
