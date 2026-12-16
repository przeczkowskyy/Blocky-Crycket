# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — legendy LASU (D-285, Karol 16.12.2026: „w lesie też jest jeden set legendarny, epicki itd.”).
Status: propozycja. Ostrze Serca Gaju (Strażnik Gaju, Wojownik; pilot), Łuk Świetlistego Jelenia (Zwiadowca)
i Berło Złotego Żołędzia (Mag) — seria po akceptacji pilota („tak lec”, Karol 16.12.2026).

Ten moduł nie zmienia bronie_gladkie_legendy.py: dopisuje swoje bronie do jego słowników (IKONY, BRONIE, NAZWY, KLASY,
AKTORZY, RODZAJE_BRONI) w pamięci procesu i woła jego main — ta sama metoda, wycinki, kontrola chwytu i plansza.
Arkusze: assets/refs/przedmioty_las/las_legendy_a.jpg (Wojownik, Zwiadowca), las_legendy_b.jpg (Mag) — Higgsfield
Nano Banana 2.1, 16.12.2026 (opis w assets/refs/przedmioty_las/CZYTAJ.md).

    python -B swiat/postacie/bronie_gladkie_las_legendy.py ikony                  # wycinki + siatka współrzędnych
    python -B swiat/postacie/bronie_gladkie_las_legendy.py wszystko               # Blender: GLB, kontrola, plansza
    python -B swiat/postacie/bronie_gladkie_las_legendy.py roblox plan|wgraj|wstaw  # do ReplicatedStorage/BronieKlas

Wyniki jak w bronie_gladkie_legendy.py (wynik/bronie_gladkie/<id>.glb, <id>_efekty.json, <id>_plansza.jpg).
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
# arkusz względem PACZKA (assets/refs/paczka_karol_sety_2026-12-02) — bez ścieżki bezwzględnej w danych
ARKUSZ_A = os.path.join("..", "przedmioty_las", "las_legendy_a.jpg")
ARKUSZ_B = os.path.join("..", "przedmioty_las", "las_legendy_b.jpg")

IKONY = {
    "las_legenda_straznik": (ARKUSZ_A, (2105, 36, 2500, 545), 1.6),
    "las_legenda_jelen": (ARKUSZ_A, (2112, 530, 2490, 1140), 1.6),       # rząd 2: łuk z poroża
    "las_legenda_zoladz": (ARKUSZ_B, (2122, 1136, 2518, 1652), 1.6),     # rząd 3: kostur ze złotym żołędziem
}


