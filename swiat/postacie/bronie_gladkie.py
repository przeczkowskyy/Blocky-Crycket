# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — broń kota modelowana w Blenderze z ikony UI: gładka, czysta, kreskówkowa (Karol 3.12.2026: „bronie
są dosyć słabo wymodelowane, nie są gładkie i clean”; metoda „Blender porządnie, za darmo”). Status: propozycja —
próba na trzech broniach Bagna (Miecz z Huby, Łuk Rechotka, Kostur Zarodników); po akceptacji ta sama metoda dla reszty.

Metoda (jedna dla wszystkich broni):
  1. Ikona z UI (assets/processed/ZestawyIkony/<klucz>.png) prostowana: oś główna sylwetki (PCA maski alfa) pionowo,
     sztych / głowica w górę — `ikona()`. Piksel → stud: długość broni z ikony × skala, punkt chwytu = (0, 0, 0).
  2. Części płaskie (klinga, łęczysko łuku) mają KONTUR Z IKONY: maska koloru → krawędzie wiersz po wierszu
     (`profil_szerokosci`, krawędzie zasłonięte przez ozdoby wypełnia prosta dopasowana do odsłoniętych) albo szkielet
     maski (`szkielet`, Zhang–Suen) z promieniem z transformaty odległości — linia środkowa i grubość łęczyska,
     drzewca kostura i gałązek są z ikony, potem wygładzone.
  3. Części okrągłe i miękkie budują profile, nie prostopadłościany: `loft` (superelipsa przeciągnięta wzdłuż linii —
     klinga z grzbietem, rękojeść, kłoda jelca, łęczysko, drzewce), `obrot` (profil obrotowy — huby, kapelusze grzybów,
     trzony), `kule` (metaballe — żaba, kępki mchu).
  4. Wykończenie (Blender, bronie_gladkie_blender.py): gładkie cieniowanie, Weighted Normal, zaokrąglone końce, budżet
     trójkątów przez Decimate część po części, kolor = czyste plamy 2–3 tonów na materiał z ikony (tekstura-paleta
     jak w bibliotece: jedna siatka, jeden materiał). Kontur komiksowy to tylko efekt renderu plansz (jak w całej grze).
  5. Chwyt: (0, 0, 0) w środku pięści, rękojeść przechodzi przez łapę w połowie swojej długości; obrót w łapie daje
     rodzaj chwytu (chwyty.py, ta sama korekta, z której liczone są klipy walki) — `kontrola()` liczy broń z siatki
     względem ciała kota w spoczynku, chodzie i ataku jego klasy (aktorzy walki: kot_wojownik, kot_zwiadowca, Kot-Mag).

    python -B swiat/postacie/bronie_gladkie.py analiza          # ikony → kontury i szkielety (podgląd PNG, bez Blendera)
    python -B swiat/postacie/bronie_gladkie.py buduj            # Blender: GLB do wynik/bronie_gladkie/ + rendery
    python -B swiat/postacie/bronie_gladkie.py kontrola         # broń z siatki vs ciało kota, klatka po klatce
    python -B swiat/postacie/bronie_gladkie.py plansze          # plansze do oceny (ikona | przód | bok | 3/4 | kot)
    python -B swiat/postacie/bronie_gladkie.py wszystko         # buduj + kontrola + plansze + kopia GLB do bronie_bagna
    (--tylko id1,id2)

Wyniki: swiat/postacie/wynik/bronie_gladkie/<id>.glb (+ _plansza.jpg, _zblizenie.jpg, _kontrola.json, trojkaty.json);
GLB zastępuje wynik/bronie_<kraina>/przedmioty/<id>.glb (bronie_setow.po_przebudowie kopiuje gładkie wersje, więc
przebudowa krainy ich nie nadpisze), a bronie_setow.ekwipunek_json bierze chwyt z korekta() niżej.

JAK DODAĆ NOWĄ BROŃ (reszta Bagna i Dżungli, legendy, Unique, tarcze):
  1. Funkcja budowy `<nazwa>()` jak miecz_z_huby / luk_rechotka / kostur_zarodnikow: `ikona(klucz)` → maski koloru
     (`maska`, `plamy`, `najwieksza`) → kontur (`krawedzie_konturu` + `prosta_ransac` dla płaskich części zasłoniętych
     ozdobami, `profil_szerokosci`, środek pasa wiersz po wierszu dla drzewców i łęczysk) → `Skala` (długość broni
     w studach, chwyt (0, 0, 0) w środku pięści, w połowie rękojeści / na majdanie / ok. 40% drzewca) → części `loft`,
     `obrot`, `kule` (opis formatu: bronie_gladkie_blender.py) z tonami palety (2–3 tony na materiał, kolory z ikony:
     k-średnie z fragmentu ikony). Budżet 1,5–4 tys. trójkątów; części z pasami koloru (pierścienie hub, kropki)
     z "bez_decymacji": True, żeby Decimate nie poszarpał plam.
  2. Wpisy w BRONIE (id → funkcja), NAZWY, AKTORZY (aktor walki klasy, chwyt z chwyty.py, klipy spoczynku, chodu
     i ataku, klatka ataku = CHWILE aktora, kierunek kamery kota).
  3. `python -B swiat/postacie/bronie_gladkie.py wszystko --tylko <id>` → obejrzeć planszę i zbliżenie, porównać
     z ikoną, poprawić. Kontrola musi być czysta (odstęp ≥ 0 w spoczynku, chodzie i ataku, ziemia ≥ 0); gdy szeroka
     broń wchodzi w głowę — własne pochylenie w POCHYLENIE (przeszukać siatkę pochyleń jak dla Miecza z Huby).
  4. Wdrożenie: `python -B swiat/postacie/bronie_<kraina>.py --ekwipunek` (GLB i chwyt do ekwipunek.json),
     `python -B swiat/postacie/bronie_klas_sklep.py`, `python -B swiat/stroje_proba/dane.py` i `zbuduj.py --skrypty`
     (chwyt w przymierzalni i walce), `bronie_klas_roblox.py wgraj --tylko <id> --nowa-wersja` i `wstaw --tylko <id>`,
     próba Play: `swiat/test_walki2/testy/proba_broni_play.py --partia gladkie` (dopisać broń do partii).
