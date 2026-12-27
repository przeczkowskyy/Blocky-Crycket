# -*- coding: utf-8 -*-
"""Czy widać twarze: oczy i pyszczki w kadrze, niezasłonięte i poza napisami. Bez renderu i bez karty, ok. 10–40 s na ujęcie.

    ODC=3 python -B swiat/serial_film/oczy1.py [--co 4] [--naraz 2] [--ram 2.5] [--wsz] [ujęcie …]
Zwykły Python liczy pola napisów z montazN.py i puszcza po jednym Blenderze na ujęcie. Wypisuje, przy której postaci i w których klatkach:
  ucięte      krawędź kadru przecina oko (choćby jedną trzecią), a drugie jest w kadrze;
  zasłonięte  między kamerą a okiem albo pyszczkiem stoi coś obcego (pyłek, liść, broń) albo własna łapa;
  pod napisem środek oka albo pyszczka wypada na napisie, tytule lub tabliczce.
Twarz odwrócona od kamery nie jest błędem i się nie liczy. Kosmyki futra i źdźbła trawy (krzywe) nie są sprawdzane.
"""
import json
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
ODC = os.environ.get("ODC", "1")
try:
    import bpy
except ImportError:
    bpy = None


# ------------------------------------------------------------------ część zewnętrzna: pola napisów i kolejka
def pola():
    """[od, do, x0, y0, x1, y1, tekst] w pikselach 1080×1920."""
    import importlib
    A = sys.argv
    sys.argv = [A[0], "x", "x"]
    mo = importlib.import_module("montaz" + ODC)
    m = importlib.import_module("montaz1")
    sys.argv = A
    wy = []

    def dodaj(od, do, txt, px, szer, x, y):
        f = m.czc(int(px * m.S))
        li = m.lamanie(txt, f, szer * m.S)
        for i, q in enumerate(li):                                           # osobne pole na każdą linię: krótka druga linia nie zajmuje całej szerokości
            w, g = f.getlength(q) / m.S / 2 + px * 0.10, y + px * 1.02 * (i - len(li) / 2)
            wy.append([od, do, x - w, g, x + w, g + px * 1.02, txt])
    if hasattr(mo, "plan_napisow"):
        for q in mo.plan_napisow():
            if q[7] == "napis":
                dodaj(q[0], q[1], q[2], 84 * q[4], 940, q[5], q[6])
    for q in getattr(mo, "TABLICE", []):
        wy.append([q[0], q[1], q[5] - 230 * q[7], q[6] - 80 * q[7], q[5] + 230 * q[7], q[6] + 80 * q[7], "tabliczka " + q[2]])
    if ODC == "3":
        dodaj(0.0, 2.7, "MY FIRST BOSS FIGHT", 114, 930, 540, 382)
    if ODC == "4":
        dodaj(0.0, 3.0, "MY GRANDMA IS LEVEL 99", 114, 930, 540, 382)
    return wy


def zewn():
    import re
    import subprocess
    import time
    from concurrent.futures import ThreadPoolExecutor
    sys.stdout.reconfigure(encoding="utf-8")
    A = sys.argv[1:]

    def op(n, d):
        if n in A:
            i = A.index(n)
            w = A[i + 1]
            del A[i:i + 2]
            return w
        return d
    co, naraz, ram = op("--co", "4"), int(op("--naraz", "2")), float(op("--ram", "2.5"))
    wsz = "--wsz" in A and not A.remove("--wsz")
    import podglad1 as g                                                     # kolejność ujęć, wolna pamięć i ścieżka Blendera
    pl = json.dumps(pola())

    def licz(u):
        while g.wolne() < ram:
            time.sleep(10)
        r = subprocess.run([g.BLENDER, "-b", "--factory-startup", "-t", "1", "--python-exit-code", "3", "--python", os.path.abspath(__file__), "--", u, "--co", co] + (["--wsz"] if wsz else []),
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, BC_PROCESOR="1", PYTHONIOENCODING="utf-8", BC_POLA=pl), creationflags=0x08000040)
        w = r.stdout.decode("utf-8", "replace")
        return "\n".join(x[5:].rstrip() for x in w.splitlines() if x.startswith("OCZY ")) if not r.returncode else "ujęcie %s: BŁĄD\n%s" % (u, re.sub(r"\n+", "\n", w)[-900:])
    with ThreadPoolExecutor(naraz) as ex:
        for w in ex.map(licz, A or g.kolejnosc()):
            print(w, flush=True)


# ------------------------------------------------------------------ część w Blenderze
def zakresy(kl):
    """[1,5,9,21] co 4 → „1–9, 21”."""
    wy = []
    for k in kl:
        if wy and k - wy[-1][1] <= CO:
            wy[-1][1] = k
        else:
            wy.append([k, k])
    return ", ".join("%d–%d" % (a, b) if a != b else str(a) for a, b in wy)


