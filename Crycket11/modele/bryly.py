# -*- coding: utf-8 -*-
"""Gładkie bryły kodem i zapis do formatu z `wspolne/Modele/init.luau`.

Układ jak w Roblox: X w prawo, Y w górę, −Z do przodu. Trójkąt widziany z zewnątrz idzie przeciwnie do zegara (jak w DaneKota).
Model = zbiór siatek (kosc, neon); każda siatka to lista powłok, a normalne wygładza się w obrębie powłoki (ostre kanty od 55°).
"""
import math
import os
from mathutils import Vector as V
from mathutils.geometry import tessellate_polygon

C11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WYJ = os.path.join(C11, "zrodla", "wspolne", "Modele")
TAU = math.tau


class Model:
    def __init__(self, kosc=None):
        self.powloki = []  # (klucz, punkty, trójkąty, barwy trójkątów)
        self.kosc = kosc

    def dodaj(self, pkt, tri, barwy, neon=False, kosc=None, strona=None):
        """strona: None — powłoka zamknięta (orientacja z objętości); funkcja(środek)->wektor na zewnątrz; False — zostaw."""
        pkt = [V(p) for p in pkt]
        tri = [tuple(t) for t in tri]
        if isinstance(barwy, str):
            barwy = [barwy] * len(tri)
        if strona is None:
            obj = sum(pkt[a].dot(pkt[b].cross(pkt[c])) for a, b, c in tri)
            if obj < 0:
                tri = [(a, c, b) for a, b, c in tri]
        elif strona:
            for i, (a, b, c) in enumerate(tri):
                n = (pkt[b] - pkt[a]).cross(pkt[c] - pkt[a])
                if n.dot(strona((pkt[a] + pkt[b] + pkt[c]) / 3)) < 0:
                    tri[i] = (a, c, b)
        self.powloki.append(((kosc or self.kosc, neon), pkt, tri, list(barwy)))

    # ------------------------------------------------------------ bryły
    def loft(self, pierscienie, barwa, dna=(True, True), neon=False, kosc=None):
        """pierscienie: listy punktów tej samej długości. barwa: "RRGGBB" albo f(i pasa, j boku). Dna = wachlarze."""
        n = len(pierscienie[0])
        pkt = [p for r in pierscienie for p in r]
        tri, kol = [], []
        f = barwa if callable(barwa) else lambda i, j: barwa
        for i in range(len(pierscienie) - 1):
            for j in range(n):
                a, b = i * n + j, i * n + (j + 1) % n
                c, d = b + n, a + n
                tri += [(a, b, c), (a, c, d)]
                kol += [f(i, j)] * 2
        for koniec, i in ((0, 0), (1, len(pierscienie) - 1)):
            if dna[koniec]:
                s = len(pkt)
                pkt.append(sum((V(p) for p in pierscienie[i]), V((0, 0, 0))) / n)
                for j in range(n):
                    a, b = i * n + j, i * n + (j + 1) % n
                    tri.append((s, b, a) if koniec == 0 else (s, a, b))
                    kol.append(f(min(i, len(pierscienie) - 2), j))
        self.dodaj(pkt, tri, kol, neon=neon, kosc=kosc)

    def rura(self, punkty, r, barwa, bok=8, neon=False, kosc=None, konce=True, skret=0.0):
        """rurka wzdłuż łamanej; r: liczba albo f(u 0..1); barwa jak w loft; końce zaokrąglone."""
        P = [V(p) for p in punkty]
        R = r if callable(r) else (lambda u: r)
        dl = [0.0]
        for a, b in zip(P, P[1:]):
            dl.append(dl[-1] + (b - a).length)
        t = [((P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])).normalized() for i in range(len(P))]
        nn = t[0].orthogonal().normalized()
        pier = []
        for i, p in enumerate(P):
            nn = (nn - t[i] * nn.dot(t[i])).normalized()
            bb = t[i].cross(nn)
            rr = R(dl[i] / dl[-1])
            fi = skret * dl[i]  # skręcone kolumny ścian: pas w jednej kolumnie biegnie spiralą
            pier.append([p + (nn * math.cos(TAU * j / bok + fi) + bb * math.sin(TAU * j / bok + fi)) * rr for j in range(bok)])
        if konce:
            a = [p.lerp(P[0], 0.45) - t[0] * R(0) * 0.55 for p in pier[0]]
            z = [p.lerp(P[-1], 0.45) + t[-1] * R(1) * 0.55 for p in pier[-1]]
            f = barwa if callable(barwa) else None
            if f:
                m = len(pier) - 2
                barwa = lambda i, j: f(max(0, min(m, i - 1)), j)
            pier = [a] + pier + [z]
        self.loft(pier, barwa, dna=(konce, konce), neon=neon, kosc=kosc)

    def kula(self, c, r, barwa, seg=10, pas=6, neon=False, kosc=None):
        rx, ry, rz = (r, r, r) if isinstance(r, (int, float)) else r
        c = V(c)
        pier = []
        for i in range(1, pas):
            a = -math.pi / 2 + math.pi * i / pas
            pier.append([c + V((rx * math.cos(a) * math.cos(TAU * j / seg), ry * math.sin(a), rz * math.cos(a) * math.sin(TAU * j / seg))) for j in range(seg)])
        dol = [c + V((0, -ry, 0))] * seg
        gora = [c + V((0, ry, 0))] * seg
        self.loft([dol] + pier + [gora], barwa, dna=(False, False), neon=neon, kosc=kosc)

    def blok(self, c, roz, barwa, e=4.0, seg=12, pas=8, obr=(0, 0, 0), neon=False, kosc=None):
        """obły klocek (superelipsoida)."""
        from mathutils import Euler
        M = Euler([math.radians(a) for a in obr], "XYZ").to_matrix()
        hx, hy, hz = (s / 2 for s in roz)
        w = lambda v: math.copysign(abs(v) ** (2 / e), v)
        pier = []
        for i in range(pas + 1):
            a = -math.pi / 2 + math.pi * i / pas
            ca, sa = w(math.cos(a)) if 0 < i < pas else 0.0, w(math.sin(a))
            pier.append([V(c) + M @ V((hx * ca * w(math.cos(TAU * (j + 0.5) / seg)), hy * sa, hz * ca * w(math.sin(TAU * (j + 0.5) / seg)))) for j in range(seg)])
        self.loft(pier, barwa, dna=(False, False), neon=neon, kosc=kosc)

    def pudlo(self, c, roz, barwa, f=0.06, obr=(0, 0, 0), neon=False, kosc=None):
        """prostopadłościan ze ściętymi (miękkimi) krawędziami; obr w stopniach XYZ."""
        from mathutils import Euler
        M = Euler([math.radians(a) for a in obr], "XYZ").to_matrix()
        hx, hy, hz = (s / 2 for s in roz)
        f = min(f, hx * 0.9, hy * 0.9, hz * 0.9)

        def pr(x, z):
            return [(x - f, z), (x, z - f), (x, -z + f), (x - f, -z), (-x + f, -z), (-x, -z + f), (-x, z - f), (-x + f, z)]
        if f < 0.01:  # drobiazg: zwykła kostka (12 trójkątów)
            self.loft([[V(c) + M @ V((x, y, z)) for x, z in ((hx, -hz), (hx, hz), (-hx, hz), (-hx, -hz))] for y in (-hy, hy)], barwa, neon=neon, kosc=kosc)
            return
            for y, zn in ((-hy, -1), (hy, 1)):
                self.dodaj([V(c) + M @ V((x, y, z)) for x, z in ((hx, -hz), (hx, hz), (-hx, hz), (-hx, -hz))], [(0, 1, 2), (0, 2, 3)], barwa, neon=neon, kosc=kosc,
                           strona=lambda _, zn=zn: M @ V((0, zn, 0)))
            return
        pier = []
        for y, wc in ((-hy, f), (-hy + f, 0), (hy - f, 0), (hy, f)):
            pier.append([V(c) + M @ V((x, y, z)) for x, z in pr(hx - wc, hz - wc)])
        self.loft(pier, barwa, neon=neon, kosc=kosc)

    def plyta(self, obrys, srodek, u, v, gr, barwa, faza=0.035, neon=False, kosc=None, prosta=False):
        """wytłoczony obrys 2D (u, v) ze ściętą krawędzią; grubość gr wzdłuż u×v."""
        o, u, v = V(srodek), V(u).normalized(), V(v).normalized()
        n = u.cross(v).normalized()
        pole = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(obrys, obrys[1:] + obrys[:1]))
        if pole < 0:
            obrys = obrys[::-1]
        m = len(obrys)
        wsun = []
        for i in range(m):
            a, b, c = V(obrys[i - 1]).to_2d(), V(obrys[i]).to_2d(), V(obrys[(i + 1) % m]).to_2d()
            e1, e2 = (b - a).normalized(), (c - b).normalized()
            n1, n2 = V((-e1.y, e1.x)), V((-e2.y, e2.x))
            s = n1 + n2
            s = s / max(0.5, 1 + n1.dot(n2))
            wsun.append(b + s * faza)
        warstwy = [(wsun, -gr / 2), (obrys, -gr / 2 + faza), (obrys, gr / 2 - faza), (wsun, gr / 2)]
        if prosta:  # bez ścięcia: tylko dwie ściany i bok
            wsun, warstwy = obrys, [(obrys, -gr / 2), (obrys, gr / 2)]
        L = len(warstwy)
        pkt, tri = [], []
        for ob, h in warstwy:
            pkt += [o + u * p[0] + v * p[1] + n * h for p in ob]
        for i in range(L - 1):
            for j in range(m):
                a, b = i * m + j, i * m + (j + 1) % m
                tri += [(a, b, b + m), (a, b + m, a + m)]
        for t in tessellate_polygon([[V((p[0], p[1], 0)) for p in wsun]]):
            tri.append(tuple((L - 1) * m + k for k in t))
            tri.append(tuple(reversed(t)))
        # orientacja: ściany boczne są już przeciwnie do zegara; dna ustawiamy po normalnej
        for i in range(2 * (L - 1) * m, len(tri)):
            a, b, c = tri[i]
            d = (pkt[b] - pkt[a]).cross(pkt[c] - pkt[a]).dot(n)
            if (d > 0) != (a >= (L - 1) * m):
                tri[i] = (a, c, b)
        self.dodaj(pkt, tri, barwa, neon=neon, kosc=kosc, strona=False)

    def siatka_uv(self, f, nu, nv, barwa, strona, neon=False, kosc=None):
        """płat powierzchni f(u, v), u i v od 0 do 1; strona(środek) = kierunek na zewnątrz."""
        pkt = [f(i / nu, k / nv) for k in range(nv + 1) for i in range(nu + 1)]
        tri = []
        for k in range(nv):
            for i in range(nu):
                a = k * (nu + 1) + i
                tri += [(a, a + 1, a + nu + 2), (a, a + nu + 2, a + nu + 1)]
        self.dodaj(pkt, tri, barwa, neon=neon, kosc=kosc, strona=strona)

    def pasek(self, punkty, szer, normalna, barwa, neon=False, kosc=None):
        """cienki płaski pasek widoczny z obu stron (siatka bramki)."""
        P = [V(p) for p in punkty]
        n = V(normalna).normalized()
        L, R = [], []
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            b = n.cross(t).normalized() * szer / 2
            L.append(p + b)
            R.append(p - b)
        m = len(P)
        for znak in (1, -1):
            tri = []
            for i in range(m - 1):
                tri += [(i, m + i, m + i + 1), (i, m + i + 1, i + 1)]
            self.dodaj(L + R, tri, barwa, neon=neon, kosc=kosc, strona=lambda c, z=znak: n * z)

    # ------------------------------------------------------------ zapis
    def siatki(self):
        """[(kosc, neon, wierzchołki int (tysięczne), [(a,b,c,barwa)])] ze wspólnymi wierzchołkami tam, gdzie ma być gładko."""
        grupy = {}
        for klucz, pkt, tri, kol in self.powloki:
            g = grupy.setdefault(klucz, ([], []))
            q = [tuple(int(round(x * 1000)) for x in p) for p in pkt]
            dobre = []
            for t, k in zip(tri, kol):
                a, b, c = (V(q[i]) for i in t)
                n = (b - a).cross(c - a)
                if n.length > 1.0:  # zdegenerowane po zaokrągleniu wypadają
                    dobre.append((t, k, n.normalized()))
            sas = {}
            for t, _, n in dobre:
                for i in t:
                    sas.setdefault(q[i], []).append(n)
            idx = {}
            for t, k, n in dobre:
                w = []
                for i in t:
                    s = V((0, 0, 0))
                    for m in sas[q[i]]:
                        if m.dot(n) > 0.57:
                            s += m
                    s.normalize()
                    kl = (q[i], round(s.x, 1), round(s.y, 1), round(s.z, 1))
                    j = idx.get(kl)
                    if j is None:
                        j = idx[kl] = len(g[0])
                        g[0].append(q[i])
                    w.append(j)
                if len(set(w)) == 3:
                    g[1].append((w[0], w[1], w[2], k))
        return [(kosc, neon, v, t) for (kosc, neon), (v, t) in grupy.items() if t]

    def trojkaty(self):
        return sum(len(t) for *_, t in self.siatki())

    def zapisz(self, podfolder, nazwa, naglowek, dodatkowo=""):
        siatki = self.siatki()
        barwy = []
        for *_, t in siatki:
            for x in t:
                if x[3] not in barwy:
                    barwy.append(x[3])
        out = ["-- Wygenerowane przez Crycket11/modele (%s). Nie poprawiaj ręcznie." % naglowek,
               "return {", "\tbarwy = { %s }," % ", ".join('"%s"' % b for b in barwy)]
        if dodatkowo:
            out.append("\t" + dodatkowo)
        out.append("\tsiatki = {")
        for kosc, neon, v, t in siatki:
            k = 'kosc = "%s", ' % kosc if kosc else ""
            out.append("\t\t{ %sneon = %s, v = { %s }, t = { %s } }," % (
                k, "true" if neon else "false",
                ",".join(str(x) for p in v for x in p),
                ",".join("%d,%d,%d,%d" % (a + 1, b + 1, c + 1, barwy.index(kol) + 1) for a, b, c, kol in t)))
        out += ["\t},", "}", ""]
        d = os.path.join(WYJ, podfolder)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, nazwa + ".luau"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out))
        return sum(len(t) for *_, t in siatki)


def luk(a, b, ugiecie, n=5):
    """punkty łuku od a do b wygiętego o wektor ugiecie."""
    a, b, u = V(a), V(b), V(ugiecie)
    return [a.lerp(b, i / (n - 1)) + u * math.sin(math.pi * i / (n - 1)) for i in range(n)]


def superelipsa(n, a, b, e=2.6, faza=0.0):
    out = []
    for j in range(n):
        t = TAU * (j + faza) / n
        c, s = math.cos(t), math.sin(t)
        out.append((math.copysign(abs(c) ** (2 / e), c) * a, math.copysign(abs(s) ** (2 / e), s) * b))
    return out
