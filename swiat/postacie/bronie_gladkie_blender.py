# -*- coding: utf-8 -*-
"""Blender 5.0 (w tle) dla swiat/postacie/bronie_gladkie.py: opis części broni (JSON) → gładka siatka, GLB, rendery
ujęć broni i kota z bronią w pozach klipów walki. Status: propozycja.

    blender -b --factory-startup --python-exit-code 1 --python bronie_gladkie_blender.py -- --opis <opis.json>

Opis: {"wyj": folder, "bronie": [{id, paleta {klucz: RRGGBB}, budzet, czesci [...], ujecia [...]}],
       "koty": [{plik_pakietu, id_modelu, akcesorium, bron, kosc, R0, t0, klip, klatka, kierunek, wyj}]}
Części (układ danych: studa, Y w górę, przód +Z; (0, 0, 0) = środek chwytu):
  loft  — superelipsa przeciągnięta wzdłuż łamanej: punkty, a (półszerokość wzdłuż „szer”), b (półgrubość), n
          (wykładnik superelipsy: 2 = elipsa, >2 prostokąt z łukami), segm, konce [początek, koniec]
          („kopula” / „plaski” / „szpic” / „otwarty”), tony (reguły: t — ułamek długości, kat — kąt przekroju,
          ny — składowa Y normalnej, koniec — ściany zakończeń)
  obrot — profil (r, y) od osi u dołu do osi u góry, obrócony wokół osi Y; srodek, rot (stopnie, kolejność Roblox),
          skala (sx, sy, sz) przed obrotem, tony (seg — numery odcinków profilu), kropki (kierunek, promień kątowy)
  kule  — metaballe: kule [[x, y, z, rx, ry, rz], …], rozdz (rozdzielczość), tony (ny, kropki w układzie danych)
Każda ściana dostaje numer koloru palety (atrybut „ton”); po złączeniu UV wskazuje komórkę palety 8×8 px.
"""
import argparse
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, "biblioteka"))
import blender_postac as BP  # noqa: E402

C3 = BP.C3
C3T = BP.C3T


def log(*a):
    print("GLADKIE |", *a, flush=True)


# =========================================================================== palety i tony
class Paleta:
    def __init__(self, kolory):
        self.klucze = list(kolory)
        self.hex = dict(kolory)
        self.G = 4
        while self.G * self.G < len(self.klucze):
            self.G *= 2

    def nr(self, klucz):
        if klucz not in self.hex:
            raise KeyError("brak koloru %r w palecie" % klucz)
        return self.klucze.index(klucz)

    def obraz(self, nazwa, folder, cs=8):
        import numpy as np
        W = self.G * cs
        a = np.ones((W, W, 4), np.float32)
        a[..., :3] = 0.5
        for i, k in enumerate(self.klucze):
            cx, cy = i % self.G, i // self.G
            a[cy * cs:(cy + 1) * cs, cx * cs:(cx + 1) * cs, :3] = BP.srgb(self.hex[k])
        img = bpy.data.images.new(nazwa, W, W, alpha=False)
        img.pixels.foreach_set(a.ravel())
        os.makedirs(folder, exist_ok=True)
        img.filepath_raw = os.path.join(folder, nazwa + ".png")
        img.file_format = "PNG"
        img.save()
        return img


def _pasuje(r, t=None, kat=None, ny=None, koniec=False, pkt=None, nrm=None):
    if "n" in r and (nrm is None or (nrm[0] * r["n"][0] + nrm[1] * r["n"][1] + nrm[2] * r["n"][2]) < r["n"][3]):
        return False
    if "t" in r and (t is None or not (r["t"][0] <= t <= r["t"][1])):
        return False
    if "kat" in r:
        k0, k1 = r["kat"]
        kk = kat % 360.0
        if not ((k0 <= kk <= k1) if k0 <= k1 else (kk >= k0 or kk <= k1)):
            return False
    if "ny" in r and (ny is None or not (r["ny"][0] <= ny <= r["ny"][1])):
        return False
    if r.get("koniec") and not koniec:
        return False
    if r.get("bez_konca") and koniec:
        return False
    if "y" in r and (pkt is None or not (r["y"][0] <= pkt[1] <= r["y"][1])):
        return False
    if "x" in r and (pkt is None or not (r["x"][0] <= pkt[0] <= r["x"][1])):
        return False
    if "fala" in r and pkt is not None:          # krawędź falista: ny > prog + amp·sin(f·(x+y+z))
        amp, f, prog = r["fala"]
        if ny is None or ny < prog + amp * math.sin(f * (pkt[0] * 1.3 + pkt[1] * 0.7 + pkt[2] * 1.1)):
            return False
    return True


