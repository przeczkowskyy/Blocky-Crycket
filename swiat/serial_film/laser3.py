# -*- coding: utf-8 -*-
"""Rekwizyty krótkiego filmu o dwóch światach (odcinekk3.py): koci superbohater (peleryna, maska, znak łapy), działo laserowe z dźwignią, wiązka, fala uderzenia,
pęknięcia planety, rozpad mieszkańców na świecące klocki i planeta z klocków, która rozchodzi się w pustkę albo krąży jako pierścień wokół tej, która została.

Peleryna to płótno liczone klatka po klatce (więzy długości, wiatr, zderzenia z ciałem) i zapisane jako kształty siatki, więc działa z rozmyciem ruchu.
Pęknięcia i fala to siatki z atrybutem `u` (droga od początku 0..1): materiał odsłania je i studzi, bez zmiany geometrii."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import film as F
import kot as C
import planety as L
import rekwizyty2 as K2
import rezyser as R
from film import gl, klocek, obiekt, odc, pusty, rad, siatka, superel

Q, X, Y, Z = L.Q, L.X, L.Y, L.Z
LAS, BIEL = "2FB4FF", "EAF8FF"                    # kolor lasera i jego gorącego środka
ZAR, ZAR2, ZLOTO = "FF5A1C", "FFD48A", "FFC27C"   # ogień między światami i dogasające klocki
TR = (-4.5, -40.0)                                # tu bije laser: podwórko ich planety, za horyzontem


# ------------------------------------------------------------------ znak łapy
def _lapka(w, l, zr, srodek=(0, 0), sk=1.0, wy=0):
    """Maska 0..1 w kształcie kociej łapy, liczona z dwóch pierwszych współrzędnych wektora `zr`."""
    akt = None
    for cx, cy, rx, ry in ((0, -0.22, 0.34, 0.27), (-0.40, 0.11, 0.125, 0.165), (-0.145, 0.36, 0.13, 0.175), (0.145, 0.36, 0.13, 0.175), (0.40, 0.11, 0.125, 0.165)):
        a = w("VectorMath", operation="SUBTRACT", in_1=(srodek[0] + cx * sk, srodek[1] + cy * sk, 0))
        l(zr, a, wy, 0)
        b = w("VectorMath", operation="MULTIPLY", in_1=(1 / (rx * sk), 1 / (ry * sk), 0))
        l(a, b, 0, 0)
        d = w("VectorMath", operation="LENGTH")
        l(b, d, 0, 0)
        m = w("MapRange", in_1=1.05, in_2=0.95, in_3=0.0, in_4=1.0)
        l(d, m, "Value", 0)
        if akt is None:
            akt = m
        else:
            x = w("Math", operation="MAXIMUM")
            l(akt, x, 0, 0), l(m, x, 0, 1)
            akt = x
    return akt


# ------------------------------------------------------------------ peleryna
def _m_peleryna(srodek, sk):
    m, w, l, out = F._wezly("peleryna")
    at = w("Attribute", attribute_name="wz")
    ma = _lapka(w, l, at, srodek, sk, "Vector")
    ko = w("Mix", data_type="RGBA")
    ko.inputs[6].default_value, ko.inputs[7].default_value = F.hex_("D4121D", 1), F.hex_("FFC52E", 1)
    l(ma, ko, 0, 0)
    ge = w("NewGeometry")
    sp = w("Mix", data_type="RGBA")
    sp.inputs[7].default_value = F.hex_("A80F1C", 1)
    l(ge, sp, "Backfacing", 0), l(ko, sp, 2, 6)
    n = w("TexNoise", in_Scale=90.0, in_Detail=2.0)
    l(at, n, "Vector", "Vector")
    b = w("Bump", in_Strength=0.18, in_Distance=0.01)
    l(n, b, 0, "Height")
    p = w("BsdfPrincipled", in_Roughness=0.62, in_Sheen_Weight=0.35)
    l(sp, p, 2, "Base Color"), l(b, p, 0, "Normal")
    t, mx = w("BsdfTranslucent"), w("MixShader", in_0=0.28)
    l(sp, t, 2, "Color"), l(p, mx, 0, 1), l(t, mx, 0, 2), l(mx, out)
    return m


class Peleryna:
    """Płótno przypięte do kołnierza z tyłu. `krok` woła się w kolejnych klatkach po ustawieniu pozy, `zapisz` na końcu ujęcia."""

    def __init__(s, K, dl=1.42, gora=1.18, dol=2.05, nx=15, nz=17, graw=8.0, wiatr=None, podloga=None, opor=2.2):
        s.K, s.nx, s.nz, s.graw, s.wiatr, s.podloga, s.opor = K, nx, nz, graw, wiatr or (lambda t: (0, 0, 0)), podloga, opor
        sk = K["skala"]
        s.sk = sk
        fi = np.radians(np.linspace(-68, 68, nx))
        s.kot = np.stack([0.61 * np.sin(fi), 0.05 + 0.50 * np.cos(fi), 0.86 - 0.02 * np.cos(fi)], 1)
        w = np.linspace(0, 1, nz)
        s.szer = gora + (dol - gora) * w ** 0.8                                   # szerokość w układzie postaci, od kołnierza do rąbka
        s.Lh = sk * s.szer / (nx - 1)
        s.Lv = sk * dl / (nz - 1)
        s.wz = np.stack([np.outer(s.szer / 2, np.linspace(1, -1, nx)).ravel(), np.repeat(-w * dl, nx), np.zeros(nx * nz)], 1)       # od tyłu lewa strona wzoru = prawa strona kota
        s.x = s.xp = s.kot0 = None
        s.kl, s.dod = {}, []                                                      # dod = [(a, b, promień)]: odcinki w świecie, na które płótno nie wchodzi

    def _bryly(s):
        B = s.K["B"]
        b = [(B["tulow"], "el", ((0, 0, 0.42), (0.68, 0.51, 0.56), 3.2)), (B["biodra"], "el", ((0, 0, -0.02), (0.70, 0.54, 0.42), 3.0)),
             (B["glowa"], "el", ((0, 0, 0.72), (C.GW + 0.09, C.GD + 0.09, C.GH + 0.06), 4.0))]
        b += [(o, "ka", ((0, 0, 0), (0, 0.34, 0), 0.20 + 0.012 * i)) for i, o in enumerate(B["ogon"])]
        for q in "LP":
            b += [(B["ramie" + q], "ka", ((0, 0, 0.02), (0, 0, -0.48), 0.28)), (B["udo" + q], "ka", ((0, 0, 0), (0, 0, -0.36), 0.29)), (B["lydka" + q], "ka", ((0, 0, 0), (0, 0, -0.32), 0.27))]
        jed = np.eye(4)
        return [(np.array(o.matrix_world), np.array(o.matrix_world.inverted()), t, par) for o, t, par in b] + [(jed, jed, "ka", q) for q in s.dod]

    def _zderz(s, x, br):
        for M, Mi, typ, par in br:
            q = x @ Mi[:3, :3].T + Mi[:3, 3]
            if typ == "el":
                c, r, n = np.array(par[0]), np.array(par[1]), par[2]
                f = (np.abs((q - c) / r) ** n).sum(1) ** (1 / n)
                w = f < 1
                if not w.any():
                    continue
                q[w] = c + (q[w] - c) / np.maximum(f[w, None], 1e-3)
            else:
                a, b, r = np.array(par[0]), np.array(par[1]), par[2]
                ab = b - a
                p = a + np.clip((q - a) @ ab / (ab @ ab), 0, 1)[:, None] * ab
                e = q - p
                d = np.linalg.norm(e, axis=1)
                w = d < r
                if not w.any():
                    continue
                q[w] = p[w] + e[w] / np.maximum(d[w, None], 1e-6) * r
            x = np.where(w[:, None], q @ M[:3, :3].T + M[:3, 3], x)
        if s.podloga is not None:
            x[:, 2] = np.maximum(x[:, 2], s.podloga + 0.03)
        return x

    def _wiezy(s, x, ile):
        g = x.reshape(s.nz, s.nx, 3)

        def para(a, b, d0, k=1.0):
            d = b - a
            n = np.linalg.norm(d, axis=-1, keepdims=True) + 1e-9
            p = d * (0.5 * k * (1 - d0 / n))
            a += p
            b -= p
        Lh = s.Lh[:, None, None]
        Ld = np.sqrt((0.5 * (s.Lh[1:] + s.Lh[:-1])) ** 2 + s.Lv ** 2)[:, None, None]
        for _ in range(ile):
            for q in (0, 1):
                n = (s.nx - q) // 2
                para(g[:, q:q + 2 * n:2], g[:, q + 1:q + 2 * n:2], Lh)
            for q in (0, 1):
                n = (s.nz - q) // 2
                para(g[q:q + 2 * n:2], g[q + 1:q + 2 * n:2], s.Lv)
            for q in (0, 1):
                n = (s.nz - q) // 2
                d = Ld[q:q + 2 * n:2]
                for a, b in ((slice(0, -1), slice(1, None)), (slice(1, None), slice(0, -1))):
                    para(g[q:q + 2 * n:2, a], g[q + 1:q + 2 * n:2, b], d, 0.35)
            para(g[:-2], g[2:], 2 * s.Lv, 0.10)
            para(g[:, :-2], g[:, 2:], 2 * Lh, 0.05)
            g[0] = s._kot
        return x

    def krok(s, kl, t, pod=5, dt=1 / 24):
        bpy.context.view_layer.update()
        M = np.array(s.K["B"]["tulow"].matrix_world)
        kot = s.kot @ M[:3, :3].T + M[:3, 3]
        br = s._bryly()
        if s.x is None:
            d, t_ = -M[:3, 2] / np.linalg.norm(M[:3, 2]), M[:3, 1] / np.linalg.norm(M[:3, 1])
            i = np.arange(s.nz)[:, None, None] * s.Lv
            s.x = (kot[None] + i * (0.93 * d + 0.36 * t_)).reshape(-1, 3)
            s.xp, s.kot0 = s.x.copy(), kot
            for _ in range(70):
                s._krok(kot, kot, br, t, 1, dt / 2)
        s._krok(s.kot0, kot, br, t, pod, dt / pod)
        s.kot0 = kot
        s.kl[kl] = s.x.copy()

    def _krok(s, k0, k1, br, t, pod, h):
        for i in range(pod):
            s._kot = k0 + (k1 - k0) * (i + 1) / pod
            v = (s.x - s.xp) / h * 0.992
            g = s.x.reshape(s.nz, s.nx, 3)
            n = np.cross(np.gradient(g, axis=1), np.gradient(g, axis=0)).reshape(-1, 3)
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
            rel = np.asarray(s.wiatr(t), float) - v
            a = np.array([0, 0, -s.graw]) + s.opor * n * (rel * n).sum(1, keepdims=True) + 0.25 * s.opor * rel
            xn = s.x + v * h + a * h * h
            s.xp, xs = s.x, xn
            xs = s._wiezy(xs, 12)
            xs = s._zderz(xs, br)
            xs.reshape(s.nz, s.nx, 3)[0] = s._kot
            d = xs - s.xp                                                              # bez szarpnięć: najwyżej 14 jednostek na sekundę
            u = np.linalg.norm(d, axis=1, keepdims=True)
            s.x = s.xp + d * np.minimum(1, 14 * h / np.maximum(u, 1e-9))

    def zapisz(s, N, srodek=(0, -0.72), znak=0.62):
        kk = [k for k in range(0, N + 2) if k in s.kl]
        i = np.arange(s.nx * s.nz).reshape(s.nz, s.nx)
        f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
        me = siatka("peleryna", s.kl[kk[0]], f, _m_peleryna(srodek, znak))
        me.attributes.new("wz", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", s.wz.astype(np.float32).ravel())
        o = obiekt(s.K["imie"] + "_peleryna", me)
        ksztalty(o, {k: s.kl[k] for k in kk})
        su = o.modifiers.new("gladko", "SUBSURF")
        su.levels = su.render_levels = 2
        s.ob = o
        return o


def ksztalty(o, kl):
    """Kształt siatki w kolejnych klatkach: klucze z wagą trójkątną (między klatkami przejście liniowe, więc rozmycie ruchu działa)."""
    o.shape_key_add(name="b")
    k = sorted(kl)
    for i, q in enumerate(k):
        b = o.shape_key_add(name="k%d" % q)
        b.data.foreach_set("co", np.asarray(kl[q], np.float32).ravel())
        for j, v in ((i - 1, 0.0), (i, 1.0), (i + 1, 0.0)):
            if 0 <= j < len(k):
                b.value = v
                b.keyframe_insert("value", frame=k[j])
    F._interp(o.data.shape_keys, "LINEAR")


# ------------------------------------------------------------------ bohater i mieszkanka
def _maska_oczu(K):
    """Czarna maska superbohatera: dwie obręcze wokół oczu, złączone nad nosem; leży na futrze głowy."""
    a0, b0 = C.OKO["a"] * 1.03, C.OKO["b"] * 1.03
    n, m = 72, 9
    fi = np.linspace(0, 2 * math.pi, n, endpoint=False)

    def y(x, z):
        r = np.abs(x / C.GW) ** 4.6 + np.abs(z / C.GH) ** 4.6
        return -C.GD * np.maximum(0.05, 1 - r) ** (1 / 4.6) - 0.052
    v, f = [], []
    for zn in (1, -1):
        c, s = np.cos(fi), np.sin(fi)
        a = np.where(c < 0, 0.54, 0.415)                                                 # w stronę nosa szerzej (złączenie), ku skroni szpic
        b = np.where(s > 0, 0.355, 0.310)
        r = 1 / np.sqrt((c / a) ** 2 + (s / b) ** 2)
        r = np.where(c < -1e-6, np.minimum(r, C.OKO["x"] / np.maximum(-c, 1e-6)), r)
        r = r * (1 + 0.07 * np.exp(-((fi - rad(33)) / 0.20) ** 2))                       # zadarty róg na skroni
        p1 = np.stack([c * a0, s * b0], 1)
        p2 = np.stack([c * r, s * r], 1)
        baza = len(v) * n * (m + 1) if v else 0
        kol = []
        for j in range(m + 1):
            u = j / m
            p = p1 + (p2 - p1) * u
            x, z = zn * (C.OKO["x"] + p[:, 0]), C.OKO["z"] + p[:, 1]
            wyp = 0.020 * math.sin(math.pi * min(1, max(0, u))) - 0.045 * (u > 0.999) - 0.030 * (u < 0.001)     # brzegi chowają się w futrze
            kol.append(np.stack([x, y(x, z) - wyp, z], 1))
        v.append(np.concatenate(kol))
        for j in range(m):
            for i in range(n):
                q = (baza + j * n + i, baza + j * n + (i + 1) % n, baza + (j + 1) * n + (i + 1) % n, baza + (j + 1) * n + i)
                f.append(q if zn > 0 else q[::-1])
    mat = F.m_gladki("maska_boh", "14141C", 0.42, puch=0.25)
    return obiekt(K["imie"] + "_maskaB", siatka("maska_boh", np.concatenate(v), f, mat), K["B"]["glowa"], (0, 0, 0.72))


def bohater(imie="bohater", gest=1.2, sk=0.8):
    """Szaroniebieski kot w pelerynie. Peleryna: K["pel"] = Peleryna(K, …), potem w `po` K["pel"].krok(kl, t) i na końcu K["pel"].zapisz(N)."""
    K = C.zbuduj(imie, "bohater", sk, "crycket", gest)
    K2.usmiech(K, smutek=True)
    B = K["B"]
    for o in B["szalik"][0].children_recursive:                                          # zwój szalika = kołnierz peleryny, bez luźnego końca
        o.hide_render = True
    _maska_oczu(K)
    # znak na piersi: żółty krążek z czerwoną łapą
    m, w, l, out = F._wezly("znak_boh")
    ko = w("TexCoord")
    ma = _lapka(w, l, ko, (0, 0.01), 0.27, "Object")
    mx = w("Mix", data_type="RGBA")
    mx.inputs[6].default_value, mx.inputs[7].default_value = F.hex_("FFC52E", 1), F.hex_("D4121D", 1)
    p = w("BsdfPrincipled", in_Roughness=0.4, in_Coat_Weight=0.4)
    l(ma, mx, 0, 0), l(mx, p, 2, "Base Color"), l(p, out)
    v, f = F.obrotowa([(0.0, 0.030), (0.17, 0.028), (0.205, 0.016), (0.215, 0.0), (0.20, -0.03)], 48)
    obiekt(imie + "_znak", siatka("znak", v, f, m), B["tulow"], (0, -0.475, 0.40), (90, 0, 0))
    # pas
    v, f = F.obrotowa([(0.645, -0.075), (0.675, -0.055), (0.675, 0.055), (0.645, 0.075)], 60)
    v = np.stack([np.sign(v[:, 0]) * np.abs(v[:, 0]) ** 0.75 * 0.885, np.sign(v[:, 1]) * np.abs(v[:, 1]) ** 0.75 * 0.69, v[:, 2]], 1)             # przylega do spodenek (0,615 × 0,466)
    zl = F.m_gladki("pas_boh", "FFC52E", 0.35, polysk=0.5)
    obiekt(imie + "_pas", siatka("pas_boh", v, f, zl), B["biodra"], (0, 0, 0.17))
    obiekt(imie + "_klamra", siatka("klamra", *klocek(0.24, 0.08, 0.20, 0.03, 2), F.m_gladki("klamra", "D4121D", 0.35, polysk=0.6)), B["biodra"], (0, -0.525, 0.17))
    return K


def ona(imie="ona", gest=1.2, sk=0.78):
    """Biała kotka w sukience, jedna z mieszkanek drugiej planety."""
    K = C.zbuduj(imie, "ona", sk, "sukienka", gest)
    K2.usmiech(K, smutek=True)
    return K


# ------------------------------------------------------------------ poświaty
def plonaca_atmosfera(Pl, kolor="FF4A0A", z0=34.0, z1=128.0, moc=0.8):
    """Otoczka planety (planety.atmosfera) od strony styku światów (|z| świata małe) płonie: niebieska poświata dodana do lawy daje blady róż."""
    m = bpy.data.materials["atmosfera_" + Pl["pow"].name]
    t = m.node_tree
    e = next(n for n in t.nodes if n.type == "EMISSION")
    nieb, si = tuple(e.inputs["Color"].default_value), e.inputs["Strength"].links[0].from_socket
    g, s, a, r, k, x = (t.nodes.new("ShaderNode" + n) for n in ("NewGeometry", "SeparateXYZ", "Math", "MapRange", "Mix", "Math"))
    a.operation, r.interpolation_type, k.data_type, x.operation = "ABSOLUTE", "SMOOTHSTEP", "RGBA", "MULTIPLY"
    for n, u in zip((1, 2, 3, 4), (z0, z1, 1.0, 0.0)):
        r.inputs[n].default_value = u
    k.inputs[6].default_value, k.inputs[7].default_value = nieb, F.hex_(kolor, 1)
    t.links.new(g.outputs["Position"], s.inputs[0]), t.links.new(s.outputs[2], a.inputs[0]), t.links.new(a.outputs[0], r.inputs[0])
    t.links.new(r.outputs[0], k.inputs[0]), t.links.new(k.outputs[2], e.inputs["Color"])
    mr = t.nodes.new("ShaderNodeMapRange")                                          # ognista część świeci słabiej, żeby lawa pod nią została czytelna
    mr.inputs[3].default_value, mr.inputs[4].default_value = 1.0, moc
    t.links.new(r.outputs[0], mr.inputs[0]), t.links.new(si, x.inputs[0]), t.links.new(mr.outputs[0], x.inputs[1])
    t.links.new(x.outputs[0], e.inputs["Strength"])


def m_halo(nazwa, kolor, moc, potega=2.6):
    """Dodawana poświata bryły: najjaśniejsza tam, gdzie patrzymy prosto na nią, zero na krawędzi. Siła w węźle Value (klucze)."""
    m, w, l, out = F._wezly(nazwa)
    lw = w("LayerWeight", in_Blend=0.5)
    o = w("Math", operation="SUBTRACT", in_0=1.0)
    l(lw, o, "Facing", 1)
    p = w("Math", operation="POWER", in_1=potega)
    l(o, p, 0, 0)
    si = w("Value")
    si.outputs[0].default_value = moc
    s = w("Math", operation="MULTIPLY")
    l(p, s, 0, 0), l(si, s, 0, 1)
    e, t, a = w("Emission", in_Color=F.hex_(kolor, 1)), w("BsdfTransparent"), w("AddShader")
    l(s, e, 0, "Strength"), l(t, a, 0, 0), l(e, a, 0, 1), l(a, out)
    m["_"] = 1
    return m, si


def poswiata(poz, r, kolor=ZAR, moc=1.6, kolor2=ZAR2, potega=4.0, do=None):
    """Okrągła miękka łuna (dysk) zwrócona do punktu `do`; zwraca (obiekt, węzeł siły)."""
    m, w, l, out = F._wezly("luna")
    ko, dl = w("TexCoord"), w("VectorMath", operation="LENGTH")
    l(ko, dl, "Object", 0)
    u = w("MapRange", in_1=0.0, in_2=1.0, in_3=1.0, in_4=0.0)
    l(dl, u, "Value", 0)
    k = w("Mix", data_type="RGBA")
    k.inputs[6].default_value, k.inputs[7].default_value = F.hex_(kolor, 1), F.hex_(kolor2, 1)
    pk = w("Math", operation="POWER", in_1=6.0)
    l(u, pk), l(pk, k, 0, 0)
    p = w("Math", operation="POWER", in_1=potega)
    l(u, p)
    si = w("Value")
    si.outputs[0].default_value = moc
    s = w("Math", operation="MULTIPLY")
    l(p, s, 0, 0), l(si, s, 0, 1)
    e, t, a = w("Emission"), w("BsdfTransparent"), w("AddShader")
    l(k, e, 2, "Color"), l(s, e, 0, "Strength"), l(t, a, 0, 0), l(e, a, 0, 1), l(a, out)
    v, f = F.obrotowa([(0.0, 0.0), (1.0, 0.0)], 72)
    o = obiekt("luna", siatka("luna", v, f, m), None, poz, None, r)
    o.rotation_quaternion = (Vector(do or (poz[0], poz[1] - 1, poz[2])) - Vector(poz)).to_track_quat("Z", "Y")
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o, si


def wartosc(si, kl, u):
    si.outputs[0].default_value = u
    si.outputs[0].keyframe_insert("default_value", frame=kl)


# ------------------------------------------------------------------ wiązka
def wiazka(r0, r1, halo=3.6):
    """Wiązka od zera do z = 1 (długość w skali); przy lufie r0, przy planecie r1: z daleka ma być widoczna. Zwraca słownik z węzłem siły poświaty."""
    k = pusty("wiazka")
    v, f = F.obrotowa([(r0, 0.0), (r0 + (r1 - r0) * 0.5, 0.5), (r1, 1.0)], 20)
    o = obiekt("wiazka_r", siatka("wiazka_r", v, f, F.m_swiatlo("wiazka", BIEL, 11.0)), k)
    m, si = m_halo("wiazka_h", LAS, 2.4, 2.2)
    v, f = F.obrotowa([(r0 * halo, 0.0), ((r0 + (r1 - r0) * 0.5) * halo, 0.5), (r1 * halo, 1.0)], 32)
    h = obiekt("wiazka_h", siatka("wiazka_h", v, f, m), k)
    for q in (o, h):
        q.visible_shadow = q.visible_diffuse = q.visible_glossy = False
    v, f = superel((1, 1, 1), 2, 16)
    m2, s2 = m_halo("trafienie_h", "FF9A4C", 5.0, 3.0)
    t = obiekt("trafienie", siatka("trafienie", v, f, m2), None, (0, 0, 0), None, r1 * 7.0)
    t.visible_shadow = t.visible_diffuse = t.visible_glossy = False
    return dict(k=k, si=si, traf=t, s2=s2, r=r1 * 7.0)


def wiazka_klatka(W, kl, a, b, moc=1.0, do=1.0, traf=None):
    """do = jak daleko dobiegło czoło wiązki (0 = jeszcze nie strzela); traf = promień kuli światła w miejscu trafienia."""
    a, b = Vector(a), Vector(b)
    W["k"].location = a
    W["k"].rotation_quaternion = Vector((0, 0, 1)).rotation_difference((b - a).normalized())
    W["k"].scale = (1, 1, (b - a).length * do) if do > 0 else (1e-4,) * 3
    F.nagraj(W["k"], kl, sk=True)
    W["traf"].location = b
    W["traf"].scale = (max(1e-4, W["r"] * (0.9 + 0.12 * moc) if traf is None else traf),) * 3
    F.nagraj(W["traf"], kl, rot=False, sk=True)
    wartosc(W["si"], kl, 2.4 * moc), wartosc(W["s2"], kl, 5.0 * moc)


def moc_klatka(mat, kl, moc):
    """Klucz jasności materiału z F.m_swiatlo (pierścienie i wylot działa: ładuje się, świeci, gaśnie)."""
    e = next(n for n in mat.node_tree.nodes if n.type == "EMISSION").inputs["Strength"]
    e.default_value = moc
    e.keyframe_insert("default_value", frame=kl)


# ------------------------------------------------------------------ ślady na planecie
def _wys(x, y, ziarno=4):
    """Wysokość lądu (piętra gór, w modelu planety) pod punktami podwórka."""
    d = 1.0 / L.KRATKA
    a, b = (np.floor((np.asarray(q) / (L.P * L.SKALA) + 1) / (2 * d)) + 0.5 for q in (x, y))
    naj = np.zeros(len(a))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            c = np.stack([(a + i) * 2 * d - 1, (b + j) * 2 * d - 1, np.ones(len(a))], 1)
            r = np.hypot(c[:, 0], c[:, 1])
            w = L._szum(c / np.linalg.norm(c, axis=1, keepdims=True), ziarno) + np.clip(1.15 - r / 0.34, 0, 1) * 0.9
            w = np.where(r < 0.30, np.clip(w, 0.30, 0.55), w)
            naj = np.maximum(naj, L.SCHOD * ((w >= 0.70) * 1 + (w >= 0.90) * 1 + (w >= 1.10) * 1))
    return naj


def na_planecie(p, h=0.05, gladko=9, ziarno=4):
    """Punkty podwórka (x, y) → (x, y, z) w układzie podwórka: na powierzchni planety, h (w modelu) nad najwyższym klockiem obok."""
    p = np.asarray(p, float)
    w = _wys(p[:, 0], p[:, 1], ziarno)
    if gladko and len(p) > gladko:
        k = np.ones(gladko) / gladko
        w = np.maximum(w, np.convolve(np.pad(w, gladko // 2, mode="edge"), k, "valid"))
        w = np.convolve(np.pad(w, gladko // 2, mode="edge"), k, "valid")
    c = np.c_[p / (L.P * L.SKALA), np.ones(len(p))]
    return L.na_pow(c, (h + w)[:, None]) * L.SKALA + np.array([0, 0, -L.WZG - L.P * L.SKALA])


def bez_drzew(r=15.0):
    """Hak do planety: w miejscu trafienia nie rosną drzewa i nie stoją domki."""
    return lambda c: bool(c[2] > 0.999 and math.hypot(c[0] * L.P * L.SKALA - TR[0], c[1] * L.P * L.SKALA - TR[1]) < r)


def _m_wypalone(nazwa, moc, zimny=ZAR, goracy=ZAR2, stygnie=0.16, zar=4.0, brzegi=False):
    """Świecący ślad: odsłania się do wartości `glowa` (węzeł Value), świeżo wypalony jest biały i jaśniejszy."""
    m, w, l, out = F._wezly(nazwa)
    at = w("Attribute", attribute_name="u")
    gg, si = w("Value"), w("Value")
    gg.outputs[0].default_value, si.outputs[0].default_value = 1.0, 1.0
    wi = w("Math", operation="SUBTRACT")
    l(gg, wi, 0, 0), l(at, wi, "Fac", 1)
    wid = w("MapRange", in_1=0.0, in_2=0.006, in_3=0.0, in_4=1.0)
    l(wi, wid, 0, 0)
    go = w("MapRange", in_1=0.0, in_2=stygnie, in_3=1.0, in_4=0.0)
    l(wi, go, 0, 0)
    g2 = w("Math", operation="POWER", in_1=2.0)
    l(go, g2, 0, 0)
    ko = w("Mix", data_type="RGBA")
    ko.inputs[6].default_value, ko.inputs[7].default_value = F.hex_(zimny, 1), F.hex_(goracy, 1)
    l(g2, ko, 0, 0)
    ms = w("Math", operation="MULTIPLY_ADD", in_1=moc * zar, in_2=moc)
    l(g2, ms, 0, 0)
    m1, m2_ = w("Math", operation="MULTIPLY"), w("Math", operation="MULTIPLY")
    l(ms, m1, 0, 0), l(wid, m1, 0, 1), l(m1, m2_, 0, 0), l(si, m2_, 0, 1)
    akt = m2_
    if brzegi:                                                                       # wstęga: miękko gaśnie ku bokom (atrybut w = −1..1)
        aw = w("Attribute", attribute_name="w")
        ab = w("Math", operation="ABSOLUTE")
        l(aw, ab, "Fac", 0)
        mr = w("MapRange", in_1=0.0, in_2=1.0, in_3=1.0, in_4=0.0)
        l(ab, mr, 0, 0)
        pw = w("Math", operation="POWER", in_1=2.2)
        l(mr, pw, 0, 0)
        mn = w("Math", operation="MULTIPLY")
        l(akt, mn, 0, 0), l(pw, mn, 0, 1)
        akt = mn
    e, t = w("Emission"), w("BsdfTransparent")
    l(ko, e, 2, "Color"), l(akt, e, 0, "Strength")
    if brzegi:
        a = w("AddShader")
        l(t, a, 0, 0), l(e, a, 0, 1), l(a, out)
    else:
        a = w("MixShader")
        l(wid, a, 0, 0), l(t, a, 0, 1), l(e, a, 0, 2), l(a, out)
    return m, gg, si


def _atr(me, nazwa, v):
    me.attributes.new(nazwa, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32))


def _rura_u(p, u, r, seg=10):
    v, f = F.rura(p, r, seg)
    return v, f, np.r_[np.repeat(u, seg), u[0], u[-1]]


def slad_klatka(S, kl, s, sila=1.0):
    """Ślad na planecie w jednej klatce: s = dokąd doszedł (0..1, mniej niż 0 = jeszcze go nie ma), sila = jasność."""
    for g in S["glowa"]:
        wartosc(g, kl, s)
    for g in S["sila"]:
        wartosc(g, kl, sila)


def fala(Pl, skad, moc=3.0):
    """Pierścień światła, który po trafieniu rozbiega się po planecie: skala obiektu = promień, siła w węźle. Zwraca (obiekt, węzeł siły)."""
    k, n = np.array([-1, -0.6, -0.2, 0.2, 0.6, 1.0]), 96
    fi = np.linspace(0, 2 * math.pi, n, endpoint=False)
    r = 1 + 0.15 * k
    v = np.stack([np.cos(fi)[:, None] * r, np.sin(fi)[:, None] * r, np.zeros((n, len(k)))], -1).reshape(-1, 3)
    w = len(k)
    f = [(i * w + j, i * w + j + 1, (i + 1) % n * w + j + 1, (i + 1) % n * w + j) for i in range(n) for j in range(w - 1)]
    m, g, si = _m_wypalone("fala", moc, ZAR, ZAR2, 2.0, 0.0, True)
    me = siatka("fala", v, f, m)
    _atr(me, "u", np.zeros(len(v))), _atr(me, "w", np.tile(k, n))
    o = obiekt("fala", me, Pl["pow"], tuple(na_planecie([skad], 0.05, 0)[0] + np.array((0, 0, 4.0))))
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o, si


def pekniecia(Pl, skad, ile=15, dl=118.0, ziarno=3, r=2.0, moc=0.95):
    """Świecące pęknięcia rozchodzące się po planecie od punktu `skad` (podwórko); zwraca dict(glowa=węzły postępu, sila=węzły jasności) dla `slad_klatka`."""
    q = np.random.default_rng(ziarno)
    V, FF, U, n0 = [], [], [], 0

    def galaz(p0, kat, dlug, u0, gr, poz):
        nonlocal n0
        p, k = [np.array(p0, float)], kat
        kr = 5.0
        n = max(4, int(dlug / kr))
        for i in range(n):
            k += q.normal(0, 0.34)
            k += 0.25 * math.sin(kat - k)
            p.append(p[-1] + kr * np.array([math.cos(k), math.sin(k)]))
            if poz and i > 1 and q.random() < 0.20:
                galaz(p[-1], k + q.choice((-1, 1)) * q.uniform(0.5, 1.0), (dlug - i * kr) * q.uniform(0.35, 0.7), u0 + (i + 1) * kr / dl, gr * 0.7, poz - 1)
        p = np.array(p)
        p = p[np.abs(p).max(1) < 122]
        if len(p) < 4:
            return
        s = np.linspace(0, len(p) - 1, (len(p) - 1) * 3 + 1)
        p = np.stack([np.interp(s, np.arange(len(p)), p[:, i]) for i in (0, 1)], 1)
        u = u0 + s * kr / dl
        v, f, uu = _rura_u(na_planecie(p, 0.045, 5), u, gr * np.linspace(1, 0.18, len(p)), 6)
        V.append(v), U.append(uu), FF.extend([tuple(int(j) + n0 for j in x) for x in f])
        n0 += len(v)
    a0 = q.uniform(0, 6.28)
    for i in range(ile):
        galaz(skad, a0 + i * 2 * math.pi / ile + q.normal(0, 0.12), dl * q.uniform(0.65, 1.15), 0.0, r, 2)
    m, g, s = _m_wypalone("pekniecia", moc, "FF5206", "FFC45A", 0.22, 4.0)                          # siła ok. 1: mocniejszy czerwony w AgX bieleje na różowo
    me = siatka("pekniecia", np.concatenate(V), FF, m)
    _atr(me, "u", np.concatenate(U))
    o = obiekt("pekniecia", me, Pl["pow"])
    o.visible_shadow = False
    return dict(glowa=(g,), sila=(s,), ob=(o,))


def ustaw_twarza(Pl, srodek, kamera, gora=(0, 0, 1), unies=0.0, przech=0.0):
    """Planeta podwórkiem do kamery. unies > 0: widać też jej dolną ścianę (wygląda jak bryła, nie jak talerz)."""
    c = Vector(srodek)
    k = (Vector(kamera) - c).normalized()
    g = Vector(gora)
    g = (g - k * g.dot(k)).normalized()
    z = (k * math.cos(rad(unies)) + g * math.sin(rad(unies))).normalized()
    y = (g * math.cos(rad(unies)) - k * math.sin(rad(unies))).normalized()
    x = y.cross(z)
    M = Matrix((x, y, z)).transposed()
    q = M.to_quaternion() @ Q(Z, przech)
    Pl["pow"].location, Pl["pow"].rotation_quaternion = c, q
    return Matrix.Translation(c) @ q.to_matrix().to_4x4()


# ------------------------------------------------------------------ maszyna
def _m_pasy():
    """Żółto-czarne ukośne pasy ostrzegawcze."""
    m, w, l, out = F._wezly("pasy_ostrz")
    ko, sx = w("TexCoord"), w("SeparateXYZ")
    l(ko, sx, "Object")
    a, b = w("Math", operation="ADD"), w("Math", operation="ADD")
    l(sx, a, 0, 0), l(sx, a, 1, 1), l(a, b, 0, 0), l(sx, b, 2, 1)
    c = w("Math", operation="MULTIPLY", in_1=17.0)
    l(b, c)
    s = w("Math", operation="SINE")
    l(c, s)
    r = w("MapRange", in_1=-0.08, in_2=0.08, in_3=0.0, in_4=1.0)
    l(s, r)
    x = w("Mix", data_type="RGBA")
    x.inputs[6].default_value, x.inputs[7].default_value = F.hex_("17161C", 1), F.hex_("FFC21F", 1)
    p = w("BsdfPrincipled", in_Roughness=0.45, in_Coat_Weight=0.3)
    l(r, x, 0, 0), l(x, p, 2, "Base Color"), l(p, out)
    return m


def napis3d(tekst, wys, mat, rodzic, poz, rot, gr=0.012, plik=r"C:\Windows\Fonts\ariblk.ttf"):
    cu = bpy.data.curves.new("napis3", "FONT")
    cu.body, cu.align_x, cu.align_y, cu.size, cu.extrude = tekst, "CENTER", "CENTER", wys, gr
    try:
        cu.font = bpy.data.fonts.load(plik, check_existing=True)
    except RuntimeError:
        pass
    cu.materials.append(mat)
    o = bpy.data.objects.new("napis3", cu)
    o.rotation_mode = "QUATERNION"
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location = rodzic, poz
    from mathutils import Euler
    o.rotation_quaternion = Euler([rad(x) for x in rot]).to_quaternion()
    return o


DZW = (0.0, -1.34, 0.98)                          # oś dźwigni w układzie maszyny (przód = −Y)
DZW_L = 0.92                                      # długość ramienia do środka gałki


def plytka(p, gr=0.05):
    """Płaska tabliczka z wielokąta (x, z), przód ku −Y."""
    p, n = np.asarray(p, float), len(p)
    v = np.concatenate([np.stack([p[:, 0], np.full(n, y), p[:, 1]], 1) for y in (-gr / 2, gr / 2)])
    return v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]


def trojkat(w=0.70, r=0.09, seg=7):
    """Wielokąt: trójkąt równoboczny o zaokrąglonych rogach, środek w zerze."""
    R_ = w / math.sqrt(3) - 2 * r
    return [(R_ * math.cos(a) + r * math.cos(a + b), R_ * math.sin(a) + r * math.sin(a + b)) for a in np.radians((90, 210, 330)) for b in np.radians(np.linspace(-60, 60, seg))]


BLYSK = ((0.055, 0.17), (-0.085, -0.03), (-0.010, -0.03), (-0.050, -0.19), (0.095, 0.035), (0.020, 0.035), (0.095, 0.17))


def maszyna(poz, kier=0.0, rodzic=None):
    """Działo laserowe: kremowa emalia, niebieskie pierścienie, tablice ostrzegawcze, panel z wielką dźwignią ON/OFF. Zwraca słownik z ruchomymi częściami."""
    k = pusty("maszyna", rodzic, poz)
    k.rotation_quaternion = Q(Z, kier)
    em, ci, st = F.m_gladki("emalia", "EFE6DA", 0.32, polysk=0.6, szum_sk=3.0), F.m_gladki("podstawa", "33385C", 0.45, polysk=0.3, szum_sk=5.0), F.m_gladki("stal", "B9C2D4", 0.28, 0.9)
    pa, cz = _m_pasy(), F.m_gladki("galka", "E3131F", 0.18, polysk=1.0)
    sw, wl = F.m_swiatlo("pierscien", "36B8FF", 7.0), F.m_swiatlo("wylot", BIEL, 16.0)

    def ob(nazwa, vf, mat, r=k, p=(0, 0, 0), rot=None):
        return obiekt(nazwa, siatka(nazwa, *vf, mat), r, p, rot)
    ob("podst", klocek(2.7, 2.3, 0.42, 0.10, 3), ci, p=(0, 0, 0.21))
    ob("pasy", klocek(2.76, 2.36, 0.17, 0.02, 2), pa, p=(0, 0, 0.40))
    ob("korpus", klocek(2.05, 1.75, 1.35, 0.26, 5), em, p=(0, 0, 1.12))
    ob("listwa", klocek(2.10, 1.80, 0.12, 0.05, 2), ci, p=(0, 0, 1.62))
    for zn in (1, -1):
        for vf, mat, d in ((plytka(trojkat(0.84), 0.05), F.m_gladki("czarny_n", "14141C", 0.5), 0.030), (plytka(trojkat(0.70, 0.07), 0.05), F.m_gladki("zolty_t", "FFC21F", 0.35, polysk=0.5), 0.046), (plytka(BLYSK, 0.05), F.m_gladki("czarny_n", "14141C", 0.5), 0.062)):
            ob("tablica", vf, mat, p=(zn * (1.02 + d), 0.05, 1.02), rot=(0, 0, 90 * zn))
    # panel z przodu: szczelina, dźwignia, napisy
    ob("panel", klocek(1.35, 0.42, 1.36, 0.10, 3), ci, p=(0, -1.02, 1.14))
    ob("szczelina", klocek(0.20, 0.06, 1.02, 0.02, 2), F.m_gladki("szczelina", "07070B", 0.6), p=(0, -1.235, 1.02))
    zi, cr = F.m_swiatlo("on", "6DFF8E", 6.0), F.m_gladki("off", "FF5A5A", 0.4, swieci=1.6)
    napis3d("ON", 0.25, zi, k, (0.40, -1.245, 1.62), (90, 0, 0)), napis3d("OFF", 0.25, cr, k, (0.40, -1.245, 0.68), (90, 0, 0))
    for z, m in ((1.62, zi), (0.68, cr)):
        ob("lampka", superel((0.075, 0.05, 0.075), 2, 10), m, p=(-0.40, -1.245, z))
    ob("ekran", superel((0.13, 0.06, 0.13), 2, 14), F.m_swiatlo("ekran", "FF3B22", 4.0), p=(-0.40, -1.24, 1.15))
    def wycinek(a0, a1, r0, r1, gr):                                                 # pierścieniowy wycinek w płaszczyźnie YZ wokół osi dźwigni
        n = 24
        al = np.radians(np.linspace(a0, a1, n))
        v = np.concatenate([np.stack([np.full(n, x), -r * np.sin(al), r * np.cos(al)], 1) for x, r in ((-gr, r0), (gr, r0), (gr, r1), (-gr, r1))])
        f = [(j * n + i, j * n + i + 1, (j + 1) % 4 * n + i + 1, (j + 1) % 4 * n + i) for j in range(4) for i in range(n - 1)]
        return v, f + [(0, n, 2 * n, 3 * n), (4 * n - 1, 3 * n - 1, 2 * n - 1, n - 1)]
    for x in (-0.42,):                                                                  # za dalszą łapą, żeby dźwignia i obie łapy szły przed tarczą
        px = (DZW[0] + x, DZW[1], DZW[2])
        ob("tarcza", wycinek(8, 142, 0.0, 0.60, 0.030), em, p=px)
        ob("tarcza_on", wycinek(26, 72, 0.45, 0.57, 0.036), F.m_swiatlo("on", "6DFF8E", 6.0), p=px)
        ob("tarcza_off", wycinek(96, 138, 0.45, 0.57, 0.036), F.m_gladki("off_t", "E3131F", 0.4, swieci=0.7), p=px)
        for tk, al, wy in (("ON", 46, 0.20), ("OFF", 115, 0.17)):
            napis3d(tk, wy, F.m_gladki("czarny_n", "14141C", 0.5), k, (px[0] + 0.034, px[1] - 0.27 * math.sin(rad(al)), px[2] + 0.27 * math.cos(rad(al))), (90, 0, 90), 0.008)
    # lufa: czop, rura, pierścienie, wylot
    ob("czop", superel((0.62, 0.62, 0.50), 2.2, 16), ci, p=(0, 0, 1.86))
    lu = pusty("lufa", k, (0, 0, 2.02))
    prof = [(0.0, -0.34), (0.40, -0.34), (0.47, -0.24), (0.47, 0.34), (0.40, 0.44), (0.30, 0.50), (0.27, 1.45), (0.31, 1.52), (0.36, 1.62), (0.50, 2.00), (0.53, 2.10), (0.47, 2.12), (0.34, 1.86), (0.0, 1.80)]
    ob("lufa", F.obrotowa(prof, 48), em, lu)
    for z, r in ((0.66, 0.40), (0.90, 0.38), (1.14, 0.36), (1.38, 0.34)):
        v, f = F.torus(r, 0.060, 40, 12)
        ob("pierscien", (v[:, [0, 2, 1]], f), sw, lu, (0, 0, z))
    ob("obrecz", F.obrotowa([(0.50, 1.96), (0.57, 2.00), (0.57, 2.10), (0.52, 2.15), (0.47, 2.12)], 48), st, lu)
    ob("wylot", F.obrotowa([(0.0, 1.90), (0.36, 1.90)], 32), wl, lu)
    # przewód leżący na ziemi
    s = np.linspace(0, 1, 26)
    ob("przewod", F.rura(np.stack([1.30 + 1.5 * s, 0.6 + 0.35 * np.sin(s * 6), 0.20 - 0.14 * np.minimum(1, s * 4)], 1), 0.07, 10), F.m_gladki("przewod", "1B1B24", 0.6))
    # dźwignia: czop w szczelinie, krótki kikut i ramię z gałką (ramię odłamuje się w połowie)
    d = pusty("dzwignia", k, DZW)
    ob("czop_d", F.obrotowa([(0.0, -0.13), (0.10, -0.13), (0.12, -0.10), (0.12, 0.10), (0.10, 0.13), (0.0, 0.13)], 24), st, d, rot=(0, 90, 0))
    zl = np.random.default_rng(3).uniform(-0.035, 0.035, 14)
    def pret(z0, z1, dol=False, gora=False):
        n = 14
        fi = np.linspace(0, 2 * math.pi, n, endpoint=False)
        w = []
        for z, r, za in ((z0, 0.0, 0), (z0, 0.060, 1 if dol else 0), (z1, 0.060, 1 if gora else 0), (z1, 0.0, 0)):
            w.append(np.stack([r * np.cos(fi), r * np.sin(fi), z + za * zl], 1))
        return np.concatenate(w), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(3) for j in range(n)]
    ob("kikut", pret(0.0, 0.34, gora=True), st, d)
    ra = pusty("ramie_d", None)
    ob("ramie_p", pret(0.34, DZW_L - 0.04, dol=True), st, ra)
    ob("galka", superel((0.165, 0.165, 0.165), 2, 18), cz, ra, (0, 0, DZW_L))
    ob("kolnierzyk_d", F.obrotowa([(0.06, DZW_L - 0.20), (0.095, DZW_L - 0.19), (0.095, DZW_L - 0.15), (0.06, DZW_L - 0.14)], 24), st, ra)
    return dict(k=k, lufa=lu, dzw=d, ramie=ra, poz=Vector(poz), kier=kier, pierscienie=sw, wylot=wl, on=zi)


def lufa_klatka(Ms, kl, cel):
    """Lufa patrzy w punkt świata; zwraca punkt wylotu."""
    M = Matrix.Translation(Ms["poz"]) @ Q(Z, Ms["kier"]).to_matrix().to_4x4()
    p = M @ Vector((0, 0, 2.02))
    k = (Vector(cel) - p).normalized()
    Ms["lufa"].rotation_quaternion = Q(Z, -Ms["kier"]) @ Vector((0, 0, 1)).rotation_difference(k)
    F.nagraj(Ms["lufa"], kl, loc=False)
    return p + k * 1.95


def dzwignia_poz(Ms, kat):
    """Miejsce osi i obrót dźwigni w świecie; kat 0 = pionowo w górę, + = ku graczowi i w dół."""
    q = Q(Z, Ms["kier"])
    return Ms["poz"] + q @ Vector(DZW), q @ Q(X, kat)


# ------------------------------------------------------------------ planeta z klocków → pustka
def _m_klocek():
    """Klocek planety: kolor z obiektu; atrybut `zar` 0..1 zamienia go w rozżarzony, który potem stygnie."""
    m, w, l, out = F._wezly("klocek_pl")
    oi, za = w("ObjectInfo"), w("Attribute", attribute_type="OBJECT", attribute_name="zar")
    p = w("BsdfPrincipled", in_Roughness=0.7)
    ra = w("ValToRGB")
    e = ra.color_ramp.elements
    e[0].position, e[0].color = 0.0, F.hex_("E04A08", 1)
    e[1].position, e[1].color = 1.0, F.hex_("FFB648", 1)
    x = e.new(0.55)
    x.color = F.hex_("FF7410", 1)
    l(oi, ra, "Random", 0)
    mx = w("Mix", data_type="RGBA")
    l(za, mx, "Fac", 0), l(oi, mx, "Color", 6), l(ra, mx, 0, 7)
    l(mx, p, 2, "Base Color"), l(ra, p, 0, "Emission Color")
    mo = w("MapRange", in_1=0.0, in_2=1.0, in_3=0.55, in_4=1.45)
    l(oi, mo, "Random", 0)
    mn, pu, m2 = w("Math", operation="MULTIPLY"), w("Value"), w("Math", operation="MULTIPLY")
    pu.outputs[0].default_value = 0.95
    l(za, mn, "Fac", 0), l(mo, mn, 0, 1), l(mn, m2, 0, 0), l(pu, m2, 0, 1)
    l(m2, p, 0, "Emission Strength"), l(p, out)
    return m


def planeta_klocki(srodek, kamera, unies=13.0, krok=0.60, ziarno=4):
    """Ta sama planeta złożona z klocków (dwie warstwy). Zwraca listę klocków: obiekt, miejsce w świecie, kierunek od środka."""
    q = np.random.default_rng(ziarno)
    n = int(round(L.P / krok))
    g = (np.arange(-n, n + 1)) * (L.P / n) * 0.985
    a, b, c = np.meshgrid(g, g, g, indexing="ij")
    p = np.stack([a.ravel(), b.ravel(), c.ravel()], 1)
    f = (np.abs(p / L.P) ** L.NN).sum(1) ** (1 / L.NN)
    kr = L.P / n
    p, f = p[f <= 1.02], f[f <= 1.02]
    war = np.minimum.reduce([L.P * 1.0 - np.abs(p[:, i]) for i in range(3)]) / kr
    wew = (np.abs(p) * (1 + 1.9 * kr / L.P / np.maximum(1e-6, np.abs(p) / L.P).clip(0.2)) / L.P)
    gleb = (1.02 - f) * L.P / kr
    zost = gleb < 2.1
    p, f, gleb = p[zost], f[zost], gleb[zost]
    kier = p / np.abs(p).max(1, keepdims=True)
    kn = kier / np.linalg.norm(kier, axis=1, keepdims=True)
    war = L._szum(kn, ziarno)
    r = np.hypot(kier[:, 0], kier[:, 1])
    gora = kier[:, 2] > 0.999
    war = np.where(gora, war + np.clip(1.15 - r / 0.34, 0, 1) * 0.9, war)
    M = ustaw_twarza(dict(pow=pusty("pow_k")), srodek, kamera, unies=unies)
    Mk = M @ Matrix.Translation((0, 0, -L.WZG - L.P * L.SKALA)) @ Matrix.Diagonal((L.SKALA,) * 3 + (1,))
    mk = np.array(Mk)
    sw = p @ mk[:3, :3].T + mk[:3, 3]
    me = siatka("klocek_pl", *klocek(1, 1, 1, 0.10, 2), _m_klocek())
    rot = M.to_quaternion()
    kol = dict(woda="1560BE", piach="EBD08C", traw="4FA035", las="2F7F2E", skal="8E8A86", ziem="6E4424")
    kol = {a_: np.array(F.hex_(b_)) for a_, b_ in kol.items()}
    wy = []
    for i in range(len(p)):
        x = kr * L.SKALA * 0.965
        o = obiekt("kl", me, None, sw[i], rot, x)
        w_ = war[i]
        if gleb[i] > 1.05:
            k, z = kol["ziem"], 1.0                                                     # pod spodem rozżarzone wnętrze
        else:
            k, z = (kol["woda"] if w_ < 0.04 else kol["piach"] if w_ < 0.13 else kol["las"] if w_ > 0.45 else kol["traw"] if w_ < 0.9 else kol["skal"]), 0.25
        k = (0.45 * k[:3] + 0.55 * float(k[:3] @ (0.2126, 0.7152, 0.0722))) * 0.55                 # zwęglone: po ostygnięciu nie mają wyglądać jak konfetti
        o.color = tuple(np.clip(k * q.uniform(0.8, 1.2), 0, 1)) + (1.0,)
        o["zar"] = float(z)
        wy.append(dict(o=o, p=Vector(sw[i]), z=z, bok=x))
    return wy, M, rot


def klocki_w_proznie(kl_, N, M, rot, peka=-0.25, ziarno=5):
    """Klocki planety rozchodzą się na wszystkie strony, coraz wolniej, i stygną. Większość dopala się po drodze, więc na końcu zostaje prawie pusta czerń i trochę zwęglonych resztek."""
    q = np.random.default_rng(ziarno)
    c = np.array(M @ Vector((0, 0, -L.WZG - L.P * L.SKALA)))
    for k in kl_:
        o, p0 = k["o"], np.array(k["p"])
        d = (p0 - c) / np.linalg.norm(p0 - c) + q.normal(0, 0.15, 3)
        d /= np.linalg.norm(d)
        os_, obr, da, op = Vector(q.normal(0, 1, 3)).normalized(), q.uniform(60, 230) * q.choice((-1, 1)), q.uniform(0.55, 1.35), q.uniform(0, 0.14)
        zostaje = q.random() < 0.20
        kon, st = (0.0, 1.0) if zostaje else (0.55, 1.6)
        gas = q.uniform(1.1, 3.1)                                                         # kiedy ten klocek się dopala
        for kl in range(0, N + 5, 4):
            t = (kl - 1) / R.KL
            u = max(0.0, t - peka - op)
            o.location = p0 + d * da * (165 * (1 - math.exp(-u / 1.5)) + 13 * u)                              # szybki początek, długie hamowanie
            o.rotation_quaternion = Quaternion(os_, rad(obr * (1 - math.exp(-u / 2.4)))) @ rot
            o.scale = (max(1e-3, k["bok"] * (1 - 0.45 * odc(t, 0.2, 4.0) if zostaje else 1 - gl(t, gas - 1.0, gas))),) * 3
            F.nagraj(o, kl, sk=True)
            o["zar"] = float(kon + (min(1.0, k["z"] + 0.7) - kon) * math.exp(-u / st))
            o.keyframe_insert('["zar"]', frame=kl)
    return len(kl_)


KOL_ZIEMI = (("57A839", "7A4A26"), ("4E9A38", "6B4022"), ("E3C58A", "C9A566"), ("2F74C9", "2A64B4"), ("C8402F", "EADFCB"))        # (góra, boki): trawa, las, piach, woda, dach


def pierscien_klockow(srodek, normalna, r0=172.0, r1=238.0, ile=1000, ziarno=6, bez=None):
    """To, co zostało z drugiego świata: pierścień klocków wokół planety. Zwraca pusty obiekt; obrót wokół jego osi Z kręci pierścieniem."""
    k = pusty("pierscien_kl", None, srodek)
    k.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(normalna).normalized())
    M0 = Matrix.Translation(srodek) @ k.rotation_quaternion.to_matrix().to_4x4()
    q, (wz, fz) = np.random.default_rng(ziarno), superel((1, 1, 1), 9.0, 4)
    zimne, zarza = L.Zbior(), L.Zbior()
    for _ in range(ile):
        r, a, s = r0 + (r1 - r0) * q.beta(1.8, 2.2), q.uniform(0, 2 * math.pi), 0.7 + 3.3 * q.random() ** 2.6
        p = Vector((r * math.cos(a), r * math.sin(a), q.normal(0, 3.2)))
        if bez and bez(M0 @ p):
            continue
        M = L.przes(*p, Quaternion(Vector(q.normal(0, 1, 3)).normalized(), q.uniform(0, 6.28)), s)
        if q.random() < 0.36:
            zarza.dodaj(wz, fz, "FFFFFF", M)
        else:
            g, d = KOL_ZIEMI[int(q.choice(5, p=(0.34, 0.24, 0.14, 0.18, 0.10)))]
            zimne.dodaj(wz, fz, np.where((wz[:, 2] > 0.42)[:, None], L.lin(g), L.lin(d)), M)
    zimne.obiekt("pierscien_z", k, L.m_kolor("ziemia"))
    zarza.obiekt("pierscien_j", k, F.m_swiatlo("zar_kl", "FF8A2A", 1.5))
    return k


# ------------------------------------------------------------------ rozpad mieszkańców
WYS_K = 2.7                                       # wysokość kota, do rozpadu „od stóp w górę”
PROG_R = (0.50, 0.42)                             # udział wysokości i losu w progu rozpadu


def _grupa_rozpadu(kratka=0.11):
    """Grupa węzłów wstawiana przed wyjście materiału: gdy fala minie próg klocka (obiekt["fr"] − 1 + wysokość + los), klocek znika; tuż przed tym świeci."""
    g = bpy.data.node_groups.new("rozpad", "ShaderNodeTree")
    g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    n, li = g.nodes, g.links

    def w(typ, **k):
        x = n.new("ShaderNode" + typ)
        for a, v in k.items():
            if a.startswith("in_"):
                x.inputs[int(a[3:])].default_value = v
            else:
                setattr(x, a, v)
        return x
    we, wy = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    ge, at = w("NewGeometry"), w("Attribute", attribute_type="OBJECT", attribute_name="fr")
    sn = w("VectorMath", operation="SNAP", in_1=(kratka,) * 3)
    li.new(ge.outputs["Position"], sn.inputs[0])
    wn = w("TexWhiteNoise", noise_dimensions="3D")
    li.new(sn.outputs[0], wn.inputs["Vector"])
    sx = w("SeparateXYZ")
    li.new(sn.outputs[0], sx.inputs[0])
    fr = w("Value")
    fr.outputs[0].default_value = -1.0
    a = w("Math", operation="MULTIPLY_ADD", in_1=PROG_R[0] / WYS_K)
    li.new(sx.outputs[2], a.inputs[0])
    b = w("Math", operation="MULTIPLY", in_1=PROG_R[1])
    li.new(wn.outputs["Value"], b.inputs[0]), li.new(b.outputs[0], a.inputs[2])
    c = w("Math", operation="ADD")
    li.new(a.outputs[0], c.inputs[0]), li.new(at.outputs["Fac"], c.inputs[1])                    # próg + 1
    d = w("Math", operation="SUBTRACT")                                                    # fala − próg
    e = w("Math", operation="ADD", in_1=1.0)
    li.new(fr.outputs[0], e.inputs[0]), li.new(e.outputs[0], d.inputs[0]), li.new(c.outputs[0], d.inputs[1])
    jest = w("Math", operation="GREATER_THAN", in_1=0.5)
    li.new(at.outputs["Fac"], jest.inputs[0])
    zn, zn2 = w("Math", operation="GREATER_THAN", in_1=0.0), w("Math", operation="MULTIPLY")
    li.new(d.outputs[0], zn.inputs[0]), li.new(zn.outputs[0], zn2.inputs[0]), li.new(jest.outputs[0], zn2.inputs[1])
    za, z2, z3 = w("MapRange", in_1=-0.16, in_2=0.0, in_3=0.0, in_4=1.0), w("Math", operation="POWER", in_1=2.0), w("Math", operation="MULTIPLY")
    li.new(d.outputs[0], za.inputs[0]), li.new(za.outputs[0], z2.inputs[0]), li.new(z2.outputs[0], z3.inputs[0]), li.new(jest.outputs[0], z3.inputs[1])
    em = w("Emission", in_0=F.hex_("FF9A30", 1), in_1=2.6)
    m1, m2, tr = w("MixShader"), w("MixShader"), w("BsdfTransparent")
    li.new(z3.outputs[0], m1.inputs[0]), li.new(we.outputs[0], m1.inputs[1]), li.new(em.outputs[0], m1.inputs[2])
    li.new(zn2.outputs[0], m2.inputs[0]), li.new(m1.outputs[0], m2.inputs[1]), li.new(tr.outputs[0], m2.inputs[2])
    li.new(m2.outputs[0], wy.inputs[0])
    return g, fr


def rozpad(koty):
    """koty = [(K, początek fali)]: przygotowuje materiały i zwraca węzeł fali (0 = całe; początek + 0,92 = nic już nie zostało)."""
    g, fr = _grupa_rozpadu()
    mat = {}
    for K, od in koty:
        for o in [K["B"]["root"]] + list(K["B"]["root"].children_recursive):
            o["fr"] = 1.0 + od
            for ms in o.material_slots:
                if ms.material:
                    mat[ms.material.name] = ms.material
    for m in mat.values():
        t = m.node_tree
        wyj_ = next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL")
        zr = wyj_.inputs["Surface"].links[0].from_socket
        x = t.nodes.new("ShaderNodeGroup")
        x.node_tree = g
        t.links.new(zr, x.inputs[0]), t.links.new(x.outputs[0], wyj_.inputs["Surface"])
    return fr


def klocki_z_kotow(N, koty, fala, kl_poz, ile=150, ziarno=3, wiatr=(0.0, -0.5, 1.6), kolor="FF9C34", moc=1.8):
    """Świecące klocki, które odrywają się od kotów w chwili rozpadu i lecą w górę. fala(t) rośnie; kl_poz = klatka, z której biorą się miejsca."""
    sc = bpy.context.scene
    sc.frame_set(kl_poz)
    dg = bpy.context.evaluated_depsgraph_get()
    q = np.random.default_rng(ziarno)
    ts = np.linspace(-0.5, N / R.KL + 2, 400)
    fs = np.array([fala(t) for t in ts])
    me = siatka("klk", *klocek(1, 1, 1, 0.12, 2), F.m_swiatlo("klk", kolor, moc))
    n = 0
    for K, od in koty:
        P = []
        for o in K["B"]["root"].children_recursive:
            if o.type != "MESH" or o.hide_render or "wlos" in o.name:
                continue
            M = np.array(o.evaluated_get(dg).matrix_world)
            v = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.vertices.foreach_get("co", v)
            P.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
        P = np.concatenate(P)
        for i in q.choice(len(P), int(ile * K["skala"] / 0.8), replace=False):
            p = P[i]
            prog = od + PROG_R[0] * p[2] / WYS_K + PROG_R[1] * q.random()
            t0 = float(np.interp(prog, fs, ts))
            o = obiekt("klk", me)
            r, zy = q.uniform(0.035, 0.085), q.uniform(1.1, 2.2)
            v0 = np.array(wiatr) * q.uniform(0.5, 1.3) + q.normal(0, 0.28, 3)
            os_, w, f1 = Vector(q.normal(0, 1, 3)).normalized(), q.uniform(60, 220), q.uniform(0, 6.28)
            for kl in range(max(0, int(t0 * R.KL) - 1), N + 2, 2):
                t = (kl - 1) / R.KL - t0
                u = max(0.0, t)
                d = v0 * (u - 0.45 * (1 - math.exp(-u / 0.45))) + 0.10 * np.array([math.sin(u * 3 + f1), math.cos(u * 2.3 + f1), 0]) * min(1, u)
                o.location = p + d
                o.rotation_quaternion = Quaternion(os_, rad(w * u))
                o.scale = (max(1e-4, r * gl(t, -0.05, 0.10) * (1 - gl(u, 0.55 * zy, zy))),) * 3
                F.nagraj(o, kl, sk=True)
            o.visible_shadow = False
            n += 1
    return n
