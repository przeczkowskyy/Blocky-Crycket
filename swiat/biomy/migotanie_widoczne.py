# -*- coding: utf-8 -*-
"""Migotanie, które gracz naprawdę widzi (Karol 1.01.2027: „tekstury są pobugowane niektóre”).

Kontrola: pary płaskich ścian RÓŻNYCH kolorów w (prawie) jednej płaszczyźnie, część wspólna liczona dokładnie
(przycinanie wielokątów), a potem promienie w stronę typowych kamer gracza — para schowana za czymś się nie liczy.
Poprawka: z każdej pary jedna część grubieje o 2 · ODSUN w osi wspólnej ściany, więc jej lico wychodzi przed sąsiada,
a po drugiej stronie nie robi się szpara. Rośnie mniejsza (ozdoba leży na tle), a z dwóch jednakowych kamieni zawsze ten
sam kolor — dzięki temu łuk z kolorów na przemian rozsuwa się za jednym razem.

  python -B swiat/biomy/migotanie_widoczne.py <czesci.json> [--lista 30]      # kontrola; kod 1 = coś miga
  python -B swiat/biomy/migotanie_widoczne.py <czesci.json> --popraw          # poprawka w pliku (ten sam zapis)
Do Studio: swiat/biomy/migotanie_studio.py. Przycinarka krain woła `popraw` na końcu, więc krótkie mapy mają to w sobie."""
import argparse
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np

PROG, MINIMUM, ODSUN, RUND = 0.006, 0.05, 0.02, 6


def obrot(rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Y @ X @ Z


def sciany(ks, p, R, s):
    """[(normalna, wielokąt Nx3)] — same płaskie ściany kształtu (0 klocek, 2 walec, 3 klin)."""
    hx, hy, hz = s / 2.0
    w = []
    if ks == 0:
        W = {(i, j, k): np.array([i * hx, j * hy, k * hz]) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)}
        for os_ in range(3):
            a, b = [q for q in range(3) if q != os_]
            for zn in (1, -1):
                n = np.zeros(3)
                n[os_] = zn
                pkt = []
                for (u, v) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    t = [0, 0, 0]
                    t[os_], t[a], t[b] = zn, u, v
                    pkt.append(W[tuple(t)])
                w.append((n, np.array(pkt)))
    elif ks == 2:
        r, N = min(hy, hz), 20
        for zn in (1, -1):
            pkt = np.array([[zn * hx, r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N)] for i in range(N)])
            w.append((np.array([zn, 0, 0.0]), pkt))
    elif ks == 3:                      # klin: podstawa, tył (+Z), skos, dwa trójkąty boczne
        A, B = np.array([-hx, -hy, -hz]), np.array([hx, -hy, -hz])
        C, D = np.array([hx, -hy, hz]), np.array([-hx, -hy, hz])
        E, F = np.array([-hx, hy, hz]), np.array([hx, hy, hz])
        w.append((np.array([0, -1, 0.0]), np.array([A, B, C, D])))
        w.append((np.array([0, 0, 1.0]), np.array([D, C, F, E])))
        n = np.array([0, hz, -hy])
        w.append((n / np.linalg.norm(n), np.array([A, B, F, E])))
        w.append((np.array([-1.0, 0, 0]), np.array([A, D, E])))
        w.append((np.array([1.0, 0, 0]), np.array([B, C, F])))
    return [(R @ n, (R @ q.T).T + p) for n, q in w]


def przytnij(a, b):
    """Część wspólna wypukłych wielokątów 2D (Sutherland–Hodgman); b w porządku przeciwnym do zegara."""
    wyn, m = [tuple(q) for q in a], len(b)
    for i in range(m):
        x1, y1 = b[i]
        x2, y2 = b[(i + 1) % m]
        we, wyn = wyn, []
        if not we:
            return []
        strona = [(x2 - x1) * (q[1] - y1) - (y2 - y1) * (q[0] - x1) for q in we]
        for j, q in enumerate(we):
            k = (j + 1) % len(we)
            r, sq, sr = we[k], strona[j], strona[k]
            if sq >= 0:
                wyn.append(q)
            if (sq >= 0) != (sr >= 0):
                t = sq / (sq - sr)
                wyn.append((q[0] + t * (r[0] - q[0]), q[1] + t * (r[1] - q[1])))
    return wyn


def pole(w):
    return 0.5 * sum(w[i][0] * w[(i + 1) % len(w)][1] - w[(i + 1) % len(w)][0] * w[i][1] for i in range(len(w))) if len(w) > 2 else 0.0