def ton_sciany(tony, domyslny, **kw):
    w = domyslny
    for r in tony or []:
        if _pasuje(r, **kw):
            w = r["ton"]
    return w


# =========================================================================== geometria w układzie danych
def _ramki(P, szer):
    """Ramki wzdłuż łamanej (transport równoległy): T, A (≈ szer), B = T × A."""
    n = len(P)
    T = []
    for i in range(n):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        T.append(d.normalized() if d.length > 1e-9 else Vector((0, 1, 0)))
    A = []
    a = Vector(szer)
    for i in range(n):
        a = a - a.dot(T[i]) * T[i]
        if a.length < 1e-6:
            a = T[i].orthogonal()
        a.normalize()
        A.append(a.copy())
    B = [T[i].cross(A[i]).normalized() for i in range(n)]
    return T, A, B


def _se(c, s, n):
    """Punkt superelipsy dla kąta (cos, sin), wykładnik n."""
    e = 2.0 / n
    return math.copysign(abs(c) ** e, c), math.copysign(abs(s) ** e, s)


def loft(cz, pal):
    """Siatka loftu (bmesh w układzie danych) z atrybutem tonu ścian."""
    P = [Vector(p) for p in cz["punkty"]]
    n = len(P)
    a, b = cz["a"], cz["b"]
    a = a if isinstance(a, list) else [a] * n
    b = b if isinstance(b, list) else [b] * n
    wyk = cz.get("n", 2.0)
    wyk = wyk if isinstance(wyk, list) else [wyk] * n
    segm = int(cz.get("segm", 16))
    T, A, B = _ramki(P, cz.get("szer", (1.0, 0.0, 0.0)))
    dl = [0.0]
    for i in range(1, n):
        dl.append(dl[-1] + (P[i] - P[i - 1]).length)
    L = dl[-1] or 1.0
    konce = cz.get("konce", ["kopula", "kopula"])
    # pierścienie (z dodatkowymi pierścieniami zaokrąglenia końców)
    pier = []                          # (środek, A, B, a, b, n, t, czy_koniec)
    for i in range(n):
        pier.append((P[i], A[i], B[i], a[i], b[i], wyk[i], dl[i] / L, False))

    def zaokr(idx, kier, rodzaj):
        c, AA, BB, aa, bb, nn, t, _ = pier[idx]
        Tk = T[0] * -1 if kier < 0 else T[-1]
        if rodzaj == "kopula":
            r = min(aa, bb) * cz.get("kopula", 0.9)
            dod = []
            for k in (1, 2, 3):
                f = k / 4.0 * math.pi / 2
                dod.append((c + Tk * (r * math.sin(f)), AA, BB, aa * math.cos(f), bb * math.cos(f), nn, t, True))
            return dod, c + Tk * r
        if rodzaj == "plaski":
            r = min(aa, bb) * 0.25
            dod = [(c + Tk * (r * 0.6), AA, BB, aa - r * 0.5, bb - r * 0.5, nn, t, True),
                   (c + Tk * r, AA, BB, aa - r * 1.2, bb - r * 1.2, nn, t, True)]
            return dod, c + Tk * r
        if rodzaj == "szpic":
            return [], c + Tk * 0.0
        return [], None
    przod, czubek0 = zaokr(0, -1, konce[0])
    tyl, czubek1 = zaokr(n - 1, 1, konce[1])
    pier = przod[::-1] + pier + tyl
    bm = bmesh.new()
    lt = bm.faces.layers.int.new("ton")
    pal_dom = cz.get("ton", "x")
    rings = []
    for (c, AA, BB, aa, bb, nn, t, kon) in pier:
        r = []
        for j in range(segm):
            th = 2 * math.pi * j / segm
            x, z = _se(math.cos(th), math.sin(th), nn)
            r.append(bm.verts.new(c + AA * (aa * x) + BB * (bb * z)))
        rings.append(r)
    meta = []
    for i in range(len(rings) - 1):
        for j in range(segm):
            j2 = (j + 1) % segm
            f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
            meta.append((f, pier[i][6], 360.0 * (j + 0.5) / segm, pier[i][7] or pier[i + 1][7]))
    for czubek, ring, odwr in ((czubek0, rings[0], True), (czubek1, rings[-1], False)):
        if czubek is None:
            continue
        v = bm.verts.new(czubek)
        for j in range(segm):
            j2 = (j + 1) % segm
            f = bm.faces.new((ring[j2], ring[j], v) if odwr else (ring[j], ring[j2], v))
            meta.append((f, 0.0 if odwr else 1.0, 360.0 * (j + 0.5) / segm, True))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f, t, kat, kon in meta:
        nrm = f.normal
        f[lt] = pal.nr(ton_sciany(cz.get("tony"), pal_dom, t=t, kat=kat, ny=nrm.y, koniec=kon,
                                  pkt=tuple(f.calc_center_median()), nrm=tuple(nrm)))
    return bm


