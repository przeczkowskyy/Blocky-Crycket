# -*- coding: utf-8 -*-
"""Klatki pośrednie: nagranie ma średnio 30 klatek na sekundę w nierównych odstępach (16 i 50 ms), film ma 60.
Przepływ optyczny w obie strony (DIS, pół rozdzielczości) i mieszanie z oceną zaufania; gdzie ruch się nie zgadza, zostaje bliższa klatka."""
import cv2
import numpy as np

SK = 0.5
MARG = 13
_dis = None
_siatka = {}


def _d():
    global _dis
    if _dis is None:
        _dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        _dis.setFinestScale(1)
        _dis.setPatchStride(3)
        _dis.setGradientDescentIterations(24)
        _dis.setVariationalRefinementIterations(5)
        _dis.setUseSpatialPropagation(True)
    return _dis


def _kolo(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def siatka(h, w):
    if (h, w) not in _siatka:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        _siatka[(h, w)] = (x, y)
    return _siatka[(h, w)]


def przeplyw(a, b):
    """(ruch a→b, ruch b→a, zaufanie a, zaufanie b, średnia różnica) w pół rozdzielczości."""
    h, w = a.shape[:2]
    m = (int(w * SK), int(h * SK))
    ga = cv2.cvtColor(cv2.resize(a, m, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    gb = cv2.cvtColor(cv2.resize(b, m, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    f = _d().calc(ga, gb, None)
    g = _d().calc(gb, ga, None)
    x, y = siatka(m[1], m[0])

    def zauf(p, q, ia, ib):
        mx, my = x + p[..., 0], y + p[..., 1]
        wr = cv2.remap(q, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        e = np.sqrt(((p + wr) ** 2).sum(-1))
        dl = np.sqrt((p ** 2).sum(-1))
        ibw = cv2.remap(ib, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        r = np.abs(ia.astype(np.float32) - ibw.astype(np.float32))
        z = np.exp(-(e / (1.0 + 0.10 * dl)) ** 2) * np.exp(-(r / 28.0) ** 2)
        poza = (mx < 0) | (mx > m[0] - 1) | (my < 0) | (my > m[1] - 1)
        z[poza] = 0
        return cv2.GaussianBlur(z.astype(np.float32), (0, 0), 1.2)
    za, zb = zauf(f, g, ga, gb), zauf(g, f, gb, ga)
    return f, g, za, zb


def posrednia(a, b, pr, q, prog=0.36):
    """(klatka w chwili q (0…1) między a i b, zaufanie); przy zbyt trudnym ruchu zwraca bliższą klatkę."""
    f, g, za, zb = pr
    q = float(q)
    h, w = a.shape[:2]
    x, y = siatka(f.shape[0], f.shape[1])
    # ruch z chwili q wstecz do a i w przód do b (przybliżenie liniowe)
    fa = -(1 - q) * q * f + q * q * g
    fb = (1 - q) * (1 - q) * f - q * (1 - q) * g

    def waga(p, z):
        return cv2.remap(z, x + p[..., 0], y + p[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    wa, wb = waga(fa, za), waga(fb, zb)
    # „dziury”: duże rozszerzone o szeroki margines, żeby granica nie szła środkiem twarzy; drobne (śnieg, konfetti) o wąski
    zle = cv2.morphologyEx((np.maximum(wa, wb) < 0.45).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    duze = cv2.morphologyEx(zle, cv2.MORPH_OPEN, _kolo(5))
    ufa = 1 - np.maximum(cv2.GaussianBlur(cv2.dilate(duze, _kolo(MARG)).astype(np.float32), (0, 0), 5),
                         cv2.GaussianBlur(cv2.dilate(zle, _kolo(2)).astype(np.float32), (0, 0), 1.5))
    sr = float(ufa.mean())
    bl = a if q < 0.5 else b
    if sr < prog:
        return bl, sr
    X, Y = siatka(h, w)

    def przesun(im, p):
        d = cv2.resize(p, (w, h), interpolation=cv2.INTER_LINEAR)
        return cv2.remap(im, X + d[..., 0] / SK, Y + d[..., 1] / SK, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    pa, pb = (1 - q) * wa + 1e-4, q * wb + 1e-4
    pa = cv2.resize((pa / (pa + pb)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    u = cv2.resize(ufa.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    m = cv2.blendLinear(przesun(a, fa.astype(np.float32)), przesun(b, fb.astype(np.float32)), pa, 1 - pa)
    return cv2.blendLinear(m, bl, u, 1 - u), sr
