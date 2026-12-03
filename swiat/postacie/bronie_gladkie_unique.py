# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — Unique (i wzór efektów dla legend), 3.12.2026. Status: propozycja.

Karol 3.12.2026: „modelujemy wszystko, co Paweł wypushował — wedle ikon UI; priorytet: wszystkie bronie, zrobione
dobrze”. Metoda gładka z bronie_gladkie.py (kontur i linie środkowe z ikony, profile, gładkie cieniowanie, czyste plamy
koloru, chwyt sprawdzany w klipach walki). Nowość w tym module: WZÓR EFEKTÓW (zlecenie Pawła
assets/refs/paczka_karol_sety_2026-12-02/ZLECENIE.md, „Świecenie i animacje”) — broń to kilka siatek w jednym GLB:

  <id>              bryła główna (w Roblox: Handle), paleta jak w innych broniach gładkich
  Swiec_<nazwa>     części świecące, każda JEDNEGO koloru (w Roblox Material Neon, Color z <id>_efekty.json)
  Orbita_<n>        małe części krążące (planety, ogniki, odłamki) — w spoczynku stoją na orbicie, obraca je klient
  <nazwa> z "wir"   część obracana w miejscu wokół osi Efekt_Orbita (galaktyka), też przez klienta
Zaczepy (Efekt_Iskry, Efekt_Orbita, Efekt_Smuga0, Efekt_Smuga1), kolory, rzadkość i lista efektów leżą w
wynik/bronie_gladkie/<id>_efekty.json (układ broni: studa, chwyt = (0, 0, 0), oś +Y, przód +Z). Jak to trafia do
akcesorium w Roblox i co robi klient — swiat/efekty_broni/README.md.

Bronie (ostatnia kolumna arkuszy paczki; ikon w assets/processed/ZestawyIkony jeszcze nie ma — wycinek z arkusza):
  unique_arcykot   Kosmiczny Arcykot (Mag) — Kostur Czarnej Dziury: kręte fioletowe drzewce, u góry dwa skręcone
                   pasma trzymające galaktykę ze spiralnymi ramionami i czarną dziurą (unique_3_sety.jpg, rząd 3)

    python -B swiat/postacie/bronie_gladkie_unique.py analiza [--tylko id]    # wycinek ikony + podgląd analizy
    python -B swiat/postacie/bronie_gladkie_unique.py wszystko [--tylko id]   # Blender: GLB, kontrola, plansza
    python -B swiat/postacie/bronie_gladkie_unique.py film [--tylko id]       # film efektów z bloomem (MP4)
    python -B swiat/postacie/bronie_gladkie_unique.py pochylenie [--tylko id] # siatka pochyleń w łapie

