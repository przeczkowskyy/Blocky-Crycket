# -*- coding: utf-8 -*-
"""TARCZE WOJOWNIKA do nowych setów Bagna i Dżungli — metoda „gładkie z ikon UI” (wzór: bronie_gladkie.py,
bronie_gladkie_legendy.py, efekty: swiat/efekty_broni/README.md). Status: propozycja. SAME MODELE i dane — bez
wgrywania do Roblox, bez Studio, bez Play (wdrożenie po zakończeniu pracy nad łukami, która przebudowuje
bronie_klas_*, przymierzalnię i BronieKlas).

Karol 3.12.2026: „te wszystkie modele są fantastyczne, good enough, lecimy dalej tym stylem”. Zlecenie: arkusz
assets/refs/paczka_karol_sety_2026-12-02/tarcze_nowych_setow.jpg (Paweł, Gemini, 2.12) i sekcja „Tarcze Wojownika do
nowych setów” notatki sejfu „Sety epickie, legendarne i Unique — Bagno i Dżungla (propozycja)”.

  tarcza_kolo_ratunkowe       Koło Ratunkowe (Flisak, Bagno)                      — Miecz z Wiosła
  tarcza_kapelusz_muchomora   Kapelusz Muchomora (Rycerz Muchomor, Bagno)         — Miecz z Huby
  tarcza_packa_na_muchy       Wielka Packa na Muchy (Komarnik, Bagno)             — Komarza Szpada
  tarcza_pancerz_klodoklapa   Tarcza z Pancerza Kłodokłapa (epicka, Bagno)        — Zębata Szabla Kłodokłapa
  tarcza_muszla_przyplywu     Muszla Przypływu (legenda, Król Topieli, Bagno)     — Szabla Króla Topieli; Swiec_Perla, Swiec_Woda
  tarcza_parasol_plazowy      Parasol Plażowy (Turysta z Maczetą, Dżungla)        — Maczeta Turysty
  tarcza_plaster_ananasa      Plaster Ananasa (Ananasowy Rycerz, Dżungla)         — Ananasowy Miecz
  tarcza_kolo_sterowe         Koło Sterowe (Papuzi Pirat, Dżungla)                — Pierzasta Szabla
  tarcza_zwiniety_pancernik   Zwinięty Pancernik (legenda, Pancernik Ruin)        — Kamienny Młot Pancernika Ruin; Swiec_Runy
  tarcza_skrzydlo_smoka       Skrzydło Smoka Burzy (Unique, Smoczy Rycerz Burzy)  — Miecz Gromu; Swiec_Pekniecia, Swiec_Krysztal,
                              łuki elektryczne Efekt_Luk0–5, tęczowa obwódka Unique (słowo „pryzmat”)

Metoda jak przy broniach: kontur i proporcje z ikony (arkusz → wycinek, tło usunięte), profile obrotowe, lofty z zaokrągleniem,
czyste plamy koloru (paleta 2–3 tonów na materiał, jedna tekstura), Blender w tle (bronie_gladkie_legendy_blender.py:
wiele siatek w jednym GLB — Swiec_* z Neonem, puste punkty; render kota z tarczą i MIECZEM zestawu robi
bronie_gladkie_tarcze_blender.py). Iskry, woda i poświaty z arkusza to EFEKTY, nie geometria: legendy dostają części
`Swiec_*` i `<id>_efekty.json` według wzoru efekty_broni/README.md.

UKŁAD TARCZY (jak broń: studa, Y w górę, lico +Z, (0, 0, 0) = punkt chwytu): w gnieździe LeftGripAttachment kota tarcza
siedzi na zewnętrznej stronie lewego przedramienia (pasy obejmują przedramię, które w modelu biegnie wzdłuż osi Y od
(0, 0, 0) ku łokciowi = +Y). Środek tarczy leży więc przy (0, YC, ZB + …): YC wzdłuż przedramienia, ZB = odsunięcie
tylnej płaszczyzny od osi przedramienia (połowa grubości przedramienia 0,21 + pasy + szczelina). Chwyt kota: rodzaj
„tarcza” z chwyty.py (LeftGripAttachment, pos (0, 0, 0,08)), obrót z POCHYLENIE niżej (lico tarczy na zewnątrz i trochę
do przodu — kontrola chwytu na Kocie-Wojowniku z mieczem zestawu w prawej łapie).

    python -B swiat/postacie/bronie_gladkie_tarcze.py ikony [--tylko id]       # wycinki ikon: wynik/bronie_gladkie/tarcza_<id>_ikona.png
    python -B swiat/postacie/bronie_gladkie_tarcze.py wszystko [--tylko id]    # Blender: GLB, kontrola chwytu, plansze
    python -B swiat/postacie/bronie_gladkie_tarcze.py zbiorcza                 # tarcze_plansza.jpg + tarcze_wdrozenie.json
    python -B swiat/postacie/bronie_gladkie_tarcze.py pochylenie [--tylko id]  # przeszukanie siatki pochyleń w łapie

Wyniki (wynik/bronie_gladkie/): tarcza_<id>.glb, tarcza_<id>_ikona.png, tarcza_<id>_plansza.jpg,
tarcza_<id>_kontrola.json (+ tarcza_<id>_efekty.json dla legend), tarcze_plansza.jpg, tarcze_wdrozenie.json.
"""
import itertools
import json
import math
import os
import shutil
import sys
import tempfile
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.postacie import bronie_gladkie as BG  # noqa: E402
from swiat.postacie import bronie_gladkie_bagno as BB  # noqa: E402
from swiat.postacie import bronie_gladkie_legendy as LG  # noqa: E402
from swiat.postacie import bronie_gladkie_unique as U  # noqa: E402

WYNIK = BG.WYNIK
PACZKA = U.PACZKA
ARKUSZ = "tarcze_nowych_setow.jpg"
SKRYPT = os.path.join(TU, "bronie_gladkie_tarcze_blender.py")
CACHE = os.path.join(tempfile.gettempdir(), "gladkie_tarcze_rendery")
_r = BG._r

# układ tarczy względem chwytu (patrz docstring)
YC = 0.30          # środek tarczy nad punktem chwytu wzdłuż przedramienia (ku łokciowi)
ZB = 0.32          # tylna płaszczyzna tarczy nad osią przedramienia (na zewnątrz)

# id → (wycinek arkusza (x0, y0, x1, y1), skala powiększenia, nazwa, klasa efektów, czy usuwać białe „dziury” w środku)
IKONY = {
    "kolo_ratunkowe": ((15, 20, 300, 350), 3.0, True),
    "kapelusz_muchomora": ((300, 20, 575, 320), 3.0, False),
    "packa_na_muchy": ((585, 25, 815, 355), 3.0, False),
    "pancerz_klodoklapa": ((820, 20, 1105, 350), 3.0, False),
    "muszla_przyplywu": ((1105, 20, 1376, 380), 3.0, False),
    "parasol_plazowy": ((5, 385, 310, 745), 3.0, False),
    "plaster_ananasa": ((310, 430, 560, 720), 3.0, True),
    "kolo_sterowe": ((555, 420, 860, 740), 3.0, True),
    "zwiniety_pancernik": ((855, 430, 1110, 735), 3.0, False),
    "skrzydlo_smoka": ((1110, 390, 1376, 750), 3.0, False),
}
NAZWY_PL = {
    "kolo_ratunkowe": "Koło Ratunkowe (Flisak, Bagno)",
    "kapelusz_muchomora": "Kapelusz Muchomora (Rycerz Muchomor, Bagno)",
    "packa_na_muchy": "Wielka Packa na Muchy (Komarnik, Bagno)",
    "pancerz_klodoklapa": "Tarcza z Pancerza Kłodokłapa (epicka, Bagno)",
    "muszla_przyplywu": "Muszla Przypływu (legenda, Król Topieli, Bagno)",
    "parasol_plazowy": "Parasol Plażowy (Turysta z Maczetą, Dżungla)",
    "plaster_ananasa": "Plaster Ananasa (Ananasowy Rycerz, Dżungla)",
    "kolo_sterowe": "Koło Sterowe (Papuzi Pirat, Dżungla)",
    "zwiniety_pancernik": "Zwinięty Pancernik (legenda, Pancernik Ruin, Dżungla)",
    "skrzydlo_smoka": "Skrzydło Smoka Burzy (Unique, Smoczy Rycerz Burzy)",
}
ZESTAWY = {"kolo_ratunkowe": ("Flisak", "bagno", "rzadka"), "kapelusz_muchomora": ("Rycerz Muchomor", "bagno", "rzadka"),
           "packa_na_muchy": ("Komarnik", "bagno", "rzadka"), "pancerz_klodoklapa": ("Pancerz Kłodokłapa", "bagno", "epicka"),
           "muszla_przyplywu": ("Król Topieli", "bagno", "legendarna"),
           "parasol_plazowy": ("Turysta z Maczetą", "dzungla", "rzadka"),
           "plaster_ananasa": ("Ananasowy Rycerz", "dzungla", "rzadka"), "kolo_sterowe": ("Papuzi Pirat", "dzungla", "rzadka"),
           "zwiniety_pancernik": ("Pancernik Ruin", "dzungla", "legendarna"),
           "skrzydlo_smoka": ("Smoczy Rycerz Burzy", None, "unique")}     # Unique: wspólna pula, bez krainy
# miecz zestawu (prawa łapa kota, id z bronie_gladkie), z którym tarcza jest kontrolowana i pokazywana na planszy
MIECZE = {"kolo_ratunkowe": "bagno_miecz_z_wiosla", "kapelusz_muchomora": "bagno_miecz_z_huby",
          "packa_na_muchy": "bagno_komarza_szpada", "pancerz_klodoklapa": "bagno_zebata_szabla",
          "muszla_przyplywu": "legenda_krol_topieli", "parasol_plazowy": "dzungla_maczeta_turysty",
          "plaster_ananasa": "dzungla_ananasowy_miecz", "kolo_sterowe": "dzungla_pierzasta_szabla",
          "zwiniety_pancernik": "legenda_pancernik", "skrzydlo_smoka": "unique_smok"}
LEGENDY = ("muszla_przyplywu", "zwiniety_pancernik")
UNIQUE = ("skrzydlo_smoka",)
Z_EFEKTAMI = LEGENDY + UNIQUE          # tarcze z <id>_efekty.json


def idt(slug):
    return "tarcza_" + slug


# =========================================================================== ikony: wycinek arkusza, tło usunięte
def arkusz(slug):
    """Ścieżka arkusza ikony: 4. pole wpisu IKONY (tarcze z innych arkuszy, np. Lasu — bronie_gladkie_tarcze_las.py),
    domyślnie arkusz paczki 2.12."""
    w = IKONY[slug]
    return w[3] if len(w) > 3 else os.path.join(PACZKA, ARKUSZ)


def _rgb_wycinka(slug):
    import cv2
    import numpy as np
    from PIL import Image
    okno, k = IKONY[slug][0], IKONY[slug][1]
    rgb = np.array(Image.open(arkusz(slug)).convert("RGB").crop(okno))
    return cv2.resize(rgb, (int(rgb.shape[1] * k), int(rgb.shape[0] * k)), interpolation=cv2.INTER_LANCZOS4)


def usun_tlo(rgb, dziury=False):
    """RGBA z wycinka arkusza: tło = jasne, mało nasycone piksele połączone z brzegiem (jak U._usun_tlo); gdy
    `dziury` — także czyste białe plamy w środku (otwór koła, prześwity między szprychami; biel korpusu koła ratunkowego
    ma V ≤ 0,93 i S ≥ 0,1, czyste tło V ≈ 1,0 i S ≈ 0). Zostaje największa bryła."""
    import cv2
    import numpy as np
    out = U._usun_tlo(rgb)
    if not dziury:
        return out
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    S, V = hsv[..., 1] / 255.0, hsv[..., 2] / 255.0
    biel = ((V > 0.965) & (S < 0.05)).astype(np.uint8)
    n, lab, st, _c = cv2.connectedComponentsWithStats(biel, 4)
    dz = np.zeros(biel.shape, bool)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= 700:
            dz |= lab == i
    dz = cv2.dilate(dz.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))).astype(bool)
    a = out[..., 3].astype(np.float32)
    a[dz] = 0
    out[..., 3] = cv2.GaussianBlur(a, (3, 3), 0).astype(np.uint8)
    return out


def wytnij(slug):
    """<id>_ikona.png (RGBA, tło usunięte) w wynik/bronie_gladkie/ i zwraca RGBA."""
    from PIL import Image
    os.makedirs(WYNIK, exist_ok=True)
    rgba = usun_tlo(_rgb_wycinka(slug), IKONY[slug][2])
    Image.fromarray(rgba).save(os.path.join(WYNIK, "tarcza_%s_ikona.png" % slug))
    return rgba


# =========================================================================== wspólne: układ tarczy, pasy, części
UJECIA = [{"nazwa": "przod", "obrot": (0, 0, 0), "kamera": (0.0, 0.06, 1.0)},
          {"nazwa": "trzy_czwarte", "obrot": (-16, 40, 0), "kamera": (0.0, 0.06, 1.0)},
          {"nazwa": "tyl", "obrot": (-10, 150, 0), "kamera": (0.0, 0.06, 1.0)}]


def P(x, y, z=0.0):
    """Punkt w układzie TARCZY (środek tarczy (0, 0), z liczone od jej tylnej płaszczyzny ku licu) → układ broni."""
    return [_r(x), _r(y + YC), _r(z + ZB)]


def PA(x, y, z):
    """Punkt w układzie broni (z liczone od osi przedramienia) — pasy i okucia przy ręce."""
    return [_r(x), _r(y), _r(z)]


def polar(kat, r, z=0.0, c=(0.0, 0.0)):
    """Punkt tarczy na okręgu (kąt w stopniach od +X przeciwnie do ruchu wskazówek, promień r, wysokość z)."""
    a = math.radians(kat)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)


def obrot_t(nazwa, profil, ton, c=(0.0, 0.0, 0.0), segm=32, rot_dod=None, **kw):
    """Bryła obrotowa o osi wzdłuż osi LICA tarczy: profil (r, y), y liczone od tylnej płaszczyzny ku przodowi."""
    cz = {"typ": "obrot", "nazwa": nazwa, "profil": [[_r(a), _r(b)] for a, b in profil], "srodek": P(*c),
          "rot": tuple(rot_dod) if rot_dod else (90, 0, 0), "segm": segm, "ton": ton, "bez_decymacji": True}
    cz.update(kw)
    return cz


def kula_t(nazwa, c, r, ton, skala=(1, 1, 1), segm=12, n=8, **kw):
    """Kula (lub elipsoida) w układzie tarczy: środek c, promień r, skala (x, głębia, y)."""
    cz = obrot_t(nazwa, BB.kula(r, n), ton, c, segm=segm, skala=tuple(skala), **kw)
    return cz


def sciezka(pkt, z0=0.0):
    return [P(*p) if len(p) == 3 else P(p[0], p[1], z0) for p in pkt]


