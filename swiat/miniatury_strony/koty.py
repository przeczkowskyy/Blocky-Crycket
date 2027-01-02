# -*- coding: utf-8 -*-
"""Koty do miniatur strony gry: PNG z przezroczystym tłem, te same modele, zbroje, bronie i klipy co w grze.

    python -B swiat/miniatury_strony/koty.py <folder wyjścia> [nazwa …]
"""
import copy
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
# nazwa: (zbroja, bronie, klip, klatka, kierunek kamery)
ROZM = int(os.environ.get("ROZM", 1500))
POZY = {"goly_stoi": (None, ["kot_rycerz_kamien_na_kijku"], "idle_miecz", 0, (0.45, 0.10, 1.0)),
        "goly_wiwat": (None, [], "wiwat", 15, (0.35, 0.08, 1.0))}
SMOK = ("unique_smok", ["unique_smok", "tarcza_skrzydlo_smoka"])
for _f in (4, 7, 9, 11, 13, 16):
    POZY["goly_mlot%d" % _f] = (None, ["kot_rycerz_kamien_na_kijku"], "atak_mlot", _f, (0.9, 0.12, 0.8))
    POZY["smok_atak%d" % _f] = SMOK + ("atak", _f, (0.9, 0.08, 0.8))
for _f in (8, 14, 20, 26):
    POZY["smok_cios%d" % _f] = SMOK + ("miazdzacy_cios", _f, (0.7, 0.05, 1.0))
    POZY["smok_wiwat%d" % _f] = SMOK + ("wiwat", _f, (0.4, 0.05, 1.0))


def main(wy, nazwy):
    from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_rasy as R, zbroje_gladkie as Z, bronie_gladkie as BG, przymiarka_v3 as P
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, pakiet, razy_wektor, zapisz_json
    B.SKRYPT = os.path.join(TU, "koty_blender.py")
    R.zaladuj("czlowiek")
    os.makedirs(B.CACHE, exist_ok=True)
    os.makedirs(wy, exist_ok=True)
    tmp, png, cialo = B._dane_ciala("czlowiek")
    p, pak = B._pakiet("czlowiek", tmp, nowy=True)
    mam = {k.nazwa for k in p.klipy}
    for k in BG.aktor("kot_wojownik").klipy:
        k = copy.deepcopy(k)
        k.nazwa = "w:" + k.nazwa
        p.klipy.append(k)
    zapisz_json(pakiet([p]), pak)
    kat, koty = P.katalog(), []
    for n in nazwy or POZY:
        zb, br, klip, f, kier = POZY[n]
        prz = [Z._uzupelnij(q) for q in Z.opis_zestawu(zb)["przedmioty"]] if zb else []
        rzeczy = []
        for i in br:
            w = kat[i]
            k = B._chwyt(w)
            kosc, Rk, t = p._ramka_zaczepu(k["zaczep"])
            v = razy_wektor(Rk, k["pos"])
            rzeczy.append({"glb": P.glb_broni(w), "kosc": kosc, "t0": [t[j] + v[j] for j in range(3)],
                           "R0": [list(r) for r in mnoz(Rk, macierz_obrotu(*k["rot"]))]})
        koty.append({"nowy": True, "tmp": tmp, "klip": "w:" + klip, "klatka": f, "kierunek": kier, "rozmiar": ROZM, "probki": 24, "margines": 1.7,
                     "wyj": os.path.join(os.path.abspath(wy), "kot_%s.png" % n), "blisko": False, "plik_pakietu": pak, "id_modelu": p.id, "przedmioty": rzeczy,
                     "zbroje": [{"glb": os.path.join(Z.WYNIK, q["id"] + ".glb"), "siatki": q["siatki"]} for q in prz],
                     "ukrywa": [w for q in prz for w in (q.get("ukrywa") or ())], "zakrywa": sorted({w for q in prz for w in (q.get("zakrywa") or ())}),
                     "uszy": next((q["uszy"] for q in prz if q.get("uszy")), None)})
    B._blender({"wyj": B.CACHE, "tmp": tmp, "cialo": cialo, "tekstura": png, "koty": koty, "glb": os.path.join(tmp, "x.glb")}, tmp)


main(sys.argv[1], sys.argv[2:])
