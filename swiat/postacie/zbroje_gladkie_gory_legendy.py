# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — legendy GÓR (D-319, Karol 21.12.2026: „Robimy modele 3D i budujemy”). Opis zlecenia i poprzeczka
jakości: swiat/postacie/ZLECENIE_GORY.md. Pilot: Kamienny Pasterz (Wojownik); potem Yeti (Zwiadowca) i Burza (Mag).

Ikony: assets/refs/przedmioty_gory/sety/<id>.jpg (pola 900 × 900: hełm, klata, rękawice, pas, buty, broń, tarcza),
wzór na kocie: assets/refs/przedmioty_gory/v2_legendy_na_kocie.jpg. Zasady kota (swiat/postacie/EKWIPUNEK.md): twarz
odsłonięta, uszy w osłonach gry, rękawice na dłoń, buty do kolana, przy pasie małe rzeczy z boku.

Bryły pomocnicze Gór (do użycia w następnych setach — nic tu nie zależy od Pasterza):
- `Obwod(O, y)` — obwód bryły `Oslona` na wysokości y mierzony długością (równe cegły i sploty także na rogach),
- `lupek(...)` — płyta łupka: gruba, zwężona u góry, z fazą, odchylona u dołu jak dachówka; `rysa(...)` — pęknięcie na niej,
- `rzad_lupka(...)`, `rzad_cegiel(...)` — rząd zachodzących płyt / kamiennych bloków dookoła bryły,
- `snieg(...)` — gruba miękka czapa śniegu (metaballe: biała góra i błękitny spód jako osobna, czysta krawędź),
- `mech(...)`, `kepa(...)`, `galazka(...)` — zacieki mchu, kępa z guzów i listki, `sopel(...)`, `swierk(...)`, `dzwonek(...)` (z sercem),
- `szczyt(...)` — góra: fasetowany stożek w 3–4 tonach z czapą śniegu i zaciekami,
- `splot_jodelka(...)` — pleciony pas (jodełka z wypukłych splotów), `spirala(...)` — świecąca spirala,
- `latarnia(...)` — sześciokątna latarnia (rama, szyby, płomień; w pasie jako część ruchoma).

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko gory_legenda_pasterz
"""
import math
import random

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_kaptury as KP
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie.zbroje_gladkie_legendy import HELM_KW, Zestaw, _pierscien, _s

loft, stozek, kula, obie, lustro = ZG.loft, ZG.stozek, ZG.kula, ZG.obie, ZG.lustro
Oslona = KP.Oslona
RX, BX = SZ.RX, SZ.BX


def _arkusz(id_):
    return "../przedmioty_gory/sety/%s.jpg" % id_


def _pole(nr):
    """Pole ikony na arkuszu setu (0 hełm, 1 klata, 2 rękawice, 3 pas, 4 buty)."""
    return (900 * nr, 0, 900 * (nr + 1), 900)


# =========================================================================== wektory
def _dod(p, q, k=1.0):
    return tuple(p[i] + q[i] * k for i in range(3))


def _rozn(p, q):
    return tuple(p[i] - q[i] for i in range(3))


def _jedn(v):
    d = math.sqrt(sum(x * x for x in v)) or 1.0
    return tuple(x / d for x in v)


def _mies(p, q, u):
    return tuple(p[i] + (q[i] - p[i]) * u for i in range(3))


# =========================================================================== obwód bryły liczony długością
class Obwod:
    """Obwód `Oslona` na wysokości y, liczony długością od środka pleców przez prawy bok kota (−X), przód i lewy bok:
    s = 0 plecy, s = L/2 środek przodu. Kierunek tak dobrany, że przekrój loftu z szer=(0, 1, 0) ma kąt 90° na
    zewnątrz, 0° u góry, 180° u dołu."""

    def __init__(self, O, y):
        import numpy as np
        self.O, self.y = O, y
        # przy osiach kanciastej superelipsy (n 6–8) jeden stopień to nawet 0,3 studa — tam próbki gęstnieją
        drobne = [d * z_ for d in (1e-6, 1e-5, 1e-4, 5e-4, 2e-3, 6e-3, 0.02, 0.05, 0.12, 0.25, 0.5, 0.75) for z_ in (1, -1)]
        self.k = sorted([90.0 + i for i in range(361)] + [c + d for c in (90.0, 180.0, 270.0, 360.0, 450.0) for d in drobne
                                                          if 90.0 < c + d < 450.0])
        P = np.array([O.punkt(k, y) for k in self.k])
        self.s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        self.L = float(self.s[-1])

    def kat(self, s):
        import numpy as np
        return float(np.interp(s % self.L, self.s, self.k))

    def s_kata(self, kat):
        import numpy as np
        return float(np.interp((kat - 90.0) % 360.0, [k - 90.0 for k in self.k], self.s))

    def punkt(self, s, wys=0.0, y=None):
        return self.O.punkt(self.kat(s), self.y if y is None else y, wys)

    def styczna(self, s):
        """Kierunek rosnącego s."""
        return _jedn(_rozn(self.punkt(s + 0.02), self.punkt(s - 0.02)))

    def zakrzywienie(self, s0, s1):
        a, b = self.styczna(s0), self.styczna(s1)
        return math.degrees(math.acos(max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b))))))


# =========================================================================== kamień
def lupek(S, p_gora, p_dol, szer, pol, gr, tony, zwez=0.82, segm=8, n=5.0, dol_ton=None):
    """Płyta łupka od p_gora (chowa się pod wyższym rzędem) do p_dol (odstaje): `szer` = kierunek szerokości, `pol` =
    połowa szerokości u dołu, `gr` = połowa grubości, tony = (baza, jasny, cień). Faza na obu końcach."""
    ton, j, d = tony
    u = (0.0, 0.10, 0.90, 1.0)
    pts = [_mies(p_gora, p_dol, x) for x in u]
    return loft(S, pts, [pol * zwez * 0.86, pol * (zwez + 0.03), pol, pol * 0.93], [gr * 0.5, gr * 0.92, gr, gr * 0.6],
                ton, n=n, segm=segm, szer=szer, konce=("szpic", "szpic"), bez_decymacji=True,
                tony=[{"kat": [0, 45], "ton": j}, {"kat": [135, 180], "ton": d}, {"t": [-0.01, 0.05], "ton": j},
                      {"t": [0.86, 1.01], "ton": dol_ton or d}])


def rysa(S, p_gora, p_dol, szer, gr, v, dl, ton="c", u=0.985):
    """Pęknięcie na płycie łupka: klin leżący na wierzchu, od dolnej krawędzi w górę (v = odsunięcie w bok, dl =
    długość); p_gora, p_dol, szer, gr — jak w `lupek`."""
    T, A = _jedn(_rozn(p_dol, p_gora)), _jedn(szer)
    N = (T[1] * A[2] - T[2] * A[1], T[2] * A[0] - T[0] * A[2], T[0] * A[1] - T[1] * A[0])
    b = _dod(_dod(_mies(p_gora, p_dol, u), A, v), N, gr * 0.97)
    pts = [_dod(b, T, 0.012), _dod(_dod(b, T, -dl * 0.5), A, dl * 0.16), _dod(_dod(b, T, -dl), A, -dl * 0.05)]
    return loft(S, pts, [0.03, 0.017, 0.003], [0.014, 0.012, 0.006], ton, n=2.0, segm=4, szer=szer,
                konce=("szpic", "szpic"), bez_decymacji=True)


def rzad_lupka(S, O, y0, y1, ile, kolory, rnd, kat0=-48.0, kat1=228.0, gr=0.062, wys=(0.0, 0.11), zakladka=1.06,
               faza=0, luz=0.03, pomin=(), wys_bok=None):
    """Rząd płyt łupka po bryle O od kąta kat0 przez plecy (90°) do kat1, równo po długości obwodu. `wys` = odsunięcie
    góry i dołu płyty od bryły (dachówka), `kolory` = lista trójek tonów na zmianę, `luz` = losowa nieregularność;
    `wys_bok` = odsunięcie po bokach głowy (płasko, żeby kaptur nie zasłaniał naramienników), z tyłu zostaje `wys`."""
    ob, og, od = Obwod(O, (y0 + y1) / 2.0), Obwod(O, y1), Obwod(O, y0)
    sa, sb = ob.s_kata(kat1), ob.s_kata(kat0)                   # część z tyłu: od sb przez 0 (plecy) do sa
    if sa > sb:
        sa, sb = sb, sa
    dl = (ob.L - sb) + sa
    krok = dl / ile
    cz = []
    for i in range(ile):
        if i in pomin:
            continue
        s = sb + krok * (i + 0.5)
        ds = rnd.uniform(-luz, luz)
        f = math.sin(math.radians(ob.kat(s))) ** 2 if wys_bok else 1.0          # 1 = plecy, 0 = bok
        w0, w1 = (wys[i_] * f + (wys_bok or wys)[i_] * (1.0 - f) for i_ in (0, 1))
        g = og.punkt((s + ds) * og.L / ob.L, w0, y1 + rnd.uniform(-luz, luz) * 0.6)
        d = od.punkt((s - ds * 0.6) * od.L / ob.L, w1 + rnd.uniform(-0.015, 0.02) * f, y0 + rnd.uniform(-luz, luz))
        cz.append(lupek(S, g, d, ob.styczna(s), krok * 0.5 * zakladka * rnd.uniform(0.94, 1.03), gr,
                        kolory[(i + faza) % len(kolory)]))
    return cz


def cegla(S, ob, s0, s1, h, gr, tony, rnd, wys=0.018):
    """Kamienny blok po obwodzie `ob` od s0 do s1: h = połowa wysokości, gr = połowa grubości; zaokrąglone końce,
    jasny wierzch, ciemny spód. Na rogach dostaje dodatkowe pierścienie (idzie za krzywizną)."""
    ton, j, d = tony
    f = min(0.035, (s1 - s0) * 0.2)
    k = ob.zakrzywienie(s0 + f, s1 - f)
    ile = 0 if k < 32 else (1 if k < 70 else 2)
    sr = [s0 + f + (s1 - s0 - 2 * f) * (i + 1.0) / (ile + 1.0) for i in range(ile)]
    ss = [s0, s0 + f] + sr + [s1 - f, s1]
    dy0, dy1 = rnd.uniform(-0.008, 0.008), rnd.uniform(-0.008, 0.008)
    pts = []
    for s in ss:
        u = (s - s0) / (s1 - s0)
        pts.append(ob.punkt(s, wys, ob.y + dy0 + (dy1 - dy0) * u))
    sr_n = len(ss) - 2
    return loft(S, pts, [h * 0.72] + [h] * sr_n + [h * 0.72], [gr * 0.5] + [gr] * sr_n + [gr * 0.5], ton, n=4.2,
                segm=8, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                tony=[{"kat": [0, 45], "ton": j}, {"kat": [315, 360], "ton": j}, {"kat": [135, 225], "ton": d}])


def rzad_cegiel(S, O, y, h, dlugosci, kolory, rnd, gr=0.055, faza=0.0, fuga=0.022, pomin=None, wys=0.018,
                od_plecow=0.0):
    """Rząd bloków dookoła bryły: `dlugosci` = wzór względnych długości (skalowany do obwodu), `faza` = przesunięcie
    pierwszej spoiny, `pomin(s0, s1, L)` = True dla bloków, których nie widać (pod medalionem), `od_plecow` = bloki
    przycięte w tej odległości od środka pleców (pod peleryną wystarczy skorupa)."""
    ob = Obwod(O, y)
    k = ob.L / sum(dlugosci)
    s, cz = faza, []
    for i, dl in enumerate(dlugosci):
        s1 = s + dl * k
        a, b = s, s1
        if od_plecow:
            pelne = ob.L * math.floor((s + s1) / 2.0 / ob.L)
            a, b = max(s, pelne + od_plecow), min(s1, pelne + ob.L - od_plecow)
        if b - a > 0.12 and not (pomin and pomin(s, s1, ob.L)):
            cz.append(cegla(S, ob, a + fuga / 2, b - fuga / 2, h, gr * rnd.uniform(0.88, 1.12), kolory[i % len(kolory)],
                            rnd, wys))
        s = s1
    return cz


# =========================================================================== śnieg, lód, mech, drzewka
def kule(S, elipsy, ton, rozdz=0.05, tony=None, **kw):
    """Zlewka elipsoid podanych promieniami WIDOCZNYMI (metaball przy progu 0,6 i sztywności 2 ma 0,575 promienia)."""
    ks = []
    for e in elipsy:
        k = [round(e[0], 4), round(e[1], 4), round(e[2], 4)] + [round(v / 0.575, 4) for v in e[3:6]]
        ks.append(k + ([list(e[6])] if len(e) > 6 else []))
    return dict({"typ": "kule", "siatka": S, "kule": ks, "rozdz": rozdz, "ton": ton, "tony": tony or []}, **kw)


def snieg(S, elipsy, ton="w", cien="wd", opust=0.045, szerzej=0.012, rozdz=0.055, waga=1.0):
    """Czapa śniegu: biała góra i ta sama bryła w błękicie niżej i odrobinę szersza — miękki, czysty dolny brzeg."""
    dol = [[e[0], e[1] - opust, e[2], e[3] + szerzej, e[4], e[5] + szerzej] + list(e[6:]) for e in elipsy]
    return [kule(S, elipsy, ton, rozdz, waga_budzetu=waga), kule(S, dol, cien, rozdz * 1.15, waga_budzetu=waga * 0.7)]


def mech(S, elipsy, ton="m", jasny="mj", rozdz=0.045, waga=0.8):
    return kule(S, elipsy, ton, rozdz, tony=[{"ny": [0.55, 1.0], "ton": jasny}], waga_budzetu=waga)


def kepa(S, p, r, ile=4, kier=(0, 0, 1), ton="m", jasny="mj", cien="md", rnd=None, rozrzut=1.0, segm=7):
    """Kępa mchu z zaokrąglonych guzów (obrys w falbankę jak na ikonie): pierwszy największy, reszta dookoła
    w płaszczyźnie prostopadłej do `kier`."""
    rnd = rnd or random.Random(int(abs(p[0] * 91 + p[1] * 57 + p[2] * 31) * 10))
    k = _jedn(kier)
    a = _jedn((k[2], 0.0, -k[0]) if abs(k[1]) < 0.9 else (1, 0, 0))
    b = (k[1] * a[2] - k[2] * a[1], k[2] * a[0] - k[0] * a[2], k[0] * a[1] - k[1] * a[0])
    cz = []
    for i in range(ile):
        if i:
            fi = 2 * math.pi * (i - 1) / (ile - 1.0) + rnd.uniform(-0.3, 0.3)
            q = _dod(_dod(p, a, math.cos(fi) * r * 0.95 * rozrzut), b, math.sin(fi) * r * 0.75)
            rr = r * rnd.uniform(0.58, 0.78)
        else:
            q, rr = p, r
        cz.append(kula(S, q, rr, ton, skala=(1.0, 0.85, 1.0), segm=segm, n=4, bez_decymacji=True,
                       tony=[{"ny": [0.35, 1.0], "ton": jasny}, {"ny": [-1.0, -0.5], "ton": cien}]))
    return cz


def galazka(S, p, kier, dl, ton="l", jasny="lj", szer=(0, 0, 1), rozstaw=0.75):
    """Trzy listki z jednego punktu (kępka z ikony): środkowy wzdłuż `kier`, boczne odchylone w płaszczyźnie `szer`."""
    kier, szer = _jedn(kier), _jedn(szer)
    cz = []
    for k, f in ((0.0, 1.0), (rozstaw, 0.78), (-rozstaw, 0.78)):
        d = _jedn(_dod(kier, szer, k))
        q = _dod(p, d, dl * f)
        m = _dod(p, d, dl * f * 0.55)
        cz.append(loft(S, [p, m, q], [dl * 0.14, dl * 0.31, dl * 0.16], [0.020, 0.040, 0.020], ton, n=2.0, segm=6,
                       szer=szer, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [30, 150], "ton": jasny}]))
    return cz


def sopel(S, p, dl, r, ton="i", jasny="ij", cien="id", pochyl=(0.0, 0.0)):
    q = (p[0] + pochyl[0], p[1] - dl, p[2] + pochyl[1])
    return loft(S, [_dod(p, (0, 0.03, 0)), _mies(p, q, 0.18), _mies(p, q, 0.55), q], [r * 0.9, r, r * 0.6, 0.008],
                [r * 0.9, r, r * 0.6, 0.008], ton, n=2.0, segm=6, konce=("szpic", "szpic"), bez_decymacji=True,
                tony=[{"kat": [60, 180], "ton": jasny}, {"kat": [240, 330], "ton": cien}])


def swierk(S, p, h, r, ton="z", jasny="zj", cien="zd", pien="p"):
    """Mały świerk: pień (None = bez, gdy stoi w mchu) i trzy piętra stożków z wywiniętym dołem."""
    cz = [{"typ": "obrot", "siatka": S, "profil": [[0.0, -0.05], [r * 0.24, -0.05], [r * 0.2, h * 0.25], [0.0, h * 0.25]],
           "srodek": list(p), "segm": 5, "ton": pien, "tony": [], "bez_decymacji": True}] if pien else []
    for i, (y, rr, hh) in enumerate(((0.10, 1.0, 0.44), (0.36, 0.76, 0.38), (0.60, 0.50, 0.40))):
        prof = [[0.0, 0.03 * h], [r * rr * 0.92, 0.0], [r * rr, 0.045 * h], [0.0, hh * h]]
        cz.append({"typ": "obrot", "siatka": S, "profil": prof, "srodek": [p[0], p[1] + y * h, p[2]], "segm": 6,
                   "rot": [0, 23 * i, 0], "ton": ton, "bez_decymacji": True,
                   "tony": [{"seg": [0, 0], "ton": cien}, {"seg": [1, 1], "ton": jasny}]})
    return cz


def szczyt(S, os_, promienie, tony_skal, snieg_od=0.45, splaszcz=0.9, segm=7, zacieki=None, w="w", wd="wd", ws="ws",
           gr=0.035, szer=(1, 0, 0), segm_sniegu=9, cien_sniegu=((200, 290), (20, 60)), czubek="kopula",
           segm_zacieku=6):
    """Góra: loft po osi `os_` (dół → wierzchołek) z promieniami; ściany w tonach `tony_skal` po kolei (fasety),
    od `snieg_od` (0–1 długości) czapa śniegu grubsza od skały z zaciekami (kąt, długość, promień)."""
    import numpy as np
    n = len(os_)
    kr = 360.0 / segm
    tt = [{"kat": [kr * i + 0.1, kr * (i + 1) - 0.1], "ton": tony_skal[i % len(tony_skal)]} for i in range(segm)]
    cz = [loft(S, os_, promienie, [r * splaszcz for r in promienie], tony_skal[0], n=2.0, segm=segm, szer=szer,
               konce=("szpic", "szpic"), bez_decymacji=True, tony=tt)]
    P = np.array(os_, float)
    dl = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    dl = dl / dl[-1]

    def os_t(u):
        return tuple(float(np.interp(u, dl, P[:, i])) for i in range(3))

    def r_t(u):
        return float(np.interp(u, dl, promienie))
    us = [snieg_od - 0.03, snieg_od + 0.03, snieg_od + (1 - snieg_od) * 0.35, snieg_od + (1 - snieg_od) * 0.7, 1.0]
    rr = [r_t(us[0]) - 0.01, r_t(us[1]) + gr * 1.15, r_t(us[2]) + gr * 1.1, r_t(us[3]) + gr, r_t(1.0) + gr * 0.9]
    cz.append(loft(S, [os_t(u) for u in us], rr, [r * splaszcz for r in rr], w, n=2.0, segm=segm_sniegu, szer=szer,
                   konce=("szpic", czubek), kopula=0.8, bez_decymacji=True,
                   tony=[{"kat": list(k), "ton": ws} for k in cien_sniegu] + [{"t": [-0.01, 0.08], "ton": wd}]))
    A = _jedn(szer)
    T = _jedn(_rozn(os_[-1], os_[0]))
    A = _jedn(_dod(A, T, -sum(A[i] * T[i] for i in range(3))))
    B = (T[1] * A[2] - T[2] * A[1], T[2] * A[0] - T[0] * A[2], T[0] * A[1] - T[1] * A[0])
    for kat, dz, rz in zacieki or ():
        c, s_ = math.cos(math.radians(kat)), math.sin(math.radians(kat))

        def pkt(u, wys):
            r = r_t(u) + wys
            return tuple(os_t(u)[i] + A[i] * c * r + B[i] * s_ * r * splaszcz for i in range(3))
        sz = tuple(-A[i] * s_ + B[i] * c for i in range(3))
        u0, u1 = snieg_od + 0.12, snieg_od - dz
        cz.append(loft(S, [pkt(u0, 0.0), pkt(snieg_od + 0.02, 0.018), pkt((snieg_od + u1) / 2, 0.02), pkt(u1, 0.012)],
                       [rz * 0.9, rz * 1.15, rz, rz * 0.62], [0.03, 0.045, 0.04, 0.018], w, n=2.0, segm=segm_zacieku, szer=sz,
                       konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"t": [0.6, 1.01], "ton": wd}]))
    return cz


# =========================================================================== brąz: dzwonki, spirala, splot, latarnia
def dzwonek(S, p, h, r, ton="b", jasny="bj", cien="bd", ciemny="c", segm=9, rot=(0, 0, 0)):
    """Dzwonek z sercem: p = wierzch kopuły, h = wysokość, r = promień kielicha; ciemne wnętrze, jasna warga."""
    prof = [[0.0, 0.16 * h], [r * 0.80, 0.03 * h], [r, 0.0], [r * 0.98, 0.11 * h], [r * 0.68, 0.40 * h],
            [r * 0.56, 0.78 * h], [r * 0.30, 0.97 * h], [0.0, h]]
    c = (p[0], p[1] - h, p[2])
    return [{"typ": "obrot", "siatka": S, "profil": prof, "srodek": list(c), "segm": segm, "rot": list(rot), "ton": ton,
             "bez_decymacji": True, "tony": [{"n": [-0.45, 0.35, 0.82, 0.72], "ton": jasny},
                                             {"seg": [0, 0], "ton": ciemny}, {"seg": [1, 2], "ton": jasny},
                                             {"seg": [3, 3], "ton": cien}]},
            kula(S, (c[0], c[1] - 0.02 * h, c[2]), r * 0.34, cien, segm=6, n=3, bez_decymacji=True)]


def uszko(S, p, r, grub, ton="b", os_="z", ile=9, segm=5, spl=1.0):
    """Kółko (ogniwo) w płaszczyźnie prostopadłej do osi `os_`; spl > 1 — wydłużone w pionie."""
    pts = []
    for i in range(ile):
        k = 2 * math.pi * i / (ile - 1.0)
        c, s_ = math.cos(k) * r, math.sin(k) * r * spl
        pts.append((p[0] + c, p[1] + s_, p[2]) if os_ == "z" else (p[0], p[1] + s_, p[2] + c))
    return loft(S, pts, grub, grub, ton, segm=segm, szer=(0, 0, 1) if os_ == "z" else (1, 0, 0), konce=("szpic", "szpic"),
                bez_decymacji=True, tony=[{"ny": [0.5, 1.0], "ton": ton + "j"}])


def spirala(SN, punkt, r0, r1, obroty, grub, ton="n", ile=26, start=100.0, splaszcz=0.7, segm=6, zn=1.0):
    """Świecąca spirala (Archimedes) z okrągłego wałka: `punkt(dx, dy)` → punkt na powierzchni."""
    pts = []
    for i in range(ile):
        u = i / (ile - 1.0)
        u = u ** 0.72                                              # gęściej na zewnątrz (dłuższy łuk)
        k = math.radians(start + 360.0 * obroty * u)
        r = r0 + (r1 - r0) * u
        pts.append(punkt(zn * math.cos(k) * r, math.sin(k) * r))
    return loft(SN, pts, grub * splaszcz, grub, ton, segm=segm, szer=(0, 0, 1), konce=("kopula", "kopula"), kopula=0.8,
                bez_decymacji=True)


def splot_jodelka(S, O, y, h, krok, tony, gr=0.05, wys=0.02, zakres=None, segm=5, skos=0.85, pelnosc=1.30):
    """Pleciony pas: dwa rzędy pochylonych, wypukłych splotów (jodełka „>>>”) po obwodzie bryły O na wysokości y;
    h = połowa wysokości pasa, `skos` = przesunięcie splotu na wysokości rzędu w krokach, `pelnosc` > 1 — sploty
    zachodzą na siebie. `zakres(s, L)` = False pomija sploty, których nie widać."""
    ob = Obwod(O, y)
    ile = int(round(ob.L / krok))
    kr = ob.L / ile
    ton, j, d = tony
    pol = kr * h / math.hypot(kr * skos, h) * 0.5 * pelnosc
    cz = []
    for i in range(ile):
        s = kr * (i + 0.25)
        if zakres and not zakres(s, ob.L):
            continue
        for zn in (1, -1):
            so = s + (kr * 0.5 if zn < 0 else 0.0)
            p0 = ob.punkt(so - kr * skos * 0.56, wys + gr * 0.05, y - zn * h * 0.04)
            m = ob.punkt(so, wys + gr * 0.3, y + zn * h * 0.42)
            p1 = ob.punkt(so + kr * skos * 0.56, wys - gr * 0.35, y + zn * h * 0.72)
            cz.append(loft(S, [p0, m, p1], [pol * 0.80, pol, pol * 0.62], [gr * 0.62, gr, gr * 0.55], ton, n=2.5, segm=segm,
                           szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                           tony=[{"kat": [0, 72], "ton": j}, {"kat": [144, 216], "ton": d}]))
    return cz


def latarnia(S, SZY, SPL, p, r, h, ton="b", jasny="bj", cien="bd"):
    """Sześciokątna latarnia: p = środek podstawy; siatka S (rama), SZY (świecące szyby), SPL (płomień)."""
    x, y, z = p

    def ob(siatka, prof, srodek, t, tony=None, segm=6):
        return {"typ": "obrot", "siatka": siatka, "profil": prof, "srodek": list(srodek), "segm": segm, "ton": t,
                "tony": tony or [], "bez_decymacji": True}
    hs = h * 0.56                                                   # wysokość szyb
    cz = [ob(S, [[0, 0], [r * 1.12, 0], [r * 1.24, 0.02], [r * 1.24, 0.055], [r * 1.02, 0.075], [0, 0.075]], p, ton,
             [{"seg": [3, 4], "ton": jasny}, {"seg": [0, 0], "ton": cien}])]
    y1 = y + 0.06
    cz.append(ob(SZY, [[0, 0], [r * 0.86, 0], [r * 0.86, hs], [0, hs]], (x, y1, z), "n"))
    for i in range(6):                                              # słupki na narożach
        k = math.radians(60 * i)
        q = (x + math.cos(k) * r * 0.94, y1, z + math.sin(k) * r * 0.94)
        cz.append(loft(S, [q, _dod(q, (0, hs + 0.01, 0))], 0.022, 0.022, ton, n=3.0, segm=4,
                       szer=(math.cos(k), 0, math.sin(k)), konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"n": [-0.5, 0, 0.85, 0.6], "ton": jasny}]))
    yd = y1 + hs - 0.01
    cz.append(ob(S, [[0, 0], [r * 1.16, 0], [r * 1.32, 0.02], [r * 1.32, 0.05], [r * 1.24, 0.062], [r * 0.34, h * 0.31],
                     [r * 0.26, h * 0.34], [0, h * 0.35]], (x, yd, z), ton,
                 [{"n": [0.0, 0.35, 1.0, 0.80], "ton": jasny}, {"n": [1.0, 0.0, 0.0, 0.6], "ton": cien},
                  {"n": [-1.0, 0.0, -0.4, 0.75], "ton": cien}, {"seg": [0, 1], "ton": cien}, {"seg": [2, 3], "ton": jasny}]))
    top = yd + h * 0.35
    for k, szer in ((90, 1.0), (30, 0.8), (150, 0.8)):              # płomień na trzech przednich szybach
        a = math.radians(k)
        nr = (math.cos(a), 0.0, math.sin(a))
        tx = (-math.sin(a), 0.0, math.cos(a))
        d = r * 0.86 * math.cos(math.radians(30)) + 0.004

        def f(u, v):
            return (x + nr[0] * d + tx[0] * u, y1 + v, z + nr[2] * d + tx[2] * u)
        w = r * 0.36 * szer
        cz.append(loft(SPL, [f(0.0, hs * 0.10), f(0.0, hs * 0.28), f(0.004, hs * 0.52), f(-0.008, hs * 0.76),
                             f(0.012, hs * 0.95)], [w * 0.55, w, w * 0.78, w * 0.4, 0.004], 0.014, "n", segm=6,
                       szer=tx, konce=("szpic", "szpic"), bez_decymacji=True))
    return cz, top


# =========================================================================== KAMIENNY PASTERZ (Wojownik, Góry, Lv 50)
# Kaptur z zachodzących płyt łupka (liliowe i szare) z czapą śniegu, soplami i mchem; kirys jak kamienny mur ze
# świecącą spiralą w brązowym medalionie, czerwoną linką z trzema dzwonkami, szczytami gór na barkach i peleryną
# z mchu; łapy z głazów; czerwony pleciony pas z latarnią i dzwonkami; buty z bloków łupka ze śniegiem na nosku.
# Broń: Bijak-Dzwon, tarcza: Mur Kopczyków (bronie_gladkie_gory_wojownik.py). Świeci błękit 35E6F2.
PP = {"a": "AE9CC0", "aj": "D3C8DE", "ad": "806F98", "pl": "E2D8EA",                                # liliowy łupek
      "r": "BC9FB8", "rj": "DBC6D4", "rd": "8F7390",                                # różowawy łupek
      "s": "7D86A0", "sj": "A6B1C2", "sd": "575E78",                                # szary łupek
      "t": "86A3AE", "tj": "B2CBD2", "td": "5C7885",                                # szaroturkusowa skała
      "k": "5A5F7C", "kj": "7C83A0", "kd": "41455F",                                # ciemny łupek (mur, buty)
      "c": "2F2A3E", "cj": "3E3850",                                                # spoiny, wnętrze
      "w": "FBFDFF", "ws": "DDEBF7", "wd": "B4D6EE",                                              # śnieg
      "i": "9ADDF4", "ij": "D9F6FF", "id": "5DB6DC",                                # lód
      "m": "6F9438", "mj": "9CBF4C", "md": "4B6A2A", "l": "6E9F3A", "lj": "93BE4A",  # mech, listki
      "o": "76893A", "oj": "97A94E", "od": "56662B",                                # peleryna z mchu
      "z": "2F6B4A", "zj": "4C8E60", "zd": "1F4A36", "p": "6B4630",                 # świerki
      "b": "C98540", "bj": "F0B96C", "bd": "8E5528",                                # brąz
      "v": "CF4238", "vj": "EE6A54", "vd": "8E2530",                                # czerwony splot
      "u": "5B5272", "n": "35E6F2"}
P_ = Zestaw("gory_legenda_pasterz", "Kamienny Pasterz", "wojownik", _arkusz("gory_legenda_pasterz"), PP, "35E6F2",
            "D9FBFF", uszy="a")
SN_ = "Swiec_Spirala"
BLEKIT = "35E6F2"
LIL, ROZ, SZA, TUR, CIE = (("a", "aj", "ad"), ("r", "rj", "rd"), ("s", "sj", "sd"), ("t", "tj", "td"), ("k", "kj", "kd"))

# skorupa pod łupkiem: domek zwężony ku górze (przód w strefie twarzy za płaszczyzną twarzy); przednie górne rogi
# klocka głowy przykrywa osobny klocek pod płytami, wierzch niski (uszy wystają)
SKORUPA_LUPKU = dict(
    Y=[1.90, 2.05, 2.30, 2.60, 2.85, 3.02, 3.15, 3.30, 3.42, 3.50, 3.57, 3.63, 3.68, 3.72, 3.745],
    A=[0.92, 0.94, 0.95, 0.95, 0.95, 0.95, 0.95, 0.95, 0.93, 0.88, 0.79, 0.67, 0.52, 0.35, 0.18],
    B=[0.76, 0.79, 0.82, 0.84, 0.855, 0.88, 0.90, 0.91, 0.90, 0.84, 0.75, 0.64, 0.50, 0.34, 0.17],
    C=[-0.13] * 15,
    N=[7.0, 7.0, 7.0, 7.0, 7.0, 7.0, 6.6, 5.6, 4.6, 3.6, 3.0, 2.6, 2.4, 2.2, 2.1], ile=12, gora=0.3)


def pasterz_helm():
    """Kaptur z płyt łupka jak chata kryta kamieniem: rzędy dachówek z boków i z tyłu, kolumny grubych płyt wokół
    twarzy, wielki daszek z dwóch płyt schodzących się w dziób, płyty kopuły, czapa śniegu, sople, kępy mchu."""
    S = "Helm"
    rnd = random.Random(7)
    O = Oslona(**SKORUPA_LUPKU)
    cz = [O.bryla(S, "sd", [{"kat": [238, 302], "y": [1.8, 3.05], "ton": "cj"}], segm=22,
                  konce=("szpic", "szpic"))]
    cz.append(loft(S, [(0, 3.0, 0.0), (0, 3.41, 0.0), (0, 3.44, 0.0)], [0.93, 0.93, 0.88], [0.83, 0.83, 0.78], "sd", n=9.0,
                   segm=16, konce=("szpic", "szpic"), bez_decymacji=True))
    # dachówki: rzędy od dołu, spoiny w mijankę; dół odstaje najmocniej (kaptur rozchyla się jak dach)
    kat = dict(kat0=-24.0, kat1=204.0, wys_bok=(-0.035, 0.035))
    # najniższy rząd tylko z tyłu, a boki przylegają do głowy: obok kaptura mają być widoczne szczyty naramienników
    cz += rzad_lupka(S, O, 1.88, 2.36, 4, [SZA, ROZ, SZA, LIL], rnd, kat0=46.0, kat1=134.0, wys=(0.02, 0.17), gr=0.068,
                     wys_bok=(-0.02, 0.06))
    cz += rzad_lupka(S, O, 2.22, 2.68, 7, [SZA, LIL, TUR, LIL, SZA, ROZ], rnd, wys=(0.02, 0.16), gr=0.062, **kat)
    cz += rzad_lupka(S, O, 2.57, 2.97, 6, [LIL, SZA, LIL, TUR, ROZ, SZA], rnd, wys=(0.02, 0.14), gr=0.060, **kat)
    cz += rzad_lupka(S, O, 2.87, 3.24, 7, [TUR, ROZ, SZA, LIL, SZA, LIL], rnd, wys=(0.02, 0.13), gr=0.060, **kat)
    cz += rzad_lupka(S, O, 3.14, 3.46, 6, [LIL, SZA, LIL, TUR, LIL, SZA], rnd, wys=(-0.03, 0.12), gr=0.060, **kat)
    # kolumny płyt wokół twarzy (skręcone do przodu jak na ikonie; przy wąsach kota za płaszczyzną twarzy)
    for zn, ton4 in ((1, (ROZ, TUR, LIL, SZA)), (-1, (ROZ, SZA, LIL, SZA))):
        a = _jedn((0.74, 0.0, -0.67 * zn))
        for (g, d, pol), t in zip((((0.89, 2.31, 0.46), (0.93, 1.84, 0.69), 0.21), ((0.89, 2.73, 0.49), (0.94, 2.23, 0.56), 0.19),
                                   ((0.88, 3.06, 0.52), (0.93, 2.60, 0.62), 0.19), ((0.86, 3.35, 0.56), (0.91, 2.95, 0.70), 0.19)),
                                  ton4):
            dy = 0.03 if zn < 0 else 0.0
            cz.append(lupek(S, (g[0] * zn, g[1] + dy, g[2]), (d[0] * zn, d[1] + dy, d[2]), a, pol, 0.068, t))
    # czoło: naroża i wielki daszek z dwóch płyt schodzących się w dziób (liliowa i szaroturkusowa jak na ikonie)
    for zn, t in ((1, SZA), (-1, SZA)):
        cz.append(lupek(S, (0.66 * zn, 3.42, 0.50), (0.85 * zn, 3.05, 0.96), _jedn((0.80, 0.0, -0.60 * zn)), 0.27, 0.078, t))
    for zn, t in ((1, TUR), (-1, LIL)):
        pl = ((0.25 * zn, 3.42, 0.62), (0.37 * zn, 3.045, 1.19), _jedn((1.0, 0.0, -0.36 * zn)))
        cz.append(lupek(S, pl[0], pl[1], pl[2], 0.40, 0.10, t, dol_ton=t[1] if zn > 0 else t[2]))
        cz.append(rysa(S, pl[0], pl[1], pl[2], 0.10, 0.12 if zn > 0 else -0.06, 0.15, ton=t[2]))
    # płyty kopuły: przód i tył między uszami, po dwie przy uszach
    cz.append(lupek(S, (0.02, 3.72, 0.44), (0.0, 3.37, 1.03), (1, 0, 0.03), 0.37, 0.08, LIL))
    for zn, t in ((1, SZA), (-1, ROZ)):
        cz.append(lupek(S, (0.50 * zn, 3.66, 0.30), (0.66 * zn, 3.32, 0.93), _jedn((0.90, 0.0, -0.44 * zn)), 0.26, 0.075, t))
        cz.append(lupek(S, (0.44 * zn, 3.68, -0.52), (0.60 * zn, 3.36, -1.12), _jedn((-0.94, 0.0, -0.34 * zn)), 0.36, 0.075,
                        LIL if zn > 0 else SZA))
    cz.append(lupek(S, (0.0, 3.73, -0.50), (0.0, 3.40, -1.20), (-1, 0, 0), 0.30, 0.075, TUR))
    # gruba czapa śniegu między uszami, spływa na przód i na tył
    cz += snieg(S, [(0.0, 3.80, -0.10, 0.50, 0.22, 0.62), (0.05, 3.94, -0.12, 0.31, 0.16, 0.36),
                    (-0.30, 3.70, 0.46, 0.21, 0.15, 0.24), (0.06, 3.69, 0.60, 0.23, 0.15, 0.24),
                    (0.36, 3.71, 0.42, 0.19, 0.14, 0.22), (-0.24, 3.75, -0.54, 0.25, 0.13, 0.20),
                    (0.20, 3.75, -0.58, 0.23, 0.13, 0.19)], rozdz=0.075, waga=0.9)
    # sople: krótkie nad czołem (między oczami i na skroniach), dłuższe na dole przy policzkach i na karku
    for x, dl, r, z in ((-0.68, 0.26, 0.068, 1.00), (-0.47, 0.15, 0.052, 1.10), (-0.10, 0.17, 0.055, 1.20),
                        (0.53, 0.17, 0.055, 1.08), (0.71, 0.28, 0.072, 0.98)):
        cz.append(sopel(S, (x, 3.02, z), dl, r))
    for x, y, z, dl, r in ((1.00, 1.89, 0.62, 0.24, 0.070), (-0.99, 1.92, 0.60, 0.30, 0.075), (0.42, 1.90, -1.09, 0.26, 0.075),
                           (-0.62, 1.92, -1.06, 0.20, 0.06)):
        cz.append(sopel(S, (x, y, z), dl, r))
    # mech: kępy na skroniach pod uszami i przy dolnych płytach, na karku; listki sterczą poza obrys
    for p, r, k in (((1.05, 3.04, 0.44), 0.12, (1, 0, 0.3)), ((-1.05, 3.04, 0.42), 0.12, (-1, 0, 0.3)),
                    ((-1.02, 2.20, 0.28), 0.11, (-1, 0, 0.2)), ((0.50, 2.02, -1.14), 0.16, (0, 0, -1))):
        cz += kepa(S, p, r, ile=4, kier=k)
    for p, k, dl in (((1.07, 3.10, 0.44), (0.85, 0.7, 0.1), 0.21), ((-1.07, 3.10, 0.42), (-0.85, 0.7, 0.1), 0.21),
                     ((-1.05, 2.27, 0.30), (-0.8, 0.7, 0.1), 0.16)):
        cz += galazka(S, p, k, dl)
    return P_.rzecz("helm", "Kaptur z Łupkowych Płyt", "Stone Shepherd Hood", _pole(0), {S: _s("Head", 5900)}, cz,
                    {"Efekt_Iskry": (0.0, 3.95, 0.1)}, {}, "aura", uszy={"kolor": PP["a"], "srodek": PP["u"]},
                    okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


# --------------------------------------------------------------------------- klata
TULOW = dict(Y=[0.88, 0.99, 1.20, 1.45, 1.70, 1.88], A=[0.84, 0.815, 0.815, 0.83, 0.835, 0.72],
             B=[0.73, 0.69, 0.70, 0.725, 0.71, 0.60], C=[0.0] * 6, N=[3.6] * 6, ile=4)


class PelerynaZMchu(SZ.Plaszcz):
    """Krótka peleryna z mchu: szerokie, płaskie fałdy różnej długości, dół postrzępiony w nierówne zęby. Dół rozchyla
    się na boki (spod[0] duże): skrajne, najdłuższe fałdy wystają zza ramion jak na ikonie."""
    DLUGOSCI = (0.47, 0.60, 0.54, 0.62, 0.52, 0.62, 0.45)

    def _styczna(self, i, t):
        k, u = self._kat(i), t ** 1.4
        rx = self.gora[0] + (self.spod[0] - self.gora[0]) * u
        rz = self.gora[1] + (self.spod[1] - self.gora[1]) * u
        return _jedn((rx * math.cos(k), 0.0, rz * math.sin(k)))

    def _dol(self, i):
        return self.DLUGOSCI[i % len(self.DLUGOSCI)]

    def _a(self, t):
        return SZ.Plaszcz._a(self, t) * 1.16

    def czesci(self):
        cz = []
        for i in range(self.ile):
            szer = self._styczna(i, 0.6)
            ton, j, d = self.naprzemian[i % len(self.naprzemian)]
            tt = [{"kat": [60, 120], "ton": j}]
            for siatka, ts in ((self.SP, (0.0, 0.25, self.zlam + 0.08)), (self.SD, (self.zlam, 0.76, 0.90))):
                aa, bb = [self._a(t) for t in ts], [self._b(t) for t in ts]
                cz.append(loft(siatka, [self.os(i, t) for t in ts], aa, bb, ton, n=2.2, segm=6, szer=szer,
                               konce=("szpic", "szpic"), tony=tt, bez_decymacji=True))
            p, q = self.os(i, 0.87), self.os(i, 1.0)                   # strzępy: dwa zęby różnej długości
            a, b = self._a(0.9), self._b(0.9)
            for bok, pol, dl in (((-0.46, 0.56, 1.0), (0.52, 0.46, 0.45)) if i % 2 else ((0.44, 0.58, 1.1), (-0.54, 0.44, 0.35))):
                v = _dod((0, 0, 0), szer, a * bok)
                cz.append(loft(self.SD, [_dod(p, v), _dod(_mies(p, q, dl), v, 1.1)], [a * pol, a * 0.10], [b * 0.8, 0.015], ton,
                               n=2.0, segm=4, szer=szer, konce=("szpic", "szpic"), bez_decymacji=True, tony=tt))
        return cz


def pasterz_klata():
    """Mur z kamiennych bloków dookoła tułowia, brązowy medalion ze świecącą spiralą, czerwona linka z trzema
    dzwonkami, za barkami dwa szczyty gór na skalnych półkach (śnieg, mech, świerki), na
    ramionach niskie głazy, peleryna z mchu."""
    S, SN = "Klata", "Naramiennik"
    rnd = random.Random(11)
    O = Oslona(**TULOW)
    cz = [O.bryla(S, "c", segm=14, konce=("szpic", "szpic"))]
    RM, YM = 0.30, 1.485                                            # medalion

    def pomin(y):
        def f(s0, s1, L):
            m = ((s0 + s1) / 2.0) % L
            return abs(m - L / 2) < 0.10 and abs(y - YM) < 0.2        # pod medalionem
        return f
    LJ = ("a", "aj", "ad")
    kol = ([LJ, CIE, LJ, CIE, CIE, LJ, LJ, CIE], [CIE, LJ, CIE, LJ, LJ, CIE, LJ, CIE], [LJ, LJ, CIE, CIE, LJ, CIE, LJ, CIE],
           [CIE, LJ, LJ, CIE, LJ, LJ, CIE, LJ], [LJ, CIE, CIE, LJ, CIE, LJ, CIE, CIE])
    kol = (kol[0], [CIE, LJ, LJ, CIE, LJ, CIE, LJ]) + kol[1:]
    dlg = ([0.95, 1.1, 0.85, 1.05, 0.9, 1.15, 1.0], [1.05, 0.85, 1.15, 0.95, 1.1, 0.9, 1.0], [1.1, 1.2, 0.95, 1.15, 1.0, 1.2])
    for i, (y, h) in enumerate(((0.965, 0.080), (1.115, 0.062), (1.262, 0.076), (1.424, 0.074), (1.584, 0.074), (1.744, 0.074))):
        cz += rzad_cegiel(S, O, y, h, dlg[2 if i == 5 else i % 2], kol[i], rnd,
                           faza=(0.0, 0.33, 0.12, 0.36, 0.05, 0.36)[i], gr=0.060, pomin=pomin(y),
                           od_plecow=0.36)
    # czerwona skręcana linka (cieńsza niż pleciony pas) opuszczona łukiem pod medalion, na niej trzy dzwonki
    ob = Obwod(O, 1.115)

    def linka(s):
        return 1.080 + 0.20 * (abs(s - ob.L / 2) / 1.5) ** 1.25
    ss = [ob.L / 2 - 2.2 + 4.4 * i / 33.0 for i in range(34)]
    cz.append(loft(S, [ob.punkt(s, 0.108, linka(s)) for s in ss], [0.042 if i % 2 else 0.033 for i in range(34)],
                   [0.042 if i % 2 else 0.033 for i in range(34)], "v", n=2.0, segm=5, szer=(0, 1, 0), konce=("szpic", "szpic"),
                   bez_decymacji=True,
                   tony=[{"t": [i / 33.0, (i + 1) / 33.0], "kat": [72 * ((i + d) % 5), 72 * ((i + d) % 5) + 72], "ton": w}
                         for i in range(33) for d, w in ((0, "vj"), (1, "vj"), (3, "vd"))]))
    for x in (-0.43, 0.0, 0.43):
        s = ob.L / 2 + x
        y = linka(s)
        p = ob.punkt(s, 0.135, y)
        cz.append(loft(S, [ob.punkt(s, 0.09, y + 0.052), ob.punkt(s, 0.155, y + 0.02), ob.punkt(s, 0.145, y - 0.065)], 0.026,
                       0.018, "b", segm=5, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"n": [0, 0.3, 0.9, 0.7], "ton": "bj"}]))
        cz += dzwonek(S, (p[0], y - 0.04, p[2] + 0.012), 0.160, 0.082, segm=7)
    # medalion: brązowa obręcz, ciemna tarcza, świecąca spirala
    zm = O.punkt(270, YM, 0.0)[2]
    cz.append(loft(S, [(0, YM, zm - 0.01), (0, YM, zm + 0.10)], RM * 0.94, RM * 0.94, "td", n=2.0, segm=12, szer=(1, 0, 0),
                   konce=("szpic", "szpic"), bez_decymacji=True))
    pts = [(math.cos(2 * math.pi * i / 15.0) * RM, YM + math.sin(2 * math.pi * i / 15.0) * RM, zm + 0.09)
           for i in range(16)]
    cz.append(loft(S, pts, 0.066, 0.048, "b", n=2.4, segm=6, szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"n": [-0.35, 0.65, 0.65, 0.70], "ton": "bj"}, {"n": [0.3, -0.75, 0.1, 0.72], "ton": "bd"}]))
    cz.append(spirala(SN_, lambda dx, dy: (dx, YM + dy, zm + 0.115), 0.012, 0.195, 2.1, 0.028, ile=20, segm=5))
    # peleryna z mchu i zielony wałek na karku
    PM = PelerynaZMchu(ton="o", jasny="oj", rant=None, ile=7, naprzemian=(("o", "oj", "od"), ("o", "o", "od")),
                       gora=(0.86, 0.72), spod=(1.48, 0.95), kat=50.0, grub=(0.05, 0.080))
    cz += PM.czesci()
    for x in (-0.45, 0.0, 0.45):
        cz.append(kula(S, (x, 1.83 - abs(x) * 0.08, -0.74 + abs(x) * 0.12), 0.20, "m", skala=(1.35, 0.55, 0.65), segm=6, n=4,
                       bez_decymacji=True, tony=[{"ny": [0.35, 1.0], "ton": "mj"}, {"ny": [-1.0, -0.5], "ton": "md"}]))
    # --- naramiennik na ramieniu: niski głaz z mchem, okrywa bark i idzie za ręką (prawy = obrót o 180°)
    cz.append(loft(SN, [(0.87, 1.60, 0), (0.87, 1.71, 0), (0.87, 1.88, 0), (0.87, 1.95, 0)], [0.36, 0.43, 0.425, 0.35],
                   [0.32, 0.39, 0.385, 0.31], "k", n=4.2, segm=10, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"kat": [330, 360], "ton": "kj"}, {"kat": [0, 30], "ton": "kj"}, {"ny": [0.45, 1.0], "ton": "t"},
                         {"ny": [-1.0, -0.5], "ton": "kd"}]))
    for zn in (1, -1):
        cz.append(kula(SN, (1.12, 1.93, 0.27 * zn), 0.16, "m", skala=(1.1, 0.42, 0.85), segm=7, n=3, bez_decymacji=True,
                       tony=[{"ny": [0.35, 1.0], "ton": "mj"}]))
        cz.append(kula(SN, (1.08, 1.86, 0.37 * zn), 0.10, "m", skala=(0.7, 1.15, 0.5), segm=6, n=3, bez_decymacji=True))
    # --- szczyty stoją na tułowiu, za barkami (z < 0): na ramieniu przy uniesionej ręce wchodziłyby w kaptur, a tu widać
    #     oba z przodu, z tyłu i w ciosie, dłonie i młot mijają je w klipach (próba: odstęp stożka od rąk i młota)
    SZ_ = "Szczyty"
    for zn in (1, -1):
        cz.append(loft(SZ_, [(1.43 * zn, y, -0.50) for y in (1.72, 1.80, 1.94, 1.995)],
                  [0.46, 0.60, 0.61, 0.54], [0.26, 0.345, 0.355, 0.30], "k", n=3.4, segm=10, konce=("szpic", "szpic"),
                  bez_decymacji=True, tony=[{"kat": [36, 108], "ton": "kj"}, {"ny": [0.5, 1.0], "ton": "t"},
                                            {"ny": [-1.0, -0.5], "ton": "kd"}]))
        cz += szczyt(SZ_, [(1.44 * zn, 1.95, -0.47), (1.48 * zn, 2.22, -0.50), (1.55 * zn, 2.54, -0.54),
                          (1.63 * zn, 2.86, -0.58), (1.70 * zn, 3.14, -0.60)],
                    [0.45, 0.38, 0.27, 0.17, 0.035], ["t", "tj", "a", "s", "td", "aj", "a"], snieg_od=0.54, splaszcz=0.86,
                    czubek="szpic", segm_sniegu=8, segm_zacieku=5,
                    zacieki=[(k if zn > 0 else 180 - k, d, r)
                             for k, d, r in ((60, 0.20, 0.075), (118, 0.13, 0.065), (200, 0.20, 0.075), (290, 0.22, 0.08))])
        cz += szczyt(SZ_, [(1.83 * zn, 1.95, -0.42), (1.89 * zn, 2.21, -0.43), (1.96 * zn, 2.50, -0.44)], [0.235, 0.16, 0.025],
                    ["s", "aj", "t", "a", "td", "tj"], snieg_od=0.56, segm=6, gr=0.026, segm_sniegu=6, czubek="szpic",
                    segm_zacieku=5, zacieki=((80, 0.18, 0.05),))
        cz += swierk(SZ_, (1.60 * zn, 1.97, -0.20), 0.36, 0.125, pien=None)
        cz += swierk(SZ_, (1.95 * zn, 1.97, -0.62), 0.42, 0.145, pien=None)
        cz.append(mech(SZ_, [(1.24 * zn, 1.985, -0.21, 0.17, 0.055, 0.085), (1.52 * zn, 1.985, -0.18, 0.17, 0.055, 0.08),
                            (1.84 * zn, 1.985, -0.22, 0.14, 0.055, 0.10), (1.34 * zn, 1.88, -0.145, 0.055, 0.10, 0.045),
                            (1.72 * zn, 1.86, -0.15, 0.06, 0.12, 0.045)], rozdz=0.085))
        cz.append(mech(SZ_, [(1.30 * zn, 1.985, -0.80, 0.16, 0.055, 0.08), (1.64 * zn, 1.985, -0.82, 0.18, 0.055, 0.08),
                            (1.50 * zn, 1.88, -0.855, 0.06, 0.11, 0.045)], rozdz=0.085))
    return P_.rzecz("klata", "Kirys z Kamiennego Muru", "Stone Shepherd Plate", _pole(1),
                    {S: _s("UpperTorso", 4500), SN_: _s("UpperTorso", 420, BLEKIT),
                     **PM.siatki(budzet=(700, 800), stoi=(1.0, 1.8), bieg=(3.0, 5.0), odchyl=(5.0, 8.0)),
                     SN: _s("LeftUpperArm", 210, para="y180"), SZ_: _s("UpperTorso", 1420)}, cz,
                    {"Efekt_Iskry": (0.0, YM, zm + 0.25)}, {SN_: {"neon": BLEKIT, "puls": 0.7}}, "puls,aura",
                    zakrywa=["UpperTorso"], okrywa=SZ.NARAMIENNIK_OKRYWA, przechodzi=SZ.RAMIE_PRZECHODZI)


# --------------------------------------------------------------------------- rękawice
def pasterz_rekawice():
    """Łapa z gładkich głazów: duży głaz dłoni, trzy wielkie głazy palców w ciemnych szczelinach, głaz z boku, brązowy
    mankiet, świecąca spirala na grzbiecie."""
    S = "Rekawica"
    kam = [{"ny": [-1.0, -0.50], "ton": "ad"}, {"ny": [0.50, 1.0], "ton": "aj"}]
    cz = [loft(S, [(RX, 0.58, 0.0), (RX, 0.68, 0.0), (RX, 0.84, 0.0), (RX, 0.98, 0.0), (RX, 1.06, 0.0)],
               [0.22, 0.315, 0.35, 0.33, 0.29], [0.22, 0.31, 0.35, 0.33, 0.29], "a", n=2.35, segm=18, ile=7,
               konce=("szpic", "szpic"), bez_decymacji=True,
               tony=[{"ny": [0.35, 1.0], "ton": "aj"}, {"y": [0.5, 0.735], "ton": "ad"}])]
    for dx, r, y, z in ((-0.225, 0.148, 0.655, 0.225), (0.0, 0.168, 0.615, 0.285), (0.225, 0.148, 0.655, 0.225)):
        cz.append(kula(S, (RX + dx, y, z), r, "a", skala=(0.98, 1.08, 1.05), segm=12, n=7, bez_decymacji=True, tony=kam))
        cz.append(kula(S, (RX + dx - 0.055, y + 0.085, z + r * 0.72), 0.034, "pl", skala=(0.9, 1.15, 0.5), segm=8, n=4,
                       rot=(-38, 0, 18), bez_decymacji=True))                    # połysk głazu
    for zn in (1, -1):                                                            # głaz po boku (kciuk z ikony)
        cz.append(kula(S, (RX + 0.335 * zn, 0.80, 0.06), 0.13, "a", skala=(0.72, 1.15, 1.0), segm=10, n=6,
                       bez_decymacji=True, tony=kam))
    # brązowy mankiet: gruba obręcz z dwoma rantami i pasem połysku
    ys = [1.00, 1.025, 1.05, 1.065, 1.165, 1.18, 1.205, 1.225, 1.245]
    rr = [0.32, 0.372, 0.372, 0.350, 0.356, 0.380, 0.380, 0.345, 0.27]
    cz.append(loft(S, [(RX, y, 0.0) for y in ys], rr, rr, "b", n=2.4, segm=18, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"y": [1.065, 1.17], "kat": [242, 262], "ton": "bj"}, {"y": [1.065, 1.17], "kat": [62, 82], "ton": "bj"},
                         {"y": [1.05, 1.066], "ton": "bd"}, {"y": [1.166, 1.18], "ton": "bd"},
                         {"y": [1.02, 1.05], "ton": "bj"}, {"y": [1.18, 1.206], "ton": "bj"},
                         {"y": [1.226, 1.24], "ton": "bd"}, {"y": [1.241, 1.3], "ton": "c"},
                         {"ny": [-1.0, -0.5], "ton": "bd"}]))

    def na(dx, dy):
        z, _nx, _nz = ZG.superelipsa_z(dx, 0.35, 0.35, 2.35)
        return (RX + dx, 0.875 + dy, z + 0.012 - 0.6 * max(0.0, dy) ** 2)
    cz.append(spirala(SN_, na, 0.008, 0.112, 1.9, 0.021, ile=23, segm=5))
    return P_.rzecz("rekawice", "Łapy z Górskich Głazów", "Stone Shepherd Paws", _pole(2),
                    {S: _s("LeftHand", 2100, para="x"), SN_: _s("LeftHand", 400, BLEKIT, "x")}, cz,
                    {"Efekt_Iskry": (RX, 0.86, 0.5)}, {SN_: {"neon": BLEKIT, "puls": 0.7}}, "puls",
                    zakrywa=SZ.DLONIE_ZAKRYWA)


# --------------------------------------------------------------------------- pas
def pasterz_pas():
    """Czerwony pleciony pas (jodełka), na brązowych pętlach dzwonek – latarnia – dzwonek (przesunięte na bok kota);
    latarnia z błękitnym płomieniem kołysze się razem ze szybami i płomieniem."""
    S, SL, SZY, SPL = "Pas", "Latarnia", "Swiec_Szyby", "Swiec_Plomien"
    Y0, YS, Y1 = 0.665, 0.77, 0.875
    CZ = SZ.Pas.CZ
    O = Oslona([0.6, 0.77, 0.95], [0.845] * 3, [0.735] * 3, [CZ] * 3, [6.0] * 3, ile=4)
    cz = [loft(S, [(0, Y0, CZ), (0, Y0 + 0.03, CZ), (0, Y1 - 0.03, CZ), (0, Y1, CZ)], [0.80, 0.85, 0.85, 0.80],
               [0.69, 0.74, 0.74, 0.69], "vd", n=6.0, segm=28, konce=("szpic", "szpic"), bez_decymacji=True)]
    cz += splot_jodelka(S, O, YS, 0.118, 0.27, ("v", "vj", "vd"), gr=0.052, wys=0.020, segm=5)
    ob = Obwod(O, YS)

    def petla(x, szer=0.032):
        s = ob.L / 2 + x
        return loft(S, [ob.punkt(s, 0.0, Y1 + 0.025), ob.punkt(s, 0.085, Y1 - 0.015), ob.punkt(s, 0.10, YS),
                        ob.punkt(s, 0.09, Y0 + 0.02), ob.punkt(s, 0.06, Y0 - 0.04)], szer, 0.024, "b", n=2.6, segm=6,
                    szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                    tony=[{"n": [-0.3, 0.3, 0.9, 0.75], "ton": "bj"}])
    for x in (-0.24, 0.68):
        cz.append(petla(x))
        p = ob.punkt(ob.L / 2 + x, 0.10)
        cz += dzwonek(S, (p[0], Y0 + 0.0, p[2] + 0.01), 0.215, 0.108, segm=9)
    # latarnia między dzwonkami, na pętli i kółku; kołysze się wokół pętli
    xl = 0.22
    cz.append(petla(xl, 0.038))
    p = ob.punkt(ob.L / 2 + xl, 0.0)
    r, h = 0.142, 0.37
    zl = p[2] + 0.20
    zaw = (p[0], Y0 + 0.0, p[2] + 0.09)
    lat, top = latarnia(SL, SZY, SPL, (p[0], 0.235, zl), r, h)
    cz += lat
    cz.append(uszko(SL, (p[0], top + 0.028, zl), 0.044, 0.015, "b", os_="z", ile=8, segm=5))
    cz.append(loft(SL, [(p[0], top + 0.055, zl), (p[0], top + 0.085, zl - 0.03), zaw], 0.016, 0.016, "b", segm=5,
                   konce=("szpic", "szpic"), bez_decymacji=True))
    kol = ZG.ruch(zaw, (0.25, 0, 1), kat=6.0, okres=2.8, bieg_kat=12.0, bieg_okres=0.7)
    raz = dict(kol, kat=0.0, bieg_kat=0.0, rodzic=SL)
    return P_.rzecz("pas", "Pleciony Pas z Latarnią", "Stone Shepherd Lantern Belt", _pole(3),
                    {S: _s("LowerTorso", 2300), SL: dict(_s("LowerTorso", 520), ruch=kol),
                     SZY: dict(_s("LowerTorso", 40, "BDF6FF"), ruch=raz), SPL: dict(_s("LowerTorso", 200, "12C6EE"), ruch=raz)}, cz,
                    {"Efekt_Iskry": (p[0], 0.42, zl + 0.1)},
                    {SZY: {"neon": "BDF6FF", "puls": 0.5}, SPL: {"neon": "12C6EE", "puls": 0.9, "migotanie": True}},
                    "puls", glowna=S, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


# --------------------------------------------------------------------------- buty
def _blok(S, y0, y1, a, b, x, z, tony, rnd, n=3.6, segm=12):
    """Kamienny blok cholewy: pierścień z fazą, każda ściana w innym odcieniu (łupek w fasetach)."""
    ton, j, d = tony
    kr = 360.0 / segm
    tt = []
    for i in range(segm):
        t = rnd.choice((ton, ton, ton, d, j if i in (1, 2, 3, 4, 7, 8) else ton))
        tt.append({"kat": [kr * i + 0.1, kr * (i + 1) - 0.1], "ton": t})
    tt += [{"ny": [0.35, 1.0], "ton": j}, {"ny": [-1.0, -0.4], "ton": d}]
    f = 0.022
    return loft(S, [(x, y0, z), (x, y0 + f, z), (x, y1 - f, z), (x, y1, z)], [a - f, a, a, a - f], [b - f, b, b, b - f], ton,
                n=n, segm=segm, konce=("szpic", "szpic"), bez_decymacji=True, tony=tt)


def pasterz_buty():
    """Buty z ułożonych bloków łupka: trzy bloki cholewy z szerszą głowicą (zacieki mchu), kamienna stopa na grubej
    podeszwie, śnieg na nosku, brązowa opaska przez podbicie, mech przy kostce."""
    SG, SS = "But_Golen", "But_Stopa"
    rnd = random.Random(5)
    cz = [loft(SG, [(BX, 0.16, 0), (BX, 0.50, 0)], 0.27, 0.262, "c", n=3.4, segm=14, konce=("szpic", "szpic"),
               bez_decymacji=True)]
    cz.append(_blok(SG, 0.150, 0.275, 0.292, 0.288, BX, 0.0, CIE, rnd))
    cz.append(_blok(SG, 0.283, 0.405, 0.304, 0.294, BX + 0.006, 0.004, CIE, rnd))
    cz.append(_blok(SG, 0.413, 0.555, 0.328, 0.322, BX, 0.0, ("td", "t", "k"), rnd))
    cz.append(loft(SG, [(BX, 0.54, 0), (BX, 0.561, 0)], [0.245, 0.235], [0.24, 0.23], "c", n=3.2, segm=14,
                   konce=("szpic", "szpic"), bez_decymacji=True))                  # ciemny otwór cholewy
    cz.append(mech(SG, [(BX - 0.12, 0.555, 0.27, 0.12, 0.035, 0.06), (BX + 0.02, 0.55, 0.29, 0.10, 0.03, 0.05),
                        (BX - 0.10, 0.49, 0.318, 0.05, 0.075, 0.03), (BX + 0.06, 0.51, 0.318, 0.035, 0.05, 0.026)],
                   rozdz=0.036, waga=0.9))
    cz.append(mech(SG, [(BX + 0.20, 0.555, -0.22, 0.09, 0.035, 0.09), (BX + 0.10, 0.55, -0.29, 0.10, 0.03, 0.05),
                        (BX + 0.12, 0.49, -0.318, 0.045, 0.07, 0.028)], rozdz=0.04, waga=0.9))
    # stopa: podeszwa, kamienny but, blok noska, śnieg, opaska, mech
    cz.append(loft(SS, [(BX, 0.045, -0.31), (BX, 0.045, -0.26), (BX, 0.045, 0.30), (BX, 0.045, 0.66), (BX, 0.045, 0.75),
                        (BX, 0.045, 0.79)], [0.22, 0.28, 0.315, 0.305, 0.25, 0.17], [0.035, 0.05, 0.05, 0.05, 0.05, 0.035], "kd",
                   n=3.4, segm=10, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"ny": [0.4, 1.0], "ton": "k"}]))
    cz.append(loft(SS, [(BX, 0.12, -0.20), (BX, 0.15, 0.06), (BX, 0.16, 0.30), (BX, 0.145, 0.56), (BX, 0.12, 0.68),
                        (BX, 0.11, 0.73)], [0.24, 0.285, 0.292, 0.275, 0.21, 0.14], [0.06, 0.12, 0.135, 0.12, 0.085, 0.05], "k",
                   n=3.0, segm=12, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"kat": [30, 60], "ton": "kj"}, {"kat": [120, 150], "ton": "s"}, {"ny": [0.6, 1.0], "ton": "s"},
                         {"kat": [330, 360], "ton": "kd"}]))
    cz += snieg(SS, [(BX, 0.265, 0.50, 0.235, 0.080, 0.17), (BX - 0.03, 0.305, 0.46, 0.15, 0.06, 0.12),
                     (BX - 0.17, 0.20, 0.60, 0.075, 0.07, 0.07), (BX + 0.02, 0.20, 0.68, 0.10, 0.07, 0.065),
                     (BX + 0.18, 0.205, 0.55, 0.07, 0.075, 0.08)], rozdz=0.042, opust=0.032, szerzej=0.01, waga=1.0)
    pts = []
    for i in range(11):                                                 # opaska przez podbicie (przylega do buta)
        k = math.radians(-6 + 192 * i / 10.0)
        c, s_ = math.cos(k), math.sin(k)
        pts.append((BX + 0.306 * math.copysign(abs(c) ** 0.76, c), 0.13 + 0.185 * math.copysign(abs(s_) ** 0.76, s_),
                    0.265))
    cz.append(loft(SS, pts, 0.066, 0.030, "b", n=3.2, segm=8, szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"ny": [0.55, 1.0], "ton": "bj"}, {"kat": [0, 45], "ton": "bd"}, {"kat": [135, 180], "ton": "bd"}]))
    for zn in (1, -1):
        cz += kepa(SS, (BX + 0.285 * zn, 0.17, 0.10), 0.075, ile=4, kier=(zn, 0, 0.1), rozrzut=1.3)
    return P_.rzecz("buty", "Buty z Łupkowych Bloków", "Stone Shepherd Boots", _pole(4),
                    {SG: _s("LeftLowerLeg", 1000, para="x"), SS: _s("LeftFoot", 1900, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def kamienny_pasterz():
    return P_.zestaw("Wojownik, Góry", [pasterz_helm(), pasterz_klata(), pasterz_rekawice(), pasterz_pas(), pasterz_buty()])


LEGENDY = {"gory_legenda_pasterz": kamienny_pasterz}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in LEGENDY.items():
        zg.ZESTAWY[id_] = fn
