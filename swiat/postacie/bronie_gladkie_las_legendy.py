# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — legendy LASU (D-285, Karol 16.12.2026: „w lesie też jest jeden set legendarny, epicki itd.”).
Status: propozycja. Pilot: Ostrze Serca Gaju (Pancerz Strażnika Gaju, Wojownik) — reszta po akceptacji pilota.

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


# współrzędne w px wyprostowanej ikony roboczej (siatka: `ikony`, plik w CACHE legend)
PUNKTY = {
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

BRONIE = {"las_legenda_straznik": straznik_gaju}
NAZWY = {"las_legenda_straznik": "Ostrze Serca Gaju (Strażnik Gaju, legenda Lasu)"}   # jak legendy Bagna
KLASY = {"las_legenda_straznik": "wojownik"}
RODZAJE = {"las_legenda_straznik": "miecz"}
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