def wewn():
    import importlib
    import math
    global CO
    A = sys.argv[sys.argv.index("--") + 1:]
    CO, WSZ = int(A[A.index("--co") + 1]) if "--co" in A else 4, "--wsz" in A
    sys.argv = sys.argv[:sys.argv.index("--")] + ["--", A[0], "x", "--gest", "0.01"]
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    o = importlib.import_module("odcinek" + ODC)
    nr, KL = int(A[0]), 24
    if hasattr(o, "zakres"):
        nazwa, od, N = o.zakres(nr)[:3]
    else:                                                                    # odcinek 1
        _, od, do, nazwa = o.UJECIA[(13 if nr == 17 else nr) - 1]
        N = int(round(do * KL)) - int(round(od * KL))
        c13 = int(round(o.CIECIE13 * KL))
        N = N - c13 if nr == 17 else (c13 if nr == 13 else N)
    o.R.nowa_scena()
    getattr(o, "u%d" % nr)(N, od)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    POLA = json.loads(os.environ.get("BC_POLA", "[]"))

    def korzen(x):
        while x.parent:
            x = x.parent
        return x.name

    TW = {}                                                                  # postać → [(nazwa miejsca, obiekt, promień)]
    for x in bpy.data.objects:
        n = x.name.split(".")[0]
        if x.type != "MESH":
            continue
        mi = "oko" if n in ("oko_s_g", "slime_oko_g") or n[-5:] in ("_okoL", "_okoP") else "pyszczek" if n in ("slime_usta_g", "s_usta") or n.endswith("_wargaD") else None
        if mi:
            s = x.matrix_world.to_scale()
            b = [Vector(c) for c in x.bound_box]
            d = [max(q[i] for q in b) - min(q[i] for q in b) for i in range(3)]
            TW.setdefault(korzen(x), []).append((mi, x, 0.5 * max(d[0] * s.x, d[2] * s.z), sum(b, Vector()) / 8))
    GLOWA = ("glowa", "ucho", "chusta", "wlos", "korona", "rog", "listek", "lodyga", "brod")
    LAPA = ("dlon", "palec", "kciuk", "ram", "prz_", "rekaw", "srodrecze", "lapa")

    def przeszkoda(dg, a, b, swoj, r):
        """Co stoi na drodze z kamery do punktu twarzy: None (czysto), „odwrócona” albo nazwa bryły."""
        d = b - a
        cala = d.length
        d.normalize()
        p, zost = a.copy(), cala
        for _ in range(24):
            ok, m, _, _, ob, _ = sc.ray_cast(dg, p, d, distance=zost)
            if not ok:
                return None
            n = ob.name.split(".")[0]
            gl = (m - a).length
            if gl > cala - 1.7 * r and korzen(ob) == swoj:                    # sama gałka, powieka, brew
                return None
            if not (ob.hide_render or "mgla" in n or n.startswith(("kaluz", "szyba"))):
                if korzen(ob) == swoj:
                    if any(q in n for q in LAPA):
                        return "własna łapa"
                    return "odwrócona"
                return ob.name
            p = m + d * 0.003
            zost = cala - (p - a).length
            if zost <= 0:
                return None
        return None

    wy, wid = {}, {}
    kl = sorted(set(list(range(1, N + 1, CO)) + [N]))
    for k in kl:
        sc.frame_set(k)
        dg = bpy.context.evaluated_depsgraph_get()
        cam = sc.camera
        a = cam.matrix_world.translation
        pr, gora = cam.matrix_world.to_quaternion() @ Vector((1, 0, 0)), cam.matrix_world.to_quaternion() @ Vector((0, 1, 0))
        t = od + (k - 1) / KL
        akt = [q for q in POLA if q[0] <= t < q[1]]
        for post, czesci in TW.items():
            oczy = []
            for i, (mi, x, r, sr) in enumerate(czesci):
                if x.hide_render:
                    continue
                c = x.matrix_world @ sr
                q = world_to_camera_view(sc, cam, c)
                if q.z < 0.1:
                    continue
                px, py = q.x * 1080, (1 - q.y) * 1920
                wk = 0 <= q.x <= 1 and 0 <= q.y <= 1
                s0 = przeszkoda(dg, a, c, post, r)
                if s0 == "odwrócona":
                    continue
                if mi == "oko":
                    oczy.append((q.x, r * cam.data.lens / cam.data.sensor_height * 1920 / 1080 / q.z))          # położenie i połowa szerokości w ułamku kadru
                if not wk:
                    continue
                wid.setdefault((post, mi), set()).add(k)
                ile = {}
                for j in range(9):                                           # środek i osiem punktów na gałce
                    e = c if not j else c + (pr * math.cos(j * math.pi / 4) + gora * math.sin(j * math.pi / 4)) * r * (0.45 if j % 2 else 0.75)
                    z = s0 if not j else przeszkoda(dg, a, e, post, r)
                    if z and z != "odwrócona":
                        ile[z.split(".")[0]] = ile.get(z.split(".")[0], 0) + 1
                for z, n in ile.items():
                    if n >= 2 or z == "pylek":
                        e = wy.setdefault((post, mi, "zasłonięte: " + z), [[], 0])
                        e[0].append(k)
                        e[1] = max(e[1], n / 9)
                for b in akt:
                    if b[2] <= px <= b[4] and b[3] <= py <= b[5]:
                        wy.setdefault((post, mi, "pod napisem „%s”" % b[6]), [[], 0])[0].append(k)
            if len(oczy) == 2:
                caly = [u - 0.6 * h >= 0 and u + 0.6 * h <= 1 for u, h in oczy]
                if not all(caly) and any(0 < u < 1 for u, _ in oczy):
                    wy.setdefault((post, "oko", "ucięte krawędzią kadru"), [[], 0])[0].append(k)
    print("OCZY ujęcie %d „%s” N=%d  %s" % (nr, nazwa, N, "; ".join("%s: %s w %d z %d klatek" % (p, m, len(v), len(kl)) for (p, m), v in sorted(wid.items())) or "bez twarzy"))
    for (post, mi, co), (kk, ud) in sorted(wy.items(), key=lambda q: -len(q[1][0])):
        kk = sorted(set(kk))
        if len(kk) * CO >= 4 or "pylek" in co or WSZ:
            print("OCZY   %-9s %-8s %s%s  klatki %s" % (post, mi, co, " (%d%%)" % round(100 * ud) if ud else "", zakresy(kk)))


if __name__ == "__main__":
    wewn() if bpy else zewn()
