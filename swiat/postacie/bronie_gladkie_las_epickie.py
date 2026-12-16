# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — bronie setów EPICKICH Lasu (D-285, Karol 16.12.2026; seria po akceptacji pilota — „tak lec”).
Status: propozycja. Kamienny Tasak Trolla (Wojownik), Cierniowy Łuk (Zwiadowca), Kostur Szlamu (Mag).

Metoda jak w pilocie (bronie_gladkie_las_legendy.py): moduł dopisuje swoje bronie do słowników
bronie_gladkie_legendy.py (IKONY, BRONIE, NAZWY, KLASY, AKTORZY, RODZAJE_BRONI, POCHYLENIE) w pamięci procesu i woła
jego main — ta sama metoda, wycinki, kontrola chwytu i plansza. Arkusz: assets/refs/przedmioty_las/las_epickie.jpg
(prawa kolumna; Higgsfield Nano Banana 2.1, 16.12.2026, opis w assets/refs/przedmioty_las/CZYTAJ.md).

Efekty skromniejsze niż w legendach (swiat/efekty_broni/README.md): bez orbit; świeci fioletowy ametyst epików Lasu
(osobna siatka Swiec_Ametyst, puls); tasak i łuk — smuga przy zamachu/strzale, kostur — aura iskier wokół kuli.

    python -B swiat/postacie/bronie_gladkie_las_epickie.py ikony                   # wycinki + siatka współrzędnych
    python -B swiat/postacie/bronie_gladkie_las_epickie.py wszystko                # Blender: GLB, kontrola, plansza
    python -B swiat/postacie/bronie_gladkie_las_epickie.py roblox plan|wgraj|wstaw   # do ReplicatedStorage/BronieKlas
