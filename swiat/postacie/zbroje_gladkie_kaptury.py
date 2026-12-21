# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — miękkie nakrycia głowy z tkaniny: KAPTUR z fałdami, ZAWÓJ (turban) i CZAPKA z nausznikami.
Karol 18.12.2026 (zadanie: kaptury Pustyni); Karol 21.12 (zadanie: kaptury Pustyni v3): v3 przyjęty — w grze od
wdrożenia (wgranie nowych wersji hełmów do Roblox), już nie próbka. Szablonów używa sześć nakryć Pustyni
(zbroje_gladkie_pustynia: cierniogon_helm, karawana_helm, skarabeusz_helm, wydmy_helm, latawiec_helm, zaklinacz_helm).

Problem, który rozwiązują: stary `SZ.kaptur` / `SZ.skorupa` + `SZ.sklepienie` to pionowy walec z płaskim wieczkiem —
z tyłu i z boku hełm z tkaniny wygląda jak wiaderko. Tutaj:
- `Oslona` — miękka bryła wokół głowy z pierścieni superelipsy wygładzonych PCHIP (y, a, b, środek z, n);
  `punkt(kat, y, wys)` daje punkt powierzchni do fałd i ozdób (kąt jak w lofcie: 0° = +X, 90° = tył, 180° = −X,
  270° = przód). Środek pierścieni trzymać stały — loft stawia pierścień prostopadle do osi, więc zmiana środka
  przechyla pierścienie (już 0,01 między sąsiednimi pierścieniami przesuwa przód i tył o ~0,08 w pionie).
  `zwoj` (zamknięty wałek po powierzchni) i `grzbiet` (wypukła łata / żeberko po powierzchni).
- `kaptur_miekki(...)` — kaptur: Oslona (KAPTUR: kropla zwężona do karku, bez dzwonu) + wałek brzegu wokół twarzy
  (BRZEG_V3) + `rabek_i_faldy` (fałdy FALDY_V3 na plecach i bokach, zawinięty rąbek) + zwój pod brodą. Twarz
  odsłonięta: przód bryły w strefie twarzy leży tuż za płaszczyzną twarzy (z ≈ 0,71), brzeg obejmuje twarz z boków
  i z góry. Własna `oslona` może podmienić kształt (np. hełm-skorupa skarabeusza: ten sam kropla-kształt bez fałd).
- `zawoj(...)` — turban: chusta pod spodem (Oslona zwężona ku górze, z brzegiem przy policzkach), kopuła, zwoje
  (ZWOJE_V3; `Oslona.zwoj`: zamknięte wałki po powierzchni kopuły, przechylone na przemian — krzyżują się na czole
  i z tyłu; `starty` = kąt początku każdego zwoju, domyślnie 270), szal pod brodą; koniec szala dodaje moduł zestawu.
- `czapka(...)` — czapka z klinów (CZAPKA: niższa okrągła kopuła, z tyłu łukiem do karku), kliny w kolorach, jasne
  szwy na granicach klinów, guzik na czubku, daszek i nauszniki dodaje moduł zestawu.

Wymiary ciała (7 ras, sprawdzone 18.12): klocek głowy x ±0,85, y 1,85–3,35, z ±0,75; mordka do y 1,86 (z 0,74–0,78),
oczy do y 2,94, pręgi czoła do y 3,32; wąsy x do ±1,17 na z 0,76–0,78 (y 2,12–2,48); uszy x 0,35–1,14 (elf 1,47),
y 3,11–3,91 (elf do 4,45); tułów górny do y 1,90 (z ±0,60), ramię x 0,55–1,17, y 1,41–1,87. Dół kaptura i chusty
opiera się na barkach (w spoczynku ok. 0,2 studa w górze ramienia — tak jak stare hełmy, ok. 0,23).

Polecenia:
    python -B swiat/postacie/zbroje_gladkie_kaptury.py gra [zestaw…]     # hełmy do wynik/zbroje_gladkie (GLB gry),
        # kontrola zestawu z klipami, kontrola w klipach klasy (też stary hełm z _pilot…/_stare_glb do porównania),
        # plansze potoku i zbiorcza _pilot_kaptury_pustyni/_szesc_v3.jpg (gra stary | v3); --bez-kontroli,
        # --bez-budowy (GLB i rendery już zbudowane: same kontrole i plansze), --tylko-plansze (wyniki z plików),
        # --tylko-klasy (z --bez-budowy: kontrola zestawu z pliku, kontrola w klipach klasy od nowa)
    python -B swiat/postacie/zbroje_gladkie_kaptury.py pilot [zestaw…]   # próbka w _pilot_kaptury_pustyni/ (gra bez
        # zmian): budowa, kontrola 7 ras w spoczynku, plansze; --bez-kota (bez renderów kota), --szybko
    python -B swiat/postacie/zbroje_gladkie_kaptury.py kontrola          # sama kontrola próbki na zbudowanych GLB
Zestaw można podać końcówką id (np. `gra wydmy latawiec`). Wgranie do Roblox (osobno, po budowie):
    python -B swiat/postacie/zbroje_gladkie_roblox.py wgraj <zestaw> --nowa-wersja --tylko helm
