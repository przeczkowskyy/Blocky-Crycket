# -*- coding: utf-8 -*-
"""Blender (bez okna): modele trzech jajek Candy Sky do gry (Paweł 15.12.2026: „tak, wgraj modele jajek i buduj scenkę
w Studio”). Te same kształty co w filmach (scena.py), ale w siatkach, których oczekuje skrypt jajka w grze:

  Egg, ShellBottom, ShellTopLeft, ShellTopRight — tekstura jaja (pęknięcia = maska blasku), wnętrze i krawędź skorupy
      z pasów tekstury; ciemny obrys jest w tej samej siatce (odwrócona powłoka, UV na ciemnej linii tekstury);
  Nest, Leaves1–4, Reeds, Flowers, Bubbles — gniazdo w kolorach z jednej małej palety (tekstury/<biom>_paleta.png);
      obrysy w środku siatek. Leaves1–4 (ćwiartki) odchylają się przy wybuchu; Reeds, Flowers i Bubbles porusza
      w spoczynku JajkaBiomowSpoczynek Karola (te same nazwy co w jego modelach).

    blender -b --factory-startup --python-exit-code 1 --python swiat/jajka_candy/eksport.py -- [biom…]

Jednostki: 1 m = 1 stud przed skalą ×1,5, Y w górę, przód +Z, najniższy punkt modelu na 0.
"""
import json
import math
import os
import random
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
BIOMY = [a for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])] or ["las", "bagno", "dzungla"]
sys.argv = [sys.argv[0], "--", "las_x1_common", os.path.join(TU, "klatki", "_eksport")]
sys.path.insert(0, TU)
sys.path.insert(0, REPO)

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import scena as S  # noqa: E402
if "pustynia" in BIOMY:                    # Desert Egg wariant B (D-293): gniazdo i biom rejestruje gniazdo_pustynia.py
    import gniazdo_pustynia  # noqa: E402,F401
if "gory" in BIOMY:                        # Peak Egg (Góry, 21.12.2026, propozycja): gniazdo, biom i czapa śniegu z gniazdo_gory.py
    import gniazdo_gory as G  # noqa: E402

K = S.K
MODELE = os.path.join(TU, "modele")
LIMIT = 20000                      # trójkąty na siatkę (limit importera Roblox)
POLE = 8                           # paleta 8 × 8 pól po 16 px
PX = 16
OBRYS_JAJA = 0.04
V_OBRYSU = 1.0 - 957 / 1024.0      # ciemna linia pod powierzchnią jaja (poza maską blasku) w każdej z trzech tekstur
BEZ_DNA = 0.0                      # wszystko pod ziemią przycinam do 0


