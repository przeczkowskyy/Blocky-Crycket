# -*- coding: utf-8 -*-
"""KLATY NOWE — klatki piersiowe zbroi (slot Chest) od nowa, wierniej ikonom (D-251, Karol 7.12.2026).
Status: propozycja — pilot 2 sztuk do akceptacji Karola: Kamizelka Ratunkowa z Korków (bagno_flisak, zwykła)
i Szata Kapłana Zaćmienia (legenda_kaplan_zacmienia, legenda).

Czym różni się od szablonu `Kirys` (zbroje_gladkie_szablony.py): tam klata to jedna zamknięta „beczka” z superelipsy
z cienkimi żyłkami i guzami na wierzchu. Tu klata to UBRANIE z warstw:

1. Powierzchnia odniesienia `Tors` — przekrój tułowia kota (superelipsa A, B, n w funkcji wysokości y) z parametrem
   s wzdłuż obwodu (0 = środek przodu, ±0,5 = boki, ±1 = środek pleców). Punkt (s, y, h) leży h studa nad
   powierzchnią wzdłuż normalnej — tak samo opisujemy płaty, paski, szwy i ozdoby.
2. Płat (`plat`) — kawałek materiału z GRUBOŚCIĄ, wycięty z powierzchni po konturze z ikony: cztery brzegi (dół,
   góra, lewy, prawy) jako łamane w (s, y), środek siatki z płata Coonsa. Dekolt, rozcięcie z przodu, pachy (wycięcie
   pod ramię), rąbek, poły — to brzegi płatów, nie linie namalowane na bryle. Płat to zamknięta bryła (zewnętrzna,
   wewnętrzna strona i rant), wygładzona Subdivision → miękkie, grube, kreskówkowe krawędzie.
3. Warstwy jako osobne płaty jeden na drugim (podszewka / koszula pod spodem, kamizelka, paski, lamówki, płaty
   peleryny), każda z własnym odsunięciem h i grubością.
4. Detal w bryle: korki, klamry, szlufki, przeszycia, emblematy w niskim reliefie — bryły obrotowe i lofty
   (bronie_gladkie_blender) położone na powierzchni wierzchniej warstwy; położenie z plam koloru ikony.
5. Kolory z palety zestawu (2–3 tony na materiał): ton ściany zależy od roli (wierzch / spód / rant) i miejsca.
6. Ruch: tułów kota pochyla się w biegu do 15° względem bioder (oś stawu y = 1,0), głowa odchyla się do 12°, ramię
   wychodzi z barku na 153° w ataku — stąd: dół przodu wysunięty przed pas albo uniesiony, tył kołnierza niżej
   (głowa opada w tył), pachy wycięte, przy bokach cienko. Kontrola: przenikanie ciała (zbroje_gladkie.kontrola)
   i zbroi z resztą zestawu (`kontrola_warstw`: klata × pas, buty, rękawice, hełm — klatka po klatce).

Wynik ma ten sam interfejs co zestawy Pawła (`Zestaw.rzecz("klata", …)`, siatki przypięte do kości, `zakrywa`),
więc późniejsze wdrożenie przez zbroje_gladkie_roblox.py nie wymaga zmian. Pilot zapisuje wszystko do
swiat/postacie/wynik/klaty_nowe/ (wyniki Pawła w wynik/zbroje_gladkie/ zostają nietknięte).

    python -B swiat/postacie/klaty_nowe.py buduj <zestaw>        # Blender: GLB całego zestawu z nową klatą + rendery
    python -B swiat/postacie/klaty_nowe.py klata <zestaw>        # szybko: przebudowa samej klaty + rendery
    python -B swiat/postacie/klaty_nowe.py kontrola <zestaw>     # przenikanie ciała 7 ras + kolizje z resztą zestawu
    python -B swiat/postacie/klaty_nowe.py plansza <zestaw>      # plansza: ikona | stary | nowy 4 widoki | kot
    python -B swiat/postacie/klaty_nowe.py zbiorcza              # plansza zbiorcza pilota
    python -B swiat/postacie/klaty_nowe.py wszystko <zestaw>
    python -B swiat/postacie/klaty_nowe.py wdroz plan|wgraj|wstaw <zestaw>   # do gry: tylko klata (skrypt Pawła)

JAK DODAĆ NOWĄ KLATĘ (seria; jedna klata ≈ 25–40 min, Blender ok. 10 s, pełna kontrola ok. 6–8 min):
 1. Ikona: `ikona` (pole w arkuszu) z zestawu Pawła; rozpisz krój — co jest dekoltem, rozcięciem, kołnierzem, pachą,
    dołem; jakie warstwy (koszula pod spodem, kamizelka/szata, mantolet, paski); jaki detal 3D (guziki, klamry, korki,
    emblemat) i gdzie (plamy koloru); 2–3 tony na materiał z palety zestawu (+ słownik dopisanych tonów, PF_KLATA).
 2. Seria: kod w osobnym module `swiat/postacie/klaty_nowe_<seria>.py` (wczytuje go `_dolacz_serie`;
    `from swiat.postacie import klaty_nowe as KN`, wpis `KN.KLATY[...]`), nie w tym pliku.
    Funkcja `<zestaw>_klata()` na wzór flisak_klata() (kamizelka blisko ciała) albo kaplan_klata() (szata z poły pod
    pasem, rękawami i naramiennikiem) i wpis `KLATY["<zestaw>"] = …`. Kolejność części: (a) bryła pod spodem
    (loft z T.przekroj − 0,012, płaskie dno ≥ 0,96, kopula ≤ 0,02) — zasłania schowany tułów w dekolcie i pachach;
    (b) płaty `plat` (lewa połowa przodu + `lustro_siatki`, plecy osobno, pacha wycięta `elipsa_sy`);
    (c) paski `prostokat` + `plat`, lamówki/wałki `sciezka`, klamry `ramka_klamry`, emblemat `plaskorzezba` +
    SZ.luk_plaski, guzy/korki `walec_obly` albo `kula`; (d) siatki na innych kościach (poły — LowerTorso, rękawy —
    Paweł: SZ.rekaw/SZ.rekaw_gora, naramiennik — Tors z `uklad` na LeftUpperArm) z parą „x”/„y180”.
    Interfejs bez zmian: `<Zestaw>.rzecz("klata", nazwa, ang., pole_ikony, siatki, części, …, zakrywa=[…])`.
 3. `python -B swiat/postacie/klaty_nowe.py buduj <zestaw>` (pierwszy raz: cały zestaw), potem `klata <zestaw>`.
    Ocena: jeden odczyt %TEMP%/klaty_nowe_rendery/<zestaw>_przeglad.jpg (ikona, 4 widoki, kot) — najwyżej 3 rundy.
 4. `kontrola <zestaw>` → ciało 7 ras (ZG.kontrola, porównaj ze starą klatą z wynik/zbroje_gladkie/<z>_kontrola.json)
    i warstwy (`kontrola_warstw`); cel: spoczynek czysto, idle/chód/atak bez nowych par > 0,06 ponad starą klatę.
 5. `plansza <zestaw>` (bierze zapisaną kontrolę) i na końcu `zbiorcza <zestaw> <zestaw> …`.
 Pułapki: kot ma wielką głowę (x ±0,85, z ±0,75 od y 1,85) — nic nad barkami, kołnierz tylko za głową i szeroko,
 żeby wystawał zza niej z przodu; `T.przekroj` zwraca (a, b, n, zc); Decimate do budżetu postrzępia granice tonów —
 tony zmieniaj na krawędziach kolumn/wierszy płata (u, v), nie plamami; długie lamówki `stala=False`, krótkie szwy
 zostają; ciężkie detale (pory korka, nity w rzędach) zjadają budżet 5000 trójkątów.

Liczby z pilota (żeby nie powtarzać rund): pas Pawła y 0,665–0,875 (A 0,845, B 0,735, n 6 — narożniki wystają);
dół klaty z przodu ≥ 0,935, lekko rozchylony (B ≈ 0,72; pełniejsze narożniki łapią udo w chodzie), z tyłu ≈ 0,93
(niżej nasada ogona, wyżej widać spodenki nad pasem); boki dołu wąsko (A ≈ 0,75 — spodenki 0,69, mankiet rękawicy
wisi przy biodrze); bryła pod spodem z płaskim dnem nie niżej niż 0,96; barki z przodu ≤ 1,825 (głowa przechyla się
w ataku), góra pleców ≤ 1,8 (głowa odchyla się w tył); pacha wycięta do y ≈ 1,37. Naramiennik na
kości ramienia w ataku maga wchodzi w tułów jak gołe ramię (stary i nowy podobnie). Zamierzone nachodzenie części
(szew rękawa, pas na szacie, dłoń przy biodrze) — WARSTWY_ZAMIERZONE.
"""
import json
import math
import os
import shutil
import sys
import tempfile

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

import numpy as np  # noqa: E402

from swiat.postacie import zbroje_gladkie as ZG  # noqa: E402
from swiat.postacie import zbroje_gladkie_szablony as SZ  # noqa: E402

loft, stozek, kula, klejnot, lustro = ZG.loft, ZG.stozek, ZG.kula, ZG.klejnot, ZG.lustro

WYNIK = os.path.join(TU, "wynik", "klaty_nowe")
CACHE = os.path.join(tempfile.gettempdir(), "klaty_nowe_rendery")
SKRYPT = os.path.join(TU, "klaty_nowe_blender.py")
PLANSZE_PAWLA = os.path.join(TU, "wynik", "zbroje_gladkie")
PROG = 0.06                       # próg przenikania (jak pula_wojownika_stroje.PROG)
K_S = 2.45                        # ok. studa na jednostkę s (połowa obwodu tułowia) — do odległości w (s, y)

# ujęcia samej klaty i kota (rasa, klip, kadr)
UJECIA_KLATY = (("przod", (0.0, 0.12, 1.0)), ("bok", (1.0, 0.12, 0.05)), ("tyl", (-0.05, 0.16, -1.0)),
                ("34", (0.62, 0.3, 1.0)))
UJECIA_KOTA = (("czlowiek", "idle", "przod"), ("czlowiek", "idle", "tyl34"), ("czlowiek", "atak", "bohater"),
               ("ork", "idle", "bohater"), ("elf", "chod", "bok"), ("demon", "idle", "tyl"))
KADRY = dict(ZG.KADRY, bok=(1.0, 0.12, 0.06), tyl=(-0.2, 0.18, -1.0))


