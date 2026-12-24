# -*- coding: utf-8 -*-
"""Plan A: Brama w miasteczku nocą — kamienny mur, wielkie wrota z obluzowaną deską, mokry bruk, domy, deszcz, mgła.

Brama stoi w płaszczyźnie y = 0; plac jest po stronie −Y (tam stoi kot), za bramą +Y. Ziemia: z = 0.
Dziura w lewym skrzydle: środek x = DZ[0], szerokość DZ[1], wysokość DZ[2] — zakrywa ją deska na jednym gwoździu.
"""
import math

import bpy
import numpy as np
from mathutils import Euler, Quaternion, Vector

import film as F
import rezyser as R
from film import klocek, obiekt, pusty, rad, siatka

SZER, WYS = 5.6, 5.6                       # światło otworu do nasady łuku; łuk = półkole
PR = SZER / 2
DZ = (-0.467, 0.933, 0.86)                   # dziura: x środka, szerokość, wysokość
RNG = np.random.default_rng(3)


def mat():
    M = {}
    M["mur"] = F.m_tekstura("kamien", "mur2", 0.33, (0.62, 0.66, 0.78), 0.80, (0.35, 0.9), 0.8, 0.05, mokro=0.35, roznica=0.28, nasyc=0.55)
    M["murT"] = F.m_tekstura("kamienT", "mur", 0.35, (0.50, 0.54, 0.66), 0.60, (0.35, 0.9), 0.8, 0.06, mokro=0.3, roznica=0.1, nasyc=0.5)
    M["bruk"] = F.m_tekstura("bruk", "mur2", 0.55, (0.52, 0.56, 0.68), 0.55, (0.05, 0.42), 0.6, 0.03, mokro=0.9, roznica=0.3, nasyc=0.5)
    M["deska"] = F.m_tekstura("deska", "deski", 0.40, (0.62, 0.48, 0.40), 0.75, (0.25, 0.8), 0.9, 0.04, mokro=0.35, roznica=0.22, nasyc=0.75)
    M["zelazo"] = F.m_tekstura("zelazo_br", "metal", 0.7, (0.30, 0.30, 0.34), 0.7, (0.25, 0.75), 0.6, 0.02, metal=0.9, roznica=0.15, nasyc=0.6)
    M["woda"] = F.m_gladki("woda", "05070A", 0.03, 0.0, polysk=1.0)
    M["czern"] = F.m_gladki("czern", "000000", 1.0)
    return M


def _warianty(nazwa, w, g, wys, mat, n=6, faza=0.07):
    """Kilka lekko różnych kamieni do powielania."""
    out = []
    for i in range(n):
        v, f = klocek(w, g, wys, faza, 3)
        k = RNG.normal(0, 1, (4, 3))
        v = v + 0.018 * np.sin(v @ k[:3].T * 3 + k[3])
        out.append(siatka("%s%d" % (nazwa, i), v, f, mat))
    return out


def mur(M, x0=-11.0, x1=11.0, gora=13.0, tyl=True):
    """Mur z osobnych kamieni z otworem łukowym; ciosy łuku wystają przed lico."""
    kol = pusty("mur")
    rz = 0.62
    szab = {w: _warianty("cios%.1f_" % w, w - 0.045, 0.9, rz - 0.045, M["mur"], 4) for w in (0.9, 1.2, 1.5)}
    z = rz / 2
    i = 0
    while z < gora:
        x = x0 + (0.45 if i % 2 else 0)
        while x < x1:
            w = float(RNG.choice([0.9, 1.2, 1.5]))
            cx = x + w / 2
            hr = PR + 0.42
            if z < WYS:
                wolne = abs(cx) - w / 2 > hr - 0.25
            else:
                wolne = math.hypot(max(0, abs(cx) - w / 2 + 0.1), z - WYS) > hr
            if wolne:
                o = obiekt("cios", szab[w][int(RNG.integers(4))], kol, (cx, 0.5 + RNG.normal(0, 0.035), z), tuple(RNG.normal(0, 0.7, 3)))
            x += w
        z += rz
        i += 1
    # ościeża i łuk
    cz = _warianty("osciez", 0.62, 1.25, 0.86, M["mur"], 4, 0.08)
    for s in (1, -1):
        for j in range(int(WYS / 0.9) + 1):
            zz = 0.45 + j * 0.9
            if zz < WYS + 0.2:
                obiekt("osciez", cz[j % 4], kol, (s * (PR + 0.30 + (0.05 if j % 2 else 0)), 0.32, zz), tuple(RNG.normal(0, 0.8, 3)))
    n = 13
    kl = _warianty("klin", 0.74, 1.3, 0.80, M["mur"], 4, 0.08)
    for j in range(n):
        a = math.pi * (j + 0.5) / n
        r = PR + 0.36
        sk = 1.25 if j == n // 2 else 1.0
        obiekt("klin", kl[j % 4], kol, (r * math.cos(a), 0.28 - (0.12 if sk > 1 else 0), WYS + r * math.sin(a)), (0, 90 - math.degrees(a), 0), (sk, 1, sk))
    # ciemny rdzeń muru, żeby nie prześwitywało między ciosami
    rdz = F.m_gladki("rdzen", "0B0C10", 0.95)
    for s in (1, -1):
        obiekt("rdzen", siatka("rdzen", *klocek(abs(x1) - PR - 0.5, 0.5, gora, 0.01, 1), rdz), kol, (s * (PR + 0.5 + (abs(x1) - PR - 0.5) / 2), 0.62, gora / 2))
    obiekt("rdzenG", siatka("rdzenG", *klocek(SZER + 1.4, 0.5, gora - WYS - PR - 0.3, 0.01, 1), rdz), kol, (0, 0.62, (gora + WYS + PR + 0.3) / 2))
    return kol