def srgb(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


class Paleta:
    def __init__(self):
        self.kolory = []

    def uv(self, mat):
        b = mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
        k = tuple(int(round(255 * srgb(x))) for x in b[:3])
        if k not in self.kolory:
            self.kolory.append(k)
        i = self.kolory.index(k)
        return ((i % POLE + 0.5) / POLE, 1.0 - (i // POLE + 0.5) / POLE)

    def zapisz(self, plik):
        n = POLE * PX
        im = bpy.data.images.new(os.path.basename(plik), n, n, alpha=False)
        px = []
        for y in range(n):
            for x in range(n):
                i = (POLE - 1 - y // PX) * POLE + x // PX
                k = self.kolory[i] if i < len(self.kolory) else (255, 255, 255)
                px += [k[0] / 255.0, k[1] / 255.0, k[2] / 255.0, 1.0]
        im.pixels = px
        im.filepath_raw, im.file_format = plik, "PNG"
        im.save()
        bpy.data.images.remove(im)


def material(nazwa, plik):
    m = S.nowy_mat(nazwa)
    nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(plik, check_existing=True)
    nt.links.new(t.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
    m.use_backface_culling = True          # GLB bez „doubleSided”: odwrócone powłoki obrysu działają
    return m


def zbierz(obiekty, pal, m_pal, nazwa, dzialka=None):
    """Skleja obiekty (po modyfikatorach) w jedną siatkę; kolor materiału → pole palety w UV."""
    dg = bpy.context.evaluated_depsgraph_get()
    wy = bmesh.new()
    uvl = wy.loops.layers.uv.new("UV")
    for ob in obiekty:
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        mw = ob.matrix_world
        mapa = {}
        for v in bm.verts:
            p = mw @ v.co
            mapa[v] = wy.verts.new((p.x, p.y, max(BEZ_DNA, p.z)))
        uvs = [pal.uv(m) for m in ob.data.materials]
        lustro = mw.determinant() < 0
        for f in bm.faces:
            vs = [mapa[v] for v in f.verts]
            pk = [v.co for v in vs]
            if all(p.z < 1e-5 for p in pk) or (pk[1] - pk[0]).cross(pk[2] - pk[0]).length < 1e-9:
                continue                   # dno na ziemi i zapadnięte trójkąty niepotrzebne
            n = wy.faces.new(vs[::-1] if lustro else vs)
            n.smooth = f.smooth
            for lo in n.loops:
                lo[uvl].uv = uvs[min(f.material_index, len(uvs) - 1)]
        bm.free()
        ev.to_mesh_clear()
    bmesh.ops.delete(wy, geom=[v for v in wy.verts if not v.link_faces], context="VERTS")
    me = bpy.data.meshes.new(nazwa)
    wy.to_mesh(me)
    wy.free()
    me.materials.append(m_pal)
    return S.podlacz(bpy.data.objects.new("G_" + nazwa, me))


def powloka(bm, uvl, rzedy, baza, wewnatrz):
    """Kawałek skorupy: zewnątrz z teksturą, opcjonalnie wnętrze i krawędź, na końcu obrys (odwrócona powłoka)."""
    c = Vector(K.srodek())

    def pkt(t, a, d):
        p = Vector(K.punkt(t, a))
        p += (p - c).normalized() * d
        return Vector((p.x, -p.z, p.y - K.DOL + baza))
    sr = Vector((0, 0, K.WYS / 2 + baza))

    def sciana(punkty, uvs, na_zewnatrz, gladka=True):
        vs, uu = [], []
        for p, u in zip(punkty, uvs):
            if not any((p - q).length < 1e-6 for q in vs):
                vs.append(p)
                uu.append(u)
        if len(vs) < 3:
            return
        n = (vs[1] - vs[0]).cross(vs[2] - vs[0])
        if na_zewnatrz is not None and ((sum(vs, Vector()) / len(vs) - sr).dot(n) > 0) != na_zewnatrz:
            vs, uu = vs[::-1], uu[::-1]
        f = bm.faces.new([bm.verts.new(v) for v in vs])
        f.smooth = gladka
        for lo, u in zip(f.loops, uu):
            lo[uvl].uv = u

    def pole(d, uv, na_zew):
        for k in range(len(rzedy) - 1):
            for j in range(len(rzedy[k]) - 1):
                q = [rzedy[k][j], rzedy[k][j + 1], rzedy[k + 1][j + 1], rzedy[k + 1][j]]
                sciana([pkt(t, a, d) for t, a, _ in q], [uv(t, U) for t, _, U in q], na_zew)
    pole(0.0, lambda t, U: (U, 1.0 - t / math.pi * K.V_MAX), True)
    pole(OBRYS_JAJA, lambda t, U: (U, V_OBRYSU), False)
    if wewnatrz:
        pw = K.PAS_WNETRZE
        pole(-K.GRUBOSC, lambda t, U: (U, 1.0 - (pw[0] + (pw[1] - pw[0]) * (t / math.pi))), False)
        brzegi = [list(zip(rzedy[0][:-1], rzedy[0][1:]))]
        if rzedy[-1][0][0] < 1e-6:          # górny kawałek: także obie linie boczne
            brzegi.append([(rzedy[k][0], rzedy[k + 1][0]) for k in range(len(rzedy) - 1)])
            brzegi.append([(rzedy[k][-1], rzedy[k + 1][-1]) for k in range(len(rzedy) - 1)])
        v = 1.0 - (K.PAS_KRAWEDZ[0] + K.PAS_KRAWEDZ[1]) / 2
        srk = sum((pkt(t, a, 0.0) for rz in rzedy for t, a, _ in rz), Vector()) / sum(len(rz) for rz in rzedy)
        for brzeg in brzegi:
            for (t0, a0, U0), (t1, a1, U1) in brzeg:
                q = [pkt(t0, a0, 0), pkt(t1, a1, 0), pkt(t1, a1, -K.GRUBOSC), pkt(t0, a0, -K.GRUBOSC)]
                n = (q[1] - q[0]).cross(q[2] - q[0])
                if (sum(q, Vector()) / 4 - srk).dot(n) < 0:          # krawędź patrzy na zewnątrz kawałka
                    q = q[::-1]
                sciana(q, [(U0, v), (U1, v), (U1, v - 0.005), (U0, v - 0.005)], None, False)


def jajo(nazwa, kawalki, baza, mat, wewnatrz):
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UV")
    for rz in kawalki:
        powloka(bm, uvl, rz, baza, wewnatrz)
    # wspólne wierzchołki tylko w obrębie jednej powłoki (odległości < 1e-4), normalne gładkie przez całe jajo
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nazwa)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return S.podlacz(bpy.data.objects.new("G_" + nazwa, me))


def grupa(ob):
    n = ob.name
    if "Czapa" in n or (ob.parent and "Czapa" in ob.parent.name):
        return "Cap"
    for klucz, g in (("Lisc", "Leaves"), ("Monstera", "Leaves"), ("Zdzblo", "Reeds"), ("Lodyga", "Reeds"), ("Kolba", "Reeds"),
                     ("Platek", "Flowers"), ("Slupek", "Flowers"), ("Babel", "Bubbles")):
        if klucz in n:
            break
    else:
        # szpic pałki wodnej to domyślny „Cone” pod rodzicem „Palka”
        g = "Reeds" if ob.parent and "Palka" in ob.parent.name else "Nest"
    if g == "Leaves":
        p = ob.matrix_world @ Vector((0, ob.dimensions.y * 0.5, 0))
        a = math.degrees(math.atan2(p.y, p.x)) % 360
        g += str(int(a // 90) + 1)
    return g


def lzej(obiekty, ile, podloga=40.0):
    """Mniej trójkątów na telefony: gęste bryły podglądu (liście 24 kroki, kule 32) upraszczam przed sklejeniem."""
    for ob in obiekty:
        n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        czapa = any(k in ob.name for k in ("Czapa", "Zwoj", "Czubek"))      # czapa Gór: łagodniej, inaczej brzeg robi się poszarpany
        if n > 60 and not any(k in ob.name for k in ("Lisc", "Zdzblo", "Platek")):
            d = ob.modifiers.new("Lzej", "DECIMATE")
            d.ratio = 0.3 if czapa else max(ile, podloga / n)
            ob.modifiers.move(len(ob.modifiers) - 1, 0)


def trojkaty(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def zbuduj(biom):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    S.BM = S.BIOM[biom]
    S.R.seed(7)
    random.seed(7)
    S.KROKI_LISCIA = 10
    S.KONTUR = S.mat_prosty("Kontur", "0E2422", rough=1.0)
    S.GNIAZDA[biom]("N_", 0.0)
    if biom == "gory":                     # czapa śniegu: osobna siatka „Cap” — w grze jedzie z jajem i wylatuje w górę przy wybuchu
        G.czapa_sniegu("N_", S.BM["baza"])
    bpy.context.view_layer.update()
    sur = [o for o in bpy.data.objects if o.type == "MESH"]
    lzej(sur, {"las": 0.5, "bagno": 0.3, "dzungla": 0.3, "pustynia": 0.3, "gory": 0.12}[biom],
         12.0 if biom == "gory" else 40.0)     # Góry: 83 kępki wrzosu po ok. 100 trójkątów — inaczej gniazdo > 20 000
    bpy.context.view_layer.update()
    grupy = {}
    for o in sur:
        grupy.setdefault(grupa(o), []).append(o)
    pal = Paleta()
    plik_pal = os.path.join(TU, "tekstury", biom + "_paleta.png")
    for o in sur:                          # najpierw komplet kolorów, potem obraz i materiał
        for m in o.data.materials:
            pal.uv(m)
    pal.zapisz(plik_pal)
    m_pal = material("Paleta_" + biom, plik_pal)
    m_jajo = material("Jajo_" + biom, os.path.join(TU, "tekstury", biom + "_kolor.png"))
    wy = {g: zbierz(lista, pal, m_pal, g) for g, lista in sorted(grupy.items())}
    pod = K.Podzial(S.ZIARNO)
    dol, p, l = pod.rzedy_dol(), pod.rzedy_gora(True), pod.rzedy_gora(False)
    b = S.BM["baza"]
    wy["Egg"] = jajo("Egg", [dol, p, l], b, m_jajo, False)
    wy["ShellBottom"] = jajo("ShellBottom", [dol], b, m_jajo, True)
    wy["ShellTopRight"] = jajo("ShellTopRight", [p], b, m_jajo, True)
    wy["ShellTopLeft"] = jajo("ShellTopLeft", [l], b, m_jajo, True)
    for o in sur + [o for o in bpy.data.objects if o.type == "EMPTY"]:
        bpy.data.objects.remove(o, do_unlink=True)
    stat = {}
    bpy.ops.object.select_all(action="DESELECT")
    for g, o in wy.items():
        o.name = o.data.name = g
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        o.data.validate()
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    for g, o in wy.items():
        r, c = o.dimensions, o.location
        stat[g] = {"trojkaty": trojkaty(o), "rozmiar": [round(r.x, 3), round(r.z, 3), round(r.y, 3)],
                   "srodek": [round(c.x, 3), round(c.z, 3), round(-c.y, 3)]}
        if trojkaty(o) > LIMIT:
            raise SystemExit("%s/%s: %d trójkątów > %d" % (biom, g, trojkaty(o), LIMIT))
    os.makedirs(MODELE, exist_ok=True)
    plik = os.path.join(MODELE, "jajko_candy_%s.glb" % biom)
    bpy.ops.export_scene.gltf(filepath=plik, export_format="GLB", use_selection=True, export_yup=True, export_apply=True,
                              export_animations=False, export_materials="EXPORT", export_image_format="AUTO")
    stat["_spoczynek"] = sum(v["trojkaty"] for k, v in stat.items() if not k.startswith("Shell"))
    with open(os.path.join(MODELE, "jajko_candy_%s.json" % biom), "w", encoding="utf-8") as f:
        json.dump(stat, f, ensure_ascii=False, indent=1)
    print("EKSPORT |", biom, os.path.getsize(plik) // 1024, "KB", json.dumps(stat), flush=True)
    return wy


def podglad(biom, wy):
    """Dwa zrzuty: gotowy model w spoczynku i z rozsuniętą skorupą (kontrola obrysu, wnętrza i krawędzi)."""
    sc = bpy.context.scene
    cam = bpy.data.objects.new("Kam", bpy.data.cameras.new("Kam"))
    sc.collection.objects.link(cam)
    cam.location = (2.2, -8.4, 3.4)
    cam.rotation_euler = (Vector((0, 0, 1.45)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50
    sc.camera = cam
    sl = bpy.data.objects.new("Slonce", bpy.data.lights.new("Slonce", "SUN"))
    sl.data.energy = 3.0
    sl.rotation_euler = (0.7, 0.2, 0.5)
    sc.collection.objects.link(sl)
    sc.world = sc.world or bpy.data.worlds.new("W")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.7, 0.9, 1)
    for s in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = s
            break
        except TypeError:
            pass
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 900, 800
    for tryb in ("calosc", "skorupy"):
        for g, o in wy.items():
            o.hide_render = (g == "Egg") if tryb == "skorupy" else g.startswith("Shell")
        if tryb == "skorupy":
            wy["ShellTopRight"].location += Vector((0.9, 0, 0.5))
            wy["ShellTopLeft"].location += Vector((-0.9, 0, 0.5))
        sc.render.filepath = os.path.join(TU, "klatki", "_eksport", "%s_%s.png" % (biom, tryb))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    for b in BIOMY:
        podglad(b, zbuduj(b))