# =========================================================================== powierzchnia odniesienia tułowia
class Tors:
    """Przekrój tułowia w funkcji wysokości: superelipsa |x/A|^n + |(z−zc)/B|^n = 1. Parametr s wzdłuż obwodu
    (długość łuku): 0 = środek przodu, +0,5 = lewy bok (+X), ±1 = środek pleców, −0,5 = prawy bok."""

    def __init__(self, ys, A, B, n=3.4, zc=0.0, uklad=None):
        """uklad = (O, R): powierzchnia w układzie lokalnym (oś y wzdłuż kończyny, przód s = 0 wzdłuż z) —
        punkt świata = O + R @ p (kolumny R: kierunki lokalnych osi x, y, z w świecie kota)."""
        from scipy.interpolate import PchipInterpolator
        self.uklad = None if uklad is None else (np.array(uklad[0], float), np.array(uklad[1], float))
        k = len(ys)
        n = n if isinstance(n, (list, tuple)) else [n] * k
        zc = zc if isinstance(zc, (list, tuple)) else [zc] * k
        self._f = PchipInterpolator(np.array(ys, float), np.column_stack([A, B, n, zc]).astype(float),
                                    extrapolate=True)
        self._tab = {}

    def przekroj(self, y):
        a, b, n, zc = self._f(y)
        return float(a), float(b), float(n), float(zc)

    def _tabela(self, y):
        k = round(float(y), 4)
        t = self._tab.get(k)
        if t is None:
            a, b, n, zc = self.przekroj(k)
            th = np.linspace(0.0, math.pi, 1201)
            x = a * np.abs(np.sin(th)) ** (2.0 / n)
            c = np.cos(th)
            z = zc + b * np.sign(c) * np.abs(c) ** (2.0 / n)
            L = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))])
            t = (L / L[-1], x, z)
            if len(self._tab) > 20000:
                self._tab.clear()
            self._tab[k] = t
        return t

    def _p0(self, s, y):
        s = ((np.asarray(s, float) + 1.0) % 2.0) - 1.0
        y = np.broadcast_to(np.asarray(y, float), s.shape)
        P = np.zeros(s.shape + (3,))
        for i in np.ndindex(s.shape):
            ss, xx, zz = self._tabela(y[i])
            a = abs(s[i])
            P[i] = (math.copysign(float(np.interp(a, ss, xx)), s[i] if s[i] != 0 else 1.0), y[i],
                    float(np.interp(a, ss, zz)))
        if self.uklad is not None:
            O, R = self.uklad
            P = O + P @ R.T
        return P

    def punkt(self, s, y, h=0.0):
        """Punkt(y) na wysokości y, obwodzie s i odsunięciu h wzdłuż normalnej (tablice numpy albo liczby)."""
        P, N = self.punkt_i_normalna(s, y)
        h = np.asarray(h, float)
        return P + N * h[..., None] if h.ndim else P + N * float(h)

    def punkt_i_normalna(self, s, y, e=2e-3):
        s = np.asarray(s, float)
        y = np.asarray(y, float)
        s, y = np.broadcast_arrays(s, y)
        P = self._p0(s, y)
        Ps = self._p0(s + e, y) - self._p0(s - e, y)
        Py = self._p0(s, y + e) - self._p0(s, y - e)
        N = np.cross(Ps, Py)
        N /= np.maximum(np.linalg.norm(N, axis=-1), 1e-12)[..., None]
        return P, N

    def p(self, s, y, h=0.0):
        """Jeden punkt jako krotka (do loftów i brył)."""
        return tuple(round(float(v), 4) for v in self.punkt(float(s), float(y), h))

    def s_z_x(self, x, y, tyl=False):
        """s punktu o danym x na przodzie (albo na plecach) przekroju na wysokości y."""
        ss, xx, zz = self._tabela(y)
        a = abs(float(x))
        pol = len(ss) // 2
        if tyl:
            s = float(np.interp(a, xx[pol:][::-1], ss[pol:][::-1]))
        else:
            s = float(np.interp(a, xx[:pol + 1], ss[:pol + 1]))
        return math.copysign(s, x if x != 0 else 1.0)


# =========================================================================== płat ubrania z grubością
def _przepróbkuj(pkt, uu):
    """Łamana (s, y) → punkty dla parametrów uu ∈ [0, 1] (długość łuku w metryce (s·K_S, y))."""
    P = np.array(pkt, float)
    d = np.hypot(np.diff(P[:, 0]) * K_S, np.diff(P[:, 1]))
    L = np.concatenate([[0.0], np.cumsum(d)])
    t = L / max(L[-1], 1e-9)
    return np.column_stack([np.interp(uu, t, P[:, 0]), np.interp(uu, t, P[:, 1])])


def gesto_brzeg(n, brzeg=0.06):
    """Parametry 0..1 z gęstszymi wierszami przy brzegach (podpórki dla Subdivision: rant zostaje wyraźny)."""
    if n <= 3:
        return np.linspace(0.0, 1.0, n)
    srodek = np.linspace(brzeg, 1.0 - brzeg, n - 2)
    return np.concatenate([[0.0], srodek, [1.0]])


def coons(dol, gora, lewa, prawa, nu, nv, brzeg_u=0.06, brzeg_v=0.06):
    """Siatka (nu × nv) punktów (s, y) z płata Coonsa rozpiętego na czterech łamanych: dol i gora od lewej do
    prawej, lewa i prawa od dołu do góry (narożniki wspólne)."""
    uu = gesto_brzeg(nu, brzeg_u)
    vv = gesto_brzeg(nv, brzeg_v)
    Bd, Bg = _przepróbkuj(dol, uu), _przepróbkuj(gora, uu)
    Ll, Lp = _przepróbkuj(lewa, vv), _przepróbkuj(prawa, vv)
    P00, P10, P01, P11 = Bd[0], Bd[-1], Bg[0], Bg[-1]
    U = uu[:, None, None]
    V = vv[None, :, None]
    G = ((1 - V) * Bd[:, None, :] + V * Bg[:, None, :] + (1 - U) * Ll[None, :, :] + U * Lp[None, :, :]
         - ((1 - U) * (1 - V) * P00 + U * (1 - V) * P10 + (1 - U) * V * P01 + U * V * P11))
    return G, uu, vv


def plat(siatka, T, dol, gora, lewa, prawa, h, grub, ton, nu=10, nv=8, subsurf=1, brzeg=0.06, **kw):
    """Płat ubrania z grubością na powierzchni T: kontur z czterech łamanych (s, y) (zob. coons), wewnętrzna
    strona h nad powierzchnią, zewnętrzna h + grub. h, grub: liczba albo funkcja (s, y, u, v) → tablica.
    ton(s, y, u, v, rola) → klucz palety; rola: "zew" (wierzch), "wew" (spód), "rant" (brzeg).
    Zwraca część typu „siatka” (zamknięta bryła: wierzch, spód i rant)."""
    G, uu, vv = coons(dol, gora, lewa, prawa, nu, nv, brzeg, brzeg)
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


def lustro_siatki(cz):
    """Kopia części „siatka” odbita w X (druga strona kota)."""
    c = dict(cz)
    c["v"] = [[-p[0], p[1], p[2]] for p in cz["v"]]
    c["f"] = [list(f[::-1]) for f in cz["f"]]
    return c


def odbij(cz):
    return lustro_siatki(cz) if cz["typ"] == "siatka" else lustro(cz)


def prostokat(s0, s1, y0, y1, n=2):
    """Cztery brzegi prostokąta w (s, y) dla `plat`."""
    ds = [s0 + (s1 - s0) * i / (n - 1.0) for i in range(n)]
    return ([(s, y0) for s in ds], [(s, y1) for s in ds], [(s0, y0), (s0, y1)], [(s1, y0), (s1, y1)])


def elipsa_sy(srodek, rs, ry, k0, k1, ile=9):
    """Łuk elipsy w (s, y) (kąty w stopniach, 0 = +s, 90 = +y)."""
    return [(srodek[0] + rs * math.cos(math.radians(k0 + (k1 - k0) * i / (ile - 1.0))),
             srodek[1] + ry * math.sin(math.radians(k0 + (k1 - k0) * i / (ile - 1.0)))) for i in range(ile)]


# =========================================================================== detale w bryle
def walec_obly(siatka, srodek, r, wys, ton, jasny=None, ciemny=None, segm=8, rot=(0, 0, 0), skos=0.25, **kw):
    """Walec o zaokrąglonych krawędziach (korek, guzik, nit) wzdłuż osi Y przed obrotem `rot`."""
    h = wys / 2.0
    e = min(r, h) * skos
    prof = [[0.0, -h], [r - e, -h], [r, -h + e], [r, h - e], [r - e, h], [0.0, h]]
    tt = []
    if jasny:
        tt.append({"ny": [0.55, 1.0], "ton": jasny})
    if ciemny:
        tt.append({"ny": [-1.0, -0.55], "ton": ciemny})
    cz = {"typ": "obrot", "siatka": siatka, "profil": [[round(a, 4), round(b, 4)] for a, b in prof],
          "srodek": [round(v, 4) for v in srodek], "skala": [1, 1, 1], "rot": list(rot), "segm": segm, "ton": ton,
          "tony": tt, "kropki": [], "bez_decymacji": True}
    cz.update(kw)
    return cz


def sciezka(siatka, T, punkty_sy, h, r, ton, segm=5, ile=0, plaska=None, stala=True, **kw):
    """Wypukła linia po powierzchni (szew, sznurek, lamówka): łamana (s, y) na odsunięciu h, promień r.
    stala=False: długa lamówka może iść do budżetu (Decimate), krótkie szwy zostają nietknięte."""
    pts = [T.p(s, y, h) for s, y in punkty_sy]
    b = r if plaska is None else r * plaska
    if stala:
        kw["bez_decymacji"] = True
    return loft(siatka, pts, r, b, ton, segm=segm, kopula=0.6, ile=ile or max(4, len(pts)), **kw)


def _uklad(T, s, y):
    """Punkt i lokalny układ powierzchni w (s, y): (P, X wzdłuż obwodu, Y w górę po powierzchni, N normalna)."""
    P, N = T.punkt_i_normalna(float(s), float(y))
    X = T.punkt(float(s) + 0.01, float(y)) - T.punkt(float(s) - 0.01, float(y))
    X /= np.linalg.norm(X)
    Y = np.cross(N, X)
    return P, X, Y, N


def rama(siatka, c, X, Y, N, szer, wys, pret, gl, ton, ton_rant=None, subsurf=1, **kw):
    """Prostokątna rama (klamra, sprzączka, oczko) o środku c w płaszczyźnie (X, Y), grubość `gl` wzdłuż N:
    16 wierzchołków, 16 czworokątów, wygładzona Subdivision (zaokrąglone pręty)."""
    V = []
    for d in (0.0, gl):
        for w, h in ((szer / 2, wys / 2), (szer / 2 - pret, wys / 2 - pret)):
            for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                V.append(c + X * dx * w + Y * dy * h + N * d)
    zo, zi, wo, wi = 0, 4, 8, 12              # tył: zewnętrzny, wewnętrzny; przód: zewnętrzny, wewnętrzny
    F, Tn = [], []
    for k in range(4):
        k2 = (k + 1) % 4
        F += [[wo + k, wo + k2, wi + k2, wi + k], [zo + k2, zo + k, zi + k, zi + k2],
              [zo + k, zo + k2, wo + k2, wo + k], [zi + k2, zi + k, wi + k, wi + k2]]
        Tn += [ton, ton_rant or ton, ton_rant or ton, ton_rant or ton]
    cz = {"typ": "siatka", "siatka": siatka, "v": np.round(np.array(V), 4).tolist(), "f": F, "t": Tn,
          "subsurf": subsurf}
    cz.update(kw)
    return cz


