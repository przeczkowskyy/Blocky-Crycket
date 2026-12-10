# -*- coding: utf-8 -*-
"""KLATY NOWE — DŻUNGLA, MAG: cztery klaty zbroi od nowa metodą z klaty_nowe.py (D-251, 10.12.2026).
Status: propozycja — do przeglądu agenta głównego, bez wdrożenia do gry.

Zestawy Maga z Dżungli (stare klaty: zbroje_gladkie_dzungla.py — Kirys „beczka”; ikony: dzungla_3_mag.jpg, pola ikon
z zestawów Pawła):
  dzungla_influencer     Hawajska Koszula w Gwiazdki — pomarańczowa koszula: wykładany kołnierz z klapami, listwa
                         z guzikami, krótkie rękawy z wywiniętym brzegiem, żółte gwiazdki w niskim reliefie
  dzungla_kokos          Szata z Włókna Kokosa      — szata kopertowa bez rękawów: lewa poła zachodzi skośnie na
                         prawą, dwa zwoje skręconego sznura w pasie, spódnica kopertowa z postrzępionym dołem,
                         szerokie barki z frędzlami; włókno = pasy tonów na kolumnach płata
  dzungla_wrozbita       Pierzasta Szata             — peleryna z rzędów płaskich piór (płaty z zębatym dołem, pióro =
                         dwie połówki tonu i grzbiet), tęcza od rozcięcia (czerwień) ku bokom (fiolet); w rozcięciu
                         ciemnobrązowa koszula z płową lamówką; pióra także na połach i barkach
  dzungla_kaplan_slonca  Szata Kapłana Słońca (epicka) — złota szata: stojący kołnierz za głową, jasne klapy, mantolet
                         na barkach, medalion słońca (gwiazda ośmioramienna + kopuła), zielone pasy z meandrem
                         (komórki płata) przy rozcięciu, na mantolecie, u dołu i na mankietach dzwonów; kremowy spód

Interfejs bez zmian: `<Zestaw>.rzecz("klata", …)`, więc wdrożenie idzie tą samą drogą co pilot (klaty_nowe.py
wdroz …). Moduł wczytuje sam `KN._dolacz_serie`. Pomocniki kamizelki, podszewki i pół bierzemy z klaty_nowe_las.py.

Odwzorowanie ikony na tułów jak w Lesie: y ≈ 1,90 − 1,0·v (v 0 = góra rysunku; kot ma wielką głowę, nic nad y 1,85
z przodu), x ≈ (u − 0,5)·szerokość; s dla x z `T.s_z_x`. Strona +X kota (s > 0) to PRAWA strona rysunku.

    python -B swiat/postacie/klaty_nowe.py buduj dzungla_kokos      # potem: klata / kontrola / plansza
    python -B swiat/postacie/klaty_nowe_dzungla_mag.py zbiorcza      # plansza zbiorcza czterech klat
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
from swiat.postacie import klaty_nowe_las as KL  # noqa: E402  (pomocniki serii Lasu; plik tylko czytany)
from swiat.postacie import zbroje_gladkie_szablony as SZ  # noqa: E402

Tors, plat, lustro_siatki, prostokat = KN.Tors, KN.plat, KN.lustro_siatki, KN.prostokat
walec_obly, sciezka = KN.walec_obly, KN.sciezka
loft, kula, lustro = KN.loft, KN.kula, KN.lustro
_uklad, K_S = KN._uklad, KN.K_S
grub_kam, podszewka, kamizelka, plecy, poly_szaty = KL.grub_kam, KL.podszewka, KL.kamizelka, KL.plecy, KL.poly_szaty
walec_na, gwiazda, gwiazda_na, pacha = KL.walec_na, KL.gwiazda, KL.gwiazda_na, KL.pacha

T_KA = KN.T_KA          # szata (jak kaplan_klata)
T_SD = KN.T_SD          # poły pod pasem (LowerTorso)
T_KO = KN.T_KO          # stojący kołnierz za głową
X_RAM = 0.86            # oś ramienia (kość LeftUpperArm) w świecie kota


def _zd():
    """Zestawy Pawła z Dżungli (leniwie, jak w pilocie)."""
    return __import__("swiat.postacie.zbroje_gladkie_dzungla", fromlist=["IN"])


# =========================================================================== wspólne pomocniki
def kat_s(s):
    """Odległość s od środka przodu (0) do środka pleców (1)."""
    return abs(((float(s) + 1.0) % 2.0) - 1.0)


def plat_uv(siatka, T, dol, gora, lewa, prawa, h, grub, ton, nu, nv, subsurf=0, **kw):
    """KN.plat z równymi komórkami w u i w v osobno (brzeg = 1/(n − 1)) — do wzorów na komórkach (meander, rzędy
    piór z zębatym dołem: przy równych odcinkach łamanej wierzchołki siatki trafiają dokładnie w zęby)."""
    G, uu, vv = KN.coons(dol, gora, lewa, prawa, nu, nv, 1.0 / (nu - 1), 1.0 / (nv - 1))
    S_, Y_ = G[..., 0], G[..., 1]
    U_, V_ = np.meshgrid(uu, vv, indexing="ij")
    H = h(S_, Y_, U_, V_) if callable(h) else np.full(S_.shape, float(h))
    Gr = grub(S_, Y_, U_, V_) if callable(grub) else np.full(S_.shape, float(grub))
    P, N = T.punkt_i_normalna(S_, Y_)
    wew = P + N * H[..., None]
    zew = P + N * (H + Gr)[..., None]
    nu_, nv_ = S_.shape
    V = np.concatenate([zew.reshape(-1, 3), wew.reshape(-1, 3)])

    def ix(strona, i, j):
        return strona * nu_ * nv_ + i * nv_ + j
    F, Tn = [], []

    def dodaj(f, sc, yc, uc, vc, rola):
        F.append(f)
        Tn.append(ton(sc, yc, uc, vc, rola) if callable(ton) else ton)
    for i in range(nu_ - 1):
        for j in range(nv_ - 1):
            sc, yc = S_[i:i + 2, j:j + 2].mean(), Y_[i:i + 2, j:j + 2].mean()
            uc, vc = (uu[i] + uu[i + 1]) / 2, (vv[j] + vv[j + 1]) / 2
            dodaj([ix(0, i, j), ix(0, i + 1, j), ix(0, i + 1, j + 1), ix(0, i, j + 1)], sc, yc, uc, vc, "zew")
            dodaj([ix(1, i, j + 1), ix(1, i + 1, j + 1), ix(1, i + 1, j), ix(1, i, j)], sc, yc, uc, vc, "wew")
    brzegi = ([(i, 0) for i in range(nu_)], [(nu_ - 1, j) for j in range(nv_)],
              [(i, nv_ - 1) for i in range(nu_ - 1, -1, -1)], [(0, j) for j in range(nv_ - 1, -1, -1)])
    for b in brzegi:
        for (i0, j0), (i1, j1) in zip(b[:-1], b[1:]):
            sc, yc = (S_[i0, j0] + S_[i1, j1]) / 2, (Y_[i0, j0] + Y_[i1, j1]) / 2
            uc, vc = (uu[i0] + uu[i1]) / 2, (vv[j0] + vv[j1]) / 2
            dodaj([ix(0, i0, j0), ix(1, i0, j0), ix(1, i1, j1), ix(0, i1, j1)], sc, yc, uc, vc, "rant")
    cz = {"typ": "siatka", "siatka": siatka, "v": np.round(V, 4).tolist(), "f": F, "t": Tn, "subsurf": subsurf}
    cz.update(kw)
    return cz


def _kom(u, n):
    """Numer komórki (0 … n − 2) dla środka ściany u przy n równych punktach."""
    return min(n - 2, max(0, int(u * (n - 1))))


def _rot_normalna(N):
    """Obrót bryły obrotowej (oś Y) tak, by jej oś szła wzdłuż normalnej N."""
    return (round(math.degrees(math.atan2(math.hypot(N[0], N[2]), N[1])), 3),
            round(math.degrees(math.atan2(N[0], N[2])), 3), 0.0)


def wal(S, T, pkt_sy_h, r, ton, tony=None, segm=6, ile=0, stala=False):
    """Wałek (lamówka, brzeg) po powierzchni T przez punkty (s, y, h) — h może się zmieniać wzdłuż drogi."""
    pts = [T.p(s, y, h) for s, y, h in pkt_sy_h]
    kw = {"bez_decymacji": True} if stala else {}
    return loft(S, pts, r, r, ton, segm=segm, kopula=0.6, ile=ile or max(4, 2 * len(pts)), tony=tony or [], **kw)


def gwiazda_os(S, c, X, Y, N, r_dl, r_kr, r_in, gl, wys, ton, jasny, rant):
    """Płaska gwiazda ośmioramienna (cztery długie promienie w osiach X, Y i cztery krótsze po skosie) z wypukłym
    środkiem (ostrosłup o wysokości wys): każdy promień ma jasną i ciemną połówkę — szlif jak na ikonie."""
    V = []
    for d in (0.0, gl):
        for k in range(16):
            a = math.radians(90.0 + 22.5 * k)
            rr = (r_dl if (k // 2) % 2 == 0 else r_kr) if k % 2 == 0 else r_in
            V.append(c + X * rr * math.cos(a) + Y * rr * math.sin(a) + N * d)
    V.append(c + N * (gl + wys))                                   # 32: wierzchołek ostrosłupa
    F, Tn = [], []
    for k in range(16):
        F.append([32, 16 + k, 16 + (k + 1) % 16])
        Tn.append(jasny if k % 2 == 0 else ton)
    F.append(list(range(16)))
    Tn.append(rant)
    for k in range(16):
        F.append([k, (k + 1) % 16, 16 + (k + 1) % 16, 16 + k])
        Tn.append(rant)
    return {"typ": "siatka", "siatka": S, "v": np.round(np.array(V), 4).tolist(), "f": F, "t": Tn, "subsurf": 0,
            "bez_decymacji": True}


def fredzle_luku(S, X0, y0, r, katy, dl, szer, ton, ton2, grub=0.022):
    """Płaskie trójkątne pasma (frędzle włókna) zwisające z dolnego brzegu czapki na ramieniu o osi x = X0, promień r;
    katy w stopniach (0 = na zewnątrz +X, 90 = przód). Leżą na walcu (bez odstających kawałków)."""
    cz = []
    for i, kd in enumerate(katy):
        a = math.radians(kd)
        da = szer / r / 2.0
        ll = dl * (0.72 + 0.28 * ((i * 7) % 4) / 3.0)
        pkt = []
        for rr in (r + grub, r):
            for aa, yy in ((a - da, y0 + 0.012), (a + da, y0 + 0.012), (a, y0 - ll)):
                pkt.append((X0 + rr * math.cos(aa), yy, rr * math.sin(aa)))
        F = [[0, 1, 2], [5, 4, 3], [0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]]
        cz.append({"typ": "siatka", "siatka": S, "v": np.round(np.array(pkt), 4).tolist(), "f": F,
                   "t": [ton, ton2, ton2, ton2, ton2], "subsurf": 0, "bez_decymacji": True})
    return cz


# --------------------------------------------------------------------------- meander (pasy Kapłana Słońca)
def _meander(a, b):
    """Komórka meandru: b 0…4 w poprzek pasa (0 i 4 — złote brzegi), a wzdłuż. Zęby na przemian od jednego i od
    drugiego brzegu (okres 4) — prosty klucz grecki, czytelny z daleka."""
    if b <= 0 or b >= 4:
        return True
    p = a % 4
    return (p == 0 and b in (1, 2)) or (p == 2 and b in (2, 3))


def pas_meandra(S, T, dol, gora, lewa, prawa, h, grub, dlug, wzdluz="u", tlo="j", wzor="zj", spod="jd"):
    """Zielony pas ze złotym meandrem: płat o 5 komórkach w poprzek i `dlug` wzdłuż (u albo v); ton na komórkę
    (bez Subdivision, poza budżetem Decimate — wzór się nie strzępi)."""
    nu, nv = (dlug + 1, 6) if wzdluz == "u" else (6, dlug + 1)

    def ton(s, y, u, v, r):
        if r != "zew":
            return spod
        i, j = _kom(u, nu), _kom(v, nv)
        a, b = (i, j) if wzdluz == "u" else (j, i)
        return wzor if _meander(a, b) else tlo
    return plat_uv(S, T, dol, gora, lewa, prawa, h, grub, ton, nu, nv, subsurf=0, bez_decymacji=True)


def mankiet_meandra(SR, X0, y0, y1, r, segm=24, ton="j", wzor="zj"):
    """Mankiet rękawa-dzwonu (kość przedramienia) z meandrem w tonach loftu: 5 rzędów (y) × segm kolumn (kąt)."""
    ys = [round(float(v), 4) for v in np.linspace(y0, y1, 6)]
    dk = 360.0 / segm
    tony = []
    for row in range(5):
        ya, yb = sorted((ys[row], ys[row + 1]))
        b = 4 - row
        for c in range(segm):
            if _meander(c, b):
                tony.append({"kat": [c * dk, (c + 1) * dk], "y": [ya, yb], "ton": wzor, "bez_konca": True})
    tony += [{"koniec": True, "ny": [0.3, 1.0], "ton": "z"}, {"koniec": True, "ny": [-1.0, -0.3], "ton": "c"}]
    return loft(SR, [(X0, y, 0.0) for y in ys], r, r, ton, n=2.4, segm=segm, konce=("plaski", "plaski"), ile=0,
                tony=tony, bez_decymacji=True)


# --------------------------------------------------------------------------- pióra (Pierzasta Szata)
TECZA = ("r", "o", "y", "g", "n", "f")


def rzad_pior(S, T, sd, sg, y_tip, dl, n, kolor, h0, zab=0.09, unies=0.045, g0=0.02, gr=0.012, faza=0, gora_y=None,
              nv=3):
    """Rząd płaskich piór jednym płatem: dół zębaty (n piór, szpic y_tip, wcięcie y_tip + zab), góra prosta
    y_tip + dl (przycięta funkcją gora_y(s) — linia barku albo karku). sd = (s_a, s_b) na wysokości dołu, sg — u góry.
    faza 1: rząd zaczyna się i kończy szpicem (pół pióra) — rzędy na przemian, „cegiełka”. Pióro = dwie kolumny:
    lewa połówka jasna, prawa w tonie pióra; grzbiet (grubszy płat) wzdłuż szpica; końce uniesione (h rośnie ku
    dołowi), więc rząd wyżej leży na górnej części niższego. kolor(s) → klucz z TECZA (+ „j”/„d” w palecie)."""
    N = 2 * n + 1
    yz = y_tip + zab
    dol = [(sd[0] + (sd[1] - sd[0]) * k / (N - 1.0), y_tip if (k + faza) % 2 else yz) for k in range(N)]
    yt = y_tip + dl
    gora = []
    for k in range(N):
        s_ = sg[0] + (sg[1] - sg[0]) * k / (N - 1.0)
        gora.append((s_, min(yt, gora_y(s_)) if gora_y else yt))
    kolory = [kolor(dol[min(N - 1, 2 * f + 1 - faza)][0]) for f in range(n + faza)]

    def ton(s, y, u, v, r):
        i = _kom(u, N)
        c = kolory[min(len(kolory) - 1, (i + faza) // 2)]
        if r != "zew":
            return c + "d"
        return c + "j" if (i + faza) % 2 == 0 else c

    def h(S_, Y_, U_, V_):
        return h0 + unies * (1.0 - V_)

    def grub(S_, Y_, U_, V_):
        p = U_ * (N - 1)
        d = np.abs(np.mod(p - (1 - faza) + 1.0, 2.0) - 1.0)
        return g0 + gr * (1.0 - d) * (0.35 + 0.65 * (1.0 - V_))
    return plat_uv(S, T, dol, gora, [dol[0], gora[0]], [dol[-1], gora[-1]], h, grub, ton, N, nv, subsurf=0,
                   bez_decymacji=True)


def kolor_pior(s, przes=0.0):
    """Tęcza od środka (rozcięcie z przodu, środek pleców: czerwień) ku bokom (fiolet) — jak na ikonie."""
    a = kat_s(s)
    t = float(np.clip((1.0 - abs(a - 0.5) / 0.5 - 0.12) / 0.86, 0.0, 1.0))
    return TECZA[max(0, min(5, int(round(t * 5.0 + przes))))]


# palety piór: ton, jasny, ciemny (rant i spód)
PF_PIORA = {"r": "D8392E", "rj": "F2705E", "rd": "9E2620", "o": "F08A2E", "oj": "FFB25E", "od": "B8621A",
            "y": "F4C63A", "yj": "FFE27E", "yd": "BC9024", "g": "4CB84A", "gj": "84DA72", "gd": "2E8434",
            "n": "3A9ADC", "nj": "74C0F2", "nd": "2468A8", "f": "7A52C8", "fj": "A684EA", "fd": "52349A"}


# =========================================================================== INFLUENCER — Hawajska Koszula w Gwiazdki
# Ikona (dzungla_3_mag.jpg, pole 325,20–565,215): pomarańczowa koszula z krótkimi rękawami, wykładany kołnierz z dwiema
# klapami (jaśniejszy, ciemny obrys), płytki dekolt V z ciemnobrązowym wnętrzem do v ≈ 0,38, niżej zapięcie: listwa
# i trzy jasne guziki po prawej stronie rysunku (+X), ok. 14 żółtych gwiazdek na przodzie i po dwie na rękawach,
# rękawy z wywiniętym brzegiem, prosty dół. Tył (niewidoczny na ikonie): gwiazdki i szew karczku.
PF_IN = {"yd": "C9A030"}


def influencer_klata():
    ZD = _zd()
    S, SRG = "Szata", "Rekaw_Gora"
    T, G = T_KA, 0.05

    def ton_k(s, y, u, v, r):
        if r != "zew":
            return "od"
        return "od" if 0.44 < kat_s(s) < 0.56 else "o"             # cień pod pachą

    lewa = [(0.012, 0.945), (0.012, 1.5), (0.06, 1.66), (0.12, 1.83)]
    dol_p = [(0.012, 0.945), (0.2, 0.945), (0.36, 0.95), (0.5, 0.96)]
    dol_t = [(0.5, 0.96), (0.7, 0.945), (1.0, 0.94), (1.3, 0.945), (1.5, 0.96)]
    cz = [podszewka(S, T, "c", "c", ys=(0.96, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    cz += kamizelka(S, T, ton_k, (grub_kam(G, cienko=0.035, poduszka=0.04), grub_kam(G, cienko=0.035, poduszka=0.03)),
                    lewa, dol_p, dol_t, ygor=1.83, sV=0.12, nu=8, nv=9, nut=12, nvt=7)
    # listwa zapięcia (po prawej stronie rysunku, +X) na rozcięciu i trzy guziki
    cz.append(plat(S, T, *prostokat(-0.014, 0.05, 0.945, 1.5, 2), G - 0.012, 0.026,
                   lambda s, y, u, v, r: "od" if r != "zew" or u > 0.86 else "o", nu=3, nv=5, subsurf=1, brzeg=0.15))
    for y in (1.4, 1.21, 1.03):
        cz.append(walec_na(S, T, 0.024, y, G + 0.01, 0.026, 0.026, "aj", ciemny="ad", segm=8))
    # wykładany kołnierz: dwie klapy od dekoltu V do szpica (ikona: szpic u 0,33, v 0,35), jasne z ciemnym obrysem
    ton_l = lambda s, y, u, v, r: "od" if r != "zew" or u > 0.86 or v < 0.14 else "oj"
    kl = plat(S, T, [(0.02, 1.5), (0.11, 1.53), (0.2, 1.565)], [(0.12, 1.83), (0.17, 1.83), (0.222, 1.828)],
              [(0.02, 1.5), (0.06, 1.66), (0.12, 1.83)], [(0.2, 1.565), (0.214, 1.7), (0.222, 1.828)], G - 0.006, 0.03,
              ton_l, nu=5, nv=5, subsurf=1, brzeg=0.12)
    cz += [kl, lustro_siatki(kl)]
    # kołnierz z tyłu: stojący wałek wzdłuż karku
    cz.append(sciezka(S, T, [(0.7, 1.795), (0.85, 1.77), (1.0, 1.765), (1.15, 1.77), (1.3, 1.795)], G + 0.012, 0.045,
                      "oj", segm=8, ile=10, stala=False, tony=[{"ny": [-1.0, -0.3], "ton": "od"}]))
    # karczek z tyłu (szew)
    cz.append(sciezka(S, T, [(0.7, 1.6), (0.85, 1.575), (1.0, 1.57), (1.15, 1.575), (1.3, 1.6)], G * 1.04, 0.011, "od",
                      segm=5, ile=7))
    # gwiazdki w niskim reliefie (przód nierówno, jak na ikonie; plecy)
    for x, y, r in ((-0.53, 1.62, 0.075), (-0.34, 1.41, 0.095), (-0.55, 1.23, 0.085), (-0.2, 1.16, 0.08),
                    (-0.44, 1.03, 0.08), (0.53, 1.6, 0.075), (0.3, 1.38, 0.09), (0.55, 1.37, 0.075),
                    (0.4, 1.18, 0.095), (0.18, 1.03, 0.075), (0.56, 1.03, 0.08)):
        cz.append(gwiazda_na(S, T, T.s_z_x(x, y), y, G, r, 0.022, "y", "yd", obrot=x * 60))
    for s_, y, r in ((0.82, 1.6, 0.085), (1.15, 1.66, 0.08), (0.96, 1.4, 0.09), (1.27, 1.36, 0.08), (0.77, 1.2, 0.085),
                     (1.1, 1.16, 0.09), (0.92, 1.02, 0.08), (1.29, 1.04, 0.075)):
        cz.append(gwiazda_na(S, T, s_, y, G - 0.004, r, 0.022, "y", "yd", obrot=s_ * 70))
    # krótkie rękawy: lekko rozszerzone, z ciemnym otworem, wywinięty brzeg, dwie gwiazdki
    X = X_RAM
    cz.append(loft(SRG, [(X, 1.9, 0), (X, 1.8, 0), (X, 1.62, 0), (X, 1.45, 0)], [0.3, 0.348, 0.358, 0.368],
                   [0.3, 0.348, 0.358, 0.368], "o", n=2.8, segm=18, konce=("kopula", "plaski"), kopula=0.45, ile=8,
                   tony=[{"ny": [0.5, 1.0], "ton": "oj"}, {"ny": [-1.0, -0.5], "ton": "od"},
                         {"ny": [-1.0, -0.8], "ton": "c"}]))
    cz.append(loft(SRG, [(X, 1.49, 0), (X, 1.435, 0)], 0.382, 0.382, "o", n=2.8, segm=18, konce=("plaski", "plaski"),
                   ile=3, tony=[{"ny": [0.5, 1.0], "ton": "oj"}, {"ny": [-1.0, -0.5], "ton": "od"},
                                {"y": [1.43, 1.445], "ton": "od"}], bez_decymacji=True))
    cz.append(gwiazda(SRG, np.array([X + 0.02, 1.66, 0.35]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]),
                      np.array([0, 0, 1.0]), 0.065, 0.02, "y", "yd"))
    cz.append(gwiazda(SRG, np.array([X + 0.352, 1.58, -0.02]), np.array([0, 0, -1.0]), np.array([0, 1.0, 0]),
                      np.array([1.0, 0, 0]), 0.06, 0.02, "y", "yd"))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3900}, SRG: {"kosc": "LeftUpperArm", "budzet": 600, "para": "x"}}
    prz = ZD.IN.rzecz("klata", "Hawajska Koszula w Gwiazdki", "Starry Hawaiian Shirt", (325, 20, 565, 215), siatki, cz,
                      **ZD.SZATA_KW)
    prz["paleta"] = dict(prz["paleta"], **PF_IN)
    return prz


KN.KLATY["dzungla_influencer"] = influencer_klata


# =========================================================================== KOKOSOWY SZAMAN — Szata z Włókna Kokosa
# Ikona (dzungla_3_mag.jpg, pole 350,212–540,359): brązowa szata z włókna (pionowe pasma, jaśniejsze i ciemniejsze),
# kopertowa: poła z lewej strony rysunku (−X) zachodzi skośnie od szyi ku prawej w pasie, w dekolcie V ciemne wnętrze;
# bez rękawów — szerokie barki z postrzępionym brzegiem i ciemne pachy; w pasie 2–3 zwoje skręconego sznura;
# niżej spódnica kopertowa (dalej zachodzi poła), postrzępiony dół.
PF_KS = {"sj": "D2B47E"}
G_KS = 0.062
# rura wokół ramienia pod brzegiem czapki barku (s 0 przód, 0,5 na zewnątrz)
T_CZ = Tors(ys=[1.5, 1.6, 1.7, 1.8], A=[0.368, 0.37, 0.372, 0.37], B=[0.368, 0.37, 0.372, 0.37], n=2.8,
            uklad=((X_RAM, 0.0, 0.0), np.eye(3).tolist()))


def _ton_wlokna(nu, wew="c"):
    """Włókno: pionowe pasma tonów na kolumnach płata (3 tony: w, wj, wd)."""
    wz = ("w", "wj", "w", "wd")

    def f(s, y, u, v, r):
        if r == "wew":
            return wew
        if r == "rant":
            return "wd"
        return wz[min(nu - 2, int(u * (nu - 1) + 1e-6)) % 4]
    return f


def _zab_dol(s0, s1, n, y0, amp=0.035):
    """Postrzępiony dół: łamana zębata (n zębów, szpice w y0 nierówno, wcięcia y0 + amp)."""
    return [(s0 + (s1 - s0) * k / (2.0 * n),
             y0 + (amp if k % 2 else -0.018 * (0.5 + 0.5 * math.sin(k * 1.7)))) for k in range(2 * n + 1)]


def kokos_klata():
    ZD = _zd()
    S, SD, SRG = "Szata", "Szata_Dol", "Rekaw_Gora"
    T, TS, G = T_KA, T_SD, G_KS
    gr = grub_kam(G, cienko=0.04, poduszka=0.05)
    gora = [(0.13, 1.83), (0.2, 1.825), (0.28, 1.795), (0.335, 1.745)]
    prawa = pacha(0.5, 0.965, 1.745, 0.335)
    cz = [podszewka(S, T, "c", "c", ys=(0.98, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    # 1) poła spodnia (+X): od rozcięcia (pod wierzchnią połą aż za środek) do boku
    lewa_u = [(-0.03, 0.955), (-0.03, 1.28), (0.02, 1.47), (0.075, 1.65), (0.13, 1.83)]
    dol_u = [(-0.03, 0.955), (0.2, 0.955), (0.36, 0.96), (0.5, 0.965)]
    cz.append(plat(S, T, dol_u, gora, lewa_u, prawa, 0.0, gr, _ton_wlokna(22), nu=22, nv=8, subsurf=0))
    # 2) poła wierzchnia (−X, liczona po +X i odbita): skośny brzeg od szyi (s −0,11) do pasa (s +0,17)
    lewa_f = [(-0.19, 0.955), (-0.16, 1.06), (-0.09, 1.27), (-0.01, 1.5), (0.055, 1.67), (0.11, 1.83)]
    dol_f = [(-0.19, 0.955), (0.1, 0.955), (0.3, 0.96), (0.5, 0.965)]
    gora_f = [(0.11, 1.83), (0.2, 1.825), (0.28, 1.795), (0.335, 1.745)]

    def hf(s):
        return G * 0.92 * np.clip((0.2 - np.asarray(s, float)) / 0.12, 0.0, 1.0) + 0.004
    kl = plat(S, T, dol_f, gora_f, lewa_f, prawa, lambda S_, Y_, U_, V_: hf(S_), gr, _ton_wlokna(24), nu=24, nv=8,
              subsurf=0)
    cz.append(lustro_siatki(kl))
    # 3) plecy
    dol_t = [(0.5, 0.965), (0.7, 0.955), (1.0, 0.95), (1.3, 0.955), (1.5, 0.965)]
    cz.append(plecy(S, T, _ton_wlokna(34), grub_kam(G, cienko=0.04, poduszka=0.03), dol_t, nut=34, nvt=7,
                    subsurf=0))
    # 4) miękkie, zawinięte brzegi: skośny brzeg wierzchniej poły i brzeg dekoltu spodniej
    tt = [{"ny": [0.4, 1.0], "ton": "wj"}, {"ny": [-1.0, -0.4], "ton": "wd"}]
    cz.append(wal(S, T, [(-s, y, float(hf(s)) + G - 0.014) for s, y in lewa_f], 0.03, "w", tony=tt, segm=6, ile=14))
    cz.append(wal(S, T, [(0.02, 1.47, G - 0.012), (0.075, 1.65, G - 0.012), (0.13, 1.83, G - 0.012)], 0.024, "w",
                  tony=tt, segm=6, ile=8))
    # 5) dwa zwoje skręconego sznura w pasie (nad wierzchnią połą z przodu, przy ciele z boków i z tyłu)
    def wierzch(s):
        a = ((s + 1.0) % 2.0) - 1.0
        tg = float(gr(np.array(a), 1.1, 0.5, 0.5)) * 1.03
        h = tg
        if -0.5 <= a <= 0.155:
            h = max(h, float(hf(-a)) + tg)
        return h
    for y0, faza in ((1.045, 0), (1.108, 90)):
        n = 36
        pts, rr = [], 0.03
        for k in range(n + 1):
            s_ = 2.0 * k / n
            pts.append(T.p(s_ % 2.0, y0 + 0.008 * math.sin(math.pi * s_ * 2.0), wierzch(s_) + rr * 0.75))
        ile = 40
        tony = [{"ny": [-1.0, -0.5], "ton": "sd"}]
        for i in range(ile):
            t0 = i / (ile - 1.0)
            k0 = (faza + i * 72) % 360
            tony.append({"t": [t0 - 1e-4, t0 + 1e-4], "kat": [k0, (k0 + 110) % 360], "ton": "sj"})
            tony.append({"t": [t0 - 1e-4, t0 + 1e-4], "kat": [(k0 + 180) % 360, (k0 + 250) % 360], "ton": "sd"})
        cz.append(loft(S, pts, rr, rr, "s", segm=5, kopula=0.5, ile=ile, tony=tony, bez_decymacji=True))
    # 6) spódnica kopertowa (LowerTorso): spodnia dookoła, wierzchnia poła z przodu (−X); postrzępiony dół
    yd = 0.44
    dol = _zab_dol(-0.04, 1.96, 32, yd)
    cz.append(plat_uv(SD, TS, dol, [(-0.04, 0.99), (0.46, 0.99), (0.96, 0.99), (1.46, 0.99), (1.96, 0.99)],
                      [(-0.04, yd), (-0.04, 0.99)], [(1.96, yd), (1.96, 0.99)], 0.0, 0.05, _ton_wlokna(65, "wd"),
                      65, 3, subsurf=0))
    hs = lambda S_, Y_, U_, V_: 0.05 * np.clip((0.5 - S_) / 0.15, 0.0, 1.0) + 0.008
    dol = _zab_dol(-0.19, 0.55, 15, yd - 0.01)
    kls = plat_uv(SD, TS, dol, [(-0.15, 0.99), (0.2, 0.99), (0.55, 0.99)], [dol[0], (-0.17, 0.72), (-0.15, 0.99)],
                  [dol[-1], (0.55, 0.99)], hs, 0.05, _ton_wlokna(31, "wd"), 31, 3, subsurf=0)
    cz.append(lustro_siatki(kls))
    cz.append(wal(SD, TS, [(0.19, 0.47, 0.096), (0.17, 0.72, 0.096), (0.15, 0.97, 0.096)], 0.028, "w", tony=tt,
                  segm=6, ile=8))
    # 7) szerokie barki: krótka czapka z włókna na ramieniu (bez rękawa — goła łapa poniżej), frędzle na brzegu
    X = X_RAM
    pasma = [{"kat": [k, k + 6], "y": [1.6, 1.8], "ton": "wd"} for k in range(3, 360, 18)] + \
            [{"kat": [k, k + 6], "y": [1.6, 1.8], "ton": "wj"} for k in range(12, 360, 18)]
    cz.append(loft(SRG, [(X, 1.9, 0), (X, 1.82, 0), (X, 1.72, 0), (X, 1.66, 0)], [0.3, 0.35, 0.366, 0.372],
                   [0.3, 0.35, 0.366, 0.372], "w", n=2.8, segm=20, konce=("kopula", "plaski"), kopula=0.45, ile=7,
                   tony=[{"ny": [0.55, 1.0], "ton": "wj"}] + pasma + [{"ny": [-1.0, -0.6], "ton": "c"}]))
    # postrzępiony brzeg barku: zębaty pierścień włókna pod brzegiem czapki (bez wewnętrznej strony, przy tułowiu)
    dol = _zab_dol(-0.4, 1.4, 18, 1.585, amp=0.04)
    cz.append(plat_uv(SRG, T_CZ, dol, [(-0.4, 1.73), (0.5, 1.73), (1.4, 1.73)], [dol[0], (-0.4, 1.73)],
                      [dol[-1], (1.4, 1.73)], 0.0, 0.03, _ton_wlokna(37, "wd"), 37, 2, subsurf=0, bez_decymacji=True))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3900}, SD: {"kosc": "LowerTorso", "budzet": 1400},
              SRG: {"kosc": "LeftUpperArm", "budzet": 520, "para": "x"}}
    prz = ZD.KS.rzecz("klata", "Szata z Włókna Kokosa", "Coconut Fiber Robe", (350, 212, 540, 359), siatki, cz,
                      zakrywa=["UpperTorso"], przechodzi=ZD.SZATA_PRZECHODZI)
    prz["paleta"] = dict(prz["paleta"], **PF_KS)
    return prz


KN.KLATY["dzungla_kokos"] = kokos_klata


# =========================================================================== PAPUZI WRÓŻBITA — Pierzasta Szata
# Ikona (dzungla_3_mag.jpg, pole 345,361–548,527): peleryna-kamizela z rzędów zachodzących na siebie piór, tęcza
# biegnąca od rozcięcia (czerwień, pomarańcz) ku bokom (żółć, zieleń, błękit, fiolet na zewnętrznym brzegu barków);
# pióra ostro zakończone, z jaśniejszą połówką i grzbietem; szerokie rozcięcie z przodu z ciemnobrązową koszulą
# (kropkowana faktura) i cienką płową lamówką wzdłuż brzegów i dekoltu; bez rękawów, pióra spadają na ramiona.
PF_WR = dict(PF_PIORA)
# ramię (kość LeftUpperArm): rura wokół osi ramienia x = 0,86 — s 0 przód, 0,5 na zewnątrz, ±1 tył
T_RG = Tors(ys=[1.45, 1.6, 1.75, 1.88, 1.96], A=[0.352, 0.356, 0.358, 0.345, 0.3],
            B=[0.352, 0.356, 0.358, 0.345, 0.3], n=2.8, uklad=((X_RAM, 0.0, 0.0), np.eye(3).tolist()))


def _ramie_w(y):
    """Połowa szerokości (w s) wycięcia pachy na wysokości y (jak KL.pacha: elipsa o środku (0,5; 1,55))."""
    if y <= 1.37:
        return 0.0
    if y >= 1.55:
        return 0.165
    return 0.165 * math.sqrt(max(0.0, 1.0 - ((y - 1.55) / 0.18) ** 2))


def wrozbita_klata():
    ZD = _zd()
    S, SD, SRG = "Szata", "Szata_Dol", "Rekaw_Gora"
    T, TS, G = T_KA, T_SD, 0.03
    so = lambda y: float(np.interp(y, [0.955, 1.3, 1.55, 1.83], [0.055, 0.06, 0.08, 0.13]))
    bark = lambda s: float(np.interp(s, [0.13, 0.2, 0.28, 0.335, 0.5], [1.83, 1.825, 1.795, 1.745, 1.745]))
    kark = lambda s: float(np.interp(abs(s - 1.0), [0.0, 0.15, 0.335, 0.5], [1.75, 1.765, 1.8, 1.8]))
    lewa = [(so(y), y) for y in (0.955, 1.3, 1.55, 1.83)]
    dol_p = [(0.055, 0.955), (0.2, 0.955), (0.36, 0.96), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.955), (1.0, 0.95), (1.3, 0.955), (1.5, 0.965)]
    # koszula pod spodem (widać ją w rozcięciu) i cienka brązowa kamizela pod piórami
    cz = [podszewka(S, T, "b", "bd", ys=(0.96, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)]
    cz += kamizelka(S, T, lambda s, y, u, v, r: "bd", (grub_kam(G, cienko=0.025, poduszka=0.0),) * 2, lewa, dol_p,
                    dol_t, ygor=1.83, sV=0.13, nu=5, nv=6, nut=8, nvt=5, subsurf=0)
    # rzędy piór na przodzie (od dołu; wyższy rząd leży na niższym), przy pasze krótsze
    DL, ZB, W, WB = 0.3, 0.12, 0.15, 0.18
    for r, yt in enumerate((0.94, 1.07, 1.2, 1.33, 1.46, 1.58)):
        yz, yg = yt + ZB, yt + DL
        sd = (so(yz) - 0.01, 0.5 - _ramie_w(yz))
        sg = (so(min(yg, 1.83)) - 0.01, 0.5 - _ramie_w(yg))
        n = max(2, int(round((sd[1] - sd[0]) * K_S / W)))
        rz = rzad_pior(S, T, sd, sg, yt, DL, n, kolor_pior, G + 0.004 + 0.006 * r, zab=ZB, faza=r % 2, gora_y=bark)
        cz += [rz, lustro_siatki(rz)]
    # rzędy piór na plecach (skrzydła: czerwień przy środku, fiolet przy bokach)
    for r, yt in enumerate((0.94, 1.07, 1.2, 1.33, 1.45, 1.555)):
        yz, yg = yt + ZB, yt + DL
        sd = (0.5 + _ramie_w(yz), 1.5 - _ramie_w(yz))
        sg = (0.5 + _ramie_w(yg), 1.5 - _ramie_w(yg))
        n = max(2, int(round((sd[1] - sd[0]) * K_S / WB)))
        cz.append(rzad_pior(S, T, sd, sg, yt, DL, n, kolor_pior, G + 0.004 + 0.006 * r, zab=ZB, faza=r % 2,
                            gora_y=kark))
    # płowa lamówka wzdłuż rozcięcia i dekoltu (nad końcami rzędów) oraz na karku
    tt = [{"ny": [0.45, 1.0], "ton": "tj"}, {"ny": [-1.0, -0.4], "ton": "td"}]
    lam = wal(S, T, [(so(y) + 0.004, y, 0.07 + 0.035 * (y - 0.955) / 0.875) for y in (0.96, 1.2, 1.45, 1.65, 1.83)] +
              [(0.18, 1.838, 0.105)], 0.03, "t", tony=tt, segm=6, ile=14)
    cz += [lam, lustro(lam)]
    cz.append(wal(S, T, [(0.69, 1.8, 0.1), (0.85, 1.768, 0.1), (1.0, 1.755, 0.1), (1.15, 1.768, 0.1), (1.31, 1.8, 0.1)],
                  0.034, "t", tony=tt, segm=6, ile=10))
    # poły pod pasem: dwa rzędy dłuższych piór dookoła, w rozcięciu brązowa koszula
    sa = 0.075
    for r, yt in enumerate((0.47, 0.65)):
        n = int(round((2.0 - 2 * sa) * K_S / 0.2))
        cz.append(rzad_pior(SD, TS, (sa, 2.0 - sa), (sa, 2.0 - sa), yt, 0.3, n, kolor_pior, 0.008 + 0.008 * r,
                            zab=0.13, unies=0.05, faza=r % 2))
    cz.append(plat(SD, TS, *prostokat(-0.12, 0.12, 0.47, 0.93, 3), -0.02, 0.03,
                   lambda s, y, u, v, r: "b" if r == "zew" else "bd", nu=3, nv=4, subsurf=1))
    # pióra spadające na ramiona (rura wokół ramienia; od wewnątrz — przy tułowiu — bez piór)
    kolor_r = lambda s: TECZA[min(5, 3 + int(round(2.0 * (1.0 - abs(kat_s(s) - 0.5) / 0.5))))]
    cz.append(loft(SRG, [(X_RAM, 1.9, 0), (X_RAM, 1.82, 0), (X_RAM, 1.72, 0)], [0.3, 0.342, 0.35], [0.3, 0.342, 0.35],
                   "n", n=2.8, segm=16, konce=("kopula", "plaski"), kopula=0.45, ile=5,
                   tony=[{"ny": [0.5, 1.0], "ton": "nj"}, {"ny": [-1.0, -0.5], "ton": "nd"}]))
    for r, yt in enumerate((1.56, 1.7)):
        n = int(round(1.7 * 1.12 / 0.15))
        cz.append(rzad_pior(SRG, T_RG, (-0.35, 1.35), (-0.35, 1.35), yt, 0.24, n, kolor_r, 0.004 + 0.008 * r,
                            zab=0.11, unies=0.04, faza=r % 2))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 4600}, SD: {"kosc": "LowerTorso", "budzet": 1300},
              SRG: {"kosc": "LeftUpperArm", "budzet": 650, "para": "x"}}
    prz = ZD.WR.rzecz("klata", "Pierzasta Szata", "Feathered Robe", (345, 361, 548, 527), siatki, cz,
                      zakrywa=["UpperTorso"], przechodzi=ZD.SZATA_PRZECHODZI)
    prz["paleta"] = dict(prz["paleta"], **PF_WR)
    return prz


KN.KLATY["dzungla_wrozbita"] = wrozbita_klata


# =========================================================================== KAPŁAN SŁOŃCA — Szata Kapłana Słońca (epicka)
# Ikona (dzungla_3_mag.jpg, pole 325,529–570,750): złota szata do kolan; wysoki, zawinięty kołnierz za szyją; jasne
# złote klapy schodzą od szyi do medalionu; na barkach mantolet z zielonym pasem w złoty meander (brzeg skosem od barku
# do medalionu); medalion: złota gwiazda ośmioramienna z kopułą; od medalionu w dół rozcięcie z kremowym spodem,
# obramowane zielonymi pasami z meandrem; meander także u dołu i na szerokich mankietach rękawów-dzwonów ¾.
PF_KP = {}


def kaplan_slonca_klata():
    ZD = _zd()
    S, SD, SR, SRG = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora"
    T, TS, G = T_KA, T_SD, 0.06
    se = lambda y: float(np.interp(y, [0.955, 1.2, 1.44], [0.1, 0.075, 0.045]))     # brzeg rozcięcia
    sa = lambda y: 0.1 + 0.03 * float(np.clip((0.99 - y) / 0.57, 0.0, 1.0))          # rozcięcie pół

    def ton_a(s, y, u, v, r):
        if r != "zew":
            return "ad"
        return "ad" if 0.43 < kat_s(s) < 0.57 else "a"
    ton_s = lambda s, y, u, v, r: "ad" if r != "zew" else "a"
    lewa = [(se(0.955), 0.955), (se(1.2), 1.2), (0.045, 1.44), (0.075, 1.62), (0.13, 1.83)]
    dol_p = [(0.1, 0.955), (0.25, 0.955), (0.38, 0.96), (0.5, 0.965)]
    dol_t = [(0.5, 0.965), (0.7, 0.955), (1.0, 0.95), (1.3, 0.955), (1.5, 0.965)]
    pod = podszewka(S, T, "w", "c", ys=(0.98, 1.1, 1.3, 1.5, 1.7, 1.78), kopula=0.12)
    pod["tony"].append({"y": [1.52, 2.0], "ton": "c"})                               # nad medalionem ciemny dekolt
    cz = [pod]
    ps = poly_szaty(S, SD, T, TS, G, ton_a, ton_s, lewa, dol_p, dol_t, ygor=1.83, sV=0.13, sa=sa, gs=0.05,
                    nu=7, nv=9, nut=10, nvt=6, nus=18, nvs=5)
    # poły bez decymacji: pasy meandra (stałe) zjadają budżet Szata_Dol, a zdziesiątkowane poły miały krzywe narożniki
    # (narożnik przy rozcięciu „łapał” klamrę paska orka w kontroli spoczynku)
    ps[-1]["bez_decymacji"] = True
    cz += ps
    # 1) zielone pasy z meandrem przy rozcięciu (od dołu do medalionu)
    bw = 0.07
    ys_b = list(np.linspace(0.955, 1.44, 6))
    pb = pas_meandra(S, T, [(se(0.955) - 0.004, 0.955), (se(0.955) + bw, 0.955)],
                     [(se(1.44) - 0.004, 1.44), (se(1.44) + bw, 1.44)], [(se(y) - 0.004, y) for y in ys_b],
                     [(se(y) + bw, y) for y in ys_b], G - 0.006, 0.03, 15, wzdluz="v")
    cz += [pb, lustro_siatki(pb)]
    # 2) jasne klapy od szyi do medalionu
    ton_l = lambda s, y, u, v, r: "ad" if r != "zew" else ("a" if u > 0.84 else "aj")
    lp = plat(S, T, [(0.045, 1.44), (0.115, 1.44)], [(0.13, 1.83), (0.215, 1.83)],
              [(0.045, 1.44), (0.075, 1.62), (0.13, 1.83)], [(0.115, 1.44), (0.16, 1.62), (0.215, 1.83)],
              G - 0.006, 0.034, ton_l, nu=4, nv=6, subsurf=1, brzeg=0.12)
    cz += [lp, lustro_siatki(lp)]
    # 3) mantolet na barkach: z przodu od klapy do pachy, dolny brzeg skosem; zielony pas z meandrem wzdłuż brzegu
    hm = G + 0.004
    ton_m = lambda s, y, u, v, r: "ad" if r != "zew" else ("aj" if v > 0.72 else "a")
    mp = plat(S, T, [(0.115, 1.47), (0.22, 1.54), (0.335, 1.6)], [(0.215, 1.83), (0.28, 1.8), (0.335, 1.755)],
              [(0.115, 1.47), (0.16, 1.65), (0.215, 1.83)], [(0.335, 1.6), (0.335, 1.755)], hm, 0.04, ton_m,
              nu=7, nv=5, subsurf=1)
    pm = pas_meandra(S, T, [(0.115, 1.47), (0.22, 1.54), (0.335, 1.6)], [(0.13, 1.55), (0.225, 1.618), (0.335, 1.678)],
                     [(0.115, 1.47), (0.13, 1.55)], [(0.335, 1.6), (0.335, 1.678)], hm + 0.034, 0.024, 16, wzdluz="u")
    cz += [mp, lustro_siatki(mp), pm, lustro_siatki(pm)]
    # plecy: mantolet do połowy pleców, brzeg łukiem z zielonym wałkiem i złotą lamówką
    sP = 0.665
    gora = [(sP, 1.79), (0.85, 1.76), (1.0, 1.75), (1.15, 1.76), (2 - sP, 1.79)]
    dol = [(sP, 1.56), (0.8, 1.48), (1.0, 1.44), (1.2, 1.48), (2 - sP, 1.56)]
    cz.append(plat(S, T, dol, gora, [(sP, 1.56), (sP, 1.79)], [(2 - sP, 1.56), (2 - sP, 1.79)], hm, 0.04, ton_m,
                   nu=12, nv=4, subsurf=1))
    cz.append(sciezka(S, T, [(sP - 0.004, 1.57), (0.8, 1.49), (1.0, 1.45), (1.2, 1.49), (2 - sP + 0.004, 1.57)],
                      hm + 0.04, 0.032, "j", segm=6, ile=14, stala=False, tony=[{"ny": [-1.0, -0.3], "ton": "jd"}]))
    cz.append(sciezka(S, T, [(sP + 0.01, 1.62), (0.8, 1.55), (1.0, 1.51), (1.2, 1.55), (2 - sP - 0.01, 1.62)],
                      hm + 0.044, 0.013, "zj", segm=4, ile=14, stala=False))
    # 4) medalion słońca: gwiazda ośmioramienna (długie promienie w górę, w dół i na boki) i złota kopuła w pierścieniu
    ym = 1.47
    P, X, Y, N = _uklad(T, 0.0, ym)
    c = P + N * (G + 0.05)
    cz.append(gwiazda_os(S, c, X, Y, N, 0.28, 0.19, 0.1, 0.032, 0.035, "z", "zj", "zd"))
    cz.append(kula(S, tuple(np.round(c + N * 0.05, 4)), 0.135, "z", skala=(1.0, 0.6, 1.0), rot=_rot_normalna(N), segm=16,
                   n=6, tony=[{"ny": [0.3, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.55], "ton": "zd"}],
                   bez_decymacji=True))
    cz.append(SZ.luk_plaski(S, tuple(np.round(c + N * 0.045, 4)), 0.148, 0, 360, 0.026, "zd", grub=0.018, os="z",
                            ostre=False, ile=19))
    # 5) wysoki, zawinięty kołnierz za głową (złoty, ciemniejszy w środku, jasny zawinięty brzeg)
    ton_k = lambda s, y, u, v, r: "ad" if r == "wew" else ("zj" if r == "rant" and v > 0.9 else "z")
    ko = [(0.64, 1.95), (0.8, 1.985), (1.0, 1.995), (1.2, 1.985), (1.36, 1.95)]
    kd = [(0.65, 1.86), (0.8, 1.79), (1.0, 1.745), (1.2, 1.79), (1.35, 1.86)]
    cz.append(plat(S, T_KO, kd, ko, [(0.65, 1.86), (0.64, 1.95)], [(1.35, 1.86), (1.36, 1.95)], 0.0, 0.065, ton_k,
                   nu=12, nv=5, subsurf=1))
    cz.append(sciezka(S, T_KO, [(0.645, 1.88)] + ko + [(1.355, 1.88)], 0.035, 0.052, "z", segm=8, ile=18, stala=False,
                      tony=[{"ny": [0.4, 1.0], "ton": "zj"}, {"ny": [-1.0, -0.4], "ton": "zd"}]))
    # 6) poły: kremowy spód w rozcięciu, zielone pasy z meandrem przy rozcięciu i u dołu (z tyłu prosty pas)
    cz.append(plat(SD, TS, *prostokat(-0.16, 0.16, 0.43, 0.92, 4), -0.012, 0.03,
                   lambda s, y, u, v, r: "w" if r == "zew" else "ad", nu=4, nv=4, subsurf=0))
    ys_p = list(np.linspace(0.42, 0.99, 6))
    bws = 0.07
    pp = pas_meandra(SD, TS, [(sa(0.42) - 0.004, 0.42), (sa(0.42) + bws, 0.42)],
                     [(sa(0.99) - 0.004, 0.99), (sa(0.99) + bws, 0.99)], [(sa(y) - 0.004, y) for y in ys_p],
                     [(sa(y) + bws, y) for y in ys_p], 0.044, 0.03, 13, wzdluz="v")
    cz += [pp, lustro_siatki(pp)]
    s0, s1, yh = sa(0.42) + bws, 0.62, 0.42
    ph = pas_meandra(SD, TS, [(s0, yh), (0.4, yh), (s1, yh)], [(s0, yh + 0.11), (0.4, yh + 0.11), (s1, yh + 0.11)],
                     [(s0, yh), (s0, yh + 0.11)], [(s1, yh), (s1, yh + 0.11)], 0.044, 0.03,
                     int(round((s1 - s0) * K_S / 0.058)), wzdluz="u")
    cz += [ph, lustro_siatki(ph)]
    ton_pt = lambda s, y, u, v, r: "jd" if r != "zew" else ("zj" if _kom(v, 6) in (0, 4) else "j")
    cz.append(plat_uv(SD, TS, [(s1, yh), (1.0, yh), (2 - s1, yh)], [(s1, yh + 0.11), (1.0, yh + 0.11), (2 - s1, yh + 0.11)],
                      [(s1, yh), (s1, yh + 0.11)], [(2 - s1, yh), (2 - s1, yh + 0.11)], 0.044, 0.03, ton_pt, 12, 6,
                      bez_decymacji=True))
    # 7) rękawy: górny z naramiennym mantoletem (zielony brzeg), dzwon ¾ z szerokim mankietem w meander
    X = X_RAM
    cz += SZ.rekaw_gora(SRG, "a", "aj", "ad")
    cz.append(loft(SRG, [(X, 1.9, 0), (X, 1.84, 0), (X, 1.78, 0), (X, 1.745, 0)], [0.305, 0.355, 0.36, 0.362],
                   [0.305, 0.355, 0.36, 0.362], "a", n=2.8, segm=18, konce=("kopula", "plaski"), kopula=0.45, ile=0,
                   tony=[{"ny": [0.5, 1.0], "ton": "aj"}, {"y": [1.74, 1.785], "ton": "j", "bez_konca": True},
                         {"y": [1.785, 1.8], "ton": "zj", "bez_konca": True}, {"ny": [-1.0, -0.5], "ton": "jd"}]))
    X0 = 0.875
    cz.append(loft(SR, [(X0, 1.47, 0), (X0, 1.36, 0), (X0, 1.24, 0), (X0, 1.14, 0)], [0.3, 0.318, 0.36, 0.405],
                   [0.3, 0.318, 0.36, 0.405], "a", n=2.4, segm=18, konce=("kopula", "plaski"), kopula=0.25, ile=8,
                   tony=[{"ny": [0.6, 1.0], "ton": "aj"}, {"ny": [-1.0, -0.6], "ton": "ad"}]))
    cz.append(mankiet_meandra(SR, X0, 1.2, 1.04, 0.44))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 3100}, SD: {"kosc": "LowerTorso", "budzet": 2300},
              SR: {"kosc": "LeftLowerArm", "budzet": 720, "para": "x"},
              SRG: {"kosc": "LeftUpperArm", "budzet": 450, "para": "x"}}
    prz = ZD.KP.rzecz("klata", "Szata Kapłana Słońca", "Sun Priest Robe", (325, 529, 570, 750), siatki, cz,
                      **ZD.SZATA_KW)
    prz["paleta"] = dict(prz["paleta"], **PF_KP)
    return prz


KN.KLATY["dzungla_kaplan_slonca"] = kaplan_slonca_klata


# =========================================================================== plansza zbiorcza czterech klat
ZESTAWY_DZUNGLA_MAG = ("dzungla_influencer", "dzungla_kokos", "dzungla_wrozbita", "dzungla_kaplan_slonca")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "zbiorcza":
        with KN._Przelacz():
            KN.zbiorcza([a for a in sys.argv[2:] if not a.startswith("--")] or list(ZESTAWY_DZUNGLA_MAG),
                        "_zbiorcza_dzungla_mag")
