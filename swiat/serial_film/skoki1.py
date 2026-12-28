# -*- coding: utf-8 -*-
"""Wykrywacz szarpnięć ruchu w ujęciu, bez renderu (kilka–kilkadziesiąt sekund na ujęcie).

    blender -b --factory-startup -t 1 --python swiat/serial_film/skoki1.py -- <ujęcie> [--prog 0.03] [--krot 2.4]
Odcinek wybiera zmienna ODC, jak w kolizje1.py. Sprawdza każdą klatkę i wypisuje:
  skok        część przesuwa się w jednej klatce dużo bardziej niż w OBU sąsiednich (ułamek szerokości kadru): zwykle za krótki ruch albo błąd w kluczach;
  kamera      to samo dla kamery i jej największa prędkość;
  ślizg       stopa stoi na ziemi, a jednak się przesuwa;
  bezruch     głowa postaci nie drgnęła przez co najmniej 0,8 s;
  pojawia się / znika   bryła włączona albo wyłączona w środku ujęcia, gdy jest w kadrze.
Klapnięcia, uderzenia i strzały też są „skokami”: poprawiać te, których widz nie ma czytać jako uderzenie.
"""
import importlib
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = sys.argv[sys.argv.index("--") + 1:]
PROG = float(A[A.index("--prog") + 1]) if "--prog" in A else 0.030
KROT = float(A[A.index("--krot") + 1]) if "--krot" in A else 2.4
sys.argv = sys.argv[:sys.argv.index("--")] + ["--", A[0], "x", "--gest", "0.01"]
import bpy  # noqa: E402
import numpy as np  # noqa: E402

o = importlib.import_module("odcinek" + os.environ.get("ODC", "1"))
nr, KL = int(A[0]), 24
if hasattr(o, "zakres"):
    nazwa, od, N = o.zakres(nr)[:3]
else:                                                                     # odcinek 1
    _, od, do, nazwa = o.UJECIA[(13 if nr == 17 else nr) - 1]
    N = int(round(do * KL)) - int(round(od * KL))
    c13 = int(round(o.CIECIE13 * KL))
    N = N - c13 if nr == 17 else (c13 if nr == 13 else N)
o.R.nowa_scena()
getattr(o, "u%d" % nr)(N, od)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 810, 1440
POMIN = ("deszcz", "mgla", "rozbryzg", "pyl", "dym", "plomien", "krop", "trawa", "paproc", "wior", "iskr", "bruk", "okruch")


def korzen(x):
    while x.parent:
        x = x.parent
    return x.name.split(".")[0]


def rusza(x):
    while x:
        if x.animation_data and x.animation_data.action:
            return True
        x = x.parent
    return False


OB = [x for x in bpy.data.objects if x.type in ("MESH", "EMPTY") and rusza(x) and not any(p in x.name.lower() for p in POMIN)]
OB = [x for x in OB if not (x.type == "MESH" and x.name.split(".")[0].endswith("_f"))]                # futro idzie za swoją kością
PKT = []
for x in OB:                                                              # drugi punkt leży dalej od osi: czuły także na obrót
    if x.type == "MESH":
        b = np.array([tuple(q) for q in x.bound_box])
        PKT.append((b.mean(axis=0), b.max(axis=0)))
    else:
        PKT.append((np.zeros(3), np.array((0.12, -0.12, 0.2))))
P, K = np.zeros((N, len(OB), 2, 3)), np.zeros((N, len(OB), 2, 3))
H, SK = np.zeros((N, len(OB)), bool), np.zeros((N, len(OB)))
CK, CQ = np.zeros((N, 3)), []
for k in range(1, N + 1):
    sc.frame_set(k)
    cam = sc.camera
    ci = np.array(cam.matrix_world.inverted())
    CK[k - 1] = cam.matrix_world.translation
    CQ.append(cam.matrix_world.to_quaternion())
    f = cam.data.lens / (cam.data.sensor_width if cam.data.sensor_fit == "HORIZONTAL" else cam.data.sensor_height if cam.data.sensor_fit == "VERTICAL" else cam.data.sensor_width)
    f *= 1 if cam.data.sensor_fit == "HORIZONTAL" else 1440 / 810
    for i, x in enumerate(OB):
        m = np.array(x.matrix_world)
        s = np.linalg.norm(m[:3, :3], axis=0)
        SK[k - 1, i], H[k - 1, i] = s.min(), x.hide_render
        if x.type == "EMPTY":                                             # zmiana skali pustego obiektu to nie ruch
            m[:3, :3] /= np.maximum(s, 1e-6)
        for j in (0, 1):
            p = m[:3, :3] @ PKT[i][j] + m[:3, 3]
            c = ci[:3, :3] @ p + ci[:3, 3]
            z = max(1e-3, -c[2])
            P[k - 1, i, j], K[k - 1, i, j] = p, (0.5 + f * c[0] / z, 0.5 - f * c[1] / z * 810 / 1440, -c[2])


