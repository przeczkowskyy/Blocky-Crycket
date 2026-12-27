#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Krótki film „3 wolves vs my grandma…”: żart z gotowych ujęć odcinka 4, bez lektora i bez renderu. Jedno pytanie na ekranie, wynik na końcu.

    python -B swiat/serial_film/krotki5.py dzwiek [--bez-muzyki]          # -> <marketing>/muzyka/k5/sciezka_muzyka.wav albo sciezka.wav
    python -B swiat/serial_film/krotki5.py obraz <wyjscie.mp4> [--procesy 3]
    python -B swiat/serial_film/krotki5.py klatka <s> <plik.jpg> [<s> <plik.jpg> …]
Klatki: <marketing>/ujecia/s1e4/klatki. Efekty i głosy: te same pliki co w odcinku 4 (dzwiek4.py).
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, TU)
ARG = sys.argv[1:]
M = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing")
KLATKI = os.path.join(M, "ujecia", "s1e4", "klatki")
sys.argv = [sys.argv[0], KLATKI]                          # montaz1 i montaz4 czytają katalog klatek z wiersza poleceń
from czasy4 import LEKTOR, T  # noqa: E402

KL = 24
# kawałki odcinka 4 (numery klatek całego odcinka, koniec wyłączny); cięcia walki leżą na uderzeniach muzyki
KAWALKI = [(0, 81), (537, 604), (623, 690), (690, 776), (792, 875), (777, 791)]
POCZ, _s = [], 0
for _a, _b in KAWALKI:
    POCZ.append(_s)
    _s += _b - _a
KLATEK = _s
CZAS = KLATEK / KL


def n(i, stary):
    """Sekunda odcinka 4 w kawałku i -> sekunda tego filmu."""
    return stary - (KAWALKI[i][0] - POCZ[i]) / KL


STOP, FIN = T["stop"], n(2, T["final"])
SKOK, PETLA = [n(1, q) for q in T["skok"][1:]], [n(1, q) for q in T["petla"][1:]]
KURZ, PLUS, SKOMLE, KICHA = (n(3, T[q]) for q in ("kurz", "plus99", "skomle", "kicha"))
PYTA, MOWI = n(4, LEKTOR["c01c"]), n(4, LEKTOR["babcia6a_2"])
REAKCJA = POCZ[5] / KL
TYTUL = "3 wolves vs my grandma..."