def ramka_klamry(siatka, T, s, y, h, szer, wys, r, ton, jasny=None, kolec=True):
    """Klamra: rama (rama()) na powierzchni w punkcie (s, y), odsunięta o h, z kolcem przez środek."""
    P, X, Y, N = _uklad(T, s, y)
    c = P + N * h
    cz = [rama(siatka, c, X, Y, N, szer, wys, r * 1.6, r * 1.4, jasny or ton, ton)]
    if kolec:
        a = c - Y * wys * 0.42 + N * r * 0.9
        b = c + Y * wys * 0.12 + N * r * 1.2
        cz.append(loft(siatka, [tuple(np.round(a, 4)), tuple(np.round(b, 4))], r * 0.6, r * 0.6, ton, segm=4,
                       kopula=0.9, bez_decymacji=True))
    return cz


def plaskorzezba(siatka, T, s, y, h, r, ton, grub=0.025, segm=16, **kw):
    """Płaski krążek (emblemat, tarcza) przyklejony do powierzchni w punkcie (s, y)."""
    P, N = T.punkt_i_normalna(float(s), float(y))
    c = P + N * (h + grub * 0.3)
    rx = math.degrees(math.atan2(math.hypot(N[0], N[2]), N[1]))     # oś Y obrotu → normalna (pochylenie)
    ry = math.degrees(math.atan2(N[0], N[2]))
    prof = [[0.0, -grub / 2], [r * 0.9, -grub / 2], [r, -grub * 0.2], [r, grub * 0.2], [r * 0.88, grub / 2],
            [0.0, grub / 2 + 0.004]]
    cz = {"typ": "obrot", "siatka": siatka, "profil": prof, "srodek": [round(v, 4) for v in c], "skala": [1, 1, 1],
          "rot": [round(rx, 3), round(ry, 3), 0.0], "segm": segm, "ton": ton, "tony": [], "kropki": [],
          "bez_decymacji": True}
    cz.update(kw)
    return cz


# =========================================================================== zestawy z podmienioną klatą
KLATY = {}            # id zestawu -> funkcja() -> przedmiot „klata” (ten sam interfejs co u Pawła)


def _dolacz_serie():
    """Moduły serii `klaty_nowe_<seria>.py` (8.12.2026: osobny plik na agenta/krainę, bez edycji tego modułu) robią
    `from swiat.postacie import klaty_nowe as KN` i wpisują `KN.KLATY["<zestaw>"] = <zestaw>_klata`."""
    import importlib
    if __name__ == "__main__":           # uruchomiony jako skrypt: moduły serii mają dostać TEN SAM słownik KLATY
        sys.modules.setdefault("swiat.postacie.klaty_nowe", sys.modules[__name__])
    for n in sorted(os.listdir(TU)):
        if n.startswith("klaty_nowe_") and n.endswith(".py") and n != "klaty_nowe_blender.py":
            importlib.import_module("swiat.postacie." + n[:-3])


def _zarejestruj():
    _dolacz_serie()
    ZG._dolacz()
    for zid, fn in KLATY.items():
        if zid in ZG.ZESTAWY and not getattr(ZG.ZESTAWY[zid], "_klata_nowa", False):
            stary = ZG.ZESTAWY[zid]

            def nowy(stary=stary, fn=fn):
                z = stary()
                nowa = fn()
                z["przedmioty"] = [nowa if p["rzecz"] == "klata" else p for p in z["przedmioty"]]
                z["podpis"] = "Klata od nowa (D-251, pilot): ikona | stary | nowy | kot w całym zestawie"
                return z
            nowy._klata_nowa = True
            nowy._stary = stary
            ZG.ZESTAWY[zid] = nowy


class _Przelacz:
    """Na czas polecenia: wyniki i rendery zbroje_gladkie.py idą do wynik/klaty_nowe (pliki Pawła nietknięte)."""

    def __enter__(self):
        self.stare = (ZG.WYNIK, ZG.CACHE, ZG.SKRYPT, ZG.KADRY)
        ZG.WYNIK, ZG.CACHE, ZG.SKRYPT, ZG.KADRY = WYNIK, CACHE, SKRYPT, KADRY
        os.makedirs(WYNIK, exist_ok=True)
        os.makedirs(CACHE, exist_ok=True)
        _zarejestruj()
        return self

    def __exit__(self, *a):
        ZG.WYNIK, ZG.CACHE, ZG.SKRYPT, ZG.KADRY = self.stare
        # arkusze ikon lasu (las_*_ikony.png) skleja przy wczytaniu zbroje_gladkie_las* do ZG.WYNIK — zostają (w .gitignore):
        # 8.12.2026 dwa procesy serii naraz — kasowanie w jednym psuło odczyt ikony w drugim


def _ujecia_klaty(prz):
    prz["ujecia"] = [{"nazwa": "czesc", "kamera": (0.45, 0.25, 1.0)}] + [
        {"nazwa": n, "kamera": k} for n, k in UJECIA_KLATY]
    return prz


def buduj(zestaw_id, tmp, tylko_klata=False, koty=True):
    """GLB zestawu z nową klatą (albo samej klaty, gdy reszta już zbudowana) + rendery klaty i kota."""
    z = ZG.opis_zestawu(zestaw_id)
    prz = [ZG._uzupelnij(p) for p in z["przedmioty"]]
    klata = next(p for p in prz if p["rzecz"] == "klata")
    _ujecia_klaty(klata)
    budowane = [klata] if tylko_klata else prz
    ZG._blender({"wyj": WYNIK, "tmp": tmp, "zbroje": [{k: v for k, v in p.items() if k != "efekty"}
                                                       for p in budowane]}, tmp)
    with open(os.path.join(tmp, "zbroje_wynik.json"), encoding="utf-8") as f:
        wynik = json.load(f)
    for p in budowane:
        for u in p["ujecia"]:
            src = os.path.join(tmp, "%s_%s.png" % (p["id"], u["nazwa"]))
            if os.path.isfile(src):
                shutil.copyfile(src, os.path.join(CACHE, os.path.basename(src)))
        if p.get("efekty"):
            with open(os.path.join(WYNIK, p["id"] + "_efekty.json"), "w", encoding="utf-8", newline="\n") as f:
                json.dump(p["efekty"], f, ensure_ascii=False, indent=1)
    sciezka_tr = os.path.join(WYNIK, zestaw_id + "_trojkaty.json")
    tr = {}
    if os.path.isfile(sciezka_tr):
        with open(sciezka_tr, encoding="utf-8") as f:
            tr = json.load(f)
    tr.update({i: w["trojkaty"] for i, w in wynik.items()})
    with open(sciezka_tr, "w", encoding="utf-8", newline="\n") as f:
        json.dump(tr, f, ensure_ascii=False, indent=1)
    print("trójkąty klaty:", tr.get(klata["id"]), "razem", sum(tr.get(klata["id"], {}).values()))
    if koty:
        ZG.rendery_kota(z, prz, tmp, ujecia=UJECIA_KOTA)
    return wynik


# =========================================================================== kontrola: klata × reszta zestawu
# Pary siatek, które z założenia na siebie nachodzą — liczone osobno, nie jako błąd (nazwa siatki bez „ (P)”):
#   szew        — części jednej szaty zszyte ze sobą (rękaw górny z dolnym, szata z dołem szaty)
#   pod spodem  — jedno z założenia pod drugim (pas na szacie, dzwon rękawa na mankiecie rękawicy)
#   ręka przy boku — dłoń i przedramię kota wiszą przy biodrze: mankiet rękawicy Pawła sam wchodzi w biodro gołego
#                 kota (do 0,19 studa w spoczynku), więc każda klata okrywająca biodro z nim się styka
WARSTWY_ZAMIERZONE = (
    ("szew", ("Rekaw", "Rekaw_Gora")), ("szew", ("Rekaw_Gora", "Szata")), ("szew", ("Szata", "Szata_Dol")),
    ("pod spodem", ("Szata_Dol", "Pas")), ("pod spodem", ("Rekaw", "Rekawica")),
    ("ręka przy boku", ("Klata", "Rekawica")), ("ręka przy boku", ("Szata", "Rekawica")),
    ("ręka przy boku", ("Szata_Dol", "Rekawica")), ("ręka przy boku", ("Szata_Dol", "Rekaw")),
    ("ręka przy boku", ("Rekaw", "Szata")),
)
KLIPY_WYMAGANE = ("idle", "chod", "atak")      # zlecenie: spoczynek oraz chód i atak; bieg, skok, spadanie — informacyjnie


def _krotka(nazwa):
    return nazwa.split("/")[-1].replace(" (P)", "")


def _zamierzone(a, b):
    para = {_krotka(a), _krotka(b)}
    for etykieta, (x, y) in WARSTWY_ZAMIERZONE:
        if para == {x, y}:
            return etykieta
    return None


