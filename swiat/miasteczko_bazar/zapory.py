#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Widoczne zapory przy niewidzialnych ścianach (zlecenie Pawła 9.12.2026, wymaganie 2: „mapa zamknięta” — wszędzie,
gdzie gracz nie ma przejścia, widoczna zapora i niewidzialna ściana).

Wzdłuż każdej niewidzialnej ściany z grupy Niewidzialne, od strony pola gry, generator szuka odcinków, na których nie stoi
nic z kolizją (domy, mury, płoty zagrody, stragany), i stawia tam żywopłot na kamiennym cokole w palecie jasnej sali:
cokół szary kamień z fugami, krzew z bulwiastym wierzchem, brązowy kontur pod cokołem. Odcinki krótsze niż MIN_DL
(szpary między słupkami płotu) zostają — tam zaporą jest istniejący płot. Przerwy w ścianach (korytarz do Lasu) zostają,
bo zapory biegną tylko wzdłuż ścian. Niczego istniejącego nie przesuwa; bez losowania (deterministyczne).
"""

GLEB = 1.6        # grubość krzewu (st)
KROK = 1.0        # krok szukania wolnych odcinków (st)
MIN_DL = 6.0      # najkrótszy odcinek z zaporą
LUZ = 0.2         # odstęp od niewidzialnej ściany i od innych części
Y0, Y1 = 0.8, 4.0  # wysokość ciała gracza (sprawdzanie kolizji)

KAMIEN, KAMIEN_FUGA, TUSZ = "C2BCB4", "9B968F", "6B4220"
LISC = ("4FB046", "6FCB4E", "8ADB5A")


def _aabb(c):
    """Prostokąt (x0, x1, z0, z1, y0, y1) części w świecie — obrót tylko wokół pionu traktowany dokładnie, reszta zgrubnie."""
    import math
    sx, sy, sz = c[8] / 2.0, c[9] / 2.0, c[10] / 2.0
    ry = math.radians(c[6])
    ex = abs(math.cos(ry)) * sx + abs(math.sin(ry)) * sz
    ez = abs(math.sin(ry)) * sx + abs(math.cos(ry)) * sz
    if abs(c[5]) > 1 or abs(c[7]) > 1:
        r = max(sx, sy, sz)
        ex = ez = r
        sy = r
    return (c[2] - ex, c[2] + ex, c[4] - ez, c[4] + ez, c[3] - sy, c[3] + sy)


def buduj(s, X0, Z0, Y=0.3):
    G = s.grupy
    sciany, przeszkody = [], []
    for c in s.czesci:
        g = G[c[1]]
        if g.endswith("/Niewidzialne"):
            sciany.append(c)
            continue
        if (len(c) > 15 and c[15] & 1) or c[13] >= 0.98 or "/Tlo" in g or "/Chmury" in g:
            continue
        b = _aabb(c)
        if b[5] < Y0 or b[4] > Y1:
            continue
        przeszkody.append(b)
    if not sciany:
        return {}
    xs = [c[2] for c in sciany]
    zs = [c[4] for c in sciany]
    sx, sz = (min(xs) + max(xs)) / 2.0, (min(zs) + max(zs)) / 2.0      # środek pola gry
    inne = [(_aabb(c), id(c)) for c in sciany]

    def wolne(x0, x1, z0, z1, sc):
        for b in przeszkody:
            if b[0] < x1 + LUZ and b[1] > x0 - LUZ and b[2] < z1 + LUZ and b[3] > z0 - LUZ:
                return False
        for b, i in inne:
            if i != id(sc) and b[0] < x1 and b[1] > x0 and b[2] < z1 and b[3] > z0:
                return False
        return True

    n0 = len(s.czesci)
    odcinki = 0
    with s.grupa("Zapory"):
        for sc in sciany:
            wzdluz_x = sc[8] >= sc[10]
            if wzdluz_x:
                znak = 1.0 if sz > sc[4] else -1.0
                lico = sc[4] + znak * sc[10] / 2.0                  # wewnętrzne lico ściany
                a, b = sc[2] - sc[8] / 2.0, sc[2] + sc[8] / 2.0
            else:
                znak = 1.0 if sx > sc[2] else -1.0
                lico = sc[2] + znak * sc[8] / 2.0
                a, b = sc[4] - sc[10] / 2.0, sc[4] + sc[10] / 2.0
            p0, p1 = sorted((lico + znak * LUZ, lico + znak * (LUZ + GLEB + 0.3)))
            biegi, start = [], None
            t = a
            while t < b - 1e-6:
                t1 = min(t + KROK, b)
                ok = wolne(t, t1, p0, p1, sc) if wzdluz_x else wolne(p0, p1, t, t1, sc)
                if ok and start is None:
                    start = t
                if not ok and start is not None:
                    biegi.append((start, t)); start = None
                t = t1
            if start is not None:
                biegi.append((start, b))
            for u0, u1 in biegi:
                if u1 - u0 < MIN_DL:
                    continue
                odcinki += 1
                srodek = lico + znak * (LUZ + (GLEB + 0.3) / 2.0)
                _zywoplot(s, u0, u1, srodek, wzdluz_x, X0, Z0, Y, znak)
    return {"Zapory": len(s.czesci) - n0, "Zapory odcinki": odcinki}


def _zywoplot(s, u0, u1, p, wzdluz_x, X0, Z0, Y, znak):
    """Żywopłot na cokole od u0 do u1 (wzdłuż ściany), środek grubości w p (świat)."""
    L = u1 - u0
    m = (u0 + u1) / 2.0

    def poz(u, y, q=0.0):          # u wzdłuż, q w poprzek (w stronę pola gry dodatnie)
        if wzdluz_x:
            return (u - X0, y, p + znak * q - Z0)
        return (p + znak * q - X0, y, u - Z0)

    def wym(dl, h, gl):
        return (dl, h, gl) if wzdluz_x else (gl, h, dl)

    with s.cechy(kolizja=True):
        s.blok("Żywopłot cokół", poz(m, Y + 0.6), wym(L, 1.2, GLEB + 0.3), KAMIEN)
        s.blok("Żywopłot krzew", poz(m, Y + 1.2 + 1.1), wym(L - 0.2, 2.2, GLEB), LISC[0])
    with s.cechy(kolizja=False):
        s.blok("Żywopłot kontur", poz(m, Y + 0.55), wym(L + 0.24, 1.22, GLEB + 0.54), TUSZ)
        s.blok("Żywopłot cokół rant", poz(m, Y + 1.25), wym(L + 0.1, 0.12, GLEB + 0.42), KAMIEN_FUGA)
        n = max(2, int(round(L / 1.7)))
        for i in range(n):
            u = u0 + (i + 0.5) * L / n
            d = 1.9 if i % 2 == 0 else 1.6
            s.kula("Żywopłot kępa", poz(u, Y + 3.25 + (0.12 if i % 2 else 0.0), 0.15 * (1 if i % 2 else -1)), d,
                   LISC[1] if i % 3 else LISC[2])
        k = 0
        u = u0 + 1.5
        while u < u1 - 1.0:
            # fuga cokołu tylko od strony pola gry (co 3 st, na zmianę wyżej i niżej — kamienie w cegiełkę)
            s.blok("Żywopłot cokół fuga", poz(u, Y + (0.35 if k % 2 else 0.85), (GLEB + 0.3) / 2.0 + 0.01),
                   wym(0.1, 0.5, 0.06), KAMIEN_FUGA)
            u += 3.0
            k += 1
