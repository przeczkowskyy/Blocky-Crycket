"""Kotek-bramkarz do szkicu „Galaxy Yarn kontra Cardboard Titan”: bryły rudego kota gracza + strój z arkusza (zielona bluza, tekturowy pancerz
i nakolanniki na kremowej taśmie, ciemnobrązowe spodenki, ołówek za uchem, wielkie kremowe rękawice z miętą).

    python -B swiat/pojedynek_klebek/bramkarz_dane.py        # zapisuje zrodla/Atak/DaneBramkarza.luau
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

ZIELEN, CZIELEN, MIETA, BRAZ = "2C9466", "1D6B4A", "86E6BC", "4A3024"
KARTON, KARTON_J, KARTON_C, RANT, TASMA, KREM, KREM_C = "C48C55", "DBA76C", "9C683A", "5E3B20", "F0DDB4", "F8EEDA", "DCC9A6"
LINIA = "4A2412"
PRZEMALUJ = {"Koszulka": ZIELEN, "Koszulka rabek": CZIELEN, "Rekaw": ZIELEN, "Spodenki": BRAZ, "Nogawka": BRAZ}


def b(k, n, kosc, p, r, s, c, m="zwykly", f=0.0, **x):
    return dict(k=k, n=n, kosc=kosc, p=p, r=r, s=s, c=c, m=m, f=f, **x)


def fala(w, kosc, p, dl, gr=0.07, r=(0, 0, 0)):
    """rant tektury: ciemny pasek i jasne ząbki, na wierzchu ściany (przód ±Z)"""
    x, y, z = p
    zn = 1 if z >= 0 else -1
    w.append(b("blok", "Rant", kosc, p, r, (dl, gr, 0.02), RANT))
    n = max(3, round(dl / 0.13))
    c, d = math.cos(math.radians(r[2])), math.sin(math.radians(r[2]))
    for i in range(n):
        o = (i + 0.5) / n * dl - dl / 2
        w.append(b("blok", "Rant fala", kosc, (x + o * c, y + o * d, z + 0.008 * zn), (0, 0, r[2] + (45 if i % 2 else -45)), (gr * 0.95, 0.022, 0.012), KARTON_J))


def stroj():
    w = []
    t = "UpperTorso"
    for z in (1, -1):  # tekturowa kamizelka: przód i plecy, taśma na krzyż, rant z falą
        w.append(b("blok", "Kamizelka", t, (0, 1.40, 0.575 * z), (0, 0, 0), (1.14, 0.80, 0.10), KARTON, f=0.02))
        w.append(b("blok", "Kamizelka plat", t, (0.26 * z, 1.50, 0.632 * z), (0, 0, 3), (0.46, 0.44, 0.03), KARTON_J, f=0.008))
        w.append(b("blok", "Kamizelka plat", t, (-0.30 * z, 1.24, 0.632 * z), (0, 0, -4), (0.40, 0.36, 0.03), KARTON_C, f=0.008))
        w.append(b("blok", "Tasma", t, (0.02 * z, 1.40, 0.655 * z), (0, 0, 2), (0.17, 0.80, 0.02), TASMA))
        w.append(b("blok", "Tasma", t, (0, 1.36, 0.665 * z), (0, 0, -5), (0.98, 0.14, 0.02), TASMA))
        fala(w, t, (0, 1.03, 0.63 * z), 1.12)
        for x in (0.40, -0.40):
            w.append(b("blok", "Szelka", t, (x, 1.83, 0.30 * z), (24 * z, 0, 0), (0.24, 0.06, 0.62), KARTON_J, f=0.01))
    for s in (1, -1):
        k = "Left" if s > 0 else "Right"
        w.append(b("blok", "Kamizelka bok", t, (0.715 * s, 1.36, 0), (0, 0, 0), (0.05, 0.58, 0.86), KARTON_C, f=0.01))
        w.append(b("blok", "Tasma", t, (0.745 * s, 1.36, 0), (0, 0, 0), (0.02, 0.15, 0.90), TASMA))
        # naramiennik: dwie warstwy tektury opadające na ramię, taśma przez środek
        a = k + "UpperArm"
        w.append(b("blok", "Naramiennik", a, (0.98 * s, 1.70, 0), (0, 0, -24 * s), (0.66, 0.12, 0.92), KARTON_C, f=0.02))
        w.append(b("blok", "Naramiennik", a, (0.92 * s, 1.80, 0), (0, 0, -20 * s), (0.62, 0.14, 0.86), KARTON_J, f=0.03))
        w.append(b("blok", "Naramiennik klapa", a, (1.20 * s, 1.53, 0), (0, 0, -78 * s), (0.36, 0.08, 0.88), KARTON, f=0.02))
        w.append(b("blok", "Tasma", a, (0.93 * s, 1.875, 0), (0, 0, -20 * s), (0.64, 0.02, 0.18), TASMA))
        w.append(b("blok", "Tasma", a, (1.235 * s, 1.56, 0), (0, 0, -78 * s), (0.30, 0.03, 0.18), TASMA))
        for z in (1, -1):
            fala(w, a, (0.98 * s, 1.70, 0.465 * z), 0.62, r=(0, 0, -24 * s))
        # długi rękaw
        w.append(b("blok", "Rekaw dlugi", k + "LowerArm", (0.86 * s, 1.27, 0), (0, 0, 0), (0.50, 0.40, 0.50), ZIELEN, f=0.04))
        w.append(b("blok", "Rekaw latka", k + "LowerArm", (0.86 * s, 1.30, 0.255), (0, 0, 8), (0.30, 0.20, 0.02), CZIELEN))
        # rękawica: mankiet, dłoń, cztery palce i kciuk; miętowe poduszki
        h, x = k + "Hand", 0.86 * s
        w.append(b("blok", "Rekawica mankiet", h, (x, 1.05, 0), (0, 0, 0), (0.66, 0.18, 0.64), MIETA, f=0.05))
        w.append(b("blok", "Rekawica mankiet", h, (x, 0.965, 0), (0, 0, 0), (0.58, 0.05, 0.56), CZIELEN))
        w.append(b("blok", "Rekawica", h, (x, 0.75, 0), (0, 0, 0), (0.86, 0.46, 0.60), KREM, f=0.11))
        for q in range(4):
            fx = (q - 1.5) * 0.222
            w.append(b("blok", "Palec", h, (x + fx, 0.43 - 0.02 * (q in (0, 3)), 0), (0, 0, -7 * (q - 1.5)), (0.208, 0.35, 0.49), KREM, f=0.075))
            for z in (1, -1):
                w.append(b("blok", "Palec poduszka", h, (x + fx, 0.415, 0.25 * z), (0, 0, -7 * (q - 1.5)), (0.12, 0.18, 0.03), MIETA, f=0.012))
        w.append(b("blok", "Kciuk", h, (x - 0.47 * s, 0.75, 0.06), (0, 0, -34 * s), (0.22, 0.35, 0.40), KREM, f=0.075))
        for z in (1, -1):
            w.append(b("walec", "Rekawica poduszka", h, (x, 0.76, 0.302 * z), (90, 0, 0), (0.50, 0.05, 0.30), MIETA, seg=14))
            w.append(b("blok", "Rekawica szew", h, (x, 0.955, 0.30 * z), (0, 0, 0), (0.62, 0.035, 0.03), KREM_C))
        w.append(b("blok", "Lampas", "LowerTorso", (0.695 * s, 0.875, 0), (0, 0, 0), (0.03, 0.30, 0.09), "6B4836"))
        # nakolannik z tektury na taśmie, zielone getry
        g = k + "LowerLeg"
        w.append(b("blok", "Getry", g, (0.3 * s, 0.30, 0), (0, 0, 0), (0.46, 0.20, 0.46), ZIELEN, f=0.03))
        w.append(b("blok", "Getry rabek", g, (0.3 * s, 0.385, 0), (0, 0, 0), (0.475, 0.05, 0.475), MIETA, f=0.01))
        w.append(b("blok", "Nakolannik", g, (0.3 * s, 0.50, 0.25), (-6, 0, 0), (0.46, 0.32, 0.10), KARTON_J, f=0.02))
        w.append(b("blok", "Nakolannik bok", g, (0.3 * s, 0.50, 0.12), (0, 0, 0), (0.50, 0.24, 0.22), KARTON_C, f=0.02))
        w.append(b("blok", "Tasma", g, (0.3 * s, 0.51, 0.308), (-6, 0, 4 * s), (0.47, 0.10, 0.02), TASMA))
        w.append(b("blok", "Tasma", g, (0.3 * s, 0.49, 0), (0, 0, 0), (0.49, 0.10, 0.48), TASMA))
        w.append(b("blok", "Brew", "Head", (0.42 * s, 2.96, 0.79), (0, 0, 19 * s), (0.42, 0.10, 0.05), LINIA))

    # ołówek za uchem, po prawej stronie ekranu: grafit do przodu, gumka z tyłu
    def prz(d):
        return (0.965 + 0.05 * d, 3.02 + 0.16 * d, 0.30 + d)
    r = (81, 0, 0)
    w.append(b("walec", "Olowek", "Head", prz(0), r, (0.17, 1.00, 0.17), "FFC22E", seg=6))
    w.append(b("walec", "Olowek skuwka", "Head", prz(-0.55), r, (0.18, 0.12, 0.18), "C9CEDA", seg=10))
    w.append(b("walec", "Olowek gumka", "Head", prz(-0.66), r, (0.16, 0.14, 0.16), "F58CA0", seg=10))
    w.append(b("ostroslup", "Olowek drewno", "Head", prz(0.58), r, (0.13, 0.20, 0.13), "F3D3A2", gora=(0.05, 0.05)))
    w.append(b("ostroslup", "Olowek grafit", "Head", prz(0.70), r, (0.05, 0.08, 0.05), "2A2230", gora=(0.01, 0.01)))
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
    if k == "kula":
        n, m = 10, 6
        v = [(0, -sy / 2, 0)]
        for j in range(1, m):
            g = -math.pi / 2 + math.pi * j / m
            v += [(math.cos(2 * math.pi * i / n) * math.cos(g) * sx / 2, math.sin(g) * sy / 2, math.sin(2 * math.pi * i / n) * math.cos(g) * sz / 2) for i in range(n)]
        v.append((0, sy / 2, 0))
        s = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(len(v) - 1, 1 + (m - 2) * n + i, 1 + (m - 2) * n + (i + 1) % n) for i in range(n)]
        s += [(1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i) for j in range(m - 2) for i in range(n)]
        return v, s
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
    out = ["-- Wygenerowane przez swiat/pojedynek_klebek/bramkarz_dane.py z rudego kota gracza (koty_wg_rzutow, rasa człowiek).",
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
    cel = os.path.join(TU, "zrodla", "Atak", "DaneBramkarza.luau")
    open(cel, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print("siatek", len(siatki), "trójkątów", sum(len(t) for _, t in siatki.values()), "znaków", os.path.getsize(cel))


main()
