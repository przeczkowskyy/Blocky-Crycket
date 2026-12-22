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
- `latarnia(...)` — sześciokątna latarnia (rama, szyby, płomień; w pasie jako część ruchoma),
- `OslonaX(X, ...)` — `Oslona` przesunięta w bok (dłoń X = RX, goleń X = BX, ramię X = 0,86): te same rzędy i obwody,
- `kosmyk(...)`, `rzad_futra(...)`, `wieniec_futra(...)` — futro z grubych kosmyków: pojedynczy, rząd po obwodzie bryły
  (jak dachówki, w dół albo w górę) i wieniec wzdłuż dowolnej krzywej (kryza wokół twarzy, mankiety, rąbki),
- `plyta(...)` — gruba wielokątna płyta śniegu / lodu / kamienia z fazą, zwraca też układ (u, v) na wierzchu do pęknięć,
- `sznur(...)` — skręcana lina z tonami splotu, `szpon(...)` — zakrzywiony pazur / róg z połyskiem,
- `klebek(...)`, `wieniec_klebkow(...)`, `polysk(...)` — chmura i puch: pękaty kłąb w 4 tonach, puchaty rąbek wzdłuż krzywej
  (kołnierz, mankiet), łuk połysku na kłębie,
- `piorun(...)` — błyskawica z ikony (ramka + świecące wnętrze), `korona(...)` — rozchylona korona ze szpicami i śniegiem,
- `_przejscie(...)`, `_niebo(...)`, `_falda(...)` — paleta przejścia kolorów, pasy tonów po wysokości i fałdy szaty.

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko gory_legenda_pasterz (tak samo _yeti i _burza)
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


# =========================================================================== futro, płyty śniegu, liny (wspólne bryły Gór)
def _il(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _sk(a, b):
    return sum(x * y for x, y in zip(a, b))


class OslonaX(Oslona):
    """`Oslona` o osi przesuniętej na x = X (dłoń, goleń, ramię, but) — do `Obwod`, `rzad_futra`, `splot_jodelka`."""

    def __init__(self, X, *a, **kw):
        Oslona.__init__(self, *a, **kw)
        self.X = X

    def punkt(self, kat, y, wys=0.0):
        p = Oslona.punkt(self, kat, y, wys)
        return (p[0] + self.X, p[1], p[2])

    def bryla(self, S, ton, tony=None, **kw):
        cz = Oslona.bryla(self, S, ton, tony, **kw)
        cz["punkty"] = [[p[0] + self.X, p[1], p[2]] for p in cz["punkty"]]
        return cz


def _na(O, kat, y, wys=0.0):
    """(punkt, normalna) powierzchni `Oslona` odsunięty wzdłuż PRAWDZIWEJ normalnej — działa też na kopule."""
    y0 = min(O.Y[-1] - 0.012, max(O.Y[0] + 0.012, y))
    ta, tb = _rozn(O.punkt(kat + 0.6, y0), O.punkt(kat - 0.6, y0)), _rozn(O.punkt(kat, y0 + 0.01), O.punkt(kat, y0 - 0.01))
    n = _jedn(_il(ta, tb))
    p = O.punkt(kat, y)
    os_ = (getattr(O, "X", 0.0), y, O.przekroj(y)[2])
    if _sk(n, _rozn(p, os_)) + 0.02 * n[1] < 0:
        n = tuple(-v for v in n)
    return _dod(p, n, wys), n


def _przod(O, x, y, wys=0.0, tyl=False):
    """Punkt na przedniej (tylnej) ścianie bryły `O` dla zadanego x."""
    a, b, c, n = O.przekroj(y)
    z, nx, nz = ZG.superelipsa_z(x - getattr(O, "X", 0.0), a, b, n)
    zn = -1.0 if tyl else 1.0
    return (x + nx * wys, y, c + zn * (z + nz * wys))


def _loft_kosmyka(S, pts, bok, sz, gr, tony, segm=6):
    """Kosmyk z czterech pierścieni: szeroki i pulchny u nasady, długi miękki szpic; cień tylko pod spodem i przy czubku
    (połowy w dwóch mocnych tonach czytały się jak kryształ — próba 1)."""
    ton, j, d = tony
    kr = 360.0 / segm
    tt = [{"kat": [0, 90 - kr / 4.0], "ton": j}, {"kat": [180 - kr, 180], "t": [0.55, 1.01], "ton": d}]
    return loft(S, pts, [sz * 0.80, sz, sz * 0.62, sz * 0.05], [gr * 0.60, gr, gr * 0.72, gr * 0.10], ton, n=2.0, segm=segm,
                szer=bok, konce=("szpic", "szpic"), bez_decymacji=True, tony=tt + [{"kat": [180, 360], "ton": d}])


def kosmyk(S, p, kier, nrm, dl, sz, gr, tony, odg=0.10, skret=0.0, segm=6):
    """Gruby kosmyk futra: nasada p (chowa się w bryle), kierunek `kier`, `nrm` = na zewnątrz powierzchni; `odg` i
    `skret` = odgięcie czubka na zewnątrz i w bok (w długościach), sz / gr = pół szerokości i grubości,
    tony = (baza, jasny bok, cień)."""
    K = _jedn(kier)
    N = _jedn(_dod(nrm, K, -_sk(nrm, K)))
    A = _il(N, K)
    pts = [_dod(p, N, -gr * 0.4)]
    for u, w in ((0.42, 0.30), (0.78, 0.45), (1.0, 0.25)):
        q = _dod(_dod(p, K, dl * u), N, gr * w + odg * dl * u * u)
        pts.append(_dod(q, A, skret * dl * u * u))
    return _loft_kosmyka(S, pts, A, sz, gr, tony, segm)


def rzad_futra(S, O, yg, yd, ile, kolory, rnd, kat0=None, kat1=None, szer=1.35, gr=0.075, odg=0.07, luz=1.0, segm=6,
               faza=0.0, pomin=None, wys=0.0):
    """Rząd kosmyków po bryle O: nasady na wysokości yg, czubki na yd (yd < yg — w dół, yd > yg — nastroszone w górę).
    Bez kątów — cały obwód, z kątami — od kat0 przez plecy (90°) do kat1. `luz` = losowa długość, szerokość i
    skręt; `kolory` = trójki tonów na zmianę; `pomin(kat)` = True dla kosmyków, których nie widać."""
    ob = Obwod(O, min(O.Y[-1], max(O.Y[0], (yg + yd) / 2.0)))
    if kat0 is None:
        s0, dl = 0.0, ob.L
    else:
        s0 = ob.s_kata(kat0)
        dl = (ob.L - s0) + ob.s_kata(kat1)
    krok = dl / ile
    cz = []
    for i in range(ile):
        s = s0 + krok * (i + 0.5 + faza) + rnd.uniform(-0.12, 0.12) * krok * luz
        k = ob.kat(s)
        t = kolory[(i + rnd.randrange(2)) % len(kolory)]
        ds, f, w = (rnd.choice((-1, 1)) * rnd.uniform(0.15, 0.5) * krok * luz, 1.0 + rnd.uniform(-0.16, 0.12) * luz,
                    krok * 0.5 * szer * (1.0 + rnd.uniform(-0.14, 0.14) * luz))
        if pomin and pomin(k % 360.0):
            continue
        pts, nn = [], []
        for u, h in ((0.0, -gr * 0.4), (0.42, gr * 0.35), (0.78, gr * 0.45 + odg * 0.6), (1.0, gr * 0.2 + odg)):
            p, n = _na(O, ob.kat(s + ds * u * u), yg + (yd - yg) * f * u, h + wys)
            pts.append(p)
            nn.append(n)
        cz.append(_loft_kosmyka(S, pts, _il(nn[1], _jedn(_rozn(pts[2], pts[0]))), w, gr, t, segm))
    return cz


def wieniec_futra(S, krzywa, ile, kolory, rnd, dl, sz, gr, odg=0.10, luz=1.0, segm=6, faza=0.0, pomin=None):
    """Kosmyki wzdłuż krzywej: `krzywa(u)` dla u 0–1 zwraca (nasada, kierunek włosa, normalna na zewnątrz);
    `dl` = długość albo funkcja u."""
    cz = []
    dlug = dl if callable(dl) else (lambda u: dl)
    for i in range(ile):
        u = (i + 0.5 + faza + rnd.uniform(-0.15, 0.15) * luz) / ile
        t = kolory[(i + rnd.randrange(2)) % len(kolory)]
        f, g, sk = 1.0 + rnd.uniform(-0.18, 0.14) * luz, 1.0 + rnd.uniform(-0.14, 0.14) * luz, rnd.choice((-1, 1)) * rnd.uniform(0.05, 0.25) * luz
        if pomin and pomin(u % 1.0):
            continue
        p, k, n = krzywa(u % 1.0)
        cz.append(kosmyk(S, p, k, n, dlug(u % 1.0) * f, sz * g, gr, t, odg=odg, skret=sk, segm=segm))
    return cz


def plyta(S, c, nrm, gora, a, b, gr, tony, segm=6, obrot=0.0, n=2.0, wierzch=0.78):
    """Gruba wielokątna płyta (ubity śnieg, lód, kamień): c = środek spodu, `nrm` = normalna, `gora` = kierunek osi b,
    a / b = pół szerokości i wysokości, gr = grubość, tony = (wierzch, faza u góry, faza u dołu, bok).
    Zwraca (część, na) — na(u, v, wys) = punkt na wierzchu płyty (u w prawo −1…1, v w górę)."""
    ton, j, d, bok = tony
    N = _jedn(nrm)
    B = _jedn(_dod(gora, N, -_sk(gora, N)))
    A = _il(B, N)
    if obrot:
        k = math.radians(obrot)
        A, B = (tuple(A[i] * math.cos(k) + B[i] * math.sin(k) for i in range(3)),
                tuple(B[i] * math.cos(k) - A[i] * math.sin(k) for i in range(3)))
    cz = loft(S, [_dod(c, N, -gr * 0.35), _dod(c, N, gr * 0.55), _dod(c, N, gr)], [a * 0.94, a, a * wierzch],
              [b * 0.94, b, b * wierzch], bok, n=n, segm=segm, szer=A, konce=("szpic", "szpic"), bez_decymacji=True,
              tony=[{"t": [0.5, 0.9], "ton": j}, {"t": [0.5, 0.9], "kat": [180, 360], "ton": d}, {"t": [0.95, 1.01], "ton": ton}])

    def na(u, v, wys=0.0):
        return _dod(_dod(_dod(c, N, gr + wys), A, u * a), B, v * b)
    na.szer, na.gora, na.nrm = A, B, N
    return cz, na


def pekniecie(SN, na, punkty, sz=0.020, gr=0.014, ton="n", wys=0.003):
    """Świecące pęknięcie na wierzchu płyty: łamana punktów (u, v), zwężona ku końcowi."""
    pts = [na(u, v, wys) for u, v in punkty]
    m = len(pts)
    k = _rozn(pts[-1], pts[0])
    return loft(SN, pts, [sz * (1.0 - 0.75 * i / (m - 1.0)) for i in range(m)], gr, ton, n=2.0, segm=4,
                szer=_il(na.nrm, k), konce=("szpic", "szpic"), bez_decymacji=True)


def sznur(S, pts, r, tony=("r", "rj", "rd"), segm=5, szer=(0, 1, 0)):
    """Skręcana lina: grubość na przemian i ukośne tony splotu; pts gęsto (co ok. 1,3 promienia)."""
    m = len(pts)
    ton, j, d = tony
    kr = 360.0 / segm
    dl = [0.0]
    for a, b in zip(pts, pts[1:]):
        dl.append(dl[-1] + math.dist(a, b))
    tt = [{"t": [dl[i] / dl[-1] - 1e-4, dl[i] / dl[-1] + 1e-4], "kat": [kr * ((i + e) % segm) + 0.1, kr * ((i + e) % segm + 1) - 0.1],
           "ton": w} for i in range(m - 1) for e, w in ((0, j), (1, j), (3, d))]
    rr = [r if i % 2 else r * 0.80 for i in range(m)]
    return loft(S, pts, rr, rr, ton, n=2.0, segm=segm, szer=szer, konce=("szpic", "szpic"), bez_decymacji=True, tony=tt)


def szpon(S, pts, rr, ton="h", jasny="hj", cien="hd", segm=6, szer=(1, 0, 0), ile=0):
    """Zakrzywiony pazur albo róg: łamana i promienie, z jasnym pasem połysku na grzbiecie."""
    kr = 360.0 / segm
    return loft(S, pts, rr, rr, ton, n=2.0, segm=segm, szer=szer, konce=("szpic", "szpic"), ile=ile, bez_decymacji=True,
                tony=[{"kat": [kr + 0.1, 2 * kr - 0.1], "ton": jasny}, {"kat": [180, 360], "ton": cien}])


# =========================================================================== chmury, błyskawice, korona (wspólne bryły Gór)
def klebek(S, p, r, tony, skala=(1.0, 1.0, 1.0), segm=10, n=7, progi=(0.62, 0.05, -0.45)):
    """Pękaty kłąb chmury albo puchu: tony = (połysk, baza, półcień, cień) w pasach od góry (progi = składowa y normalnej)."""
    j, b, m, d = tony
    return kula(S, p, r, b, skala=skala, segm=segm, n=n, bez_decymacji=True,
                tony=[{"ny": [progi[0], 1.01], "ton": j}, {"ny": [progi[2], progi[1]], "ton": m}, {"ny": [-1.01, progi[2]], "ton": d}])


def wieniec_klebkow(S, krzywa, ile, r, tony, rnd, skala=(1.0, 0.92, 1.0), segm=8, n=5, luz=0.10, faza=0.0, pomin=None, **kw):
    """Puchaty rąbek z kłębków wzdłuż krzywej: `krzywa(u)` → środek (u 0–1, zamknięta), r = liczba albo funkcja u, `luz` =
    losowa wielkość; większy i mniejszy na przemian, żeby brzeg falował jak na ikonie."""
    cz = []
    prom = r if callable(r) else (lambda u: r)
    for i in range(ile):
        u = ((i + 0.5 + faza) / ile) % 1.0
        if pomin and pomin(u):
            continue
        f = 1.0 + (luz if i % 2 else -luz) * 0.6 + rnd.uniform(-luz, luz) * 0.5
        cz.append(klebek(S, krzywa(u), prom(u) * f, tony, skala, segm, n, **kw))
    return cz


def polysk(S, c, r, skala, kier, dl, gr, ton, ile=5, segm=4):
    """Łuk połysku na kłębie (jasna kreska z ikony): c, r, skala jak w kuli, `kier` = środek łuku, dl = długość łuku (°)."""
    N = _jedn(kier)
    B = _jedn(_dod((0, 1, 0), N, -N[1]))                              # „w górę” po powierzchni
    A = _il(B, N)
    pts = []
    for i in range(ile):
        k = math.radians(dl * (i / (ile - 1.0) - 0.5))
        d = _jedn(_dod(_dod(tuple(v * math.cos(k) for v in N), A, math.sin(k)), B, -0.9 * (1.0 - math.cos(k))))
        pts.append(tuple(c[j] + d[j] * r * skala[j] * 1.004 for j in range(3)))
    gg = [gr * 0.35] + [gr] * (ile - 2) + [gr * 0.35]
    return loft(S, pts, gg, [g * 0.55 for g in gg], ton, n=2.0, segm=segm, szer=B, konce=("szpic", "szpic"), bez_decymacji=True)


def piorun(S, SN, c, nrm, gora, h, ramka="yd", ton="n", gr=0.040, obr=0.045, odb=1.0):
    """Błyskawica z ikony (dwa ścięte klocki): c = środek na powierzchni, `nrm` = na zewnątrz, `gora` = w górę, h = pół
    wysokości; w siatce S grubsza ramka `ramka`, w SN świecące wnętrze wystające ponad ramkę. SN = None — bez świecenia."""
    N = _jedn(nrm)
    B = _jedn(_dod(gora, N, -_sk(gora, N)))
    A = tuple(v * odb for v in _il(B, N))

    def warstwa(siatka, m, w, g, t, brzeg):
        def q(u, v):
            return _dod(_dod(_dod(c, A, u * h), B, v * h), N, w)
        e = m / h
        kw = dict(n=8.0, segm=8, szer=A, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"n": list(B) + [0.5], "ton": brzeg}])
        return [loft(siatka, [q(0.16, 1.0 + e), q(-0.14, -0.06 - e)], [0.27 * h + m, 0.29 * h + m], g, t, **kw),
                loft(siatka, [q(0.14, 0.22 + e), q(-0.10, -0.52), q(-0.27, -1.0 - 2.0 * e)],
                     [0.31 * h + m, 0.165 * h + m, 0.012 + m * 0.35], g, t, **kw)]
    cz = warstwa(S, obr, gr * 0.5, gr, ramka, ramka)
    return cz + (warstwa(SN, 0.0, gr * 1.15, gr * 0.75, ton, ton) if SN else [])


