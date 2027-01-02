# -*- coding: utf-8 -*-
"""Montaż filmu 2 „Ostatnia kapustka”: lektor, napisy słowo po słowie, efekty, muzyka z gry.

    python -B swiat/film_patryk/montaz2.py <folder klatek> <folder lektora> <film.mp4> [--pod-tiktok] [--okladka plik.jpg] [--krok 1] [--tylko-dzwiek]

--pod-tiktok: dwa miejsca bez naszej muzyki i głosu (DZIURY) na oryginalne dźwięki, które człowiek dodaje w aplikacji (piosenek nie wgrywamy do pliku).
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import czasy2 as T
import montaz as M
from montaz import BIALY, CZERW, H, SR, W, ZIEL, ZOLTY, bum, czc, sprez, wczytaj

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MUZ = os.path.join(REPO, "assets/audio/muzyka/")
A = sys.argv[1:]
KL, GLOS, FILM = A[0], A[1], A[2]
TIKTOK = "--pod-tiktok" in A
DZIURY = {"piosenka Papa Fritasa": (T.POCZ["frita"] + .6, T.POCZ["frita"] + T.DL["frita"]), "krzyk PATRYYYK": (T.POCZ["krzyk"], T.POCZ["krzyk"] + T.DL["krzyk"])}
GORA = {"walka", "lore", "portal", "atak", "vs", "ostrzal", "cios", "uczta", "final"}
WYROZN = {"PATRYKA,": ZOLTY, "PATRYKA.": ZOLTY, "KAPUSTKA?": ZIEL, "KAPUSTKĘ.": ZIEL, "KAPUSTKI": ZIEL, "OSTATNIA.": ZIEL, "FRITAS": CZERW, "FRITAS,": CZERW, "PAPA": CZERW,
          "MIECZ": ZOLTY, "MIECZ!": ZOLTY}


MOCNE = {"a6", "a9", "a10", "a11"}                                            # pod tymi zdaniami niskie uderzenie
SAMOGLOSKI = "aąeęioóuy"


def wav(k):
    """Zwraca (mowa, długość w sekundach, czy nagrana). Bez pliku: cisza i czas na przeczytanie napisu."""
    p = os.path.join(GLOS, k + ".wav")
    if not os.path.isfile(p):
        return np.zeros(1, np.float32), .25 + .16 * sum(c in SAMOGLOSKI for c in T.KWESTIE[k][1].lower()), False
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout
    x = np.frombuffer(r, np.float32).copy()
    return np.tanh(x * .2 / np.sqrt(np.mean(x[np.abs(x) > .05 * np.abs(x).max()] ** 2))), len(x) / SR, True


MOWA = {k: wav(k) for k in T.KWESTIE}


def kwestie():
    for k, (g, tekst, uj, prz) in T.KWESTIE.items():
        yield k, g, tekst, uj, T.POCZ[uj] + prz, MOWA[k][1]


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
DUZE = [(T.POCZ["frita"] + .6, T.POCZ["frita"] + T.DL["frita"], M.napis([("PAPA FRITAS!!!", CZERW, 150)]), .15),
        (T.POCZ["zgniot"] + .46, T.POCZ["zgniot"] + T.DL["zgniot"], M.napis([("KAPUSTKA!!!", ZIEL, 140)], 780), .77)]


def wklej(im, n, s, y, dx=0):
    m = n.resize((max(1, int(n.width * s)), max(1, int(n.height * s))), Image.BICUBIC) if abs(s - 1) > .004 else n
    x0, y0 = (W - m.width) // 2 + dx, int(H * y - m.height / 2)
    im.alpha_composite(m, (max(0, x0), max(0, y0)), (max(0, -x0), max(0, -y0)))


yy, xx = np.mgrid[0:H, 0:W]
_win = Image.fromarray((255 * np.clip(1.25 - .95 * (((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .6)) ** 2), .25, 1)).astype(np.uint8))


def dawno(im):
    s = Image.merge("RGB", [im.convert("L").point(lambda v, a=a, b=b: min(255, int(v * a + b))) for a, b in ((1.06, 22), (.88, 10), (.62, 0))])
    return ImageChops.multiply(Image.blend(im, s, .55), Image.merge("RGB", [_win] * 3))


BLYSKI = [(T.POCZ["cios"] + .12, .10), (T.POCZ["cios"] + 1.0, .06), (T.POCZ["lapie"] + .36, .08), (T.POCZ["lutnia"] + .34, .05), (T.POCZ["lutnia"] + .98, .05), (T.POCZ["lore"], .07), (T.POCZ["portal"], .07)]


def klatka(im, t):
    if T.POCZ["lore"] <= t < T.POCZ["portal"] - 1e-6:
        im = dawno(im)
    im = im.convert("RGBA")
    for a, d in BLYSKI:
        if a <= t + 1e-6 < a + d:
            im = Image.blend(im, Image.new("RGBA", im.size, "white"), .75 * (1 - (t - a) / d * .6))
    for k, g, tekst, uj, t0, dl in kwestie():
        if k[0] == "d":                                                        # ma własny duży napis (DUZE)
            continue
        kon = min(t0 + dl + .25, T.POCZ[uj] + T.DL[uj] + (.3 if k == "a2" else 0)) if MOWA[k][2] else T.POCZ[uj] + T.DL[uj]
        if k == "a13":
            kon = T.RAZEM
        if t0 <= t + 1e-6 < kon - 1e-6:
            czesci = [c.split() for c in tekst.split("|")]
            dlug = np.cumsum([len(s) + 2 for c in czesci for s in c])
            akt = int(np.searchsorted(dlug / dlug[-1], min(.999, (t - t0) / dl), side="right")) if t < t0 + dl else -1
            nr, cz = akt, len(czesci) - 1                                      # część z aktualnym słowem; po ostatnim słowie zostaje ostatnia
            if akt >= 0:
                for cz, c in enumerate(czesci):
                    if nr < len(c):
                        break
                    nr -= len(c)
            kl = (k, akt)
            if kl not in _pam:
                _pam[kl] = napis2(" ".join(czesci[cz]), nr, uj in GORA)
            s = (.7 + .3 * sprez((t - t0) / .16)) if t0 > 0 else 1
            trz = int(10 * math.sin(t * 75)) if k == "k2" else 0
            wklej(im, _pam[kl], s * (1.15 if k == "k2" else 1), .165 if uj in GORA else .735, trz)
    for a, b, n, y in DUZE:
        if a <= t < b - 1e-6:
            wklej(im, n, .55 + .45 * sprez((t - a) / .2), y, int(8 * math.sin(t * 60)) if t < a + .5 else 0)
    u = t - T.POCZ["vs"]
    if .3 <= u < T.DL["vs"] - 1e-6:
        if "vs" not in _pam:
            _pam["vs"] = M.napis([("VS", CZERW, 300)])
        wklej(im, _pam["vs"], 2.2 - 1.2 * min(1, (u - .3) / .14) + .03 * math.sin(u * 30), .60)
    lo = T.POCZ["final"] + 1.75
    if t >= lo:
        s = .5 + .5 * sprez((t - lo) / .25)
        y = .715
        wklej(im, M._L, s, y)
        if t > lo + .2:
            if "graj" not in _pam:
                _pam["graj"] = M.napis([("GRAJ ZA DARMO NA ROBLOX", BIALY, 54)])
            n = _pam["graj"]
            im.alpha_composite(n, ((W - n.width) // 2, int(H * y) + M._L.height // 2 - 26))
    return im.convert("RGB")


# ------------------------------------------------------------------ dźwięk
def muzyka(n, od_s, dl):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(od_s), "-t", str(dl), "-i", MUZ + n, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout
    x = np.frombuffer(r, np.float32).copy()
    x *= .12 / (np.sqrt(np.mean(x ** 2)) + 1e-9)
    k = int(.12 * SR)
    x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    return x


def dzwiek(plik):
    n = int(T.RAZEM * SR)
    fx, mw, mu = np.zeros(n), np.zeros(n), np.zeros(n)
    rng = np.random.default_rng(3)
    P = T.POCZ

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

    S = {k: wczytaj("sfx_" + k) for k in ("cios_trafiony", "galareta_plusk", "klik_przycisk", "porazka", "awans_poziom", "przejscie_chmury", "ryk_kolos", "unik", "cios_krytyczny",
                                            "blok_tarcza", "monety", "ogluszenie", "umiejetnosc_rzut", "fanfara_zwyciestwa", "troll_chrzakniecie")}

    def szur(a, b, g=.05):
        for t in np.arange(a, b, 1 / 2.2):
            x = np.convolve(rng.normal(0, 1, int(.13 * SR)), np.ones(9) / 9, "same") * np.hanning(int(.13 * SR))
            daj(x, t, g)

    for i, fz in enumerate((.1, .45, .78)):
        for k in range(5):
            t = .9 * (k + .5 - fz)
            if 0 <= t < 2.6:
                daj(S["cios_trafiony"], t, .22 if i == 0 else .12, .45, 1 + .12 * i); daj(S["galareta_plusk"], t + .03, .2 if i == 0 else .1, None, 1 + .15 * i)
    szur(P["oprocz"], P["lore"] - .1)
    daj(bum(150, 60, .25), P["pilnuje"] + 1.6, .5); daj(S["galareta_plusk"], P["pilnuje"] + 1.6, .4, None, .8)
    daj(S["przejscie_chmury"], P["lore"] - .1, .4, 1.0)
    for i in range(12):                                                        # kapustki wpadają do ust
        t = P["lore"] + .45 + .17 * i * .95
        daj(S["umiejetnosc_rzut"], t, .16, .3, 1.5); daj(S["galareta_plusk"], t + .52, .3, .3, 1.3 + .05 * i)
    daj(S["ryk_kolos"], P["portal"] + .5, .3, 1.5, .8)
    t = np.arange(int(2.1 * SR)) / SR
    daj(np.sin(2 * np.pi * (48 * t + 9 * t ** 2)) * (t / 2.1) ** 1.5, P["portal"], .3)
    daj(bum(), P["frita"] + .6, .6)
    pios = os.path.join(GLOS, "piosenka.wav")                                  # własna piosenka na wejście Papa Fritasa; zastępuje kwestię d1
    jest = os.path.isfile(pios) and not TIKTOK
    if jest:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", pios, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout
        daj(np.frombuffer(r, np.float32).copy(), DZIURY["piosenka Papa Fritasa"][0], 1.0, 3.0)
    elif not TIKTOK:
        daj(S["ryk_kolos"], P["frita"] + .6, .25, 1.0)
    for t0 in (.1, .6, 1.1):
        daj(S["unik"], P["atak"] + t0, .35); daj(S["blok_tarcza"], P["atak"] + t0 + .38, .45, .6); daj(bum(120, 50, .35), P["atak"] + t0 + .38, .45)
    daj(S["ogluszenie"], P["kupa"] + .1, .4, 1.2); daj(bum(110, 45, .4), P["kupa"] + .18, .5)
    daj(bum(120, 40, .6), P["zgniot"] + .42, .7); daj(S["galareta_plusk"], P["zgniot"] + .42, .8, None, .7)
    for t0 in (.1, .4, .7, .97, 1.2, 1.42, 1.62):
        daj(bum(62, 38, .22), P["onie"] + t0, .35)
    daj(S["cios_trafiony"], P["vs"] + .3, .4); daj(bum(), P["vs"] + .3, .6)
    for k in range(50):                                                        # seria frytek
        x = rng.normal(0, 1, int(.05 * SR)) * np.exp(-np.arange(int(.05 * SR)) / 500)
        daj(x, P["ostrzal"] + .1 + .036 * k, .16); daj(bum(260, 120, .05), P["ostrzal"] + .1 + .036 * k, .22)
    for _, t0 in ((0, .42), (0, .82), (0, 1.22), (0, 1.62)):
        daj(S["unik"], P["ostrzal"] + t0, .3, .4, 1.3)
    daj(S["cios_trafiony"], P["lutnia"] + .34, .6); daj(bum(140, 50, .4), P["lutnia"] + .34, .6)
    daj(S["troll_chrzakniecie"], P["lutnia"] + .45, .35, .6)
    daj(S["cios_krytyczny"], P["lutnia"] + .98, .55); daj(bum(), P["lutnia"] + .98, .7)
    for k in range(3):
        daj(bum(80, 36, .4), P["lezy"] + .1 + .667 * k, .4)
    daj(S["umiejetnosc_rzut"], P["lezy"] + 1.25, .45)
    daj(S["blok_tarcza"], P["lapie"] + .36, .4, .7, 1.25); daj(S["awans_poziom"], P["lapie"] + .36, .45, .9)
    daj(S["unik"], P["cios"], .5); daj(S["cios_krytyczny"], P["cios"] + .12, .7, .85); daj(bum(), P["cios"] + 1.0, .75); daj(S["blok_tarcza"], P["cios"] + 1.0, .35, .8)
    daj(S["fanfara_zwyciestwa"], P["uczta"] + .05, .3, 2.6)
    for k in range(70):
        x = rng.normal(0, 1, int(.03 * SR)) * np.exp(-np.arange(int(.03 * SR)) / 260)
        daj(x, P["uczta"] + rng.triangular(.1, .8, 1.6), rng.uniform(.04, .12))
    daj(bum(150, 60, .25), P["final"] + 1.55, .5); daj(S["galareta_plusk"], P["final"] + 1.55, .4, None, .8); daj(S["monety"], P["final"] + 1.8, .3, 1.2)
    szur(P["final"], T.RAZEM - .1)
    for k, g, tekst, uj, t0, dl in kwestie():
        if not (TIKTOK and k in ("k2", "d1")) and not (jest and k == "d1"):                                 # tu człowiek wstawia oryginał
            daj(MOWA[k][0], t0, 1.0, na=mw)
    for k, g, tekst, uj, t0, dl in kwestie():                                  # niskie uderzenie pod mocnymi zdaniami
        if k in MOCNE:
            daj(bum(70, 32, .8), t0, .35)
    f0 = DZIURY["piosenka Papa Fritasa"][1] if TIKTOK or jest else P["frita"] + .6
    for plik_m, skad, a, b, g in (("muzyka_17_bazar_psotny.mp3", 2, 0, P["lore"], .55), ("muzyka_11_wulkan.mp3", 12, P["lore"], P["frita"], .6), ("muzyka_14_walka_straznik.mp3", 20, f0, P["zgniot"], .8),
                                  ("muzyka_13_walka.mp3", 20, P["vs"], P["cios"] + .1, .85), ("muzyka_17_bazar_psotny.mp3", 20, P["uczta"], T.RAZEM, .65)):
        daj(muzyka(plik_m, skad, b - a), a, g, na=mu)
    ob = np.convolve(np.abs(mw), np.ones(int(.12 * SR)) / int(.12 * SR), "same")
    cisza = 1 - .6 * np.clip(ob / .05, 0, 1)                                   # pod głosem muzyka i efekty ciszej
    m = mw * .95 + fx * (1 - .45 * np.clip(ob / .05, 0, 1)) * .75 + mu * cisza
    m = np.tanh(m * 1.6)
    m *= .89 / np.abs(m).max()
    m[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ac", "2", plik], input=m.astype(np.float32).tobytes(), check=True)


def main():
    krok = int(A[A.index("--krok") + 1]) if "--krok" in A else 1
    w = FILM[:-4] + "_dzwiek.wav"
    dzwiek(w)
    if "--tylko-dzwiek" in A:
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(T.FPS / krok), "-i", "-", "-i", w,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(T.FPS), "-color_primaries", "bt709", "-color_trc", "bt709",
                          "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", FILM], stdin=subprocess.PIPE)
    for f in range(0, T.N, krok):
        im = Image.open("%s/k%04d.png" % (KL, f)).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.BICUBIC)
        p.stdin.write(klatka(im, f / T.FPS).tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg: błąd")
    os.remove(w)
    if "--okladka" in A:
        t = T.POCZ["vs"] + .9
        klatka(Image.open("%s/k%04d.png" % (KL, int(t * T.FPS))).convert("RGB"), t).save(A[A.index("--okladka") + 1], quality=93)
    if TIKTOK:
        print("miejsca na dźwięki:", {k: "%.1f-%.1f s" % v for k, v in DZIURY.items()})
    print("GOTOWE", FILM, os.path.getsize(FILM) // 1024, "KB")


if __name__ == "__main__":
    main()