def kontrola_warstw(zestaw_id, rasy=None, krok_klatek=2, wypisz=True):
    """Kolizje siatek klaty z siatkami innych przedmiotów zestawu (pas, buty, rękawice, hełm) i między siatkami
    klaty na różnych kościach (naramiennik × szata), klatka po klatce w klipach świata i ataku (jak kontrola ciała).
    Miara: głębokość próbek powierzchni jednej siatki w bryłach drugiej, każdy dodatni wynik potwierdzony liczbą
    nawinięć. W ruchu — przyrost ponad spoczynek i ponad to, jak głęboko gołe klocki tych dwóch kości wchodzą w siebie
    w tej klatce (strój ma nie pogarszać, jak w kontroli ciała Pawła). Pary z WARSTWY_ZAMIERZONE osobno.
    Wynik: {rasa: {"spoczynek": [(A, B, głęb.)], "ruch": [(A, B, głęb., klip:klatka)],
    "zamierzone": {etykieta: największa głębokość}}} — liczy się > PROG."""
    from swiat.postacie import pula_wojownika_stroje as S
    z = ZG.opis_zestawu(zestaw_id)
    prz = [ZG._uzupelnij(p) for p in z["przedmioty"]]
    pw = {p["id"]: ZG.powloki(p) for p in prz}
    klata = next(p["id"] for p in prz if p["rzecz"] == "klata")
    sr = {k: np.array(v, float) for k, v in ZG.srodki().items()}
    pary = []
    for A in pw[klata]:
        for pid, lista in pw.items():
            for B in lista:
                if B is A or A.kosc == B.kosc and pid == klata:
                    continue
                if pid == klata and (B.nazwa, A.nazwa) in [(a.nazwa, b.nazwa) for a, b in pary]:
                    continue
                pary.append((A, B))
    probki, skrzynki = {}, {}
    for O in [x for l in pw.values() for x in l]:
        probki[O.nazwa] = np.concatenate([b[1] for b in O.bryly])
        skrzynki[O.nazwa] = (np.min([b[3] for b in O.bryly], axis=0), np.max([b[4] for b in O.bryly], axis=0))
    wynik = {}
    for rasa in rasy or S.RASY:
        p, wszystkie, _s = S.scena(rasa, [])
        rdzen = S._rdzen(wszystkie)
        pkt_rdz = {k: S._punkty(b) for k, b in rdzen.items()}
        W0 = S.KM._fk(p, {})

        def miejsce(W, O):
            R, t = W[O.kosc]
            R = np.array(R, float)
            return R, R @ (sr[O.kosc] - np.array(W0[O.kosc][1], float)) + np.array(t, float)

        def golas(W, ka, kb):
            """Jak głęboko gołe klocki-rdzenie dwóch kości wchodzą w siebie (w obie strony)."""
            g = 0.0
            for k1, k2 in ((ka, kb), (kb, ka)):
                if k1 in rdzen and k2 in rdzen:
                    Q = S._swiat(W, k1, pkt_rdz[k1])
                    g = max(g, float(S._glebokosc(rdzen[k2], S._lokalnie(W, k2, Q)).max()))
            return g

        def glebokosci(W):
            g = {}
            for A, B in pary:
                for X, Y in ((A, B), (B, A)):
                    Ra, ca = miejsce(W, X)
                    Rb, cb = miejsce(W, Y)
                    Ql = ((probki[X.nazwa] @ Ra.T + ca) - cb) @ Rb
                    lo, hi = skrzynki[Y.nazwa]
                    m = np.all((Ql >= lo) & (Ql <= hi), axis=1)
                    v = -1.0
                    if m.any():
                        # każdy dodatni wynik potwierdzony skrzynką bryły i liczbą nawinięć (Powloka.glebokosc
                        # potwierdza tylko > 0,2, a znak z normalnej najbliższej próbki myli się przy cienkich płatach)
                        v = float(ZG._glebokosc_pewna(Y, Ql[m]).max())
                    g[(X.nazwa, Y.nazwa)] = v
            return g
        g0 = glebokosci(W0)
        spocz, zam = [], {}
        for (a, b), v in g0.items():
            e = _zamierzone(a, b)
            if e:
                zam[e] = max(zam.get(e, 0.0), round(v, 3))
            elif v > PROG:
                spocz.append((a, b, round(v, 3)))
        ruch = {}
        for kl in p.klipy:
            if kl.nazwa not in S.KLIPY + ("atak",):
                continue
            for f in range(0, kl.dlugosc + 1, krok_klatek):
                W = S.KM._fk(p, S.KM._poza_klatki(p, kl, f))
                gol = {}
                for (a, b), v in glebokosci(W).items():
                    e = _zamierzone(a, b)
                    if e:
                        zam[e] = max(zam.get(e, 0.0), round(v, 3))
                        continue
                    if v <= PROG:
                        continue
                    ka, kb = next((A.kosc, B.kosc) for A, B in pary if {A.nazwa, B.nazwa} == {a, b})
                    if (ka, kb) not in gol:
                        gol[(ka, kb)] = golas(W, ka, kb)
                    nad = v - max(g0[(a, b)], 0.0, gol[(ka, kb)])
                    if nad > PROG and nad > ruch.get((a, b), (0, ""))[0]:
                        ruch[(a, b)] = (round(nad, 3), "%s:%d" % (kl.nazwa, f))
        wynik[rasa] = {"spoczynek": sorted(spocz, key=lambda r: -r[2]),
                       "ruch": sorted(((k[0], k[1], v[0], v[1]) for k, v in ruch.items()), key=lambda r: -r[2]),
                       "zamierzone": zam}
        if wypisz:
            print("%-12s warstwy — spoczynek: %s | ruch: %s | zamierzone: %s" % (
                rasa, ["%s × %s %.2f" % (_krotka(a), _krotka(b), g) for a, b, g in wynik[rasa]["spoczynek"]]
                or "czysto",
                ["%s × %s %.2f @ %s" % (_krotka(a), _krotka(b), g, k) for a, b, g, k in wynik[rasa]["ruch"][:6]]
                or "czysto", zam))
    return wynik


def potwierdz_ruch(zestaw_id, cialo):
    """Miara ruchu ZG.kontrola potwierdza liczbą nawinięć tylko głębokości > 0,2 — niższe bywają fałszywe (znak z
    normalnej najbliższej próbki daleko od bryły; sprawdzone w pilocie: „udo 0,199 w chodzie” leży 0,13 POD kamizelką).
    Każdą parę z klatą liczymy jeszcze raz w tej samej klatce głębokością potwierdzoną (ZG._glebokosc_pewna), dalej
    jak u Pawła: minus gołe ciało tej kości, minus spoczynek. Wynik: {rasa: [(siatka, klocek, głęb., klip:klatka)]}."""
    from swiat.postacie import pula_wojownika_stroje as S
    z = ZG.opis_zestawu(zestaw_id)
    prz = [ZG._uzupelnij(p) for p in z["przedmioty"]]
    pw = {O.nazwa: O for p in prz for O in ZG.powloki(p)}
    sr = {k: np.array(v, float) for k, v in ZG.srodki().items()}
    wynik = {}
    for rasa, lista in cialo["ruch"].items():
        p, wszystkie, _s = S.scena(rasa, [])
        rdzen = S._rdzen(wszystkie)
        W0 = S.KM._fk(p, {})
        klipy = {k.nazwa: k for k in p.klipy}

        def gl(W, O, b):
            R, t = W[O.kosc]
            R = np.array(R, float)
            c = R @ (sr[O.kosc] - np.array(W0[O.kosc][1], float)) + np.array(t, float)
            Qw = S._swiat(W, b["kosc"], S._punkty(b))
            return float(ZG._glebokosc_pewna(O, (Qw - c) @ R).max()), Qw
        nowe = []
        for on, blok, _g, kk in lista:
            kosc, n = blok.split("/", 1)
            b = next((b for b in wszystkie if b["kosc"] == kosc and b["n"] == n), None)
            O = pw.get(on)
            if "klata" not in on or b is None or O is None:
                continue
            kl, f = kk.split(":")
            W = S.KM._fk(p, S.KM._poza_klatki(p, klipy[kl], int(f)))
            x, Qw = gl(W, O, b)
            r = rdzen.get(O.kosc)
            if x > 0 and r is not None and r is not b:
                x -= max(0.0, float(S._glebokosc(r, S._lokalnie(W, O.kosc, Qw)).max()))
            nad = round(x - max(0.0, gl(W0, O, b)[0]), 3)
            if nad > PROG:
                nowe.append((on, blok, nad, kk))
        wynik[rasa] = sorted(nowe, key=lambda r: -r[2])
    return wynik


