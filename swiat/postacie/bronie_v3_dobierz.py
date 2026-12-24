# -*- coding: utf-8 -*-
"""Dobór wielkości broni v3 pod bramki (bronie_v3_kontrola.bramki): od najodważniejszej wersji do najskromniejszej,
pierwsza, która przechodzi na wszystkich trzech kotach, trafia do wynik/bronie_v3/dobrane.json. Gdy żadna nie
przechodzi, broń zostaje w dzisiejszej wersji (wpis "dzisiejsza": true — plik GLB v3 jest usuwany).

    python -B swiat/postacie/bronie_v3_dobierz.py id …        # po 2–3 bronie na raz (ok. minuty)
"""
import json
import os
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.postacie import bronie_v3 as V3, bronie_v3_kontrola as K  # noqa: E402

# (mnożnik szerokości, grubości, długość, strona ciała albo None, mnożnik części pod dłonią)
# Długość części roboczej najwyżej o 0,1 m krócej: mocniejsze skracanie spłaszczało kule i żołędzie w krążki, a miecze
# robiło krótszymi niż dziś. Nie ma też szczebla „nic nie zmieniaj”: taka broń uczciwie zostaje dzisiejsza.
STOPNIE = ((1.0, 1.0, "min0", None, 1.0), (1.0, 0.5, 0.0, None, 0.0), (0.8, 0.8, -0.1, -0.4, 0.5),
           (0.6, 0.4, 0.0, -0.6, 0.0), (0.7, 0.2, -0.1, -0.8, 0.0), (0.4, 0.4, 0.0, None, 0.0),
           (0.4, 0.2, -0.1, -0.5, 0.0), (0.3, 0.0, 0.0, -0.8, 0.0))
PRZEBUDOWANE = {"kot_rycerz_podworkowy_miecz": ((0, 0.95), (0, 0.9), (-0.02, 0.9), (0, 0.82), (-0.04, 0.9), (-0.06, 0.82), (-0.02, 0.75), (-0.08, 0.75)),
                "kot_rycerz_targowy_miecz": ((0, 1.0), (-0.03, 1.0), (-0.05, 1.0), (-0.04, 0.92), (-0.06, 0.88), (-0.08, 0.85), (-0.1, 0.8), (-0.08, 0.75), (-0.12, 0.72), (-0.06, 0.65))}


def warianty(plik, rodzaj):
    baza = dict(V3.KONFIG.get(plik) or V3.PROFILE[rodzaj])
    if plik in PRZEBUDOWANE:
        return [{"po": list(p)} for p in PRZEBUDOWANE[plik]]
    wyn = []
    sx, sz, sl = baza["rob"]
    dx, dz = baza.get("dol", (sx, sz))
    for ms, mg, dl, bok, md in STOPNIE:
        dlug = max(min(sl, 0.0), -0.1) if dl == "min0" else dl
        v = {"rob": [sx * ms, sz * mg, dlug], "dol": [dx * md, dz * md], "orb": ms}
        if bok is not None:
            v["bok"] = bok
        if "glowica" in baza:
            y0, hx, hz, hl = baza["glowica"]
            v["glowica"] = [y0, hx * ms, hz * mg, min(hl, hl * ms + dlug * (1 - ms))]
        if baza.get("luk"):
            v["srodek"] = baza.get("srodek", 0.45) * ms
        wyn.append(v)
    return wyn


def dobierz(id_, ex, d):
    w, plik = K.bronie_lasu()[id_]
    p = os.path.join(V3.WYNIK, "dobrane.json")
    c = json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {}
    c.pop(plik, None)

    def zapisz():
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(c, f, ensure_ascii=False, indent=1)
    zapisz()
    lista, tmp = warianty(plik, w["rodzaj"]), tempfile.mkdtemp(prefix="v3_dob_")
    powody, wybrany, nr_w = None, None, None
    try:
        for od in range(0, len(lista), 3):
            pary = []
            for n in range(od, min(od + 3, len(lista))):
                c[plik] = lista[n]
                zapisz()                                                     # przerob czyta dobrane.json
                kat = os.path.join(tmp, str(n))
                V3.przerob(plik, V3.S, kat, rodzaj=w["rodzaj"])
                pary.append((w, os.path.join(kat, plik + ".glb")))
            for j, x in enumerate(K.mierz(pary, ex)):
                zle = K.bramki(d[id_], x)
                powody = zle if powody is None or len(zle) < len(powody) else powody
                if not zle:
                    wybrany, nr_w = lista[od + j], od + j
                    break
            if wybrany is not None:
                break
        c[plik] = dict(wybrany, stopien=nr_w) if wybrany is not None else {"dzisiejsza": True, "powody": powody}
        zapisz()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if wybrany is not None:
        V3.przerob(plik, rodzaj=w["rodzaj"])
    else:
        for r in (".glb", "_cieciwa.json", "_efekty.json"):                    # nasza kopia; źródło zostaje
            q = os.path.join(V3.WYNIK, plik + r)
            if os.path.isfile(q):
                os.remove(q)
        shutil.rmtree(os.path.join(V3.WYNIK, plik + "_tekstury"), ignore_errors=True)
    print("%-30s %s" % (id_, "stopień %d: %s" % (nr_w, wybrany) if wybrany is not None else "ZOSTAJE DZISIEJSZA: %s" % powody[:4]), flush=True)


def main(argv):
    from swiat.postacie import koty_ras_v3_rasy as R
    with R.Kolejka(), R._Pula() as ex:
        d = K.dzis(argv, ex)
        for i in argv:
            dobierz(i, ex, d)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