def wrota(M, dziura=True, lancuchy=True, dol_lan=2.05):
    """Dwa skrzydła na zawiasach (puste obiekty). Zwraca dict: L, P (zawiasy), deska (obluzowana), klodka."""
    W = {}
    n = 6
    sz = PR / n
    for s, nz in ((-1, "L"), (1, "P")):
        zaw = pusty("zawias" + nz, None, (s * PR, 0.35, 0))
        for i in range(n):
            xl = s * PR - s * sz * (i + 0.5)                      # położenie w świecie
            wys = WYS + math.sqrt(max(0.02, PR ** 2 - (abs(xl) + sz * 0.35) ** 2)) - 0.05
            dol = 0.06
            if dziura and nz == "L" and abs(xl - DZ[0]) < DZ[1] / 2 + 0.02:
                dol = DZ[2] + RNG.uniform(-0.02, 0.05)
            v, f = klocek(sz - 0.022, 0.20 + RNG.uniform(-0.01, 0.02), wys - dol, 0.022, 2)
            obiekt("deska", siatka("deska%s%d" % (nz, i), v, f, M["deska"]), zaw, (xl - s * PR, RNG.normal(0, 0.008), (wys + dol) / 2))
            if dziura:                                                # ciemna listwa za szparami, żeby dzień nie prześwitywał
                v, f = klocek(sz + 0.05, 0.03, wys - dol - 0.02, 0.005, 1)
                obiekt("listwa_t", siatka("listwa_t", v, f, M["czern"]), zaw, (xl - s * PR, 0.135, (wys + dol) / 2))
        # okucia: trzy pasy żelaza z gwoździami
        for z in (1.35, 3.4, 5.4):
            v, f = klocek(PR - 0.16, 0.07, 0.30, 0.02, 2)
            obiekt("okucie", siatka("okucie", v, f, M["zelazo"]), zaw, (-s * PR / 2, -0.14, z))
            for i in range(n):
                v, f = F.superel((0.055, 0.05, 0.055), 2, 6)
                obiekt("nit", siatka("nit", v, f, M["zelazo"]), zaw, (-s * sz * (i + 0.5), -0.19, z))
        v, f = F.torus(0.26, 0.04, 32, 10)
        obiekt("kolatka", siatka("kolatka", v, f, M["zelazo"]), zaw, (-s * (PR - 0.42), -0.24, 2.55), (10, 0, 0))
        v, f = F.superel((0.10, 0.06, 0.10), 2, 8)
        obiekt("kolatka2", siatka("kolatka2", v, f, M["zelazo"]), zaw, (-s * (PR - 0.42), -0.19, 2.80))
        W[nz] = zaw
    if dziura:
        # obluzowana deska wisi na jednym gwoździu w górnym rogu; kąt 0 = zakrywa dziurę
        g = pusty("deska_luzna", None, (DZ[0] - DZ[1] / 2 + 0.10, 0.19, DZ[2] + 0.06))
        v, f = klocek(DZ[1] + 0.10, 0.075, DZ[2] + 0.10, 0.02, 3)
        v = v + np.stack([0.012 * np.sin(v[:, 2] * 14 + 1), np.zeros(len(v)), 0.014 * np.sin(v[:, 0] * 17)], 1)
        obiekt("deska_l", siatka("deska_l", v, f, M["deska"]), g, (DZ[1] / 2 - 0.10, 0, -DZ[2] / 2 - 0.02))
        v, f = F.superel((0.04, 0.035, 0.04), 2, 6)
        obiekt("gwozdz", siatka("gwozdz", v, f, M["zelazo"]), g, (0, -0.05, 0))
        W["deska"] = g
        # wnęka za dziurą: czarne pudło bez przedniej ściany (nic nie prześwituje)
        w, h, d = 2.6, 2.2, 3.0
        for poz, r in (((DZ[0], d + 0.45, h / 2), (w, 0.1, h)), ((DZ[0] - w / 2, d / 2 + 0.5, h / 2), (0.1, d, h)), ((DZ[0] + w / 2, d / 2 + 0.5, h / 2), (0.1, d, h)),
                       ((DZ[0], d / 2 + 0.5, h), (w, d, 0.1))):
            obiekt("wneka", siatka("wneka", *klocek(*r, 0.01, 1), M["czern"]), None, poz)
    if lancuchy:
        W["klodka"] = _lancuchy(M, dol_lan)
    return W


