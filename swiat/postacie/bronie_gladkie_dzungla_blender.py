# -*- coding: utf-8 -*-
"""Blender 5.0 (w tle) dla swiat/postacie/bronie_gladkie_dzungla.py — nakładka na wspólny skrypt metody
(bronie_gladkie_blender.py, bez zmian w nim): dokłada typ części „klin” i uruchamia ten sam main(). Status: propozycja.

    blender -b --factory-startup --python-exit-code 1 --python bronie_gladkie_dzungla_blender.py -- --opis <opis.json>

klin — jak loft (punkty, a, b, n, segm, szer, konce), plus:
    klin  [grubość przy −A, grubość przy +A] (mnożniki b, na punkt albo jedna para) — przekrój jednosieczny:
          grzbiet gruby, ostrze cienkie (maczeta, szabla); [1, 1] = zwykły loft
    tony: reguły jak w loftcie oraz „u” [od, do] — położenie w poprzek (−1 = brzeg −A, +1 = brzeg +A; pas ostrza,
          grzbiet) i „spirala” [t0, t1, obroty, szerokość 0–1] — owijka skośna (sznurek na rękojeści)
"""
import math
import os
import sys

import bmesh
from mathutils import Vector

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
import bronie_gladkie_blender as BGB  # noqa: E402


def _pasuje(r, u=None, t=None, kat=None, **kw):
    if "u" in r and (u is None or not (r["u"][0] <= u <= r["u"][1])):
        return False
    if "spirala" in r:
        t0, t1, obr, sz = r["spirala"]
        if t is None or kat is None or not (t0 <= t <= t1):
            return False
        f = ((t - t0) / max(1e-6, t1 - t0) * obr + kat / 360.0) % 1.0
        if f > sz:
            return False
    reszta = {k: v for k, v in r.items() if k not in ("u", "spirala")}
    return BGB._pasuje(reszta, t=t, kat=kat, **kw)


def _ton(tony, dom, **kw):
    w = dom
    for r in tony or []:
        if _pasuje(r, **kw):
            w = r["ton"]
    return w