# ------------------------------------------------------------------ dźwięk
def plan(muzyka):
    E1, E2, E3, E4, G4 = "efekty/s1e1/", "efekty/s1e2/", "efekty/s1e3/", "efekty/s1e4/", "lektor/s1e4/"
    s, pod = [], dict(sciszaj_pod="lektor")

    def d(plik, start, gl=0.0, grupa="efekty", **k):
        if grupa != "muzyka" or muzyka:
            s.append(dict(plik=plik, grupa=grupa, start=start, glosnosc_db=gl, **k))
    druty, sub, noc = "muzyka/s1e4/druty.mp3", E1 + "sub.wav", E2 + "p_noc.wav"
    # paszcza w zwolnionym tempie, wszystko staje na drucie; w ciszy wyskakuje „GRANDMA LV. 99”
    d(E4 + "warkot.mp3", 0.0, 0, od=0.15, czas=STOP, ton=-5, wejscie=0.01, wyjscie=0.03)
    d(E4 + "p_wark2.wav", 1.34, -4, czas=STOP - 1.34, wejscie=0.05, wyjscie=0.03)             # warkot trwa aż do drutu
    d(druty, 0.0, -4, "muzyka", bpm=150, uderzenie=32, czas=STOP - 0.02, wejscie=0.01, wyjscie=0.02)
    d(E3 + "szing.mp3", STOP, 4, wyrownaj="szczyt", przed=0.02, czas=1.5, wyjscie=1.0)
    d(sub, STOP, -8, wyrownaj="szczyt", przed=0.03, czas=0.9, wyjscie=0.6)
    d("efekty/zap1/wiatr.mp3", STOP, 0, czas=POCZ[1] / KL - STOP, wejscie=0.2, wyjscie=0.1)
    d("efekty/zap2/gra_awans.wav", STOP + 0.30, -11, czas=1.0, wyjscie=0.5)
    # walka: ostatni akord (28. uderzenie utworu) zaciska włóczkę
    d(druty, FIN - 13 * 0.4, -1, "muzyka", bpm=150, uderzenie=15, czas=13 * 0.4 + 0.32, wejscie=0.004, wyjscie=0.22)
    d(E4 + "p_maszyna.wav", POCZ[1] / KL, -8, czas=SKOK[0] - POCZ[1] / KL, wejscie=0.01, wyjscie=0.01)
    d(E4 + "p_maszyna.wav", PETLA[0], -4, czas=FIN - PETLA[0] - 0.1, wejscie=0.004, wyjscie=0.01)
    for i, q in enumerate(SKOK):
        d(E4 + "skok.mp3", q, 0, od=0.12, czas=0.75, ton=(1, -4)[i], wejscie=0.02, wyjscie=0.2)
    for i, q in enumerate(PETLA):
        d(E4 + "p_zip.wav", q - 0.14, 3, czas=0.42, ton=(2, 4)[i], wyjscie=0.1)
        d(E4 + "p_scieg.wav", q, 0, wyrownaj="szczyt", przed=0.01)
        d(sub, q, -10, wyrownaj="szczyt", przed=0.02, czas=0.5, wyjscie=0.3)
    d(E4 + "p_skomlenie.wav", PETLA[1] + 0.16, -7, ton=4, wejscie=0.01)
    d(E4 + "zaciska.mp3", FIN, 4, wyrownaj="szczyt", przed=1.9, czas=0.5, wejscie=0.5, wyjscie=0.25)
    d(sub, FIN, -3, wyrownaj="szczyt", przed=0.03, czas=1.1, wyjscie=0.7)
    # sweter; w ciszy pada puenta
    d(E3 + "pranie.mp3", KURZ, 4, czas=0.7, wyjscie=0.4, wyrownaj="atak", ton=-4)
    d(noc, POCZ[3] / KL + 0.1, -13, od=3.0, czas=CZAS - POCZ[3] / KL - 0.15, wejscie=0.5, wyjscie=0.1, o_db=2, **pod)
    d(E4 + "p_plus99.wav", PLUS, -4, czas=2.2, wyjscie=0.8)
    d(E4 + "p_skomlenie.wav", SKOMLE, -3, wejscie=0.02)
    d(E4 + "p_kich.wav", KICHA, 1, "glosy", wyrownaj="atak")
    d(G4 + "c01c.wav", PYTA, 0, "lektor", wyrownaj="atak")
    d(G4 + "babcia6a_2.wav", MOWI, -0.5, "lektor", wyrownaj="atak")
    d(E4 + "p_skomlenie.wav", REAKCJA + 0.20, -2, ton=3, wejscie=0.02)
    return dict(czas=CZAS, glosnosc_lufs=-14, ciecia=[p / KL for p in POCZ], siatka=dict(od=FIN - 13 * 0.4, do=FIN, krok=0.4, grupa="muzyka"), sciezki=s)


def dzwiek():
    muz = "--bez-muzyki" not in ARG
    nazwa = "sciezka_muzyka" if muz else "sciezka"
    p = os.path.join(M, "scenariusze", "k5_%s.json" % nazwa)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan(muz), f, ensure_ascii=False, indent=1)
    os.makedirs(os.path.join(M, "muzyka", "k5"), exist_ok=True)
    return subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), p, "--wyjscie", "muzyka/k5/%s.wav" % nazwa,
                           "--stemy", "--wykres", os.path.join(M, "muzyka", "k5", nazwa + ".png")]).returncode


# ------------------------------------------------------------------ obraz
_pam = {}