def obrot(cz, pal):
    """Bryła obrotowa z profilu (r, y), przekształcona: skala → obrót (Roblox) → przesunięcie. kat = [od, do] (stopnie)
    — wycinek bryły (np. półkole huby), boki wycinka zamknięte płaską ścianą profilu (ton „ton_ciecia”)."""
    prof = cz["profil"]
    segm = int(cz.get("segm", 24))
    wycinek = cz.get("kat")
    bm = bmesh.new()
    lt = bm.faces.layers.int.new("ton")
    S = cz.get("skala", (1.0, 1.0, 1.0))
    R = BP.obrot_dane(cz.get("rot", (0, 0, 0)))
    c = Vector(cz.get("srodek", (0, 0, 0)))

    def tr(x, y, z):
        return c + R @ Vector((x * S[0], y * S[1], z * S[2]))
    if wycinek:
        k0, k1 = (math.radians(v) for v in wycinek)
        katy = [k0 + (k1 - k0) * j / segm for j in range(segm + 1)]
    else:
        katy = [2 * math.pi * j / segm for j in range(segm)]
    nk = len(katy)
    rings, oski = [], {}
    for k, (r, y) in enumerate(prof):
        if r <= 1e-6:
            oski[k] = bm.verts.new(tr(0.0, y, 0.0))
            rings.append(None)
            continue
        rings.append([bm.verts.new(tr(r * math.cos(a), y, r * math.sin(a))) for a in katy])
    meta = []
    zakres = range(nk - 1) if wycinek else range(nk)
    for k in range(len(prof) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for j in zakres:
            j2 = (j + 1) % nk
            if r0 is None and r1 is not None:
                f = bm.faces.new((oski[k], r1[j2], r1[j]))
            elif r1 is None and r0 is not None:
                f = bm.faces.new((r0[j], r0[j2], oski[k + 1]))
            elif r0 is not None:
                f = bm.faces.new((r0[j], r0[j2], r1[j2], r1[j]))
            else:
                continue
            meta.append((f, k, False))
    if wycinek:                                   # boki wycinka: płaskie ściany profilu
        for j in (0, nk - 1):
            obwod = [oski[k] if rings[k] is None else rings[k][j] for k in range(len(prof))]
            uniq = []
            for v in obwod:
                if v not in uniq:
                    uniq.append(v)
            if len(uniq) >= 3:
                f = bm.faces.new(uniq)
                meta.append((f, -1, True))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    kropki = [(Vector(BP.obrot_dane(cz.get("rot", (0, 0, 0))) @ Vector(kk["kier"])).normalized(),
               math.cos(math.radians(kk["r"])), kk["ton"]) for kk in cz.get("kropki", [])]
    for f, k, bok in meta:
        if bok:
            f[lt] = pal.nr(cz.get("ton_ciecia", cz.get("ton", "x")))
            continue
        t = ton_sciany([dict(r, t=r["seg"]) if "seg" in r else r for r in cz.get("tony", [])], cz.get("ton", "x"),
                       t=float(k), ny=f.normal.y, pkt=tuple(f.calc_center_median()), nrm=tuple(f.normal))
        d = (f.calc_center_median() - c)
        if d.length > 1e-6 and kropki:
            dn = d.normalized()
            for kier, cosr, ton in kropki:
                if dn.dot(kier) >= cosr:
                    t = ton
        f[lt] = pal.nr(t)
    return bm


def kule(cz, pal):
    """Metaballe (gładka zlewka kul) → siatka w układzie danych."""
    mb = bpy.data.metaballs.new("_mb")
    mb.resolution = mb.render_resolution = float(cz.get("rozdz", 0.04))
    mb.threshold = float(cz.get("prog", 0.6))
    for k in cz["kule"]:
        el = mb.elements.new(type="ELLIPSOID")
        x, y, z, rx, ry, rz = k[:6]
        el.co = C3 @ Vector((x, y, z))
        el.radius = 1.0
        el.size_x, el.size_y, el.size_z = rx, rz, ry           # osie Blendera: (x, −z, y) danych
        if len(k) > 6:
            el.rotation = (C3 @ BP.obrot_dane(k[6]) @ C3T).to_quaternion()
        el.stiffness = float(cz.get("sztywnosc", 2.0))
    ob = bpy.data.objects.new("_mb", mb)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.metaballs.remove(mb)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.transform(bm, matrix=C3T.to_4x4(), verts=bm.verts)          # z powrotem do układu danych
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    lt = bm.faces.layers.int.new("ton")
    kropki = [(Vector(kk["p"]), kk["r"], kk["ton"]) for kk in cz.get("kropki", [])]
    for f in bm.faces:
        p = f.calc_center_median()
        t = ton_sciany(cz.get("tony"), cz.get("ton", "x"), ny=f.normal.y, pkt=tuple(p), nrm=tuple(f.normal))
        for kp, r, ton in kropki:
            if (p - kp).length <= r:
                t = ton
        f[lt] = pal.nr(t)
    return bm


BUDOWA = {"loft": loft, "obrot": obrot, "kule": kule}


def obiekt_z_bm(nazwa, bm):
    """bmesh w układzie danych → obiekt Blendera (x, −z, y)."""
    bmesh.ops.transform(bm, matrix=C3.to_4x4(), verts=bm.verts)
    me = bpy.data.meshes.new(nazwa)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nazwa, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def trojkaty(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def zastosuj(ob, mod):
    BP.zaznacz([ob])
    bpy.ops.object.modifier_apply(modifier=mod.name)


def bron(d, wyj):
    """Siatka broni: części → wygładzenie → budżet → złączenie → normalne ważone → UV palety. Zwraca obiekt."""
    pal = Paleta(d["paleta"])
    czesci = []
    for i, cz in enumerate(d["czesci"]):
        bm = BUDOWA[cz["typ"]](cz, pal)
        ob = obiekt_z_bm("%s_%02d" % (d["id"], i), bm)
        if cz.get("subsurf"):
            m = ob.modifiers.new("Sub", "SUBSURF")
            m.levels = m.render_levels = int(cz["subsurf"])
            zastosuj(ob, m)
        czesci.append(ob)
    # budżet: Decimate część po części (atrybut tonu zostaje przy ścianach)
    suma = sum(trojkaty(o) for o in czesci)
    stale = sum(trojkaty(o) for o, cz in zip(czesci, d["czesci"]) if cz.get("bez_decymacji"))
    budzet = int(d.get("budzet", 3500))
    if suma > budzet:
        k = max(0.1, (budzet - stale)) / float(max(1, suma - stale))
        for o, cz in zip(czesci, d["czesci"]):
            if trojkaty(o) < 120 or cz.get("bez_decymacji"):
                continue
            m = o.modifiers.new("Dec", "DECIMATE")
            m.decimate_type, m.ratio = "COLLAPSE", max(0.12, k * cz.get("waga_budzetu", 1.0))
            m.use_collapse_triangulate = True
            zastosuj(o, m)
    BP.zaznacz(czesci)
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ob.data.name = d["id"]
    me = ob.data
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    BP.zaznacz([ob])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-5)
    bpy.ops.mesh.quads_convert_to_tris()
    bpy.ops.object.mode_set(mode="OBJECT")
    wn = ob.modifiers.new("WN", "WEIGHTED_NORMAL")
    wn.keep_sharp, wn.weight = True, 50
    zastosuj(ob, wn)
    # UV: każda ściana w komórce swojego tonu (wewnętrzna połowa komórki — bez przecieku przy filtrowaniu)
    G = pal.G
    n = len(me.polygons)
    tony = [0] * n
    me.attributes["ton"].data.foreach_get("value", tony)
    uvs = [0.0] * (2 * len(me.loops))
    for poly in me.polygons:
        ki = tony[poly.index]
        cx, cy = ki % G, ki // G
        u0, u1, v0, v1 = (cx + 0.3) / G, (cx + 0.7) / G, (cy + 0.3) / G, (cy + 0.7) / G
        rogi = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
        for j, li in enumerate(poly.loop_indices):
            uvs[2 * li], uvs[2 * li + 1] = rogi[j % 4]
    me.attributes.remove(me.attributes["ton"])
    me.uv_layers.new(name="UVMap")
    me.uv_layers["UVMap"].data.foreach_set("uv", uvs)
    img = pal.obraz(d["id"] + "_kolor", os.path.join(wyj, d["id"] + "_tekstury"))
    mat = BP.nowy_material(d["id"] + "_Mat")
    nt = mat.node_tree
    bsdf = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image, tx.interpolation = img, "Closest"
    nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.62
    me.materials.append(mat)
    ob["roblox_zaczep"] = d.get("zaczep", "RightGripAttachment")
    log("%s: %d trójkątów (przed budżetem %d), %d kolorów" % (d["id"], trojkaty(ob), suma, len(pal.klucze)))
    return ob


def eksport(ob, sciezka):
    BP.zaznacz([ob])
    bpy.ops.export_scene.gltf(filepath=sciezka, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_animations=False, export_materials="EXPORT",
                              export_normals=True)


def punkty_danych(ob):
    """Wierzchołki w układzie danych (do kontroli przenikania)."""
    return [list(C3T @ v.co) for v in ob.data.vertices]


# =========================================================================== rendery
def ujecia(d, ob, wyj, rozmiar=900):
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 32)
    pliki = []
    mw0 = ob.matrix_world.copy()
    for u in d["ujecia"]:
        ob.matrix_world = (C3 @ BP.obrot_dane(u["obrot"]) @ C3T).to_4x4() @ mw0
        bpy.context.view_layer.update()
        BP.kamera(sc, u.get("kamera", (0.0, 0.08, 1.0)), BP.punkty([ob]), u.get("orto", False), margines=1.08,
                  ogniskowa=85.0)
        p = os.path.join(wyj, "%s_%s.png" % (d["id"], u["nazwa"]))
        BP.renderuj(sc, p, u.get("rozmiar", rozmiar), przezroczyste=True, fmt="PNG")
        pliki.append(p)
    ob.matrix_world = mw0
    bpy.context.view_layer.update()
    return pliki


