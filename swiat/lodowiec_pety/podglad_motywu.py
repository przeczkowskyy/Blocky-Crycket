# -*- coding: utf-8 -*-
"""Popis rzadkiego peta Lodowca z efektem, bez Studia: prawdziwy kod motywu → bryły → Blender z klipem peta.

    python -B swiat/lodowiec_pety/podglad_motywu.py arkusz [id]     # 10 chwil popisu → <TMP>/motyw_<id>.jpg
    python -B swiat/lodowiec_pety/podglad_motywu.py film [id]       # podglad/popis_<id>.mp4

Nie widać cząsteczek, słupa światła i wstęg za orbitami (robi je silnik Roblox); fale na ziemi to krążki zamiast pierścieni.
"""
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(TU)))
from swiat.lodowiec_pety import swiat_peta as sp, zloz  # noqa: E402
from swiat.lodowiec_potwory import podglad_klipu as pk, render as rr  # noqa: E402

CHWILE = (-34, -20, -8, -2, 1, 5, 10, 18, 32, 46)              # klatki względem uderzenia


def ujecie(pid, tryb):
    s = sp.SwiatPeta(pid)
    dl = int(next(k["dlugosc"] for k in s.d["klipy"] if k["n"] == "popis"))
    ud = zloz.wpis()["efekty"][pid]["uderzenie"] * dl
    br, t = [], 1.0
    for f in range(dl + 1):
        t += 1 / 30.0
        s.klatka(t, "popis", float(f), ud)
        br.append(s.bryly()[0])
    s.zamknij()
    ind = [round(ud) + c for c in CHWILE] if tryb == "arkusz" else list(range(dl + 1))
    H = sp.WYSOKOSC[pid]
    return {"klip": "popis", "klatki": ind, "bryly": [br[i] for i in ind], "plik": "m_%s_%%03d.jpg" % pid, "rozm": [380, 340] if tryb == "arkusz" else [640, 540],
            "kier": [0.35, 0.3, 1.0], "kadr": [[-1, 0, -1], [1, H, 1]], "oko": [[1.5 * H, 1.75 * H, 4.6 * H], [0, 0.72 * H, 0]]}


def main():
    from PIL import Image, ImageDraw
    sys.stdout.reconfigure(encoding="utf-8")
    tryb = sys.argv[1] if len(sys.argv) > 1 else "arkusz"
    ids = sys.argv[2:] or list(zloz.wpis()["efekty"])
    uj = {i: ujecie(i, tryb) for i in ids}
    pk.uruchom({"modele": [{"d": sp.model(i), "ujecia": [uj[i]]} for i in ids]})
    for i in ids:
        pliki = [os.path.join(rr.TMP, uj[i]["plik"] % n) for n in range(len(uj[i]["klatki"]))]
        if tryb == "arkusz":
            W, H = uj[i]["rozm"]
            S = Image.new("RGB", (W * 5, H * 2), (255, 246, 226))
            dr = ImageDraw.Draw(S)
            for n, p in enumerate(pliki):
                S.paste(Image.open(p), (W * (n % 5), H * (n // 5)))
                dr.text((W * (n % 5) + 6, H * (n // 5) + 4), "%+.2f s" % (CHWILE[n] / 30.0), fill=(255, 255, 255), font=pk.czcionka(16), stroke_width=2, stroke_fill=(30, 26, 60))
            wy = os.path.join(rr.TMP, "motyw_%s.jpg" % i)
            S.save(wy, quality=88)
            print(wy)
        else:
            os.makedirs(os.path.join(TU, "podglad"), exist_ok=True)
            nazwa = next(p["nazwa"] + " — " + p["skill"]["nazwa"] for p in zloz.wpis()["pety"] if p["id"] == i)
            pk.zloz_film(pliki, [nazwa] * len(pliki), os.path.join(TU, "podglad", "popis_%s.mp4" % i), crf=26)


if __name__ == "__main__":
    main()
