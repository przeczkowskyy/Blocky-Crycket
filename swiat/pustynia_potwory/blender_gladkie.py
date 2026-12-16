# -*- coding: utf-8 -*-
"""Blender: miękkie kształty z `ksztalty.py` i gładkie cieniowanie, dołożone do biblioteki potworów bez jej zmiany.

Import tego modułu podmienia w `blender_postac` funkcje `bryla` i `siatka`: modele z polem `gladki` dostają wygładzone
ściany (ostre zostają krawędzie > 40°), stare potwory wychodzą jak dotąd. Uruchomiony wprost działa jak
`blender_postac.py` (te same argumenty), więc klipy, GLB i FBX po akceptacji idą zwykłą drogą.
"""
import math
import os
import sys

import bmesh
from mathutils import Vector

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(TU), "postacie", "biblioteka"))
import blender_postac as bp  # noqa: E402

_bryla, _siatka, _zbuduj = bp.bryla, bp.siatka, bp.zbuduj_postac
GLADKI = [False]
LICZNIK = {}                                                   # trójkąty wg nazwy bryły (kontrola budżetu)
NOWE = ("miekki", "toczony", "rura", "loft")


def _cr(p, i, t, zamk):
    n = len(p)
    g = (lambda k: p[k % n]) if zamk else (lambda k: p[max(0, min(n - 1, k))])
    a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    return 0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)


def _rura(bm, c):
    pk, pr, n, zamk = [Vector(p) for p in c["pkt"]], list(c["pr"]), c["seg"], c.get("zamk")
    P, Q = [], []
    odc = len(pk) if zamk else len(pk) - 1
    for i in range(odc):
        for k in range(c["gest"]):
            t = k / float(c["gest"])
            P.append(_cr(pk, i, t, zamk))
            Q.append(max(0.02, _cr(pr, i, t, zamk)))
    if not zamk:
        P.append(pk[-1])
        Q.append(pr[-1])
        # zaokrąglone końce
        for kon in (0, -1):
            d = (P[0] - P[1]).normalized() if kon == 0 else (P[-1] - P[-2]).normalized()
            p, r = P[kon], Q[kon]
            dod = [(p + d * r * math.sin(a), r * math.cos(a)) for a in (math.radians(38), math.radians(72))]
            for q, s in dod:
                if kon == 0:
                    P.insert(0, q)
                    Q.insert(0, s)
                else:
                    P.append(q)
                    Q.append(s)
    m = len(P)
    tg = [((P[(i + 1) % m] - P[i - 1]) if zamk else (P[min(m - 1, i + 1)] - P[max(0, i - 1)])).normalized() for i in range(m)]
    u = tg[0].orthogonal().normalized()
    pier = []
    for i in range(m):
        u = (u - tg[i] * u.dot(tg[i])).normalized()
        w = tg[i].cross(u)
        pier.append([bm.verts.new(P[i] + (u * math.cos(2 * math.pi * j / n) + w * math.sin(2 * math.pi * j / n)) * Q[i])
                     for j in range(n)])
    for i in range(m if zamk else m - 1):
        a, b, prz = pier[i], pier[(i + 1) % m], 0
        if zamk and i == m - 1:                                  # dopasuj skręt ostatniego pierścienia
            prz = min(range(n), key=lambda s: (a[0].co - b[s].co).length)
        for j in range(n):
            bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1 + prz) % n], b[(j + prz) % n]))
    if not zamk:
        bm.faces.new(pier[0][::-1])
        bm.faces.new(pier[-1])


def _toczony(bm, c):
    n, sz = c["seg"], (c.get("pg") or [1, 1])[1]
    ile, gl = c.get("zebra") or (0, 0.0)
    pier = []
    for r, y in c["pkt"]:
        if r < 1e-4:
            pier.append([bm.verts.new((0, y, 0))])
            continue
        w = []
        for j in range(n):
            a = 2 * math.pi * (j + 0.5) / n
            q = r * (1.0 - gl * (0.5 - 0.5 * math.cos(ile * (a - math.pi / n))) if ile else 1.0)
            w.append(bm.verts.new((q * math.cos(a), y, sz * q * math.sin(a))))
        pier.append(w)
    for a, b in zip(pier, pier[1:]):
        for j in range(n):
            k = (j + 1) % n
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[k]))
            elif len(b) == 1:
                bm.faces.new((a[j], b[0], a[k]))
            else:
                bm.faces.new((a[j], b[j], b[k], a[k]))
    for w in (pier[0], pier[-1]):
        if len(w) > 1:
            bm.faces.new(w)


def _miekki(bm, c):
    n, kw = c["seg"], c["kw"]
    h = [v / 2.0 for v in c["s"]]
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=n - 1, use_grid_fill=True)
    for v in bm.verts:
        q = Vector([math.tan(max(-1, min(1, x)) * math.pi / 4) for x in v.co])      # równiej rozłożone punkty kuli
        d = q.normalized()
        p = q * kw + d * (1 - kw)
        v.co = Vector((p[i] * h[i] for i in range(3)))


def _loft(bm, c):
    """Bryła z kolejnych przekrojów (każdy po `seg` punktów), z zamkniętymi końcami — ciosane płyty i wstęgi."""
    n = c["seg"]
    w = [bm.verts.new(p) for p in c["pkt"]]
    pier = [w[i:i + n] for i in range(0, len(w), n)]
    for a, b in zip(pier, pier[1:]):
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new((a[j], a[k], b[k], b[j]))
    bm.faces.new(pier[0][::-1])
    bm.faces.new(pier[-1])


def bryla(c):
    bm = _ksztalt(c)
    LICZNIK[c["n"]] = LICZNIK.get(c["n"], 0) + sum(len(f.verts) - 2 for f in bm.faces)
    return bm


def _ksztalt(c):
    if c["k"] not in NOWE:
        return _bryla(c)
    bm = bmesh.new()
    {"rura": _rura, "toczony": _toczony, "miekki": _miekki, "loft": _loft}[c["k"]](bm, c)
    duze = [f for f in bm.faces if len(f.verts) > 4]
    if duze:
        bmesh.ops.triangulate(bm, faces=duze)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def siatka(*a):
    ob = _siatka(*a)
    if GLADKI[0]:
        me = ob.data
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(50))
        me.update()
    return ob


def zbuduj_postac(d, wyj):
    GLADKI[0] = bool(d.get("gladki"))
    try:
        return _zbuduj(d, wyj)
    finally:
        GLADKI[0] = False


bp.bryla, bp.siatka, bp.zbuduj_postac = bryla, siatka, zbuduj_postac

if __name__ == "__main__":
    bp.main()