def korona(S, c, r, wys, dolina, tony, fi=20.0, gr=0.045, start=270.0, snieg_=None, segm_luku=8, polysk_=(0,)):
    """Złota korona rozchylona ku górze: c = środek na wysokości, na której promień = r, `wys` = wysokości szpiców nad c
    (pierwszy na kącie `start`, 270 = przód), `dolina` = wysokość wcięć; to samo sięga pod c (dół chowa się w chmurze).
    tony = (baza, połysk, cień, wnętrze); `snieg_` = (biały, cień) — śnieżne czapy z ząbkami. Zwraca (części, szczyty)."""
    ton, j, d, wn = tony
    m = len(wys)
    pol = 180.0 / m
    sf, cf = math.sin(math.radians(fi)), math.cos(math.radians(fi))
    cz, szczyty = [], []
    for i, h in enumerate(wys):
        k0 = start + 360.0 * i / m
        o = (math.cos(math.radians(k0)), 0.0, -math.sin(math.radians(k0)))
        os_ = _dod((0, cf, 0), o, sf)
        pts, aa = [], []
        for e in range(segm_luku + 1):
            t = 2.0 * e / segm_luku - 1.0
            k = math.radians(k0 + pol * t)
            pts.append((c[0] + math.cos(k) * r, c[1], c[2] - math.sin(k) * r))
            aa.append((h + (dolina - h) * abs(t)) / cf)
        kr = 1.0 / segm_luku
        tt = [{"t": [-0.01, kr], "ton": d}, {"t": [1.0 - kr, 1.01], "ton": d}]
        if i in polysk_:
            tt.append({"t": [2 * kr, 3 * kr], "ton": j})
        cz.append(loft(S, pts, aa, gr, ton, n=5.0, segm=8, szer=os_, konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=tt + [{"kat": [0, 44], "ton": j}, {"n": [-o[0], 0.0, -o[2], 0.55], "ton": wn}]))
        T = _dod((c[0] + o[0] * r, c[1], c[2] + o[2] * r), os_, h / cf)
        szczyty.append(T)
        if snieg_:
            w, wd = snieg_
            A = (-math.sin(math.radians(k0)), 0.0, -math.cos(math.radians(k0)))
            sk = r * math.sin(math.radians(pol)) / ((h - dolina) / cf)            # pochylenie krawędzi szpicu
            H = 0.46 * (h - dolina) / cf
            bn = gr + 0.052                                           # czapa cofnięta do środka: wnętrze korony jest wklęsłe
            tw = [{"n": list(A) + [0.6], "ton": wd}]
            cz.append(loft(S, [_dod(_dod(T, os_, -H), o, -0.022), _dod(_dod(T, os_, -H * 0.45), o, -0.016), _dod(T, os_, 0.035)],
                           [sk * H + 0.014, sk * H * 0.45 + 0.016, 0.010], [bn, bn, 0.012], w, n=6.0, segm=8, szer=A,
                           konce=("szpic", "szpic"), bez_decymacji=True, tony=tw))
            W = sk * H + 0.014
            for u, dl in ((-0.60, 0.60), (-0.02, 0.95), (0.60, 0.75)):          # ząbki śniegu różnej długości (po łuku korony)
                q = _dod(_dod(_dod(T, os_, -H + 0.015), A, W * u), o, -(W * u) ** 2 / (2.0 * r) - 0.022)
                cz.append(loft(S, [q, _dod(q, os_, -0.03), _dod(q, os_, -0.03 - H * 0.55 * dl)], [W * 0.33, W * 0.32, 0.008],
                               [bn * 0.97, bn, gr + 0.028], w, n=6.0, segm=8, szer=A, konce=("szpic", "szpic"), bez_decymacji=True, tony=tw))
    return cz, szczyty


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
    # Karol 22.12 (zadanie: drobne poprawki Gór): całość 92% i 0,4 dalej za plecami — młot wchodził w szczyty do 0,24, tarcza do 0,26
    #     w klipach walki (bron_w_zbroi.py), teraz najwyżej 0,06 i 0,12
    SZ_, KS = "Szczyty", 0.92

    def u(x, y, z):
        return (zn * (1.24 + (x - 1.30) * KS), 1.85 + (y - 1.85) * KS, -0.95 + (z + 0.55) * KS)

    def r(*w):
        return [v * KS for v in w]
    for zn in (1, -1):
        cz.append(loft(SZ_, [u(1.43, y, -0.50) for y in (1.72, 1.80, 1.94, 1.995)],
                  r(0.46, 0.60, 0.61, 0.54), r(0.26, 0.345, 0.355, 0.30), "k", n=3.4, segm=10, konce=("szpic", "szpic"),
                  bez_decymacji=True, tony=[{"kat": [36, 108], "ton": "kj"}, {"ny": [0.5, 1.0], "ton": "t"},
                                            {"ny": [-1.0, -0.5], "ton": "kd"}]))
        # skalny wspornik od pleców pod półkę (obok peleryny) — bez niego szczyty wyglądały, jakby wisiały w powietrzu
        cz.append(loft(SZ_, [(x * zn, y, z) for x, y, z in ((0.70, 1.42, -0.52), (0.92, 1.53, -0.66), (1.10, 1.66, -0.80), (1.20, 1.80, -0.90))],
                       [0.10, 0.19, 0.27, 0.27], [0.10, 0.14, 0.19, 0.19], "k", n=2.6, segm=8, szer=(1, 0, 0), konce=("szpic", "kopula"),
                       bez_decymacji=True, tony=[{"ny": [-1.0, -0.6], "ton": "kd"}, {"n": [0.8 * zn, 0.1, 0.5, 0.7], "ton": "kj"}]))
        cz += szczyt(SZ_, [u(1.44, 1.95, -0.47), u(1.48, 2.22, -0.50), u(1.55, 2.54, -0.54),
                          u(1.63, 2.86, -0.58), u(1.70, 3.14, -0.60)],
                    r(0.45, 0.38, 0.27, 0.17, 0.035), ["t", "tj", "a", "s", "td", "aj", "a"], snieg_od=0.54, splaszcz=0.86,
                    czubek="szpic", segm_sniegu=8, segm_zacieku=5,
                    zacieki=[(k if zn > 0 else 180 - k, d * KS, r_ * KS)
                             for k, d, r_ in ((60, 0.20, 0.075), (118, 0.13, 0.065), (200, 0.20, 0.075), (290, 0.22, 0.08))])
        cz += szczyt(SZ_, [u(1.83, 1.95, -0.42), u(1.89, 2.21, -0.43), u(1.96, 2.50, -0.44)], r(0.235, 0.16, 0.025),
                    ["s", "aj", "t", "a", "td", "tj"], snieg_od=0.56, segm=6, gr=0.026, segm_sniegu=6, czubek="szpic",
                    segm_zacieku=5, zacieki=((80, 0.18, 0.05),))
        cz += swierk(SZ_, u(1.60, 1.97, -0.20), 0.36 * KS, 0.125 * KS, pien=None)
        cz += swierk(SZ_, u(1.95, 1.97, -0.62), 0.42 * KS, 0.145 * KS, pien=None)
        cz.append(mech(SZ_, [u(1.24, 1.985, -0.21) + (0.17 * KS, 0.055 * KS, 0.085 * KS), u(1.52, 1.985, -0.18) + (0.17 * KS, 0.055 * KS, 0.08 * KS),
                            u(1.84, 1.985, -0.22) + (0.14 * KS, 0.055 * KS, 0.10 * KS), u(1.34, 1.88, -0.145) + (0.055 * KS, 0.10 * KS, 0.045 * KS),
                            u(1.72, 1.86, -0.15) + (0.06 * KS, 0.12 * KS, 0.045 * KS)], rozdz=0.085))
        cz.append(mech(SZ_, [u(1.30, 1.985, -0.80) + (0.16 * KS, 0.055 * KS, 0.08 * KS), u(1.64, 1.985, -0.82) + (0.18 * KS, 0.055 * KS, 0.08 * KS),
                            u(1.50, 1.88, -0.855) + (0.06 * KS, 0.11 * KS, 0.045 * KS)], rozdz=0.085))
    return P_.rzecz("klata", "Kirys z Kamiennego Muru", "Stone Shepherd Plate", _pole(1),
                    {S: _s("UpperTorso", 4500), SN_: _s("UpperTorso", 420, BLEKIT),
                     **PM.siatki(budzet=(700, 800), stoi=(1.0, 1.8), bieg=(3.0, 5.0), odchyl=(5.0, 8.0)),
                     SN: _s("LeftUpperArm", 210, para="y180"), SZ_: _s("UpperTorso", 1500)}, cz,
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


# =========================================================================== ŁOWCA YETI (Zwiadowca, Góry, Lv 50)
# Wielki kaptur z futra yeti (kryza kosmyków dookoła twarzy, ciemne rogi ze śnieżnymi czubkami, pięć płyt śniegu na
# czole, sople pod brodą); kurtka z grafitowej skóry wiązana czerwonym sznurem, na barkach dachówki ze śniegu ze
# świecącymi pęknięciami, futrzany rąbek z soplami; futrzane łapy i buty z pazurami; pas z wielkim lodowym
# kryształem i spiralą. Broń: Łuk Lawiny (bronie_gladkie_gory_luki.py). Świeci błękit 35E6F2.
PY = {"f": "ECE9FA", "fj": "FFFFFF", "fd": "CBC5EC", "fc": "A8A0DA",                    # futro
      "s": "565C75", "sj": "787F9A", "sd": "3E425A",                                # grafitowa skóra
      "h": "3B3A54", "hj": "77779A", "hd": "262439",                                # rogi, pazury, podeszwy
      "w": "FBFDFF", "wd": "C3D8F0", "ws": "E3EDFA",                                # śnieg na rogach
      "p": "DCEDFB", "pj": "FBFEFF", "pd": "A6C1E8", "pc": "8397CE",                # płyty śniegu
      "i": "8FD6F5", "ij": "DDF7FF", "id": "54A6DC", "ic": "3A7FBF", "it": "A6EDF6",   # lód
      "r": "CC3B3B", "rj": "EE6D5C", "rd": "8A2232",                                # czerwony sznur
      "o": "63C4CF", "oj": "A9ECF0", "c": "3A3454", "u": "A79FD6", "n": "35E6F2"}
Y_ = Zestaw("gory_legenda_yeti", "Łowca Yeti", "zwiadowca", _arkusz("gory_legenda_yeti"), PY, "35E6F2", "E9FBFF", uszy="f")
FUTRO = (("f", "fj", "fd"), ("fj", "fj", "fd"), ("f", "f", "fc"), ("fj", "fj", "fd"))
SNIEG_ = ("p", "pj", "pd", "pc")
SPE = "Swiec_Pekniecia"

KAPTUR_YETI = dict(   # kula futra: grzywę po bokach robi kryza, za nią kaptur jest węższy (łapa w skoku mija głowę)
    Y=[1.74, 1.88, 2.12, 2.45, 2.80, 3.05, 3.22, 3.38, 3.50, 3.60, 3.68, 3.74, 3.79, 3.82],
    A=[0.90, 0.94, 0.98, 1.06, 1.15, 1.17, 1.14, 1.07, 0.97, 0.84, 0.68, 0.49, 0.29, 0.14],
    B=[0.78, 0.84, 0.89, 0.905, 0.905, 0.94, 0.96, 0.95, 0.88, 0.77, 0.62, 0.45, 0.27, 0.12],
    C=[-0.20] * 14, N=[3.4, 3.4, 3.3, 3.2, 3.2, 3.3, 3.4, 3.4, 3.0, 2.7, 2.5, 2.3, 2.2, 2.1], ile=11, gora=0.35)


def _kryza(u):
    """Krzywa wokół twarzy (u = 0 na środku pod brodą, dalej lewym bokiem kota do góry): punkt, na zewnątrz, normalna."""
    k = 2.0 * math.pi * u - math.pi / 2.0
    c, s_ = math.cos(k), math.sin(k)
    x, y = 1.05 * math.copysign(abs(c) ** 0.77, c), math.copysign(abs(s_) ** 0.77, s_)
    p = (x, 2.53 + (0.84 if y > 0 else 0.83) * y, 0.565 + 0.25 * abs(s_) ** 1.6)
    return p, _jedn((c, s_, 0.0))


def yeti_helm():
    """Kaptur z futra: rzędy grubych kosmyków jak dachówki, kryza wokół twarzy, rogi, płyty śniegu, sople."""
    S = "Helm"
    rnd = random.Random(21)
    O = Oslona(**KAPTUR_YETI)
    cz = [O.bryla(S, "f", [{"kat": [238, 302], "y": [1.7, 3.1], "ton": "u"}, {"ny": [-1.0, -0.6], "ton": "fc"}], segm=18,
                  konce=("szpic", "szpic"))]
    cz.append(loft(S, [(0, 3.02, 0.0), (0, 3.41, 0.0), (0, 3.44, 0.0)], [0.93, 0.93, 0.88], [0.83, 0.83, 0.78], "f", n=9.0,
                   segm=14, konce=("szpic", "szpic"), bez_decymacji=True))
    # futro z tyłu i z boków: od dołu do góry, kosmyki w mijankę, każdy rząd zachodzi na niższy
    for i, (yg, yd, ile, odg) in enumerate(((2.16, 1.46, 9, 0.13), (2.56, 1.82, 10, 0.14), (2.96, 2.22, 10, 0.13),
                                            (3.32, 2.62, 10, 0.12), (3.60, 3.00, 9, 0.12))):
        cz += rzad_futra(S, O, yg, yd, ile, FUTRO, rnd, kat0=-22.0, kat1=202.0, gr=0.095, odg=odg, szer=1.40,
                         faza=0.5 * (i % 2) - 0.25, segm=6 if i in (0, 4) else 4)
    # wierzch: kosmyki zaczesane do tyłu, nad płytami nastroszona czupryna
    for x, y, z, kx, ky, kz, dl, sz in ((0.30, 3.74, -0.10, 0.45, -0.10, -1.0, 0.62, 0.20), (-0.30, 3.74, -0.10, -0.45, -0.10, -1.0, 0.62, 0.20),
                                        (0.0, 3.80, 0.02, 0.06, -0.05, -1.0, 0.66, 0.22), (0.34, 3.70, 0.24, 0.75, 0.55, -0.45, 0.36, 0.17),
                                        (-0.34, 3.70, 0.24, -0.75, 0.55, -0.45, 0.36, 0.17), (0.13, 3.72, 0.30, 0.55, 0.85, -0.35, 0.42, 0.19),
                                        (-0.12, 3.72, 0.30, -0.10, 0.90, -0.45, 0.42, 0.20)):
        cz.append(kosmyk(S, (x, y, z), (kx, ky, kz), (0, 0.6, 1) if ky > 0.5 else (0, 1, 0), dl, sz, 0.09, FUTRO[1], odg=0.10,
                         skret=rnd.uniform(-0.2, 0.2)))
    # kryza: wałek dookoła twarzy (pod brodą przed szyją), na nim wieniec długich kosmyków na zewnątrz i krótszych na wierzchu
    pts = [_kryza(i / 20.0)[0] for i in range(21)]
    cz.append(loft(S, pts, 0.13, 0.15, "f", n=2.0, segm=6, szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"n": [0, 0, -1, 0.3], "ton": "fd"}]))

    def na_zewnatrz(u):
        p, r = _kryza(u)
        return _dod(_dod(p, r, 0.0), (0, 0, 1), 0.045), _dod(r, (0, -0.55 * (1.0 - max(0.0, r[1])), -0.42)), _dod((0, 0, 1), r, 0.5)

    def na_wierzchu(u):
        p, r = _kryza(u)
        return _dod(_dod(p, r, -0.145), (0, 0, 1), 0.065), _dod(r, (0, -0.55 * (1.0 - max(0.0, r[1])), -0.04)), _dod((0, 0, 1), r, 0.1)
    dol = lambda u: u < 0.10 or u > 0.90                                                           # noqa: E731
    cz += wieniec_futra(S, na_zewnatrz, 21, FUTRO, rnd, lambda u: 0.34 if dol(u) else 0.42 + 0.14 * min(1.0, abs(abs(u - 0.5) - 0.4) / 0.15), 0.200,
                        0.095, odg=0.06)
    gora = lambda u: 0.36 < u < 0.64                                                                # noqa: E731
    cz += wieniec_futra(S, na_wierzchu, 24, (FUTRO[1], FUTRO[0]), rnd, 0.36, 0.135, 0.065, odg=0.06, faza=0.5, pomin=gora, segm=4)
    # pięć płyt ubitego śniegu na czole, środkowa największa na wierzchu
    for x, y, z, a, b, ob, nx, ny in ((0.50, 3.56, 0.82, 0.33, 0.185, 10, 0.25, 0.65), (0.67, 3.20, 0.94, 0.32, 0.185, -16, 0.40, 0.22)):
        for zn in (1, -1):
            cz.append(plyta(S, (x * zn, y, z), (nx * zn, ny, 0.9), (0, 1, 0), a, b, 0.15, SNIEG_, segm=7, obrot=ob * zn, n=2.4)[0])
    cz.append(plyta(S, (0.0, 3.31, 0.97), (0.0, 0.32, 0.95), (0, 1, 0), 0.43, 0.245, 0.17, SNIEG_, segm=8, n=2.5, obrot=2)[0])
    # rogi: grube, ciemne, wygięte w górę; śnieżna czapa na czubku z ząbkowanym brzegiem
    for zn in (1, -1):
        os_ = [(0.98, 2.98, 0.20), (1.34, 2.95, 0.24), (1.62, 3.08, 0.26), (1.755, 3.36, 0.26), (1.75, 3.66, 0.24), (1.66, 3.98, 0.20)]
        rr = [0.215, 0.215, 0.185, 0.145, 0.09, 0.012]
        os_ = [(x * zn, y, z) for x, y, z in os_]
        cz.append(szpon(S, os_, rr, segm=9, szer=(0, 0, 1), ile=8))
        cz.append(loft(S, [(1.735 * zn, 3.29, 0.26), (1.76 * zn, 3.40, 0.26), (1.765 * zn, 3.62, 0.245), (1.72 * zn, 3.82, 0.225),
                           (1.655 * zn, 4.02, 0.20)], [0.125, 0.165, 0.118, 0.070, 0.012], [0.125, 0.165, 0.118, 0.070, 0.012], "w",
                       n=2.0, segm=8, szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"kat": [200, 340], "ton": "ws"}, {"t": [-0.01, 0.05], "ton": "wd"}]))
        for kz, dl in ((80, 0.17), (10, 0.12), (150, 0.13), (-70, 0.13)):
            k = math.radians(kz)
            q = ((1.752 + 0.125 * math.cos(k)) * zn, 3.40, 0.26 + 0.125 * math.sin(k))
            cz.append(loft(S, [_dod(q, (0, 0.08, 0)), q, _dod(q, (-0.035 * zn, -dl, 0))], [0.05, 0.062, 0.015], [0.03, 0.038, 0.012],
                           "w", n=2.0, segm=5, szer=(-math.sin(k) * zn, 0, math.cos(k)), konce=("szpic", "szpic"), bez_decymacji=True,
                           tony=[{"t": [0.3, 1.01], "ton": "ws"}]))
    # sople pod brodą, środkowy największy
    for x, dl, r in ((0.0, 0.40, 0.115), (0.23, 0.29, 0.080), (-0.24, 0.33, 0.085), (0.47, 0.32, 0.080), (-0.47, 0.25, 0.070)):
        cz.append(sopel(S, (x, 1.57 + abs(x) * 0.16, 0.95 - abs(x) * 0.08), dl, r, pochyl=(0.0, 0.0)))
    return Y_.rzecz("helm", "Kaptur z Futra Yeti z Rogami", "Rimebeard Horned Hood", _pole(0), {S: _s("Head", 6000)}, cz,
                    {"Efekt_Iskry": (0.0, 3.9, 0.2)}, {}, "aura", uszy={"kolor": PY["fj"], "srodek": PY["u"]},
                    okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


# --------------------------------------------------------------------------- klata
KURTKA = dict(Y=[0.86, 0.99, 1.20, 1.45, 1.70, 1.88], A=[0.85, 0.82, 0.825, 0.845, 0.845, 0.72],
              B=[0.735, 0.70, 0.71, 0.735, 0.72, 0.60], C=[0.0] * 6, N=[5.2, 5.2, 4.6, 3.8, 3.6, 3.6], ile=6)
POLA = dict(Y=[0.48, 0.56, 0.66, 0.78, 0.90], A=[0.89, 0.860, 0.820, 0.805, 0.805], B=[0.83, 0.81, 0.765, 0.728, 0.690],
            C=[-0.028] * 5, N=[4.6, 4.8, 5.4, 6.0, 6.0], ile=5)


def yeti_klata():
    """Kurtka z grafitowej skóry z futrzaną listwą i sznurowaniem na krzyż, płaszcz barkowy z płyt śniegu ze świecącymi
    pęknięciami, krótkie rękawy z futrem, poły z futrzanym rąbkiem i soplami."""
    S, SD, SN = "Klata", "Poly", "Naramiennik"
    rnd = random.Random(33)
    O = Oslona(**KURTKA)
    cz = [O.bryla(S, "s", [{"ny": [0.45, 1.0], "ton": "sj"}, {"ny": [-1.0, -0.4], "ton": "sd"}], segm=18, konce=("szpic", "szpic"))]
    # brzegi kurtki: grube klapy po obu stronach futrzanej listwy, lekko rozchylone u dołu
    for zn in (1, -1):
        ys = (0.89, 1.10, 1.32, 1.52, 1.68)
        xs = (0.235, 0.215, 0.205, 0.225, 0.285)
        cz.append(loft(S, [_przod(O, x * zn, y, 0.012) for x, y in zip(xs, ys)], [0.080, 0.085, 0.085, 0.085, 0.07], 0.042, "s",
                       n=3.0, segm=8, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"kat": [0, 45] if zn < 0 else [135, 180], "ton": "sj"}, {"kat": [135, 180] if zn < 0 else [0, 45], "ton": "sd"}]))
    for i, y in enumerate((1.64, 1.49, 1.34, 1.19, 1.05)):          # futro w rozcięciu: kosmyki parami, jeden przy drugim
        for zn in (1, -1):
            cz.append(kosmyk(S, _przod(O, 0.045 * zn, y, 0.0), (0.22 * zn, -1.0, 0.02), (0, 0, 1), 0.25, 0.085, 0.050,
                             FUTRO[(i + (zn > 0)) % 4], odg=0.10))
    # sznurowanie: dwa krzyże z oczkami
    for yk in (1.40, 1.135):
        for zn in (1, -1):
            for dy in (0.085, -0.085):
                q = _przod(O, 0.215 * zn, yk + dy, 0.045)
                nr = _jedn(_rozn(_przod(O, 0.215 * zn, yk + dy, 0.1), q))
                cz.append(loft(S, [q, _dod(q, nr, 0.022), _dod(q, nr, 0.016)], [0.052, 0.050, 0.026], [0.052, 0.050, 0.026], "o",
                               n=2.0, segm=8, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                               tony=[{"t": [0.5, 0.95], "ton": "oj"}, {"t": [0.97, 1.01], "ton": "c"}]))
            pts = []
            for i in range(8):
                u = i / 7.0
                w = 0.075 + (0.050 if zn > 0 else 0.018) * math.sin(math.pi * u)
                pts.append(_przod(O, 0.215 * zn * (1 - 2 * u), yk + 0.085 - 0.17 * u, w))
            cz.append(sznur(S, pts, 0.036, segm=5, szer=(0, 0, 1)))
    # wszyte kieszenie i zadrapania skóry, szew na plecach
    for zn in (1, -1):
        cz.append(loft(S, [_przod(O, x * zn, y, 0.012) for x, y in ((0.42, 1.055), (0.52, 1.12), (0.62, 1.175))], [0.030, 0.034, 0.030],
                       0.026, "sj", n=3.0, segm=6, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"kat": [180, 360], "ton": "sd"}]))
        cz.append(loft(S, [_przod(O, x * zn, y, 0.006) for x, y in ((0.60, 1.02), (0.56, 0.96), (0.61, 0.925))], [0.014, 0.012, 0.003],
                       0.010, "sd", n=2.0, segm=4, konce=("szpic", "szpic"), bez_decymacji=True))
    cz.append(loft(S, [_przod(O, 0.0, y, 0.004, tyl=True) for y in (0.90, 1.2, 1.5, 1.8)], 0.024, 0.022, "sd", n=2.0, segm=5,
                   konce=("szpic", "szpic"), bez_decymacji=True))
    # futrzany kołnierz (widać go też z innym hełmem) z klapami schodzącymi do sznurowania
    cz += rzad_futra(S, Oslona(Y=[1.40, 1.60, 1.78, 1.92, 1.99], A=[0.90, 0.88, 0.84, 0.72, 0.56], B=[0.78, 0.76, 0.72, 0.60, 0.46],
                               C=[0.0] * 5, N=[3.2, 3.2, 3.0, 2.8, 2.6], ile=5), 1.95, 1.56, 15, FUTRO, rnd, gr=0.075, odg=0.09, szer=1.4)
    for zn in (1, -1):
        for x, y, dl in ((0.36, 1.72, 0.27), (0.27, 1.60, 0.24)):
            cz.append(kosmyk(S, _przod(O, x * zn, y, 0.02), (-0.30 * zn, -1.0, 0.05), (0, 0, 1), dl, 0.12, 0.065, FUTRO[1], odg=0.08))
    # --- poły kurtki pod pasem: skóra, futrzany rąbek dookoła, sople
    P = Oslona(**POLA)
    cz.append(P.bryla(SD, "s", [{"ny": [-1.0, -0.4], "ton": "sd"}, {"kat": [264, 276], "ton": "f"}], segm=24, konce=("szpic", "szpic")))
    cz += rzad_futra(SD, P, 0.68, 0.40, 26, FUTRO, rnd, gr=0.060, odg=0.05, szer=1.45)
    for kat, dl, r in ((236, 0.17, 0.060), (250, 0.25, 0.075), (262, 0.16, 0.055), (283, 0.26, 0.080), (298, 0.17, 0.060),
                       (322, 0.21, 0.065), (218, 0.21, 0.065), (170, 0.20, 0.060), (128, 0.20, 0.065), (104, 0.25, 0.075), (12, 0.20, 0.060)):
        cz.append(sopel(SD, P.punkt(kat, 0.50, 0.0), dl + 0.03, r))
    # --- bark: rękaw ze skóry i futrzany mankiet, na nich trzy rzędy płyt śniegu (idą za ręką; prawy = obrót o 180°)
    XR = 0.86
    R = OslonaX(XR, Y=[1.36, 1.46, 1.66, 1.82, 1.92], A=[0.345, 0.35, 0.36, 0.35, 0.28], B=[0.345, 0.35, 0.36, 0.35, 0.28], C=[0.0] * 5,
                N=[2.6] * 5, ile=5)
    cz.append(R.bryla(SN, "s", [{"ny": [-1.0, -0.4], "ton": "sd"}], segm=12, konce=("szpic", "szpic")))
    cz += rzad_futra(SN, R, 1.50, 1.20, 11, FUTRO, rnd, gr=0.065, odg=0.06, szer=1.45)
    SR, (rx, ry, rz) = (0.93, 1.57, 0.0), (0.62, 0.44, 0.54)

    def na_barku(te, fi):
        t, f = math.radians(te), math.radians(fi)
        d = (math.cos(t) * math.cos(f), math.sin(t), math.cos(t) * math.sin(f))
        return (SR[0] + rx * d[0], SR[1] + ry * d[1], SR[2] + rz * d[2]), _jedn((d[0] / rx, d[1] / ry, d[2] / rz))
    # (pas; kąty; pół szerokości, pół wysokości; odsunięcie) — dolny rząd pod wyższym
    pek = {(1, 0): (((-0.55, 0.62), (-0.18, 0.20), (0.12, 0.05), (0.42, -0.45)), ((-0.18, 0.20), (-0.30, -0.25), (-0.62, -0.48)),
                    ((0.12, 0.05), (0.55, 0.42))),
           (0, 1): (((-0.60, 0.25), (-0.10, 0.02), (0.18, -0.55)), ((-0.10, 0.02), (0.40, 0.42))),
           (2, 0): (((-0.45, -0.60), (0.0, -0.05), (0.50, 0.35)),)}
    for r, (te, katy, a, b, wys) in enumerate(((0, (-92, -46, 0, 46, 92), 0.26, 0.215, 0.00), (30, (-72, -24, 24, 72), 0.26, 0.22, 0.045),
                                               (60, (-62, 0, 62), 0.25, 0.20, 0.075))):
        for i, fi in enumerate(katy):
            c, n = na_barku(te + rnd.uniform(-3, 3), fi)
            nn = _jedn(_dod(n, (0, 1, 0), 0.22 if r < 2 else 0.10))
            gora = (0, 1, 0) if r < 2 else (-n[0] * 0.6 - 0.4, 0.6, -n[2] * 0.6)
            q, na = plyta(SN, _dod(c, n, wys), nn, gora, a * rnd.uniform(0.94, 1.06), b, 0.095, SNIEG_, segm=6,
                          obrot=rnd.uniform(-12, 12))
            cz.append(q)
            for kl, sc in pek.items():                                # pęknięcia symetrycznie z przodu i z tyłu (para y180)
                if kl[0] == r and i in (kl[1], len(katy) - 1 - kl[1]):
                    cz += [pekniecie(SPE, na, [(u * 0.85, v * 0.85) for u, v in x], sz=0.030) for x in sc]
    return Y_.rzecz("klata", "Kurtka z Płyt Śniegu", "Rimebeard Snowplate Jacket", _pole(1),
                    {S: _s("UpperTorso", 3400), SD: _s("LowerTorso", 2000), SN: _s("LeftUpperArm", 1600, para="y180"),
                     SPE: _s("LeftUpperArm", 500, BLEKIT, "y180")}, cz,
                    {"Efekt_Iskry": (0.0, 1.5, 0.95)}, {SPE: {"neon": BLEKIT, "puls": 0.7}}, "puls,aura",
                    zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA,
                    przechodzi=["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"])