# =========================================================================== WOJOWNIK (Las): Strażnik Gaju
def straznik_gaju():
    """Ostrze Serca Gaju: szeroka stalowa klinga (kontur z ikony: prosty sztych, równoległe krawędzie, jasny skos
    i ciemny żłobek), owinięta żywym pnączem z listkami (spirala wzdłuż klingi); jelec z korzeni dębu rozchodzących się
    na boki, w środku jelca szmaragd; owijana rękojeść; głowica ze szmaragdem. Świecą (osobna siatka): Swiec_Szmaragd
    (szmaragd jelca i głowicy). Chwyt w połowie rękojeści."""
    import cv2
    import numpy as np
    S_ = {}
    P = PUNKTY["las_legenda_straznik"]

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
        # jelec z korzeni: gruby środek i po dwa korzenie na stronę, końce zawinięte w dół
        for zn in (1, -1):
            for k, (dx, r0) in enumerate(P["korzenie"]):
                pts = [S.p(P["os_x"] + zn * x, y) for x, y in dx]
                wyn.append({"typ": "loft", "nazwa": "korzen %d %d" % (zn, k), "punkty": pts, "a": [S.d(r0 * (1.0 - 0.6 * j / (len(dx) - 1.0))) for j in range(len(dx))],
                            "b": [S.d(r0 * (1.1 - 0.65 * j / (len(dx) - 1.0))) for j in range(len(dx))], "n": 2.2, "segm": 10, "szer": (0, 0, 1),
                            "konce": ["kopula", "szpic"], "kopula": 0.6, "ton": "drewno",
                            "tony": [{"ton": "drewno_jasne", "ny": [0.5, 1.0]}, {"ton": "drewno_ciemne", "ny": [-1.0, -0.5]}]})
        R = S.d(P["jelec_r"])
        wyn.append({"typ": "obrot", "nazwa": "srodek jelca", "profil": L.kula_prof(R, 9),
                    "srodek": S.p(P["os_x"], P["jelec_y"]), "segm": 14, "skala": (1.25, 0.9, 0.7), "ton": "drewno",
                    "tony": [{"ton": "drewno_jasne", "ny": [0.5, 1.0]}], "bez_decymacji": True})
        for zn in (1, -1):                         # szmaragd na obu stronach jelca (wystaje z drewna)
            wyn.append({"typ": "obrot", "nazwa": "szmaragd jelca %d" % zn, "siatka": "Swiec_Szmaragd",
                        "profil": L.kula_prof(R * 0.62, 9), "srodek": S.p(P["os_x"], P["jelec_y"], zn * R * 0.6),
                        "segm": 12, "skala": (0.75, 1.15, 0.45), "ton": "neon", "bez_decymacji": True})
        # głowica: szmaragd w drewnianej czarce
        G = S.d(P["glowica_r"])
        wyn.append({"typ": "obrot", "nazwa": "czarka glowicy", "profil": L.kula_prof(G * 0.85, 9),
                    "srodek": S.p(P["os_x"], P["glowica_y"] - 10), "segm": 14, "skala": (1.0, 0.65, 1.0),
                    "ton": "drewno", "tony": [{"ton": "drewno_ciemne", "ny": [-1.0, -0.4]}], "bez_decymacji": True})
        wyn.append({"typ": "obrot", "nazwa": "szmaragd glowicy", "siatka": "Swiec_Szmaragd",
                    "profil": L.kula_prof(G * 0.8, 9), "srodek": S.p(P["os_x"], P["glowica_y"] + 6), "segm": 12,
                    "skala": (0.9, 1.1, 0.9), "ton": "neon", "bez_decymacji": True})
        # pnącze: spirala wokół klingi od jelca ku sztychowi, z listkami
        y0, y1, ile = P["pnacze_y"]
        pts = []
        for i in range(ile):
            t = i / (ile - 1.0)
            y = y0 + (y1 - y0) * t
            k = t * 2.0 * math.pi * P["pnacze_zwoje"]
            pol = P["pnacze_szer"](y)
            pts.append([_r(S.x(P["os_x"] + math.cos(k) * pol)), _r(S.y(y)), _r(math.sin(k) * 0.085)])
        wyn.append({"typ": "loft", "nazwa": "pnacze", "punkty": pts, "a": 0.024, "b": 0.024, "n": 2.0, "segm": 8,
                    "szer": (0, 0, 1), "konce": ["kopula", "kopula"], "kopula": 0.5, "ton": "pnacze",
                    "tony": [{"ton": "pnacze_jasne", "ny": [0.4, 1.0]}], "bez_decymacji": True})
        for j, i in enumerate(P["listki"]):
            p = pts[i]
            zn = 1 if p[0] >= S.x(P["os_x"]) else -1
            q = [p[0] + zn * 0.17, p[1] + 0.07, p[2] * 1.4]
            sr = [p[0] + zn * 0.09, p[1] + 0.05, p[2] * 1.2]
            wyn.append({"typ": "loft", "nazwa": "listek %d" % j, "punkty": [p, sr, q], "a": 0.012,
                        "b": [0.02, 0.05, 0.01], "n": 2.2, "segm": 6, "szer": (0, 0, 1), "konce": ["kopula", "szpic"],
                        "kopula": 0.4, "ton": "lisc", "tony": [{"ton": "lisc_jasny", "t": [0.5, 1.0]}],
                        "bez_decymacji": True})
        S_["S"] = S
        return wyn
    paleta = {"klinga": "BFC9D2", "klinga_jasna": "E9F0F5", "klinga_ciemna": "8C98A4", "zlobek": "7D8996",
              "rekojesc": "6E4E34", "rekojesc_jasna": "8C6A4A", "owijka_ciemna": "4A3222",
              "drewno": "8A6034", "drewno_jasne": "B48444", "drewno_ciemne": "5E3E22",
              "pnacze": "5E9A32", "pnacze_jasne": "8CC452", "lisc": "6CB43E", "lisc_jasny": "A6DC68",
              "neon": "5CFFA8"}
    opis = BB.miecz("las_legenda_straznik", "las_legenda_straznik", 2.6, punkty, ozdoby, paleta, budzet=3400,
                    klinga={"grubosc": (0.06, 0.03), "n": 2.5, "segm": 22, "ton": "klinga",
                            "tony": [{"ton": "klinga_jasna", "kat": [330, 30]}, {"ton": "klinga_ciemna", "kat": [150, 210]},
                                     {"ton": "zlobek", "kat": [87, 93]}, {"ton": "zlobek", "kat": [267, 273]}]},
                    rekojesc={"ton": "rekojesc", "tony": tony_rek})
    S = S_["S"]
    siatki = {"las_legenda_straznik": {"budzet": 3400}, "Swiec_Szmaragd": {"budzet": 400, "neon": "5CFFA8"}}
    ef = L.efekty_wzor(
        "las_legenda_straznik", "Ostrze Serca Gaju", "Strażnik Gaju", "wojownik", "5CFFA8", "C8FFE0",
        "aura,puls,smuga,krytyk",
        {"Efekt_Orbita": L.zaczep(S.p(P["os_x"], P["srodek_klingi"]), (0, 0, 0), "środek klingi; wybuch krytyka (liście)"),
         "Efekt_Iskry": L.zaczep(S.p(P["os_x"], P["jelec_y"]), (0, 0, 0), "szmaragd jelca: świetliste drobinki (aura)"),
         "Efekt_Smuga0": L.zaczep(S.p(P["os_x"], P["y_k1"]), (0, 0, 0), "dół smugi: nad jelcem"),
         "Efekt_Smuga1": L.zaczep(S.p(P["os_x"], P["y_top"] + 4), (0, 0, 0), "góra smugi: sztych")},
        {"Swiec_Szmaragd": {"neon": "5CFFA8", "puls": 0.8}}, 0.55)
    opis.update({"siatki": siatki, "efekty": ef})
    return opis


