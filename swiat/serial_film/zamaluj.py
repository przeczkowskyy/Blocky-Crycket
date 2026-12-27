# -*- coding: utf-8 -*-
"""Usuwa małą rzecz z gotowych klatek bez ponownego renderu (plamka na ubraniu, zapomniany rekwizyt na gładkim tle).

    ODC=4 python -B zamaluj.py <katalog klatek> <część nazwy obiektu> <ujęcie…> [--probnie <plansza.jpg>]
Blender bez karty (ok. 10 s na ujęcie) mówi, gdzie w kadrze leży obiekt i w których klatkach go widać, a OpenCV wypełnia to miejsce tłem dookoła.
Oryginały trafiają do „<katalog klatek>_przed”. Najpierw --probnie: plansza przed i po, nic nie zapisuje.
Działa na rzeczach jaśniejszych od tła i wielkości do ok. 80 px; duże zbliżenie lepiej policzyć od nowa (odcinek 4, krem na rękawie babci).
Obiekt trzeba w tym czasie nadal mieć w skrypcie odcinka: ukryć go dopiero po zamalowaniu.
"""
import json
import os
import subprocess
import sys

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
ODC = os.environ.get("ODC", "4")


def w_blenderze():
    import importlib
    import bpy
    from bpy_extras.object_utils import world_to_camera_view as wcv
    A = sys.argv[sys.argv.index("--") + 1:]
    nr, nazwa = int(A[0]), A[1]
    sys.argv = sys.argv[:sys.argv.index("--")] + ["--", A[0], "x", "--gest", "0.01"]
    o = importlib.import_module("odcinek" + ODC)
    _, od, N = o.zakres(nr)[:3]
    o.R.nowa_scena()
    getattr(o, "u%d" % nr)(N, od)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    OB = [x for x in bpy.data.objects if nazwa in x.name and x.type == "MESH" and not x.hide_render]
    W = {}
    for k in range(1, N + 1):
        for ob in OB:
            pkt, wid = [], False
            for ps in (-0.25, 0.25, 0.0):                                              # rozmycie ruchu: pół klatki
                a = k + ps
                sc.frame_set(int(a // 1), subframe=a % 1)
                vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
                pkt += [wcv(sc, sc.camera, v) for v in vs]
            dg, c = bpy.context.evaluated_depsgraph_get(), sc.camera.matrix_world.translation
            for v in vs[::max(1, len(vs) // 24)]:
                ok, _, _, _, h, _ = sc.ray_cast(dg, c, (v - c).normalized(), distance=(v - c).length + 0.05)
                if ok and nazwa in h.name:
                    wid = True
                    break
            P = [[round(p.x * 1080, 1), round((1 - p.y) * 1920, 1)] for p in pkt if p.z > 0]
            if wid and any(-20 < x < 1100 and -20 < y < 1940 for x, y in P):
                W.setdefault(k, []).append(P)
    print("GDZIE " + json.dumps(W), flush=True)


def maluj(rgb, bryly, ziarno):
    """Zwraca poprawioną klatkę albo None, gdy nic jasnego tu nie ma."""
    import cv2
    import numpy as np
    h, w = rgb.shape[:2]
    ob = np.zeros((h, w), np.uint8)
    for q in bryly:
        cv2.fillConvexPoly(ob, cv2.convexHull(np.round(np.array(q, np.float32)).astype(np.int32)), 255)
    if not ob.any():
        return None
    ys, xs = np.nonzero(ob)
    r = max(6, int(0.10 * max(np.ptp(xs), np.ptp(ys))))
    kolo = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
    szer = cv2.dilate(ob, kolo(2 * r + 1))
    pier = cv2.dilate(szer, kolo(2 * r + 1)) & ~szer
    lum = cv2.cvtColor(rgb, cv2.COLOR_BGR2GRAY).astype(np.float32)
    t = float(np.median(lum[pier > 0])) if pier.any() else 40.0
    m = cv2.dilate(((lum > max(t * 1.45, t + 14)) & (szer > 0)).astype(np.uint8) * 255, kolo(9)) & cv2.dilate(szer, np.ones((5, 5), np.uint8))
    if not m.any():
        return None
    szum = cv2.GaussianBlur(np.random.default_rng(ziarno).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.7)
    wag = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.2)[..., None]
    now = cv2.inpaint(rgb, m, 9, cv2.INPAINT_TELEA) + (szum * 0.9 / szum.std())[..., None]
    return np.clip(rgb * (1 - wag) + now * wag, 0, 255).astype(np.uint8), int(xs.mean()), int(ys.mean())


def main():
    import cv2
    import numpy as np
    import kolejka
    import podglad1
    sys.stdout.reconfigure(encoding="utf-8")
    A = sys.argv[1:]
    prob = A[A.index("--probnie") + 1] if "--probnie" in A else None
    if prob:
        del A[A.index("--probnie"):A.index("--probnie") + 2]
    kat, nazwa, ust = os.path.abspath(A[0]), A[1], [int(q) for q in A[2:]]
    P, kaf = {n: (pr, kn) for n, _, pr, kn in kolejka.plan()}, []
    for u in ust:
        r = subprocess.run([podglad1.BLENDER, "-b", "--factory-startup", "-t", "2", "--python-exit-code", "3", "--python", os.path.abspath(__file__), "--", str(u), nazwa],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, BC_PROCESOR="1", PYTHONIOENCODING="utf-8", ODC=ODC))
        w = [x for x in r.stdout.decode("utf-8", "replace").splitlines() if x.startswith("GDZIE ")]
        if not w:
            sys.exit("ujęcie %d: Blender nie podał miejsca\n%s" % (u, r.stdout.decode("utf-8", "replace")[-800:]))
        D, ile = {int(k): v for k, v in json.loads(w[0][6:]).items()}, 0
        kl = sorted(D)
        for k in ([kl[len(kl) // 4], kl[3 * len(kl) // 4]] if prob and kl else kl):
            n = os.path.join("u%02d" % P[u][1], "%04d.png" % (k + P[u][0]))
            pl, kop = os.path.join(kat, n), os.path.join(kat + "_przed", n)
            im = cv2.imread(kop if os.path.exists(kop) else pl)
            g = maluj(im, D[k], k * 1000 + u) if im is not None else None
            if not g:
                continue
            ile += 1
            if prob:
                x0, y0 = int(np.clip(g[1] - 170, 0, 740)), int(np.clip(g[2] - 170, 0, 1580))
                kaf.append(np.vstack([cv2.resize(a[y0:y0 + 340, x0:x0 + 340], (260, 260)) for a in (im, g[0])]))
                cv2.putText(kaf[-1], "%d/%d" % (u, k), (6, 20), 0, 0.6, (0, 255, 255), 2)
                continue
            if not os.path.exists(kop):
                os.makedirs(os.path.dirname(kop), exist_ok=True)
                os.replace(pl, kop)
            cv2.imwrite(pl, g[0], [cv2.IMWRITE_PNG_COMPRESSION, 4])
        print("ujęcie %d: widać w %d klatkach, %s %d" % (u, len(kl), "na planszy" if prob else "zamalowane", ile), flush=True)
    if prob and kaf:
        cv2.imwrite(prob, np.hstack(kaf))


if __name__ == "__main__":
    w_blenderze() if "--" in sys.argv else main()
