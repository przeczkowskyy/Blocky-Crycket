# -*- coding: utf-8 -*-
"""Przedmioty z pliku Scenka<Nazwa> obok arkusza: sprawdza kształty i barwy, zanim efekt trafi na scenę (ok. 10 s).

    python -B swiat/test_walki2/testy/podglad_przedmiotow.py ScenkaTroll --arkusz las_trunk_slam --wyj <plik.jpg>
    ... --tylko pien,gniazdo      wybrane przedmioty
    ... --obrot -20,15            kąt widza: w bok, z góry (stopnie)

Przedmiot = lista brył zapisana przez K.przedmiot("nazwa", …) (ScenkiWalki.luau, „KLOCKI DO ARKUSZY”). Każdy jest powiększony
do swojej kratki, więc nie widać tu proporcji między nimi — te pokazuje podglad_umiejetnosci.py. Neon ma barwę z ekranu gry.
"""
import argparse
import math
import os
import re
import shutil
import sys
import tempfile
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import podglad_umiejetnosci as P  # noqa: E402
import walka_bez_studia as W  # noqa: E402

KSZTALTY = {"blok": "Block", "kula": "Ball", "elipsa": "Ball", "walec": "Cylinder", "klin": "Wedge", "rog": "CornerWedge"}
ARKUSZE = os.path.join(P.REPO, "assets", "refs", "vfx_umiejetnosci")
KRATKA, PIX, KOLUMN = (6.0, 5.0), (480, 400), 4


def przedmioty(plik):
    """{nazwa: [[kształt, wymiar, „RRGGBB”, przezroczystość, neon, CFrame], …]} w kolejności z pliku."""
    s = W.Swiat()
    try:
        I = s.I
        for n in ("Efekty3D", "ScenkiWalki"):
            I.laduj(n, W.bez_rzutowan(W.czytaj(os.path.join(W.ZRODLA, n + ".luau"))))
        t = W.SC.zrodlo(plik)
        I.laduj(plik, W.bez_rzutowan(t))
        E, S = I.wymagaj("Efekty3D"), I.wymagaj("ScenkiWalki")
        I.wywolaj(S.get("zarejestruj"), [E])
        I.wywolaj(I.wymagaj(plik).get("zarejestruj"), [E, S])
        w = {}
        for nazwa, l in S.get("PRZEDMIOTY").d.items():
            b = []
            for i in range(1, int(l.dlugosc()) + 1):
                q = l.get(i)
                cf = W.CF(q.get("poz")) * (q.get("rot") or W.CF())
                b.append([KSZTALTY[q.get("ks")], list(q.get("wym").t()), q.get("kolor").hex(), q.get("prz") or 0.0, int(getattr(q.get("mat"), "n", "") == "Neon"), cf])
            w[nazwa] = b
        kol = {n: m.start() for n in w for m in [re.search(r'przedmiot\(\s*"%s"' % re.escape(n), t)] if m}
        return dict(sorted(w.items(), key=lambda x: kol.get(x[0], 1e9)))
    finally:
        s.zamknij()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenka")
    ap.add_argument("--arkusz", action="append", default=[])
    ap.add_argument("--wyj")
    ap.add_argument("--tylko")
    ap.add_argument("--obrot", default="-20,15")
    a = ap.parse_args()
    t0 = time.time()
    prz = przedmioty(a.scenka)
    if a.tylko:
        prz = {n: prz[n] for n in a.tylko.split(",")}
    if not prz:
        raise SystemExit("%s nie ma przedmiotów (K.przedmiot)" % a.scenka)
    bok, gora = (float(x) for x in a.obrot.split(","))
    widok = W.naCF(W.sl.katy(math.radians(gora), 0, 0)) * W.naCF(W.sl.katy(0, math.radians(bok), 0))
    kol = min(KOLUMN, len(prz))
    wier = math.ceil(len(prz) / kol)
    bryly = []
    for nr, (nazwa, lista) in enumerate(prz.items()):
        rogi = []
        for _ks, wym, _k, _p, _n, cf in lista:
            c = widok * cf
            rogi += [c.na(W.V3(*(z * d / 2 for z, d in zip(zn, wym)))) for zn in [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]]
        x0, x1, y0, y1 = min(v.x for v in rogi), max(v.x for v in rogi), min(v.y for v in rogi), max(v.y for v in rogi)
        sk = min(KRATKA[0] * 0.86 / max(0.1, x1 - x0), KRATKA[1] * 0.8 / max(0.1, y1 - y0))
        sr = W.V3((nr % kol - (kol - 1) / 2) * KRATKA[0] - (x0 + x1) / 2 * sk, ((wier - 1) / 2 - nr // kol) * KRATKA[1] - (y0 + y1) / 2 * sk + 0.12, 0)
        for ks, wym, k, p, n, cf in lista:
            c = widok * cf
            bryly.append([ks, [v * sk for v in wym], k, p, n, W.CF(W.V3(*(v * sk + o for v, o in zip(c.p.t(), sr.t()))), c.m).lista()])
        print("%-22s %3d brył, %.1f × %.1f studa" % (nazwa, len(lista), x1 - x0, y1 - y0))
    odl = wier * KRATKA[1] / 2 / math.tan(math.radians(6))
    rozm = [kol * PIX[0], wier * PIX[1]]
    klatka = {"plik": "0000.jpg", "rozm": rozm, "granice": None, "kosci": {}, "bryly": bryly, "kamera": [W.CF(W.V3(0, 0, odl)).lista(), 12.0]}
    tmp = tempfile.mkdtemp(prefix="bc_przedmioty_")
    try:
        P.uruchom_blender({"wyj": tmp, "probki": 8, "arena": None, "tlo": "D9D9D9", "slonce_od": [-0.55, 0.75, 0.6], "srodek": [0, 0, 0], "modele": {}, "klatki": [klatka]})
        from PIL import Image, ImageDraw
        ob = P.jak_w_grze(Image.open(os.path.join(tmp, "0000.jpg")).convert("RGB"), P.barwy_neonu(klatka), 1.0)
        d = ImageDraw.Draw(ob)
        for nr, (nazwa, lista) in enumerate(prz.items()):
            d.text((nr % kol * PIX[0] + 8, nr // kol * PIX[1] + PIX[1] - 26), "%s (%d)" % (nazwa, len(lista)), font=P.czcionka(17), fill=(60, 50, 80))
        szer = max(1200, rozm[0])
        gorne = [Image.open(os.path.join(ARKUSZE, x + ".jpg")).convert("RGB") for x in a.arkusz]
        gorne = [x.resize((szer, round(x.size[1] * szer / x.size[0])), Image.LANCZOS) for x in gorne]
        A = Image.new("RGB", (szer, sum(x.size[1] for x in gorne) + ob.size[1]), (217, 217, 217))
        y = 0
        for x in [*gorne, ob]:
            A.paste(x, (0, y))
            y += x.size[1]
        wyj = a.wyj or os.path.join(tempfile.gettempdir(), "przedmioty_%s.jpg" % a.scenka)
        A.save(wyj, quality=88)
        print(wyj, A.size, "| %.0f s" % (time.time() - t0))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
