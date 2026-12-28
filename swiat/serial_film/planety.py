# -*- coding: utf-8 -*-
"""Rekwizyty krótkiego filmu o dwóch planetach (odcinekk2.py): kanciaste Ziemie z kostek, domek z kocimi uszami, chmury, gwiazdy, słońce w szczelinie,
szklanka, butelka mleka i strumień.

Planeta jest ogromna wobec kota (260 jednostek przy 2), a na jej środku stoi wzgórze z domkiem w skali kota: jeden ruch kamery prowadzi z kosmosu aż do progu domu.
`planeta()` zwraca pusty obiekt `pow` (podwórko, z = 0 na trawie); aktorzy i dom wiszą pod nim, więc druga planeta to ten sam zestaw obrócony o 180°."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import film as F
import rezyser as R
from film import klocek, obiekt, pusty, rad, siatka, superel

lin = lambda h: np.array(F.hex_(h))


# ------------------------------------------------------------------ zbiór brył w jednej siatce z kolorem w wierzchołkach
class Zbior:
    def __init__(self):
        self.v, self.f, self.k, self.n = [], [], [], 0

    def dodaj(self, v, f, kol, M=None):
        v = np.asarray(v, float)
        if M is not None:
            v = (np.c_[v, np.ones(len(v))] @ np.asarray(M).T)[:, :3]
        kol = lin(kol) if isinstance(kol, str) else np.asarray(kol, float)
        self.v.append(v)
        self.k.append(np.tile(kol, (len(v), 1)) if kol.ndim == 1 else kol)
        self.f.append(np.asarray(f) + self.n)
        self.n += len(v)

    def siatka(self, nazwa, mat, gladko=True):
        """Setki tysięcy ścian: tablice prosto do siatki, bez pętli po wierzchołkach."""
        v, k = np.concatenate(self.v), np.concatenate(self.k)
        ile = np.concatenate([np.full(len(f), f.shape[1]) for f in self.f])
        me = bpy.data.meshes.new(nazwa)
        me.vertices.add(len(v)), me.loops.add(int(ile.sum())), me.polygons.add(len(ile))
        me.vertices.foreach_set("co", v.astype(np.float32).ravel())
        me.loops.foreach_set("vertex_index", np.concatenate([f.ravel() for f in self.f]).astype(np.int32))
        me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(ile)[:-1]].astype(np.int32))
        me.polygons.foreach_set("use_smooth", np.full(len(ile), gladko))
        me.materials.append(mat)
        me.update(calc_edges=True)
        me.attributes.new("kolor", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[k, np.ones(len(k))].astype(np.float32).ravel())
        return me

    def obiekt(self, nazwa, rodzic, mat, poz=(0, 0, 0), rot=None, gladko=True):
        return obiekt(nazwa, self.siatka(nazwa, mat, gladko), rodzic, poz, rot)


def przes(x=0.0, y=0.0, z=0.0, q=None, sk=1.0):
    m = Matrix.Translation((x, y, z))
    if q is not None:
        m = m @ q.to_matrix().to_4x4()
    return m @ Matrix.Diagonal((sk, sk, sk, 1)) if np.isscalar(sk) else m @ Matrix.Diagonal((*sk, 1))


X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
Q = lambda os_, st: Quaternion(os_, rad(st))


def m_kolor(nazwa="kolorowe", szor=0.8, szum=5.0, sila=0.25, sss=0.0, polysk=0.0):
    """Zwykły materiał z kolorem z wierzchołków i delikatną fakturą."""
    if nazwa in F._mat:
        return F._mat[nazwa]
    m, w, l, out = F._wezly(nazwa)
    at, ko = w("Attribute", attribute_name="kolor"), w("TexCoord")
    n = w("TexNoise", in_Scale=szum, in_Detail=5.0)
    l(ko, n, "Object", "Vector")
    mr = w("MapRange", in_3=0.82, in_4=1.16)
    l(n, mr, 0)
    mx = w("Mix", data_type="RGBA", blend_type="MULTIPLY")
    mx.inputs[0].default_value = 1
    l(at, mx, "Color", 6), l(mr, mx, 0, 7)
    p = w("BsdfPrincipled", in_Roughness=szor)
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.3, 0.3, 0.3)
        p.inputs["Subsurface Scale"].default_value = 0.25
    if polysk:
        p.inputs["Coat Weight"].default_value = polysk
    b = w("Bump", in_Strength=sila, in_Distance=0.03)
    l(n, b, 0, "Height"), l(b, p, 0, "Normal")
    l(mx, p, 2, "Base Color"), l(p, out)
    F._mat[nazwa] = m
    return m


# ------------------------------------------------------------------ planeta
# Planeta powstaje w modelu o połowie boku P i jest skalowana SKALA razy: kot ma ok. 2 jednostek, planeta ok. 260. Na jej środku stoi wzgórze z klocków,
# a na nim podwórko z domkiem (z = 0 na trawie, wszystko w skali kota). Dzięki temu kamera leci z kosmosu aż do kota jednym ruchem, bez zmiany sceny.
P, NN, SKALA = 4.6, 4.4, 28.0
KRATKA, WODA, SCHOD = 46, 0.085, 0.13             # kostek na bok ściany, o ile woda jest niżej, wysokość jednego piętra gór (w modelu)
WZG, KLOC = 13.0, 1.6                             # wysokość wzgórza nad lądem, bok klocka wzgórza
SCIANY = [((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (0, 1, 0), (1, 0, 0)), ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
          ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (0, 0, 1), (1, 0, 0)), ((0, -1, 0), (1, 0, 0), (0, 0, 1))]


def na_pow(c, h=0.0):
    """Punkt sześcianu (największa współrzędna = 1) → powierzchnia zaokrąglonej planety, h nad nią."""
    c = np.asarray(c, float)
    r = (np.abs(c) ** NN).sum(-1, keepdims=True) ** (1 / NN)
    return c / r * (P + np.asarray(h))


def normalna(p):
    n = np.sign(p) * np.abs(np.asarray(p, float) / P) ** (NN - 1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def _szum(p, ziarno, cz=((2.0, 1.0), (4.2, 0.6), (8.5, 0.34))):
    q = np.random.default_rng(ziarno)
    s = np.zeros(len(p))
    for c, a in cz:
        for _ in range(3):
            s += a * np.sin(p @ (q.normal(0, 1, 3) * c) + q.uniform(0, 6.28))
    return s / 3.2


_glob = {}
BEZ = None                                        # BEZ(punkt sześcianu) -> bool: tu nie ma drzew ani domków (serce wypalane laserem, laser3.py)
DRZEWO = (((0, 0, 0.16), (0.06, 0.06, 0.20), 0), ((0, 0, 0.50), (0.27, 0.27, 0.22), 1.0), ((0, 0, 0.82), (0.18, 0.18, 0.17), 1.15))


def _drzewo(zb, kv, kf, M, zi):
    for p, r, j in DRZEWO:
        zb.dodaj(kv * np.array(r), kf, lin("7A4A26") if j == 0 else zi * j, M @ Matrix.Translation(p))


def _siatki_globu(ziarno):
    """Ląd z kostek, lasy, domki, światła okien i chmury: jeden komplet siatek dla obu planet (to ta sama Ziemia)."""
    if ziarno in _glob:
        return _glob[ziarno]
    q = np.random.default_rng(ziarno)
    wz, fz = superel((1, 1, 1), 8.0, 3)
    d = 1.0 / KRATKA
    s = (np.arange(KRATKA) + 0.5) * 2 * d - 1
    a, b = [k.ravel() for k in np.meshgrid(s, s, indexing="ij")]
    zb, plaskie, blisko = Zbior(), [], []
    traw, piach, snieg, skal, ziem = lin("4FA035"), lin("EBD08C"), lin("F4F8FF"), lin("8E8A86"), lin("7A4A26")
    for nr, (w, u, vv) in enumerate(SCIANY):
        w, u, vv = np.array(w, float), np.array(u, float), np.array(vv, float)
        c = w + a[:, None] * u + b[:, None] * vv
        kier = c / np.linalg.norm(c, axis=1, keepdims=True)
        war = _szum(kier, ziarno)
        if nr == 0:                                                                 # góra: ląd dookoła wzgórza z domkiem, zatoka z boku
            r = np.hypot(a, b)
            war = war + np.clip(1.15 - r / 0.34, 0, 1) * 0.9
            war = np.where(r < 0.30, np.clip(war, 0.30, 0.55), war)
        lad = war > 0.04
        for i in np.flatnonzero(lad):
            pi = 0 if war[i] < 0.70 else 1 if war[i] < 0.90 else 2 if war[i] < 1.10 else 3
            h = SCHOD * pi
            pk = w + (a[i] + wz[:, 0] * d * 0.985)[:, None] * u + (b[i] + wz[:, 1] * d * 0.985)[:, None] * vv
            pp = na_pow(pk, -0.34 + (h + 0.34) * (wz[:, 2:3] + 1) / 2)
            baza = piach if war[i] < 0.13 else (traw * (0.80 + 0.35 * (0.5 + 0.5 * math.sin(a[i] * 7 + b[i] * 5 + nr))), traw * 0.72, skal, snieg)[pi]
            baza = baza * q.uniform(0.90, 1.10)
            zb.dodaj(pp, fz, np.where((wz[:, 2] > 0.35)[:, None], baza, piach * 0.8 if war[i] < 0.13 else skal * 0.8 if pi >= 2 else ziem))
            if pi == 0 and war[i] > 0.15 and not (nr == 0 and math.hypot(a[i], b[i]) < 0.17):
                plaskie.append((c[i], u, vv))
                if nr == 0 and math.hypot(a[i], b[i]) < 0.42:
                    blisko.append(len(plaskie) - 1)
    kv, kf = superel((1, 1, 1), 4.0, 2)
    zd, sw = Zbior(), Zbior()
    las = _szum(np.array([c for c, _, _ in plaskie]) * 1.0, ziarno + 50, ((5.0, 1.0), (9.0, 0.7)))

    def punkt(i, roz=0.8):
        c, u, vv = plaskie[i]
        p = na_pow((c + q.uniform(-1, 1) * d * roz * u + q.uniform(-1, 1) * d * roz * vv)[None], 0.0)[0]
        return p, Vector((0, 0, 1)).rotation_difference(Vector(normalna(p)))
    if BEZ:
        las = np.where([BEZ(c) for c, _, _ in plaskie], 0.05, las)
    for i in np.flatnonzero(las > 0.10):
        for _ in range(int(q.integers(2, 5))):
            p, o = punkt(i)
            zi = lin("2F7F2E") * q.uniform(0.75, 1.25) if q.random() < 0.90 else lin("F08FB0") * q.uniform(0.9, 1.1)
            _drzewo(zd, kv, kf, przes(*p, o @ Q(Z, q.uniform(0, 360)), q.uniform(0.15, 0.27)), zi)
    wolne = np.flatnonzero(las < 0.02)
    cent = [int(k) for k in q.choice(wolne, 26, replace=False)]                     # miasteczka: skupiska domków z zapalonymi oknami
    domy = [int(k) for k in q.permutation([k for k in blisko if las[k] < 0.05])[:26]]
    poz = np.array([c for c, _, _ in plaskie])
    for k in cent:
        r = np.linalg.norm(poz[wolne] - poz[k], axis=1)
        domy += [int(j) for j in wolne[np.argsort(r)[:14]] if q.random() < 0.8]
    for i in dict.fromkeys(domy):
        if BEZ and BEZ(plaskie[i][0]):
            continue
        p, o = punkt(i, 0.35)
        M = przes(*p, o @ Q(Z, 90 * int(q.integers(0, 4)) + q.uniform(-8, 8)), q.uniform(0.42, 0.60))
        zd.dodaj(kv * np.array((0.15, 0.12, 0.13)), kf, "E8D6B4", M @ Matrix.Translation((0, 0, 0.12)))
        v2, f2 = F.obrotowa([(0.24, 0.0), (0.0, 0.19)], 4)
        zd.dodaj(v2, f2, ("C2452E", "B8562E", "3F6FA8")[int(q.integers(0, 3))], M @ przes(0, 0, 0.235, Q(Z, 45)))
        for y in (-0.122, 0.122):
            sw.dodaj(kv * np.array((0.055, 0.010, 0.055)), kf, "FFFFFF", M @ Matrix.Translation((0, y, 0.13)))
    zc = Zbior()
    cv, cf = superel((1, 1, 1), 3.2, 6)
    n = 0
    while n < 54:
        c = q.normal(0, 1, 3)
        c /= np.abs(c).max()
        if c[2] > 0.95 and math.hypot(c[0], c[1]) < 0.50:                           # nad wzgórzem czysto: tamtędy leci kamera
            continue
        n += 1
        p = na_pow(c[None], q.uniform(0.40, 0.72))[0]
        o = Vector((0, 0, 1)).rotation_difference(Vector(normalna(p))) @ Q(Z, q.uniform(0, 360))
        sk = q.uniform(0.35, 0.75)
        for k in range(5):
            r = np.array((q.uniform(0.34, 0.60), q.uniform(0.28, 0.46), q.uniform(0.12, 0.20))) * (1.15 if k == 0 else 0.85) * sk
            zc.dodaj(cv * r, cf, "FFFFFF", przes(*p, o) @ Matrix.Translation(((k - 2) * 0.42 * sk * q.uniform(0.7, 1.1) if k else 0, q.uniform(-0.18, 0.18) * sk, q.uniform(-0.03, 0.10) * sk)))
    v, f = superel((P - WODA,) * 3, NN, 64)
    _glob[ziarno] = dict(ocean=siatka("ocean", v, f, F.m_gladki("ocean", "1560BE", 0.20, polysk=0.5, szum_sk=2.0)), lad=zb.siatka("lad", m_kolor("ziemia", 0.85, 4.0, 0.3)),
                         las=zd.siatka("las", m_kolor("ziemia")), okna=sw.siatka("okna", F.m_swiatlo("okienka", "FFB84A", 16.0)), chmury=zc.siatka("chmury", m_kolor("chmury", 0.95, 2.0, 0.08, sss=0.5)))
    return _glob[ziarno]


def _poziom(x, y):
    """Wysokość wzgórza: płaskie podwórko, niżej tarasy z klocków. None = tu już zwykły ląd planety."""
    r = 0.62 * max(abs(x), abs(y)) + 0.38 * math.hypot(x, y) + 0.8 * math.sin(x * 0.7 + 1) * math.sin(y * 0.6 + 2) * (max(abs(x), abs(y)) > 5.2)
    for g, z in ((5.2, 0.0), (7.6, -2.4), (10.4, -5.0), (14.0, -7.8), (18.0, -10.4)):
        if r < g:
            return z
    return None


def _wzgorze(rodzic, nazwa, ziarno, gest):
    q = np.random.default_rng(ziarno + 7)
    wz, fz = superel((1, 1, 1), 9.0, 4)
    zb, pola = Zbior(), []
    traw, ziem = lin("57A839"), lin("7A4A26")
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, y = i * KLOC, j * KLOC
            z = _poziom(x, y)
            if z is None:
                continue
            g = z + (0.0 if z == 0 else q.uniform(-0.12, 0.12))
            v = wz * np.array((KLOC / 2 * 0.99, KLOC / 2 * 0.99, 2.3)) + np.array((x, y, g - 2.3))
            zb.dodaj(v, fz, np.where((v[:, 2] > g - 0.42)[:, None], traw * q.uniform(0.85, 1.12), ziem * (0.80 + 0.35 * (0.5 + 0.5 * np.sin(v[:, 2:3] * 3.1 + i + j * 2)))))
            if z >= -5.0:
                pola.append((x, y, g))
    zb.obiekt(nazwa + "_wzgorze", rodzic, m_kolor("ziemia"))
    ro = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * KLOC * 0.5
    ja, ci = lin("7CC244"), lin("2C6E26")
    plama = lambda p: np.sin(p[:, 0] * 1.7 + 1 + ziarno) * np.sin(p[:, 1] * 1.5) + 0.5 * np.sin(p[:, 0] * 4.1 - p[:, 1] * 3.0)
    for nr, (dol, gora, ge) in enumerate(((-0.1, 0.1, 1.0), (-9, -0.1, 0.35))):
        pl = [k for k in pola if dol <= k[2] <= gora]
        vt = np.concatenate([np.c_[np.array(k[:2]) + ro, np.full(4, k[2] + 0.004)] for k in pl])
        F.futro(nazwa + "_trawa%d" % nr, vt, np.arange(len(vt)).reshape(-1, 4), rodzic, lambda p: ci + (ja - ci) * np.clip(0.55 + 0.4 * plama(p), 0, 1)[:, None], 0.15, 330 * gest * ge,
                (0.1, 0.05, 0.3), None, gr=0.012, kladz=0.18, rozrzut=0.55, pkt=4, dl_fn=lambda p: 0.65 + 0.45 * np.clip(plama(p), -0.5, 1))
    kv, kf = superel((1, 1, 1), 4.0, 6)
    zd = Zbior()
    for x, y, sk in ((-6.6, 4.2, 3.6), (-5.0, 6.6, 4.4), (6.4, 5.0, 4.0), (4.2, 7.2, 3.2), (-8.6, 0.6, 4.2), (9.6, 7.6, 5.0), (-9.4, 8.2, 4.8), (0.4, 9.4, 4.4), (10.8, -1.2, 4.2),
                     (-11.6, -3.6, 4.4), (12.4, 4.0, 5.0), (3.2, 4.0, 1.9), (-12.6, 5.0, 5.0)):
        z = _poziom(round(x / KLOC) * KLOC, round(y / KLOC) * KLOC)
        M = przes(x, y, (z if z is not None else -WZG) - 0.1, Q(Z, q.uniform(0, 90)), sk)
        zi = lin("3F8F34") * q.uniform(0.75, 1.2) if q.random() < 0.8 else lin("F08FB0")
        _drzewo(zd, kv, kf, M, zi)
        for (px, py, pz), r, j in DRZEWO[1:]:
            v = (np.c_[kv * np.array(r) + np.array((px, py, pz)), np.ones(len(kv))] @ np.asarray(M).T)[:, :3]
            F.futro(nazwa + "_liscie", v, kf, rodzic, lambda p, zi=zi: zi * (0.62 + 0.75 * np.clip(0.5 + 0.5 * np.sin(p[:, 0] * 5 + p[:, 2] * 7) * np.sin(p[:, 1] * 6), 0, 1))[:, None], 0.30, 95 * gest,
                    (0.15, 0.1, -0.35), None, gr=0.040, kladz=0.35, rozrzut=0.75, pkt=3)
    zd.obiekt(nazwa + "_drzewa", rodzic, m_kolor("ziemia"))


def planeta(nazwa, ziarno=4, gest=1.0, okna=True):
    """Cała planeta zawieszona pod pustym `pow` (środek podwórka, z = 0 na trawie)."""
    pow_ = pusty(nazwa)
    m = _siatki_globu(ziarno)
    br = pusty(nazwa + "_glob", pow_, (0, 0, -WZG - P * SKALA))
    br.scale = (SKALA,) * 3
    for k in ("ocean", "lad", "las") + (("okna",) if okna else ()):
        obiekt(nazwa + "_" + k, m[k], br)
    ch = pusty(nazwa + "_chm", br)
    obiekt(nazwa + "_chmury", m["chmury"], ch)
    _wzgorze(pow_, nazwa, ziarno, gest)
    return dict(pow=pow_, chmury=ch, glob=br)


def atmosfera(Pl, kolor="7FBEFF", rabek=1.7, mgla=0.03):
    """Błękitna otoczka: jasny rąbek na krawędzi planety i lekka mgiełka na całej tarczy (skala ogromu). Zwraca węzeł siły do kluczy."""
    m, w, l, out = F._wezly("atmosfera_" + Pl["pow"].name)
    lw = w("LayerWeight", in_Blend=0.5)
    r1 = w("Math", operation="POWER", in_1=3.2)
    l(lw, r1, "Facing", 0)
    r2 = w("MapRange", in_1=0.50, in_2=0.97, in_3=1.0, in_4=0.0)
    r2.interpolation_type = "SMOOTHSTEP"
    l(lw, r2, "Facing", "Value")
    mn = w("Math", operation="MULTIPLY")
    l(r1, mn, 0, 0), l(r2, mn, 0, 1)
    sk = w("Math", operation="MULTIPLY_ADD", in_1=rabek, in_2=mgla)
    l(mn, sk, 0, 0)
    si = w("Value")
    si.outputs[0].default_value = 1.0
    raz = w("Math", operation="MULTIPLY")
    l(sk, raz, 0, 0), l(si, raz, 0, 1)
    e, t, a = w("Emission", in_Color=F.hex_(kolor, 1)), w("BsdfTransparent"), w("AddShader")
    l(raz, e, 0, "Strength"), l(t, a, 0, 0), l(e, a, 0, 1), l(a, out)
    v, f = superel((P + 0.42,) * 3, NN, 64)
    o = obiekt("atmosfera", siatka("atmosfera", v, f, m), Pl["glob"])
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return si


def atmosfera_klatka(si, kl, u):
    si.outputs[0].default_value = u
    si.outputs[0].keyframe_insert("default_value", frame=kl)


def ustaw_planete(Pl, kl, z, dol=False, chm=0.0, x=0.0):
    """z = wysokość trawy na podwórku w świecie; dol=True: planeta do góry nogami, x = przesunięcie w bok (domki mijają się obok siebie)."""
    s = Pl["pow"]
    s.location = (x, 0, z)
    s.rotation_quaternion = Q(Y, 180) if dol else Quaternion()
    F.nagraj(s, kl)
    chmury_klatka(Pl, kl, chm)


def chmury_klatka(Pl, kl, chm):
    Pl["chmury"].rotation_quaternion = Q(Z, chm)
    F.nagraj(Pl["chmury"], kl, loc=False)


# ------------------------------------------------------------------ dom z kocimi uszami
DOM_SK = 2.0                                      # dom w skali do kociaka: drzwi wyższe od niego
DOM = (-2.05, 3.47)                              # środek domu na podwórku
PROG = (DOM[0] - 0.04, 0.55)                     # próg przed drzwiami: tu się siada (przednia krawędź y = -0.30)
PROG_H = 0.24 * DOM_SK
SCIANA = "7FB2BE"                                # niebieskawy tynk: kremowe futro odcina się od ściany


def domek(rodzic, jasno=True, poz=DOM):
    k = pusty("domek", rodzic, (poz[0], poz[1], 0))
    k.scale = (DOM_SK,) * 3
    mk = m_kolor("dom_k", 0.75, 6.0, 0.35)
    w, g, h, dh = 2.7, 1.9, 2.25, 1.45
    zb = Zbior()
    dod = lambda r, p, kol, q=None, fz=0.05: zb.dodaj(*klocek(*r, fz, 2), kol, przes(*p, q))
    dod((w, g, h), (0, 0, h / 2), SCIANA, None, 0.08)
    bel = "7B4A2A"
    for sx in (-1, 1):
        dod((0.20, 0.20, h + 0.05), (sx * (w / 2 - 0.06), -g / 2 + 0.04, h / 2), bel)
    dod((w + 0.1, 0.16, 0.20), (0, -g / 2, h - 0.08), bel), dod((w + 0.1, 0.16, 0.16), (0, -g / 2, 0.10), bel)
    # szczyty: trójkąty pod dachem
    for y in (-g / 2 + 0.05, g / 2 - 0.05):
        t = np.array([(-w / 2, y - 0.04, h - 0.02), (w / 2, y - 0.04, h - 0.02), (0, y - 0.04, h + dh - 0.06), (-w / 2, y + 0.04, h - 0.02), (w / 2, y + 0.04, h - 0.02), (0, y + 0.04, h + dh - 0.06)])
        zb.dodaj(t, [(0, 1, 2), (4, 3, 5)], SCIANA), zb.dodaj(t, [(0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], SCIANA)
    # dach z dachówek (dwie połacie), każda trochę innego koloru
    q = np.random.default_rng(5)
    dl = math.hypot(w / 2 + 0.30, dh * (1 + 0.30 / (w / 2)))
    kat = math.degrees(math.atan2(dh, w / 2))
    for sx in (-1, 1):
        for r in range(7):
            u = (r + 0.5) / 7 * dl
            x, z = sx * u * math.cos(rad(kat)), h + dh - u * math.sin(rad(kat)) + 0.06
            for c in range(8):
                y = (c + 0.5 * (r % 2) - 3.75) * (g + 0.6) / 8
                if abs(y) > g / 2 + 0.36:
                    continue
                zb.dodaj(*klocek(dl / 7 * 1.28, (g + 0.6) / 8 * 0.96, 0.085, 0.035, 1), lin("C8452C") * q.uniform(0.75, 1.2),
                         przes(x + q.uniform(-0.01, 0.01), y, z + 0.012 * r, Q(Y, sx * kat - sx * 5)))
    dod((0.20, g + 0.66, 0.16), (0, 0, h + dh + 0.10), "A83420")
    for y in (-g / 2 + 0.10,):                                                        # kocie uszy na froncie dachu
        for sx in (-1, 1):
            v, f = F.obrotowa([(0.36, 0.0), (0.30, 0.10), (0.03, 0.66), (0.0, 0.68)], 4)
            zb.dodaj(v * np.array((1, 0.55, 1)), f, "C8452C", przes(sx * 0.60, y - 0.02, h + dh - 0.42, Q(Y, sx * 16) @ Q(Z, 45)))
            zb.dodaj(v * np.array((0.6, 0.4, 0.62)), f, "F2A0A0", przes(sx * 0.60, y - 0.13, h + dh - 0.32, Q(Y, sx * 16) @ Q(Z, 45)))
    dod((0.44, 0.44, 1.05), (0.86, 0.45, h + dh * 0.62), "9A938C"), dod((0.56, 0.56, 0.14), (0.86, 0.45, h + dh * 0.62 + 0.55), "7E7872")
    # drzwi z desek, okno, próg
    for i in range(4):
        dod((0.215, 0.10, 1.70), (-0.02 + (i - 1.5) * 0.22, -g / 2 - 0.05, 0.92), ("8E5A32", "9C6338")[i % 2], None, 0.02)
    for sx in (-1, 1):
        dod((0.12, 0.16, 1.84), (-0.02 + sx * 0.50, -g / 2 - 0.05, 0.95), bel)
    dod((1.14, 0.16, 0.14), (-0.02, -g / 2 - 0.05, 1.86), bel)
    v, f = superel((0.055, 0.05, 0.055), 2, 6)
    zb.dodaj(v, f, "F2C14E", przes(0.30, -g / 2 - 0.13, 0.90))
    dod((1.55, 0.95, 0.24), (0, -1.41, 0.12), "A8A29A", None, 0.04)
    zb.obiekt("dom_bryla", k, mk)
    ok = F.m_swiatlo("okno_domu", "FFB347", 7.0) if jasno else F.m_gladki("okno_ciemne2", "0C1420", 0.08, polysk=1.0)
    zr = Zbior()
    for x, z, a in ((0.93, 1.30, 0.44), (-0.98, 1.30, 0.44)):
        obiekt("szyba", siatka("szyba", *klocek(a, 0.05, a * 1.25, 0.02, 1), ok), k, (x, -g / 2 - 0.02, z))
        for r, p in (((a + 0.16, 0.12, 0.09), (0, 0.5)), ((a + 0.16, 0.12, 0.09), (0, -0.5)), ((0.09, 0.12, a * 1.25), (0.5, 0)), ((0.09, 0.12, a * 1.25), (-0.5, 0)), ((a, 0.07, 0.04), (0, 0)), ((0.04, 0.07, a * 1.25), (0, 0))):
            zr.dodaj(*klocek(*r, 0.02, 1), bel, przes(x + p[0] * (a + 0.07), -g / 2 - 0.05, z + p[1] * (a * 1.25 + 0.07)))
    v, f = superel((0.11, 0.04, 0.11), 2, 8)
    obiekt("judasz", siatka("judasz", v, f, ok), k, (-0.02, -g / 2 - 0.10, 1.48))
    zr.obiekt("ramy", k, mk)
    if jasno:
        R.swiatlo("POINT", (0.0, -g / 2 - 0.55, 1.95), (0, 0, 0), 150, "FFB050", 0.30, rodzic=k, nazwa="lampa_domu")
    return k


def kwiatki(rodzic, ile=26, ziarno=3, bez=()):
    """Drobne kwiatki w trawie; `bez` = [(x, y, r)] wolne miejsca."""
    q = np.random.default_rng(ziarno)
    zb = Zbior()
    kv, kf = superel((1, 1, 1), 2.4, 5)
    n = 0
    while n < ile:
        x, y = q.uniform(-4.6, 4.8), q.uniform(-4.6, 3.4)
        if any(math.hypot(x - a, y - b) < r for a, b, r in bez) or (abs(x - DOM[0]) < 3.2 and y > -0.5):
            continue
        n += 1
        z, kol = 0.0, ("FFFFFF", "FFD94A", "FF8FB8", "FFFFFF")[n % 4]
        zb.dodaj(kv * np.array((0.010, 0.010, 0.10)), kf, "3E8A30", przes(x, y, z + 0.10))
        for i in range(5):
            zb.dodaj(kv * np.array((0.034, 0.034, 0.016)), kf, kol, przes(x + 0.042 * math.cos(i * 1.257), y + 0.042 * math.sin(i * 1.257), z + 0.205))
        zb.dodaj(kv * 0.024, kf, "F7B52C" if kol != "FFD94A" else "B8641E", przes(x, y, z + 0.213))
    return zb.obiekt("kwiatki", rodzic, m_kolor("kwiaty", 0.6, 8.0, 0.1, sss=0.3))


# ------------------------------------------------------------------ niebo
def niebo(moc=0.55, dol="0A1238", gora="1B0F3D", mgl="6B2F8F", mgl2="1E6FA0"):
    """Granatowo-fioletowa noc z mgławicą; świeci słabo, resztę robią lampy."""
    bg = R.swiat("0A1030", moc)
    nt = bpy.context.scene.world.node_tree

    def w(typ, **k):
        x = nt.nodes.new("ShaderNode" + typ)
        for a, b in k.items():
            if a.startswith("in_"):
                x.inputs[int(a[3:]) if a[3:].isdigit() else a[3:]].default_value = b
            else:
                setattr(x, a, b)
        return x
    l = nt.links.new
    ko = w("TexCoord")
    sx = w("SeparateXYZ")
    l(ko.outputs["Generated"], sx.inputs[0])
    mr = w("MapRange", in_1=-0.45, in_2=0.45)
    l(sx.outputs[2], mr.inputs[0])
    gr = w("Mix", data_type="RGBA")
    gr.inputs[6].default_value, gr.inputs[7].default_value = F.hex_(dol, 1), F.hex_(gora, 1)
    l(mr.outputs[0], gr.inputs[0])
    akt = gr
    for sk, prog, kol, s in ((2.1, 0.50, mgl, 0.75), (3.0, 0.54, mgl2, 0.55)):
        n = w("TexNoise", in_Scale=sk, in_Detail=6.0, in_Roughness=0.62)
        l(ko.outputs["Generated"], n.inputs["Vector"])
        r = w("MapRange", in_1=prog, in_2=0.78, in_3=0.0, in_4=s)
        l(n.outputs[0], r.inputs[0])
        m = w("Mix", data_type="RGBA")
        m.inputs[7].default_value = F.hex_(kol, 1)
        l(r.outputs[0], m.inputs[0]), l(akt.outputs[2], m.inputs[6])
        akt = m
    l(akt.outputs[2], bg.inputs[0])


def gwiazdy(ile=1500, ziarno=9, r=3000):
    """Gwiazdy na całej sferze, daleko za planetami: kamera może patrzeć w każdą stronę."""
    q = np.random.default_rng(ziarno)
    v, f = superel((1, 1, 1), 2, 2)
    for kol, cz, moc in (("DCE8FF", 0.7, 9.0), ("FFE3B0", 0.3, 9.0)):
        zb = Zbior()
        for _ in range(int(ile * cz)):
            k = q.normal(0, 1, 3)
            zb.dodaj(v * 0.00042 * r * q.uniform(0.6, 2.2) ** 1.5, f, kol, przes(*(k / np.linalg.norm(k) * r)))
        o = zb.obiekt("gwiazdy" + kol, None, F.m_swiatlo("gwiazda" + kol, kol, moc))
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False


def slonce(poz, r=52.0, halo=380.0, moc=70.0, halo_moc=5.0):
    """Tarcza i miękka poświata na horyzoncie między planetami (same nie oświetlają: światło dają lampy). Zwrócone przodem do −Y."""
    v, f = F.obrotowa([(0.0, 0.0), (r, 0.0)], 64)
    o1 = obiekt("slonce", siatka("slonce", v, f, F.m_swiatlo("slonce", "FFF1D6", moc)), None, poz, (90, 0, 0))
    m, w, l, out = F._wezly("halo")
    ko = w("TexCoord")
    dl = w("VectorMath", operation="LENGTH")
    l(ko, dl, "Object", 0)
    u = w("MapRange", in_1=0.0, in_2=halo, in_3=1.0, in_4=0.0)
    l(dl, u, "Value", 0)
    kol = w("Mix", data_type="RGBA")
    kol.inputs[6].default_value, kol.inputs[7].default_value = F.hex_("D7689C", 1), F.hex_("FFD794", 1)
    l(u, kol, 0, 0)
    pw = w("Math", operation="POWER", in_1=5.0)
    l(u, pw)
    si = w("Math", operation="MULTIPLY", in_1=halo_moc)
    l(pw, si)
    e, t, a = w("Emission"), w("BsdfTransparent"), w("AddShader")
    l(kol, e, 2, "Color"), l(si, e, 0, "Strength"), l(t, a, 0, 0), l(e, a, 0, 1), l(a, out)
    v, f = F.obrotowa([(0.0, 0.0), (halo, 0.0)], 64)
    o2 = obiekt("halo", siatka("halo", v, f, m), None, (poz[0], poz[1] - 5.0, poz[2]), (90, 0, 0))
    for o in (o1, o2):
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o1, o2


def okruchy_lotu(N, x, y, z, ile=16, ziarno=4, predk=0.35, bez=None):
    """Kępki trawy, kamyki i listki, które odrywają się od ziemi, gdy druga planeta jest blisko."""
    q = np.random.default_rng(ziarno)
    kv, kf = superel((1, 1, 1), 3.4, 4)
    for i in range(ile):
        zb = Zbior()
        r = q.uniform(0.05, 0.15)
        if i % 3 == 0:
            zb.dodaj(kv * r, kf, "7A4A26"), zb.dodaj(kv * np.array((r * 1.04, r * 1.04, r * 0.36)), kf, "57A839", przes(0, 0, r * 0.75))
        elif i % 3 == 1:
            zb.dodaj(kv * np.array((r * 0.9, r * 0.7, r * 0.6)), kf, "8C8780")
        else:
            zb.dodaj(kv * np.array((r * 0.9, r * 0.45, r * 0.10)), kf, "6DB83C")
        o = zb.obiekt("okruch", None, m_kolor("ziemia"))
        while True:
            p = np.array([q.uniform(*x), q.uniform(*y), q.uniform(*z)])
            if bez is None or not bez(p):
                break
        os_, a0, w0, vz = Vector(q.normal(0, 1, 3)).normalized(), q.uniform(0, 360), q.uniform(-40, 40), predk * q.uniform(0.4, 1.3)
        for kl in range(-6, N + 9, 6):
            t = (kl - 1) / R.KL
            o.location = p + np.array((0.05 * math.sin(t + i), 0, vz * t))
            o.rotation_quaternion = Quaternion(os_, rad(a0 + w0 * t))
            F.nagraj(o, kl)


# ------------------------------------------------------------------ szklanka, butelka, mleko
SZ_R, SZ_H = 0.20, 0.50
BUT_H = 1.12


def m_mleko():
    return F.m_gladki("mleko", "FFFBF2", 0.22, polysk=0.7, sss=0.45, swieci=0.32)          # lekko świeci: w nocnej scenie ma być białe, nie szare


def m_szklo2():
    """Szkło bez załamania: przezroczyste, z wyraźnym odbiciem na brzegach."""
    if "szklo2" in F._mat:
        return F._mat["szklo2"]
    m, w, l, out = F._wezly("szklo2")
    lw = w("LayerWeight", in_Blend=0.42)
    mr = w("MapRange", in_1=0.0, in_2=1.0, in_3=0.10, in_4=0.85)
    l(lw, mr, "Facing", 0)
    tr, gl_, mx = w("BsdfTransparent", in_Color=(0.90, 0.96, 1.0, 1)), w("BsdfGlossy", in_Roughness=0.03, in_Color=(0.95, 0.98, 1, 1)), w("MixShader")
    l(mr, mx, 0, 0), l(tr, mx, 0, 1), l(gl_, mx, 0, 2), l(mx, out)
    F._mat["szklo2"] = m
    return m


def szklanka(mleko=0.0):
    """Zero w środku szklanki. Mleko rośnie od dna: `S["mleko"].scale.z`."""
    k = pusty("szklanka")
    r, h = SZ_R, SZ_H
    v, f = F.obrotowa([(0.0, -h / 2), (r * 0.84, -h / 2), (r * 0.88, -h / 2 + 0.02), (r, h / 2), (r - 0.018, h / 2 + 0.006), (r * 0.80, -h / 2 + 0.06), (0.0, -h / 2 + 0.055)], 40)
    obiekt("szklanka_s", siatka("szklanka_s", v, f, m_szklo2()), k)
    v, f = F.obrotowa([(0.0, 0.0), (r * 0.79, 0.0), (r * 0.955, 0.42), (r * 0.955, 0.425), (0.0, 0.43)], 40)
    m = obiekt("mleko_s", siatka("mleko_s", v, f, m_mleko()), k, (0, 0, -h / 2 + 0.058))
    m.scale = (1, 1, max(0.001, mleko))
    m.hide_render = mleko <= 0
    return dict(k=k, mleko=m)


def mleko_klatka(S, kl, u):
    m = S["mleko"]
    m.scale = (1, 1, max(0.02, u))
    m.keyframe_insert("scale", frame=kl)
    m.hide_render = u < 0.02
    m.keyframe_insert("hide_render", frame=kl)


def butelka():
    """Szklana butelka mleka. Zero w środku korpusu, szyjka w +Z; mleko zbiera się przy szyjce, bo ciągnie je druga planeta."""
    k = pusty("butelka")
    zew = [(0.0, -0.50), (0.25, -0.50), (0.28, -0.46), (0.28, 0.10), (0.25, 0.24), (0.14, 0.42), (0.115, 0.50), (0.115, 0.58), (0.135, 0.60), (0.135, 0.65), (0.105, 0.655), (0.085, 0.60)]
    v, f = F.obrotowa(zew, 40)
    obiekt("butelka_s", siatka("butelka_s", v, f, m_szklo2()), k)
    wew = [(0.0, -0.46), (0.25, -0.45), (0.258, -0.40), (0.258, 0.09), (0.23, 0.22), (0.12, 0.41), (0.09, 0.50), (0.088, 0.62), (0.0, 0.625)]
    m = pusty("mleko_bp", k, (0, 0, 0.62))                                            # skala liczona od szyjki
    v, f = F.obrotowa([(a, z - 0.62) for a, z in wew], 40)
    o = obiekt("mleko_b", siatka("mleko_b", v, f, m_mleko()), m)
    return dict(k=k, mleko=m, bryla=o)


def etykieta(B, tekst="MILK"):
    """Napis na butelce: płaskie litery lekko wygięte na korpusie."""
    cu = bpy.data.curves.new("etykieta", "FONT")
    cu.body, cu.align_x, cu.align_y, cu.size, cu.extrude = tekst, "CENTER", "CENTER", 0.21, 0.004
    try:
        cu.font = bpy.data.fonts.load(r"C:\Windows\Fonts\ariblk.ttf", check_existing=True)
    except RuntimeError:
        pass
    o = bpy.data.objects.new("etykieta", cu)
    bpy.context.scene.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    n = len(me.vertices)
    c = np.zeros(n * 3, np.float32)
    me.vertices.foreach_get("co", c)
    c = c.reshape(-1, 3)
    a = c[:, 0] / 0.285
    w = np.stack([(0.285 + c[:, 2]) * np.sin(a), -(0.285 + c[:, 2]) * np.cos(a), c[:, 1] - 0.16], 1)
    me.vertices.foreach_set("co", w.astype(np.float32).ravel())
    me.materials.clear()
    me.materials.append(F.m_gladki("napis_mleko", "1E63C8", 0.5))
    me.update()
    return obiekt("etykieta", me, B["k"])


def strumien():
    """Strużka mleka: walec o wysokości 1 w dół od zera; długość i położenie w kluczach."""
    s = np.linspace(0, 1, 28)
    p = np.stack([0.012 * np.sin(s * 9), 0.010 * np.sin(s * 7 + 1), -s], 1)
    v, f = F.rura(p, 0.052 * (1 - 0.34 * s) + 0.004 * np.sin(s * 21), 12)
    o = obiekt("strumien", siatka("strumien", v, f, m_mleko()))
    return o


def strumien_klatka(o, kl, gora, dol, gr=1.0):
    g, d = Vector(gora), Vector(dol)
    L = (g - d).length
    o.location = g
    o.rotation_quaternion = Vector((0, 0, -1)).rotation_difference((d - g).normalized()) if L > 1e-4 else Quaternion()
    o.scale = (gr, gr, max(0.001, L))
    F.nagraj(o, kl, sk=True)
    o.hide_render = L < 0.02 or gr < 0.05
    o.keyframe_insert("hide_render", frame=kl)


def krople(N, chwile, poz, ile=14, ziarno=2, w_gore=0.0):
    """Kropelki mleka: rozprysk przy szklance; `w_gore` > 0 = część odpływa w stronę drugiej planety."""
    q = np.random.default_rng(ziarno)
    v, f = superel((1, 1, 1), 2, 6)
    me = siatka("kropla_m", v, f, m_mleko())
    for i in range(ile):
        t0 = q.uniform(*chwile)
        p0 = np.array(poz) + q.normal(0, 0.05, 3) * np.array((1, 1, 0.4))
        a = q.uniform(0, 6.28)
        v0 = np.array((math.cos(a), math.sin(a), 0)) * q.uniform(0.15, 0.7) + np.array((0, 0, q.uniform(0.7, 1.7)))
        g = -4.5 if q.random() > w_gore else 0.5
        o = obiekt("kropla_m", me, None, p0, None, float(q.uniform(0.012, 0.034)))
        zy = q.uniform(0.5, 0.9) if g < 0 else 9.0
        for kl in range(-1, N + 3):
            t = (kl - 1) / R.KL - t0
            o.location = p0 + v0 * max(0, t) * (1 if g < 0 else 0.35) + np.array((0, 0, 0.5 * g * max(0, t) ** 2))
            o.keyframe_insert("location", frame=kl)
            o.hide_render = not 0 <= t < zy
            o.keyframe_insert("hide_render", frame=kl)


def wasy_z_mleka(K):
    """Mleczny wąs nad górną wargą: jedna gładka, nierówna smuga po policzkach, z kroplą w kąciku."""
    import kot as C
    H = K["B"]["glowa"]
    n, m = 60, 16
    x = np.linspace(-0.335, 0.335, n + 1)
    a = np.abs(x)
    y = -C.GD - 0.048 - 0.130 * np.maximum(0.0, 1 - (np.maximum(a - 0.165, 0) / 0.2) ** 2.4) ** (1 / 2.4)      # po policzkach, przed futrem; środek bez wcięcia (wyglądał jak dwa zęby)
    y = np.convolve(np.pad(y, 3, mode="edge"), np.ones(7) / 7, "valid")
    zz = 0.72 - 0.322 - 0.30 * a * a
    w = np.sqrt(np.maximum(0.0, 1 - (a / 0.337) ** 4))                                                  # zwęża się do kącików
    gora = 0.040 * w * (1 + 0.10 * np.sin(x * 17 + 0.6))
    dol = w * (0.046 + 0.010 * np.sin(x * 12 + 0.4)) + 0.034 * np.exp(-((x - 0.250) / 0.034) ** 2)
    st = np.gradient(np.stack([x, y], 1), axis=0)
    st /= np.linalg.norm(st, axis=1)[:, None]
    nor = np.stack([st[:, 1], -st[:, 0]], 1)                                                            # w poziomie, na zewnątrz pyska
    fi = np.linspace(0, 2 * math.pi, m, endpoint=False)
    v = []
    for i in range(n + 1):
        for q in fi:
            g = 0.040 * (0.25 + 0.75 * w[i]) * math.cos(q)
            v.append((x[i] + nor[i, 0] * g, y[i] + nor[i, 1] * g, zz[i] + math.sin(q) * (gora[i] if math.sin(q) > 0 else dol[i])))
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)]
    f += [tuple(range(m))[::-1], tuple(range(n * m, n * m + m))]
    obiekt(K["imie"] + "_wasM", siatka("wasM", np.array(v), f, m_mleko()), H)
