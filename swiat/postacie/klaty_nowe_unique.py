# -*- coding: utf-8 -*-
"""KLATY NOWE — UNIQUE (3 sztuki): klaty zbroi od nowa metodą z klaty_nowe.py (D-251, 13.12.2026).
Status: propozycja — ostatnia partia serii po legendach (Karol 13.12: „leć dalej”).

Zestawy (stare klaty: zbroje_gladkie_unique.py — plik Pawła, tylko czytany; ikony: unique_3_sety.jpg). Unique to
najwyższa rzadkość, więc te klaty są najbogatsze w serii: więcej warstw, detal z ikony, części świecące `Swiec_*`
i części ruchome Pawła (skrzydła Smoka) bez zmian; interfejs efektów jak u Pawła (swiat/efekty_broni/README.md,
słowo `pryzmat` = tęczowa obwódka Unique, D-195):
  unique_smok      Zbroja Smoczego Rycerza Burzy (Wojownik) — kirys z płyt łuski rozdzielonych świecącymi
                   pęknięciami (komórki jak w ikonie, nie mur drobnych bloków), tarcza z grzbietem na środku, fartuch
                   z dwóch lam ze złotym rąbkiem w szpic, wałek kołnierza; naramienniki — łby smoka pyskiem na
                   zewnątrz (świecące oczy, łuki brwiowe, kolce, złota szczęka); skrzydła Pawła (ruch) zostają
  unique_ninja     Strój Ninja Księżycowego Cienia (Zwiadowca) — granatowe gi na zakładkę ze srebrnymi klapami,
                   grafitowe obi ze świecącym sierpem (dwa srebrne łuki pod spodem), poły po bokach i z tyłu (z przodu
                   końce szarfy i shuriken z pasa Pawła) z trzema srebrnymi płytkami kusazuri, sode — srebrne płyty
                   z zawiniętym brzegiem na zewnątrz ramienia (wierzch barku zajmuje kołnierz kaptura Pawła)
  unique_arcykot   Szata Kosmicznego Arcykota (Mag) — fioletowa szata w mgławice (naszywki-płaty o falistym obrysie),
                   świecący gwiazdozbiór siedzącego kota z ikony i mniejsze gwiazdozbiory, gwiazdki czteroramienne,
                   złote wyłogi w serek, kaptur-kołnierz za głową ze złotym rantem, poły do kolan ze złotym rąbkiem
                   (osobny pas), rękawy-dzwony ze złotym mankietem i gwiazdozbiorem

Wspólne: tułów jak w pilocie (KN.T_FL — kirys, KN.T_KA — szata), pas Pawła y 0,665–0,875, dół klaty z przodu
≥ 0,935, głowa kota zasłania wszystko nad y 1,85, ramię od x ≈ 0,56. Odwzorowanie ikony Smoka: y ≈ 1,83 − 1,75·(v − 0,39)
(v 0 = góra wycinka), x ≈ 2,64·(u − 0,52); strona +X kota (s > 0) to PRAWA strona rysunku.

Pułapki (13.12): hełm Smoka ma dolną szczękę tuż pod pyszczkiem kota (y ≈ 1,88–2,08, x ±1,03, z 0…1,5) i tylną
skorupę od y 2,0 do x ±1,19 — wałek kołnierza z przodu kończy się na y ≤ 1,83, naramiennik niski (szczyt ≤ 1,92),
kolce łba smoka dopiero od x ≥ 1,28 i odchylone na zewnątrz; kryształ pasa Pawła unosi się przed pasem (z 0,87–1,01,
y do 0,995) — fartuch z przodu nie schodzi niżej niż 0,935 i nie odstaje. Płyty pancerza z komórek (`komorki`):
ziarna podawaj w (s, y), nie w x (x 0,57 to dopiero s ≈ 0,25 — wychodziły wąskie paski); pęknięcia jako wałki
z płaskimi końcami (kopuły na 37 odcinkach to +900 trójkątów). Kołnierz kaptura Ninja (SZ.kaptur): kopuła dołu
schodzi do y ≈ 1,63 nad barkiem (x 0,9), 1,72 przy x 1,1, kończy się przy x ≈ 1,18 — sode tylko z boku ramienia,
góra ≤ 1,66. Wzór na szacie (mgławice): spłaszczone kule wbite w wypukłe sukno pękały na drobne odłamki, a tony płata
strzępi Decimate — działa cienki płat-naszywka po tej samej powierzchni (`mglawica`), wysokość z grubości sukna.
Jasny ton „na barkach” po y (nie wierszem płata) Decimate też poszarpał — zostawiony jednolity granat. Para „x”
(rękawy) to TA SAMA siatka na prawej kości, bez odbicia — ozdoba z zewnętrznej strony lewego rękawa wypada po
wewnętrznej stronie prawego (w szacie, 0,3); ozdoby rękawa tylko z przodu albo z tyłu. Para „y180” (naramienniki)
odwraca też z: kolec pochylony do tyłu na lewym jest pochylony do przodu na prawym. Rękaw Arcykota kończy się na
y 1,125, bo niżej w mankiecie siedziała gwiazda rękawicy Pawła; drobne gwiazdy szaty z dala od boków (rękawy) i poza
pasem Pawła (0,665–0,875).

    python -B swiat/postacie/klaty_nowe.py buduj unique_smok      # potem: klata / kontrola / plansza
    python -B swiat/postacie/klaty_nowe_unique.py zbiorcza         # plansza zbiorcza trzech Unique
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

import numpy as np  # noqa: E402

from swiat.postacie import klaty_nowe as KN  # noqa: E402
from swiat.postacie import klaty_nowe_bagno as KB  # noqa: E402  (pomocniki serii; pliki tylko czytane)
from swiat.postacie import klaty_nowe_dzungla_mag as KM  # noqa: E402
from swiat.postacie import klaty_nowe_las as KL  # noqa: E402
from swiat.postacie import klaty_nowe_las_wojownik as LW  # noqa: E402
from swiat.postacie import klaty_nowe_legendy as KLG  # noqa: E402
from swiat.postacie import zbroje_gladkie as ZG  # noqa: E402
from swiat.postacie import zbroje_gladkie_szablony as SZ  # noqa: E402

Tors, plat, lustro_siatki, prostokat, elipsa_sy = KN.Tors, KN.plat, KN.lustro_siatki, KN.prostokat, KN.elipsa_sy
walec_obly, sciezka = KN.walec_obly, KN.sciezka
loft, kula, stozek, lustro, klejnot = KN.loft, KN.kula, KN.stozek, KN.lustro, KN.klejnot
_uklad, K_S = KN._uklad, KN.K_S
T = KN.T_FL
nit, naramiennik_niski = KLG.nit, KLG.naramiennik_niski


def _zu():
    """Zestawy Unique Pawła (leniwie, jak w pilocie)."""
    return __import__("swiat.postacie.zbroje_gladkie_unique", fromlist=["PALETA"])


# =========================================================================== wspólne: płyty z komórek (pęknięcia)
def _tnij(poly, n, d):
    """Sutherland–Hodgman: część wielokąta (punkty w metryce (s·K_S, y)) po stronie p·n ≤ d."""
    out = []
    k = len(poly)
    for i in range(k):
        a, b = poly[i], poly[(i + 1) % k]
        fa, fb = float(a @ n - d), float(b @ n - d)
        if fa <= 0.0:
            out.append(a)
        if fa * fb < 0.0:
            out.append(a + (b - a) * (fa / (fa - fb)))
    return out


def komorki(obszar, ziarna, szczelina):
    """Płyty pękniętego pancerza: obszar (wielokąt (s, y) przeciwnie do zegara) dzielony na komórki najbliższych
    ziaren (s, y) — każda komórka zwężona o pół szczeliny od każdej granicy z sąsiadem. Zwraca (płyty, pęknięcia):
    płyty — wielokąty (s, y) w kolejności ziaren (None, gdy komórka znikła); pęknięcia — odcinki ((s, y), (s, y)) na granicach komórek (środki szczelin)."""
    M = lambda p: np.array([p[0] * K_S, p[1]], float)
    R = [M(p) for p in obszar]
    Z = [M(p) for p in ziarna]
    plyty, pek = [], []
    for i, zi in enumerate(Z):
        pelna, wezsza = list(R), list(R)
        for j, zj in enumerate(Z):
            if j == i:
                continue
            n = (zj - zi) / np.linalg.norm(zj - zi)
            d = float(((zi + zj) / 2.0) @ n)
            pelna = _tnij(pelna, n, d)
            wezsza = _tnij(wezsza, n, d - szczelina / 2.0)
        plyty.append([(float(p[0]) / K_S, float(p[1])) for p in wezsza] if len(wezsza) >= 3 else None)
        for j, zj in enumerate(Z):                                  # pęknięcia: krawędzie komórki na dwusiecznej
            if j <= i:
                continue
            n = (zj - zi) / np.linalg.norm(zj - zi)
            d = float(((zi + zj) / 2.0) @ n)
            k = len(pelna)
            for a in range(k):
                p, q = pelna[a], pelna[(a + 1) % k]
                if abs(float(p @ n) - d) < 1e-6 and abs(float(q @ n) - d) < 1e-6 and np.linalg.norm(p - q) > 0.02:
                    pek.append(((float(p[0]) / K_S, float(p[1])), (float(q[0]) / K_S, float(q[1]))))
    return plyty, pek


def brzegi_wielokata(poly, gest=0.05):
    """Wielokąt (s, y) przeciwnie do zegara → cztery brzegi płata (dol, gora, lewa, prawa) dla KN.plat: zagęszczony
    obwód, narożniki w punktach najbliższych kierunkom 225°, 315°, 45°, 135° od środka."""
    P = []
    k = len(poly)
    for i in range(k):
        a, b = np.array(poly[i], float), np.array(poly[(i + 1) % k], float)
        dl = math.hypot((b[0] - a[0]) * K_S, b[1] - a[1])
        m = max(1, int(math.ceil(dl / gest)))
        for t in range(m):
            P.append(a + (b - a) * t / m)
    P = np.array(P)
    Mx, My = P[:, 0] * K_S, P[:, 1]
    cx, cy = Mx.mean(), My.mean()
    kat = np.degrees(np.arctan2(My - cy, Mx - cx)) % 360.0
    n = len(P)
    nar = []
    for cel in (225.0, 315.0, 45.0, 135.0):
        r = np.abs(((kat - cel) + 180.0) % 360.0 - 180.0)
        nar.append(int(np.argmin(r)))
    for q in range(1, 4):                       # narożniki kolejno po obwodzie i różne
        while (nar[q] - nar[0]) % n <= (nar[q - 1] - nar[0]) % n:
            nar[q] = (nar[q] + 1) % n

    def lan(i0, i1):
        out, i = [], i0
        while True:
            out.append((round(float(P[i][0]), 5), round(float(P[i][1]), 5)))
            if i == i1:
                return out
            i = (i + 1) % n
    dol = lan(nar[0], nar[1])
    prawa = lan(nar[1], nar[2])
    gora = lan(nar[2], nar[3])[::-1]
    lewa = lan(nar[3], nar[0])[::-1]
    return dol, gora, lewa, prawa


def obszar_przodu(y0, szyja, yg=1.825):
    """Przód tułowia (s −0,5…0,5) od y0 do barków: pachy wycięte, dekolt `szyja` (para (s, y) od środka)."""
    pr = [(0.5, y0), (0.5, 1.2)] + elipsa_sy((0.5, LW.PACHA_Y + 0.18), 0.165, 0.18, 270, 180, 7)[1:] + [
        (LW.S_BARK, yg - 0.085), (0.28, yg - 0.035), (0.2, yg - 0.005)]
    sz = [(s, y) for s, y in reversed(szyja)]
    lewa = [(-s, y) for s, y in reversed(pr)]
    return [(-0.5, y0)] + pr + sz + [(-s, y) for s, y in szyja[1:]] + lewa[:-1]


def obszar_plecow(y0, yg=1.8):
    """Plecy (s 0,5…1,5) od y0 do karku: pachy wycięte, kark nisko (głowa odchyla się w tył)."""
    pr = [(1.5, y0), (1.5, 1.2)] + elipsa_sy((1.5, LW.PACHA_Y + 0.18), 0.165, 0.18, 270, 180, 7)[1:] + [
        (2 - LW.S_PLECY, yg)]
    gora = [(1.15, yg - 0.035), (1.0, yg - 0.05), (0.85, yg - 0.035)]
    lw = [(LW.S_PLECY, yg)] + elipsa_sy((0.5, LW.PACHA_Y + 0.18), 0.165, 0.18, 360, 270, 7)[:-1] + [(0.5, 1.2)]
    return [(0.5, y0)] + pr + gora + lw


def poduszka(U, V, wyk=0.45):
    """0 na brzegu płata, 1 w środku — zaokrąglona faza płyty."""
    return (np.sin(np.pi * np.clip(U, 0, 1)) * np.sin(np.pi * np.clip(V, 0, 1))) ** wyk


# =========================================================================== SMOCZY RYCERZ BURZY — Zbroja (Wojownik)
# Ikona (unique_3_sety.jpg, pole 305,8–580,292): łupkowoniebieski kirys z wielokątnych płyt łuski rozdzielonych
# świecącymi błękitnymi pęknięciami (pień od wycięcia kołnierza w dół, odnogi na boki — jak sieć piorunów, wokół
# jasnoniebieska poświata); w środku na dole tarcza z grzbietem (lewa połowa ciemniejsza); wysoki kołnierz z wycięciem
# w serek, ciemny w środku; u dołu fartuch z dwóch lam, dolna ze złotym rąbkiem w szpic, na lewej lamie błękitny pasek
# światła. Naramienniki: łby smoka pyskiem na zewnątrz, świecące oczy pod łukami brwi, kolce w górę, łuska w kropki,
# złoty pas pod szczęką. Odwzorowanie: tunika w głębokim błękicie (dno szczelin) pod płytami-płatami z poduszką
# (jasna góra, ciemny dół, rant w odbiciu poświaty), pęknięcia = granice komórek (Swiec_Pekniecia: wałki w szczelinach
# i cienkie odnogi na płytach); tarcza z grzbietem w bryle; łby smoka z brył (kopuła niskiego naramiennika + pysk,
# szczęka, brwi, kolce, nozdrza; oczy Swiec_OczyNaramiennika); skrzydła Pawła (ruch) bez zmian.
PF_SM = {"lb": "5E9BD0", "pg": "1E5A8C"}
SM_G = 0.04                       # grubość tuniki (dno szczelin)
SM_GR = 0.08                      # grubość płyty w środku
SM_SZCZ = 0.09                    # szerokość szczeliny (metryka s·K_S, y)
SM_Y0 = 1.13                      # dół pola płyt (nad fartuchem)
SM_SZYJA = ((0.0, 1.64), (0.07, 1.7), (0.13, 1.77), (0.18, 1.825))
# ziarna płyt (s, y) — w metryce (s·K_S, y) komórki mają ok. 0,45–0,6 studa: przód — piersi, środek, boki przy pachach,
# tarcza (romb w środku, ostrzem w dół między dwiema dolnymi płytami), boki dołu, dół; plecy — łopatki, romb
# kręgosłupa, boki, dół
SM_ZIARNA_P = ((-0.17, 1.71), (0.19, 1.71), (-0.11, 1.5), (0.14, 1.52), (-0.34, 1.47), (0.37, 1.46), (0.02, 1.33),
               (-0.3, 1.24), (0.33, 1.25), (-0.1, 1.15), (0.15, 1.15))
SM_TARCZA = 6                     # numer ziarna tarczy
SM_ZIARNA_T = ((0.83, 1.64), (1.17, 1.64), (1.0, 1.43), (0.68, 1.38), (1.32, 1.4), (0.85, 1.2), (1.15, 1.21))


def _sm_plyta(S, poly, h, tarcza=False):
    """Płyta łuski: poduszka (najgrubsza w środku), jasna góra, ciemny dół, rant w błękitnej poświacie; tarcza wyższa,
    z grzbietem pionowym (lewa połowa ciemniejsza)."""
    dol, gora, lewa, prawa = brzegi_wielokata(poly)

    def grub(S_, Y_, U_, V_):
        g = SM_GR * (0.42 + 0.58 * poduszka(U_, V_))
        if tarcza:
            g = g * 1.15 + 0.04 * (1.0 - np.abs(2.0 * np.clip(U_, 0, 1) - 1.0)) * poduszka(U_, V_, 0.3)
        return g

    def tn(s, y, u, v, r):
        if r == "wew":
            return "c"
        if r == "rant":
            return "lb"
        if tarcza:
            return ("l" if u < 0.5 else "lj") if v > 0.14 else "ld"
        return "lj" if v > 0.7 else ("ld" if v < 0.16 else "l")
    return plat(S, T, dol, gora, lewa, prawa, h, grub, tn, nu=7 if tarcza else 6, nv=8 if tarcza else 6, subsurf=1,
                brzeg=0.1)


def _sm_pekniecie(SP, a, b, h, r):
    """Świecący wałek pęknięcia w szczelinie: odcinek (s, y) → (s, y), lekko załamany w środku (piorun), końce płaskie
    i wydłużone o promień (w węzłach sieci wałki zachodzą na siebie — bez kopuł, mniej trójkątów)."""
    dx, dy = (b[0] - a[0]) * K_S, b[1] - a[1]
    dl = math.hypot(dx, dy)
    ex, ey = dx / dl * r * 1.1, dy / dl * r * 1.1
    a = (a[0] - ex / K_S, a[1] - ey)
    b = (b[0] + ex / K_S, b[1] + ey)
    m = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
    if dl > 0.16:
        zz = 0.012 * (1 if (int(m[1] * 97) % 2) else -1)
        m = (m[0] - dy / dl * zz / K_S, m[1] + dx / dl * zz)
    return sciezka(SP, T, [a, m, b], h, r, "n", segm=4, ile=3, plaska=0.75, konce=("plaski", "plaski"))


def smok_klata():
    ZU = _zu()
    S, SP, SN, SNO = "Klata", "Swiec_Pekniecia", "Naramiennik", "Swiec_OczyNaramiennika"
    g = SM_G
    ton_t = lambda s, y, u, v, r: "c" if r != "zew" else "pg"
    cz = [KB.spod_nizki(S, "c", "c")]
    cz.append(LW.tunika_przod(S, g, ton_t, szyja=SM_SZYJA, nu=8, nv=6))
    cz.append(LW.tunika_tyl(S, g, ton_t, nu=9, nv=6))
    # 1) płyty łuski z komórek: przód (tarcza w środku) i plecy; pęknięcia na granicach komórek
    zp, zt = SM_ZIARNA_P, SM_ZIARNA_T
    pl_p, pk_p = komorki(obszar_przodu(SM_Y0, SM_SZYJA), zp, SM_SZCZ)
    pl_t, pk_t = komorki(obszar_plecow(SM_Y0), zt, SM_SZCZ)
    hp = g - 0.006
    for i, poly in enumerate(pl_p):
        if poly:
            cz.append(_sm_plyta(S, poly, hp, tarcza=(i == SM_TARCZA)))
    cz += [_sm_plyta(S, poly, hp) for poly in pl_t if poly]
    hs = g + 0.006
    for a, b in pk_p + pk_t:
        srodek = abs(KB.kat_s((a[0] + b[0]) / 2.0)) < 0.22
        cz.append(_sm_pekniecie(SP, a, b, hs, 0.034 if srodek else 0.027))
    # odnogi pęknięć na płytach (cienkie błyski piorunów wchodzące w płytę od szczeliny)
    hod = hp + SM_GR * 0.72
    for pts in (((-0.07, 1.47), (-0.12, 1.43), (-0.11, 1.38)), ((0.2, 1.37), (0.25, 1.33), (0.24, 1.28)),
                ((-0.3, 1.33), (-0.27, 1.29)), ((0.12, 1.6), (0.17, 1.57), (0.16, 1.52)),
                ((0.86, 1.46), (0.82, 1.42)), ((1.16, 1.36), (1.2, 1.32), (1.19, 1.27))):
        cz.append(sciezka(SP, T, list(pts), hod, 0.014, "n", segm=4, ile=len(pts), plaska=0.7))
    # 2) fartuch z dwóch lam: górna zachodzi na dolną; dolna ze złotym rąbkiem w szpic (przód), plecy prosto
    def tl(s, y, u, v, r):
        if r != "zew":
            return "ld"
        return "lj" if v > 0.72 else ("ld" if v < 0.2 else "l")
    d_dol = [(-0.5, 0.975), (-0.3, 0.965), (-0.1, 0.95), (0.03, 0.935), (0.15, 0.95), (0.32, 0.965), (0.5, 0.975)]
    cz.append(plat(S, T, d_dol, [(-0.5, 1.06), (0.0, 1.06), (0.5, 1.06)], [(-0.5, 0.975), (-0.5, 1.06)],
                   [(0.5, 0.975), (0.5, 1.06)], g - 0.004, 0.045, tl, nu=17, nv=4, subsurf=1, brzeg=0.1))
    cz.append(plat(S, T, [(-0.5, 1.035), (0.0, 1.035), (0.5, 1.035)], [(-0.5, 1.14), (0.0, 1.14), (0.5, 1.14)],
                   [(-0.5, 1.035), (-0.5, 1.14)], [(0.5, 1.035), (0.5, 1.14)], g + 0.012, 0.045, tl, nu=15, nv=4,
                   subsurf=1, brzeg=0.1))
    d_t = [(0.5, 0.975), (0.7, 0.955), (1.0, 0.945), (1.3, 0.955), (1.5, 0.975)]
    cz.append(plat(S, T, d_t, [(0.5, 1.06), (1.0, 1.06), (1.5, 1.06)], [(0.5, 0.975), (0.5, 1.06)],
                   [(1.5, 0.975), (1.5, 1.06)], g - 0.004, 0.045, tl, nu=14, nv=4, subsurf=1, brzeg=0.1))
    cz.append(plat(S, T, *prostokat(0.5, 1.5, 1.035, 1.14, 14), g + 0.012, 0.045, tl, nu=14, nv=4, subsurf=1,
                   brzeg=0.1))
    tz = [{"ny": [0.35, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.4], "ton": "zd"}]
    cz.append(sciezka(S, T, [(s_, y_ + 0.012) for s_, y_ in d_dol], g + 0.036, 0.026, "z", segm=6, ile=16,
                      stala=False, tony=tz))
    cz.append(sciezka(S, T, [(s_, y_ + 0.012) for s_, y_ in d_t], g + 0.036, 0.026, "z", segm=6, ile=14, stala=False,
                      tony=tz))
    for s_ in (-0.24, 0.27, 0.78, 1.22):                       # szczeliny między segmentami lam (ciemne wałki)
        cz.append(sciezka(S, T, [(s_, 0.975), (s_, 1.13)], g + 0.05, 0.012, "c", segm=4, ile=4))
    cz.append(sciezka(SP, T, [(-0.13, 0.985), (-0.125, 1.05)], g + 0.05, 0.016, "n", segm=4, ile=4, plaska=0.7))
    # 3) wałek kołnierza (stojący kołnierz w skrócie: łupek z jasnym wierzchem, w wycięciu ciemno)
    tk = [{"ny": [0.4, 1.0], "ton": "lj"}, {"ny": [-1.0, -0.3], "ton": "ld"}]
    wk = sciezka(S, T, [(0.0, 1.655), (0.06, 1.705), (0.12, 1.77), (0.17, 1.82), (0.24, 1.83), (0.31, 1.805)],
                 g + 0.035, 0.05, "l", segm=8, ile=12, stala=False, tony=tk)
    cz += [wk, lustro(wk)]
    cz.append(sciezka(S, T, [(0.68, 1.79), (0.85, 1.765), (1.0, 1.755), (1.15, 1.765), (1.32, 1.79)], g + 0.02, 0.05,
                      "l", segm=8, ile=10, stala=False, tony=tk))
    # 4) naramienniki: łby smoka pyskiem na zewnątrz (siatka lewa, prawa = obrót „y180” — wszystko symetryczne w z)
    cz += naramiennik_niski(SN, "l", "lj", rant="z", spod="c", obniz=0.03)
    tl_ = [{"ny": [0.45, 1.0], "ton": "lj"}, {"ny": [-1.0, -0.45], "ton": "ld"}]
    cz.append(loft(SN, [(1.2, 1.73, 0), (1.4, 1.715, 0), (1.58, 1.685, 0), (1.74, 1.655, 0)],
                   [0.31, 0.27, 0.21, 0.14], [0.17, 0.15, 0.12, 0.085], "l", n=2.6, segm=16, szer=(0, 0, 1),
                   kopula=0.7, ile=8, tony=tl_))                                                    # pysk
    cz.append(loft(SN, [(1.16, 1.575, 0), (1.38, 1.565, 0), (1.58, 1.555, 0), (1.7, 1.55, 0)],
                   [0.28, 0.24, 0.17, 0.1], [0.055, 0.055, 0.05, 0.04], "z", n=2.4, segm=12, szer=(0, 0, 1),
                   kopula=0.7, ile=6, tony=[{"ny": [0.3, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.4], "ton": "zd"}]))
    for zn in (1, -1):
        cz.append(kula(SN, (1.77, 1.71, 0.06 * zn), 0.03, "c", segm=6, n=4, bez_decymacji=True))       # nozdrza
        cz.append(kula(SNO, (1.33, 1.8, 0.27 * zn), 0.1, "n", skala=(1.5, 0.62, 0.62), rot=(0, 0, -12),
                       segm=10, n=5))                                                               # oczy
        cz.append(loft(SN, [(1.13, 1.9, 0.2 * zn), (1.3, 1.885, 0.26 * zn), (1.47, 1.81, 0.21 * zn)],
                       [0.055, 0.06, 0.04], [0.04, 0.045, 0.03], "lj", segm=6, szer=(0, 1, 0), kopula=0.8,
                       ile=6))                                                                      # łuk brwiowy
        for x in (1.45, 1.62):
            cz.append(stozek(SN, (x, 1.59, 0.11 * zn), (x + 0.02, 1.5, 0.12 * zn), 0.027, "k", segm=6,
                             bez_decymacji=True))                                                   # kły
    kol = [{"t": [0.0, 0.25], "ton": "ld"}, {"t": [0.72, 1.0], "ton": "kd"}]
    for p0, p1, r in (((1.28, 1.87, 0.0), (1.42, 2.12, -0.07), 0.075), ((1.44, 1.82, 0.0), (1.62, 2.03, -0.06), 0.062),
                      ((1.58, 1.76, 0.0), (1.76, 1.9, -0.04), 0.048)):
        cz.append(stozek(SN, p0, p1, r, "l", segm=8, tony=kol, bez_decymacji=True))                  # kolce
    for zn in (1, -1):                                                                              # łuska w kropki
        for x, y, z in ((1.02, 1.86, 0.16), (1.18, 1.82, 0.3), (0.9, 1.84, 0.3)):
            cz.append(kula(SN, (x, y, z * zn), 0.03, "lj", skala=(1.0, 0.55, 1.0), segm=6, n=3, bez_decymacji=True))
    # 5) skrzydła Pawła (części ruchome kirysu) — bez zmian
    skrz_siatki, skrz_opis = {}, {}
    if ZU.SKRZYDLA:
        lewe, zyly = ZU._skrzydlo("Skrzydlo_L", "Swiec_Zyly_L")
        cz += lewe + zyly + ZU._odbij(lewe, "Skrzydlo_P") + ZU._odbij(zyly, "Swiec_Zyly_P")
        for lit, zn in (("L", 1.0), ("P", -1.0)):
            r = ZG.ruch((ZU.SKRZ_ZAWIAS[0] * zn, ZU.SKRZ_ZAWIAS[1], ZU.SKRZ_ZAWIAS[2]),
                        (ZU.SKRZ_OS[0], ZU.SKRZ_OS[1] * zn, ZU.SKRZ_OS[2] * zn), kat=ZU.SKRZ_RUCH["kat"],
                        okres=ZU.SKRZ_RUCH["okres"], bieg_kat=ZU.SKRZ_RUCH["bieg_kat"],
                        bieg_okres=ZU.SKRZ_RUCH["bieg_okres"], odchyl=ZU.SKRZ_RUCH["odchyl"])
            skrz_siatki["Skrzydlo_" + lit] = {"kosc": "UpperTorso", "budzet": 900, "ruch": r}
            skrz_siatki["Swiec_Zyly_" + lit] = {"kosc": "UpperTorso", "budzet": 160, "neon": ZU.NEON, "ruch": dict(r)}
            skrz_opis["Skrzydlo_" + lit] = {"ruch": "skrzydło macha zależnie od ruchu kota: stoi ±6° co 2,2 s, "
                                                     "biegnie ±13° co 0,55 s, uniesione o 8°"}
            skrz_opis["Swiec_Zyly_" + lit] = {"neon": ZU.NEON, "puls": 0.9, "migotanie": True,
                                              "ruch": "żyły idą ze skrzydłem"}
    # zaczepy efektów: iskry z tarczy, łuki elektryczne między końcami pęknięć (przód i plecy)
    st = zp[SM_TARCZA]
    p_isk = T.p(st[0], st[1], hp + SM_GR + 0.08)
    luk = [T.p(0.3, 1.6, hs + 0.03), T.p(-0.42, 1.3, hs + 0.03), T.p(0.72, 1.62, hs + 0.03), T.p(1.36, 1.45, hs + 0.03)]
    efekty = ZU._efekty("unique_smok_klata", "Zbroja Smoczego Rycerza Burzy", {
        "Efekt_Iskry": {"pos": list(p_isk), "opis": "tarcza na środku kirysu: iskry z pęknięć"},
        "Efekt_Luk0": {"pos": list(luk[0]), "opis": "łuk 1: lewa pierś, koniec pęknięcia"},
        "Efekt_Luk1": {"pos": list(luk[1]), "opis": "łuk 1: prawy bok"},
        "Efekt_Luk2": {"pos": list(luk[2]), "opis": "łuk 2 (plecy): lewa łopatka"},
        "Efekt_Luk3": {"pos": list(luk[3]), "opis": "łuk 2 (plecy): prawy bok"}},
        dict({SP: {"neon": ZU.NEON, "puls": 0.9, "migotanie": True}, SNO: {"neon": ZU.NEON, "puls": 0.8}},
             **skrz_opis),
        "aura,luki,puls,krytyk,pryzmat")
    paleta = dict(ZU.PALETA, **PF_SM)
    return SZ.przedmiot("unique_smok_klata", "klata", "Zbroja Smoczego Rycerza Burzy", "Storm Dragon Plate", paleta,
                        ZU._ikona(305, 580),
                        dict({S: {"kosc": "UpperTorso", "budzet": 4600},
                              SP: {"kosc": "UpperTorso", "budzet": 2000, "neon": ZU.NEON},
                              SN: {"kosc": "LeftUpperArm", "budzet": 1500, "para": "y180"},
                              SNO: {"kosc": "LeftUpperArm", "budzet": 120, "neon": ZU.NEON, "para": "y180"}},
                             **skrz_siatki),
                        cz, zakrywa=["UpperTorso"], efekty=efekty, okrywa=SZ.NARAMIENNIK_OKRYWA,
                        przechodzi=SZ.RAMIE_PRZECHODZI, ujecia=[{"nazwa": "czesc", "kamera": (0.45, 0.25, 1.0)}])


KN.KLATY["unique_smok"] = smok_klata


# =========================================================================== NINJA KSIĘŻYCOWEGO CIENIA — Strój (Zwiadowca)
# Ikona (unique_3_sety.jpg, pole 300,305–560,590): granatowe gi bez rękawów na zakładkę — lewa poła (strona +X kota,
# prawa rysunku) zachodzi skośnie od barku do środka pasa, wzdłuż niej szeroka srebrna klapa, pod nią wąska klapa
# spodniej poły; grafitowa szarfa obi z jasnym górnym zawinięciem i srebrnym sierpem księżyca na prawo od środka;
# srebrne naramienniki z zawiniętym brzegiem; pod szarfą granatowy fartuch ze srebrną lamówką w szpic i srebrne płytki
# po bokach (po lewej rysunku trzy poziome, po prawej pionowe listwy); grafitowy szal wokół szyi (to kaptur hełmu Pawła).
# Odwzorowanie: gi płatami na tułowiu szaty (T_KA) jak tunika Łowcy (zakładka, klapy), obi dookoła z sierpem
# (Swiec_Ksiezyc — interfejs Pawła: neon DCEBFF, puls), na LowerTorso poły po bokach i z tyłu (z przodu otwarte —
# tam wiszą końce szarfy i shuriken z pasa Pawła) ze srebrną lamówką i trzema srebrnymi płytkami kusazuri po bokach;
# naramienniki jako sode: dwie srebrne płyty z zawiniętym brzegiem na zewnętrznej stronie ramienia — kołnierz kaptura
# Pawła (SZ.kaptur) schodzi kopułą na barki do y ≈ 1,63 (x 0,9) / 1,72 (x 1,1), więc nic na wierzchu barku.
PF_NI = {"ob": "3A3D4A", "obj": "5B6070", "obd": "25272F"}
NI_G = 0.055
# powierzchnia sode: oś lokalna y = góra świata wzdłuż ramienia, przód (s = 0) = na zewnątrz (+X), środek osi ramienia
T_SO = Tors(ys=[1.25, 1.4, 1.55, 1.7], A=[0.33, 0.34, 0.34, 0.33], B=[0.33, 0.35, 0.355, 0.35], n=3.0,
            uklad=((0.86, 0.0, 0.0), [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]))


def ninja_klata():
    ZU = _zu()
    S, SD, SO, SN = "Szata", "Szata_Dol", "Swiec_Ksiezyc", "Naramiennik"
    TT, TS, G = KN.T_KA, KN.T_SD, NI_G
    kat_s = KB.kat_s
    ton_t = lambda s, y, u, v, r: "ad" if r != "zew" else ("ad" if 0.43 < kat_s(s) < 0.57 else "a")
    lewa = [(0.012, 0.955), (0.012, 1.42), (0.06, 1.62), (0.13, 1.83)]
    dol_p = [(0.012, 0.955), (0.2, 0.955), (0.36, 0.96), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.955), (1.0, 0.95), (1.3, 0.955), (1.5, 0.965)]
    gk = KL.grub_kam(G, cienko=0.04, poduszka=0.05)
    cz = [KL.podszewka(S, TT, "c", "c", ys=(0.98, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    cz += KL.kamizelka(S, TT, (ton_t, ton_t), (gk, gk), lewa, dol_p, dol_t, ygor=1.83, sV=0.13, nu=7, nv=8, nut=10,
                       nvt=6, subsurf=1)
    # 1) zakładka: lewa poła (+X) zachodzi skośnie od barku do środka obi (−X)
    y0 = 1.075
    lap = lambda y: -0.11 + 0.24 * (y - y0) / (1.83 - y0)
    ys_l = list(np.linspace(y0, 1.83, 7))
    cz.append(plat(S, TT, [(lap(y0), y0), (0.2, y0), (0.5, y0)],
                   [(lap(1.83), 1.83), (0.2, 1.825), (0.28, 1.795), (0.335, 1.745)], [(lap(y), y) for y in ys_l],
                   KL.pacha(0.5, y0, 1.745, 0.335), G - 0.004, 0.034, ton_t, nu=8, nv=8, subsurf=1, brzeg=0.06))
    # klapy: szeroka srebrna wzdłuż brzegu zakładki (jasna krawędź), wąska spodniej poły wzdłuż dekoltu po stronie −X
    tk = lambda s, y, u, v, r: "md" if r != "zew" else ("mj" if u < 0.3 else ("md" if u > 0.86 else "m"))
    w = 0.072
    cz.append(plat(S, TT, [(lap(y0), y0), (lap(y0) + w, y0)], [(lap(1.83), 1.83), (lap(1.83) + w, 1.83)],
                   [(lap(y), y) for y in ys_l], [(lap(y) + w, y) for y in ys_l], G + 0.026, 0.028, tk, nu=4, nv=8,
                   subsurf=1, brzeg=0.14))
    ys_u = list(np.linspace(1.42, 1.83, 5))
    su = lambda y: float(np.interp(y, [1.42, 1.62, 1.83], [0.012, 0.06, 0.13]))
    wu = 0.05
    cz.append(plat(S, TT, [(-su(1.42) - wu, 1.42), (-su(1.42), 1.42)], [(-su(1.83) - wu, 1.83), (-su(1.83), 1.83)],
                   [(-su(y) - wu, y) for y in ys_u], [(-su(y), y) for y in ys_u], G - 0.002, 0.026, tk, nu=3, nv=5,
                   subsurf=1, brzeg=0.15))
    # lamówki pach (srebrne wałki, cienko) — gi bez rękawów
    for zn in (1, -1):
        for tyl in (False, True):
            lista = LW.bok_pachy(zn, 0.965, 1.745 if not tyl else 1.8, tyl=tyl)[3:]
            cz.append(sciezka(S, TT, lista, G + 0.004, 0.018, "md", segm=4, ile=len(lista) + 1, stala=False))
    # 2) obi dookoła (grafit, jasne górne zawinięcie, ciemny dół) i srebrny sierp na prawo od środka (Swiec_Ksiezyc)
    to = lambda s, y, u, v, r: "obd" if r != "zew" else ("obj" if v > 0.7 else ("obd" if v < 0.14 else "ob"))
    hz = G + 0.02
    cz.append(plat(S, TT, *prostokat(-0.5, 0.5, 0.955, 1.1, 16), hz, 0.048, to, nu=16, nv=6, subsurf=1, brzeg=0.1))
    cz.append(plat(S, TT, *prostokat(0.5, 1.5, 0.95, 1.095, 16), hz, 0.048, to, nu=16, nv=6, subsurf=1, brzeg=0.1))
    ss, ys_ = 0.16, 1.022
    P, X, Y, N = _uklad(TT, ss, ys_)
    c = P + N * (hz + 0.048)
    cz.append(SZ.luk_plaski(S, tuple(np.round(c + N * 0.012, 4)), 0.1, 50, 310, 0.078, "m", grub=0.03, ile=13))
    cz.append(SZ.luk_plaski(S, tuple(np.round(c + N * 0.012, 4)), 0.122, 62, 298, 0.03, "md", grub=0.026, ile=13))
    cz.append(SZ.luk_plaski(SO, tuple(np.round(c + N * 0.036, 4)), 0.094, 58, 302, 0.05, "n", grub=0.016, ile=13))
    # 3) poły pod pasem (LowerTorso): boki i tył, z przodu otwarte (końce szarfy i shuriken z pasa Pawła), srebrna
    #    lamówka dołu i przednich brzegów; po bokach trzy srebrne płytki kusazuri (górna zachodzi na dolną)
    yd, so = 0.44, 0.3
    tp = lambda s, y, u, v, r: "ad" if r != "zew" else ("m" if v < 0.11 else "a")
    ys_p = list(np.linspace(yd, 0.99, 6))
    cz.append(plat(SD, TS, [(so, yd), (0.6, yd), (1.0, yd), (1.4, yd), (2.0 - so, yd)],
                   [(so, 0.99), (1.0, 0.99), (2.0 - so, 0.99)], [(so, y) for y in ys_p], [(2.0 - so, y) for y in ys_p],
                   0.0, 0.045, tp, nu=22, nv=7, subsurf=1, brzeg=0.05))
    for zn in (1, -1):
        cz.append(sciezka(SD, TS, [(zn * (so + 0.006), y) for y in np.linspace(0.47, 0.9, 5)], 0.045, 0.022, "m",
                          segm=5, ile=7, stala=False, tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))

    def tku(s, y, u, v, r):
        if r != "zew":
            return "md"
        return "mj" if v > 0.7 else ("md" if v < 0.16 else "m")
    for k, (ya, yb) in enumerate(((0.69, 0.84), (0.56, 0.71), (0.43, 0.58))):
        h_ = 0.045 + 0.004 + (2 - k) * 0.014
        gr = lambda S_, Y_, U_, V_: 0.026 + 0.012 * poduszka(U_, V_)
        kp = plat(SD, TS, *prostokat(0.39, 0.61, ya, yb, 6), h_, gr, tku, nu=6, nv=4, subsurf=1, brzeg=0.12)
        cz += [kp, lustro_siatki(kp)]
    # 4) sode: dwie srebrne płyty na zewnętrznej stronie ramienia, górna z zawiniętym brzegiem (para „y180”)
    def tso(s, y, u, v, r):
        if r != "zew":
            return "md" if r == "rant" else "ad"
        return "mj" if v > 0.72 else ("md" if v < 0.15 else "m")
    gso = lambda S_, Y_, U_, V_: 0.03 + 0.012 * poduszka(U_, V_)
    for ya, yb, h_, sw in ((1.28, 1.47, 0.055, 0.34), (1.44, 1.645, 0.03, 0.31)):
        dol = [(-sw - 0.02, ya + 0.015), (0.0, ya - 0.01), (sw + 0.02, ya + 0.015)]
        gora = [(-sw, yb - 0.035), (0.0, yb + 0.01), (sw, yb - 0.035)]
        cz.append(plat(SN, T_SO, dol, gora, [dol[0], gora[0]], [dol[-1], gora[-1]], h_, gso, tso, nu=7, nv=4,
                       subsurf=1, brzeg=0.12))
    cz.append(sciezka(SN, T_SO, [(-0.32, 1.61), (-0.16, 1.645), (0.0, 1.655), (0.16, 1.645), (0.32, 1.61)], 0.075,
                      0.034, "mj", segm=6, ile=9, stala=False, tony=[{"ny": [-1.0, -0.3], "ton": "md"}]))
    for s_ in (-0.19, 0.19):                                    # nity mocujące płyty
        for y_ in (1.38, 1.54):
            cz.append(nit(SN, T_SO, s_, y_, 0.08 if y_ < 1.45 else 0.06, 0.02, "md", plask=0.5))
    p_isk = c + N * 0.12
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3000}, SO: {"kosc": "UpperTorso", "budzet": 120, "neon": ZU.NEON_NINJA},
              SD: {"kosc": "LowerTorso", "budzet": 1500}, SN: {"kosc": "LeftUpperArm", "budzet": 700, "para": "y180"}}
    ef = ZU._ef_ninja("unique_ninja_klata", "Strój Ninja Księżycowego Cienia",
                      {"Efekt_Iskry": tuple(round(float(v), 3) for v in p_isk)},
                      {SO: {"neon": ZU.NEON_NINJA, "puls": 0.8}}, "puls,pryzmat")
    return SZ.przedmiot("unique_ninja_klata", "klata", "Strój Ninja Księżycowego Cienia", "Moonshadow Garb",
                        dict(ZU.PN, **PF_NI), ZU._ik_ninja(300, 305, 560, 590), siatki, cz,
                        zakrywa=["UpperTorso"], przechodzi=KLG._lg().SZATA_PRZECHODZI, efekty=ef,
                        ujecia=[{"nazwa": "czesc", "kamera": (0.45, 0.25, 1.0)}])


KN.KLATY["unique_ninja"] = ninja_klata


# =========================================================================== KOSMICZNY ARCYKOT — Szata (Mag)
# Ikona (unique_3_sety.jpg, pole 320,610–575,855): fioletowa szata w galaktykę (niebieskie i różowe mgławice, gwiazdki
# czteroramienne i kropki), na prawej połowie przodu (+X kota) wielki gwiazdozbiór siedzącego kota — złote linie i jasne
# gwiazdy w węzłach, mniejsze gwiazdozbiory na lewej piersi i rękawie; wysoki kaptur-kołnierz za głową (ciemny środek),
# z niego złote lamówki schodzą w serek na piersi; szerokie rękawy-dzwony do łokcia ze złotym mankietem i ciemnym
# wnętrzem; złoty rąbek u dołu. Odwzorowanie: szata płatami (T_KA) z dekoltem w serek i złotymi wyłogami, mgławice jako
# płaskie plamy w bryle (dwie warstwy: ciemniejsza i jaśniejsza — tony na płacie Decimate by postrzępił), gwiazdozbiór
# kota wałkami i gwiazdami Swiec_Gwiazdy (interfejs Pawła: neon FFE08A, puls, migotanie), gwiazdki czteroramienne;
# kaptur-kołnierz za głową (T_KO) ze złotym rantem; poły do kolan (LowerTorso, wąskie rozcięcie z przodu — udo w chodzie)
# ze złotym rąbkiem, mgławicami i gwiazdami (Swiec_GwiazdyDol); rękawy-dzwony ze złotym mankietem i gwiazdozbiorem
# (Swiec_GwiazdyRekawa).
PF_AK = {"nb": "4E5BC8", "nbj": "6E8BEA", "rm": "8A45BE", "rmj": "B467DA"}
AK_G = 0.06
# gwiazdozbiór siedzącego kota z ikony (u, v wycinka): łby z uszami, pierś i przednia łapa, grzbiet i tylna łapa,
# ogon, linia brzucha
AK_KOT = (((0.59, 0.43), (0.585, 0.385), (0.625, 0.41), (0.665, 0.37), (0.69, 0.43), (0.68, 0.465), (0.645, 0.478),
           (0.6, 0.465), (0.59, 0.43)),
          ((0.645, 0.478), (0.635, 0.53), (0.655, 0.6), (0.665, 0.7), (0.67, 0.8), (0.71, 0.815)),
          ((0.6, 0.465), (0.57, 0.55), (0.55, 0.64), (0.53, 0.72), (0.56, 0.8), (0.6, 0.815)),
          ((0.53, 0.72), (0.47, 0.81), (0.42, 0.8), (0.37, 0.745), (0.345, 0.67), (0.36, 0.61)),
          ((0.655, 0.6), (0.6, 0.63), (0.55, 0.64)))


def gwiazdka(S, TT, s, y, h, r, ton="n", obrot=0.0):
    """Gwiazdka czteroramienna leżąca na powierzchni TT: dwa skrzyżowane romby (cienkie ramiona, gruby środek)."""
    P, X, Y, N = _uklad(TT, s, y)
    a = math.radians(obrot)
    X, Y = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a)
    c = P + N * h
    cz = []
    for d, dl in ((Y, r), (X, r * 0.8)):
        pts = [tuple(np.round(c - d * dl, 4)), tuple(np.round(c, 4)), tuple(np.round(c + d * dl, 4))]
        cz.append(loft(S, pts, [0.006, 0.016, 0.006], [0.004, r * 0.26, 0.004], ton, segm=4, szer=tuple(np.round(N, 4)),
                       konce=("plaski", "plaski"), bez_decymacji=True))
    return cz


def gwiazdozbior(S, TT, linie, h, r_lin=0.01, r_gw=0.024, duze=()):
    """Gwiazdozbiór: linie (s, y) wałkami i gwiazda (spłaszczona kula) w każdym węźle; `duze` — węzły z większą."""
    cz, wezly = [], set()
    for lin in linie:
        cz.append(sciezka(S, TT, list(lin), h, r_lin, "n", segm=3, ile=len(lin), plaska=0.7,
                          konce=("plaski", "plaski")))
        wezly.update((round(p[0], 4), round(p[1], 4)) for p in lin)
    for s_, y_ in sorted(wezly):
        P, N = TT.punkt_i_normalna(float(s_), float(y_))
        r = r_gw * (1.5 if (s_, y_) in duze else 1.0)
        cz.append(klejnot(S, tuple(np.round(P + N * (h + 0.004), 4)), r, r * 0.8, "n", segm=4,
                          rot=KM._rot_normalna(N)))
    return cz


def mglawica(S, TT, s, y, h, r, ton, jasny=None, obrot=0.0, wyd=0.62):
    """Mgławica: naszywka — cienki płat o miękkim, falistym obrysie (elipsa wzdłuż skosu `obrot`, stopnie od poziomu)
    leżący na suknie (h: liczba albo funkcja jak w KN.plat), opcjonalnie jaśniejsze jądro. Płat idzie po powierzchni
    tułowia, więc obrys jest czysty (plamy z brył przecinały wypukłe sukno w strzępy, a tony na płacie strzępi
    Decimate)."""
    a = math.radians(obrot)

    def obrys(rr, faza):
        pts = []
        for i in range(18):
            t = 2.0 * math.pi * i / 18.0
            f = 1.0 + 0.12 * math.sin(3.0 * t + faza) + 0.06 * math.sin(5.0 * t + 2.0 * faza)
            dx, dy = rr * math.cos(t) * f, rr * wyd * math.sin(t) * f
            pts.append((s + (dx * math.cos(a) - dy * math.sin(a)) / K_S, y + dx * math.sin(a) + dy * math.cos(a)))
        return pts

    def tn(t_):
        return lambda s_, y_, u, v, r_: "ad" if r_ == "wew" else t_
    hh = h if callable(h) else (lambda S_, Y_, U_, V_: np.full(np.shape(S_), float(h)))
    cz = [plat(S, TT, *brzegi_wielokata(obrys(r, s * 7.0)), hh, 0.011, tn(ton), nu=6, nv=5, subsurf=1, brzeg=0.15)]
    if jasny:
        cz.append(plat(S, TT, *brzegi_wielokata(obrys(r * 0.5, s * 11.0)),
                       lambda S_, Y_, U_, V_: hh(S_, Y_, U_, V_) + 0.006, 0.01, tn(jasny), nu=5, nv=4, subsurf=1,
                       brzeg=0.15))
    return cz


def arcykot_klata():
    ZU = _zu()
    S, SD, SR, SRG = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora"
    SW, SWD, SWR = "Swiec_Gwiazdy", "Swiec_GwiazdyDol", "Swiec_GwiazdyRekawa"
    TT, TS, TK, G = KN.T_KA, KN.T_SD, KN.T_KO, AK_G
    kat_s = KB.kat_s
    ton_t = lambda s, y, u, v, r: "ad" if r != "zew" else ("ad" if 0.44 < kat_s(s) < 0.56 else "a")
    lewa = [(0.012, 0.955), (0.012, 1.44), (0.07, 1.62), (0.14, 1.83)]
    dol_p = [(0.012, 0.955), (0.2, 0.955), (0.36, 0.96), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.955), (1.0, 0.95), (1.3, 0.955), (1.5, 0.965)]
    gk = KL.grub_kam(G, cienko=0.045, poduszka=0.05)
    cz = [KL.podszewka(S, TT, "ad", "c", ys=(0.98, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    cz += KL.kamizelka(S, TT, (ton_t, ton_t), (gk, gk), lewa, dol_p, dol_t, ygor=1.83, sV=0.14, nu=9, nv=9, nut=14,
                       nvt=8, subsurf=1)
    # 1) złote wyłogi dekoltu w serek (od kaptura do szpica na piersi)
    ys_v = list(np.linspace(1.44, 1.83, 5))
    sv = lambda y: float(np.interp(y, [1.44, 1.62, 1.83], [0.012, 0.07, 0.14]))
    w = 0.06
    tz = lambda s, y, u, v, r: "zd" if r != "zew" else ("zj" if u > 0.62 else "z")
    wl = plat(S, TT, [(sv(1.44) - 0.004, 1.44), (sv(1.44) + w, 1.44)], [(sv(1.83) - 0.004, 1.83), (sv(1.83) + w, 1.83)],
              [(sv(y) - 0.004, y) for y in ys_v], [(sv(y) + w, y) for y in ys_v], G - 0.008, 0.03, tz, nu=4, nv=5,
              subsurf=1, brzeg=0.15)
    cz += [wl, lustro_siatki(wl)]
    # 2) mgławice (przód i plecy): ciemniejszy błękit i róż, jaśniejsze jądra
    hm = lambda S_, Y_, U_, V_: (0.045 + (G - 0.045) * KL._bok(S_)) * 1.05 - 0.004   # wierzch sukna (grub_kam)
    for s_, y_, r_, t_, tj, ob in ((-0.21, 1.27, 0.3, "nb", "nbj", 40), (0.2, 1.1, 0.27, "rm", "rmj", 30),
                                   (0.3, 1.5, 0.16, "nb", None, 35), (0.86, 1.36, 0.3, "nb", "nbj", -35),
                                   (1.17, 1.14, 0.27, "rm", "rmj", -30), (1.25, 1.6, 0.18, "nb", None, -35)):
        cz += mglawica(S, TT, s_, y_, hm, r_, t_, tj, obrot=ob)
    # 3) gwiazdozbiór kota na prawej połowie przodu (+X), mały gwiazdozbiór na lewej piersi i na plecach; gwiazdki
    k, uc, vc, sc, yc = 1.7, 0.55, 0.6, 0.15, 1.32
    linie = [[(round(sc + (u - uc) * k / K_S, 4), round(yc + (vc - v) * k, 4)) for u, v in lin] for lin in AK_KOT]
    hg = G + 0.024
    duze = {linie[0][1], linie[0][3], linie[1][-1], linie[3][-1]}
    cz += gwiazdozbior(SW, TT, linie, hg, r_lin=0.011, r_gw=0.026, duze=duze)
    # świecące drobiazgi tylko na przodzie i plecach (|s| ≤ 0,28 od środka): przy bokach siedziały w rękawach
    cz += gwiazdozbior(SW, TT, [[(-0.27, 1.45), (-0.22, 1.38), (-0.17, 1.33), (-0.2, 1.24), (-0.12, 1.18)]], hg,
                       duze={(-0.27, 1.45)})
    cz += gwiazdozbior(SW, TT, [[(0.82, 1.6), (0.88, 1.5), (0.98, 1.45), (1.1, 1.5), (1.18, 1.4), (1.22, 1.27)],
                                [(0.98, 1.45), (0.95, 1.25), (1.06, 1.15)]], hg, duze={(0.98, 1.45), (1.22, 1.27)})
    for s_, y_, r_, ob in ((-0.17, 1.12, 0.1, 0), (0.28, 1.0, 0.07, 15), (-0.07, 1.5, 0.065, 0),
                           (0.88, 1.2, 0.09, 10), (1.2, 1.68, 0.065, 0)):
        cz += gwiazdka(SW, TT, s_, y_, hg, r_, obrot=ob)
    # 4) kaptur-kołnierz za głową: fiolet, ciemny środek, złoty rant
    ton_k = lambda s_, y, u, v, r: "c" if r == "wew" else ("z" if r == "rant" and v > 0.9 else (
        "aj" if v > 0.7 else "a"))
    ko = [(0.6, 2.24), (0.78, 2.42), (1.0, 2.48), (1.22, 2.42), (1.4, 2.24)]
    kd = [(0.61, 1.95), (0.8, 1.8), (1.0, 1.74), (1.2, 1.8), (1.39, 1.95)]
    cz.append(plat(S, TK, kd, ko, [(0.61, 1.95), (0.6, 2.24)], [(1.39, 1.95), (1.4, 2.24)], 0.0, 0.055, ton_k, nu=14,
                   nv=7, subsurf=1))
    cz.append(sciezka(S, TK, [(0.612, 1.97), (0.602, 2.24)] + ko[1:-1] + [(1.398, 2.24), (1.388, 1.97)], 0.028, 0.034,
                      "z", segm=6, ile=18, stala=False, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    for s_, y_ in ((0.85, 2.2), (1.12, 2.3), (0.97, 2.05)):
        cz.append(nit(S, TK, s_, y_, 0.055, 0.022, "g", plask=0.6))
    # 5) poły do kolan (LowerTorso): wąskie rozcięcie z przodu z ciemnym spodem, złoty rąbek, mgławice i gwiazdy
    # rozcięcie od dołu do y 0,86, wyżej poły zszyte (klamra pasa orka na y 0,89–1,07 przebijała przez szczelinę)
    sa = lambda y: 0.08 * float(np.clip((0.86 - y) / 0.44, 0.0, 1.0))
    yd = 0.42
    ton_p = lambda s_, y, u, v, r: "ad" if r == "wew" else ("ad" if 0.44 < kat_s(s_) < 0.56 else "a")
    ys_p = list(np.linspace(yd, 0.99, 7))
    cz.append(plat(SD, TS, [(sa(yd), yd), (0.5, yd), (1.0, yd), (1.5, yd), (2 - sa(yd), yd)],
                   [(sa(0.99), 0.99), (1.0, 0.99), (2 - sa(0.99), 0.99)], [(sa(y), y) for y in ys_p],
                   [(2 - sa(y), y) for y in ys_p], 0.0, 0.05, ton_p, nu=24, nv=9, subsurf=1, brzeg=0.04))
    hem = [(sa(yd) - 0.004, yd), (0.5, yd), (1.0, yd), (1.5, yd), (2 - sa(yd) + 0.004, yd)]
    yh = yd + 0.075
    tzh = lambda s_, y, u, v, r: "zd" if r != "zew" else ("zj" if v > 0.6 else "z")
    cz.append(plat(SD, TS, hem, [(sa(yh) - 0.004, yh), (1.0, yh), (2 - sa(yh) + 0.004, yh)],
                   [(sa(yd) - 0.004, yd), (sa(yh) - 0.004, yh)], [(2 - sa(yd) + 0.004, yd), (2 - sa(yh) + 0.004, yh)],
                   0.012, 0.05, tzh, nu=24, nv=3, subsurf=1, brzeg=0.2))
    cz.append(plat(SD, TS, *prostokat(-0.12, 0.12, 0.44, 0.9, 4), -0.022, 0.03,
                   lambda s_, y, u, v, r: "c" if r != "zew" else "ad", nu=4, nv=4, subsurf=0))
    for zn in (1, -1):
        cz.append(sciezka(SD, TS, [(zn * (sa(y) + 0.008), y) for y in np.linspace(0.47, 0.86, 5)], 0.05, 0.022, "z",
                          segm=5, ile=7, stala=False, tony=[{"ny": [-1.0, -0.3], "ton": "zd"}]))
    # bez mgławic na połach: cienkie płaty na LowerTorso dawały w kontroli Pawła fałszywe przebicie klamry pasa orka
    # (znak z normalnej najbliższej próbki daleko od bryły, 0,12) — zamiast nich więcej gwiazd
    # gwiazdy pół między złotym rąbkiem (do 0,495) a pasem Pawła (od 0,665) — wyżej chowały się pod pasem
    for s_, y_, r_, ob in ((0.4, 0.57, 0.06, 0), (-0.25, 0.57, 0.05, 20), (0.86, 0.57, 0.06, 0), (1.18, 0.57, 0.055, 10)):
        cz += gwiazdka(SWD, TS, s_, y_, 0.058, r_ * 1.3, obrot=ob)
    for s_, y_ in ((0.2, 0.6), (-0.42, 0.56), (0.6, 0.53), (1.1, 0.6), (1.42, 0.55), (0.3, 0.52), (-0.15, 0.6),
                   (0.72, 0.62), (0.98, 0.53), (1.28, 0.6), (-0.33, 0.52), (1.6, 0.6)):
        P, N = TS.punkt_i_normalna(s_, y_)
        cz.append(klejnot(SWD, tuple(np.round(P + N * 0.056, 4)), 0.024, 0.02, "n", segm=4, rot=KM._rot_normalna(N)))
    # 6) rękawy: górny (fiolet), dzwon do łokcia — szerszy niż u Kapłana — złoty mankiet, ciemne wnętrze, gwiazdozbiór
    cz += SZ.rekaw_gora(SRG, "a", "aj", "ad")
    X0 = 0.875
    # rękaw kończy się na y 1,125 (do łokcia): niżej siedziała w mankiecie gwiazda rękawicy Pawła (y do 1,11)
    cz.append(loft(SR, [(X0, 1.47, 0), (X0, 1.39, 0), (X0, 1.3, 0), (X0, 1.22, 0), (X0, 1.17, 0)],
                   [0.3, 0.325, 0.37, 0.43, 0.455], [0.3, 0.325, 0.37, 0.43, 0.455], "a", n=2.4, segm=20,
                   konce=("kopula", "plaski"), kopula=0.25, ile=9,
                   tony=[{"ny": [0.6, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.6], "ton": "c"},
                         {"kat": [150, 210], "ton": "nb"}]))
    cz.append(loft(SR, [(X0, 1.215, 0), (X0, 1.17, 0), (X0, 1.125, 0)], [0.475, 0.485, 0.49], [0.475, 0.485, 0.49],
                   "z", n=2.4, segm=22, konce=("plaski", "plaski"), ile=0, bez_decymacji=True,
                   tony=[{"y": [1.19, 1.23], "ton": "zj"}, {"y": [1.1, 1.145], "ton": "zd"},
                         {"koniec": True, "ny": [-1.0, -0.3], "ton": "c"},
                         {"koniec": True, "ny": [0.3, 1.0], "ton": "zj"}]))
    gw_r = []
    # z przodu rękawa, prawie symetrycznie w x: para „x” to TA SAMA siatka na prawej kości (bez odbicia), więc
    # gwiazdozbiór z zewnętrznej strony lewego rękawa wypadał po wewnętrznej stronie prawego, w szacie (0,3)
    for (y_, kat_) in ((1.45, -8.0), (1.39, 6.0), (1.33, -5.0), (1.27, 9.0)):
        R = float(np.interp(y_, [1.17, 1.22, 1.3, 1.39, 1.47], [0.455, 0.43, 0.37, 0.325, 0.3])) + 0.004
        a = math.radians(kat_)
        gw_r.append((X0 + R * math.sin(a), y_, R * math.cos(a)))
    for p0, p1 in zip(gw_r[:-1], gw_r[1:]):
        cz.append(loft(SWR, [p0, p1], 0.009, 0.009, "n", segm=4, konce=("plaski", "plaski"), bez_decymacji=True))
    for p in gw_r:
        cz.append(kula(SWR, p, 0.022, "n", segm=6, n=3, bez_decymacji=True))
    p_isk = TT.p(linie[0][6][0], linie[0][6][1], hg + 0.1)
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3800}, SW: {"kosc": "UpperTorso", "budzet": 1500, "neon": ZU.NEON_GW},
              SD: {"kosc": "LowerTorso", "budzet": 1800}, SWD: {"kosc": "LowerTorso", "budzet": 300, "neon": ZU.NEON_GW},
              SR: {"kosc": "LeftLowerArm", "budzet": 700, "para": "x"},
              SRG: {"kosc": "LeftUpperArm", "budzet": 400, "para": "x"},
              SWR: {"kosc": "LeftLowerArm", "budzet": 120, "neon": ZU.NEON_GW, "para": "x"}}
    sw = {"neon": ZU.NEON_GW, "puls": 0.9, "migotanie": True}
    ef = ZU._ef_arcykot("unique_arcykot_klata", "Szata Kosmicznego Arcykota",
                        {"Efekt_Iskry": tuple(round(float(v), 3) for v in p_isk)},
                        {SW: dict(sw), SWD: dict(sw), SWR: dict(sw)}, "puls,aura,pryzmat")
    return SZ.przedmiot("unique_arcykot_klata", "klata", "Szata Kosmicznego Arcykota", "Cosmic Archcat Robe",
                        dict(ZU.PA, **PF_AK), ZU._ik_arcykot(320, 610, 575, 855), siatki, cz,
                        zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=KLG._lg().SZATA_PRZECHODZI,
                        efekty=ef, ujecia=[{"nazwa": "czesc", "kamera": (0.45, 0.25, 1.0)}])


KN.KLATY["unique_arcykot"] = arcykot_klata


# =========================================================================== plansza zbiorcza
ZESTAWY_UNIQUE = ("unique_smok", "unique_ninja", "unique_arcykot")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "zbiorcza":
        with KN._Przelacz():
            KN.zbiorcza([a for a in sys.argv[2:] if not a.startswith("--")]
                        or [z for z in ZESTAWY_UNIQUE if z in KN.KLATY], "_zbiorcza_unique")