# =========================================================================== ZWIADOWCA (Las): Świetlisty Jeleń
def jelen():
    """Łuk Świetlistego Jelenia: łęczysko z kości poroża wygięte w C jak na ikonie (środek maski wiersz po wierszu,
    szablon luk()), złote rogowe końcówki zawinięte na zewnątrz, skórzane wiązania pod nimi, cztery odnogi poroża
    od strony grzbietu (dwie w górnym, dwie w dolnym ramieniu), miętowa owijka majdanu między złotymi pierścieniami,
    cięciwa miętowa (osobny obiekt Cieciwa). Krążą trzy świetliste listki ducha (Orbita_1–3, neon mięta) wokół
    górnego końca łęczyska. Chwyt na majdanie."""
    import numpy as np
    P = PUNKTY["las_legenda_jelen"]
    Z = {}

    def maska(im):
        return im[..., 3] > 128                       # cięciwa (miętowa poświata bez obrysu) jest poza sylwetką

    def cieciwa(im, m):
        rgb = im[..., :3].astype(float) / 255.0
        mx, mn = rgb.max(2), rgb.min(2)
        nas = (mx - mn) / np.maximum(mx, 1e-6)
        mieta = (rgb[..., 2] > rgb[..., 0] + 0.08) & (rgb[..., 1] > rgb[..., 0] + 0.08) & (nas > 0.2) & (mx > 0.3) & ~m
        mieta[:, P["cieciwa_x"][1]:] = False
        mieta[:, :P["cieciwa_x"][0]] = False
        ys, xs = np.nonzero(mieta)
        return float(np.median(xs)), float(ys.min()), float(ys.max())

    def tony(c):
        t0, t1 = c["t_y"](c["y0"]), c["t_y"](c["y1"])
        return [{"ton": "zloto", "t": [0.0, _r(t0 + 0.006)]}, {"ton": "zloto", "t": [_r(t1 - 0.006), 1.0]},
                {"ton": "kosc_cien", "kat": [240, 300]}, {"ton": "lesk", "kat": [70, 110], "t": [_r(t0 + 0.05), _r(t1 - 0.05)]}]

    def ozdoby(c):
        S, wyn = c["S"], []
        for n, pp in enumerate(P["odnogi"]):                       # odnogi poroża: od łęczyska ku grzbietowi
            pts = [[0.0, _r(S.y(y)), _r(S.x(x))] for x, y in pp]
            k = len(pts)
            wyn.append({"typ": "loft", "nazwa": "odnoga %d" % n, "punkty": pts,
                        "a": [_r(S.d(P["odnoga_r"] * (1.0 - 0.6 * j / (k - 1.0)))) for j in range(k)],
                        "b": [_r(S.d(P["odnoga_r"] * 1.1 * (1.0 - 0.6 * j / (k - 1.0)))) for j in range(k)],
                        "n": 2.0, "segm": 10, "szer": (1, 0, 0), "konce": ["kopula", "szpic"], "kopula": 0.6,
                        "ton": "leczysko", "tony": [{"ton": "kosc_cien", "kat": [240, 300]}], "bez_decymacji": True})
        for n, y in enumerate(P["pierscienie"]):
            wyn.append(BB.wiazanie("pierscien %d" % n, c, y, "zloto", "zloto_cien", dl=0.03, grubosc=0.02))
        for n, y in enumerate(P["wiazania"]):
            wyn.append(BB.wiazanie("wiazanie %d" % n, c, y, "skora", "skora_ciemna", dl=0.034, grubosc=0.012))
        # listki ducha (Orbita_1–3): krążą wokół górnego końca łęczyska, oś pionowa
        zt, yt = S.x(c["x_c"] + 14), S.y(c["y0"] - 30) + 0.12
        Z["srodek"] = (0.0, _r(yt), _r(zt))
        for nr, (th, h) in enumerate(((20.0, 0.05), (140.0, -0.04), (260.0, 0.09)), start=1):
            rho = 0.24
            q = [rho * math.sin(math.radians(th)), yt + h, zt + rho * math.cos(math.radians(th))]
            pts = [[_r(q[0]), _r(q[1] - 0.06), _r(q[2])], [_r(q[0]), _r(q[1]), _r(q[2])], [_r(q[0]), _r(q[1] + 0.07), _r(q[2])]]
            wyn.append({"typ": "loft", "nazwa": "listek ducha %d" % nr, "siatka": "Orbita_%d" % nr, "punkty": pts,
                        "a": [0.03, 0.05, 0.006], "b": 0.014, "n": 2.0, "segm": 8, "szer": (1, 0, 0),
                        "konce": ["kopula", "szpic"], "kopula": 0.5, "ton": "neon_duch", "bez_decymacji": True})
            Z.setdefault("listki", []).append({"nazwa": "Orbita_%d" % nr, "promien": rho, "kat": th})
        return wyn
    paleta = {"leczysko": "EDE5D2", "lesk": "FFFBF0", "kosc_cien": "B9AD94", "zloto": "E7B43C", "zloto_cien": "A8771E",
              "skora": "6B4A30", "skora_ciemna": "45301E", "owijka": "8FD9C2", "owijka_ciemna": "4F9C88",
              "cieciwa": "7FF5E8", "neon_duch": "8CFFD9"}
    opis = BB.luk("las_legenda_jelen", "las_legenda_jelen", 2.0, maska, cieciwa, y_chwytu=P["y_chwytu"],
                  konce=("ikona", "ikona"), pomin=P["pomin"], ozdoby=ozdoby, paleta=paleta, budzet=3300,
                  grubosc=1.0, rmin=0.045, tony=tony, owijka={"od": P["owijka"][0], "do": P["owijka"][1], "ton": "owijka",
                                                               "pas": "owijka_ciemna", "n": 7, "grubosc": 0.012},
                  cieciwa_r=0.012)
    opis["siatki"] = {"las_legenda_jelen": {"budzet": 3300}, "Orbita_1": {"budzet": 160, "neon": "8CFFD9"},
                      "Orbita_2": {"budzet": 160, "neon": "8CFFD9"}, "Orbita_3": {"budzet": 160, "neon": "8CFFD9"}}
    cz_ef = {o["nazwa"]: {"neon": "8CFFD9", "orbita": 1.0, "promien": o["promien"], "kat": o["kat"], "puls": 0.5}
             for o in Z["listki"]}
    c0 = Z["srodek"]
    opis["efekty"] = L.efekty_wzor(
        "las_legenda_jelen", "Łuk Świetlistego Jelenia", "Świetlisty Jeleń", "zwiadowca", "8CFFD9", "F0FFF8",
        "orbita,smuga,aura",
        {"Efekt_Orbita": L.zaczep(c0, (0, 0, 0), "górny koniec łęczyska; oś Y = oś orbity trzech listków ducha (promień 0,24)"),
         "Efekt_Iskry": L.zaczep(c0, (0, 0, 0), "miętowe drobinki przy górnym końcu (aura)"),
         "Efekt_Smuga0": L.zaczep((0.0, 0.0, -0.05), (0, 0, 0), "początek smugi strzału: cięciwa w majdanie"),
         "Efekt_Smuga1": L.zaczep((0.0, 0.0, 0.45), (0, 0, 0), "koniec smugi: przed łukiem (kierunek strzału +Z)")},
        cz_ef, 0.5, orbita={"predkosc": 70, "os": "Efekt_Orbita", "kepler": False})
    return L.cieciwa_osobno(opis, "las_legenda_jelen")