def _kamery():
    """Kierunki od punktu do kamery gracza: trzy wysokości, osiem stron."""
    k = []
    for el in (18, 32, 50):
        for az in (-90, -60, -120, 90, 60, 120, 0, 180):
            e, q = math.radians(el), math.radians(az)
            k.append([math.cos(e) * math.cos(q), math.sin(e), math.cos(e) * math.sin(q)])
    return np.array(k)


def widoczne(cz, prog=PROG, minimum=MINIMUM):
    """[{pole, i, j, n, odstep, gdzie, widok, pola}] — od największej widocznej plamy; i < j to numery części."""
    P = np.array([c[2:5] for c in cz], float)
    S = np.array([c[8:11] for c in cz], float)
    R = np.array([obrot(*c[5:8]) for c in cz])
    tr = np.array([c[13] or 0 for c in cz], float)
    kosze, sc = defaultdict(list), []
    for i, c in enumerate(cz):
        if tr[i] >= 0.98:
            continue
        for nn, w in sciany(c[0], P[i], R[i], S[i]):
            if nn[1] < -0.35:                                  # spody: kamera gracza patrzy z góry
                continue
            kosze[tuple(np.round(nn * 50).astype(int))].append(len(sc))
            sc.append((i, nn, w, float(nn @ w[0])))
    pary = {}
    for lista in kosze.values():
        lista.sort(key=lambda q: sc[q][3])
        for x, qx in enumerate(lista):
            i, ni, wi, oi = sc[qx]
            li, hi = wi.min(0), wi.max(0)
            for qy in lista[x + 1:]:
                j, nj, wj, oj = sc[qy]
                if oj - oi > prog:
                    break
                if i == j or (cz[i][11] == cz[j][11] and cz[i][12] == cz[j][12] and abs(tr[i] - tr[j]) < 0.02):
                    continue
                if float(ni @ nj) < 0.99995 or (li > wj.max(0) + 0.01).any() or (wj.min(0) > hi + 0.01).any():
                    continue
                u = np.cross(ni, [0, 1, 0] if abs(ni[1]) < 0.9 else [1, 0, 0])
                u /= np.linalg.norm(u)
                v = np.cross(ni, u)
                A = [(float(q @ u), float(q @ v)) for q in wi]
                B = [(float(q @ u), float(q @ v)) for q in wj]
                A, B = (A if pole(A) >= 0 else A[::-1]), (B if pole(B) >= 0 else B[::-1])
                wsp = przytnij(A, B)
                pp = pole(wsp)
                if pp >= minimum:
                    pola = (abs(pole(A)), abs(pole(B))) if i < j else (abs(pole(B)), abs(pole(A)))
                    pary[(min(i, j), max(i, j), tuple(np.round(ni, 2)))] = (pp, ni, u, v, wsp, max(oi, oj), abs(oj - oi), pola)
    kier = _kamery()
    pelne = np.nonzero(tr < 0.5)[0]
    Pp, Rp, Hp = P[pelne], R[pelne], S[pelne] / 2
    pr = np.linalg.norm(Hp, axis=1)

    def zasloniete(pkt, D, L=45.0):
        rel = Pp - pkt
        bl = np.nonzero(np.linalg.norm(rel, axis=1) < L + pr)[0]
        wyn = np.zeros(len(D), bool)
        if not len(bl):
            return wyn
        Rb, Hb = Rp[bl], Hp[bl]
        o = -np.einsum("nji,nj->ni", Rb, rel[bl])              # punkt w układzie części
        for q, d_ in enumerate(D):
            dd = np.einsum("nji,j->ni", Rb, d_)
            with np.errstate(divide="ignore", invalid="ignore"):
                t1, t2 = (-Hb - o) / dd, (Hb - o) / dd
            lo, hi = np.nanmax(np.minimum(t1, t2), axis=1), np.nanmin(np.maximum(t1, t2), axis=1)
            wyn[q] = ((hi > np.maximum(lo, 0.0)) & (lo < L)).any()
        return wyn

    wyniki = []
    for (i, j, _), (pp, ni, u, v, wsp, off, odst, pola) in pary.items():
        xs, ys = [q[0] for q in wsp], [q[1] for q in wsp]
        g = max(0.25, math.sqrt(pp / 24))
        pk = [(gx, gy) for gx in np.arange(min(xs) + g / 2, max(xs), g) for gy in np.arange(min(ys) + g / 2, max(ys), g)
              if all((wsp[(m + 1) % len(wsp)][0] - wsp[m][0]) * (gy - wsp[m][1])
                     - (wsp[(m + 1) % len(wsp)][1] - wsp[m][1]) * (gx - wsp[m][0]) >= 0 for m in range(len(wsp)))]
        pk = pk or [(sum(xs) / len(xs), sum(ys) / len(ys))]
        D = kier[(kier @ ni) > 0.08]
        if not len(D):
            continue
        wid, maks, gdzie = 0, 0, None
        for (gx, gy) in pk:
            pt = u * gx + v * gy + ni * (off + 0.012)
            ile = int((~zasloniete(pt, D)).sum())
            wid += ile > 0
            if ile > maks:
                maks, gdzie = ile, pt
        if wid:
            wyniki.append({"pole": pp * wid / len(pk), "i": i, "j": j, "n": [float(q) for q in ni], "odstep": odst,
                           "gdzie": [round(float(q), 2) for q in gdzie], "widok": "%d/%d" % (maks, len(D)), "pola": pola})
    wyniki.sort(key=lambda t: (-t["pole"], t["i"], t["j"]))
    return wyniki