"""
import json
import math
import os
import shutil
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

from swiat.postacie import zbroje_gladkie as ZG  # noqa: E402

loft, stozek, kula = ZG.loft, ZG.stozek, ZG.kula


def _se(v, n):
    return math.copysign(abs(v) ** (2.0 / n), v)


# =========================================================================== miękka bryła wokół głowy
class Oslona:
    """Pierścienie (y, a, b, środek z, n) → gładka bryła loftu. Pierścienie zagęszczone PCHIP (`ile`); `gora` > 0
    zagęszcza je ku wierzchowi (0 = równo, 1 = rozkład sinusowy) — kopuła bez płaskich ścianek jak dach."""

    def __init__(self, Y, A, B, C, N, ile=20, gora=0.0):
        import numpy as np
        from scipy.interpolate import PchipInterpolator
        self.Y = list(Y)
        self.f = PchipInterpolator(np.array(Y, float), np.column_stack([A, B, C, N]))
        t = np.linspace(0.0, 1.0, ile)
        t = (1.0 - gora) * t + gora * np.sin(t * math.pi / 2.0)
        self.ys = [float(Y[0] + (Y[-1] - Y[0]) * u) for u in t]

    def przekroj(self, y):
        y = min(self.Y[-1], max(self.Y[0], y))
        a, b, c, n = (float(v) for v in self.f(y))
        return a, b, c, n

    def punkt(self, kat, y, wys=0.0):
        """Punkt powierzchni (kąt jak w lofcie) odsunięty o `wys` wzdłuż normalnej przekroju."""
        a, b, c, n = self.przekroj(y)
        k = math.radians(kat)
        X, Z = _se(math.cos(k), n), _se(math.sin(k), n)
        x, zl = a * X, b * Z                                  # zl: + = do tyłu
        gx = math.copysign(abs(x / a) ** (n - 1.0), x) / a
        gz = math.copysign(abs(zl / b) ** (n - 1.0), zl) / b
        d = math.hypot(gx, gz) or 1.0
        return (x + gx / d * wys, y, c - zl - gz / d * wys)

    def styczna(self, kat, y):
        p0, p1 = self.punkt(kat - 1.0, y), self.punkt(kat + 1.0, y)
        v = (p1[0] - p0[0], 0.0, p1[2] - p0[2])
        d = math.hypot(v[0], v[2]) or 1.0
        return (v[0] / d, 0.0, v[2] / d)

    def bryla(self, S, ton, tony=None, konce=("plaski", "kopula"), kopula=0.5, segm=36, **kw):
        rr = [self.przekroj(y) for y in self.ys]
        return loft(S, [(0.0, y, r[2]) for y, r in zip(self.ys, rr)], [r[0] for r in rr], [r[1] for r in rr], ton,
                    n=[r[3] for r in rr], segm=segm, konce=konce, kopula=kopula, bez_decymacji=True, tony=tony or [],
                    **kw)

    def zwoj(self, S, y0, wy, gl, ton, przechyl=0.0, tyl=0.0, wys=None, start=270.0, ile=49, tony=None, segm=12, **kw):
        """Zamknięty zwój tkaniny po powierzchni bryły (turban): środek wałka na wysokości y0 + przechyl·cos(kąt)
        + tyl·sin(kąt) (przechyl > 0 — wyżej na lewym boku kota, tyl > 0 — wyżej z tyłu), wysunięty o `wys`
        (domyślnie 0,4·gl) na zewnątrz. Początek i koniec na kącie `start` (przód — tam medalion zakrywa styk)."""
        wys = 0.4 * gl if wys is None else wys
        pts, aa, bb = [], [], []
        for i in range(ile):
            k = start + 360.0 * i / (ile - 1.0)
            r = math.radians(k)
            y = y0 + przechyl * math.cos(r) + tyl * math.sin(r)
            pts.append(self.punkt(k, y, wys))
            u = min(i, ile - 1 - i)
            f = 0.72 if u == 0 else (0.9 if u == 1 else 1.0)              # końce chowają się pod medalionem
            aa.append(wy * f)
            bb.append(gl * f)
        return loft(S, pts, aa, bb, ton, n=2.2, segm=segm, szer=(0, 1, 0), konce=("kopula", "kopula"), kopula=0.5,
                    tony=tony or [], **kw)

    def grzbiet(self, S, kat0, kat1, y0, y1, szer, wys, ton, tony=None, zanurz=0.012, ile=7, segm=10, ile_loftu=9,
                **kw):
        """Fałda: wypukły grzbiet po powierzchni od (kat0, y0) do (kat1, y1); `szer` i `wys` — połowy szerokości
        i wysokości przekroju (liczby albo listy po 3: początek, środek, koniec)."""
        pts = []
        for i in range(ile):
            u = i / (ile - 1.0)
            pts.append(self.punkt(kat0 + (kat1 - kat0) * u, y0 + (y1 - y0) * u, -zanurz))
        km, ym = (kat0 + kat1) / 2.0, (y0 + y1) / 2.0
        sz = szer if isinstance(szer, (list, tuple)) else [szer * 0.6, szer, szer * 0.55]
        wy = wys if isinstance(wys, (list, tuple)) else [wys * 0.6, wys, wys * 0.5]
        def trzy(v, u):
            return v[0] + (v[1] - v[0]) * u * 2.0 if u <= 0.5 else v[1] + (v[2] - v[1]) * (u - 0.5) * 2.0
        us = [i / (ile - 1.0) for i in range(ile)]
        return loft(S, pts, [trzy(sz, u) for u in us], [trzy(wy, u) for u in us], ton, n=2.0, segm=segm,
                    szer=self.styczna(km, ym), konce=("kopula", "kopula"), kopula=0.6, ile=ile_loftu, tony=tony or [],
                    **kw)


def _luk_wstegi(S, pts, gl, wy, ton, tony=None, ile=0, **kw):
    """Wałek / wstęga tkaniny po łamanej `pts`; `gl` = połowa grubości (z), `wy` = połowa wysokości (w płaszczyźnie);
    `ile` — liczba pierścieni (0 = 3 na punkt łamanej, jak w v2)."""
    return loft(S, pts, gl, wy, ton, n=2.2, segm=12, szer=(0, 0, 1), konce=("kopula", "kopula"), kopula=0.7,
                ile=ile or max(9, 3 * len(pts)), tony=tony or [], **kw)


def _symetrycznie(pol):
    """Łamana od prawej (−X) przez środek do lewej (+X) z połówki podanej od lewej (+X) do środka (x = 0)."""
    return [(-x, y, z) for x, y, z in pol] + [(x, y, z) for x, y, z in pol[::-1][1:]]


# =========================================================================== kaptur
# Runda 3 (Karol 21.12): v2 z tyłu nadal czytał się jak walec, a dół rozszerzał w dzwon. Teraz sylwetka jak kropla:
# najszerzej na wysokości potylicy (y 3,0–3,4), niżej łagodnie zwęża się do karku (z tyłu i z boku), wyżej kopuła.
# Środek przekroju DOKŁADNIE stały (z −0,13): pierścienie leżą poziomo. Już różnica 0,01 w środku między sąsiednimi
# pierścieniami przechyla je o kilka stopni i przesuwa przód/tył przekroju o ~0,08 w pionie (próba 21.12).
# Tył przekroju = −0,13 − B, przód = −0,13 + B: przód w strefie twarzy za płaszczyzną twarzy (z ≤ 0,725 do y 2,9,
# oczy do y 2,94), od y 3,1 przed nią — kaptur nachodzi na czoło. Wykładnik n: dół prawie prostokątny (obejmuje
# dolne rogi klocka głowy), wyżej okrągły (3,4–3,8 — przy n ≥ 5 z tyłu widać płaskie ściany, runda 3 próba 1);
# pas czoła nad brwiami przykrywa brzeg.
KAPTUR = dict(
    Y=[1.84, 1.96, 2.20, 2.55, 2.85, 3.02, 3.15, 3.30, 3.42, 3.51, 3.59, 3.66, 3.73, 3.79, 3.84, 3.875, 3.895],
    A=[0.97, 1.01, 1.08, 1.15, 1.19, 1.20, 1.19, 1.18, 1.15, 1.06, 0.94, 0.815, 0.685, 0.55, 0.41, 0.26, 0.12],
    B=[0.73, 0.77, 0.815, 0.84, 0.855, 0.90, 0.94, 0.955, 0.94, 0.87, 0.775, 0.67, 0.56, 0.45, 0.33, 0.215, 0.10],
    # tył:  −0,86 −0,90 −0,945 −0,97 −0,985 −1,03 −1,07 −1,085 −1,07 −1,00 … łukiem do czubka (y ≈ 3,92)
    # przód: 0,60  0,64  0,685  0,71  0,725  0,77  0,81  0,825  0,81  0,74 …
    # b rośnie łagodnie aż do potylicy (bez progu z tyłu na y ≈ 3,1 — próba 3: skok b dla czoła robił z tyłu
    # poziomą krawędź jak brzeg wiaderka); pas czoła przykrywa brzeg. Wierzch: łuk ~paraboli między uszami
    # (na x 0,75 kaptur sięga y ≈ 3,7 — uszy kota, do y 3,91, wystają), ostatni pierścień mały, więc czubek bez guzika.
    C=[-0.13] * 17,
    N=[5.5, 5.0, 4.2, 3.5, 3.4, 3.5, 3.8, 4.3, 4.3, 3.8, 3.3, 2.9, 2.6, 2.4, 2.3, 2.2, 2.1], ile=20, gora=0.55)
KAPTUR_V2 = dict(  # próbka v2 (18.12) — dzwon: dół rozszerzony na barki; zostaje do porównania
    Y=[1.84, 1.96, 2.20, 2.55, 2.90, 3.12, 3.30, 3.42, 3.53, 3.63, 3.72, 3.80],
    A=[1.40, 1.31, 1.25, 1.22, 1.19, 1.17, 1.12, 1.03, 0.88, 0.70, 0.50, 0.30],
    B=[1.05, 0.99, 0.94, 0.91, 0.91, 1.01, 1.02, 0.92, 0.78, 0.62, 0.45, 0.27],
    C=[-0.26, -0.24, -0.22, -0.21, -0.2, -0.2, -0.2, -0.2, -0.2, -0.2, -0.2, -0.2],
    N=[2.5, 2.5, 2.6, 2.7, 2.8, 3.4, 3.4, 2.7, 2.5, 2.3, 2.2, 2.1])

# brzeg kaptura wokół twarzy (połówka od dołu lewego boku do środka czoła)
BRZEG = [(1.01, 1.98, 0.40), (1.03, 2.30, 0.48), (1.02, 2.70, 0.57), (0.97, 3.0, 0.65), (0.82, 3.23, 0.73),
         (0.62, 3.37, 0.79), (0.3, 3.41, 0.83), (0.0, 3.42, 0.84)]
# zwój pod brodą (połówka): od boku głowy do środka, poniżej mordki (y ≤ 1,86)
ZWOJ = [(1.03, 2.08, 0.36), (0.92, 1.90, 0.52), (0.55, 1.79, 0.72), (0.0, 1.75, 0.79)]
FALDY_TYLU = (40, 65, 90, 115, 140)               # kąty fałd na plecach (90 = środek)
# brzeg v3: niżej na czole (przykrywa pas czoła nad brwiami, środek lekko w dół jak na ikonie) i wyżej na skroniach
# (obejmuje przednie górne rogi klocka głowy); grubszy u góry — (x, y, z, pół grubości, pół wysokości)
BRZEG_V3 = [(1.01, 1.98, 0.42, 0.11, 0.13), (1.03, 2.30, 0.50, 0.11, 0.13), (1.01, 2.68, 0.60, 0.11, 0.14),
            (0.93, 2.99, 0.70, 0.12, 0.17), (0.89, 3.21, 0.76, 0.145, 0.20), (0.79, 3.275, 0.78, 0.15, 0.21),
            (0.52, 3.225, 0.80, 0.15, 0.215), (0.26, 3.22, 0.815, 0.145, 0.20), (0.0, 3.21, 0.82, 0.145, 0.20)]
# fałdy v3: wachlarz — u góry rozłożone szeroko po potylicy, w dół zbiegają się do karku (kąt u dołu
# 90 + (k − 90)·0,35), najgrubsze w połowie, przy rąbku cienkie; cztery na plecach (bez środkowej — pionowe pręgi
# czytały się jak ściana, runda 3 próba 1)
FALDY_V3 = dict(faldy=(38, 62, 118, 142), zbieg=1.1, rozchyl=-0.65, y_gora=3.12, szer=(0.04, 0.13, 0.07),
                wys=(0.02, 0.075, 0.03), r_rabka=0.062, ile_rabka=1.0, segm=8, ile_faldy=7)


def rabek_i_faldy(S, O, ton, jasny, cien, y_rabka=1.87, y_gora=3.2, faldy=FALDY_TYLU, boki=True, r_rabka=0.075,
                  glebia=1.0, zbieg=0.6, rozchyl=0.18, szer=(0.05, 0.13, 0.17), wys=(0.02, 0.06, 0.075), ile_rabka=2.0,
                  segm=10, ile_faldy=9):
    """Dół tkaniny: zawinięty rąbek wzdłuż dolnej krawędzi (tył i boki, przód zostaje dla zwoju pod brodą) i szerokie,
    miękkie fałdy od wierzchu ku rąbkowi. Kąt fałdy u góry = 90 + (k − 90)·zbieg, u dołu = k + (k − 90)·rozchyl;
    szer / wys — połowy przekroju fałdy (góra, środek, dół). Domyślne wartości = v2 (fałdy rozchodzą się w dół)."""
    cz = []
    pts = [O.punkt(k, y_rabka, 0.0) for k in range(-16, 197, 9)]
    cz.append(loft(S, pts, r_rabka, r_rabka * 0.9, ton, n=2.0, segm=segm, szer=(0, 1, 0), konce=("kopula", "kopula"),
                   kopula=0.6, ile=int(len(pts) * ile_rabka), tony=[{"ny": [0.35, 1.0], "ton": jasny},
                                                                    {"ny": [-1.0, -0.4], "ton": cien}]))
    for k in faldy:
        k1 = k + (k - 90) * rozchyl
        cz.append(O.grzbiet(S, 90 + (k - 90) * zbieg, k1, y_gora, y_rabka + 0.06, list(szer),
                            [wys[0], wys[1] * glebia, wys[2] * glebia], ton, zanurz=0.02, segm=segm, ile_loftu=ile_faldy,
                            tony=[{"ny": [0.4, 1.0], "ton": jasny}, {"n": [0, -1, 0, 0.6], "ton": cien}]))
    if boki:
        for k0, k1 in ((10, 4), (170, 176)):
            cz.append(O.grzbiet(S, k0, k1, y_gora - 0.35, y_rabka + 0.06, [s * 0.8 for s in szer],
                                [wys[0], wys[1] * 0.83 * glebia, wys[2] * 0.8 * glebia], ton, zanurz=0.02, segm=segm,
                                ile_loftu=ile_faldy,
                                tony=[{"ny": [0.4, 1.0], "ton": jasny}]))
    return cz


def kaptur_miekki(S, ton="a", jasny="aj", cien="ad", wnetrze="c", faldy=True, zwoj=True, oslona=None, brzeg=BRZEG,
                  gl_brzegu=0.115, wy_brzegu=0.14, tony=None, faldy_kw=None, bruzdy=(52, 77, 103, 128),
                  y_bruzd=(1.8, 2.55), ile_brzegu=0, ile_zwoju=0, segm=36, brzeg_staly=False, kopula=0.5,
                  swiatlo=0.55, cien_dolu=None):
    """Kaptur z tkaniny: (części, Oslona). Uszy kota wychodzą w osłonach (pole „uszy” przedmiotu).
    `faldy_kw` — ustawienia rabek_i_faldy (FALDY_V3 = runda 3); `ile_*` — liczba pierścieni wałków (0 = jak v2);
    `bruzdy` — kąty ciemnych pasów między fałdami (v3: brak — pionowe pasy czytały się jak ściana)."""
    O = oslona or Oslona(**KAPTUR)
    # jasny ton od ny ≥ `swiatlo` (v2: 0,55 — jasne „wieczko” odcięte linią czytało się jak pokrywka wiaderka;
    # v3: 0,86 — mały blask na czubku); `cien_dolu` — ciemny ton tam, gdzie zwężający się dół patrzy w dół (ny ≤)
    tt = [{"ny": [swiatlo, 1.0], "ton": jasny},
          {"kat": [238, 302], "y": [1.9, 3.12], "ton": wnetrze}]            # cień otworu na twarz (boki)
    if cien_dolu is not None:
        tt.append({"ny": [-1.0, cien_dolu], "ton": cien})
    if faldy:                                   # bruzdy między fałdami, tylko nisko (wyżej tkanina gładka)
        for k in bruzdy:
            tt.append({"kat": [k - 3.0, k + 3.0], "y": list(y_bruzd), "ton": cien})
    cz = [O.bryla(S, ton, tt + (tony or []), segm=segm, kopula=kopula)]
    # wałek brzegu wokół twarzy (górą przykrywa przednią krawędź klocka głowy); punkty brzegu mogą nieść własne
    # półgrubość i półwysokość (x, y, z, gl, wy)
    if len(brzeg[0]) == 5:
        gl_brzegu = [p[3] for p in brzeg] + [p[3] for p in brzeg[::-1][1:]]
        wy_brzegu = [p[4] for p in brzeg] + [p[4] for p in brzeg[::-1][1:]]
        brzeg = [p[:3] for p in brzeg]
    cz.append(_luk_wstegi(S, _symetrycznie(brzeg), gl_brzegu, wy_brzegu, ton, ile=ile_brzegu,
                          tony=[{"ny": [0.5, 1.0], "ton": jasny}, {"n": [0, 0, -1, 0.5], "ton": wnetrze}],
                          **({"bez_decymacji": True} if brzeg_staly else {})))   # brzeg_staly: przykrywa rogi czoła
    if faldy:
        cz += rabek_i_faldy(S, O, ton, jasny, cien, **(faldy_kw or {}))
    if zwoj:                                    # zwój tkaniny pod brodą (dwa wałki, dolny ciemniejszy)
        cz.append(_luk_wstegi(S, _symetrycznie(ZWOJ), 0.085, 0.085, ton, ile=ile_zwoju,
                              tony=[{"ny": [0.4, 1.0], "ton": jasny}]))
        nizej = [(x * 0.96, y - 0.1, z + 0.02) for x, y, z in ZWOJ[1:]]
        cz.append(_luk_wstegi(S, _symetrycznie(nizej), 0.07, 0.07, cien, ile=ile_zwoju,
                              tony=[{"ny": [0.4, 1.0], "ton": ton}]))
    return cz, O


# =========================================================================== zawój (turban)
# Runda 3 (21.12): chusta zwęża się do karku jak kaptur (kropla, nie dzwon); kopuła okrągła — najszerzej tuż nad
# czołem (y 3,1–3,3), wyżej szybko się zaokrągla, więc zwoje leżą na coraz mniejszych pierścieniach (nie na bębnie).
CHUSTA = dict(  # tył −0,86 → −0,985 (y 2,85–3,05), przód 0,60 → 0,725 (za płaszczyzną twarzy)
    Y=[1.84, 1.96, 2.20, 2.55, 2.85, 3.05, 3.15],
    A=[0.97, 1.00, 1.06, 1.12, 1.15, 1.14, 1.12],
    B=[0.73, 0.77, 0.81, 0.835, 0.85, 0.855, 0.85],
    C=[-0.13] * 7,
    N=[5.5, 5.0, 4.2, 3.5, 3.4, 3.5, 3.5], ile=16)
KOPULA_ZAWOJU = dict(  # okrągła (n ≤ 3,6); przednie rogi klocka przykrywają zwoje i medalion
    Y=[2.98, 3.12, 3.26, 3.40, 3.52, 3.63, 3.73, 3.81],
    A=[1.07, 1.11, 1.12, 1.09, 1.01, 0.87, 0.66, 0.42],
    B=[0.95, 0.99, 1.00, 0.97, 0.89, 0.77, 0.59, 0.38],
    C=[-0.04] * 8,
    N=[3.4, 3.6, 3.8, 3.6, 3.0, 2.7, 2.4, 2.2], ile=16)
CHUSTA_V2 = dict(  # próbka v2 (18.12) — dzwon; zostaje do porównania
    Y=[1.84, 1.96, 2.25, 2.60, 2.90, 3.12],
    A=[1.42, 1.33, 1.24, 1.16, 1.08, 1.02],
    B=[1.04, 0.98, 0.93, 0.89, 0.85, 0.82],
    C=[-0.26, -0.24, -0.22, -0.21, -0.2, -0.2],
    N=[2.5, 2.5, 2.6, 2.7, 2.8, 2.8])
KOPULA_ZAWOJU_V2 = dict(  # próbka v2 — bęben do y 3,5
    Y=[2.98, 3.16, 3.34, 3.50, 3.64, 3.74],
    A=[1.07, 1.15, 1.17, 1.06, 0.86, 0.60],
    B=[0.88, 0.96, 0.98, 0.89, 0.73, 0.52],
    C=[-0.06, -0.06, -0.06, -0.06, -0.06, -0.06],
    N=[2.9, 2.9, 2.9, 2.6, 2.4, 2.2])
# zwoje: (y0, przechył L–P, wznios z tyłu, pół wysokości, pół grubości, ton) — trzy grube jak na ikonie i mały u góry
ZWOJE = [(3.11, 0.0, 0.0, 0.14, 0.11, "a"),          # zwój nad brwiami (przykrywa przednią krawędź głowy)
         (3.38, 0.16, 0.03, 0.14, 0.11, "a"),        # dwa skośne zwoje krzyżujące się na czole i z tyłu
         (3.40, -0.16, 0.03, 0.13, 0.105, "aj"),
         (3.62, 0.05, -0.02, 0.1, 0.085, "a")]       # górny zwój pod czubkiem
# v3: wszystkie zwoje skośne na przemian (z tyłu krzyżują się jak X, żaden nie jest poziomą obręczą bębna), skośne
# z tyłu wyżej (wznios 0,06) — leżą tam na węższych pierścieniach kopuły; dolny przy czole jak w v2 (y 3,11)
ZWOJE_V3 = [(3.12, 0.08, 0.0, 0.14, 0.11, "a"),
            (3.38, 0.18, 0.06, 0.14, 0.11, "a"),
            (3.40, -0.18, 0.06, 0.13, 0.105, "aj"),
            (3.63, -0.06, 0.0, 0.1, 0.085, "a")]
BRZEG_CHUSTY = [(1.02, 1.98, 0.40), (1.03, 2.30, 0.48), (1.02, 2.70, 0.57), (0.98, 2.94, 0.66), (0.93, 3.06, 0.74)]


def zawoj(S, ton="a", jasny="aj", cien="ad", wnetrze="c", zwoje=ZWOJE, szal=True, chusta=None, kopula=None,
          faldy_kw=None, faldy=(45, 67, 90, 113, 135), bruzdy=(56, 79, 101, 124), ile_zwoju=49, ile_wstegi=0, segm=36,
          segm_zwoju=12, swiatlo=0.55, cien_dolu=None, starty=None):
    """Turban: (części, kopuła). Chusta pod spodem obejmuje tył i boki głowy, kopuła i zwoje przykrywają wierzch;
    szal pod brodą (dwa wałki). Medalion, koniec szala i uszy dodaje moduł zestawu. `starty` — kąt styku każdego
    zwoju (domyślnie 270 = przód, pod medalionem; Karol 21.12: turban bez medalionu chowa styk pod supłem albo wężem)."""
    C = Oslona(**(chusta or CHUSTA))
    K = Oslona(**(kopula or KOPULA_ZAWOJU))
    tt = [{"ny": [swiatlo, 1.0], "ton": jasny}, {"kat": [238, 302], "y": [1.9, 3.0], "ton": wnetrze}]
    if cien_dolu is not None:
        tt.append({"ny": [-1.0, cien_dolu], "ton": cien})
    for k in bruzdy:                                                          # bruzdy między fałdami chusty
        tt.append({"kat": [k - 3.0, k + 3.0], "y": [1.8, 2.5], "ton": cien})
    cz = [C.bryla(S, ton, tt, konce=("plaski", "plaski"), segm=segm)]
    cz.append(K.bryla(S, ton, [{"ny": [0.88, 1.0], "ton": jasny}, {"ny": [-1.0, -0.5], "ton": wnetrze}],
                      konce=("plaski", "kopula"), kopula=0.55, segm=segm))
    for i, (y0, prz, tyl, wy, gl, tz) in enumerate(zwoje):                    # zwoje turbanu
        cz.append(K.zwoj(S, y0, wy, gl, tz, przechyl=prz, tyl=tyl, ile=ile_zwoju, segm=segm_zwoju,
                         start=starty[i] if starty else 270.0,
                         tony=[{"ny": [0.5, 1.0], "ton": jasny}, {"ny": [-1.0, -0.5], "ton": cien}]))
    # brzeg chusty przy policzkach (wałek od szala do zwoju nad brwiami)
    for zn in (1, -1):
        cz.append(_luk_wstegi(S, [(zn * x, y, z) for x, y, z in BRZEG_CHUSTY], 0.1, 0.11, ton, ile=ile_wstegi,
                              tony=[{"ny": [0.5, 1.0], "ton": jasny}]))
    kw = dict(y_gora=2.95, faldy=faldy, glebia=1.15)
    kw.update(faldy_kw or {})
    cz += rabek_i_faldy(S, C, ton, jasny, cien, **kw)
    if szal:
        cz.append(_luk_wstegi(S, _symetrycznie(ZWOJ), 0.09, 0.09, ton, ile=ile_wstegi,
                              tony=[{"ny": [0.4, 1.0], "ton": jasny}]))
        nizej = [(x * 0.96, y - 0.11, z + 0.02) for x, y, z in ZWOJ[1:]]
        cz.append(_luk_wstegi(S, _symetrycznie(nizej), 0.075, 0.075, cien, ile=ile_wstegi,
                              tony=[{"ny": [0.4, 1.0], "ton": ton}]))
    return cz, K


# =========================================================================== czapka (Karol 21.12, zadanie: kaptury Pustyni v3)
# Czapka z daszkiem i nausznikami (Puszczacz Latawców): ta sama kropla co KAPTUR (środek z −0,13, z boku łuk do karku),
# ale dół wyżej (y 2,10 — z tyłu kończy się na karku, futro pod spodem widać jak pod czapką) i niższa kopuła (wierzch
# y 3,80 zamiast 3,895: wysokości nad klockiem głowy ściśnięte ×0,8). Nauszniki, daszek i sznurki dodaje moduł zestawu.
# runda 2: okrągła, niska kopuła (n niższe, wierzch y 3,74) — runda 1 z n kaptura była z tyłu skrzynką; n jak w kapturze
# tylko na y 3,02–3,42 (przednie górne rogi klocka głowy pod brzegiem — zapas pokrycia ≥ 0,05)
CZAPKA = dict(
    Y=[2.10, 2.20, 2.55, 2.85, 3.02, 3.15, 3.30, 3.42, 3.50, 3.56, 3.61, 3.655, 3.69, 3.715, 3.73],
    A=[1.06, 1.08, 1.15, 1.19, 1.20, 1.19, 1.18, 1.13, 1.06, 0.96, 0.84, 0.70, 0.54, 0.37, 0.19],
    B=[0.80, 0.815, 0.84, 0.855, 0.90, 0.94, 0.955, 0.945, 0.87, 0.79, 0.69, 0.575, 0.445, 0.305, 0.16],
    C=[-0.13] * 15,  # y 3,30–3,42: N 4,6 / 4,4 i b 0,945 — przednie rogi głowy z zapasem ≥ 0,05 (było 0,043)
    N=[4.4, 4.2, 3.3, 3.1, 3.5, 3.8, 4.6, 4.4, 3.2, 2.8, 2.55, 2.35, 2.2, 2.1, 2.05], ile=18, gora=0.55)


def czapka(S, ton="a", jasny="aj", cien="ad", wnetrze="c", panele=None, brzeg_ton=None, brzeg_jasny=None, guzik=None,
           oslona=None, y_rabka=2.13, r_rabka=None, segm=32, kopula=0.3, swiatlo=1.01, szwy=None, y_szwow=3.0):
    """Czapka z paneli: (części, Oslona). `panele` — lista (kąt środka, ton) klinów od wierzchu do rąbka (łata koło
    łaty, między nimi 2° tonu bazowego jak szew; szerokość klina = 360° / liczba klinów); brzeg wokół twarzy jak
    BRZEG_V3 (przykrywa pas czoła), rąbek z tyłu i po bokach tylko z `r_rabka` (runda 2: ciemny rąbek pod jednolitą łatą
    czytał się z tyłu jak obręcz wiaderka — dół czapki kończy fazka płaskiego końca bryły), `guzik` — ton guzika na czubku, `szwy` — ton cienkich wypukłych szwów na granicach klinów, od guzika
    do `y_szwow` (tylko kopuła). Bez fałd (czapka jest szyta z płatów, nie drapowana)."""
    O = oslona or Oslona(**CZAPKA)
    pol = 180.0 / max(1, len(panele or ())) - 1.0
    tt = [{"kat": [(k - pol) % 360.0, (k + pol) % 360.0], "ton": t} for k, t in (panele or [])]
    tt += [{"ny": [swiatlo, 1.0], "ton": jasny}, {"kat": [238, 302], "y": [1.9, 3.12], "ton": wnetrze}]
    cz = [O.bryla(S, ton, tt, segm=segm, kopula=kopula)]
    br = BRZEG_V3
    gl = [p[3] for p in br] + [p[3] for p in br[::-1][1:]]
    wy = [p[4] for p in br] + [p[4] for p in br[::-1][1:]]
    cz.append(_luk_wstegi(S, _symetrycznie([p[:3] for p in br]), gl, wy, brzeg_ton or ton, ile=21, bez_decymacji=True,
                          tony=[{"ny": [0.5, 1.0], "ton": brzeg_jasny or jasny}, {"n": [0, 0, -1, 0.5], "ton": wnetrze}]))
    if r_rabka:
        cz += rabek_i_faldy(S, O, brzeg_ton or ton, brzeg_jasny or jasny, cien, y_rabka=y_rabka, faldy=(), boki=False,
                            r_rabka=r_rabka, ile_rabka=1.0, segm=8)
    if szwy and panele:
        for k, _t in panele:
            g = (k + pol + 1.0) % 360.0
            if 235.0 <= g <= 305.0:                            # nad daszkiem szwu nie widać
                continue
            cz.append(O.grzbiet(S, g, g, O.Y[-1] - 0.03, y_szwow, [0.012, 0.018, 0.014], [0.008, 0.014, 0.01], szwy,
                                zanurz=0.006, segm=6, ile_loftu=9))
    if guzik:
        cz.append(kula(S, (0.0, O.Y[-1] - 0.01, O.przekroj(O.Y[-1])[2]), 0.085, guzik, skala=(1.0, 0.6, 1.0), segm=10,
                       n=5))
    return cz, O


# =========================================================================== budowa sześciu nakryć, kontrola, plansze
PILOT = os.path.join(TU, "wynik", "_pilot_kaptury_pustyni")
UJECIA_CZESCI = [("przod", (0.0, 0.1, 1.0)), ("bok", (1.0, 0.1, 0.0)), ("tyl", (0.0, 0.12, -1.0)),
                 ("34", (0.7, 0.22, 1.0))]
UJECIA_KOTA_P = (("czlowiek", "idle", "przod"), ("czlowiek", "idle", "bok"), ("czlowiek", "idle", "tyl"),
                 ("czlowiek", "idle", "bohater"), ("elf", "idle", "tyl34"))
UJECIA_KOTA_SZYBKO = (("czlowiek", "idle", "bok"), ("czlowiek", "idle", "tyl"), ("czlowiek", "idle", "bohater"))
SZTUKI = (("pustynia_epik_cierniogon", "cierniogon_helm"), ("pustynia_rzadki_karawana", "karawana_helm"),
          ("pustynia_epik_skarabeusz", "skarabeusz_helm"), ("pustynia_rzadki_wydmy", "wydmy_helm"),
          ("pustynia_zwykly_latawiec", "latawiec_helm"), ("pustynia_zwykly_zaklinacz", "zaklinacz_helm"))
# klipy klasy do kontroli w ruchu: spoczynek, chód i ataki (zwiadowca także z łukiem, wojownik z mieczem)
KLIPY_KLASY = {"wojownik": ("idle", "idle_miecz", "chod", "atak", "atak_mlot", "atak_topor", "atak_pchniecie", "blok"),
               "zwiadowca": ("idle", "idle_luk", "chod", "chod_luk", "atak", "strzal", "strzal_luk", "atak_luk"),
               "mag": ("idle", "chod", "atak", "czar", "kula_ognia", "lodowy_pocisk")}


def _wybor(argv):
    """Zestawy z argumentów (pełne id albo jego końcówka, np. „latawiec”); bez argumentów — wszystkie sześć."""
    chce = [a for a in argv if not a.startswith("--")]
    if not chce:
        return [z for z, _f in SZTUKI]
    wyn = [z for z, _f in SZTUKI if any(z == c or z.endswith("_" + c) for c in chce)]
    if not wyn:
        sys.exit("nie znam zestawu: %s (są: %s)" % (chce, ", ".join(z for z, _f in SZTUKI)))
    return wyn


def _helmy(zestawy=None):
    from swiat.postacie import zbroje_gladkie_pustynia as P
    from swiat.postacie.zbroje_gladkie_legendy import KAMERA
    ZG._dolacz()
    wynik = []
    for zid, fn in SZTUKI:
        if zestawy and zid not in zestawy:
            continue
        z = ZG.opis_zestawu(zid)
        h = getattr(P, fn)()
        h["ujecia"] = [{"nazwa": "czesc", "kamera": KAMERA["helm"]}] + [{"nazwa": n, "kamera": k}
                                                                         for n, k in UJECIA_CZESCI]
        wynik.append((z, ZG._uzupelnij(h)))
    return wynik


def _zarejestruj_pilota(helmy):
    """Zestawy „pilot_<id>” z samym hełmem (kontrola liczy hełm względem ciała 7 ras)."""
    for z, h in helmy:
        zz = dict(z, id="pilot_" + z["id"], przedmioty=[h])
        ZG.ZESTAWY[zz["id"]] = (lambda d=zz: json.loads(json.dumps(d)))


def buduj(tmp, koty=True, zestawy=None, gra=False, ujecia=UJECIA_KOTA_P):
    """Same hełmy wybranych zestawów: GLB do folderu gry (gra=True: wynik/zbroje_gladkie, tam gdzie reszta zestawu)
    albo próbki (PILOT); rendery części do PILOT/_rendery, przy grze także <id>_czesc.png do pamięci renderów planszy
    zestawu (ZG.CACHE), trójkąty dopisane do <zestaw>_trojkaty.json, efekty do <id>_efekty.json. Koty: reszta zestawu
    z wynik/zbroje_gladkie, hełm z folderu budowy; przy grze także ujęcia planszy zestawu (ZG.UJECIA_KOTA)."""
    helmy = _helmy(zestawy)
    wyj = ZG.WYNIK if gra else PILOT
    kesz = os.path.join(PILOT, "_rendery")
    for d in (wyj, kesz, ZG.CACHE):
        os.makedirs(d, exist_ok=True)
    ZG._blender({"wyj": wyj, "tmp": tmp, "zbroje": [{k: v for k, v in h.items() if k != "efekty"}
                                                     for _z, h in helmy]}, tmp)
    with open(os.path.join(tmp, "zbroje_wynik.json"), encoding="utf-8") as f:
        wynik = json.load(f)
    for z, h in helmy:
        for n, _k in UJECIA_CZESCI:
            shutil.copyfile(os.path.join(tmp, "%s_%s.png" % (h["id"], n)), os.path.join(kesz, "%s_%s.png" % (h["id"], n)))
        shutil.copyfile(os.path.join(tmp, h["id"] + "_czesc.png"), os.path.join(kesz, h["id"] + "_czesc.png"))
        if gra:
            shutil.copyfile(os.path.join(tmp, h["id"] + "_czesc.png"), os.path.join(ZG.CACHE, h["id"] + "_czesc.png"))
            if h.get("efekty"):
                with open(os.path.join(wyj, h["id"] + "_efekty.json"), "w", encoding="utf-8", newline="\n") as f:
                    json.dump(h["efekty"], f, ensure_ascii=False, indent=1)
            tp = os.path.join(wyj, z["id"] + "_trojkaty.json")
            tr = {}
            if os.path.isfile(tp):
                with open(tp, encoding="utf-8") as f:
                    tr = json.load(f)
            tr[h["id"]] = wynik[h["id"]]["trojkaty"]
            with open(tp, "w", encoding="utf-8", newline="\n") as f:
                json.dump(tr, f, ensure_ascii=False, indent=1)
        print("%s: trójkąty %s" % (h["id"], wynik[h["id"]]["trojkaty"]))
    if not koty:
        return helmy
    zad = []
    for z, h in helmy:
        reszta = [ZG._uzupelnij(p) for p in z["przedmioty"] if p["rzecz"] != "helm"]
        zbroje = [{"glb": os.path.join(wyj, h["id"] + ".glb"), "siatki": h["siatki"]}]
        zbroje += [{"glb": os.path.join(ZG.WYNIK, p["id"] + ".glb"), "siatki": p["siatki"]} for p in reszta]
        zz = dict(z, przedmioty=[h] + reszta)
        paki, tmp_h = {}, os.path.join(tmp, h["id"])           # pakiety kotów osobno dla każdej sztuki
        os.makedirs(tmp_h, exist_ok=True)
        lista = [(r, k, kd, os.path.join(kesz, "%s_kot_%s_%s_%s.jpg" % (h["id"], r, k, kd))) for r, k, kd in ujecia]
        if gra:
            lista += [(r, k, kd, os.path.join(ZG.CACHE, "%s_kot_%s_%s_%s.jpg" % (z["id"], r, k, kd)))
                      for r, k, kd in ZG.UJECIA_KOTA]
        for rasa, klip, kadr, plik in lista:
            if rasa not in paki:
                paki[rasa] = ZG._kot(rasa, zz, tmp_h)
            p, pak = paki[rasa]
            kl = next(k for k in p.klipy if k.nazwa == klip)
            klatka = 0 if klip == "idle" else int(round(kl.dlugosc * z.get("chwila_ataku", 0.45)))
            zad.append({"plik_pakietu": pak, "id_modelu": p.id, "zbroje": zbroje, "klip": klip, "klatka": klatka,
                        "kierunek": ZG.KADRY[kadr], "tmp": tmp, "rozmiar": 760, "wyj": plik})
    ZG._blender({"wyj": wyj, "tmp": tmp, "koty": zad}, tmp)
    return helmy


def kontrola(helmy=None, zestawy=None):
    """Próbka: sam hełm z folderu PILOT względem ciała 7 ras (spoczynek; z --klipy także klipy świata)."""
    helmy = helmy or _helmy(zestawy)
    _zarejestruj_pilota(helmy)
    stary = ZG.WYNIK
    ZG.WYNIK = PILOT
    wyn = {}
    try:
        for z, _h in helmy:
            print("== kontrola", z["id"], "(sam hełm)")
            wyn[z["id"]] = ZG.kontrola("pilot_" + z["id"], klipy="--klipy" in sys.argv)
    finally:
        ZG.WYNIK = stary
    return wyn


# --------------------------------------------------------------------------- kontrola w klipach klasy (gra)
_ODN = {}


def _postac_klasy(rasa, klasa):
    """Kot rasy z klipami walki klasy (bez broni w łapie — liczymy nakrycie głowy, nie broń)."""
    import copy
    from swiat.postacie import kot_walka as KW
    from swiat.postacie import pula_wojownika as PW
    from swiat.postacie import pula_wojownika_stroje as PS
    if klasa == "mag":
        return PS.cialo_rasy(rasa)                           # koty ras mają klipy Kota-Maga
    if klasa not in _ODN:
        if klasa == "wojownik":
            from swiat.postacie import kot_wojownik as M
        else:
            from swiat.postacie import kot_zwiadowca as M
        _ODN[klasa] = M.odniesienie()
    odn = _ODN[klasa]
    if rasa == "demon":
        q = copy.deepcopy(PS.cialo_rasy(rasa))
        q.klipy = []
        q = PW.KM.kopiuj_klipy(odn, q)
    else:
        q = KW.na_rasie(rasa, klasa, odn)
    q.zalozone = []
    q._bryly = None
    return q


class _Bryly:
    """Szybka głębokość punktów w sumie brył kilku powłok: liczone tylko punkty w skrzynce bryły (+ zasięg), wynik poza
    bryłą ucięty do −zasięg; głębokie trafienia (> 0,2) potwierdza liczba nawinięć (jak Powloka.glebokosc). Bez
    ograniczenia odległości w KD-drzewie — punkt głęboko w bryle (dalej od powierzchni niż zasięg) też jest w środku."""

    def __init__(self, powloki, zasieg=0.3):
        self.b = [x for O in powloki for x in O.bryly]
        self.zasieg = zasieg

    def gleb(self, Q):
        import numpy as np
        z = self.zasieg
        wyn = np.full(len(Q), -z)
        for drzewo, P, N, lo, hi, T in self.b:
            m = np.all((Q >= lo - z) & (Q <= hi + z), axis=1)
            if not m.any():
                continue
            Qm = Q[m]
            d, i = drzewo.query(Qm)
            g = -np.einsum("ij,ij->i", Qm - P[i], N[i])
            x = np.where(g > 0, np.minimum(g, d), -d)
            gl = np.where(x > 0.2)[0]
            if len(gl):
                zle = np.abs(ZG._nawiniecia(Qm[gl], T)) < 0.5
                x[gl[zle]] = -0.1
            wyn[m] = np.maximum(wyn[m], np.maximum(x, -z))
        return wyn


def _probka(P, ile):
    import numpy as np
    return P if len(P) <= ile else P[np.linspace(0, len(P) - 1, ile).astype(int)]


def kontrola_klas(zestaw_id, krok_klatek=3, wypisz=True, glb_helmu=None, rasy=None):
    """Nakrycie głowy w klipach klasy zestawu (KLIPY_KLASY) na 7 rasach. Liczby w studach, jak miara „ruch”
    zbroje_gladkie.kontrola — PONAD SPOCZYNEK, punkt po punkcie (dół kaptura opiera się na barkach i kołnierzu z
    założenia; liczy się to, co ruch dokłada):

    CIAŁO: klocki innych kości (ramiona, łapy, tułów, ogon; uszy są w osłonach, dłonie pod rękawicami) w nakryciu —
    w spoczynku najgłębszy punkt (kontakt dołu kaptura z barkami), w klipach najwięcej ponad spoczynek i ponad to, jak
    głęboko ten sam punkt wchodzi w goły klocek głowy (łapa przy policzku przenika głowę także bez nakrycia).
    ZBROJA: reszta zestawu (klata, naramienniki, rękawy, rękawice, pas) a nakrycie: w spoczynku najgłębiej w obie
    strony (część w nakryciu, nakrycie w części); w klipach — punkty części w nakryciu ponad spoczynek i ponad to, jak
    głęboko ten sam punkt wchodzi w goły klocek głowy (naramiennik, który w klipie łuku wchodzi w samą głowę, przenika
    ją także bez nakrycia — to sprawa klipu i kurtki). Zapisane też: surowo (bez odjęcia głowy) i jak głęboko część
    wchodzi w gołą głowę w tej klatce. `glb_helmu` — folder GLB nakrycia (np. kopia starego modelu do porównania)."""
    import numpy as np
    from scipy.spatial import cKDTree
    from swiat.postacie import pula_wojownika_stroje as S
    z = ZG.opis_zestawu(zestaw_id)
    klasa = z["klasa"]
    prz = [ZG._uzupelnij(p) for p in z["przedmioty"]]
    helm = next(p for p in prz if p["rzecz"] == "helm")
    stary = ZG.WYNIK
    if glb_helmu:
        ZG.WYNIK = glb_helmu
    try:
        ph = [O for O in ZG.powloki(helm) if O.kosc == "Head"]
    finally:
        ZG.WYNIK = stary
    H = _Bryly(ph)
    reszta = [(p, O) for p in prz if p["rzecz"] != "helm" for O in ZG.powloki(p)]
    sr = {k: np.array(v, float) for k, v in ZG.srodki().items()}
    PH = np.concatenate([b[1] for O in ph for b in O.bryly])
    drzewo_h = cKDTree(PH)
    rh = max(O.promien for O in ph)

    def rama(W, W0, k):
        R, t = W[k]
        R = np.array(R, float)
        return R, R @ (sr[k] - np.array(W0[k][1], float)) + np.array(t, float)

    wyn = {"klasa": klasa, "klipy": list(KLIPY_KLASY[klasa]), "glb_helmu": "stary" if glb_helmu else "v3",
           "cialo": {}, "zbroja": {}}
    zakryte = {k for p in prz for k in (p.get("zakrywa") or ())}
    for rasa in (rasy or S.RASY):
        q = _postac_klasy(rasa, klasa)
        dawny = S._CIALA.get(rasa)
        S._CIALA[rasa] = q
        try:
            p, wszystkie, _st = S.scena(rasa, [])
        finally:
            if dawny is not None:
                S._CIALA[rasa] = dawny
        glowa_b = S._rdzen(wszystkie).get("Head")
        cialo = [b for b in wszystkie if b["kosc"] not in ("Head", "LeftEar", "RightEar") and b["kosc"] not in zakryte]
        pkt = [_probka(S._punkty(b, 0.06), 300) for b in cialo]
        W0 = S.KM._fk(p, {})
        Rh0, ch0 = rama(W0, W0, "Head")
        czesci = []
        for pr, O in reszta:                                   # części zestawu blisko nakrycia (w spoczynku ≤ 0,8)
            P = np.concatenate([b[1] for b in O.bryly])
            R0, c0 = rama(W0, W0, O.kosc)
            d, _i = drzewo_h.query(((P @ R0.T + c0) - ch0) @ Rh0)
            if not (d < 0.8).any():
                continue
            Lh0 = ((PH @ Rh0.T + ch0) - c0) @ R0
            dh, _j = cKDTree(P).query(Lh0)
            czesci.append((pr, O, _probka(P[d < 0.8], 2500), _probka(PH[dh < 0.8], 2500), _Bryly([O])))
        cl = {"spoczynek": [-9.0, ""], "klipy": [0.0, "", ""]}
        zb = {}
        stan_c, stan_z = {}, {}
        lista = [("spoczynek", 0, None)]
        for kl in p.klipy:
            if kl.nazwa in KLIPY_KLASY[klasa]:
                krok = krok_klatek * 2 if kl.nazwa.startswith("idle") else krok_klatek
                lista += [(kl.nazwa, f, kl) for f in range(0, kl.dlugosc + 1, krok)]
        for nazwa, f, kl in lista:
            W = W0 if kl is None else S.KM._fk(p, S.KM._poza_klatki(p, kl, f))
            Rh, ch = rama(W, W0, "Head")
            for bi, (b, Q) in enumerate(zip(cialo, pkt)):
                Qw = S._swiat(W, b["kosc"], Q)
                L = (Qw - ch) @ Rh
                if np.linalg.norm(L, axis=1).min() > rh + 0.3:
                    if kl is None:
                        stan_c[bi] = np.full(len(Q), -0.3)
                    continue
                g = H.gleb(L)
                if kl is None:
                    stan_c[bi] = g
                    if g.max() > cl["spoczynek"][0]:
                        cl["spoczynek"] = [round(float(g.max()), 3), b["kosc"] + "/" + b["n"]]
                    continue
                nad = np.maximum(g, 0.0) - np.maximum(stan_c.get(bi, -0.3), 0.0)
                if nad.max() > 0 and glowa_b is not None:
                    gg = S._glebokosc(glowa_b, S._lokalnie(W, "Head", Qw))
                    nad = nad - np.maximum(gg, 0.0)
                x = float(nad.max())
                if x > cl["klipy"][0]:
                    cl["klipy"] = [round(x, 3), b["kosc"] + "/" + b["n"], "%s:%d" % (nazwa, f)]
            for pr, O, P, Ph, B in czesci:
                Ra, ca = rama(W, W0, O.kosc)
                Pw = P @ Ra.T + ca
                ga = H.gleb((Pw - ch) @ Rh)                                 # część w układzie nakrycia
                k = O.nazwa
                if kl is None:
                    gh = B.gleb(((Ph @ Rh.T + ch) - ca) @ Ra)               # nakrycie w układzie części
                    stan_z[k] = ga
                    zb[k] = {"spoczynek": [round(float(ga.max()), 3), round(float(gh.max()), 3)],
                             "klipy": [0.0, "", 0.0, 0.0]}
                    continue
                surowo = np.maximum(ga, 0) - np.maximum(stan_z[k], 0)
                if surowo.max() <= zb[k]["klipy"][0]:
                    continue
                gg = np.maximum(S._glebokosc(glowa_b, S._lokalnie(W, "Head", Pw)), 0) if glowa_b is not None else 0
                x = float((surowo - gg).max())
                if x > zb[k]["klipy"][0]:
                    zb[k]["klipy"] = [round(x, 3), "%s:%d" % (nazwa, f), round(float(surowo.max()), 3),
                                      round(float(np.max(gg)), 3)]
        wyn["cialo"][rasa] = cl
        wyn["zbroja"][rasa] = zb
        if wypisz:
            print("%-12s ciało: spoczynek %+.3f (%s) | klipy ponad spoczynek +%.3f (%s @ %s)" % (
                rasa, cl["spoczynek"][0], cl["spoczynek"][1].split("/")[-1], cl["klipy"][0],
                cl["klipy"][1].split("/")[-1], cl["klipy"][2]))
            for k, v in zb.items():
                print("%14s %-30s spoczynek: część w nakryciu %+.3f, nakrycie w części %+.3f | klipy: +%.3f %s "
                      "(surowo %.3f, w gołej głowie %.3f)" % (
                          "", k.split("/", 1)[1] + " [" + k.split("/")[0].split("_")[-1] + "]", v["spoczynek"][0],
                          v["spoczynek"][1], v["klipy"][0], v["klipy"][1], v["klipy"][2], v["klipy"][3]))
    return wyn


def podsumuj(kontr, klas):
    """Krótki wynik do planszy."""
    pk = min([r[2] for v in kontr["pokrycie"].values() for r in v if r[0].endswith("_helm")] or [0.0])  # sam hełm
    sp = sum(1 for v in kontr["spoczynek"].values() for r in v if r[0] != "zamierzone" and "_helm/" in r[2])
    c_sp = max(klas["cialo"].values(), key=lambda c: c["spoczynek"][0])["spoczynek"]
    c_kl = max(klas["cialo"].values(), key=lambda c: c["klipy"][0])["klipy"]
    zb_kl = max([(v["klipy"][0], k, v["klipy"][1]) for r in klas["zbroja"].values() for k, v in r.items()] or
                [(0.0, "", "")])
    return {"pokrycie": pk, "detale": sp, "cialo_spoczynek": c_sp, "cialo_klipy": c_kl, "zbroja_klipy": zb_kl}


# --------------------------------------------------------------------------- plansze
def _trojkaty_helmu(folder, hid):
    sj = os.path.join(folder, hid + "_siatki.json")
    if not os.path.isfile(sj):
        return None
    with open(sj, encoding="utf-8") as f:
        return len(json.load(f).get("Helm", {}).get("f", []))


def _zawin(d, tekst, font, szer):
    """Wiersze tekstu mieszczące się w szerokości `szer` (łamane na spacjach)."""
    wiersze, w = [], ""
    for slowo in tekst.split(" "):
        proba = (w + " " + slowo).strip()
        if w and d.textlength(proba, font=font) > szer:
            wiersze.append(w)
            w = slowo
        else:
            w = proba
    return wiersze + ([w] if w else [])


def plansze(helmy, wyniki, gra=False, stare_trojkaty=None):
    """Plansze pojedynczych sztuk (PILOT/<id>_plansza.jpg) i zbiorcza _szesc_v3.jpg: dla każdej sztuki „gra (stary) |
    v3” z tyłu i z boku oraz v3 w 3/4 z przodu, pod rzędem wynik kontroli i trójkąty."""
    from PIL import Image, ImageDraw
    from swiat.postacie import bronie_gladkie as BG
    f_tyt, f_op, f_mal = BG._czcionki()
    kesz = os.path.join(PILOT, "_rendery")
    ikony = os.path.join(REPO, "assets", "processed", "ZbrojeIkony")
    folder = ZG.WYNIK if gra else PILOT
    status = ("W grze od wdrożenia (GLB w wynik/zbroje_gladkie; wgranie robi główny agent)." if gra else
              "Próbka — w grze nadal stary model.")
    K = 330
    pliki = []
    for z, h in helmy:
        W, H = 6 * K + 70, 110 + 2 * (K + 40) + 70
        im = Image.new("RGB", (W, H), (244, 241, 234))
        d = ImageDraw.Draw(im)
        d.text((20, 14), "%s — %s: v3 (kropla zamiast walca i dzwonu)" % (h["nazwa"], z["nazwa"].split(" —")[0]),
               font=f_tyt, fill=(30, 30, 40))
        d.text((20, 58), status, font=f_op, fill=(90, 90, 100))
        y0 = 100
        kafle = [("ikona", Image.open(os.path.join(ikony, h["id"] + ".png")), (255, 255, 255))]
        kafle += [({"34": "3/4", "przod": "przód", "tyl": "tył"}.get(n, n),
                   Image.open(os.path.join(kesz, "%s_%s.png" % (h["id"], n))), (226, 230, 238)) for n, _k in UJECIA_CZESCI]
        p = os.path.join(kesz, "%s_kot_czlowiek_idle_bohater.jpg" % h["id"])
        if os.path.isfile(p):
            kafle.append(("kot w spoczynku", Image.open(p), None))
        for i, (opis, obr, tlo) in enumerate(kafle):
            x = 20 + i * (K + 8)
            BG._wklej(im, obr, x, y0, K, K, **({"tlo": tlo} if tlo else {}))
            d.text((x + 4, y0 + K + 4), opis, font=f_mal, fill=(90, 90, 100))
        y1 = y0 + K + 40
        for i, (rasa, klip, kadr) in enumerate(UJECIA_KOTA_P):
            x = 20 + i * (K + 8)
            p = os.path.join(kesz, "%s_kot_%s_%s_%s.jpg" % (h["id"], rasa, klip, kadr))
            if os.path.isfile(p):
                BG._wklej(im, Image.open(p), x, y1, K, K)
            d.text((x + 4, y1 + K + 4), "%s · spoczynek · %s" % (rasa, {"przod": "przód", "tyl": "tył", "tyl34":
                                                                        "3/4 z tyłu"}.get(kadr, kadr)),
                   font=f_mal, fill=(90, 90, 100))
        for i, w in enumerate(_zawin(d, _opis_kontroli(wyniki.get(z["id"]), _trojkaty_helmu(folder, h["id"]),
                                                      (stare_trojkaty or {}).get(h["id"])), f_mal, W - 40)[:2]):
            d.text((20, H - 52 + i * 26), w, font=f_mal, fill=(60, 60, 70))
        wyj = os.path.join(PILOT, "%s_plansza.jpg" % h["id"])
        im.save(wyj, quality=90)
        pliki.append(wyj)
    # zbiorcza: gra (stary) | v3 — tył i bok, do tego v3 w 3/4 z przodu
    KK, ODST, PRZERWA = 300, 8, 26
    W = 40 + 5 * KK + 4 * ODST + 2 * PRZERWA
    RZAD = 40 + KK + 34 + 3 * 26 + 18
    H = 112 + len(helmy) * RZAD + 10
    im = Image.new("RGB", (W, H), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.text((20, 14), "Nakrycia głowy Pustyni — gra (stary) i v3 (kot człowiek, spoczynek)", font=f_tyt,
           fill=(30, 30, 40))
    d.text((20, 58), status, font=f_op, fill=(90, 90, 100))
    kolory = {"gra": (150, 40, 40), "v3": (30, 110, 50)}
    for r, (z, h) in enumerate(helmy):
        y = 112 + r * RZAD
        d.text((20, y), h["nazwa"], font=f_op, fill=(30, 30, 40))
        y += 40
        kafle = []
        for kadr in ("tyl", "bok"):
            kafle += [("gra", kadr, os.path.join(PILOT, "_stary_%s_czlowiek_idle_%s.jpg" % (z["id"], kadr))),
                      ("v3", kadr, os.path.join(kesz, "%s_kot_czlowiek_idle_%s.jpg" % (h["id"], kadr)))]
        kafle.append(("v3", "34", os.path.join(kesz, "%s_kot_czlowiek_idle_bohater.jpg" % h["id"])))
        for j, (wer, kadr, p) in enumerate(kafle):
            x = 20 + j * (KK + ODST) + (j // 2) * PRZERWA
            if os.path.isfile(p):
                BG._wklej(im, Image.open(p), x, y, KK, KK)
            opis = {"tyl": "tył", "bok": "bok", "34": "3/4 z przodu"}[kadr]
            d.text((x + 4, y + KK + 4), "%s · %s" % (wer, opis), font=f_mal, fill=kolory[wer])
        stare = (stare_trojkaty or {}).get(h["id"])
        for i, w in enumerate(_zawin(d, _opis_kontroli(wyniki.get(z["id"]), _trojkaty_helmu(folder, h["id"]), stare),
                                     f_mal, W - 40)[:3]):
            d.text((20, y + KK + 34 + i * 26), w, font=f_mal, fill=(60, 60, 70))
    wyj = os.path.join(PILOT, "_szesc_v3.jpg")
    im.save(wyj, quality=90)
    pliki.append(wyj)
    for p in pliki:
        print("plansza:", p)
    return pliki


def _opis_kontroli(w, tri, stare=None):
    if not w:
        return "kontrola: brak" + ("; trójkąty %d" % tri if tri else "")
    if "klasy" not in w:                                       # próbka: sam spoczynek
        k = w["kontrola"]
        pk = min([r[2] for v in k["pokrycie"].values() for r in v if r[0].endswith("_helm")] or [0.0])
        sp = sum(1 for v in k["spoczynek"].values() for r in v if r[0] != "zamierzone" and "_helm/" in r[2])
        return "kontrola 7 ras (spoczynek): zapas pokrycia głowy %+.3f; detale twarzy i ciała — %s%s" % (
            pk, "czysto" if sp == 0 else "%d do poprawy" % sp, "; trójkąty %d" % tri if tri else "")
    s = podsumuj(w["kontrola"], w["klasy"])
    so = podsumuj(w["kontrola"], w["stary"]) if w.get("stary") else None
    cz, zk, csp = s["cialo_klipy"], s["zbroja_klipy"], s["cialo_spoczynek"]

    def styk(x):
        return "%.2f" % x if x > 0 else "brak"
    t = "7 ras: zapas nad głową %+.3f, twarz i detale %s; trójkąty %s%s. " % (
        s["pokrycie"], "czysto" if s["detale"] == 0 else "%d do poprawy" % s["detale"], tri if tri else "?",
        (" (stary %d)" % stare) if stare else "")
    t += "Spoczynek: dół na barkach %s%s. " % (styk(csp[0]), (" (stary %s)" % styk(so["cialo_spoczynek"][0])) if so
                                                else "")
    t += "Klipy klasy, ponad spoczynek: ciało +%.2f%s, reszta zestawu ponad gołą głowę +%.2f%s" % (
        cz[0], (" (%s, %s)" % (cz[1].split("/")[-1], cz[2])) if cz[0] > 0 else "", zk[0],
        (" (%s, %s)" % (zk[1].split("/", 1)[-1], zk[2])) if zk[0] > 0 else "")
    if so:
        t += "; stary: ciało +%.2f, zestaw +%.2f" % (so["cialo_klipy"][0], so["zbroja_klipy"][0])
    return t + "."


def _stare_trojkaty():
    """Trójkąty starych hełmów (kopia sprzed wdrożenia v3 w _stare_trojkaty.json albo bieżące pliki zestawów)."""
    p = os.path.join(PILOT, "_stare_trojkaty.json")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    wyn = {}
    for zid, _f in SZTUKI:
        tp = os.path.join(ZG.WYNIK, zid + "_trojkaty.json")
        if os.path.isfile(tp):
            with open(tp, encoding="utf-8") as f:
                t = json.load(f).get(zid + "_helm", {})
            wyn[zid + "_helm"] = t.get("Helm")
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(wyn, f, ensure_ascii=False, indent=1)
    return wyn


def main(argv):
    """    python -B swiat/postacie/zbroje_gladkie_kaptury.py pilot [zestaw…] [--bez-kota] [--szybko]  # próbka (PILOT)
    python -B swiat/postacie/zbroje_gladkie_kaptury.py kontrola [zestaw…] [--klipy]           # próbka: kontrola
    python -B swiat/postacie/zbroje_gladkie_kaptury.py gra [zestaw…] [--bez-kontroli] [--bez-budowy]  # GLB hełmów,
        kontrola całego zestawu (zbroje_gladkie.kontrola z klipami) i w klipach klasy, plansze zestawów i zbiorcza"""
    import tempfile
    co = argv[0] if argv else "pilot"
    zestawy = _wybor(argv[1:])
    with tempfile.TemporaryDirectory(prefix="kaptury_") as tmp:
        if co == "pilot":
            helmy = buduj(tmp, koty="--bez-kota" not in argv, zestawy=zestawy,
                          ujecia=UJECIA_KOTA_SZYBKO if "--szybko" in argv else UJECIA_KOTA_P)
            kontr = kontrola(helmy)
            if "--bez-kota" not in argv:
                plansze(helmy, {k: {"kontrola": v} for k, v in kontr.items()})
        elif co == "kontrola":
            kontrola(zestawy=zestawy)
        elif co == "gra":
            stare = _stare_trojkaty()
            if "--bez-budowy" in argv:                         # GLB i rendery już w grze — same kontrole i plansze
                helmy = _helmy(zestawy)
            else:
                helmy = buduj(tmp, koty=True, zestawy=zestawy, gra=True)
            wyniki = {}
            if "--tylko-plansze" in argv:                      # wyniki kontroli z plików (np. po kontrolach w kilku
                for z, _h in helmy:                            # procesach naraz)
                    pk = os.path.join(ZG.WYNIK, z["id"] + "_kontrola.json")
                    pkk = os.path.join(ZG.WYNIK, z["id"] + "_kontrola_klasy.json")
                    if os.path.isfile(pk) and os.path.isfile(pkk):
                        with open(pk, encoding="utf-8") as f:
                            k = json.load(f)
                        with open(pkk, encoding="utf-8") as f:
                            kk = json.load(f)
                        wyniki[z["id"]] = {"kontrola": k, "klasy": kk["v3"], "stary": kk.get("stary")}
            elif "--tylko-klasy" in argv:                      # kontrola zestawu z pliku, kontrola klas od nowa
                for z, _h in helmy:
                    with open(os.path.join(ZG.WYNIK, z["id"] + "_kontrola.json"), encoding="utf-8") as f:
                        k = json.load(f)
                    print("== kontrola w klipach klasy", z["id"])
                    kk = kontrola_klas(z["id"])
                    print("== to samo dla starego hełmu (porównanie)", z["id"])
                    ks = kontrola_klas(z["id"], glb_helmu=os.path.join(PILOT, "_stare_glb"), rasy=("czlowiek",))
                    with open(os.path.join(ZG.WYNIK, z["id"] + "_kontrola_klasy.json"), "w", encoding="utf-8",
                              newline="\n") as f:
                        json.dump({"v3": kk, "stary": ks}, f, ensure_ascii=False, indent=1)
                    wyniki[z["id"]] = {"kontrola": k, "klasy": kk, "stary": ks}
            elif "--bez-kontroli" not in argv:
                for z, _h in helmy:
                    print("== kontrola zestawu", z["id"])
                    k = ZG.kontrola(z["id"], klipy=True)
                    print("== kontrola w klipach klasy", z["id"])
                    kk = kontrola_klas(z["id"])
                    ks = None
                    stary = os.path.join(PILOT, "_stare_glb")
                    if os.path.isfile(os.path.join(stary, z["id"] + "_helm_siatki.json")):
                        print("== to samo dla starego hełmu (porównanie)", z["id"])
                        ks = kontrola_klas(z["id"], glb_helmu=stary, rasy=("czlowiek",))  # ciało poniżej głowy
                        # jest takie samo u ras, więc do porównania wystarczy jedna
                    with open(os.path.join(ZG.WYNIK, z["id"] + "_kontrola_klasy.json"), "w", encoding="utf-8",
                              newline="\n") as f:
                        json.dump({"v3": kk, "stary": ks}, f, ensure_ascii=False, indent=1)
                    wyniki[z["id"]] = {"kontrola": k, "klasy": kk, "stary": ks}
                    ZG.plansza(z["id"], k)
                    ZG.przeglad(z["id"])
            plansze(helmy, wyniki, gra=True, stare_trojkaty=stare)
        else:
            sys.exit(main.__doc__)


if __name__ == "__main__":
    from swiat.postacie import zbroje_gladkie_kaptury as _ja
    _ja.main(sys.argv[1:])