def rura(nazwa, pkt, r, ton, tony=None, konce=("kopula", "kopula"), segm=8, szer=(0, 0, 1), wygladz=0, **kw):
    """Rurka (loft o kołowym przekroju) wzdłuż łamanej `pkt` w układzie tarczy; wygladz = liczba rund Chaikina."""
    import numpy as np
    pk = [list(p) for p in pkt]
    if wygladz:
        pk = BG.chaikin(np.asarray(pk, float), wygladz).tolist()
    cz = BB.rurka(nazwa, [P(*p) for p in pk], r, ton, tony, konce=konce, segm=segm, szer=szer, **kw)
    cz["bez_decymacji"] = True
    return cz


def torus(nazwa, c, R, rz, rr, ton, tony=None, n=48, segm=10, wykl=2.0, kat=(0.0, 360.0), a=None, b=None, konce=None,
          z=None, faza=0.0):
    """Pierścień (rurka o przekroju rz × rr — rz wzdłuż osi lica, rr wzdłuż promienia) o środku c = (x, y) w układzie
    tarczy, promieniu środka R, wysokości środka rury z (domyślnie rz: tylna płaszczyzna przy 0); kat = łuk."""
    z = rz if z is None else z
    k0, k1 = kat
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append(polar(k0 + (k1 - k0) * t + faza, R, z, c))
    pelny = abs((k1 - k0) - 360.0) < 1e-6
    cz = BB.rurka(nazwa, [P(*p) for p in pts], 1.0, ton, tony,
                  konce=konce or (("otwarty", "otwarty") if pelny else ("kopula", "kopula")), segm=segm, szer=(0, 0, 1))
    cz["a"] = a if a is not None else rz
    cz["b"] = b if b is not None else rr
    cz["n"] = wykl
    cz["bez_decymacji"] = True
    return cz


def mocowanie(drazek=None, ton="pas", ton_c="pas_ciemny", pasy_y=(0.17, 0.43), szer_pasa=0.05, gr=0.016, ton_d="pas_ciemny", x_zacz=0.2):
    """Mocowanie na przedramieniu (z tyłu tarczy): opcjonalny pionowy drążek na tylnej płaszczyźnie (przy tarczach
    z otworem w środku: koło ratunkowe, koło sterowe, plaster ananasa) i dwa pasy obejmujące przedramię (loft
    zamknięty wokół osi Y od tylnej płaszczyzny, przez zewnętrzną i wewnętrzną stronę przedramienia). Pasy leżą na
    przedramieniu, nie na tarczy — wnętrze przedramienia (0,21 studa od osi) nie jest sprawdzane przez kontrolę."""
    wyn = []
    if drazek:
        y0, y1, w = drazek
        wyn.append({"typ": "loft", "nazwa": "drazek", "punkty": [P(0, y0, 0.03), P(0, (y0 + y1) / 2, 0.03), P(0, y1, 0.03)],
                    "a": w, "b": 0.03, "n": 2.6, "segm": 8, "szer": (1, 0, 0), "konce": ["plaski", "plaski"],
                    "ton": ton_d, "bez_decymacji": True})
    import numpy as np
    for k, y in enumerate(pasy_y):
        obw = [(-x_zacz, ZB), (-0.226, 0.20), (-0.226, -0.10), (-0.17, -0.224), (0.0, -0.23), (0.17, -0.224),
               (0.226, -0.10), (0.226, 0.20), (x_zacz, ZB)]
        pk = BG.chaikin(np.asarray(obw, float), 1).tolist()
        wyn.append({"typ": "loft", "nazwa": "pas %d" % k, "punkty": [PA(x, y, z) for x, z in pk], "a": szer_pasa, "b": gr,
                    "n": 2.4, "segm": 6, "szer": (0, 1, 0), "konce": ["plaski", "plaski"], "ton": ton,
                    "tony": [{"ton": ton_c, "ny": [-1.0, -0.8]}], "bez_decymacji": True})
    return wyn


BRONIE = {}                    # slug → funkcja budująca opis


def tarcza(slug):
    """Dekorator: wpis tarczy w katalogu BRONIE."""
    def d(f):
        BRONIE[slug] = f
        return f
    return d


def opis_tarczy(slug, paleta, czesci, budzet, siatki=None, ujecia=None, efekty=None):
    d = {"id": idt(slug), "klucz": idt(slug), "paleta": paleta, "budzet": budzet, "czesci": czesci,
         "zaczep": "LeftGripAttachment", "ujecia": ujecia or UJECIA,
         "siatki": siatki or {idt(slug): {"budzet": budzet}}}
    if efekty:
        d["efekty"] = efekty
    return d


def pasy_t(od, do, n, ton, szer=0.5):
    return BB.pasy(od, do, n, ton, szer)


def lina_tony(n, ton, szer=0.5):
    """Skręt liny: n naprzemiennych pasów wzdłuż rurki."""
    return BB.pasy(0.0, 1.0, n, ton, szer)


def elipsa_pkt(c, e1, e2, R1, R2, n=20):
    """Zamknięta elipsa w przestrzeni (środek c, osie e1, e2 — wektory jednostkowe, półosie R1, R2)."""
    return [[c[k] + R1 * math.cos(2 * math.pi * i / n) * e1[k] + R2 * math.sin(2 * math.pi * i / n) * e2[k]
             for k in range(3)] for i in range(n + 1)]


# =========================================================================== BAGNO: Koło Ratunkowe (Flisak)
@tarcza("kolo_ratunkowe")
def kolo_ratunkowe():
    """Koło ratunkowe: gruba rura (torus o przekroju prostokąta z zaokrągleniem, kontur i grubość z ikony: zewnętrzny
    promień 0,57, otwór 0,27) w ośmiu pasach — cztery czerwone (po przekątnych, jak na ikonie) i cztery białe — z
    jaśniejszym wierzchem i ciemniejszym spodem. Lina cumownicza (jasna, skręt z naprzemiennych pasów) okrąża koło po
    lewej i na dole, druga nitka przerzucona łukiem przez lico u góry; w prawym dolnym rogu dwa zwoje liny obejmują
    rurę, a wolny koniec zwisa z postrzępioną końcówką (krótki — długi ogon liny wchodził w ogon kota). Chwyt: ciemne
    dno zamyka otwór od tyłu (inaczej przez otwór widać pasy i ciało kota), dwa pasy na przedramieniu."""
    Rm, rr, rz = 0.42, 0.150, 0.125
    czerw = [(29, 71), (119, 161), (209, 251), (299, 341)]
    tony = [{"ton": "bialy_cien", "ny": [-1.0, -0.4]}]
    for a0, a1 in czerw:
        tony.append({"ton": "czerwony", "t": [_r(a0 / 360.0), _r(a1 / 360.0)]})
        tony.append({"ton": "czerwony_cien", "t": [_r(a0 / 360.0), _r(a1 / 360.0)], "ny": [-1.0, -0.4]})
    cz = [torus("koło", (0, 0), Rm, rz, rr, "bialy", tony, n=48, segm=12, wykl=2.6)]

    def lina(nazwa, pk, r=0.03, n_pasow=14, wygladz=0, konce=("kopula", "kopula")):
        return rura(nazwa, pk, r, "lina", [{"ton": "lina_c", "t": [_r(i / float(n_pasow)), _r((i + 0.5) / float(n_pasow))]}
                                           for i in range(n_pasow)], wygladz=wygladz, segm=6, konce=konce)
    # lina: łuk po lewej i na dole z lekkim falowaniem (nad rurą, poza jej konturem)
    ra = Rm + rr + 0.05
    lewa = [polar(92 + (300 - 92) * k / 19.0, ra + 0.012 * math.sin(k * 0.9), rz + 0.05 * math.sin(k * 0.6 + 0.4))
            for k in range(20)]
    cz.append(lina("lina łuk", lewa, 0.03, 18))
    # nitka przerzucona przez lico u góry (z lewej górnej strony, łukiem po licu, na prawą stronę)
    gora = [polar(104, ra, rz), polar(92, Rm + 0.07, 2 * rz + 0.03), polar(66, Rm, 2 * rz + 0.035),
            polar(44, Rm + 0.07, 2 * rz + 0.03), polar(26, ra, rz)]
    cz.append(lina("lina przez lico", gora, 0.03, 12, wygladz=1))
    # zwoje: dwa pierścienie liny obejmujące rurę w prawym dolnym rogu (θ = 305°)
    th = math.radians(305.0)
    ur = (math.cos(th), math.sin(th), 0.0)
    ut = (-math.sin(th), math.cos(th), 0.0)
    c0 = (Rm * ur[0], Rm * ur[1], rz)
    for k, dt in enumerate((-0.05, 0.05)):
        c = (c0[0] + ut[0] * dt, c0[1] + ut[1] * dt, rz)
        pk = elipsa_pkt(c, ur, (0, 0, 1), rr + 0.033, rz + 0.033, 16)
        cz.append(lina("zwój %d" % k, pk, 0.031, 8, konce=("otwarty", "otwarty")))
    # wolny koniec: od zwojów w dół i na prawo (krótki), kosmyk na końcu
    s0 = (c0[0] + ur[0] * 0.16, c0[1] + ur[1] * 0.16, rz + 0.02)
    ogon = [s0, (s0[0] + 0.05, s0[1] - 0.05, rz + 0.01), (s0[0] + 0.09, s0[1] - 0.13, rz), (s0[0] + 0.09, s0[1] - 0.22, rz)]
    cz.append(lina("lina ogon", ogon, 0.03, 8, wygladz=1))
    ke = ogon[-1]
    cz.append(obrot_t("opaska", [(0.0, -0.025), (0.036, -0.025), (0.036, 0.025), (0.0, 0.025)], "lina_c",
                      (ke[0], ke[1] - 0.01, ke[2]), segm=8))
    for k, dx in enumerate((-0.035, 0.0, 0.035)):
        cz.append(obrot_t("kosmyk %d" % k, [(0.0, 0.0), (0.028, 0.0), (0.011, 0.07), (0.0, 0.1)], "lina",
                          (ke[0] + dx, ke[1] - 0.03, ke[2]), segm=6, rot_dod=(0, 0, 180 + dx * 300)))
    # czerwone uchwyty (nity cumownicze) w miejscach, gdzie lina dotyka koła
    for kat in (46, 232):
        cz.append(obrot_t("uchwyt czerwony %d" % kat, [(0.0, -0.05), (0.062, -0.05), (0.062, 0.05), (0.0, 0.05)], "czerwony_cien",
                          polar(kat, Rm + rr - 0.02, rz), segm=8, rot_dod=(0, 0, kat - 90), skala=(1.0, 1.0, 1.4)))
    cz.append(obrot_t("dno", [(0.0, 0.0), (Rm - rr + 0.03, 0.0), (Rm - rr + 0.03, 0.035), (0.0, 0.035)], "pas_ciemny", segm=28))
    cz += mocowanie()
    paleta = {"bialy": "F1ECE0", "bialy_cien": "CFC7D8", "czerwony": "E5412C", "czerwony_cien": "B02E22",
              "lina": "CDA66E", "lina_c": "96703E", "pas": "5A3F28", "pas_ciemny": "3E2A1A"}
    return opis_tarczy("kolo_ratunkowe", paleta, cz, 3800)




# =========================================================================== wspólne 2: normalne, zaokrąglony prostokąt
def rot_normalna(n):
    """Obrót (Roblox, stopnie) przekształcający oś +Y bryły obrotowej (profil r, y) na wektor n (układ broni)."""
    import numpy as np
    from swiat.postacie.biblioteka.postac import katy_z_macierzy
    n = np.asarray(n, float)
    n = n / np.linalg.norm(n)
    y = np.array([0.0, 1.0, 0.0])
    v = np.cross(y, n)
    c = float(np.dot(y, n))
    if np.linalg.norm(v) < 1e-9:
        R = np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    else:
        K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        R = np.eye(3) + K + K @ K / (1.0 + c)
    return tuple(round(float(a), 3) for a in katy_z_macierzy(R.tolist()))


def prostokat_zaokr(hx, hy, cr, n=5, c=(0.0, 0.0), z=0.0):
    """Zamknięta ścieżka zaokrąglonego prostokąta (półwymiary hx, hy, promień narożnika cr), od (hx, 0) przeciwnie do ruchu
    wskazówek; ostatni punkt = pierwszy."""
    pts = []
    rogi = [(hx - cr, hy - cr, 0), (-hx + cr, hy - cr, 90), (-hx + cr, -hy + cr, 180), (hx - cr, -hy + cr, 270)]
    pts.append((c[0] + hx, c[1], z))
    for cx, cy, a0 in rogi:
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((c[0] + cx + cr * math.cos(a), c[1] + cy + cr * math.sin(a), z))
    pts.append((c[0] + hx, c[1], z))
    out = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, out[-1]) > 1e-6:
            out.append(p)
    return out


def wys_profilu(prof, i0):
    """Funkcja wysokości kopuły: y(r) z punktów profilu prof[i0:] (r malejące ku osi)."""
    import numpy as np
    r = np.array([p[0] for p in prof[i0:]], float)
    y = np.array([p[1] for p in prof[i0:]], float)
    o = np.argsort(r)
    r, y = r[o], y[o]

    def h(rho):
        return float(np.interp(rho, r, y))

    def dh(rho, e=0.01):
        return (h(rho + e) - h(max(rho - e, 0.0))) / (e + min(e, rho))
    return h, dh


def kropka_na_kopule(nazwa, h, dh, rho, fi, r, ton, wys=0.016, segm=10):
    """Płaska, lekko wypukła kropka (dysk o promieniu r) na kopule obrotowej: pozycja (rho, fi°) w układzie tarczy, oś
    dysku wzdłuż normalnej kopuły, zagłębiona w powierzchnię."""
    f = math.radians(fi)
    dz = dh(rho)
    n = (-dz * math.cos(f), -dz * math.sin(f), 1.0)
    z = h(rho) - 0.004
    prof = [(0.0, 0.0), (r, 0.0), (r * 0.9, wys * 0.6), (r * 0.55, wys), (0.0, wys * 1.05)]
    return obrot_t(nazwa, prof, ton, (rho * math.cos(f), rho * math.sin(f), z), segm=segm, rot_dod=rot_normalna(n))