Czas na broń przy gotowej metodzie: ok. 30–45 min (analiza ikony 10 min, strojenie kształtu i kolorów 2–4 przebiegi
po kilka sekund Blendera, kontrola i plansza) — pierwsze trzy z budową narzędzia ok. 3 h.
"""
import json
import math
import os
import shutil
import subprocess
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

WYNIK = os.path.join(TU, "wynik", "bronie_gladkie")
SKRYPT_BLENDERA = os.path.join(TU, "bronie_gladkie_blender.py")
FOLDER_IKON = os.path.join(REPO, "assets", "processed", "ZestawyIkony")
N_IKONY = 760                     # płótno wyprostowanej ikony (px); ikona skalowana do 512 px przed obrotem


# =========================================================================== ikona → kontury i szkielety
def ikona(klucz, czubek=(1.0, -1.0)):
    """Wyprostowana ikona: RGBA N×N, oś główna sylwetki pionowo, czubek (kierunek `czubek` w obrazie) w górę."""
    import cv2
    import numpy as np
    from PIL import Image
    im = np.array(Image.open(os.path.join(FOLDER_IKON, klucz + ".png")).convert("RGBA"))
    if im.shape[0] != 512:
        im = cv2.resize(im, (512, 512), interpolation=cv2.INTER_CUBIC)
    ys, xs = np.nonzero(im[..., 3] > 128)
    P = np.stack([xs, ys], 1).astype(float)
    c = P.mean(0)
    _w, v = np.linalg.eigh(np.cov((P - c).T))
    ax = v[:, 1]
    if np.dot(ax, czubek) < 0:
        ax = -ax
    M = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), float(np.degrees(np.arctan2(ax[1], ax[0])) + 90), 1.0)
    M[0, 2] += N_IKONY / 2 - c[0]
    M[1, 2] += N_IKONY / 2 - c[1]
    return cv2.warpAffine(im, M, (N_IKONY, N_IKONY), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))


def hsv(im):
    """H (0–360), S, V (0–1) pikseli RGBA."""
    import cv2
    import numpy as np
    h = cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    return h[..., 0] * 360.0 / 256.0, h[..., 1] / 255.0, h[..., 2] / 255.0


def maska(im, h=None, s=None, v=None, alfa=128, okno=None, domknij=0, otworz=0):
    """Maska pikseli o barwie w zakresach (h: (od, do) w stopniach, może przechodzić przez 0; s, v: (od, do)),
    w oknie (x0, y0, x1, y1), z domknięciem / otwarciem morfologicznym (promień w px)."""
    import cv2
    import numpy as np
    H, S, V = hsv(im)
    m = im[..., 3] >= alfa
    if h is not None:
        m &= ((H >= h[0]) & (H <= h[1])) if h[0] <= h[1] else ((H >= h[0]) | (H <= h[1]))
    if s is not None:
        m &= (S >= s[0]) & (S <= s[1])
    if v is not None:
        m &= (V >= v[0]) & (V <= v[1])
    if okno is not None:
        o = np.zeros_like(m)
        x0, y0, x1, y1 = okno
        o[y0:y1, x0:x1] = True
        m &= o
    m = m.astype(np.uint8)
    if domknij:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * domknij + 1, 2 * domknij + 1))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
    if otworz:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * otworz + 1, 2 * otworz + 1))
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    return m.astype(bool)


def najwieksza(m):
    """Największa spójna składowa maski."""
    import cv2
    import numpy as np
    n, lab, st, _c = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    if n <= 1:
        return m
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return lab == i


def plamy(m, min_pole=40):
    """Składowe maski: [(środek x, y, pole, (x0, y0, w, h))] od największej."""
    import cv2
    import numpy as np
    n, lab, st, c = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    w = [(float(c[i][0]), float(c[i][1]), int(st[i, cv2.CC_STAT_AREA]), tuple(int(x) for x in st[i, :4]))
         for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= min_pole]
    return sorted(w, key=lambda t: -t[2])


def profil_szerokosci(m, y0, y1, okno_x=None, tol=3.0, zewnatrz=False):
    """Krawędzie maski wiersz po wierszu: (ys, xl, xr) dla y0…y1. Wiersze, w których krawędź odstaje od prostej
    dopasowanej do czystych wierszy o więcej niż `tol` px, dostają wartość z prostej. zewnatrz=False: ozdoba
    ZASŁANIA krawędź (maska węższa — liczy się obwiednia zewnętrzna); zewnatrz=True: ozdoba w kolorze maski WYSTAJE
    poza krawędź (maska szersza — liczy się obwiednia wewnętrzna)."""
    import numpy as np
    ys, L, R = [], [], []
    for y in range(y0, y1 + 1):
        xs = np.nonzero(m[y])[0]
        if okno_x is not None:
            xs = xs[(xs >= okno_x[0]) & (xs <= okno_x[1])]
        if len(xs) < 3:
            continue
        ys.append(y)
        L.append(float(xs.min()))
        R.append(float(xs.max()))
    ys, L, R = np.array(ys, float), np.array(L), np.array(R)

    def prosta(v, znak):
        # odporna prosta: krawędź zaburzona leży zawsze po jednej stronie (znak), więc bierzemy obwiednię z drugiej
        if zewnatrz:
            znak = -znak
        prog = np.percentile(v * znak, 35)
        ok = (v * znak) >= prog - tol
        a, b = np.polyfit(ys[ok], v[ok], 1)
        for _ in range(6):
            r = v - (a * ys + b)
            ok = (r * znak) >= -tol
            if ok.sum() < 5:
                break
            a, b = np.polyfit(ys[ok], v[ok], 1)
        return a * ys + b
    Lp, Rp = prosta(L, -1.0), prosta(R, 1.0)
    L2 = np.where(np.abs(L - Lp) > tol, Lp, L)
    R2 = np.where(np.abs(Rp - R) > tol, Rp, R)
    return ys, L2, R2


def krawedzie_konturu(im, y0, y1, xc, prog_v=0.13, run=3):
    """Krawędzie przedmiotu wiersz po wierszu z czarnego konturu ikony: od `xc` w lewo i w prawo do pierwszego ciemnego
    pasa (V < prog_v, co najmniej `run` px); krawędź = środek konturu. Zwraca (ys, L, R) — surowe."""
    import numpy as np
    _H, _S, V = hsv(im)
    ys, L, R = [], [], []
    for y in range(y0, y1 + 1):
        ciemne = (V[y] < prog_v) | (im[y, :, 3] < 128)
        xl = xr = None
        for x in range(int(xc), 2, -1):
            if ciemne[x - run + 1:x + 1].all():
                xl = x - run + 1
                xl -= (np.argmax(~ciemne[:xl][::-1]) if (~ciemne[:xl]).any() else 0) // 2
                break
        for x in range(int(xc), im.shape[1] - 3):
            if ciemne[x:x + run].all():
                xr = x
                xr += (np.argmax(~ciemne[x:]) if (~ciemne[x:]).any() else 0) // 2
                break
        if xl is not None and xr is not None:
            ys.append(y)
            L.append(float(xl))
            R.append(float(xr))
    return np.array(ys, float), np.array(L), np.array(R)


def prosta_ransac(ys, v, tol=2.5, proby=400, ziarno=7):
    """Prosta v = a·y + b popierana przez najwięcej wierszy (odporna na zaburzenia w obie strony)."""
    import numpy as np
    rng = np.random.default_rng(ziarno)
    best, best_ok = None, None
    for _ in range(proby):
        i, j = rng.choice(len(ys), 2, replace=False)
        if abs(ys[i] - ys[j]) < 8:
            continue
        a = (v[j] - v[i]) / (ys[j] - ys[i])
        b = v[i] - a * ys[i]
        ok = np.abs(v - (a * ys + b)) < tol
        if best_ok is None or ok.sum() > best_ok.sum():
            best, best_ok = (a, b), ok
    a, b = np.polyfit(ys[best_ok], v[best_ok], 1)
    return a, b, best_ok


def wygladz(v, okno=5):
    import numpy as np
    v = np.asarray(v, float)
    if len(v) < 3 or okno < 2:
        return v
    k = np.ones(okno) / okno
    p = np.pad(v, (okno // 2, okno - 1 - okno // 2), mode="edge")
    return np.convolve(p, k, mode="valid")


def chaikin(pts, n=2, zamkniety=False):
    import numpy as np
    P = np.asarray(pts, float)
    for _ in range(n):
        Q = []
        rng = range(len(P)) if zamkniety else range(len(P) - 1)
        for i in rng:
            a, b = P[i], P[(i + 1) % len(P)]
            Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        if not zamkniety:
            Q = [P[0]] + Q + [P[-1]]
        P = np.array(Q)
    return P


def przepr(pts, krok):
    """Ponowne próbkowanie łamanej co `krok` (długość łuku)."""
    import numpy as np
    P = np.asarray(pts, float)
    d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = max(2, int(round(d[-1] / krok)) + 1)
    t = np.linspace(0.0, d[-1], n)
    return np.stack([np.interp(t, d, P[:, i]) for i in range(P.shape[1])], 1)


def _zhang_suen(m):
    """Szkielet maski (Zhang–Suen, numpy)."""
    import numpy as np
    I = np.pad(m.astype(np.uint8), 1)
    while True:
        zmiana = False
        for krok in (0, 1):
            P2, P3, P4 = I[:-2, 1:-1], I[:-2, 2:], I[1:-1, 2:]
            P5, P6, P7 = I[2:, 2:], I[2:, 1:-1], I[2:, :-2]
            P8, P9 = I[1:-1, :-2], I[:-2, :-2]
            sasiedzi = [P2, P3, P4, P5, P6, P7, P8, P9]
            B = sum(x.astype(np.int32) for x in sasiedzi)
            A = sum(((sasiedzi[i] == 0) & (sasiedzi[(i + 1) % 8] == 1)).astype(np.int32) for i in range(8))
            if krok == 0:
                c1, c2 = P2 * P4 * P6, P4 * P6 * P8
            else:
                c1, c2 = P2 * P4 * P8, P2 * P6 * P8
            usun = (I[1:-1, 1:-1] == 1) & (B >= 2) & (B <= 6) & (A == 1) & (c1 == 0) & (c2 == 0)
            if usun.any():
                I[1:-1, 1:-1][usun] = 0
                zmiana = True
        if not zmiana:
            break
    return I[1:-1, 1:-1].astype(bool)


def szkielet(m, min_galaz=12):
    """Szkielet maski jako graf: (ścieżki [[(x, y), …]], promienie [[r, …]]) — ścieżki między węzłami (końce,
    rozwidlenia), krótkie odrosty < min_galaz px usunięte; promień = odległość od krawędzi maski (px)."""
    import cv2
    import numpy as np
    sk = _zhang_suen(m)
    dist = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    pkt = set(zip(*np.nonzero(sk)))                       # (y, x)

    def sas(p):
        y, x = p
        return [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and (y + dy, x + dx) in pkt]

    for _ in range(4):                                    # przycinanie krótkich odrostów
        wezly = {p for p in pkt if len(sas(p)) != 2}
        konce = [p for p in pkt if len(sas(p)) == 1]
        usun = set()
        for k in konce:
            sciezka, poprz, p = [k], None, k
            while True:
                n = [q for q in sas(p) if q != poprz and q not in sciezka]
                if len(n) != 1 or p in wezly and p != k:
                    break
                poprz, p = p, n[0]
                sciezka.append(p)
                if len(sciezka) > min_galaz:
                    break
            if len(sciezka) <= min_galaz and len(sas(p)) > 2:
                usun.update(sciezka[:-1])
        if not usun:
            break
        pkt -= usun
    wezly = {p for p in pkt if len(sas(p)) != 2}
    sciezki, odwiedzone = [], set()
    for w in wezly:
        for n in sas(w):
            if (w, n) in odwiedzone:
                continue
            s, poprz, p = [w, n], w, n
            while p not in wezly:
                nn = [q for q in sas(p) if q != poprz and q not in s]
                if not nn:
                    break
                poprz, p = p, nn[0]
                s.append(p)
            odwiedzone.add((w, s[1]))
            odwiedzone.add((s[-1], s[-2]))
            sciezki.append(s)
    wynik = []
    for s in sciezki:
        xy = [(float(x), float(y)) for y, x in s]
        wynik.append((xy, [float(dist[y, x]) for y, x in s]))
    return wynik


def najdluzsza(sciezki):
    """Najdłuższa droga w grafie ścieżek szkieletu: (punkty, promienie)."""
    import itertools
    wezly = {}
    for i, (xy, _r) in enumerate(sciezki):
        for k in (xy[0], xy[-1]):
            wezly.setdefault((round(k[0]), round(k[1])), []).append(i)

    def dl(xy):
        return sum(math.dist(xy[j], xy[j + 1]) for j in range(len(xy) - 1))
    najl, best = -1.0, None
    konce = [k for k, v in wezly.items() if len(v) == 1]
    for a, b in itertools.combinations(konce, 2):       # małe grafy: przeszukanie w głąb
        stos = [(a, [], frozenset())]
        while stos:
            w, droga, uzyte = stos.pop()
            if w == b and droga:
                d = sum(dl(sciezki[i][0]) for i in droga)
                if d > najl:
                    najl, best = d, (droga, a)
                continue
            for i in wezly.get(w, []):
                if i in uzyte:
                    continue
                xy = sciezki[i][0]
                k0, k1 = (round(xy[0][0]), round(xy[0][1])), (round(xy[-1][0]), round(xy[-1][1]))
                nast = k1 if k0 == w else k0
                stos.append((nast, droga + [i], uzyte | {i}))
    if best is None:
        i = max(range(len(sciezki)), key=lambda j: dl(sciezki[j][0]))
        return sciezki[i]
    droga, start = best
    P, R, w = [], [], start
    for i in droga:
        xy, r = sciezki[i]
        if (round(xy[0][0]), round(xy[0][1])) != w:
            xy, r = xy[::-1], r[::-1]
        P += xy if not P else xy[1:]
        R += r if not R else r[1:]
        w = (round(xy[-1][0]), round(xy[-1][1]))
    return P, R


# =========================================================================== przeliczenie piksel → stud
class Skala:
    """Piksel wyprostowanej ikony → układ broni: X = (x − gx)·s, Y = (gy − y)·s (Z z modelu, nie z ikony)."""

    def __init__(self, s, gx, gy):
        self.s, self.gx, self.gy = float(s), float(gx), float(gy)

    def x(self, x):
        return (float(x) - self.gx) * self.s

    def y(self, y):
        return (self.gy - float(y)) * self.s

    def d(self, px):
        return float(px) * self.s

    def p(self, x, y, z=0.0):
        return [round(self.x(x), 4), round(self.y(y), 4), round(float(z), 4)]


OBRYS_PX = 5.0         # połowa grubości czarnego konturu ikony: krawędź przedmiotu leży w środku konturu


def _r(v, n=4):
    return round(float(v), n)


# =========================================================================== WOJOWNIK: Miecz z Huby
def miecz_z_huby():
    """Klinga z szarobrązowej deski (kontur z ikony, grzbiet, słoje), pięć hub z ikony (profil obrotowy: kremowy spód
    i brzeg, brązowe pasy na wierzchu), omszała kłoda zamiast jelca (kępki mchu z maski ikony), gruba rękojeść z kory
    rozszerzona ku dołowi, z sękiem i łatą mchu. Chwyt w połowie widocznej rękojeści."""
    import numpy as np
    im = ikona("Bron_Bagno2_Wojownik")
    alfa = im[..., 3] > 128
    ys_all = np.nonzero(alfa.any(1))[0]
    y_czubek, y_dol = int(ys_all.min()), int(ys_all.max())
    szer = alfa.sum(1)
    # jelec (kłoda) = wiersze, w których sylwetka jest szeroka, poniżej klingi
    # (ostatni ciągły pas szerokich wierszy — wyżej szerokie są huby)
    pasy, w_pasie = [], False
    for y in range(y_czubek, y_dol):
        if szer[y] > 160 and not w_pasie:
            pasy.append([y, y])
        if szer[y] > 160:
            pasy[-1][1] = y
        w_pasie = szer[y] > 160
    yj0, yj1 = pasy[-1][0] - 5, pasy[-1][1] + 5
    yr0 = yj1 + 1                                             # rękojeść od dołu kłody do końca
    # skala: widoczna rękojeść = 0,64 studa (pięść kota 0,4 + po 0,12 z obu stron), chwyt w jej połowie
    s = 0.64 / float(y_dol - yr0)
    yg = (yr0 + y_dol) / 2.0
    xs_g = np.nonzero(alfa[int(yg)])[0]
    S = Skala(s, (xs_g.min() + xs_g.max()) / 2.0, yg)

    # ---------------- klinga: kontur z maski koloru (deska), krawędzie zasłonięte hubami z prostych
    klinga = maska(im, h=(5, 45), s=(0.08, 0.5), v=(0.28, 1.0), okno=(290, 60, 450, yj0 + 6), domknij=3)
    klinga = najwieksza(klinga)
    huby = maska(im, h=(3, 22), s=(0.45, 0.75), v=(0.25, 0.75), domknij=4, otworz=2)
    lista_hub = [h for h in plamy(huby, 300) if h[1] < yj0]
    y_bark = min(h[3][1] for h in lista_hub) - 4                # najwyższa huba: do niej grot ma czysty kontur
    # krawędzie z czarnego konturu: grot (nad hubami) wprost, deska — prosta RANSAC (huby zasłaniają krawędź)
    xs_cz = np.nonzero(alfa[y_czubek + 10])[0]
    xc0 = float(xs_cz.min() + xs_cz.max()) / 2.0               # oś klingi (ikona wyprostowana: pionowa)
    ys_k, L_k, R_k = krawedzie_konturu(im, y_czubek + 2, yj0, xc0)
    dol = ys_k >= y_bark
    aL, bL, _ok = prosta_ransac(ys_k[dol], L_k[dol])
    aR, bR, _ok = prosta_ransac(ys_k[dol], R_k[dol])
    gora = ~dol
    ys = np.r_[ys_k[gora], np.arange(y_bark, yj0 + 1, dtype=float)]
    L = np.r_[L_k[gora], aL * np.arange(y_bark, yj0 + 1) + bL]
    R = np.r_[R_k[gora], aR * np.arange(y_bark, yj0 + 1) + bR]
    L, R = wygladz(L, 9), wygladz(R, 9)
    srodek_klingi = float(np.median((L + R)[-80:] / 2.0))
    # loft od wnętrza kłody do czubka, co ~6 px
    probki = list(range(len(ys) - 1, -1, -9))
    if probki[-1] != 0:
        probki.append(0)
    yk = float(yj0 + 14)                                     # klinga wchodzi w kłodę
    pkt, a, b = [S.p(srodek_klingi, yk)], [S.d((R[-1] - L[-1]) / 2)], [0.085]
    dl = float(ys[-1] - ys[0])
    for i in probki:
        t = (ys[-1] - ys[i]) / dl                            # 0 przy jelcu → 1 przy czubku
        pkt.append(S.p((L[i] + R[i]) / 2.0, ys[i]))
        a.append(_r(max(0.012, S.d((R[i] - L[i]) / 2.0))))
        b.append(_r(0.085 - 0.03 * t if t < 0.82 else max(0.012, 0.0604 * (1 - t) / 0.18)))
    czesci = [{"typ": "loft", "nazwa": "klinga", "punkty": pkt, "a": a, "b": b, "n": 2.6, "segm": 28,
               "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "kopula": 1.0, "ton": "klinga",
               "tony": [{"ton": "klinga_sloj", "kat": [64, 76]}, {"ton": "klinga_sloj", "kat": [116, 128]},
                        {"ton": "klinga_sloj", "kat": [244, 256]}, {"ton": "klinga_sloj", "kat": [296, 308]},
                        {"ton": "klinga_jasna", "kat": [168, 192]}, {"ton": "klinga_jasna", "kat": [348, 12]}],
               "waga_budzetu": 1.3}]
    pol_klingi = dict(zip([int(y) for y in ys], zip(L, R)))

    # ---------------- huby: położenie, wysięg i wysokość z plam ikony; bryła obrotowa wbita w krawędź klingi
    for n_h, (cx, cy, _pole, (x0, y0, w, h)) in enumerate(sorted(lista_hub, key=lambda t: t[1])):
        yy = int(min(max(cy, ys[0]), ys[-1]))
        lx, rx = pol_klingi.get(yy, (L[-1], R[-1]))
        strona = -1 if cx < (lx + rx) / 2 else 1
        brzeg = lx if strona < 0 else rx
        wysieg = (brzeg - x0) if strona < 0 else (x0 + w - brzeg)
        # huba jak na ikonie: dysk (spłaszczona bryła obrotowa) ze środkiem na krawędzi klingi — połowa wystaje za
        # krawędź, połowa zachodzi na płaz; wierzch lekko ku patrzącemu (+Z) i opadający na zewnątrz
        Rd = S.d(w / 2.0 + 5)
        srodek = [S.x((x0 + x0 + w) / 2.0 * 0.35 + brzeg * 0.65), S.y(y0 + h * 0.58), 0.0]
        hh = max(0.17, S.d(h) * 0.95)
        Rd *= 1.08
        # półka warstwowa (jak na ikonie): 2–3 warstwy coraz mniejsze i wsunięte ku klindze, każda z zaokrąglonym
        # brzegiem podwiniętym od spodu; spód kremowe pory, brzeg kremowy, wierzch brązowy z jaśniejszym słojem,
        # przy klindze ciemniej
        warstwy = 3 if Rd > 0.24 else 2
        for k in range(warstwy):
            rk = Rd * (1.0 - 0.2 * k)
            hk = hh * (0.5 if k < warstwy - 1 else 0.62)
            prof = [(0.0, -0.3 * hk), (0.6 * rk, -0.31 * hk), (0.86 * rk, -0.27 * hk), (0.97 * rk, -0.2 * hk),
                    (rk, 0.0), (0.95 * rk, 0.22 * hk), (0.8 * rk, 0.36 * hk), (0.55 * rk, 0.46 * hk),
                    (0.25 * rk, 0.53 * hk), (0.0, 0.55 * hk)]
            sk = [srodek[0] - strona * 0.14 * k * Rd, srodek[1] + 0.42 * hh * k, srodek[2] - 0.02 * k]
            czesci.append({"typ": "obrot", "nazwa": "huba %d.%d" % (n_h, k), "profil": [[_r(r), _r(y)] for r, y in prof],
                           "srodek": [_r(v) for v in sk], "rot": (12 + 4 * k, 0, -10 * strona),
                           "skala": (1.12, 1.0, 0.78), "segm": 12, "ton": "huba",
                           "tony": [{"ton": "huba_spod", "seg": [0, 1.5]}, {"ton": "huba_brzeg", "seg": [2, 4.5]},
                                    {"ton": "huba", "seg": [5, 5.5]}, {"ton": "huba_jasna", "seg": [6, 6.5]},
                                    {"ton": "huba", "seg": [7, 7.5]}, {"ton": "huba_ciemna", "seg": [8, 8.5]}],
                           "bez_decymacji": True})   # pasy słojów zostają równymi pierścieniami

    # ---------------- jelec: kłoda w poprzek (oś X), zaokrąglone końce, ciemniejszy spód, kępki mchu z maski
    xs_j = np.nonzero(alfa[int((yj0 + yj1) / 2)])[0]
    xj0, xj1 = xs_j.min() + OBRYS_PX + 4, xs_j.max() - OBRYS_PX - 4
    yjc = (yj0 + yj1) / 2.0
    rj = S.d((yj1 - yj0) / 2.0 - OBRYS_PX)
    n_j = 9
    pj = [S.p(xj0 + (xj1 - xj0) * i / (n_j - 1), yjc + 3 * math.sin(i * 0.9)) for i in range(n_j)]
    rr = [_r(rj * (0.94 + 0.06 * math.sin(i * 1.7))) for i in range(n_j)]
    czesci.append({"typ": "loft", "nazwa": "kloda", "punkty": pj, "a": rr, "b": [_r(v * 0.92) for v in rr], "n": 2.0,
                   "segm": 16, "szer": (0, 0, 1), "konce": ["kopula", "kopula"], "kopula": 0.55, "ton": "kora",
                   "tony": [{"ton": "kora_ciemna", "ny": [-1.0, -0.55]}, {"ton": "ciecie", "koniec": True}]})
    mech = maska(im, h=(60, 95), s=(0.45, 1.0), v=(0.3, 1.0), domknij=2)
    kule_mchu = []
    for x in range(int(xj0) + 6, int(xj1) - 4, 9):
        kol = np.nonzero(mech[int(yj0) - 6:int(yjc) + 6, x])[0]
        if len(kol) < 3:
            continue
        gl = len(kol)
        kule_mchu.append([_r(S.x(x)), _r(S.y(yjc) + rj * 0.9), _r(0.03 * math.sin(x)),
                          _r(S.d(18 + gl * 0.5)), _r(S.d(13 + gl * 0.3)), _r(rj * 1.5)])
        if gl > 14 and x % 2:                                # kapiący mech po bokach kłody
            kule_mchu.append([_r(S.x(x)), _r(S.y(yjc) + rj * 0.3), _r(rj * 0.9), _r(S.d(9)), _r(S.d(16)),
                              _r(S.d(8))])
    if kule_mchu:
        czesci.append({"typ": "kule", "nazwa": "mech na kłodzie", "kule": kule_mchu, "rozdz": 0.018, "prog": 0.6,
                       "ton": "mech", "tony": [{"ton": "mech_ciemny", "ny": [-1.0, 0.25]}], "waga_budzetu": 0.6})

    # ---------------- rękojeść: kora, szersza u dołu (krawędzie z sylwetki, sęk z prawej odcięty prostą)
    yh, Lh, Rh = profil_szerokosci(alfa, yr0 + 2, y_dol - 3, tol=3.0, zewnatrz=True)
    Lh, Rh = wygladz(Lh, 7) + OBRYS_PX, wygladz(Rh, 7) - OBRYS_PX
    pr, ar = [S.p((Lh[0] + Rh[0]) / 2, yjc)], [S.d((Rh[0] - Lh[0]) / 2)]
    for i in range(0, len(yh), 8):
        pr.append(S.p((Lh[i] + Rh[i]) / 2, yh[i]))
        ar.append(_r(S.d((Rh[i] - Lh[i]) / 2)))
    pr.append(S.p((Lh[-1] + Rh[-1]) / 2, yh[-1]))
    ar.append(_r(S.d((Rh[-1] - Lh[-1]) / 2)))
    czesci.append({"typ": "loft", "nazwa": "rekojesc", "punkty": pr, "a": ar, "b": [_r(v * 0.95) for v in ar],
                   "n": 2.0, "segm": 16, "szer": (0, 0, 1), "konce": ["plaski", "kopula"], "kopula": 0.45,
                   "ton": "kora", "tony": [{"ton": "kora_jasna", "kat": [80, 100]}, {"ton": "kora_jasna", "kat": [260, 280]},
                                           {"ton": "ciecie", "koniec": True, "t": [0.5, 1.0]}]})
    # sęk: najszersze miejsce prawej krawędzi sylwetki w górnej części rękojeści
    prawa = [(np.nonzero(alfa[y])[0].max(), y) for y in range(yr0 + 4, yr0 + 70)]
    xs_s, ys_s = max(prawa)
    y_s = float(ys_s)
    i_s = int(np.argmin(np.abs(yh - y_s)))
    x_pow = Rh[i_s]
    czesci.append({"typ": "loft", "nazwa": "sek", "punkty": [S.p(x_pow - 14, y_s + 8), S.p(x_pow + 4, y_s - 2),
                                                             S.p(xs_s - OBRYS_PX - 2, y_s - 10)],
                   "a": [0.07, 0.062, 0.055], "b": [0.07, 0.062, 0.055], "n": 2.0, "segm": 12, "szer": (0, 0, 1),
                   "konce": ["plaski", "plaski"], "ton": "kora", "tony": [{"ton": "ciecie", "koniec": True}]})
    # łata mchu na rękojeści (lewa strona, z maski)
    kule_r = []
    for y in range(yr0 + 10, y_dol - 10, 8):
        kol = np.nonzero(mech[y, :])[0]
        kol = kol[kol < (Lh[0] + Rh[0]) / 2]
        if len(kol) < 3:
            continue
        i_y = int(np.argmin(np.abs(yh - y)))
        rr_y = S.d((Rh[i_y] - Lh[i_y]) / 2)
        cx = S.x((Lh[i_y] + Rh[i_y]) / 2)
        kule_r.append([_r(cx - rr_y * 0.84), _r(S.y(y)), _r(rr_y * 0.4), _r(S.d(14 + len(kol) * 0.4)), _r(S.d(18)),
                       _r(rr_y * 1.1)])
    if kule_r:
        czesci.append({"typ": "kule", "nazwa": "mech na rękojeści", "kule": kule_r, "rozdz": 0.02, "prog": 0.6,
                       "ton": "mech", "tony": [{"ton": "mech_ciemny", "ny": [-1.0, -0.2]}], "waga_budzetu": 0.6})
    paleta = {"klinga": "9C7E65", "klinga_sloj": "6F5444", "klinga_jasna": "BFA283",
              "huba": "8A4F37", "huba_jasna": "B47C58", "huba_ciemna": "62382A", "huba_brzeg": "E2B68E",
              "huba_spod": "C99A74",
              "kora": "6B6638", "kora_ciemna": "4B4727", "kora_jasna": "86804C", "ciecie": "C2A576",
              "mech": "6F8A2E", "mech_ciemny": "4C6322"}
    return {"id": "bagno_miecz_z_huby", "klucz": "Bron_Bagno2_Wojownik", "paleta": paleta, "budzet": 4000,
            "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": s,
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, -45), "kamera": (0.0, 0.3, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 75, -45), "kamera": (0.0, 0.3, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (-35, -35, -40), "kamera": (0.0, 0.1, 1.0)}]}


# =========================================================================== ZWIADOWCA: Łuk Rechotka (epicki)
def _lok(punkty, kat_calk, r0, r1, znak, krok=20.0):
    """Zawijas (ślimak) na końcu łęczyska w płaszczyźnie (Z, Y): od punktu punkty[-1] w kierunku ostatniego odcinka,
    skręt o kat_calk stopni ze zmniejszającym się promieniem r0 → r1; znak = +1 / −1 (kierunek skrętu)."""
    (z0, y0), (z1, y1) = punkty[-2], punkty[-1]
    d = math.atan2(y1 - y0, z1 - z0)
    z, y = z1, y1
    wyn = []
    n = int(kat_calk / krok)
    for i in range(1, n + 1):
        r = r0 + (r1 - r0) * i / n
        d += znak * math.radians(krok)
        z += math.cos(d) * r * math.radians(krok)
        y += math.sin(d) * r * math.radians(krok)
        wyn.append((z, y))
    return wyn


def luk_rechotka():
    """Łęczysko z grubej zielonej łodygi: linia środkowa i grubość z ikony (środek zielonego pasa wiersz po wierszu,
    pod żabą dopasowany łuk), końce zwinięte w ślimaki na zewnątrz jak na ikonie, różowy język-cięciwa z węzłami na
    końcach, ciemniejsza owijka pod łapą, żabka z wywieszonym językiem uczepiona łęczyska tuż pod chwytem (na ikonie
    siedzi na środku — tam jest łapa kota). Płaszczyzna łuku YZ, cięciwa po −Z (ku łucznikowi), chwyt (0, 0, 0)."""
    import numpy as np
    im = ikona("Bron_BagnoEpicki_Zwiadowca")
    alfa = im[..., 3] > 128
    ys_a = np.nonzero(alfa.any(1))[0]
    y_gora, y_dol = int(ys_a.min()), int(ys_a.max())
    ziel = maska(im, h=(60, 130), s=(0.3, 1.0), v=(0.25, 1.0), domknij=1)
    roz = maska(im, h=(300, 360), s=(0.25, 1.0), v=(0.4, 1.0)) | maska(im, h=(0, 15), s=(0.25, 0.8), v=(0.5, 1.0))
    plamy_z = plamy(ziel, 30)
    zaba = next(b for b in plamy_z if b[3][2] > 90 and b[3][3] > 120)          # najszersza zielona plama = żaba
    zx0, zy0, zw, zh = zaba[3]
    # cięciwa: różowe piksele w lewej części, wiązania = najwyższa i najniższa różowa plama przy cięciwie
    rp = plamy(roz, 30)
    cieciwa = next(b for b in rp if b[3][3] > 200)
    x_c = float(np.median(np.nonzero(roz[int(cieciwa[1])])[0]))
    y_w0 = min(b[3][1] + b[3][3] / 2.0 for b in rp if b[0] < x_c + 30)
    y_w1 = float(cieciwa[3][1] + cieciwa[3][3] - 14)
    # łęczysko: środek zielonego pasa w każdym wierszu (na prawo od cięciwy), wiersze żaby pominięte
    y_l0, y_l1 = int(y_w0 + 6), int(y_w1 - 22)
    ys, xs, ws = [], [], []
    for y in range(y_l0, y_l1 + 1):
        if zy0 - 4 <= y <= zy0 + zh + 4:
            continue
        kol = np.nonzero(ziel[y, int(x_c) + 12:])[0] + int(x_c) + 12
        if len(kol) < 4:
            continue
        # najdłuższy ciągły odcinek
        przerwy = np.nonzero(np.diff(kol) > 2)[0]
        odc = np.split(kol, przerwy + 1)
        o = max(odc, key=len)
        ys.append(y)
        xs.append((o.min() + o.max()) / 2.0)
        ws.append(len(o))
    ys, xs, ws = np.array(ys, float), np.array(xs), np.array(ws, float)
    pelne = np.arange(y_l0, y_l1 + 1, dtype=float)
    # pod żabą: wielomian 3. stopnia dopasowany do łęczyska nad i pod żabą (łuk bez skoku)
    wsp = np.polyfit(ys, xs, 4)
    xs_p = np.where((pelne >= zy0 - 4) & (pelne <= zy0 + zh + 4), np.polyval(wsp, pelne), np.interp(pelne, ys, xs))
    ws_p = np.interp(pelne, ys, wygladz(ws, 9))
    xs_p = wygladz(xs_p, 15)
    y_mid = (y_w0 + y_w1) / 2.0
    s = 2.0 / float(y_dol - y_gora)
    gx = float(np.interp(y_mid, pelne, xs_p))
    S = Skala(s, gx, y_mid)
    # linia łęczyska w (Z, Y): Z = (x − gx)·s (cięciwa po −Z), Y = (y_mid − y)·s
    kroki = list(range(0, len(pelne), 15)) + [len(pelne) - 1]
    linia = [(S.x(xs_p[i]), S.y(pelne[i])) for i in kroki]
    promien = [max(0.055, S.d(ws_p[i] / 2.0 - OBRYS_PX * 0.5) * 1.45) for i in kroki]
    r_konc = promien[0]
    gora = _lok(linia[::-1][-2:][::-1] if False else [linia[1], linia[0]], 320, 0.085, 0.03,
                -1 if linia[0][0] < linia[1][0] else 1)
    # kierunek skrętu: zawijas ma iść na zewnątrz (+Z)
    for znak in (1, -1):
        g = _lok([linia[1], linia[0]], 330, 0.11, 0.04, znak)
        if g[3][0] > linia[0][0]:
            gora = g
            break
    for znak in (1, -1):
        d = _lok([linia[-2], linia[-1]], 330, 0.11, 0.04, znak)
        if d[3][0] > linia[-1][0]:
            dol = d
            break
    sciezka = gora[::-1] + linia + dol
    pr = ([r_konc * (0.62 + 0.38 * i / len(gora)) for i in range(len(gora))] + promien +
          [promien[-1] * (1.0 - 0.38 * (i + 1) / len(dol)) for i in range(len(dol))])
    dl = [0.0]
    for i in range(1, len(sciezka)):
        dl.append(dl[-1] + math.dist(sciezka[i], sciezka[i - 1]))
    L = dl[-1]
    i_g = min(range(len(sciezka)), key=lambda i: abs(sciezka[i][1]) + (9 if i < len(gora) or
                                                                        i >= len(gora) + len(linia) else 0))
    t_g = dl[i_g] / L
    czesci = [{"typ": "loft", "nazwa": "leczysko", "punkty": [[0.0, _r(y), _r(z)] for z, y in sciezka],
               "a": [_r(r * 0.92) for r in pr], "b": [_r(r) for r in pr], "n": 2.0, "segm": 14, "szer": (1, 0, 0),
               "konce": ["kopula", "kopula"], "ton": "zaba", "bez_decymacji": True,
               "tony": [{"ton": "zaba_jasna", "kat": [70, 110]},
                        {"ton": "owijka", "t": [t_g - 0.05, t_g + 0.05]},
                        {"ton": "owijka_jasna", "t": [t_g - 0.022, t_g - 0.01]},
                        {"ton": "owijka_jasna", "t": [t_g + 0.01, t_g + 0.022]}],
               "waga_budzetu": 1.0}]
    # cięciwa (różowy język) i węzły na końcach
    zc = S.x(x_c)
    yc0, yc1 = S.y(y_w0), S.y(y_w1)
    czesci.append({"typ": "loft", "nazwa": "cieciwa", "punkty": [[0, _r(yc0), _r(zc)], [0, _r((yc0 + yc1) / 2), _r(zc)],
                                                                  [0, _r(yc1), _r(zc)]],
                   "a": 0.028, "b": 0.028, "n": 2.0, "segm": 10, "szer": (1, 0, 0), "konce": ["kopula", "kopula"],
                   "ton": "jezyk"})
    wezly = []
    for yy in (yc0, yc1):
        i_w = min(range(len(linia)), key=lambda i: abs(linia[i][1] - yy))
        zl = linia[i_w][0]
        for k in range(4):
            f = k / 3.0
            wezly.append([0.0, _r(yy + (0.015 if yy > 0 else -0.015) * (1 - 2 * f)), _r(zc + (zl - zc) * f),
                          0.065, 0.06, 0.06])
    czesci.append({"typ": "kule", "nazwa": "wezly", "kule": wezly, "rozdz": 0.016, "ton": "jezyk_ciemny"})
    # żabka: pod chwytem, na łęczysku od strony +X (w lewej łapie kota to strona na zewnątrz — żabka widoczna, nie
    # przy boku kota), pyszczkiem na zewnątrz i lekko do celu (+Z)
    uz = S.d(zh) * 0.9                                        # wysokość żabki (jak na ikonie)
    i_z = min(range(len(linia)), key=lambda i: abs(linia[i][1] + 0.12 - 0.5 * uz))
    zc_z, yc_z = linia[i_z]
    yc_z -= 0.12 + 0.5 * uz - linia[i_z][1] + linia[i_z][1]
    yc_z = -0.13 - 0.5 * uz
    zc_z = float(np.interp(-yc_z, [-y for _z, y in linia], [z for z, _y in linia]))
    przod = np.array([1.0, 0.0, 0.35])
    przod /= np.linalg.norm(przod)
    gora_f = np.array([0.0, 1.0, 0.0])
    prawo = np.cross(gora_f, przod)
    c0 = np.array([0.06, yc_z, zc_z + 0.02])

    def fp(x, y, z):
        v = c0 + prawo * (x * uz) + gora_f * (y * uz) + przod * (z * uz)
        return [_r(v[0]), _r(v[1]), _r(v[2])]
    kule_z = [fp(0, -0.05, 0) + [_r(0.4 * uz), _r(0.42 * uz), _r(0.36 * uz)],
              fp(0, 0.3, 0.06) + [_r(0.4 * uz), _r(0.31 * uz), _r(0.36 * uz)]]
    for zn in (1, -1):
        kule_z += [fp(zn * 0.24, -0.15, 0.04) + [_r(0.19 * uz), _r(0.24 * uz), _r(0.22 * uz)],
                   fp(zn * 0.25, -0.34, 0.15) + [_r(0.17 * uz), _r(0.09 * uz), _r(0.17 * uz)],
                   fp(zn * 0.22, 0.06, 0.17) + [_r(0.11 * uz), _r(0.17 * uz), _r(0.11 * uz)],
                   fp(zn * 0.22, -0.06, 0.25) + [_r(0.12 * uz), _r(0.08 * uz), _r(0.12 * uz)]]
    plamki = [{"p": fp(zn * 0.12, 0.05 + 0.1 * k, -0.24), "r": _r(0.07 * uz), "ton": "zaba_ciemna"}
              for zn in (1, -1) for k in range(2)]
    czesci.append({"typ": "kule", "nazwa": "zabka", "kule": kule_z, "rozdz": 0.02, "prog": 0.5, "ton": "zaba_jasna",
                   "tony": [{"ton": "brzuch", "n": [float(przod[0]) * 0.94, -0.34, float(przod[2]) * 0.94, 0.62],
                             "y": [yc_z - 0.3 * uz, yc_z + 0.16 * uz]},
                            {"ton": "zaba_ciemna", "ny": [-1.0, -0.6]}],
                   "kropki": plamki, "waga_budzetu": 0.9})
    for zn in (1, -1):                                       # oczy: kule z czarną źrenicą ku przodowi
        o = fp(zn * 0.16, 0.5, 0.12)
        czesci.append({"typ": "obrot", "nazwa": "oko", "profil": [[_r(0.12 * uz * math.sin(math.radians(a))),
                                                                   _r(-0.12 * uz * math.cos(math.radians(a)))]
                                                                  for a in range(0, 181, 20)],
                       "srodek": o, "segm": 12, "ton": "oko",
                       "kropki": [{"kier": [float(przod[0] + prawo[0] * zn * 0.25), 0.1, float(przod[2] + prawo[2] * zn * 0.25)],
                                   "r": 38, "ton": "zrenica"}], "bez_decymacji": True})
    jez = [fp(0.04, 0.2, 0.3), fp(0.07, 0.08, 0.38), fp(0.1, -0.08, 0.4), fp(0.12, -0.2, 0.36)]
    czesci.append({"typ": "loft", "nazwa": "jezyk zabki", "punkty": jez, "a": [_r(0.06 * uz), _r(0.075 * uz),
                                                                              _r(0.08 * uz), _r(0.07 * uz)],
                   "b": _r(0.025 * uz), "n": 2.2, "segm": 10, "szer": [float(prawo[0]), 0.0, float(prawo[2])],
                   "konce": ["kopula", "kopula"], "ton": "jezyk",
                   "tony": [{"ton": "jezyk_ciemny", "kat": [80, 100]}]})
    paleta = {"zaba": "64973C", "zaba_ciemna": "466F2A", "zaba_jasna": "8DBB55", "brzuch": "D3DB8E",
              "owijka": "35561F", "owijka_jasna": "7EA94A", "jezyk": "E58AA0", "jezyk_ciemny": "C2627E",
              "oko": "F1D33E", "zrenica": "1E1A14"}
    return {"id": "bagno_luk_rechotka", "klucz": "Bron_BagnoEpicki_Zwiadowca", "paleta": paleta, "budzet": 4000,
            "czesci": czesci, "zaczep": "LeftGripAttachment", "skala_px": s,
            "ujecia": [{"nazwa": "przod", "obrot": (0, -90, 0), "kamera": (0.0, 0.12, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 0, 0), "kamera": (0.0, 0.12, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (-12, -55, 0), "kamera": (0.0, 0.1, 1.0)}]}


# =========================================================================== MAG: Kostur Zarodników
def _kapelusz(S, kap, cx, y_top, y_rim, y_spod, segm=28):
    """Profil kapelusza grzyba z maski: (r, y) od osi pod blaszkami → brzeg → wierzch (oś). Zwraca (profil,
    numer odcinka brzegu) w układzie broni (Y w górę od środka brzegu)."""
    import numpy as np
    wiersze = []
    for y in range(int(y_top), int(y_rim) + 1):
        xs = np.nonzero(kap[y])[0]
        if len(xs) >= 2:
            wiersze.append((y, max(cx - xs.min(), xs.max() - cx) + OBRYS_PX * 0.6))
    ys = np.array([w[0] for w in wiersze], float)
    # kontur bez wgnieceń od rysowanych odblasków: obwiednia rosnąca ku brzegowi, mocno wygładzona
    rs = np.maximum.accumulate(np.array([w[1] for w in wiersze]))
    rs = wygladz(rs, 15)
    r_max = float(rs.max())
    prof = [(0.0, S.y(y_spod)), (0.35 * r_max * S.s, S.y(y_spod) - 0.01), (0.8 * r_max * S.s, S.y(y_rim) + 0.04),
            (0.97 * r_max * S.s, S.y(y_rim) + 0.005)]
    brzeg = len(prof) - 1
    # wierzch: kopuła o wysokości i szerokości z maski (zaokrąglona jak na ikonie, bez płaskiego dachu)
    H = S.d(float(y_rim) - float(y_top))
    for u in np.linspace(0.08, 0.96, 10):
        prof.append((r_max * S.s * 0.97 * (1.0 - u ** 2.2) ** 0.5, S.y(y_rim) + 0.005 + u * H))
    prof.append((0.0, S.y(y_rim) + 0.005 + H))
    return [[_r(r), _r(y)] for r, y in prof], brzeg


def kostur_zarodnikow():
    """Sękate, kręte drzewce (linia środkowa i grubość z ikony, wiersz po wierszu), u góry rozwidlenie: na środku
    jasny trzon z postrzępionym pierścieniem i wielki niebieski kapelusz (profil obrotowy z maski koloru: wierzch,
    szeroki brzeg, jasne blaszki pod spodem, płaskie jasne kropki), po bokach dwie gałązki z małymi grzybkami.
    Poświata i iskry z ikony to efekty, nie geometria. Chwyt w ok. 42% wysokości od dołu (łapa Kota-Maga, dół przy
    stopie)."""
    import numpy as np
    im = ikona("Bron_Bagno2_Mag")
    kij = najwieksza(maska(im, h=(330, 45), s=(0.12, 0.6), v=(0.22, 0.85), domknij=2))
    kap_m = maska(im, h=(195, 235), s=(0.35, 1.0), v=(0.55, 1.0), domknij=2)
    pl = plamy(kap_m, 200)
    duzy = pl[0]
    male = [b for b in pl[1:] if b[1] > duzy[3][1] + duzy[3][3]]             # małe grzybki pod dużym kapeluszem
    kap = najwieksza(kap_m)                                      # sam kapelusz (bez iskier w jego prostokącie)
    x0, y0, w, h = duzy[3]
    ys_k = np.nonzero(kij.any(1))[0]
    y_kij0, y_dol = int(ys_k.min()), int(ys_k.max())
    y_top = float(y0)
    L_px = y_dol - y_top
    s = 2.5 / float(L_px)
    y_g = y_dol - 0.41 * L_px
    # drzewce: środek maski wiersz po wierszu
    ys, xs, ws = [], [], []
    for y in range(y_kij0 + 2, y_dol - 2):
        kol = np.nonzero(kij[y])[0]
        if len(kol) < 3:
            continue
        przerwy = np.nonzero(np.diff(kol) > 2)[0]
        o = max(np.split(kol, przerwy + 1), key=len)
        ys.append(y)
        xs.append((o.min() + o.max()) / 2.0)
        ws.append(len(o))
    ys, xs, ws = np.array(ys, float), wygladz(np.array(xs), 11), wygladz(np.array(ws, float), 11)
    ws = np.minimum(ws, np.median(ws) * 1.25)                   # rozwidlenie u góry nie puchnie w „pięść”
    gx = float(np.interp(y_g, ys, xs))
    S = Skala(s, gx, y_g)
    cx_kap = (x0 + x0 + w) / 2.0
    y_rim = y0 + h - 8                                          # brzeg kapelusza (dół maski bez blaszek)
    y_spod = y_rim - 4
    y_trzon0 = y_kij0 + 6                                         # gdzie drewno przechodzi w trzon
    pkt, rr = [], []
    for i in list(range(len(ys) - 1, -1, -14)) + [0]:
        pkt.append(S.p(xs[i], ys[i]))
        rr.append(_r(max(0.06, S.d(ws[i] / 2.0 + OBRYS_PX * 0.5) * 1.15)))
    # wierzchołek drzewca łagodnie pod trzon grzyba
    pkt.append(S.p((xs[0] + cx_kap) / 2.0, y_kij0 - 8))
    rr.append(_r(rr[-1] * 0.95))
    czesci = [{"typ": "loft", "nazwa": "drzewce", "punkty": pkt, "a": rr, "b": [_r(r * 0.92) for r in rr], "n": 2.0,
               "segm": 12, "szer": (0, 0, 1), "konce": ["plaski", "kopula"], "ton": "kij",
               "tony": [{"ton": "kij_jasny", "kat": [65, 115]}, {"ton": "kij_ciemny", "kat": [245, 275]},
                        {"ton": "ciecie", "koniec": True, "t": [0.0, 0.3]}],
               "waga_budzetu": 1.2}]
    # trzon grzyba z postrzępionym pierścieniem
    yt0, yt1 = S.y(y_kij0 - 2), S.y(y_spod)
    rt = S.d(14)
    prof_t = [(0.0, yt0), (rt * 1.15, yt0), (rt, yt0 + 0.25 * (yt1 - yt0)), (rt * 1.9, yt0 + 0.5 * (yt1 - yt0)),
              (rt * 1.25, yt0 + 0.56 * (yt1 - yt0)), (rt * 0.92, yt0 + 0.62 * (yt1 - yt0)), (rt * 0.85, yt1 + 0.01),
              (0.0, yt1 + 0.02)]
    czesci.append({"typ": "obrot", "nazwa": "trzon", "profil": [[_r(r), _r(y)] for r, y in prof_t],
                   "srodek": [_r(S.x(cx_kap)), 0.0, 0.0], "segm": 14, "ton": "trzon",
                   "tony": [{"ton": "trzon_cien", "seg": [2, 3.5]}]})
    prof_k, brzeg = _kapelusz(S, kap, cx_kap, y_top, y_rim, y_spod)
    yc_kap = S.y(y_rim)                                          # środek brzegu kapelusza: od niego liczą się kropki
    prof_k = [[r, _r(y - yc_kap)] for r, y in prof_k]
    kropki = []
    for i, (fi, th, r) in enumerate(((38, 20, 9), (42, 95, 8), (36, 170, 9), (44, 250, 8), (40, 320, 8),
                                     (12, 60, 8), (62, 135, 7), (62, 205, 7), (64, 285, 6), (60, 0, 6),
                                     (58, 60, 6), (22, 215, 7), (24, 300, 6))):
        f, t = math.radians(fi), math.radians(th)
        kropki.append({"kier": [math.sin(f) * math.cos(t), math.cos(f), math.sin(f) * math.sin(t)], "r": r,
                       "ton": "kropka"})
    czesci.append({"typ": "obrot", "nazwa": "kapelusz", "profil": prof_k, "srodek": [_r(S.x(cx_kap)), _r(yc_kap), 0.0],
                   "segm": 32, "ton": "grzyb", "skala": (1.0, 1.0, 0.94), "bez_decymacji": True,
                   "tony": [{"ton": "blaszki", "seg": [0, brzeg - 1.5]}, {"ton": "grzyb_ciemny", "seg": [brzeg - 1, brzeg + 1.5]}],
                   "kropki": kropki})
    # małe grzybki na gałązkach (pozycja i wielkość z plam ikony)
    for j, (mx, my, _p, (bx, by, bw, bh)) in enumerate(male[:2]):
        strona = -1 if mx < gx else 1
        y_odg = y_kij0 + 30                                      # odgałęzienie z drzewca
        x_odg = float(np.interp(y_odg, ys, xs))
        szczyt = (mx, by + bh * 0.85)
        czesci.append({"typ": "loft", "nazwa": "galazka %d" % j,
                       "punkty": [S.p(x_odg, y_odg), S.p((x_odg + mx) / 2 + strona * 3, (y_odg + szczyt[1]) / 2),
                                  S.p(*szczyt)],
                       "a": [0.055, 0.045, 0.04], "b": [0.05, 0.042, 0.037], "n": 2.0, "segm": 10, "szer": (0, 0, 1),
                       "konce": ["plaski", "kopula"], "ton": "kij", "tony": [{"ton": "kij_jasny", "kat": [65, 115]}]})
        rm, hm = S.d(bw / 2.0 + 3), S.d(bh * 0.75)
        prof_m = [(0.0, -0.05 * hm), (0.55 * rm, -0.04 * hm), (0.95 * rm, 0.05 * hm), (rm, 0.2 * hm),
                  (0.9 * rm, 0.55 * hm), (0.6 * rm, 0.85 * hm), (0.0, hm)]
        czesci.append({"typ": "obrot", "nazwa": "grzybek %d" % j, "profil": [[_r(r), _r(y)] for r, y in prof_m],
                       "srodek": S.p(mx, by + bh * 0.8), "rot": (0, 0, -strona * 18), "segm": 16, "ton": "grzyb",
                       "tony": [{"ton": "blaszki", "seg": [0, 1.5]}, {"ton": "grzyb_ciemny", "seg": [2, 2.5]}],
                       "kropki": [{"kier": [0.3, 1, 0.2], "r": 22, "ton": "kropka"}], "subsurf": 1})
    paleta = {"kij": "86644F", "kij_jasny": "AD8A6C", "kij_ciemny": "5C4336", "ciecie": "C9A884",
              "trzon": "E3EEF3", "trzon_cien": "AFC6D4", "grzyb": "4F8EE0", "grzyb_ciemny": "2F5DA6",
              "kropka": "A9E6FA", "blaszki": "BCE3F5"}
    return {"id": "bagno_kostur_zarodnikow", "klucz": "Bron_Bagno2_Mag", "paleta": paleta, "budzet": 3800,
            "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": s,
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, -38), "kamera": (0.0, 0.15, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 80, -38), "kamera": (0.0, 0.15, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (-30, -40, -32), "kamera": (0.0, 0.1, 1.0)}]}


# =========================================================================== katalog broni próby
BRONIE = {"bagno_miecz_z_huby": miecz_z_huby, "bagno_luk_rechotka": luk_rechotka,
          "bagno_kostur_zarodnikow": kostur_zarodnikow}
# broń → aktor walki jej klasy, klipy (spoczynek, chód, atak) i klatka ataku (CHWILE aktora), chwyt (chwyty.py),
# kierunek kamery kota (dane: od kota ku kamerze; prawa łapa = −X)
AKTORZY = {
    "bagno_miecz_z_huby": {"aktor": "kot_wojownik", "chwyt": "miecz", "klipy": ("idle_miecz", "chod", "atak"),
                           "atak": ("atak", 10), "spoczynek": ("idle_miecz", 0), "kamera": (-0.85, 0.24, 0.62)},
    "bagno_luk_rechotka": {"aktor": "kot_zwiadowca", "chwyt": "luk", "klipy": ("idle_luk", "chod_luk", "atak_luk"),
                           "atak": ("atak_luk", 18), "spoczynek": ("idle_luk", 0), "kamera": (0.8, 0.22, 0.75)},
    "bagno_kostur_zarodnikow": {"aktor": "kot_mag", "chwyt": "drzewce", "klipy": ("idle", "chod", "atak"),
                                "atak": ("atak", 9), "spoczynek": ("idle", 0), "kamera": (-0.7, 0.2, 0.85)},
}
NAZWY = {"bagno_miecz_z_huby": "Miecz z Huby", "bagno_luk_rechotka": "Łuk Rechotka",
         "bagno_kostur_zarodnikow": "Kostur Zarodników"}
# chwyt broni: pochylenie w ramce dłoni kota (do_przodu, na_zewnatrz, skret, wlasny — chwyty.obrot_korekty), gdy
# szeroka broń nie mieści się w chwycie rodzaju. Dobrane kontrolą `kontrola()` na klipach aktora klasy: Miecz z Huby
# z rodzajowym „miecz” (20°, 10°, 0, −45°) wchodził hubami w głowę o 0,10 studa w spoczynku, chodzie i ataku
# Kota-Wojownika; przeszukanie siatki pochyleń (każda klatka chodu i ataku, co 3. spoczynku): (5°, 15°, −20°, 30°) —
# spoczynek +0,17, chód +0,22, atak +0,03, ziemia +0,80 studa.
POCHYLENIE = {"bagno_miecz_z_huby": (5.0, 15.0, -20.0, 30.0)}


def korekta(id_):
    """(zaczep kota, pos, rot) broni: rodzaj chwytu z chwyty.py, obrót z POCHYLENIE, gdy broń ma własny."""
    from swiat.postacie import chwyty as CH
    rodzaj = AKTORZY[id_]["chwyt"]
    zaczep, pos, ob = CH.KOREKTY_KOTA[rodzaj]
    if id_ in POCHYLENIE:
        ob = CH.obrot_korekty(*POCHYLENIE[id_], lapa=CH.RODZAJE[rodzaj]["lapa"])
    return zaczep, tuple(pos), tuple(ob)


def aktor(nazwa):
    """Postać odniesienia klipów walki (gołe ciało Kota-Maga) z klipami klasy — bez broni startowej."""
    import copy
    if nazwa == "kot_mag":
        from swiat.postacie import pula_wojownika as PW
        p = PW.cialo()
    else:
        import importlib
        p = copy.deepcopy(importlib.import_module("swiat.postacie." + nazwa).odniesienie())
        p.zalozone = []
    p._bryly = None
    return p


def kot_z_bronia(id_, klipy=None):
    """(postać aktora z atrapą broni na zaczepie chwytu, kość, R0, t0, korekta) — R0, t0: ramka broni w układzie
    modelu kota w spoczynku (jak Postac.json), korekta = rodzaj chwytu z chwyty.py (ta sama, co w danych gry)."""
    from swiat.postacie import chwyty as CH
    from swiat.postacie.biblioteka.postac import Akcesorium, macierz_obrotu, mnoz, razy_wektor
    w = AKTORZY[id_]
    p = aktor(w["aktor"])
    if klipy:
        p.klipy = [k for k in p.klipy if k.nazwa in klipy]
    zaczep, pos, ob = korekta(id_)
    atrapa = Akcesorium("bron_atrapa", "atrapa broni", zaczep=CH.RODZAJE[w["chwyt"]]["zaczep"], typ="Bron")
    atrapa.blok("atrapa", (0, 0, 0), (0.02, 0.02, 0.02), "tusz", faza=0.0)
    p.zaloz(atrapa, zaczep=zaczep, pos=pos, obrot=ob)
    kosc, R, t = p._ramka_zaczepu(zaczep)
    R0 = mnoz(R, macierz_obrotu(*ob))
    t0 = [t[i] + razy_wektor(R, pos)[i] for i in range(3)]
    return p, kosc, [list(r) for r in R0], t0, (zaczep, pos, ob)


# =========================================================================== Blender
def blender(opis, tmp):
    from swiat.biblioteka.podglad import blender_exe, zajmij_blender, zwolnij_blender
    sciezka = os.path.join(tmp, "opis.json")
    with open(sciezka, "w", encoding="utf-8") as f:
        json.dump(opis, f, ensure_ascii=False)
    blok = zajmij_blender()
    try:
        t0 = time.time()
        r = subprocess.run([blender_exe(), "-b", "--factory-startup", "--python-exit-code", "1", "--python",
                            SKRYPT_BLENDERA, "--", "--opis", sciezka], capture_output=True, timeout=30 * 60,
                           creationflags=0x08000000 if os.name == "nt" else 0)
    finally:
        zwolnij_blender(blok)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    for linia in out.splitlines():
        if linia.startswith("GLADKIE |"):
            print(linia)
    if r.returncode != 0:
        print("\n".join(out.splitlines()[-40:]))
        raise SystemExit("Blender: błąd (kod %d)" % r.returncode)
    print("Blender: %.0f s" % (time.time() - t0))


def buduj(ids, tmp):
    """Bronie → GLB (wynik/bronie_gladkie/<id>.glb) + ujęcia; koty w pozach spoczynku i ataku (rendery do tmp)."""
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    os.makedirs(WYNIK, exist_ok=True)
    opisy = [BRONIE[i]() for i in ids]
    blender({"wyj": WYNIK, "tmp": tmp, "bronie": opisy}, tmp)
    with open(os.path.join(tmp, "bronie_wynik.json"), encoding="utf-8") as f:
        wynik = json.load(f)
    koty = []
    for i in ids:
        w = AKTORZY[i]
        p, kosc, R0, t0, _kor = kot_z_bronia(i, klipy=w["klipy"])
        pak = os.path.join(tmp, "kot_%s.json" % i)
        zapisz_json(pakiet([p]), pak)
        for poza, (klip, klatka) in (("spoczynek", w["spoczynek"]), ("atak", w["atak"])):
            koty.append({"plik_pakietu": pak, "id_modelu": p.id, "akcesorium": "bron_atrapa", "glb": wynik[i]["glb"],
                         "kosc": kosc, "R0": R0, "t0": t0, "klip": klip, "klatka": klatka, "kierunek": w["kamera"],
                         "tmp": tmp, "wyj": os.path.join(tmp, "%s_kot_%s.jpg" % (i, poza)), "rozmiar": 760})
    blender({"wyj": WYNIK, "tmp": tmp, "koty": koty}, tmp)
    with open(os.path.join(WYNIK, "trojkaty.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({i: wynik[i]["trojkaty"] for i in ids}, f, ensure_ascii=False, indent=1)
    return wynik


# =========================================================================== kontrola chwytu (bez Blendera)
CIALO_KONTROLI = ("Head", "LeftEar", "RightEar", "UpperTorso", "LowerTorso", "LeftUpperLeg", "LeftLowerLeg",
                  "LeftFoot", "RightUpperLeg", "RightLowerLeg", "RightFoot", "Tail", "TailTip")


def kontrola(id_, punkty, zapas=0.03):
    """Broń z SIATKI (wierzchołki GLB w układzie broni) na aktorze walki jej klasy: najmniejszy odstęp od głowy, uszu,
    tułowia, nóg, ogona i drugiej łapy w każdej klatce spoczynku, chodu i ataku (kinematyka kot_mag._fk — ta sama,
    z której gra bierze klipy), i najniższy punkt nad ziemią. Zwraca {klip: {...}}; odstęp < 0 = broń wchodzi w ciało."""
    import numpy as np
    from swiat.postacie import pula_wojownika as PW
    KM = PW.KM
    w = AKTORZY[id_]
    p, kosc, _R0, _t0, (zaczep, pos, ob) = kot_z_bronia(id_, klipy=w["klipy"])
    lewa = zaczep == "LeftGripAttachment"
    druga = ("RightUpperArm", "RightLowerArm", "RightHand") if lewa else ("LeftUpperArm", "LeftLowerArm", "LeftHand")
    br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] in CIALO_KONTROLI + druga]
    Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)
    P = np.asarray(punkty, float)
    if len(P) > 2500:
        P = P[np.linspace(0, len(P) - 1, 2500).astype(int)]
    P = P @ Rs.T + ts
    wynik = {}
    for kl in p.klipy:
        naj, ziemia = (9.0, "", -1), (9.0, -1)
        for f in range(0, kl.dlugosc + 1, 2 if kl.dlugosc > 40 else 1):
            W = KM._fk(p, KM._poza_klatki(p, kl, f))
            Rw, tw = W[kosc]
            S = P @ np.asarray(Rw).T + np.asarray(tw)
            if S[:, 1].min() < ziemia[0]:
                ziemia = (float(S[:, 1].min()), f)
            for b in br:
                Rk, tk = W[b["kosc"]]
                L = (S - np.asarray(tk)) @ np.asarray(Rk)
                od = float(PW._odleglosc(b, L).min())
                if od < naj[0]:
                    naj = (od, "%s (%s)" % (b["n"], b["kosc"]), f)
        wynik[kl.nazwa] = {"odstep": round(naj[0], 3), "bryla": naj[1], "klatka": naj[2],
                           "ziemia": round(ziemia[0], 3), "klatka_ziemi": ziemia[1],
                           "czysto": naj[0] >= -zapas and ziemia[0] >= -zapas}
    return wynik


# =========================================================================== plansze do oceny
def _czcionki():
    from PIL import ImageFont
    try:
        return (ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 20),
                ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 30),
                ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 22))
    except OSError:
        f = __import__("PIL.ImageFont", fromlist=["x"]).load_default()
        return f, f, f


def _wklej(im, ob, x, y, w, h, tlo=None):
    """Obraz `ob` wpasowany w prostokąt (x, y, w, h), wyśrodkowany."""
    from PIL import Image
    ob = ob.copy()
    ob.thumbnail((w, h), Image.LANCZOS)
    px, py = x + (w - ob.width) // 2, y + (h - ob.height) // 2
    if ob.mode == "RGBA":
        im.paste(ob, (px, py), ob)
    else:
        im.paste(ob, (px, py))


def _rano(id_):
    """(model z rana: ujęcie „przód” z planszy bronie_bagna_ujecia.jpg, kot z rana: kadr 3/4 z planszy na_kocie)."""
    from PIL import Image
    from swiat.postacie import bronie_bagna as BB
    folder = os.path.join(TU, "wynik", "bronie_bagna")
    model = kot = None
    n = [b[0] for b in BB.BRONIE].index(id_) if id_ in [b[0] for b in BB.BRONIE] else None
    p = os.path.join(folder, "bronie_bagna_ujecia.jpg")
    if n is not None and os.path.isfile(p):
        bok, W, H = 300, 4 * 300 + 20, 300 + 44
        x0, y0 = (n % 2) * W, (n // 2) * H + 48
        model = Image.open(p).convert("RGB").crop((x0 + 10 + bok, y0 + 34, x0 + 10 + 4 * bok, y0 + 34 + bok - 10))
    p = os.path.join(folder, "na_kocie_%s_plansza.jpg" % id_)
    if os.path.isfile(p):
        ob = Image.open(p).convert("RGB")
        kot = ob.crop((0, 0, ob.width // 2, ob.height // 2))
    return model, kot


def plansza(id_, tmp, kontr=None, trojkaty=None):
    """Plansza do oceny: ikona z UI | model przód, bok, 3/4 (nowy) ; kot w spoczynku | kot w ataku | rano: model |
    rano: na kocie. Zapis: wynik/bronie_gladkie/<id>_plansza.jpg."""
    from PIL import Image, ImageDraw
    fn, fb, fs = _czcionki()
    K, KH = 460, 470
    W, H = 4 * K, 74 + 2 * (KH + 40) + 64
    im = Image.new("RGB", (W, H), "#1d1729")
    dr = ImageDraw.Draw(im)
    w = AKTORZY[id_]
    dr.text((18, 14), "%s — model gładki z ikony UI (propozycja, próba metody)" % NAZWY[id_], font=fb, fill="#ffffff")
    from PIL import Image as I
    klucz = {"bagno_miecz_z_huby": "Bron_Bagno2_Wojownik", "bagno_luk_rechotka": "Bron_BagnoEpicki_Zwiadowca",
             "bagno_kostur_zarodnikow": "Bron_Bagno2_Mag"}[id_]
    rano_model, rano_kot = _rano(id_)
    rzad1 = [("Ikona z UI", I.open(os.path.join(FOLDER_IKON, klucz + ".png")).convert("RGBA"), "#2c2540"),
             ("Nowy model — przód", I.open(os.path.join(tmp, id_ + "_przod.png")).convert("RGBA"), "#2c2540"),
             ("Nowy model — bok", I.open(os.path.join(tmp, id_ + "_bok.png")).convert("RGBA"), "#2c2540"),
             ("Nowy model — 3/4", I.open(os.path.join(tmp, id_ + "_trzy_czwarte.png")).convert("RGBA"), "#2c2540")]
    rzad2 = [("Kot-%s — spoczynek (%s)" % (w["aktor"].split("_")[1].capitalize(), w["spoczynek"][0]),
              I.open(os.path.join(tmp, id_ + "_kot_spoczynek.jpg")), None),
             ("Kot — atak (%s, klatka %d)" % w["atak"], I.open(os.path.join(tmp, id_ + "_kot_atak.jpg")), None),
             ("Rano — model (do porównania)", rano_model, "#3a2a2a"),
             ("Rano — na kocie (do porównania)", rano_kot, "#3a2a2a")]
    for r, rzad in enumerate((rzad1, rzad2)):
        y0 = 74 + r * (KH + 40)
        for c, (podpis, ob, tlo) in enumerate(rzad):
            x0 = c * K
            dr.rounded_rectangle((x0 + 8, y0, x0 + K - 8, y0 + KH + 30), radius=12, fill=tlo or "#2c2540")
            dr.text((x0 + 20, y0 + 6), podpis, font=fs, fill="#ffffff" if c < 2 or r == 0 else "#d8c0c0")
            if ob is not None:
                _wklej(im, ob, x0 + 16, y0 + 38, K - 32, KH - 14)
    stopka = []
    if trojkaty:
        stopka.append("%d trójkątów (jedna siatka, jeden materiał)" % trojkaty)
    if kontr:
        stopka.append("odstęp broni od ciała: " + ", ".join("%s %+.2f" % (k, v["odstep"]) for k, v in kontr.items())
                      + " studa (ujemny = wchodzi), ziemia ≥ %.2f" % min(v["ziemia"] for v in kontr.values()))
    zaczep, pos, ob = korekta(id_)
    stopka.append("chwyt: środek pięści w połowie rękojeści, %s, obrót w łapie %s%s" % (
        zaczep, tuple(round(v, 1) for v in ob), " (własny dla tej broni)" if id_ in POCHYLENIE else ""))
    dr.text((18, H - 58), "  ·  ".join(stopka[:2]), font=fn, fill="#cfc6e6")
    dr.text((18, H - 32), stopka[-1], font=fn, fill="#cfc6e6")
    cel = os.path.join(WYNIK, id_ + "_plansza.jpg")
    im.save(cel, quality=90)
    return cel


def zblizenie(id_, tmp):
    """Zbliżenie modelu: przód i 3/4 obok siebie, gładkie cieniowanie, bez obrysu (jak w grze)."""
    from PIL import Image, ImageDraw
    fn, fb, fs = _czcionki()
    W, H = 1800, 960
    im = Image.new("RGB", (W, H), "#2c2540")
    dr = ImageDraw.Draw(im)
    dr.text((18, 12), "%s — zbliżenie modelu (przód | 3/4), cieniowanie gładkie, bez obrysu" % NAZWY[id_],
            font=fs, fill="#ffffff")
    for i, n in enumerate(("przod", "trzy_czwarte")):
        _wklej(im, Image.open(os.path.join(tmp, "%s_%s.png" % (id_, n))).convert("RGBA"), i * 900 + 10, 50, 880, 900)
    cel = os.path.join(WYNIK, id_ + "_zblizenie.jpg")
    im.save(cel, quality=92)
    return cel


def wszystko(ids, tmp):
    wynik = buduj(ids, tmp)
    pliki = {}
    for i in ids:
        k = kontrola(i, wynik[i]["punkty"])
        with open(os.path.join(WYNIK, i + "_kontrola.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(k, f, ensure_ascii=False, indent=1)
        pliki[i] = {"plansza": plansza(i, tmp, k, wynik[i]["trojkaty"]), "zblizenie": zblizenie(i, tmp),
                    "kontrola": k, "trojkaty": wynik[i]["trojkaty"]}
    return pliki


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    import tempfile
    co = argv[0] if argv else "wszystko"
    ids = argv[argv.index("--tylko") + 1].split(",") if "--tylko" in argv else list(BRONIE)
    with tempfile.TemporaryDirectory(prefix="gladkie_") as tmp:
        if co == "buduj":
            w = buduj(ids, tmp)
            print({i: w[i]["trojkaty"] for i in ids})
        elif co == "kontrola":
            w = buduj(ids, tmp)
            for i in ids:
                print(i, json.dumps(kontrola(i, w[i]["punkty"]), ensure_ascii=False))
        else:
            for i, p in wszystko(ids, tmp).items():
                print(i, p["trojkaty"], "trójkątów")
                print("  plansza:  ", os.path.relpath(p["plansza"], REPO))
                print("  zbliżenie:", os.path.relpath(p["zblizenie"], REPO))
                for k, v in p["kontrola"].items():
                    print("  %-6s odstęp %+.3f (%s, kl. %d), ziemia %+.3f%s" % (k, v["odstep"], v["bryla"], v["klatka"],
                                                                         v["ziemia"], "" if v["czysto"] else "  UWAGA"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