# =========================================================================== MAG (Las): Złoty Żołądź
def zoladz():
    """Berło Złotego Żołędzia: skręcone drzewce z dwóch pasm dębowego konara (linia i grubość z ikony, szablon
    kostur(), pasma=2) z bocznym pędem pod głowicą; u góry złoty kielich, w nim świecący złoty żołądź (Swiec_Zoladz)
    pod łuskowatą czapeczką z ogonkiem; wokół sześć klapowanych liści dębu. Krążą trzy złote drobinki (Orbita_1–3)
    wokół żołędzia. Lustro X: głowica na zewnątrz prawej łapy. Chwyt w 42% długości od dołu."""
    P = PUNKTY["las_legenda_zoladz"]
    Z = {}

    def maska(im):
        return im[..., 3] > 128

    def y_drz(im, alfa):
        import numpy as np
        ys = np.nonzero(alfa.any(1))[0]
        return P["y_drz0"], int(ys.max()) - 6

    def tony(c):
        return [{"ton": "drewno_jasne", "kat": [150, 215]}, {"ton": "drewno_ciemne", "kat": [320, 40]},
                {"ton": "ciecie", "koniec": True, "t": [0.0, 0.1]}]

    def ozdoby(c):
        S, wyn = c["S"], []
        ke = lambda x, y, z=0.0: [_r(S.x(x)), _r(S.y(y)), _r(z)]                    # noqa: E731
        drewno = [{"ton": "drewno_jasne", "kat": [150, 215]}, {"ton": "drewno_ciemne", "kat": [320, 40]}]
        # pęd boczny pod głowicą
        wyn.append({"typ": "loft", "nazwa": "ped", "punkty": [ke(*p) for p in P["ped"]], "a": [0.04, 0.03, 0.018],
                    "b": [0.04, 0.03, 0.018], "n": 2.0, "segm": 10, "szer": (1, 0, 0), "konce": ["plaski", "kopula"],
                    "ton": "drewno", "tony": drewno})
        # szyjka: drzewce rozszerza się ku kielichowi
        xs0, ys0 = float(c["xs"][0]), float(c["ys"][0])
        wyn.append({"typ": "loft", "nazwa": "szyjka", "punkty": [ke(xs0, ys0 + 8), ke(P["os_x"], P["kielich_y"] + 26),
                                                                 ke(P["os_x"], P["kielich_y"] + 6)],
                    "a": [_r(c["rr"][-1] * 1.1), 0.08, 0.13], "b": [_r(c["rr"][-1]), 0.075, 0.12], "n": 2.0, "segm": 14,
                    "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": "drewno", "tony": drewno})
        # kielich: złoty, ząbkowany (pasy) — w nim żołądź
        kc = ke(P["os_x"], P["kielich_y"])
        wyn.append({"typ": "obrot", "nazwa": "kielich", "profil": [[0.0, -0.06], [0.1, -0.05], [0.16, -0.01],
                                                                  [0.19, 0.04], [0.18, 0.07], [0.0, 0.05]],
                    "srodek": kc, "segm": 18, "ton": "zloto", "tony": [{"ton": "zloto_cien", "ny": [-1.0, -0.3]}],
                    "bez_decymacji": True})
        # żołądź: świecące jajo (Swiec_Zoladz)
        R = S.d(P["orzech_r"])
        zc = ke(P["os_x"], P["orzech_y"])
        wyn.append({"typ": "obrot", "nazwa": "zoladz", "siatka": "Swiec_Zoladz", "profil": L.kula_prof(R, 12),
                    "srodek": zc, "segm": 20, "skala": (1.0, 1.18, 1.0), "ton": "neon", "bez_decymacji": True})
        Z["kula"] = zc
        # czapeczka: kopuła z łuską (kratka z tonów) i rant, ogonek
        Rc = S.d(P["czapka_r"])
        cc = ke(P["os_x"], P["czapka_y"])
        wyn.append({"typ": "obrot", "nazwa": "czapeczka", "profil": L.kula_prof(Rc, 12), "srodek": cc, "segm": 22,
                    "skala": (1.0, 0.62, 1.0), "ton": "czapka",
                    "tony": [{"ton": "czapka_ciemna", "seg": [k, k + 0.45]} for k in (6.0, 7.0, 8.0, 9.0, 10.0)]
                    + [{"ton": "czapka_jasna", "ny": [0.93, 1.0]}], "bez_decymacji": True})       # łuska: pierścienie
        wyn.append(BB.rurka("rant czapeczki", BB.pierscien(cc, (1, 0, 0), (0, 0, 1), Rc * 0.97, 24), 0.035,
                            "czapka_jasna", konce=("otwarty", "otwarty"), segm=8, szer=(0, 1, 0)))
        wyn.append({"typ": "loft", "nazwa": "ogonek", "punkty": [ke(*p) for p in P["ogonek"]], "a": [0.04, 0.032, 0.03],
                    "b": [0.04, 0.032, 0.03], "n": 2.0, "segm": 10, "szer": (1, 0, 0), "konce": ["plaski", "kopula"],
                    "ton": "czapka", "tony": [{"ton": "czapka_jasna", "kat": [150, 215]}]})
        # liście dębu: klapowane (szerokość faluje wzdłuż liścia), lekko za żołędziem
        for n, (p0, p1, w, z) in enumerate(P["liscie"]):
            pts = []
            for j in range(9):
                u = j / 8.0
                pts.append(ke(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, z + 0.04 * math.sin(math.pi * u)))
            szer = [0.25, 0.62, 0.42, 0.85, 0.55, 0.9, 0.5, 0.6, 0.08]
            wyn.append({"typ": "loft", "nazwa": "lisc %d" % n, "punkty": pts, "a": 0.016,
                        "b": [_r(S.d(w) * v) for v in szer], "n": 2.0, "segm": 8, "szer": (0, 0, 1),
                        "konce": ["kopula", "szpic"], "kopula": 0.4, "ton": "lisc",
                        "tony": [{"ton": "lisc_jasny", "t": [0.45, 1.0]}, {"ton": "lisc_ciemny", "kat": [80, 100]}],
                        "bez_decymacji": True})
        # złote drobinki (Orbita_1–3) wokół żołędzia
        for nr, (th, h) in enumerate(((10.0, 0.12), (130.0, -0.06), (250.0, 0.2)), start=1):
            rho = 0.44
            q = [zc[0] + rho * math.sin(math.radians(th)), zc[1] + h, zc[2] + rho * math.cos(math.radians(th))]
            wyn.append({"typ": "obrot", "nazwa": "drobinka %d" % nr, "siatka": "Orbita_%d" % nr,
                        "profil": L.kula_prof(0.045, 7), "srodek": [_r(v) for v in q], "segm": 8,
                        "skala": (1.0, 1.3, 1.0), "ton": "neon_drobinka", "bez_decymacji": True})
            Z.setdefault("drobinki", []).append({"nazwa": "Orbita_%d" % nr, "promien": rho, "kat": th})
        return wyn
    paleta = {"drewno": "8A5E36", "drewno_jasne": "B88A56", "drewno_ciemne": "5A3A20", "ciecie": "D2AA78",
              "zloto": "D9A232", "zloto_cien": "9A6A1A", "czapka": "9A7428", "czapka_ciemna": "62461A",
              "czapka_jasna": "C9A048", "lisc": "6A6232", "lisc_jasny": "8E8440", "lisc_ciemny": "443E1C",
              "neon": "FFC63A", "neon_drobinka": "FFE68A"}
    opis = BB.kostur("las_legenda_zoladz", "las_legenda_zoladz", 2.5, maska, y_drz, chwyt=0.42, lustro_x=True,
                     pasma=2, skret=2.0, ozdoby=ozdoby, paleta=paleta, budzet=3600, tony=tony, rmin=0.04, grubosc=1.0,
                     okno_x=P["okno_x"], wygl=15)
    kc = [-Z["kula"][0], Z["kula"][1], Z["kula"][2]]           # lustro X jak w kostur(..., lustro_x=True)
    opis["siatki"] = {"las_legenda_zoladz": {"budzet": 3600}, "Swiec_Zoladz": {"budzet": 500, "neon": "FFC63A"},
                      "Orbita_1": {"budzet": 150, "neon": "FFE68A"}, "Orbita_2": {"budzet": 150, "neon": "FFE68A"},
                      "Orbita_3": {"budzet": 150, "neon": "FFE68A"}}
    cz_ef = {"Swiec_Zoladz": {"neon": "FFC63A", "puls": 0.8}}
    for o in Z["drobinki"]:
        cz_ef[o["nazwa"]] = {"neon": "FFE68A", "orbita": 1.0, "promien": o["promien"], "kat": o["kat"], "puls": 0.6,
                             "migotanie": True}
    opis["efekty"] = L.efekty_wzor(
        "las_legenda_zoladz", "Berło Złotego Żołędzia", "Złoty Żołądź", "mag", "FFC63A", "FFF2B8", "orbita,puls,aura",
        {"Efekt_Orbita": L.zaczep(kc, (0, 0, 0), "środek żołędzia; oś Y = oś orbity trzech drobinek (promień 0,44)"),
         "Efekt_Iskry": L.zaczep(kc, (0, 0, 0), "złoty pyłek wokół żołędzia i liści (aura)"),
         "Efekt_Smuga0": L.zaczep([kc[0], kc[1] - 0.5, 0.0], (0, 0, 0), "dół smugi: drzewce pod głowicą (zapas)"),
         "Efekt_Smuga1": L.zaczep([kc[0], kc[1] + 0.3, 0.0], (0, 0, 0), "góra smugi: nad czapeczką (zapas)")},
        cz_ef, 0.6, orbita={"predkosc": 50, "os": "Efekt_Orbita", "kepler": False})
    return opis