def tytul():
    """Zwykły biały tytuł jak w pozostałych krótkich filmach (reklama_gra/klip_beben.py), stoi przez cały film."""
    if "t" not in _pam:
        from PIL import Image, ImageDraw, ImageFont
        f = ImageFont.truetype(os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", "segoeuib.ttf"), 72)
        im = Image.new("RGBA", (int(f.getlength(TYTUL)) + 60, 122), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((30, 61), TYTUL, font=f, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255), anchor="lm")
        _pam["t"] = im
    return _pam["t"]


def napisy():
    if "n" not in _pam:
        import montaz4 as m4
        sl = json.load(open(os.path.join(M, "scenariusze", "s1e4_slowa.json"), encoding="utf-8"))
        c, b = sl["c01c"], sl["babcia6a_2"]
        _pam["n"] = [
            (PYTA + c[0][1], PYTA + c[1][1], "\u201cYOU\u2026", m4.BIALY, 1.1, 1420, "napis"),
            (PYTA + c[1][1], PYTA + c[2][2] + 0.32, "KNITTED THEM.\u201d", m4.BIALY, 1.1, 1420, "napis"),
            (MOWI + b[0][1], REAKCJA, "\u201cTHEY LOOKED COLD.\u201d", m4.BABCI, 1.1, 1420, "napis"),
            (PLUS, PLUS + 1.05, "+99 COZY", m4.ZOLTY, 1.45, 1240, "liczba"),
            (KICHA, min(KICHA + 0.62, POCZ[4] / KL), "ACHOO!", m4.BIALY, 1.35, 1300, "huk"),
        ]
    return _pam["n"]


def klatka(f):
    import cv2
    import numpy as np
    from PIL import Image

    import montaz1 as m
    import montaz4 as m4
    t = f / KL
    i = max(j for j, p in enumerate(POCZ) if f >= p)
    st = f - POCZ[i] + KAWALKI[i][0]
    uj, lk = m4.ujecie(st)
    im = cv2.imread(os.path.join(KLATKI, "u%02d" % uj, "%04d.png" % lk))
    if im is None:
        raise SystemExit("brak klatki %d (ujęcie %s, %s)" % (st, uj, lk))
    im = m.gradacja(cv2.cvtColor(im, cv2.COLOR_BGR2RGB), uj, st)
    q = st / KL - T["final"]
    if 0 <= q < 0.13:                                                                      # błysk, gdy włóczka się zaciska
        im = np.clip(im.astype(np.float32) + 120 * (1 - q / 0.13), 0, 255).astype(np.uint8)
    k = Image.fromarray(im).convert("RGBA")
    ti = tytul()
    k.alpha_composite(ti, (540 - ti.size[0] // 2, 176 - ti.size[1] // 2))
    for od, do, gora, dol, kol in ((-1.0, 1.55, "THORN WOLF", "LV. 8", m4.CZERW), (STOP + 0.30, POCZ[1] / KL, "GRANDMA", "LV. 99", m4.ZOLTY)):
        if od <= t < do:                                                                   # obie tabliczki w tym samym miejscu: porównanie samo się czyta
            m4.tabliczka(k, t, gora, dol, kol, 540, 1400, {0: 0.80, 1: 1.12, 2: 1.05}.get(int(round((t - od) * KL)), 1.0), 0.97)
    for od, do, txt, kol, r, y, typ in napisy():
        if not od <= t < do:
            continue
        u, sk, ob, a, cx = (t - od) * KL, 1.0, 0.0, 1.0, 540
        if typ == "napis":
            sk = {0: 0.82, 1: 1.07, 2: 1.03}.get(int(u), 1.0)
        elif typ == "liczba":
            w = (t - od) / (do - od)
            sk, a, y = {0: 0.6, 1: 1.25, 2: 1.1}.get(int(u), 1.0), min(1, (1 - w) / 0.3), y - 120 * (1 - (1 - w) ** 2)
        else:
            e = math.exp(-(t - od) / 0.10)
            sk, ob, a = 1 + 0.45 * e, -5, min(1.0, (do - t) / 0.12)
            cx, y = cx + 16 * e * math.sin(t * 90), y + 14 * e * math.cos(t * 77)
        m.wklej(k, m.napis(txt, kol, int(84 * r), 940), cx, y, sk, a, ob)
    return np.asarray(k.convert("RGB"))


def obraz(wyj):
    if os.environ.get("BC_NISKI") == "1":                                                  # obok cudzej pracy: niższy priorytet
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(KL), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "15",
           "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", wyj]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, creationflags=0x08000000)
    with Pool(int(ARG[ARG.index("--procesy") + 1]) if "--procesy" in ARG else 3) as pula:
        for im in pula.imap(klatka, range(KLATEK), chunksize=4):
            p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg: błąd zapisu")
    print("gotowe: %s, %.2f s" % (wyj, CZAS))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if ARG[:1] == ["dzwiek"]:
        sys.exit(dzwiek())
    if ARG[:1] == ["obraz"]:
        obraz(ARG[1])
    elif ARG[:1] == ["klatka"]:
        from PIL import Image
        for s_, p_ in zip(ARG[1::2], ARG[2::2]):
            Image.fromarray(klatka(int(round(float(s_) * KL)))).save(p_, quality=92)
    else:
        sys.exit(__doc__)
