# -*- coding: utf-8 -*-
"""Eksport FBX/GLB nowych potworów Lasu (D-294) zwykłą drogą `podglad_postaci.py`, ale przez `blender_gladkie.py`.

    python -B swiat/las_potwory_candy/eksport.py lesny_slime            # -> swiat/postacie/wynik/candy_lesny_slime/
    python -B swiat/las_potwory_candy/eksport.py lesny_slime --wyj <folder>

`podglad_postaci.py` woła `blender_postac.py`, który nie zna brył `miekki`/`toczony`/`rura`/`loft`; tu podmieniamy
tylko ścieżkę skryptu Blendera w pamięci (pliki Karola i Pawła bez zmian). Po eksporcie ta sama naprawa ścieżek
w FBX i kontrola śladów dysku co w `przebuduj.py`, a do `porownanie.json` idzie zgodność kości, zaczepów i klipów
z obecnym modelem (`swiat/postacie/<id>.py`).
"""
import argparse
import json
import os
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)

from swiat.postacie.biblioteka import podglad_postaci as pp  # noqa: E402
from swiat.postacie.przebuduj import napraw_fbx, slady_dysku  # noqa: E402

pp.SKRYPT = os.path.join(REPO, "swiat", "pustynia_potwory", "blender_gladkie.py")
WYNIK = os.path.join(REPO, "swiat", "postacie", "wynik")


def porownaj(n):
    """Kości (nazwa, rodzic), zaczepy i klipy (nazwa, liczba klatek) nowego modelu wobec obecnego."""
    import importlib
    stary = importlib.import_module("swiat.postacie." + n).zbuduj()
    nowy = importlib.import_module("swiat.las_potwory_candy." + n).zbuduj()
    s, w = stary.json(), nowy.json()

    def kosci(d):
        return {k["n"]: k.get("r") for k in d["kosci"]} if isinstance(d["kosci"], list) else dict(d["kosci"])

    def zacz(d):
        return sorted(z["n"] if isinstance(z, dict) else z for z in d.get("zaczepy", []))

    def klipy(d):
        return {k["n"]: (k.get("kl") or k.get("klatki") or len(k.get("kanaly", []))) for k in d["klipy"]}

    ks, kw = kosci(s), kosci(w)
    return {"model": nowy.id, "wzor": stary.id,
            "kosci_zgodne": ks == kw, "kosci_brak": sorted(set(ks) - set(kw)), "kosci_nowe": sorted(set(kw) - set(ks)),
            "zaczepy_zgodne": zacz(s) == zacz(w), "klipy_zgodne": klipy(s) == klipy(w),
            "klipy": sorted(klipy(w)), "bryly": [len(s["czesci"]), len(w["czesci"])], "gladki": bool(w.get("gladki"))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modul")
    ap.add_argument("--wyj", default="")
    a = ap.parse_args()
    cel = os.path.abspath(a.wyj or os.path.join(WYNIK, "candy_" + a.modul))
    robocze = tempfile.mkdtemp(prefix="candy_eksport_%s_" % a.modul)
    sys.argv = ["podglad_postaci.py", "--modul", os.path.join(TU, a.modul + ".py"), "--wyj", robocze,
                "--eksport", "--bez-renderu"]
    kod = pp.main()
    if kod:
        raise SystemExit("podglad_postaci: kod %s (robocze zostaje: %s)" % (kod, robocze))
    if os.path.isdir(cel):
        shutil.rmtree(cel)
    os.makedirs(cel)
    for nazwa in sorted(os.listdir(robocze)):
        z = os.path.join(robocze, nazwa)
        if nazwa.endswith((".fbx", ".glb", ".blend", "_raport.json")) or (os.path.isdir(z) and nazwa.endswith("_tekstury")):
            (shutil.copytree if os.path.isdir(z) else shutil.copy2)(z, os.path.join(cel, nazwa))
    naprawione = sum(napraw_fbx(os.path.join(dp, f)) for dp, _, fs in os.walk(cel) for f in fs if f.endswith(".fbx"))
    por = porownaj(a.modul)
    por["pliki"] = sorted(os.listdir(cel))
    por["sciezki_w_fbx_naprawione"] = naprawione
    por["slady_dysku"] = slady_dysku(cel)
    with open(os.path.join(cel, "porownanie.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(por, f, ensure_ascii=False, indent=1)
    shutil.rmtree(robocze, ignore_errors=True)
    print(json.dumps(por, ensure_ascii=False))
    return 0 if not por["slady_dysku"] else 2


if __name__ == "__main__":
    sys.exit(main())
