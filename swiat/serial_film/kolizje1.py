# -*- coding: utf-8 -*-
"""Wykrywacz przenikania brył w ujęciu, bez renderu: części postaci kontra dekoracje, rekwizyty i inne postacie.

    blender -b --factory-startup -t 2 --python swiat/serial_film/kolizje1.py -- <ujęcie> [--co 8] [--prog 0.06]
Wierzchołek postaci jest „w środku”, gdy najbliższa ściana obcej bryły patrzy od niego, a do ściany jest ponad --prog (metry świata).
Wypisuje pary z największą głębokością i klatki. Styk stóp z brukiem i łapa na skrzyni mieszczą się pod progiem.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
CO = int(A[A.index("--co") + 1]) if "--co" in A else 8
PROG = float(A[A.index("--prog") + 1]) if "--prog" in A else 0.06
sys.argv = sys.argv[:sys.argv.index("--")] + ["--", A[0], "x", "--gest", "0.01"]
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import importlib  # noqa: E402

o = importlib.import_module("odcinek" + os.environ.get("ODC", "1"))

nr = int(A[0])
if hasattr(o, "zakres"):
    nazwa, od, N = o.zakres(nr)[:3]
else:                                                                     # odcinek 1
    _, od, do, nazwa = o.UJECIA[(13 if nr == 17 else nr) - 1]
    N = int(round(do * o.KL)) - int(round(od * o.KL))
    c13 = int(round(o.CIECIE13 * o.KL))
    N = N - c13 if nr == 17 else (c13 if nr == 13 else N)
AKTORZY = ("crycket", "babcia", "tata", "lapa", "slime", "bron", "mlotek", "talerzN", "latarnia", "straznik", "drutM")
POMIN = ("deszcz", "mgla", "rozbryzg", "pyl", "dym", "plomien", "bruk", "kaluz", "ziemia", "tlo", "krop", "podloz", "trawa", "paproc", "liana", "lisc", "wior", "szmata", "skarpeta")
o.R.nowa_scena()
getattr(o, "u%d" % nr)(N, od)


def korzen(x):
    while x.parent:
        x = x.parent
    return x


grupy, obce = {}, []
for x in bpy.data.objects:
    if x.type != "MESH" or not len(x.data.polygons) or x.hide_render and not x.animation_data:
        continue
    k = korzen(x).name.split(".")[0]
    if k in AKTORZY:
        grupy.setdefault(k, []).append(x)
    elif not any(p in x.name.lower() for p in POMIN) and len(x.data.polygons) < 60000:
        obce.append(x)


def drzewo(x):
    if x.data.name not in drzewo.pam:
        me = x.data
        drzewo.pam[me.name] = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    return drzewo.pam[x.data.name]


drzewo.pam = {}
probki = {}


def punkty(x):
    if x.data.name not in probki:
        c = np.empty(len(x.data.vertices) * 3, np.float32)
        x.data.vertices.foreach_get("co", c)
        c = c.reshape(-1, 3)
        probki[x.data.name] = c[:: max(1, len(c) // 160)]
    m = np.array(x.matrix_world)
    return probki[x.data.name] @ m[:3, :3].T + m[:3, 3]


def pudlo(x):
    m = np.array(x.matrix_world)
    b = np.array([tuple(q) for q in x.bound_box]) @ m[:3, :3].T + m[:3, 3]
    return b.min(axis=0), b.max(axis=0)


wyn = {}
for kl in list(range(1, N + 1, CO)) + [N]:
    bpy.context.scene.frame_set(kl)
    po = {x.name: pudlo(x) for x in obce if not x.hide_render}
    for g, lista in grupy.items():
        cele = [(x, po[x.name]) for x in obce if x.name in po] + [(x, pudlo(x)) for h, l2 in grupy.items() if h != g for x in l2 if not x.hide_render]
        for y in lista:
            if y.hide_render:
                continue
            p = punkty(y)
            a, b = p.min(axis=0), p.max(axis=0)
            for x, (c, d) in cele:
                if (a > d).any() or (b < c).any():
                    continue
                if x.name.startswith("bron_petla"):                                # cienka włóczka z odwróconymi ścianami: fałszywe trafienia
                    continue
                w = p[((p > c) & (p < d)).all(axis=1)]
                if not len(w):
                    continue
                inv, mw = x.matrix_world.inverted(), x.matrix_world
                gl = 0.0
                for q in w:
                    l = inv @ Vector(q)
                    r = drzewo(x).find_nearest(l)
                    if r[0] is not None and (l - r[0]).dot(r[1]) < 0:
                        gl = max(gl, (Vector(q) - mw @ r[0]).length)
                if gl > PROG:
                    e = wyn.setdefault((y.name.split(".")[0], x.name.split(".")[0]), [0, 0, []])
                    e[0] = max(e[0], gl)
                    e[2].append(kl)
print("ujęcie %d „%s”: %d części postaci, %d obcych brył, próg %.2f" % (nr, nazwa, sum(map(len, grupy.values())), len(obce), PROG))
for (y, x), (gl, _, kk) in sorted(wyn.items(), key=lambda q: -q[1][0])[:14]:
    kk = sorted(set(kk))
    print("   %.2f  %s w %s  klatki %s" % (gl, y, x, ",".join(map(str, kk[:12])) + ("…" if len(kk) > 12 else "")))
