# -*- coding: utf-8 -*-
"""TARCZE WOJOWNIKA LASU (pula Lv 1–10) — pięć tarcz do zestawów kuchennego, podwórkowego, mleczarza, targowego
i giermka. Metoda i narzędzia: bronie_gladkie_tarcze.py (szablony, kontrola chwytu, plansze, dane wdrożenia); ten moduł
tylko dopisuje swoje wpisy do jego katalogów. Status: propozycja.

Zlecenie: Paweł 5.12.2026 („6 rób tarcze”), arkusz Pawła assets/refs/przedmioty_rycerz/tarcze_zestawow.png (26.11,
opis w CZYTAJ.md obok): 1 pokrywka od garnka z drewnianą gałką, 2 wieko beczki z rdzawą obręczą i łatą w kropki,
3 dno bańki na mleko w łaty krowy, 4 mosiężna szalka wagi z łańcuszkami, kapslami i dzwoneczkiem, 5 tarcza giermka
(latawiec, niebiesko-srebrne pola, stalowy brzeg i guz).

Miecze zestawów Lasu to modele z klocków (pula_wojownika, bez GLB), więc kontrola chwytu liczy tylko ciało kota i ziemię
(MIECZE = None — tryb dopisany zgodnie wstecz w bronie_gladkie_tarcze.py).

    python -B swiat/postacie/bronie_gladkie_tarcze_las.py ikony                 # wycinki ikon
    python -B swiat/postacie/bronie_gladkie_tarcze_las.py wszystko              # Blender: GLB, kontrola, plansze, wdrożenie
    python -B swiat/postacie/bronie_gladkie_tarcze_las.py zbiorcza              # plansza zbiorcza pięciu tarcz Lasu
    python -B swiat/postacie/bronie_gladkie_tarcze_las.py pochylenie [--tylko id]
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.postacie import bronie_gladkie as BG  # noqa: E402
from swiat.postacie import bronie_gladkie_bagno as BB  # noqa: E402
from swiat.postacie import bronie_gladkie_tarcze as TT  # noqa: E402

ARKUSZ_LASU = os.path.join(REPO, "assets", "refs", "przedmioty_rycerz", "tarcze_zestawow.png")
_r = BG._r
P, obrot_t, kula_t, rura, polar = TT.P, TT.obrot_t, TT.kula_t, TT.rura, TT.polar

# slug → (wycinek arkusza 6336 × 2688, skala, białe dziury, arkusz)
IKONY = {
    "pokrywka_garnka": ((100, 550, 1300, 2100), 0.7, False, ARKUSZ_LASU),
    "wieko_beczki": ((1350, 590, 2690, 2130), 0.7, False, ARKUSZ_LASU),
    "dno_banki": ((2730, 590, 3850, 2115), 0.7, False, ARKUSZ_LASU),
    "szalka_wagi": ((3910, 580, 5060, 2140), 0.7, False, ARKUSZ_LASU),
    "giermka": ((5090, 620, 6200, 2125), 0.7, False, ARKUSZ_LASU),
}
NAZWY_PL = {
    "pokrywka_garnka": "Pokrywka od Garnka (Rycerz Kuchenny, Las)",
    "wieko_beczki": "Wieko Beczki (Rycerz Podwórkowy, Las)",
    "dno_banki": "Dno Bańki na Mleko (Rycerz Mleczarz, Las)",
    "szalka_wagi": "Szalka Wagi (Rycerz Targowy, Las)",
    "giermka": "Tarcza Giermka (Giermek, Las)",
}
# zestaw = id zestawu w pula_wojownika_sklep.json (pole „zestaw” części zbroi)
ZESTAWY = {"pokrywka_garnka": ("kuchenny", "las", "rzadka"), "wieko_beczki": ("podworkowy", "las", "rzadka"),
           "dno_banki": ("mleczarz", "las", "rzadka"), "szalka_wagi": ("targowy", "las", "rzadka"),
           "giermka": ("giermek", "las", "rzadka")}
ODCHYLKI = {
    "pokrywka_garnka": "wgniecenia i tłuste plamy jako ciemniejsze płaskie plamy na kopule (bez odkształcenia siatki); brzeg owalny zamiast poszarpanego",
    "wieko_beczki": "5 desek bez słojów; sznurek: zwój i dwa krótkie końce u góry, krótki koniec na dole (długi wchodziłby w nogi)",
    "dno_banki": "łaty krowy jako płaskie plamy; kropla mleka uproszczona do zacieku z kroplą",
    "szalka_wagi": "łańcuszki po 5 ogniw; kapsle bez ząbków; wir w misie pominięty",
    "giermka": "pola bez desek (gładkie plamy koloru); 10 nitów na brzegu",
}
PAS = {"pas": "5A3F28", "pas_ciemny": "3E2A1A"}


def tarcza(slug):
    return TT.tarcza(slug)


def obrecz(nazwa, Rx, Ry, rz, rr, ton, tony=None, n=48, segm=10, wykl=2.6, z=None):
    """Owalny pierścień (jak TT.torus, ale po elipsie Rx × Ry): przekrój rz (wzdłuż osi lica) × rr (w płaszczyźnie)."""
    z = rz if z is None else z
    pts = [(Rx * math.cos(2 * math.pi * i / n), Ry * math.sin(2 * math.pi * i / n), z) for i in range(n + 1)]
    cz = BB.rurka(nazwa, [P(*p) for p in pts], 1.0, ton, tony, konce=("otwarty", "otwarty"), segm=segm, szer=(0, 0, 1))
    cz.update({"a": rz, "b": rr, "n": wykl, "bez_decymacji": True})
    return cz


def plama(nazwa, x, y, z, r, ton, wydl=1.0, kat=0.0, wys=0.012, n=None, segm=12):
    """Płaska plama (dysk o promieniu r, wydłużony `wydl` razy — w poziomie, gdy |kat| ≥ 45°, inaczej w pionie) leżąca na licu w punkcie (x, y, z);
    n = normalna powierzchni (domyślnie oś lica)."""
    prof = [(0.0, -0.004), (r, -0.004), (r * 0.92, wys * 0.6), (r * 0.5, wys), (0.0, wys * 1.05)]
    if n is None:
        sk = (wydl, 1.0, 1.0) if abs(kat) >= 45 else (1.0, 1.0, wydl)     # wydłużenie w poziomie albo w pionie
        return obrot_t(nazwa, prof, ton, (x, y, z), segm=segm, skala=sk)
    return obrot_t(nazwa, prof, ton, (x, y, z), segm=segm, rot_dod=TT.rot_normalna(n), skala=(1.0, 1.0, wydl))


def ogniwo(nazwa, c, kier, plaskie, R1=0.034, R2=0.02, r=0.011, ton="lancuch"):
    """Ogniwo łańcuszka: owal wzdłuż `kier`, płaskie (w płaszczyźnie lica) albo na sztorc."""
    e1 = (kier[0], kier[1], 0.0)
    e2 = (-kier[1], kier[0], 0.0) if plaskie else (0.0, 0.0, 1.0)
    pk = TT.elipsa_pkt(c, e1, e2, R1, R2, 10)
    return rura(nazwa, pk, r, ton, konce=("otwarty", "otwarty"), segm=5)


def lancuszek(nazwa, p0, p1, n, z, ton="lancuch", R1=0.034):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    kier = (dx / L, dy / L)
    wyn = []
    for k in range(n):
        t = (k + 0.5) / n
        c = (p0[0] + dx * t, p0[1] + dy * t, z + (0.0 if k % 2 == 0 else 0.008))
        wyn.append(ogniwo("%s %d" % (nazwa, k), c, kier, k % 2 == 0, R1=R1, ton=ton))
    return wyn


# =========================================================================== 1. Pokrywka od Garnka (kuchenny)
@tarcza("pokrywka_garnka")
def pokrywka_garnka():
    """Pokrywka: płytka owalna kopuła (profil obrotowy rozciągnięty w pionie 1,18×) z podwiniętym jaśniejszym brzegiem,
    na środku drewniana gałka (szyjka i spłaszczona kulka). Tłuste plamy i wgniecenia jako płaskie plamy na kopule."""
    SY = 1.18
    prof = [(0.0, 0.0), (0.44, 0.0), (0.5, 0.012), (0.53, 0.035), (0.525, 0.06), (0.49, 0.07), (0.46, 0.078),
            (0.4, 0.112), (0.3, 0.15), (0.16, 0.175), (0.0, 0.182)]
    tony = [{"ton": "stal_c", "seg": [0, 1.5]}, {"ton": "stal_j", "seg": [2, 4.5]}, {"ton": "stal_c", "seg": [5, 5.5]}]
    cz = [obrot_t("pokrywa", prof, "stal", segm=40, tony=tony, skala=(1.0, 1.0, SY))]
    h, dh = TT.wys_profilu(prof, 6)

    def na_kopule(nazwa, x, y, r, ton, wydl=1.0, kat=0.0):
        ru = math.hypot(x, y / SY)
        d = dh(ru)
        nx, ny = ((x / ru) * d, (y / SY / ru) * d / SY) if ru > 1e-6 else (0.0, 0.0)
        return plama(nazwa, x, y, h(ru) - 0.002, r, ton, wydl, kat, n=(-nx, -ny, 1.0))
    plamy = [(-0.3, 0.22, 0.035, 2.6), (0.3, 0.28, 0.03, 2.2), (0.36, -0.08, 0.028, 2.8), (-0.14, -0.4, 0.032, 2.4),
             (0.18, -0.34, 0.025, 2.0)]
    for k, (x, y, r, w) in enumerate(plamy):
        cz.append(na_kopule("zaciek %d" % k, x, y, r, "plama", w))
    gal = [(0.0, 0.0), (0.045, 0.0), (0.045, 0.035), (0.085, 0.05), (0.102, 0.085), (0.092, 0.118), (0.05, 0.132), (0.0, 0.135)]
    cz.append(obrot_t("gałka", gal, "drewno", (0.0, 0.0, 0.172), segm=18,
                      tony=[{"ton": "drewno_c", "seg": [0, 2.5]}, {"ton": "drewno_j", "seg": [5, 7]}]))
    cz += TT.mocowanie()
    paleta = {"stal": "B9BEC6", "stal_j": "DADEE3", "stal_c": "8C929B", "plama": "B3A17A", "drewno": "8A5A33",
              "drewno_c": "5E3B20", "drewno_j": "A87148", **PAS}
    return TT.opis_tarczy("pokrywka_garnka", paleta, cz, 3200)


# =========================================================================== 2. Wieko Beczki (podwórkowy)
@tarcza("wieko_beczki")
def wieko_beczki():
    """Wieko beczki: pięć pionowych desek przyciętych do owalu (każda deska to loft, którego szerokość w każdym wierszu
    to część owalu), ciemne dno w szczelinach, gruba żelazna obręcz z rdzawymi plamami, czerwona łata w białe kropki
    przybita czterema gwoździami i sznurek: zwój na obręczy u góry z prawej, krótki koniec na dole z lewej."""
    Rx, Ry = 0.46, 0.56
    N, szczel = 5, 0.012
    cz = [obrot_t("dno", [(0.0, 0.0), (Rx - 0.02, 0.0), (Rx - 0.02, 0.03), (0.0, 0.03)], "drewno_c", segm=32,
                  skala=(1.0, 1.0, Ry / Rx))]
    Rxi, Ryi = Rx - 0.015, Ry - 0.015
    for k in range(N):
        x0 = -Rxi + k * 2 * Rxi / N + szczel / 2
        x1 = -Rxi + (k + 1) * 2 * Rxi / N - szczel / 2
        pk, aa = [], []
        xm = min(abs(x0), abs(x1)) if (x0 < 0) == (x1 < 0) else 0.0
        ymax = Ryi * math.sqrt(max(0.0, 1 - (xm / Rxi) ** 2))
        for i in range(10):
            y = -ymax + 2 * ymax * i / 9.0
            X = Rxi * math.sqrt(max(0.0, 1 - (y / Ryi) ** 2))
            a0, a1 = max(x0, -X), min(x1, X)
            if a1 - a0 < 0.01:
                continue
            pk.append(P((a0 + a1) / 2, y, 0.05))
            aa.append(_r((a1 - a0) / 2))
        cz.append({"typ": "loft", "nazwa": "deska %d" % k, "punkty": pk, "a": aa, "b": 0.022, "n": 5.0, "segm": 8,
                   "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": "drewno" if k % 2 == 0 else "drewno_j",
                   "tony": [{"ton": "drewno_c", "ny": [-1.0, -0.6]}], "bez_decymacji": True})
    rdza = [{"ton": "zelazo_c", "ny": [-1.0, -0.5]}] + [{"ton": "zelazo", "t": [a, b]} for a, b in
                                                        ((0.04, 0.09), (0.21, 0.24), (0.37, 0.45), (0.58, 0.61), (0.79, 0.86))]
    cz.append(obrecz("obręcz", Rx, Ry, 0.06, 0.06, "rdza", rdza, n=40, segm=8, z=0.06))
    # łata w kropki (obrócona o -12°), cztery gwoździe
    kat = math.radians(-12.0)
    u, v = (math.cos(kat), math.sin(kat)), (-math.sin(kat), math.cos(kat))
    cx, cy, zl = -0.06, -0.2, 0.08
    cz.append({"typ": "loft", "nazwa": "łata", "punkty": [P(cx - u[0] * 0.105, cy - u[1] * 0.105, zl), P(cx + u[0] * 0.105, cy + u[1] * 0.105, zl)],
               "a": 0.1, "b": 0.008, "n": 6.0, "segm": 12, "szer": (v[0], v[1], 0), "konce": ["plaski", "plaski"],
               "ton": "latka", "bez_decymacji": True})
    for k, (a, b) in enumerate(((-0.06, 0.06), (0.0, 0.06), (0.06, 0.06), (-0.03, 0.0), (0.03, 0.0), (-0.06, -0.06),
                                (0.0, -0.06), (0.06, -0.06))):
        cz.append(plama("kropka %d" % k, cx + u[0] * a + v[0] * b, cy + u[1] * a + v[1] * b, zl + 0.008, 0.016, "kropka",
                        wys=0.006, segm=8))
    for k, (a, b) in enumerate(((-0.1, 0.095), (0.1, 0.095), (-0.1, -0.095), (0.1, -0.095))):
        cz.append(kula_t("gwóźdź %d" % k, (cx + u[0] * a + v[0] * b, cy + u[1] * a + v[1] * b, zl + 0.01), 0.014,
                         "gwozdz", skala=(1, 0.6, 1), segm=8, n=5, bez_decymacji=True))

    def lina(nazwa, pk, r=0.022, n_pasow=8, konce=("kopula", "kopula")):
        return rura(nazwa, pk, r, "lina", [{"ton": "lina_c", "t": [_r(i / float(n_pasow)), _r((i + 0.5) / float(n_pasow))]}
                                           for i in range(n_pasow)], wygladz=1, segm=5, konce=konce)
    # zwój na obręczy u góry z prawej (kąt 45°) i dwa krótkie końce na zewnątrz
    for kz, (kt, konce_) in enumerate(((45.0, ((0.05, 0.13), (0.15, 0.05))), (215.0, ((-0.04, -0.12),)))):
        th = math.radians(kt)
        ur = (math.cos(th), math.sin(th), 0.0)
        c0 = (Rx * ur[0], Ry * ur[1], 0.06)
        ut = (-ur[1], ur[0], 0.0)
        for j, dt in enumerate((-0.03, 0.03)):
            c = (c0[0] + ut[0] * dt, c0[1] + ut[1] * dt, 0.06)
            cz.append(lina("zwój %d.%d" % (kz, j), TT.elipsa_pkt(c, ur, (0, 0, 1), 0.085, 0.085, 9), 0.02, 4,
                           konce=("otwarty", "otwarty")))
        s0 = (c0[0] + ur[0] * 0.08, c0[1] + ur[1] * 0.08, 0.07)
        for j, (dx, dy) in enumerate(konce_):
            cz.append(lina("koniec %d.%d" % (kz, j), [s0, (s0[0] + dx * 0.5, s0[1] + dy * 0.5, 0.075), (s0[0] + dx, s0[1] + dy, 0.07)]))
    cz += TT.mocowanie()
    paleta = {"drewno": "9A6438", "drewno_j": "B07A48", "drewno_c": "4E3220", "zelazo": "6A5F5C", "zelazo_c": "4A3B36",
              "rdza": "8E4A2A", "latka": "D63A2E", "kropka": "F6F1E8", "gwozdz": "5A5A60", "lina": "D2AE6E", "lina_c": "9A7440",
              **PAS}
    return TT.opis_tarczy("wieko_beczki", paleta, cz, 3800)


# =========================================================================== 3. Dno Bańki na Mleko (mleczarz)
@tarcza("dno_banki")
def dno_banki():
    """Dno bańki: owalna biała płyta (profil obrotowy, 1,3× w pionie) z niebieskim brzegiem i wypukłym wewnętrznym
    pierścieniem, czarne łaty krowy jako płaskie plamy, zaciek mleka z kroplą u dołu pierścienia."""
    SY = 1.38
    prof = [(0.0, 0.0), (0.42, 0.0), (0.44, 0.03), (0.44, 0.07), (0.42, 0.09), (0.37, 0.1), (0.31, 0.104), (0.29, 0.128),
            (0.26, 0.135), (0.235, 0.118), (0.2, 0.106), (0.1, 0.1), (0.0, 0.1)]
    tony = [{"ton": "niebieski_c", "seg": [0, 0.5]}, {"ton": "niebieski", "seg": [1, 3.5]},
            {"ton": "pierscien", "seg": [6, 9.5]}]
    cz = [obrot_t("dno", prof, "bialy", segm=40, tony=tony, skala=(1.0, 1.0, SY))]
    laty = [(0.27, 0.36, 0.1, 1.5, 20), (-0.36, 0.14, 0.085, 1.9, 0), (-0.27, -0.34, 0.11, 1.3, -30), (0.3, -0.33, 0.08, 1.4, 40),
            (0.06, 0.5, 0.075, 1.6, 90), (-0.04, -0.52, 0.065, 1.8, 90), (0.33, 0.06, 0.07, 1.7, 0), (-0.13, 0.4, 0.05, 1.3, 50),
            (0.08, -0.12, 0.06, 1.5, -20), (-0.08, 0.16, 0.045, 1.3, 30)]
    for k, (x, y, r, w, a) in enumerate(laty):
        ru = math.hypot(x, y / SY)
        z = 0.1 if ru < 0.4 else 0.085
        cz.append(plama("łata %d" % k, x, y, z, r, "lata", w, a, wys=0.01))
    # zaciek mleka z dolnej prawej części pierścienia i kropla
    th = math.radians(-62.0)
    p0 = (0.262 * math.cos(th), 0.262 * math.sin(th) * SY, 0.13)
    cz.append(kula_t("mleko", p0, 0.045, "mleko", skala=(1.2, 0.5, 1.0), segm=10, n=6, bez_decymacji=True))
    zac = [p0, (p0[0] + 0.01, p0[1] - 0.06, 0.112), (p0[0] + 0.015, p0[1] - 0.12, 0.108)]
    cz.append(rura("zaciek", zac, 0.02, "mleko", wygladz=1, segm=6))
    cz.append(kula_t("kropla", (p0[0] + 0.015, p0[1] - 0.14, 0.11), 0.028, "mleko", skala=(1, 0.8, 1.25), segm=10, n=6,
                     bez_decymacji=True))
    cz += TT.mocowanie()
    paleta = {"bialy": "F2F1F4", "pierscien": "D6D4E8", "niebieski": "4A63B8", "niebieski_c": "2F4385", "lata": "2A2A2F",
              "mleko": "F6EFD8", **PAS}
    return TT.opis_tarczy("dno_banki", paleta, cz, 3200)


# =========================================================================== 4. Szalka Wagi (targowy)
@tarcza("szalka_wagi")
def szalka_wagi():
    """Szalka wagi: owalna mosiężna misa (profil obrotowy, 1,33× w pionie) z szerokim rantem, 12 nitów na rancie, cztery
    kolorowe kapsle po przekątnych, trzy łańcuszki leżące w misie (ogniwa na przemian płasko i na sztorc, u góry kółko)
    i dzwoneczek zawieszony na dwóch ogniwach przy prawym dolnym brzegu."""
    SY = 1.33
    prof = [(0.0, 0.0), (0.44, 0.0), (0.455, 0.05), (0.45, 0.085), (0.43, 0.1), (0.37, 0.1), (0.35, 0.082), (0.33, 0.04),
            (0.3, 0.032), (0.0, 0.032)]
    tony = [{"ton": "mosiadz_c", "seg": [0, 1.5]}, {"ton": "mosiadz_c", "seg": [5, 6.5]}, {"ton": "mosiadz_j", "seg": [7, 9]}]
    cz = [obrot_t("szalka", prof, "mosiadz", segm=44, tony=tony, skala=(1.0, 1.0, SY))]
    for k in range(12):
        a = math.radians(15 + 30 * k)
        cz.append(kula_t("nit %d" % k, (0.405 * math.cos(a), 0.405 * math.sin(a) * SY, 0.1), 0.016, "nit",
                         skala=(1, 0.7, 1), segm=8, n=5, bez_decymacji=True))
    kapsle = [(132, "kapsel_r"), (48, "kapsel_n"), (228, "kapsel_z"), (312, "kapsel_f")]
    for k, (kt, ton) in enumerate(kapsle):
        a = math.radians(kt)
        c = (0.4 * math.cos(a), 0.4 * math.sin(a) * SY, 0.098)
        cz.append(obrot_t("kapsel %d" % k, [(0.0, 0.0), (0.054, 0.0), (0.058, 0.01), (0.052, 0.02), (0.022, 0.023), (0.0, 0.024)],
                          ton, c, segm=14, tony=[{"ton": "kapsel_srodek", "seg": [4, 5]}]))
    zd = 0.045
    cz.append(TT.torus("kółko", (0.0, 0.36), 0.03, 0.01, 0.01, "lancuch", n=14, segm=5, z=zd))
    cz += lancuszek("łańcuszek góra", (0.0, 0.33), (0.0, 0.02), 5, zd)
    for k, x in enumerate((-0.17, 0.17)):
        cz.append(TT.torus("kółko %d" % k, (x, -0.03), 0.03, 0.01, 0.01, "lancuch", n=14, segm=5, z=zd))
        cz += lancuszek("łańcuszek %d" % k, (x, -0.06), (x, -0.36), 5, zd)
    # dzwoneczek: dwa ogniwa z rantu (kąt -52°) w dół, dzwon i serce
    a = math.radians(-52.0)
    r0 = (0.44 * math.cos(a), 0.44 * math.sin(a) * SY)
    cz += lancuszek("zawieszka", (r0[0], r0[1]), (r0[0] + 0.01, r0[1] - 0.11), 2, 0.07)
    dz = [(0.0, 0.0), (0.02, 0.0), (0.03, -0.015), (0.038, -0.05), (0.05, -0.09), (0.062, -0.105), (0.058, -0.112),
          (0.0, -0.106)]
    cz.append(obrot_t("dzwonek", dz, "dzwonek", (r0[0] + 0.01, r0[1] - 0.12, 0.07), segm=16, rot_dod=(0, 0, 0),
                      tony=[{"ton": "dzwonek_c", "seg": [5, 7]}]))
    cz.append(kula_t("serce", (r0[0] + 0.01, r0[1] - 0.235, 0.07), 0.018, "dzwonek_c", segm=8, n=5, bez_decymacji=True))
    cz += TT.mocowanie()
    paleta = {"mosiadz": "C9A13A", "mosiadz_c": "9C7A24", "mosiadz_j": "DCBC60", "nit": "9AA0A8", "lancuch": "8E949C",
              "kapsel_r": "C8325A", "kapsel_n": "3B7FD0", "kapsel_z": "3FA37A", "kapsel_f": "9A3FB5", "kapsel_srodek": "E8E2D2",
              "dzwonek": "D9A93A", "dzwonek_c": "A87A1E", **PAS}
    return TT.opis_tarczy("szalka_wagi", paleta, cz, 4200)


# =========================================================================== 5. Tarcza Giermka (giermek)
def _x_giermka(y, top=0.47, hx=0.43, prosto=0.05, dol=-0.62):
    if y >= prosto:
        return hx
    t = (prosto - y) / (prosto - dol)
    return hx * max(0.0, 1 - t ** 2) ** 0.6


@tarcza("giermka")
def tarcza_giermka():
    """Tarcza giermka (kształt latawca/heater): płyta jako loft wzdłuż pionu z szerokością z konturu (prosto do połowy,
    potem łukiem do szpica), pola na krzyż: niebieskie lewe górne i prawe dolne, srebrne pozostałe z drewnianym pasem
    przy brzegu; stalowy brzeg (rurka po konturze), 10 nitów, w środku stalowy guz z sześcioma nitami."""
    top, dol = 0.47, -0.62
    ys = [dol + 0.03 + (top - dol - 0.03) * i / 22.0 for i in range(23)]
    YC = TT.YC
    pola = [{"ton": "niebieski", "x": [-1, 0], "y": [YC, 2]}, {"ton": "niebieski", "x": [0, 1], "y": [-2, YC]},
            {"ton": "drewno", "x": [0.27, 1], "y": [YC, 2]}, {"ton": "drewno", "x": [-1, -0.27], "y": [-2, YC]},
            {"ton": "tyl", "ny": [-1.0, -0.7]}]
    cz = [{"typ": "loft", "nazwa": "płyta", "punkty": [P(0.0, y, 0.05) for y in ys],
           "a": [_r(max(0.02, _x_giermka(y) - 0.025)) for y in ys], "b": 0.032, "n": 6.0, "segm": 16, "szer": (1, 0, 0),
           "konce": ["plaski", "plaski"], "ton": "srebro", "tony": pola, "bez_decymacji": True}]
    # brzeg: kontur zamknięty (prawa krawędź w dół, szpic, lewa w górę, górna krawędź lekko wypukła)
    kon = [(_x_giermka(y), y) for y in reversed(ys[1:])] + [(0.0, dol)] + [(-_x_giermka(y), y) for y in ys[1:]]
    kon += [(x, top + 0.025 * (1 - (x / 0.43) ** 2)) for x in [-0.43 + 0.86 * i / 10.0 for i in range(1, 10)]]
    kon.append(kon[0])
    cz.append(BB.rurka("brzeg", [P(x, y, 0.05) for x, y in kon], 1.0, "stal", [{"ton": "stal_c", "ny": [-1.0, -0.4]}],
                       konce=("otwarty", "otwarty"), segm=8, szer=(0, 0, 1)))
    cz[-1].update({"a": 0.05, "b": 0.04, "n": 2.6, "bez_decymacji": True})
    for k, (x, y) in enumerate(((-0.35, 0.44), (0.35, 0.44), (-0.43, 0.2), (0.43, 0.2), (-0.43, -0.05), (0.43, -0.05),
                                (-0.32, -0.33), (0.32, -0.33), (-0.15, -0.54), (0.15, -0.54))):
        cz.append(kula_t("nit %d" % k, (x, y, 0.1), 0.02, "nit", skala=(1, 0.7, 1), segm=8, n=5, bez_decymacji=True))
    guz = [(0.0, 0.07), (0.17, 0.07), (0.185, 0.09), (0.17, 0.105), (0.125, 0.11), (0.115, 0.14), (0.09, 0.175),
           (0.05, 0.195), (0.0, 0.2)]
    cz.append(obrot_t("guz", guz, "stal_j", (0.0, -0.03, 0.0), segm=24, tony=[{"ton": "stal_c", "seg": [0, 3.5]}]))
    for k in range(6):
        a = math.radians(30 + 60 * k)
        cz.append(kula_t("nit guza %d" % k, (0.148 * math.cos(a), -0.03 + 0.148 * math.sin(a), 0.11), 0.014, "nit",
                         skala=(1, 0.7, 1), segm=8, n=5, bez_decymacji=True))
    cz += TT.mocowanie()
    paleta = {"srebro": "B6BCC6", "niebieski": "2F6FC4", "drewno": "9A6A3E", "tyl": "6E5038", "stal": "C3C9D2",
              "stal_c": "7E8792", "stal_j": "E3E8EE", "nit": "D5DAE0", **PAS}
    return TT.opis_tarczy("giermka", paleta, cz, 3400)


# =========================================================================== rejestracja w module tarcz
def zarejestruj():
    TT.IKONY.update(IKONY)
    TT.NAZWY_PL.update(NAZWY_PL)
    TT.ZESTAWY.update(ZESTAWY)
    TT.ODCHYLKI.update(ODCHYLKI)
    for s in IKONY:
        TT.MIECZE[s] = None
        TT.POCHYLENIE[TT.idt(s)] = TT.POCHYLENIE_DOM


zarejestruj()


def main(argv):
    argv = list(argv)
    if "--tylko" not in argv:
        argv += ["--tylko", ",".join(IKONY)]
    if argv and argv[0] == "zbiorcza":
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        wspolna = os.path.join(TT.WYNIK, "tarcze_plansza.jpg")      # plansza tarcz Bagna i Dżungli zostaje nietknięta
        stara = open(wspolna, "rb").read() if os.path.isfile(wspolna) else None
        cel = TT.zbiorcza(list(IKONY))
        las = os.path.join(TT.WYNIK, "tarcze_las_plansza.jpg")
        os.replace(cel, las)
        if stara is not None:
            with open(wspolna, "wb") as f:
                f.write(stara)
        print(os.path.relpath(las, REPO))
        TT.wdrozenie(list(IKONY))
        return 0
    return TT.main(argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