# współrzędne w px wyprostowanej ikony roboczej (siatka: `ikony`, plik w CACHE legend)
PUNKTY = {
    "las_legenda_jelen": {
        "cieciwa_x": (240, 330), "y_chwytu": 380.0, "owijka": (338, 425), "pierscienie": (326, 436),
        "wiazania": (122, 632), "pomin": [(165, 222), (272, 318), (440, 488), (530, 590)],
        "odnoga_r": 21,
        # odnogi poroża: punkty (x, y) od łęczyska ku końcowi odnogi (dłuższe niż obrys ikony: czytelne z kamery gry)
        "odnogi": [[(400, 230), (412, 192), (424, 156), (440, 118)], [(406, 310), (442, 305), (476, 294), (500, 270)],
                   [(406, 454), (442, 456), (476, 464), (500, 488)], [(400, 540), (412, 576), (424, 610), (440, 646)]],
    },
    "las_legenda_zoladz": {
        "y_drz0": 302, "okno_x": (330, 404), "os_x": 380, "kielich_y": 262, "orzech_y": 200, "orzech_r": 62,
        "czapka_y": 128, "czapka_r": 82, "ogonek": [(380, 70), (377, 50), (386, 34)],
        "ped": [(396, 392), (412, 362), (428, 336)],
        # liście: (nasada, szpic, szerokość px, z)
        "liscie": [((340, 186), (262, 130), 54, -0.1), ((334, 228), (246, 236), 56, -0.07),
                   ((342, 266), (274, 306), 44, -0.04), ((420, 186), (498, 130), 54, -0.1),
                   ((426, 228), (514, 236), 56, -0.07), ((418, 266), (486, 306), 44, -0.04)],
    },

    "las_legenda_straznik": {
        "klinga": [(385, 38), (415, 62), (447, 130), (449, 300), (450, 480), (447, 497), (323, 497), (320, 480),
                   (321, 300), (323, 130), (355, 62)],
        "y_top": 38, "y_dol": 718, "y_k1": 497, "y_h0": 585, "y_h1": 652, "y_g": 618.0, "os_x": 385,
        "srodek_klingi": 300,
        # korzenie jelca (prawa strona; lewa lustrem): [(dx, y) od osi], promień w px
        "korzenie": [([(16, 512), (60, 500), (98, 478), (112, 452)], 17), ([(18, 530), (68, 540), (104, 564), (110, 594)], 16),
                     ([(14, 546), (38, 572), (48, 600)], 11)],
        "jelec_y": 524, "jelec_r": 36, "glowica_y": 684, "glowica_r": 30,
        "pnacze_y": (488, 196, 40), "pnacze_zwoje": 1.5, "pnacze_szer": lambda y: 74.0, "listki": (13, 26, 38),
    },
}

