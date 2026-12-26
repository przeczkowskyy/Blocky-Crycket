# -*- coding: utf-8 -*-
"""Podgląd ujęć walki bez Studio: prawdziwe modele z klocków (swiat/test_walki2/dane), klipy, nakładki kości i kamera reklamy (9:16).

    python -B podglad.py out.jpg s_8:lesny_slime s_61:lesny_troll     # plan z sceny.PLANY : potwór -> start, bieg, cios
Podpis nad kadrem mówi, w jakich granicach (piksele 1080 × 1920) mieszczą się kot i potwór; czerwone linie = miejsce na napisy i przyciski TikToka.
"""
import json, math, os, sys
import cv2, numpy as np
DANE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "swiat", "test_walki2", "dane", "")
W, H = 540, 960

def T(x, y, z):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m
def Rx(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[1, 1], m[1, 2], m[2, 1], m[2, 2] = c, -s, s, c; return m
def Ry(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c; return m
def Rz(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0], m[0, 1], m[1, 0], m[1, 1] = c, -s, s, c; return m
def ORI(x, y, z):            # CFrame.fromOrientation
    return Ry(y) @ Rx(x) @ Rz(z)
def LOOK(p, c):
    p, c = np.array(p, float), np.array(c, float); f = c - p; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = r, u, -f, p; return m

def bryla(ks, s):
    """Ściany (listy wierzchołków) bryły o rozmiarze s w jej układzie."""
    x, y, z = [v / 2 for v in s]
    if ks == 3:              # klin: skos od przodu (dół, -Z) do tyłu (góra, +Z)
        a, b, c, d, e, f = (-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z), (x, y, z), (-x, y, z)
        return [[a, b, c, d], [d, c, e, f], [b, a, f, e], [a, d, f], [c, b, e]]
    if ks == 4:              # klin narożny
        a, b, c, d, t = (-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z), (x, y, -z)
        return [[a, b, c, d], [b, a, t], [c, b, t], [d, c, t], [a, d, t]]
    if ks == 2:              # walec wzdłuż X
        n = 12; k = [(math.cos(2 * math.pi * i / n) * y, math.sin(2 * math.pi * i / n) * z) for i in range(n)]
        sc = [[(-x, k[i][0], k[i][1]), (x, k[i][0], k[i][1]), (x, k[(i + 1) % n][0], k[(i + 1) % n][1]), (-x, k[(i + 1) % n][0], k[(i + 1) % n][1])] for i in range(n)]
        for q in (-1, 1):
            for i in range(1, n - 1, 1):
                sc.append([(q * x, k[0][0], k[0][1]), (q * x, k[i][0], k[i][1]), (q * x, k[i + 1][0], k[i + 1][1])][::q])
        return sc
    if ks == 1:              # kula: dwudziestościan z grubsza
        n, m = 8, 5; P = [[(math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n) * x, math.cos(math.pi * j / m) * y, math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n) * z) for i in range(n)] for j in range(m + 1)]
        return [[P[j][i], P[j][(i + 1) % n], P[j + 1][(i + 1) % n], P[j + 1][i]] for j in range(m) for i in range(n)]
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    return [[v[i] for i in q] for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5))]

_m = {}
class Model:
    def __init__(self, klucz, dodatki=()):
        d = json.load(open(DANE + klucz + ".json", encoding="utf-8")); self.d = d
        self.k = d["kosci"]; self.naz = {b[0]: i for i, b in enumerate(self.k)}
        self.hrp = np.array(d["hrp"], float); self.kl = {c["n"]: c for c in d["klipy"]}
        V, F, C = [], [], []        # wierzchołki 4 na ścianę
        for c in list(d["czesci"]) + list(dodatki):
            b = c[0] - 1; sr = np.array(self.k[b][5:8], float)
            M = T(*(np.array(c[3:6], float) - sr)) @ ORI(*c[6:9])
            kol = tuple(int(c[12][i:i + 2], 16) for i in (4, 2, 0)) if len(c) > 12 else (128, 128, 128)
            for s in bryla(c[1], c[9:12]):
                s = (s + [s[-1]] * 4)[:4]
                p = np.c_[np.array(s, float), np.ones(4)] @ M.T
                V.append(p); F.append(b); C.append(kol)
        self.V, self.F, self.C = np.array(V), np.array(F), np.array(C, float)
    def poza(self, klip=None, t=0.0, nakl=None):
        """Ramki kości w układzie modelu (ziemia = 0); nakl = {kość: macierz} mnożone po klipie."""
        tr = {}
        if klip:
            c = self.kl[klip]; f = t * c["fps"]; f = f % c["dl"] if c["petla"] else min(f, c["dl"])
            i = int(f); u = f - i; a = c["klatki"][i]; b = c["klatki"][min(i + 1, len(c["klatki"]) - 1)]
            for j, idx in enumerate(c["kosci"]):
                w = [a[j * 6 + q] + (b[j * 6 + q] - a[j * 6 + q]) * u for q in range(6)]
                tr[idx - 1] = T(*w[:3]) @ ORI(*w[3:])
        R = []
        for i, b in enumerate(self.k):
            r = b[1] - 1; sr = self.hrp if r < 0 else np.array(self.k[r][5:8], float); s = np.array(b[2:5], float)
            baza = T(*self.hrp) if r < 0 else R[r]
            m = tr.get(i, np.eye(4))
            if nakl and b[0] in nakl: m = m @ nakl[b[0]]
            R.append(baza @ T(*(s - sr)) @ m @ T(*(np.array(b[5:8], float) - s)))
        return np.array(R)
