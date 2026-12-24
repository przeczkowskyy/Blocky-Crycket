"""Napisy wstawek z nazwą ataku: kontury z fontu → trójkąty dla EditableMesh (zrodla/Atak/Napisy.luau).

python -B swiat/atak_pryzmatu/napis.py <ReggaeOne-Regular.ttf>      (potrzebne: fonttools, shapely>=2.1)
python -B swiat/atak_pryzmatu/napis.py <font> <folder Atak> <cztery znaki> <czytanie> <słowo 1> <słowo 2>    # inny szkic
Font Reggae One (fontworks-fonts/Reggae, licencja SIL OFL 1.1): github.com/google/fonts/tree/main/ofl/reggaeone
Każdy napis ma trzy warstwy: 1 lico, 2 jasna obwódka, 3 ciemna obwódka. Wysokość pisma = 1, środek napisu w zerze.
"""
import os
import sys

import shapely
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

TU = os.path.dirname(os.path.abspath(__file__))
CEL, ZNAKI, KANA, N1, N2 = sys.argv[2:7] if len(sys.argv) > 2 else (os.path.join(TU, "zrodla", "Atak"), "虹晶突破", "プリズム・オーバードライブ", "PRISM", "OVERDRIVE")
NAPISY = [("K%d" % (i + 1), z, 0.0, (0.030, 0.075), 0) for i, z in enumerate(ZNAKI)] + [  # nazwa, tekst, pochylenie, obwódki, odstęp liter
    ("KANA", KANA, 0.0, (0.055, 0.13), 0.02),
    ("NAZWA1", N1, 0.16, (0.050, 0.12), 0.05), ("NAZWA2", N2, 0.16, (0.050, 0.12), 0.05),
]


class Pioro(BasePen):
    def __init__(self, zestaw):
        super().__init__(zestaw)
        self.k = []

    def _moveTo(self, p):
        self.k.append([p])

    def _lineTo(self, p):
        self.k[-1].append(p)

    def _curveToOne(self, a, b, c):
        p = self.k[-1][-1]
        for i in range(1, 9):
            t = i / 8
            q = 1 - t
            self.k[-1].append(tuple(q**3 * p[j] + 3 * q * q * t * a[j] + 3 * q * t * t * b[j] + t**3 * c[j] for j in (0, 1)))

    def _closePath(self):
        pass


def znak(font, zestaw, mapa, z):
    p = Pioro(zestaw)
    nazwa = mapa[ord(z)]
    zestaw[nazwa].draw(p)
    ksztalt = Polygon()
    pola = [Polygon(k).buffer(0) for k in p.k if len(k) > 2]
    for q in sorted(pola, key=lambda x: -x.area):  # dziura leży w większym konturze
        ksztalt = ksztalt.symmetric_difference(q) if ksztalt.contains(q.representative_point()) else ksztalt.union(q)
    return ksztalt, zestaw[nazwa].width


def trojkaty(g):
    w, nr, t = [], {}, []
    for c in shapely.constrained_delaunay_triangles(g).geoms:
        r = []
        for x, y in list(shapely.geometry.polygon.orient(c).exterior.coords)[:3]:
            k = (round(x * 1000), round(y * 1000))
            if k not in nr:
                nr[k] = len(w) + 1
                w.append(k)
            r.append(nr[k])
        if len(set(r)) == 3:
            t.append(r)
    return w, t


def main():
    font = TTFont(sys.argv[1])
    zestaw, mapa, em = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
    out = ["-- Wygenerowane przez swiat/atak_pryzmatu/napis.py. Kontury: font Reggae One (The Reggae Project Authors, SIL OFL 1.1).",
           "-- Napis = { szer, warstwy }, warstwa = { x, y, … (w tysięcznych) } i { numery wierzchołków trójkątów }.", "return {"]
    for nazwa, tekst, skos, obw, odst in NAPISY:
        x, cz = 0.0, []
        for z in tekst:
            g, sz = znak(font, zestaw, mapa, z)
            cz.append(affinity.translate(g, x))
            x += sz + odst * em
        g = affinity.affine_transform(unary_union(cz), [1 / em, skos / em, 0, 1 / em, 0, 0])
        a, b, c, d = g.bounds
        g = affinity.translate(g, -(a + c) / 2, -(b + d) / 2).simplify(0.004)
        out.append("\t%s = { szer = %.3f, wys = %.3f, warstwy = {" % (nazwa, c - a, d - b))
        n = 0
        for w in (g, g.buffer(obw[0], quad_segs=2).simplify(0.004), g.buffer(obw[1], quad_segs=2, join_style="mitre", mitre_limit=1.6).simplify(0.006)):
            v, t = trojkaty(w)
            n += len(t)
            out.append("\t\t{ { %s }, { %s } }," % (",".join("%d,%d" % k for k in v), ",".join("%d,%d,%d" % tuple(k) for k in t)))
        out.append("\t} },")
        print(nazwa, tekst, "trójkątów", n, "%.2f x %.2f" % (c - a, d - b))
    out.append("}")
    p = os.path.join(CEL, "Napisy.luau")
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print("znaków w pliku:", os.path.getsize(p))


main()
