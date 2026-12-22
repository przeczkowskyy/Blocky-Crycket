# -*- coding: utf-8 -*-
"""ZBROJE GŁADKIE — zwykłe sety GÓR, Lv 41 (D-319, Karol 21.12.2026: „Robimy modele 3D i budujemy”). Opis zlecenia i
poprzeczka jakości: swiat/postacie/ZLECENIE_GORY.md; bryły z zbroje_gladkie_gory_rzadkie / _epickie / _legendy (importowane).

Ikony: assets/refs/przedmioty_gory/sety/<id>.jpg (pola 900 × 900: hełm, klata, rękawice, pas, buty, broń, tarcza).
Trzech turystów z humorem, prostszych od rzadkich (1–2 motywy na część, bez świecenia i efektów, jedna kołysząca się część):
- Narciarz Żółtodziób (Wojownik): kask z wielkimi tęczowymi goglami, puchówka w przejściu krem → błękit z karnetem na smyczy,
  jednopalczaste rękawice na kolorowym sznurku, nerka i termos (kołysze się), buty narciarskie z klamrami,
- Deskarz (Zwiadowca): czapka uszanka z pomponem i goglami, luźna bluza z kapturem i wzorem, grube rękawice z futerkiem,
  pas z naklejkami i metką (kołysze się), buty snowboardowe,
- Czarodziej Kakao (Mag): wełniana czapka-szpic z pomponem, sweter w gwiazdy z futrzanym kołnierzem, rękawice w warkocze,
  pas z kubkiem kakao i piankami (kołysze się), wełniane skarpety.

Nowe bryły (do użycia w następnych setach — nie zależą od konkretnej zbroi):
- `tr(k)` — trójka tonów (baza, jasny, cień), `pasma(cz, tony)` — ton każdego odcinka loftu osobno (tęcza na gumie, szkle,
  sznurku; przejście kolorów), `walki(szwy, tony)` — kolory wałków puchówki dla `pikowana`,
- `gogle(...)` — gogle z noskiem na skorupie `Skos`: rama, szkło w pionowych pasmach koloru, bliki,
- `nausznik(...)` — zaokrąglony nausznik czapki / kasku z pasmami koloru, `zamek(...)` — zamek błyskawiczny po dowolnej linii,
- `karnet(...)` — plakietka na smyczy (góra z uszami kota i trzy kreski), `torebka(...)` — nerka z klapą i zatrzaskiem,
- `zeby(...)` — ząbkowany szlak (trójkąty wzoru norweskiego) po obwodzie bryły, `kropka(...)` — płaska kropka wzoru,
  `prazki(...)` — pionowe prążki ściągacza, `pompon(...)` — puchaty pompon, `_rowne_katy(K, u, ile)` — równy podział obwodu `Skos`,
- `stopa(...)` — stopa buta z pierścieni [(z, pół szerokości, spód, wierzch)] i `wierzch(x, z)` do pasków w poprzek stopy
  (`pasek_stopy`), `naklejka(...)` — okrągła naklejka ze znakiem (góra, słońce, łapka),
- `Szpic` — skorupa `Skos` z czubkiem przechylonym także w bok, `ObwodSkosu(K, y)` — obwód takiej skorupy z wywołaniem jak `Obwod`
  (te same szlaki na czapce, swetrze i rękawie),
- `zygzak(...)`, `gwiazda(...)` (ośmioramienna, norweska) i `_gwiazdy(...)` (szlak gwiazd z rombami), `przerywana(...)` — ścieg,
- `warkocz(...)` — ścieg warkoczowy V nad V, `kubek(...)` — emaliowany kubek z kakao, piankami i uchem.
Szlaki zamknięte wokół bryły muszą mieć zaślepione końce (SZP): otwarte pierścienie dają fałszywe trafienia w kontroli spoczynku.

Budowa: python -B swiat/postacie/zbroje_gladkie.py wszystko gory_zwykly_narciarz (tak samo _deskarz i _kakao)
"""
import math
import random

from swiat.postacie import zbroje_gladkie as ZG
from swiat.postacie import zbroje_gladkie_szablony as SZ
from swiat.postacie.zbroje_gladkie_gory_epickie import SZP, _pas_po, _uklad, kozuch, po_lamanej
from swiat.postacie.zbroje_gladkie_gory_legendy import (Obwod, Oslona, OslonaX, _arkusz, _dod, _il, _jedn, _mies, _na, _pole, _przejscie, _przod,
                                                        _rozn, _sk, klebek, plyta)
from swiat.postacie.zbroje_gladkie_gory_rzadkie import (KASK, KLATA_KW, Skos, _kolnierz, _pas_skorzany, _petla, blask, lina, oczko, pasek, pikowana,
                                                        ramka)
from swiat.postacie.zbroje_gladkie_legendy import HELM_KW, _s
from swiat.postacie.zbroje_gladkie_pustynia import ZestawZwykly

loft, kula, lustro = ZG.loft, ZG.kula, ZG.lustro
RX, BX = SZ.RX, SZ.BX
TECZA = {"t1": "EC5F6B", "t2": "F78F4C", "t3": "FFC552", "t4": "78D07A", "t5": "53C6E8", "t6": "6F86EA", "t7": "B677E2"}
KOLEJ_TECZY = ("t1", "t2", "t3", "t4", "t5", "t6", "t7")


# =========================================================================== nowe bryły wspólne
def tr(k):
    """(baza, jasny, cień) tonu k z palety."""
    return (k, k + "j", k + "d")


def pasma(cz, tony, jasny=None, cien=None):
    """Ton każdego odcinka loftu osobno: tony[i] = ton albo trójka (baza, jasny, cień) odcinka między pierścieniami i oraz i + 1
    (None = bez zmian); jasny / cien = zakres `ny` dla tonów trójki (domyślnie od 0,5 w górę i od −0,5 w dół)."""
    P = cz["punkty"]
    dl = [0.0]
    for a, b in zip(P, P[1:]):
        dl.append(dl[-1] + math.dist(a, b))
    R = []
    for i, t in enumerate(tony[:len(P) - 1]):
        if not t:
            continue
        z = [dl[i] / dl[-1] - 1e-5, dl[i] / dl[-1] + 1e-5]
        b, j, d = t if isinstance(t, (tuple, list)) else (t, None, None)
        R.append({"t": z, "ton": b})
        if j:
            R.append({"t": z, "ny": jasny or [0.5, 1.01], "ton": j})
        if d:
            R.append({"t": z, "ny": cien or [-1.01, -0.5], "ton": d})
    cz["tony"] = R + list(cz.get("tony") or [])
    return cz


def walki(szwy, tony, prog=0.5, gora=0.0):
    """Kolory wałków puchówki (`pikowana`): szwy = wysokości szwów od dołu, tony = trójka tonów na każdy wałek. Jasna jest cała
    górna połowa wałka (ny > gora), ciemny tylko szew pod nim — przy samych krawędziach w dwóch tonach wałki wyglądają jak paski."""
    R = []
    for y0, y1, (b, j, d) in zip(szwy, szwy[1:], tony):
        R += [{"y": [y0, y1], "ton": b}, {"y": [y0, y1], "ny": [gora, 1.01], "ton": j}, {"y": [y0, y1], "ny": [-1.01, -prog], "ton": d}]
    return R


def _na_oslonie(O):
    return lambda x, y: (_przod(O, x, y), _jedn(_rozn(_przod(O, x, y, 0.1), _przod(O, x, y))))


def gogle(S, K, yc, GA, GB, rama, dod_ramy, szklo, bliki, ton_blika="w", nos=0.105, sz_nosa=0.13, gr=0.064, wys=0.062, ile=32, odcinki=14):
    """Gogle z wycięciem na nos na przedniej stronie skorupy K (`Skos`): yc = środek, GA × GB = półosie, rama = ton bazowy ramy
    i `dod_ramy` = reguły tonów, szklo = tony kolejnych pionowych pasm od prawej strony kota (−x), bliki = [(x, y, pół wysokości)]."""
    def obrys(k):
        c, s = math.cos(k), math.sin(k)
        y = math.copysign(abs(s) ** 0.6, s) * GB
        x = math.copysign(abs(c) ** 0.55, c) * GA
        return x, y + (nos * abs(s) ** 0.6 * math.exp(-(x / sz_nosa) ** 2) if s < 0 else 0.0)
    obw = []
    for i in range(ile + 1):
        x, y = obrys(2 * math.pi * (i + 0.5) / ile)
        p, n = K.przod(x, yc + y)
        obw.append(_dod(p, n, wys))
    cz = [loft(S, obw, gr, gr * 0.86, rama, n=2.6, segm=8, szer=(0, 0.25, 1), konce=SZP, bez_decymacji=True, tony=dod_ramy)]
    n0 = K.przod(0.0, yc)[1]
    pol = odcinki / 2.0
    pts, hh = [], []
    for i in range(odcinki + 1):
        x = GA * 0.95 * math.sin(math.pi / 2 * (i - pol) / pol)
        s = math.sqrt(max(0.0, 1.0 - (abs(x) / GA) ** (2 / 0.55))) ** 0.6
        g, d = GB * s, -GB * s + nos * s * math.exp(-(x / sz_nosa) ** 2)
        p, n = K.przod(x, yc + (g + d) / 2 + 0.012)
        pts.append(_dod(p, n, wys * 0.75))
        hh.append((g - d) / 2 + 0.030 * min(1.0, 1.35 * s))
    cz.append(pasma(loft(S, pts, hh, 0.050, szklo[0], n=4.0, segm=10, szer=_dod((0, 1, 0), n0, -n0[1]), konce=SZP, bez_decymacji=True),
                    [szklo[min(len(szklo) - 1, int(len(szklo) * (i + 0.5) / odcinki))] for i in range(odcinki)]))
    for x, y, b in bliki:
        p, n = K.przod(x, yc + y)
        cz.append(blask(S, _dod(p, n, wys * 0.75 + 0.048), n, 0.030, b, ton_blika, obrot=-24, gr=0.008))
    return cz


def nausznik(S, x, y0, y1, zc, w, gr, tony, pochyl=0.0, segm=14, n=2.8, dod=()):
    """Nausznik na boku głowy: zaokrąglony dół na y0, góra y1 schowana pod czapką, w = pół szerokości (wzdłuż z), gr = pół
    grubości, `pochyl` = przesunięcie dołu w z; tony = pasma od dołu (trójki). Druga strona: `lustro`."""
    m = len(tony)
    H = y1 - y0
    us = [0.0, 0.05, 0.14] + [0.14 + 0.86 * (i + 1.0) / (m - 2) for i in range(m - 2)]
    zao = min(0.6, w / H * 0.95)
    aa, bb, pts = [], [], []
    for u in us:
        k = min(1.0, u / zao)
        f = math.sqrt(max(0.0, 1.0 - (1.0 - k) ** 2.3)) if k < 1 else 1.0
        bb.append(w * max(0.34, f))
        aa.append(gr * (0.55 if u == 0 else 0.92 if u < 0.1 else 1.0))
        pts.append((x, y0 + H * u, zc + pochyl * (1.0 - u)))
    return pasma(loft(S, pts, aa, bb, tony[0][0], n=n, segm=segm, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=list(dod)), tony)