"""
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.postacie import bronie_gladkie_bagno as BB  # noqa: E402
from swiat.postacie import bronie_gladkie_legendy as L  # noqa: E402

_r = L._r
ARKUSZ = os.path.join("..", "przedmioty_las", "las_epickie.jpg")     # względem PACZKA, bez ścieżki bezwzględnej
NEON = "C27BFF"
SW = "Swiec_Ametyst"

IKONY = {
    "las_epik_troll": (ARKUSZ, (2105, 55, 2500, 540), 1.5),
    "las_epik_wilk": (ARKUSZ, (2120, 512, 2490, 1145), 1.2),
    "las_epik_szlam": (ARKUSZ, (2120, 1160, 2495, 1660), 1.5),
}


def alfa_ikony(id_, rgb):
    """Sylwetka bez fioletowej poświaty (łuk: smugi przy cięciwie; kostur: pętle wokół drzewca)."""
    import cv2
    import numpy as np
    if id_ not in ("las_epik_wilk", "las_epik_szlam"):
        return _STARA_ALFA(id_, rgb)
    H, S, V = L._vs(rgb)
    niebg = ~((V > 0.82) & (S < 0.25))
    poswiata = (H > 250) & (H < 320) & (V > 0.62) & (S < 0.55)
    m = (niebg & ~poswiata).astype(np.uint8)
    k = 5 if id_ == "las_epik_wilk" else 17
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    return L._najw(m.astype(bool))


def wytnij(id_):
    """Jak L.wytnij, ale ikona gry (<id>_ikona.png) bez kawałków sąsiednich broni z arkusza: zostaje tylko to, co leży
    przy sylwetce (z zapasem na poświatę)."""
    import cv2
    import numpy as np
    from PIL import Image
    rob = _STARE_WYTNIJ(id_)
    if id_ not in IKONY:
        return rob
    p = os.path.join(L.WYNIK, id_ + "_ikona.png")
    ik = np.array(Image.open(p).convert("RGBA"))
    blisko = cv2.dilate((rob[..., 3] > 128).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45)))
    n, lab, st, _c = cv2.connectedComponentsWithStats((ik[..., 3] > 0).astype(np.uint8), 8)
    if n > 1:
        duze = st[1:, cv2.CC_STAT_AREA].max()
        zostaw = np.zeros(n, bool)
        for k in range(1, n):                        # część broni: duża składowa albo leżąca przy sylwetce
            zostaw[k] = st[k, cv2.CC_STAT_AREA] >= 0.2 * duze or bool((blisko[lab == k] > 0).mean() > 0.5)
        ik[..., 3] = np.where(zostaw[lab], ik[..., 3], 0)
    if id_ == "las_epik_wilk":                          # tło zamknięte między cięciwą a łęczyskiem też przezroczyste
        _H, S, V = L._vs(np.ascontiguousarray(ik[..., :3]))
        biel = ((V > 0.88) & (S < 0.15)).astype(np.uint8)          # szerokie pole bieli (cienki rdzeń cięciwy zostaje)
        biel = cv2.morphologyEx(biel, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
        biel = cv2.dilate(biel, np.ones((3, 3), np.uint8))
        ik[..., 3] = np.where(biel > 0, 0, ik[..., 3])
    Image.fromarray(ik).save(p)
    return rob


_STARA_ALFA = L.alfa_ikony
_STARE_WYTNIJ = L.wytnij


def _ef(id_, nazwa, zestaw, klasa, slowa, zaczepy, czesci, promien=0.5):
    ef = L.efekty_wzor(id_, nazwa, zestaw, klasa, NEON, "EBD2FF", slowa, zaczepy, czesci, promien)
    ef["rzadkosc"] = "epic"
    return ef


def _romb(nazwa, srodek, r, h, ton, gl, siatka=None, tony=None):
    """Romb (ośmiościan: oś Y, cztery ściany) — oprawa albo ametyst, spłaszczony w Z o `gl`."""
    d = {"typ": "obrot", "nazwa": nazwa, "profil": [[0.0, -h], [r, 0.0], [0.0, h]], "srodek": srodek, "segm": 4,
         "skala": (1.0, 1.0, gl), "ton": ton, "tony": tony or [], "bez_decymacji": True}
    if siatka:
        d["siatka"] = siatka
    return d


# =========================================================================== WOJOWNIK: Kamienny Tasak Trolla
def troll():
    """Kamienny Tasak Trolla: szeroka, szczerbata klinga z szarego kamienia (kontur z ikony: prosta krawędź tnąca
    z zadziorami, wcięcie grzbietu, otwór w rogu), dół klingi owinięty fioletowym rzemieniem; drewniany jelec
    z ametystem w stalowej oprawie; rękojeść z owijką; stalowa głowica-romb z ametystem. Świecą (Swiec_Ametyst):
    ametyst jelca i głowicy. Chwyt w połowie rękojeści."""
    import cv2
    import numpy as np
    S_ = {}
    P = PUNKTY["las_epik_troll"]

    def punkty(im, alfa):
        m = np.zeros(alfa.shape, np.uint8)
        cv2.fillPoly(m, [np.array(P["klinga"], np.int32)], 1)
        return {"y_top": P["y_top"], "y_dol": P["y_dol"], "y_k1": P["y_k1"], "y_h0": P["y_h0"], "y_h1": P["y_h1"],
                "m_klinga": m.astype(bool), "obrys_k": 0.0, "obrys_r": 6.0, "y_g": P["y_g"], "otwarcie": 0}

    def tony_rek(c):
        return BB.pasy(0.06, 0.94, 6, "owijka_ciemna", 0.32) + [{"ton": "rekojesc_jasna", "kat": [150, 210]}]

    def ozdoby(c):
        S = c["S"]
        wyn = []
        # fioletowy rzemień na dole klingi (trochę grubszy niż klinga), ciemne skośne pasy
        y0, y1 = P["owijka_y"]
        xo, po = P["owijka_x"]
        wyn.append({"typ": "loft", "nazwa": "owijka klingi", "punkty": [S.p(xo, y0), S.p(xo, (y0 + y1) / 2.0), S.p(xo, y1)],
                    "a": _r(S.d(po) + 0.012), "b": 0.068, "n": 3.6, "segm": 24, "szer": (1, 0, 0),
                    "konce": ["plaski", "plaski"], "ton": "owijka",
                    "tony": BB.pasy(0.08, 0.92, 4, "owijka_ciemna", 0.22) + [{"ton": "owijka_jasna", "ny": [0.6, 1.0]}],
                    "bez_decymacji": True})
        # otwór w rogu klingi (ciemna tarczka po obu stronach)
        hx, hy, hr = P["otwor"]
        for zn in (1, -1):
            wyn.append({"typ": "obrot", "nazwa": "otwor %d" % zn, "profil": L.kula_prof(S.d(hr), 8),
                        "srodek": S.p(hx, hy, zn * 0.035), "segm": 14, "skala": (1.0, 1.0, 0.35), "ton": "otwor",
                        "tony": [{"ton": "klinga_ciemna", "ny": [0.6, 1.0]}], "bez_decymacji": True})
        # drewniany jelec (belka) z ametystem w stalowej oprawie
        jx0, jx1, jy, jh = P["jelec"]
        wyn.append({"typ": "loft", "nazwa": "jelec", "punkty": [S.p(jx0, jy), S.p((jx0 + jx1) / 2.0, jy), S.p(jx1, jy)],
                    "a": _r(S.d(jh)), "b": 0.1, "n": 3.2, "segm": 16, "szer": (0, 1, 0),
                    "konce": ["kopula", "kopula"], "kopula": 0.35, "ton": "drewno",
                    "tony": [{"ton": "drewno_jasne", "ny": [0.5, 1.0]}, {"ton": "drewno_ciemne", "ny": [-1.0, -0.5]},
                             {"ton": "drewno_ciemne", "t": [0.0, 0.04]}, {"ton": "drewno_ciemne", "t": [0.96, 1.0]}],
                    "bez_decymacji": True})
        gx, gy, gr = P["klejnot_jelca"]
        wyn.append(_romb("oprawa jelca", S.p(gx, gy), _r(S.d(gr)), _r(S.d(gr) * 1.05), "stal", 0.85,
                         tony=[{"ton": "stal_jasna", "ny": [0.3, 1.0]}]))
        wyn.append(_romb("ametyst jelca", S.p(gx, gy), _r(S.d(gr) * 0.62), _r(S.d(gr) * 0.66), "neon", 1.5, SW))
        # głowica: stalowy romb z ametystem
        hx, hy, hr2 = P["glowica"]
        wyn.append(_romb("glowica", S.p(hx, hy), _r(S.d(hr2)), _r(S.d(hr2) * 0.95), "stal", 0.5,
                         tony=[{"ton": "stal_jasna", "ny": [0.3, 1.0]}]))
        wyn.append(_romb("ametyst glowicy", S.p(hx, hy), _r(S.d(hr2) * 0.55), _r(S.d(hr2) * 0.55), "neon", 1.15, SW))
        S_["S"] = S
        return wyn
    paleta = {"klinga": "9FA7AF", "klinga_jasna": "D4DAE0", "klinga_ciemna": "6F7780", "otwor": "2A2E33",
              "rekojesc": "8A6038", "rekojesc_jasna": "AE8050", "owijka_ciemna": "4A3222",
              "owijka": "8A4CC8", "owijka_jasna": "B07CEB",
              "drewno": "8A6038", "drewno_jasne": "B08250", "drewno_ciemne": "5A3C22",
              "stal": "9AA2AC", "stal_jasna": "D0D6DE", "neon": NEON}
    opis = BB.miecz("las_epik_troll", "las_epik_troll", 2.6, punkty, ozdoby, paleta, budzet=3000,
                    klinga={"grubosc": (0.055, 0.042), "n": 3.0, "segm": 22, "ton": "klinga",
                            "tony": [{"ton": "klinga_jasna", "kat": [325, 35]}, {"ton": "klinga_ciemna", "kat": [150, 210]}]},
                    rekojesc={"ton": "rekojesc", "tony": tony_rek})
    S = S_["S"]
    siatki = {"las_epik_troll": {"budzet": 3000}, SW: {"budzet": 200, "neon": NEON}}
    ef = _ef("las_epik_troll", "Kamienny Tasak Trolla", "Leśny Troll", "wojownik", "puls,smuga",
             {"Efekt_Orbita": L.zaczep(S.p(P["os_x"], P["srodek_klingi"]), (0, 0, 0), "środek klingi"),
              "Efekt_Iskry": L.zaczep(S.p(P["klejnot_jelca"][0], P["klejnot_jelca"][1]), (0, 0, 0), "ametyst jelca"),
              "Efekt_Smuga0": L.zaczep(S.p(P["os_x"], P["y_k1"]), (0, 0, 0), "dół smugi: nad jelcem"),
              "Efekt_Smuga1": L.zaczep(S.p(P["os_x"], P["y_top"] + 6), (0, 0, 0), "góra smugi: czubek klingi")},
             {SW: {"neon": NEON, "puls": 0.6}}, 0.55)
    opis.update({"siatki": siatki, "efekty": ef})
    return opis


# =========================================================================== ZWIADOWCA: Cierniowy Łuk
def wilk():
    """Cierniowy Łuk: łęczysko ze skręconej gałęzi (linia i grubość z ikony, szablon luk()), ciernie na zewnątrz i na
    boki, zielona owijka majdanu z liśćmi nad i pod nią, fioletowe owijki na końcach (świecą — Swiec_Ametyst),
    fioletowa cięciwa jako osobny obiekt (w grze dwa odcinki). Chwyt na majdanie."""
    import cv2
    import numpy as np
    P = PUNKTY["las_epik_wilk"]

    def maska(im):
        a = (im[..., 3] > 128).astype(np.uint8)
        return cv2.morphologyEx(a, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))).astype(bool)

    def cieciwa(im, m):
        a = im[..., 3] > 128
        nit = a & ~m
        nit[:, P["cieciwa_x_max"]:] = False
        nit[:P["cieciwa_y"][0] + 25] = False
        nit[P["cieciwa_y"][1] - 25:] = False
        ys, xs = np.nonzero(nit)
        x_c = float(np.median(xs))
        return x_c, float(P["cieciwa_y"][0]), float(P["cieciwa_y"][1])

    def tony(c):
        return [{"ton": "lesk", "kat": [60, 100]}, {"ton": "drewno_ciemne", "kat": [250, 290]}]

    def ozdoby(c):
        S, sc, pr = c["S"], c["sciezka"], c["promien"]
        Ys, zs = np.array([p[1] for p in sc]), np.array([p[0] for p in sc])
        o = np.argsort(Ys)

        def na_luku(y):
            Y = S.y(y)
            return float(np.interp(Y, Ys[o], zs[o])), Y, float(np.interp(Y, Ys[o], np.array(pr)[o]))
        wyn = []
        for n, y in enumerate(P["owijki"]):                        # fioletowe owijki końców (świecą)
            w = BB.wiazanie("owijka konca %d" % n, c, y, "neon", "neon", dl=0.04, grubosc=0.01)
            r_w = min(float(w["a"]), 0.072)                      # koniec łęczyska z ikony gruby od poświaty
            w.update({"siatka": SW, "tony": [], "a": _r(r_w), "b": _r(r_w)})
            wyn.append(w)
        for n, (y, kier, dl) in enumerate(P["ciernie"]):             # ciernie: kier = (dx, dy, dz) na zewnątrz
            z, Y, r = na_luku(y)
            k = np.array(kier, float)
            k /= np.linalg.norm(k)
            p0 = [k[0] * r * 0.6, Y + k[1] * r * 0.6, z + k[2] * r * 0.6]
            dl *= 1.5
            p1 = [p0[0] + k[0] * dl, p0[1] + k[1] * dl, p0[2] + k[2] * dl]
            wyn.append({"typ": "loft", "nazwa": "cierń %d" % n, "punkty": [[_r(v) for v in p0], [_r(v) for v in p1]],
                        "a": [_r(r * 0.75), 0.006], "b": [_r(r * 0.75), 0.006], "n": 2.0, "segm": 8,
                        "szer": (1, 0, 0) if abs(k[0]) < 0.7 else (0, 0, 1), "konce": ["kopula", "szpic"],
                        "kopula": 0.5, "ton": "ciern", "tony": [{"ton": "ciern_jasny", "t": [0.55, 1.0]}],
                        "bez_decymacji": True})
        for n, (y, kier, dl, szer) in enumerate(P["liscie"]):        # liście przy majdanie
            dl, szer = dl * 1.5, szer * 1.6
            z, Y, r = na_luku(y)
            k = np.array(kier, float)
            k /= np.linalg.norm(k)
            p0 = [k[0] * r * 0.5, Y, z + k[2] * r * 0.5]
            sr = [p0[0] + k[0] * dl * 0.5, p0[1] + k[1] * dl * 0.5, p0[2] + k[2] * dl * 0.5 + 0.02]
            p1 = [p0[0] + k[0] * dl, p0[1] + k[1] * dl, p0[2] + k[2] * dl]
            wyn.append({"typ": "loft", "nazwa": "lisc %d" % n, "punkty": [[_r(v) for v in q] for q in (p0, sr, p1)],
                        "a": 0.014, "b": [0.025, szer, 0.008], "n": 2.2, "segm": 6,
                        "szer": (0, 0, 1) if abs(k[2]) < 0.7 else (1, 0, 0), "konce": ["kopula", "szpic"],
                        "kopula": 0.4, "ton": "lisc", "tony": [{"ton": "lisc_jasny", "t": [0.45, 1.0]}],
                        "bez_decymacji": True})
        return wyn
    paleta = {"leczysko": "7A5434", "lesk": "A07850", "drewno_ciemne": "4E3522", "ciern": "6A4A30",
              "ciern_jasny": "D8C6A0", "owijka": "6FA83A", "owijka_ciemna": "3E6A22", "lisc": "6FB23E",
              "lisc_jasny": "A2D86A", "cieciwa": "9A5CE0", "neon": NEON}
    opis = BB.luk("las_epik_wilk", "las_epik_wilk", 2.0, maska, cieciwa, y_chwytu=P["y_chwytu"],
                  konce=("ikona", "ikona"), pomin=P["pomin"], ozdoby=ozdoby, paleta=paleta, budzet=3200,
                  grubosc=0.82, rmin=0.04, tony=tony,
                  owijka={"od": P["owijka"][0], "do": P["owijka"][1], "ton": "owijka", "pas": "owijka_ciemna",
                          "n": 6, "grubosc": 0.014},
                  cieciwa_r=0.013)
    opis["siatki"] = {"las_epik_wilk": {"budzet": 3200}, SW: {"budzet": 300, "neon": NEON}}
    gora = next(c for c in opis["czesci"] if c["nazwa"] == "owijka konca 0")["punkty"][1]
    opis["efekty"] = _ef(
        "las_epik_wilk", "Cierniowy Łuk", "Cierniowy Wilk", "zwiadowca", "puls,smuga",
        {"Efekt_Orbita": L.zaczep(gora, (0, 0, 0), "górna owijka (świeci)"),
         "Efekt_Iskry": L.zaczep(gora, (0, 0, 0), "górna owijka"),
         "Efekt_Smuga0": L.zaczep((0.0, 0.0, -0.05), (0, 0, 0), "początek smugi strzału: cięciwa w majdanie"),
         "Efekt_Smuga1": L.zaczep((0.0, 0.0, 0.45), (0, 0, 0), "koniec smugi: przed łukiem (kierunek strzału +Z)")},
        {SW: {"neon": NEON, "puls": 0.6}}, 0.5)
    return L.cieciwa_osobno(opis, "las_epik_wilk")


# =========================================================================== MAG: Kostur Szlamu
def szlam():
    """Kostur Szlamu: kręty kostur z konara (linia i grubość z ikony, szablon kostur()), na szczycie kula zielonego
    szlamu z uśmiechniętą buzią (zmrużone oczy, pyszczek „w”), krople szlamu spływają na drzewce; fioletowa świecąca
    owijka spiralą na środku drzewca i obrączka niżej (Swiec_Ametyst). Chwyt w 42% długości od dołu."""
    import numpy as np
    Z = {}
    P = PUNKTY["las_epik_szlam"]

    def maska(im):
        return im[..., 3] > 128

    def y_drz(im, alfa):
        ys = np.nonzero(alfa.any(1))[0]
        return P["drzewce_od"], int(ys.max()) - 6

    def tony(c):
        return [{"ton": "drewno_jasne", "kat": [150, 215]}, {"ton": "drewno_ciemne", "kat": [320, 40]},
                {"ton": "ciecie", "koniec": True, "t": [0.0, 0.08]}]

    def ozdoby(c):
        S = c["S"]
        wyn = []
        ke = lambda x, y, z=0.0: [_r(S.x(x)), _r(S.y(y)), _r(z)]          # noqa: E731
        kx, ky, kr = P["kula"]
        R = S.d(kr)
        kc = ke(kx, ky)
        Z["kula"] = kc
        wyn.append({"typ": "obrot", "nazwa": "kula szlamu", "profil": L.kula_prof(R, 12), "srodek": kc, "segm": 22,
                    "ton": "szlam", "tony": [{"ton": "szlam_jasny", "ny": [0.45, 1.0]},
                                             {"ton": "szlam_ciemny", "ny": [-1.0, -0.55]}], "bez_decymacji": True})
        for n, (x0, x1, y1, r) in enumerate(P["krople"]):          # krople szlamu z przodu kuli, nad drzewcem
            def zk(x, y, zapas=0.6):
                d2 = (S.x(x) - kc[0]) ** 2 + (S.y(y) - kc[1]) ** 2
                return math.sqrt(max(0.0, R * R - d2)) * zapas
            y0 = P["kula"][1] + P["kula"][2] * 0.62
            ym = (y0 + y1) / 2.0
            pts = [[_r(S.x(x0)), _r(S.y(y0)), _r(zk(x0, y0, 0.98))],
                   [_r((S.x(x0) + S.x(x1)) / 2), _r(S.y(ym)), _r(max(0.07, zk((x0 + x1) / 2, ym, 0.95)))],
                   [_r(S.x(x1)), _r(S.y(y1)), 0.075]]
            rr = S.d(r)
            wyn.append({"typ": "loft", "nazwa": "kropla %d" % n, "punkty": pts, "a": [_r(rr * 1.3), _r(rr * 0.75), _r(rr)],
                        "b": [_r(rr * 1.3), _r(rr * 0.75), _r(rr)], "n": 2.0, "segm": 10, "szer": (1, 0, 0),
                        "konce": ["kopula", "kopula"], "kopula": 1.0, "ton": "szlam",
                        "tony": [{"ton": "szlam_jasny", "ny": [0.5, 1.0]}], "bez_decymacji": True})

        def na_kuli(x, y, wys=0.006):
            X, Y = S.x(x), S.y(y)
            d2 = (X - kc[0]) ** 2 + (Y - kc[1]) ** 2
            return [_r(X), _r(Y), _r(math.sqrt(max(0.0, R * R - d2)) + wys)]
        for n, linia in enumerate(P["buzia"]):                   # zmrużone oczy i pyszczek (ciemne kreski na kuli)
            wyn.append({"typ": "loft", "nazwa": "buzia %d" % n, "punkty": [na_kuli(x, y) for x, y in linia],
                        "a": 0.016, "b": 0.016, "n": 2.0, "segm": 6, "szer": (0, 0, 1), "konce": ["kopula", "kopula"],
                        "kopula": 0.8, "ton": "buzia", "ile": 9, "bez_decymacji": True})
        for n, (x, y, r) in enumerate(P["blyski"]):              # jasne bąble na kuli
            wyn.append({"typ": "obrot", "nazwa": "babel %d" % n, "profil": L.kula_prof(S.d(r), 6),
                        "srodek": na_kuli(x, y, -S.d(r) * 0.4), "segm": 8, "skala": (1.0, 1.0, 0.55),
                        "ton": "babel", "bez_decymacji": True})
        # fioletowa świecąca owijka: spirala wokół drzewca i obrączka niżej
        ys, xs, ws = c["ys"], c["xs"], c["ws"]

        def drz(y):
            return float(np.interp(y, ys, xs)), float(np.interp(y, ys, ws)) / 2.0
        y0, y1, zwoje = P["spirala"]
        pts = []
        for i in range(61):
            t = i / 60.0
            y = y0 + (y1 - y0) * t
            x, w = drz(y)
            k = 2.0 * math.pi * zwoje * t
            rr = S.d(w) + 0.02
            pts.append([_r(S.x(x) + math.cos(k) * rr), _r(S.y(y) + 0.035 * math.sin(k)), _r(math.sin(k) * rr)])
        wyn.append({"typ": "loft", "nazwa": "owijka", "siatka": SW, "punkty": pts, "a": 0.024, "b": 0.024, "n": 2.0,
                    "segm": 8, "szer": (0, 0, 1), "konce": ["kopula", "kopula"], "kopula": 0.5, "ton": "neon",
                    "bez_decymacji": True})
        yo = P["obraczka"]
        x, w = drz(yo)
        rr = S.d(w) + 0.022
        ring = [[_r(S.x(x) + math.cos(2 * math.pi * i / 20.0) * rr), _r(S.y(yo) + 0.02 * math.sin(2 * math.pi * i / 20.0)),
                 _r(math.sin(2 * math.pi * i / 20.0) * rr)] for i in range(21)]
        wyn.append({"typ": "loft", "nazwa": "obraczka", "siatka": SW, "punkty": ring, "a": 0.026, "b": 0.026, "n": 2.0,
                    "segm": 8, "szer": (0, 1, 0), "konce": ["kopula", "kopula"], "kopula": 0.5, "ton": "neon",
                    "bez_decymacji": True})
        return wyn
    paleta = {"drewno": "6E4A2E", "drewno_jasne": "9A7048", "drewno_ciemne": "4A301C", "ciecie": "C9A27A",
              "szlam": "7CC832", "szlam_jasny": "B4EC6A", "szlam_ciemny": "4E8E1E", "buzia": "1E2A12",
              "babel": "E6FFC8", "neon": NEON}
    opis = BB.kostur("las_epik_szlam", "las_epik_szlam", 2.5, maska, y_drz, chwyt=0.42, lustro_x=False, ozdoby=ozdoby,
                     paleta=paleta, budzet=3200, tony=tony, rmin=0.04, grubosc=1.0, wygl=15)
    kc = Z["kula"]
    opis["siatki"] = {"las_epik_szlam": {"budzet": 3200}, SW: {"budzet": 500, "neon": NEON}}
    opis["efekty"] = _ef(
        "las_epik_szlam", "Kostur Szlamu", "Leśny Szlam", "mag", "puls,aura",
        {"Efekt_Orbita": L.zaczep(kc, (0, 0, 0), "środek kuli szlamu"),
         "Efekt_Iskry": L.zaczep(kc, (0, 0, 0), "fioletowe iskry wokół kuli (aura)"),
         "Efekt_Smuga0": L.zaczep([kc[0], kc[1] - 0.5, 0.0], (0, 0, 0), "dół smugi (zapas)"),
         "Efekt_Smuga1": L.zaczep([kc[0], kc[1] + 0.3, 0.0], (0, 0, 0), "góra smugi (zapas)")},
        {SW: {"neon": NEON, "puls": 0.6}}, 0.55)
    return opis


# współrzędne w px wyprostowanej ikony roboczej (siatka: `ikony`, plik w CACHE legend)
PUNKTY = {
    "las_epik_troll": {
        "klinga": [(258, 45), (345, 43), (362, 60), (380, 40), (442, 40), (482, 50), (493, 62), (487, 118), (497, 142),
                   (489, 198), (499, 214), (491, 240), (491, 440), (299, 440), (299, 160), (262, 150)],
        "y_top": 40, "y_dol": 726, "y_k1": 440, "y_h0": 505, "y_h1": 640, "y_g": 572.0, "os_x": 378,
        "srodek_klingi": 220, "owijka_y": (442, 350), "owijka_x": (395, 97), "otwor": (320, 95, 17),
        "jelec": (264, 500, 472, 28), "klejnot_jelca": (380, 462, 42), "glowica": (378, 683, 48),
    },
    "las_epik_wilk": {
        "cieciwa_x_max": 345, "cieciwa_y": (130, 638), "y_chwytu": 390.0, "pomin": [(238, 336), (444, 500)],
        "owijka": (336, 444), "owijki": (128, 640),
        # ciernie: (wiersz, kierunek (dx, dy, dz) — +Z od cięciwy na zewnątrz, ±X na boki, długość w studach)
        "ciernie": [(160, (0.0, 0.5, 1.0), 0.13), (212, (0.0, 0.2, 1.0), 0.12), (250, (0.9, 0.3, 0.2), 0.1),
                    (290, (-0.9, 0.2, 0.3), 0.1), (470, (0.0, -0.1, 1.0), 0.12), (505, (0.9, -0.3, 0.2), 0.1),
                    (545, (-0.9, -0.2, 0.3), 0.1), (575, (0.0, -0.4, 1.0), 0.13), (610, (0.8, -0.3, 0.3), 0.09),
                    (195, (-0.8, 0.3, 0.3), 0.09)],
        # liście: (wiersz, kierunek, długość, szerokość)
        "liscie": [(330, (0.3, 1.0, 0.6), 0.2, 0.06), (330, (-0.4, 1.0, 0.5), 0.17, 0.05),
                   (452, (0.3, -1.0, 0.6), 0.2, 0.06), (452, (-0.4, -1.0, 0.5), 0.16, 0.05)],
    },
    "las_epik_szlam": {
        "drzewce_od": 262, "kula": (370, 128, 96),
        "krople": [(338, 336, 246, 10), (372, 373, 258, 12), (404, 407, 240, 9)],
        "buzia": [[(318, 122), (332, 108), (346, 122)], [(394, 116), (408, 102), (422, 116)],
                  [(352, 148), (362, 158), (372, 150), (382, 158), (392, 148)]],
        "blyski": [(318, 82, 12), (425, 155, 9), (300, 165, 7)],
        "spirala": (318, 440, 3.5), "obraczka": 506,
    },
}

BRONIE = {"las_epik_troll": troll, "las_epik_wilk": wilk, "las_epik_szlam": szlam}
NAZWY = {"las_epik_troll": "Kamienny Tasak Trolla (Leśny Troll, epik Lasu)",
         "las_epik_wilk": "Cierniowy Łuk (Cierniowy Wilk, epik Lasu)",
         "las_epik_szlam": "Kostur Szlamu (Leśny Szlam, epik Lasu)"}
KLASY = {"las_epik_troll": "wojownik", "las_epik_wilk": "zwiadowca", "las_epik_szlam": "mag"}
RODZAJE = {"las_epik_troll": "miecz", "las_epik_wilk": "luk", "las_epik_szlam": "kostur"}
# pochylenie w łapie (szukaj_pochylenia, 16.12): chód +0,19, spoczynek +0,14, atak +0,09 (rodzajowy: głowa −0,10)
POCHYLENIE = {"las_epik_troll": (0.0, 0.0, 0.0, 0.0)}


def zarejestruj():
    L.IKONY.update(IKONY)
    L.BRONIE.update(BRONIE)
    L.NAZWY.update(NAZWY)
    L.KLASY.update(KLASY)
    L.AKTORZY.update({i: dict(L._AK[k]) for i, k in KLASY.items()})
    L.RODZAJE_BRONI.update(RODZAJE)
    L.POCHYLENIE.update(POCHYLENIE)
    L.alfa_ikony = alfa_ikony
    L.wytnij = wytnij


def roblox(co):
    """Wgranie i wstawienie do ReplicatedStorage/BronieKlas narzędziem bronie_klas_roblox.py (jak w pilocie: sekcja
    „gra” powstaje w pamięci procesu z katalogu sety_las_sklep.py)."""
    import json
    from swiat.postacie import bronie_gladkie_unique as BGU
    from swiat.postacie import bronie_klas_roblox as BKR
    from swiat.postacie import sety_las_sklep as SK
    stara = BGU.bronie_do_gry
    kat = {b["id"]: b for b in SK.wpisy_broni()}

    def bronie_do_gry(tylko=None):
        w = stara(tylko)
        for i in BRONIE:
            if tylko and i not in tylko:
                continue
            sc = os.path.join(L.WYNIK, i + "_efekty.json")
            with open(sc, encoding="utf-8") as f:
                d = json.load(f)
            b = kat[i]
            d["gra"] = {"w_grze": True, "klasa": b["klasa"], "chwyt": b["chwyt"], "rodzaj": b["rodzaj"], "glowna": i,
                        "kot": b["kot"], "kraina": "las", "ikona_roblox": (b["ikona_roblox"] or "").replace(
                            "rbxassetid://", "")}
            w.append({"id": i, "nazwa": b["nazwa"], "glb": os.path.join(L.WYNIK, i + ".glb"), "efekty": sc, "dane": d})
        return w
    BGU.bronie_do_gry = bronie_do_gry
    sys.argv = ["bronie_klas_roblox.py", co, "--tylko", ",".join(BRONIE)]
    BKR.main()


if __name__ == "__main__":
    zarejestruj()
    argv = sys.argv[1:]
    if argv and argv[0] == "roblox":
        roblox(argv[1] if len(argv) > 1 else "plan")
        sys.exit(0)
    if "--tylko" not in argv:
        argv += ["--tylko", ",".join(BRONIE)]
    sys.exit(L.main(argv))
