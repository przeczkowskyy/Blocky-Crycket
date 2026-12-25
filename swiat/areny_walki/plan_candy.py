#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plany aren Las i Dżungla w stylu Candy Sky (Paweł 25.12.2026, D-352). Nadpisują wpisy z plan.py.

Położenie, model, znacznik Scena, źródła walk i profil kamer zostają z plan.py; stąd są kolory, posadzka, rośliny,
horyzont, nastrój i detale. Rodziny brył i budowa: candy.py. Bagno jest Candy Sky od 24.12 i ma plan w plan.py.
"""
import copy


def _luki(rodzina, luki, r, n, k, grupa="Bliskie", **kw):
    return dict({"grupa": grupa, "rodzina": rodzina, "luki": luki, "r": r, "n": n, "k": k}, **kw)


def _pkt(rodzina, kat, r, k=1.0, grupa="Kulisy", **kw):
    return dict({"grupa": grupa, "rodzina": rodzina, "kat": kat, "r": r, "k": k}, **kw)


def plan_las(stare):
    A = copy.deepcopy(stare)
    A["paleta"] = {
        "kor1": "6CCB55", "kor2": "8FDD5C", "kor3": "A9E86C", "pien": "BC7C3C", "pien_ciemny": "9C622E", "pien_jasny": "E0A45C",
        "krem": "FFF2D2", "krem_cien": "F2D9A8", "kap_roz": "F4628F", "kap_czerw": "F0564C", "kap_pom": "FF9D42",
        "kw_roz": "FF8FC0", "kw_zolty": "FFD94A", "kw_bialy": "FFF8EA", "kw_srodek": "FFB52E", "liana": "4FB04A",
        "glaz": "C3CFE6", "glaz_jasny": "DCE4F4",
        "p_brzeg": "E9C078", "p_obrys": "C98F4C", "p_pole": "F0CF8C", "p_lisc": "86CF5C", "p_lisc_jasny": "C4EE94",
        "p_platek": "F9A8C9", "p_platek2": "FFD3E3", "p_biel": "FFF6E4", "p_zloto": "FFC93C",
        "s_1": "7ED08A", "s_2": "A3DFA6", "s_3": "C3EBC4", "w_1": "9FDB8C", "w_2": "B9E6A2",
        "g_tlo": "8CD462", "g_srodek": "A0DF6E", "g_slonce": "BDEA83",
    }
    A["grunt"] = {"y": -0.6, "kolor": "g_tlo", "mat": "SmoothPlastic",
                  "laty": [{"r": 54.0, "kolor": "g_srodek", "mat": "SmoothPlastic"}, {"r": 34.0, "kolor": "g_slonce",
                                                                                     "mat": "SmoothPlastic"}],
                  "plamy": {"n": 12, "r": (62, 190), "rozmiar": (9, 22), "kolory": ["g_srodek", "g_slonce"]}}
    A["plac"] = {"styl": "candy_las", "kolory": ["p_pole", "p_brzeg", "p_obrys"]}
    A["obrecz"] = {"rodzina": "cukierki", "r": 23.7, "n": 26, "kolory": ["kw_roz", "kw_bialy", "kw_zolty"], "podstawa": "krem_cien",
                   "przerwy": [(262, 278)]}
    A["warstwy"] = [
        _luki("c_krzak", [(200, 250), (290, 340)], (30, 50), 7, (0.7, 1.0), min_odstep=8.0, dosun=True, jagody="kw_roz"),
        _luki("c_muchomor", [(208, 248), (292, 332)], (40, 58), 4, (0.45, 0.7), min_odstep=9.0, dosun=True, kapelusz="kap_pom"),
        _luki("c_kwiaty", [(0, 360)], (26, 64), 22, (0.9, 1.3), min_odstep=5.0),
        _luki("c_kepa", [(190, 350)], (26, 52), 10, (0.9, 1.3)),
        _luki("c_krzak", [(35, 145)], (40, 80), 5, (0.9, 1.2), min_odstep=14.0),
        _luki("c_krzak", [(0, 360)], (60, 94), 18, (1.4, 2.0), "Sciana", dosun=True),
        _luki("c_drzewo", [(0, 250), (290, 360)], (66, 98), 24, (1.0, 1.4), "Sciana", dosun=True, min_odstep=13.0),
        _luki("c_drzewo", [(250, 290)], (100, 116), 4, (1.0, 1.3), "Sciana", dosun=True, min_odstep=13.0),
        _luki("c_drzewo", [(0, 360)], (104, 126), 14, (1.3, 1.7), "Sciana", dosun=True, min_odstep=17.0),
    ]
    A["punkty"] = [
        _pkt("c_muchomor", 2, 40, 1.7, ry=200, kapelusz="kap_roz"), _pkt("c_muchomor", 351, 46, 1.15, ry=40, kapelusz="kap_pom"),
        _pkt("c_muchomor", 178, 40, 1.85, ry=20, kapelusz="kap_czerw"), _pkt("c_muchomor", 189, 46, 1.2, ry=110, kapelusz="kap_pom"),
        _pkt("c_glaz", 10, 29, 0.8), _pkt("c_glaz", 170, 30, 0.9),
        _pkt("c_krzak", 357, 26, 1.0, jagody="kw_roz"), _pkt("c_krzak", 184, 26, 1.0, jagody="kw_zolty"),
        # wielkie muchomory-cukierki na tle: znak polany, rama wokół walczących
        _pkt("c_muchomor", 255, 72, 2.0, "Muchomory", ry=20, kapelusz="kap_roz"),
        _pkt("c_muchomor", 287, 78, 2.5, "Muchomory", ry=70, kapelusz="kap_czerw"),
        _pkt("c_muchomor", 272, 98, 1.5, "Muchomory", ry=0, kapelusz="kap_pom"),
        _pkt("c_muchomor", 90, 96, 2.2, "Muchomory", ry=0, kapelusz="kap_roz"),
        _pkt("c_olbrzym", 234, 70, 1.05, "Olbrzymy", korona_ku=60), _pkt("c_olbrzym", 310, 70, 1.05, "Olbrzymy", korona_ku=120),
        _pkt("c_olbrzym", 14, 58, 1.0, "Olbrzymy", korona_ku=190), _pkt("c_olbrzym", 166, 58, 1.0, "Olbrzymy", korona_ku=350),
        _pkt("c_olbrzym", 118, 96, 1.2, "Olbrzymy", korona_ku=280),
    ]
    A["korony_nad"] = {"n": 9, "r": (66, 96), "y": (44.0, 52.0), "d": (15.0, 21.0)}
    A["sylwety"] = [
        {"rodzina": "sylweta_candy", "r": (138, 162), "krok_kata": 11.0, "k": (1.4, 1.9), "kolor": "s_1"},
        {"rodzina": "sylweta_candy", "r": (168, 196), "krok_kata": 13.0, "k": (1.8, 2.3), "kolor": "s_2"},
        {"rodzina": "pagorki", "r": (204, 222), "n": 18, "d": (70, 104), "kolory": ["w_1", "w_2"]},
        {"rodzina": "wal_kul", "r": 232.0, "n": 26, "d": 108.0, "kolory": ["s_3", "w_2"], "faza": 7.0},
    ]
    A["nastroj"] = {"Density": 0.22, "Offset": 0.2, "Haze": 1.0, "Glare": 0.1, "Color": "E4F6E8", "Decay": "BFE3D8"}
    A["detale"] = [{"typ": "liscie", "n": 12, "r": [26, 60], "y": [6, 26], "kolory": ["FF8FC0", "FFD94A", "A9E86C", "FFF8EA"]},
                   {"typ": "pylki", "punkty": "Muchomory", "kolor": "FFF2B0", "tempo": 3}]
    return A


def plan_dzungla(stare):
    A = copy.deepcopy(stare)
    A["paleta"] = {
        "dzungla_kamien": "F4D9A4", "dzungla_kamien_ciemny": "DFB77A", "dzungla_kamien_jasny": "FFEDC6", "dzungla_mech": "6FD058",
        "dzungla_liana": "45AE45", "dzungla_woda": "35D3CF", "dzungla_woda_jasna": "A6F0F0", "dzungla_piana": "F4FFFC",
        "dzungla_zloto": "FFC433", "dzungla_lisc": "4CC24C", "dzungla_lisc_jasny": "83DB55", "dzungla_kwiat_zolty": "FFD84A",
        "dzungla_kwiat_neon": "FF6FB0", "dz_kwiat_rozowy": "FF6FB0", "dz_kwiat_jarzacy": "FFD84A", "tusz": "8A5A30",
        "akc_turkus": "2FC9BF",
        "kor1": "4CC452", "kor2": "6FD455", "kor3": "99E25E", "pien": "B8743E", "liana": "45AE45",
        "krem": "FFF2D2", "kw_roz": "FF5FA8", "kw_zolty": "FFD23C", "kw_bialy": "FF8A3D", "kw_srodek": "FFF6D8",
        "kw_czerw": "F4524A", "glaz": "F0D7A8", "glaz_jasny": "FFEAC4",
        "p_brzeg": "E8C382", "p_obrys": "C99A5C", "p_pole": "F1D291", "p_turkus": "3ECFC2", "p_lisc": "6ED05A",
        "p_platek": "FF9F45", "p_zloto": "FFC433",
        "g_tlo": "66C850", "g_srodek": "82D65A", "g_kamien": "EBCB8E",
        "s_1": "84D3A6", "s_2": "A8E0C2", "s_3": "C8ECD8", "w_1": "97D9A2", "w_2": "B6E6BC",
    }
    # rośliny mapy (palma) biorą klucze dz_ — te same barwy co reszta areny, tylko pogodniejsze
    import rekwizyty as R
    for kl, v in R.PALETA.items():
        if kl.startswith("dz_") and kl not in A["paleta"]:
            A["paleta"][kl] = _jasniej(v, 0.14)
    A["grunt"] = {"y": -0.6, "kolor": "g_tlo", "mat": "SmoothPlastic",
                  "laty": [{"r": 50.0, "kolor": "g_srodek", "mat": "SmoothPlastic"}, {"r": 29.0, "kolor": "g_kamien",
                                                                                     "mat": "SmoothPlastic"}],
                  "plamy": {"n": 12, "r": (58, 190), "rozmiar": (8, 20), "kolory": ["g_srodek", "kor2"]}}
    A["plac"] = {"styl": "candy_dzungla", "kolory": ["p_pole", "p_turkus", "p_obrys"]}
    A["obrecz"] = {"rodzina": "cukierki", "r": 23.7, "n": 24, "kolory": ["akc_turkus", "dzungla_zloto"], "podstawa": "dzungla_kamien_jasny",
                   "przerwy": [(262, 278)]}
    A["warstwy"] = [
        _luki("c_kwiaty", [(0, 360)], (26, 66), 11, (1.0, 1.5), min_odstep=5.0, kolory=("kw_roz", "kw_zolty", "kw_bialy", "kw_czerw")),
        _luki("c_lisc", [(200, 252), (288, 340)], (34, 54), 5, (0.55, 0.75), dosun=True, min_odstep=8.0),
        _luki("c_krzak", [(196, 250), (290, 344)], (30, 52), 6, (0.7, 1.0), min_odstep=8.0, dosun=True, jagody="kw_czerw"),
        _luki("kolumna_zlamana", [(214, 248), (292, 326)], (40, 56), 2, (0.9, 1.1), dosun=True, min_odstep=14.0),
        _luki("c_lisc", [(30, 150)], (40, 86), 4, (0.8, 1.0), min_odstep=14.0),
        _luki("c_krzak", [(40, 140)], (38, 84), 4, (0.9, 1.3), min_odstep=12.0, jagody="kw_roz"),
        _luki("c_krzak", [(0, 250), (290, 360)], (60, 92), 14, (1.4, 2.1), "Sciana", dosun=True, min_odstep=9.0),
        _luki("c_drzewo", [(286, 254)], (68, 100), 18, (1.05, 1.4), "Sciana", dosun=True, min_odstep=13.0, liany=True, owoce="kw_roz"),
        _luki("c_lisc", [(196, 252), (288, 344)], (58, 80), 6, (1.3, 1.8), "Sciana", dosun=True, min_odstep=9.0),
        _luki("palma", [(196, 254), (286, 344)], (62, 96), 8, (1.1, 1.4), "Sciana", dosun=True, min_odstep=9.0),
        _luki("c_drzewo", [(0, 360)], (104, 126), 12, (1.3, 1.6), "Sciana", dosun=True, min_odstep=17.0),
    ]
    A["punkty"] = [
        _pkt("posag_dzungli", 0, 30), _pkt("posag_dzungli", 180, 30),
        _pkt("c_lisc", 351, 38, 1.2), _pkt("c_lisc", 10, 40, 1.0), _pkt("c_lisc", 170, 39, 1.1), _pkt("c_lisc", 190, 38, 1.2),
        _pkt("c_kwiaty", 6, 26, 1.4), _pkt("c_kwiaty", 354, 27, 1.3), _pkt("c_kwiaty", 174, 26, 1.3), _pkt("c_kwiaty", 186, 27, 1.4),
        _pkt("c_swiatynia", 270, 96, 1.2, "Swiatynia"),
        _pkt("posag_dzungli", 259, 74, 0.85, "Swiatynia"), _pkt("posag_dzungli", 281, 74, 0.85, "Swiatynia"),
        _pkt("c_wodospad", 316, 92, 1.0, "Wodospad"), _pkt("c_wodospad", 224, 98, 0.75, "Wodospad"),
        _pkt("kolumna_stojaca", 246, 70, 1.1, "Swiatynia"), _pkt("kolumna_stojaca", 294, 70, 1.0, "Swiatynia"),
        _pkt("brama_ruin", 90, 102, 1.25, "Swiatynia"),
        _pkt("c_hibiskus", 253, 64, 1.1, "Kwiaty", platek="kw_roz"), _pkt("c_hibiskus", 287, 64, 1.1, "Kwiaty", platek="kw_czerw"),
        _pkt("c_hibiskus", 240, 56, 0.9, "Kwiaty", platek="kw_bialy"), _pkt("c_hibiskus", 302, 54, 0.9, "Kwiaty", platek="kw_roz"),
        _pkt("c_hibiskus", 358, 33, 0.8, "Kwiaty", platek="kw_czerw"), _pkt("c_hibiskus", 182, 33, 0.8, "Kwiaty", platek="kw_bialy"),
    ]
    A["korony_nad"] = {"n": 7, "r": (68, 98), "y": (42.0, 50.0), "d": (15.0, 21.0)}
    A["sylwety"] = [
        {"rodzina": "sylweta_candy", "r": (136, 162), "krok_kata": 11.0, "k": (1.5, 2.0), "kolor": "s_1"},
        {"rodzina": "sylweta_candy", "r": (168, 196), "krok_kata": 13.0, "k": (1.8, 2.4), "kolor": "s_2"},
        {"rodzina": "pagorki", "r": (204, 222), "n": 18, "d": (72, 108), "kolory": ["w_1", "w_2"]},
        {"rodzina": "wal_kul", "r": 232.0, "n": 26, "d": 108.0, "kolory": ["s_3", "w_2"], "faza": 7.0},
    ]
    A["nastroj"] = {"Density": 0.22, "Offset": 0.16, "Haze": 1.0, "Glare": 0.1, "Color": "E2F5E4", "Decay": "B2E0D0"}
    A["detale"] = [{"typ": "liscie", "n": 16, "r": [26, 60], "y": [6, 26], "kolory": ["FF8FB8", "FFD84A", "F4524A", "FFF6E0"]},
                   {"typ": "ogniki", "n": 8, "r": [30, 80], "y": [1.0, 7.0], "kolor": "FFE27A", "swiatla": 2},
                   {"typ": "pylki", "punkty": "Wodospad", "kolor": "F4FFFC", "tempo": 6}]
    return A


def _jasniej(hex_, k):
    return "%02X%02X%02X" % tuple(int(c + (255 - c) * k) for c in (int(hex_[i:i + 2], 16) for i in (0, 2, 4)))


PLANY = {"las": plan_las, "dzungla": plan_dzungla}


def nadpisz(areny):
    for klucz, plan in PLANY.items():
        areny[klucz] = plan(areny[klucz])