def zamek(S, pts, tony, zakladka, w=0.088, r=0.038):
    """Zamek błyskawiczny po linii `pts` (gęsto, na powierzchni): ciemna zakładka i ząbki w dwóch tonach na zmianę."""
    m = len(pts)
    cz = [loft(S, [_dod(p, (0, 0, 1), -0.012) for p in (pts[0], pts[m // 2], pts[-1])], w, 0.030, zakladka, n=3.4, segm=8, szer=(1, 0, 0), konce=SZP, bez_decymacji=True)]
    cz.append(pasma(loft(S, pts, r, r * 0.85, tony[0], n=2.6, segm=6, szer=(1, 0, 0), konce=SZP, bez_decymacji=True), [tony[1 + i % 2] for i in range(m - 1)]))
    return cz


def karnet(S, c, nrm, a, b, tony, smycz, gr=0.034):
    """Plakietka na smyczy: c = środek, a × b = półosie; niebieskie niebo, biała góra z uszami kota i trzy kreski (bez liter).
    tony = (karta, niebo, cień nieba, kreska), smycz = lista punktów jednego ramienia od karty pod kołnierz (drugie odbite)."""
    karta, niebo, brzeg, kreska = tony
    pl, na = plyta(S, c, nrm, (0, 1, 0), a, b, gr, (karta, karta, brzeg, brzeg), segm=16, n=7.0, wierzch=0.94)
    cz = [pl]
    A, B, N = na.szer, na.gora, na.nrm

    def q(u, v, w=0.0):
        return na(u, v, w)
    cz.append(loft(S, [q(u, 0.40, 0.002) for u in (-0.84, 0.84)], b * 0.42, 0.012, niebo, n=5.0, segm=8, szer=B, konce=SZP, bez_decymacji=True))
    gora = ((-0.80, 0.06), (-0.52, 0.22), (-0.36, 0.66), (-0.18, 0.42), (0.18, 0.42), (0.36, 0.66), (0.52, 0.22), (0.80, 0.06))
    cz.append(loft(S, [q(u, (v - 0.04) / 2.0, 0.010) for u, v in gora], [b * (v + 0.04) / 2.0 for _u, v in gora], 0.014, karta, n=4.0, segm=6, szer=B, konce=SZP, bez_decymacji=True))
    for v, w in ((-0.26, 0.60), (-0.48, 0.60), (-0.70, 0.36)):
        cz.append(loft(S, [q(-0.60, v, 0.002), q(-0.60 + 2 * w, v, 0.002)], 0.011, 0.010, kreska, n=2.6, segm=6, szer=B, konce=SZP, bez_decymacji=True))
    g = q(0.0, 0.93, -gr * 0.4)
    cz.append(loft(S, [_dod(g, B, -0.030), _dod(g, B, 0.020), _dod(g, B, 0.055)], [0.052, 0.050, 0.030], [0.034, 0.034, 0.024], smycz[1][0], n=3.0, segm=8, szer=A, konce=SZP,
                   bez_decymacji=True, tony=[{"n": list(N) + [0.6], "ton": smycz[1][1]}]))
    for zn in (1, -1):
        cz.append(pasek(S, [_dod(g, B, 0.040)] + [(x * zn, y, z) for x, y, z in smycz[0]], (1, 0, 0.1), 0.022, 0.018, smycz[1], segm=6, n=2.6, ile=9))
    return cz


def torebka(S, c, nrm, gora, a, b, gr, tony, guzik):
    """Nerka / kieszeń z klapą: c = środek na pasie, a × b = półosie, gr = głębokość; klapa na górnej połowie z miękkim brzegiem,
    pasek pod klapą i stalowy zatrzask. tony = (baza, jasny, cień, najciemniejszy)."""
    t, j, d, cc = tony
    pl, na = plyta(S, c, nrm, gora, a, b, gr, (t, t, d, d), segm=16, n=4.6, wierzch=0.90)
    N, B, A = na.nrm, na.gora, na.szer
    kl, nk = plyta(S, _dod(_dod(c, N, gr * 0.42), B, b * 0.40), nrm, gora, a * 1.07, b * 0.68, gr * 0.74, (j, j, d, t), segm=16, n=3.8, wierzch=0.90)
    cz = [pl, kl]
    cz.append(loft(S, [_dod(_dod(c, N, gr * 1.00), B, -b * v) for v in (0.20, 0.60, 0.93)], a * 0.17, 0.020, j, n=4.0, segm=8, szer=A, konce=SZP, bez_decymacji=True,
                   tony=[{"kat": [0, 45], "ton": d}, {"kat": [315, 360], "ton": d}]))
    cz.append(oczko(S, nk(0.0, -0.50, 0.0), N, 0.046, guzik, segm=9, gr=0.030))
    cz.append(blask(S, nk(-0.55, 0.42, 0.0), N, a * 0.20, b * 0.085, guzik[1] if len(guzik) < 3 else guzik[2], obrot=8, gr=0.006))
    return cz


def stopa(S, pierscienie, ton, tony, n=3.0, segm=14):
    """Stopa buta wzdłuż z: pierscienie = [(z, pół szerokości, spód, wierzch)]. Zwraca (część, wierzch(x, z, wys))."""
    import numpy as np
    zz, aa, y0, y1 = (list(v) for v in zip(*pierscienie))
    cz = loft(S, [(BX, (d + g) / 2.0, z) for z, d, g in zip(zz, y0, y1)], aa, [(g - d) / 2.0 for d, g in zip(y0, y1)], ton, n=n, segm=segm, szer=(1, 0, 0), konce=SZP,
              bez_decymacji=True, tony=tony)

    def wierzch(x, z, wys=0.0):
        a, d, g = (float(np.interp(z, zz, v)) for v in (aa, y0, y1))
        x = max(-a * 0.9995, min(a * 0.9995, x))
        h = (g - d) / 2.0 * (1.0 - (abs(x) / a) ** n) ** (1.0 / n)
        nx, ny = math.copysign((abs(x) / a) ** (n - 1), x) / a, (max(h, 1e-3) / ((g - d) / 2.0)) ** (n - 1) / ((g - d) / 2.0)
        q = math.hypot(nx, ny)
        return (BX + x + nx / q * wys, (d + g) / 2.0 + h + ny / q * wys, z)
    return cz, wierzch


def pasek_stopy(S, wierzch, z, a, w, gr, tony, dz=0.0, wys=0.012, ile=9, od=-1.0, do=1.0):
    """Pasek w poprzek stopy na wysokości z (od–do w ułamkach a = zasięgu w bok), `dz` = o ile boki cofają się do pięty."""
    pts = []
    for i in range(ile):
        u = od + (do - od) * i / (ile - 1.0)
        pts.append(wierzch(a * math.sin(u * math.pi / 2), z + dz * u * u, wys))
    return pasek(S, pts, (0, 0, 1), w, gr, tony, segm=8, n=3.4)


def zeby(S, ob, y0, h, ile, ton, gr=0.018, wys=0.008, od=0.0, do=1.0, dol=0.012, segm=4):
    """Ząbkowany szlak wzoru norweskiego: `ile` trójkątów od linii y0 w górę (h > 0) albo w dół (h < 0) po obwodzie `ob`
    (`Obwod`), od–do w ułamkach obwodu, `dol` = zakładka po drugiej stronie linii. Jedna wstęga, nie osobne trójkąty."""
    pts, aa, zn = [], [], 1.0 if h > 0 else -1.0
    for i in range(2 * ile + 1):
        t = abs(h) if i % 2 else 0.004
        pts.append(ob.punkt(ob.L * (od + (do - od) * i / (2.0 * ile)), wys, y0 + zn * (t - dol) / 2.0))
        aa.append((t + dol) / 2.0)
    return loft(S, pts, aa, gr, ton, n=2.0, segm=segm, szer=(0, 1, 0), konce=SZP, bez_decymacji=True)


def kropka(S, p, nrm, r, ton, gr=0.014, segm=6, wpust=0.030):
    """Płaska kropka wzoru (krótki walec wpuszczony w powierzchnię)."""
    N = _jedn(nrm)
    return loft(S, [_dod(p, N, -wpust), _dod(p, N, gr)], r, r, ton, n=2.0, segm=segm, szer=_uklad(N)[1], konce=SZP, bez_decymacji=True)


def prazki(S, ob, y0, y1, ile, ton, w=0.014, gr=0.014, wys=0.004, od=0.0, do=1.0, segm=4, konce=SZP):
    """Pionowe prążki ściągacza, równo po obwodzie `ob`."""
    cz = []
    for i in range(ile):
        q = ob.L * (od + (do - od) * (i + 0.5) / ile)
        cz.append(loft(S, [ob.punkt(q, wys, y0), ob.punkt(q, wys, y1)], w, gr, ton, n=2.0, segm=segm, szer=ob.styczna(q), konce=konce, bez_decymacji=True))
    return cz


def pompon(S, c, r, tony, rnd, ile=30, guz=0.37, segm=6, n=4, skala=(1.0, 0.94, 1.0)):
    """Puchaty pompon: kula i guzki rozłożone równo po jej powierzchni (falisty obrys z ikony). tony jak w `klebek`; każdy guzek ma
    jeden ton według wysokości — dwa tony na małej kuli dają kanciaste łatki."""
    j, b, m, d = tony
    cz = [klebek(S, c, r * 0.80, tony, skala, segm=10, n=6)]
    for i in range(ile):
        y = 1.0 - 2.0 * (i + 0.5) / ile
        q, k = math.sqrt(1.0 - y * y), i * 2.39996
        v = (math.cos(k) * q, y, math.sin(k) * q)
        w = y + 0.25 * v[2] + rnd.uniform(-0.15, 0.15)
        cz.append(kula(S, tuple(c[e] + v[e] * r * 0.74 * skala[e] for e in range(3)), r * guz * rnd.uniform(0.88, 1.10), j if w > 0.35 else b if w > -0.40 else m if w > -0.85 else d,
                       rot=(rnd.uniform(-40, 40), rnd.uniform(0, 90), rnd.uniform(-40, 40)), segm=segm, n=n, bez_decymacji=True))
    return cz


def _rowne_katy(K, u, ile, faza=0.5):
    """Kąty równego (po długości) podziału obwodu skorupy `Skos` na pierścieniu u, od środka tyłu."""
    import numpy as np
    kk = [90.0 + 360.0 * i / 720 for i in range(721)]
    P = np.array([K.punkt(k, u) for k in kk])
    d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return [float(np.interp(d[-1] * (i + faza) / ile, d, kk)) % 360.0 for i in range(ile)]


# =========================================================================== NARCIARZ ŻÓŁTODZIÓB (Wojownik, Góry, zwykły Lv 41)
# Szary kask z brzoskwiniowo-błękitnymi nausznikami i wielkimi tęczowymi goglami; puchówka w przejściu śliwka → krem → mięta →
# błękit z karnetem na smyczy; kremowe jednopalczaste rękawice z futerkiem i kolorowym sznurkiem; brązowa nerka i termos;
# buty narciarskie ze stalowymi klamrami. Broń: Miecz z Narty, tarcza: Sanki-Talerz.
PN = dict(TECZA, **_przejscie("g", ("4FB7DA", "8CCBD3", "F3B08A", "F8C49C"), 8))
PN.update({"a": "B5B9B3", "aj": "CDD1C7", "ad": "8C8F9C", "u": "EFA59C",                                # szara skorupa, uszy
           "q": "625D70", "qj": "8A8599", "qd": "443F52", "c": "2E293A",                                # wyściółka, paski, buty
           "o": "F6914A", "oj": "FFBE55", "od": "DE5A4E", "or": "EC7449",                                               # rama gogli
           "v": "94708F", "vj": "AE8AA8", "vd": "6C4E70",                                               # śliwkowy karczek i kołnierz
           "k": "FBD9A4", "kj": "FFEFD2", "kd": "DCA878", "m": "93CDC6", "mj": "B4E2D8", "md": "6AA3AC",    # wałki puchu
           "b": "68B0D8", "bj": "82C3E4", "bd": "4780B0", "n": "4C80BA", "nj": "5E94CA", "nd": "385C90",
           "h": "FFD7A3", "hj": "FFF0D6", "hd": "E3AC86", "w": "FFFFFF", "wm": "EEDFE8", "wd": "BE9FC0",    # rękawice, futerko
           "l": "986C49", "lj": "BD9164", "ld": "684839", "lc": "482E33",                                # skóra
           "s": "AEB8C6", "sj": "E6ECF2", "sd": "737C92", "z": "93AA84", "zj": "BFD2AC", "zd": "68805F",    # stal, termos
           "e": "4FB0EC", "ej": "9ED8FA", "ed": "2E78BC", "r": "E2524C"})
N_ = ZestawZwykly("gory_zwykly_narciarz", "Narciarz Żółtodziób", "wojownik", _arkusz("gory_zwykly_narciarz"), PN, "FFFFFF", "FFFFFF", uszy="a")
CIEMNY, STAL, SKORA, SLIWKA = tr("q"), tr("s"), tr("l"), tr("v")
KARK41 = [(-0.004, 14, 0.80, 0.64, 3.4), (0.0, 14, 1.00, 0.79, 3.4), (0.03, 14, 1.045, 0.835, 3.4), (0.13, 14, 1.045, 0.835, 3.4), (0.23, 14, 1.045, 0.835, 3.4),
          (0.33, 14, 1.045, 0.83, 3.4), (0.43, 14, 1.04, 0.82, 3.4), (0.62, 14, 1.02, 0.77, 3.4)]


def _pod_brode(S, start, tony, w=0.056, gr=0.030, oslona=None):
    """Jeden pasek od nausznika pod brodę: start = [(x, y, z)…] od nausznika; `oslona` = tony szerszej osłony brody."""
    cz = []
    for zn in (1, -1):
        cz.append(pasek(S, [(x * zn, y, z) for x, y, z in tuple(start) + ((0.895, 1.860, 0.660), (0.610, 1.812, 0.825), (0.24, 1.795, 0.880), (0.0, 1.793, 0.885))], (0, 0.75, 0.65),
                        w, gr, tony, n=2.6, ile=13))
    if oslona:
        cz.append(pasek(S, [(-0.40, 1.802, 0.852), (-0.33, 1.798, 0.876), (0.0, 1.790, 0.895), (0.33, 1.798, 0.876), (0.40, 1.802, 0.852)], (0, 0.75, 0.65), [0.055, 0.086, 0.090, 0.086, 0.055],
                        [0.02, 0.044, 0.046, 0.044, 0.02], oslona, segm=8, ile=11))
    return cz


def narciarz_helm():
    """Kask narciarski: szara skorupa bez daszka, brzoskwiniowo-błękitny tył i nauszniki z ciemnym otworem na ucho, wielkie gogle
    z tęczowym szkłem na tęczowej gumie, ciemna wyściółka i pasek z osłoną brody."""
    S = "Helm"
    K, T = Skos((0, 2.77, 0.06), KASK), Skos((0, 2.325, -0.17), KARK41)
    k = K.bryla(S, "a", [], segm=24)
    cz = [pasma(k, [tr("q")] * 2 + [tr("g7")] * 2 + [tr("g6")] + [tr("a")] * 6, jasny=[0.72, 1.01], cien=[-1.01, -0.12]),
          pasma(T.bryla(S, "g0", [{"ny": [-1.01, -0.70], "ton": "c"}], segm=24), [tr("g0"), tr("g0"), tr("g1"), tr("g2"), tr("g3"), tr("g4"), tr("g5")])]
    cz.append(K.opaska(S, 1.9, 0.046, 0.034, 0.002, CIEMNY, ile=17, start=191.0, obrot=158.0, segm=6))
    for zn in (1, -1):                                               # szwy skorupy
        cz.append(loft(S, [K.punkt(90 + 34 * zn, 5.75 + 3.8 * i / 7.0, 0.003) for i in range(8)], [0.006] + [0.017] * 6 + [0.006], 0.013, "ad", n=2.0, segm=4, konce=SZP,
                       bez_decymacji=True))
    for x, y, a, b, o in ((-0.40, 3.655, 0.135, 0.050, 12), (-0.17, 3.690, 0.050, 0.036, 4)):
        p, n = K.przod(x, y)
        cz.append(blask(S, p, n, a, b, "w", obrot=o, gr=0.008))
    # gogle na tęczowej gumie
    U, YC = 5.35, 3.350
    ile = 35
    g = K.opaska(S, U, 0.096, 0.030, 0.014, tr("t1"), ile=ile, start=289.0, obrot=322.0)
    g["tony"] = []
    pol = [KOLEJ_TECZY[min(6, int(7 * (i + 0.5) / 17.0))] for i in range(17)]
    cz.append(pasma(g, pol + pol[::-1]))
    cz += gogle(S, K, YC, 0.720, 0.232, "o", [{"x": [-2.0, -0.56], "ton": "oj"}, {"y": [YC + 0.10, 4.5], "x": [-2.0, 0.12], "ton": "oj"}, {"x": [0.52, 2.0], "ton": "od"},
                                              {"x": [0.24, 0.52], "ton": "or"}, {"y": [2.0, YC - 0.10], "x": [-0.30, 0.24], "ton": "or"}],
                ("t7", "t1", "t2", "t3", "t4", "t5", "t6", "t7"), ((-0.505, 0.005, 0.130), (-0.405, 0.010, 0.120), (0.440, 0.010, 0.130)), nos=0.165, sz_nosa=0.165, gr=0.070, wys=0.066,
                odcinki=16)
    # nauszniki: wyściółka, przejście kolorów, otwór na ucho, nity
    for lus in (False, True):
        L = [nausznik(S, 0.985, 2.115, 3.02, 0.115, 0.450, 0.060, [CIEMNY] * 7, segm=12),
             nausznik(S, 1.055, 2.065, 3.02, 0.010, 0.470, 0.062, [tr("g0"), tr("g0"), tr("g1"), tr("g2"), tr("g3"), tr("g5"), tr("g6"), tr("g7"), tr("g7")], segm=16)]
        X = 1.117
        ob = [(X - 0.004, 2.560 + 0.172 * math.cos(q), 0.010 + 0.122 * math.sin(q)) for q in (2 * math.pi * i / 14.0 for i in range(15))]
        L.append(kula(S, (X - 0.012, 2.560, 0.010), 1.0, "c", skala=(0.026, 0.172, 0.122), segm=12, n=6, bez_decymacji=True))
        L.append(loft(S, ob, 0.026, 0.026, "q", n=2.4, segm=6, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"n": [0.5, 0.7, 0.2, 0.55], "ton": "qj"}, {"ny": [-1.01, -0.5], "ton": "qd"}]))
        L.append(oczko(S, (X - 0.004, 2.835, 0.215), (1, 0, 0), 0.034, ("s", "sj"), gr=0.026))
        L.append(oczko(S, (X - 0.010, 2.215, 0.060), (1, 0, 0), 0.034, ("s", "sj"), gr=0.030))
        cz += [lustro(v) for v in L] if lus else L
    cz += _pod_brode(S, ((1.005, 2.22, 0.24), (0.985, 2.06, 0.36), (0.960, 1.940, 0.47)), CIEMNY, oslona=("q", "qj", "qd"))
    return N_.rzecz("helm", "Kask z Tęczowymi Goglami", "Ski Rookie Rainbow Goggle Helmet", _pole(0), {S: _s("Head", 6000)}, cz, {}, {}, None, uszy=N_.uszy, okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


def narciarz_klata():
    """Puchówka w szerokich wałkach (błękit u dołu, krem u góry), śliwkowy karczek i gruby kołnierz, zamek, ciemne wypustki kieszeni
    i karnet na niebieskiej smyczy na środku piersi."""
    S, SD, SG, SR = "Klata", "Poly", "Rekaw_Gora", "Rekaw"
    Y = (0.860, 1.030, 1.215, 1.410, 1.610, 1.870)
    O = pikowana([(Y[0], 0.832, 0.715), (Y[1], 0.835, 0.720), (Y[2], 0.835, 0.725), (Y[3], 0.830, 0.715), (Y[4], 0.810, 0.690), (Y[5], 0.74, 0.60)], [0.052, 0.062, 0.064, 0.060, 0.022],
                 [6.0, 6.0, 5.2, 4.6, 4.0, 3.4], srodki=(0.0, 0.15, 0.47, 0.81))
    cz = [O.bryla(S, "b", walki(Y, (tr("n"), tr("b"), tr("m"), tr("k"), SLIWKA)), segm=26, konce=SZP)]
    na = _na_oslonie(O)
    zz = lambda ys: [(0.0, y, _przod(O, 0, 1.31)[2] + 0.008 + (0.012 if y > 1.45 else 0.0)) for y in ys]      # noqa: E731
    cz += zamek(S, zz([0.87 + 0.72 * i / 18.0 for i in range(19)]), ("s", "sj", "sd"), "vd")
    for zn in (1, -1):                                               # kieszenie
        pts = [_przod(O, x * zn, y, 0.030) for x, y in ((0.500, 1.250), (0.555, 1.130), (0.610, 1.000))]
        cz.append(pasek(S, pts, (1, 0.45 * zn, 0), 0.040, 0.030, ("v", "vj", "vd") if zn < 0 else ("v", "vd", "vj")))
    for x, y, a, b in ((-0.470, 1.530, 0.150, 0.026), (0.420, 1.530, 0.120, 0.024), (-0.440, 1.340, 0.150, 0.026), (0.450, 1.340, 0.105, 0.022), (-0.36, 1.145, 0.070, 0.020)):
        p, n = na(x, y)
        cz.append(blask(S, p, n, a, b, "w", obrot=3, gr=0.008))
    # karnet
    zk = _przod(O, 0, 1.12)[2] + 0.052
    smycz = [(0.085, 1.500, 0.815), (0.185, 1.590, 0.835), (0.250, 1.660, 0.845)]
    cz += karnet(S, (0.0, 1.205, zk), (0, 0.04, 1), 0.172, 0.228, ("w", "e", "ed", "q"), (smycz, tr("e")), gr=0.036)
    cz += _kolnierz(S, [(0.080, 1.600, 0.880), (0.28, 1.665, 0.925), (0.60, 1.735, 0.870), (0.90, 1.805, 0.565), (1.015, 1.845, 0.10), (0.970, 1.860, -0.38), (0.745, 1.860, -0.725),
                        (0.38, 1.860, -0.865), (0.0, 1.860, -0.88)], 0.080, 0.140, 0.082, ("v", "vj", "vd", "v", "vj"))
    # --- dół kurtki pod pasem: wałek i ściągacz
    P = Oslona(Y=[0.465, 0.480, 0.560, 0.572, 0.610, 0.670, 0.780, 0.865], A=[0.835, 0.868, 0.868, 0.825, 0.880, 0.820, 0.805, 0.80],
               B=[0.775, 0.810, 0.805, 0.762, 0.808, 0.728, 0.710, 0.69], C=[-0.018] * 8, N=[4.8] * 4 + [5.2] * 4, ile=2)
    P.ys = list(P.Y)
    cz.append(P.bryla(SD, "n", [{"ny": [0.5, 1.01], "ton": "nj"}, {"ny": [-1.01, -0.5], "ton": "nd"}, {"y": [0.40, 0.482], "ton": "nd"}, {"ny": [-1.01, -0.9], "ton": "c"}], segm=26, konce=SZP))
    # --- rękawy
    YG = (1.335, 1.500, 1.690, 1.900)
    G = pikowana([(YG[0], 0.300, 0.300), (YG[1], 0.345, 0.345), (YG[2], 0.345, 0.345), (YG[3], 0.255, 0.255)], [0.055, 0.060, 0.050], [2.6] * 4, X=0.86)
    cz.append(G.bryla(SG, "b", walki(YG, (tr("b"), tr("m"), tr("k"))), segm=18, konce=SZP))
    YL = (1.150, 1.310, 1.480)
    L = pikowana([(YL[0], 0.310, 0.310), (YL[1], 0.335, 0.335), (YL[2], 0.290, 0.290)], [0.055, 0.055], [2.6] * 3, X=0.86)
    cz.append(L.bryla(SR, "n", walki(YL, (tr("n"), tr("b"))), segm=16, konce=SZP))
    return N_.rzecz("klata", "Puchowa Kurtka z Karnetem", "Ski Rookie Ski Pass Jacket", _pole(1),
                    {S: _s("UpperTorso", 4600), SD: _s("LowerTorso", 900), SG: _s("LeftUpperArm", 700, para="x"), SR: _s("LeftLowerArm", 600, para="x")}, cz, {}, {}, None, **KLATA_KW)


def _mitenka(S, szwy, wyp, tony, kciuk, r_kciuka=0.140, segm=18, n=2.6, y_kciuka=0.835):
    """Jednopalczasta rękawica: jedna pękata bryła z wałkami i kciuki po obu stronach (ta sama siatka na obu łapach)."""
    O = pikowana(szwy, wyp, [n] * len(szwy), X=RX, srodki=(0.0, 0.17, 0.50, 0.83))
    cz = [O.bryla(S, tony[0][0], walki([s[0] for s in szwy], tony), segm=segm, konce=SZP)]
    for zn in (1, -1):
        cz.append(klebek(S, (RX + 0.335 * zn, y_kciuka, 0.075), r_kciuka, kciuk, (0.86, 1.34, 1.0), segm=10, n=6))
    return O, cz


def narciarz_rekawice():
    """Kremowe puchowe łapawice z białym futerkiem i sznurkiem w kolorowe paski: owija nadgarstek i zwisa pętelką z przodu."""
    S = "Rekawica"
    KREM = tr("h")
    O, cz = _mitenka(S, [(0.566, 0.150, 0.134), (0.612, 0.262, 0.230), (0.765, 0.326, 0.274), (0.915, 0.314, 0.276), (1.065, 0.270, 0.250)], [0.010, 0.040, 0.046, 0.034], [KREM] * 4,
                     ("hj", "h", "h", "hd"))
    na = _na_oslonie(O)
    for x, y, a, b in ((-0.115, 0.880, 0.085, 0.026), (-0.095, 0.715, 0.070, 0.024)):
        p, n = na(RX + x, y)
        cz.append(blask(S, p, n, a, b, "w", obrot=8, gr=0.008))
    # futerko mankietu
    krag = lambda u: (RX + 0.286 * math.cos(2 * math.pi * u), 1.105, 0.268 * math.sin(2 * math.pi * u))              # noqa: E731
    zew = lambda u: (math.cos(2 * math.pi * u), 0.0, math.sin(2 * math.pi * u))                                      # noqa: E731
    rnd = random.Random(41)
    cz += kozuch(S, krag, 11, 0.086, ("w", "w", "wm", "wd"), rnd, zew=zew, rzedy=(-28.0, 32.0), przod=(0, 1, 0), segm=6, n=4, wal=0.92, ile_walu=15, zamkniety=True, odsun=0.50, guz=0.68)
    # sznurek: owinięty nad futerkiem mankietu i pętelka z przodu
    kol = [KOLEJ_TECZY[i % 6] for i in range(60)]

    def sznurek(pts, r=0.026):
        return pasma(loft(S, pts, r, r, "t1", n=2.0, segm=6, szer=(0, 1, 0), konce=SZP, bez_decymacji=True), kol)
    cz.append(sznurek([(RX + 0.318 * math.sin(k), 0.998, 0.290 * math.cos(k)) for k in (2 * math.pi * i / 18.0 for i in range(19))]))
    pts = []
    for i in range(23):                                              # pętla jak na ikonie: w dół, zawijas i z powrotem
        u = i / 22.0
        k = 2 * math.pi * (u - 0.5) * 1.16
        x, y = 0.105 * math.sin(k) * (1.0 + 0.2 * abs(2 * u - 1)), 0.850 + 0.125 * math.cos(k + math.pi)
        y += 0.155 * max(0.0, abs(2 * u - 1) - 0.72) / 0.28
        p, n = na(RX + x, min(0.995, y))
        pts.append(_dod(p, n, 0.020 + 0.034 * (u if abs(2 * u - 1) > 0.6 else 0.35)))
    cz.append(sznurek(pts, 0.024))
    return N_.rzecz("rekawice", "Rękawice na Sznurku", "Ski Rookie Mittens on a String", _pole(2), {S: _s("LeftHand", 2400, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def narciarz_pas():
    """Skórzany pas z pękatą nerką (klapa, stalowy zatrzask) i szlufką; na drugim biodrze stalowo-zielony termos w skórzanych
    opaskach (kołysze się)."""
    S, ST = "Pas", "Termos"
    Y0, Y1 = 0.665, 0.875
    b, ob = _pas_skorzany(S, SKORA, "lc", A=0.900)
    cz, s0 = [b], ob.L / 2.0
    s = s0 + 0.250
    c = ob.punkt(s, -0.010, 0.715)
    cz += torebka(S, c, (0.05, 0.03, 1), (0, 1, 0), 0.285, 0.195, 0.180, ("l", "lj", "ld", "lc"), ("s", "sj", "hj"))
    cz.append(_petla(S, ob, s0 - 0.150, 0.050, ("lj", "h", "l"), dol=0.030, gr=0.030))
    # termos na pętli
    s = s0 - 0.530
    cz.append(_petla(S, ob, s, 0.050, ("lj", "h", "l"), dol=0.050, gr=0.030))
    q = ob.punkt(s, 0.130, Y0 - 0.020)
    r, h = 0.112, 0.470
    PROF = [(0.0, 0.0), (r * 0.90, 0.0), (r, 0.030), (r, 0.095), (r * 1.10, 0.105), (r * 1.10, 0.150), (r, 0.160), (r, 0.300), (r * 1.10, 0.310), (r * 1.10, 0.350), (r * 0.93, 0.360),
            (r * 0.93, 0.440), (r * 0.78, h), (0.0, h)]
    kt = 9.0
    dl = (math.sin(math.radians(kt)) * (h + 0.02), -math.cos(math.radians(kt)) * (h + 0.02), 0.0)
    d = _dod(_dod(q, (0, 0, 0.040)), dl)
    cz.append({"typ": "obrot", "siatka": ST, "profil": [list(p) for p in PROF], "srodek": list(d), "segm": 14, "rot": [0, 0, kt], "ton": "s", "bez_decymacji": True,
               "tony": [{"seg": [2, 2], "ton": "s"}, {"seg": [6, 6], "ton": "z"}, {"seg": [10, 12], "ton": "s"},
                        {"n": [-0.55, 0.0, 0.84, 0.80], "ton": "sj"}, {"n": [0.9, 0.0, 0.1, 0.70], "ton": "sd"}, {"seg": [6, 6], "n": [-0.55, 0.0, 0.84, 0.80], "ton": "zj"},
                        {"seg": [6, 6], "n": [0.9, 0.0, 0.1, 0.70], "ton": "zd"}, {"seg": [3, 5], "ton": "l"}, {"seg": [7, 9], "ton": "l"}, {"seg": [3, 5], "ny": [0.3, 1.01], "ton": "lj"},
                        {"seg": [7, 9], "ny": [0.3, 1.01], "ton": "lj"}, {"seg": [0, 1], "ton": "sd"}, {"seg": [11, 12], "ton": "sj"}]})
    cz.append(pasek(ST, [_dod(q, v) for v in ((0.0, 0.030, -0.060), (0.0, 0.000, -0.030), (0.006, -0.070, -0.068), (0.020, -0.125, -0.066))], (1, 0, 0), 0.030, 0.018, SKORA, segm=6))
    siatki = {S: _s("LowerTorso", 1900), ST: dict(_s("LowerTorso", 700), ruch=ZG.ruch((q[0], q[1] + 0.03, q[2]), (0, 0, 1), kat=3.0, okres=2.8, bieg_kat=8.0, bieg_okres=0.62))}
    return N_.rzecz("pas", "Nerka z Termosem", "Ski Rookie Thermos Fanny Pack", _pole(3), siatki, cz, {}, {}, None, glowna=S, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def _klamra_narciarska(S, pts, szer, w, gr, x_dzw):
    """Stalowa klamra buta narciarskiego: pasek stali i czerwona dźwignia na końcu x_dzw (indeks punktu)."""
    cz = [pasek(S, pts, szer, w, gr, STAL, segm=8, n=4.0)]
    p, q = pts[x_dzw], pts[x_dzw + 1]
    n = _jedn(_il(_rozn(q, p), szer))
    n = n if n[2] + n[1] > 0 else tuple(-v for v in n)
    cz.append(loft(S, [_dod(p, n, gr * 0.9), _dod(q, n, gr * 0.9)], w * 0.42, 0.016, "r", n=3.0, segm=6, szer=szer, konce=SZP, bez_decymacji=True))
    return cz


def narciarz_buty():
    """Buty narciarskie: ciemna skorupa, jasny kołnierz z wyściółką, stalowe klamry z czerwoną dźwignią na goleni i na nosku,
    gruba podeszwa z noskiem pod wiązanie."""
    SG, SS = "But_Golen", "But_Stopa"
    G = OslonaX(BX, Y=[0.15, 0.24, 0.36, 0.50, 0.555], A=[0.290, 0.276, 0.272, 0.285, 0.27], B=[0.290, 0.276, 0.272, 0.285, 0.27], C=[0.0] * 5, N=[3.6] * 5, ile=5)
    cz = [G.bryla(SG, "q", [{"ny": [-1.01, -0.4], "ton": "qd"}, {"kat": [310, 350], "ton": "qd"}, {"kat": [195, 222], "ton": "qj"}, {"kat": [60, 120], "ton": "qd"}, {"ny": [0.5, 1.01], "ton": "c"}],
                  segm=18, konce=SZP)]
    cz.append(_pas_po(SG, G, 0.500, 19, 0.066, 0.036, 0.018, "s", [{"ny": [0.4, 1.01], "ton": "sj"}, {"ny": [-1.01, -0.4], "ton": "sd"}], n=3.6))
    cz.append(_pas_po(SG, G, 0.578, 17, 0.030, 0.040, 0.000, "q", [{"ny": [0.3, 1.01], "ton": "qj"}], n=2.4))
    na = lambda x, y, w: _przod(G, BX + x, y, w)                                                     # noqa: E731
    cz += _klamra_narciarska(SG, [na(x, 0.375, 0.022) for x in (-0.245, -0.20, -0.09, 0.05, 0.17, 0.245)], (0, 1, 0), 0.036, 0.026, 1)
    # stopa: szeroka, kanciasta skorupa
    st, wi = stopa(SS, [(-0.300, 0.215, 0.100, 0.270), (-0.255, 0.285, 0.080, 0.335), (0.040, 0.300, 0.080, 0.370), (0.300, 0.312, 0.080, 0.375), (0.560, 0.308, 0.080, 0.345),
                        (0.735, 0.268, 0.085, 0.270), (0.805, 0.195, 0.095, 0.215)], "q", [{"ny": [0.62, 1.01], "ton": "qj"}, {"ny": [-1.01, -0.2], "ton": "qd"}], n=3.4, segm=18)
    cz.append(st)
    for z, w, dz in ((0.385, 0.066, -0.08), (0.610, 0.070, -0.08)):
        pts = [wi(0.300 * math.sin(math.pi / 2 * u), z + dz * u * u, 0.016) for u in (-1.0, -0.72, -0.40, 0.0, 0.40, 0.72, 1.0)]
        cz += _klamra_narciarska(SS, pts, (0, 0, 1), w, 0.028, 1)
    p = wi(-0.110, 0.745, 0.0)
    cz.append(blask(SS, p, (-0.20, 0.72, 0.65), 0.060, 0.022, "sj", obrot=6, gr=0.008))
    # podeszwa: stalowoszara, z noskiem i obcasem
    cz.append(loft(SS, [(BX, 0.075, z) for z in (-0.360, -0.315, 0.20, 0.60, 0.755, 0.830)], [0.225, 0.292, 0.318, 0.322, 0.268, 0.205], [0.034, 0.042, 0.042, 0.042, 0.042, 0.034], "s", n=4.0,
                   segm=10, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "sj"}, {"ny": [-1.01, -0.4], "ton": "sd"}]))
    cz.append(loft(SS, [(BX, 0.068, 0.76), (BX, 0.068, 0.905), (BX, 0.068, 0.930)], [0.175, 0.175, 0.150], [0.040, 0.040, 0.030], "sd", n=5.0, segm=8, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.4, 1.01], "ton": "s"}]))
    for z0, z1, w in ((-0.345, -0.10, 0.275), (0.16, 0.66, 0.300)):
        cz.append(loft(SS, [(BX, 0.026, z0), (BX, 0.026, z1)], w, 0.030, "qd", n=5.0, segm=8, szer=(1, 0, 0), konce=SZP, bez_decymacji=True))
    return N_.rzecz("buty", "Buty Narciarskie", "Ski Rookie Buckle Boots", _pole(4), {SG: _s("LeftLowerLeg", 1300, para="x"), SS: _s("LeftFoot", 1500, para="x")}, cz, {}, {}, None,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def narciarz():
    return N_.zestaw("Wojownik, Góry", [narciarz_helm(), narciarz_klata(), narciarz_rekawice(), narciarz_pas(), narciarz_buty()])


# =========================================================================== DESKARZ (Zwiadowca, Góry, zwykły Lv 41)
# Wełniana czapka w przejściu róż → błękit z grubym wywinięciem, wielkim błękitnym pomponem (kołysze się), nausznikami na sznurkach
# i goglami w srebrnej ramie; luźna bluza z różowym kapturem, wzorem w ząbki i błękitną kieszenią; różowo-fioletowe rękawice
# z futerkiem; pas w okrągłe naklejki z papierową metką; buty z błękitnym noskiem i jasną podeszwą. Broń: Łuk z Deski.
PDS = dict(_przejscie("h", ("E95FA8", "D26CC0", "A48EDC", "72C0E8", "74D6E2"), 8), **_przejscie("f", ("9A66BE", "B472C8", "DC74BC"), 4))
PDS.update({"p": "EA5FA4", "pj": "FF93C2", "pd": "B8478C", "pc": "7A2E68",                               # róż: wywinięcie, kaptur
            "c": "63C6E6", "cj": "9FE2F6", "cd": "4596C4", "x": "2E2A40",                                 # błękit
            "v": "A871D2", "vj": "C79AE8", "vd": "7E52A6",                                                # fiolet
            "m": "86DCC4", "mj": "B8F0DC", "md": "5CAEA8",                                                # mięta karczku
            "e": "625F76", "ej": "8E8CA4", "ed": "434156", "u": "EFA59C",                                 # grafit: guma, paski, uszy
            "s": "B4BCCB", "sj": "E6EAF2", "sd": "7E869E",                                                # srebro
            "1": "4F9CEC", "2": "6A8EF0", "3": "8D83EE", "4": "B07AE6", "5": "D676D6", "6": "F47CBE",     # szkło gogli
            "w": "FFFFFF", "wm": "DCEBF8", "o": "BFE2F6", "oj": "E4F5FF", "om": "9CC6EA", "od": "769CD0",   # pompon i futerko
            "r": "DF504E", "rj": "F27A6E", "rd": "AA3644", "y": "FFC052", "yj": "FFDF96", "yd": "D8903A", "b": "4583D6",
            "k": "F0CE94", "kj": "FFE8BE", "kd": "BE945C",                                                # sznurki kaptura, metka
            "l": "AC8659", "lj": "CCA878", "ld": "7C5E43", "lc": "54403C", "g": "5CB65C", "q": "F48A3E",  # pas i naklejki
            "t": "DDD8EA", "tj": "F6F3FC", "td": "A6A0BE", "z": "94A6DE", "zj": "BACBF2", "zd": "6A78B4"})   # podeszwa, kciuki
D_ = ZestawZwykly("gory_zwykly_deskarz", "Deskarz", "zwiadowca", _arkusz("gory_zwykly_deskarz"), PDS, "FFFFFF", "FFFFFF", uszy="e")
ROZ, BLEK, FIOL, GRAFIT, KREMOWY, PUCH = tr("p"), tr("c"), tr("v"), tr("e"), tr("k"), ("oj", "o", "om", "od")
CZAPKA = [(-0.004, 16, 0.80, 0.72, 3.3), (0.0, 16, 1.05, 0.97, 3.3), (0.03, 16, 1.100, 1.020, 3.3), (0.24, 15, 1.105, 1.025, 3.4), (0.42, 12, 1.10, 1.02, 3.4),
          (0.58, 9, 1.05, 0.97, 3.2), (0.74, 6, 0.96, 0.88, 2.9), (0.88, 4, 0.82, 0.75, 2.6), (1.00, 2, 0.63, 0.57, 2.4), (1.08, 1, 0.40, 0.36, 2.2), (1.115, 0, 0.15, 0.14, 2.0)]


def deskarz_helm():
    """Czapka uszanka: wełna w pionowych ściegach od różu do błękitu, grube prążkowane wywinięcie, srebrne gogle z fioletowo-różowym
    szkłem, błękitne nauszniki w różowej obwódce ze sznurkami i wielki pompon na czubku (osobna siatka, kołysze się)."""
    S, SP = "Helm", "Pompon"
    K = Skos((0, 2.77, 0.06), CZAPKA)
    pas_h = ["pd", "p", "h0", "h1", "h2", "h3", "h4", "h5", "h6", "h7"]
    cz = [pasma(K.bryla(S, "p", [{"ny": [-1.01, -0.72], "ton": "x"}], segm=22), [tr(t) if t[0] == "h" else t for t in pas_h], jasny=[0.80, 1.01], cien=[-1.01, -0.3])]
    # pionowe ściegi (za goglami pominięte na dole)
    for kat in _rowne_katy(K, 4.0, 16, 0.5):
        przod = 238 < kat < 302
        us = [v for v in (3.3, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0) if not (przod and v < 5.0)]
        q = loft(S, [K.punkt(kat, u, 0.004) for u in us], [0.030] + [0.050 * (1.0 - 0.10 * max(0.0, u - 4)) for u in us[1:-1]] + [0.016], 0.030, "h3", n=2.0, segm=4,
                 szer=_rozn(K.punkt(kat + 1, 4.0), K.punkt(kat - 1, 4.0)), konce=SZP, bez_decymacji=True)
        cz.append(pasma(q, [pas_h[min(9, int(u))] + "j" for u in us[:-1]]))
    # wywinięcie w prążki
    cz.append(K.opaska(S, 2.40, 0.135, 0.060, 0.016, ROZ, ile=27, start=90.0, segm=8, n=3.0))
    for kat in _rowne_katy(K, 2.4, 26, 0.0):
        cz.append(loft(S, [K.punkt(kat, u, w) for u, w in ((2.02, 0.060), (2.40, 0.080), (2.88, 0.056))], [0.010, 0.017, 0.010], [0.010, 0.014, 0.010], "pd", n=2.0, segm=4,
                       szer=_rozn(K.punkt(kat + 1, 2.4), K.punkt(kat - 1, 2.4)), konce=SZP, bez_decymacji=True))
    # gogle
    YC = 3.445
    cz.append(K.opaska(S, 3.62, 0.092, 0.030, 0.022, GRAFIT, ile=21, start=287.0, obrot=326.0))
    cz += gogle(S, K, YC, 0.690, 0.212, "s", [{"n": [-0.2, 0.75, 0.62, 0.70], "ton": "sj"}, {"ny": [-1.01, -0.55], "ton": "sd"}], ("1", "1", "2", "3", "4", "5", "6"),
                ((-0.475, 0.005, 0.115), (-0.375, 0.010, 0.105), (0.415, 0.005, 0.110)), nos=0.150, sz_nosa=0.160, gr=0.064, wys=0.070, ile=30)
    for zn in (1, -1):                                               # zaczepy gumy
        q = K.punkt(270 + 23.5 * zn, 3.62)
        cz.append(plyta(S, _dod(q, _rozn(K.punkt(270 + 23.5 * zn, 3.62, 0.1), q), 0.20), _rozn(K.punkt(270 + 23.5 * zn, 3.62, 0.1), q), (0, 1, 0), 0.044, 0.118, 0.052, ("ej", "ej", "e", "ed"),
                        segm=8, n=5.0, wierzch=0.86)[0])
    # nauszniki ze sznurkami
    for lus in (False, True):
        L = [nausznik(S, 1.010, 2.030, 2.90, 0.050, 0.480, 0.062, [ROZ] * 6, segm=12),
             nausznik(S, 1.075, 2.120, 2.90, 0.050, 0.385, 0.045, [BLEK, BLEK, BLEK, BLEK, ("cj", "cj", "c"), ("cj", "cj", "c")], segm=14)]
        pts = [(1.040, 2.070, 0.130), (1.085, 1.985, 0.220), (1.110, 1.900, 0.340), (1.105, 1.845, 0.430)]
        L.append(lina(S, pts, 0.034, ROZ, segm=6))
        L.append(klebek(S, (1.105, 1.790, 0.470), 0.082, PUCH, segm=8, n=5))
        cz += [lustro(v) for v in L] if lus else L
    c = (0.0, 4.060, -0.090)
    cz += pompon(SP, c, 0.340, PUCH, random.Random(7), ile=29)
    siatki = {S: _s("Head", 6000), SP: dict(_s("Head", 1200), ruch=ZG.ruch((0.0, 3.80, -0.05), (0.35, 0, 1), kat=3.0, okres=2.4, bieg_kat=8.0, bieg_okres=0.60))}
    return D_.rzecz("helm", "Czapka z Pomponem i Gogle", "Snowboarder Pompom Beanie & Goggles", _pole(0), siatki, cz, {}, {}, None, glowna=S, uszy=D_.uszy, okrywa=SZ.GLOWA_WIERZCH,
                    **HELM_KW)


def _wzor_ludowy(S, O, y, ile, od=0.0, do=1.0, kropki=0):
    """Szlak bluzy: różowe ząbki, czerwony pas, białe ząbki, biały pas, złota lamówka; y = (dół białego, dół czerwonego, góra czerwonego).
    Kolory pasów daje bryła (reguły `y`), tu są ząbki, lamówka i kropki (`kropki` = ile niebieskich na obwodzie)."""
    ob = Obwod(O, y[1])
    cz = [zeby(S, ob, y[2], 0.060, ile, "p", od=od, do=do), zeby(S, ob, y[1], (y[2] - y[1]) * 0.80, ile, "w", od=od, do=do)]
    ILE = max(9, int(ile * 0.9))
    cz.append(loft(S, [ob.punkt(ob.L * (od + (do - od) * i / ILE), 0.004, y[0]) for i in range(ILE + 1)], 0.026, 0.026, "y", n=2.6, segm=6, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.35, 1.01], "ton": "yj"}, {"ny": [-1.01, -0.35], "ton": "yd"}]))
    for i in range(kropki):
        q = ob.L * (od + (do - od) * (i + 0.5) / kropki)
        a, b = ob.punkt(q, 0.0, (y[0] + y[1]) / 2.0 + 0.008), ob.punkt(q, 0.1, (y[0] + y[1]) / 2.0 + 0.008)
        cz.append(kropka(S, a, _rozn(b, a), 0.028, "b"))
    return cz


def deskarz_klata():
    """Luźna bluza: miętowo-błękitny karczek, szlak w ząbki (czerwień, biel, złota lamówka, niebieskie kropki), przejście róż → fiolet,
    błękitna kieszeń-kangur w różowej obwódce, gruby różowy kaptur opadający na plecy, kremowe sznurki, różowe ściągacze."""
    S, SD, SG, SR = "Klata", "Poly", "Rekaw_Gora", "Rekaw"
    W = (1.275, 1.390, 1.520)
    Y = [0.860, 0.875, 0.975, 1.075, 1.175, W[0], W[1], W[2], 1.640, 1.87]
    O = Oslona(Y=Y, A=[0.826, 0.846, 0.848, 0.846, 0.843, 0.840, 0.836, 0.828, 0.808, 0.70], B=[0.702, 0.722, 0.726, 0.725, 0.721, 0.716, 0.708, 0.696, 0.670, 0.57], C=[0.008] * 10,
               N=[6.0, 6.0, 5.6, 5.2, 4.8, 4.5, 4.2, 3.9, 3.6, 3.2], ile=2)
    O.ys = list(Y)
    pas_ = [{"y": [Y[i], Y[i + 1]], "ton": t} for i, t in ((0, "f0"), (1, "f0"), (2, "f1"), (3, "f2"), (4, "f3"), (5, "w"), (6, "r"), (7, "c"), (8, "pc"))]
    cz = [O.bryla(S, "f0", pas_ + [{"ny": [-1.01, -0.6], "ton": "vd"}], segm=26, konce=SZP)]
    cz += _wzor_ludowy(S, O, W, 26, kropki=22)
    ob = Obwod(O, 1.455)
    for i in range(13):                                              # złote kropki na czerwonym pasie, z przodu
        q = ob.L * (0.5 + (i - 6) / 26.0)
        if i == 6 or abs(i - 6) == 1:
            continue
        a, b = ob.punkt(q, 0.0, 1.492), ob.punkt(q, 0.1, 1.492)
        cz.append(kropka(S, a, _rozn(b, a), 0.019, "y", gr=0.012, segm=5))
    # kieszeń-kangur z różowymi brzegami
    ys = (0.922, 1.020, 1.095, 1.152, 1.205)
    ws = (0.455, 0.455, 0.420, 0.355, 0.270)
    cz.append(loft(S, [_przod(O, 0, y, 0.014) for y in ys], ws, [0.034, 0.036, 0.036, 0.036, 0.030], "c", n=5.0, segm=12, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"y": [1.09, 1.3], "ton": "cj"}]))
    for zn in (1, -1):
        cz.append(pasek(S, [_dod(_przod(O, w * zn * 0.985, y, 0.024), (0, 0, 0)) for y, w in zip(ys[1:], ws[1:])], (1, 0.6 * zn, 0), 0.030, 0.034, ROZ if zn < 0 else ("p", "pd", "pj"), segm=8,
                        n=2.6))
    cz.append(pasek(S, [_przod(O, x, 1.207, 0.018) for x in (-0.285, 0.0, 0.285)], (0, 1, 0), 0.020, 0.032, ROZ, segm=6, n=2.6))
    p, n = _na_oslonie(O)(-0.19, 1.125)
    cz.append(blask(S, _dod(p, n, 0.050), n, 0.090, 0.020, "w", obrot=4, gr=0.006))
    # kaptur: gruby zwój wokół szyi i opuszczony worek na plecach
    cz += _kolnierz(S, [(0.050, 1.560, 0.880), (0.26, 1.640, 0.930), (0.58, 1.725, 0.880), (0.90, 1.800, 0.580), (1.025, 1.840, 0.10), (0.980, 1.860, -0.38), (0.750, 1.865, -0.735),
                        (0.38, 1.870, -0.875), (0.0, 1.870, -0.89)], 0.085, 0.135, 0.105, ("p", "pj", "pd", "p", "pj"))
    cz.append(loft(S, [(0, y, zz) for y, zz in ((1.210, -0.790), (1.260, -0.850), (1.400, -0.915), (1.580, -0.945), (1.740, -0.930), (1.850, -0.880))], [0.16, 0.36, 0.54, 0.66, 0.70, 0.62],
                   [0.050, 0.110, 0.165, 0.185, 0.165, 0.10], "p", n=2.5, segm=16, szer=(1, 0, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [0.30, 1.01], "ton": "pj"}, {"ny": [-1.01, -0.35], "ton": "pd"}]))
    cz.append(loft(S, [(x, 1.655 - 0.255 * (1 - (x / 0.56) ** 2), -1.070 - 0.052 * (1 - (x / 0.56) ** 2) + 0.21 * (abs(x) / 0.56) ** 3) for x in (-0.56, -0.42, -0.22, 0.0, 0.22, 0.42, 0.56)],
                   [0.010, 0.024, 0.030, 0.032, 0.030, 0.024, 0.010], 0.040, "pd", n=2.0, segm=6, szer=(0, 1, 0), konce=SZP, bez_decymacji=True))
    for zn in (1, -1):                                               # sznurki z węzełkiem
        x = 0.155 * zn
        cz.append(oczko(S, (x, 1.640, 1.022), (0.1 * zn, 0.1, 1), 0.040, ("sd", "sj"), srodek="ed", gr=0.024))
        pts = [(x, 1.635, 1.030), (x * 1.04, 1.560, 1.030), (x * 1.08, 1.460, 0.880), (x * 1.10, 1.330, 0.815), (x * 1.12, 1.235, 0.822)]
        cz.append(lina(S, pts, 0.026, KREMOWY, segm=6))
        cz.append(klebek(S, (x * 1.10, 1.315, 0.832), 0.046, ("kj", "k", "k", "kd"), (1.0, 0.85, 0.9), segm=8, n=4))
    # --- dół bluzy: fiolet i różowy ściągacz w prążki
    P = Oslona(Y=[0.455, 0.470, 0.585, 0.600, 0.625, 0.700, 0.790, 0.865], A=[0.826, 0.852, 0.853, 0.824, 0.857, 0.828, 0.805, 0.80], B=[0.762, 0.788, 0.788, 0.756, 0.785, 0.737, 0.705, 0.69],
               C=[-0.018] * 8, N=[4.8] * 4 + [5.2] * 4, ile=2)
    P.ys = list(P.Y)
    cz.append(P.bryla(SD, "f0", [{"ny": [0.5, 1.01], "ton": "f0j"}, {"y": [0.45, 0.599], "ton": "p"}, {"y": [0.585, 0.612], "ton": "pd"}, {"ny": [-1.01, -0.9], "ton": "x"}], segm=26, konce=SZP))
    cz += prazki(SD, Obwod(P, 0.530), 0.476, 0.580, 34, "pd", w=0.012, gr=0.012)
    # --- rękawy
    WR = (1.420, 1.510, 1.610)
    G = OslonaX(0.86, Y=[1.335, 1.350, WR[0], WR[1], WR[2], 1.75, 1.90], A=[0.340, 0.374, 0.375, 0.370, 0.362, 0.330, 0.24], B=[0.340, 0.374, 0.375, 0.370, 0.362, 0.330, 0.24], C=[0.0] * 7, N=[2.6] * 7, ile=2)
    G.ys = list(G.Y)
    cz.append(G.bryla(SG, "p", [{"y": [WR[0], WR[1]], "ton": "w"}, {"y": [WR[1], WR[2]], "ton": "r"}, {"y": [WR[2], 1.75], "ton": "c"}, {"y": [1.75, 2.0], "ton": "m"}, {"ny": [-1.01, -0.5], "ton": "pd"}],
                      segm=18, konce=SZP))
    cz += _wzor_ludowy(SG, G, WR, 12, kropki=9)
    L = OslonaX(0.86, Y=[1.130, 1.150, 1.215, 1.290, 1.370, 1.480], A=[0.300, 0.362, 0.376, 0.376, 0.366, 0.300], B=[0.300, 0.362, 0.376, 0.376, 0.366, 0.300], C=[0.0] * 6, N=[2.6] * 6, ile=2)
    L.ys = list(L.Y)
    cz.append(L.bryla(SR, "f1", [{"y": [1.13, 1.215], "ton": "f0"}, {"y": [1.290, 1.370], "ton": "f2"}, {"y": [1.370, 1.5], "ton": "f3"}, {"ny": [-1.01, -0.6], "ton": "f0d"}], segm=18, konce=SZP))
    M = OslonaX(0.86, Y=[1.050, 1.065, 1.150, 1.165], A=[0.300, 0.328, 0.328, 0.30], B=[0.300, 0.328, 0.328, 0.30], C=[0.0] * 4, N=[2.6] * 4, ile=2)
    M.ys = list(M.Y)
    cz.append(M.bryla(SR, "p", [{"ny": [0.4, 1.01], "ton": "pj"}, {"ny": [-1.01, -0.4], "ton": "pd"}], segm=16, konce=SZP))
    cz += prazki(SR, Obwod(M, 1.105), 1.070, 1.140, 14, "pd", w=0.012, gr=0.012)
    return D_.rzecz("klata", "Luźna Bluza z Kapturem", "Snowboarder Baggy Hoodie", _pole(1),
                    {S: _s("UpperTorso", 5000), SD: _s("LowerTorso", 1200), SG: _s("LeftUpperArm", 900, para="x"), SR: _s("LeftLowerArm", 800, para="x")}, cz, {}, {}, None, **KLATA_KW)