def klin(cz, pal):
    P = [Vector(p) for p in cz["punkty"]]
    n = len(P)
    a, b = cz["a"], cz["b"]
    a = a if isinstance(a, list) else [a] * n
    b = b if isinstance(b, list) else [b] * n
    wyk = cz.get("n", 2.0)
    wyk = wyk if isinstance(wyk, list) else [wyk] * n
    kl = cz.get("klin", [1.0, 1.0])
    kl = kl if isinstance(kl[0], (list, tuple)) else [kl] * n
    segm = int(cz.get("segm", 16))
    T, A, B = BGB._ramki(P, cz.get("szer", (1.0, 0.0, 0.0)))
    dl = [0.0]
    for i in range(1, n):
        dl.append(dl[-1] + (P[i] - P[i - 1]).length)
    L = dl[-1] or 1.0
    konce = cz.get("konce", ["kopula", "kopula"])
    pier = [(P[i], A[i], B[i], a[i], b[i], wyk[i], dl[i] / L, False, kl[i]) for i in range(n)]

    def zaokr(idx, kier, rodzaj):
        c, AA, BB, aa, bb, nn, t, _k, kk = pier[idx]
        Tk = T[0] * -1 if kier < 0 else T[-1]
        if rodzaj == "kopula":
            r = min(aa, bb * max(kk)) * cz.get("kopula", 0.9)
            dod = []
            for k in (1, 2, 3):
                f = k / 4.0 * math.pi / 2
                dod.append((c + Tk * (r * math.sin(f)), AA, BB, aa * math.cos(f), bb * math.cos(f), nn, t, True, kk))
            return dod, c + Tk * r
        if rodzaj == "plaski":
            r = min(aa, bb) * 0.25
            dod = [(c + Tk * (r * 0.6), AA, BB, aa - r * 0.5, bb - r * 0.5, nn, t, True, kk),
                   (c + Tk * r, AA, BB, aa - r * 1.2, bb - r * 1.2, nn, t, True, kk)]
            return dod, c + Tk * r
        if rodzaj == "szpic":
            return [], c
        return [], None
    przod, czubek0 = zaokr(0, -1, konce[0])
    tyl, czubek1 = zaokr(n - 1, 1, konce[1])
    pier = przod[::-1] + pier + tyl
    bm = bmesh.new()
    lt = bm.faces.layers.int.new("ton")
    rings, us = [], []
    for (c, AA, BB, aa, bb, nn, t, kon, kk) in pier:
        r, uu = [], []
        for j in range(segm):
            th = 2 * math.pi * j / segm
            x, z = BGB._se(math.cos(th), math.sin(th), nn)
            w = kk[0] * (1.0 - x) / 2.0 + kk[1] * (1.0 + x) / 2.0
            r.append(bm.verts.new(c + AA * (aa * x) + BB * (bb * z * w)))
            uu.append(x)
        rings.append(r)
        us.append(uu)
    meta = []
    for i in range(len(rings) - 1):
        for j in range(segm):
            j2 = (j + 1) % segm
            f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
            u = (us[i][j] + us[i][j2]) / 2.0
            meta.append((f, pier[i][6], 360.0 * (j + 0.5) / segm, pier[i][7] or pier[i + 1][7], u))
    for czubek, ring, odwr in ((czubek0, rings[0], True), (czubek1, rings[-1], False)):
        if czubek is None:
            continue
        v = bm.verts.new(czubek)
        for j in range(segm):
            j2 = (j + 1) % segm
            f = bm.faces.new((ring[j2], ring[j], v) if odwr else (ring[j], ring[j2], v))
            meta.append((f, 0.0 if odwr else 1.0, 360.0 * (j + 0.5) / segm, True, None))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kropki = [(Vector(k["p"]), k["r"], k["ton"]) for k in cz.get("kropki", [])]
    for f, t, kat, kon, u in meta:
        nrm = f.normal
        pc = f.calc_center_median()
        ton = _ton(cz.get("tony"), cz.get("ton", "x"), u=u, t=t, kat=kat, ny=nrm.y, koniec=kon, pkt=tuple(pc),
                   nrm=tuple(nrm))
        for kp, r, tk in kropki:                     # cętki: ściany w promieniu od punktu
            if (pc - kp).length <= r:
                ton = tk
        f[lt] = pal.nr(ton)
    return bm


def obrot(cz, pal):
    """Bryła obrotowa wspólnego skryptu + „krata” {n, m, szer, ton, y: [od, do]} — skośna kratka na bryle (łuski
    ananasa, plecionka): pas, gdy ułamek (θ/2π·n ± (y − y0)/h·m) < szer, w układzie bryły przed obrotem."""
    bm = BGB.obrot(cz, pal)
    kr = cz.get("krata")
    if not kr:
        return bm
    lt = bm.faces.layers.int.get("ton")
    c = Vector(cz.get("srodek", (0, 0, 0)))
    R = BGB.BP.obrot_dane(cz.get("rot", (0, 0, 0)))
    Ri = R.inverted()
    S = cz.get("skala", (1.0, 1.0, 1.0))
    y0, y1 = kr.get("y", [min(p[1] for p in cz["profil"]), max(p[1] for p in cz["profil"])])
    h = max(1e-6, y1 - y0)
    nr = pal.nr(kr["ton"])
    for f in bm.faces:
        p = Ri @ (f.calc_center_median() - c)
        x, y, z = p.x / S[0], p.y / S[1], p.z / S[2]
        if not (y0 <= y <= y1):
            continue
        th = (math.atan2(z, x) / (2 * math.pi)) % 1.0
        v = (y - y0) / h
        a = (th * kr["n"] + v * kr["m"]) % 1.0
        b = (th * kr["n"] - v * kr["m"]) % 1.0
        if a < kr["szer"] or b < kr["szer"]:
            f[lt] = nr
    return bm