def _ktora(cz, p):
    a, b = cz[p["i"]], cz[p["j"]]
    if a[14] == b[14] and abs(p["pola"][0] - p["pola"][1]) < 0.35 * max(p["pola"]):
        return p["i"] if (a[11], a[12]) > (b[11], b[12]) else p["j"]
    return p["i"] if p["pola"][0] <= p["pola"][1] else p["j"]


def popraw(d, odsun=ODSUN, rund=RUND):
    """Zmienia części w miejscu; zwraca (ile części pogrubionych, ile par było, ile zostało)."""
    cz = d["czesci"] if isinstance(d, dict) else d
    bylo, ruszone, pary = None, set(), []
    for _ in range(rund):
        pary = widoczne(cz)
        bylo = len(pary) if bylo is None else bylo
        if not pary:
            break
        zmiany = {}
        for p in pary:
            k = _ktora(cz, p)
            n = np.array(p["n"])
            lok = obrot(*cz[k][5:8]).T @ n
            os_ = int(np.argmax(np.abs(lok)))
            if abs(lok[os_]) > 0.999 and not (cz[k][0] == 2 and os_ != 0):
                zmiany[(k, os_)] = None                        # pogrubienie w osi ściany
            else:
                zmiany[(k, -1)] = n                            # skos klina: samo przesunięcie
        for (k, os_), n in zmiany.items():
            if os_ >= 0:
                cz[k][8 + os_] = round(cz[k][8 + os_] + 2 * odsun, 3)
            else:
                for q in range(3):
                    cz[k][2 + q] = round(cz[k][2 + q] + float(n[q]) * odsun, 3)
            ruszone.add(k)
    else:
        pary = widoczne(cz)
    return len(ruszone), bylo or 0, len(pary)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("plik")
    ap.add_argument("--popraw", action="store_true")
    ap.add_argument("--lista", type=int, default=20)
    a = ap.parse_args()
    with open(a.plik, "rb") as f:
        bajty = f.read()
    d = json.loads(bajty.decode("utf-8"))
    if a.popraw:
        n, bylo, zostalo = popraw(d)
        kon = "\r\n" if bajty.endswith(b"\r\n") else "\n" if bajty.endswith(b"\n") else ""
        if n:
            with open(a.plik + ".tmp", "wb") as f:
                f.write((json.dumps(d, ensure_ascii=False, separators=(",", ":")) + kon).encode("utf-8"))
            os.replace(a.plik + ".tmp", a.plik)
        print("%s: par %d → %d, pogrubione części: %d" % (a.plik, bylo, zostalo, n))
        return 1 if zostalo else 0
    w = widoczne(d["czesci"])
    print("%s: widocznych par %d, razem %.1f st²" % (a.plik, len(w), sum(p["pole"] for p in w)))
    for p in w[:a.lista]:
        x, y = d["czesci"][p["i"]], d["czesci"][p["j"]]
        print("  %6.2f st²  %s %s | %s %s  odstęp %.4f  %s  widok %s" % (
            p["pole"], x[14][:24], x[11], y[14][:24], y[11], p["odstep"], p["gdzie"], p["widok"]))
    return 1 if w else 0


if __name__ == "__main__":
    sys.exit(main())