# =========================================================================== BAGNO: Kapelusz Muchomora (Rycerz Muchomor)
@tarcza("kapelusz_muchomora")
def kapelusz_muchomora():
    """Kapelusz muchomora: kopuła (profil obrotowy, wysokość 0,4, promień 0,6, warga brzegu podwinięta ku tyłowi jak
    w grzybie) w czerwieni z pomarańczowo-brązowym pasem przy brzegu i kremowymi blaszkami od spodu (tył tarczy). Białe
    kropki to płaskie dyski na powierzchni kopuły (po normalnej), nie kolory ścian — gładka siatka zostaje okrągła.
    Z tyłu krótki kremowy trzon z kołnierzem, na nim i na pasach tarcza siedzi na przedramieniu."""
    prof = [(0.0, 0.17), (0.16, 0.165), (0.34, 0.14), (0.48, 0.10), (0.55, 0.072), (0.585, 0.06), (0.60, 0.085), (0.596, 0.13),
            (0.565, 0.2), (0.5, 0.265), (0.4, 0.325), (0.28, 0.368), (0.14, 0.392), (0.0, 0.4)]
    tony = [{"ton": "blaszki", "seg": [0, 4.5]}, {"ton": "brzeg", "seg": [5, 6.5]}, {"ton": "czapa_c", "seg": [7, 8.5]},
            {"ton": "czapa_j", "seg": [11, 13.5]}]
    cz = [obrot_t("kopuła", prof, "czerwony", segm=40, tony=tony)]
    h, dh = wys_profilu(prof, 8)
    kr = [(0.0, 0, 0.078), (0.2, 25, 0.06), (0.22, 150, 0.065), (0.23, 268, 0.058), (0.36, 78, 0.055), (0.37, 200, 0.062),
          (0.36, 322, 0.055), (0.5, 12, 0.048), (0.5, 100, 0.044), (0.51, 188, 0.05), (0.5, 262, 0.045), (0.5, 330, 0.05)]
    for k, (rho, fi, r) in enumerate(kr):
        cz.append(kropka_na_kopule("kropka %d" % k, h, dh, rho, fi, r, "kropka"))
    # trzon z tyłu (zaczyna się pod blaszkami, wystaje ku przedramieniu) z kołnierzem
    cz.append(obrot_t("trzon", [(0.0, -0.10), (0.11, -0.10), (0.125, -0.05), (0.13, 0.05), (0.11, 0.16), (0.0, 0.17)], "trzon",
                      segm=14, tony=[{"ton": "trzon_c", "seg": [0, 1.5]}]))
    cz.append(obrot_t("kołnierz", [(0.0, -0.02), (0.19, -0.02), (0.215, 0.0), (0.2, 0.03), (0.0, 0.03)], "trzon_c", segm=18))
    cz += mocowanie()
    paleta = {"czerwony": "D8352A", "czapa_c": "C25A2E", "czapa_j": "E5503A", "brzeg": "E8C99B", "blaszki": "EFE0C2",
              "kropka": "F4EBDD", "trzon": "ECDDBF", "trzon_c": "C9B48C", "pas": "5A3F28", "pas_ciemny": "3E2A1A"}
    return opis_tarczy("kapelusz_muchomora", paleta, cz, 3600)


# =========================================================================== BAGNO: Wielka Packa na Muchy (Komarnik)
@tarcza("packa_na_muchy")
def packa_na_muchy():
    """Packa: drewniana rama (zaokrąglony prostokąt 0,74 × 0,94 jak na ikonie, przekrój 0,13 × 0,14), w niej jasna siatka
    (płyta z ciemnymi prętami: 5 pionowych i 7 poziomych) z przyklejonym wściekłym komarem (ciemny odwłok, tułów, głowa
    z żółtymi oczami, trąbka, dwa skrzydła, trzy pary nóg — płaskie lofty), u dołu zwężenie w drewniany trzonek. Płyta
    siatki jest pełna (przez prawdziwą siatkę byłoby widać kota i pasy), kratka to ciemne pręty."""
    hx, hy = 0.355, 0.45
    cz = [BB.rurka("rama", [P(*p) for p in prostokat_zaokr(hx, hy, 0.13, 5, z=0.07)], 1.0, "drewno", [{"ton": "drewno_c", "ny": [-1.0, -0.55]}],
                   konce=("otwarty", "otwarty"), segm=10, szer=(0, 0, 1))]
    cz[0].update({"a": 0.07, "b": 0.068, "n": 2.6, "bez_decymacji": True})
    # płyta siatki (jasna) wpasowana w ramę
    cz.append({"typ": "loft", "nazwa": "siatka", "punkty": [P(0, -hy + 0.02, 0.025), P(0, 0.0, 0.025), P(0, hy - 0.02, 0.025)],
               "a": hx - 0.02, "b": 0.025, "n": 9.0, "segm": 12, "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": "siatka",
               "bez_decymacji": True})
    # kratka: pręty (ciemne), z przodu płyty
    for k in range(-2, 3):
        cz.append({"typ": "loft", "nazwa": "pręt pion %d" % k, "punkty": [P(k * 0.125, -hy + 0.03, 0.058), P(k * 0.125, hy - 0.03, 0.058)],
                   "a": 0.01, "b": 0.012, "n": 3.0, "segm": 6, "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": "pret",
                   "bez_decymacji": True})
    for k in range(-3, 4):
        cz.append({"typ": "loft", "nazwa": "pręt poz %d" % k, "punkty": [P(-hx + 0.03, k * 0.125, 0.058), P(hx - 0.03, k * 0.125, 0.058)],
                   "a": 0.01, "b": 0.012, "n": 3.0, "segm": 6, "szer": (0, 1, 0), "konce": ["plaski", "plaski"], "ton": "pret",
                   "bez_decymacji": True})
    # komar
    zc = 0.092
    cz.append(BB.rurka("odwłok", [P(0.03, 0.02, zc), P(0.11, -0.06, zc), P(0.15, -0.15, zc)], 1.0, "komar", [{"ton": "komar_j", "ny": [0.6, 1.0]}],
                       konce=("kopula", "kopula"), segm=8, szer=(0, 0, 1)))
    cz[-1].update({"a": [0.052, 0.05, 0.022], "b": [0.052, 0.05, 0.022], "bez_decymacji": True})
    cz.append(kula_t("tułów", (-0.02, 0.05, zc + 0.01), 0.058, "komar", segm=10, n=6, bez_decymacji=True))
    cz.append(kula_t("głowa", (-0.1, 0.03, zc + 0.01), 0.05, "komar", segm=10, n=6, bez_decymacji=True))
    for sg, nm in ((1, "oko L"), (-1, "oko P")):
        cz.append(kula_t(nm, (-0.115, 0.05 - 0.04 * (sg < 0), zc + 0.05), 0.022, "oko", skala=(1, 0.5, 1), segm=8, n=5,
                         bez_decymacji=True))
    cz.append(BB.rurka("trąbka", [P(-0.13, 0.0, zc), P(-0.19, -0.07, zc), P(-0.23, -0.15, zc)], 1.0, "komar", konce=("plaski", "szpic"),
                       segm=5, szer=(0, 0, 1)))
    cz[-1].update({"a": [0.016, 0.011, 0.004], "b": [0.016, 0.011, 0.004], "bez_decymacji": True})
    for k, (p0, p1, p2) in enumerate((((-0.02, 0.1), (-0.04, 0.18), (-0.03, 0.27)), ((0.01, 0.1), (0.08, 0.17), (0.16, 0.22)))):
        cz.append({"typ": "loft", "nazwa": "skrzydło %d" % k, "punkty": [P(*p0, zc + 0.02), P(*p1, zc + 0.02), P(*p2, zc + 0.02)],
                   "a": [0.03, 0.045, 0.02], "b": [0.007, 0.008, 0.005], "n": 2.4, "segm": 8, "szer": (0, 0, 1),
                   "konce": ["kopula", "kopula"], "ton": "skrzydlo", "bez_decymacji": True})
    for k, (dx, ex, ey) in enumerate(((-0.03, -0.09, -0.1), (0.0, -0.02, -0.12), (0.03, 0.06, -0.12))):
        cz.append(BB.rurka("noga %d" % k, [P(dx, 0.0, zc), P(dx + ex * 0.6, -0.07, zc), P(dx + ex, ey, zc)], 0.009, "komar",
                           konce=("kopula", "kopula"), segm=4, szer=(0, 0, 1)))
        cz[-1]["bez_decymacji"] = True
    # zwężenie w trzonek
    cz.append({"typ": "loft", "nazwa": "trzonek", "punkty": [P(0, -hy + 0.02, 0.07), P(0, -hy - 0.08, 0.07), P(0, -hy - 0.2, 0.07), P(0, -hy - 0.31, 0.07)],
               "a": [0.12, 0.075, 0.062, 0.06], "b": [0.068, 0.066, 0.062, 0.06], "n": 2.2, "segm": 10, "szer": (1, 0, 0),
               "konce": ["plaski", "kopula"], "ton": "drewno", "tony": [{"ton": "drewno_c", "kat": [200, 340]}], "bez_decymacji": True})
    cz += mocowanie()
    paleta = {"drewno": "A68E52", "drewno_c": "6F5A36", "siatka": "ECEEF0", "pret": "2E3238", "komar": "50545C", "komar_j": "6B7078",
              "oko": "F2D633", "skrzydlo": "BCD6E4", "pas": "5A3F28", "pas_ciemny": "3E2A1A"}
    return opis_tarczy("packa_na_muchy", paleta, cz, 3900)


# =========================================================================== BAGNO: Tarcza z Pancerza Kłodokłapa (epicka)
@tarcza("pancerz_klodoklapa")
def pancerz_klodoklapa():
    """Tarcza z kłody: gruby krąg z kory (ciemne drewno z jaśniejszą krawędzią, wokół pięć sęków z jasnymi przekrojami
    jak na ikonie), w środku czerwonawa paszcza z 16 kłami (kremowe stożki skierowane do środka i lekko ku licu), wargi
    jako różowy pierścień, a na dnie wielkie zielonkawe oko ze szparą źrenicy i odblaskiem w brązowej oprawie."""
    prof = [(0.0, 0.0), (0.6, 0.0), (0.64, 0.04), (0.64, 0.12), (0.6, 0.17), (0.5, 0.19), (0.44, 0.17), (0.42, 0.12), (0.38, 0.085),
            (0.25, 0.08), (0.2, 0.1), (0.18, 0.14), (0.0, 0.15)]
    tony = [{"ton": "kora_c", "seg": [0, 2.5]}, {"ton": "kora_j", "seg": [5, 5.5]}, {"ton": "warga", "seg": [6, 7.5]},
            {"ton": "paszcza", "seg": [8, 9.5]}, {"ton": "oprawa", "seg": [10, 11.5]}]
    cz = [obrot_t("krąg", prof, "kora", segm=36, tony=tony)]
    cz.append(torus("wargi", (0, 0), 0.425, 0.036, 0.04, "warga", n=32, segm=6, z=0.125))
    for k in (0, 1):                                              # rowki kory (łuki)
        cz.append(torus("rowek %d" % k, (0, 0), 0.585 - 0.06 * k, 0.018, 0.018, "kora_c", n=16, segm=5, kat=(40 + 160 * k, 130 + 160 * k),
                        z=0.185 - 0.01 * k))
    dl = (0.15, 0.11, 0.16, 0.12, 0.15, 0.1, 0.155, 0.115, 0.15, 0.11, 0.16, 0.12, 0.15, 0.1, 0.155, 0.115)
    for k, L in enumerate(dl):
        th = 360.0 * k / len(dl) + 8.0
        a = math.radians(th)
        d = (-math.cos(a) * 0.93, -math.sin(a) * 0.93, 0.36)
        b = 0.05 if k % 2 == 0 else 0.042
        base = (0.415 * math.cos(a), 0.415 * math.sin(a), 0.115)
        cz.append(obrot_t("kieł %d" % k, [(0.0, -0.01), (b, -0.01), (b * 0.7, L * 0.4), (b * 0.28, L * 0.85), (0.0, L)], "kiel",
                          base, segm=5, rot_dod=rot_normalna(d), tony=[{"ton": "kiel_c", "seg": [0, 0.5]}]))
    # oko: oprawa, gałka, źrenica, odblask
    cz.append(torus("oprawa oka", (0, 0), 0.16, 0.03, 0.03, "oprawa", n=24, segm=6, z=0.165))
    cz.append(kula_t("gałka", (0, 0, 0.215), 0.135, "oko", skala=(1, 0.8, 1), segm=16, n=10))
    cz.append(kula_t("źrenica", (0.0, 0.0, 0.215 + 0.107), 0.1, "zrenica", skala=(0.24, 0.3, 0.9), segm=10, n=6))
    cz.append(kula_t("odblask", (0.045, 0.06, 0.215 + 0.095), 0.03, "blysk", skala=(1, 0.6, 1), segm=8, n=5))
    # sęki: pnie wystające poza krąg (z jasnym przekrojem)
    for k, (th, L, r0) in enumerate(((176, 0.17, 0.075), (118, 0.13, 0.065), (58, 0.16, 0.08), (-28, 0.11, 0.07), (262, 0.1, 0.075))):
        a = math.radians(th)
        d = (math.cos(a), math.sin(a), 0.12)
        base = (0.54 * math.cos(a), 0.54 * math.sin(a), 0.075)
        cz.append(obrot_t("sęk %d" % k, [(0.0, -0.02), (r0, -0.02), (r0 * 1.04, L * 0.5), (r0 * 0.9, L), (0.0, L)], "kora", base, segm=8,
                          rot_dod=rot_normalna(d), tony=[{"ton": "przekroj", "seg": [3, 4.5]}, {"ton": "kora_c", "seg": [0, 0.5]}]))
    cz += mocowanie()
    paleta = {"kora": "6E5239", "kora_c": "4A3624", "kora_j": "8A6B49", "warga": "BE5F5C", "paszcza": "3E2C33", "oprawa": "5B4630",
              "kiel": "ECE0BC", "kiel_c": "C9B98C", "oko": "CFE3B8", "zrenica": "1F1A1C", "blysk": "FFFFFF", "przekroj": "D3B88A",
              "pas": "5A3F28", "pas_ciemny": "3E2A1A"}
    return opis_tarczy("pancerz_klodoklapa", paleta, cz, 3900)