def ananas(cz, pal):
    """Bryła obrotowa z profilu (r, y) pokryta rombami (łuski ananasa): siatka biegnie wzdłuż linii kratki, więc
    ciemne obrzeże rombów („pas” — ułamek boku) jest ciągłe. n rombów dookoła, m — rzędy na wysokość (co drugi
    przesunięty o pół rombu); bieguny domknięte (romby ściśnięte do osi). Tony rombów: reguły jak w obrot (ny…)."""
    prof = cz["profil"]
    dl = [0.0]
    for i in range(1, len(prof)):
        dl.append(dl[-1] + math.dist(prof[i], prof[i - 1]))
    L = dl[-1]

    def rv(v):
        v = min(1.0, max(0.0, v)) * L
        for i in range(1, len(prof)):
            if v <= dl[i] or i == len(prof) - 1:
                f = (v - dl[i - 1]) / max(1e-9, dl[i] - dl[i - 1])
                f = min(1.0, max(0.0, f))
                return (prof[i - 1][0] + (prof[i][0] - prof[i - 1][0]) * f,
                        prof[i - 1][1] + (prof[i][1] - prof[i - 1][1]) * f)
    N, M = int(cz.get("n", 8)), int(cz.get("m", 3))
    h, dth = 1.0 / (2 * M), 2 * math.pi / N
    pas = float(cz.get("pas", 0.08))
    st = [0.0, pas, 1.0 - pas, 1.0]
    S = cz.get("skala", (1.0, 1.0, 1.0))
    R = BGB.BP.obrot_dane(cz.get("rot", (0, 0, 0)))
    c = Vector(cz.get("srodek", (0, 0, 0)))
    bm = bmesh.new()
    lt = bm.faces.layers.int.new("ton")
    pamiec = {}

    def wierzch(th, v):
        v = min(1.0, max(0.0, v))
        th = th % (2 * math.pi)
        tr = round(th, 6)
        if tr >= round(2 * math.pi, 6):
            tr = 0.0
        klucz = (0.0, round(v, 7)) if v in (0.0, 1.0) else (tr, round(v, 7))
        if klucz not in pamiec:
            r, y = rv(v)
            pamiec[klucz] = bm.verts.new(c + R @ Vector((r * math.cos(th) * S[0], y * S[1], r * math.sin(th) * S[2])))
        return pamiec[klucz]
    meta = []
    for rz in range(-1, 2 * M + 2):
        vc, off = rz * h, (rz % 2) * dth / 2.0
        for k in range(N):
            tc = k * dth + off
            b0, pr, le = (tc, vc - h), (tc + dth / 2.0, vc), (tc - dth / 2.0, vc)
            siatka = [[wierzch(b0[0] + a * (pr[0] - b0[0]) + bb * (le[0] - b0[0]),
                               b0[1] + a * (pr[1] - b0[1]) + bb * (le[1] - b0[1])) for bb in st] for a in st]
            for ia in range(3):
                for ib in range(3):
                    vs = [siatka[ia][ib], siatka[ia + 1][ib], siatka[ia + 1][ib + 1], siatka[ia][ib + 1]]
                    u = []
                    for x in vs:
                        if x not in u:
                            u.append(x)
                    if len(u) < 3:
                        continue
                    try:
                        f = bm.faces.new(u)
                    except ValueError:
                        continue
                    meta.append((f, ia != 1 or ib != 1))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f, kr in meta:
        if kr:
            f[lt] = pal.nr(cz.get("ton_kratki", cz.get("ton", "x")))
        else:
            f[lt] = pal.nr(BGB.ton_sciany(cz.get("tony"), cz.get("ton", "x"), ny=f.normal.y,
                                          pkt=tuple(f.calc_center_median()), nrm=tuple(f.normal)))
    return bm


BGB.BUDOWA["klin"] = klin
BGB.BUDOWA["obrot"] = obrot
BGB.BUDOWA["ananas"] = ananas

if __name__ == "__main__":
    BGB.main()