def model(k, dod=()):
    if (k, len(dod)) not in _m: _m[(k, len(dod))] = Model(k, dod)
    return _m[(k, len(dod))]

def rzut(kam, fov, P):
    M = np.linalg.inv(kam); q = P @ M.T; f = (H / 2) / math.tan(math.radians(fov / 2)); z = -q[..., 2]
    return np.stack([W / 2 + f * q[..., 0] / np.maximum(z, .05), H / 2 - f * q[..., 1] / np.maximum(z, .05)], -1), z

def tlo(kam, fov):
    im = np.zeros((H, W, 3), np.uint8); im[:] = (232, 180, 96)
    pts = []
    yy, xx = np.mgrid[0:H, 0:W]; f = (H / 2) / math.tan(math.radians(fov / 2))
    d = np.stack([(xx - W / 2) / f, -(yy - H / 2) / f, -np.ones_like(xx, float)], -1) @ kam[:3, :3].T
    p = kam[:3, 3]; t = np.where(d[..., 1] < -1e-4, -p[1] / np.minimum(d[..., 1], -1e-4), 1e9)
    X, Z = p[0] + d[..., 0] * t, p[2] + d[..., 2] * t; r = np.hypot(X, Z); z = t < 400
    im[z] = (150, 225, 170); im[z & (r < 12.5)] = (225, 205, 238); im[z & (r < 8.2)] = (238, 240, 244); im[z & (r < 7.0)] = (70, 214, 246)
    kr = z & (r < 60) & ((np.abs(X - np.round(X / 5) * 5) < .05) | (np.abs(Z - np.round(Z / 5) * 5) < .05)); im[kr] = (im[kr] * .88).astype(np.uint8)
    return im