# =========================================================================== BAGNO: Muszla Przypływu (legenda, Król Topieli)
@tarcza("muszla_przyplywu")
def muszla_przyplywu():
    """Muszla Przypływu: otwarta małża w pionie — górna połowa to wachlarz 11 żeber (klinowe wycinki płytkiej misy o
    na przemian wyższych i niższych żebrach: brzeg falisty jak na ikonie, wnętrze turkusowe z perłową poświatą przy
    zawiasie), dolna to płytka misa; oba brzegi obwiedzione złotem. Na środku perła, w misie woda, która przelewa się
    przez przód. Perła (Swiec_Perla) i woda (Swiec_Woda: lustro w misie, strumień i trzy krople) to części świecące —
    poświata, krople i fala z arkusza są efektem, nie geometrią."""
    H = (0.0, -0.02)
    n_w, a0 = 11, 195.0
    da = 150.0 / n_w
    grzbiet = [(0.0, 0.0), (0.55, 0.0), (0.62, 0.03), (0.635, 0.2), (0.61, 0.255), (0.5, 0.185), (0.3, 0.11), (0.06, 0.06), (0.0, 0.055)]
    cz = []
    for i in range(n_w):
        g = i % 2 == 0
        tony = [{"ton": "muszla_c", "seg": [0, 1.5]}, {"ton": "muszla", "seg": [2, 3.5]},
                {"ton": "wnetrze_j" if g else "wnetrze", "seg": [4, 5.5]}, {"ton": "iryz", "seg": [6, 7.5]}]
        cz.append(obrot_t("żebro %d" % i, grzbiet, "muszla", (H[0], H[1], 0.0), segm=3, kat=[a0 + i * da, a0 + (i + 1) * da],
                          skala=(1.0, 1.1, 1.0) if g else (0.94, 0.88, 0.94), tony=tony, ton_ciecia="muszla_c"))
    misa = [(0.0, 0.0), (0.5, 0.0), (0.58, 0.03), (0.6, 0.12), (0.57, 0.17), (0.45, 0.12), (0.2, 0.07), (0.0, 0.065)]
    cz.append(obrot_t("misa", misa, "muszla", (H[0], H[1], 0.0), segm=14, kat=[12, 168], ton_ciecia="muszla_c",
                      tony=[{"ton": "muszla_c", "seg": [0, 0.5]}, {"ton": "muszla", "seg": [1, 2.5]}, {"ton": "wnetrze", "seg": [3, 5.5]},
                            {"ton": "iryz", "seg": [6, 6.5]}]))
    # złote brzegi: górny (falisty, zgodny z żebrami) i dolny
    gora = []
    for k in range(37):
        th = 15.0 + 150.0 * k / 36.0
        u = (165.0 - th) / da
        w = math.cos(math.pi * (u - 0.5))
        gora.append(polar(th, 0.6175 + 0.0175 * w, 0.25 + 0.028 * w, H))
    cz.append(rura("złoty brzeg górny", gora, 0.021, "zloto", konce=("kopula", "kopula"), segm=5))
    dol = [polar(196.0 + 148.0 * k / 20.0, 0.59, 0.165, H) for k in range(21)]
    cz.append(rura("złoty brzeg dolny", dol, 0.021, "zloto", konce=("kopula", "kopula"), segm=5))
    # perła i woda (Swiec_)
    perla = (0.0, -0.03, 0.27)
    cz.append(dict(kula_t("perła", perla, 0.115, "neon_perla", segm=14, n=10), siatka="Swiec_Perla"))
    cz.append(dict(kula_t("woda w misie", (0.0, -0.31, 0.11), 0.29, "neon_woda", skala=(1.0, 0.18, 0.3), segm=16, n=8), siatka="Swiec_Woda"))
    cz.append({"typ": "loft", "nazwa": "strumień", "siatka": "Swiec_Woda",
               "punkty": [P(0.02, -0.34, 0.13), P(0.05, -0.52, 0.15), P(0.06, -0.7, 0.12), P(0.05, -0.84, 0.1)],
               "a": [0.095, 0.085, 0.08, 0.115], "b": [0.042, 0.042, 0.038, 0.048], "n": 3.0, "segm": 10, "szer": (1, 0, 0),
               "konce": ["plaski", "kopula"], "kopula": 0.9, "ton": "neon_woda", "bez_decymacji": True})
    for k, (x, y, r) in enumerate(((-0.2, -0.74, 0.036), (0.22, -0.66, 0.03), (0.16, -0.93, 0.026), (-0.14, -0.95, 0.024))):
        cz.append(dict(kula_t("kropla %d" % k, (x, y, 0.1), r, "neon_woda", skala=(0.85, 0.85, 1.2), segm=8, n=6), siatka="Swiec_Woda"))
    cz += mocowanie()
    paleta = {"muszla": "29B39F", "muszla_c": "197A74", "wnetrze": "3FCDB4", "wnetrze_j": "6BE3CB", "iryz": "A9C2EC", "zloto": "E2B23C",
              "neon_perla": "E8FFFB", "neon_woda": "6FDCF0", "pas": "5A3F28", "pas_ciemny": "3E2A1A"}
    siatki = {idt("muszla_przyplywu"): {"budzet": 3000}, "Swiec_Perla": {"budzet": 300, "neon": "E8FFFB"},
              "Swiec_Woda": {"budzet": 900, "neon": "6FDCF0"}}
    ef = LG.efekty_wzor(
        idt("muszla_przyplywu"), "Muszla Przypływu", "Król Topieli", "wojownik", "6FDCF0", "E8FFFB", "aura,puls,krytyk",
        {"Efekt_Orbita": LG.zaczep(P(*perla), (0, 0, 0), "środek perły; początek rozbłysku przy bloku (fontanna wody)"),
         "Efekt_Iskry": LG.zaczep(P(0.05, -0.62, 0.16), (0, 0, 0), "krople wody spadające ze strumienia (aura)"),
         "Efekt_Smuga0": LG.zaczep(P(0.0, -0.66, 0.12), (0, 0, 0), "dół tarczy: koniec strumienia (zapas, bez słowa smuga)"),
         "Efekt_Smuga1": LG.zaczep(P(0.0, 0.62, 0.15), (0, 0, 0), "góra tarczy: brzeg górnej połowy muszli (zapas)")},
        {"Swiec_Perla": {"neon": "E8FFFB", "puls": 0.8}, "Swiec_Woda": {"neon": "6FDCF0", "puls": 0.25}}, 0.6)
    ef["rodzaj"] = "tarcza"
    ef["uwaga"] = ("tarcza: słowa efektów jak legendy; przy bloku klient powinien dać rozbłysk perły i plusk (słowo „blok” — "
                   "klient efektów go dziś nie zna, na razie `krytyk`)")
    return opis_tarczy("muszla_przyplywu", paleta, cz, 4000, siatki, efekty=ef)


# =========================================================================== DŻUNGLA: Parasol Plażowy (Turysta z Maczetą)
@tarcza("parasol_plazowy")
def parasol_plazowy():
    """Parasol: kopuła o ośmiu klinowych płatach na przemian pomarańczowych i żółtych (ciemniejszy pas przy brzegu jak na
    ikonie), osiem cienkich żeber w kolorze rdzy, kapturek na szczycie, dziewięć kitek frędzli zwisających z dolnej połowy brzegu (z górnej byłyby schowane pod kopułą) i
    ukośny drewniany trzonek wystający poza brzeg w lewym dolnym rogu. Zamiast dziesięciu płatów z ikony osiem — przy
    dziesięciu każdy ma wąski klin, który w gładkiej siatce wychodzi poszarpany."""
    prof = [(0.0, 0.0), (0.6, 0.0), (0.635, 0.035), (0.605, 0.095), (0.53, 0.17), (0.42, 0.235), (0.28, 0.285), (0.13, 0.312), (0.0, 0.32)]
    cz = []
    for i in range(8):
        t = "pom" if i % 2 == 0 else "zol"
        cz.append(obrot_t("płat %d" % i, prof, t, segm=3, kat=[i * 45.0, (i + 1) * 45.0], ton_ciecia="zebro",
                          tony=[{"ton": t + "_c", "seg": [1, 3.5]}]))
    h, dh = wys_profilu(prof, 2)
    for i in range(8):
        a = math.radians(45.0 * i)
        pk = [(rho * math.cos(a), rho * math.sin(a), h(rho) + 0.013) for rho in (0.03, 0.16, 0.3, 0.42, 0.53, 0.6, 0.633)]
        cz.append(rura("żebro %d" % i, pk, 0.014, "zebro", konce=("kopula", "kopula"), segm=4))
    cz.append(obrot_t("czubek", [(0.0, 0.3), (0.06, 0.3), (0.052, 0.335), (0.03, 0.385), (0.0, 0.41)], "kapturek", segm=8))
    for k, fi in enumerate((172, 196, 220, 244, 268, 292, 316, 340, 4)):
        a = math.radians(fi)
        d = (0.3 * math.cos(a), -1.0, -0.12)
        base = (0.63 * math.cos(a), 0.63 * math.sin(a), 0.035)
        cz.append(obrot_t("kitka %d" % k, [(0.0, -0.01), (0.03, 0.0), (0.02, 0.03), (0.026, 0.045), (0.02, 0.115), (0.0, 0.13)], "kitka",
                          base, segm=5, rot_dod=rot_normalna(d), tony=[{"ton": "kitka_c", "seg": [0, 1.5]}]))
    s = math.sqrt(0.5)
    cz.append(BB.rurka("trzonek", [P(-0.1 * s, -0.1 * s, 0.04), P(-0.45, -0.45, 0.04), P(-0.62, -0.62, 0.04), P(-0.77, -0.77, 0.04)], 1.0,
                       "drewno", konce=("plaski", "kopula"), segm=6, szer=(0, 0, 1)))
    cz[-1].update({"a": [0.032, 0.032, 0.034, 0.03], "b": [0.032, 0.032, 0.034, 0.03], "bez_decymacji": True})
    cz += mocowanie()
    paleta = {"pom": "E8672A", "pom_c": "C9511B", "zol": "F8C23F", "zol_c": "E3992B", "zebro": "B04E1B", "kapturek": "C79A5B",
              "kitka": "E3C48F", "kitka_c": "B8935D", "drewno": "8B5E34", "pas": "5A3F28", "pas_ciemny": "3E2A1A"}
    return opis_tarczy("parasol_plazowy", paleta, cz, 3800)


# =========================================================================== DŻUNGLA: Plaster Ananasa (Ananasowy Rycerz)
@tarcza("plaster_ananasa")
def plaster_ananasa():
    """Plaster ananasa: okrągła tarcza (promień 0,62, grubość 0,17) z otworem po rdzeniu; lico w szesnastu klinowych
    wycinkach na przemian dwóch żółci (włókna), jaśniejszy pierścień przy otworze; wokół obrzeże ze skórki: pierścień
    z dwudziestoma guzami (naprzemienne tony skórki i ciemniejsze rombowe plamy jak na ikonie). Otwór zamyka od tyłu
    ciemne dno (inaczej przez otwór widać pasy i kota)."""
    cz = []
    n, g = 60, 20
    a = [0.085 + 0.012 * math.cos(2 * math.pi * g * i / n) for i in range(n + 1)]
    b = [0.075 + 0.016 * math.cos(2 * math.pi * g * i / n) for i in range(n + 1)]
    tony = [{"ton": "skorka_c", "t": [_r(i / float(g)), _r((i + 0.5) / float(g))]} for i in range(g)]
    cz.append(torus("skórka", (0, 0), 0.545, 0.085, 0.075, "skorka", tony, n=n, segm=8, wykl=2.2, a=a, b=b))
    prof = [(0.085, 0.0), (0.5, 0.0), (0.5, 0.12), (0.45, 0.16), (0.3, 0.172), (0.18, 0.166), (0.1, 0.15), (0.085, 0.13), (0.085, 0.0)]
    nw = 16
    for i in range(nw):
        t = "zolty" if i % 2 == 0 else "zolty_c"
        cz.append(obrot_t("włókno %d" % i, prof, t, segm=2, kat=[i * 360.0 / nw, (i + 1) * 360.0 / nw], ton_ciecia=t,
                          tony=[{"ton": "skorka_c", "seg": [0, 1.5]}, {"ton": "zolty_j", "seg": [5, 7.5]}]))
    cz.append(obrot_t("dno", [(0.0, 0.0), (0.125, 0.0), (0.125, 0.03), (0.0, 0.03)], "pas_ciemny", segm=14))
    cz += mocowanie()
    paleta = {"zolty": "F7D44F", "zolty_c": "EEBC32", "zolty_j": "FAE88A", "skorka": "B98A3A", "skorka_c": "8E6425", "pas": "5A3F28",
              "pas_ciemny": "3E2A1A"}
    return opis_tarczy("plaster_ananasa", paleta, cz, 3400)


# =========================================================================== DŻUNGLA: Koło Sterowe (Papuzi Pirat)
@tarcza("kolo_sterowe")
def kolo_sterowe():
    """Koło sterowe: drewniana obręcz (jaśniejszy wierzch, ciemniejszy spód), osiem szprych z mosiężnymi obejmami przy obręczy
    i stalowymi przy piaście, uchwyty wystające poza obręcz (bulwiaste końce jak na ikonie), mosiężna piasta z ciemną
    nasadką i osiem mosiężnych nitów na obręczy między szprychami. Przez koło widać kota między szprychami (jak na
    ikonie); z tyłu wąski ciemny drążek ukryty za pionowymi szprychami, o który zaczepiają się pasy."""
    Rm, rr, rz = 0.37, 0.066, 0.062
    cz = [torus("obręcz", (0, 0), Rm, rz, rr, "drewno", [{"ton": "drewno_j", "ny": [0.6, 1.0]}, {"ton": "drewno_c", "ny": [-1.0, -0.6]}],
                n=36, segm=8, wykl=2.4)]
    zs = rz
    for k in range(8):
        ang = math.radians(45.0 * k)
        ca, sa = math.cos(ang), math.sin(ang)

        def rad(r, ca=ca, sa=sa):
            return (r * ca, r * sa, zs)
        cz.append(rura("szprycha %d" % k, [rad(0.12), rad(0.28), rad(0.46)], 0.032, "drewno", konce=("plaski", "plaski"), segm=5))
        pk = [rad(0.47), rad(0.52), rad(0.575), rad(0.625)]
        r = BB.rurka("rączka %d" % k, [P(*p) for p in pk], 1.0, "drewno", konce=("plaski", "kopula"), segm=6, szer=(0, 0, 1))
        r.update({"a": [0.034, 0.047, 0.05, 0.032], "b": [0.034, 0.047, 0.05, 0.032], "bez_decymacji": True,
                  "tony": [{"ton": "drewno_j", "ny": [0.6, 1.0]}]})
        cz.append(r)
        d = rot_normalna((ca, sa, 0.0))
        cz.append(obrot_t("obejma %d" % k, [(0.0, -0.026), (0.05, -0.026), (0.054, 0.0), (0.05, 0.026), (0.0, 0.026)], "mosiadz",
                          rad(0.468), segm=6, rot_dod=d))
        cz.append(obrot_t("kołnierz %d" % k, [(0.0, -0.03), (0.044, -0.03), (0.047, 0.0), (0.044, 0.03), (0.0, 0.03)], "stal",
                          rad(0.175), segm=6, rot_dod=d))
        a2 = math.radians(45.0 * k + 22.5)
        cz.append(kula_t("nit %d" % k, (Rm * math.cos(a2), Rm * math.sin(a2), 2 * rz - 0.004), 0.026, "mosiadz_j", skala=(1, 0.6, 1), segm=6, n=4))
    cz.append(obrot_t("piasta", [(0.0, 0.0), (0.15, 0.0), (0.162, 0.03), (0.162, 0.1), (0.14, 0.145), (0.0, 0.15)], "mosiadz", segm=12,
                      tony=[{"ton": "mosiadz_c", "seg": [0, 0.5]}]))
    cz.append(obrot_t("nasadka", [(0.0, 0.14), (0.075, 0.14), (0.075, 0.168), (0.0, 0.172)], "drewno_c", segm=10))
    cz += mocowanie(drazek=(-0.42, 0.42, 0.03), x_zacz=0.04)
    paleta = {"drewno": "A06A37", "drewno_j": "BB8650", "drewno_c": "6F4624", "mosiadz": "D9AA3C", "mosiadz_j": "F3D071", "mosiadz_c": "A67C26",
              "stal": "A9AFB6", "pas": "5A3F28", "pas_ciemny": "3E2A1A"}
    return opis_tarczy("kolo_sterowe", paleta, cz, 3900)


