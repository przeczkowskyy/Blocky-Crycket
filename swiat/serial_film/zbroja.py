# -*- coding: utf-8 -*-
"""Zbroje i bronie Wojownika z gry na filmowym kocie (trailer „One Hit”).

Kształt i kolory siatek są 1:1 z gry (GLB z zbroje_gladkie i bronie_gladkie); filmowe są tylko materiały: emalia, skóra, drewno, metal.
Futro rośnie tam, gdzie zbroja go nie zakrywa: włos spod blachy znika w chwili ubierania, więc nic nie przebija.
Zestawy bez GLB w repozytorium (podwórkowy, Kłodokłap) buduje się do katalogu marketingu: `film/t1/zbroje/buduj_dwa.py`.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

import film as F

TU = os.path.dirname(os.path.abspath(__file__))
WYNIK = os.path.join(TU, "..", "postacie", "wynik")
LOK = os.path.join(os.environ.get("LOCALAPPDATA", ""), "BlockyCrycket", "marketing", "film", "t1", "zbroje")
GLA = os.path.join(WYNIK, "zbroje_gladkie")
# rodzaj materiału kawałka: metal, szorstkość, wypukłość (skala, siła), lakier
MAT = {
    "emalia": dict(metal=0.0, szor=(0.16, 0.42), wyp=(5.0, 0.10), lakier=0.7),
    "skora": dict(metal=0.0, szor=(0.42, 0.72), wyp=(26.0, 0.30), lakier=0.05),
    "drewno": dict(metal=0.0, szor=(0.45, 0.75), wyp=(14.0, 0.45), lakier=0.10),
    "brąz": dict(metal=0.85, szor=(0.20, 0.46), wyp=(9.0, 0.16), lakier=0.25),
    "stal": dict(metal=0.75, szor=(0.22, 0.50), wyp=(11.0, 0.20), lakier=0.20),
    "wełna": dict(metal=0.0, szor=(0.80, 0.95), wyp=(60.0, 0.55), lakier=0.0),
    "guma": dict(metal=0.0, szor=(0.24, 0.50), wyp=(7.0, 0.12), lakier=0.35),
}
ZEST = {
    "podworkowy": dict(kat=LOK, pref="kot_rycerz_podworkowy", klata="zbroja", mat=dict(helm="emalia", klata="wełna", rekawice="wełna", pas="wełna", buty="guma"), bron="las_legenda_straznik", ton_broni="stal"),
    "klodoklap": dict(kat=LOK, pref="bagno_klodoklap", mat=dict(helm="drewno", klata="drewno", rekawice="skora", pas="skora", buty="skora"), bron="bagno_zebata_szabla", ton_broni="stal"),
    "skarabeusz": dict(kat=GLA, pref="pustynia_epik_skarabeusz", mat=dict(helm="brąz", klata="brąz", rekawice="brąz", pas="skora", buty="brąz"), bron="pustynia_epik_skarabeusz", ton_broni="brąz"),
    "smok": dict(kat=GLA, pref="unique_smok", mat=dict(helm="stal", klata="stal", rekawice="stal", pas="skora", buty="stal"), bron="unique_smok", ton_broni="stal"),
}
PARA180 = ("Naramiennik", "Swiec_OczyNaramiennika")


def filmowy(m, rodzaj="stal", neon=4.0, barwa=None):
    """Materiał z gry (paleta kolorów) dostaje chropowatość, drobne nierówności i lakier; neon świeci naprawdę."""
    if m.get("filmowy"):
        return m
    m["filmowy"] = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if "Neon" in m.name:
        k = p.inputs["Emission Color"].default_value[:3] if sum(p.inputs["Emission Color"].default_value[:3]) > 0.05 else p.inputs["Base Color"].default_value[:3]
        p.inputs["Emission Color"].default_value = (*k, 1)
        p.inputs["Emission Strength"].default_value = neon
        p.inputs["Roughness"].default_value = 0.25
        return m
    r = MAT[rodzaj]
    w = nt.nodes.new
    ko = w("ShaderNodeTexCoord")
    n1, n2 = w("ShaderNodeTexNoise"), w("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 3.2, 4.0
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = r["wyp"][0], 6.0
    for n in (n1, n2):
        nt.links.new(ko.outputs["Object"], n.inputs["Vector"])
    mr = w("ShaderNodeMapRange")
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = 0.35, 0.65, r["szor"][0], r["szor"][1]
    nt.links.new(n1.outputs[0], mr.inputs[0])
    for li in list(p.inputs["Roughness"].links) + list(p.inputs["Metallic"].links):
        nt.links.remove(li)
    nt.links.new(mr.outputs[0], p.inputs["Roughness"])
    p.inputs["Metallic"].default_value = r["metal"]
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = r["lakier"], 0.18
    b = w("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = r["wyp"][1], 0.02
    nt.links.new(n2.outputs[0], b.inputs["Height"])
    nt.links.new(b.outputs[0], p.inputs["Normal"])
    # przybrudzenie: kolor z palety gry jest płaski, więc w plamach szumu lekko ciemnieje
    li = p.inputs["Base Color"].links
    mx = w("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    ram = w("ShaderNodeMapRange")
    ram.inputs[1].default_value, ram.inputs[2].default_value, ram.inputs[3].default_value, ram.inputs[4].default_value = 0.30, 0.62, 0.62, 1.06
    nt.links.new(n1.outputs[0], ram.inputs[0])
    mx.inputs[0].default_value = 1.0
    if li:
        nt.links.new(li[0].from_socket, mx.inputs[6])
    else:
        mx.inputs[6].default_value = p.inputs["Base Color"].default_value
    if barwa:
        m2 = w("ShaderNodeMix")
        m2.data_type, m2.blend_type = "RGBA", "MULTIPLY"
        m2.inputs[0].default_value = 1.0
        nt.links.new(ram.outputs[0], m2.inputs[6])
        m2.inputs[7].default_value = (*barwa, 1)
        nt.links.new(m2.outputs[2], mx.inputs[7])
    else:
        nt.links.new(ram.outputs[0], mx.inputs[7])
    nt.links.new(mx.outputs[2], p.inputs["Base Color"])
    p.inputs["Emission Strength"].default_value = 0.0
    return m


def wczytaj(plik, rodzaj="stal", neon=4.0):
    """{nazwa siatki: obiekt} z pliku GLB; pomocnicze znaczniki znikają."""
    przed = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=plik)
    wy = {}
    for o in [q for q in bpy.data.objects if q not in przed]:
        if o.type != "MESH" or not o.data.materials:
            if o.type == "MESH":
                bpy.data.objects.remove(o)
            continue
        o.rotation_mode = "QUATERNION"
        for m in o.data.materials:
            filmowy(m, rodzaj, neon)
        wy[o.name.split(".")[0]] = o
    return wy


def przypnij(o, rodzic, poz=(0, 0, 0), skala=(1, 1, 1), obrot=None):
    o.parent = rodzic
    o.matrix_parent_inverse = Matrix.Identity(4)
    o.location, o.scale = poz, skala
    o.rotation_quaternion = obrot or Quaternion((1, 0, 0, 0))
    return o


def kopia(o):
    k = o.copy()
    bpy.context.scene.collection.objects.link(k)
    return k


# miejsca na filmowym kocie: kość, przesunięcie, skala (x, w głąb, w górę); liczone z półwymiarów klocków gry i brył filmowego kota
MIEJSCA = {
    "Helm": ("glowa", (0, 0, 0.615), (1.05, 1.05, 1.05)),
    "Klata": ("tulow", (0, 0, 0.445), (0.86, 0.90, 1.02)),
    "Pas": ("biodra", (0, 0, 0.02), (0.88, 0.86, 0.95)),
    "Naramiennik": ("ramie", (0.10, 0, -0.10), (0.92, 0.95, 0.92)),
    "Rekawica": ("dlon", (0, 0, -0.03), (1.10, 1.08, 1.06)),
    "But_Golen": ("lydka", (0, 0, -0.105), (1.08, 1.08, 1.0)),
    "But_Stopa": ("stopa", (0, -0.03, -0.02), (1.02, 0.78, 1.12)),
}


def ubierz(K, zestaw, neon=4.0, szalik="tyl", uszy=False, bez=()):
    """Zakłada zestaw na kota z kot.zbuduj („crycket”); zwraca {nazwa: obiekt}. Futro pod blachą znika (`odslon`). `bez` = części, których nie zakłada."""
    z, B, im = ZEST[zestaw], K["B"], K["imie"]
    zb = {}
    for co in ("helm", "klata", "rekawice", "pas", "buty"):
        if co in bez:
            continue
        pl = os.path.join(z["kat"], "%s_%s.glb" % (z["pref"], z.get(co, co)))
        for n, o in wczytaj(pl, z["mat"][co], neon).items():
            baza = {"helm": "Helm", "klata": "Klata", "pas": "Pas"}.get(co) if not (n.startswith("Naramiennik") or n in PARA180 or n in ("Rekawica", "But_Golen", "But_Stopa")) else ("Naramiennik" if n in PARA180 else n)
            kosc, poz, sk = MIEJSCA[baza]
            kl = "%s_%s" % (co, n)
            if kosc in ("glowa", "tulow", "biodra"):
                zb[kl] = przypnij(o, B[kosc], poz, sk)
                continue
            for s, zn in (("L", 1), ("P", -1)):
                q = o if s == "L" else kopia(o)
                zb[kl + s] = przypnij(q, B[kosc + s], (zn * poz[0], poz[1], poz[2]), sk, Quaternion((0, 0, 1), math.pi) if zn < 0 and n in PARA180 else None)
    for o in list(bpy.data.objects):                                            # ubranie ze wsi: koszulka i rękawy schodzą, spodenki zostają (jak w grze)
        if o.name.startswith(im + "_koszulka") or o.name.startswith(im + "_rekaw"):
            bpy.data.objects.remove(o)
    if szalik == "tyl":                                                          # luźny koniec szalika leci za plecami jak peleryna: herb na piersi zostaje widoczny
        ob = F.pusty(im + "_szal_obrot", B["tulow"])
        ob.rotation_quaternion = Quaternion((0, 0, 1), math.pi)
        B["szalik"][0].parent = ob
        B["szalik"][0].location = (0.16, -0.50, 0.90)
    elif szalik == "bez":
        for o in list(bpy.data.objects):
            if o.name.startswith(im + "_szal"):
                o.hide_render = True
    if not uszy:                                                                  # hełmy z gry zakrywają uszy: na filmowym kocie czubki przebijałyby denko
        for s in "LP":
            for o in [q for q in B["ucho" + s].children_recursive]:
                bpy.data.objects.remove(o)
    K["zbroja"] = zb
    odslon(K, list(zb.values()))
    return zb


def odslon(K, blachy, zasieg=0.55):
    """Usuwa włosy zakryte blachą: z korzenia włosa promień prostopadle do skóry trafia w zbroję."""
    bpy.context.view_layer.update()
    V, T, n = [], [], 0
    for o in blachy:
        me = o.data
        me.calc_loop_triangles()
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        M = np.array(o.matrix_world)
        V.append(v @ M[:3, :3].T + M[:3, 3])
        t = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", t)
        T.append(t.reshape(-1, 3) + n)
        n += len(v)
    bvh = BVHTree.FromPolygons([tuple(q) for q in np.concatenate(V).tolist()], [tuple(q) for q in np.concatenate(T).tolist()])
    im = K["imie"]
    ile0 = ile1 = 0
    for o in [q for q in bpy.data.objects if q.type == "CURVES" and q.name.startswith(im + "_")]:
        cu, baza = o.data, o.parent
        N = len(cu.curves)
        if not N:
            continue
        pkt = len(cu.points) // N
        p = np.empty(len(cu.points) * 3, np.float32)
        cu.position_data.foreach_get("vector", p)
        p = p.reshape(N, pkt, 3)
        me = baza.data
        me.calc_loop_triangles()
        skb = BVHTree.FromPolygons([tuple(v.co) for v in me.vertices], [tuple(t.vertices) for t in me.loop_triangles])
        M = o.matrix_world
        R = M.to_3x3().normalized()
        ok = np.ones(N, bool)
        for i in range(N):
            k = Vector(p[i, 0])
            tr = skb.find_nearest(k)
            nr = (R @ tr[1]).normalized() if tr[1] else (R @ Vector(p[i, 1] - p[i, 0])).normalized()
            s = M @ k
            if bvh.ray_cast(s - nr * 0.03, nr, zasieg)[0] is not None:
                ok[i] = False
        ile0, ile1 = ile0 + N, ile1 + int(ok.sum())
        if ok.all():
            continue
        if not ok.any():
            bpy.data.objects.remove(o)
            continue
        r = np.empty(N * pkt, np.float32)
        cu.attributes["radius"].data.foreach_get("value", r)
        c = np.empty(N * 4, np.float32)
        cu.attributes["kolor"].data.foreach_get("color", c)
        nw = bpy.data.hair_curves.new(cu.name + "_z")
        m = int(ok.sum())
        nw.add_curves([pkt] * m)
        nw.position_data.foreach_set("vector", p[ok].ravel())
        (nw.attributes.get("radius") or nw.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", r.reshape(N, pkt)[ok].ravel())
        nw.attributes.new("kolor", "FLOAT_COLOR", "CURVE").data.foreach_set("color", c.reshape(N, 4)[ok].ravel())
        for mt in cu.materials:
            nw.materials.append(mt)
        o.data = nw
    print("futro pod zbroją: zostaje %d z %d włosów" % (ile1, ile0))


def bron(nazwa, rodzaj="stal", neon=5.0):
    """Broń z gry: chwyt w zerze, ostrze w górę osi Z. Zwraca pusty obiekt-rodzic (do `trzymaj`) i słownik siatek."""
    r = F.pusty("bron_" + nazwa)
    s = wczytaj(os.path.join(WYNIK, "bronie_gladkie", nazwa + ".glb"), rodzaj, neon)
    for o in s.values():
        przypnij(o, r)
    return r, s