# --------------------------------------------------------------------------- rękawice
def yeti_rekawice():
    """Futrzane łapy yeti: grube kosmyki, trzy palce z ciemnymi pazurami, czerwony sznur owinięty dwa razy, sople
    zwisające na dłoń, nastroszony futrzany mankiet."""
    S = "Rekawica"
    rnd = random.Random(8)
    O = OslonaX(RX, Y=[0.56, 0.63, 0.76, 0.90, 1.03, 1.15, 1.22], A=[0.23, 0.31, 0.335, 0.315, 0.280, 0.295, 0.28],
                B=[0.22, 0.30, 0.340, 0.335, 0.295, 0.305, 0.28], C=[0.0] * 7, N=[2.4] * 7, ile=7)
    cz = [O.bryla(S, "f", [{"ny": [-1.0, -0.45], "ton": "fd"}, {"ny": [0.6, 1.0], "ton": "fc"}], segm=14, konce=("szpic", "szpic"))]
    cz += rzad_futra(S, O, 0.94, 0.56, 9, FUTRO, rnd, gr=0.060, odg=0.05, szer=1.40, segm=4, pomin=lambda k: 235 < k < 305)
    cz += rzad_futra(S, O, 1.07, 0.74, 9, FUTRO, rnd, gr=0.060, odg=0.05, szer=1.42, faza=0.5, segm=4)
    for dx, y, z, r in ((-0.205, 0.655, 0.225, 0.135), (0.0, 0.630, 0.275, 0.150), (0.205, 0.655, 0.225, 0.135)):
        cz.append(kula(S, (RX + dx, y, z), r, "fj", skala=(0.98, 1.12, 1.0), segm=8, n=5, bez_decymacji=True,
                       tony=[{"ny": [-1.0, -0.35], "ton": "fd"}]))
        cz.append(szpon(S, [(RX + dx, y - 0.02, z + r * 0.55), (RX + dx * 1.05, y - 0.065, z + r * 1.15), (RX + dx * 1.1, y - 0.20, z + r * 1.55)],
                        [0.082, 0.072, 0.008], segm=6, szer=(1, 0, 0), ile=4))
    for zn in (1, -1):                                               # kciuk: mały pazur z boku (ta sama siatka na obu łapach)
        cz.append(szpon(S, [(RX + 0.30 * zn, 0.80, 0.12), (RX + 0.385 * zn, 0.755, 0.16), (RX + 0.42 * zn, 0.64, 0.21)], [0.075, 0.062, 0.008],
                        segm=6, szer=(0, 0, 1), ile=4))
    for y, f in ((1.045, 0.0), (1.112, 0.5)):                        # sznur dwa razy wokół nadgarstka
        pts = [O.punkt(90 + 360.0 * (i + f) / 18.0, y + 0.010 * math.sin(i * 0.7), 0.030) for i in range(19)]
        cz.append(sznur(S, pts, 0.043, segm=5))
    for dx, dl, r in ((-0.145, 0.34, 0.078), (0.015, 0.25, 0.062), (0.145, 0.18, 0.050)):
        p = O.punkt(270 + dx * 160, 1.03, 0.085)
        cz.append(sopel(S, p, dl, r, pochyl=(0.0, 0.035)))
    cz += rzad_futra(S, O, 1.13, 1.36, 10, FUTRO, rnd, gr=0.070, odg=0.09, szer=1.75, luz=0.8)
    return Y_.rzecz("rekawice", "Łapy Yeti z Pazurami", "Rimebeard Paws", _pole(2), {S: _s("LeftHand", 2400, para="x")}, cz,
                    {"Efekt_Iskry": (RX, 0.86, 0.5)}, {}, "aura", zakrywa=SZ.DLONIE_ZAKRYWA)