# =========================================================================== DŻUNGLA: Zwinięty Pancernik (legenda, Pancernik Ruin)
@tarcza("zwiniety_pancernik")
def zwiniety_pancernik():
    """Zwinięty pancernik z kamiennych płyt: kula (kopuła o promieniu 0,52 i wysokości 0,46) z pięcioma zachodzącymi na siebie
    pasami pancerza ułożonymi łukami wokół głowy w lewym dolnym rogu (jak na ikonie), głowa jako stożkowaty loft z
    pyskiem wtopiony w kulę, dwa uszy, łapy i ogon z prawej. Runy (Swiec_Runy, cyjan: ścieżki z GLIFY legend, sześć
    na pasach i znak na czole) i świecące oko to jedna siatka Swiec_Runy; poświata run i błysk przy bloku to efekt,
    nie geometria."""
    C = (0.06, 0.07)
    prof = [(0.0, 0.0), (0.5, 0.0), (0.52, 0.05)]
    for t in (14, 28, 42, 56, 70, 82, 90):
        prof.append((0.52 * math.cos(math.radians(t)), 0.05 + 0.41 * math.sin(math.radians(t))))
    cz = [obrot_t("kopuła", prof, "kamien_c", (C[0], C[1], 0.0), segm=28, tony=[{"ton": "kamien", "seg": [3, 9.5]}])]
    h0, _dh0 = wys_profilu(prof, 2)

    def hz(x, y):
        return h0(min(math.hypot(x - C[0], y - C[1]), 0.5))
    Hd = (-0.36, -0.22)
    pasy = []
    for k, R in enumerate((0.42, 0.55, 0.68, 0.81, 0.94)):
        run, naj = [], []
        for fi in range(0, 361, 3):
            p = (Hd[0] + R * math.cos(math.radians(fi)), Hd[1] + R * math.sin(math.radians(fi)))
            if math.hypot(p[0] - C[0], p[1] - C[1]) < 0.47:
                run.append((fi, p))
            else:
                if len(run) > len(naj):
                    naj = run
                run = []
        if len(run) > len(naj):
            naj = run
        pasy.append(naj)
        pk = [(p[0], p[1], hz(*p) + 0.008) for _f, p in naj[::3]]
        if len(pk) < 3:
            continue
        m = len(pk)
        tap = [0.55 + 0.45 * math.sin(math.pi * (i + 0.5) / m) for i in range(m)]
        r = BB.rurka("pas pancerza %d" % k, [P(*p) for p in pk], 1.0, "kamien" if k % 2 == 0 else "kamien_j",
                     [{"ton": "kamien_c", "ny": [-1.0, -0.2]}], konce=("kopula", "kopula"), segm=8, szer=(0, 0, 1))
        r.update({"a": [_r(0.052 * t) for t in tap], "b": [_r(0.075 * t) for t in tap], "n": 2.2, "bez_decymacji": True})
        cz.append(r)
    # głowa (poprawka 3.12.2026, Karol: „głowa spiczasta” → zaokrąglona i wyraźna): okrągła czaszka wtopiona w kulę,
    # krótki tępy pysk z zaokrąglonym końcem i ciemnym nosem, dwa pasy płytek na pysku, duże zaokrąglone ucho i mniejsze
    GC, GR = (-0.38, -0.15, 0.3), 0.185
    cz.append(kula_t("czaszka", GC, GR, "kamien_h", skala=(1.0, 0.85, 1.0), segm=16, n=9,
                     tony=[{"ton": "kamien_c", "ny": [-1.0, -0.55]}]))
    cz.append({"typ": "loft", "nazwa": "pysk", "punkty": [P(-0.45, -0.2, 0.29), P(-0.53, -0.255, 0.25), P(-0.6, -0.3, 0.215)],
               "a": [0.135, 0.12, 0.1], "b": [0.145, 0.128, 0.108], "n": 2.0, "segm": 14, "szer": (0, 0, 1),
               "konce": ["plaski", "kopula"], "kopula": 0.95, "ton": "kamien_h",
               "tony": [{"ton": "kamien_c", "ny": [-1.0, -0.5]}, {"ton": "kamien_c", "t": [0.3, 0.4]},
                        {"ton": "kamien_c", "t": [0.66, 0.74]}], "bez_decymacji": True})
    cz.append(kula_t("nos", (-0.675, -0.345, 0.2), 0.042, "nos", segm=10, n=6))
    for k, (x, y, z, dx, sk) in enumerate(((-0.3, 0.0, 0.33, 0.25, 1.25), (-0.45, -0.01, 0.27, -0.2, 0.9))):
        cz.append(obrot_t("ucho %d" % k, [(0.0, 0.0), (0.07 * sk, 0.0), (0.068 * sk, 0.06 * sk), (0.05 * sk, 0.12 * sk),
                                          (0.024 * sk, 0.155 * sk), (0.0, 0.162 * sk)], "kamien_h", (x, y, z), segm=10,
                          rot_dod=rot_normalna((dx, 1.0, 0.3)), tony=[{"ton": "kamien_c", "seg": [0, 1]}]))
    for k, (x0, y0, x1, y1, z) in enumerate(((-0.4, -0.3, -0.34, -0.55, 0.15), (-0.2, -0.36, -0.1, -0.56, 0.12))):
        l = BB.rurka("łapa %d" % k, [P(x0, y0, z), P((x0 + x1) / 2.0, (y0 + y1) / 2.0, z), P(x1, y1, z)], 1.0, "kamien_h",
                     konce=("kopula", "kopula"), segm=7, szer=(0, 0, 1))
        l.update({"a": [0.08, 0.07, 0.08], "b": [0.08, 0.07, 0.08], "bez_decymacji": True})
        cz.append(l)
    cz.append(kula_t("ogon", (0.5, -0.3, 0.1), 0.095, "kamien_h", skala=(1.3, 1.0, 0.8), segm=10, n=6, bez_decymacji=True))
    # runy (Swiec_Runy): glify na pasach
    glify = ((1, 0.3, "c", 0.08), (1, 0.75, "e", 0.08), (2, 0.25, "b", 0.082), (2, 0.72, "d", 0.082), (3, 0.5, "a", 0.08),
             (4, 0.5, "e", 0.075))
    runy = []
    for n_, (ib, tt, gl, sz) in enumerate(glify):
        naj = pasy[ib]
        if not naj:
            continue
        f, p = naj[min(len(naj) - 1, int(tt * len(naj)))]
        al = math.radians(f - 90.0)
        z = hz(*p) + 0.07
        for j, linia in enumerate(LG.GLIFY[gl]):
            pts = [(p[0] + sz * (u * math.cos(al) - v * math.sin(al)), p[1] + sz * (u * math.sin(al) + v * math.cos(al)), z)
                   for u, v in linia]
            runy.append(dict(rura("runa %d.%d" % (n_, j), pts, 0.014, "neon_runy", konce=("kopula", "kopula"), segm=3), siatka="Swiec_Runy"))
    for j, linia in enumerate(LG.GLIFY["e"]):                              # znak na czole (na czaszce)
        pts = [(-0.37 + 0.05 * u, -0.08 + 0.05 * v, 0.448) for u, v in linia]
        runy.append(dict(rura("czoło %d" % j, pts, 0.013, "neon_runy", konce=("kopula", "kopula"), segm=3), siatka="Swiec_Runy"))
    runy.append(dict(kula_t("oko", (-0.47, -0.125, 0.425), 0.045, "neon_runy", skala=(1.0, 0.45, 0.75), segm=8, n=5),
                     siatka="Swiec_Runy"))
    cz += runy
    cz += mocowanie()
    # ciepłe kamienne tony z ikony (poprawka 3.12.2026: „za szara”) — piaskowiec zamiast szaroniebieskiego
    paleta = {"kamien": "A39A84", "kamien_j": "BDB39A", "kamien_c": "6F6655", "kamien_h": "B0A68E", "nos": "4E463C",
              "neon_runy": "3DF0E4", "pas": "5A3F28", "pas_ciemny": "3E2A1A"}
    siatki = {idt("zwiniety_pancernik"): {"budzet": 3300}, "Swiec_Runy": {"budzet": 900, "neon": "3DF0E4"}}
    ef = LG.efekty_wzor(
        idt("zwiniety_pancernik"), "Zwinięty Pancernik", "Pancernik Ruin", "wojownik", "3DF0E4", "B8FFF8", "puls,krytyk",
        {"Efekt_Orbita": LG.zaczep(P(0.06, 0.07, 0.5), (0, 0, 0), "środek kuli pancernika; początek rozbłysku run przy bloku"),
         "Efekt_Iskry": LG.zaczep(P(0.1, 0.2, 0.5), (0, 0, 0), "iskry z run na pasach pancerza"),
         "Efekt_Smuga0": LG.zaczep(P(-0.5, -0.5, 0.2), (0, 0, 0), "dół tarczy: łapy (zapas, bez słowa smuga)"),
         "Efekt_Smuga1": LG.zaczep(P(0.3, 0.45, 0.35), (0, 0, 0), "góra tarczy: kula (zapas)")},
        {"Swiec_Runy": {"neon": "3DF0E4", "puls": 0.9}}, 0.55)
    ef["rodzaj"] = "tarcza"
    ef["uwaga"] = ("runy rozbłyskują cyjanem przy bloku (zlecenie Pawła); słowo „blok” klient efektów dziś nie zna — na razie "
                   "`krytyk` (wybuch z Efekt_Orbita), do dodania przy wdrożeniu")
    return opis_tarczy("zwiniety_pancernik", paleta, cz, 3300, siatki, efekty=ef)


# =========================================================================== UNIQUE: Skrzydło Smoka Burzy (Smoczy Rycerz Burzy)
# Współrzędne w px wycinka ikony ×3 (tarcza_skrzydlo_smoka_ikona.png). Kości wychodzą z nadgarstka u nasady rogu:
# E = krawędź natarcia (prawy brzeg, liczona z konturu), F3 = lewy brzeg do płata (z konturu), F2 i F1 = palce do
# szpiców dolnego brzegu. Pęknięcia i żyłki = zygzaki błyskawic z ikony (uproszczone).
SK_WYSOKOSC = 1.75     # 3.12.2026: 1,4 → 1,75 (Unique za małe); 1,6 bez przesunięcia tarczy wkładało róg w głowę
# 1,75 studa przy stałym przesunięciu tarczy (tarcze_gra.PRZESUNIECIE) wkładało górny róg (staw z rogiem) w głowę w
# klipach wiwat, atak_mlot, kamienna_skora i miazdzacy_cios, a szpic dołu w ziemię (idle_miecz). Skrzydło jest więc
# odchylone w płaszczyźnie tarczy o SK_OBROT (stopnie, ujemne = zgodnie z ruchem wskazówek zegara patrząc na lico:
# staw z rogiem odchodzi od głowy, szpic w bok) i uniesione o SK_UNIES — dobrane przeszukaniem siatki (obrót,
# uniesienie, skala) kontrolą wszystkich klipów walki z przesunięciem tarczy. Pasy mocowania bez zmian.
SK_OBROT = -35.0
SK_UNIES = 0.08
SK_STAW = (332.0, 128.0)
SK_PALCE = {"F2": [(322, 150), (312, 300), (300, 450), (288, 600), (270, 740), (245, 858)],
            "F1": [(345, 150), (372, 300), (400, 450), (425, 600), (445, 750), (455, 860), (452, 955)]}
SK_ROG = [(322, 124), (300, 104), (274, 80), (248, 58), (226, 44)]
SK_PEKNIECIA = [
    [(280, 357), (330, 352), (368, 392), (388, 410), (423, 388), (468, 410), (500, 402)],
    [(500, 402), (508, 350), (512, 300), (520, 262)],
    [(500, 402), (540, 432), (575, 445), (605, 470), (615, 500), (650, 500)],
    [(480, 415), (470, 455), (452, 500), (430, 540), (400, 562), (360, 590), (300, 592), (248, 600), (238, 640)],
    [(190, 462), (218, 490), (262, 487), (272, 530), (242, 562), (248, 600)],
    [(400, 562), (430, 600), (456, 640), (482, 680), (500, 712), (518, 758)],
    [(528, 590), (560, 622), (588, 660), (610, 700), (640, 748)],
    [(530, 505), (575, 512), (600, 545), (640, 535)]]
SK_ZYLKI = [[(330, 352), (318, 318), (326, 286)], [(452, 500), (420, 482), (394, 472)], [(300, 592), (290, 640), (302, 690)],
            [(588, 660), (558, 692), (548, 730)], [(262, 487), (242, 442), (252, 404)]]


def _przepr(pts, krok):
    """Łamana przepróbkowana co `krok` (px)."""
    import numpy as np
    P_ = np.asarray(pts, float)
    d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]
    n = max(2, int(round(d[-1] / krok)) + 1)
    t = np.linspace(0.0, d[-1], n)
    return np.stack([np.interp(t, d, P_[:, 0]), np.interp(t, d, P_[:, 1])], 1)