BRONIE = {"las_legenda_straznik": straznik_gaju, "las_legenda_jelen": jelen, "las_legenda_zoladz": zoladz}
NAZWY = {"las_legenda_straznik": "Ostrze Serca Gaju (Strażnik Gaju, legenda Lasu)",   # jak legendy Bagna
         "las_legenda_jelen": "Łuk Świetlistego Jelenia (Świetlisty Jeleń, legenda Lasu)",
         "las_legenda_zoladz": "Berło Złotego Żołędzia (Złoty Żołądź, legenda Lasu)"}
KLASY = {"las_legenda_straznik": "wojownik", "las_legenda_jelen": "zwiadowca", "las_legenda_zoladz": "mag"}
RODZAJE = {"las_legenda_straznik": "miecz", "las_legenda_jelen": "luk", "las_legenda_zoladz": "kostur"}
# pochylenie w łapie (szukaj_pochylenia, 16.12): chód +0,16, spoczynek +0,18, atak +0,11 (rodzajowy: głowa −0,12)
POCHYLENIE = {"las_legenda_straznik": (0.0, 0.0, 0.0, -15.0)}


def zarejestruj():
    L.IKONY.update(IKONY)
    L.BRONIE.update(BRONIE)
    L.NAZWY.update(NAZWY)
    L.KLASY.update(KLASY)
    L.AKTORZY.update({i: dict(L._AK[k]) for i, k in KLASY.items()})
    L.RODZAJE_BRONI.update(RODZAJE)
    L.POCHYLENIE.update(POCHYLENIE)


def roblox(co):
    """Wgranie i wstawienie do ReplicatedStorage/BronieKlas narzędziem bronie_klas_roblox.py. Sekcja „gra” broni Lasu
    powstaje tylko w pamięci procesu (nie w <id>_efekty.json), żeby generatory katalogów kuźni jej nie podjęły, zanim
    kuźnia dostanie stopień Lasu."""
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
