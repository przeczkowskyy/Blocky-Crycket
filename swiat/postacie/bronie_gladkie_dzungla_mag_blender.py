# -*- coding: utf-8 -*-
"""Blender (w tle) dla bronie_gladkie_dzungla_mag.py: skrypt bronie_gladkie_blender.py + jedna dodatkowa część
„plama” — płaski wielokąt (z widoku z przodu) naniesiony na kulę: trójkąty, rzut promieniowy na kulę (promień + wys),
ścianka boczna w głąb. Do detali na kuli (pęknięcie, włókna, cętki, oczka kokosa) z czystymi, ostrymi krawędziami.

    blender -b --factory-startup --python-exit-code 1 --python bronie_gladkie_dzungla_mag_blender.py -- --opis <opis.json>

Część: {"typ": "plama", "punkty": [[x, y], …] (układ danych, widok z przodu), "kula": [xk, yk, R, skala_y],
        "wys": 0.008, "glebokosc": 0.014, "podz": 0|1, "ton": "klucz"}
"""
import math
import os
import sys

import bmesh
from mathutils import Vector

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
import bronie_gladkie_blender as B  # noqa: E402


def _uszy(P):
    """Triangulacja wielokąta prostego (obcinanie uszu): lista trójkątów ((x, y), (x, y), (x, y))."""
    P = [tuple(p) for p in P]
    pole = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    if pole < 0:
        P = P[::-1]
    idx = list(range(len(P)))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def wewn(p, a, b, c):
        return cross(a, b, p) >= -1e-12 and cross(b, c, p) >= -1e-12 and cross(c, a, p) >= -1e-12
    wynik = []
    ochrona = 0
    while len(idx) > 3 and ochrona < 10000:
        ochrona += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = P[i0], P[i1], P[i2]
            if cross(a, b, c) <= 1e-12:
                continue
            if any(wewn(P[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            wynik.append((a, b, c))
            idx.pop(k)
            break
        else:
            break
    if len(idx) == 3:
        wynik.append(tuple(P[i] for i in idx))
    return wynik


def plama(cz, pal):
    xk, yk, R, sy = cz["kula"]
    wys = cz.get("wys", 0.008)
    gl = cz.get("glebokosc", 0.014)
    bm = bmesh.new()
    lt = bm.faces.layers.int.new("ton")
    tri = _uszy(cz["punkty"])
    wierzch = {}

    def wz(x, y):
        k = (round(x, 5), round(y, 5))
        if k not in wierzch:
            wierzch[k] = bm.verts.new((x, y, 0.0))
        return wierzch[k]
    for (a, b, c) in tri:
        if cz.get("podz", 0):
            m = lambda p, q: ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)  # noqa: E731
            ab, bc, ca = m(a, b), m(b, c), m(c, a)
            for T in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)):
                bm.faces.new([wz(*q) for q in T])
        else:
            bm.faces.new([wz(*q) for q in (a, b, c)])
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    granica = [(e.verts[0], e.verts[1]) for e in bm.edges if e.is_boundary]
    plaskie = {v: v.co.copy() for v in bm.verts}

    def rzut(co, extra):
        qx, qy = co.x - xk, (co.y - yk) / sy
        zz = math.sqrt(max(R * R - qx * qx - qy * qy, (0.12 * R) ** 2))
        q = Vector((qx, qy, zz)).normalized() * (R + extra)
        return Vector((xk + q.x, yk + q.y * sy, q.z))
    gora = list(bm.faces)
    for v in list(bm.verts):
        v.co = rzut(plaskie[v], wys)
    dol = {}
    for a, b in granica:
        for v in (a, b):
            if v not in dol:
                dol[v] = bm.verts.new(rzut(plaskie[v], wys - gl))
    sciany = [bm.faces.new((a, b, dol[b], dol[a])) for a, b in granica]
    bm.normal_update()
    srodek = Vector((0, 0, 0))
    for v in plaskie:
        srodek += v.co
    srodek /= max(1, len(plaskie))
    kula0 = Vector((xk, yk, 0.0))
    for f in gora:
        if f.normal.dot(f.calc_center_median() - kula0) < 0:
            f.normal_flip()
    for f in sciany:
        if f.normal.dot(f.calc_center_median() - srodek) < 0:
            f.normal_flip()
    nr = pal.nr(cz["ton"])
    for f in bm.faces:
        f[lt] = nr
    return bm


B.BUDOWA["plama"] = plama

if __name__ == "__main__":
    B.main()