def obraz(kam, fov, aktorzy, linie=True):
    """aktorzy = [(model, ramki kości, macierz ustawienia)]"""
    im = tlo(kam, fov); PV, Z, C, QZ = [], [], [], []
    for mo, R, U in aktorzy:
        M = np.einsum("ij,njk->nik", U, R)[mo.F]
        P = np.einsum("nij,nkj->nki", M, mo.V)
        sw = np.array([.35, .85, .45]); n = np.cross(P[:, 1, :3] - P[:, 0, :3], P[:, 2, :3] - P[:, 0, :3]); L = np.linalg.norm(n, axis=1) + 1e-9; n /= L[:, None]
        q, z = rzut(kam, fov, P)
        a = q[:, 1] - q[:, 0]; b = q[:, 2] - q[:, 0]
        ok = (z.min(1) > .1)
        srod = P[..., :3].mean(1); widok = kam[:3, 3] - srod; przod = (n * widok).sum(1)
        n = np.where(przod[:, None] < 0, -n, n)
        j = .62 + .38 * np.clip(n @ (sw / np.linalg.norm(sw)), -.4, 1)
        PV.append(q[ok]); QZ.append(z[ok]); Z.append(z.mean(1)[ok]); C.append((mo.C * j[:, None]).clip(0, 255)[ok])
    if PV:
        PV, C = np.concatenate(PV), np.concatenate(C); Q = np.concatenate(QZ)
        buf = np.zeros((H, W), np.float64)                     # bufor głębi: 1/z (większe = bliżej)
        for i in np.argsort(Q.mean(1)):
            p, w = PV[i], 1.0 / Q[i]
            x0, y0, x1, y1 = int(max(0, p[:, 0].min())), int(max(0, p[:, 1].min())), int(min(W - 1, p[:, 0].max() + 1)), int(min(H - 1, p[:, 1].max() + 1))
            if x1 <= x0 or y1 <= y0: continue
            M3 = np.c_[p[:3], np.ones(3)]
            if abs(np.linalg.det(M3)) < 1e-6: M3 = np.c_[p[1:4], np.ones(3)]; w = w[1:4]
            else: w = w[:3]
            if abs(np.linalg.det(M3)) < 1e-6: continue
            k = np.linalg.solve(M3, w)
            m = np.zeros((y1 - y0 + 1, x1 - x0 + 1), np.uint8)
            cv2.fillConvexPoly(m, cv2.convexHull(((p - [x0, y0]) * 16).astype(np.int32)), 1, cv2.LINE_8, 4)
            yy, xx = np.nonzero(m)
            if not len(yy): continue
            g = k[0] * (xx + x0 + .5) + k[1] * (yy + y0 + .5) + k[2] + 1e-7
            ok = g > buf[yy + y0, xx + x0]
            buf[yy[ok] + y0, xx[ok] + x0] = g[ok]; im[yy[ok] + y0, xx[ok] + x0] = C[i]
    if linie:
        for y in (130, 1475, 1550): cv2.line(im, (0, y // 2), (W, y // 2), (60, 60, 255), 1)
        cv2.line(im, (470, 450), (470, 800), (60, 60, 255), 1)
    return im

def ZIEMIA(x, z, na=(1, 0)):   # postać na ziemi w (x, z), przodem w kierunku na=(dx, dz)
    return LOOK((x, 0, z), (x + na[0], 0, z + na[1]))
def ramka(mo, R, U, kam, fov):
    P = np.einsum("nij,nkj->nki", np.einsum("ij,njk->nik", U, R)[mo.F], mo.V); q, z = rzut(kam, fov, P)
    return [int(v * 2) for v in (q[..., 0].min(), q[..., 1].min(), q[..., 0].max(), q[..., 1].max())]
def opis(im, t, y=20):
    cv2.rectangle(im, (0, y - 16), (W, y + 6), (0, 0, 0), -1); cv2.putText(im, t, (4, y), cv2.FONT_HERSHEY_SIMPLEX, .45, (0, 255, 255), 1, cv2.LINE_AA)
def arkusz(plik, kl, K, szer=None):
    if szer: kl = [cv2.resize(k, (szer, int(szer * k.shape[0] / k.shape[1])), interpolation=cv2.INTER_AREA) for k in kl]
    while len(kl) % K: kl.append(np.zeros_like(kl[0]))
    cv2.imwrite(plik, np.vstack([np.hstack(kl[i:i + K]) for i in range(0, len(kl), K)]), [cv2.IMWRITE_JPEG_QUALITY, 86])


# ---------------------------------------------------------------- plan kamery z sceny.py: start, bieg i cios
WYS = {"lesny_slime": 3.4, "cierniowy_wilk": 4.4, "lesny_troll": 10.0, "straznik_lasu": 14.55}


def plan(nazwa, wrog, S=9.5):
    import sceny
    u = sceny.PLANY[nazwa]["gracz"][0]
    kot, w, hw = model("kot_wojownik"), model(wrog), WYS[wrog]
    liczba = lambda v: np.array([q[0] * S + q[1] * 4.0 + q[2] * hw + q[3] for q in v])
    sl = (u.get("sledz") or [0, 0, 0])[1:3]
    doskok = S / 2 - {"lesny_slime": 3.55}.get(wrog, 4.15)                     # tu stoi kot w chwili ciosu
    kadry = []
    for faza, x, klip, t, kw, tw, q in (("start", -S / 2, "idle_miecz", .4, "idle", .4, 0), ("bieg", (doskok - S / 2) / 2, "atak", .15, "idle", .7, .16), ("cios", doskok, "atak", .36, "trafienie", .12, .57)):
        p0, c0 = liczba(u["p0"]), liczba(u["c0"])
        p1, c1 = liczba(u.get("p1", u["p0"])), liczba(u.get("c1", u["c0"]))
        dx = np.array([x + S / 2, 0, 0])
        K, fov = LOOK(p0 + (p1 - p0) * q + dx * sl[0], c0 + (c1 - c0) * q + dx * sl[1]), u["fov"][0] + (u["fov"][-1] - u["fov"][0]) * q
        a, A = kot.poza(klip, t), ZIEMIA(x, 0)
        b, B = w.poza(kw, tw), ZIEMIA(S / 2, 0, (-1, 0))
        im = obraz(K, fov, [(kot, a, A), (w, b, B)])
        r1, r2 = ramka(kot, a, A, K, fov), ramka(w, b, B, K, fov)
        opis(im, "%s %s: kot x%d-%d y%d-%d, potwor x%d-%d y%d-%d%s" % (nazwa, faza, r1[0], r1[2], r1[1], r1[3], r2[0], r2[2], r2[1], r2[3], "" if min(r1[0], r2[0]) >= 0 and max(r1[2], r2[2]) <= 1080 else "  POZA KADREM"))
        kadry.append(im)
    return kadry


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    kadry = [k for x in sys.argv[2:] for k in plan(*x.split(":"))]
    arkusz(sys.argv[1], kadry, 6, 270)
