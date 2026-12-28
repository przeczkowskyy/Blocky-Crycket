# -*- coding: utf-8 -*-
"""Nowe rzeczy odcinka 2: Blocky (Forest Slime), pęknięta deska z gwoździami, młotek, Rock on a Stick, talerz z napisem, namiot z kołdry."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import film as F
import plan_brama as P
import rezyser as R
from film import klocek, obiekt, pusty, rad, siatka, superel

RNG = np.random.default_rng(21)
Q = lambda os_, st: Quaternion(os_, rad(st))
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


# ------------------------------------------------------------------ Blocky
SW, SG, SH = 0.52, 0.47, 0.45                   # półwymiary: szerokość, głębokość, wysokość (świat, skala 1)


GLOW = 0.62


def _m_galareta():
    """Galareta: światło wchodzi w głąb i wychodzi zielone; `blask` (własność obiektu) zapala turkus w środku."""
    if "galareta" in F._mat:
        return F._mat["galareta"]
    m, w, l, out = F._wezly("galareta")
    ko, sx = w("TexCoord"), w("SeparateXYZ")
    l(ko, sx, "Object")
    ra = w("ValToRGB")
    e = ra.color_ramp.elements
    e[0].position, e[0].color = 0.0, F.hex_("1F9A3C", 1)
    e[1].position, e[1].color = 1.0, F.hex_("7BEA6B", 1)
    mr = w("MapRange", in_1=0.0, in_2=2 * SH)
    l(sx, mr, 2, 0)
    l(mr, ra)
    bl = w("Attribute", attribute_type="OBJECT", attribute_name="blask")
    mx = w("Mix", data_type="RGBA")
    mx.inputs[7].default_value = F.hex_("0E8E86", 1)
    pol = w("Math", operation="MULTIPLY", in_1=0.80)
    l(bl, pol, "Fac")
    l(pol, mx, 0, 0), l(ra, mx, 0, 6)
    p = w("BsdfPrincipled", in_Roughness=0.10, in_IOR=1.36)
    p.inputs["Transmission Weight"].default_value = 0.30
    p.inputs["Subsurface Weight"].default_value = 0.85
    p.inputs["Subsurface Radius"].default_value = (0.35, 0.85, 0.40)
    p.inputs["Subsurface Scale"].default_value = 0.35
    p.inputs["Coat Weight"].default_value = 1.0
    p.inputs["Coat Roughness"].default_value = 0.03
    l(mx, p, 2, "Base Color")
    # poświata: miękka plama w środku ciała, gaśnie ku krawędziom — jak lampka w galaretce
    sr = w("VectorMath", operation="SUBTRACT", in_1=(0.0, 0.0, 0.40))
    l(ko, sr, "Object")
    sp = w("VectorMath", operation="MULTIPLY", in_1=(1.0, 0.35, 1.05))
    l(sr, sp)
    od = w("VectorMath", operation="LENGTH")
    l(sp, od)
    po = w("MapRange", interpolation_type="SMOOTHERSTEP", in_1=0.0, in_2=0.60, in_3=1.0, in_4=0.0)
    l(od, po, 1, 0)
    mn = w("Math", operation="MULTIPLY")
    l(po, mn), l(bl, mn, "Fac", 1)
    si = w("Math", operation="MULTIPLY_ADD", in_1=GLOW, in_2=0.0)
    l(mn, si)
    p.inputs["Emission Color"].default_value = F.hex_("22E0C0", 1)
    l(si, p, 0, "Emission Strength")
    sz = w("TexNoise", in_Scale=5.0, in_Detail=1.0)
    l(ko, sz, "Object", "Vector")
    b = w("Bump", in_Strength=0.12, in_Distance=0.05)
    l(sz, b, 0, "Height"), l(b, p, 0, "Normal")
    l(p, out)
    F._mat["galareta"] = m
    return m


def _cialo(v):
    """Kostka z gry: miękkie krawędzie, dół szerszy i spłaszczony pod własnym ciężarem."""
    v = v.copy()
    z = (v[:, 2] / SH + 1) / 2                                                 # 0 dół … 1 góra
    k = 1 + 0.09 * (1 - z) ** 1.6 - 0.05 * z ** 2
    v[:, 0] *= k
    v[:, 1] *= k
    v[:, 2] = np.where(v[:, 2] < 0, v[:, 2] * 0.97, v[:, 2]) + SH + 0.03 * np.cos(v[:, 0] / SW * 1.7) * z
    v[:, 2] = np.maximum(v[:, 2], 0.004)
    return v


def slime():
    """Zwraca części; ruch: slime_poza(). Patrzy w −Y, stoi na z = 0."""
    r = pusty("slime")
    c = pusty("slime_c", r)                                                    # zgniatanie i przechył wokół podstawy
    v, f = superel((SW, SG, SH), 5.0, 30, _cialo)
    me = siatka("slime_cialo", v, f, _m_galareta())
    o = obiekt("slime_cialo", me, c)
    o["blask"] = 0.0
    o.shape_key_add(name="b")
    u = v[:, 1] / SG                                                           # −1 przód … +1 tył
    for n, przod, tyl in (("przod", 1.10, 0.66), ("tyl", 0.90, 1.0)):          # przeciskanie: najpierw nadyma się przód, tył zostaje w dziurze
        k = o.shape_key_add(name=n)
        s = tyl + (przod - tyl) * np.array([F.gl(-q, -0.55, 0.35) for q in u])
        q = v.copy()
        q[:, 0] *= s
        q[:, 2] = SH + (q[:, 2] - SH) * np.minimum(s, 1.04)
        k.data.foreach_set("co", q.astype(np.float32).ravel())
    k = o.shape_key_add(name="fala")                                           # drżenie galarety: boki w przeciwnych fazach
    q = v.copy()
    q[:, 0] += 0.06 * np.sin(v[:, 2] / SH * 3.1) * np.sign(v[:, 0]) * (np.abs(v[:, 0]) / SW) ** 2
    q[:, 1] -= 0.05 * np.sin(v[:, 2] / SH * 3.1) * np.sign(v[:, 1]) * (np.abs(v[:, 1]) / SG) ** 2
    k.data.foreach_set("co", q.astype(np.float32).ravel())
    # pęcherzyki i jądro w środku
    ba = F.m_gladki("babel", "D9FFE0", 0.05, przezr=0.7, swieci=0.10)
    for i in range(11):
        rr = float(RNG.uniform(0.012, 0.034))
        obiekt("slime_babel", siatka("babel", *superel((rr,) * 3, 2, 6), ba), c,
               (RNG.uniform(-0.36, 0.36), -SG * 0.86 + RNG.uniform(0, 0.05), RNG.uniform(0.60, 0.80)))
    # twarz: czarne lśniące oczy z dwoma błyskami, różowe policzki, mały pyszczek
    tw = pusty("slime_twarz", c, (0, -SG * 1.015, 0.47))
    cz = F.m_gladki("slime_oko", "050807", 0.10, polysk=1.0)
    bi = F.m_swiatlo("slime_blysk", "FFFFFF", 2.2)
    zi = F.m_gladki("slime_oko_dol", "1E7A46", 0.2, polysk=1.0, swieci=0.25)
    ro = F.m_gladki("slime_policzek", "FF7E86", 0.35, polysk=0.6, swieci=0.10)
    S = dict(root=r, cialo=c, siatka=o, twarz=tw, oczy=[])
    for zn in (1, -1):
        e = pusty("slime_oko", tw, (zn * 0.235, 0.0, 0.035))
        obiekt("slime_oko_g", siatka("slime_oko_g", *superel((0.105, 0.055, 0.130), 2.1, 14), cz), e)
        obiekt("slime_oko_z", siatka("slime_oko_z", *superel((0.052, 0.016, 0.036), 2.1, 10), zi), e, (0.004, -0.046, -0.066), (8, 0, 0))
        b = pusty("slime_blyski", e)
        obiekt("slime_b1", siatka("slime_b1", *superel((0.040, 0.014, 0.044), 2, 10), bi), b, (-0.030, -0.050, 0.050))
        obiekt("slime_b2", siatka("slime_b2", *superel((0.017, 0.010, 0.017), 2, 8), bi), b, (0.044, -0.046, -0.026))
        obiekt("slime_pol", siatka("slime_pol", *superel((0.075, 0.018, 0.042), 2.2, 10), ro), tw, (zn * 0.375, 0.022, -0.115))
        S["oczy"].append((e, b))
    u = pusty("slime_usta", tw, (0, -0.012, -0.125))
    obiekt("slime_usta_g", siatka("slime_usta_g", *superel((0.085, 0.030, 0.075), 2.2, 14, lambda q: np.stack([q[:, 0] * (1 + 0.25 * q[:, 2] / 0.075), q[:, 1], q[:, 2]], 1)),
                                  F.m_gladki("slime_paszcza", "2A0710", 0.4)), u)
    obiekt("slime_jezyk", siatka("slime_jezyk", *superel((0.052, 0.020, 0.032), 2.2, 10), F.m_gladki("slime_jezyk", "F2757F", 0.3, polysk=0.7)), u, (0, -0.016, -0.036))
    S["usta"] = u
    # listek z czubka (jak na ikonie w grze)
    li = pusty("slime_listek", c, (0, 0.02, 2 * SH + 0.02))
    lz = F.m_gladki("lisc", "4E9A2C", 0.35, polysk=0.4, sss=0.25)
    obiekt("slime_lodyga", siatka("slime_lodyga", *F.rura([(0, 0, -0.05), (0.004, 0, 0.05), (0, 0, 0.13)], [0.022, 0.018, 0.014], 8), lz), li)
    for zn, sk, kat in ((1, 1.0, 34), (-1, 0.86, 30)):
        n = 14
        v2, f2 = [], []
        for i in range(n + 1):
            x = i / n
            sz = 0.085 * math.sin(math.pi * x ** 0.8) ** 0.9 if 0 < x < 1 else 0.0
            for j in range(5):
                q = j / 4 * 2 - 1
                v2.append((zn * x * 0.27, q * sz, 0.035 * math.sin(x * 2.6) - 0.020 * (1 - abs(q)) + 0.05 * x))
        for i in range(n):
            for j in range(4):
                a = i * 5 + j
                f2.append((a, a + 1, a + 6, a + 5) if zn < 0 else (a, a + 5, a + 6, a + 1))
        q = obiekt("slime_lisc", siatka("slime_lisc", v2, f2, lz), li, (0, 0, 0.115), None, sk)
        q.rotation_quaternion = Q(Y, -zn * kat) @ Q(Z, 8)
        so = q.modifiers.new("gr", "SOLIDIFY")
        so.thickness = 0.014
    S["listek"] = li
    s = R.swiatlo("POINT", (0, 0, 0), moc=0, kolor="46E6D6", rozm=0.30, nazwa="slime_sw", rodzic=r)
    s.location = (0, 0, 0.55)
    s.visible_camera = s.visible_transmission = False                          # bez tego przez galaretę widać białą kulę światła
    S["swiatlo"] = s
    # światło jądra ma oświetlać otoczenie, nie przebijać skorupy od środka
    ko = bpy.data.collections.new("bez_slime")
    for q in r.children_recursive:
        if q.type == "MESH":
            ko.objects.link(q)
    s.light_linking.blocker_collection = ko
    for q in ko.collection_objects:
        q.light_linking.link_state = "EXCLUDE"
    return S


_sprez = {}


def slime_poza(S, kl, poz, kier=0.0, wys=1.0, przechyl=0.0, pochyl=0.0, usta=(0.55, 0.22), mrug=0.0, patrz=(0.0, 0.0), przod=0.0, tyl=0.0, fala=0.0, blask=0.0,
               listek=(0.0, 0.0), dl=1.0, sz=None, oko=1.0, moc=46.0):
    """wys = ściśnięcie w pionie (objętość zostaje), dl = wydłużenie w przód, sz = wymuszona szerokość, usta = (szerokość, wysokość) 0..1+."""
    S["root"].location = poz
    S["root"].rotation_quaternion = Q(Z, kier)
    F.nagraj(S["root"], kl)
    c = S["cialo"]
    b = 1 / math.sqrt(max(0.2, wys))
    c.scale = (sz if sz else b / math.sqrt(dl), b * dl, wys)
    c.rotation_quaternion = Q(X, pochyl) @ Q(Y, przechyl)
    F.nagraj(c, kl, loc=False, sk=True)
    ks = S["siatka"].data.shape_keys.key_blocks
    for n, w in (("przod", przod), ("tyl", tyl), ("fala", fala)):
        ks[n].slider_min = -2
        ks[n].value = w
        ks[n].keyframe_insert("value", frame=kl)
    S["siatka"]["blask"] = float(blask)
    S["siatka"].keyframe_insert('["blask"]', frame=kl)
    S["swiatlo"].data.energy = moc * blask
    S["swiatlo"].data.keyframe_insert("energy", frame=kl)
    for e, bl in S["oczy"]:
        e.scale = (oko * (1 + 0.10 * mrug), 1, oko * max(0.07, 1 - 0.93 * mrug))
        F.nagraj(e, kl, loc=False, rot=False, sk=True)
        bl.location = (patrz[0], 0, patrz[1])
        bl.scale = (1, 1, 1) if mrug < 0.6 else (0.001,) * 3
        F.nagraj(bl, kl, rot=False, sk=True)
    S["usta"].scale = (max(0.05, usta[0]), 1, max(0.08, usta[1]))
    F.nagraj(S["usta"], kl, loc=False, rot=False, sk=True)
    S["listek"].rotation_quaternion = Q(X, listek[0]) @ Q(Y, listek[1])
    F.nagraj(S["listek"], kl, loc=False)


# ------------------------------------------------------------------ deska z pęknięciem i trzy gwoździe
DESKA = (P.DZ[0], 0.19, -0.01)                                                 # środek dolnej krawędzi; deska: szer. 1.19, wys. 0.97, lico y = 0.1525
LICO = 0.19 - 0.0375
GW = ((-0.985, 0.27), (0.045, 0.33), (-0.22, 0.895))                            # trzy poranne gwoździe (x, z); ostatni wbija babcia w ujęciu 1


def gwozdz(dl=0.21, sk=1.0):
    """Nowy stalowy gwóźdź: łepek w (0,0,0), trzpień w +Y."""
    m = F.m_tekstura("stal", "metal", 0.9, (0.70, 0.72, 0.78), 1.5, (0.10, 0.45), 0.2, 0.004, metal=1.0, roznica=0.0, nasyc=0.2)
    k = pusty("gwozdzN")
    k.scale = (sk,) * 3
    v, f = F.obrotowa([(0.0, -0.022), (0.030, -0.020), (0.042, -0.010), (0.042, 0.004), (0.014, 0.010), (0.012, dl * 0.86), (0.0, dl)], 18)
    obiekt("gwozdzN", siatka("gwozdzN", np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1), f, m), k)
    return k


def gwozdz_wbity(i, wystaje=0.0):
    g = gwozdz()
    g.location = (GW[i][0], LICO - 0.004 - wystaje, GW[i][1])
    g.rotation_quaternion = Q(Z, (4, -5, 3)[i]) @ Q(X, (-3, 2, 2)[i])
    return g


def deska_peknieta(M, W):
    """Zastępuje luźną deskę z odcinka 1: ta sama deska, teraz z podłużnym pęknięciem (przez nie słychać głos). Obrót X wokół dolnej krawędzi = upadek."""
    for o in [W["deska"]] + list(W["deska"].children_recursive):
        o.hide_render = True
        o.location.z -= 50                                                     # poza kadr i poza wykrywacz przenikania
    k = pusty("deska2", None, DESKA)
    w, g, h = 1.19, 0.075, 0.97
    srodek = lambda x: 0.625 + 0.030 * np.sin(x * 7 + 1) + 0.014 * np.sin(x * 23) + 0.05 * x
    szpara = lambda x: 0.030 * np.clip((0.34 - x) / 0.75, 0, 1) ** 0.7 * (1 + 0.35 * np.sin(x * 31))   # szeroka po lewej, zamyka się po prawej
    v, f = klocek(w, g, h, 0.018, 9)
    for gora in (True, False):
        q = v.copy()
        x = q[:, 0]
        gr = srodek(x) + (szpara(x) if gora else -szpara(x))
        z = (q[:, 2] / h + 0.5)
        q[:, 2] = gr + (h - gr) * z if gora else gr * z
        q[:, 1] += 0.010 * np.sin(x * 9 + (2 if gora else 0)) * (1 if gora else -1) * 0.4
        q[:, 2] += 0.012 * np.sin(x * 17) * (z > 0.9) * gora
        obiekt("deska_g" if gora else "deska_d", siatka("deska2", q, f, M["deska"]), k)
    v, f = superel((0.04, 0.035, 0.04), 2, 6)                                  # stary gwóźdź, na którym wisiała
    obiekt("gwozdz_st", siatka("gwozdz_st", v, f, M["zelazo"]), k, (-0.42, -0.045, 0.93))
    # czarne tło tuż za deską: szpara jest zawsze czarna, niezależnie od kąta kamery
    obiekt("deska_t", siatka("deska_t", *klocek(w - 0.05, 0.012, h - 0.05, 0.003, 1), M["czern"]), k, (0, 0.046, h / 2))
    W["deska2"] = k
    return k


def deska_lezy(W):
    """Deska po upadku: płasko na bruku przed dziurą."""
    W["deska2"].location = (DESKA[0], DESKA[1], 0.045)
    W["deska2"].rotation_quaternion = Q(Z, 3) @ Q(X, 90)


# ------------------------------------------------------------------ młotek i broń
def mlotek():
    """Chwyt w (0,0,0), trzonek w +Z, obuch na z = 0.50; bije w kierunku +Y."""
    st = F.m_tekstura("stal", "metal", 0.9, (0.70, 0.72, 0.78), 1.5, (0.10, 0.45), 0.2, 0.004, metal=1.0, roznica=0.0, nasyc=0.2)
    dr = F.m_tekstura("trzonek", "stol", 1.4, (0.70, 0.42, 0.24), 1.0, (0.2, 0.6), 0.5, 0.01, roznica=0.0)
    k = pusty("mlotek")
    v, f = F.rura([(0, 0, -0.17), (0, 0, -0.15), (0.004, 0, 0.05), (0, 0, 0.30), (0, 0, 0.57)], [0.034, 0.040, 0.034, 0.028, 0.030], 12)
    obiekt("mlotek_t", siatka("mlotek_t", v, f, dr), k)
    v, f = F.obrotowa([(0.0, -0.135), (0.052, -0.13), (0.062, -0.115), (0.062, -0.075), (0.046, -0.055), (0.052, 0.0), (0.046, 0.055), (0.066, 0.075), (0.070, 0.118), (0.060, 0.133), (0.0, 0.136)], 24)
    obiekt("mlotek_o", siatka("mlotek_o", np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1), f, st), k, (0, 0, 0.50))
    return k


def bron(sznur=True):
    """Rock on a Stick: chwyt w (0,0,0), kij od z = −0.30 do 0.86, kamień na górze przywiązany czerwoną włóczką."""
    k = pusty("bron")
    dr = F.m_tekstura("kij", "deski", 1.1, (0.62, 0.44, 0.30), 0.95, (0.4, 0.9), 0.9, 0.02, roznica=0.0, nasyc=0.8)
    ka = F.m_tekstura("kamien_b", "mur2", 1.3, (0.62, 0.66, 0.74), 0.95, (0.4, 0.9), 0.9, 0.03, roznica=0.0, nasyc=0.4)
    p = [(0.0, 0, -0.30), (0.012, 0.004, -0.12), (-0.006, 0, 0.08), (0.010, -0.006, 0.34), (-0.004, 0.004, 0.60), (0.006, 0, 0.86)]
    v, f = F.rura(p, [0.034, 0.040, 0.043, 0.040, 0.043, 0.036], 12)
    obiekt("bron_kij", siatka("bron_kij", v, f, dr), k)
    v, f = F.rura([(0.0, 0, 0.18), (0.06, -0.02, 0.25), (0.075, -0.02, 0.31)], [0.022, 0.017, 0.006], 8)          # ułamana gałązka
    obiekt("bron_sek", siatka("bron_sek", v, f, dr), k)

    def kam(q):
        n = np.sin(q @ np.array([[9, 3, 1], [2, 8, -4], [-3, 2, 9]]).T + np.array([1, 2, 3])).sum(1, keepdims=True)
        return q * (1 + 0.055 * n)
    v, f = superel((0.235, 0.165, 0.185), 3.2, 14, kam)
    obiekt("bron_kamien", siatka("bron_kamien", v, f, ka), k, (0.02, -0.105, 0.72), (0, 12, 0))
    if sznur:
        cz = F.m_tekstura("szalik", "welna", 1.5, (0.80, 0.045, 0.035), 3.0, (0.7, 1), 1.0, 0.045, roznica=0.0, nasyc=0.1)
        zw = pusty("bron_sznur", k)
        for i, (kat, dz) in enumerate(((38, 0.0), (33, 0.045), (43, -0.045), (-36, 0.0), (-31, 0.045), (-42, -0.045))):
            v, f = F.torus(1.0, 0.055, 34, 7)
            v = np.stack([v[:, 0] * 0.232, v[:, 2] * 0.222, v[:, 1] * 0.30], 1)
            obiekt("bron_petla", siatka("bron_petla", v, f, cz), zw, (0.01, -0.075, 0.72 + dz), (0, kat, 0))
        s = np.linspace(0, 1, 70)
        for z0, z1, n in ((0.40, 0.55, 6.0),):
            a = s * n * 2 * math.pi
            v, f = F.rura(np.stack([0.054 * np.cos(a), 0.054 * np.sin(a), z0 + (z1 - z0) * s], 1), 0.016, 6)
            obiekt("bron_owoj", siatka("bron_owoj", v, f, cz), zw)
        for x, y in ((0.10, -0.16), (0.02, -0.20)):
            v, f = F.rura([(0.0, -0.05, 0.42), (x * 0.7, y * 0.7, 0.36), (x, y, 0.24), (x * 1.1, y * 0.9, 0.14)], 0.014, 6)
            obiekt("bron_ogon", siatka("bron_ogon", v, f, cz), zw)
        k["sznur"] = zw.name
    return k


def nitka(r=0.014):
    """Napięta włóczka między dwoma punktami: nitka_klatka(o, kl, p, q)."""
    cz = F.m_tekstura("szalik", "welna", 1.5, (0.80, 0.045, 0.035), 3.0, (0.7, 1), 1.0, 0.045, roznica=0.0, nasyc=0.1)
    v, f = F.rura([(0, 0, 0), (0, 0, 0.5), (0, 0, 1)], r, 7)
    return obiekt("nitka", siatka("nitka", v, f, cz))


def nitka_klatka(o, kl, p, q):
    d = Vector(q) - Vector(p)
    o.location = p
    o.rotation_quaternion = Vector(Z).rotation_difference(d)
    o.scale = (1, 1, max(1e-3, d.length))
    F.nagraj(o, kl, sk=True)


# ------------------------------------------------------------------ talerz
LITERY = {
    "D": [[(0, 0), (0.02, 1)], [(-0.05, 0.98), (0.5, 0.92), (0.78, 0.55), (0.6, 0.12), (-0.04, 0.0)]],
    "O": [[(0.42, 1), (0.08, 0.8), (0.0, 0.38), (0.28, 0.0), (0.66, 0.08), (0.8, 0.52), (0.62, 0.9), (0.30, 1.02)]],
    "N": [[(0, 0), (0.03, 1)], [(0.0, 1.02), (0.74, -0.02)], [(0.74, -0.04), (0.72, 1.05)]],
    "'": [[(0.10, 1.10), (0.04, 0.74)]],
    "T": [[(-0.04, 1.02), (0.86, 0.96)], [(0.42, 1), (0.40, -0.04)]],
    "L": [[(0.02, 1.04), (0.0, 0)], [(-0.03, 0.02), (0.66, -0.02)]],
    "K": [[(0, 0), (0.02, 1.04)], [(0.72, 1.0), (0.02, 0.42)], [(0.18, 0.56), (0.78, -0.04)]],
    "F": [[(0, -0.04), (0.02, 1)], [(-0.04, 1.0), (0.70, 1.02)], [(0.0, 0.52), (0.54, 0.55)]],
    "R": [[(0, -0.03), (0.02, 1)], [(-0.03, 1.0), (0.58, 0.93), (0.62, 0.62), (0.0, 0.48)], [(0.22, 0.48), (0.78, -0.05)]],
    "M": [[(0, -0.03), (0.10, 1)], [(0.10, 1.02), (0.46, 0.30)], [(0.46, 0.30), (0.86, 1.03)], [(0.86, 1.0), (0.95, -0.04)]],
    "E": [[(0, 0), (0.02, 1)], [(-0.03, 1.0), (0.66, 1.03)], [(0.0, 0.50), (0.50, 0.54)], [(-0.02, 0.0), (0.70, -0.02)]],
}
SZER_LIT = {"'": 0.32, " ": 0.45, "M": 1.18}
WIERSZE = (("DON'T", 0.115, 0.130), ("LOOK", -0.045, 0.130), ("FOR ME", -0.200, 0.112))   # tekst, wysokość linii (dolna krawędź), wielkość liter


def _maska_napisu(n=1024, bok=1.0):
    """Mapa rys 0..1 na kwadracie bok × bok (jednostki talerza): grube rysy z ostrymi końcami i cieńsze zadrapania obok."""
    os_ = (np.arange(n) + 0.5) / n * bok - bok / 2
    xx, yy = np.meshgrid(os_, os_)
    poz = np.full((n, n), -1.0, np.float32)
    r = np.random.default_rng(4)

    def rysa(p, gr):
        p = np.asarray(p, float)
        # zagęszczenie i drżenie pazura
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        m = max(4, int(s[-1] / 0.018))
        t = np.linspace(0, s[-1], m + 1)
        q = np.stack([np.interp(t, s, p[:, i]) for i in (0, 1)], 1) + r.normal(0, 0.0024, (m + 1, 2))
        for i in range(m):
            a, b = q[i], q[i + 1]
            u0, u1 = t[i] / s[-1], t[i + 1] / s[-1]
            g = gr * (0.45 + 0.75 * math.sin(math.pi * min(1, max(0.0, (u0 + u1) / 2 * 0.86 + 0.10)))) * (1 + r.normal(0, 0.07))
            x0, x1 = sorted((a[0], b[0]))
            y0, y1 = sorted((a[1], b[1]))
            mm = 0.035
            i0, i1 = np.searchsorted(os_, (y0 - mm, y1 + mm))
            j0, j1 = np.searchsorted(os_, (x0 - mm, x1 + mm))
            X_, Y_ = xx[i0:i1, j0:j1], yy[i0:i1, j0:j1]
            d = b - a
            w = np.clip(((X_ - a[0]) * d[0] + (Y_ - a[1]) * d[1]) / (d @ d + 1e-12), 0, 1)
            od = np.hypot(X_ - a[0] - w * d[0], Y_ - a[1] - w * d[1])
            poz[i0:i1, j0:j1] = np.maximum(poz[i0:i1, j0:j1], (g - od) / 0.0045)
    for txt, y, h in WIERSZE:
        sz = sum(SZER_LIT.get(c, 1.0) for c in txt) * h * 0.92 - 0.12 * h
        x = -sz / 2
        for c in txt:
            for k in LITERY.get(c, []):
                off = r.normal(0, 0.006, 2)
                kr = [(x + a * h * 0.80 + off[0], y + b * h + off[1] + 0.10 * (x + a * h * 0.8) * 0.3) for a, b in k]
                rysa(kr, 0.0125)
                if r.random() < 0.55:
                    rysa([(a + 0.020, b - 0.008) for a, b in kr[:2]], 0.0036)
            x += SZER_LIT.get(c, 1.0) * h * 0.92
    return np.clip(poz * 0.5 + 0.5, 0, 1)


def talerz(napis=True, sk=0.74):
    """Talerzyk po torcie (ta sama porcelana i obwódka); wierzch w +Z, napis czytany od strony −Y (dół liter ku −Y)."""
    k = pusty("talerzN")
    k.scale = (sk,) * 3
    m, w, l, out = F._wezly("porcelana_rysy")
    p = w("BsdfPrincipled", in_Roughness=0.14)
    p.inputs["Coat Weight"].default_value = 1.0
    p.inputs["Coat Roughness"].default_value = 0.04
    p.inputs["Base Color"].default_value = F.hex_("E9EEF4", 1)
    if napis:
        n = 1024
        ma = _maska_napisu(n)
        im = bpy.data.images.new("rysy", n, n, float_buffer=True, is_data=True)
        px = np.ones((n, n, 4), np.float32)
        px[..., :3] = ma[..., None]
        im.pixels.foreach_set(px.ravel())
        im.update()
        im.pack()
        ko, mp = w("TexCoord"), w("Mapping", in_Location=(0.5, 0.5, 0))
        t = w("TexImage", extension="CLIP")
        t.image = im
        l(ko, mp, "Object"), l(mp, t)
        ge, sx = w("NewGeometry"), w("SeparateXYZ")                             # tylko wierzch talerza
        l(ko, sx, "Normal")
        go = w("Math", operation="GREATER_THAN", in_1=0.0)
        l(sx, go, 2)
        mn = w("Math", operation="MULTIPLY")
        l(t, mn), l(go, mn, 0, 1)
        mx = w("Mix", data_type="RGBA")
        mx.inputs[6].default_value = F.hex_("E9EEF4", 1)
        mx.inputs[7].default_value = F.hex_("2B1A16", 1)
        l(mn, mx, 0, 0), l(mx, p, 2, "Base Color")
        mr = w("MapRange", in_3=0.14, in_4=0.9)
        l(mn, mr), l(mr, p, 0, "Roughness")
        b = w("Bump", in_Strength=1.0, in_Distance=0.02, invert=True)
        l(mn, b, 0, "Height"), l(b, p, 0, "Normal")
    l(p, out)
    v, f = F.obrotowa([(0.0, 0.0), (0.26, 0.0), (0.33, 0.012), (0.46, 0.070), (0.472, 0.082), (0.462, 0.090), (0.445, 0.086), (0.36, 0.044), (0.0, 0.034)], 72)
    obiekt("talerzN", siatka("talerzN", v, f, m), k)
    v, f = F.torus(0.450, 0.0085, 60, 6)
    obiekt("talerzN_ob", siatka("talerzN_ob", v[:, [0, 2, 1]], f, F.m_gladki("nieb", "3A62B8", 0.3)), k, (0, 0, 0.088))
    return k


# ------------------------------------------------------------------ namiot z kołdry
def namiot(poz=(0, 0, 0), W=1.75, H=3.25, D=2.6):
    """Kołdra przewieszona nad głową: wejście od −Y, z tyłu zwieszona do podłogi. Brakuje jednej łatki — tej z mankietu taty."""
    na, nv = 72, 40
    v = []
    for i in range(nv + 1):
        q = i / nv
        y = -0.95 + D * q
        kz = math.sqrt(max(0.0, 1 - (q * 0.985) ** 3.2))
        for j in range(na + 1):
            a = math.pi * j / na
            c, s = math.cos(a), math.sin(a)
            x = W * math.copysign(abs(c) ** 0.80, c) * (0.82 + 0.18 * kz)
            z = H * s ** 0.78 * (0.10 + 0.90 * kz)
            fa = 0.045 * math.sin(a * 15 + q * 5) * (1 - s ** 2 * 0.6) + 0.03 * math.sin(q * 17 + a * 3)
            v.append((x + fa * c, y + 0.05 * math.sin(a * 6), max(0.02, z + fa * s - 0.10 * math.sin(math.pi * q) * s)))
    v = np.array(v)
    ax, ay = (0.265, 0.345), (0.30, 0.49)                                        # okienko po brakującej łatce (kąt, głębokość)
    f, brzeg = [], []
    for i in range(nv):
        for j in range(na):
            if ax[0] <= (j + 0.5) / na <= ax[1] and ay[0] <= (i + 0.5) / nv <= ay[1]:
                continue
            f.append((i * (na + 1) + j, (i + 1) * (na + 1) + j, (i + 1) * (na + 1) + j + 1, i * (na + 1) + j + 1))
    k = pusty("namiot", None, poz)
    o = obiekt("namiot", siatka("namiot", v, f, F.m_latki("latki_koldra", 0.46, moc=0.8)), k)
    so = o.modifiers.new("gr", "SOLIDIFY")
    so.thickness = 0.055
    ja, jb = int(round(ax[0] * na)), int(round(ax[1] * na))
    ia, ib = int(round(ay[0] * nv)), int(round(ay[1] * nv))
    ob = [v[ia * (na + 1) + j] for j in range(ja, jb + 1)] + [v[i * (na + 1) + jb] for i in range(ia, ib + 1)] + \
         [v[ib * (na + 1) + j] for j in range(jb, ja - 1, -1)] + [v[i * (na + 1) + ja] for i in range(ib, ia - 1, -1)]
    ni = F.m_gladki("nitki", "E8DCC4", 0.9)
    for i in range(0, len(ob), 2):                                                # wyprute szwy
        p = np.array(ob[i])
        e = p + RNG.normal(0, 0.035, 3) + np.array([0, 0, -0.05])
        obiekt("szew", siatka("szew", *F.rura([p, (p + e) / 2 + RNG.normal(0, 0.012, 3), e], 0.005, 5), ni), k)
    return k, tuple(np.mean(ob, axis=0) + np.array(poz))


# ------------------------------------------------------------------ dodatki do postaci
GD, SR = 0.76, 0.72


def _pyszczek(u, o, zacisk=0.0, n=29):
    """Linie warg w układzie głowy: u = uśmiech 0..1 (−1 = podkówka), o = otwarcie 0..1. Dolna warga jedzie razem ze szczęką; zacisk = strona (−1..1), która trzyma gwoździe."""
    s = np.linspace(-1, 1, n)
    hw = (0.150 + 0.215 * max(u, 0) + 0.060 * max(-u, 0)) * (1 - 0.10 * o)
    x = hw * s
    ksz = (1 - np.abs(s) ** 2.4) ** 0.75
    if zacisk:
        ksz = ksz * (1 - 0.88 * np.exp(-((s - zacisk) / 0.30) ** 2))
    y = -GD - 0.105 - 0.095 * (1 - np.minimum(1, np.abs(x) / 0.46) ** 1.6) - 0.034 * np.abs(s) ** 5       # kąciki przed futrem
    zg = SR - 0.500 + (0.030 + 0.125 * u) * np.abs(s) ** 1.8 + 0.022 * np.exp(-(x / 0.045) ** 2)
    zd = zg - o * (0.022 * np.exp(-(x / 0.045) ** 2) + (0.135 + 0.030 * abs(u)) * ksz)
    return s, np.stack([x, y, zg], 1), np.stack([x, y + 0.040 * o * ksz, zd], 1), ksz


def _czesci_pyska(u, o, zacisk):
    """Te same siatki dla każdego (u, o) — z czterech narożników robią się kształty, między którymi buzia płynnie przechodzi."""
    s, g, d, ksz = _pyszczek(u, o, zacisk)
    n = len(s)
    kon = np.clip((1 - np.abs(s)) / 0.25, 0.12, 1) ** 0.7
    czesci = {"wargaG": F.rura(g, 0.019 * kon, 8), "wargaD": F.rura(d, 0.016 * kon, 8)}

    def plat(a, b, m, wyp):
        t = np.linspace(0, 1, m)[:, None, None]
        v = a[None] * (1 - t) + b[None] * t
        v[..., 1] += wyp(np.linspace(0, 1, m)[:, None], np.linspace(-1, 1, a.shape[0])[None])
        k = a.shape[0]
        f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(m - 1) for j in range(k - 1)]
        return v.reshape(-1, 3), f

    czesci["wnetrze"] = plat(g, d, 7, lambda t, q: 0.012 * np.ones_like(t * q))
    # język: garb leżący na dolnej wardze, z rowkiem pośrodku
    q = np.linspace(-1, 1, 17)
    sj = 0.50 * q - 0.18 * zacisk
    gg, dd = (np.stack([np.interp(sj, s, k[:, i]) for i in range(3)], 1) for k in (g, d))
    wys = 0.62 * np.sqrt(np.maximum(0, 1 - q ** 2))[:, None]
    czesci["jezyk"] = plat(dd + (gg - dd) * wys, dd, 7, lambda t, q_: 0.004 - 0.022 * np.sin(np.pi * np.clip(t * 0.9 + 0.1, 0, 1)) * np.sqrt(1 - q_ ** 2) * (1 - 0.35 * np.exp(-(q_ / 0.13) ** 2)))
    # dwa kiełki u góry
    for nz, sk in (("kielL", 0.40), ("kielP", -0.40)):
        c = np.array([np.interp(sk, s, g[:, i]) for i in range(3)])
        dl = min(0.052, 0.60 * (c[2] - np.interp(sk, s, d[:, 2]))) if o > 0 else 0.0
        fi = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        w = [c + (0.022 * r * np.cos(a), -0.004 + 0.012 * r * np.sin(a), 0.004 - max(dl, 1e-4) * h) for h, r in ((0, 1), (0.45, 0.80), (0.80, 0.42), (1.0, 0.08)) for a in fi]
        czesci[nz] = (np.array(w), [(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j) for i in range(3) for j in range(10)])
    return czesci


def usmiech(K, gwozdzie=False, smutek=False):
    """Prawdziwa buzia zamiast nieruchomej paszczy: wargi, wnętrze, język i kiełki; otwiera się razem ze szczęką i umie się uśmiechać przy mówieniu.
    Steruje poza: p["usmiech"] 0..1 i p["usta"] 0..1. gwozdzie=True: babcia trzyma trzy gwoździe w kąciku i mówi drugą stroną ust.
    smutek=True: p["usmiech"] sięga −1, kąciki schodzą w dół (podkówka)."""
    zac = -0.62 if gwozdzie else 0.0
    mat = {"wargaG": F.m_gladki("warga", "2A0F0C", 0.45), "wnetrze": F.m_gladki("paszcza2", "3A0810", 0.55), "jezyk": F.m_gladki("jezyk", "D9566A", 0.32, polysk=0.5, sss=0.2),
           "kielL": F.m_gladki("kiel", "FFF8EC", 0.25, polysk=0.5)}
    mat["wargaD"], mat["kielP"] = mat["wargaG"], mat["kielL"]
    ks = (((1, 0), "u"), ((0, 1), "o"), ((1, 1), "uo")) + ((((-1, 0), "s"), ((-1, 1), "so")) if smutek else ())
    rogi = {q: _czesci_pyska(q[0], q[1], zac) for q in ((0, 0),) + tuple(q for q, _ in ks)}
    G_ = K["B"]["glowa"]
    ob = []
    for nz, (v, f) in rogi[(0, 0)].items():
        o = obiekt(K["imie"] + "_" + nz, siatka(nz, v, f, mat[nz]), G_)
        o.shape_key_add(name="b")
        for q, im in ks:
            k = o.shape_key_add(name=im)
            k.data.foreach_set("co", np.asarray(rogi[q][nz][0], np.float32).ravel())
        ob.append(o)
    pol = []
    for o in G_.children:
        if o.name.startswith(K["imie"] + "_paszcza"):
            o.hide_render = o.hide_viewport = True
        if o.name.startswith(K["imie"] + "_policzek"):
            pol.append((o, o.location.copy()))
    gw = [gwozdz(0.24, 1.0) for _ in range(3)] if gwozdzie else []
    for g in gw:
        g.parent = G_
    U = dict(K=K, ob=ob, pol=pol, gw=gw, zac=zac, smutek=smutek)
    K["pysk"] = lambda kl, u: usmiech_klatka(U, kl, u)                           # gra.graj woła to po każdej pozie: p["usmiech"], p["usta"]
    return U


def usmiech_klatka(U, kl, u):
    u = max(-1.0 if U["smutek"] else 0.0, min(1.0, u))
    d, sm = max(0.0, u), max(0.0, -u)
    sz = U["K"]["B"]["szczeka"].rotation_quaternion
    o = max(0.0, min(1.1, (math.degrees(2 * math.atan2(sz.x, sz.w)) / 26 - 0.07) / 0.80))
    for q in U["ob"]:
        k = q.data.shape_keys.key_blocks
        for im, w in (("u", d * (1 - o)), ("o", (1 - d - sm) * o), ("uo", d * o)) + ((("s", sm * (1 - o)), ("so", sm * o)) if U["smutek"] else ()):
            k[im].slider_min, k[im].slider_max = -1, 2
            k[im].value = w
            k[im].keyframe_insert("value", frame=kl)
    for q, b in U["pol"]:                                                        # policzki podjeżdżają razem z kącikami
        zn = 1 if b.x > 0 else -1
        q.location = (b.x + zn * 0.022 * u, b.y, b.z + 0.030 * u + 0.010 * o)
        F.nagraj(q, kl, rot=False)
    if U["gw"]:
        s, g, d, _ = _pyszczek(u, o, U["zac"])
        for i, q in enumerate(U["gw"]):
            si = U["zac"] + (-0.17, 0.0, 0.17)[i]
            p = Vector([np.interp(si, s, 0.5 * (g[:, j] + d[:, j])) for j in range(3)])
            kier = Vector(((-0.95, -0.80, -0.55)[i], -0.62, (0.02, -0.26, -0.44)[i] + 0.26 * o)).normalized()   # łepki na zewnątrz, podskakują przy słowach
            q.location = p + kier * 0.185
            q.rotation_quaternion = (-kier).to_track_quat("Y", "Z")
            F.nagraj(q, kl)


def krem_na_rekawie(K):
    """Zaschnięty krem z wczorajszego tortu: ślad, którego nikt nie wytłumaczy."""
    kr = F.m_gladki("krem_s", "FFF1E6", 0.7, sss=0.2)
    for x, y, z, r in ((0.20, -0.10, -0.12, 0.060), (0.19, -0.14, -0.19, 0.036), (0.215, -0.03, -0.17, 0.028)):
        obiekt(K["imie"] + "_krem", siatka("krem_s", *superel((r * 0.35, r, r * 1.2), 2.2, 8), kr), K["B"]["przedL"], (x, y, z))


def chusta_suszy(poz, kier=0, szer=1.5, dl=1.35):
    """Mokry szal babci przewieszony przez sznurek przy kominku."""
    ch = F.m_tekstura("chusta", "welna", 1.15, (0.46, 0.20, 0.33), 1.7, (0.7, 1), 1.0, 0.05, roznica=0.0, nasyc=0.1)
    k = pusty("chusta_s", None, poz)
    k.rotation_quaternion = Q(Z, kier)
    n, m = 26, 18
    v = []
    for i in range(n + 1):
        x = (i / n - 0.5) * szer
        for j in range(m + 1):
            q = j / m
            v.append((x * (1 - 0.10 * q), 0.05 * math.sin(x * 11 + q * 2) * (0.3 + q) - 0.06 * math.sin(math.pi * q), -dl * q * (1 - 0.12 * abs(math.sin(x * 2.2))) - 0.07 * (2 * x / szer) ** 2 * 0.5))
    fc = [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)]
    o = obiekt("chusta_s", siatka("chusta_s", v, fc, ch), k)
    o.modifiers.new("gr", "SOLIDIFY").thickness = 0.04
    for i in range(0, n + 1):
        p = np.array(v[i * (m + 1) + m])
        obiekt("chusta_f", siatka("chusta_f", *F.rura([p, p + (0.01, 0.01, -0.09), p + (0, 0, -0.17)], 0.014, 5), ch), k)
    obiekt("sznurek", siatka("sznurek", *F.rura([(-szer * 0.9, 0, 0.05), (0, 0, 0.0), (szer * 0.9, 0, 0.05)], 0.012, 6), F.m_gladki("nitki", "E8DCC4", 0.9)), k)
    return k


def okruchy(M, x=-0.52, y=-0.62, ile=16):
    """Ślady nocy: okruchy biszkoptu, smuga kremu i trzy zadrapania w bruku prowadzące do dziury."""
    bi = F.m_gladki("biszkopt", "E2A85A", 0.85, puch=0.3, szum_sk=26, sss=0.15)
    kr = F.m_gladki("krem", "FFF1E6", 0.45, sss=0.35)
    for i in range(ile):
        r = float(RNG.uniform(0.014, 0.042))
        obiekt("okruch", siatka("okruch", *superel((r, r * 0.8, r * 0.7), 2.6, 5), bi if i % 4 else kr), None, (x + RNG.normal(0, 0.17), y + RNG.normal(0, 0.24), 0.035), tuple(RNG.uniform(0, 180, 3)))