def _sk_geometria():
    """Skrzydło z ikony: maska, kości, podział błony na pola kości (najbliższa kość), przekroje błony wzdłuż każdej kości
    (środek i półszerokość pola w poprzek kości) i wysokość lica błony hz(px) — do kładzenia kości, pęknięć i zaczepów."""
    import numpy as np
    from scipy.spatial import cKDTree
    rgba = usun_tlo(_rgb_wycinka("skrzydlo_smoka"), False)
    m = rgba[..., 3] > 128
    H, W = m.shape
    ys, xs = np.nonzero(m)
    s = SK_WYSOKOSC / float(ys.max() - ys.min())
    xc, yc = float(xs.mean()), float(ys.mean())

    def wiersz(y):
        return xs[ys == y]
    yb = int(ys.max())
    E = [(348.0, 100.0)] + [(float(wiersz(y).max()) - 26.0, float(y)) for y in range(170, 1000, 40)] + \
        [(float(wiersz(yb).mean()), yb - 16.0)]
    # F3: lewy brzeg do płata; dwa ostatnie punkty schodzą przez płat (błona płata ma swoje przekroje, pręt kończy się
    # na szpicu płata)
    F3 = [(318.0, 140.0)] + [(float(wiersz(y).min()) + 24.0, float(y)) for y in range(180, 430, 40)] + \
         [(150.0, 458.0), (100.0, 488.0), (62.0, 522.0), (68.0, 590.0), (94.0, 650.0)]
    kosci = {"E": E, "F1": SK_PALCE["F1"], "F2": SK_PALCE["F2"], "F3": F3}
    gl = {k: _przepr(BG.chaikin(np.asarray(v, float), 2), 6.0) for k, v in kosci.items()}
    prety = {k: (_przepr(BG.chaikin(np.asarray(v[:-2], float), 2), 6.0) if k == "F3" else gl[k]) for k, v in kosci.items()}
    nazwy = list(gl)
    pr = np.concatenate([gl[k] for k in nazwy])
    et = np.concatenate([[i] * len(gl[k]) for i, k in enumerate(nazwy)])
    _d, idx = cKDTree(pr).query(np.stack([xs, ys], 1).astype(float))
    lab = np.full(m.shape, -1, int)
    lab[ys, xs] = et[idx]
    przek = {}
    for i, k in enumerate(nazwy):
        Pk = _przepr(gl[k], 34.0)
        T = np.gradient(Pk, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        N = np.stack([-T[:, 1], T[:, 0]], 1)
        e = np.zeros((len(Pk), 2))
        for j, p in enumerate(Pk):
            for si, sg in enumerate((1.0, -1.0)):
                r = 0
                while r < 420:
                    x, y = int(round(p[0] + sg * N[j, 0] * (r + 1))), int(round(p[1] + sg * N[j, 1] * (r + 1)))
                    if not (0 <= x < W and 0 <= y < H) or lab[y, x] != i:
                        break
                    r += 1
                e[j, si] = r
        e[:, 0], e[:, 1] = BG.wygladz(e[:, 0], 3), BG.wygladz(e[:, 1], 3)
        C = Pk + N * ((e[:, 0] - e[:, 1]) / 2.0)[:, None]
        Bp = (e[:, 0] + e[:, 1]) / 2.0 + 3.0
        ok = Bp >= 5.0
        przek[k] = {"C": C[ok], "T": T[ok], "N": N[ok], "B": Bp[ok], "A": np.clip(0.5 * Bp[ok] * s, 0.012, 0.04)}
    CC = np.concatenate([v["C"] for v in przek.values()])
    TT = np.concatenate([v["T"] for v in przek.values()])
    NN = np.concatenate([v["N"] for v in przek.values()])
    BBp = np.concatenate([v["B"] for v in przek.values()])
    AA = np.concatenate([v["A"] for v in przek.values()])

    def hz(q):
        """Wysokość lica błony (studa nad tylną płaszczyzną) w punkcie q (px); poza błoną 0,05."""
        d = np.asarray(q, float) - CC
        dt = np.abs((d * TT).sum(1))
        u = np.abs((d * NN).sum(1)) / BBp
        w = (dt <= 19.0) & (u <= 1.0)
        if not w.any():
            return 0.05
        return float((AA[w] * (1.0 + (1.0 - u[w] ** 2.2) ** (1.0 / 2.2))).max())
    return {"m": m, "lab": lab, "s": s, "xc": xc, "yc": yc, "kosci": gl, "prety": prety, "przek": przek, "hz": hz}


@tarcza("skrzydlo_smoka")
def skrzydlo_smoka():
    """Skrzydło Smoka Burzy (Unique, Smoczy Rycerz Burzy — do Miecza Gromu): złożone smocze skrzydło z ciemnej stali,
    wysokość 1,75 studa (3.12.2026, było 1,4), odchylone o SK_OBROT w płaszczyźnie tarczy, obrys z ikony. Błona: po
    jednym pasie na kość (krawędź natarcia, lewy brzeg do płata, dwa palce),
    każdy pas to przekroje pola kości w poprzek kości (soczewka — błona najgrubsza przy kości, w dolinach między kośćmi
    cieńsza), więc dolny brzeg ma szpice i wcięcia jak na ikonie. Kości to jasne stalowe pręty na błonie, u nasady
    staw z rogiem i złotym pierścieniem. Na nadgarstku złota trójkątna oprawa z kryształem jak u Miecza Gromu
    (Swiec_Krysztal). Pęknięcia (zygzaki błyskawic z ikony) i cienkie żyłki to Swiec_Pekniecia (błękit elektryczny).
    Iskry między żebrami to efekt (łuki Efekt_Luk0–5), tęczowy połysk krawędzi to obwódka Unique (pryzmat) — nie
    geometria."""
    import numpy as np
    g = _sk_geometria()
    s, xc, yc, hz = g["s"], g["xc"], g["yc"], g["hz"]
    ca, sa = math.cos(math.radians(SK_OBROT)), math.sin(math.radians(SK_OBROT))

    def XY(q):
        x, y = (q[0] - xc) * s, -(q[1] - yc) * s
        return x * ca - y * sa, x * sa + y * ca + SK_UNIES

    def Pp(q, z):
        return P(*XY(q), z)
    cz = []
    # ---- błona: pas na kość (soczewka), na przemian dwa tony, spód ciemniejszy
    for k_, (k, pr) in enumerate(g["przek"].items()):
        cz.append({"typ": "loft", "nazwa": "błona %s" % k, "punkty": [Pp(c, a) for c, a in zip(pr["C"], pr["A"])],
                   "a": [_r(a) for a in pr["A"]], "b": [_r(b * s) for b in pr["B"]], "n": 2.2, "segm": 8,
                   "szer": (0, 0, 1), "konce": ["kopula", "kopula"], "kopula": 0.9,
                   "ton": "blona" if k_ % 2 == 0 else "blona_2", "tony": [{"ton": "blona_c", "n": [0, 0, -1, 0.3]}]})
    # ---- kości: pręty na grzbiecie błony
    R_KOSCI = {"E": (0.032, 0.016), "F1": (0.022, 0.01), "F2": (0.022, 0.01), "F3": (0.026, 0.012)}
    for k, pts in g["prety"].items():
        Q = _przepr(pts, 40.0)
        n_ = len(Q)
        r0, r1 = R_KOSCI[k]
        rr = [r0 + (r1 - r0) * (j / float(n_ - 1)) ** 1.3 for j in range(n_)]
        pret = BB.rurka("kość %s" % k, [Pp(q, hz(q) - 0.3 * r) for q, r in zip(Q, rr)], 1.0, "kosc",
                        [{"ton": "kosc_j", "n": [0, 0, 1, 0.55]}, {"ton": "kosc_c", "n": [0, 0, -1, 0.2]}],
                        konce=("kopula", "kopula"), segm=6, szer=(0, 0, 1))
        pret.update({"a": [_r(r) for r in rr], "b": [_r(r) for r in rr], "bez_decymacji": True})
        cz.append(pret)
    # ---- staw, róg i złoty pierścień u nasady rogu
    J = np.asarray(SK_STAW)
    cz.append(kula_t("staw", (*XY(J), 0.05), 0.065, "kosc", segm=12, n=8,
                     tony=[{"ton": "kosc_j", "n": [0, 0.3, 0.9, 0.6]}]))
    Q = _przepr(BG.chaikin(np.asarray(SK_ROG, float), 2), 12.0)
    n_ = len(Q)
    rr = [0.046 * (1.0 - j / float(n_ - 1)) ** 0.8 + 0.005 for j in range(n_)]
    rog = BB.rurka("róg", [Pp(q, 0.07) for q in Q], 1.0, "rog",
                   [{"ton": "rog_j", "n": [0, 0, 1, 0.5]}, {"ton": "rog_c", "n": [0.6, -0.6, 0, 0.3]}],
                   konce=("plaski", "szpic"), segm=8, szer=(0, 0, 1))
    rog.update({"a": [_r(r) for r in rr], "b": [_r(r) for r in rr], "bez_decymacji": True})
    cz.append(rog)
    d = np.array([Q[2][0] - Q[0][0], -(Q[2][1] - Q[0][1])])
    d = np.array([d[0] * ca - d[1] * sa, d[0] * sa + d[1] * ca])
    d /= np.linalg.norm(d)
    c0 = Pp(Q[1], 0.07)
    e2 = (d[1], -d[0], 0.0)
    ring = elipsa_pkt(c0, (0.0, 0.0, 1.0), e2, 0.056, 0.056, n=16)
    cz.append(BB.rurka("pierścień rogu", ring, 0.017, "zloto", [{"ton": "zloto_jasne", "n": [0, 0, 1, 0.5]},
                                                                  {"ton": "zloto_ciemne", "n": [0, 0, -1, 0.2]}],
                       konce=("otwarty", "otwarty"), segm=6, szer=(float(d[0]), float(d[1]), 0.0), bez_decymacji=True))
    # ---- złota oprawa i kryształ na nadgarstku (jak u nasady klingi Miecza Gromu)
    kier = np.array([395.0, 360.0]) - J
    kier /= np.linalg.norm(kier)

    def trojkat(nazwa, od, dl, pol, gr, z, ton, siatka=None, wyk=4.0, tony=None):
        pts, bb_ = [], []
        for i in range(7):
            t = i / 6.0
            pts.append(Pp(J + kier * (od + dl * t), z))
            bb_.append(_r(max(0.006, pol * (1.0 - t) ** 1.05)))
        c_ = {"typ": "loft", "nazwa": nazwa, "punkty": pts, "a": gr, "b": bb_, "n": wyk, "segm": 12, "szer": (0, 0, 1),
              "konce": ["plaski", "kopula"], "kopula": 0.5, "ton": ton, "bez_decymacji": True}
        if tony:
            c_["tony"] = tony
        if siatka:
            c_["siatka"] = siatka
        return c_
    cz.append(trojkat("oprawa kryształu", -5.0, 0.24 / s, 0.075, 0.03, 0.10, "zloto_jasne",
                      tony=[{"ton": "zloto", "n": [0, -0.5, 0.5, 0.3]}, {"ton": "zloto_ciemne", "n": [0, 0, -1, 0.2]}]))
    cz.append(trojkat("kryształ", 6.0, 0.19 / s, 0.05, 0.04, 0.115, "neon_krysztal", siatka="Swiec_Krysztal", wyk=3.0))
    # ---- Swiec_Pekniecia: pęknięcia (zygzaki błyskawic) i żyłki na licu błony
    for grupa, r0, nazwa in ((SK_PEKNIECIA, 0.011, "pęknięcie"), (SK_ZYLKI, 0.0065, "żyłka")):
        for j, pl in enumerate(grupa):
            n_ = len(pl)
            rr = [_r(r0 * (0.55 + 0.45 * math.sin(math.pi * (i + 0.5) / n_))) for i in range(n_)]
            c_ = BB.rurka("%s %d" % (nazwa, j), [Pp(q, hz(q) + 0.002) for q in pl], 1.0, "neon_piorun",
                          konce=("szpic", "szpic"), segm=4, szer=(0, 0, 1))
            c_.update({"a": [_r(0.8 * r) for r in rr], "b": rr, "siatka": "Swiec_Pekniecia"})
            cz.append(c_)
    cz += mocowanie()
    paleta = {"blona": "434C6E", "blona_2": "3A4262", "blona_c": "2A3048",
              "kosc": "6F7CA2", "kosc_j": "909EC4", "kosc_c": "48557A",
              "rog": "8C9CC0", "rog_j": "B9C7E4", "rog_c": "5E6C90",
              "zloto": "D9A440", "zloto_jasne": "F3CF78", "zloto_ciemne": "A2742A",
              "neon_piorun": "5FD3FF", "neon_krysztal": "2EC8FF", "pas": "4A4248", "pas_ciemny": "2C262C"}
    siatki = {idt("skrzydlo_smoka"): {"budzet": 2700}, "Swiec_Pekniecia": {"budzet": 650, "neon": "5FD3FF"},
              "Swiec_Krysztal": {"budzet": 150, "neon": "2EC8FF"}}
    # ---- efekty (wzór efekty_broni/README.md; jak Miecz Gromu: aura, łuki, puls, krytyk, pryzmat, światło)
    def na_kosci(k, f):
        Qk = g["kosci"][k]
        return Qk[int(round(f * (len(Qk) - 1)))]
    zaczepy = {
        "Efekt_Iskry": LG.zaczep(Pp((xc, yc), hz((xc, yc)) + 0.05), (0, 0, 0), "środek błony: aura iskier między żebrami"),
        "Efekt_Orbita": LG.zaczep(Pp(J + kier * (6.0 + 0.06 / s), 0.16), (0, 0, 0),
                                  "kryształ na nadgarstku: wybuch krytyka (piorun)"),
        "Efekt_Smuga0": LG.zaczep(Pp(na_kosci("F1", 1.0), 0.06), (0, 0, 0), "dół tarczy: szpic palca (zapas, bez słowa smuga)"),
        "Efekt_Smuga1": LG.zaczep(Pp(SK_ROG[-1], 0.07), (0, 0, 0), "góra tarczy: szpic rogu (zapas)")}
    for n_, (k0, f0, k1, f1) in enumerate((("F3", 0.55, "F2", 0.45), ("F2", 0.62, "F1", 0.55), ("F1", 0.45, "E", 0.5))):
        for j, (k, f) in enumerate(((k0, f0), (k1, f1))):
            q = na_kosci(k, f)
            zaczepy["Efekt_Luk%d" % (2 * n_ + j)] = LG.zaczep(Pp(q, hz(q) + 0.02), (0, 0, 0),
                                                              "łuk %d: kość %s (iskry przeskakują między żebrami)" % (n_ + 1, k))
    ef = LG.efekty_wzor(
        idt("skrzydlo_smoka"), "Skrzydło Smoka Burzy", "Smoczy Rycerz Burzy", "wojownik", "4FC3FF", "FFFFFF",
        "aura,luki,puls,krytyk,pryzmat,swiatlo", zaczepy,
        {"Swiec_Pekniecia": {"neon": "5FD3FF", "puls": 0.9, "migotanie": True},
         "Swiec_Krysztal": {"neon": "2EC8FF", "puls": 0.7}}, 0.6)
    ef["rzadkosc"] = "unique"
    ef["rodzaj"] = "tarcza"
    ef["budzet_czasteczek"] = {"wlasna_spoczynek": 10, "wlasna_ruch_max": 20, "inni": "połowa, bez PointLight",
                               "niska_jakosc": "same Swiec_ (bez cząsteczek, łuków, światła i obwódki)"}
    ef["uwaga"] = ("Unique do Miecza Gromu (ten sam błękit i złoto): łuki elektryczne parami Efekt_Luk0–1, 2–3, 4–5 między "
                   "kośćmi skrzydła; tęczowa obwódka = słowo „pryzmat” (D-195). Przy bloku błysk pioruna — słowa „blok” klient "
                   "efektów dziś nie zna, na razie `krytyk` (wybuch z Efekt_Orbita). Z mieczem w drugiej łapie: razem "
                   "20 cząsteczek/s w spoczynku.")
    return opis_tarczy("skrzydlo_smoka", paleta, cz, 3500, siatki, efekty=ef)


# =========================================================================== katalog, chwyt, rejestracja w bronie_gladkie
# Kot-Wojownik: lewa łapa = tarcza (LeftGripAttachment, rodzaj „tarcza” z chwyty.py), prawa = miecz zestawu.
KLIPY = ("idle_miecz", "chod", "atak")
AKTOR = {"aktor": "kot_wojownik", "chwyt": "tarcza", "klipy": KLIPY, "atak": ("atak", 10), "spoczynek": ("idle_miecz", 0),
         "kamera": (0.85, 0.22, 0.7)}          # od kota ku kamerze: z LEWEJ strony (tarcza w lewej łapie), z przodu
# własne pochylenie w łapie (do_przodu, na_zewnatrz, skret, wlasny — chwyty.obrot_korekty). Baza skrętu 180° = lico
# tarczy na zewnątrz lewej strony kota (rodzajowe „tarcza” z chwyty.py ma obrót 0 — modele z klocków miały własny
# obrót; GLB ma lico +Z, więc obrót dobiera tu kontrola). Dobierane przeszukaniem siatki (komenda pochylenie).
POCHYLENIE_DOM = (20.0, 0.0, 155.0, 0.0)
POCHYLENIE = {idt(s): POCHYLENIE_DOM for s in IKONY}
ZAPAS = 0.05            # studa: wymagany odstęp tarczy od ciała kota i od miecza


def zarejestruj(bg=None):
    """Wpisy tarcz w katalogach bronie_gladkie (AKTORZY, NAZWY, POCHYLENIE) — w pamięci procesu; legendy (miecze zestawów)
    i Unique też, bo kontrola bierze miecz zestawu z katalogu."""
    bg = bg or BG
    LG.zarejestruj(bg)
    for s in IKONY:
        i = idt(s)
        bg.AKTORZY[i] = dict(AKTOR)
        bg.NAZWY[i] = NAZWY_PL[s]
        bg.POCHYLENIE[i] = POCHYLENIE[i]
    return bg


def _zapisz(nazwa, dane):
    with open(os.path.join(WYNIK, nazwa), "w", encoding="utf-8", newline="\n") as f:
        json.dump(dane, f, ensure_ascii=False, indent=1)


def _wczytaj(nazwa):
    p = os.path.join(WYNIK, nazwa)
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {}


# =========================================================================== powierzchnia GLB (punkty do kontroli)
def trojkaty_glb(sciezka):
    """(V, F): wierzchołki (N×3, układ broni) i trójkąty (M×3 indeksy) wszystkich siatek GLB."""
    import struct
    import numpy as np
    with open(sciezka, "rb") as f:
        b = f.read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    bin0 = 20 + n + 8
    Vs, Fs, off = [], [], 0
    for m in j["meshes"]:
        for pr in m["primitives"]:
            acc = j["accessors"][pr["attributes"]["POSITION"]]
            bv = j["bufferViews"][acc["bufferView"]]
            o = bin0 + bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
            V = np.frombuffer(b[o:o + 12 * acc["count"]], dtype="<f4").reshape(-1, 3).astype(float)
            ai = j["accessors"][pr["indices"]]
            bi = j["bufferViews"][ai["bufferView"]]
            oi = bin0 + bi.get("byteOffset", 0) + ai.get("byteOffset", 0)
            dt = {5121: "<u1", 5123: "<u2", 5125: "<u4"}[ai["componentType"]]
            idx = np.frombuffer(b[oi:oi + np.dtype(dt).itemsize * ai["count"]], dtype=dt).astype(int)
            Vs.append(V)
            Fs.append(idx.reshape(-1, 3) + off)
            off += len(V)
    return np.concatenate(Vs), np.concatenate(Fs)


def powierzchnia_glb(sciezka, krok=0.05, maks=7000):
    """Punkty POWIERZCHNI siatki (wierzchołki + gęste próbki trójkątów co ~`krok`), do kontroli odstępu: same
    wierzchołki gładkiej siatki zostawiają dziury większe niż zapas 0,05."""
    import numpy as np
    V, F = trojkaty_glb(sciezka)
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    e = np.maximum(np.maximum(np.linalg.norm(B - A, axis=1), np.linalg.norm(C - B, axis=1)), np.linalg.norm(A - C, axis=1))
    n = np.clip(np.ceil(e / krok).astype(int), 1, 12)
    pts = [V]
    for k in np.unique(n):
        if k == 1:
            continue
        s = n == k
        uv = [(i / k, j / k) for i in range(k + 1) for j in range(k + 1 - i)]
        for (u, v) in uv:
            pts.append(A[s] * (1 - u - v) + B[s] * u + C[s] * v)
    P = np.concatenate(pts)
    if len(P) > maks:
        P = P[np.linspace(0, len(P) - 1, maks).astype(int)]
    return P


# =========================================================================== kontrola chwytu (kot z mieczem zestawu)
CIALO = BG.CIALO_KONTROLI
Z_MOCOWANIA = 0.03       # punkty GLB głębiej niż tyle za tylną płaszczyzną tarczy (z < ZB − 0,03) to pasy na przedramieniu
KLIPY_DODATKOWE = ("idle", "blok", "ciecie", "atak_mlot", "atak_topor", "atak_pchniecie", "miazdzacy_cios", "kamienna_skora",
                   "wiwat", "unik", "trafienie")


def _klipy_mieczy(slug):
    if not MIECZE.get(slug):                      # tarcza bez gładkiego miecza zestawu (Las: miecze z klocków)
        return tuple(AKTOR["klipy"])
    return tuple(AKTOR["klipy"]) + tuple(k for k in BG.AKTORZY[MIECZE[slug]]["klipy"] if k not in AKTOR["klipy"])


def kontrola(slug, ptarczy, pmiecza=None, klipy=None, zapas=ZAPAS, n_max=3500):
    """Tarcza w lewej łapie Kota-Wojownika (punkty powierzchni GLB w układzie broni) względem: ciała (głowa, uszy, tułów,
    nogi, ogon, prawa łapa), MIECZA zestawu w prawej łapie (punkty `pmiecza`) i ziemi — w każdej klatce klipów (spoczynek
    idle_miecz, chód, atak i — jeśli podane — dodatkowych). Odstęp < 0 = wchodzi. Zwraca {klip: {odstep, bryla, klatka,
    miecz, miecz_klatka, ziemia, czysto}}; czysto = każdy odstęp ≥ zapas (ziemia ≥ 0)."""
    import numpy as np
    from scipy.spatial import cKDTree
    from swiat.postacie import pula_wojownika as PW
    KM = PW.KM
    zarejestruj()
    id_ = idt(slug)
    klipy = tuple(klipy or ())
    razem = tuple(dict.fromkeys(_klipy_mieczy(slug) + klipy))
    p, kosc, _R0, _t0, (zaczep, pos, ob) = BG.kot_z_bronia(id_, klipy=razem)
    druga = ("RightUpperArm", "RightLowerArm", "RightHand")
    br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] in CIALO + druga]
    Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)
    Pt0 = np.asarray(ptarczy, float)
    Pt0 = Pt0[Pt0[:, 2] >= ZB - Z_MOCOWANIA]          # sama tarcza (pasy na przedramieniu to chwyt, nie liczą się)
    if len(Pt0) > n_max:
        Pt0 = Pt0[np.linspace(0, len(Pt0) - 1, n_max).astype(int)]
    Pt = Pt0 @ Rs.T + ts
    Pm = kosc_m = None
    if pmiecza is not None:
        pm, kosc_m, _a, _b, (zm, posm, obm) = BG.kot_z_bronia(MIECZE[slug], klipy=razem)
        Rm, tm = PW._rama_korekty(pm, zm, posm, obm)
        Pm = np.asarray(pmiecza, float)
        if len(Pm) > n_max:
            Pm = Pm[np.linspace(0, len(Pm) - 1, n_max).astype(int)]
        Pm = Pm @ Rm.T + tm
    wynik = {}
    for kl in p.klipy:
        naj, ziemia, miecz = (9.0, "", -1), (9.0, -1), (9.0, -1)
        for f in range(0, kl.dlugosc + 1, 2 if kl.dlugosc > 40 else 1):
            W = KM._fk(p, KM._poza_klatki(p, kl, f))
            Rw, tw = W[kosc]
            S = Pt @ np.asarray(Rw).T + np.asarray(tw)
            if S[:, 1].min() < ziemia[0]:
                ziemia = (float(S[:, 1].min()), f)
            for b in br:
                Rk, tk = W[b["kosc"]]
                od = float(PW._odleglosc(b, (S - np.asarray(tk)) @ np.asarray(Rk)).min())
                if od < naj[0]:
                    naj = (od, "%s (%s)" % (b["n"], b["kosc"]), f)
            if Pm is not None:
                Rq, tq = W[kosc_m]
                Sm = Pm @ np.asarray(Rq).T + np.asarray(tq)
                d = float(cKDTree(Sm).query(S)[0].min())
                if d < miecz[0]:
                    miecz = (d, f)
        wynik[kl.nazwa] = {"odstep": round(naj[0], 3), "bryla": naj[1], "klatka": naj[2],
                           "miecz": round(miecz[0], 3) if Pm is not None else None, "miecz_klatka": miecz[1],
                           "ziemia": round(ziemia[0], 3), "klatka_ziemi": ziemia[1],
                           "czysto": naj[0] >= zapas and ziemia[0] >= 0.0 and (Pm is None or miecz[0] >= zapas)}
    return wynik