def deskarz_rekawice():
    """Grube rękawice: różowe palce, lilaróż, fioletowa łata na wierzchu, grafitowy pasek ze sprzączką i błękitne futerko mankietu."""
    S = "Rekawica"
    O = OslonaX(RX, Y=[0.57, 0.66, 0.80, 0.90, 0.965, 1.02, 1.09, 1.12, 1.14], A=[0.22, 0.320, 0.350, 0.332, 0.305, 0.300, 0.290, 0.27, 0.20],
                B=[0.22, 0.305, 0.335, 0.322, 0.300, 0.295, 0.285, 0.27, 0.20], C=[0.0] * 9, N=[2.6] * 9, ile=2)
    O.ys = list(O.Y)
    cz = [O.bryla(S, "p", [{"kat": [195, 225], "ton": "pj"}, {"kat": [315, 345], "ton": "pd"}, {"y": [0.96, 1.2], "ton": "v"}], segm=18, konce=SZP)]
    for dx, r, y, zz, t in ((-0.205, 0.148, 0.680, 0.190, ("pj", "p", "p", "pd")), (0.0, 0.162, 0.652, 0.225, ("zj", "z", "z", "zd")), (0.205, 0.148, 0.680, 0.190, ("pj", "p", "p", "pd"))):
        p_, sk = (RX + dx, y, zz), (0.98, 1.36, 1.05)
        cz.append(klebek(S, p_, r, t, sk, segm=12, n=6))
        cz.append(blask(S, _dod(p_, (-r * 0.36, r * 0.30, r * 0.94)), (-0.35, 0.15, 1), 0.024, 0.050, "w", obrot=-10, gr=0.008, segm=7))
    for zn in (1, -1):
        cz.append(klebek(S, (RX + 0.335 * zn, 0.80, 0.07), 0.138, ("zj", "z", "z", "zd"), (0.84, 1.26, 1.0), segm=10, n=6))
    pp = _przod(O, RX, 0.880)
    cz.append(plyta(S, _dod(pp, (0, 0, 1), -0.012), (0, 0.06, 1), (0, 1, 0), 0.215, 0.092, 0.060, ("v", "vj", "vd", "vd"), segm=12, n=4.0, wierzch=0.88)[0])
    cz.append(_pas_po(S, O, 0.995, 19, 0.048, 0.030, 0.012, "e", [{"ny": [0.4, 1.01], "ton": "ej"}, {"ny": [-1.01, -0.4], "ton": "ed"}], n=3.4))
    p_ = _przod(O, RX - 0.040, 0.995, 0.052)
    cz.append(ramka(S, p_, (-0.08, 0, 1), (0, 1, 0), 0.066, 0.066, 0.020, STAL, ile=12))
    krag = lambda u: (RX + 0.300 * math.cos(2 * math.pi * u), 1.120, 0.294 * math.sin(2 * math.pi * u))              # noqa: E731
    zew = lambda u: (math.cos(2 * math.pi * u), 0.0, math.sin(2 * math.pi * u))                                      # noqa: E731
    cz += kozuch(S, krag, 10, 0.094, PUCH, random.Random(5), zew=zew, rzedy=(-30.0, 32.0), przod=(0, 1, 0), segm=6, n=4, wal=0.92, ile_walu=15, zamkniety=True, odsun=0.50, guz=0.68)
    return D_.rzecz("rekawice", "Grube Rękawice z Futerkiem", "Snowboarder Fluffy Cuff Gloves", _pole(2), {S: _s("LeftHand", 2400, para="x")}, cz, {}, {}, None, zakrywa=SZ.DLONIE_ZAKRYWA)


