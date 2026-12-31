# -*- coding: utf-8 -*-
"""Pozy małego Crycketa do rysunków taty z odcinka 6: jedna scena, jedna klatka = jedna poza. Klatki zamienia na tusz atlas6.py.

    python -B swiat/serial_film/blender.py rysunki6.py <katalog> [--tylko 3,4] [--rozm 512x640] [--probki 24] [--gest 0.6]

Jasne tło i miękkie światło: kreska ma czytać postać, nie futro. Tata rysuje z drzewa za bramą, więc widać plac i domy, okno i łóżko.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Quaternion, Vector  # noqa: E402

import film as F  # noqa: E402

A = sys.argv[sys.argv.index("--") + 1:]


def opcja(n, d):
    return A[A.index(n) + 1] if n in A else d


F.SZKIC = float(opcja("--gest", "0.6"))

import kot as C  # noqa: E402
import odcinek2 as O2  # noqa: E402
import plan_brama as P  # noqa: E402
import plan_pokoj as Z  # noqa: E402
import rekwizyty4 as K4  # noqa: E402
import rezyser as R  # noqa: E402
from film import obiekt, pusty, siatka  # noqa: E402

DAL = Vector((0, 0, -60))
PL, IZ = Vector((0, -4.0, 0)), Vector((60, 0, 0))                          # plac i izba stoją daleko od siebie


def garnek():
    """Emaliowany garnek z dwoma uchami: zero w środku dna, otwór w górę (na głowie odwrócony)."""
    k = pusty("garnek6")
    em = F.m_gladki("emalia6", "8FA6C8", 0.25, polysk=0.7)
    v, f = F.obrotowa([(0.0, 0.0), (0.78, 0.0), (0.86, 0.05), (0.88, 0.95), (0.95, 0.98), (0.95, 1.03), (0.84, 1.02), (0.82, 0.10), (0.0, 0.06)], 48)
    obiekt("garnek6", siatka("garnek6", v, f, em), k)
    for zn in (1, -1):
        fi = np.linspace(0, math.pi, 14)
        v, f = F.rura(np.stack([zn * (0.90 + 0.24 * np.sin(fi)), 0.24 * np.cos(fi), 0 * fi + 0.72], 1), 0.050, 8)
        obiekt("garnek6u", siatka("garnek6u", v, f, em), k)
    return k


def platanina():
    """Włóczka zaplątana wokół kota: nierówne pętle na tułowiu, łapach i głowie."""
    k = pusty("plat6")
    q = np.random.default_rng(6)
    m = F.m_gladki("welna6", "7A1C1C", 0.9, puch=0.5)
    for i in range(15):
        z = 0.35 + 1.75 * i / 14
        rr = 0.62 if z < 1.25 else 0.80
        ax, ay = q.normal(0, 13, 2)
        fi = np.linspace(0, 2 * math.pi, 44)
        pk = np.stack([rr * np.cos(fi) * (1 + 0.05 * np.sin(3 * fi + i)), rr * 0.95 * np.sin(fi), z + math.tan(F.rad(ax)) * rr * np.cos(fi) + math.tan(F.rad(ay)) * rr * np.sin(fi)], 1)
        v, f = F.rura(pk, 0.028, 7)
        obiekt("plat6", siatka("plat6", v, f, m), k)
    Z.klebek((0.95, -0.55, 0.30), 0.30)
    for o in bpy.context.scene.objects:
        if o.name.startswith("klebek") and o.parent is None:
            o.parent = k
    return k


def patyk():
    k = pusty("patyk6")
    v, f = F.rura([(0, 0, -0.35), (0.02, 0, 0.3), (-0.02, 0, 0.9), (0.03, 0, 1.45)], [0.045, 0.05, 0.04, 0.02], 8)
    obiekt("patyk6", siatka("patyk6", v, f, F.m_gladki("patyk6", "6A4A30", 0.8)), k)
    return k


def scena():
    M = P.mat()
    P.plac(M, y0=-13, y1=0.5, x0=-6, x1=6)
    for d in ((-3.6, -13.6, 10, 5.0, 5.2, 4.0, 2), (3.5, -14.6, -8, 5.4, 5.8, 4.0, 2)):
        P.dom(M, *d)
    Mz = Z.mat()
    sc = F.m_gladki("sciana6", "CFC4B4", 0.9)
    obiekt("sc6", siatka("sc6", *F.klocek(12, 0.2, 7, 0.01, 1), sc), None, tuple(IZ + Vector((0, 3.4, 3.5))))
    obiekt("pd6", siatka("pd6", *F.klocek(12, 9, 0.2, 0.01, 1), Mz["mebel"]), None, tuple(IZ + Vector((0, 0, -0.1))))
    Z.lozko(Mz, tuple(IZ + Vector((-3.0, 1.0, 0))), 0)
    ok = Z.okno(Mz, tuple(IZ + Vector((3.2, -1.2, 1.75))), 0, 1.8, 1.9, False)
    for x in (2.0, 4.4):                                                                       # mur po bokach okna, widziany z dworu
        obiekt("mo6", siatka("mo6", *F.klocek(0.55, 0.3, 6, 0.02, 1), M["murT"]), None, tuple(IZ + Vector((x, -1.2, 3.0))))
    obiekt("mo6", siatka("mo6", *F.klocek(2.9, 0.3, 0.7, 0.02, 1), M["murT"]), None, tuple(IZ + Vector((3.2, -1.2, 0.35))))
    obiekt("mo6", siatka("mo6", *F.klocek(2.9, 0.3, 2.4, 0.02, 1), M["murT"]), None, tuple(IZ + Vector((3.2, -1.2, 4.1))))
    R.swiat("DDE6F5", 0.9)
    R.swiatlo("SUN", (4, 6, 9), (0, -4, 0), 2.4, "FFFFFF", 0.2)
    R.swiatlo("AREA", tuple(IZ + Vector((-2, -5, 5))), tuple(IZ + Vector((-2, 0, 1))), 700, "FFFFFF", 3)
    R.swiatlo("AREA", tuple(IZ + Vector((4, -6, 4))), tuple(IZ + Vector((3, 0, 1.5))), 500, "FFFFFF", 3)
    return ok


SPI = dict(oczy=dict(zamk=1.0), brwi=(0.02, 0.02, -8), usta=0.05)
RAD = dict(oczy=dict(zamk=0.0, zrenica=0.15), brwi=(0.10, 0.10, -6), usta=0.40, usmiech=1.0)


def pozy():
    """[(nazwa, poza Crycketa, {rekwizyt: (położenie, obrót, skala)}, kamera(poz, cel, ogniskowa))]; na placu kot patrzy w stronę bramy (+Y)."""
    pl = lambda x, y, z=0: tuple(PL + Vector((x, y, z)))
    iz = lambda x, y, z=0: tuple(IZ + Vector((x, y, z)))
    kam = lambda x=0.0, y=5.4, z=1.7, cz=1.25, og=42, cx=0.0: (pl(x, y, z), pl(cx, 0, cz), og)
    siad = dict(biodra=(0, 0.10, -0.46), stopaL=(0.40, -0.46, 0), stopaP=(-0.40, -0.46, 0))
    return [
        ("pierwsze_kroki", dict(poz=pl(0, 0), kier=172, tulow=(12, 0, 7), glowa=(6, 0, -6), siegL=(0.62, -0.62, 0.62), siegP=(-0.66, -0.55, 0.55), stopaL=(0.36, -0.34, 0.22), stopaP=(-0.34, 0.16, 0), **RAD), {}, kam(0.6)),
        ("wloczka", dict(poz=pl(0, 0), kier=184, **siad, tulow=(4, 0, -5), glowa=(4, 8, 10), siegL=(0.52, -0.45, 0.30), siegP=(-0.50, -0.45, 0.62), oczy=dict(zamk=0.0, zrenica=0.07), brwi=(0.14, 0.14, -20), usta=0.15),
         dict(plat=(pl(0, -0.02, -0.30), Quaternion((0, 0, 1), math.pi), 0.92)), kam(-0.5, 5.0, 1.6, 1.0)),
        ("garnek", dict(poz=pl(0, 0), kier=180, tulow=(-4, 0, 4), glowa=(0, 0, 5), siegL=(0.80, -0.42, 1.00), siegP=(-0.80, -0.42, 1.00), usta=0.30, stopaL=(0.40, -0.05, 0), stopaP=(-0.40, 0.02, 0)), dict(garnek="glowa"), kam(0.4, 5.5, 1.5, 1.40)),
        ("garnek_spi", dict(poz=pl(0, 0), kier=205, **siad, tulow=(16, 0, 12), glowa=(-14, 0, 14), siegL=(0.30, -0.55, 0.05), siegP=(-0.40, -0.55, 0.02), **SPI), dict(garnek="glowa"), kam(-0.7, 5.9, 1.4, 1.15, 42, -0.35)),
        ("patyk", dict(poz=pl(0, 0), kier=168, tulow=(-6, 8, 0), glowa=(6, -6, 4), siegP=(-0.86, -0.48, 0.66), siegL=(0.62, -0.12, 0.10), stopaL=(0.44, -0.10, 0), stopaP=(-0.42, 0.10, 0), oczy=dict(zamk=0.0, zrenica=0.12), brwi=(0.0, 0.0, 22), usta=0.45, usmiech=0.8), dict(patyk="lapa"), kam(0.7, 5.6, 1.3, 1.45)),
        ("macha", dict(poz=pl(0, 0), kier=182, tulow=(-2, 0, -4), glowa=(6, 0, 8), siegP=(-0.90, -0.42, 0.98), siegL=(0.45, -0.20, -0.05), **RAD), {}, kam(-0.3, 5.0)),
        ("skok", dict(poz=pl(0, 0, 0.62), kier=176, tulow=(-6, 0, 3), glowa=(8, 0, -5), siegL=(0.92, -0.35, 0.80), siegP=(-0.92, -0.35, 0.80), stopaL=(0.52, -0.25, 0.26), stopaP=(-0.50, -0.30, 0.34), **RAD), {}, kam(0.2, 5.8, 1.2, 1.55)),
        ("czeka", dict(poz=pl(0.1, -0.6), kier=190, **siad, tulow=(18, 0, 0), glowa=(-10, 0, 10), siegL=(0.24, -0.66, 0.42), siegP=(-0.24, -0.66, 0.42), oczy=dict(zamk=0.42, z=-0.03, zrenica=0.11), brwi=(0.06, 0.06, -20)), {}, kam(0.8, 5.6, 1.9, 0.95)),
        ("babcia", dict(poz=pl(-0.62, 0.1), kier=180, tulow=(0, 0, 3), glowa=(8, 14, 4), siegL=(0.20, -0.20, -0.02), siegP=(-0.62, -0.10, 0.75), **RAD), dict(babcia=1), kam(0.1, 6.3, 1.8, 1.35, 40, 0.15)),
        ("lozko", dict(poz=iz(-3.0, -0.18, 1.62), lezy=-90, tulow=(0, 0, 0), glowa=(10, 14, 6), siegL=(0.30, -0.44, 0.60), siegP=(-0.30, -0.44, 0.55), **SPI), {}, (iz(-2.3, -1.9, 5.6), iz(-3.0, 0.95, 1.15), 40)),
        ("okno", dict(poz=iz(3.2, -0.42, 0.25), kier=0, tulow=(8, 0, 0), glowa=(4, 0, -7), siegL=(0.42, -0.62, 0.40), siegP=(-0.42, -0.62, 0.40), oczy=dict(zamk=0.05, zrenica=0.15), brwi=(0.10, 0.10, -14), usta=0.08), {}, (iz(3.0, -6.4, 1.9), iz(3.2, -1.2, 1.85), 47)),
        ("zab", dict(poz=pl(0, 0), kier=180, tulow=(-4, 0, 0), glowa=(12, 0, 4), siegP=(-0.30, -0.80, 0.95), siegL=(0.50, -0.20, 0.0), oczy=dict(zamk=0.10, zrenica=0.14), brwi=(0.12, 0.12, -4), usta=0.95, usmiech=1.0), {}, kam(0.0, 4.2, 1.8, 1.75, 50)),
    ]


def main():
    kat = A[0]
    os.makedirs(kat, exist_ok=True)
    R.nowa_scena()
    scena()
    cr = O2.crycket(1.0)
    B = cr["B"]
    for s in "LP":                                                                             # dziecięce proporcje: większa głowa i uszy
        B["ucho" + s].scale = (1.10,) * 3
    B["glowa"].scale = (1.13,) * 3
    ba = C.zbuduj("babcia", "babcia", O2.SB, "babcia", 0.8)
    re = dict(garnek=garnek(), plat=platanina(), patyk=patyk())
    lista = pozy()
    for kl, (nazwa, p, rk, _) in enumerate(lista, 1):
        C.poza(cr, kl, {"ogon": C.OGON, **p}, 0.0)
        if "pysk" in cr:
            cr["pysk"](kl, p.get("usmiech", 0.0))
        bpy.context.scene.frame_set(kl)
        for n, o in re.items():
            w = rk.get(n)
            if w is None:
                o.location, o.scale = DAL, (1, 1, 1)
            elif w == "glowa":                                                                 # dnem do góry na głowie, uszy schowane w środku
                m = B["glowa"].matrix_world
                o.location = m @ Vector((0, 0.02, C.GH + 0.92))
                o.rotation_quaternion = m.to_quaternion() @ Quaternion((1, 0, 0), math.pi)
                o.scale = (1.20, 1.20, 1.12)
            elif w == "lapa":
                o.location = O2.dlon(cr, "P")
                o.rotation_quaternion = Quaternion((0, 1, 0), F.rad(24))
                o.scale = (1, 1, 1)
            else:
                o.location, o.rotation_quaternion, o.scale = w[0], w[1], (w[2],) * 3
            F.nagraj(o, kl, sk=True)
        for o in B["glowa"].children_recursive:                                                 # w garnku nie ma miejsca na uszy i oczy
            if any(q in o.name for q in ("ucho", "oko", "kredka", "brew", "pow")):
                o.hide_render = "garnek" in rk
                o.keyframe_insert("hide_render", frame=kl)
        C.poza(ba, kl, dict(poz=tuple(PL + Vector((0.72, 0, 0))) if "babcia" in rk else tuple(DAL), kier=180, glowa=(-6, -16, 0), siegP=(-0.42, -0.24, 0.02), siegL=(0.45, -0.3, 0.1), ogon=C.OGON, oczy=dict(zamk=0.25), brwi=(0.03, 0.03, 0)), 0.0)
    for o in bpy.data.objects:
        F.schodkowo(o)
    sz, wy = [int(q) for q in opcja("--rozm", "512x640").split("x")]
    R.ustaw(sz, wy, int(opcja("--probki", "24")), ruch=False, mgla=False)
    ck = R.kamera()
    tylko = [int(q) for q in opcja("--tylko", "").split(",") if q]
    for kl, (nazwa, _, _, (poz, cel, og)) in enumerate(lista, 1):
        if tylko and kl not in tylko:
            continue
        R.kamera_klatka(kl, poz, cel, og, 11.0, (Vector(cel) - Vector(poz)).length)
        bpy.context.scene.frame_set(kl)
        bpy.context.scene.render.filepath = os.path.join(kat, "maly_%s.png" % nazwa)
        bpy.ops.render.render(write_still=True)
        print("rysunek %d: %s" % (kl, nazwa))


if __name__ == "__main__":
    main()
