# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — epiki GÓR, Lv 48 (D-319, Karol 21.12.2026: „Robimy modele 3D i budujemy”). Opis zlecenia i poprzeczka
jakości: swiat/postacie/ZLECENIE_GORY.md; wzór poziomu i bryły wspólne: zbroje_gladkie_gory_legendy.py (importowane).

Ikony: assets/refs/przedmioty_gory/sety/<id>.jpg (pola 900 × 900: hełm, klata, rękawice, pas, buty, broń, tarcza).
Każdy set to potwór krainy: Dzwonnik = baran (Wojownik), Skalnik = świstak (Zwiadowca), Orzeł (Mag). Świeci tylko to, co
świeci na ikonie (osobne siatki Swiec_*, sam „puls”), bez `Efekt_*` legend poza punktem iskier przy pulsie.

Kolory: Studio pokazuje je inaczej niż Blender (pomiar 22.12.2026: żółty zielenieje, fiolet robi się niebieski, pomarańcz
żółknie), więc złoto i żółty są tu o ton cieplejsze niż na ikonie, a fiolety czerwieńsze i z mniejszą ilością niebieskiego.

Nowe bryły (do użycia w następnych setach — nie zależą od konkretnej zbroi):
- `po_lamanej(punkty)` — krzywa(u) po długości łamanej (do `kozuch`, `wieniec_futra`, sznurów),
- `kozuch(...)` — kożuch z owczej wełny wzdłuż krzywej: wałek i rzędy małych guzków w mijankę (nie „korale” z dużych kul),
- `loczek(...)` — kłąb wełny z wygrawerowanym zawijasem, `zajaczek(...)` — plamka połysku na dowolnej powierzchni,
- `rog_slimaka(...)` — skręcony barani róg w dowolnej płaszczyźnie: karby z ciemnymi rowkami i złoty czubek,
- `glaz(...)` — obły głaz z pęknięciem, `dzwon(...)` — duży dzwon z profilem i punktem na płaszczu (pęknięcia),
- `luska`, `rzad_lusek(...)` — spiczaste dachówki / łuski rzędami po bryle, `pioro`, `rzad_pior(...)` — pióra z kolorowym końcem,
- `koniec_chusty`, `wezel_chusty` — zawiązana chusta, `pierscien_z` — obręcz klamry, `dziob(...)` — hakowaty dziób,
- `plama(...)` — wypukła łata z obłym brzegiem (brew, oczodół), `_na_elips(...)` — punkt i normalna na elipsoidzie dla x, y.

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko gory_epik_dzwonnik (tak samo _skalnik i _orzel)
"""
import math
import random

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie.zbroje_gladkie_gory_legendy import (KAPTUR_YETI, POLA, Obwod, Oslona, OslonaX, _arkusz, _dod, _il, _jedn,
                                                        _kryza, _mies, _pole, _przod, _rozn, _sk, dzwonek, klebek, kosmyk, lupek,
                                                        plyta, polysk, rzad_futra, rzad_lupka, spirala, sznur, szpon, uszko,
                                                        wieniec_futra)
from swiat.postacie.zbroje_gladkie_las_epickie import ZestawEpik
from swiat.postacie.zbroje_gladkie_legendy import HELM_KW, _s

loft, kula, obie, lustro = ZG.loft, ZG.kula, ZG.obie, ZG.lustro
RX, BX = SZ.RX, SZ.BX
BLEKIT, BLEKIT2 = "2FE3EE", "D9FFFF"                                  # świecący błękit Gór (ten sam co w broniach)
SZP = ("szpic", "szpic")


# =========================================================================== nowe bryły wspólne
def po_lamanej(punkty, symetrycznie=False):
    """krzywa(u), u 0–1, po łamanej wygładzonej PCHIP, równo po długości. `symetrycznie` — podana połówka od lewego boku
    kota (+X) do środka (x = 0), druga powstaje z odbicia."""
    import numpy as np
    from scipy.interpolate import PchipInterpolator
    P = list(punkty) + ([(-x, y, z) for x, y, z in list(punkty)[::-1][1:]] if symetrycznie else [])
    P = np.array(P, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    f = PchipInterpolator(s / s[-1], P)
    return lambda u: tuple(float(v) for v in f(min(1.0, max(0.0, u))))


def _uklad(kier):
    """Osie styczne do kuli w kierunku `kier`: (normalna, w prawo, w górę)."""
    N = _jedn(kier)
    B = _jedn(_dod((0, 1, 0) if abs(N[1]) < 0.95 else (0, 0, -1), N, -(N[1] if abs(N[1]) < 0.95 else -N[2])))
    return N, _il(B, N), B


def _na_kuli(p, r, skala, uk, te, fi, wys=0.0):
    """Punkt elipsoidy: te = odchylenie od `kier` (°), fi = kąt wokół niego (°)."""
    N, A, B = uk
    t, f = math.radians(te), math.radians(fi)
    d = _dod(_dod(tuple(v * math.cos(t) for v in N), A, math.sin(t) * math.cos(f)), B, math.sin(t) * math.sin(f))
    return tuple(p[i] + d[i] * (r * skala[i] + wys) for i in range(3))


def kozuch(S, krzywa, ile, r, tony, rnd, zew=None, rzedy=(15.0, 95.0), odsun=0.55, guz=0.66, luz=0.16, segm=6, n=4, wal=0.74, ile_walu=0,
           zamkniety=False, pomin=None, przod=(0, 0, 1)):
    """Kożuch z owczej wełny wzdłuż `krzywa(u)`: gładki wałek, a na nim rzędy małych guzków w mijankę (falisty obrys i miękkie
    wnętrze z ikony; jeden rząd dużych kul wygląda jak korale). `zew(u)` = kierunek na zewnątrz łuku, `przod` = kierunek widoczny,
    rzedy = kąty rzędów od `zew` ku `przod` (°), `ile` = guzków w rzędzie, r = grubość wałka (liczba albo funkcja u)."""
    prom = r if callable(r) else (lambda u: r)
    j, b, m, d = tony
    il = ile_walu or ile
    pts = [krzywa(i / (il - 1.0)) for i in range(il)]
    rr = [prom(i / (il - 1.0)) * wal for i in range(il)]
    cz = [loft(S, pts, rr, rr, b, n=2.0, segm=6, szer=(0.03, 1.0, 0.05), konce=SZP if zamkniety else ("kopula", "kopula"),
               kopula=0.6, bez_decymacji=True, tony=[{"ny": [-1.01, -0.6], "ton": m}])]
    for k, kat in enumerate(rzedy):
        for i in range(ile):
            u = (i + 0.25 + 0.5 * (k % 2)) / ile
            if pomin and pomin(u):
                continue
            q, o = prom(u), _jedn(zew(u)) if zew else (0, 1, 0)
            kr = _dod(tuple(v * math.cos(math.radians(kat)) for v in o), przod if not callable(przod) else przod(u), math.sin(math.radians(kat)))
            g = q * guz * (1.0 + rnd.uniform(-luz, luz))
            cz.append(kula(S, _dod(krzywa(u), _jedn(kr), q * odsun), g, b, skala=(rnd.uniform(0.95, 1.12), rnd.uniform(0.92, 1.08), 1.0),
                           rot=(rnd.uniform(-25, 25), rnd.uniform(0, 90), rnd.uniform(-25, 25)), segm=segm, n=n, bez_decymacji=True,
                           tony=[{"ny": [0.72, 1.01], "ton": j}, {"ny": [-0.80, -0.42], "ton": m}, {"ny": [-1.01, -0.80], "ton": d}]))
    return cz


def loczek(S, p, r, tony, kier=(0, 0.25, 1), skala=(1.0, 1.0, 1.0), obr=1, start=150.0, zwoje=1.45, kat=72.0, sz=0.055,
           rowek=None, segm=10, n=6, ile=13):
    """Kłąb wełny z zawijasem: kula w tonach `klebek` (połysk, baza, półcień, cień) i spiralna kreska `rowek` na stronie
    `kier`; obr = 1 / −1 — kierunek zawijasa, sz = szerokość kreski w promieniach."""
    uk = _uklad(kier)
    pts = [_na_kuli(p, r, skala, uk, kat * (1.0 - 0.90 * i / (ile - 1.0)), start + obr * 360.0 * zwoje * i / (ile - 1.0), -0.004)
           for i in range(ile)]
    ww = [r * sz * (0.35 if i in (0, ile - 1) else 1.0) for i in range(ile)]
    return [klebek(S, p, r, tony, skala, segm, n),
            loft(S, pts, [w * 0.8 for w in ww], ww, rowek or tony[3], n=2.0, segm=3, szer=uk[0], konce=SZP, bez_decymacji=True)]


def zajaczek(S, p, nrm, a, b, ton, obrot=0.0, gr=0.010, segm=8):
    """Plamka połysku (owal z ikony) leżąca na powierzchni: p = punkt, nrm = normalna, a / b = pół szerokości i wysokości."""
    N, A, B = _uklad(nrm)
    k = math.radians(obrot)
    A = _dod(tuple(v * math.cos(k) for v in A), B, math.sin(k))
    return loft(S, [_dod(p, N, -0.010), _dod(p, N, gr)], [a, a * 0.80], [b, b * 0.80], ton, n=2.0, segm=segm, szer=A, konce=SZP,
                bez_decymacji=True)


def rog_slimaka(S, C, nrm, przod, R, kat, r, tony, zloto, dryf=(0.0, 0.0), wejscie=(), karby=7, zloto_od=0.72, segm=8,
                splaszcz=1.0, wykl=1.0):
    """Skręcony barani róg: krąży wokół C w płaszczyźnie o normalnej `nrm` (na zewnątrz), kąt liczony od kierunku `przod`
    ku górze: od kat[0] do kat[1]; R, r, dryf = (początek, koniec) promienia skrętu, grubości i przesunięcia wzdłuż
    normalnej. `wejscie` = punkty nasady (w głowie), karby = liczba pierścieni wzrostu z ciemnym rowkiem, od `zloto_od`
    długości złoty czubek z rantem. tony / zloto = (baza, połysk, cień)."""
    N = _jedn(nrm)
    E = _jedn(_dod(przod, N, -_sk(przod, N)))
    U = _il(N, E)
    if U[1] < 0:
        U = tuple(-v for v in U)

    def os_(u):
        k = math.radians(kat[0] + (kat[1] - kat[0]) * u)
        q = R[0] + (R[1] - R[0]) * u
        return _dod(_dod(_dod(C, E, math.cos(k) * q), U, math.sin(k) * q * splaszcz), N, dryf[0] + (dryf[1] - dryf[0]) * u)

    def gr(u):
        return r[0] + (r[1] - r[0]) * u ** wykl
    ton, j, d = tony
    pts, rr = list(wejscie), [r[0] * 0.92] * len(wejscie)
    rowki = []
    kon = zloto_od + 0.02
    for i in range(karby):
        u0, u1 = kon * i / karby, kon * (i + 1) / karby
        du = u1 - u0
        rowki.append(len(pts))
        for u, f in ((u0, 0.88), (u0 + du * 0.10, 1.03), (u1 - du * 0.10, 1.0)):
            pts.append(os_(u))
            rr.append(gr(u) * f)
        rowki.append(len(pts) - 1)
    pts.append(os_(kon))
    rr.append(gr(kon) * 0.8)
    dl = [0.0]
    for a, b in zip(pts, pts[1:]):
        dl.append(dl[-1] + math.dist(a, b))
    tt = [{"ny": [0.45, 1.01], "ton": j}, {"ny": [-1.01, -0.55], "ton": d}]
    tt += [{"t": [dl[i] / dl[-1] - 1e-4, dl[i] / dl[-1] + 1e-4], "ton": d} for i in rowki if i < len(pts) - 1]
    cz = [loft(S, pts, rr, rr, ton, n=2.0, segm=segm, szer=N, konce=SZP, bez_decymacji=True, tony=tt)]
    ton, j, d = zloto
    dz = 1.0 - zloto_od
    us = [zloto_od + dz * v for v in (0.0, 0.10, 0.13, 0.34, 0.38, 0.62, 0.84, 1.0)]
    ff = (1.18, 1.18, 1.05, 1.02, 0.96, 0.84, 0.48, 0.04)
    rr = [gr(u) * f for u, f in zip(us, ff)]
    pts = [os_(u) for u in us]
    dl = [0.0]
    for a, b in zip(pts, pts[1:]):
        dl.append(dl[-1] + math.dist(a, b))
    cz.append(loft(S, pts, rr, rr, ton, n=2.0, segm=segm, szer=N, konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.35, 1.01], "ton": j}, {"ny": [-1.01, -0.5], "ton": d},
                         *({"t": [dl[i] / dl[-1] - 1e-4, dl[i] / dl[-1] + 1e-4], "ton": t_} for i, t_ in ((0, j), (3, d)))]))
    return cz


def glaz(S, p, r, tony, skala=(1.0, 1.0, 1.0), rot=(0, 0, 0), kier=(0, 0.3, 1), pek=None, ciemny="lc", segm=9, n=6):
    """Obły głaz granitu: tony = (połysk, baza, półcień, cień); `pek` = łamana pęknięcia [(odchylenie, kąt)…] (°) na stronie
    `kier`, z ciemnej wąskiej listwy."""
    j, b, m, d = tony
    cz = [kula(S, p, r, b, skala=skala, rot=rot, segm=segm, n=n, bez_decymacji=True,
               tony=[{"ny": [0.58, 1.01], "ton": j}, {"ny": [-0.45, 0.0], "ton": m}, {"ny": [-1.01, -0.45], "ton": d}])]
    if pek:
        uk = _uklad(kier)
        pts = [_na_kuli(p, r, skala, uk, te, fi, -0.006) for te, fi in pek]
        m = len(pts)
        ww = [0.018 * (0.4 if i in (0, m - 1) else 1.0) for i in range(m)]
        cz.append(loft(S, pts, ww, ww, ciemny, n=2.0, segm=4, szer=uk[0], konce=SZP, bez_decymacji=True))
    return cz


PROFIL_DZWONU = ((0.30, 1.0), (0.52, 0.93), (0.64, 0.76), (0.70, 0.50), (0.76, 0.31), (0.92, 0.17), (1.04, 0.09), (1.0, 0.0))


def dzwon(S, p, h, r, ton="y", jasny="yj", cien="yd", ciemny="yc", segm=14):
    """Duży dzwon: p = wierzch korony, h = wysokość, r = promień kielicha; gruba jasna warga, rowek nad nią, ciemne wnętrze,
    serce. Zwraca (części, na(x, t, wys)) — punkt na przednim płaszczu: x w bok, t = 0 dół … 1 góra."""
    c = (p[0], p[1] - h, p[2])
    prof = [[0.0, 0.16 * h], [r * 0.80, 0.03 * h]] + [[r * a, h * t] for a, t in PROFIL_DZWONU[::-1]] + [[0.0, h]]
    cz = [{"typ": "obrot", "siatka": S, "profil": prof, "srodek": list(c), "segm": segm, "rot": [0, 360.0 / segm / 2, 0], "ton": ton,
           "bez_decymacji": True, "tony": [{"n": [-0.50, 0.30, 0.80, 0.80], "ton": jasny}, {"n": [0.75, -0.2, 0.25, 0.80], "ton": cien},
                                           {"seg": [0, 0], "ton": ciemny}, {"seg": [1, 1], "ton": jasny}, {"seg": [2, 2], "ton": jasny},
                                           {"seg": [4, 4], "ton": cien}, {"seg": [8, 9], "ton": jasny}]},
          kula(S, (c[0], c[1] - 0.01 * h, c[2]), r * 0.30, cien, segm=8, n=4, bez_decymacji=True)]

    def na(x, t, wys=0.0):
        import numpy as np
        tt, aa = [q[1] for q in PROFIL_DZWONU[::-1]], [q[0] * r for q in PROFIL_DZWONU[::-1]]
        a = float(np.interp(t, tt, aa)) * math.cos(math.pi / segm) + wys
        return (c[0] + x, c[1] + t * h, c[2] + math.sqrt(max(0.0, a * a - x * x)))
    return cz, na


def _pas_po(S, O, ob_y, ile, h, gr, wys, ton, tony, od=0.0, do=1.0, falowanie=None, segm=6, n=3.0, konce=SZP):
    """Pasek po obwodzie bryły O (od–do w ułamkach obwodu od środka pleców): h / gr = połowy wysokości i grubości."""
    ob = Obwod(O, ob_y)
    pts = []
    for i in range(ile):
        s = ob.L * (od + (do - od) * i / (ile - 1.0))
        pts.append(ob.punkt(s, wys, ob_y + (falowanie(s / ob.L) if falowanie else 0.0)))
    return loft(S, pts, h, gr, ton, n=n, segm=segm, szer=(0, 1, 0), konce=konce, bez_decymacji=True, tony=tony)


# =========================================================================== DZWONNIK (Wojownik, Góry, epik Lv 48)
# Baran Dzwonnik: kaptur z granitu z liliową wełną w loczkach, wielkie ślimacze rogi ze złotym czubkiem, kremowy kożuch
# wokół twarzy; kirys z granitu z kożuchowym kołnierzem, głazami na barkach i pękniętym dzwonem na czerwonym pasku;
# liliowe łapy z granitową nakładką i brązowym kółkiem; czerwony pas z rogiem w medalionie i dzwonkami; buty-racice.
# Broń: Młot-Taran, tarcza: Zwinięty Róg (bronie_gladkie_gory_wojownik.py). Świeci tylko pęknięcie dzwonu (2FE3EE).
PD = {"a": "647790", "aj": "7F95AC", "ad": "4C4B6C", "am": "566780", "ak": "3A3856", "as": "8FC3D2",               # granit (kaptur, kirys)
      "l": "BAA2CA", "lj": "D8C5E6", "lm": "A28AB8", "ld": "8A709C", "lc": "60466E", "ls": "F3E8F8",   # liliowa wełna, rogi, głazy
      "w": "F8E6C8", "wj": "FFF3DC", "wm": "E9CDA8", "wd": "CBA58A",                                # kremowy kożuch
      "y": "DB9244", "yj": "F2BA64", "yd": "AD6336", "yc": "6E3A2C",                                # brąz, złoto (o ton cieplejsze)
      "r": "BC453E", "rj": "D8635A", "rd": "7E2B33", "rc": "4F1B26",                                # czerwona skóra
      "c": "2B293E", "u": "AA84AE", "n": BLEKIT}
D_ = ZestawEpik("gory_epik_dzwonnik", "Zbroja Dzwonnika", "wojownik", _arkusz("gory_epik_dzwonnik"), PD, BLEKIT, BLEKIT2, uszy="a")
WELNA, KOZUCH = ("lj", "l", "lm", "ld"), ("wj", "w", "wm", "wd")
BRAZ = ("y", "yj", "yd")

KAPTUR_D = dict(   # granitowa skorupa: kropla zwężona do karku, wierzch niski (uszy i wełna wystają)
    Y=[1.84, 1.96, 2.20, 2.55, 2.85, 3.05, 3.20, 3.34, 3.46, 3.56, 3.64, 3.70, 3.75, 3.78],
    A=[0.93, 0.97, 1.01, 1.05, 1.07, 1.07, 1.06, 1.02, 0.94, 0.82, 0.67, 0.49, 0.30, 0.14],
    B=[0.74, 0.79, 0.83, 0.85, 0.865, 0.90, 0.93, 0.935, 0.88, 0.77, 0.62, 0.45, 0.27, 0.12],
    C=[-0.14] * 14, N=[4.6, 4.4, 4.0, 3.6, 3.5, 3.6, 3.8, 3.8, 3.3, 2.9, 2.6, 2.4, 2.2, 2.1], ile=10, gora=0.35)


def dzwonnik_helm():
    """Granitowy kaptur: z tyłu zachodzące płyty, na wierzchu gęsta grzywa z liliowych loczków między i za uszami, ślimacze
    rogi z karbami i złotym czubkiem, kremowy kożuch wokół twarzy i na dolnym rąbku."""
    S = "Helm"
    rnd = random.Random(48)
    O = Oslona(**KAPTUR_D)
    cz = [O.bryla(S, "a", [{"ny": [0.62, 1.01], "ton": "aj"}, {"ny": [-1.01, -0.4], "ton": "ad"},
                           {"kat": [238, 302], "y": [1.7, 3.1], "ton": "c"}], segm=18, konce=SZP)]
    cz.append(loft(S, [(0, y, 0.0) for y in (3.02, 3.34, 3.41, 3.45)], [0.945, 0.945, 0.91, 0.80], [0.845, 0.845, 0.81, 0.70], "a", n=9.0,
                   segm=8, konce=SZP, bez_decymacji=True))
    # granitowe płyty z tyłu i po bokach (dwa rzędy, dół odstaje), dwie na czole pod grzywą
    GR = [("a", "aj", "ad"), ("aj", "as", "a"), ("a", "aj", "ad"), ("am", "a", "ad")]
    cz += rzad_lupka(S, O, 2.00, 2.52, 4, GR, rnd, kat0=-8.0, kat1=188.0, wys=(0.00, 0.085), gr=0.055, wys_bok=(0.0, 0.055), luz=0.0, faza=1)
    cz += rzad_lupka(S, O, 2.40, 2.98, 5, GR, rnd, kat0=-14.0, kat1=194.0, wys=(0.00, 0.080), gr=0.055, wys_bok=(0.0, 0.050), luz=0.0)
    for zn, t in ((1, GR[3]), (-1, GR[0])):
        cz.append(lupek(S, (0.25 * zn, 3.68, 0.34), (0.355 * zn, 3.34, 0.865), _jedn((1.0, 0.0, -0.20 * zn)), 0.345, 0.060, t, zwez=0.80))
    # kożuch: łuk wokół twarzy (pod brodą otwarty) i rąbek z tyłu
    luk = po_lamanej([(1.06, 1.78, 0.50), (1.02, 2.05, 0.575), (1.01, 2.40, 0.60), (1.01, 2.72, 0.63), (0.955, 3.00, 0.71),
                      (0.76, 3.20, 0.82), (0.42, 3.255, 0.880), (0.0, 3.265, 0.895)], symetrycznie=True)
    cz += kozuch(S, luk, 20, 0.165, KOZUCH, rnd, zew=lambda u: _rozn(luk(u), (0.0, 2.45, luk(u)[2])), rzedy=(12.0, 100.0), ile_walu=15,
                 segm=5, guz=0.72)
    ob = Obwod(O, 1.92)
    s0, s1 = ob.s_kata(-16.0), ob.s_kata(196.0)
    dl = (ob.L - s0) + s1
    cz += kozuch(S, lambda u: ob.punkt(s0 + dl * u, 0.0), 13, 0.135, KOZUCH, rnd, rzedy=(-90.0,), przod=lambda u: _rozn((0, 1.92, -0.14), ob.punkt(s0 + dl * u)), guz=1.0,
                 ile_walu=10, segm=5)
    # grzywa z wełny: gęsta poduszka pod spodem, na niej loczki — z przodu dwa, wyżej największe, dalej za uszami do karku
    cz.append(klebek(S, (0.0, 3.62, -0.42), 0.50, ("l", "lm", "ld", "ld"), (1.75, 0.72, 1.0), segm=10, n=5))
    for x, y, z, r, k, o, st in ((0.245, 3.79, 0.27, 0.290, (0.20, 0.35, 1), 1, 150), (-0.27, 3.80, 0.20, 0.270, (-0.25, 0.4, 1), -1, 30),
                                 (0.03, 4.06, -0.06, 0.350, (0.10, 0.35, 1), 1, 200), (0.38, 4.00, -0.44, 0.330, (0.75, 0.45, 0.45), 1, 150),
                                 (-0.40, 4.00, -0.46, 0.335, (-0.75, 0.45, 0.45), -1, 30), (0.0, 3.96, -0.74, 0.340, (0.0, 0.40, -1), -1, 100),
                                 (0.82, 3.68, -0.60, 0.310, (0.90, 0.25, 0.10), 1, 150), (-0.84, 3.68, -0.58, 0.325, (-0.9, 0.25, 0.10), -1, 30),
                                 (0.48, 3.62, -0.92, 0.310, (0.35, 0.25, -1), 1, 150), (-0.48, 3.60, -0.94, 0.310, (-0.35, 0.25, -1), -1, 40),
                                 (0.0, 3.42, -1.04, 0.310, (0.0, 0.15, -1), 1, 170), (0.96, 3.32, -0.68, 0.270, None, 1, 0),
                                 (-0.98, 3.32, -0.66, 0.275, None, 1, 0), (0.55, 3.18, -1.00, 0.265, None, -1, 40),
                                 (-0.55, 3.17, -1.02, 0.265, None, 1, 150)):
        if k and z > -0.1:                                            # trzy z przodu: gładsze, z pełnym zawijasem
            cz += loczek(S, (x, y, z), r, WELNA, k, obr=o, start=st, ile=17, segm=11, n=6)
        elif k and y > 3.65:
            cz += loczek(S, (x, y, z), r, WELNA, k, obr=o, start=st, ile=12, segm=9, n=5, zwoje=1.2)
        else:
            cz.append(klebek(S, (x, y, z), r, WELNA, segm=8, n=5))
    # rogi: skręt w płaszczyźnie zwróconej na zewnątrz i do przodu (widać go z przodu i z boku), złoty czubek hakiem w górę
    # 22.12: o 15% mniejsze, wyżej i cofnięte — zwisały nad łapami i wchodził w nie młot (0,19) i tarcza (0,18; bron_w_zbroi.py)
    rog = rog_slimaka(S, (1.38, 2.92, -0.16), (0.80, 0.0, 0.60), (-0.60, 0.0, 0.80), (0.323, 0.400), (108.0, 442.0), (0.208, 0.128),
                      ("l", "lj", "ld"), BRAZ, dryf=(-0.068, 0.221), wejscie=((0.97, 3.11, -0.19),), karby=6, zloto_od=0.60, segm=8)
    cz += rog + [lustro(c) for c in rog]
    return D_.rzecz("helm", "Hełm ze Ślimaczymi Rogami", "Bellhorn Ram Helm", _pole(0), {S: _s("Head", 6000)}, cz, {}, {}, "",
                    uszy={"kolor": PD["a"], "srodek": PD["u"]}, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


# --------------------------------------------------------------------------- klata
KIRYS_D = dict(Y=[0.86, 0.96, 1.12, 1.32, 1.52, 1.70, 1.87], A=[0.845, 0.850, 0.850, 0.850, 0.845, 0.82, 0.70],
               B=[0.735, 0.722, 0.738, 0.762, 0.750, 0.70, 0.58], C=[0.0, 0.0, 0.022, 0.048, 0.045, 0.03, 0.0],   # brzuch z przodu, plecy płaskie
               N=[5.6, 5.4, 4.8, 4.0, 3.6, 3.5, 3.4], ile=9)
SPD = "Swiec_Pekniecie"


def dzwonnik_klata():
    """Pękaty kirys z granitu z grubym rantem, wielki kołnierz z kożucha, czerwony pasek z pękniętym dzwonem (świeci
    pęknięcie), na barkach głazy liliowego granitu."""
    S, SN = "Klata", "Naramiennik"
    rnd = random.Random(12)
    O = Oslona(**KIRYS_D)
    cz = [O.bryla(S, "a", [{"ny": [0.35, 1.01], "ton": "aj"}, {"kat": [312, 345], "ton": "am"}, {"kat": [195, 214], "ton": "aj"},
                           {"ny": [-1.01, -0.22], "ton": "am"}, {"ny": [-1.01, -0.6], "ton": "ad"}], segm=24, konce=SZP)]
    cz.append(loft(S, [(0, y, 0) for y in (0.865, 0.885, 0.975, 0.995)], [0.850, 0.880, 0.880, 0.850], [0.745, 0.785, 0.785, 0.755], "a",
                   n=5.6, segm=24, konce=SZP, bez_decymacji=True, tony=[{"y": [0.98, 1.1], "ton": "as"}, {"ny": [0.4, 1.01], "ton": "as"},
                                                                       {"kat": [312, 345], "ton": "am"}, {"ny": [-1.01, -0.4], "ton": "ad"}]))
    # szew pod dzwonem, dziobki w granicie, połysk
    cz.append(loft(S, [_przod(O, x, y, 0.002) for x, y in ((0.035, 1.20), (0.045, 1.10), (0.030, 0.99))], 0.013, 0.012, "ak", n=2.0, segm=4,
                   konce=SZP, bez_decymacji=True))
    for x, y, dx, dy in ((-0.52, 1.13, 0.06, -0.05), (-0.40, 1.08, 0.05, -0.05), (0.50, 1.10, 0.07, 0.05)):
        cz.append(loft(S, [_przod(O, x, y, 0.004), _przod(O, x + dx, y + dy, 0.004)], [0.015, 0.006], 0.010, "ak", n=2.0, segm=4, konce=SZP,
                       bez_decymacji=True))
    q = _przod(O, -0.38, 1.40, 0.0)
    cz.append(zajaczek(S, q, _rozn(_przod(O, -0.38, 1.40, 0.1), q), 0.075, 0.052, "as", obrot=25))
    # plecy: szew środkowy i dwie poziome fugi płyt
    cz.append(loft(S, [_przod(O, 0.0, y, 0.004, tyl=True) for y in (1.02, 1.25, 1.55)], 0.018, 0.016, "ak", n=2.0, segm=4, konce=SZP,
                   bez_decymacji=True))
    for x0, x1, y in ((0.0, 0.76, 1.30), (0.0, -0.76, 1.20)):
        cz.append(loft(S, [_przod(O, x0 + (x1 - x0) * i / 3.0, y, 0.004, tyl=True) for i in range(4)], 0.016, 0.014, "ak", n=2.0, segm=4,
                       szer=(0, 1, 0), konce=SZP, bez_decymacji=True))
    # czerwony pasek pod kołnierzem, na nim dzwon na uchu
    pas = lambda x: 1.545 + 0.19 * (abs(x) / 0.66) ** 1.6                                            # noqa: E731
    cz.append(loft(S, [_przod(O, x, pas(x), 0.022) for x in (-0.66, -0.52, -0.36, -0.18, 0.0, 0.18, 0.36, 0.52, 0.66)], 0.072, 0.036, "r",
                   n=3.4, segm=8, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"kat": [0, 90], "ton": "rj"}, {"kat": [135, 225], "ton": "rd"}, {"kat": [270, 315], "ton": "rj"}]))
    ZB = O.punkt(270, 1.30)[2] + 0.180                                 # oś dzwonu
    cz.append(loft(S, [(0.0, 1.635, ZB - 0.17), (0.0, 1.655, ZB - 0.10), (0.0, 1.610, ZB - 0.030), (0.0, 1.53, ZB)], [0.050, 0.052, 0.050, 0.045],
                   0.028, "y", n=2.6, segm=8, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.2, 1.01], "ton": "yj"}]))
    DZ, na = dzwon(S, (0.0, 1.545, ZB), 0.415, 0.200)
    cz += DZ
    zyg = ((0.020, 0.95), (-0.032, 0.78), (0.040, 0.60), (-0.014, 0.40), (0.052, 0.235), (0.028, 0.10), (0.036, 0.0))
    cz.append(loft(S, [na(x, t, 0.002) for x, t in zyg], [0.022, 0.034, 0.036, 0.038, 0.040, 0.038, 0.030], 0.012, "yc", n=2.0, segm=4,
                   szer=(1, 0, 0), konce=SZP, bez_decymacji=True))
    cz.append(loft(SPD, [na(x, t, 0.012) for x, t in zyg], [0.010, 0.020, 0.022, 0.023, 0.025, 0.024, 0.016], 0.014, "n", n=2.0, segm=4,
                   szer=(1, 0, 0), konce=SZP, bez_decymacji=True))
    # kołnierz z kożucha: dwa zlane wałki, z przodu rozchylony
    gora = po_lamanej([(0.17, 1.60, 0.86), (0.40, 1.70, 0.86), (0.68, 1.80, 0.72), (0.90, 1.86, 0.36), (0.95, 1.88, -0.06), (0.80, 1.88, -0.48),
                       (0.46, 1.88, -0.71), (0.0, 1.88, -0.77)], symetrycznie=True)
    dol = po_lamanej([(0.27, 1.53, 0.84), (0.55, 1.62, 0.82), (0.84, 1.70, 0.60), (0.98, 1.72, 0.20), (0.97, 1.72, -0.22), (0.76, 1.71, -0.58),
                      (0.42, 1.70, -0.74), (0.0, 1.69, -0.78)], symetrycznie=True)
    na_zew = lambda k: (lambda u: _jedn((k(u)[0], 0.0, k(u)[2] * 1.15)))                                 # noqa: E731
    cz += kozuch(S, gora, 23, 0.200, KOZUCH, rnd, zew=lambda u: (0, 1, 0), przod=na_zew(gora), rzedy=(25.0, 95.0), ile_walu=19, guz=0.62)
    # z tyłu dolny wałek cieńszy i bliżej pleców — za nim kołysze się kita elfa
    cz += kozuch(S, dol, 24, lambda u: 0.160 - 0.040 * max(0.0, 1.0 - abs(u - 0.5) / 0.22), KOZUCH, rnd, zew=lambda u: (0, -1, 0), przod=na_zew(dol), rzedy=(55.0,), ile_walu=17, guz=0.78)
    # --- bark: krótki granitowy rękaw i kiść głazów (idzie za ręką; prawy = obrót o 180°)
    R = OslonaX(0.86, Y=[1.36, 1.44, 1.62, 1.80, 1.90], A=[0.350, 0.362, 0.365, 0.35, 0.28], B=[0.350, 0.362, 0.365, 0.35, 0.28], C=[0.0] * 5,
                N=[3.0] * 5, ile=5)
    cz.append(R.bryla(SN, "a", [{"ny": [-1.01, -0.4], "ton": "c"}, {"y": [1.30, 1.45], "ton": "aj"}], segm=14, konce=SZP))
    GL = ("lj", "l", "lm", "ld")
    pg = ((58, 200), (30, 190), (22, 100), (40, 40), (64, 20))
    pt = ((60, 60), (34, 40), (26, 300), (52, 270))
    for x, y, z, r, k, pk, sk in ((1.08, 1.890, 0.0, 0.235, (0.5, 0.8, 0.35), pg, (1.10, 0.80, 1.12)), (1.41, 1.83, 0.0, 0.265, (1, 0.3, 0), pt, (1.0, 0.95, 1.05)),
                                  (1.19, 1.74, 0.300, 0.232, (0.6, 0.35, 1), pg, (1.05, 0.92, 1.0)), (1.19, 1.74, -0.300, 0.232, (0.6, 0.35, -1), pg, (1.05, 0.92, 1.0)),
                                  (0.90, 1.75, 0.355, 0.195, (0, 0.3, 1), pt, (1.08, 1.0, 0.9)), (0.90, 1.75, -0.355, 0.195, (0, 0.3, -1), pt, (1.08, 1.0, 0.9)),
                                  (1.04, 1.575, 0.345, 0.180, (0.3, 0, 1), None, (1.05, 0.95, 0.9)), (1.04, 1.575, -0.345, 0.180, (0.3, 0, -1), None, (1.05, 0.95, 0.9)),
                                  (1.32, 1.565, 0.155, 0.190, (1, 0, 0.5), pt, (0.95, 0.95, 1.05)), (1.32, 1.565, -0.155, 0.190, (1, 0, -0.5), pt, (0.95, 0.95, 1.05))):
        cz += glaz(SN, (x, y, z), r, GL, sk, kier=k, pek=pk)
    for zn in (1, -1):
        for x, y, z, r in ((1.19, 1.74, 0.300, 0.232), (0.90, 1.75, 0.355, 0.195)):
            uk = _uklad((-0.15 if zn > 0 else 0.15, 0.45, zn))
            p = _na_kuli((x, y, z * zn), r, (1, 0.95, 1), uk, 14.0, 120.0, -0.006)
            cz.append(zajaczek(SN, p, _rozn(p, (x, y, z * zn)), 0.040, 0.028, "ls", obrot=20.0, segm=6))
    return D_.rzecz("klata", "Granitowy Kirys z Dzwonem", "Bellhorn Granite Plate", _pole(1),
                    {S: _s("UpperTorso", 5300), SN: _s("LeftUpperArm", 1700, para="y180"), SPD: _s("UpperTorso", 100, BLEKIT)}, cz,
                    {"Efekt_Iskry": na(0.02, 0.5, 0.12)}, {SPD: {"neon": BLEKIT, "puls": 0.5}}, "puls",
                    zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"])


def _mankiet_kozuch(S, X, y, R, r, ile, rnd, faza):
    """Kożuchowy mankiet dookoła łapy albo cholewy o osi x = X: wałek i dwa rzędy guzków."""
    def os_(u):
        k = 2 * math.pi * u + faza
        return (math.cos(k), 0.0, math.sin(k))
    return kozuch(S, lambda u: _dod((X, y, 0.0), os_(u), R), ile, r, KOZUCH, rnd, zew=lambda u: (0, 1, 0), przod=os_, rzedy=(50.0, 125.0),
                  zamkniety=True, guz=0.70)


# --------------------------------------------------------------------------- rękawice
def dzwonnik_rekawice():
    """Liliowe łapy z granitu: trzy pękate palce i kciuk, granitowa nakładka na grzbiecie dłoni, brązowy pasek z kółkiem,
    mankiet z kożucha."""
    S = "Rekawica"
    rnd = random.Random(3)
    cz = [loft(S, [(RX, y, 0.0) for y in (0.57, 0.66, 0.80, 0.90, 1.02, 1.12)], [0.22, 0.315, 0.345, 0.335, 0.300, 0.25],
               [0.22, 0.305, 0.335, 0.325, 0.300, 0.25], "a", n=2.5, segm=18, ile=7, konce=SZP, bez_decymacji=True,
               tony=[{"kat": [195, 225], "ton": "aj"}, {"kat": [315, 345], "ton": "ad"}, {"y": [0.5, 0.835], "ton": "l"}, {"y": [0.5, 0.68], "ton": "lm"},
                     {"ny": [-1.01, -0.6], "ton": "ld"}])]
    for dx, r, y, z in ((-0.205, 0.140, 0.685, 0.200), (0.0, 0.152, 0.660, 0.235), (0.205, 0.140, 0.685, 0.200)):
        p, sk = (RX + dx, y, z), (0.98, 1.36, 1.05)
        cz.append(klebek(S, p, r, ("lj", "l", "lm", "ld"), sk, segm=12, n=7))
        cz.append(polysk(S, p, r, sk, (-0.40, -0.05, 1.0), 46, 0.022, "ls", ile=4))
    for zn in (1, -1):                                               # kciuk (ta sama siatka na obu łapach)
        cz.append(klebek(S, (RX + 0.325 * zn, 0.80, 0.07), 0.130, ("lj", "l", "lm", "ld"), (0.80, 1.20, 1.0), segm=10, n=6))
    # nakładka: gruby jęzor granitu na grzbiecie dłoni, zaokrąglony nad palcami
    cz.append(loft(S, [(RX, 1.05, 0.290), (RX, 0.95, 0.325), (RX, 0.84, 0.352), (RX, 0.775, 0.358), (RX, 0.735, 0.350)],
                   [0.205, 0.215, 0.205, 0.160, 0.075], [0.034, 0.040, 0.044, 0.040, 0.024], "a", n=3.0, segm=10, szer=(1, 0, 0), konce=SZP,
                   bez_decymacji=True, tony=[{"kat": [0, 36], "ton": "ad"}, {"kat": [144, 180], "ton": "aj"}, {"kat": [180, 216], "ton": "aj"},
                                             {"t": [0.70, 1.01], "ton": "aj"}]))
    # brązowy pasek dookoła nadgarstka i kółko z przodu
    G = OslonaX(RX, Y=[0.90, 1.02, 1.12], A=[0.338, 0.318, 0.29], B=[0.338, 0.318, 0.29], C=[0.0] * 3, N=[2.4] * 3, ile=3)
    cz.append(_pas_po(S, G, 0.955, 19, 0.034, 0.022, 0.012, "y", [{"kat": [0, 90], "ton": "yj"}, {"kat": [90, 180], "ton": "yd"}],
                      falowanie=lambda u: -0.030 * math.cos(2 * math.pi * u) * -1.0))
    k0 = (RX, 0.925, 0.400)
    pts = [(k0[0] + math.cos(2 * math.pi * i / 14.0) * 0.088, k0[1] + math.sin(2 * math.pi * i / 14.0) * 0.088, k0[2]) for i in range(15)]
    cz.append(loft(S, pts, 0.030, 0.026, "y", n=2.2, segm=6, szer=(0, 0, 1), konce=SZP, bez_decymacji=True,
                   tony=[{"n": [-0.35, 0.65, 0.60, 0.72], "ton": "yj"}, {"n": [0.35, -0.80, 0.1, 0.72], "ton": "yd"}]))
    cz.append(loft(S, [(k0[0], k0[1], 0.33), (k0[0], k0[1], 0.388)], 0.075, 0.075, "ad", n=2.0, segm=12, szer=(1, 0, 0), konce=SZP,
                   bez_decymacji=True))
    cz += _mankiet_kozuch(S, RX, 1.125, 0.285, 0.105, 10, rnd, 0.3)
    return D_.rzecz("rekawice", "Granitowe Łapy z Brązowym Kółkiem", "Bellhorn Granite Paws", _pole(2), {S: _s("LeftHand", 2400, para="x")}, cz,
                    {}, {}, "", zakrywa=SZ.DLONIE_ZAKRYWA)


# --------------------------------------------------------------------------- pas
def dzwonnik_pas():
    """Szeroki czerwony pas z rantami, z przodu brązowy medalion ze zwiniętym rogiem, na skórzanych pętlach trzy dzwonki —
    każdy kołysze się osobno."""
    S = "Pas"
    Y0, YS, Y1 = 0.665, 0.77, 0.875
    CZ = SZ.Pas.CZ
    ys = (Y0, Y0 + 0.012, Y0 + 0.040, Y0 + 0.048, Y1 - 0.048, Y1 - 0.040, Y1 - 0.012, Y1)
    da = (0.0, 0.022, 0.022, 0.0, 0.0, 0.022, 0.022, 0.0)
    cz = [loft(S, [(0, y, CZ) for y in ys], [0.838 + v for v in da], [0.728 + v for v in da], "r", n=6.0, segm=30, konce=SZP,
               bez_decymacji=True, tony=[{"kat": [312, 344], "ton": "rd"}, {"y": [Y1 - 0.042, Y1 - 0.010], "ton": "rj"},
                                         {"y": [Y0 + 0.010, Y0 + 0.042], "ton": "rd"}, {"ny": [0.97, 1.01], "ton": "rc"}, {"ny": [-1.01, -0.6], "ton": "rc"}])]
    # medalion: obręcz, ciemna tarcza, zwinięty róg z karbami
    z0, RM = CZ + 0.72, 0.225
    cz.append(loft(S, [(0, YS, z0 + z) for z in (0.0, 0.085, 0.10)], [RM, RM, RM * 0.9], [RM, RM, RM * 0.9], "yc", n=2.0, segm=16, szer=(1, 0, 0),
                   konce=SZP, bez_decymacji=True))
    pts = [(math.cos(2 * math.pi * i / 18.0) * RM, YS + math.sin(2 * math.pi * i / 18.0) * RM, z0 + 0.085) for i in range(19)]
    cz.append(loft(S, pts, 0.066, 0.038, "y", n=2.6, segm=7, szer=(0, 0, 1), konce=SZP, bez_decymacji=True,
                   tony=[{"n": [-0.35, 0.65, 0.60, 0.72], "ton": "yj"}, {"n": [0.35, -0.80, 0.1, 0.70], "ton": "yd"}]))
    ile, pts, rr = 23, [], []
    for i in range(ile):
        u = i / (ile - 1.0)
        k, q = math.radians(-112.0 + 560.0 * u ** 0.85), 0.128 * (1.0 - u) + 0.010 * u
        pts.append((math.cos(k) * q, YS + math.sin(k) * q, z0 + 0.105 + 0.045 * u))
        rr.append((0.056 - 0.026 * u) * ((0.74 if i % 3 == 0 else 1.0) if 0 < i < ile - 1 else 0.55))
    dl = [0.0]
    for a, b in zip(pts, pts[1:]):
        dl.append(dl[-1] + math.dist(a, b))
    cz.append(loft(S, pts, rr, rr, "y", n=2.0, segm=7, szer=(0, 0, 1), konce=("kopula", "kopula"), kopula=0.7, bez_decymacji=True,
                   tony=[{"n": [-0.35, 0.60, 0.70, 0.80], "ton": "yj"}] +
                        [{"t": [dl[i] / dl[-1] - 1e-4, dl[i] / dl[-1] + 1e-4], "ton": "yd"} for i in range(ile - 1) if i % 3 == 2]))
    # pętle i dzwonki: jeden z prawej strony kota, dwa z lewej (przy boku), jak na ikonie
    ob = Obwod(Oslona([0.6, 0.77, 0.95], [0.85] * 3, [0.74] * 3, [CZ] * 3, [6.0] * 3, ile=3), YS)
    siatki = {S: _s("LowerTorso", 1500)}
    for nr, (x, sk) in enumerate(((-0.50, 1.0), (0.42, 1.0), (0.82, 0.88))):
        s = ob.L / 2 + x
        t = ob.styczna(s)
        cz.append(loft(S, [ob.punkt(s, w, y) for w, y in ((-0.01, Y1 + 0.030), (0.045, Y1 + 0.024), (0.066, Y1 - 0.025), (0.068, YS), (0.068, Y0 + 0.02),
                                                          (0.062, Y0 - 0.030))], [0.062, 0.064, 0.064, 0.064, 0.062, 0.050], 0.024, "r", n=3.0, segm=8,
                       szer=t, konce=SZP, bez_decymacji=True, tony=[{"kat": [0, 45], "ton": "rd"}, {"kat": [135, 180], "ton": "rj"},
                                                                    {"t": [0.86, 1.01], "ton": "rd"}, {"ny": [0.5, 1.01], "ton": "rj"}]))
        DN = "Dzwonek%d" % (nr + 1)
        p = ob.punkt(s, 0.120, Y0 - 0.060)
        cz.append(uszko(DN, (p[0], p[1] + 0.008, p[2]), 0.034, 0.015, "y", os_="z", ile=8, segm=5, spl=1.25))
        cz += dzwonek(DN, (p[0], p[1] - 0.018, p[2]), 0.225 * sk, 0.112 * sk, "y", "yj", "yd", "yc", segm=10)
        siatki[DN] = dict(_s("LowerTorso", 260), ruch=ZG.ruch((p[0], p[1] + 0.03, p[2]), (0, 0, 1), kat=5.0, okres=2.3 + 0.35 * nr, faza=0.31 * nr,
                                                              bieg_kat=12.0, bieg_okres=0.62))
    return D_.rzecz("pas", "Pas z Rogiem i Dzwonkami", "Bellhorn Bell Belt", _pole(3), siatki, cz, {}, {}, "", glowna=S,
                    okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


# --------------------------------------------------------------------------- buty
def dzwonnik_buty():
    """Buty-racice: granitowa cholewa z mankietem z kożucha, dwa czerwone paski, stopa rozcięta na dwa palce racicy na
    ciemnej podeszwie."""
    SG, SS = "But_Golen", "But_Stopa"
    rnd = random.Random(9)
    G = OslonaX(BX, Y=[0.13, 0.22, 0.34, 0.46], A=[0.285, 0.272, 0.272, 0.285], B=[0.285, 0.272, 0.272, 0.285], C=[0.0] * 4, N=[3.2] * 4, ile=5)
    cz = [G.bryla(SG, "a", [{"ny": [-1.01, -0.5], "ton": "ad"}, {"kat": [300, 345], "ton": "ad"}, {"kat": [195, 222], "ton": "aj"},
                            {"kat": [70, 110], "ton": "ad"}], segm=18, konce=SZP)]
    cz.append(_pas_po(SG, G, 0.300, 17, 0.040, 0.024, 0.014, "r", [{"kat": [0, 90], "ton": "rj"}, {"kat": [90, 180], "ton": "rd"}]))
    cz += _mankiet_kozuch(SG, BX, 0.470, 0.258, 0.110, 11, rnd, 0.35)
    cz.append(loft(SG, [(BX, 0.50, 0), (BX, 0.535, 0)], [0.22, 0.20], [0.22, 0.20], "wd", n=2.6, segm=12, konce=SZP, bez_decymacji=True))
    # stopa: pękaty but, z przodu rozcięty na dwa tępe palce racicy; pod nimi gruba podeszwa z tym samym rozcięciem
    cz.append(loft(SS, [(BX, 0.13, -0.27), (BX, 0.145, -0.20), (BX, 0.170, 0.02), (BX, 0.185, 0.26), (BX, 0.188, 0.50), (BX, 0.180, 0.64), (BX, 0.17, 0.67)],
                   [0.19, 0.260, 0.275, 0.282, 0.282, 0.268, 0.22], [0.06, 0.105, 0.130, 0.148, 0.150, 0.135, 0.10], "a", n=3.0, segm=16, szer=(1, 0, 0),
                   konce=SZP, bez_decymacji=True, tony=[{"ny": [0.80, 1.01], "ton": "aj"}, {"ny": [-1.01, -0.3], "ton": "am"}]))
    cz.append(loft(SS, [(BX, 0.045, -0.33), (BX, 0.045, -0.28), (BX, 0.045, 0.22), (BX, 0.045, 0.64), (BX, 0.045, 0.70)], [0.21, 0.275, 0.292, 0.290, 0.24], 0.050,
                   "ad", n=3.4, segm=10, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "am"}, {"ny": [-1.01, -0.5], "ton": "ak"}]))
    for zn in (1, -1):
        def x(v):
            return BX + v * zn                                          # noqa: B023
        cz.append(loft(SS, [(x(0.139), 0.186, 0.48), (x(0.141), 0.186, 0.62), (x(0.146), 0.176, 0.75), (x(0.150), 0.160, 0.82)],
                       [0.132, 0.137, 0.126, 0.096], [0.138, 0.144, 0.134, 0.104], "a", n=2.9, segm=12, szer=(1, 0, 0),
                       konce=("szpic", "kopula"), kopula=0.55, bez_decymacji=True,
                       tony=[{"ny": [0.70, 1.01], "ton": "aj"}, {"n": [-zn, 0, 0, 0.75], "ton": "ak"}, {"ny": [-1.01, -0.3], "ton": "ad"}]))
        cz.append(loft(SS, [(x(0.143), 0.045, 0.58), (x(0.146), 0.045, 0.76), (x(0.152), 0.045, 0.85)], [0.143, 0.138, 0.100], 0.050, "ad", n=3.2, segm=10,
                       szer=(1, 0, 0), konce=("szpic", "kopula"), kopula=0.6, bez_decymacji=True,
                       tony=[{"ny": [0.4, 1.01], "ton": "am"}, {"n": [-zn, 0, 0, 0.75], "ton": "ak"}, {"ny": [-1.01, -0.5], "ton": "ak"}]))
        cz.append(zajaczek(SS, (x(0.145) - 0.02, 0.318, 0.68), (0, 1, 0.38), 0.050, 0.030, "as", obrot=12.0, segm=7))
    pts = []
    for i in range(11):                                                 # szeroki czerwony pasek przez podbicie spina oba palce
        k = math.radians(-14 + 208 * i / 10.0)
        c, s_ = math.cos(k), math.sin(k)
        pts.append((BX + 0.300 * math.copysign(abs(c) ** 0.70, c), 0.140 + 0.222 * math.copysign(abs(s_) ** 0.70, s_), 0.400 - 0.05 * s_))
    cz.append(loft(SS, pts, 0.082, 0.034, "r", n=3.2, segm=8, szer=(0, 0, 1), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.55, 1.01], "ton": "rj"}, {"kat": [0, 45], "ton": "rd"}, {"kat": [135, 180], "ton": "rd"}]))
    return D_.rzecz("buty", "Buty-Racice", "Bellhorn Hoof Boots", _pole(4), {SG: _s("LeftLowerLeg", 1400, para="x"), SS: _s("LeftFoot", 1600, para="x")},
                    cz, {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl", zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def zbroja_dzwonnika():
    return D_.zestaw("Wojownik, Góry", [dzwonnik_helm(), dzwonnik_klata(), dzwonnik_rekawice(), dzwonnik_pas(), dzwonnik_buty()])


# =========================================================================== bryły Skalnika i Orła
def luska(S, p_gora, p_dol, szer, pol, gr, tony, segm=6, szpic=0.10):
    """Łuska ze spiczastym dołem (dachówka z łupka, pióro): od p_gora do czubka p_dol, `szer` = kierunek szerokości,
    pol / gr = połowy szerokości i grubości, tony = (baza, jasny bok, cień boku i czubka)."""
    ton, j, d = tony
    pts = [_mies(p_gora, p_dol, u) for u in (0.0, 0.14, 0.60, 0.83, 1.0)]
    return loft(S, pts, [pol * 0.80, pol * 0.95, pol, pol * 0.76, pol * szpic], [gr * 0.5, gr * 0.9, gr, gr * 0.9, gr * 0.35], ton, n=2.6,
                segm=segm, szer=szer, konce=SZP, bez_decymacji=True,
                tony=[{"kat": [120, 180], "ton": j}, {"kat": [0, 60], "ton": d}, {"t": [0.86, 1.01], "ton": d}])


def rzad_lusek(S, O, y0, y1, ile, kolory, rnd, gr=0.035, wys=(0.005, 0.085), zakladka=1.06, faza=0, przes=0.0, luz=0.0, kat0=None, kat1=None,
               pomin=None, segm=6, szpic=0.10):
    """Rząd łusek po bryle O dookoła (albo od kat0 przez plecy do kat1): czubki na y0, góra na y1 pod wyższym rzędem;
    `przes` = przesunięcie rzędu w ułamku łuski (mijanka), `faza` = przesunięcie kolorów."""
    ob, og, od = Obwod(O, (y0 + y1) / 2.0), Obwod(O, y1), Obwod(O, y0)
    s0, dl = 0.0, ob.L
    if kat0 is not None:
        s0 = ob.s_kata(kat0)
        dl = (ob.L - s0) + ob.s_kata(kat1)
    krok, cz = dl / ile, []
    for i in range(ile):
        s = s0 + krok * (i + 0.5 + przes)
        if pomin and pomin(ob.kat(s) % 360.0):
            continue
        g = og.punkt(s * og.L / ob.L, wys[0], y1)
        d = od.punkt(s * od.L / ob.L, wys[1], y0 + rnd.uniform(-luz, luz))
        cz.append(luska(S, g, d, ob.styczna(s), krok * 0.5 * zakladka, gr, kolory[(i + faza) % len(kolory)], segm, szpic))
    return cz


def _na_elips(c, R, x, y, wys=0.0, zn=1.0):
    """(punkt, normalna) na przedniej (zn = 1) stronie elipsoidy o środku c i półosiach R, dla zadanych x i y."""
    u, v = (x - c[0]) / R[0], (y - c[1]) / R[1]
    w = math.sqrt(max(0.0, 1.0 - u * u - v * v))
    n = _jedn((u / R[0], v / R[1], zn * w / R[2]))
    return _dod((x, y, c[2] + zn * R[2] * w), n, wys), n


def plama(S, p, nrm, a, b, ton, obrot=0.0, wys=0.028, segm=10, tony=None):
    """Wypukła owalna łata (brew, oczodół) na powierzchni: jak `zajaczek`, ale z obłym brzegiem — duża płaska tarczka daje w
    kontroli spoczynku fałszywe trafienia daleko od siebie (znak z normalnej najbliższej próbki)."""
    N, A, B = _uklad(nrm)
    k = math.radians(obrot)
    A = _dod(tuple(v * math.cos(k) for v in A), B, math.sin(k))
    f = (1.0, 1.02, 0.84, 0.45)
    return loft(S, [_dod(p, N, v) for v in (-0.045, wys * 0.30, wys * 0.80, wys)], [a * v for v in f], [b * v for v in f], ton, n=2.0, segm=segm, szer=A,
                konce=SZP, bez_decymacji=True, tony=tony or [])


def koniec_chusty(S, p0, p1, w, gr=0.034, tony=("r", "rj", "rd"), nrm=(0, 0, 1), segm=6):
    """Wolny koniec zawiązanej chusty: liść od węzła p0 do szpica p1, z jaśniejszą i ciemniejszą połową."""
    T = _jedn(_rozn(p1, p0))
    A = _jedn(_il(nrm, T))
    pts = [_dod(_mies(p0, p1, u), nrm, gr * q) for u, q in ((0.0, 0.0), (0.34, 0.8), (0.66, 0.7), (1.0, 0.0))]
    return loft(S, pts, [w * 0.40, w * 0.92, w * 0.90, w * 0.06], [gr * 0.9, gr * 1.1, gr, gr * 0.3], tony[0], n=2.0, segm=segm, szer=A, konce=SZP,
                bez_decymacji=True, tony=[{"kat": [120, 180], "ton": tony[1]}, {"kat": [0, 60], "ton": tony[2]}])


def wezel_chusty(S, p, r, tony=("r", "rj", "rd"), segm=10):
    """Węzeł chusty: spłaszczona kula i ukośna zakładka materiału."""
    ton, j, d = tony
    cz = [kula(S, p, r, ton, skala=(1.0, 0.90, 0.80), segm=segm, n=6, bez_decymacji=True,
               tony=[{"ny": [0.55, 1.01], "ton": j}, {"ny": [-1.01, -0.45], "ton": d}])]
    pts = [_dod(p, v) for v in ((-r * 0.85, r * 0.42, r * 0.30), (-r * 0.30, r * 0.28, r * 0.74), (r * 0.35, -r * 0.18, r * 0.76), (r * 0.85, -r * 0.55, r * 0.25))]
    cz.append(loft(S, pts, [r * 0.10, r * 0.24, r * 0.22, r * 0.06], r * 0.13, j, n=2.0, segm=6, szer=(0.35, 0.9, 0.1), konce=SZP, bez_decymacji=True))
    return cz


def pierscien_z(S, c, R, gr_r, gr_z, ton, tony, ile=16, segm=6, ry=None):
    """Obręcz w płaszczyźnie xy (klamra, oko): R = promień (ry = pionowy), gr_r / gr_z = pół grubości w promieniu i w głąb."""
    ry = ry or R
    pts = [(c[0] + math.cos(2 * math.pi * i / ile) * R, c[1] + math.sin(2 * math.pi * i / ile) * ry, c[2]) for i in range(ile + 1)]
    return loft(S, pts, gr_z, gr_r, ton, n=2.4, segm=segm, szer=(0, 0, 1), konce=SZP, bez_decymacji=True, tony=tony)


# =========================================================================== SKALNIK (Zwiadowca, Góry, epik Lv 48)
# Świstak Skalnik: kaptur z jego futra z własnym zaspanym pyszczkiem na czole i kryształowymi zębami nad twarzą kota,
# czerwona chusta; kamizelka z łupkowych dachówek z futrzanym kołnierzem i odznaką ze spiralą; łapy z pazurami jak
# kilofy; brązowy pas z kamienną klamrą, gwizdkiem i liną; buty do kopania ze stalowym noskiem. Broń: Gwiżdżący Łuk
# (bronie_gladkie_gory_luki.py). Świecą tylko spirale na odznace i klamrze (2FE3EE).
PK = {"f": "5E4E50", "fj": "746263", "fd": "483B43", "fc": "302832",                                # futro świstaka
      "m": "BC9C98", "mj": "D6BBB4", "md": "96797A", "z": "332A33",                                 # pyszczek, nos i powieki
      "l": "A195B4", "lj": "C4B9D2", "ld": "78698C", "g": "5A5A6E", "gj": "787A90", "gd": "3E3B50",   # łupek liliowy i grafitowy
      "k": "808AA8", "kj": "ABB6CC", "kd": "575C7A", "kc": "3A3C54", "ks": "CBD5E4",                  # stal i kamień
      "i": "9BDCF5", "ij": "E4F9FF", "id": "5FB2E0",                                                # kryształowe zęby
      "r": "C93F38", "rj": "EA6A58", "rd": "8E2A30",                                                # czerwona chusta
      "b": "8F5F42", "bj": "B5815A", "bd": "673F30", "bc": "42272A",                                # skóra pasa
      "o": "C99E6E", "oj": "E6C494", "od": "94684A",                                                # lina
      "y": "DB9244", "yj": "F6C472", "yd": "AD6336", "yc": "4E2A2A", "c": "3A3040", "u": "4B3A45", "n": BLEKIT}
K_ = ZestawEpik("gory_epik_skalnik", "Strój Skalnika", "zwiadowca", _arkusz("gory_epik_skalnik"), PK, BLEKIT, BLEKIT2, uszy="f")
FUTRO_S = (("f", "fj", "fd"), ("f", "f", "fd"), ("fj", "fj", "fd"), ("f", "fj", "fc"))
LUPKI = (("l", "lj", "ld"), ("g", "gj", "gd"), ("l", "lj", "ld"), ("l", "lj", "ld"), ("g", "gj", "gd"))
SPS = "Swiec_Spirala"
# dół pod pasem jak u yeti, z tyłu o 0,02 studa bliżej ciała (ogon w skoku)
POLA_E = dict(POLA, Y=[0.48, 0.56, 0.66, 0.78, 0.865], B=[0.820, 0.800, 0.758, 0.726, 0.690], C=[-0.014, -0.016, -0.022, -0.028, -0.028])

def skalnik_helm():
    """Kaptur ze świstaka: okrągła głowa z futra, na czole zaspany pyszczek z nosem i policzkami, spod niego zwisają
    kryształowe siekacze i kły, dookoła twarzy futrzany wałek, pod brodą czerwona chusta z węzłem."""
    S = "Helm"
    rnd = random.Random(71)
    O = Oslona(**KAPTUR_YETI)
    cz = [O.bryla(S, "f", [{"kat": [238, 302], "y": [1.7, 3.1], "ton": "c"}, {"ny": [-1.01, -0.6], "ton": "fc"}, {"ny": [0.75, 1.01], "ton": "fj"}],
                  segm=18, konce=SZP)]
    cz.append(loft(S, [(0, y, 0.0) for y in (3.02, 3.34, 3.41, 3.45)], [0.945, 0.945, 0.91, 0.80], [0.845, 0.845, 0.81, 0.70], "f", n=9.0,
                   segm=8, konce=SZP, bez_decymacji=True))
    # futro z tyłu i po bokach: cztery rzędy szerokich, krótkich kosmyków (gładsze niż u yeti)
    for i, (yg, yd, ile, odg) in enumerate(((2.20, 1.56, 9, 0.09), (2.66, 1.98, 10, 0.09), (3.12, 2.44, 10, 0.08), (3.52, 2.88, 9, 0.08))):
        cz += rzad_futra(S, O, yg, yd, ile, FUTRO_S, rnd, kat0=-20.0, kat1=200.0, gr=0.085, odg=odg, szer=1.42, faza=0.5 * (i % 2) - 0.25,
                         segm=6 if i == 0 else 4)
    # głowa świstaka na czole: czoło, dwa policzki, nos, przymknięte oczka z jasną brwią
    GC, GR = (0.0, 3.42, 0.30), (0.66, 0.50, 0.71)
    cz.append(kula(S, GC, 1.0, "f", skala=GR, segm=16, n=9, bez_decymacji=True,
                   tony=[{"ny": [0.72, 1.01], "ton": "fj"}, {"ny": [-1.01, -0.25], "ton": "fd"}]))
    for zn in (1, -1):
        p, sk = (0.180 * zn, 3.355, 0.985), (1.10, 0.82, 0.66)
        cz.append(klebek(S, p, 0.215, ("mj", "m", "m", "md"), sk, segm=12, n=7))
        uk = _uklad((0.35 * zn, 0.10, 1.0))
        for te, fi in ((6, 90), (22, 200 if zn > 0 else -20), (24, 330 if zn > 0 else 210)):       # kropki wąsów
            q = _na_kuli(p, 0.215, sk, uk, te, fi)
            cz.append(zajaczek(S, q, _rozn(q, p), 0.017, 0.017, "md", gr=0.008, segm=5))
        e, n = _na_elips(GC, GR, 0.355 * zn, 3.665)
        cz.append(plama(S, e, n, 0.140, 0.090, "m", obrot=-14.0 * zn, wys=0.034))
        pts = [_na_elips(GC, GR, (0.355 + dx) * zn, 3.638 + dy, 0.028)[0] for dx, dy in ((-0.115, 0.012), (-0.05, -0.016), (0.03, -0.022), (0.11, -0.010))]
        cz.append(loft(S, pts, [0.012, 0.030, 0.030, 0.010], 0.016, "z", n=2.0, segm=5, szer=(0, 1, 0), konce=SZP, bez_decymacji=True))
        for x, y, dx, dy in ((0.56, 3.50, 0.07, -0.03), (0.52, 3.42, 0.07, -0.05)):                 # jasne kreski futra przy policzku
            cz.append(loft(S, [_na_elips(GC, GR, x * zn, y, 0.004)[0], _na_elips(GC, GR, (x + dx) * zn, y + dy, 0.004)[0]], [0.016, 0.004], 0.010, "fj",
                           n=2.0, segm=4, szer=(0, 1, 0), konce=SZP, bez_decymacji=True))
    cz.append(klebek(S, (0.0, 3.515, 1.055), 0.140, ("z", "z", "z", "fc"), (1.10, 0.74, 0.70), segm=10, n=6))
    cz.append(zajaczek(S, (-0.045, 3.585, 1.115), (-0.2, 0.75, 0.7), 0.045, 0.020, "fj", obrot=8.0, segm=6))
    cz.append(loft(S, [(0.0, 3.43, 1.115), (0.0, 3.35, 1.10), (0.0, 3.24, 1.045)], [0.014, 0.016, 0.012], 0.014, "z", n=2.0, segm=4, konce=SZP,
                   bez_decymacji=True))
    for x, y, z, kx, ky, kz, dl, sz in ((0.0, 3.88, 0.22, 0.10, 0.55, -1.0, 0.34, 0.15), (0.20, 3.84, 0.14, 0.45, 0.40, -1.0, 0.36, 0.15),
                                        (-0.20, 3.84, 0.14, -0.45, 0.40, -1.0, 0.36, 0.15)):       # czupryna na ciemieniu
        cz.append(kosmyk(S, (x, y, z), (kx, ky, kz), (0, 1, 0.2), dl, sz, 0.07, FUTRO_S[0], odg=0.08))
    # kryształowe zęby: dwa siekacze między oczami kota, po jednym kle nad skronią
    ZAB = [{"kat": [120, 180], "ton": "ij"}, {"kat": [0, 60], "ton": "id"}, {"kat": [180, 360], "ton": "id"}]
    for zn in (1, -1):
        cz.append(loft(S, [(0.092 * zn, 3.27, 0.970), (0.094 * zn, 3.14, 1.010), (0.092 * zn, 3.02, 1.010), (0.087 * zn, 2.925, 0.990)],
                       [0.070, 0.087, 0.088, 0.072], [0.040, 0.052, 0.044, 0.022], "i", n=2.8, segm=6, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                       tony=ZAB + [{"t": [0.76, 1.01], "ton": "ij"}]))
        cz.append(loft(S, [(0.700 * zn, 3.26, 0.880), (0.745 * zn, 3.12, 0.935), (0.770 * zn, 2.99, 0.930), (0.765 * zn, 2.835, 0.890)],
                       [0.078, 0.084, 0.058, 0.006], [0.055, 0.060, 0.045, 0.006], "i", n=2.2, segm=6, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                       tony=ZAB))
    # futrzany wałek wokół twarzy, na policzkach krótkie kosmyki na zewnątrz
    pts = [_kryza(i / 22.0)[0] for i in range(23)]
    cz.append(loft(S, pts, 0.130, 0.160, "f", n=2.0, segm=8, szer=(0, 0, 1), konce=SZP, bez_decymacji=True,
                   tony=[{"n": [0, 0, -1, 0.3], "ton": "fd"}, {"n": [0, 0.8, 0.6, 0.80], "ton": "fj"}]))
    gora = lambda u: 0.37 < u < 0.63 or u < 0.045 or u > 0.955                                      # noqa: E731

    def zewn(u):
        p, r = _kryza(u)
        return _dod(_dod(p, r, 0.03), (0, 0, 1), 0.03), _dod(r, (0, -0.70 * (1.0 - max(0.0, r[1])), -0.30)), _dod((0, 0, 1), r, 0.5)

    def wierzch(u):
        p, r = _kryza(u)
        return _dod(_dod(p, r, -0.09), (0, 0, 1), 0.085), _dod(r, (0, -0.85, -0.02)), _dod((0, 0, 1), r, 0.1)
    wasy = lambda u: gora(u) or 1.95 < _kryza(u)[0][1] < 2.78                                       # noqa: E731 — wąsy kota zostają na wierzchu
    cz += wieniec_futra(S, zewn, 27, FUTRO_S, rnd, 0.36, 0.145, 0.075, odg=0.05, pomin=gora)
    cz += wieniec_futra(S, wierzch, 24, (FUTRO_S[2], FUTRO_S[0]), rnd, 0.27, 0.085, 0.040, odg=0.05, faza=0.5, pomin=wasy, segm=4)
    # czerwona chusta pod brodą
    ch = po_lamanej([(1.00, 1.80, -0.20), (1.02, 1.72, 0.20), (0.92, 1.645, 0.62), (0.56, 1.590, 0.905), (0.0, 1.575, 0.985)], symetrycznie=True)
    cz.append(loft(S, [ch(i / 16.0) for i in range(17)], 0.100, 0.052, "r", n=2.4, segm=8, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.45, 1.01], "ton": "rj"}, {"ny": [-1.01, -0.45], "ton": "rd"}]))
    pts = []
    for i in range(13):
        q = ch(i / 12.0)
        x, y, z = _dod(q, _jedn((q[0], 0.0, q[2] + 0.2)), 0.050)
        pts.append((x, y - 0.025 + 0.035 * math.sin(i * 1.3), z))
    cz.append(loft(S, pts, 0.014, 0.012, "rd", n=2.0, segm=4, szer=(0, 1, 0), konce=SZP, bez_decymacji=True))
    for zn in (1, -1):
        cz.append(koniec_chusty(S, (0.03 * zn, 1.555, 1.045), (0.285 * zn, 1.235, 1.070), 0.115))
    cz += wezel_chusty(S, (0.0, 1.590, 1.065), 0.128)
    return K_.rzecz("helm", "Kaptur ze Świstaka z Kryształowymi Zębami", "Cragtooth Marmot Hood", _pole(0), {S: _s("Head", 6000)}, cz, {}, {}, "",
                    uszy={"kolor": PK["f"], "srodek": PK["u"]}, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


# --------------------------------------------------------------------------- klata
KAMIZELKA = dict(Y=[0.86, 0.99, 1.20, 1.45, 1.70, 1.88], A=[0.848, 0.82, 0.82, 0.835, 0.835, 0.72],
                 B=[0.735, 0.70, 0.705, 0.72, 0.715, 0.60], C=[0.0] * 6, N=[5.2, 5.2, 4.6, 3.8, 3.6, 3.6], ile=6)


def skalnik_klata():
    """Kamizelka z łupkowych dachówek (liliowe i grafitowe na zmianę, spiczasty dół) i pas dachówek pod pasem, futrzany
    kołnierz, czerwona chusta, kamienna odznaka ze świecącą spiralą; na barkach daszek z łupka na kamiennej obwódce."""
    S, SD, SN = "Klata", "Poly", "Naramiennik"
    rnd = random.Random(40)
    O = Oslona(**KAMIZELKA)
    cz = [O.bryla(S, "gd", [{"ny": [0.45, 1.01], "ton": "f"}], segm=18, konce=SZP)]
    for i, (yd, yg) in enumerate(((0.915, 1.22), (1.115, 1.43), (1.320, 1.64))):       # dół nad pasem, żeby pas było widać
        cz += rzad_lusek(S, O, yd, yg, 14, LUPKI, rnd, faza=2 * i, przes=0.5 * (i % 2), luz=0.012, wys=(0.004, (0.052, 0.070, 0.080)[i]))
    # futrzany kołnierz z klapami do węzła
    KO = Oslona(Y=[1.36, 1.58, 1.78, 1.92, 1.99], A=[0.90, 0.89, 0.85, 0.72, 0.56], B=[0.79, 0.78, 0.73, 0.60, 0.46], C=[0.0] * 5,
                N=[3.2, 3.2, 3.0, 2.8, 2.6], ile=5)
    cz += rzad_futra(S, KO, 1.95, 1.50, 15, FUTRO_S, rnd, gr=0.080, odg=0.08, szer=1.45)
    for zn in (1, -1):
        for x, y, dl in ((0.44, 1.70, 0.34), (0.26, 1.64, 0.26)):
            cz.append(kosmyk(S, _przod(KO, x * zn, y, 0.0), (-0.75 * zn, -1.0, 0.10), (0, 0, 1), dl, 0.135, 0.070, FUTRO_S[2], odg=0.06))
    # chusta: krótki pas spod kołnierza, węzeł i dwa długie końce
    cz.append(loft(S, [_przod(O, x, 1.545 + 0.16 * abs(x) / 0.55, 0.115) for x in (-0.55, -0.30, 0.0, 0.30, 0.55)], 0.062, 0.040, "r", n=2.2, segm=6,
                   szer=(0, 1, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "rj"}, {"ny": [-1.01, -0.4], "ton": "rd"}]))
    for zn in (1, -1):
        cz.append(koniec_chusty(S, (0.025 * zn, 1.51, 0.905), (0.170 * zn, 1.075, 0.905), 0.115))
    cz += wezel_chusty(S, (0.0, 1.535, 0.915), 0.105, segm=9)
    # odznaka na lewej piersi
    q = _przod(O, 0.485, 1.315, 0.0)
    nr = _jedn(_rozn(_przod(O, 0.485, 1.315, 0.1), q))
    pl, na = plyta(S, _dod(q, nr, 0.100), nr, (0, 1, 0), 0.170, 0.170, 0.080, ("kd", "kj", "k", "k"), segm=14, wierzch=0.80)
    cz.append(pl)
    cz.append(spirala(SPS, lambda dx, dy: na(dx / 0.170, dy / 0.170, 0.008), 0.008, 0.092, 1.55, 0.020, ile=17, segm=5, zn=-1.0))
    # --- dachówki pod pasem
    P = Oslona(**POLA_E)
    cz.append(P.bryla(SD, "gd", [{"ny": [-1.01, -0.4], "ton": "c"}], segm=20, konce=SZP))
    cz += rzad_lusek(SD, P, 0.385, 0.655, 16, LUPKI, rnd, faza=1, wys=(-0.022, 0.050), luz=0.012)
    # --- bark: futrzany rękawek, kamienna obwódka otworu, na niej daszek z łupka (idzie za ręką; prawy = obrót o 180°)
    R = OslonaX(0.86, Y=[1.36, 1.46, 1.66, 1.82, 1.92], A=[0.345, 0.350, 0.360, 0.350, 0.28], B=[0.345, 0.350, 0.360, 0.350, 0.28], C=[0.0] * 5,
                N=[2.6] * 5, ile=5)
    cz.append(R.bryla(SN, "f", [{"ny": [-1.01, -0.4], "ton": "fc"}], segm=12, konce=SZP))
    cz += rzad_futra(SN, R, 1.52, 1.24, 8, FUTRO_S, rnd, gr=0.060, odg=0.05, szer=1.50, segm=4)
    pts = [(0.90 + 0.400 * math.cos(2 * math.pi * i / 16.0), 1.535, 0.410 * math.sin(2 * math.pi * i / 16.0)) for i in range(17)]
    cz.append(loft(SN, pts, 0.068, 0.050, "k", n=2.6, segm=6, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.4, 1.01], "ton": "kj"}, {"ny": [-1.01, -0.4], "ton": "kd"}]))
    SR, RB = (0.92, 1.56, 0.0), (0.56, 0.42, 0.50)

    def na_barku(te, fi, wys):
        t, f = math.radians(te), math.radians(fi)
        d = (math.cos(t) * math.cos(f), math.sin(t), math.cos(t) * math.sin(f))
        n = _jedn(tuple(d[i] / RB[i] for i in range(3)))
        return _dod(tuple(SR[i] + RB[i] * d[i] for i in range(3)), n, wys), n
    for r, (tg, td, ile, w0, w1, pol) in enumerate(((46, 2, 9, -0.02, 0.055, 0.205), (84, 32, 6, -0.01, 0.070, 0.235))):
        for i in range(ile):
            fi = 360.0 * (i + 0.5 * (r == 0)) / ile
            g, n0 = na_barku(tg, fi, w0)
            d, n1 = na_barku(td, fi, w1)
            cz.append(luska(SN, g, d, _il(_dod(n0, n1), _rozn(d, g)), pol, 0.036, LUPKI[(i * 2 + r) % 5]))
    cz.append(kula(SN, (0.92, 2.02, 0.0), 0.125, "k", skala=(1.0, 0.45, 1.0), segm=9, n=5, bez_decymacji=True,
                   tony=[{"ny": [0.6, 1.01], "ton": "kj"}, {"ny": [-1.01, 0.1], "ton": "kd"}]))
    return K_.rzecz("klata", "Kamizelka z Łupkowych Dachówek", "Cragtooth Shingle Vest", _pole(1),
                    {S: _s("UpperTorso", 4400), SD: _s("LowerTorso", 1300), SN: _s("LeftUpperArm", 1700, para="y180"), SPS: _s("UpperTorso", 220, BLEKIT)}, cz,
                    {"Efekt_Iskry": na(0, 0, 0.12)}, {SPS: {"neon": BLEKIT, "puls": 0.5}}, "puls",
                    zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"])


# --------------------------------------------------------------------------- rękawice
def skalnik_rekawice():
    """Futrzane łapy z trzema stalowymi pazurami jak kilofy i kciukiem, czerwona owijka na nadgarstku skrzyżowana dwoma
    paskami, futrzany mankiet."""
    S = "Rekawica"
    rnd = random.Random(15)
    O = OslonaX(RX, Y=[0.56, 0.63, 0.76, 0.90, 1.00, 1.08, 1.13], A=[0.23, 0.30, 0.318, 0.302, 0.275, 0.272, 0.280],
                B=[0.22, 0.29, 0.322, 0.316, 0.283, 0.277, 0.282], C=[0.0] * 7, N=[2.4] * 7, ile=7)
    cz = [O.bryla(S, "f", [{"ny": [-1.01, -0.45], "ton": "fd"}, {"ny": [0.6, 1.01], "ton": "fc"}, {"kat": [195, 235], "ton": "fj"}], segm=16, konce=SZP)]
    cz += rzad_futra(S, O, 0.95, 0.62, 9, FUTRO_S, rnd, gr=0.050, odg=0.03, szer=1.35, segm=4, pomin=lambda k: 232 < k < 308)
    for dx, y, z, r in ((-0.205, 0.665, 0.215, 0.140), (0.0, 0.640, 0.260, 0.155), (0.205, 0.665, 0.215, 0.140)):
        cz.append(kula(S, (RX + dx, y, z), r, "f", skala=(0.98, 1.15, 1.0), segm=10, n=6, bez_decymacji=True,
                       tony=[{"ny": [0.55, 1.01], "ton": "fj"}, {"ny": [-1.01, -0.35], "ton": "fd"}]))
        cz.append(szpon(S, [(RX + dx, y + 0.015, z + r * 0.45), (RX + dx * 1.04, y - 0.015, z + r * 1.12), (RX + dx * 1.09, y - 0.115, z + r * 1.72),
                            (RX + dx * 1.12, y - 0.275, z + r * 1.92)], [0.104, 0.100, 0.066, 0.008], "k", "kj", "kd", segm=7, szer=(1, 0, 0), ile=5))
    for zn in (1, -1):                                               # kciuk (ta sama siatka na obu łapach)
        cz.append(kula(S, (RX + 0.300 * zn, 0.815, 0.09), 0.115, "f", skala=(0.85, 1.1, 1.0), segm=8, n=5, bez_decymacji=True,
                       tony=[{"ny": [-1.01, -0.2], "ton": "fd"}]))
        cz.append(szpon(S, [(RX + 0.335 * zn, 0.80, 0.12), (RX + 0.405 * zn, 0.745, 0.185), (RX + 0.430 * zn, 0.615, 0.235)], [0.082, 0.070, 0.008],
                        "k", "kj", "kd", segm=6, szer=(0, 0, 1), ile=4))
    cz.append(_pas_po(S, O, 1.030, 17, 0.082, 0.030, 0.012, "r", [{"ny": [0.4, 1.01], "ton": "rj"}, {"ny": [-1.01, -0.4], "ton": "rd"}], n=3.2))
    for zn, t in ((1, "rj"), (-1, "rd")):
        cz.append(_pas_po(S, O, 1.030, 19, 0.020, 0.018, 0.040, t, [], falowanie=lambda u, z=zn: z * 0.044 * math.sin(4 * math.pi * u), segm=4, n=2.0))
    cz += rzad_futra(S, O, 1.115, 1.30, 11, FUTRO_S, rnd, gr=0.060, odg=0.06, szer=1.60, luz=0.7)
    return K_.rzecz("rekawice", "Rękawice-Kilofy", "Cragtooth Pick Claws", _pole(2), {S: _s("LeftHand", 2400, para="x")}, cz, {}, {}, "",
                    zakrywa=SZ.DLONIE_ZAKRYWA)


# --------------------------------------------------------------------------- pas
def skalnik_pas():
    """Brązowy pas ze skóry, kamienna klamra ze świecącą spiralą, dwie stalowe pętle: na jednej wisi złoty gwizdek, na
    drugiej zwój liny (oba kołyszą się osobno)."""
    S, SG, SL = "Pas", "Gwizdek", "Lina"
    Y0, YS, Y1 = 0.665, 0.77, 0.875
    CZ = SZ.Pas.CZ
    cz = [loft(S, [(0, y, CZ) for y in (Y0, Y0 + 0.018, Y0 + 0.045, Y0 + 0.052, Y1 - 0.052, Y1 - 0.045, Y1 - 0.018, Y1)],
               [0.832, 0.862, 0.862, 0.846, 0.846, 0.862, 0.862, 0.832], [0.722, 0.752, 0.752, 0.736, 0.736, 0.752, 0.752, 0.722], "b", n=6.0, segm=28,
               konce=SZP, bez_decymacji=True, tony=[{"y": [Y1 - 0.047, Y1 - 0.015], "ton": "bj"}, {"y": [Y0 + 0.015, Y0 + 0.047], "ton": "bd"},
                                                    {"ny": [0.9, 1.01], "ton": "bc"}, {"ny": [-1.01, -0.3], "ton": "bc"}])]
    ob = Obwod(Oslona([0.6, 0.77, 0.95], [0.85] * 3, [0.74] * 3, [CZ] * 3, [6.0] * 3, ile=3), YS)
    s0 = ob.L / 2.0
    # koniec paska za klamrą i dziurka po drugiej stronie
    cz.append(loft(S, [ob.punkt(s0 + x, 0.016, YS) for x in (0.10, 0.24, 0.36, 0.430)], [0.072, 0.072, 0.070, 0.008], 0.026, "b", n=3.4, segm=8,
                   szer=(0, 1, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.5, 1.01], "ton": "bj"}, {"ny": [-1.01, -0.5], "ton": "bd"}]))
    cz.append(zajaczek(S, ob.punkt(s0 - 0.34, 0.004), (0, 0, 1), 0.030, 0.032, "kj", gr=0.014, segm=7))
    # klamra: kamienna tarcza, obręcz z trzema karbami, wgłębienie i spirala
    z0, RM = CZ + 0.72, 0.205
    cz.append(loft(S, [(0, YS, z0 + z) for z in (0.0, 0.080, 0.095)], [RM, RM, RM * 0.9], [RM, RM, RM * 0.9], "kc", n=2.0, segm=16, szer=(1, 0, 0),
                   konce=SZP, bez_decymacji=True))
    cz.append(pierscien_z(S, (0.0, YS, z0 + 0.080), RM, 0.052, 0.050, "k", [{"n": [-0.35, 0.65, 0.60, 0.72], "ton": "kj"},
                                                                            {"n": [0.35, -0.80, 0.1, 0.70], "ton": "kd"}], ile=18, segm=7))
    for k in (62, 118, 285):
        c, s_ = math.cos(math.radians(k)), math.sin(math.radians(k))
        cz.append(loft(S, [(c * (RM - 0.045), YS + s_ * (RM - 0.045), z0 + 0.120), (c * (RM + 0.045), YS + s_ * (RM + 0.045), z0 + 0.110)], [0.014, 0.018],
                       0.016, "kc", n=2.0, segm=4, szer=(-s_, c, 0), konce=SZP, bez_decymacji=True))
    cz.append(spirala(SPS, lambda dx, dy: (dx, YS + dy, z0 + 0.105), 0.010, 0.118, 1.60, 0.025, ile=19, segm=5, zn=1.0))
    # pętle ze stali
    siatki = {S: _s("LowerTorso", 1700), SPS: _s("LowerTorso", 240, BLEKIT)}
    for x in (-0.50, 0.62):
        s = s0 + x
        cz.append(loft(S, [ob.punkt(s, w, y) for w, y in ((-0.01, Y1 + 0.030), (0.045, Y1 + 0.024), (0.062, Y1 - 0.025), (0.064, YS), (0.064, Y0 + 0.02),
                                                          (0.058, Y0 - 0.035))],
                       [0.060, 0.062, 0.062, 0.062, 0.060, 0.050], 0.024, "k", n=3.0, segm=8, szer=ob.styczna(s), konce=SZP, bez_decymacji=True,
                       tony=[{"kat": [0, 45], "ton": "kd"}, {"kat": [135, 180], "ton": "kj"}, {"t": [0.86, 1.01], "ton": "kd"}, {"ny": [0.5, 1.01], "ton": "kj"}]))
    # gwizdek: kółko, ustnik z ciemną szczeliną, okrągła komora
    x, y, z = ob.punkt(s0 - 0.50, 0.175, Y0 - 0.055)
    cz.append(uszko(SG, (x, y + 0.004, z), 0.044, 0.015, "y", os_="z", ile=10, segm=5, spl=1.15))
    cz.append(loft(SG, [(x, y - 0.045, z), (x, y - 0.060, z), (x, y - 0.270, z), (x, y - 0.285, z)], [0.044, 0.054, 0.054, 0.046], [0.040, 0.050, 0.050, 0.042],
                   "y", n=4.5, segm=8, konce=SZP, bez_decymacji=True, tony=[{"kat": [135, 180], "ton": "yj"}, {"kat": [0, 45], "ton": "yd"},
                                                                            {"ny": [-1.01, -0.4], "ton": "yd"}, {"ny": [0.4, 1.01], "ton": "yj"}]))
    rk = [0.074, 0.086, 0.086, 0.074]
    cz.append(loft(SG, [(x + 0.062, y - 0.120, z + v) for v in (-0.052, -0.044, 0.044, 0.052)], rk, rk, "y", n=2.0, segm=12,
                   szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"n": [-0.3, 0.9, 0.2, 0.75], "ton": "yj"}, {"n": [0.5, -0.8, 0, 0.6], "ton": "yd"}]))
    cz.append(loft(SG, [(x - 0.040, y - 0.128, z + 0.048), (x + 0.030, y - 0.128, z + 0.054)], 0.022, 0.010, "yc", n=3.0, segm=4, szer=(0, 1, 0), konce=SZP,
                   bez_decymacji=True))
    siatki[SG] = dict(_s("LowerTorso", 420), ruch=ZG.ruch((x, y + 0.045, z), (0, 0, 1), kat=5.0, okres=2.4, bieg_kat=12.0, bieg_okres=0.62))
    # zwój liny: dwie i pół pętli w płaszczyźnie boku, na dole wolny koniec
    s = s0 + 0.62
    t, p = ob.styczna(s), ob.punkt(s, 0.150, Y0 - 0.055)
    nz = _jedn(_il(t, (0, 1, 0)))
    if _sk(nz, _rozn(ob.punkt(s, 0.1), ob.punkt(s, 0.0))) < 0:
        nz = tuple(-v for v in nz)
    pts, ile = [], 52
    for i in range(ile):
        u = i / (ile - 1.0)
        k = math.radians(90.0 + 360.0 * 2.55 * u)
        a, b = 0.068 + 0.066 * u, 0.112 + 0.078 * u                  # pętle rosną, więc widać trzy sznury obok siebie
        pts.append(_dod(_dod(_dod(p, t, math.cos(k) * a), (0, 1, 0), -0.030 - b + math.sin(k) * b), nz, -0.020 + 0.040 * u))
    pts += [_dod(pts[-1], (0, -1, 0), 0.035 * j) for j in (1, 2)]
    cz.append(sznur(SL, pts, 0.027, tony=("o", "oj", "od"), segm=5, szer=nz))
    siatki[SL] = dict(_s("LowerTorso", 620), ruch=ZG.ruch((p[0], p[1] + 0.03, p[2]), (0, 0, 1), kat=3.5, okres=2.9, faza=0.4, bieg_kat=9.0, bieg_okres=0.62))
    return K_.rzecz("pas", "Pas z Gwizdkiem", "Cragtooth Whistle Belt", _pole(3), siatki, cz, {"Efekt_Iskry": (0.0, YS, z0 + 0.25)},
                    {SPS: {"neon": BLEKIT, "puls": 0.6}}, "puls", glowna=S, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


# --------------------------------------------------------------------------- buty
def skalnik_buty():
    """Buty do kopania: ciemna cholewa z futrzanym mankietem o postrzępionym brzegu, czerwone sznurowanie na krzyż z oczkami,
    wielki stalowy nosek z trzema pazurami, stalowa pięta i podeszwa."""
    SG, SS = "But_Golen", "But_Stopa"
    rnd = random.Random(27)
    G = OslonaX(BX, Y=[0.13, 0.22, 0.36, 0.50, 0.57], A=[0.285, 0.270, 0.272, 0.285, 0.27], B=[0.285, 0.270, 0.272, 0.285, 0.27], C=[0.0] * 5,
                N=[3.0] * 5, ile=5)
    cz = [G.bryla(SG, "f", [{"ny": [0.5, 1.01], "ton": "c"}, {"ny": [-1.01, -0.4], "ton": "fd"}, {"kat": [235, 345], "ton": "fd"}], segm=18, konce=SZP)]
    cz.append(_pas_po(SG, G, 0.525, 15, 0.060, 0.045, 0.020, "f", [{"ny": [0.3, 1.01], "ton": "fj"}], n=2.2))
    cz += rzad_futra(SG, G, 0.590, 0.395, 11, FUTRO_S, rnd, gr=0.055, odg=0.045, szer=1.45)
    def krzyz(siatka, na_, y, dy, dx):                               # krzyż sznurówki z oczkami po bokach
        for zn in (1, -1):
            pts = [na_(dx * zn * (1 - 2 * u), y + dy * (1 - 2 * u), 0.020 + (0.030 if zn > 0 else 0.012) * math.sin(math.pi * u)) for u in (0.0, 0.3, 0.7, 1.0)]
            cz.append(loft(siatka, pts, 0.024, 0.018, "r", n=2.0, segm=5, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                           tony=[{"ny": [0.4, 1.01], "ton": "rj"}, {"ny": [-1.01, -0.4], "ton": "rd"}]))
            q, q2 = na_(dx * 1.12 * zn, y, 0.002), na_(dx * 1.12 * zn, y, 0.030)
            nr = _jedn(_rozn(q2, q))
            cz.append(loft(siatka, [q, _dod(q, nr, 0.020), _dod(q, nr, 0.014)], [0.032, 0.030, 0.015], [0.032, 0.030, 0.015], "k", n=2.0, segm=7,
                           szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"t": [0.5, 0.95], "ton": "kj"}, {"t": [0.97, 1.01], "ton": "z"}]))
    krzyz(SG, lambda x, y, w: _przod(G, BX + x, y, w), 0.325, 0.040, 0.135)
    # stopa: ciemne futro, stalowy nosek, pięta, podeszwa
    cz.append(loft(SS, [(BX, 0.13, -0.26), (BX, 0.150, -0.18), (BX, 0.170, 0.05), (BX, 0.175, 0.28), (BX, 0.165, 0.50)],
                   [0.19, 0.262, 0.275, 0.280, 0.24], [0.06, 0.110, 0.135, 0.135, 0.10], "f", n=2.8, segm=14, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.75, 1.01], "ton": "fj"}, {"ny": [-1.01, -0.2], "ton": "fd"}]))
    cz.append(loft(SS, [(BX, 0.045, z) for z in (-0.33, -0.28, 0.20, 0.60, 0.76, 0.82)],
                   [0.21, 0.275, 0.295, 0.305, 0.26, 0.17], [0.036, 0.050, 0.050, 0.050, 0.050, 0.036], "kd", n=3.2, segm=10, szer=(1, 0, 0), konce=SZP,
                   bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "k"}, {"ny": [-1.01, -0.5], "ton": "kc"}]))
    NC, NS = (BX, 0.130, 0.510), (0.305, 0.220, 0.330)                 # stalowy nosek
    cz.append(kula(SS, NC, 1.0, "k", skala=NS, segm=16, n=9, bez_decymacji=True, tony=[{"ny": [0.80, 1.01], "ton": "kj"}, {"ny": [-1.01, 0.10], "ton": "kd"}]))

    cz.append(kula(SS, (BX, 0.120, -0.185), 1.0, "k", skala=(0.272, 0.175, 0.165), segm=12, n=6, bez_decymacji=True,
                   tony=[{"ny": [0.55, 1.01], "ton": "kj"}, {"ny": [-1.01, -0.1], "ton": "kd"}]))
    for dx, z0 in ((-0.185, 0.700), (0.0, 0.775), (0.185, 0.700)):
        cz.append(szpon(SS, [(BX + dx, 0.120, z0 - 0.05), (BX + dx * 1.06, 0.135, z0 + 0.075), (BX + dx * 1.10, 0.085, z0 + 0.150), (BX + dx * 1.12, 0.020, z0 + 0.175)],
                        [0.064, 0.066, 0.042, 0.006], "kj", "ks", "k", segm=6, szer=(1, 0, 0), ile=4))
    krzyz(SS, lambda x, y, w: (BX + x, 0.302 - 0.10 * (abs(x) / 0.28) ** 2.5 + w, 0.52 - y), 0.235, 0.040, 0.130)
    return K_.rzecz("buty", "Buty do Kopania", "Cragtooth Digging Boots", _pole(4),
                    {SG: _s("LeftLowerLeg", 1500, para="x"), SS: _s("LeftFoot", 1600, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl", zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def stroj_skalnika():
    return K_.zestaw("Zwiadowca, Góry", [skalnik_helm(), skalnik_klata(), skalnik_rekawice(), skalnik_pas(), skalnik_buty()])


# =========================================================================== ORZEŁ (Mag, Góry, epik Lv 48)
# Orzeł Wichroskrzydły: biały kaptur-głowa z gniewnymi brwiami, świecącymi oczami i wielkim hakowatym dziobem nad twarzą
# kota, z tyłu czub z ciemnych piór; peleryna z ciemnych piór z błękitnymi końcami, puchaty kołnierz, chorągiewki na
# czerwonym sznurku i świecąca spirala; białe łapy ze złotymi pazurami; fioletowy pas ze złotą głową orła i dwoma
# piórami; orle stopy. Broń: Kostur Orła (bronie_gladkie_gory_kostury.py). Świecą oczy na kapturze i spirala (2FE3EE).
PO = {"w": "F1F0FB", "wj": "FFFFFF", "wm": "D8D5EE", "wd": "B2AAD4", "wc": "8B82B2",                 # białe pióra z liliowym cieniem
      "p": "51455F", "pj": "6E6083", "pd": "372E45", "pc": "281F33",                                # ciemne pióra (fiolet mniej niebieski)
      "i": "8FCDEB", "ij": "D6F2FC", "id": "5C9FCB",                                                # błękitne końce
      "y": "F0963A", "yj": "FFC67C", "yd": "C2642B", "yc": "6E3327",                                # dziób, pazury, złoto (o ton cieplejsze)
      "r": "C93F38", "rj": "EA6A58", "rd": "8E2A30", "g": "5E9E4C", "gd": "3F7336", "f": "FFB652", "fd": "D98A34",   # sznurek, chorągiewki
      "v": "5F4276", "vj": "80609A", "vd": "412C54", "vc": "2C1E3C",                                # pas
      "b": "9A6440", "bj": "C08A5C", "bd": "6B4230",                                                # brązowa pętla
      "h": "4B4660", "hj": "918DAC", "hd": "2B2840",                                                # szpony stóp, brwi
      "q": "4FB4CB", "qj": "BDF1F6", "qd": "2F7F9C", "c": "2B2338", "u": "8F84B4", "n": BLEKIT}
O_ = ZestawEpik("gory_epik_orzel", "Szaty Orła", "mag", _arkusz("gory_epik_orzel"), PO, BLEKIT, BLEKIT2, uszy="w")
PUCH_O = (("w", "wj", "wd"), ("wj", "wj", "wd"), ("w", "wj", "wm"), ("w", "w", "wd"))
BIALE = (("w", "wj", "wd"), ("wj", "wj", "wm"), ("w", "w", "wd"))
CIEMNE = (("p", "pj", "pd"), ("p", "pj", "pd"), ("pd", "p", "pc"), ("p", "pj", "pc"))
SOK, SPO = "Swiec_Oczy", "Swiec_Spirala"


def pioro(S, pts, w, gr, szer, tony=("p", "pj", "pd"), koniec=("i", "ij", "id"), segm=6):
    """Pióro po łuku: pts = 5 punktów od nasady do szpica, `szer` = kierunek chorągiewki; dwa ostatnie człony (od trzeciego
    punktu do szpica) w kolorze `koniec` = (baza, jasny, cień); None = pióro jednobarwne."""
    dl = [0.0]
    for a, b in zip(pts, pts[1:]):
        dl.append(dl[-1] + math.dist(a, b))
    tt = [{"kat": [120, 180], "ton": tony[1]}, {"kat": [0, 60], "ton": tony[2]}, {"kat": [180, 360], "ton": tony[2]}]
    if koniec:
        k = [dl[2] / dl[-1] - 1e-3, 1.01]                            # t = początek członu, więc od trzeciego punktu
        tt += [{"t": k, "ton": koniec[0]}, {"t": k, "kat": [120, 180], "ton": koniec[1]}, {"t": k, "kat": [0, 60], "ton": koniec[2]}]
    return loft(S, pts, [w * 0.34, w * 0.92, w, w * 0.62, w * 0.04], [gr * 0.8, gr, gr, gr * 0.8, gr * 0.3], tony[0], n=2.2, segm=segm, szer=szer,
                konce=SZP, bez_decymacji=True, tony=tt)


def rzad_pior(S, O, y0, y1, ile, kolory, gr=0.034, wys=(0.004, 0.075), zakladka=1.08, przes=0.0, konce=None, skok=0.0, pomin=None):
    """Rząd długich piór po bryle O (jak `rzad_lusek`), z błękitnymi końcami `konce` = trójka tonów albo None; `skok` = co
    drugie pióro krótsze o tyle."""
    ob, og, od = Obwod(O, (y0 + y1) / 2.0), Obwod(O, y1), Obwod(O, y0)
    krok, cz = ob.L / ile, []
    for i in range(ile):
        s = krok * (i + 0.5 + przes)
        if pomin and pomin(ob.kat(s) % 360.0):
            continue
        yd = y0 + (skok if i % 2 else 0.0)
        g, d = og.punkt(s * og.L / ob.L, wys[0], y1), od.punkt(s * od.L / ob.L, wys[1] * (1.0 if i % 2 == 0 else 0.82), yd)
        pts = [_mies(g, d, u) for u in (0.0, 0.32, 0.68, 0.84, 1.0)]
        cz.append(pioro(S, pts, krok * 0.5 * zakladka, gr, ob.styczna(s), kolory[i % len(kolory)], konce))
    return cz


def dziob(S, pts, a, b, tony=("y", "yj", "yd"), segm=12, ile=9):
    """Hakowaty dziób: łamana od czoła do czubka, a = pół szerokości, b = pół wysokości; jasny grzbiet, ciemny spód."""
    ton, j, d = tony
    return loft(S, pts, a, b, ton, n=2.2, segm=segm, szer=(1, 0, 0), konce=SZP, ile=ile, bez_decymacji=True,
                tony=[{"kat": [62, 118], "ton": j}, {"kat": [180, 360], "ton": d}])


def orzel_helm():
    """Kaptur-głowa orła: białe pióra, świecące oczy pod ciemnymi brwiami, wielki dziób nad twarzą kota, liliowy rant
    otworu, z tyłu na czubku czub z ciemnych piór z błękitnymi końcami."""
    S = "Helm"
    rnd = random.Random(90)
    O = Oslona(**KAPTUR_D)
    cz = [O.bryla(S, "w", [{"ny": [0.62, 1.01], "ton": "wj"}, {"ny": [-1.01, -0.4], "ton": "wd"}, {"kat": [238, 302], "y": [1.7, 3.1], "ton": "c"}], segm=20,
                  konce=SZP)]
    cz.append(loft(S, [(0, y, 0.0) for y in (3.02, 3.34, 3.41, 3.45)], [0.945, 0.945, 0.91, 0.80], [0.845, 0.845, 0.81, 0.70], "w", n=9.0,
                   segm=8, konce=SZP, bez_decymacji=True, tony=[{"ny": [-1.01, -0.5], "ton": "wd"}]))
    # białe pióra z tyłu i po bokach, w dół coraz dłuższe
    for i, (yd, yg, ile) in enumerate(((1.62, 2.18, 9), (2.00, 2.56, 9), (2.42, 2.96, 9), (2.84, 3.36, 8))):
        cz += rzad_lusek(S, O, yd, yg, ile, BIALE, rnd, gr=0.045, wys=(0.0, 0.080), zakladka=1.10, faza=i, kat0=-22.0 + 6.0 * (i % 2),
                         kat1=202.0 - 6.0 * (i % 2), luz=0.02)
    # czoło orła: gładka bryła, na niej oczodoły, świecące oczy i grube brwi zbiegające się do dzioba
    GC, GR = (0.0, 3.40, 0.26), (0.78, 0.50, 0.70)
    cz.append(kula(S, GC, 1.0, "w", skala=GR, segm=18, n=10, bez_decymacji=True, tony=[{"ny": [0.70, 1.01], "ton": "wj"}, {"ny": [-1.01, -0.30], "ton": "wd"}]))
    for zn in (1, -1):
        def na(x, y, w=0.0):
            return _na_elips(GC, GR, x * zn, y, w)                      # noqa: B023
        e, n = na(0.465, 3.505)
        cz.append(plama(S, e, n, 0.190, 0.115, "h", obrot=20.0 * zn, wys=0.034, segm=12))
        pts = [na(x, y, 0.032)[0] for x, y in ((0.330, 3.455), (0.395, 3.485), (0.480, 3.517), (0.560, 3.540))]
        cz.append(loft(SOK, pts, [0.012, 0.042, 0.050, 0.016], 0.020, "n", n=2.0, segm=8, szer=(0, 1, 0), konce=SZP, bez_decymacji=True))
        pts = [na(x, y, w)[0] for x, y, w in ((0.200, 3.525, 0.020), (0.33, 3.590, 0.045), (0.48, 3.655, 0.050), (0.62, 3.700, 0.035), (0.71, 3.670, 0.005))]
        cz.append(loft(S, pts, [0.030, 0.064, 0.074, 0.058, 0.012], [0.03, 0.060, 0.066, 0.050, 0.012], "h", n=2.4, segm=8, szer=(0, 1, 0), konce=SZP,
                       bez_decymacji=True, tony=[{"ny": [0.45, 1.01], "ton": "hj"}, {"ny": [-1.01, -0.4], "ton": "hd"}]))
        for x, y, dl in ((0.66, 3.33, 0.13), (0.60, 3.24, 0.12)):       # drobne pióra na policzku
            p, n = na(x, y, -0.01)
            cz.append(kosmyk(S, p, (0.35 * zn, -1.0, 0.0), n, dl + 0.06, 0.055, 0.030, BIALE[0], odg=0.05, segm=4))
    # dziób
    cz.append(dziob(S, [(0, 3.475, 0.72), (0, 3.480, 0.92), (0, 3.450, 1.11), (0, 3.350, 1.260), (0, 3.185, 1.315), (0, 3.010, 1.265)],
                    [0.32, 0.310, 0.255, 0.170, 0.086, 0.008], [0.150, 0.185, 0.180, 0.145, 0.090, 0.010]))
    for zn in (1, -1):                                               # kącik dzioba i nozdrze
        cz.append(loft(S, [(0.20 * zn, 3.345, 1.02), (0.325 * zn, 3.350, 0.93), (0.395 * zn, 3.385, 0.80)], [0.050, 0.050, 0.020], [0.050, 0.055, 0.02], "yd", n=2.0, segm=6,
                       szer=(0, 1, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.2, 1.01], "ton": "y"}]))
        cz.append(zajaczek(S, (0.140 * zn, 3.590, 1.075), (0.55 * zn, 0.80, 0.35), 0.040, 0.020, "yc", obrot=25.0 * zn, gr=0.012, segm=7))
    # rant otworu: gruby biały wałek i liliowy pasek od środka; pod brodą schodzi w szpic
    pol = [(0.0, 3.240, 0.880), (0.40, 3.230, 0.860), (0.74, 3.180, 0.810), (0.930, 2.95, 0.720), (1.000, 2.60, 0.630), (1.035, 2.20, 0.600), (0.90, 1.900, 0.680),
           (0.46, 1.745, 0.855), (0.0, 1.665, 0.950)]                                                # styk pod dziobem
    luk = po_lamanej(pol + [(-x, y, z) for x, y, z in pol[::-1][1:]])
    pts = [luk(i / 26.0) for i in range(27)]
    cz.append(loft(S, pts, 0.105, 0.125, "w", n=2.2, segm=8, szer=(0, 0, 1), konce=SZP, bez_decymacji=True,
                   tony=[{"n": [0, 0, -1, 0.3], "ton": "wd"}, {"n": [0, 0, 1, 0.80], "ton": "wm"}]))
    pts = [_dod(_dod(p, _jedn((p[0], p[1] - 2.45, 0.0)), -0.105), (0, 0, 1), 0.030) for p in pts]
    cz.append(loft(S, pts, 0.050, 0.042, "wd", n=2.0, segm=5, szer=(0, 0, 1), konce=SZP, bez_decymacji=True, tony=[{"n": [0, 0, 1, 0.7], "ton": "wd"}]))
    # dolny kołnierz kaptura: szeroka fałda pod brodą, z przodu w szpic
    ch = po_lamanej([(0.98, 1.82, -0.30), (1.04, 1.77, 0.10), (0.98, 1.725, 0.50), (0.62, 1.645, 0.810), (0.0, 1.565, 0.930)], symetrycznie=True)
    cz.append(loft(S, [ch(i / 18.0) for i in range(19)], 0.100, 0.055, "w", n=2.4, segm=8, szer=(0.0, 1.0, -0.25), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.4, 1.01], "ton": "wj"}, {"ny": [-1.01, -0.2], "ton": "wd"}]))
    # czub: pięć piór wachlarzem, wygiętych do tyłu
    for x, kx, dl, w in ((0.02, 0.06, 1.08, 0.165), (0.105, 0.26, 0.80, 0.140), (-0.105, -0.20, 0.94, 0.150), (0.17, 0.50, 0.55, 0.115), (-0.17, -0.46, 0.68, 0.125)):
        p = (x, 3.72, -0.06 - 0.25 * abs(x))
        pts = [p] + [(x + kx * dl * u ** 0.9, 3.72 + dl * uy, p[2] - dl * uz) for u, uy, uz in ((0.33, 0.37, 0.10), (0.66, 0.64, 0.34), (0.83, 0.73, 0.52), (1.0, 0.80, 0.78))]
        cz.append(pioro(S, pts, w, 0.045, (1.0, -0.6 * kx, 0.0), CIEMNE[0], segm=8))
    for zn in (1, -1):                                               # białe pióra przykrywają nasadę czuba
        cz.append(kosmyk(S, (0.13 * zn, 3.80, 0.16), (0.35 * zn, 0.55, -1.0), (0, 1, 0.3), 0.36, 0.15, 0.07, BIALE[1], odg=0.10))
    cz.append(kosmyk(S, (0.0, 3.84, 0.20), (0.0, 0.65, -1.0), (0, 1, 0.3), 0.34, 0.16, 0.07, BIALE[0], odg=0.12))
    return O_.rzecz("helm", "Kaptur Orła z Dziobem", "Galewing Eagle Hood", _pole(0), {S: _s("Head", 6000), SOK: _s("Head", 160, BLEKIT)}, cz,
                    {"Efekt_Iskry": (0.0, 3.50, 1.0)}, {SOK: {"neon": BLEKIT, "puls": 0.4}}, "puls",
                    uszy={"kolor": PO["w"], "srodek": PO["u"]}, okrywa=SZ.GLOWA_OKRYWA, **HELM_KW)


# --------------------------------------------------------------------------- klata
PIERS_O = dict(Y=[0.86, 0.99, 1.20, 1.45, 1.70, 1.88], A=[0.848, 0.825, 0.82, 0.835, 0.835, 0.72],
               B=[0.735, 0.71, 0.705, 0.72, 0.715, 0.60], C=[0.0] * 6, N=[5.2, 5.2, 4.6, 3.8, 3.6, 3.6], ile=6)


def orzel_klata():
    """Szata z piór: dwa rzędy ciemnych piór na piersi, dół i ramiona z długich piór z błękitnymi końcami, puchaty biały
    kołnierz, czerwony sznurek z chorągiewkami i świecąca spirala jako klamra."""
    S, SD, SN = "Klata", "Poly", "Naramiennik"
    rnd = random.Random(61)
    O = Oslona(**PIERS_O)
    cz = [O.bryla(S, "pc", [{"ny": [0.45, 1.01], "ton": "wd"}], segm=18, konce=SZP)]
    cz += rzad_pior(S, O, 0.910, 1.32, 16, CIEMNE, skok=0.030, wys=(0.004, 0.055))
    cz += rzad_pior(S, O, 1.130, 1.60, 16, CIEMNE, przes=0.5, skok=0.035, wys=(0.004, 0.080), pomin=lambda k: abs(k - 270.0) < 5.0)
    # puchaty kołnierz: dwa rzędy białych kosmyków i klapy schodzące do klamry
    KO = Oslona(Y=[1.32, 1.56, 1.78, 1.92, 1.99], A=[0.92, 0.91, 0.86, 0.72, 0.56], B=[0.80, 0.80, 0.74, 0.60, 0.46], C=[0.0] * 5,
                N=[3.2, 3.2, 3.0, 2.8, 2.6], ile=5)
    cz += rzad_futra(S, KO, 1.80, 1.42, 15, PUCH_O, rnd, gr=0.075, odg=0.09, szer=1.45, faza=0.5, pomin=lambda k: abs(k - 270.0) < 12.0)
    cz += rzad_futra(S, KO, 1.97, 1.58, 14, PUCH_O, rnd, gr=0.080, odg=0.10, szer=1.45, pomin=lambda k: abs(k - 270.0) < 44.0)   # przód wolny: broda
    for zn in (1, -1):
        for x, y, dl in ((0.44, 1.66, 0.34), (0.25, 1.57, 0.24)):
            cz.append(kosmyk(S, _przod(KO, x * zn, y, 0.01), (-0.65 * zn, -1.0, 0.10), (0, 0, 1), dl, 0.135, 0.070, PUCH_O[1], odg=0.06))
    # czerwony sznurek pod kołnierzem i sześć chorągiewek
    ys = lambda x: 1.290 + 0.120 * (abs(x) / 0.78) ** 1.3                                          # noqa: E731
    pts = [_przod(O, -0.79 + 1.58 * i / 26.0, ys(-0.79 + 1.58 * i / 26.0), 0.120) for i in range(27)]
    cz.append(sznur(S, pts, 0.034, tony=("r", "rj", "rd"), segm=5))
    for x, t, d in ((0.255, "g", "gd"), (0.445, "r", "rd"), (0.635, "f", "fd"), (-0.255, "g", "gd"), (-0.445, "r", "rd"), (-0.635, "f", "fd")):
        pts = [_przod(O, x * (1.0 + q), ys(x) - v, 0.122) for v, q in ((0.010, 0.0), (0.030, 0.0), (0.190, 0.02))]
        cz.append(loft(S, pts, [0.070, 0.074, 0.006], 0.013, t, n=2.6, segm=4, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"kat": [0, 90], "ton": d}]))
    # klamra: jasny krąg i gruba świecąca spirala
    z0, KY, RK = _przod(O, 0.0, 1.27, 0.0)[2] + 0.165, 1.27, 0.165
    cz.append(loft(S, [(0, KY, z0 + z) for z in (-0.05, 0.035, 0.060)], [RK, RK, RK * 0.86], [RK, RK, RK * 0.86], "q", n=2.0, segm=16, szer=(1, 0, 0), konce=SZP,
                   bez_decymacji=True, tony=[{"t": [0.5, 0.95], "ton": "qj"}, {"t": [-0.1, 0.5], "ton": "qd"}]))
    cz.append(spirala(SPO, lambda dx, dy: (dx, KY + dy, z0 + 0.066), 0.006, 0.112, 1.65, 0.025, ile=19, segm=6, zn=-1.0))
    # --- dół peleryny pod pasem: długie pióra z błękitnymi końcami
    P = Oslona(**POLA_E)
    cz.append(P.bryla(SD, "pc", [], segm=20, konce=SZP))
    cz += rzad_pior(SD, P, 0.335, 0.660, 20, CIEMNE, gr=0.034, wys=(-0.022, 0.065), konce=("i", "ij", "id"), skok=0.055)
    # --- ramiona: rękawek i dwa rzędy piór (idą za ręką; prawy = obrót o 180°)
    R = OslonaX(0.86, Y=[1.36, 1.46, 1.66, 1.82, 1.92], A=[0.345, 0.350, 0.360, 0.350, 0.28], B=[0.345, 0.350, 0.360, 0.350, 0.28], C=[0.0] * 5,
                N=[2.6] * 5, ile=5)
    cz.append(R.bryla(SN, "pc", [], segm=12, konce=SZP))
    SR, RB = (0.92, 1.54, 0.0), (0.56, 0.42, 0.50)

    def na_barku(te, fi, wys):
        t, f = math.radians(te), math.radians(fi)
        d = (math.cos(t) * math.cos(f), math.sin(t), math.cos(t) * math.sin(f))
        n = _jedn(tuple(d[i] / RB[i] for i in range(3)))
        return _dod(tuple(SR[i] + RB[i] * d[i] for i in range(3)), n, wys), n
    for tg, td, ile, w1, pol, kon in ((40, -34, 9, 0.050, 0.205, ("i", "ij", "id")), (86, 14, 7, 0.070, 0.220, None)):
        for i in range(ile):
            fi = 360.0 * (i + 0.5 * (kon is not None)) / ile
            q = [na_barku(tg + (td - (6 if i % 2 else 0) - tg) * u, fi, -0.02 + (w1 + 0.02) * u) for u in (0.0, 0.32, 0.68, 0.84, 1.0)]
            T = _rozn(q[3][0], q[1][0])
            cz.append(pioro(SN, [p for p, _ in q], pol, 0.036, _il(q[2][1], T), CIEMNE[i % 2 * 2], kon))
    return O_.rzecz("klata", "Peleryna z Orlich Piór", "Galewing Feather Mantle", _pole(1),
                    {S: _s("UpperTorso", 4400), SD: _s("LowerTorso", 1400), SN: _s("LeftUpperArm", 1200, para="y180"), SPO: _s("UpperTorso", 280, BLEKIT)}, cz,
                    {"Efekt_Iskry": (0.0, KY, z0 + 0.2)}, {SPO: {"neon": BLEKIT, "puls": 0.6}}, "puls",
                    zakrywa=["UpperTorso"] + SZ.RAMIONA_ZAKRYWA, przechodzi=["^Ogon", "^Futro", "^Rekaw", "^Lata", "^Brzuch"])


# --------------------------------------------------------------------------- rękawice
def orzel_rekawice():
    """Białe puchate łapy ze złotymi szponami, na nadgarstku mankiet z ciemnych piór zwróconych ku palcom."""
    S = "Rekawica"
    rnd = random.Random(5)
    O = OslonaX(RX, Y=[0.56, 0.63, 0.76, 0.90, 1.00, 1.08, 1.13], A=[0.23, 0.30, 0.318, 0.302, 0.278, 0.275, 0.280],
                B=[0.22, 0.29, 0.322, 0.316, 0.287, 0.280, 0.284], C=[0.0] * 7, N=[2.4] * 7, ile=7)
    cz = [O.bryla(S, "w", [{"kat": [195, 235], "ton": "wj"}, {"kat": [310, 350], "ton": "wm"}, {"ny": [-1.01, -0.45], "ton": "wd"}, {"ny": [0.6, 1.01], "ton": "pc"}, {"y": [1.085, 1.30], "ton": "pc"}],
                  segm=16, konce=SZP)]
    cz += rzad_futra(S, O, 0.93, 0.62, 9, PUCH_O, rnd, gr=0.050, odg=0.04, szer=1.35, segm=4, pomin=lambda k: 232 < k < 308)
    for dx, y, z, r in ((-0.205, 0.665, 0.215, 0.142), (0.0, 0.640, 0.260, 0.157), (0.205, 0.665, 0.215, 0.142)):
        cz.append(kula(S, (RX + dx, y, z), r, "w", skala=(0.98, 1.18, 1.0), segm=11, n=7, bez_decymacji=True,
                       tony=[{"ny": [0.55, 1.01], "ton": "wj"}, {"ny": [-0.72, -0.25], "ton": "wm"}, {"ny": [-1.01, -0.72], "ton": "wd"}]))
        cz.append(szpon(S, [(RX + dx, y - 0.005, z + r * 0.55), (RX + dx * 1.04, y - 0.030, z + r * 1.10), (RX + dx * 1.08, y - 0.105, z + r * 1.50),
                            (RX + dx * 1.10, y - 0.225, z + r * 1.58)], [0.086, 0.082, 0.054, 0.007], "y", "yj", "yd", segm=7, szer=(1, 0, 0), ile=5))
    for zn in (1, -1):                                               # kciuk (ta sama siatka na obu łapach)
        cz.append(kula(S, (RX + 0.300 * zn, 0.800, 0.09), 0.115, "w", skala=(0.85, 1.1, 1.0), segm=8, n=5, bez_decymacji=True, tony=[{"ny": [-1.01, -0.2], "ton": "wm"}]))
        cz.append(szpon(S, [(RX + 0.340 * zn, 0.785, 0.12), (RX + 0.400 * zn, 0.735, 0.180), (RX + 0.420 * zn, 0.630, 0.215)], [0.070, 0.060, 0.007], "y", "yj", "yd",
                        segm=6, szer=(0, 0, 1), ile=4))
    cz += rzad_pior(S, O, 0.845, 1.130, 9, CIEMNE, gr=0.030, wys=(0.010, 0.070), zakladka=1.12, skok=0.035)
    cz.append(_pas_po(S, O, 1.130, 15, 0.052, 0.040, 0.018, "p", [{"ny": [0.4, 1.01], "ton": "pj"}, {"ny": [-1.01, -0.4], "ton": "pd"}], n=2.6))
    return O_.rzecz("rekawice", "Białe Łapy ze Złotymi Szponami", "Galewing Talon Gloves", _pole(2), {S: _s("LeftHand", 2400, para="x")}, cz, {}, {}, "",
                    zakrywa=SZ.DLONIE_ZAKRYWA)


# --------------------------------------------------------------------------- pas
def orzel_pas():
    """Fioletowy pas ze złotą głową orła na środku, z brązowej pętli zwisają dwa ciemne pióra z błękitnymi końcami
    (kołyszą się)."""
    S, SP = "Pas", "Piora"
    Y0, YS, Y1 = 0.665, 0.77, 0.875
    CZ = SZ.Pas.CZ
    cz = [loft(S, [(0, y, CZ) for y in (Y0, Y0 + 0.018, Y0 + 0.045, Y0 + 0.052, Y1 - 0.052, Y1 - 0.045, Y1 - 0.018, Y1)],
               [0.832, 0.862, 0.862, 0.848, 0.848, 0.862, 0.862, 0.832], [0.722, 0.752, 0.752, 0.738, 0.738, 0.752, 0.752, 0.722], "v", n=6.0, segm=28,
               konce=SZP, bez_decymacji=True, tony=[{"y": [Y1 - 0.047, Y1 - 0.015], "ton": "vj"}, {"y": [Y0 + 0.015, Y0 + 0.047], "ton": "vd"},
                                                    {"ny": [0.9, 1.01], "ton": "vc"}, {"ny": [-1.01, -0.3], "ton": "vc"}])]
    ob = Obwod(Oslona([0.6, 0.77, 0.95], [0.85] * 3, [0.74] * 3, [CZ] * 3, [6.0] * 3, ile=3), YS)
    s0 = ob.L / 2.0
    cz.append(loft(S, [ob.punkt(s0 + x, 0.018, YS) for x in (0.10, 0.34, 0.50, 0.580)], [0.074, 0.074, 0.072, 0.008], 0.028, "v", n=3.4, segm=8, szer=(0, 1, 0),
                   konce=SZP, bez_decymacji=True, tony=[{"ny": [0.5, 1.01], "ton": "vj"}, {"ny": [-1.01, -0.5], "ton": "vd"}]))
    for x, w in ((0.42, 0.044), (0.68, 0.006)):
        cz.append(zajaczek(S, ob.punkt(s0 + x, w), (0, 0, 1), 0.022, 0.026, "vc", gr=0.012, segm=7))
    # złota głowa orła: czaszka, gniewne brwi, hakowaty dziób
    z0 = CZ + 0.74
    cz.append(kula(S, (0, 0.800, z0 + 0.03), 1.0, "y", skala=(0.215, 0.185, 0.165), segm=14, n=8, bez_decymacji=True,
                   tony=[{"ny": [0.55, 1.01], "ton": "yj"}, {"ny": [-1.01, -0.45], "ton": "yd"}]))
    for zn in (1, -1):
        for x, y, kx, ky, dl in ((0.165, 0.770, 0.45, -1.0, 0.17), (0.085, 0.715, 0.20, -1.0, 0.15)):      # krótka kryza pod policzkami
            cz.append(kosmyk(S, (x * zn, y, z0 + 0.045), (kx * zn, ky, -0.10), (0, 0, 1), dl, 0.055, 0.035, ("y", "yj", "yd"), odg=0.02, segm=4))
        cz.append(loft(S, [(0.035 * zn, 0.822, z0 + 0.195), (0.105 * zn, 0.862, z0 + 0.170), (0.180 * zn, 0.890, z0 + 0.095)], [0.018, 0.030, 0.010], [0.024, 0.032, 0.012],
                       "yj", n=2.0, segm=6, szer=(0, 1, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [-1.01, -0.2], "ton": "yd"}]))
        cz.append(loft(S, [(0.050 * zn, 0.792, z0 + 0.192), (0.150 * zn, 0.832, z0 + 0.140)], [0.018, 0.012], 0.014, "yc", n=2.0, segm=5, szer=(0, 1, 0), konce=SZP,
                       bez_decymacji=True))
    cz.append(dziob(S, [(0, 0.765, z0 + 0.10), (0, 0.762, z0 + 0.20), (0, 0.735, z0 + 0.285), (0, 0.665, z0 + 0.330), (0, 0.575, z0 + 0.315)],
                    [0.125, 0.118, 0.088, 0.050, 0.006], [0.070, 0.082, 0.072, 0.048, 0.007], segm=10, ile=7))
    # brązowa pętla i dwa pióra
    s = s0 - 0.52
    cz.append(loft(S, [ob.punkt(s, w, y) for w, y in ((-0.01, Y1 + 0.030), (0.045, Y1 + 0.024), (0.062, Y1 - 0.025), (0.064, YS), (0.064, Y0 + 0.02), (0.060, Y0 - 0.050))],
                   [0.060, 0.062, 0.062, 0.062, 0.060, 0.048], 0.026, "b", n=3.0, segm=8, szer=ob.styczna(s), konce=SZP, bez_decymacji=True,
                   tony=[{"kat": [0, 45], "ton": "bd"}, {"kat": [135, 180], "ton": "bj"}, {"t": [0.86, 1.01], "ton": "bd"}, {"ny": [0.5, 1.01], "ton": "bj"}]))
    x, y, z = ob.punkt(s, 0.130, Y0 - 0.030)
    for kx, dl, dz in ((-0.34, 0.44, 0.0), (0.16, 0.50, 0.030)):
        pts = [(x + kx * dl * u, y - dl * u, z + dz + 0.020 * math.sin(math.pi * u)) for u in (0.0, 0.30, 0.68, 0.83, 1.0)]
        cz.append(pioro(SP, pts, 0.098, 0.022, _jedn((1.0, kx, 0.0)), CIEMNE[0], segm=8))
        cz.append(loft(SP, [_dod(pts[0], (0, 0, 1), 0.016), _dod(pts[2], (0, 0, 1), 0.024), _dod(pts[3], (0, 0, 1), 0.018)], [0.012, 0.011, 0.004], 0.010, "pj", n=2.0, segm=4,
                       konce=SZP, bez_decymacji=True))
    cz.append(kula(SP, (x, y - 0.005, z + 0.015), 0.052, "b", skala=(1.0, 0.8, 0.9), segm=8, n=5, bez_decymacji=True, tony=[{"ny": [0.3, 1.01], "ton": "bj"}, {"ny": [-1.01, -0.4], "ton": "bd"}]))
    return O_.rzecz("pas", "Pas ze Złotą Głową Orła", "Galewing Eagle Belt", _pole(3),
                    {S: _s("LowerTorso", 2000), SP: dict(_s("LowerTorso", 420), ruch=ZG.ruch((x, y + 0.02, z), (0, 0, 1), kat=5.0, okres=2.7, bieg_kat=12.0, bieg_okres=0.62))},
                    cz, {}, {}, "", glowna=S, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


# --------------------------------------------------------------------------- buty
def orzel_buty():
    """Orle nogi: puchata biała cholewa z postrzępionym brzegiem, czerwony sznurek przy kostce, białe pióra spływające na
    pomarańczową stopę z trzema palcami i grafitowymi szponami."""
    SG, SS = "But_Golen", "But_Stopa"
    rnd = random.Random(44)
    G = OslonaX(BX, Y=[0.13, 0.22, 0.34, 0.48, 0.57], A=[0.275, 0.255, 0.270, 0.292, 0.28], B=[0.275, 0.255, 0.270, 0.292, 0.28], C=[0.0] * 5,
                N=[2.8] * 5, ile=5)
    cz = [G.bryla(SG, "w", [{"ny": [0.5, 1.01], "ton": "wd"}, {"ny": [-1.01, -0.4], "ton": "wd"}, {"kat": [300, 345], "ton": "wm"}], segm=18, konce=SZP)]
    cz += rzad_futra(SG, G, 0.590, 0.330, 10, PUCH_O, rnd, gr=0.055, odg=0.045, szer=1.45)
    pts = [G.punkt(90 + 360.0 * i / 18.0, 0.255, 0.034) for i in range(19)]
    cz.append(sznur(SG, pts, 0.040, segm=5))
    cz += rzad_futra(SG, G, 0.250, 0.075, 10, PUCH_O, rnd, gr=0.045, odg=0.060, szer=1.50, segm=4, pomin=lambda k: 240 < k < 300)
    # stopa: pomarańczowa, trzy palce z kłykciami i szpony; tylny palec
    cz.append(loft(SS, [(BX, 0.10, -0.24), (BX, 0.125, -0.12), (BX, 0.150, 0.10), (BX, 0.150, 0.30), (BX, 0.120, 0.46)],
                   [0.15, 0.225, 0.245, 0.250, 0.20], [0.06, 0.110, 0.140, 0.135, 0.09], "y", n=2.6, segm=14, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.70, 1.01], "ton": "yj"}, {"ny": [-1.01, -0.1], "ton": "yd"}]))
    for dx, z1 in ((-0.195, 0.640), (0.0, 0.715), (0.195, 0.640)):
        cz.append(loft(SS, [(BX + dx * 0.60, 0.130, 0.24), (BX + dx * 0.85, 0.150, 0.42), (BX + dx, 0.120, z1 - 0.10), (BX + dx * 1.04, 0.108, z1)],
                       [0.085, 0.100, 0.096, 0.088], [0.085, 0.112, 0.098, 0.090], "y", n=2.2, segm=10, szer=(1, 0, 0), konce=("szpic", "kopula"), kopula=0.7, bez_decymacji=True,
                       tony=[{"ny": [0.62, 1.01], "ton": "yj"}, {"ny": [-1.01, -0.25], "ton": "yd"}]))
        cz.append(szpon(SS, [(BX + dx * 1.03, 0.120, z1 + 0.030), (BX + dx * 1.07, 0.130, z1 + 0.115), (BX + dx * 1.10, 0.090, z1 + 0.185), (BX + dx * 1.12, 0.015, z1 + 0.210)],
                        [0.062, 0.064, 0.042, 0.006], segm=6, szer=(1, 0, 0), ile=4))
    cz.append(szpon(SS, [(BX, 0.110, -0.20), (BX, 0.105, -0.285), (BX, 0.030, -0.335)], [0.070, 0.056, 0.006], segm=6, szer=(1, 0, 0), ile=4))
    for dx, z, kx, kz, dl in ((-0.13, 0.17, -0.25, 1.0, 0.26), (0.13, 0.17, 0.25, 1.0, 0.26), (0.0, 0.18, 0.0, 1.0, 0.31), (-0.215, 0.10, -0.6, 0.55, 0.24), (0.215, 0.10, 0.6, 0.55, 0.24)):
        cz.append(kosmyk(SS, (BX + dx, 0.265, z), (kx, -0.42, kz), (dx, 0.9, 0.2), dl, 0.100, 0.045, PUCH_O[1 if abs(dx) < 0.1 else 0], odg=0.03))
    return O_.rzecz("buty", "Orle Stopy", "Galewing Talon Boots", _pole(4), {SG: _s("LeftLowerLeg", 1500, para="x"), SS: _s("LeftFoot", 1500, para="x")}, cz,
                    {"Efekt_Smuga0": (BX, 0.02, -0.2), "Efekt_Smuga1": (BX, 0.02, 0.6)}, {}, "pyl", zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def szaty_orla():
    return O_.zestaw("Mag, Góry", [orzel_helm(), orzel_klata(), orzel_rekawice(), orzel_pas(), orzel_buty()])


EPIKI = {"gory_epik_dzwonnik": zbroja_dzwonnika, "gory_epik_skalnik": stroj_skalnika, "gory_epik_orzel": szaty_orla}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in EPIKI.items():
        zg.ZESTAWY[id_] = fn