def kot(k, glb):
    """Kot z bronią w klatce klipu: postać z pakietu biblioteki (z atrapą broni), atrapa zastąpiona siatką GLB w ramce
    korekty chwytu (R0, t0) na kości `kosc`, poza klipu, kadr 3/4, obrys komiksowy jak na planszach biblioteki."""
    with open(k["plik_pakietu"], encoding="utf-8") as f:
        pak = json.load(f)
    d = next(m for m in pak["modele"] if m["id"] == k["id_modelu"])
    BP.nowa_scena(30)
    m = BP.zbuduj_postac(d, k["tmp"])
    for o in list(m["akc"]):
        if o.name.startswith(k["akcesorium"]):
            m["render"].remove(o)
            bpy.data.objects.remove(o)
    przed = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    nowe = [o for o in bpy.data.objects if o not in przed and o.type == "MESH"]
    w = nowe[0]
    for o in bpy.data.objects:
        if o not in przed and o is not w:
            bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    mw = w.matrix_world.copy()
    w.parent = None
    M = (C3 @ Matrix(k["R0"]) @ C3T).to_4x4()
    # ramka przez macierz obiektu (normalne ważone z GLB zostają poprawne), potem rodzic = szkielet bez odwrotności
    w.matrix_world = Matrix.Translation(C3 @ Vector(k["t0"])) @ M @ mw
    BP.przypnij(w, m["arm"], k["kosc"])
    w.matrix_parent_inverse = Matrix.Identity(4)
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 32)
    akcja = m["akcje"][k["klip"]]
    BP.ustaw_akcje(m["arm"], akcja)
    f = float(k["klatka"])
    sc.frame_set(int(f), subframe=f - int(f))
    bpy.context.view_layer.update()
    model = m["render"] + [w]
    sk = BP.skrzynka(model)
    roz = max(BP.wymiary(sk))
    BP.dodaj_obrys(m["render"], max(0.02, 0.0085 * roz))     # obrys tylko na kocie: broń gładka, jak w grze
    BP.podloze(max(8.0, roz * 3))
    BP.kamera(sc, k.get("kierunek", BP.BOHATER), BP.punkty(model), False, margines=1.1, ogniskowa=BP.OGNISKOWA)
    BP.renderuj(sc, k["wyj"], k.get("rozmiar", 760))
    log("KOT", k["wyj"])


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--opis", required=True)
    a = ap.parse_args(argv)
    with open(a.opis, encoding="utf-8") as f:
        opis = json.load(f)
    wyj = opis["wyj"]
    os.makedirs(wyj, exist_ok=True)
    wynik = {}
    for d in opis.get("bronie", []):
        BP.nowa_scena(30)
        ob = bron(d, wyj)
        glb = os.path.join(wyj, d["id"] + ".glb")
        eksport(ob, glb)
        wynik[d["id"]] = {"glb": glb, "trojkaty": trojkaty(ob), "punkty": punkty_danych(ob),
                          "ujecia": ujecia(d, ob, opis.get("tmp", wyj))}
        log("GLB", glb)
    if opis.get("bronie"):
        with open(os.path.join(opis.get("tmp", wyj), "bronie_wynik.json"), "w", encoding="utf-8") as f:
            json.dump(wynik, f)
    for k in opis.get("koty", []):
        kot(k, k["glb"])


if __name__ == "__main__":
    main()