# --------------------------------------------------------------------------- pas
def yeti_pas():
    """Pas z grafitowej skóry podszyty futrem (kosmyki nad i pod pasem), dwie pętle czerwonego sznura, wielki szlifowany
    kryształ lodu ze świecącą spiralą."""
    S, SK = "Pas", SN_
    rnd = random.Random(13)
    Y0, YS, Y1 = 0.665, 0.77, 0.875
    CZ = SZ.Pas.CZ
    cz = [loft(S, [(0, y, CZ) for y in (Y0, Y0 + 0.025, Y0 + 0.055, Y1 - 0.055, Y1 - 0.025, Y1)], [0.82, 0.862, 0.850, 0.850, 0.862, 0.82],
               [0.71, 0.752, 0.740, 0.740, 0.752, 0.71], "s", n=6.0, segm=28, konce=("szpic", "szpic"), bez_decymacji=True,
               tony=[{"y": [Y0 + 0.02, Y0 + 0.052], "ton": "sj"}, {"y": [Y1 - 0.052, Y1 - 0.02], "ton": "sj"},
                     {"ny": [-1.0, -0.3], "ton": "sd"}])]
    O = Oslona([0.52, 0.66, 0.77, 0.88, 1.02], [0.87, 0.845, 0.84, 0.845, 0.87], [0.76, 0.735, 0.73, 0.735, 0.76], [CZ] * 5, [6.0] * 5, ile=5)
    kr = {"gr": 0.045, "szer": 1.6, "luz": 1.2, "segm": 4}
    przod = lambda k: 262 < k < 278                                  # noqa: E731 — za kryształem futra nie widać
    cz += rzad_futra(S, O, 0.835, 1.000, 26, FUTRO, rnd, odg=0.05, pomin=przod, **kr)
    cz += rzad_futra(S, O, 0.70, 0.545, 26, FUTRO, rnd, odg=0.04, pomin=przod, faza=0.5, **kr)
    B = Oslona([0.6, 0.77, 0.95], [0.85] * 3, [0.74] * 3, [CZ] * 3, [6.0] * 3, ile=3)
    ob = Obwod(B, YS)
    for x in (-0.47, 0.47):                                          # pętle sznura przez pas
        s = ob.L / 2 + x
        pts = [ob.punkt(s, w, y) for w, y in ((-0.02, Y1 + 0.045), (0.035, Y1 + 0.042), (0.070, Y1 + 0.005), (0.075, Y1 - 0.05), (0.072, YS + 0.025),
                                              (0.072, YS - 0.025), (0.075, Y0 + 0.05), (0.070, Y0 - 0.005), (0.035, Y0 - 0.042), (-0.02, Y0 - 0.045))]
        cz.append(sznur(S, pts, 0.050, segm=6, szer=(1, 0, 0)))
    # kryształ: sześciokąt czubkiem do góry — gruby pas boczny, sześć jasnych i ciemnych faset, stolik
    z0 = CZ + 0.74
    cz.append(loft(S, [(0, YS, z0 + z) for z in (0.0, 0.07, 0.13, 0.215)], [0.325, 0.355, 0.350, 0.215], [0.255, 0.282, 0.278, 0.165], "i",
                   n=2.0, segm=6, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"kat": [0, 60], "ton": "i"}, {"kat": [60, 120], "ton": "id"}, {"kat": [120, 180], "ton": "ic"},
                         {"kat": [180, 240], "ton": "id"}, {"kat": [240, 300], "ton": "i"}, {"kat": [300, 360], "ton": "ij"},
                         {"t": [-0.01, 0.55], "kat": [0, 180], "ton": "ic"}, {"t": [-0.01, 0.55], "kat": [180, 360], "ton": "id"},
                         {"t": [0.95, 1.01], "ton": "it"}]))
    for zn, y0, y1 in ((-1, 0.10, 0.27), (1, -0.24, -0.12)):          # smugi połysku na fasetach
        cz.append(loft(S, [(0.115 * zn, YS + y0, z0 + 0.195), (0.185 * zn, YS + y1 * 0.72, z0 + 0.168)], [0.018, 0.010], 0.014, "w", n=2.0, segm=4,
                       konce=("szpic", "szpic"), bez_decymacji=True))
    cz.append(spirala(SK, lambda dx, dy: (dx, YS + dy, z0 + 0.222), 0.012, 0.128, 1.65, 0.026, ile=18, segm=5, zn=-1.0))
    return Y_.rzecz("pas", "Pas z Kryształem Lodu", "Rimebeard Ice Crystal Belt", _pole(3),
                    {S: _s("LowerTorso", 2500), SK: _s("LowerTorso", 260, BLEKIT)}, cz,
                    {"Efekt_Iskry": (0.0, YS, z0 + 0.35)}, {SK: {"neon": BLEKIT, "puls": 0.8}}, "puls,aura", glowna=S,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


# --------------------------------------------------------------------------- buty
def yeti_buty():
    """Buty-łapy: futrzana cholewa z dwiema płytami śniegu, czerwony sznur z węzłem przy kostce, stopa z trzema palcami
    i pazurami na ciemnej podeszwie."""
    SG, SS = "But_Golen", "But_Stopa"
    rnd = random.Random(17)
    G = OslonaX(BX, Y=[0.15, 0.24, 0.36, 0.50, 0.57], A=[0.275, 0.270, 0.285, 0.300, 0.285], B=[0.275, 0.270, 0.285, 0.300, 0.285],
                C=[0.0] * 5, N=[3.0] * 5, ile=5)
    cz = [G.bryla(SG, "f", [{"ny": [0.5, 1.0], "ton": "u"}, {"ny": [-1.0, -0.4], "ton": "fd"}], segm=14, konce=("szpic", "szpic"))]
    cz += rzad_futra(SG, G, 0.45, 0.25, 9, FUTRO, rnd, gr=0.050, odg=0.035, szer=1.42, pomin=lambda k: 238 < k < 302)
    cz += rzad_futra(SG, G, 0.585, 0.38, 10, FUTRO, rnd, gr=0.055, odg=0.050, szer=1.42, faza=0.5, pomin=lambda k: 240 < k < 300)
    for y, a, b, w in ((0.375, 0.165, 0.070, 0.0), (0.485, 0.205, 0.095, 0.030)):
        cz.append(plyta(SG, G.punkt(270, y, 0.012 + w), (0, 0.12, 1), (0, 1, 0), a, b, 0.075, SNIEG_, segm=6, obrot=rnd.uniform(-5, 5))[0])
    pts = [G.punkt(180 + 360.0 * i / 18.0, 0.262 - 0.03 * math.cos(math.radians(360.0 * i / 18.0 - 90)), 0.045) for i in range(19)]
    cz.append(sznur(SG, pts, 0.040, segm=5))
    for zn in (1, -1):                                               # węzeł z dwoma końcami po zewnętrznej stronie obu butów
        q = G.punkt(270 + 62 * zn, 0.255, 0.070)
        cz.append(kula(SG, q, 0.058, "r", skala=(1.0, 0.95, 1.0), segm=7, n=4, bez_decymacji=True, tony=[{"ny": [0.3, 1.0], "ton": "rj"}]))
        cz.append(loft(SG, [q, _dod(q, (0.030 * zn, -0.05, 0.030)), _dod(q, (0.035 * zn, -0.135, 0.030))], [0.026, 0.032, 0.036], [0.026, 0.032, 0.036],
                       "r", n=2.0, segm=5, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"t": [0.5, 1.01], "ton": "rd"}]))
    # stopa
    cz.append(loft(SS, [(BX, 0.045, -0.31), (BX, 0.045, -0.26), (BX, 0.045, 0.28), (BX, 0.045, 0.66), (BX, 0.045, 0.76), (BX, 0.045, 0.81)],
                   [0.22, 0.28, 0.315, 0.315, 0.26, 0.18], [0.035, 0.048, 0.048, 0.048, 0.048, 0.035], "h", n=3.4, segm=10, szer=(1, 0, 0),
                   konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.4, 1.0], "ton": "hj"}, {"ny": [-1.0, -0.5], "ton": "hd"}]))
    cz.append(loft(SS, [(BX, 0.13, -0.24), (BX, 0.155, 0.02), (BX, 0.165, 0.28), (BX, 0.155, 0.50), (BX, 0.14, 0.62)],
                   [0.21, 0.285, 0.300, 0.290, 0.24], [0.06, 0.115, 0.135, 0.115, 0.075], "f", n=2.6, segm=12, szer=(1, 0, 0),
                   konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [0.55, 1.0], "ton": "fj"}, {"ny": [-1.0, 0.0], "ton": "fd"}]))
    for dx, z, r in ((-0.195, 0.600, 0.130), (0.0, 0.645, 0.142), (0.195, 0.600, 0.130)):          # palce i pazury
        cz.append(kula(SS, (BX + dx, 0.175, z), r, "fj", skala=(0.98, 1.0, 1.05), segm=8, n=5, bez_decymacji=True,
                       tony=[{"ny": [-1.0, -0.1], "ton": "fd"}]))
        cz.append(szpon(SS, [(BX + dx, 0.165, z + r * 0.62), (BX + dx * 1.05, 0.150, z + r * 1.20), (BX + dx * 1.08, 0.055, z + r * 1.60)],
                        [0.068, 0.060, 0.010], segm=6, szer=(1, 0, 0), ile=4))
    for dx, z, kx, dl in ((-0.13, 0.36, -0.25, 0.24), (0.13, 0.36, 0.25, 0.24), (0.0, 0.30, 0.0, 0.26), (-0.24, 0.22, -0.55, 0.24),
                          (0.24, 0.22, 0.55, 0.24), (-0.25, 0.02, -0.7, 0.22), (0.25, 0.02, 0.7, 0.22)):      # futro na podbiciu i bokach
        bok = abs(dx) > 0.2
        cz.append(kosmyk(SS, (BX + dx, 0.235 if bok else 0.275, z), (kx, -0.75 if bok else -0.28, 0.45 if bok else 1.0),
                         (dx * 4 if bok else kx * 0.3, 0.7, 0.1), dl, 0.105, 0.045, FUTRO[1 if bok else 0], odg=0.05))
    cz.append(kosmyk(SS, (BX, 0.25, -0.20), (0, -0.8, -0.5), (0, 0.4, -1), 0.22, 0.13, 0.045, FUTRO[0], odg=0.05))
    return Y_.rzecz("buty", "Buty-Łapy Yeti", "Rimebeard Paw Boots", _pole(4),
                    {SG: _s("LeftLowerLeg", 1700, para="x"), SS: _s("LeftFoot", 1500, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl",
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def lowca_yeti():
    return Y_.zestaw("Zwiadowca, Góry", [yeti_helm(), yeti_klata(), yeti_rekawice(), yeti_pas(), yeti_buty()])


# =========================================================================== WYROCZNIA BURZY (Mag, Góry, Lv 50)
# Korona ze śnieżnymi szczytami na granatowej chmurze, przez którą przechodzą uszy kota, i wielka błyskawica z przodu;
# szata w kolorach nieba przed burzą (indygo → fiolet → róż) z puchatym białym kołnierzem, rąbkiem i mankietami, złotą
# klamrą-chmurką i zygzakami; łapy i buty z błyskawicami, pas z bębenkiem grzmotu i chwostami. Broń: Berło-Piorunochron
# (bronie_gladkie_gory_kostury.py). Świeci żółty FFDC3C.
def _przejscie(klucz, kolory, ile):
    """Paleta przejścia: `ile` tonów klucz0…, interpolowanych między kolorami, plus jaśniejsze (…j) i ciemniejsze (…d)."""
    P = {}
    for i in range(ile):
        u = i / (ile - 1.0) * (len(kolory) - 1)
        a = min(len(kolory) - 2, int(u))
        p, q = ([int(k[e:e + 2], 16) for e in (0, 2, 4)] for k in (kolory[a], kolory[a + 1]))
        c = [x + (y - x) * (u - a) for x, y in zip(p, q)]
        for ods, f in (("", lambda v: v), ("j", lambda v: v + (255 - v) * 0.16), ("d", lambda v: v * 0.80)):
            P["%s%d%s" % (klucz, i, ods)] = "".join("%02X" % int(round(f(v))) for v in c)
    return P


ILE_NIEBA = 12
# w grze światło przesuwa żółty w zieleń i fiolet w błękit (pomiar 22.12.2026), więc paleta jest o ton cieplejsza niż ikona
PB = dict({"a": "6E5ABA", "aj": "8A78D0", "am": "5E49A6", "ad": "4E3A90", "al": "C8BEF2",       # chmura, łapy, buty
           "w": "FFFFFF", "ws": "E4E8F9", "wd": "B9B8E0",                                        # puch
           "y": "FFB036", "yj": "FFDC88", "ym": "F0962A", "yd": "D67C26", "yc": "AE5826",                        # złoto
           "v": "9A5BBF", "vj": "C084DC", "vd": "6C3A92",                                        # fiolet chwostów i membrany
           "c": "33285F", "cj": "4A3A80", "u": "A565BE", "n": "FFDC3C"},
          **_przejscie("g", ("463F92", "54429A", "7A4FA4", "A55FA6", "CC7299"), ILE_NIEBA))
B_ = Zestaw("gory_legenda_burza", "Wyrocznia Burzy", "mag", _arkusz("gory_legenda_burza"), PB, "FFDC3C", "BFD0FF", uszy="a")
CHMURA, PUCH = ("aj", "a", "am", "ad"), ("w", "w", "ws", "wd")
SPI, ZOLTY = "Swiec_Piorun", "FFDC3C"


def _niebo(y_gora, y_dol, ods=""):
    """Reguły tonów: pasy przejścia nieba od y_gora (indygo) do y_dol (róż); ods „j” / „d” = jaśniejszy / ciemniejszy."""
    k = (y_gora - y_dol) / ILE_NIEBA
    return [{"y": [y_gora - k * (i + 1) - (9.0 if i == ILE_NIEBA - 1 else 0.0), y_gora - k * i + (9.0 if i == 0 else 0.0)],
             "ton": "g%d%s" % (i, ods)} for i in range(ILE_NIEBA)]


def _falda(S, O, kat0, kat1, y0, y1, szer, wys, tony, ile=6):
    """Fałda szaty: grzbiet o płaskich końcach (schowanych pod pasem, kołnierzem albo rąbkiem)."""
    cz = O.grzbiet(S, kat0, kat1, y0, y1, szer, wys, tony[0]["ton"], tony, segm=6, ile_loftu=0, ile=ile, bez_decymacji=True)
    cz["konce"] = ["szpic", "szpic"]
    return cz


def burza_helm():
    """Kapelusz-chmura (kłęby dookoła głowy nad oczami, z tyłu niżej), złota korona ze śnieżnymi szczytami między uszami,
    świecąca błyskawica w złotej ramce od korony po chmurę."""
    S = "Helm"
    cz = [loft(S, [(0, y, 0.0) for y in (3.03, 3.10, 3.40, 3.52, 3.58)], [0.90, 1.02, 1.02, 0.86, 0.60],
               [0.82, 0.93, 0.93, 0.78, 0.54], "a", n=3.6, segm=16, konce=("szpic", "szpic"), bez_decymacji=True,
               tony=[{"ny": [-1.01, -0.4], "ton": "ad"}])]
    # kłęby: przód powyżej oczu (spód od y 3,0), boki i tył niżej; przy uszach niskie, żeby uszy wystawały
    # (duże i małe na przemian, niesymetrycznie — równe kule wyglądały jak korale)
    kl = [(0.02, 3.310, 0.77, 0.47, 0.74), (0.68, 3.270, 0.74, 0.36, 0.82), (-0.66, 3.290, 0.74, 0.41, 0.77),
          (1.08, 3.24, 0.40, 0.46, 0.80), (-1.12, 3.20, 0.38, 0.42, 0.88), (1.28, 3.08, -0.10, 0.38, 0.95),
          (-1.24, 3.13, -0.14, 0.45, 0.88), (1.06, 3.12, -0.58, 0.49, 0.94), (-1.06, 3.08, -0.62, 0.44, 1.00),
          (0.54, 3.06, -1.00, 0.42, 1.00), (-0.54, 3.13, -0.98, 0.49, 0.94), (0.02, 3.20, -1.06, 0.42, 0.95)]
    for x, y, z, r, sy in kl:
        cz.append(klebek(S, (x, y, z), r, CHMURA, (1.0, sy, 1.0), segm=12, n=8))
    for x, y, z, r in ((0.41, 3.43, 0.98, 0.215), (-0.40, 3.44, 0.96, 0.200), (1.40, 3.29, 0.22, 0.245), (-1.42, 3.30, 0.10, 0.225),
                       (0.90, 2.93, -0.92, 0.255), (-0.94, 2.90, -0.86, 0.240), (0.04, 2.90, -1.16, 0.290), (1.40, 2.98, -0.42, 0.230)):
        cz.append(klebek(S, (x, y, z), r, CHMURA, segm=8, n=6))
    for x, y, z, r, sy in ((0.30, 3.50, 0.56, 0.29, 0.75), (-0.32, 3.50, 0.56, 0.29, 0.75), (0.36, 3.50, -0.66, 0.33, 0.80),
                           (-0.36, 3.50, -0.66, 0.33, 0.80)):                 # drugie piętro wokół korony
        cz.append(klebek(S, (x, y, z), r, CHMURA, (1.0, sy, 1.0), segm=10, n=7))
    for nr, k, dl in ((2, (-0.45, 0.80, 0.70), 54), (1, (0.15, 0.80, 0.80), 40), (3, (0.10, 0.85, 0.80), 52),
                      (4, (-0.60, 0.85, 0.55), 46), (6, (-0.90, 0.75, -0.10), 44), (7, (0.75, 0.80, -0.50), 46),
                      (10, (-0.35, 0.80, -0.80), 50), (9, (0.25, 0.75, -0.90), 40)):
        x, y, z, r, sy = kl[nr]
        cz.append(polysk(S, (x, y, z), r, (1.0, sy, 1.0), k, dl, 0.040, "al"))
    # korona: pięć szpiców (przedni najwyższy), obręcz u dołu
    C, R = (0.0, 3.84, 0.03), 0.625
    KO, szczyty = korona(S, C, R, (0.80, 0.55, 0.52, 0.52, 0.55), 0.10, ("y", "yj", "ym", "yc"), fi=20.0, snieg_=("w", "wd"),
                         polysk_=(0, 1, 4))
    cz += KO
    pts = [(C[0] + math.cos(math.radians(270 + 18.0 * i)) * 0.560, 3.635, C[2] - math.sin(math.radians(270 + 18.0 * i)) * 0.560)
           for i in range(21)]
    cz.append(loft(S, pts, 0.055, 0.045, "yd", n=3.0, segm=6, szer=(0, 1, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"kat": [0, 120], "ton": "yj"}]))
    cz += piorun(S, SPI, (0.02, 3.610, 1.050), (0, 0.55, 0.84), (0, 0.84, -0.55), 0.47, gr=0.050, obr=0.045)
    cz.append(loft(S, [(0.03, 3.90, 0.68), (0.03, 3.90, 0.86)], [0.10, 0.10], [0.05, 0.05], "yd", n=3.0, segm=6, konce=("szpic", "szpic"),
                   bez_decymacji=True))                               # trzpień: błyskawica trzyma się korony (widać go tylko z profilu)
    luk = {"Efekt_Luk%d" % i: _dod(szczyty[k], (0, 0.03, 0)) for i, k in enumerate((1, 0, 0, 4))}
    return B_.rzecz("helm", "Korona Burzowej Chmury", "Stormcrown Cloud Crown", _pole(0),
                    {S: _s("Head", 5800), SPI: _s("Head", 120, ZOLTY)}, cz, dict({"Efekt_Iskry": (0.0, 3.35, 1.0)}, **luk),
                    {SPI: {"neon": ZOLTY, "puls": 0.8, "migotanie": True}}, "puls,luki,aura",
                    uszy={"kolor": PB["a"], "srodek": PB["u"]}, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


# --------------------------------------------------------------------------- klata
SZATA_B = dict(Y=[0.86, 0.98, 1.20, 1.45, 1.70, 1.88], A=[0.835, 0.840, 0.835, 0.84, 0.84, 0.70],
               B=[0.725, 0.725, 0.725, 0.735, 0.72, 0.58], C=[0.0] * 6, N=[5.4, 5.4, 4.6, 3.8, 3.4, 3.4], ile=12)   # kanciastszy dół kryje pas skóry kota
DOL_B = dict(Y=[0.44, 0.54, 0.64, 0.70, 0.80, 0.92], A=[0.920, 0.875, 0.825, 0.795, 0.790, 0.750],       # talia chowa się w pasie
             B=[0.880, 0.835, 0.770, 0.695, 0.685, 0.640], C=[-0.015] * 6, N=[4.0, 4.4, 5.2, 6.0, 6.0, 6.0], ile=9)
Y_NIEBA = (1.86, 0.46)                                                # całe przejście: od ramion po rąbek
SZY_, SZD = "Swiec_Zygzak", "Swiec_Zygzak_Dol"


def burza_klata():
    """Szata w kolorach nieba przed burzą: puchaty kołnierz-chmura, złota klamra-chmurka, ciemne rozcięcie między złotymi
    pasami, świecące zygzaki z przodu i na plecach, fałdy, puchaty rąbek, bufiaste rękawy z puchatym mankietem."""
    S, SD, SG, SR = "Klata", "Szata_Dol", "Rekaw_Gora", "Rekaw"
    rnd = random.Random(19)
    O, D = Oslona(**SZATA_B), Oslona(**DOL_B)
    N0, NJ, ND = _niebo(*Y_NIEBA), _niebo(*Y_NIEBA, ods="j"), _niebo(*Y_NIEBA, ods="d")
    cz = [O.bryla(S, "g0", N0, segm=22, konce=("szpic", "szpic")),
          D.bryla(SD, "g11", N0 + [{"ny": [-1.01, -0.5], "ton": "c"}], segm=26, konce=("szpic", "szpic"))]

    def brzeg(y):                                                     # brzeg rozcięcia: od klamry rozchodzi się w dół
        return 0.055 + 0.215 * (max(0.0, 1.50 - y) / 1.06) ** 1.15
    # rozcięcie: ciemny klin, złote pasy po brzegach
    for siatka, Q, ys in ((S, O, (1.50, 1.25, 1.00, 0.87)), (SD, D, (0.92, 0.78, 0.62, 0.45))):
        cz.append(loft(siatka, [_przod(Q, 0.0, y, 0.004) for y in ys], [brzeg(y) for y in ys], 0.018, "c", n=4.0, segm=8,
                       szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"kat": [45, 90], "ton": "cj"}]))
        for zn in (1, -1):
            cz.append(loft(siatka, [_przod(Q, (brzeg(y) + 0.030) * zn, y, 0.016) for y in ys], 0.044, 0.034, "y", n=3.4, segm=8,
                           szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                           tony=[{"kat": [0, 46] if zn > 0 else [134, 180], "ton": "yd"},
                                 {"kat": [90, 134] if zn > 0 else [46, 90], "ton": "yj"}]))
    # świecące zygzaki po obu stronach pasów, na plecach para po bokach szwu
    gora_z = ((1.40, 0.0), (1.28, 0.11), (1.17, 0.02), (1.05, 0.13), (0.94, 0.04))
    dol_z = ((0.670, 0.02), (0.605, 0.135), (0.535, 0.030))
    for zn in (1, -1):
        for siatka, Q, zz, tyl in ((SZY_, O, gora_z, False), (SZD, D, dol_z, False), (SZY_, O, gora_z, True), (SZD, D, dol_z, True)):
            pts = [_przod(Q, ((0.155 + 0.10 * (1.5 - y) if tyl else 0.120 + brzeg(y)) + dx) * zn, y, 0.016, tyl=tyl) for y, dx in zz]
            cz.append(loft(siatka, pts, 0.028, [0.016] + [0.027] * (len(pts) - 2) + [0.016], "n", n=2.6, segm=6, szer=(0, 0, 1),
                           konce=("szpic", "szpic"), bez_decymacji=True))
    # fałdy: szerokie miękkie grzbiety od pasa w dół, zaszewki na piersi, na plecach szew
    for kat in (302, 238, 334, 206, 14, 166, 58, 122):
        cz.append(_falda(SD, D, kat, kat + (3 if 90 < kat < 270 else -3), 0.70, 0.45, [0.045, 0.070, 0.10], [0.014, 0.030, 0.040], NJ, ile=4))
    for kat, y0, y1 in ((318, 1.52, 0.95), (222, 1.52, 0.95), (40, 1.60, 0.90), (140, 1.60, 0.90), (90, 1.66, 0.90)):
        cz.append(_falda(S, O, kat, kat, y0, y1, [0.018, 0.045, 0.055], [0.010, 0.024, 0.026], NJ if kat != 90 else ND, ile=5))
    # kołnierz: wielka chmura puchu wokół szyi, z przodu schodzi do klamry
    # (większe i mniejsze kłęby na przemian, jeden w drugim)
    for x, y, z, r in ((0.27, 1.60, 0.79, 0.225), (0.66, 1.70, 0.68, 0.300), (0.99, 1.80, 0.29, 0.225), (1.02, 1.83, -0.03, 0.265),
                       (0.92, 1.78, -0.45, 0.265), (0.52, 1.80, -0.76, 0.290)):
        for zn in (1, -1):
            cz.append(klebek(S, (x * zn, y, z), r * (1.0 if zn > 0 else 0.96), PUCH, (1.08, 0.88, 1.0), segm=10, n=6))
    cz.append(klebek(S, (0.0, 1.77, -0.85), 0.300, PUCH, (1.10, 0.88, 0.95), segm=10, n=6))
    for x, y, z, r in ((0.47, 1.53, 0.80, 0.165), (0.27, 1.60, -0.88, 0.175), (0.78, 1.61, -0.74, 0.170)):
        for zn in (1, -1):
            cz.append(klebek(S, (x * zn, y + 0.02 * zn, z), r, PUCH, segm=7, n=5))
    # klamra: złota chmurka z dwoma zawijasami
    KY, KZ = 1.47, 0.93
    for x, y, r, sk in ((0.0, 0.045, 0.150, 1.0), (-0.155, -0.005, 0.110, 0.95), (0.155, -0.005, 0.110, 0.95), (-0.270, -0.030, 0.062, 0.9),
                        (0.275, -0.030, 0.070, 0.9), (0.0, -0.070, 0.105, 0.8)):
        cz.append(kula(S, (x, KY + y, KZ), r, "y", skala=(1.0, sk, 0.72), segm=8, n=5, bez_decymacji=True,
                       tony=[{"n": [-0.35, 0.75, 0.55, 0.86], "ton": "yj"}, {"ny": [-1.01, -0.55], "ton": "yd"}]))
    for zn in (1, -1):
        cz.append(spirala(S, lambda dx, dy: (0.150 * zn + dx, KY - 0.002 + dy, KZ + 0.082 - 1.6 * (dx * dx + dy * dy)),   # noqa: B023
                          0.010, 0.074, 1.25, 0.015, ton="yd", ile=12, start=150.0 if zn > 0 else 30.0, segm=4))
    # puchaty rąbek dookoła dołu szaty
    ob = Obwod(D, 0.47)
    cz += wieniec_klebkow(SD, lambda u: ob.punkt(u * ob.L), 21, 0.170, PUCH, rnd, skala=(1.10, 0.82, 1.0), luz=0.24, segm=7,
                          pomin=lambda u: abs(u - 0.5) < 0.02)
    # rękawy: bufiaste, w dół szersze i różowe; puchaty mankiet
    XR = 0.86
    NR = _niebo(1.86, 1.24)
    G = OslonaX(XR, Y=[1.38, 1.46, 1.64, 1.80, 1.88], A=[0.36, 0.375, 0.37, 0.34, 0.26], B=[0.36, 0.375, 0.37, 0.34, 0.26],
                C=[0.0] * 5, N=[2.6] * 5, ile=8)
    L = OslonaX(XR, Y=[1.08, 1.19, 1.28, 1.40, 1.50], A=[0.300, 0.330, 0.360, 0.345, 0.27], B=[0.300, 0.330, 0.360, 0.345, 0.27],
                C=[0.0] * 5, N=[3.6, 3.2, 2.6, 2.4, 2.4], ile=7)               # dół sięga pod mankiet rękawicy (zgięty nadgarstek)
    cz.append(G.bryla(SG, "g2", NR + [{"ny": [-1.01, -0.5], "ton": "g7d"}], segm=14, konce=("szpic", "szpic")))
    cz.append(L.bryla(SR, "g8", NR + [{"ny": [-1.01, -0.5], "ton": "c"}], segm=14, konce=("szpic", "szpic")))
    for kat in (0, 180, 300):
        cz.append(_falda(SG, G, kat, kat + 8, 1.78, 1.40, [0.02, 0.05, 0.06], [0.010, 0.022, 0.026], _niebo(1.86, 1.24, "j"), ile=5))
    cz += wieniec_klebkow(SR, lambda u: (XR + math.cos(2 * math.pi * u) * 0.315, 1.255, math.sin(2 * math.pi * u) * 0.315), 9, 0.138,
                          PUCH, rnd, skala=(1.05, 0.92, 1.05), luz=0.12, segm=7)
    return B_.rzecz("klata", "Szata Nieba przed Burzą", "Stormcrown Sky Robe", _pole(1),
                    {S: _s("UpperTorso", 4300), SD: _s("LowerTorso", 2700), SG: _s("LeftUpperArm", 480, para="x"),
                     SR: _s("LeftLowerArm", 800, para="x"), SZY_: _s("UpperTorso", 300, ZOLTY), SZD: _s("LowerTorso", 200, ZOLTY)}, cz,
                    {"Efekt_Iskry": (0.0, 1.45, 1.15)}, {SZY_: {"neon": ZOLTY, "puls": 0.6}, SZD: {"neon": ZOLTY, "puls": 0.6}},
                    "puls,aura", zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA,
                    przechodzi=["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"])


# --------------------------------------------------------------------------- rękawice
def burza_rekawice():
    """Gładkie łapy w kolorze chmury: trzy pękate palce, kciuk, świecąca błyskawica w złotej ramce, puchaty mankiet."""
    S = "Rekawica"
    rnd = random.Random(4)
    cz = [loft(S, [(RX, y, 0.0) for y in (0.57, 0.66, 0.80, 0.94, 1.05, 1.12)], [0.22, 0.315, 0.345, 0.330, 0.290, 0.24],
               [0.22, 0.305, 0.335, 0.325, 0.290, 0.24], "a", n=2.4, segm=18, ile=8, konce=("szpic", "szpic"), bez_decymacji=True,
               tony=[{"y": [0.5, 0.70], "ton": "am"}, {"ny": [-1.01, -0.6], "ton": "ad"}, {"ny": [0.6, 1.01], "ton": "ad"}])]
    for dx, r, y, z in ((-0.205, 0.138, 0.690, 0.200), (0.0, 0.150, 0.665, 0.235), (0.205, 0.138, 0.690, 0.200)):
        p, sk = (RX + dx, y, z), (0.98, 1.38, 1.05)
        cz.append(klebek(S, p, r, ("a", "a", "am", "ad"), sk, segm=12, n=7))
        cz.append(polysk(S, p, r, sk, (-0.40, -0.10, 1.0), 48, 0.020, "al", ile=4))
    for zn in (1, -1):                                               # kciuk z ikony (ta sama siatka na obu łapach)
        cz.append(klebek(S, (RX + 0.325 * zn, 0.82, 0.07), 0.125, CHMURA, (0.78, 1.15, 1.0), segm=10, n=6))
    cz += piorun(S, SPI, (RX - 0.005, 0.895, 0.322), (0, 0.06, 1.0), (0, 1, 0), 0.165, gr=0.022, obr=0.022)
    cz += wieniec_klebkow(S, lambda u: (RX + math.cos(2 * math.pi * u + 0.3) * 0.285, 1.115, math.sin(2 * math.pi * u + 0.3) * 0.285), 9,
                          0.118, PUCH, rnd, skala=(1.08, 0.95, 1.08), luz=0.10)
    return B_.rzecz("rekawice", "Łapy z Błyskawicą", "Stormcrown Bolt Mittens", _pole(2),
                    {S: _s("LeftHand", 2300, para="x"), SPI: _s("LeftHand", 100, ZOLTY, "x")}, cz, {"Efekt_Iskry": (RX, 0.88, 0.5)},
                    {SPI: {"neon": ZOLTY, "puls": 0.8, "migotanie": True}}, "puls", zakrywa=SZ.DLONIE_ZAKRYWA)


# --------------------------------------------------------------------------- pas
def burza_pas():
    """Szeroka złota obręcz z rantami, z przodu bębenek grzmotu (złota obręcz z guzkami, fioletowa membrana, błyskawica), po
    bokach dwa fioletowe chwosty na pętlach — kołyszą się przy biegu."""
    S, SC = "Pas", "Chwosty"
    Y0, YS, Y1 = 0.665, 0.77, 0.875
    CZ = SZ.Pas.CZ
    ys = (Y0, Y0 + 0.012, Y0 + 0.048, Y0 + 0.056, Y1 - 0.056, Y1 - 0.048, Y1 - 0.012, Y1)
    da = (0.0, 0.026, 0.026, 0.0, 0.0, 0.026, 0.026, 0.0)
    sr = [Y0 + 0.056, Y1 - 0.056]
    cz = [loft(S, [(0, y, CZ) for y in ys], [0.838 + v for v in da], [0.728 + v for v in da], "y", n=6.0, segm=32,
               konce=("szpic", "szpic"), bez_decymacji=True,
               tony=[{"ny": [0.97, 1.01], "ton": "yc"}, {"y": [Y0 - 0.01, Y0 + 0.056], "ton": "yd"}, {"y": [Y1 - 0.048, Y1 - 0.012], "ton": "yj"},
                     {"y": [Y1 - 0.056, Y1 - 0.048], "ton": "yd"}, {"y": sr, "kat": [226, 238], "ton": "yj"},
                     {"y": sr, "kat": [44, 60], "ton": "yj"}, {"y": sr, "kat": [118, 132], "ton": "yj"}])]
    # bębenek
    z0, RB = CZ + 0.72, 0.235
    rr = [RB, RB, RB * 0.97, RB * 0.70]
    cz.append(loft(S, [(0, YS, z0 + z) for z in (0.0, 0.10, 0.125, 0.14)], rr, rr, "v", n=2.0, segm=20, szer=(1, 0, 0),
                   konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"t": [0.6, 0.95], "ton": "vj"}, {"t": [0.96, 1.01], "ton": "v"}]))
    pts = [(math.cos(2 * math.pi * i / 20.0) * RB, YS + math.sin(2 * math.pi * i / 20.0) * RB, z0 + 0.075) for i in range(21)]
    cz.append(loft(S, pts, 0.072, 0.036, "y", n=3.0, segm=8, szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"n": [-0.35, 0.65, 0.60, 0.74], "ton": "yj"}, {"n": [0.35, -0.80, 0.1, 0.72], "ton": "yd"}]))
    for i in range(8):
        k = math.radians(22.5 + 45.0 * i)
        cz.append(kula(S, (math.cos(k) * (RB + 0.038), YS + math.sin(k) * (RB + 0.038), z0 + 0.075), 0.038, "y", skala=(1, 1, 0.9), segm=8,
                       n=5, bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "yj"}, {"ny": [-1.01, -0.4], "ton": "yd"}]))
    cz += piorun(S, SPI, (0.0, YS, z0 + 0.137), (0, 0, 1), (0, 1, 0), 0.150, gr=0.014, obr=0.018)
    # chwosty: pętla na pasie, złoty koralik i pęk nitek przed szatą
    ob = Obwod(Oslona([0.6, 0.77, 0.95], [0.85] * 3, [0.74] * 3, [CZ] * 3, [6.0] * 3, ile=3), YS)
    ZC = CZ + 0.90
    for x in (-0.47, 0.47):
        s = ob.L / 2 + x
        cz.append(loft(S, [ob.punkt(s, w, y) for w, y in ((-0.02, Y1 + 0.030), (0.045, Y1 + 0.022), (0.066, Y1 - 0.03), (0.068, YS),
                                                          (0.080, Y0 + 0.02), (0.12, Y0 - 0.045))],
                       0.046, 0.026, "v", n=2.6, segm=6, szer=(1, 0, 0), konce=("szpic", "szpic"), bez_decymacji=True,
                       tony=[{"kat": [120, 180], "ton": "vj"}, {"kat": [0, 60], "ton": "vd"}]))
        x3 = ob.punkt(s, 0.0)[0]
        cz.append(kula(SC, (x3, Y0 - 0.055, ZC), 0.064, "y", skala=(1.0, 0.72, 1.0), segm=10, n=5, bez_decymacji=True,
                       tony=[{"ny": [0.3, 1.01], "ton": "yj"}, {"ny": [-1.01, -0.4], "ton": "yd"}]))
        cz.append(loft(SC, [(x3, Y0 - 0.075, ZC), (x3, Y0 - 0.12, ZC), (x3, Y0 - 0.23, ZC + 0.008), (x3, Y0 - 0.32, ZC + 0.012)],
                       [0.040, 0.066, 0.092, 0.100], [0.034, 0.054, 0.066, 0.068], "v", n=2.0, segm=12, konce=("szpic", "szpic"),
                       bez_decymacji=True, tony=[{"kat": [30.0 * e + 90 * i, 30.0 * e + 30.0 + 90 * i], "ton": t} for i in range(4)
                                                 for e, t in ((1, "vj"), (2, "vd"))] + [{"ny": [-1.01, -0.6], "ton": "vd"}]))
    kol = ZG.ruch((0.0, Y0 - 0.03, ZC), (1, 0, 0), kat=4.0, okres=2.6, bieg_kat=9.0, bieg_okres=0.6)
    return B_.rzecz("pas", "Pas z Bębenkiem Grzmotu", "Stormcrown Thunder Drum Belt", _pole(3),
                    {S: _s("LowerTorso", 1900), SC: dict(_s("LowerTorso", 500), ruch=kol), SPI: _s("LowerTorso", 100, ZOLTY)}, cz,
                    {"Efekt_Iskry": (0.0, YS, z0 + 0.28)}, {SPI: {"neon": ZOLTY, "puls": 0.8, "migotanie": True}}, "puls,aura",
                    glowna=S, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


# --------------------------------------------------------------------------- buty
def burza_buty():
    """Buty w kolorze chmury: okrągły nosek ze szwem i połyskiem, złota podeszwa z obcasem, świecące błyskawice po bokach
    cholewy, puchaty mankiet."""
    SG, SS = "But_Golen", "But_Stopa"
    rnd = random.Random(6)
    G = OslonaX(BX, Y=[0.13, 0.22, 0.34, 0.45], A=[0.285, 0.275, 0.278, 0.285], B=[0.285, 0.275, 0.278, 0.285], C=[0.0] * 4,
                N=[2.8] * 4, ile=5)
    cz = [G.bryla(SG, "a", [{"ny": [-1.01, -0.5], "ton": "ad"}, {"kat": [300, 345], "ton": "am"}, {"kat": [195, 220], "ton": "aj"}],
                  segm=18, konce=("szpic", "szpic"))]
    for zn in (1, -1):
        c, n = _na(G, 270 + 58 * zn, 0.245, 0.0)
        cz += piorun(SG, SPI, c, n, (0, 1, 0), 0.115, gr=0.018, obr=0.017, odb=float(-zn))
    cz += wieniec_klebkow(SG, lambda u: (BX + math.cos(2 * math.pi * u + 0.35) * 0.255, 0.425, math.sin(2 * math.pi * u + 0.35) * 0.255),
                          9, 0.108, PUCH, rnd, skala=(1.10, 0.95, 1.10), luz=0.10)
    # stopa: złota podeszwa z obcasem, przyszwa, okrągły nosek ze szwem
    cz.append(loft(SS, [(BX, y, 0.250) for y in (0.0, 0.018, 0.082, 0.102)], [0.298, 0.318, 0.318, 0.300], [0.528, 0.548, 0.548, 0.530], "y",
                   n=2.7, segm=24, konce=("szpic", "szpic"), bez_decymacji=True,
                   tony=[{"ny": [0.4, 1.01], "ton": "yj"}, {"ny": [-1.01, -0.4], "ton": "yc"}]))
    cz.append(loft(SS, [(BX, y, -0.165) for y in (0.0, 0.015, 0.070, 0.082)], [0.245, 0.262, 0.266, 0.24], [0.125, 0.142, 0.145, 0.12], "yd",
                   n=2.8, segm=12, konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [-1.01, -0.5], "ton": "yc"}]))
    cz.append(loft(SS, [(BX, 0.15, -0.200), (BX, 0.160, -0.12), (BX, 0.170, 0.08), (BX, 0.175, 0.28), (BX, 0.170, 0.46)],
                   [0.20, 0.272, 0.292, 0.292, 0.28], [0.05, 0.090, 0.125, 0.125, 0.115], "a", n=2.6, segm=14, szer=(1, 0, 0),
                   konce=("szpic", "szpic"), bez_decymacji=True, tony=[{"ny": [-1.01, -0.5], "ton": "ad"}]))
    sr, sk = (BX, 0.185, 0.470), (1.0, 0.62, 0.98)
    cz.append(kula(SS, sr, 0.315, "a", skala=sk, segm=16, n=9, bez_decymacji=True,
                   tony=[{"ny": [-0.35, 0.35], "ton": "am"}, {"ny": [-1.01, -0.35], "ton": "ad"}]))
    cz.append(polysk(SS, sr, 0.315, sk, (-0.40, 0.75, 0.50), 42, 0.030, "al"))
    pts = [(BX + math.cos(math.pi * i / 10.0) * 0.312, 0.160 + math.sin(math.pi * i / 10.0) * 0.190, 0.40 - 0.03 * math.sin(math.pi * i / 10.0))
           for i in range(11)]
    cz.append(loft(SS, pts, 0.016, 0.014, "ad", n=2.0, segm=5, szer=(0, 0, 1), konce=("szpic", "szpic"), bez_decymacji=True))
    return B_.rzecz("buty", "Buty-Obłoczki z Piorunem", "Stormcrown Cloud Boots", _pole(4),
                    {SG: _s("LeftLowerLeg", 1300, para="x"), SS: _s("LeftFoot", 1500, para="x"), SPI: _s("LeftLowerLeg", 200, ZOLTY, "x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)},
                    {SPI: {"neon": ZOLTY, "puls": 0.8, "migotanie": True}}, "puls,pyl", zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def wyrocznia_burzy():
    return B_.zestaw("Mag, Góry", [burza_helm(), burza_klata(), burza_rekawice(), burza_pas(), burza_buty()])


LEGENDY = {"gory_legenda_pasterz": kamienny_pasterz, "gory_legenda_yeti": lowca_yeti,
           "gory_legenda_burza": wyrocznia_burzy}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in LEGENDY.items():
        zg.ZESTAWY[id_] = fn