def _lancuchy(M, dol=2.05):
    """dol = wysokość niższych końców łańcuchów; wyżej = kłódka nie styka się z głową klęczącej babci."""
    v, f = F.torus(0.13, 0.036, 20, 8, (0.78, 1.25))
    og = siatka("ogniwo", v, f, M["zelazo"])
    kon = [((-PR + 0.15, -0.02, 4.75), (PR - 0.15, -0.02, dol)), ((PR - 0.15, -0.05, 4.75), (-PR + 0.15, -0.05, dol))]
    for a, b in kon:
        a, b = Vector(a), Vector(b)
        dl = (b - a).length
        n = int(dl / 0.235)
        kier = (b - a).normalized()
        q0 = Vector((0, 0, 1)).rotation_difference(kier)
        for i in range(n + 1):
            u = i / n
            p = a.lerp(b, u) + Vector((0, -0.10, -0.28 * 4 * u * (1 - u)))
            obiekt("ogniwo", og, None, p, q0 @ Quaternion((0, 0, 1), rad(45 + (90 if i % 2 else 0) + RNG.normal(0, 8))))
    kl = pusty("klodka", None, (0, -0.24, 3.10 + (dol - 2.05) / 2))
    v, f = klocek(0.72, 0.30, 0.74, 0.09, 4)
    obiekt("klodka_c", siatka("klodka", v, f, M["zelazo"]), kl, (0, 0, -0.45))
    fi = np.linspace(0, math.pi, 16)
    p = np.concatenate([[(0.22, 0, -0.15)], np.stack([0.22 * np.cos(fi), 0 * fi, 0.05 + 0.22 * np.sin(fi)], 1), [(-0.22, 0, -0.15)]])
    v, f = F.rura(p, 0.055, 10)
    obiekt("klodka_k", siatka("klodka_k", v, f, M["zelazo"]), kl)
    v, f = F.superel((0.075, 0.03, 0.10), 2.2, 8)
    obiekt("klodka_d", siatka("klodka_d", v, f, M["czern"]), kl, (0, -0.15, -0.45))
    return kl


def plac(M, y0=-15.0, y1=5.0, x0=-9.5, x1=9.5, kaluze=True):
    """Mokry bruk z osobnych kamieni i tafla wody między nimi (odbija latarnie i błyskawice)."""
    kol = pusty("plac")
    war = []
    for i in range(10):
        v, f = klocek(0.52 + 0.10 * (i % 3), 0.42, 0.30, 0.075, 3)
        k = RNG.normal(0, 1, (4, 3))
        v = v + 0.02 * np.sin(v @ k[:3].T * 4 + k[3])
        war.append((0.50 + 0.10 * (i % 3), siatka("bruk%d" % i, v, f, M["bruk"])))
    y = y0
    r = 0
    while y < y1:
        x = x0 + (0.3 if r % 2 else 0) + RNG.uniform(0, 0.2)
        while x < x1:
            w, me = war[int(RNG.integers(len(war)))]
            zz = -0.15 + 0.022 * math.sin(x * 1.1 + y * 0.7) + 0.016 * math.sin(x * 2.3 - y * 1.9) + RNG.normal(0, 0.006)
            obiekt("bruk", me, kol, (x + w / 2, y + 0.03 * math.sin(x * 2 + r), zz), (RNG.normal(0, 0.9), RNG.normal(0, 0.9), RNG.normal(0, 2.2)))
            x += w + 0.035
        y += 0.435
        r += 1
    v, f = klocek(x1 - x0 + 2, y1 - y0 + 2, 0.1, 0.01, 1)
    obiekt("woda", siatka("woda", v, f, M["woda"]), kol, ((x0 + x1) / 2, (y0 + y1) / 2, -0.118))
    return kol