Wyniki (wynik/bronie_gladkie/): <id>.glb, <id>_ikona.png (wycinek z arkusza, tło usunięte), <id>_efekty.json,
<id>_plansza.jpg, <id>_film.mp4, unique_kontrola.json, unique_trojkaty.json.
"""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.postacie import bronie_gladkie as BG  # noqa: E402

WYNIK = BG.WYNIK
SKRYPT = os.path.join(TU, "bronie_gladkie_unique_blender.py")
CACHE = os.path.join(tempfile.gettempdir(), "gladkie_unique_rendery")
PACZKA = os.path.join(REPO, "assets", "refs", "paczka_karol_sety_2026-12-02")
_r = BG._r
OBRYS_PX = BG.OBRYS_PX

# pula Unique (zlecenie Pawła 2.12: Unique nie należą do żadnej krainy — wspólna pula dla wszystkich krain, wykucie
# ze szczęściem L ≥ 96 → ok. 1% szansy; w kuźni wyłączone: ustawienia.json → szanse.unique.aktywne = false)
POLA_UNIQUE = "Unique (wspólna dla wszystkich krain)"
# id → (arkusz, wycinek (x0, y0, x1, y1) w px arkusza, kierunek czubka w obrazie)
IKONY = {
    "unique_arcykot": ("unique_3_sety.jpg", (1342, 584, 1600, 893), (1.0, -1.0)),
    "unique_smok": ("unique_3_sety.jpg", (1334, 18, 1600, 296), (1.0, -1.0)),
    "unique_ninja": ("unique_3_sety.jpg", (1326, 288, 1600, 566), (1.0, -1.0)),
}


# =========================================================================== ikona z arkusza
def _usun_tlo(rgb):
    """RGBA z wycinka arkusza: tło = jasne, mało nasycone piksele połączone z brzegiem (biel i lawendowa poświata);
    zostaje największa bryła (iskry i kropki wokół to efekty, nie geometria)."""
    import cv2
    import numpy as np
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    S, V = hsv[..., 1] / 255.0, hsv[..., 2] / 255.0
    jasne = ((V > 0.80) & (S < 0.30)).astype(np.uint8)
    n, lab = cv2.connectedComponents(jasne, connectivity=4)
    brzeg = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist()) - {0}
    tlo = np.isin(lab, list(brzeg)) & (jasne > 0)
    obiekt = (~tlo).astype(np.uint8)
    obiekt = cv2.morphologyEx(obiekt, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    obiekt = BG.najwieksza(obiekt.astype(bool))
    a = cv2.GaussianBlur(obiekt.astype(np.float32), (3, 3), 0)
    return np.dstack([rgb, (a * 255).astype(np.uint8)])


def ikona(id_, zapisz=True):
    """Wyprostowana ikona (RGBA N×N jak bronie_gladkie.ikona): wycinek arkusza powiększony (dłuższy bok sylwetki
    ok. 600 px), tło usunięte, oś DRZEWCA (prosta dopasowana do dolnej połowy sylwetki) pionowo, głowica w górę."""
    import cv2
    import numpy as np
    from PIL import Image
    arkusz, (x0, y0, x1, y1), czubek = IKONY[id_]
    rgb = np.array(Image.open(os.path.join(PACZKA, arkusz)).convert("RGB").crop((x0, y0, x1, y1)))
    k = 2.4                                                     # wycinek ok. 260×310 px → ok. 620×740 px
    rgb = cv2.resize(rgb, (int(rgb.shape[1] * k), int(rgb.shape[0] * k)), interpolation=cv2.INTER_LANCZOS4)
    im = _usun_tlo(rgb)
    if zapisz:
        os.makedirs(WYNIK, exist_ok=True)
        Image.fromarray(im).save(os.path.join(WYNIK, id_ + "_ikona.png"))
    ys, xs = np.nonzero(im[..., 3] > 128)
    P = np.stack([xs, ys], 1).astype(float)
    c = P.mean(0)
    _w, v = np.linalg.eigh(np.cov((P - c).T))
    ax = v[:, 1] if np.dot(v[:, 1], czubek) > 0 else -v[:, 1]
    # dolna połowa wzdłuż osi głównej = samo drzewce: jego prosta wyznacza pion
    t = (P - c) @ ax
    dol = P[t < np.percentile(t, 45)]
    cd = dol.mean(0)
    _w, v2 = np.linalg.eigh(np.cov((dol - cd).T))
    ax2 = v2[:, 1] if np.dot(v2[:, 1], czubek) > 0 else -v2[:, 1]
    N = BG.N_IKONY
    t2 = (P - c) @ ax2
    skala = 640.0 / float(t2.max() - t2.min())                  # długość sylwetki po wyprostowaniu: 640 px z 760
    c = c + ax2 * (t2.max() + t2.min()) / 2.0                     # środek odcinka sylwetki wzdłuż osi (nie środek masy)
    M = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), float(np.degrees(np.arctan2(ax2[1], ax2[0])) + 90), skala)
    M[0, 2] += N / 2 - c[0]
    M[1, 2] += N / 2 - c[1]
    return cv2.warpAffine(im, M, (N, N), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))


def ikona512(id_):
    """Wycinek z arkusza bez tła jako kwadrat 512 × 512 (RGBA, sylwetka wyśrodkowana, margines 6%) w
    wynik/bronie_gladkie/<id>_ikona512.png — format ikon UI, z którego czytają szablony rodzin z
    bronie_gladkie_bagno.py (miecz, luk) po podmianie FOLDER_IKON. Zwraca klucz ikony."""
    import cv2
    import numpy as np
    from PIL import Image
    arkusz, (x0, y0, x1, y1), _cz = IKONY[id_]
    rgb = np.array(Image.open(os.path.join(PACZKA, arkusz)).convert("RGB").crop((x0, y0, x1, y1)))
    rgb = cv2.resize(rgb, (rgb.shape[1] * 3, rgb.shape[0] * 3), interpolation=cv2.INTER_LANCZOS4)
    im = _usun_tlo(rgb)
    Image.fromarray(im).save(os.path.join(WYNIK, id_ + "_ikona.png"))
    ys, xs = np.nonzero(im[..., 3] > 128)
    im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    k = 512 * 0.88 / max(im.shape[:2])
    im = cv2.resize(im, (int(im.shape[1] * k), int(im.shape[0] * k)), interpolation=cv2.INTER_AREA)
    out = np.zeros((512, 512, 4), np.uint8)
    oy, ox = (512 - im.shape[0]) // 2, (512 - im.shape[1]) // 2
    out[oy:oy + im.shape[0], ox:ox + im.shape[1]] = im
    Image.fromarray(out).save(os.path.join(WYNIK, id_ + "_ikona512.png"))
    return id_ + "_ikona512"


class _IkonyZWyniku:
    """Kontekst: szablony rodzin (bronie_gladkie_bagno) czytają ikony z wynik/bronie_gladkie zamiast z UI."""

    def __enter__(self):
        self.stary = BG.FOLDER_IKON
        BG.FOLDER_IKON = WYNIK

    def __exit__(self, *a):
        BG.FOLDER_IKON = self.stary


# =========================================================================== analiza Arcykota
def analiza_arcykota(im=None, podglad=None):
    """Pomiary z wyprostowanej ikony (px): drzewce (środek i szerokość wiersz po wierszu, gdzie zaczyna się skręt),
    galaktyka (elipsa dysku: środek, półosie, kąt; czarna dziura: środek, półosie)."""
    import cv2
    import numpy as np
    if im is None:
        im = ikona("unique_arcykot")
    alfa = im[..., 3] > 128
    H, S, V = BG.hsv(im)
    ys_a = np.nonzero(alfa.any(1))[0]
    y_top, y_dol = int(ys_a.min()), int(ys_a.max())
    # czarna dziura: ciemne (V < 0.12) piksele wewnątrz galaktyki (nie obrys: największa zwarta plama w górnej części)
    ciemne = (V < 0.14) & alfa
    ciemne[int(y_top + 0.45 * (y_dol - y_top)):] = False
    ciemne = cv2.morphologyEx(ciemne.astype(np.uint8), cv2.MORPH_OPEN,
                              cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(bool)
    dz = BG.najwieksza(ciemne)
    cnt, _h = cv2.findContours(dz.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    (hx, hy), (hw, hh), hk = cv2.fitEllipse(max(cnt, key=cv2.contourArea))
    # galaktyka: sylwetka nad pierwszym wierszem pod czarną dziurą, w którym szerokość spada poniżej połowy
    # największej (tam kończy się dysk, a zaczyna kołyska ze skręconych pasm)
    szer_w = alfa.sum(1)
    y_cut = int(hy)
    while y_cut < y_dol and szer_w[y_cut] > 0.5 * szer_w[y_top:int(hy) + 60].max():
        y_cut += 1
    gal = alfa.copy()
    gal[y_cut:] = False
    cnt, _h = cv2.findContours(gal.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c_gal = max(cnt, key=cv2.contourArea)
    (gx, gy), (gw, gh), gk = cv2.fitEllipse(c_gal)
    # drzewce: wiersze pod galaktyką — środek i szerokość najdłuższego odcinka maski
    y_gal_dol = int(np.nonzero(gal.any(1))[0].max())
    ys, xs, ws, odc = [], [], [], []
    for y in range(y_top, y_dol - 1):
        kol = np.nonzero(alfa[y] & ~gal[y])[0]
        if len(kol) < 3:
            continue
        przerwy = np.nonzero(np.diff(kol) > 2)[0]
        kaw = np.split(kol, przerwy + 1)
        o = max(kaw, key=len)
        ys.append(y)
        xs.append((o.min() + o.max()) / 2.0)
        ws.append(float(len(o)))
        odc.append(len([k_ for k_ in kaw if len(k_) > 6]))
    ys, xs, ws = np.array(ys, float), np.array(xs), np.array(ws)
    w_med = float(np.median(ws[ys > y_dol - 0.45 * (y_dol - y_top)]))
    # skręt: od dołu pierwszy wiersz, gdzie szerokość rośnie > 1,35 × mediany (pasma się rozchodzą)
    gora = ys < y_dol - 0.3 * (y_dol - y_top)
    szer = ys[gora & (ws > 1.35 * w_med)]
    y_skret = float(szer.max()) if len(szer) else float(y_gal_dol)
    w = {"y_top": y_top, "y_dol": y_dol, "y_cut": y_cut, "dziura": [hx, hy, hw / 2.0, hh / 2.0, hk],
         "galaktyka": [gx, gy, gw / 2.0, gh / 2.0, gk], "y_gal_dol": y_gal_dol, "y_skret": y_skret,
         "w_drzewca": w_med, "drzewce": [ys.tolist(), xs.tolist(), ws.tolist()],
         "kontur_galaktyki": c_gal[:, 0, :].tolist()}
    if podglad:
        pod = cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA)
        bg = np.full_like(pod, 40)
        a = im[..., 3:4] / 255.0
        pod = (pod * a + bg * (1 - a)).astype(np.uint8)
        cv2.ellipse(pod, ((gx, gy), (gw, gh), gk), (0, 255, 0, 255), 2)
        cv2.ellipse(pod, ((hx, hy), (hw, hh), hk), (0, 255, 255, 255), 2)
        for y, x, ww in zip(ys[::6], xs[::6], ws[::6]):
            cv2.circle(pod, (int(x), int(y)), 2, (255, 0, 255, 255), -1)
        cv2.line(pod, (0, int(y_skret)), (pod.shape[1], int(y_skret)), (255, 255, 0, 255), 1)
        cv2.imwrite(podglad, pod)
    return w


# =========================================================================== geometria pomocnicza
def _rot(r):
    """(rx, ry, rz) w stopniach, kolejność Roblox Ry·Rx·Rz → macierz 3×3 (jak blender_postac.obrot_dane)."""
    import numpy as np
    rx, ry, rz = (math.radians(v) for v in r)
    Rx = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Ry = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    return Ry @ Rx @ Rz


def _kula(r, n=9):
    """Profil kuli (r, y) od dołu do góry, n punktów."""
    prof = []
    for k in range(n):
        a = math.radians(-90 + 180.0 * k / (n - 1))
        prof.append([_r(r * math.cos(a)) if 0 < k < n - 1 else 0.0, _r(r * math.sin(a))])
    return prof


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# =========================================================================== UNIQUE MAG: Kosmiczny Arcykot
ARCYKOT_DYSK = (30.0, 0.0, -6.0)        # obrót dysku galaktyki (Roblox Ry·Rx·Rz): normalna (0, 0,87, 0,5) — dysk
#                                         odchylony 60° od patrzącego, w ikonie elipsa 2:1 (rdzeń 150 × 75 px)


def arcykot():
    """Kostur Czarnej Dziury (Unique, Kosmiczny Arcykot). Z ikony: proste drzewce (linia środkowa i grubość wiersz
    po wierszu), wyżej dwa pasma skręcone ok. 1,4 obrotu (skręt od 55% do 30% wysokości), u góry rozchodzą się
    w kołyskę pod dyskiem; dysk galaktyki (rdzeń 150 px → r 0,46 studa + ramiona do 0,68), czarna dziura (kula
    z elipsy ciemnej plamy ikony), jasny pierścień wokół niej, pięć spiralnych ramion z gwiazdami. Świecą (osobne
    siatki Swiec_): ramiona (fiolet), pierścień (złoto), gwiazdy (jasne złoto). Planety (Orbita_1–3) to małe
    osobne siatki na orbicie wokół Efekt_Orbita — kropki i iskry wokół głowicy na ikonie to efekty, nie geometria.
    Chwyt w 40% wysokości od dołu (proste drzewce tuż pod skrętem)."""
    import numpy as np
    im = ikona("unique_arcykot")
    a = analiza_arcykota(im)
    ys, xs, ws = (np.array(v, float) for v in a["drzewce"])
    y_top, y_dol = float(a["y_top"]), float(a["y_dol"])
    L = y_dol - y_top
    s = 2.5 / L
    y_g = y_dol - 0.40 * L
    xs_s, ws_s = BG.wygladz(xs, 15), BG.wygladz(ws, 15)
    gx = float(np.interp(y_g, ys, xs_s))
    S = BG.Skala(s, gx, y_g)
    hx, hy, hw, hh, _hk = a["dziura"]
    y_tw0, y_tw1 = y_top + 0.55 * L, y_top + 0.30 * L          # skręt: dół (z drzewca) → kołyska pod dyskiem
    Rd = _rot(ARCYKOT_DYSK)
    n = Rd @ np.array([0.0, 1.0, 0.0])
    r_dziury = S.d((hw + hh) / 2.0)
    C = np.array([S.x(hx), S.y(hy), 0.0]) - n * 0.03              # środek dysku (dziura leży 0,03 nad nim)

    def dysk(x, y, z):
        return [_r(v) for v in C + Rd @ np.array([x, y, z])]
    czesci = []
    # ---- drzewce: od dołu do początku skrętu (z zakładką w pasma)
    pkt, rr = [], []
    w_sr = float(np.median(ws_s[ys > y_tw0 + 20]))
    for y in list(np.arange(y_dol - 3, y_tw0 - 14, -14.0)) + [y_tw0 - 16]:
        xc = float(np.interp(y, ys, xs_s))
        w = min(float(np.interp(y, ys, ws_s)), w_sr * 1.12)
        pkt.append(S.p(xc, y))
        rr.append(_r(max(0.05, S.d(w / 2.0 - OBRYS_PX * 0.6))))
    czesci.append({"typ": "loft", "nazwa": "drzewce", "punkty": pkt, "a": rr, "b": [_r(r * 0.94) for r in rr], "n": 2.0,
                   "segm": 12, "szer": (0, 0, 1), "konce": ["kopula", "kopula"], "kopula": 0.8, "ton": "drewno",
                   "tony": [{"ton": "drewno_jasne", "kat": [250, 290]}, {"ton": "drewno_ciemne", "kat": [70, 110]},
                            {"ton": "drewno_brzoskwinia", "kat": [300, 322]}],
                   "waga_budzetu": 1.0})
    # ---- dwa pasma skręcone, u góry kołyska pod dyskiem
    x_tw0 = float(np.interp(y_tw0, ys, xs_s))
    for k, faza in enumerate((0.0, math.pi)):
        pk, ra = [], []
        N = 28
        for i in range(N):
            u = i / (N - 1.0)
            y = y_tw0 + (y_tw1 - y_tw0) * u
            xc = x_tw0 + (hx - x_tw0) * _smooth(u)
            fi = faza + 2 * math.pi * 1.4 * u
            rho = 0.042 + (0.17 - 0.042) * _smooth((u - 0.6) / 0.4)
            H = np.array([S.x(xc) + rho * math.cos(fi), S.y(y), rho * math.sin(fi)])
            w = _smooth((u - 0.6) / 0.4)
            A = C + Rd @ np.array([rho * math.cos(fi), -0.035, rho * math.sin(fi)])
            P = (1 - w) * H + w * A
            pk.append([_r(v) for v in P])
            ra.append(_r(0.05 - 0.014 * u))
        czesci.append({"typ": "loft", "nazwa": "pasmo %d" % k, "punkty": pk, "a": ra, "b": [_r(r * 0.9) for r in ra],
                       "n": 2.0, "segm": 10, "szer": (0, 0, 1), "konce": ["plaski", "kopula"], "kopula": 0.8,
                       "ton": "drewno", "tony": [{"ton": "drewno_brzoskwinia", "kat": [240, 300]},
                                                 {"ton": "drewno_ciemne", "kat": [60, 120]}],
                       "waga_budzetu": 1.0})
    # ---- dysk galaktyki (siatka główna): soczewka, pierścienie barw od kremu przy dziurze po granat na brzegu
    Rdy = 0.48
    prof = [[0.0, -0.03], [0.24, -0.027], [0.42, -0.016], [Rdy, 0.0], [0.41, 0.014], [0.33, 0.02], [0.25, 0.024],
            [0.18, 0.026], [0.10, 0.028], [0.0, 0.029]]
    czesci.append({"typ": "obrot", "nazwa": "dysk", "profil": prof, "srodek": [_r(v) for v in C], "rot": ARCYKOT_DYSK,
                   "segm": 32, "ton": "dysk_spod", "bez_decymacji": True,
                   "tony": [{"ton": "dysk_brzeg", "seg": [3, 3.5]}, {"ton": "dysk_fiolet", "seg": [4, 4.5]},
                            {"ton": "dysk_magenta", "seg": [5, 5.5]}, {"ton": "dysk_roz", "seg": [6, 6.5]},
                            {"ton": "dysk_krem", "seg": [7, 8.5]}]})
    # ---- czarna dziura: kula na środku (z elipsy ciemnej plamy ikony), blik od góry
    czesci.append({"typ": "obrot", "nazwa": "czarna dziura", "profil": _kula(r_dziury * 0.95, 9),
                   "srodek": [_r(v) for v in C + n * 0.03], "rot": ARCYKOT_DYSK, "skala": (1.0, 0.55, 1.0),
                   "segm": 18, "ton": "dziura", "bez_decymacji": True,
                   "kropki": [{"kier": [-0.35, 0.8, 0.45], "r": 12, "ton": "dziura_blik"}]})
    # ---- Swiec_Pierscien: jasny pierścień wokół dziury (dysk akrecyjny), złoto
    tor = [[_r(r_dziury * 0.95 + 0.035 + 0.034 * math.cos(math.radians(k))),
            _r(0.035 + 0.026 * math.sin(math.radians(k)))] for k in range(0, 361, 45)]
    czesci.append({"typ": "obrot", "nazwa": "pierscien", "siatka": "Swiec_Pierscien", "profil": tor,
                   "srodek": [_r(v) for v in C], "rot": ARCYKOT_DYSK, "segm": 24, "ton": "neon_pierscien",
                   "bez_decymacji": True})
    # ---- Swiec_Ramiona: pięć spiralnych ramion (spirala logarytmiczna w płaszczyźnie dysku), Swiec_Gwiazdy na nich
    r0, r1, kier = r_dziury * 0.95 + 0.12, 0.68, -1.0       # ramiona od zewnętrznej krawędzi pierścienia
    gwiazdy = []
    rng = np.random.default_rng(11)
    for k in range(5):
        th0 = 2 * math.pi * k / 5 + 0.3
        pk, a_, b_ = [], [], []
        for i in range(13):
            t = i / 12.0
            r = r0 * math.exp(math.log(r1 / r0) * t)
            th = th0 + kier * 2.7 * t
            h = 0.036 * (1 - t) + 0.012 + 0.02 * t * t
            pk.append(dysk(r * math.cos(th), h, r * math.sin(th)))
            a_.append(_r(0.026 * (1 - 0.55 * t)))
            b_.append(_r((0.05 + 0.06 * _smooth(t / 0.25)) * (1 - t) ** 0.8 + 0.013))
            if i in ((3, 8), (5,), (4, 9), (6,), (2, 7))[k]:
                bok = rng.uniform(-0.45, 0.45) * b_[-1]
                gwiazdy.append((r + bok, th, h + a_[-1] * 0.8, 0.013 + 0.012 * rng.random()))
        czesci.append({"typ": "loft", "nazwa": "ramie %d" % k, "siatka": "Swiec_Ramiona", "punkty": pk, "a": a_, "b": b_,
                       "n": 2.0, "segm": 8, "szer": [_r(v) for v in n], "konce": ["kopula", "kopula"], "kopula": 0.8,
                       "ton": "neon_ramiona"})
    for j, (r, th, h, rg) in enumerate(gwiazdy):
        czesci.append({"typ": "obrot", "nazwa": "gwiazda %d" % j, "siatka": "Swiec_Gwiazdy", "profil": _kula(rg, 4),
                       "srodek": dysk(r * math.cos(th), h, r * math.sin(th)), "segm": 6, "ton": "neon_gwiazdy",
                       "bez_decymacji": True})
    # ---- planety (Orbita_1–3): na orbicie w płaszczyźnie dysku, poza ramionami
    planety = []
    # promień orbity jak koniec ramion, nad i pod płaszczyzną dysku (planety mijają ramiona, a wir galaktyki i obieg
    # planet zajmują ten sam krąg — mniej miejsca przy głowie kota)
    for nr, (rho, th, h, r_p) in enumerate(((0.64, 35.0, 0.15, 0.075), (0.68, 160.0, -0.13, 0.06),
                                            (0.60, 275.0, 0.17, 0.05)), start=1):
        P = dysk(rho * math.cos(math.radians(th)), h, rho * math.sin(math.radians(th)))
        planety.append({"nazwa": "Orbita_%d" % nr, "pos": P, "promien_orbity": rho, "kat": th, "r": r_p})
    p1, p2, p3 = planety
    czesci += [
        {"typ": "obrot", "nazwa": "saturn", "siatka": "Orbita_1", "profil": _kula(p1["r"], 11), "srodek": p1["pos"],
         "rot": (20, 0, 18), "segm": 16, "ton": "saturn", "bez_decymacji": True,
         "tony": [{"ton": "saturn_jasny", "seg": [3, 3.5]}, {"ton": "saturn_ciemny", "seg": [5, 5.5]},
                  {"ton": "saturn_jasny", "seg": [7, 7.5]}, {"ton": "saturn_ciemny", "seg": [0, 1.5]}]},
        {"typ": "obrot", "nazwa": "pierscien saturna", "siatka": "Orbita_1",
         "profil": [[0.105, 0.0], [0.155, -0.003], [0.155, 0.004], [0.105, 0.006], [0.105, 0.0]],
         "srodek": p1["pos"], "rot": (20, 0, 18), "segm": 24, "ton": "pierscien_saturna", "bez_decymacji": True,
         "tony": [{"ton": "pierscien_saturna_ciemny", "seg": [2, 2.5]}]},
        {"typ": "obrot", "nazwa": "planeta fioletowa", "siatka": "Orbita_2", "profil": _kula(p2["r"], 9),
         "srodek": p2["pos"], "rot": (-10, 0, -20), "segm": 14, "ton": "planeta_fiolet", "bez_decymacji": True,
         "tony": [{"ton": "planeta_fiolet_jasny", "seg": [4, 4.5]}, {"ton": "planeta_fiolet_ciemny", "seg": [0, 1.5]}],
         "kropki": [{"kier": [0.6, 0.3, 0.75], "r": 22, "ton": "planeta_fiolet_ciemny"}]},
        {"typ": "obrot", "nazwa": "planeta turkusowa", "siatka": "Orbita_3", "profil": _kula(p3["r"], 9),
         "srodek": p3["pos"], "rot": (15, 0, 10), "segm": 14, "ton": "planeta_turkus", "bez_decymacji": True,
         "tony": [{"ton": "czapa", "seg": [7, 7.5]}, {"ton": "planeta_turkus_jasny", "seg": [4, 4.5]}]},
    ]
    paleta = {"drewno": "7A56B4", "drewno_jasne": "AE8AD8", "drewno_ciemne": "4C3580", "drewno_brzoskwinia": "D9A0B0",
              "dysk_spod": "141043", "dysk_brzeg": "232A84", "dysk_fiolet": "4B2DA8", "dysk_magenta": "9038B4",
              "dysk_roz": "E8649C", "dysk_krem": "FFB48A", "dziura": "07050D", "dziura_blik": "2C2546",
              "saturn": "EEB64C", "saturn_jasny": "FBE28E", "saturn_ciemny": "BE7E30", "pierscien_saturna": "EAD29A",
              "pierscien_saturna_ciemny": "B89A62", "planeta_fiolet": "8E5CD8", "planeta_fiolet_jasny": "C49EF2",
              "planeta_fiolet_ciemny": "57349A", "planeta_turkus": "3CA8DA", "planeta_turkus_jasny": "9EE2F6",
              "czapa": "F4FAFF", "neon_ramiona": "5B32D6", "neon_pierscien": "FF9468", "neon_gwiazdy": "FFE9A8"}
    siatki = {"unique_arcykot": {"budzet": 2300},
              "Swiec_Ramiona": {"budzet": 800, "neon": "5B32D6"},
              "Swiec_Pierscien": {"budzet": 400, "neon": "FF9468"},
              "Swiec_Gwiazdy": {"budzet": 300, "neon": "FFE9A8"},
              "Orbita_1": {"budzet": 600}, "Orbita_2": {"budzet": 400}, "Orbita_3": {"budzet": 400}}
    # ---- wzór efektów: zaczepy (układ broni: studa, chwyt = 0, oś +Y, przód +Z), części, kolory
    y_kol = S.y(y_tw1)
    efekty = {
        "id": "unique_arcykot", "nazwa": "Kostur Czarnej Dziury", "set": "Kosmiczny Arcykot", "klasa": "mag",
        "rzadkosc": "unique", "kolor_efektu": "7A4CFF", "kolor_efektu2": "FF9E78",
        "efekty": "aura,wciaganie,orbita,wir,puls,smuga,pyl,krytyk,pryzmat,swiatlo",
        "zaczepy": {
            "Efekt_Orbita": {"pos": [_r(v) for v in C + n * 0.03], "rot": list(ARCYKOT_DYSK),
                             "opis": "środek czarnej dziury; oś Y zaczepu = oś orbity planet i wiru galaktyki"},
            "Efekt_Iskry": {"pos": [_r(v) for v in C + n * 0.03], "rot": list(ARCYKOT_DYSK),
                            "opis": "aura i wciąganie drobinek światła (dysk o promieniu PromienEfektu w płaszczyźnie XZ)"},
            "Efekt_Smuga0": {"pos": [_r(S.x(hx)), _r(y_kol), 0.0], "rot": [0, 0, 0], "opis": "dół smugi: kołyska"},
            "Efekt_Smuga1": {"pos": [_r(S.x(hx)), _r(float(C[1]) + 0.3), 0.0], "rot": [0, 0, 0],
                             "opis": "góra smugi: nad galaktyką"},
        },
        "czesci": {
            "Swiec_Ramiona": {"neon": "5B32D6", "puls": 0.25, "wir": 40},
            "Swiec_Pierscien": {"neon": "FF9468", "puls": 0.6},
            "Swiec_Gwiazdy": {"neon": "FFE9A8", "puls": 0.8, "wir": 40, "migotanie": True},
            "Orbita_1": {"orbita": 1.0, "promien": p1["promien_orbity"], "kat": p1["kat"]},
            "Orbita_2": {"orbita": 1.0, "promien": p2["promien_orbity"], "kat": p2["kat"]},
            "Orbita_3": {"orbita": 1.0, "promien": p3["promien_orbity"], "kat": p3["kat"]},
        },
        "orbita": {"predkosc": 55, "os": "Efekt_Orbita", "kepler": True},
        "promien_efektu": 0.75,
        "budzet_czasteczek": {"wlasna_spoczynek": 24, "wlasna_ruch_max": 40, "inni": "połowa, bez PointLight",
                              "niska_jakosc": "same Swiec_ (bez cząsteczek, smugi, światła, obwódki, ruchu planet)"},
        # dane przedmiotu gry (katalog bronie_unique_sklep.json, przymierzalnia, wgranie) — LICZBY ROBOCZE
        "gra": {"w_grze": True, "klasa": "mag", "chwyt": "drzewce", "rodzaj": "kostur", "poziom": 30, "cena": 0,
                "baza": {"bron": 12, "Intelligence": 10}, "krok": {"bron": 2, "Intelligence": 1},
                "pula": POLA_UNIQUE, "kraina": None, "glowna": "unique_arcykot",
                "kot": None},     # korekta chwytu kota — dopisuje buduj() z bronie_gladkie.korekta()
    }
    return {"id": "unique_arcykot", "klucz": None, "paleta": paleta, "siatki": siatki, "czesci": czesci,
            "zaczep": "RightGripAttachment", "skala_px": s, "efekty": efekty,
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, -38), "kamera": (0.0, 0.15, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 80, -38), "kamera": (0.0, 0.15, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (-30, -40, -32), "kamera": (0.0, 0.1, 1.0)}]}


# =========================================================================== UNIQUE WOJOWNIK: Smoczy Rycerz Burzy
def _sfera(nazwa, srodek, r, ton, segm=16, n=9, skala=(1, 1, 1), rot=(0, 0, 0), tony=None, kropki=None, siatka=None):
    cz = {"typ": "obrot", "nazwa": nazwa, "profil": _kula(r, n), "srodek": [_r(v) for v in srodek], "segm": segm,
          "skala": skala, "rot": rot, "ton": ton, "bez_decymacji": True}
    if tony:
        cz["tony"] = tony
    if kropki:
        cz["kropki"] = kropki
    if siatka:
        cz["siatka"] = siatka
    return cz


def smok():
    """Miecz Gromu (Unique, Smoczy Rycerz Burzy). Z ikony (wyprostowanej, wiersze i kolumny w px): szeroka prosta
    klinga ze stali (szer. 122 px, ramiona sztychu w 182 px, sztych w osi), przekrój z grzbietem — lewa połowa jasna,
    prawa ciemniejsza, jasne fazy krawędzi; u nasady złota trójkątna oprawa z błękitnym kryształem (Swiec_Krysztal);
    złoty jelec-belka (170 × 45 px) z zaokrąglonymi końcami; ciemna rękojeść z owijką (na ikonie krótsza niż pięść kota
    — wydłużona do 0,56 studa); srebrny pierścień i głowica-kula. Łuki elektryczne z ikony to efekt (Beam między
    zaczepami Efekt_Luk*), nie geometria; na klindze świeci zygzak pioruna (Swiec_Piorun, błękit elektryczny)."""
    import numpy as np
    k = ikona512("unique_smok")
    from swiat.postacie import bronie_gladkie_bagno as BB
    with _IkonyZWyniku():
        im = BB.ikona_cala(k)
    alfa = im[..., 3] > 128
    ys_a = np.nonzero(alfa.any(1))[0]
    y_top, y_dol = int(ys_a.min()), int(ys_a.max())                    # sztych 88, głowica 672 (px)
    s = 2.7 / float(y_dol - y_top)
    xc = 378.0
    S = BG.Skala(s, xc, 580.0)
    Y = S.y
    y_jelec_g, y_jelec_d = 492.0, 537.0
    R_REK = 0.28                                                        # połowa rękojeści (wydłużonej)
    y0 = Y(y_jelec_d)                                                   # dół jelca w studach (dowolny punkt odniesienia)
    off = R_REK - y0                                                    # przesunięcie: dół jelca = górny koniec rękojeści
    yy = lambda y_px: _r(Y(y_px) + off)  # noqa: E731
    czesci = []
    # ---- klinga: od jelca do sztychu, przekrój z grzbietem (klin), dwa tony połówek, fazy krawędzi
    w_half = S.d(122) / 2.0
    pk, a, b = [], [], []
    for y in [y_jelec_g + 6, 470, 420, 360, 300, 240, 190, 182]:
        pk.append([0.0, yy(y), 0.0])
        a.append(_r(w_half * (1.0 - 0.04 * (y_jelec_g - y) / 300.0)))
        b.append(_r(0.05 - 0.012 * (y_jelec_g - y) / 300.0))
    for y, f in ((160, 0.68), (135, 0.42), (110, 0.18), (92, 0.03)):
        pk.append([0.0, yy(y), 0.0])
        a.append(_r(max(0.012, w_half * f)))
        b.append(_r(max(0.01, 0.036 * (0.4 + 0.6 * f))))
    # szlif kryształu jak na ikonie: przekrój romb (płaskie fasety), pasy faset od jasnej krawędzi po ciemną
    czesci.append({"typ": "klin", "nazwa": "klinga", "punkty": pk, "a": a, "b": b, "n": 1.05, "segm": 28,
                   "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "kopula": 0.4, "ton": "stal",
                   "tony": [{"ton": "faza", "u": [-1.01, -0.86]}, {"ton": "stal_jasna", "u": [-0.86, -0.4]},
                            {"ton": "stal_blysk", "u": [-0.4, -0.02]}, {"ton": "stal", "u": [0.02, 0.4]},
                            {"ton": "stal_ciemna", "u": [0.4, 0.86]}, {"ton": "faza_ciemna", "u": [0.86, 1.01]}],
                   "waga_budzetu": 1.0})
    # ---- Swiec_Piorun: zygzak pioruna na obu płazach (od kryształu ku sztychowi), błękit elektryczny
    zyg = [(378, 412), (370, 370), (388, 330), (366, 285), (384, 240), (372, 200), (380, 165)]
    for strona in (1, -1):
        czesci.append({"typ": "loft", "nazwa": "piorun %+d" % strona, "siatka": "Swiec_Piorun",
                       "punkty": [[_r(S.x(x)), yy(y), _r(strona * 0.047)] for x, y in zyg],
                       "a": [0.018, 0.02, 0.02, 0.018, 0.016, 0.013, 0.008], "b": 0.008, "n": 2.0, "segm": 6,
                       "szer": (1, 0, 0), "konce": ["kopula", "kopula"], "ton": "neon_piorun", "bez_decymacji": True})
    # ---- oprawa kryształu (złoty trójkąt) i Swiec_Krysztal
    def trojkat(nazwa, y_baza, y_wierz, pol_baza, b_, ton, siatka=None, n=1.6):
        pts, aa = [], []
        for i in range(7):
            t = i / 6.0
            pts.append([0.0, _r(yy(y_baza) + (yy(y_wierz) - yy(y_baza)) * t), 0.0])
            aa.append(_r(max(0.008, pol_baza * (1 - t) ** 1.05)))
        cz = {"typ": "loft", "nazwa": nazwa, "punkty": pts, "a": aa, "b": b_, "n": n, "segm": 12, "szer": (1, 0, 0),
              "konce": ["plaski", "kopula"], "kopula": 0.5, "ton": ton, "bez_decymacji": True}
        if siatka:
            cz["siatka"] = siatka
        return cz
    czesci.append(trojkat("oprawa krysztalu", y_jelec_g + 4, 410, S.d(80) / 2.0, 0.062, "zloto_jasne", n=4.0))
    czesci.append(trojkat("krysztal", y_jelec_g + 2, 438, S.d(54) / 2.0, 0.074, "neon_krysztal",
                          siatka="Swiec_Krysztal", n=3.0))
    # ---- jelec: belka w poprzek (oś X), zaokrąglone końce, ciemniejszy spód
    xl, xp = 292.0, 452.0
    czesci.append({"typ": "loft", "nazwa": "jelec", "punkty": [[_r(S.x(x)), yy((y_jelec_g + y_jelec_d) / 2 + (3 if abs(x - xc) > 50 else 0)), 0.0]
                                                              for x in np.linspace(xl, xp, 7)],
                   "a": _r(S.d(y_jelec_d - y_jelec_g) / 2.0 - 0.005), "b": 0.085, "n": 2.6, "segm": 16, "szer": (0, 1, 0),
                   "konce": ["kopula", "kopula"], "kopula": 0.9, "ton": "zloto",
                   "tony": [{"ton": "zloto_ciemne", "ny": [-1.0, -0.45]}, {"ton": "zloto_jasne", "ny": [0.55, 1.0]}]})
    # ---- rękojeść z owijką (skórzana spirala), pierścień i głowica
    czesci.append({"typ": "klin", "nazwa": "rekojesc", "punkty": [[0.0, _r(R_REK + 0.01), 0.0], [0.0, 0.0, 0.0],
                                                                  [0.0, _r(-R_REK), 0.0]],
                   "a": [0.084, 0.078, 0.082], "b": [0.08, 0.075, 0.079], "n": 2.0, "segm": 14, "szer": (1, 0, 0),
                   "konce": ["plaski", "plaski"], "ton": "skora",
                   "tony": [{"ton": "skora_ciemna", "spirala": [0.0, 1.0, 4.0, 0.35]}], "bez_decymacji": True})
    tor = [[_r(0.085 + 0.024 * math.cos(math.radians(k_))), _r(0.024 * math.sin(math.radians(k_)))]
           for k_ in range(0, 361, 45)]
    czesci.append({"typ": "obrot", "nazwa": "pierscien", "profil": tor, "srodek": [0.0, _r(-R_REK - 0.02), 0.0],
                   "segm": 16, "ton": "srebro", "tony": [{"ton": "srebro_jasne", "ny": [0.3, 1.0]}],
                   "bez_decymacji": True})
    r_g = S.d(66) / 2.0
    czesci.append(_sfera("glowica", (0.0, -R_REK - 0.05 - r_g * 0.8, 0.0), r_g, "srebro", segm=16, n=9,
                         skala=(1.0, 0.82, 1.0), tony=[{"ton": "srebro_ciemne", "ny": [-1.0, -0.4]}],
                         kropki=[{"kier": [-0.5, 0.6, 0.6], "r": 22, "ton": "srebro_jasne"}]))
    paleta = {"stal": "7E93C4", "stal_jasna": "B8CBEE", "stal_blysk": "D6E4FA", "stal_ciemna": "4F5F94",
              "faza": "F4F9FF", "faza_ciemna": "8DA2D4",
              "zloto": "D9A440", "zloto_jasne": "F3CF78", "zloto_ciemne": "A2742A", "skora": "4A4248", "skora_ciemna": "2C262C",
              "srebro": "A9BAD4", "srebro_jasne": "E2ECFA", "srebro_ciemne": "6E7E9A",
              "neon_piorun": "5FD3FF", "neon_krysztal": "2EC8FF"}
    siatki = {"unique_smok": {"budzet": 3000}, "Swiec_Krysztal": {"budzet": 300, "neon": "2EC8FF"},
              "Swiec_Piorun": {"budzet": 400, "neon": "5FD3FF"}}
    # zaczepy: łuki elektryczne wzdłuż krawędzi klingi (pary 0–1, 2–3), smuga od nasady do sztychu
    xL, xR = -w_half * 0.92, w_half * 0.92
    efekty = {
        "id": "unique_smok", "nazwa": "Miecz Gromu", "set": "Smoczy Rycerz Burzy", "klasa": "wojownik",
        "rzadkosc": "unique", "kolor_efektu": "4FC3FF", "kolor_efektu2": "FFFFFF",
        "efekty": "aura,luki,puls,smuga,krytyk,pryzmat,swiatlo",
        "zaczepy": {
            "Efekt_Iskry": {"pos": [0.0, yy(300), 0.0], "rot": [0, 0, 0], "opis": "środek klingi: aura iskier"},
            "Efekt_Orbita": {"pos": [0.0, yy(420), 0.0], "rot": [0, 0, 0], "opis": "kryształ: wybuch krytyka"},
            "Efekt_Smuga0": {"pos": [0.0, yy(470), 0.0], "rot": [0, 0, 0], "opis": "dół smugi: nasada klingi"},
            "Efekt_Smuga1": {"pos": [0.0, yy(100), 0.0], "rot": [0, 0, 0], "opis": "góra smugi: sztych"},
            "Efekt_Luk0": {"pos": [_r(xL), yy(440), 0.0], "rot": [0, 0, 0], "opis": "łuk 1: lewa krawędź, dół"},
            "Efekt_Luk1": {"pos": [_r(xL * 0.6), yy(250), 0.0], "rot": [0, 0, 0], "opis": "łuk 1: lewa krawędź, góra"},
            "Efekt_Luk2": {"pos": [_r(xR), yy(380), 0.0], "rot": [0, 0, 0], "opis": "łuk 2: prawa krawędź, dół"},
            "Efekt_Luk3": {"pos": [_r(xR * 0.7), yy(200), 0.0], "rot": [0, 0, 0], "opis": "łuk 2: prawa krawędź, góra"},
        },
        "czesci": {"Swiec_Krysztal": {"neon": "2EC8FF", "puls": 0.7},
                   "Swiec_Piorun": {"neon": "5FD3FF", "puls": 0.9, "migotanie": True}},
        "orbita": {"predkosc": 0}, "promien_efektu": 0.5,
        "budzet_czasteczek": {"wlasna_spoczynek": 10, "wlasna_ruch_max": 26, "inni": "połowa, bez PointLight",
                              "niska_jakosc": "same Swiec_"},
        "gra": {"w_grze": True, "klasa": "wojownik", "chwyt": "miecz", "rodzaj": "miecz", "poziom": 30, "cena": 0,
                "baza": {"bron": 12, "Strength": 8}, "krok": {"bron": 2, "Strength": 1}, "pula": POLA_UNIQUE,
                "kraina": None, "glowna": "unique_smok", "kot": None},
    }
    return {"id": "unique_smok", "klucz": None, "paleta": paleta, "siatki": siatki, "czesci": czesci,
            "zaczep": "RightGripAttachment", "skala_px": s, "efekty": efekty,
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, -45), "kamera": (0.0, 0.3, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 75, -45), "kamera": (0.0, 0.3, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (-35, -35, -40), "kamera": (0.0, 0.1, 1.0)}]}


# =========================================================================== UNIQUE ZWIADOWCA: Ninja Księżycowego Cienia
def ninja():
    """Łuk Nowiu (Unique, Ninja Księżycowego Cienia) — szablon łuku z bronie_gladkie_bagno.luk: srebrne łęczysko
    wygięte w C (linia środkowa z ikony, wiersze sierpów i majdanu pominięte), zakończenia-zawijasy z ikony, ciemna
    owijka majdanu, dwa srebrne sierpy księżyca przy majdanie (Swiec_Sierpy, łuk z punktów ikony), srebrna linia
    grzbietu łęczyska (Swiec_Grzbiet). Cięciwa to OSOBNA siatka „Cieciwa” (prosta, w spoczynku) z punktami
    Cieciwa_Gora / Cieciwa_Dol (końce łęczyska) i Cieciwa_Srodek — w grze zastąpią ją dwa odcinki, a środek odciąga łapa
    (praca cieciwa-luku). Gwiazdki i poświata z ikony to efekty, nie geometria."""
    import numpy as np
    from swiat.postacie import bronie_gladkie_bagno as BB
    k = ikona512("unique_ninja")
    Z = {}

    def maska(im):
        return BG.maska(im, h=(180, 260), s=(0.02, 0.45), v=(0.5, 1.0), domknij=2)

    def cieciwa(im, m):
        alfa = im[..., 3] > 128
        ys_a = np.nonzero(alfa.any(1))[0]
        y_top, y_dol = int(ys_a.min()), int(ys_a.max())
        L = y_dol - y_top
        y0, y1 = y_top + 0.06 * L, y_dol - 0.06 * L
        xs0 = np.nonzero(alfa[int(y0)])[0]
        xs1 = np.nonzero(alfa[int(y1)])[0]
        x_c = float(min(xs0.min(), xs1.min())) + 6.0
        Z.update(y_top=y_top, y_dol=y_dol, L=L)
        return x_c, y0, y1

    def ozdoby(ctx):
        S, cz = ctx["S"], []
        Z["ctx"] = ctx
        # sierpy: łuk od lewego rogu przez wybrzuszenie do prawego rogu (punkty ikony po wyprostowaniu)
        for nazwa, pts in (("sierp gorny", [(358, 357), (380, 330), (420, 318), (455, 326), (478, 352)]),
                           ("sierp dolny", [(358, 410), (380, 437), (420, 448), (455, 440), (478, 414)])):
            pp = [[0.0, _r(S.y(y)), _r(S.x(x))] for x, y in BG.chaikin(pts, 2)]
            n = len(pp)
            b = [_r(max(0.008, S.d(13) * math.sin(math.pi * i / (n - 1)) ** 0.8)) for i in range(n)]
            cz.append({"typ": "loft", "nazwa": nazwa, "siatka": "Swiec_Sierpy", "punkty": pp, "a": 0.03, "b": b,
                       "n": 2.0, "segm": 8, "szer": (1, 0, 0), "konce": ["kopula", "kopula"], "kopula": 0.6,
                       "ton": "neon_sierp", "bez_decymacji": True})
        # linia grzbietu łęczyska (po stronie brzuśca, z dala od majdanu)
        sc, pr = ctx["sciezka"], ctx["promien"]
        for nazwa, zakres in (("grzbiet gorny", (0.05, 0.4)), ("grzbiet dolny", (0.6, 0.95))):
            t = np.array(ctx["t"]) / max(1e-6, ctx["t"][-1])
            idx = [i for i in range(len(sc)) if zakres[0] <= t[i] <= zakres[1]]
            if len(idx) < 3:
                continue
            pp = [[0.0, _r(sc[i][1]), _r(sc[i][0] + pr[i] * 0.88)] for i in idx]
            cz.append({"typ": "loft", "nazwa": nazwa, "siatka": "Swiec_Grzbiet", "punkty": pp, "a": 0.012, "b": 0.012,
                       "n": 2.0, "segm": 6, "szer": (1, 0, 0), "konce": ["kopula", "kopula"], "ton": "neon_grzbiet",
                       "bez_decymacji": True})
        return cz
    paleta = {"leczysko": "A9BCE0", "leczysko_jasne": "E6EFFF", "leczysko_ciemne": "6478A8", "leczysko_blysk": "F7FBFF",
              "owijka": "4A4E5C",
              "owijka_ciemna": "2A2C36", "cieciwa": "E8ECF6", "neon_sierp": "DCE6FF", "neon_grzbiet": "F2F6FF"}
    with _IkonyZWyniku():
        d = BB.luk("unique_ninja", k, 2.0, maska, cieciwa, y_chwytu=384.0, konce=("ikona", "ikona"),
                   pomin=((305, 368), (398, 455)), ozdoby=ozdoby, paleta=paleta, budzet=2600, grubosc=1.0, rmin=0.035,
                   tony=[{"ton": "leczysko_jasne", "kat": [45, 135]}, {"ton": "leczysko_blysk", "kat": [80, 100]},
                         {"ton": "leczysko_ciemne", "kat": [215, 325]}],
                   owijka={"od": 362, "do": 404, "ton": "owijka", "pas": "owijka_ciemna", "n": 5, "grubosc": 0.012},
                   cieciwa_r=0.012)
    for cz in d["czesci"]:
        if cz["nazwa"] == "cieciwa":
            cz["siatka"] = "Cieciwa"
        if cz["nazwa"] == "leczysko":
            # łęczysko na ikonie jest gładkie i zwęża się ku końcom — grubość z maski wygładzona mocniej (połysk
            # i obrys ikony dawały garby) i lekko zwężona od majdanu ku końcom
            n_ = len(cz["a"])
            for kl in ("a", "b"):
                v = np.array(cz[kl], float)
                v = BG.wygladz(np.r_[v[:1].repeat(3), v, v[-1:].repeat(3)], 7)[3:-3]
                t = np.abs(np.linspace(-1.0, 1.0, n_))
                cz[kl] = [_r(x * 0.85 * (1.0 - 0.3 * tt ** 1.5)) for x, tt in zip(v, t)]
    ctx = Z["ctx"]
    S = ctx["S"]
    zc = _r(S.x(ctx["x_c"]))
    gora = [0.0, _r(S.y(ctx["y0"])), zc]
    dol = [0.0, _r(S.y(ctx["y1"])), zc]
    srodek = [0.0, _r((gora[1] + dol[1]) / 2.0), zc]
    d["id"] = "unique_ninja"
    d["klucz"] = None
    d["siatki"] = {"unique_ninja": {"budzet": 2600}, "Cieciwa": {"budzet": 200},
                   "Swiec_Sierpy": {"budzet": 500, "neon": "DCE6FF"}, "Swiec_Grzbiet": {"budzet": 400, "neon": "F2F6FF"}}
    yg = S.y(ctx["yg"])
    efekty = {
        "id": "unique_ninja", "nazwa": "Łuk Nowiu", "set": "Ninja Księżycowego Cienia", "klasa": "zwiadowca",
        "rzadkosc": "unique", "kolor_efektu": "DDE6FF", "kolor_efektu2": "9FB4FF",
        "efekty": "aura,opad,puls,smuga,krytyk,pryzmat,swiatlo",
        "zaczepy": {
            "Efekt_Iskry": {"pos": [0.0, _r(yg), _r(zc * 0.3)], "rot": [0, 0, 0], "opis": "majdan: srebrny pył opada"},
            "Efekt_Orbita": {"pos": [0.0, _r(yg), 0.0], "rot": [0, 0, 0], "opis": "majdan: krąg srebrnych odłamków (krytyk)"},
            "Efekt_Smuga0": {"pos": dol, "rot": [0, 0, 0], "opis": "dół smugi: dolny koniec łęczyska"},
            "Efekt_Smuga1": {"pos": gora, "rot": [0, 0, 0], "opis": "góra smugi: górny koniec łęczyska"},
            "Cieciwa_Gora": {"pos": gora, "rot": [0, 0, 0], "opis": "górny zaczep cięciwy (koniec łęczyska)"},
            "Cieciwa_Dol": {"pos": dol, "rot": [0, 0, 0], "opis": "dolny zaczep cięciwy (koniec łęczyska)"},
            "Cieciwa_Srodek": {"pos": srodek, "rot": [0, 0, 0], "opis": "środek cięciwy w spoczynku (odciąga łapa)"},
        },
        "cieciwa": {"siatka": "Cieciwa", "gora": gora, "dol": dol, "srodek": srodek, "promien": 0.012,
                    "kolor": "E8ECF6", "swieci": True,
                    "opis": "cięciwa prosta w spoczynku; w grze dwa odcinki Gora–Srodek i Srodek–Dol, środek za łapą"},
        "czesci": {"Swiec_Sierpy": {"neon": "DCE6FF", "puls": 0.5},
                   "Swiec_Grzbiet": {"neon": "F2F6FF", "puls": 0.35}},
        "orbita": {"predkosc": 0}, "promien_efektu": 0.5,
        "budzet_czasteczek": {"wlasna_spoczynek": 10, "wlasna_ruch_max": 26, "inni": "połowa, bez PointLight",
                              "niska_jakosc": "same Swiec_"},
        "gra": {"w_grze": True, "klasa": "zwiadowca", "chwyt": "luk", "rodzaj": "luk", "poziom": 30, "cena": 0,
                "baza": {"bron": 12, "Luck": 8}, "krok": {"bron": 2, "Luck": 1}, "pula": POLA_UNIQUE,
                "kraina": None, "glowna": "unique_ninja", "kot": None},
    }
    d["efekty"] = efekty
    return d


# =========================================================================== katalog
BRONIE = {"unique_arcykot": arcykot, "unique_smok": smok, "unique_ninja": ninja}
NAZWY = {"unique_arcykot": "Kostur Czarnej Dziury (Kosmiczny Arcykot, Unique)",
         "unique_smok": "Miecz Gromu (Smoczy Rycerz Burzy, Unique)",
         "unique_ninja": "Łuk Nowiu (Ninja Księżycowego Cienia, Unique)"}
AKTORZY = {"unique_arcykot": {"aktor": "kot_mag", "chwyt": "drzewce", "klipy": ("idle", "chod", "atak"),
                              "atak": ("atak", 9), "spoczynek": ("idle", 0), "kamera": (-0.7, 0.2, 0.85)},
            "unique_smok": {"aktor": "kot_wojownik", "chwyt": "miecz", "klipy": ("idle_miecz", "chod", "atak"),
                            "atak": ("atak", 10), "spoczynek": ("idle_miecz", 0), "kamera": (-0.85, 0.24, 0.62)},
            "unique_ninja": {"aktor": "kot_zwiadowca", "chwyt": "luk", "klipy": ("idle_luk", "chod_luk", "atak_luk"),
                             "atak": ("atak_luk", 18), "spoczynek": ("idle_luk", 0), "kamera": (0.8, 0.22, 0.75)}}
# własne pochylenie w łapie (do_przodu, na_zewnatrz, skret, wlasny) — rodzajowe (0°, 5°) wkładało obieg planet w głowę
# Kota-Maga (−0,08 studa); przeszukanie siatki 300 pochyleń z punktami planet i wiru w całym obiegu (`pochylenie`):
# najmniejsza zmiana od rodzajowego z czystą kontrolą — broń odchylona 20° na zewnątrz i skręcona o −20°
POCHYLENIE = {"unique_arcykot": (0.0, 20.0, -20.0, 0.0),
              # Miecz Gromu: rodzajowe „miecz” wkładało szeroką klingę w głowę w ataku (−0,03) — przeszukanie siatki
              "unique_smok": (0.0, 10.0, 20.0, -30.0)}   # spoczynek +0,10, chód +0,18, atak +0,09, ziemia +0,35
KOT_KLASY = {"kot_mag": "Kot-Mag", "kot_wojownik": "Kot-Wojownik", "kot_zwiadowca": "Kot-Zwiadowca"}   # spoczynek +0,09, chód +0,09, atak +0,08, ziemia +0,12


def zarejestruj(bg=None):
    """Wpisy do katalogów bronie_gladkie (BRONIE, AKTORZY, NAZWY, POCHYLENIE) — w pamięci procesu."""
    bg = bg or BG
    for i, f in BRONIE.items():
        bg.BRONIE[i] = f
        bg.AKTORZY[i] = AKTORZY[i]
        bg.NAZWY[i] = NAZWY[i]
        if i in POCHYLENIE:
            bg.POCHYLENIE[i] = POCHYLENIE[i]
    return bg


# =========================================================================== bronie z efektami w grze
# Legendy Bagna i Dżungli (bronie_gladkie_legendy.py, Sonnet + kontrola Opusa, 3.12.2026): ich <id>_efekty.json nie
# mają sekcji „gra” (moduł legend może je przebudować) — dane przedmiotu gry są tutaj, chwyt kota z
# legendy_wdrozenie.json. Karol 3.12: „mogą od razu wchodzić do gry”. Pula kuźni swojej krainy jako legendary:
# Bagno Lv 11–20 (legenda Lv 20), Dżungla Lv 21–30 (legenda Lv 30); LICZBY ROBOCZE — wyżej niż epickie krainy.
GRA_LEGEND = {
    "legenda_krol_topieli": {"kraina": "bagno", "poziom": 20, "cena": 1900, "baza": {"bron": 7, "Strength": 5},
                             "krok": {"bron": 1, "Strength": 1}},
    "legenda_lowca_ognikow": {"kraina": "bagno", "poziom": 20, "cena": 1800, "baza": {"bron": 7, "Luck": 5},
                              "krok": {"bron": 1, "Luck": 1}},
    "legenda_arcydruid": {"kraina": "bagno", "poziom": 20, "cena": 2300, "baza": {"bron": 7, "Intelligence": 6},
                          "krok": {"bron": 1, "Intelligence": 1}},
    "legenda_pancernik": {"kraina": "dzungla", "poziom": 30, "cena": 3400, "baza": {"bron": 10, "Strength": 7},
                          "krok": {"bron": 1, "Strength": 1}},
    "legenda_jaguar": {"kraina": "dzungla", "poziom": 30, "cena": 3300, "baza": {"bron": 10, "Luck": 7},
                       "krok": {"bron": 1, "Luck": 1}},
    "legenda_kaplan_zacmienia": {"kraina": "dzungla", "poziom": 30, "cena": 4000, "baza": {"bron": 10, "Intelligence": 8},
                                 "krok": {"bron": 1, "Intelligence": 1}},
}


def _gra_legendy(id_):
    """Sekcja „gra” legendy z GRA_LEGEND i legendy_wdrozenie.json (klasa, rodzaj, chwyt kota) albo None."""
    if id_ not in GRA_LEGEND:
        return None
    p = os.path.join(WYNIK, "legendy_wdrozenie.json")
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as f:
        w = json.load(f).get(id_)
    if not w:
        return None
    c = w["chwyt"]
    g = dict(GRA_LEGEND[id_])
    g.update({"w_grze": True, "klasa": w["klasa"], "chwyt": c["rodzaj"], "rodzaj": w["rodzaj"], "glowna": id_,
              "kot": {"zaczep": c["zaczep"], "pos": list(c["pos"]), "rot": list(c["obrot"])},
              "ikona_plik": "swiat/postacie/wynik/bronie_gladkie/%s_ikona.png" % id_})
    from swiat.postacie import bronie_setow as BS
    g["pula"] = BS.KRAINY[g["kraina"]]["pula"]
    return g


def bronie_do_gry(tylko=None):
    """Bronie z efektami gotowe do gry — z plików wynik/bronie_gladkie/<id>_efekty.json, które mają sekcję „gra”
    z w_grze = true i GLB obok (Unique z tego modułu i legendy z bronie_gladkie_legendy.py — ten sam format, bez zmian
    w narzędziach). Czytają: bronie_klas_roblox.py (wgranie, akcesorium z wieloma siatkami i efektami),
    bronie_klas_sklep.py (katalog bronie_unique_sklep.json / legendy), swiat/stroje_proba/dane.py (przymierzalnia).
    Zwraca listę słowników: id, nazwa, glb, efekty (ścieżka JSON), dane (cały JSON)."""
    import glob
    wynik = []
    for sc in sorted(glob.glob(os.path.join(WYNIK, "*_efekty.json"))):
        with open(sc, encoding="utf-8") as f:
            d = json.load(f)
        if not d.get("gra") and _gra_legendy(d.get("id")):
            d["gra"] = _gra_legendy(d["id"])
        g = d.get("gra") or {}
        if not g.get("w_grze") or (tylko and d["id"] not in tylko):
            continue
        if not g.get("ikona_roblox"):                       # ikona 2D wgrana do Roblox (bronie_efekty_ikony.json, 3.12.2026)
            from swiat.postacie import bronie_efekty_ikony as BEI
            g["ikona_roblox"] = (BEI.ikony_roblox().get(d["id"]) or {}).get("obraz")
        glb = os.path.join(WYNIK, d["id"] + ".glb")
        if not os.path.isfile(glb):
            continue
        wynik.append({"id": d["id"], "nazwa": d["nazwa"], "glb": glb, "efekty": sc, "dane": d})
    return wynik


# =========================================================================== budowa, kontrola
def blender(opis, tmp):
    stary = BG.SKRYPT_BLENDERA
    BG.SKRYPT_BLENDERA = SKRYPT
    try:
        BG.blender(opis, tmp)
    finally:
        BG.SKRYPT_BLENDERA = stary


def _zapisz(nazwa, dane):
    with open(os.path.join(WYNIK, nazwa), "w", encoding="utf-8", newline="\n") as f:
        json.dump(dane, f, ensure_ascii=False, indent=1)


def _wczytaj(nazwa):
    p = os.path.join(WYNIK, nazwa)
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {}


def buduj(ids, tmp):
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    zarejestruj()
    os.makedirs(WYNIK, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    opisy = [BRONIE[i]() for i in ids]
    blender({"wyj": WYNIK, "tmp": tmp, "bronie": [{k: v for k, v in d.items() if k != "efekty"} for d in opisy]}, tmp)
    with open(os.path.join(tmp, "bronie_wynik.json"), encoding="utf-8") as f:
        wynik = json.load(f)
    koty = []
    for d in opisy:
        i = d["id"]
        zaczep, pos, rot = BG.korekta(i)
        d["efekty"]["gra"]["kot"] = {"zaczep": zaczep, "pos": [round(v, 4) for v in pos], "rot": [round(v, 3) for v in rot]}
        _zapisz(i + "_efekty.json", d["efekty"])
        w = AKTORZY[i]
        p, kosc, R0, t0, _kor = BG.kot_z_bronia(i, klipy=w["klipy"])
        pak = os.path.join(tmp, "kot_%s.json" % i)
        zapisz_json(pakiet([p]), pak)
        for poza, (klip, klatka) in (("spoczynek", w["spoczynek"]), ("atak", w["atak"])):
            koty.append({"plik_pakietu": pak, "id_modelu": p.id, "akcesorium": "bron_atrapa", "glb": wynik[i]["glb"],
                         "kosc": kosc, "R0": R0, "t0": t0, "klip": klip, "klatka": klatka, "kierunek": w["kamera"],
                         "tmp": tmp, "wyj": os.path.join(tmp, "%s_kot_%s.jpg" % (i, poza)), "rozmiar": 760})
    blender({"wyj": WYNIK, "tmp": tmp, "koty": koty}, tmp)
    for i in ids:
        with open(os.path.join(CACHE, i + "_punkty.json"), "w", encoding="utf-8") as f:
            json.dump(wynik[i]["punkty"], f)
        for nz in ("przod.png", "bok.png", "trzy_czwarte.png", "kot_spoczynek.jpg", "kot_atak.jpg"):
            shutil.copyfile(os.path.join(tmp, "%s_%s" % (i, nz)), os.path.join(CACHE, "%s_%s" % (i, nz)))
    return wynik


def punkty_kontroli(id_, punkty, katy=24):
    """(stałe, orbita): wierzchołki bryły głównej i Swiec_ (układ broni) oraz planet w całym obiegu (co 360/katy°
    wokół osi Efekt_Orbita) i Swiec_ z wirem w całym obrocie — planety obracane przez klienta też nie mogą wejść
    w kota."""
    import numpy as np
    with open(os.path.join(WYNIK, id_ + "_efekty.json"), encoding="utf-8") as f:
        ef = json.load(f)
    z = ef["zaczepy"]["Efekt_Orbita"]
    c = np.array(z["pos"], float)
    os_ = _rot(z["rot"]) @ np.array([0.0, 1.0, 0.0])
    stale, ruch = [], []
    for nazwa, P in punkty.items():
        P = np.asarray(P, float)
        cz = ef["czesci"].get(nazwa, {})
        if cz.get("orbita") or cz.get("wir"):
            for k in range(katy):
                a = 2 * math.pi * k / katy
                K = np.array([[0, -os_[2], os_[1]], [os_[2], 0, -os_[0]], [-os_[1], os_[0], 0]])
                R = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
                Q = (P - c) @ R.T + c
                ruch += Q[:: max(1, len(Q) // 60)].tolist()
        else:
            stale += P.tolist()
    return stale, ruch


def kontrola(id_, punkty):
    zarejestruj()
    stale, ruch = punkty_kontroli(id_, punkty)
    k1 = BG.kontrola(id_, stale)
    k2 = BG.kontrola(id_, ruch) if ruch else k1
    wynik = {}
    for kl in k1:
        a, b = k1[kl], k2[kl]
        wynik[kl] = dict(a, orbita_odstep=b["odstep"], orbita_bryla=b["bryla"], orbita_klatka=b["klatka"],
                         czysto=a["czysto"] and b["czysto"])
    return wynik


def szukaj_pochylenia(id_, n_pkt=900, pokaz=8):
    """Siatka pochyleń w łapie (do_przodu, na_zewnatrz, skret, wlasny), jak w bronie_gladkie_dzungla_mag — ze
    zbiorem punktów obejmującym obieg planet."""
    import itertools
    import numpy as np
    from swiat.postacie import chwyty as CH
    from swiat.postacie import pula_wojownika as PW
    KM = PW.KM
    zarejestruj()
    with open(os.path.join(CACHE, id_ + "_punkty.json"), encoding="utf-8") as f:
        punkty = json.load(f)
    stale, ruch = punkty_kontroli(id_, punkty, katy=12)
    P = np.asarray(stale + ruch, float)
    if len(P) > n_pkt:
        P = P[np.linspace(0, len(P) - 1, n_pkt).astype(int)]
    w = AKTORZY[id_]
    p, kosc, _R0, _t0, (zaczep, pos, _ob) = BG.kot_z_bronia(id_, klipy=w["klipy"])
    druga = ("LeftUpperArm", "LeftLowerArm", "LeftHand")
    br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] in BG.CIALO_KONTROLI + druga]
    klatki = []
    for kl in p.klipy:
        for f in range(0, kl.dlugosc + 1, 2 if kl.dlugosc > 40 else 1):
            klatki.append((kl.nazwa, KM._fk(p, KM._poza_klatki(p, kl, f))))
    baza = CH.POCHYLENIE_KOTA[w["chwyt"]][2]
    lapa = CH.RODZAJE[w["chwyt"]]["lapa"]
    wyniki = []
    for poch in itertools.product((0, 10, 20, 30), (0, 5, 10, 15, 20), (-20, 0, 20), (-60, -30, 0, 30, 60)):
        ob = CH.obrot_korekty(*poch, lapa=lapa)
        Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)
        Q = P @ Rs.T + ts
        naj, ziemia = {}, 9.0
        for nazwa, W in klatki:
            Rw, tw = W[kosc]
            Sx = Q @ np.asarray(Rw).T + np.asarray(tw)
            ziemia = min(ziemia, float(Sx[:, 1].min()))
            m = naj.get(nazwa, 9.0)
            for b in br:
                Rk, tk = W[b["kosc"]]
                m = min(m, float(PW._odleglosc(b, (Sx - np.asarray(tk)) @ np.asarray(Rk)).min()))
            naj[nazwa] = m
        odch = sum(abs(a - b) for a, b in zip(poch, tuple(baza) + (0.0,) * (4 - len(baza))))
        mn = min(naj.values()) if ziemia >= 0.0 else -9.0
        wyniki.append((round(mn, 3), odch, tuple(poch), {k: round(v, 3) for k, v in naj.items()}, round(ziemia, 3)))
    wyniki.sort(key=lambda t: (-min(t[0], 0.1), t[1]))
    for wy in wyniki[:pokaz]:
        print(wy)
    return wyniki


# =========================================================================== plansza
def plansza(id_, kontr, tr):
    """<id>_plansza.jpg: ikona (wycinek z arkusza) | model przód | model 3/4 | Kot-Mag spoczynek | Kot-Mag atak;
    pod spodem trójkąty, kontrola (z obiegiem planet), chwyt i wzór efektów."""
    from PIL import Image, ImageDraw
    fn, fb, fs = BG._czcionki()
    with open(os.path.join(WYNIK, id_ + "_efekty.json"), encoding="utf-8") as f:
        ef = json.load(f)
    K, KH, NAG = 440, 440, 44
    W, H = 5 * K, 70 + NAG + KH + 40 + 6 * 30 + 20
    im = Image.new("RGB", (W, H), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((18, 16), "%s — broń gładka z ikony + wzór efektów (propozycja)" % NAZWY[id_], font=fb,
            fill="#ffffff")
    kom = [("ikona z arkusza (%s)" % IKONY[id_][0], os.path.join(WYNIK, id_ + "_ikona.png")),
           ("model — przód", os.path.join(CACHE, id_ + "_przod.png")),
           ("model — 3/4", os.path.join(CACHE, id_ + "_trzy_czwarte.png")),
           ("%s — spoczynek (%s)" % (KOT_KLASY[AKTORZY[id_]["aktor"]], AKTORZY[id_]["spoczynek"][0]),
            os.path.join(CACHE, id_ + "_kot_spoczynek.jpg")),
           ("%s — atak (klatka %d)" % (KOT_KLASY[AKTORZY[id_]["aktor"]], AKTORZY[id_]["atak"][1]),
            os.path.join(CACHE, id_ + "_kot_atak.jpg"))]
    y0 = 70
    for c, (podpis, sc) in enumerate(kom):
        x0 = c * K
        dr.rounded_rectangle((x0 + 6, y0 - 8, x0 + K - 6, y0 + NAG + KH + 20), radius=10, fill="#2c2540")
        dr.text((x0 + 16, y0 - 4), podpis, font=fn, fill="#cfc6e6")
        ob = Image.open(sc)
        BG._wklej(im, ob.convert("RGBA") if ob.mode in ("RGBA", "P", "LA") else ob.convert("RGB"),
                  x0 + 12, y0 + NAG - 14, K - 24, KH + 20)
    stale = sum(v for k, v in tr.items() if not k.startswith("Orbita_"))
    orb = sum(v for k, v in tr.items() if k.startswith("Orbita_"))
    zaczep, pos, rot = BG.korekta(id_)
    swiec = ", ".join("%s #%s" % (k, v["neon"]) for k, v in ef["czesci"].items() if "neon" in v)
    linie = [
        "trójkąty: część stała %d (bryła %d + świecące %d), planety %d — %s" % (
            stale, tr[id_], stale - tr[id_], orb, ", ".join("%s %d" % (k, v) for k, v in tr.items())),
        "odstęp od ciała (%s; studa, ujemny = wchodzi): " % KOT_KLASY[AKTORZY[id_]["aktor"]] + ", ".join(
            "%s %+.2f (planety i wir w całym obiegu %+.2f)" % (k, v["odstep"], v["orbita_odstep"]) for k, v in kontr.items())
        + ", ziemia ≥ %+.2f" % min(v["ziemia"] for v in kontr.values()),
        "chwyt: %s, %s, obrót %s%s" % (
            AKTORZY[id_]["chwyt"], zaczep, tuple(round(v, 1) for v in rot),
            " (własne pochylenie %s)" % (POCHYLENIE[id_],) if id_ in POCHYLENIE else " (chwyt rodzaju)"),
        "świecące (Neon): " + swiec + " · krążące: %s · wir: %s" % (
            ", ".join(k for k, v in ef["czesci"].items() if v.get("orbita")) or "—",
            ", ".join(k for k, v in ef["czesci"].items() if v.get("wir")) or "—"),
        "zaczepy: %s · atrybuty: Rzadkosc=%s, KolorEfektu=#%s, KolorEfektu2=#%s" % (
            ", ".join(ef["zaczepy"]), ef["rzadkosc"], ef["kolor_efektu"], ef["kolor_efektu2"]),
        "efekty: %s · budżet: własna broń spoczynek %d cz./s, ruch do %d; u innych połowa, bez PointLight; niska "
        "jakość — same Swiec_" % (ef["efekty"], ef["budzet_czasteczek"]["wlasna_spoczynek"],
                                   ef["budzet_czasteczek"]["wlasna_ruch_max"]),
    ]
    for j, t in enumerate(linie):
        dr.text((18, y0 + NAG + KH + 36 + j * 30), t, font=fn, fill="#cfc6e6")
    cel = os.path.join(WYNIK, id_ + "_plansza.jpg")
    im.save(cel, quality=90)
    return cel


# =========================================================================== film efektów
def _klatki_filmu(id_, ef, fps=30, sek=5.0):
    """Parametry klatek: obrót broni (zamach), kąt orbity i wiru, puls Swiec_, smuga, pył (położenia w świecie),
    wybuch krytyka, barwa tęczy obwódki."""
    import numpy as np
    rng = np.random.default_rng(5)
    z = ef["zaczepy"]["Efekt_Orbita"]
    C = np.array(z["pos"], float)
    Rd = _rot(z["rot"])
    n_kl = int(fps * sek)

    def zamach(t):
        if t < 1.9:
            return 0.0
        if t < 2.2:
            return 55.0 * _smooth((t - 1.9) / 0.3)
        if t < 2.42:
            return 55.0 - 125.0 * _smooth((t - 2.2) / 0.22)
        if t < 3.4:
            return -70.0 + 70.0 * _smooth((t - 2.42) / 0.98)
        return 0.0
    pyl = []                                            # [ (urodzenie, czas życia, rodzaj, dane) ]
    klatki = []
    for i in range(n_kl):
        t = i / float(fps)
        rot = (0.0, -25.0 + 14.0 * t, -10.0 + zamach(t))
        M = _rot(rot)
        smuga = 2.2 <= t <= 2.95
        # wciąganie światła: drobinka co 3 klatki na skraju dysku, spiralą do dziury w 1,3 s (porusza się z bronią)
        if i % 3 == 0:
            pyl.append((t, 1.3, "wir", (rng.uniform(0, 2 * math.pi), rng.uniform(0.62, 0.78))))
        # gwiezdny pył za ruchem: 3 drobinki na klatkę w czasie zamachu (zostają w świecie)
        if 2.15 <= t <= 2.6:
            for _ in range(3):
                q = C + Rd @ np.array([rng.uniform(-0.45, 0.45), rng.uniform(-0.05, 0.08), rng.uniform(-0.45, 0.45)])
                v = rng.normal(0, 0.18, 3)
                pyl.append((t, rng.uniform(0.6, 1.0), "pyl", (M @ q, v)))
        if abs(t - 2.43) < 0.5 / fps:                  # krytyk: wybuch drobinek z głowicy
            for _ in range(22):
                kier = rng.normal(0, 1, 3)
                kier /= np.linalg.norm(kier)
                pyl.append((t, 0.7, "pyl", (M @ C, kier * rng.uniform(1.2, 2.2))))
        stan = []
        zywe = []
        for (t0, zycie, rodzaj, dane) in pyl:
            u = (t - t0) / zycie
            if u < 0 or u > 1:
                continue
            zywe.append((t0, zycie, rodzaj, dane))
            if rodzaj == "wir":
                th0, r0 = dane
                r = r0 * (1 - u) + 0.12 * u
                th = th0 - 2.6 * u
                p = M @ (C + Rd @ np.array([r * math.cos(th), 0.05, r * math.sin(th)]))
                stan.append([float(p[0]), float(p[1]), float(p[2]), round(0.02 * (0.4 + 0.6 * (1 - u)), 4)])
            else:
                p0, v = dane
                p = p0 + v * (t - t0) * (1 - 0.5 * u)
                stan.append([float(p[0]), float(p[1]), float(p[2]), round(0.026 * (1 - u) ** 0.7, 4)])
        pyl = zywe
        klatki.append({"bron_rot": rot, "orbita": ef["orbita"]["predkosc"] * t, "wir": 40.0 * t,
                       "puls": {"Swiec_Pierscien": 1.0 + 0.6 * math.sin(2 * math.pi * t / 1.6),
                                "Swiec_Ramiona": 1.0 + 0.25 * math.sin(2 * math.pi * t / 2.4 + 1.0),
                                "Swiec_Gwiazdy": max(0.2, 1.0 + 0.8 * math.sin(2 * math.pi * t / 0.7 + 2.0))},
                       "smuga": smuga, "pyl": stan,
                       "wybuch": round(0.15 + 0.75 * _smooth((t - 2.42) / 0.3), 3) if 2.42 <= t <= 2.75 else 0,
                       "tecza": t / 3.0, "kamera_kat": 6.0 * math.sin(t * 0.6)})
    n_pyl = max(len(k["pyl"]) for k in klatki)
    for k in klatki:
        k["pyl"] = k["pyl"] + [None] * (n_pyl - len(k["pyl"]))
    return klatki, n_pyl


def film_efektow(id_, fps=30, sek=5.0, rozmiar=640):
    """<id>_film.mp4: klatki z Blendera (piękne + maska świecenia), bloom w cv2, kodowanie ffmpeg (H.264)."""
    import cv2
    import numpy as np
    with open(os.path.join(WYNIK, id_ + "_efekty.json"), encoding="utf-8") as f:
        ef = json.load(f)
    klatki, n_pyl = _klatki_filmu(id_, ef, fps, sek)
    kepler = {}
    r_min = min(v["promien"] for k, v in ef["czesci"].items() if k.startswith("Orbita_"))
    for k, v in ef["czesci"].items():
        if k.startswith("Orbita_"):
            kepler[k] = (r_min / v["promien"]) ** 1.5 if ef["orbita"].get("kepler") else 1.0
    z = ef["zaczepy"]
    kl_dir = tempfile.mkdtemp(prefix="film_unique_")
    try:
        opis = {"wyj": kl_dir, "film": {
            "glb": os.path.join(WYNIK, id_ + ".glb"), "wyj": kl_dir, "fps": fps, "rozmiar": rozmiar,
            "rozmiar_maski": rozmiar // 2, "klatki": klatki, "pyl_n": n_pyl,
            "neony": {k: v["neon"] for k, v in ef["czesci"].items() if "neon" in v}, "sila_neonu": 0.9,
            "orbita": {"pos": z["Efekt_Orbita"]["pos"],
                       "os": (_rot(z["Efekt_Orbita"]["rot"]) @ [0.0, 1.0, 0.0]).tolist(), "mnoznik": kepler},
            "wir": [k for k, v in ef["czesci"].items() if v.get("wir")],
            "smuga": [z["Efekt_Smuga0"]["pos"], z["Efekt_Smuga1"]["pos"]], "smuga_dl": 9,
            "kolor_smugi": ["FFC2A8", "5B32D6"], "kolor_pylu": "FFF0C0", "kolor_wybuchu": "C9A0FF",
            "pryzmat": ef["rzadkosc"] == "unique",
            "kamera": (0.12, 0.1, 1.0), "margines": 1.3, "tlo_gora": "2B2456", "tlo_dol": "0C0A1C"}}
        p = os.path.join(kl_dir, "opis.json")
        blender(opis, kl_dir)
        wyj = os.path.join(kl_dir, "z")
        os.makedirs(wyj, exist_ok=True)
        for i in range(len(klatki)):
            B_ = cv2.imread(os.path.join(kl_dir, "k%04d.png" % i), cv2.IMREAD_COLOR).astype(np.float32) / 255.0
            G = cv2.imread(os.path.join(kl_dir, "g%04d.png" % i), cv2.IMREAD_COLOR).astype(np.float32) / 255.0
            G = cv2.resize(G, (B_.shape[1], B_.shape[0]), interpolation=cv2.INTER_LINEAR)
            G *= 0.6
            bloom = (0.5 * cv2.GaussianBlur(G, (0, 0), 4) + 0.45 * cv2.GaussianBlur(G, (0, 0), 13)
                     + 0.35 * cv2.GaussianBlur(G, (0, 0), 34))
            out = 1.0 - (1.0 - B_) * (1.0 - np.clip(bloom, 0, 1))
            cv2.imwrite(os.path.join(wyj, "%04d.png" % i), (np.clip(out, 0, 1) * 255).astype(np.uint8))
        cel = os.path.join(WYNIK, id_ + "_film.mp4")
        ff = shutil.which("ffmpeg") or "ffmpeg"
        r = subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(wyj, "%04d.png"),
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-movflags", "+faststart", cel],
                           capture_output=True)
        if r.returncode != 0:
            raise SystemExit("ffmpeg: " + r.stderr.decode("utf-8", "replace")[-500:])
        shutil.copyfile(os.path.join(wyj, "%04d.png" % int(len(klatki) * 0.49)), os.path.join(CACHE, id_ + "_film_klatka.png"))
        print("film: %.1f MB, %d klatek" % (os.path.getsize(cel) / 1e6, len(klatki)))
        return cel
    finally:
        shutil.rmtree(kl_dir, ignore_errors=True)


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    co = argv[0] if argv else "wszystko"
    ids = argv[argv.index("--tylko") + 1].split(",") if "--tylko" in argv else list(BRONIE)
    t0 = time.time()
    if co == "analiza":
        pod = os.path.join(CACHE, "unique_arcykot_analiza.png")
        os.makedirs(CACHE, exist_ok=True)
        w = analiza_arcykota(podglad=pod)
        print(json.dumps({k: v for k, v in w.items() if k not in ("drzewce", "kontur_galaktyki")}, indent=1))
        print("podgląd:", pod)
        return 0
    if co == "pochylenie":
        for i in ids:
            print(i)
            szukaj_pochylenia(i)
        return 0
    if co == "film":
        for i in ids:
            print("film:", os.path.relpath(film_efektow(i), REPO))
        print("%.0f s" % (time.time() - t0))
        return 0
    with tempfile.TemporaryDirectory(prefix="gladkie_unique_") as tmp:
        wynik = buduj(ids, tmp)
        kontr, tr = _wczytaj("unique_kontrola.json"), _wczytaj("unique_trojkaty.json")
        for i in ids:
            kontr[i] = kontrola(i, wynik[i]["punkty"])
            tr[i] = wynik[i]["trojkaty"]
            print(i, tr[i], "razem", sum(tr[i].values()))
            for k, v in kontr[i].items():
                print("  %-6s odstęp %+.3f (%s, kl. %d), orbita %+.3f (%s), ziemia %+.3f%s" % (
                    k, v["odstep"], v["bryla"], v["klatka"], v["orbita_odstep"], v["orbita_bryla"], v["ziemia"],
                    "" if v["czysto"] else "  UWAGA"))
        _zapisz("unique_kontrola.json", kontr)
        _zapisz("unique_trojkaty.json", tr)
        if co == "wszystko":
            for i in ids:
                print("plansza:", os.path.relpath(plansza(i, kontr[i], tr[i]), REPO))
    print("%.0f s" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