def podsumuj(k):
    """(najmniejszy odstęp od ciała, od miecza, ziemia) w klipach obowiązkowych (idle_miecz, chód, atak)."""
    ob = [v for n, v in k.items() if n in AKTOR["klipy"]]
    return (min(v["odstep"] for v in ob), min(v["miecz"] for v in ob if v["miecz"] is not None) if any(v["miecz"] is not None for v in ob) else None,
            min(v["ziemia"] for v in ob))


# =========================================================================== budowa (Blender): GLB, ujęcia, kot z tarczą i mieczem
def blender(opis, tmp):
    stary = BG.SKRYPT_BLENDERA
    BG.SKRYPT_BLENDERA = SKRYPT
    try:
        BG.blender(opis, tmp)
    finally:
        BG.SKRYPT_BLENDERA = stary


def buduj(slugi, tmp):
    """Ikony, GLB (wiele siatek), <id>_efekty.json legend, ujęcia modelu i kot z tarczą w lewej i mieczem zestawu w prawej
    łapie w spoczynku i w ataku (rendery do CACHE)."""
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    zarejestruj()
    os.makedirs(WYNIK, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    for s in slugi:
        wytnij(s)
    opisy = [BRONIE[s]() for s in slugi]
    blender({"wyj": WYNIK, "tmp": tmp, "bronie": [{k: v for k, v in d.items() if k != "efekty"} for d in opisy]}, tmp)
    with open(os.path.join(tmp, "bronie_wynik.json"), encoding="utf-8") as f:
        wynik = json.load(f)
    koty = []
    for d, s in zip(opisy, slugi):
        i = d["id"]
        if d.get("efekty"):
            _zapisz(i + "_efekty.json", d["efekty"])
        mid = MIECZE.get(s)
        w = BG.AKTORZY[mid] if mid else AKTOR                 # pozy kota z mieczem zestawu (klipy miecza)
        klipy = tuple(dict.fromkeys(KLIPY + tuple(w["klipy"])))
        p, kosc, R0, t0, _k = BG.kot_z_bronia(i, klipy=klipy)
        pak = os.path.join(tmp, "kot_%s.json" % i)
        zapisz_json(pakiet([p]), pak)
        przedm = [{"glb": wynik[i]["glb"], "kosc": kosc, "R0": R0, "t0": t0}]
        if mid:
            _pm, kosc_m, R0m, t0m, _km = BG.kot_z_bronia(mid, klipy=klipy)
            przedm.append({"glb": os.path.join(WYNIK, mid + ".glb"), "kosc": kosc_m, "R0": R0m, "t0": t0m})
        for poza, (klip, klatka) in (("spoczynek", w["spoczynek"]), ("atak", w["atak"])):
            koty.append({"plik_pakietu": pak, "id_modelu": p.id, "akcesorium": "bron_atrapa", "przedmioty": przedm,
                         "klip": klip, "klatka": klatka, "kierunek": AKTOR["kamera"], "tmp": tmp,
                         "wyj": os.path.join(tmp, "%s_kot_%s.jpg" % (i, poza)), "rozmiar": 760})
    blender({"wyj": WYNIK, "tmp": tmp, "koty": koty}, tmp)
    for d in opisy:
        i = d["id"]
        for nz in ("przod.png", "bok.png", "trzy_czwarte.png", "tyl.png", "kot_spoczynek.jpg", "kot_atak.jpg"):
            src = os.path.join(tmp, "%s_%s" % (i, nz))
            if os.path.isfile(src):
                shutil.copyfile(src, os.path.join(CACHE, "%s_%s" % (i, nz)))
    return wynik


# =========================================================================== plansze
ODCHYLKI = {          # slug → co odbiega od ikony (tekst na planszy i w tarcze_wdrozenie.json)
    "kolo_ratunkowe": "otwór zamknięty od tyłu ciemnym dnem (inaczej prześwitują pasy i kot); lina uproszczona (łuk, nitka przez lico, dwa zwoje, krótki ogon); bez odblasków",
    "kapelusz_muchomora": "12 kropek zamiast ok. 20 (płaskie dyski); trzon tylko krótki, z tyłu; blaszki od spodu (tył tarczy)",
    "packa_na_muchy": "siatka to pełna jasna płyta z prętami 5×7 (na ikonie 7×8, przezroczysta); komar uproszczony (3 nogi, skrzydła bez żyłek); bez pęknięć drewna",
    "pancerz_klodoklapa": "obrys okrągły z pięcioma sękami zamiast poszarpanej kłody; 16 kłów (na ikonie ok. 24); bez słojów wokół oka",
    "muszla_przyplywu": "11 żeber (na ikonie 9); woda jako gładki strumień i lustro w misie, bez zawijasów (to efekt); opalizacja i poświata perły to efekt",
    "parasol_plazowy": "8 płatów zamiast 10; kitki tylko z dolnej połowy brzegu; trzonek bez rozwidlenia",
    "plaster_ananasa": "włókna jako 16 klinów dwóch żółci (na ikonie cienkie promienie); skórka z 20 guzami bez ostrych kolców",
    "kolo_sterowe": "uchwyty krótsze (do 0,62 od środka); bez nitów na piaście; 8 nitów na obręczy",
    "skrzydlo_smoka": "kości: krawędź natarcia, lewy brzeg i 2 palce (na ikonie ok. 5 żeber); dolny brzeg wygładzony — szpice i wcięcia bez drobnych postrzępień; błyskawice uproszczone do 8 pęknięć i 5 żyłek (Swiec_), poświata to efekt; tęczowy połysk krawędzi to obwódka Unique (pryzmat), nie tekstura; dodane (styl Miecza Gromu, na ikonie brak): złota oprawa z kryształem na nadgarstku i złoty pierścień rogu",
    "zwiniety_pancernik": "5 zachodzących pasów wokół głowy; głowa: okrągła czaszka, krótki pysk z dwoma pasami płytek i nosem, dwa uszy; łapy jako dwa walce; 6 run na pasach i znak na czole (ikona ma ok. 12)",
}


def plansza(slug, kontr, tr):
    """tarcza_<id>_plansza.jpg: ikona | przód | 3/4 | Kot-Wojownik w spoczynku | w ataku (z mieczem zestawu); pod spodem
    trójkąty, kontrola chwytu (ciało, miecz, ziemia), chwyt, efekty (legendy) i odstępstwa od ikony."""
    from PIL import Image, ImageDraw
    fn, fb, fs = BG._czcionki()
    i = idt(slug)
    ef = _wczytaj(i + "_efekty.json") if slug in Z_EFEKTAMI else None
    K, KH, NAG, LIN = 440, 440, 44, 8
    W, H = 5 * K, 70 + NAG + KH + 40 + LIN * 30 + 20
    im = Image.new("RGB", (W, H), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((18, 16), "Tarcza Wojownika: %s — model gładki z ikony (propozycja)" % NAZWY_PL[slug], font=fb, fill="#ffffff")
    mid = MIECZE.get(slug)
    w = BG.AKTORZY[mid] if mid else AKTOR
    kom = [("ikona z arkusza (%s)" % os.path.basename(arkusz(slug)), os.path.join(WYNIK, "tarcza_%s_ikona.png" % slug)),
           ("model — przód", os.path.join(CACHE, i + "_przod.png")),
           ("model — 3/4", os.path.join(CACHE, i + "_trzy_czwarte.png")),
           ("Kot-Wojownik + %s — spoczynek (%s)" % (BG.NAZWY.get(mid, mid).split(" (")[0], w["spoczynek"][0]) if mid
            else ("Kot-Wojownik — spoczynek (%s)" % w["spoczynek"][0]),
            os.path.join(CACHE, i + "_kot_spoczynek.jpg")),
           ("atak (%s, klatka %d)" % w["atak"], os.path.join(CACHE, i + "_kot_atak.jpg"))]
    y0 = 70
    for c, (podpis, sc) in enumerate(kom):
        x0 = c * K
        dr.rounded_rectangle((x0 + 6, y0 - 8, x0 + K - 6, y0 + NAG + KH + 20), radius=10, fill="#2c2540")
        dr.text((x0 + 16, y0 - 4), podpis if len(podpis) < 44 else podpis[:43] + "…", font=fn, fill="#cfc6e6")
        ob = Image.open(sc)
        BG._wklej(im, ob.convert("RGBA") if ob.mode in ("RGBA", "P", "LA") else ob.convert("RGB"),
                  x0 + 12, y0 + NAG - 14, K - 24, KH + 20)
    zaczep, pos, rot = BG.korekta(i)
    stale = sum(tr.values())
    siatki = ", ".join("%s %d" % (k, v) for k, v in tr.items())
    ob, mc, zi = podsumuj(kontr)
    linie = [
        "trójkąty: razem %d (%s)" % (stale, siatki),
        "odstęp tarczy od ciała Kota-Wojownika: " + ", ".join(
            "%s %+.2f" % (k, v["odstep"]) for k, v in kontr.items() if k in KLIPY) + " studa (ujemny = wchodzi; wymagane ≥ +%.2f)" % ZAPAS,
        ("odstęp od miecza zestawu (%s): " % mid + ", ".join(
            "%s %+.2f" % (k, v["miecz"]) for k, v in kontr.items() if k in KLIPY) if mid else
         "bez miecza zestawu w kontroli (miecz setu to model z klocków, bez GLB)") + " · ziemia ≥ %+.2f" % zi,
        "chwyt: rodzaj „tarcza”, %s, pos %s, obrót %s (pochylenie %s)" % (
            zaczep, tuple(round(v, 2) for v in pos), tuple(round(v, 1) for v in rot), POCHYLENIE[i]),
    ]
    dod = {k: v for k, v in kontr.items() if k not in KLIPY}
    if dod:
        linie.append("pozostałe klipy walki (info): " + ", ".join("%s %+.2f" % (k, v["odstep"]) for k, v in dod.items()))
    if ef:
        linie.append("świecące (Neon): " + ", ".join("%s #%s" % (k, v["neon"]) for k, v in ef["czesci"].items() if "neon" in v)
                     + " · zaczepy: " + ", ".join(ef["zaczepy"]) + " · efekty: " + ef["efekty"])
    else:
        linie.append("bez efektów (zwykła / epicka tarcza): same bryły z tonami palety, jedna siatka, jeden materiał")
    odch = ODCHYLKI.get(slug, "—")
    linie.append("odbiega od ikony: " + odch)
    for j, t in enumerate(linie[:LIN]):
        dr.text((18, y0 + NAG + KH + 36 + j * 30), t if len(t) < 230 else t[:229] + "…", font=fn, fill="#cfc6e6")
    cel = os.path.join(WYNIK, "tarcza_%s_plansza.jpg" % slug)
    im.save(cel, quality=90)
    return cel


def zbiorcza(slugi=None):
    """tarcze_plansza.jpg: wszystkie tarcze w dwóch kolumnach (ikona | przód | 3/4 | kot w spoczynku | kot w ataku z podpisem)
    — porównanie naraz zamiast osobnych odczytów."""
    from PIL import Image, ImageDraw
    slugi = [s for s in (slugi or list(IKONY)) if os.path.isfile(os.path.join(WYNIK, "tarcza_%s_plansza.jpg" % s))]
    fn, fb, fs = BG._czcionki()
    K = 250
    W1 = 5 * K + 16
    rz = (len(slugi) + 1) // 2
    H = 70 + rz * (K + 50) + 10
    im = Image.new("RGB", (2 * W1, H), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((14, 14), "Tarcze Wojownika — ikona | przód | 3/4 | kot w spoczynku | kot w ataku",
            font=fb, fill="#ffffff")
    kontr, tr = _wczytaj("tarcze_kontrola.json"), _wczytaj("tarcze_trojkaty.json")
    for n, s in enumerate(slugi):
        pl = Image.open(os.path.join(WYNIK, "tarcza_%s_plansza.jpg" % s)).convert("RGB")
        x0, y0 = (n // rz) * W1, 60 + (n % rz) * (K + 50)
        k = pl.width // 5
        ko = kontr.get(s, {})
        if ko:
            ob, mc, zi = podsumuj(ko)
            opis = "%s — %d tr., min. odstęp: ciało %+.2f, miecz %+.2f" % (NAZWY_PL[s], sum(tr.get(s, {}).values()), ob, mc if mc is not None else 0.0)
        else:
            opis = NAZWY_PL[s]
        dr.text((x0 + 10, y0), opis[:92], font=fs, fill="#ffffff")
        for c in range(5):
            ob_ = pl.crop((c * k + 12, 70 + 30, c * k + k - 12, 70 + 30 + 470))
            ob_.thumbnail((K - 8, K - 8))
            im.paste(ob_, (x0 + 8 + c * K + (K - 8 - ob_.width) // 2, y0 + 34))
    cel = os.path.join(WYNIK, "tarcze_plansza.jpg")
    im.save(cel, quality=88)
    return cel


# =========================================================================== dane wdrożenia
def wdrozenie(slugi):
    """tarcze_wdrozenie.json: GLB, zaczep i chwyt kota, trójkąty, kontrola, plansze — dane dla kroku wdrożenia."""
    zarejestruj()
    kontr, tr = _wczytaj("tarcze_kontrola.json"), _wczytaj("tarcze_trojkaty.json")
    stare = _wczytaj("tarcze_wdrozenie.json")
    for s in slugi:
        i = idt(s)
        zaczep, pos, rot = BG.korekta(i)
        ef = _wczytaj(i + "_efekty.json") if s in Z_EFEKTAMI else None
        zest, kraina, rzad = ZESTAWY[s]
        k = kontr.get(s, {})
        ob, mc, zi = podsumuj(k) if k else (None, None, None)
        stare[s] = {
            "id": i, "nazwa": NAZWY_PL[s].split(" (")[0], "zestaw": zest, "kraina": kraina, "rzadkosc": rzad, "klasa": "wojownik",
            "slot": "OffHand", "rodzaj": "tarcza", "miecz_zestawu": MIECZE.get(s),
            "glb": "swiat/postacie/wynik/bronie_gladkie/%s.glb" % i,
            "ikona": "swiat/postacie/wynik/bronie_gladkie/tarcza_%s_ikona.png" % s,
            "plansza": "swiat/postacie/wynik/bronie_gladkie/tarcza_%s_plansza.jpg" % s,
            "efekty_json": ("swiat/postacie/wynik/bronie_gladkie/%s_efekty.json" % i) if ef else None,
            "siatki": dict(tr.get(s, {})), "trojkaty": sum(tr.get(s, {}).values()),
            "zaczep": zaczep,
            "chwyt": {"rodzaj": "tarcza", "aktor": "kot_wojownik", "zaczep": zaczep, "pos": [_r(v) for v in pos],
                      "rot": [_r(v, 2) for v in rot], "pochylenie": list(POCHYLENIE[i]),
                      "uwaga": "GLB: lico +Z, punkt (0, 0, 0) = środek łapy na przedramieniu, przedramię wzdłuż +Y; "
                               "tarcza leży po zewnętrznej stronie lewego przedramienia (środek tarczy ok. (0, %.2f, %.2f))" % (YC, ZB + 0.1)},
            "kontrola": k,
            "kontrola_wymagana": {"odstep_ciala": ob, "odstep_miecza": mc, "ziemia": zi, "zapas": ZAPAS,
                                  "czysto": bool(k) and all(v["czysto"] for n, v in k.items() if n in KLIPY)},
            "odbiega_od_ikony": ODCHYLKI.get(s)}
    _zapisz("tarcze_wdrozenie.json", stare)
    return stare


# =========================================================================== przeszukanie pochyleń w łapie
def szukaj_pochylenia(slug, n_pkt=700, pokaz=8, siatka=None):
    """Siatka pochyleń tarczy w lewej łapie (do_przodu, na_zewnatrz, skret, wlasny) z punktami tarczy i miecza zestawu:
    max po siatce min(odstęp od ciała, odstęp od miecza, ziemia) w klipach idle_miecz, chód i atak. Przy remisie
    (zapas ≥ 0,12 liczy się tak samo) wygrywa pochylenie najbliższe domyślnemu (lico na zewnątrz i trochę do przodu)."""
    import numpy as np
    from scipy.spatial import cKDTree
    from swiat.postacie import pula_wojownika as PW
    KM = PW.KM
    zarejestruj()
    i = idt(slug)
    glb = os.path.join(WYNIK, i + ".glb")
    Pt = powierzchnia_glb(glb, 0.06, 4 * n_pkt)
    Pt = Pt[Pt[:, 2] >= ZB - Z_MOCOWANIA]
    Pt = Pt[np.linspace(0, len(Pt) - 1, min(n_pkt, len(Pt))).astype(int)]
    mid = MIECZE.get(slug)
    razem = _klipy_mieczy(slug)
    p, kosc, _R0, _t0, (zaczep, pos, _ob) = BG.kot_z_bronia(i, klipy=razem)
    if mid:
        Pm = powierzchnia_glb(os.path.join(WYNIK, mid + ".glb"), 0.06, n_pkt)
        pm, kosc_m, _a, _b, (zm, posm, obm) = BG.kot_z_bronia(mid, klipy=razem)
        Rm, tm = PW._rama_korekty(pm, zm, posm, obm)
    druga = ("RightUpperArm", "RightLowerArm", "RightHand")
    br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] in CIALO + druga]
    klatki = []
    for kl in p.klipy:
        if kl.nazwa not in KLIPY:
            continue
        for f in range(0, kl.dlugosc + 1, 2 if kl.dlugosc > 40 else 1):
            W = KM._fk(p, KM._poza_klatki(p, kl, f))
            if not mid:
                klatki.append((kl.nazwa, W, None))
                continue
            Rq, tq = W[kosc_m]
            klatki.append((kl.nazwa, W, np.asarray(Pm @ Rm.T + tm) @ np.asarray(Rq).T + np.asarray(tq)))
    from swiat.postacie import chwyty as CH
    lapa = CH.RODZAJE["tarcza"]["lapa"]
    siatka = siatka or ((0, 10, 20), (0, 10, 20, 30), (140, 155, 170, 185, 200), (0,))
    wyniki = []
    for poch in itertools.product(*siatka):
        ob = CH.obrot_korekty(*poch, lapa=lapa)
        Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)
        Q = Pt @ Rs.T + ts
        naj, ziemia = {}, 9.0
        for nazwa, W, Sm in klatki:
            Rw, tw = W[kosc]
            S = Q @ np.asarray(Rw).T + np.asarray(tw)
            ziemia = min(ziemia, float(S[:, 1].min()))
            m = naj.get(nazwa, 9.0)
            for b in br:
                Rk, tk = W[b["kosc"]]
                m = min(m, float(PW._odleglosc(b, (S - np.asarray(tk)) @ np.asarray(Rk)).min()))
            if Sm is not None:
                m = min(m, float(cKDTree(Sm).query(S)[0].min()))
            naj[nazwa] = m
        odch = sum(abs(a - b) for a, b in zip(poch, POCHYLENIE_DOM))
        mn = min(naj.values()) if ziemia >= 0.0 else -9.0
        wyniki.append((round(mn, 3), odch, tuple(poch), {k: round(v, 3) for k, v in naj.items()}, round(ziemia, 3)))
    wyniki.sort(key=lambda t: (-min(t[0], 0.12), t[1]))
    for w in wyniki[:pokaz]:
        print(w)
    return wyniki


# =========================================================================== uruchomienie
def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    co = argv[0] if argv else "wszystko"
    slugi = argv[argv.index("--tylko") + 1].split(",") if "--tylko" in argv else list(BRONIE)
    t0 = time.time()
    if co == "ikony":
        for s in (slugi if "--tylko" in argv else list(IKONY)):
            wytnij(s)
            print(s, os.path.join(WYNIK, "tarcza_%s_ikona.png" % s))
        return 0
    if co == "pochylenie":
        for s in slugi:
            print(s)
            szukaj_pochylenia(s)
        return 0
    if co == "zbiorcza":
        print(os.path.relpath(zbiorcza(), REPO))
        wdrozenie(list(BRONIE))
        return 0
    szybko = "--szybko" in argv
    with tempfile.TemporaryDirectory(prefix="gladkie_tarcze_") as tmp:
        wynik = buduj(slugi, tmp)
    kontr, tr = _wczytaj("tarcze_kontrola.json"), _wczytaj("tarcze_trojkaty.json")
    for s in slugi:
        i = idt(s)
        pt = powierzchnia_glb(os.path.join(WYNIK, i + ".glb"))
        pm = powierzchnia_glb(os.path.join(WYNIK, MIECZE[s] + ".glb")) if MIECZE.get(s) else None
        kontr[s] = kontrola(s, pt, pm, klipy=() if szybko else KLIPY_DODATKOWE)
        tr[s] = wynik[i]["trojkaty"]
        print(i, tr[s], "razem", sum(tr[s].values()))
        for k, v in kontr[s].items():
            print("  %-15s ciało %+.3f (%s, kl. %d), miecz %+.3f (kl. %d), ziemia %+.3f%s" % (
                k, v["odstep"], v["bryla"], v["klatka"], v["miecz"] if v["miecz"] is not None else 9.0, v["miecz_klatka"], v["ziemia"],
                "" if v["czysto"] else "  UWAGA"))
    _zapisz("tarcze_kontrola.json", kontr)
    _zapisz("tarcze_trojkaty.json", tr)
    for s in slugi:
        print("plansza:", os.path.relpath(plansza(s, kontr[s], tr[s]), REPO))
    wdrozenie(slugi)
    print("%.0f s" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