def dom(M, x, y, kier, w=5.0, h=5.0, g=4.0, okna=2, swiatlo=True, z=0):
    """Krzywy domek z muru pruskiego — tło placu, zwykle nieostre."""
    d = pusty("dom", None, (x, y, z))
    d.rotation_quaternion = Quaternion((0, 0, 1), rad(kier))
    ty = F.m_tekstura("tynk", "tynk", 0.25, (0.62, 0.56, 0.50), 0.62, (0.5, 1), 0.5, 0.03, mokro=0.2, roznica=0.2, nasyc=0.7)
    da = F.m_tekstura("dach", "deski", 0.5, (0.22, 0.17, 0.26), 0.8, (0.2, 0.7), 0.9, 0.05, mokro=0.5, roznica=0.2, nasyc=0.4)
    obiekt("sciana", siatka("sciana", *klocek(w, g, h, 0.06, 2), ty), d, (0, 0, h / 2))
    for bx, bz, bw, bh in ((0, h * 0.5, w + 0.1, 0.22), (0, h - 0.12, w + 0.1, 0.22), (-w / 2 + 0.1, h / 2, 0.24, h), (w / 2 - 0.1, h / 2, 0.24, h), (0, h * 0.75, 0.2, h / 2)):
        obiekt("belka", siatka("belka", *klocek(bw, 0.16, bh, 0.03, 2), M["deska"]), d, (bx, -g / 2 - 0.02, bz))
    v = np.array([(-w / 2 - 0.5, -g / 2 - 0.6, h), (w / 2 + 0.5, -g / 2 - 0.6, h), (w / 2 + 0.5, g / 2 + 0.6, h), (-w / 2 - 0.5, g / 2 + 0.6, h),
                  (-w / 2 - 0.3, 0.2, h + w * 0.62), (w / 2 + 0.3, -0.1, h + w * 0.66)])
    obiekt("dach", siatka("dach", v, [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)], da, False), d)
    obiekt("komin", siatka("komin", *klocek(0.6, 0.6, 1.8, 0.05, 2), M["murT"]), d, (w * 0.25, 0.3, h + w * 0.55))
    ow = F.m_swiatlo("okno_cieple", "FFB45A", 5.0) if swiatlo else F.m_gladki("okno_ciemne", "0A0E16", 0.1, polysk=1)
    for i in range(okna):
        ox = (i - (okna - 1) / 2) * (w / okna)
        for oz in ((h * 0.26, h * 0.75)):
            m = ow if RNG.random() < 0.7 else F.m_gladki("okno_ciemne", "0A0E16", 0.1, polysk=1)
            obiekt("okno", siatka("okno", *klocek(0.75, 0.06, 0.95, 0.02, 1), m), d, (ox, -g / 2 - 0.03, oz))
            for r in ((0.09, 1.15, 0.42, 0), (0.09, 1.15, -0.42, 0), (0.95, 0.09, 0, 0.52), (0.95, 0.09, 0, -0.52), (0.05, 0.95, 0, 0), (0.75, 0.05, 0, 0)):
                obiekt("rama", siatka("rama", *klocek(r[0], 0.12, r[1], 0.015, 1), M["deska"]), d, (ox + r[2], -g / 2 - 0.06, oz + r[3]))
    return d


def beczka(M, x, y, sk=1.0):
    b = pusty("beczka", None, (x, y, 0))
    b.scale = (sk,) * 3
    prof = [(0.0, 0.02), (0.40, 0.02), (0.44, 0.05), (0.52, 0.42), (0.54, 0.62), (0.52, 0.82), (0.44, 1.19), (0.40, 1.22), (0.38, 1.15), (0.0, 1.14)]
    v, f = F.obrotowa(prof, 48, lambda fi, r, z: 1 + 0.018 * abs(math.sin(fi * 8)))
    obiekt("beczka", siatka("beczka", v, f, M["deska"]), b)
    for z, r in ((0.18, 0.485), (0.42, 0.535), (0.82, 0.535), (1.06, 0.485)):
        v, f = F.obrotowa([(r - 0.02, z - 0.045), (r + 0.012, z - 0.045), (r + 0.012, z + 0.045), (r - 0.02, z + 0.045)], 48)
        obiekt("obrecz", siatka("obrecz", v, f, M["zelazo"]), b)
    return b