def w_kadrze(k, i):
    x, y, z = K[k, i, 0]
    return -0.05 < x < 1.05 and -0.05 < y < 1.05 and z > 0.2


print("SKOKI ujęcie %d „%s” N=%d obiektów %d" % (nr, nazwa, N, len(OB)))
wyn, skal = [], np.array((1.0, 1440 / 810.0))
for i, x in enumerate(OB):
    v = np.linalg.norm((K[1:, i, :, :2] - K[:-1, i, :, :2]) * skal, axis=2).max(axis=1)                # przesunięcie na klatkę, w ułamku szerokości kadru
    for k in range(N - 1):
        a, b = sorted((SK[k, i], SK[k + 1, i]))
        if v[k] < PROG or H[k, i] or H[k + 1, i] or a < 0.05 or b > 1.6 * a or not (w_kadrze(k, i) or w_kadrze(k + 1, i)):
            continue
        t = max([v[q] for q in (k - 1, k + 1) if 0 <= q < N - 1] or [0])
        if v[k] > KROT * t:
            wyn.append((v[k], k + 1, korzen(x), x.name, t))
razem = {}
for s, k, kr, n, t in sorted(wyn, reverse=True):                          # jedna linia na (postać, chwila)
    q = next((q for q in razem if q[0] == kr and abs(q[1] - k) <= 1), (kr, k))
    razem.setdefault(q, [(s, t), []])[1].append(n)
for (kr, k), ((s, t), nn) in sorted(razem.items(), key=lambda q: -q[1][0][0])[:12]:
    print("  skok   kl %3d→%-3d (%.2f s filmu) %-12s %.3f szer. kadru, sąsiednie najwyżej %.3f  [%d części: %s]" % (k, k + 1, od + (k - 1) / KL, kr, s, t, len(nn), ", ".join(nn[:4])))
d = np.linalg.norm(np.diff(CK, axis=0), axis=1)
r = np.array([math.degrees(CQ[k].rotation_difference(CQ[k + 1]).angle) for k in range(N - 1)])
r = np.minimum(r, 360 - r)
for n, w, prog in (("przesunięcie m", d, 0.05), ("obrót °", r, 1.2)):
    for k in range(N - 1):
        m = max([w[q] for q in (k - 1, k + 1) if 0 <= q < N - 1] or [0])
        if w[k] > prog and w[k] > KROT * m:
            print("  kamera %s kl %d→%d: %.3f, sąsiednie najwyżej %.3f" % (n, k + 1, k + 2, w[k], m))
print("  kamera: największa prędkość %.2f m/s, obrót %.0f °/s" % (d.max() * KL, r.max() * KL))
for i, x in enumerate(OB):
    if x.type == "EMPTY" and "_stopa" in x.name:
        c = P[:, i, 0, 2] < P[:, i, 0, 2].min() + 0.02
        vx = np.linalg.norm(np.diff(P[:, i, 0, :2], axis=0), axis=1)
        zl = [k for k in range(N - 1) if c[k] and c[k + 1] and vx[k] > 0.006 and w_kadrze(k, i)]
        if sum(vx[k] for k in zl) > 0.10:
            print("  ślizg  %-20s %.2f m w klatkach %d–%d (%d klatek)" % (x.name, sum(vx[k] for k in zl), zl[0] + 1, zl[-1] + 2, len(zl)))
    if x.type == "EMPTY" and x.name.split(".")[0].endswith("_glowa"):
        v, ile, naj = np.linalg.norm(np.diff(P[:, i, 1], axis=0), axis=1), 0, (0, 0)
        for k in range(N - 1):
            ile = ile + 1 if v[k] < 0.0004 else 0
            naj = max(naj, (ile, k + 2))
        if naj[0] >= 20 and any(w_kadrze(k, i) for k in range(N)):
            print("  bezruch %-18s %.1f s do klatki %d" % (x.name, naj[0] / KL, naj[1]))
zn = {}
for i, x in enumerate(OB):
    if x.type == "MESH":
        for k in range(N - 1):
            if H[k, i] != H[k + 1, i] and w_kadrze(k, i):
                zn.setdefault((k + 1, korzen(x), "znika" if H[k + 1, i] else "pojawia się"), []).append(x.name)
for (k, kr, co), nn in sorted(zn.items()):
    print("  %s kl %d→%d (%.2f s filmu) %s: %d brył (%s)" % (co, k, k + 1, od + k / KL, kr, len(nn), ", ".join(nn[:3])))
print("SKOKI koniec")
