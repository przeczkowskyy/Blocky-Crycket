#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KONTROLA CHWYTU TARCZ Z PRZESUNIĘCIEM (tarcze_gra.PRZESUNIECIE) — odstęp tarczy od ciała kota, miecza i ziemi w każdej
klatce klipów walki (jak bronie_gladkie_tarcze.kontrola, ale punkty tarczy przesunięte o przesunięcie z danych gry).

    python -B swiat/postacie/tarcze_chwyt.py kontrola [--tylko kolo_ratunkowe,muszla_przyplywu]

Wynik: wynik/bronie_gladkie/tarcze_przesuniecie.json — {klucz: {przesuniecie, pos, klipy: {klip: {odstep, miecz, ziemia}},
najgorszy: {klip, odstep}, ziemia_min, czysto}}. czysto = żaden klip nie wchodzi w ciało (odstęp ≥ 0) i obowiązkowe klipy
(idle_miecz, chód, atak) mają zapas ≥ 0,05 oraz ziemię ≥ 0. Kontrola jest wolna (ok. 15–40 s na tarczę).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)


def kontroluj(klucz):
    import numpy as np
    from swiat.postacie import bronie_gladkie_tarcze as T
    from swiat.postacie import bronie_gladkie_tarcze_las  # noqa: F401 — tarcze Lasu dopisują się do katalogów T
    from swiat.postacie import tarcze_gra as G
    T.zarejestruj()
    d = G.PRZESUNIECIE.get(klucz, G.PRZESUNIECIE_DOM)
    P = T.powierzchnia_glb(os.path.join(T.WYNIK, T.idt(klucz) + ".glb"))
    mg = os.path.join(T.WYNIK, T.MIECZE[klucz] + ".glb") if T.MIECZE.get(klucz) else ""
    Pm = T.powierzchnia_glb(mg) if mg and os.path.isfile(mg) else None
    k = T.kontrola(klucz, P + np.array(d), Pm, klipy=T.KLIPY_DODATKOWE)
    najgorszy = min(k.items(), key=lambda kv: kv[1]["odstep"])
    wym = [v for n, v in k.items() if n in T.KLIPY]
    czysto = (najgorszy[1]["odstep"] >= 0.0 and all(v["odstep"] >= T.ZAPAS and v["ziemia"] >= 0.0 for v in wym))
    return {"przesuniecie": list(d),
            "klipy": {n: {"odstep": v["odstep"], "miecz": v["miecz"], "ziemia": v["ziemia"]} for n, v in k.items()},
            "najgorszy": {"klip": najgorszy[0], "odstep": najgorszy[1]["odstep"]},
            "ziemia_min": min(v["ziemia"] for v in k.values()), "czysto": bool(czysto)}


def main(argv):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    from swiat.postacie import tarcze_gra as G
    tylko = []
    if "--tylko" in argv:
        tylko = argv[argv.index("--tylko") + 1].split(",")
    sciezka = os.path.join(G.WYNIK, "tarcze_przesuniecie.json")
    wynik = {}
    if os.path.isfile(sciezka):
        with open(sciezka, encoding="utf-8") as f:
            wynik = json.load(f)
    for klucz in G.LICZBY:
        if tylko and klucz not in tylko:
            continue
        wynik[klucz] = kontroluj(klucz)
        w = wynik[klucz]
        print("%-20s przesunięcie %s: najgorszy %s %+.3f, ziemia min %+.3f, czysto: %s" % (
            klucz, w["przesuniecie"], w["najgorszy"]["klip"], w["najgorszy"]["odstep"], w["ziemia_min"], w["czysto"]),
              flush=True)
        with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[2:] if len(sys.argv) > 1 and sys.argv[1] == "kontrola" else sys.argv[1:])