def skrzynia(M, x, y, kier=0, b=0.95, z=0):
    s = pusty("skrzynia", None, (x, y, z + b / 2))
    s.rotation_quaternion = Quaternion((0, 0, 1), rad(kier))
    obiekt("sk", siatka("sk", *klocek(b * 0.94, b * 0.94, b * 0.94, 0.02, 1), M["deska"]), s)
    for ax in range(3):
        for i in (-1, 1):
            for j in (-1, 1):
                r = [0.12, 0.12, 0.12]
                r[ax] = b
                p = [i * b * 0.45] * 3
                p[(ax + 1) % 3] = i * b * 0.45
                p[(ax + 2) % 3] = j * b * 0.45
                p[ax] = 0
                obiekt("listwa", siatka("listwa", *klocek(*r, 0.02, 1), M["deska"]), s, p)
    return s


def drzewo(x, y, h=9.0, z=0, ziarno=0):
    """Powykręcane nagie drzewo — sylwetka we mgle za bramą."""
    r = np.random.default_rng(ziarno)
    m = F.m_gladki("kora", "1A1614", 0.9, szum_sk=6)
    d = pusty("drzewo", None, (x, y, z))

    def galaz(p, k, dl, gr, gl_):
        pt = [p]
        n = 8
        for i in range(n):
            k = k + r.normal(0, 0.22, 3) + np.array([0, 0, 0.05])
            k /= np.linalg.norm(k)
            pt.append(pt[-1] + k * dl / n)
        obiekt("galaz", siatka("galaz", *F.rura(pt, np.linspace(gr, gr * 0.35, n + 1), 8), m), d)
        if gl_ > 0:
            for _ in range(3):
                i = int(r.integers(3, n))
                kk = k + r.normal(0, 0.9, 3)
                kk[2] = abs(kk[2]) * 0.6
                galaz(pt[i], kk / np.linalg.norm(kk), dl * 0.55, gr * 0.45, gl_ - 1)
    galaz(np.zeros(3), np.array([0.05, 0, 1.0]), h, 0.34, 3)
    return d


# ------------------------------------------------------------------ deszcz, błyskawice
def deszcz(kl0, kl1, srodek=(0, -5, 4.5), rozm=(12, 12, 10), ile=5200, wiatr=(0.10, 0.03), predk=20.0, dl=0.42, gr=0.0055, moc=1.0):
    """Krople jako cienkie smugi spadające w pętli pudełka (bez przeskoku w kadrze: dwie warstwy z pudełkiem na przemian)."""
    m, w, l, out = F._wezly("kropla")
    e = w("BsdfPrincipled", in_Base_Color=(0.75, 0.85, 1, 1), in_Roughness=0.15, in_Alpha=0.55)
    e.inputs["Emission Color"].default_value = (0.55, 0.7, 1, 1)
    e.inputs["Emission Strength"].default_value = 0.16 * moc
    l(e, out)
    ile = int(ile * 0.55)
    H = rozm[2]
    p = RNG.random((ile, 3)) * np.array([rozm[0], rozm[1], 2 * H]) - np.array([rozm[0] / 2, rozm[1] / 2, 0])
    k = np.array([wiatr[0], wiatr[1], -1.0])
    k = k / np.linalg.norm(k)
    pk = np.stack([p, p + k * dl], 1)
    cu = bpy.data.hair_curves.new("deszcz")
    cu.add_curves([2] * ile)
    cu.position_data.foreach_set("vector", pk.astype(np.float32).ravel())
    ra = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")
    ra.data.foreach_set("value", np.tile([gr, gr * 0.4], ile).astype(np.float32))
    cu.materials.append(m)
    for i in range(2):
        o = obiekt("deszcz%d" % i, cu)
        o.cycles.use_motion_blur = False                                 # kropla już jest smugą; rozmycie robiło z deszczu zasłonę
        o.visible_shadow = False
        for kl in range(kl0 - 1, kl1 + 2):
            s = ((kl / R.KL) * predk + i * 2 * H) % (4 * H)              # droga; pudełko ma 2H, dwie sztuki = 4H
            zz = srodek[2] + H - s + 1.0 * H
            o.location = (srodek[0] - k[0] / k[2] * (zz - srodek[2]), srodek[1] - k[1] / k[2] * (zz - srodek[2]), zz - H / 2)
            o.keyframe_insert("location", frame=kl)
        F.liniowo(o)


