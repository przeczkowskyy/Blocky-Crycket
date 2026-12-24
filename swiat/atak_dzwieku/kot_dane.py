"""Kotek-piłkarz do szkicu Sonic Fracture: bryły rudego kota gracza (swiat/postacie/koty_wg_rzutow.py) + strój ze słuchawkami.

    python -B swiat/atak_dzwieku/kot_dane.py        # zapisuje zrodla/Atak/DaneKota.luau
Każda kość to najwyżej dwie siatki: zwykła i świecąca. Układ jak w Roblox (przód −Z), wierzchołki względem stawu kości.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(TU)))
from swiat.postacie import koty_wg_rzutow as KW  # noqa: E402
from swiat.postacie.biblioteka.postac import macierz_obrotu  # noqa: E402

BIEL, LILA, FIOL, CIEMNY = "F4EEFF", "B99BFF", "5A3CC8", "2C2160"
ROZ, CYJ = "FF8FE0", "7FEBFF"  # świecące
PRZEMALUJ = {"Koszulka": BIEL, "Koszulka rabek": LILA, "Rekaw": BIEL, "Spodenki": FIOL, "Nogawka": FIOL}


def b(k, n, kosc, p, r, s, c, m="zwykly", f=0.0, **x):
    return dict(k=k, n=n, kosc=kosc, p=p, r=r, s=s, c=c, m=m, f=f, **x)


def stroj():
    w = []
    # słuchawki: pałąk przed uszami, dwie muszle z gwiazdą
    N, z = 11, 0.30
    for i in range(N):
        a = math.pi * (i + 0.5) / N
        w.append(b("blok", "Palak", "Head", (0.93 * math.cos(a), 2.70 + 0.80 * math.sin(a), z), (0, 0, math.degrees(a)), (0.11, 0.30, 0.24), CIEMNY if i % 2 else "3B2C80", f=0.03))
        if 2 < i < N - 3:
            w.append(b("blok", "Palak swiatlo", "Head", (0.99 * math.cos(a), 2.70 + 0.86 * math.sin(a), z), (0, 0, math.degrees(a)), (0.03, 0.27, 0.07), CYJ, "swiecacy"))
    for s in (1, -1):
        w.append(b("walec", "Muszla", "Head", (0.97 * s, 2.64, z - 0.05), (0, 0, 90), (0.80, 0.24, 0.80), CIEMNY, seg=16))
        w.append(b("walec", "Muszla obrecz", "Head", (1.10 * s, 2.64, z - 0.05), (0, 0, 90), (0.70, 0.05, 0.70), ROZ, "swiecacy", seg=16))
        w.append(b("walec", "Muszla srodek", "Head", (1.125 * s, 2.64, z - 0.05), (0, 0, 90), (0.56, 0.05, 0.56), "3B2C80", seg=16))
        w.append(b("gwiazda", "Muszla gwiazda", "Head", (1.16 * s, 2.64, z - 0.05), (0, 90 * s, 0), (0.42, 0.42, 0.02), "FFF2FF", "swiecacy"))
    # koszulka: gwiazda, lamówki; spodenki z paskiem; opaski na łapach
    w.append(b("gwiazda", "Gwiazda", "UpperTorso", (0, 1.38, 0.552), (0, 0, 0), (0.52, 0.52, 0.02), CYJ, "swiecacy"))
    for s in (1, -1):
        w.append(b("blok", "Lamowka", "UpperTorso", (0.715 * s, 1.43, 0), (0, 0, 0), (0.03, 0.66, 0.16), ROZ, "swiecacy"))
        w.append(b("blok", "Pasek", "LowerTorso", (0.695 * s, 0.875, 0), (0, 0, 0), (0.03, 0.28, 0.14), CYJ, "swiecacy"))
        k = "Left" if s > 0 else "Right"
        w.append(b("blok", "Rekaw lamowka", k + "UpperArm", (0.86 * s, 1.535, 0), (0, 0, 0), (0.60, 0.05, 0.60), ROZ, "swiecacy"))
        w.append(b("blok", "Opaska", k + "LowerLeg", (0.30 * s, 0.33, 0), (0, 0, 0), (0.46, 0.10, 0.46), CYJ, "swiecacy"))
        # zdecydowane brwi
        w.append(b("blok", "Brew", "Head", (0.42 * s, 3.02, 0.79), (0, 0, 17 * s), (0.42, 0.085, 0.05), "7A3410"))
    return w


def bryla(c):
    """wierzchołki i ściany (wielokąty) w układzie bryły"""
    k, (sx, sy, sz) = c["k"], c["s"]
    if k == "blok":
        f = min(c.get("f", 0), 0.45 * min(sx, sy, sz))
        h = (sx / 2, sy / 2, sz / 2)
        if f < 0.004:
            v = [(x * h[0], y * h[1], z * h[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
            return v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        v, nr = [], {}
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1):
                    for o in range(3):  # w ścianie prostopadłej do osi o
                        w = [q * h[i] if i == o else q * (h[i] - f) for i, q in enumerate((x, y, z))]
                        nr[x, y, z, o] = len(v)
                        v.append(tuple(w))
        s = []
        for o in range(3):
            a, d = [i for i in range(3) if i != o]
            for q in (-1, 1):
                r = []
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    t = [0, 0, 0]
                    t[o], t[a], t[d] = q, i, j
                    r.append(nr[(*t, o)])
                s.append(tuple(r))
        for o in range(3):  # krawędzie wzdłuż osi o
            a, d = [i for i in range(3) if i != o]
            for i in (-1, 1):
                for j in (-1, 1):
                    t = [0, 0, 0]
                    t[a], t[d] = i, j
                    p, q = list(t), list(t)
                    p[o], q[o] = -1, 1
                    s.append((nr[(*p, a)], nr[(*q, a)], nr[(*q, d)], nr[(*p, d)]))
        s += [tuple(nr[x, y, z, o] for o in range(3)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        return v, s
    if k == "ostroslup":
        (tx, tz), (dx, dz) = c["gora"], c.get("pg", (0, 0))
        v = [(x * sx / 2, -sy / 2, z * sz / 2) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        v += [(dx + x * tx / 2, sy / 2, dz + z * tz / 2) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return v, [(0, 1, 2, 3), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]
    if k == "walec":
        n = c.get("seg", 12)
        v = [(math.cos(2 * math.pi * (i + 0.5) / n) * sx / 2, y * sy / 2, math.sin(2 * math.pi * (i + 0.5) / n) * sz / 2) for y in (-1, 1) for i in range(n)]
        return v, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    if k == "gwiazda":
        v = [(0, 0, sz / 2)]
        for i in range(10):
            r = 0.5 if i % 2 == 0 else 0.25
            v.append((math.sin(i * math.pi / 5) * r * sx, math.cos(i * math.pi / 5) * r * sy, sz / 2))
        return v, [(0, i + 1, (i + 1) % 10 + 1) for i in range(10)]
    raise ValueError(k)


def main():
    p = KW.zbuduj_kota("czlowiek")
    d = p.json()
    staw = {k["n"]: k["staw"] for k in d["kosci"]}
    siatki, kolory = {}, {}
    for c in d["czesci"] + stroj():
        kolor = PRZEMALUJ.get(c["n"], c["c"]) if c["m"] != "swiecacy" else c["c"]
        kol = kolory.setdefault(kolor, len(kolory) + 1)
        R = macierz_obrotu(*c["r"])
        v, sc = bryla(c)
        g = siatki.setdefault((c["kosc"], c["m"] == "swiecacy"), ([], []))
        baza = len(g[0])
        o = staw[c["kosc"]]
        for q in v:
            w = [c["p"][i] - o[i] + sum(R[i][j] * q[j] for j in range(3)) for i in range(3)]
            g[0].append((round(-w[0] * 1000), round(w[1] * 1000), round(-w[2] * 1000)))
        srodek = [sum(q[i] for q in g[0][baza:]) / len(v) for i in range(3)]
        for s in sc:
            P = [g[0][baza + i] for i in s]
            a, e = [P[1][i] - P[0][i] for i in range(3)], [P[2][i] - P[0][i] for i in range(3)]
            n = (a[1] * e[2] - a[2] * e[1], a[2] * e[0] - a[0] * e[2], a[0] * e[1] - a[1] * e[0])
            m = [sum(q[i] for q in P) / len(P) - srodek[i] for i in range(3)]
            if c["k"] == "gwiazda":  # płaska: na zewnątrz od środka kości
                m = [P[0][0] if abs(R[0][2]) > 0.5 else 0, 0, -1 if abs(R[0][2]) <= 0.5 else 0]
            if sum(n[i] * m[i] for i in range(3)) < 0:
                s = tuple(reversed(s))
            for i in range(1, len(s) - 1):
                g[1].append((baza + s[0] + 1, baza + s[i] + 1, baza + s[i + 1] + 1, kol))
    out = ["-- Wygenerowane przez swiat/atak_dzwieku/kot_dane.py z rudego kota gracza (koty_wg_rzutow, rasa człowiek).",
           "-- kosci: staw w spoczynku i rodzic; siatki: v = x,y,z w tysięcznych od stawu, t = trzy wierzchołki i numer barwy.", "return {", "\tkosci = {"]
    for k in d["kosci"]:
        if k["n"] in ("Root", "HumanoidRootNode", "HatPivot", "StaffPivot"):
            continue
        r = k["rodzic"] if k["rodzic"] != "HumanoidRootNode" else ""
        out.append('\t\t{ "%s", "%s", %g, %g, %g },' % (k["n"], r, -k["staw"][0], k["staw"][1], -k["staw"][2]))
    out += ["\t},", "\tbarwy = { %s }," % ", ".join('"%s"' % k for k in kolory), "\tsiatki = {"]
    for (kosc, sw), (v, t) in siatki.items():
        out.append('\t\t{ kosc = "%s", neon = %s, v = { %s }, t = { %s } },' % (kosc, "true" if sw else "false", ",".join("%d,%d,%d" % q for q in v), ",".join("%d,%d,%d,%d" % q for q in t)))
    out += ["\t},", "}"]
    cel = os.path.join(TU, "zrodla", "Atak", "DaneKota.luau")
    open(cel, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print("siatek", len(siatki), "trójkątów", sum(len(t) for _, t in siatki.values()), "znaków", os.path.getsize(cel))


main()