def naklejka(S, p, nrm, r, ton, znak=None, segm=12):
    """Okrągła naklejka z białym brzegiem; znak = („gora” | „slonce” | „lapka” | „kropki”, ton)."""
    N, A, B = _uklad(nrm)
    cz = [kropka(S, p, N, r, "w", gr=0.012, segm=segm), kropka(S, p, N, r * 0.80, ton, gr=0.019, segm=segm)]

    def q(x, y, w=0.022):
        return _dod(_dod(_dod(p, A, x * r), B, y * r), N, w)
    if znak and znak[0] == "gora":
        cz.append(loft(S, [q(x, (y - 0.45) / 2.0) for x, y in ((-0.62, -0.38), (-0.20, 0.42), (0.02, 0.05), (0.24, 0.26), (0.62, -0.38))], [(y + 0.45) / 2.0 * r for y in (-0.38, 0.42, 0.05, 0.26, -0.38)],
                       0.008, znak[1], n=2.6, segm=6, szer=B, konce=SZP, bez_decymacji=True))
    elif znak and znak[0] == "slonce":
        cz.append(kropka(S, q(0, 0.05, 0.016), N, r * 0.40, znak[1], gr=0.010, segm=8))
        cz.append(loft(S, [q(-0.62, -0.38), q(0.62, -0.38)], r * 0.11, 0.008, znak[1], n=2.6, segm=6, szer=B, konce=SZP, bez_decymacji=True))
    elif znak and znak[0] == "lapka":
        cz.append(kropka(S, q(0, -0.18, 0.016), N, r * 0.32, znak[1], gr=0.010, segm=7))
        for x, y in ((-0.38, 0.22), (0.0, 0.42), (0.38, 0.22)):
            cz.append(kropka(S, q(x, y, 0.016), N, r * 0.16, znak[1], gr=0.010, segm=5))
    return cz