def rozbryzgi(kl0, kl1, x=(-4, 4), y=(-9, 0), ile=130):
    """Kółka i koronki kropel na bruku: każdy rozbryzg żyje 5 klatek i wyskakuje gdzie indziej."""
    m = F.m_gladki("rozbryzg", "9FB4D8", 0.15, swieci=0.03, przezr=0.5)
    v1, f1 = F.torus(1.0, 0.05, 18, 5)
    v1 = v1[:, [0, 2, 1]]
    v, f = [v1], [tuple(q) for q in f1]
    for i in range(6):
        a = i * math.pi / 3 + 0.3
        q, g = F.superel((0.07, 0.07, 0.16), 2, 4)
        b = sum(len(z) for z in v)
        v.append(q + np.array([0.75 * math.cos(a), 0.75 * math.sin(a), 0.55 + 0.25 * (i % 2)]))
        f += [tuple(int(z) + b for z in w_) for w_ in g]
    me = siatka("rozbryzg", np.concatenate(v), f, m)
    for i in range(ile):
        o = obiekt("rozbryzg", me)
        kl = kl0 - int(RNG.integers(0, 6))
        while kl < kl1 + 6:
            r = RNG.uniform(0.020, 0.045)
            o.location = (RNG.uniform(*x), RNG.uniform(*y), 0.02)
            o.keyframe_insert("location", frame=kl)
            for j, s in enumerate((0.0, 0.5, 0.85, 1.1, 0.0)):
                o.scale = (r * s, r * s, r * s * (1.6 - 0.35 * j))
                o.keyframe_insert("scale", frame=kl + j)
            kl += 5 + int(RNG.integers(0, 4))
        F.schodkowo(o, "location")
        F.liniowo(o, "scale")


def blyskawica(kl0, kl1, t0, moc=9.0, poz=(-6, -10, 16), cel=(0, 0, 3), kolor="BFD4FF", rytm=((0, 1.0), (0.06, 0.15), (0.11, 0.85), (0.2, 0.30), (0.42, 0.06), (0.7, 0.0))):
    """Słońce o ostrym cieniu z dwoma uderzeniami i dogasaniem; t0 w sekundach od początku ujęcia (kl0)."""
    o = R.swiatlo("SUN", poz, cel, 0, kolor, 0.01, nazwa="blyskawica")
    for kl in range(kl0 - 1, kl1 + 2):
        t = (kl - kl0) / R.KL - t0
        e = 0.0
        for (a, va), (b, vb) in zip(rytm, rytm[1:]):
            if a <= t < b:
                e = va + (vb - va) * (t - a) / (b - a)
        o.data.energy = moc * e
        o.data.keyframe_insert("energy", frame=kl)
    F.liniowo(o.data)
    return o


def zygzak(p0=(-3, 16, 22), p1=(2, 16, 5), ziarno=1, moc=60):
    r = np.random.default_rng(ziarno)
    p = [np.array(p0, float)]
    n = 14
    for i in range(n):
        u = (i + 1) / n
        p.append(np.array(p0) * (1 - u) + np.array(p1) * u + np.array([r.normal(0, 0.55), 0, r.normal(0, 0.2)]) * (u < 1))
    m = F.m_swiatlo("zygzak", "DCE8FF", moc)
    o = obiekt("zygzak", siatka("zygzak", *F.rura(p, np.linspace(0.10, 0.03, n + 1), 6), m))
    for _ in range(4):
        i = int(r.integers(3, n - 3))
        q = [p[i]]
        k = np.array([r.choice([-1, 1]) * 0.8, 0, -0.7])
        for j in range(5):
            q.append(q[-1] + k * 0.8 + np.array([r.normal(0, 0.3), 0, r.normal(0, 0.2)]))
        obiekt("zygzak_g", siatka("zygzak_g", *F.rura(q, np.linspace(0.05, 0.01, 6), 5), m), o)
    return o


def widoczny(ob, kl0, kl1, czasy):
    """Obiekt widoczny tylko w podanych przedziałach czasu [(od, do), …] (sekundy)."""
    lista = [ob] + list(ob.children_recursive)
    for kl in range(kl0 - 1, kl1 + 2):
        t = (kl - kl0) / R.KL
        h = not any(a <= t < b for a, b in czasy)
        for o in lista:
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=kl)