def kontrola(zestaw_id, krok_klatek=3):
    kc = ZG.kontrola(zestaw_id, krok_klatek=krok_klatek)
    kc["ruch_potwierdzone"] = potwierdz_ruch(zestaw_id, kc)
    kw = kontrola_warstw(zestaw_id)
    wynik = {"cialo": kc, "warstwy": kw}
    with open(os.path.join(WYNIK, zestaw_id + "_kontrola_klaty.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(wynik, f, ensure_ascii=False, indent=1)
    return wynik


def _klip(r):
    return r[3].split(":")[0]


def podsumuj_kontrole(k, zestaw_id=None):
    """Krótki opis kontroli. Ciało: detale w spoczynku i klocki innych kości w klacie (ruch ponad goły kot) — osobno
    klipy wymagane (idle, chód, atak) i reszta; obok stara klata Pawła z jego zapisanej kontroli. Warstwy: klata ×
    reszta zestawu (bez par zamierzonych)."""
    c = k["cialo"]
    sp = sum(1 for v in c["spoczynek"].values() for r in v if r[0] != "zamierzone" and "klata" in r[2])
    ru_k = [r for v in c["ruch"].values() for r in v if "klata" in r[0]]
    wym = [r for r in ru_k if _klip(r) in KLIPY_WYMAGANE]
    w_sp = sum(len(v["spoczynek"]) for v in k["warstwy"].values())
    w_ru = [r for v in k["warstwy"].values() for r in v["ruch"]]
    w_wym = [r for r in w_ru if _klip(r) in KLIPY_WYMAGANE]
    zam = {}
    for v in k["warstwy"].values():
        for e, g in v.get("zamierzone", {}).items():
            zam[e] = max(zam.get(e, 0.0), g)
    po = [r for v in c.get("ruch_potwierdzone", {}).values() for r in v]
    po_w = [r for r in po if _klip(r) in KLIPY_WYMAGANE]
    wyn = {"potw_wymagane": len(po_w), "potw_wymagane_max": max([r[2] for r in po_w] or [0.0]),
           "potw_wszystkie_max": max([r[2] for r in po] or [0.0]), "potwierdzone": "ruch_potwierdzone" in c}
    wyn.update({"spoczynek": sp,
           "ruch_wymagane": len(wym), "ruch_wymagane_max": max([r[2] for r in wym] or [0.0]),
           "ruch_wszystkie_max": max([r[2] for r in ru_k] or [0.0]),
           "warstwy_spoczynek": w_sp, "warstwy_ruch_wymagane": len(w_wym),
           "warstwy_ruch_wymagane_max": max([r[2] for r in w_wym] or [0.0]),
           "warstwy_ruch_wszystkie_max": max([r[2] for r in w_ru] or [0.0]), "zamierzone": zam})
    stara = os.path.join(PLANSZE_PAWLA, (zestaw_id or "") + "_kontrola.json")
    if zestaw_id and os.path.isfile(stara):
        with open(stara, encoding="utf-8") as f:
            ks = json.load(f)
        rs = [r for v in ks["ruch"].values() for r in v if "klata" in r[0]]
        wyn["stara_ruch_wymagane_max"] = max([r[2] for r in rs if _klip(r) in KLIPY_WYMAGANE] or [0.0])
        wyn["stara_ruch_wszystkie_max"] = max([r[2] for r in rs] or [0.0])
    return wyn


# =========================================================================== plansze
def _stary_model(zestaw_id):
    """Wycinki ze starej planszy Pawła: model klaty (kafel 2. kolumny) i kot z przodu w spoczynku."""
    from PIL import Image
    p = os.path.join(PLANSZE_PAWLA, zestaw_id + "_plansza.jpg")
    if not os.path.isfile(p):
        return None, None
    im = Image.open(p).convert("RGB")
    W = im.size[0]
    szer = (W - 40) // 5
    model = im.crop((20 + szer, 90 + 334, 20 + 2 * szer - 10, 90 + 334 + 300))
    kk = (W - 40) // 4
    kot = im.crop((20, 764, 20 + kk - 10, 764 + 430))
    return model, kot


def plansza(zestaw_id, kontr=None):
    from PIL import Image, ImageDraw
    from swiat.postacie import bronie_gladkie as BG
    z = ZG.opis_zestawu(zestaw_id)
    klata = next(p for p in z["przedmioty"] if p["rzecz"] == "klata")
    f_tyt, f_op, f_mal = BG._czcionki()
    K, KK = 300, 430
    W = 20 + 6 * (K + 10) + 10
    H = 100 + K + 40 + 2 * (KK + 34) + 110
    im = Image.new("RGB", (W, H), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.text((20, 14), "%s — %s" % (klata["nazwa"], z["nazwa"].split(" — ")[0]), font=f_tyt, fill=(30, 30, 40))
    d.text((20, 56), "Klata od nowa (D-251, pilot 7.12.2026): ikona | stary model (Kirys) | nowy: przód, bok, tył, "
                     "3/4 | kot w pełnym zestawie", font=f_op, fill=(90, 90, 100))
    arkusz = Image.open(os.path.join(ZG.PACZKA, z["arkusz"])).convert("RGB")
    stary, stary_kot = _stary_model(zestaw_id)
    kafle = [("ikona", arkusz.crop(klata["ikona"]), (255, 255, 255)), ("stary model", stary, (226, 230, 238))]
    for n, _k in UJECIA_KLATY:
        sc = os.path.join(CACHE, "%s_%s.png" % (klata["id"], n))
        kafle.append(("nowy: " + {"przod": "przód", "bok": "bok", "tyl": "tył", "34": "3/4"}[n],
                      Image.open(sc) if os.path.isfile(sc) else None, (214, 222, 236)))
    y0 = 100
    for i, (podpis, obraz, tlo) in enumerate(kafle):
        x = 20 + i * (K + 10)
        if obraz is not None:
            BG._wklej(im, obraz, x, y0, K, K, tlo=tlo)
        d.text((x + 6, y0 + K + 6), podpis, font=f_mal, fill=(70, 70, 80))
    y1 = y0 + K + 40
    koty = [("stary: człowiek · spoczynek · przód", stary_kot)]
    for rasa, klip, kadr in UJECIA_KOTA:
        sc = os.path.join(CACHE, "%s_kot_%s_%s_%s.jpg" % (z["id"], rasa, klip, kadr))
        koty.append(("nowy: %s · %s · %s" % (rasa, {"idle": "spoczynek", "atak": "atak", "chod": "chód"}[klip],
                                             kadr), Image.open(sc) if os.path.isfile(sc) else None))
    kol = 4
    kw = (W - 40) // kol
    for i, (podpis, obraz) in enumerate(koty[:8]):
        x = 20 + (i % kol) * kw
        y = y1 + (i // kol) * (KK + 34)
        if obraz is not None:
            BG._wklej(im, obraz, x, y, kw - 10, KK)
        d.text((x + 6, y + KK + 6), podpis, font=f_mal, fill=(70, 70, 80))
    tr_p = os.path.join(WYNIK, zestaw_id + "_trojkaty.json")
    tekst = []
    if os.path.isfile(tr_p):
        with open(tr_p, encoding="utf-8") as f:
            tr = json.load(f).get(klata["id"], {})
        tekst.append("Trójkąty klaty: %d (%s)" % (sum(tr.values()), ", ".join("%s %d" % kv for kv in tr.items())))
    if kontr:
        s = podsumuj_kontrole(kontr, zestaw_id)
        stara = (" — stara klata %.2f (bieg, skok %.2f/%.2f)" % (
            s["stara_ruch_wymagane_max"], s["ruch_wszystkie_max"], s["stara_ruch_wszystkie_max"])
            if "stara_ruch_wymagane_max" in s else "")
        potw = ("ruch idle/chód/atak potwierdzony %s (bieg, skok %.2f); " % (
            "0" if not s["potw_wymagane"] else "%d, najwięcej %.2f" % (s["potw_wymagane"], s["potw_wymagane_max"]),
            s["potw_wszystkie_max"])) if s["potwierdzone"] else ""
        tekst.append("Ciało 7 ras: spoczynek %s; %smiara Pawła bez potwierdzenia %.2f%s" % (
            "czysto" if not s["spoczynek"] else "%d" % s["spoczynek"], potw, s["ruch_wymagane_max"], stara))
        tekst.append("Klata × reszta zestawu: spoczynek %s, idle/chód/atak %s, z biegiem i skokiem %.2f; "
                     "zamierzone: %s" % (
                         "czysto" if not s["warstwy_spoczynek"] else s["warstwy_spoczynek"],
                         "0" if not s["warstwy_ruch_wymagane"] else "%d (najwięcej %.2f)" % (
                             s["warstwy_ruch_wymagane"], s["warstwy_ruch_wymagane_max"]),
                         s["warstwy_ruch_wszystkie_max"],
                         ", ".join("%s %.2f" % kv for kv in sorted(s["zamierzone"].items())) or "-"))
    for i, t in enumerate(tekst):
        d.text((20, H - 110 + i * 32), t, font=f_op if i == 0 else f_mal, fill=(50, 50, 60))
    os.makedirs(WYNIK, exist_ok=True)
    wyj = os.path.join(WYNIK, zestaw_id + "_klata_plansza.jpg")
    im.save(wyj, quality=88)
    print("plansza:", wyj)
    return wyj


def przeglad(zestaw_id, K=300, dopisek=""):
    """Mały arkusz roboczy (do oceny przez agenta): ikona + 4 widoki klaty | 4 ujęcia kota."""
    from PIL import Image
    from swiat.postacie import bronie_gladkie as BG
    z = ZG.opis_zestawu(zestaw_id)
    klata = next(p for p in z["przedmioty"] if p["rzecz"] == "klata")
    im = Image.new("RGB", (5 * K, 2 * K), (244, 241, 234))
    arkusz = Image.open(os.path.join(ZG.PACZKA, z["arkusz"])).convert("RGB")
    BG._wklej(im, arkusz.crop(klata["ikona"]), 0, 0, K - 4, K - 4, tlo=(255, 255, 255))
    for i, (n, _k) in enumerate(UJECIA_KLATY):
        sc = os.path.join(CACHE, "%s_%s.png" % (klata["id"], n))
        if os.path.isfile(sc):
            BG._wklej(im, Image.open(sc), (i + 1) * K, 0, K - 4, K - 4, tlo=(214, 222, 236))
    for i, (r, k, kd) in enumerate(UJECIA_KOTA[:5]):
        sc = os.path.join(CACHE, "%s_kot_%s_%s_%s.jpg" % (z["id"], r, k, kd))
        if os.path.isfile(sc):
            BG._wklej(im, Image.open(sc), i * K, K, K - 4, K - 4)
    wyj = os.path.join(CACHE, zestaw_id + "_przeglad%s.jpg" % dopisek)
    im.save(wyj, quality=85)
    print("przegląd:", wyj)
    return wyj


def zbiorcza(zestawy=None, nazwa="_pilot_zbiorcza"):
    """Plansza zbiorcza pilota: w wierszu ikona | stary kot | nowy kot przód | nowy kot atak | nowa klata 3/4."""
    from PIL import Image, ImageDraw
    from swiat.postacie import bronie_gladkie as BG
    zestawy = zestawy or list(KLATY)
    f_tyt, f_op, f_mal = BG._czcionki()
    K = 360
    W = 20 + 5 * (K + 10) + 10
    H = 80 + len(zestawy) * (K + 44) + 20
    im = Image.new("RGB", (W, H), (244, 241, 234))
    d = ImageDraw.Draw(im)
    d.text((20, 18), "Klaty od nowa — pilot (D-251): ikona | stary | nowy kot przód | nowy kot w ataku | nowa klata",
           font=f_tyt, fill=(30, 30, 40))
    for r, zid in enumerate(zestawy):
        z = ZG.opis_zestawu(zid)
        klata = next(p for p in z["przedmioty"] if p["rzecz"] == "klata")
        arkusz = Image.open(os.path.join(ZG.PACZKA, z["arkusz"])).convert("RGB")
        _st, stary_kot = _stary_model(zid)
        obrazy = [(arkusz.crop(klata["ikona"]), (255, 255, 255)), (stary_kot, None)]
        for rasa, klip, kadr in (UJECIA_KOTA[0], UJECIA_KOTA[2]):
            sc = os.path.join(CACHE, "%s_kot_%s_%s_%s.jpg" % (zid, rasa, klip, kadr))
            obrazy.append((Image.open(sc) if os.path.isfile(sc) else None, None))
        sc = os.path.join(CACHE, "%s_34.png" % klata["id"])
        obrazy.append((Image.open(sc) if os.path.isfile(sc) else None, (214, 222, 236)))
        y = 80 + r * (K + 44)
        for i, (ob, tlo) in enumerate(obrazy):
            if ob is not None:
                BG._wklej(im, ob, 20 + i * (K + 10), y, K, K, **({"tlo": tlo} if tlo else {}))
        d.text((24, y + K + 6), klata["nazwa"], font=f_op, fill=(40, 40, 50))
    wyj = os.path.join(WYNIK, nazwa + ".jpg")
    im.save(wyj, quality=88)
    print("plansza zbiorcza:", wyj)
    return wyj


# =========================================================================== KAMIZELKA RATUNKOWA Z KORKÓW (Flisak)
# Ikona (bagno_1_wojownik.jpg, pole 335,30–590,290), współrzędne względne u (0 = lewy brzeg rysunku) i v (0 = góra):
# dwie pomarańczowe połówki kamizelki zszyte rozcięciem na środku (u 0,5) od dekoltu w kształt V (góra u 0,37–0,66,
# dół V v ≈ 0,40) do dołu; duże pachy z ciemną podszewką (u < 0,18); przeszycia krzyżykowe na piersi (v 0,24–0,30);
# szary pasek z metalową klamrą na środku i dwiema szlufkami (v 0,40–0,47); dwa rzędy korków po 7 (v 0,55–0,70
# i 0,72–0,95) z drugim paskiem między nimi (v 0,68–0,74, klamra na środku). Tył kamizelki (niewidoczny na ikonie):
# gładki, z paskiem i szwem — bez korków, bo tam ogon kota.
# Odwzorowanie: v → y = 1,88 − 0,93·v (głowa kota zasłania wszystko powyżej y 1,85), u → x po przodzie.
PF_KLATA = {"p": "6E6B52", "pd": "4B4936", "pj": "8C8A70", "md": "7E878B", "dk": "5A3328", "dkd": "3E2219"}

# Dół: z przodu lekko rozchylony przed pas (mocniej i kanciaściej — udo w chodzie wchodzi w narożniki od spodu),
# z boków wąski (A 0,75 tuż nad spodenkami 0,69) — mankiet rękawicy wisi przy biodrze.
T_FL = Tors(ys=[0.9, 0.96, 1.04, 1.2, 1.4, 1.6, 1.75, 1.9],
            A=[0.75, 0.745, 0.74, 0.74, 0.735, 0.735, 0.725, 0.69],
            B=[0.72, 0.69, 0.645, 0.605, 0.6, 0.6, 0.585, 0.55], n=3.4)
FL_G = 0.088                      # grubość kamizelki (przód i plecy); boki pod pachą cieńsze
FL_PACHA_Y = 1.37                 # dół wycięcia pachy
FL_DOL_PRZOD = 0.935              # dół płata z przodu: rozchylony przed pas (przy pochyleniu tułowia schodzi przed pas)


def _fl_grub(s, y, u, v):
    """Grubość kamizelki: pełna z przodu i z tyłu, cienka pod pachą (|s| ≈ 0,5), lekka poduszka w środku płata."""
    a = np.abs(np.abs(((np.asarray(s) + 1.0) % 2.0) - 1.0) - 0.5)
    bok = np.clip((a - 0.06) / 0.12, 0.0, 1.0)
    poduszka = 1.0 + 0.1 * np.sin(np.pi * np.clip(u, 0, 1)) * np.sin(np.pi * np.clip(v, 0, 1))
    return (0.045 + (FL_G - 0.045) * bok) * poduszka


FL_SZWY_PLECOW = (0.5, 0.8, 1.2, 1.5)    # plecy pikowane: trzy poduchy między szwami (mniej „pudełkowo”)


def _fl_plecy_grub(s, y, u, v):
    """Grubość pleców: jak _fl_grub, a do tego trzy wypukłe poduchy (zero przy szwach, +22% na środku poduchy)."""
    s = np.asarray(s, float)
    p = np.zeros_like(s)
    for a, b in zip(FL_SZWY_PLECOW[:-1], FL_SZWY_PLECOW[1:]):
        t = np.clip((s - a) / (b - a), 0.0, 1.0)
        p = np.where((s >= a) & (s <= b), np.sin(np.pi * t) ** 0.6, p)
    return _fl_grub(s, y, u, v) * (1.0 + 0.22 * p)


def _fl_ton(s, y, u, v, rola):
    if rola == "wew":
        return "dk"
    if rola == "rant":
        return "od"
    if u < 0.045 or u > 0.955 or v < 0.05 or v > 0.95:
        return "od"                                   # lamówka brzegu
    return "o"


def flisak_klata():
    S = "Klata"
    FL = __import__("swiat.postacie.zbroje_gladkie_bagno", fromlist=["FL"]).FL
    T = T_FL
    cz = []
    # 1) podszewka (tułów kota schowany): ciemnobrązowa bryła, widać ją w dekolcie, w rozcięciu i w pachach
    # (dno prawie płaskie: kopuła dna schodziła w pas przy pochyleniu tułowia; niżej niż 0,96 nie — pas)
    ys = [0.96, 1.1, 1.3, 1.5, 1.7, 1.78]
    cz.append(loft(S, [(0, y, 0) for y in ys], [T.przekroj(y)[0] - 0.012 for y in ys],
                   [T.przekroj(y)[1] - 0.012 for y in ys], "dk", n=3.4, segm=28, kopula=0.02, ile=8,
                   tony=[{"ny": [0.6, 1.0], "ton": "dkd"}], waga_budzetu=0.5))
    # 2) lewa połówka kamizelki: przód od rozcięcia (s 0,012) przez bok do szwu pod pachą (s 0,5)
    s0, sV, sR = 0.012, 0.115, 0.335                 # rozcięcie, szyja (góra V), przód pachy na górze
    ygor = 1.825                                     # barki pod spodem głowy (głowa przechyla się w ataku)
    dol = [(s0, FL_DOL_PRZOD), (0.2, FL_DOL_PRZOD + 0.005), (0.36, 0.94), (0.5, 0.965)]
    lewa = [(s0, FL_DOL_PRZOD), (s0, 1.5), (0.05, 1.66), (sV, ygor)]            # rozcięcie i dekolt V
    gora = [(sV, ygor), (0.2, ygor - 0.005), (0.28, ygor - 0.035), (sR, ygor - 0.085)]   # bark zaokrąglony ku pasze
    # pacha: wklęsły łuk od szwu pod pachą (s 0,5, y 1,37) do przodu pachy (s 0,335) i prosto w górę
    prawa = [(0.5, 0.965), (0.5, 1.2)] + elipsa_sy((0.5, FL_PACHA_Y + 0.18), 0.165, 0.18, 270, 180, 7) + [
        (sR, ygor - 0.085)]
    lp = plat(S, T, dol, gora, lewa, prawa, 0.0, _fl_grub, _fl_ton, nu=14, nv=12, subsurf=1)
    cz += [lp, lustro_siatki(lp)]
    # 3) plecy: od szwu pod lewą pachą (s 0,5) przez środek pleców (s 1) do prawej (s 1,5); kołnierz niżej
    #    (głowa odchyla się w tył i opada nad karkiem)
    sP = 0.665
    # dół pleców niżej i rozchylony nad pasem (pas z tyłu wystaje dalej niż kamizelka — inaczej widać spodenki)
    dol = [(0.5, 0.965), (0.7, 0.94), (1.0, 0.93), (1.3, 0.94), (1.5, 0.965)]   # środek nad nasadą ogona
    gora = [(sP, 1.8), (0.85, 1.765), (1.0, 1.75), (1.15, 1.765), (2 - sP, 1.8)]
    lewa = [(0.5, 0.965), (0.5, 1.2)] + elipsa_sy((0.5, FL_PACHA_Y + 0.18), 0.165, 0.18, 270, 360, 7) + [(sP, 1.8)]
    prawa = [(1.5, 0.965), (1.5, 1.2)] + elipsa_sy((1.5, FL_PACHA_Y + 0.18), 0.165, 0.18, 270, 180, 7) + [
        (2 - sP, 1.8)]
    cz.append(plat(S, T, dol, gora, lewa, prawa, 0.0, _fl_plecy_grub, _fl_ton, nu=26, nv=11, subsurf=1))
    # 4) górny pasek z klamrą i dwiema szlufkami (ikona v 0,40–0,47), z przodu i na plecach (boki: ramię kota)
    def pasek(s0_, s1_, y0, y1, h0, nu=12):
        d_, g_, l_, p_ = prostokat(s0_, s1_, y0, y1, nu)
        return plat(S, T, d_, g_, l_, p_, h0, 0.03, lambda s, y, u, v, r: "pd" if r != "zew" or v < 0.12 or v > 0.88
                    else "p", nu=nu, nv=4, subsurf=1)
    yp0, yp1 = 1.405, 1.475
    hp = FL_G * 1.06
    cz.append(pasek(-0.36, 0.36, yp0, yp1, hp, 16))
    cz.append(pasek(0.64, 1.36, yp0 - 0.02, yp1 - 0.02,                        # na plecach po poduchach
                    lambda S_, Y_, U_, V_: _fl_plecy_grub(S_, Y_, (S_ - 0.5), 0.58) + 0.004, 18))
    cz += ramka_klamry(S, T, 0.0, (yp0 + yp1) / 2, hp + 0.026, 0.14, 0.115, 0.017, "md", "m")
    for x in (-0.34, 0.34):                                                   # szlufki
        s_ = T.s_z_x(x, 1.44)
        d_, g_, l_, p_ = prostokat(s_ - 0.02, s_ + 0.02, yp0 - 0.05, yp1 + 0.05, 2)
        cz.append(plat(S, T, d_, g_, l_, p_, hp + 0.022, 0.024, lambda s, y, u, v, r: "pd" if r == "rant" else "p",
                       nu=3, nv=4, subsurf=1))
    # 5) przeszycia: szew wzdłuż dekoltu na każdej połówce + 4 krzyżyki (ikona v 0,24–0,30)
    hs = FL_G * 1.12
    for zn in (1, -1):
        sz = [(zn * 0.215, 1.7), (zn * 0.195, 1.63), (zn * 0.165, 1.56), (zn * 0.135, 1.5)]
        cz.append(sciezka(S, T, sz, hs, 0.011, "od", segm=5, ile=8))
        for k, y in enumerate((1.68, 1.63, 1.58, 1.53)):
            sc = zn * (0.215 - 0.02 * k)
            cz.append(sciezka(S, T, [(sc - 0.03, y - 0.018), (sc + 0.03, y + 0.018)], hs + 0.004, 0.009, "dkd",
                              segm=4, ile=3))
    # 5b) gruby wywinięty kołnierz: wałek wzdłuż dekoltu V i górnej krawędzi barku (szelka), na wierzchu kamizelki;
    #     góra wałka ≤ 1,85 (spód głowy), koniec przed pachą (ramię)
    wal = sciezka(S, T, [(0.03, 1.47), (0.042, 1.56), (0.064, 1.66), (0.096, 1.735), (0.14, 1.772), (0.2, 1.775),
                         (0.255, 1.758), (0.3, 1.728)], FL_G + 0.012, 0.07, "o", segm=10, ile=16, stala=False,
                  tony=[{"ny": [-1.0, -0.35], "ton": "od"}])
    cz += [wal, lustro(wal)]
    # 6) korki: dwa rzędy z przodu (ikona: 7 + 7; na dole bez środka — tam węzeł liny pasa), pionowe, na wierzchu
    r_k, h_k = 0.088, 0.19
    for y, xs in ((1.275, (-0.63, -0.42, -0.21, 0.0, 0.21, 0.42, 0.63)),
                  (1.045, (-0.66, -0.475, -0.29, 0.29, 0.475, 0.66))):
        for x in xs:
            s_ = T.s_z_x(x, y)
            q = T.p(s_, y, FL_G + r_k * 0.85)
            cz.append(walec_obly(S, q, r_k, h_k, "k", jasny="kj", ciemny="kd", segm=8, skos=0.3))
    # 7) dolny pasek między rzędami korków, z klamrą na środku i szlufkami na korkach
    yd0, yd1 = 1.135, 1.19
    hd = FL_G + r_k * 1.4
    sd = T.s_z_x(0.7, 1.15)
    cz.append(pasek(-sd, sd, yd0, yd1, hd, 16))
    cz += ramka_klamry(S, T, 0.0, (yd0 + yd1) / 2, hd + 0.026, 0.13, 0.105, 0.016, "md", "m")
    # 8) plecy: szwy pikowania między poduchami
    for sx in FL_SZWY_PLECOW[1:-1]:
        cz.append(sciezka(S, T, [(sx, 1.74), (sx, 1.35), (sx, 0.96)], FL_G * 1.04, 0.012, "od", segm=5, ile=6))
    prz = FL.rzecz("klata", "Kamizelka Ratunkowa z Korków", "Cork Life Vest", (335, 30, 590, 290),
                   {S: {"kosc": "UpperTorso", "budzet": 5000}}, cz, zakrywa=["UpperTorso"])
    prz["paleta"] = dict(prz["paleta"], **PF_KLATA)
    return prz


KLATY["bagno_flisak"] = flisak_klata


# =========================================================================== SZATA KAPŁANA ZAĆMIENIA (legenda, Mag)
# Ikona (dzungla_4_legendy.jpg, pole 295,600–575,885): wysoki stojący kołnierz (ciemny w środku, złoty brzeg);
# szeroka ciemnofioletowa peleryna-mantolet na barkach ze złotym brzegiem i złotymi półksiężycami, zakończona szpicami
# nad ramionami; środkiem jaśniejszy fioletowy napierśnik ze złotym słońcem-zaćmieniem, obramowany szerokimi złotymi
# wyłogami od kołnierza do pasa; szata w czerwonawym fiolecie; szerokie rękawy-dzwony ze złotym mankietem; pod pasem
# poły rozcięte z przodu (w rozcięciu jaśniejszy spód), złota lamówka rozcięcia i dołu. Płomienie z ikony to efekty
# (puls, aura), szarfę z klamrą-zaćmieniem daje osobny przedmiot Pas.
# Odwzorowanie: kot ma ogromną głowę, która zasłania wszystko nad y 1,85 z przodu — z ikony bierzemy pas v 0,2–0,55
# (od dołu kołnierza do pasa) na tułów y 1,85–0,95; kołnierz stoi za głową i rozchyla się tak, że z przodu
# wystaje zza niej po bokach (z tyłu i z boku widać go całego).
PZ_KLATA = {"r": "4A2D5E", "rj": "65407D", "rd": "321E42", "p": "6C4A93", "pj": "8A66B0", "pd": "4E3470"}

T_KA = Tors(ys=[0.95, 1.05, 1.2, 1.45, 1.65, 1.8, 1.9],
            A=[0.795, 0.78, 0.755, 0.745, 0.745, 0.73, 0.70],
            B=[0.655, 0.635, 0.61, 0.6, 0.6, 0.585, 0.55], n=3.4)
KA_G = 0.06                        # grubość sukna szaty
KA_PACHA_Y = 1.37
# kołnierz za głową: u dołu odstaje od karku (głowa odchyla się w tył o 12° i skręca o 10° — zapas ≥ 0,1), wyżej
# stoi prawie pionowo i rozchyla się na boki, tak że z przodu wystaje zza głowy (głowa ma x ±0,85)
T_KO = Tors(ys=[1.72, 1.8, 1.9, 2.1, 2.45], A=[0.74, 0.86, 1.0, 1.2, 1.42], B=[0.68, 0.84, 0.97, 1.0, 1.02],
            n=2.6, zc=[0.0, -0.01, -0.02, -0.03, -0.04])
# poły pod pasem (kość LowerTorso): w pasie wewnątrz Pasa (a 0,845, b 0,735), niżej rozszerzone nad kolana
T_SD = Tors(ys=[0.4, 0.5, 0.62, 0.75, 0.88, 0.99], A=[0.93, 0.89, 0.83, 0.78, 0.765, 0.745],
            B=[0.83, 0.79, 0.73, 0.68, 0.655, 0.625], n=4.0, zc=-0.028)
# naramiennik (kość LeftUpperArm): oś lokalna y wzdłuż ramienia na zewnątrz (+X świata), przód s = 0 w górę (+Y)
T_NA = Tors(ys=[0.1, 0.24, 0.4, 0.55, 0.66], A=[0.4, 0.43, 0.41, 0.3, 0.15], B=[0.19, 0.21, 0.19, 0.13, 0.07],
            n=2.6, zc=[0.0, 0.0, -0.04, -0.12, -0.19],
            uklad=((0.86, 1.71, 0.0), [[0, 1, 0], [0, 0, 1], [1, 0, 0]]))


def _ka_lapel(y):
    """s wewnętrznego brzegu wyłogu (granica napierśnika) na wysokości y: szerzej pod szyją, węziej w pasie."""
    return 0.058 + 0.032 * np.clip((y - 0.95) / 0.9, 0.0, 1.0)


def _ka_ton_szaty(s, y, u, v, rola):
    if rola == "wew":
        return "rd"
    if rola == "rant":
        return "rd"
    a = abs(((s + 1.0) % 2.0) - 1.0)
    if 0.4 < a < 0.6:
        return "rd"                                   # cień pod pachą
    return "r"


def kaplan_klata():
    S, SD, SR, SRG, SN, SO = "Szata", "Szata_Dol", "Rekaw", "Rekaw_Gora", "Naramiennik", "Swiec_Korona"
    LG = __import__("swiat.postacie.zbroje_gladkie_legendy", fromlist=["KZ"])
    T = T_KA
    cz = []
    # 1) napierśnik pod spodem (tułów kota schowany): jaśniejszy fiolet, widać go między wyłogami
    ys = [0.98, 1.1, 1.3, 1.5, 1.7, 1.78]
    cz.append(loft(S, [(0, y, 0) for y in ys], [T.przekroj(y)[0] - 0.012 for y in ys],
                   [T.przekroj(y)[1] - 0.012 for y in ys], "p", n=3.4, segm=28, kopula=0.12, ile=8,
                   tony=[{"ny": [0.6, 1.0], "ton": "pd"}, {"ny": [-1.0, -0.6], "ton": "pd"}], waga_budzetu=0.5))
    # 2) szata: lewa połowa od wyłogu przez bok do szwu pod pachą (pacha wycięta jak w kamizelce)
    yg, sR = 1.85, 0.335
    sl = lambda y: float(_ka_lapel(y))
    dol = [(sl(0.965), 0.965), (0.25, 0.96), (0.5, 0.955)]
    lewa = [(sl(y), y) for y in np.linspace(0.965, yg, 6)]
    gora = [(sl(yg), yg), (0.22, yg), (sR, yg - 0.01)]
    prawa = [(0.5, 0.955), (0.5, 1.2)] + elipsa_sy((0.5, KA_PACHA_Y + 0.18), 0.165, 0.18, 270, 180, 7) + [
        (sR, yg - 0.01)]
    lp = plat(S, T, dol, gora, lewa, prawa, 0.0, KA_G, _ka_ton_szaty, nu=12, nv=10, subsurf=1, brzeg=0.05)
    cz += [lp, lustro_siatki(lp)]
    sP = 0.665
    dol = [(0.5, 0.955), (1.0, 0.95), (1.5, 0.955)]
    gora = [(sP, 1.78), (0.85, 1.75), (1.0, 1.74), (1.15, 1.75), (2 - sP, 1.78)]
    lewa = [(0.5, 0.955), (0.5, 1.2)] + elipsa_sy((0.5, KA_PACHA_Y + 0.18), 0.165, 0.18, 270, 360, 7) + [(sP, 1.78)]
    prawa = [(1.5, 0.955), (1.5, 1.2)] + elipsa_sy((1.5, KA_PACHA_Y + 0.18), 0.165, 0.18, 270, 180, 7) + [
        (2 - sP, 1.78)]
    cz.append(plat(S, T, dol, gora, lewa, prawa, 0.0, KA_G, _ka_ton_szaty, nu=16, nv=9, subsurf=1, brzeg=0.05))
    # 3) szerokie wyłogi (klapy) od pasa pod szyję: jaśniejszy fiolet, złoty brzeg po obu stronach (z ikony: obok
    #    kołnierza najmocniejszy element); szersze u góry
    zl = lambda s_, y, u, v, r: "zd" if r != "zew" else ("zj" if u < 0.2 else ("z" if u > 0.8 else "rj"))
    szer = lambda y: 0.085 + 0.065 * (y - 0.965) / 0.885
    d_, g_ = [(sl(0.965) - 0.004, 0.965), (sl(0.965) + szer(0.965), 0.965)], [(sl(yg) - 0.004, yg),
                                                                            (sl(yg) + szer(yg), yg)]
    l_ = [(sl(y) - 0.004, y) for y in np.linspace(0.965, yg, 6)]
    p_ = [(sl(y) + szer(y), y) for y in np.linspace(0.965, yg, 6)]
    wl = plat(S, T, d_, g_, l_, p_, KA_G - 0.012, 0.042, zl, nu=5, nv=8, subsurf=1, brzeg=0.12)
    cz += [wl, lustro_siatki(wl)]
    # 4) słońce-zaćmienie na napierśniku: czarna tarcza, złoty pierścień z promieniami, świecąca obwódka
    ye, re_ = 1.5, 0.105
    P, X, Y, N = _uklad(T, 0.0, ye)
    c = P + N * 0.0
    cz.append(plaskorzezba(S, T, 0.0, ye, -0.01, re_, "o", grub=0.03, segm=16))
    cz.append(SZ.luk_plaski(S, tuple(np.round(c + N * 0.012, 4)), re_ * 1.08, 0, 360, re_ * 0.32, "z", grub=0.026,
                            os="z", ostre=False, ile=17))
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        q0 = c + N * 0.012 + (X * math.cos(a) + Y * math.sin(a)) * re_ * 1.25
        q1 = c + N * 0.012 + (X * math.cos(a) + Y * math.sin(a)) * re_ * (1.72 if k % 2 else 1.5)
        cz.append(stozek(S, tuple(np.round(q0, 4)), tuple(np.round(q1, 4)), 0.028, "zj" if k % 2 else "z", segm=4,
                         bez_decymacji=True))
    cz.append(SZ.luk_plaski(SO, tuple(np.round(c + N * 0.03, 4)), re_ * 0.86, 0, 360, re_ * 0.14, "n", grub=0.01,
                            os="z", ostre=False, ile=17))
    # 5) mantolet na barkach: z przodu trójkątny płat od szyi skośnie do przodu pachy, ze złotym brzegiem
    hm = KA_G + 0.004
    ton_m = lambda s_, y, u, v, r: "ad" if r != "zew" else ("aj" if v > 0.75 else "a")
    d_ = [(sl(yg) + 0.05, 1.8), (0.2, 1.69), (sR, 1.57)]
    g_ = [(sl(yg) + 0.05, yg), (0.2, yg), (sR, yg - 0.01)]
    l_ = [(sl(yg) + 0.05, 1.8), (sl(yg) + 0.05, yg)]
    p_ = [(sR, 1.57), (sR, yg - 0.01)]
    mp = plat(S, T, d_, g_, l_, p_, hm, 0.05, ton_m, nu=8, nv=4, subsurf=1)
    rz = sciezka(S, T, [(sl(yg) + 0.05, 1.81), (0.13, 1.76), (0.2, 1.69), (0.27, 1.625), (sR + 0.005, 1.565)],
                 hm + 0.05, 0.026, "z", segm=6, ile=9, stala=False, tony=[{"ny": [-1.0, -0.2], "ton": "zd"}])
    cz += [mp, lustro_siatki(mp), rz, lustro(rz)]
    # plecy: mantolet do połowy pleców, dolny brzeg łukiem, złota lamówka
    gora = [(sP, 1.78), (0.85, 1.75), (1.0, 1.74), (1.15, 1.75), (2 - sP, 1.78)]
    dol = [(sP, 1.56), (0.8, 1.48), (1.0, 1.43), (1.2, 1.48), (2 - sP, 1.56)]
    mt = plat(S, T, dol, gora, [(sP, 1.56), (sP, 1.78)], [(2 - sP, 1.56), (2 - sP, 1.78)], hm, 0.05, ton_m,
              nu=12, nv=4, subsurf=1)
    cz.append(mt)
    cz.append(sciezka(S, T, [(sP - 0.005, 1.565), (0.8, 1.485), (1.0, 1.435), (1.2, 1.485), (2 - sP + 0.005, 1.565)],
                      hm + 0.05, 0.026, "z", segm=6, ile=12, stala=False))
    for zn in (1, -1):                                                         # półksiężyce na plecach
        q = T.p(1.0 - zn * 0.13, 1.63, hm + 0.05)
        cz.append(SZ.luk_plaski(S, q, 0.075, 40 if zn > 0 else 220, 320 if zn > 0 else 500, 0.05, "z", grub=0.02,
                                os="z", ostre=True, ile=11))
    # 6) wysoki kołnierz za głową (ciemny w środku, złoty brzeg u góry)
    TK = T_KO
    ton_k = lambda s_, y, u, v, r: "ad" if r == "wew" else ("z" if r == "rant" and v > 0.9 else "a")
    ko = [(0.6, 2.2), (0.78, 2.38), (1.0, 2.44), (1.22, 2.38), (1.4, 2.2)]
    kd = [(0.61, 1.95), (0.8, 1.8), (1.0, 1.74), (1.2, 1.8), (1.39, 1.95)]
    kol = plat(S, TK, kd, ko, [(0.61, 1.95), (0.6, 2.2)], [(1.39, 1.95), (1.4, 2.2)], 0.0, 0.05, ton_k,
               nu=14, nv=7, subsurf=1)
    cz.append(kol)
    cz.append(sciezka(S, TK, [(0.612, 1.97), (0.602, 2.2)] + ko[1:-1] + [(1.398, 2.2), (1.388, 1.97)], 0.025,
                      0.032, "z", segm=6, ile=18, stala=False, tony=[{"ny": [0.4, 1.0], "ton": "zj"}]))
    # 7) poły pod pasem (LowerTorso): rozcięcie z przodu, w nim jaśniejszy spód; złota lamówka rozcięcia i dołu
    TS = T_SD
    ton_p = lambda s_, y, u, v, r: "rd" if r == "wew" else ("z" if v < 0.1 else "r")
    sa = lambda y: 0.02 + 0.075 * float(np.clip((0.88 - y) / 0.48, 0.0, 1.0))
    yd = 0.4
    dol = [(sa(yd), yd), (0.5, yd), (1.0, yd), (1.5, yd), (2 - sa(yd), yd)]
    gora = [(sa(0.99), 0.99), (1.0, 0.99), (2 - sa(0.99), 0.99)]
    lewa = [(sa(y), y) for y in np.linspace(yd, 0.99, 6)]
    prawa = [(2 - sa(y), y) for y in np.linspace(yd, 0.99, 6)]
    cz.append(plat(SD, TS, dol, gora, lewa, prawa, 0.0, 0.05, ton_p, nu=24, nv=7, subsurf=1, brzeg=0.05))
    d_, g_, l_, p_ = prostokat(-0.13, 0.13, 0.43, 0.9, 5)                    # spód w rozcięciu
    cz.append(plat(SD, TS, d_, g_, l_, p_, -0.025, 0.03, lambda s_, y, u, v, r: "pd" if r != "zew" else "p",
                   nu=5, nv=4, subsurf=1))
    for zn in (1, -1):                                                         # lamówka rozcięcia
        cz.append(sciezka(SD, TS, [(zn * (sa(y) + 0.008), y) for y in np.linspace(0.44, 0.86, 6)], 0.05, 0.024, "z",
                          segm=6, ile=8, stala=False, tony=[{"ny": [-1.0, -0.3], "ton": "zd"}]))
    # 8) rękawy: górny pod naramiennikiem, dolny dzwon ze złotym mankietem i ciemnym wnętrzem
    cz += SZ.rekaw_gora(SRG, "r", "rj", "rd")
    X0 = 0.875
    cz.append(loft(SR, [(X0, 1.47, 0), (X0, 1.36, 0), (X0, 1.22, 0), (X0, 1.1, 0), (X0, 1.05, 0)],
                   [0.3, 0.315, 0.35, 0.405, 0.42], [0.3, 0.315, 0.35, 0.405, 0.42], "r", n=2.4, segm=18,
                   konce=("kopula", "plaski"), kopula=0.25, ile=9,
                   tony=[{"ny": [-1.0, -0.6], "ton": "c"}, {"ny": [0.6, 1.0], "ton": "rj"}]))
    cz.append(loft(SR, [(X0, 1.105, 0), (X0, 1.04, 0)], 0.445, 0.445, "z", n=2.4, segm=18, konce=("plaski", "plaski"),
                   ile=3, tony=[{"ny": [-1.0, -0.5], "ton": "zd"}, {"ny": [0.5, 1.0], "ton": "zj"}],
                   bez_decymacji=True))
    # 9) naramiennik (para „y180”): wypukła płyta nad zewnętrzną częścią ramienia, szpic na zewnątrz, złoty brzeg
    #    i złoty półksiężyc (ikona: szpice mantoletu i półksiężyce nad ramionami)
    TN = T_NA
    ton_n = lambda s_, y, u, v, r: "c" if r == "wew" else ("z" if r == "rant" else ("aj" if abs(s_) < 0.12 else "a"))
    d_ = [(-0.46, 0.1), (0.0, 0.1), (0.46, 0.1)]
    g_ = [(-0.05, 0.65), (0.05, 0.65)]
    l_ = [(-0.46, 0.1), (-0.42, 0.33), (-0.28, 0.53), (-0.05, 0.65)]
    p_ = [(0.46, 0.1), (0.42, 0.33), (0.28, 0.53), (0.05, 0.65)]
    cz.append(plat(SN, TN, d_, g_, l_, p_, 0.0, 0.06, ton_n, nu=9, nv=8, subsurf=1, brzeg=0.07))
    cz.append(sciezka(SN, TN, l_[::-1][:-1] + [(-0.46, 0.105), (-0.2, 0.1), (0.0, 0.1), (0.2, 0.1), (0.46, 0.105)]
                      + p_[1:], 0.06, 0.032, "z", segm=6, ile=22, stala=False,
                      tony=[{"ny": [-1.0, -0.3], "ton": "zd"}, {"ny": [0.5, 1.0], "ton": "zj"}]))
    P, X, Y, N = _uklad(TN, 0.0, 0.32)
    q = P + N * 0.065
    cz.append(SZ.luk_plaski(SN, tuple(np.round(q, 4)), 0.085, 30, 300, 0.06, "zj", grub=0.022, os="y", ostre=True,
                            ile=11))
    siatki = {S: {"kosc": "UpperTorso", "budzet": 2600}, SO: {"kosc": "UpperTorso", "budzet": 150, "neon": "FFC23A"},
              SD: {"kosc": "LowerTorso", "budzet": 800}, SR: {"kosc": "LeftLowerArm", "budzet": 450, "para": "x"},
              SRG: {"kosc": "LeftUpperArm", "budzet": 350, "para": "x"},
              SN: {"kosc": "LeftUpperArm", "budzet": 650, "para": "y180"}}
    prz = LG.KZ.rzecz("klata", "Szata Kapłana Zaćmienia", "Eclipse Priest Robe", (295, 600, 575, 885), siatki, cz,
                      {"Efekt_Iskry": (0.0, ye, round(float(c[2]) + 0.2, 3))},
                      {SO: {"neon": "FFC23A", "puls": 0.7, "migotanie": True}}, "puls,aura",
                      zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=LG.SZATA_PRZECHODZI)
    prz["paleta"] = dict(prz["paleta"], **PZ_KLATA)
    return prz


KLATY["legenda_kaplan_zacmienia"] = kaplan_klata


# =========================================================================== polecenia
def wdroz(etap, zestaw_id, reszta=()):
    """Wdrożenie SAMEJ klaty przez zbroje_gladkie_roblox.py Pawła (bez zmian w jego pliku): na czas wywołania
    ZG.WYNIK = wynik/klaty_nowe i zestaw z nową klatą, więc GLB i _siatki.json idą stąd; `--tylko klata` — hełm,
    rękawice, pas i buty zestawu zostają nietknięte. wgraj dostaje --nowa-wersja (stara klata ma już zasób)."""
    from swiat.postacie import zbroje_gladkie_roblox as ZR
    reszta = list(reszta)
    if etap == "wgraj" and "--nowa-wersja" not in reszta:
        reszta.append("--nowa-wersja")
    stary_argv = sys.argv
    try:
        with _Przelacz():
            # dokładne id klaty: w Lesie id przedmiotów nie kończą się na „_klata” (np. zwiad_kurtka_z_kory), a filtr
            # Pawła dopasowuje id albo jego ostatni człon
            kid = next(p["id"] for p in ZG.opis_zestawu(zestaw_id)["przedmioty"] if p["rzecz"] == "klata")
            sys.argv = ["zbroje_gladkie_roblox.py", etap, zestaw_id, "--tylko", kid] + reszta
            ZR.main()
    finally:
        sys.argv = stary_argv


def main(argv):
    co = argv[0] if argv else "wszystko"
    if co == "wdroz":                       # wdroz plan|wgraj|wstaw <zestaw> [--studio <id>]
        wdroz(argv[1], argv[2], argv[3:])
        return
    if co == "potwierdz":                   # potwierdz <zestaw>: dopisz potwierdzone wyniki do zapisanej kontroli
        with _Przelacz():
            pk = os.path.join(WYNIK, argv[1] + "_kontrola_klaty.json")
            with open(pk, encoding="utf-8") as f:
                k = json.load(f)
            k["cialo"]["ruch_potwierdzone"] = potwierdz_ruch(argv[1], k["cialo"])
            with open(pk, "w", encoding="utf-8", newline="\n") as f:
                json.dump(k, f, ensure_ascii=False, indent=1)
            print(json.dumps(podsumuj_kontrole(k, argv[1]), ensure_ascii=False))
        return
    if co == "zbiorcza":
        with _Przelacz():
            zbiorcza([a for a in argv[1:] if not a.startswith("--")] or None)
        return
    zestaw = argv[1] if len(argv) > 1 else next(iter(KLATY))
    with _Przelacz(), tempfile.TemporaryDirectory(prefix="klaty_nowe_") as tmp:
        if co in ("buduj", "wszystko"):
            buduj(zestaw, tmp, koty="--bez-kota" not in argv)
        if co == "klata":
            buduj(zestaw, tmp, tylko_klata=True, koty="--bez-kota" not in argv)
        kontr = None
        if co in ("kontrola", "wszystko"):
            kontr = kontrola(zestaw)
        elif co == "warstwy":
            kontrola_warstw(zestaw)
        elif os.path.isfile(os.path.join(WYNIK, zestaw + "_kontrola_klaty.json")):
            with open(os.path.join(WYNIK, zestaw + "_kontrola_klaty.json"), encoding="utf-8") as f:
                kontr = json.load(f)
        if co in ("plansza", "wszystko", "klata"):
            plansza(zestaw, kontr)
        if co in ("buduj", "klata", "przeglad", "wszystko"):
            przeglad(zestaw)


if __name__ == "__main__":
    main(sys.argv[1:])