def deskarz_pas():
    """Beżowy pas oklejony okrągłymi naklejkami ze srebrną klamrą; na sznurku wisi papierowa metka z karnetu."""
    S = "Pas"
    Y0, YS, Y1 = 0.665, 0.77, 0.875
    CZ = SZ.Pas.CZ
    b, ob = _pas_skorzany(S, tr("l"), "lc", Y0=0.650, Y1=0.890, A=0.905, rant=0.010)
    cz, s0 = [b], ob.L / 2.0
    zk = CZ + 0.795 + 0.036
    cz.append(ramka(S, (-0.050, YS, zk), (0, 0, 1), (0, 1, 0), 0.160, 0.150, 0.036, STAL, gr=0.032, ile=16))
    cz.append(loft(S, [(-0.205, YS, zk + 0.022), (-0.060, YS, zk + 0.034), (0.020, YS, zk + 0.030)], [0.028, 0.026, 0.022], [0.022, 0.022, 0.016], "sj", n=2.4, segm=6, szer=(0, 1, 0), konce=SZP,
                   bez_decymacji=True, tony=[{"ny": [-1.01, -0.3], "ton": "sd"}]))
    for ds, dy, r, t, zz in ((-0.360, 0.022, 0.098, "b", ("gora", "w")), (-0.580, -0.020, 0.096, "r", ("lapka", "w")), (-0.800, 0.020, 0.096, "q", ("slonce", "y")),
                             (0.265, 0.015, 0.100, "g", ("lapka", "w")), (0.480, -0.018, 0.098, "q", ("slonce", "y")), (0.700, 0.018, 0.098, "b", ("gora", "w")),
                             (1.120, 0.0, 0.094, "p", None), (-1.120, 0.0, 0.094, "g", None), (1.700, 0.0, 0.094, "q", None), (-1.700, 0.0, 0.094, "b", None)):
        s = s0 + ds
        cz += naklejka(S, ob.punkt(s, 0.010, YS + dy), _rozn(ob.punkt(s, 0.1, YS), ob.punkt(s, 0.0, YS)), r, t, zz, segm=12 if abs(ds) < 0.9 else 8)
    # metka na sznurku
    s = s0 + 0.590
    g = ob.punkt(s, 0.062, Y0 - 0.055)
    for d in (-0.020, 0.020):
        cz.append(pasek(S, [ob.punkt(s + d, w, y) for w, y in ((0.0, Y1 + 0.040), (0.045, Y1 + 0.028), (0.062, YS), (0.064, Y0 - 0.01), (0.060, Y0 - 0.075))], (1, 0, 0), 0.016, 0.016, tr("k"), segm=5, n=2.0))
    t = ob.styczna(s)
    nz = _jedn(_dod(_il(t, (0, 1, 0)), (0, 0, 0)))
    nz = nz if nz[2] > 0 else tuple(-v for v in nz)
    gora = _jedn(_dod((0, 1, 0), t, 0.10))
    pl, na = plyta(S, _dod(_dod(g, gora, -0.165), nz, 0.0), nz, gora, 0.115, 0.165, 0.030, ("kj", "kj", "kd", "kd"), segm=12, n=7.0, wierzch=0.95)
    cz.append(pl)
    cz.append(oczko(S, na(0.0, 0.78, -0.004), nz, 0.024, ("sd", "sj"), srodek="lc", gr=0.012, segm=7))
    for v in (0.46, -0.62):                                          # kreski perforacji (bez liter)
        for u in (-0.60, -0.20, 0.20, 0.60):
            cz.append(loft(S, [na(u - 0.12, v, 0.002), na(u + 0.12, v, 0.002)], 0.008, 0.006, "kd", n=2.0, segm=4, szer=na.gora, konce=SZP, bez_decymacji=True))
    return D_.rzecz("pas", "Pas z Naklejkami", "Snowboarder Sticker Belt", _pole(3), {S: _s("LowerTorso", 2600)}, cz, {}, {}, None, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def deskarz_buty():
    """Pękate buty snowboardowe: różowo-lila cholewa z błękitnym bokiem i szarym językiem, srebrny pasek ze sprzączką na podbiciu, błękitny
    nosek i gruba jasna podeszwa z nacięciami."""
    SG, SS = "But_Golen", "But_Stopa"
    G = OslonaX(BX, Y=[0.15, 0.24, 0.36, 0.50, 0.555], A=[0.292, 0.280, 0.280, 0.290, 0.27], B=[0.292, 0.280, 0.280, 0.290, 0.27], C=[0.0] * 5, N=[3.0] * 5, ile=5)
    cz = [G.bryla(SG, "h1", [{"ny": [-1.01, -0.4], "ton": "h1d"}, {"kat": [310, 360], "ton": "c"}, {"kat": [0, 50], "ton": "c"}, {"kat": [130, 230], "ton": "c"}, {"kat": [60, 120], "ton": "h1d"},
                              {"ny": [0.5, 1.01], "ton": "x"}], segm=18, konce=SZP)]
    cz.append(_pas_po(SG, G, 0.565, 19, 0.034, 0.042, 0.004, "p", [{"ny": [0.3, 1.01], "ton": "pj"}, {"ny": [-1.01, -0.4], "ton": "pd"}], n=2.4))
    cz.append(_pas_po(SG, G, 0.430, 19, 0.052, 0.032, 0.016, "s", [{"ny": [0.4, 1.01], "ton": "sj"}, {"ny": [-1.01, -0.4], "ton": "sd"}], n=3.4))
    st, wi = stopa(SS, [(-0.315, 0.200, 0.110, 0.260), (-0.265, 0.290, 0.090, 0.330), (0.040, 0.306, 0.090, 0.378), (0.300, 0.318, 0.090, 0.380), (0.600, 0.314, 0.090, 0.345),
                        (0.735, 0.278, 0.090, 0.290), (0.815, 0.212, 0.095, 0.230), (0.852, 0.110, 0.110, 0.180)], "cd", [], n=2.9, segm=16)
    LILA = tr("h1")
    cz.append(pasma(st, [LILA] * 4 + [BLEK] * 3, jasny=[0.80, 1.01], cien=[-1.01, -0.1]))
    cz.append(pasek_stopy(SS, wi, 0.605, 0.312, 0.024, 0.022, ROZ, dz=0.0, wys=0.004))
    pts = [wi(0.312 * math.sin(math.pi / 2 * u), 0.480 - 0.07 * u * u, 0.018) for u in (-1.0, -0.75, -0.42, 0.0, 0.42, 0.75, 1.0)]
    cz.append(pasek(SS, pts, (0, 0, 1), 0.066, 0.030, STAL, segm=8, n=4.0))
    p_, q_ = wi(0.100, 0.476, 0.052), wi(0.100, 0.476, 0.152)
    cz.append(ramka(SS, p_, _rozn(q_, p_), (0, 0, -1), 0.070, 0.078, 0.021, FIOL, ile=12))
    cz.append(blask(SS, wi(-0.115, 0.705, 0.0), (-0.30, 0.80, 0.50), 0.070, 0.028, "w", obrot=12, gr=0.008))
    cz.append(loft(SS, [(BX, 0.075, z_) for z_ in (-0.370, -0.325, 0.20, 0.56, 0.735, 0.845, 0.895)], [0.215, 0.292, 0.316, 0.332, 0.296, 0.218, 0.110], [0.048, 0.060, 0.060, 0.060, 0.060, 0.060, 0.048],
                   "t", n=3.4, segm=10, szer=(1, 0, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "tj"}, {"ny": [-1.01, -0.4], "ton": "td"}]))
    for z_, w in ((-0.16, 0.302), (0.05, 0.313), (0.40, 0.330), (0.60, 0.328)):                    # nacięcia podeszwy
        cz.append(loft(SS, [(BX - w, 0.058, z_), (BX + w, 0.058, z_)], 0.034, 0.016, "td", n=3.0, segm=6, szer=(0, 1, 0), konce=SZP, bez_decymacji=True))
    return D_.rzecz("buty", "Buty Snowboardowe", "Snowboarder Strap Boots", _pole(4), {SG: _s("LeftLowerLeg", 1300, para="x"), SS: _s("LeftFoot", 1600, para="x")}, cz, {}, {}, None,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def deskarz():
    return D_.zestaw("Zwiadowca, Góry", [deskarz_helm(), deskarz_klata(), deskarz_rekawice(), deskarz_pas(), deskarz_buty()])


# =========================================================================== CZARODZIEJ KAKAO (Mag, Góry, zwykły Lv 41)
# Wełniana czapka-szpic (norweskie pasy z zygzakiem, wielka gwiazda na czole, czubek przechylony w bok z pomponem, długie nauszniki);
# gruby kremowy sweter z pasem gwiazd i futrzanym kołnierzem; jednopalczaste rękawice w warkocze; skórzany pas z emaliowanym kubkiem
# kakao i piankami (kołysze się); wełniane skarpety z czerwonym noskiem i piętą. Broń: Patyk z Pianką.
PK = {"k": "FFD7A3", "kj": "FFF6E4", "kd": "F6C48C", "kc": "E0A56E",                                       # ciepły krem wełny (pomiar w Studio)
      "r": "C23F38", "rj": "DB5D4C", "rd": "932D36", "rc": "5E2230", "u": "F0A09C",                        # czerwień, bordowe wnętrze, uszy
      "w": "FFFFFF", "f": "FFF3E2", "fm": "FAD9B4", "fd": "E8B68A",                                        # futro kołnierza, pompon
      "l": "935F42", "lj": "BA855C", "ld": "673F34", "lc": "472C2D", "s": "B3BBC8", "sj": "E8EDF3", "sd": "7A8398",      # skóra, stal
      "o": "C08F58", "oj": "E2BC80", "od": "8A5E3E",                                                       # sznurek
      "b": "6CBCEC", "bj": "B6E4FC", "bd": "4688C2", "c": "7C4531", "cj": "9C6246"}                          # kubek i kakao
K_ = ZestawZwykly("gory_zwykly_kakao", "Czarodziej Kakao", "mag", _arkusz("gory_zwykly_kakao"), PK, "FFFFFF", "FFFFFF", uszy="k")
KREMW, CZERW, FUTRO, SZNUR = tr("k"), tr("r"), ("w", "f", "fm", "fd"), tr("o")
WELNA = ("k", None, "kd")                                            # krem bez jasnych plam (na stożku czapki światło robi swoje)
BEZ_KONCOW = ("brak", "brak")


class Szpic(Skos):
    """Skorupa `Skos` z czubkiem przechylonym także w bok: pierscienie = [(s, fi, dx, a, b, n)], dx = przesunięcie środka w +X.
    `punkt(kat, u, wys)` i `bryla` jak w `Skos`; `przod` nie działa na przechylonej części — wzory kłaść przez `ObwodSkosu`."""

    def __init__(self, P0, pierscienie):
        Skos.__init__(self, P0, [(s, fi, a, b, n) for s, fi, _dx, a, b, n in pierscienie])
        self.P = [_dod(p, (1, 0, 0), q[2]) for p, q in zip(self.P, pierscienie)]
        m, A = len(self.P), (1.0, 0.0, 0.0)
        self.T = [_jedn(_rozn(self.P[min(i + 1, m - 1)], self.P[max(i - 1, 0)])) for i in range(m)]
        self.A = []
        for T in self.T:                                             # transport ramki jak w lofcie
            A = _jedn(_dod(A, T, -_sk(A, T)))
            self.A.append(A)

    def _pkt(self, x, zl, u):
        c, T, A = self._w(self.P, u), _jedn(self._w(self.T, u)), _jedn(self._w(self.A, u))
        return _dod(_dod(c, A, x), _il(T, A), zl)


class ObwodSkosu:
    """Obwód skorupy `Skos` / `Szpic` na drodze y0 (w jednostkach s pierścieni), z tym samym wywołaniem co `Obwod`: `punkt(s, wys, y)`,
    `styczna(s)`, `L`; s = 0 środek tyłu, s = L/2 środek przodu — szlaki `zygzak`, `zeby`, `prazki`, `gwiazda` leżą też na czapce."""

    def __init__(self, K, y0):
        import numpy as np
        self.K, self.y = K, y0
        self.k = [90.0 + i for i in range(361)]
        P = np.array([K.punkt(k, self._u(y0)) for k in self.k])
        self.s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        self.L = float(self.s[-1])

    def _u(self, y):
        import numpy as np
        return float(np.interp(y, self.K.s, range(len(self.K.s))))

    def punkt(self, s, wys=0.0, y=None):
        import numpy as np
        return self.K.punkt(float(np.interp(s % self.L, self.s, self.k)), self._u(self.y if y is None else y), wys)

    def styczna(self, s):
        return _jedn(_rozn(self.punkt(s + 0.02), self.punkt(s - 0.02)))


def zygzak(S, pkt, ile, h, ton, r=0.020, gr=0.014, segm=4):
    """Zygzak wzoru norweskiego jako jedna nitka: pkt(u, v) → punkt na powierzchni (u 0–1 wzdłuż szlaku, v = odchyłka w górę),
    `ile` = ząbków, h = pół wysokości, r / gr = pół grubości nitki w górę i na zewnątrz."""
    return loft(S, [pkt(i / (2.0 * ile), h if i % 2 else -h) for i in range(2 * ile + 1)], r, gr, ton, n=2.0, segm=segm, szer=(0, 1, 0), konce=SZP, bez_decymacji=True)


def _po_obwodzie(ob, y, wys=0.004):
    return lambda u, v: ob.punkt(ob.L * u, wys, y + v)


def gwiazda(S, na, r, ton, wys=0.006, gr=0.013, w=0.185, od=0.10, obrot=22.5, ramiona=8):
    """Ośmioramienna gwiazda norweska z płaskich rombów: na(u, v, wys) → punkt powierzchni (u w bok, v w górę od środka gwiazdy)."""
    cz = []
    for i in range(ramiona):
        k = math.radians(obrot + 360.0 * i / ramiona)
        c, s = math.cos(k), math.sin(k)
        q = lambda d, p=0.0: na((c * d - s * p) * r, (s * d + c * p) * r, wys)                                       # noqa: E731
        cz.append(loft(S, [q(od), q(0.56), q(1.0)], [0.004, w * r, 0.004], [0.004, gr, 0.004], ton, n=2.0, segm=4, szer=_rozn(q(0.56, 0.1), q(0.56, -0.1)), konce=BEZ_KONCOW,
                       bez_decymacji=True))
    return cz


def _gwiazdy(S, ob, y, ile, r, ton, romb=0.0, faza=0.0, pomin=None, wys=0.008):
    """Szlak gwiazd równo po obwodzie, z małym rombem w połowie odstępu."""
    cz = []
    for i in range(ile):
        s = ob.L * (i + faza) / ile
        if not (pomin and pomin(i)):
            cz += gwiazda(S, lambda u, v, w, s=s: ob.punkt(s + u, w, y + v), r, ton, wys=wys)
        if romb:
            s += ob.L * 0.5 / ile
            cz.append(kropka(S, ob.punkt(s, 0.0, y), _rozn(ob.punkt(s, 0.1, y), ob.punkt(s, 0.0, y)), romb, ton, gr=0.014, segm=4))
    return cz


def przerywana(S, ob, y, ile, tony, r=0.016, gr=0.012, wys=0.002):
    """Przerywana linia ściegu: jedna nitka z odcinkami na zmianę w dwóch tonach (kreska i tło)."""
    return pasma(loft(S, [ob.punkt(ob.L * i / ile, wys, y) for i in range(ile + 1)], r, gr, tony[1], n=2.0, segm=4, szer=(0, 1, 0), konce=SZP, bez_decymacji=True),
                 [tony[i % 2] for i in range(ile)])


def warkocz(S, na, rzedy, dy, w, tony, gr=0.022, sz=0.036):
    """Kolumna ściegu „warkocz” (V nad V): na(u, v, wys) → punkt powierzchni, rzedy = v dołów kolejnych V, dy = skok, w = pół
    szerokości kolumny; tony = (lewe listki, prawe listki)."""
    cz = []
    for v in rzedy:
        for zn, ton in ((-1, tony[0]), (1, tony[1])):
            q = lambda u, e: na(zn * w * u, v + dy * e, 0.004)                                                       # noqa: E731
            cz.append(loft(S, [q(0.04, -0.10), q(0.50, 0.42), q(0.98, 1.06)], [0.010, sz, 0.010], [0.006, gr, 0.006], ton, n=2.2, segm=6, szer=_rozn(q(0.80, 0.20), q(0.20, 0.66)),
                           konce=BEZ_KONCOW, bez_decymacji=True))
    return cz


def kubek(S, gora, r, h, tony, kakao, pianki, przechyl=16.0, ucho=1.0, segm=18):
    """Emaliowany kubek przechylony ku patrzącemu: gora = środek brzegu, r × h, tony = (baza, jasny, cień), kakao = (ton, jasny),
    pianki = (wierzch, cień); `ucho` = strona ucha (+1 = +X). Zwraca (części, lok) — lok(x, y, z) = punkt w układzie kubka."""
    b, j, d = tony
    kt = math.radians(przechyl)
    U, W = (0.0, math.cos(kt), math.sin(kt)), (0.0, -math.sin(kt), math.cos(kt))
    D = _dod(gora, U, -h)

    def lok(x, y, z):
        return _dod(_dod(_dod(D, U, y), W, z), (1, 0, 0), x)
    PROF = [(0.0, 0.0), (r * 0.80, 0.0), (r * 0.93, h * 0.06), (r * 0.98, h * 0.30), (r, h * 0.90), (r * 1.11, h * 0.925), (r * 1.13, h * 0.965), (r * 1.09, h), (r * 0.92, h * 0.985),
            (r * 0.88, h * 0.86), (0.0, h * 0.86)]
    cz = [{"typ": "obrot", "siatka": S, "profil": [list(p) for p in PROF], "srodek": list(D), "segm": segm, "rot": [przechyl, 0, 0], "ton": b, "bez_decymacji": True,
           "tony": [{"n": [-0.62, 0.0, 0.78, 0.86], "ton": j}, {"n": [0.92, 0.0, 0.10, 0.62], "ton": d}, {"seg": [0, 1], "ton": d}, {"seg": [4, 7], "ton": b}, {"seg": [5, 7], "ton": j},
                    {"seg": [8, 8], "ton": d}, {"seg": [9, 9], "ton": kakao[0]}]}]
    cz.append(loft(S, [lok(ucho * x, y, 0.0) for x, y in ((r * 0.94, h * 0.80), (r + 0.050, h * 0.83), (r + 0.112, h * 0.70), (r + 0.118, h * 0.48), (r + 0.070, h * 0.27), (r * 0.94, h * 0.20))],
                   0.036, 0.027, b, n=2.6, segm=8, szer=(0, 0, 1), konce=SZP, bez_decymacji=True, ile=11, tony=[{"n": [0.3 * ucho, 0.75, 0.55, 0.60], "ton": j}, {"n": [0.2 * ucho, -0.9, 0.0, 0.5], "ton": d}]))
    cz.append(blask(S, lok(-r * 0.60, h * 0.55, r * 0.80), _rozn(lok(-0.60, 0.0, 0.80), lok(0, 0, 0)), 0.020, h * 0.24, "w", gr=0.006))
    cz.append(loft(S, [lok(r * 0.62 * math.sin(k), h * 0.868, r * 0.62 * math.cos(k)) for k in (math.radians(v) for v in (-30, 0, 30, 62))], [0.006, 0.014, 0.014, 0.006], 0.006, kakao[1], n=2.0, segm=4,
                   szer=W, konce=BEZ_KONCOW, bez_decymacji=True))
    for x, z, ob, w in ((-r * 0.36, r * 0.10, 24, 1.0), (r * 0.40, -r * 0.08, -28, 0.94)):      # pianki: krótkie pulchne walce
        q = lok(x, h * 0.91, z)
        o = _dod(_dod((0, 0, 0), U, 0.92), (math.cos(math.radians(ob)), 0, math.sin(math.radians(ob))), 0.40)
        cz.append(loft(S, [_dod(q, _jedn(o), e * r * 0.24 * w) for e in (-1, 1)], r * 0.31 * w, r * 0.31 * w, pianki[0], n=2.4, segm=10, szer=(1, 0, 0), kopula=0.55, bez_decymacji=True,
                       tony=[{"ny": [-1.01, 0.15], "ton": pianki[1]}]))
    return cz, lok


CZUB = [(-0.004, 16, 0.0, 0.80, 0.72, 3.3), (0.0, 16, 0.0, 1.05, 0.97, 3.3), (0.03, 16, 0.0, 1.095, 1.015, 3.3), (0.11, 15.5, 0.0, 1.100, 1.022, 3.4), (0.40, 13, 0.0, 1.100, 1.022, 3.4),
        (0.48, 12.5, 0.0, 1.090, 1.012, 3.4), (0.62, 12, 0.01, 1.045, 0.975, 3.2), (0.80, 12, 0.03, 0.920, 0.865, 2.8), (0.99, 13, 0.065, 0.760, 0.710, 2.5), (1.18, 15, 0.120, 0.605, 0.570, 2.4),
        (1.33, 18, 0.185, 0.480, 0.455, 2.3), (1.46, 23, 0.260, 0.370, 0.355, 2.2), (1.58, 30, 0.340, 0.275, 0.268, 2.1), (1.68, 38, 0.425, 0.205, 0.200, 2.0), (1.76, 44, 0.505, 0.150, 0.150, 2.0)]


def kakao_helm():
    """Czapka-szpic: prążkowany brzeg nad czołem, czerwony pas z kremowym zygzakiem, kremowe pole z wielką gwiazdą, drugi pas, prążkowany
    czubek przechylony w bok od broni i pompon; nauszniki i kark w pasy, bordowe wnętrze."""
    S = "Helm"
    K, T = Szpic((0, 2.77, 0.06), CZUB), Skos((0, 2.325, -0.17), KARK41)
    cz = [pasma(K.bryla(S, "k", [{"ny": [-1.01, -0.72], "ton": "rc"}], segm=24), [None, "kd"] + [CZERW] * 2 + [WELNA] * 4 + [CZERW] + [WELNA] * 5, jasny=[0.72, 1.01], cien=[-1.01, -0.15]),
          pasma(T.bryla(S, "k", [{"ny": [-1.01, -0.70], "ton": "rc"}], segm=24), [CZERW] * 3 + [KREMW, CZERW, KREMW, KREMW], jasny=[0.72, 1.01], cien=[-1.01, -0.5])]
    # szlaki
    O1, O2, O3 = ObwodSkosu(K, 0.255), ObwodSkosu(K, 1.085), ObwodSkosu(K, 0.70)
    cz.append(zygzak(S, _po_obwodzie(O1, 0.262, 0.006), 19, 0.066, "kj", r=0.030, gr=0.020))
    cz.append(zygzak(S, _po_obwodzie(O2, 1.085, 0.006), 13, 0.044, "kj", r=0.024, gr=0.018))
    cz.append(przerywana(S, ObwodSkosu(K, 0.505), 0.505, 44, ("r", "k"), r=0.018))
    cz.append(przerywana(S, ObwodSkosu(K, 0.935), 0.935, 32, ("r", "k"), r=0.018))
    for s0 in (O3.L / 2.0, 0.0):
        cz += gwiazda(S, lambda u, v, w, s0=s0: O3.punkt(s0 + u, w, 0.715 + v), 0.235, "r", wys=0.010, gr=0.020, w=0.205)
        for zn in (1, -1):
            p = O3.punkt(s0 + zn * 0.355, 0.0, 0.70)
            cz.append(kropka(S, p, _rozn(O3.punkt(s0 + zn * 0.355, 0.1, 0.70), p), 0.052, "r", gr=0.016, segm=4))
    for zn in (0.25, 0.75):                                          # mniejsze gwiazdy na bokach
        cz += gwiazda(S, lambda u, v, w, s0=O3.L * zn: O3.punkt(s0 + u, w, 0.715 + v), 0.165, "r", wys=0.010, gr=0.018)
    # prążki czubka i pompon
    for kat in range(0, 360, 36):
        cz.append(loft(S, [K.punkt(kat + 9, u, 0.002) for u in (9.25, 10.4, 11.8, 13.6)], [0.008, 0.015, 0.013, 0.007], 0.011, "kc", n=2.0, segm=4, szer=_rozn(K.punkt(kat + 12, 10), K.punkt(kat + 6, 10)),
                       konce=BEZ_KONCOW, bez_decymacji=True))
    cz += pompon(S, _dod(K.P[-1], K.T[-1], 0.150), 0.255, FUTRO, random.Random(12), ile=24)
    # prążkowany brzeg nad twarzą
    cz.append(K.opaska(S, 1.75, 0.086, 0.054, 0.010, ("k", "kj", "kd"), ile=19, start=188.0, obrot=164.0, segm=8, n=2.8))
    for i in range(19):
        kat = 192.0 + 156.0 * i / 18.0
        cz.append(loft(S, [K.punkt(kat, u, w) for u, w in ((1.10, 0.050), (1.75, 0.066), (2.55, 0.048))], [0.008, 0.014, 0.008], 0.011, "kc", n=2.0, segm=4,
                       szer=_rozn(K.punkt(kat + 1, 2), K.punkt(kat - 1, 2)), konce=BEZ_KONCOW, bez_decymacji=True))
    # nauszniki
    for lus in (False, True):
        L = [nausznik(S, 0.985, 2.055, 3.02, 0.075, 0.440, 0.060, [("rc", "rc", "rc")] * 6, segm=12),
             nausznik(S, 1.055, 2.000, 3.02, 0.010, 0.460, 0.064, [CZERW, CZERW, CZERW, KREMW, CZERW, KREMW, KREMW, KREMW, CZERW], segm=16)]
        L.append(zygzak(S, lambda u, v: (1.119, 2.680 + v, -0.300 + 0.620 * u), 4, 0.046, "r", r=0.026, gr=0.014))
        cz += [lustro(v) for v in L] if lus else L
    return K_.rzecz("helm", "Wełniana Czapka-Szpic z Pomponem", "Hot Cocoa Wizard Pompom Stocking Hat", _pole(0), {S: _s("Head", 6000)}, cz, {}, {}, None, uszy=K_.uszy,
                    okrywa=SZ.GLOWA_WIERZCH, **HELM_KW)


def kakao_klata():
    """Gruby sweter: czerwony pas z kremowymi gwiazdami, czerwone zygzaki nad nim i pod nim, dolny pas z zygzakiem, prążkowane ściągacze i
    puszysty futrzany kołnierz w V."""
    S, SD, SG, SR = "Klata", "Poly", "Rekaw_Gora", "Rekaw"
    W = (1.085, 1.425)
    Y = [0.860, 0.875, 0.980, W[0], 1.250, W[1], 1.550, 1.690, 1.87]
    O = Oslona(Y=Y, A=[0.816, 0.834, 0.837, 0.835, 0.833, 0.830, 0.822, 0.796, 0.70], B=[0.692, 0.711, 0.716, 0.715, 0.713, 0.706, 0.692, 0.660, 0.57], C=[0.008] * 9,
               N=[6.0, 6.0, 5.6, 5.2, 4.8, 4.4, 4.0, 3.6, 3.2], ile=2)
    O.ys = list(Y)
    cz = [O.bryla(S, "k", [{"y": [W[0], W[1]], "ton": "r"}, {"ny": [-1.01, -0.6], "ton": "kd"}, {"y": [1.70, 2.0], "ton": "rc"}], segm=28, konce=SZP)]
    ob = Obwod(O, 1.255)
    cz += _gwiazdy(S, ob, 1.255, 11, 0.152, "kj", romb=0.038, faza=0.5)
    for y in (1.018, 1.492):
        cz.append(zygzak(S, _po_obwodzie(ob, y), 18, 0.036, "r", r=0.022, gr=0.015))
    # futrzany kołnierz
    PT = po_lamanej([(0.0, 1.500, 0.840), (0.150, 1.575, 0.885), (0.36, 1.660, 0.905), (0.63, 1.735, 0.835), (0.90, 1.800, 0.545), (1.000, 1.838, 0.09), (0.955, 1.852, -0.38), (0.735, 1.852, -0.715),
                     (0.38, 1.852, -0.850), (0.0, 1.852, -0.865)])

    def kr(u):
        x, y, z = PT(2 * u if u <= 0.5 else 2 - 2 * u)
        return (x if u <= 0.5 else -x, y, z)
    cz += kozuch(S, kr, 18, lambda u: 0.108 + 0.022 * min(1.0, 6 * min(u, 1 - u)), FUTRO, random.Random(3), zew=lambda u: (kr(u)[0], 0.0, kr(u)[2] * 1.2), rzedy=(-26.0, 34.0), przod=(0, 1, 0), segm=6, n=4,
                 wal=0.92, ile_walu=25, zamkniety=True, odsun=0.46, guz=0.72)
    # --- dół swetra: czerwony pas z zygzakiem i prążkowany ściągacz
    P = Oslona(Y=[0.455, 0.470, 0.545, 0.560, 0.575, 0.690, 0.790, 0.865], A=[0.824, 0.850, 0.850, 0.824, 0.848, 0.830, 0.803, 0.80], B=[0.760, 0.786, 0.785, 0.756, 0.777, 0.737, 0.703, 0.69],
               C=[-0.018] * 8, N=[4.8] * 4 + [5.2] * 4, ile=2)
    P.ys = list(P.Y)
    cz.append(P.bryla(SD, "k", [{"y": [0.572, 0.70], "ton": "r"}, {"y": [0.545, 0.575], "ton": "rd"}, {"ny": [0.5, 1.01], "y": [0.4, 0.56], "ton": "kj"}, {"ny": [-1.01, -0.9], "ton": "rc"}], segm=28, konce=SZP))
    cz += prazki(SD, Obwod(P, 0.510), 0.478, 0.542, 26, "kc", w=0.013, gr=0.013, konce=BEZ_KONCOW)
    cz.append(zygzak(SD, _po_obwodzie(Obwod(P, 0.625), 0.625), 18, 0.030, "kj", r=0.020, gr=0.015))
    # --- rękawy
    G = OslonaX(0.86, Y=[1.335, 1.350, 1.425, 1.550, 1.670, 1.76, 1.90], A=[0.340, 0.372, 0.374, 0.370, 0.358, 0.328, 0.24], B=[0.340, 0.372, 0.374, 0.370, 0.358, 0.328, 0.24], C=[0.0] * 7, N=[2.6] * 7, ile=2)
    G.ys = list(G.Y)
    cz.append(G.bryla(SG, "k", [{"y": [1.425, 1.670], "ton": "r"}, {"ny": [0.45, 1.01], "y": [1.67, 2.0], "ton": "kj"}, {"ny": [-1.01, -0.5], "ton": "kd"}], segm=18, konce=SZP))
    og = Obwod(G, 1.548)
    cz += _gwiazdy(SG, og, 1.548, 6, 0.112, "kj", romb=0.030)
    L = OslonaX(0.86, Y=[1.130, 1.150, 1.195, 1.310, 1.370, 1.480], A=[0.300, 0.350, 0.366, 0.374, 0.366, 0.300], B=[0.300, 0.350, 0.366, 0.374, 0.366, 0.300], C=[0.0] * 6, N=[2.6] * 6, ile=2)
    L.ys = list(L.Y)
    cz.append(L.bryla(SR, "k", [{"y": [1.195, 1.310], "ton": "r"}, {"ny": [-1.01, -0.6], "ton": "kd"}], segm=18, konce=SZP))
    cz.append(zygzak(SR, _po_obwodzie(Obwod(L, 1.252), 1.252), 9, 0.030, "kj", r=0.020, gr=0.015))
    M = OslonaX(0.86, Y=[1.050, 1.065, 1.150, 1.165], A=[0.300, 0.330, 0.330, 0.30], B=[0.300, 0.330, 0.330, 0.30], C=[0.0] * 4, N=[2.6] * 4, ile=2)
    M.ys = list(M.Y)
    cz.append(M.bryla(SR, "k", [{"ny": [0.4, 1.01], "ton": "kj"}, {"ny": [-1.01, -0.4], "ton": "kd"}], segm=16, konce=SZP))
    cz += prazki(SR, Obwod(M, 1.105), 1.070, 1.140, 14, "kc", w=0.013, gr=0.013, konce=BEZ_KONCOW)
    return K_.rzecz("klata", "Gruby Sweter we Wzory", "Hot Cocoa Wizard Snowflake Sweater", _pole(1),
                    {S: _s("UpperTorso", 5000), SD: _s("LowerTorso", 1400), SG: _s("LeftUpperArm", 1200, para="x"), SR: _s("LeftLowerArm", 800, para="x")}, cz, {}, {}, None, **KLATA_KW)


def kakao_rekawice():
    """Jednopalczaste rękawice: kremowe warkocze, czerwone czubki i kciuki z kremową linią, gruby prążkowany mankiet."""
    S = "Rekawica"
    Y = [0.566, 0.585, 0.625, 0.680, 0.722, 0.746, 0.768, 0.870, 0.965, 1.005]
    O = OslonaX(RX, Y=Y, A=[0.150, 0.225, 0.288, 0.332, 0.348, 0.352, 0.353, 0.348, 0.322, 0.300], B=[0.134, 0.200, 0.250, 0.286, 0.300, 0.304, 0.306, 0.302, 0.286, 0.274], C=[0.0] * 10, N=[2.6] * 10, ile=2)
    O.ys = list(Y)
    cz = [O.bryla(S, "kc", [{"y": [0.5, 0.722], "ton": "r"}, {"y": [0.722, 0.746], "ton": "kj"}, {"y": [0.746, 0.768], "ton": "r"}, {"y": [0.5, 0.722], "ny": [-0.42, 0.2], "kat": [195, 228], "ton": "rj"},
                            {"y": [0.5, 0.722], "ny": [-1.01, -0.55], "ton": "rd"}], segm=20, konce=SZP)]
    ob = Obwod(O, 0.870)
    for i in range(8):                                               # kolumny warkocza; na bokach siedzą kciuki
        if i in (2, 6):
            continue
        s = ob.L * i / 8.0
        cz += warkocz(S, lambda u, v, w, s=s: ob.punkt(s + u, w, v), [0.782 + 0.058 * e for e in range(4)], 0.058, ob.L / 16.2, ("kj", "k"), gr=0.026, sz=0.032)
    for zn in (1, -1):
        cz.append(klebek(S, (RX + 0.335 * zn, 0.835, 0.075), 0.140, ("rj", "r", "r", "rd"), (0.86, 1.34, 1.0), segm=10, n=6))
    M = OslonaX(RX, Y=[0.985, 1.000, 1.060, 1.120, 1.140], A=[0.290, 0.328, 0.338, 0.330, 0.285], B=[0.275, 0.312, 0.322, 0.314, 0.272], C=[0.0] * 5, N=[2.6] * 5, ile=2)
    M.ys = list(M.Y)
    cz.append(M.bryla(S, "k", [{"ny": [0.4, 1.01], "ton": "kj"}, {"ny": [-1.01, -0.4], "ton": "kd"}, {"ny": [0.96, 1.01], "ton": "rc"}], segm=18, konce=SZP))
    cz += prazki(S, Obwod(M, 1.060), 1.004, 1.118, 16, "kc", w=0.014, gr=0.014, konce=BEZ_KONCOW)
    return K_.rzecz("rekawice", "Jednopalczaste Rękawice w Warkocze", "Hot Cocoa Wizard Cable-Knit Mittens", _pole(2), {S: _s("LeftHand", 2400, para="x")}, cz, {}, {}, None,
                    zakrywa=SZ.DLONIE_ZAKRYWA)


def kakao_pas():
    """Brązowy skórzany pas ze stalową klamrą, szlufką i dziurkami; na węźle ze sznurka wisi błękitny emaliowany kubek kakao z dwiema
    piankami (kołysze się)."""
    S, SK = "Pas", "Kubek"
    Y0, YS, Y1 = 0.665, 0.77, 0.875
    b, ob = _pas_skorzany(S, SKORA, "lc", Y0=0.655, Y1=0.885, A=0.895)
    cz, s0 = [b], ob.L / 2.0
    zk = SZ.Pas.CZ + 0.785 + 0.034
    cz.append(ramka(S, (-0.200, YS, zk), (0, 0, 1), (0, 1, 0), 0.165, 0.152, 0.038, STAL, gr=0.034, ile=16))
    cz.append(loft(S, [(-0.365, YS, zk + 0.022), (-0.220, YS, zk + 0.036), (-0.130, YS, zk + 0.032)], [0.030, 0.028, 0.024], [0.024, 0.024, 0.018], "sj", n=2.4, segm=6, szer=(0, 1, 0), konce=SZP,
                   bez_decymacji=True, tony=[{"ny": [-1.01, -0.3], "ton": "sd"}]))
    cz.append(_petla(S, ob, s0 + 0.075, 0.046, ("lj", "k", "l"), dol=0.022, gr=0.028))
    # koniec paska za szlufką i dziurki
    kon = [ob.punkt(s0 + ds, 0.030, YS) for ds in (0.02, 0.14, 0.26, 0.345)]
    cz.append(loft(S, kon, [0.082, 0.084, 0.082, 0.030], 0.024, "l", n=4.0, segm=8, szer=(0, 1, 0), konce=SZP, bez_decymacji=True, tony=[{"ny": [0.4, 1.01], "ton": "lj"}, {"ny": [-1.01, -0.4], "ton": "ld"}]))
    for ds, w in ((0.215, 0.054), (-0.500, 0.0), (-0.640, 0.0), (-0.780, 0.0)):
        p = ob.punkt(s0 + ds, w, YS)
        cz.append(kropka(S, p, _rozn(ob.punkt(s0 + ds, w + 0.1, YS), p), 0.026, "lc", gr=0.006, segm=8))
    # sznurek przez pas i węzeł
    s = s0 + 0.545
    for d, e in ((-0.034, 0.010), (0.034, -0.014)):
        kk = po_lamanej([ob.punkt(s + d + e * f, w, y) for f, w, y in ((0, 0.0, Y1 + 0.050), (0, 0.046, Y1 + 0.036), (0.5, 0.072, Y1 - 0.030), (1, 0.074, YS), (1, 0.074, Y0), (0, 0.082, Y0 - 0.050))])
        cz.append(lina(S, [kk(i / 15.0) for i in range(16)], 0.036, SZNUR, przeplatka="od", segm=6, co=3))
    q = ob.punkt(s, 0.090, Y0 - 0.055)
    cz.append(klebek(S, q, 0.070, ("oj", "o", "o", "od"), (1.15, 0.86, 0.95), segm=10, n=5))
    cz.append(loft(S, [_dod(q, v) for v in ((-0.072, 0.030, 0.030), (-0.020, 0.008, 0.074), (0.040, -0.022, 0.066), (0.078, -0.040, 0.014))], 0.022, 0.020, "oj", n=2.0, segm=6, szer=(0, 1, 0), konce=SZP, bez_decymacji=True,
                   tony=[{"ny": [-1.01, -0.3], "ton": "o"}]))
    # kubek
    r, h = 0.158, 0.290
    gora = (q[0], q[1] - 0.075, q[2] + 0.135)
    kub, lok = kubek(SK, gora, r, h, tr("b"), ("c", "cj"), ("w", "fm"), przechyl=17.0)
    cz += kub
    for zn in (1, -1):                                               # dwa końce sznurka do brzegu kubka
        cz.append(lina(SK, [_dod(q, (0.012 * zn, -0.010, 0.0)), _dod(q, (0.060 * zn, -0.050, 0.018)), lok(0.105 * zn, h * 1.02, -r * 0.86), lok(0.100 * zn, h * 0.90, -r * 0.72)], 0.024, SZNUR, segm=6))
    siatki = {S: _s("LowerTorso", 1900), SK: dict(_s("LowerTorso", 1000), ruch=ZG.ruch(q, (0, 0, 1), kat=3.0, okres=2.6, bieg_kat=8.0, bieg_okres=0.62))}
    return K_.rzecz("pas", "Pas z Kubkiem Kakao", "Hot Cocoa Wizard Mug Belt", _pole(3), siatki, cz, {}, {}, None, glowna=S, okrywa=SZ.PAS_OKRYWA, przechodzi=SZ.PAS_PRZECHODZI)


def kakao_buty():
    """Wełniane skarpety: gruby prążkowany mankiet, czerwony pas, zmarszczki przy kostce, zygzak i paski przed noskiem, czerwony nosek i
    pięta, bordowa podeszwa."""
    SG, SS = "But_Golen", "But_Stopa"
    G = pikowana([(0.150, 0.262, 0.262), (0.245, 0.256, 0.256), (0.330, 0.258, 0.258), (0.400, 0.262, 0.262), (0.430, 0.262, 0.262)], [0.026, 0.026, 0.012, 0.0], [2.8] * 5, X=BX)
    cz = [G.bryla(SG, "k", walki((0.150, 0.245, 0.330), (("k", "kj", "kc"),) * 2, gora=0.35) + [{"y": [0.330, 0.44], "ton": "r"}], segm=18, konce=SZP)]
    M = OslonaX(BX, Y=[0.415, 0.430, 0.500, 0.565, 0.585], A=[0.262, 0.294, 0.302, 0.296, 0.262], B=[0.262, 0.294, 0.302, 0.296, 0.262], C=[0.0] * 5, N=[2.8] * 5, ile=2)
    M.ys = list(M.Y)
    cz.append(M.bryla(SG, "k", [{"ny": [0.4, 1.01], "ton": "kj"}, {"ny": [-1.01, -0.4], "ton": "kd"}, {"ny": [0.93, 1.01], "ton": "rc"}], segm=18, konce=SZP))
    cz += prazki(SG, Obwod(M, 0.500), 0.434, 0.562, 14, "kc", w=0.013, gr=0.013, konce=BEZ_KONCOW)
    st, wi = stopa(SS, [(-0.325, 0.170, 0.075, 0.235), (-0.285, 0.262, 0.030, 0.310), (-0.130, 0.296, 0.012, 0.365), (0.150, 0.306, 0.010, 0.388), (0.450, 0.317, 0.010, 0.380), (0.490, 0.317, 0.010, 0.375),
                        (0.645, 0.307, 0.010, 0.343), (0.685, 0.297, 0.010, 0.330), (0.722, 0.284, 0.012, 0.314), (0.770, 0.256, 0.018, 0.284), (0.810, 0.212, 0.030, 0.246), (0.845, 0.130, 0.065, 0.190)],
                   "r", [], n=2.7, segm=18)
    cz.append(pasma(st, [CZERW, CZERW, KREMW, KREMW, CZERW, KREMW, CZERW, KREMW, CZERW, CZERW, CZERW], jasny=[0.80, 1.01], cien=[-1.01, -0.25]))
    cz.append(loft(SS, [wi(0.313 * math.sin(math.pi / 2 * (i - 6) / 6.0), 0.567 + (0.040 if i % 2 else -0.040), 0.004) for i in range(13)], 0.022, 0.014, "r", n=2.0, segm=4, szer=(0, 0, 1), konce=BEZ_KONCOW,
                   bez_decymacji=True))
    for x, z, a in ((-0.085, 0.765, 0.055),):
        cz.append(blask(SS, wi(x, z, 0.0), (-0.25, 0.80, 0.55), a, 0.024, "rj", obrot=10, gr=0.008))
    cz.append(loft(SS, [(BX, 0.020, z) for z in (-0.290, -0.240, 0.20, 0.60, 0.720, 0.775)], [0.170, 0.235, 0.268, 0.276, 0.232, 0.150], 0.024, "rc", n=3.0, segm=10, szer=(1, 0, 0), konce=SZP, bez_decymacji=True))
    return K_.rzecz("buty", "Wełniane Skarpety z Mankietem", "Hot Cocoa Wizard Wool Socks", _pole(4), {SG: _s("LeftLowerLeg", 1300, para="x"), SS: _s("LeftFoot", 1600, para="x")}, cz, {}, {}, None,
                    zakrywa=SZ.BUTY_ZAKRYWA, glowna=SS)


def kakao():
    return K_.zestaw("Mag, Góry", [kakao_helm(), kakao_klata(), kakao_rekawice(), kakao_pas(), kakao_buty()])


ZWYKLE41 = {"gory_zwykly_narciarz": narciarz, "gory_zwykly_deskarz": deskarz, "gory_zwykly_kakao": kakao}


def zarejestruj(zg=None):
    zg = zg or ZG
    for id_, fn in ZWYKLE41.items():
        zg.ZESTAWY[id_] = fn
