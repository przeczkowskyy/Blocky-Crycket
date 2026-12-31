# -*- coding: utf-8 -*-
"""Wykrywacz przenikania brył w ujęciu, bez renderu: części postaci kontra dekoracje, rekwizyty i inne postacie.

    blender -b --factory-startup -t 2 --python swiat/serial_film/kolizje1.py -- <ujęcie> [--co 8] [--prog 0.06] [--ile 14] [--kl 5,9,13] [--gdzie] [--wlasne]
Wierzchołek postaci jest „w środku”, gdy najbliższa ściana obcej bryły patrzy od niego, a do ściany jest ponad --prog (metry świata).
Wypisuje pary z największą głębokością i klatki. Styk stóp z brukiem i łapa na skrzyni mieszczą się pod progiem.
„widać n/m” = w ilu z tych klatek miejsce jest w kadrze i nic innego go nie zasłania: poprawiać przede wszystkim to, co widać.
„NA WYLOT” = część postaci przechodzi przez cienką deskę albo okucie; liczba mówi, jak daleko od krawędzi deski (0,00 = muska brzeg). W cienkiej desce
sama głębokość nie przekracza połowy jej grubości, więc głowa wystająca po obu stronach wrót wyglądała na drobiazg.
--wlasne: zamiast tego łapy postaci (przedramię, dłoń, palce) kontra jej własna głowa, broda i druga łapa, np. łapa podniesiona przez pyszczek.
Bryła o ścianach odwróconych do środka (profil obrotowy podany z góry na dół) jest rozpoznawana po znaku objętości.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]
CO = int(A[A.index("--co") + 1]) if "--co" in A else 8
PROG = float(A[A.index("--prog") + 1]) if "--prog" in A else 0.06
ILE = int(A[A.index("--ile") + 1]) if "--ile" in A else 14
KLATKI = [int(q) for q in A[A.index("--kl") + 1].split(",")] if "--kl" in A else None
GDZIE, WLASNE = "--gdzie" in A, "--wlasne" in A
sys.argv = sys.argv[:sys.argv.index("--")] + ["--", A[0], "x", "--gest", "0.01"]
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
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
AKTORZY = ("crycket", "babcia", "tata", "kociak", "kociak2", "lapa", "slime", "bron", "mlotek", "talerzN", "latarnia", "straznik", "drutM", "wilk", "wilk0", "wilk1", "wilk2", "w0", "w1", "w2", "bohater", "ona", "maly", "czarny", "bura")
POMIN = ("deszcz", "mgla", "rozbryzg", "pyl", "dym", "plomien", "bruk", "kaluz", "ziemia", "tlo", "krop", "podloz", "trawa", "paproc", "liana", "lisc", "wior", "szmata", "skarpeta", "wloczka", "petla", "iskra", "blysk", "iskierka", "gwiazd", "chmur", "okruch", "kwiat", "peleryna")
o.R.nowa_scena()
bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = 810, 1440        # pion: od proporcji zależy „widać”
getattr(o, "u%d" % nr)(N, od)


def korzen(x):
    while x.parent and x.name.split(".")[0] not in AKTORZY:                     # postać może stać na czymś, co się rusza (druga planeta w filmie k2)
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
        v, f = [v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]
        s = sum(v, Vector()) / len(v)
        obj = sum((v[q[0]] - s).dot((v[q[i]] - s).cross(v[q[i + 1]] - s)) for q in f for i in range(1, len(q) - 1))
        drzewo.pam[me.name] = BVHTree.FromPolygons(v, f), (1 if obj >= 0 else -1)
    return drzewo.pam[x.data.name]


def widac(q, y, x):
    """Czy miejsce styku jest w kadrze i nie zasłania go nic poza tymi dwiema bryłami."""
    sc = bpy.context.scene
    k = world_to_camera_view(sc, sc.camera, q)
    if not (0 <= k.x <= 1 and 0 <= k.y <= 1 and k.z > 0):
        return False
    c = sc.camera.matrix_world.translation
    d = q - c
    ok, m, _, _, ob, _ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), c, d.normalized())
    return not ok or ob.name in (x.name, y.name) or (m - c).length > d.length - 0.30


drzewo.pam = {}
LAPY = lambda g: [g + q for q in ("_prz_f", "_dlon_f", "_palec_f", "_kciuk_f")]


def strona(x):
    """Która łapa: L albo P (z nazwy przedramienia, na którym wisi bryła)."""
    while x:
        n = x.name.split(".")[0]
        if "_przed" in n:
            return n[-1]
        x = x.parent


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


def plyta(x):
    """Cienka bryła w kształcie deski: (numer cienkiej osi, środek, połowy boków, skala osi) w układzie bryły albo None."""
    if x.data.name not in plyta.pam:
        v = np.array([tuple(q) for q in x.bound_box])
        a, b = v.min(axis=0), v.max(axis=0)
        sk = np.linalg.norm(np.array(x.matrix_world)[:3, :3], axis=0)
        w = (b - a) * sk
        os_ = int(np.argmin(w))
        wyp = 0.0
        if w[os_] < 0.30 and np.sort(w)[1] > 0.12 and w.min() > 1e-4 and len(x.data.polygons) < 6000:
            me = x.data
            c = [q.co - me.vertices[0].co for q in me.vertices]
            obj = sum(c[q.vertices[0]].dot(c[q.vertices[i]].cross(c[q.vertices[i + 1]])) for q in me.polygons for i in range(1, len(q.vertices) - 1)) / 6
            wyp = abs(obj) / float(np.prod(b - a))                                    # deska wypełnia swoje pudło, grzyb albo lampa nie
        plyta.pam[x.data.name] = (os_, (a + b) / 2, (b - a) / 2, sk) if wyp > 0.6 else None
    return plyta.pam[x.data.name]


def na_wylot(y, x):
    """(jak daleko od krawędzi deski x przechodzi przez nią część y, miejsce w świecie)."""
    d = plyta(x)
    if d is None:
        return 0.0, None
    if y.data.name not in na_wylot.pam:
        c, e = np.empty(len(y.data.vertices) * 3, np.float32), np.empty(len(y.data.edges) * 2, np.int32)
        y.data.vertices.foreach_get("co", c)
        y.data.edges.foreach_get("vertices", e)
        na_wylot.pam[y.data.name] = c.reshape(-1, 3), e.reshape(-1, 2)
    c, e = na_wylot.pam[y.data.name]
    if not len(e):
        return 0.0, None
    os_, sr, pol, sk = d
    m = np.array(x.matrix_world.inverted() @ y.matrix_world)
    p = (c @ m[:3, :3].T + m[:3, 3] - sr)
    t = p[:, os_]
    if t.max() < pol[os_] or t.min() > -pol[os_]:                                     # nie wystaje po obu stronach
        return 0.0, None
    a, b = e[:, 0], e[:, 1]
    w = t[a] * t[b] < 0
    if not w.any():
        return 0.0, None
    a, b = a[w], b[w]
    q = p[a] + (p[b] - p[a]) * (t[a] / (t[a] - t[b]))[:, None]
    zap = np.delete((pol - np.abs(q)) * sk, os_, axis=1).min(axis=1)                  # odległość od najbliższej krawędzi deski
    i = int(zap.argmax())
    return float(zap[i]), x.matrix_world @ Vector(q[i] + sr) if zap[i] > 0 else None


plyta.pam, na_wylot.pam = {}, {}
wyn, wyl = {}, {}
nieruchome = {x.name for x in obce}
for kl in KLATKI or list(range(1, N + 1, CO)) + [N]:
    bpy.context.scene.frame_set(kl)
    po = {x.name: pudlo(x) for x in obce if not x.hide_render and not x.name.startswith(("pien6", "rysunki6"))}   # wnętrze pustego drzewa: aktorzy stoją w środku tej bryły
    for g, lista in grupy.items():
        if WLASNE:
            cele = [(x, pudlo(x)) for x in lista if not x.hide_render and (x.name.split(".")[0] in (g + "_glowa_f", g + "_broda")
                                                                           or x.name.split(".")[0] in LAPY(g)[:2] and strona(x) == "P")]
        else:
            cele = [(x, po[x.name]) for x in obce if x.name in po] + [(x, pudlo(x)) for h, l2 in grupy.items() if h != g for x in l2 if not x.hide_render]
        for y in lista:
            if y.hide_render or WLASNE and y.name.split(".")[0] not in LAPY(g):
                continue
            p = punkty(y)
            a, b = p.min(axis=0), p.max(axis=0)
            for x, (c, d) in cele:
                if (a > d).any() or (b < c).any():
                    continue
                if WLASNE and strona(x) and strona(y) == "P":                       # łapa z łapą: tylko lewa kontra prawa
                    continue
                if x.name.startswith("bron_petla"):                                # cienka włóczka z odwróconymi ścianami: fałszywe trafienia
                    continue
                if not WLASNE and x.name in nieruchome and not x.name.startswith(("wstega", "nitka", "sznur", "woda")):
                    gl, gd = na_wylot(y, x)
                    if gl > 0.03:
                        e = wyl.setdefault((y.name.split(".")[0], x.name.split(".")[0]), [0, set(), [], None])
                        if gl > e[0]:
                            e[0], e[3] = gl, (kl, gd)
                        e[2].append(kl)
                        if kl not in e[1] and widac(gd, y, x):
                            e[1].add(kl)
                w = p[((p > c) & (p < d)).all(axis=1)]
                if not len(w):
                    continue
                inv, mw = x.matrix_world.inverted(), x.matrix_world
                gl, gd = 0.0, None
                tr, zn = drzewo(x)
                for q in w:
                    l = inv @ Vector(q)
                    r = tr.find_nearest(l)
                    if r[0] is not None and (l - r[0]).dot(r[1]) * zn < 0:
                        e = (Vector(q) - mw @ r[0]).length
                        if e > gl:
                            gl, gd = e, Vector(q)
                if gl > PROG:
                    e = wyn.setdefault((y.name.split(".")[0], x.name.split(".")[0]), [0, set(), [], None])
                    if gl > e[0]:
                        e[0], e[3] = gl, (kl, gd)
                    e[2].append(kl)
                    if kl not in e[1] and widac(gd, y, x):
                        e[1].add(kl)
print("ujęcie %d „%s”: %d części postaci, %d obcych brył, próg %.2f" % (nr, nazwa, sum(map(len, grupy.values())), len(obce), PROG))
for napis, lacz, zb in (("NA WYLOT ", "przez", wyl), ("", "w", wyn)):
    for (y, x), (gl, wi, kk, gd) in sorted(zb.items(), key=lambda q: (not q[1][1], -q[1][0]))[:ILE]:
        kk = sorted(set(kk))
        print("   %s%.2f  %s %s %s  widać %d/%d  klatki %s%s" % (napis, gl, y, lacz, x, len(wi), len(kk), ",".join(map(str, kk[:12])) + ("…" if len(kk) > 12 else ""),
                                                                 "  [kl. %d: %.2f %.2f %.2f]" % (gd[0], *gd[1]) if GDZIE else ""))
