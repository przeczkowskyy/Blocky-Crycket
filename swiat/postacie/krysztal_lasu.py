# -*- coding: utf-8 -*-
"""KRYSZTAŁ STRAŻNIKA LASU (Forest Gem) — playtest #25 (Paweł 14.12.2026). Status: propozycja (do akceptacji).

Przedmiot za pierwszą wygraną z Grove Guardianem: „służy do odpalenia bramy teleportu” (w grze: „Activates the
teleport gate.”). Gładki, miękki kryształ w stylu Candy (metoda skilla modele-z-ikon: bryła kodem, Bevel, Shade
Smooth + Weighted Normal, kolory jako czyste plamy palety): sześciokątny kryształ w zieleni gemu z krainy.json
(portal.kolor_gemu 3DFF8A, ten sam kolor co runy gniazda), złota obręcz z dwoma złotymi listkami (las), świecący
czubek jako osobna siatka Swiec_Czubek (Neon w Roblox, jeden kolor).

Układ (1 jednostka = 1 stud): (0, 0, 0) = środek kryształu, oś kryształu pionowo, przód (płaskie lico) ku −Y
Blendera (= przód +Z danych), wysokość WYS studa. W gnieździe portalu (Gniazdo, atrybut Gem = 4,35 st nad stopą)
klient obraca go dziś jako sześcian Neon 0,85 st — ten model może go zastąpić (skala 0,85–1,0).

    python -B swiat/postacie/krysztal_lasu.py            # Blender: GLB, rendery, ikona 512 px, plansza
    python -B swiat/postacie/krysztal_lasu.py --sucho    # tylko lista części i wymiarów (bez Blendera)

Wynik: swiat/postacie/wynik/krysztal_lasu/
    krysztal_lasu.glb            — siatki Krysztal (kryształ, obręcz, listki; tekstura palety) i Swiec_Czubek
    krysztal_lasu_ikona.png      — ikona 512 px, przezroczyste tło (render modelu + obrys + poświata i iskierki)
    krysztal_lasu_plansza.jpg    — ikona | przód | 3/4 | skala w grze (gniazdo portalu i manekin kota)
Wgranie do Roblox (model i ikona) — dopiero po „tak” człowieka.
"""
import json
import math
import os
import subprocess
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
ID = "krysztal_lasu"
WYNIK = os.path.join(TU, "wynik", ID)
NAZWA_GRY = "Forest Gem"
OPIS_GRY = "Activates the teleport gate."

WYS = 1.95                      # wysokość kryształu (studa)
SPLASZCZENIE = 0.78             # głębokość przekroju względem szerokości (lico czytelne z przodu)
# pierścienie kryształu od dołu: (z od dolnego czubka, promień)
PIERSCIENIE = [(0.0, 0.0), (0.42, 0.33), (1.30, 0.38), (1.55, 0.26), (WYS, 0.0)]
OBRECZ_Z, OBRECZ_R, OBRECZ_GR = 0.50, 0.345, 0.05
GNIAZDO_GEM_Y = 4.35            # Gniazdo: atrybut Gem = stopa + 4,35 (swiat/teleport_chmury/zbuduj.py)

PALETA = {
    "jasny": "9CFFC8", "zielen": "3DFF8A", "srodek": "22C96A", "cien": "138A4E", "gleboki": "0B5E38",
    "czubek": "86FFBC",
    "zloto": "F2C230", "zloto_ciemne": "C38E1C", "zloto_jasne": "FFE27A",
    # tylko plansza (gniazdo portalu z krainy.json, manekin)
    "kamien": "B4AEBE", "kamien_c": "8E889C", "tusz": "17121F", "runa": "3DFF8A", "manekin": "9AA0AC",
}


def czesci_opis():
    return [
        ("Krysztal", "sześciokątny kryształ, %d pierścieni, wys. %.2f st, szer. %.2f st, lico %.2f st" % (
            len(PIERSCIENIE), WYS, 2 * max(r for _, r in PIERSCIENIE), 2 * max(r for _, r in PIERSCIENIE) * SPLASZCZENIE)),
        ("Krysztal", "złota obręcz na wys. %.2f st + 2 złote listki z przodu" % OBRECZ_Z),
        ("Swiec_Czubek", "czubek kryształu (od z = %.2f), Neon %s" % (PIERSCIENIE[-2][0], PALETA["czubek"])),
    ]


# =========================================================================== Blender
def _blender():
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
    sys.path.insert(0, os.path.join(TU, "biblioteka"))
    import blender_postac as BP

    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    wyj = argv[argv.index("--wyj") + 1]
    os.makedirs(wyj, exist_ok=True)

    def log(*a):
        print("KRYSZTAL |", *a, flush=True)

    BP.nowa_scena(30)
    KLUCZE = list(PALETA)
    materialy = {}

    def material(k):
        if k in materialy:
            return materialy[k]
        m = BP.nowy_material("M_" + k)
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*BP.lin(PALETA[k]), 1.0)
        if k.startswith("zloto"):
            b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = 0.75, 0.3
        elif k in ("kamien", "kamien_c", "tusz", "manekin"):
            b.inputs["Roughness"].default_value = 0.8
        else:
            b.inputs["Roughness"].default_value = 0.16
            b.inputs["Emission Color"].default_value = (*BP.lin(PALETA[k]), 1.0)
            b.inputs["Emission Strength"].default_value = {"czubek": 0.8, "runa": 2.5}.get(k, 0.12)
        m.diffuse_color = (*BP.lin(PALETA[k]), 1.0)
        materialy[k] = m
        return m

    def obiekt(nazwa, bm, klucze):
        me = bpy.data.meshes.new(nazwa)
        bm.to_mesh(me)
        bm.free()
        for k in klucze:
            me.materials.append(material(k))
        ob = bpy.data.objects.new(nazwa, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob

    def wygladz(ob, bevel=0.03, segm=2, kat=25):
        BP.zaznacz([ob])
        if bevel:
            m = ob.modifiers.new("Bevel", "BEVEL")
            m.width, m.segments, m.limit_method = bevel, segm, "ANGLE"
            m.angle_limit = math.radians(kat)
            m.harden_normals = False
            bpy.ops.object.modifier_apply(modifier=m.name)
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
        wn = ob.modifiers.new("WN", "WEIGHTED_NORMAL")
        wn.keep_sharp, wn.weight, wn.mode = True, 100, "FACE_AREA"
        bpy.ops.object.modifier_apply(modifier=wn.name)

    # ---------------------------------------------------------------- kryształ (bez czubka) i czubek
    n = 6
    katy = [math.radians(-120 + 60 * k) for k in range(n)]      # lico (ściana) dokładnie ku −Y
    z0 = WYS / 2.0
    swiatlo = Vector((-0.75, -0.45, 0.5)).normalized()       # z lewej, z przodu, z góry (jak na ikonach)

    def ton(nrm, dol):
        d = nrm.dot(swiatlo)
        skala = ["jasny", "zielen", "srodek", "cien", "gleboki"]
        i = 0 if d > 0.6 else 1 if d > 0.2 else 2 if d > -0.45 else 3
        return skala[min(4, i + (1 if dol else 0))]

    def kryształ(od, do, nazwa, staly_ton=None):
        bm = bmesh.new()
        pierscienie = []
        for z, r in PIERSCIENIE[od:do + 1]:
            if r <= 1e-6:
                pierscienie.append([bm.verts.new((0.0, 0.0, z - z0))])
            else:
                pierscienie.append([bm.verts.new((r * math.cos(a), r * math.sin(a) * SPLASZCZENIE, z - z0)) for a in katy])
        for i in range(len(pierscienie) - 1):
            a, b = pierscienie[i], pierscienie[i + 1]
            for k in range(n):
                k2 = (k + 1) % n
                if len(a) == 1:
                    bm.faces.new((a[0], b[k2], b[k]))
                elif len(b) == 1:
                    bm.faces.new((a[k], a[k2], b[0]))
                else:
                    bm.faces.new((a[k], a[k2], b[k2], b[k]))
        if len(pierscienie[0]) > 1:
            bm.faces.new(list(reversed(pierscienie[0])))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        klucze = []
        for f in bm.faces:
            k = staly_ton or ton(f.normal, f.calc_center_median().z < PIERSCIENIE[1][0] - z0 + 1e-3)
            if k not in klucze:
                klucze.append(k)
            f.material_index = klucze.index(k)
        return obiekt(nazwa, bm, klucze)

    cialo = kryształ(0, 3, "R_Krysztal")
    wygladz(cialo, 0.028, 2, 20)
    czubek = kryształ(3, 4, "R_Czubek", "czubek")
    wygladz(czubek, 0.022, 2, 20)

    # ---------------------------------------------------------------- złota obręcz i listki
    bpy.ops.mesh.primitive_torus_add(major_radius=OBRECZ_R, minor_radius=OBRECZ_GR, major_segments=36,
                                     minor_segments=10, location=(0, 0, OBRECZ_Z - z0))
    obr = bpy.context.active_object
    obr.name = "Obrecz"
    obr.scale = (1.0, SPLASZCZENIE + 0.035, 1.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obr.data.materials.append(material("zloto"))
    obr.data.polygons.foreach_set("use_smooth", [True] * len(obr.data.polygons))

    def lisc(nazwa, strona):
        L, W, G = 0.34, 0.15, 0.04
        bm = bmesh.new()
        kontur = []
        for i in range(13):
            t = i / 12.0
            kontur.append((t * L, (W / 2) * math.sin(math.pi * t) ** 0.75))
        for i in range(11, 0, -1):
            t = i / 12.0
            kontur.append((t * L, -(W / 2) * math.sin(math.pi * t) ** 0.75))
        gora = [bm.verts.new((x, y, G / 2)) for x, y in kontur]
        dol = [bm.verts.new((x, y, -G / 2)) for x, y in kontur]
        bm.faces.new(gora)
        bm.faces.new(list(reversed(dol)))
        m = len(kontur)
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new((gora[i], dol[i], dol[j], gora[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            f.material_index = 0 if f.normal.z > 0.5 else 1
        ob = obiekt(nazwa, bm, ["zloto_jasne", "zloto_ciemne"])
        s = ob.modifiers.new("Sub", "SUBSURF")
        s.levels = 1
        BP.zaznacz([ob])
        bpy.ops.object.modifier_apply(modifier=s.name)
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
        # liść leży na licu (płaszczyzna XZ, wierzch ku −Y), od obręczy w górę i na zewnątrz
        kat = math.radians(52 if strona > 0 else 128)
        ob.matrix_world = (Matrix.Translation((0.03 * strona, -0.285, OBRECZ_Z - z0 + 0.02))
                           @ Matrix.Rotation(math.radians(90 - 8), 4, "X") @ Matrix.Rotation(kat, 4, "Z"))
        return ob

    lp, ll = lisc("Lisc_P", 1), lisc("Lisc_L", -1)
    # nit na środku obręczy (łączy listki)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.065, segments=16, ring_count=8,
                                         location=(0, -0.3, OBRECZ_Z - z0 + 0.01))
    nit = bpy.context.active_object
    nit.name = "Nit"
    nit.scale = (1.0, 0.7, 1.0)
    nit.data.materials.append(material("zloto_jasne"))
    nit.data.polygons.foreach_set("use_smooth", [True] * len(nit.data.polygons))
    model = [cialo, czubek, obr, lp, ll, nit]
    bpy.context.view_layer.update()

    # ---------------------------------------------------------------- eksport GLB: kopie złączone, UV palety
    G = 4
    while G * G < len(KLUCZE):
        G *= 2

    def obraz_palety():
        import numpy as np
        cs = 8
        W = G * cs
        a = np.ones((W, W, 4), np.float32)
        a[..., :3] = 0.5
        for i, k in enumerate(KLUCZE):
            cx, cy = i % G, i // G
            a[cy * cs:(cy + 1) * cs, cx * cs:(cx + 1) * cs, :3] = BP.srgb(PALETA[k])
        img = bpy.data.images.new(ID + "_kolor", W, W, alpha=False)
        img.pixels.foreach_set(a.ravel())
        folder = os.path.join(wyj, ID + "_tekstury")
        os.makedirs(folder, exist_ok=True)
        img.filepath_raw = os.path.join(folder, ID + "_kolor.png")
        img.file_format = "PNG"
        img.save()
        return img

    paleta_img = obraz_palety()

    def kopia_z_paleta(nazwa, zrodla):
        kopie = []
        for o in zrodla:
            c = o.copy()
            c.data = o.data.copy()
            bpy.context.scene.collection.objects.link(c)
            kopie.append(c)
        BP.zaznacz(kopie)
        bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        ob.name = ob.data.name = nazwa
        me = ob.data
        uvs = [0.0] * (2 * len(me.loops))
        for poly in me.polygons:
            k = me.materials[poly.material_index].name[2:]
            ki = KLUCZE.index(k)
            cx, cy = ki % G, ki // G
            u0, u1, v0, v1 = (cx + 0.3) / G, (cx + 0.7) / G, (cy + 0.3) / G, (cy + 0.7) / G
            rogi = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
            for j, li in enumerate(poly.loop_indices):
                uvs[2 * li], uvs[2 * li + 1] = rogi[j % 4]
        uv = me.uv_layers.new(name="UVMap")
        uv.data.foreach_set("uv", uvs)
        me.materials.clear()
        m = BP.nowy_material(nazwa + "_Mat")
        b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        tx = m.node_tree.nodes.new("ShaderNodeTexImage")
        tx.image, tx.interpolation = paleta_img, "Closest"
        m.node_tree.links.new(tx.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.4
        me.materials.append(m)
        return ob

    eks = [kopia_z_paleta("Krysztal", [cialo, obr, lp, ll, nit]), kopia_z_paleta("Swiec_Czubek", [czubek])]
    eks[0]["Rzadkosc"] = "Quest"
    BP.zaznacz(eks)
    glb = os.path.join(wyj, ID + ".glb")
    bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_animations=False, export_materials="EXPORT",
                              export_normals=True)
    tr = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in eks}
    sk = BP.skrzynka(eks)
    log("GLB %s: trójkąty %s, wymiary (dane x, y, z) %s" % (glb, tr, BP.wymiary(sk)))
    for o in eks:
        bpy.data.objects.remove(o)

    # ---------------------------------------------------------------- rendery
    sc = bpy.context.scene
    BP.przygotuj_render(sc, 48)
    korzen = bpy.data.objects.new("_Korzen", None)
    sc.collection.objects.link(korzen)
    for o in model:
        o.parent = korzen

    def ujecie(nazwa, kier, rozmiar=900, przezr=False, obrot=(0, 0, 0), obiekty=None, margines=1.12, ogn=85.0):
        korzen.rotation_euler = obrot
        bpy.context.view_layer.update()
        pts = BP.punkty(obiekty or model)
        BP.kamera(sc, kier, pts, False, margines=margines, ogniskowa=ogn)
        p = os.path.join(wyj, "%s_%s.png" % (ID, nazwa))
        BP.renderuj(sc, p, rozmiar, przezroczyste=przezr, fmt="PNG")
        log("render", p)
        return p

    ujecie("przod", (0.0, 0.08, 1.0))
    ujecie("bok", (1.0, 0.08, 0.0))
    ujecie("34", (0.62, 0.32, 1.0))
    # ikona: kryształ lekko pochylony (jak odłamek WalkaIkonaOdlamek), obrys komiksowy, przezroczyste tło
    mody = BP.dodaj_obrys(model, 0.026)
    ujecie("ikona_surowa", (0.42, 0.22, 1.0), rozmiar=900, przezr=True, obrot=(0, math.radians(-16), 0), margines=1.06)
    for o, m in zip(model, mody):
        o.modifiers.remove(m)
        o.data.materials.pop()
    # skala w grze: cokół gniazda portalu (wymiary z teleport_chmury/zbuduj.py) + manekin kota
    def blok(nazwa, rozm, poz, k, ksztalt="kostka"):
        if ksztalt == "walec":
            bpy.ops.mesh.primitive_cylinder_add(radius=rozm[0] / 2, depth=rozm[2], vertices=32, location=poz)
        elif ksztalt == "kapsula":
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=24, ring_count=12, location=poz)
        else:
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=poz)
        o = bpy.context.active_object
        o.name = nazwa
        if ksztalt != "walec":
            o.scale = rozm
        o.data.materials.append(material(k))
        if ksztalt == "kapsula":
            o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        return o

    sc_obj = [
        blok("Cokol", (2.6, 2.6, 2.6), (0, 0, 1.9), "kamien"),
        blok("Stopa", (3.4, 3.4, 0.6), (0, 0, 0.3), "kamien_c"),
        blok("Czapa", (3.2, 3.2, 0.45), (0, 0, 3.425), "kamien_c"),
        blok("Wglebienie", (1.4, 1.4, 0.16), (0, 0, 3.68), "tusz", "walec"),
    ]
    for i, x in enumerate((-0.75, 0.0, 0.75)):
        sc_obj.append(blok("Runa", (0.34, 0.08, 1.3 if i == 1 else 0.8), (x, -1.33, 1.9), "runa"))
    # manekin kota (ok. 5 st jak postać R15): tułów-kapsuła i głowa
    sc_obj.append(blok("Manekin", (0.9, 0.6, 1.5), (3.6, 0.4, 1.5), "manekin", "kapsula"))
    sc_obj.append(blok("Glowa", (0.95, 0.85, 0.85), (3.6, 0.4, 3.85), "manekin", "kapsula"))
    korzen.location = (0, 0, GNIAZDO_GEM_Y)
    korzen.rotation_euler = (0, 0, 0)
    BP.podloze(9.0)
    swiatlo_gemu = bpy.data.lights.new("GemSwiatlo", "POINT")
    swiatlo_gemu.color, swiatlo_gemu.energy = BP.srgb(PALETA["zielen"]), 60.0
    lo = bpy.data.objects.new("GemSwiatlo", swiatlo_gemu)
    lo.location = (0, -0.6, GNIAZDO_GEM_Y)
    sc.collection.objects.link(lo)
    bpy.context.view_layer.update()
    pts = BP.punkty(model + sc_obj)
    BP.kamera(sc, (0.55, 0.3, 1.0), pts, False, margines=1.12, ogniskowa=60.0)
    p = os.path.join(wyj, "%s_skala.png" % ID)
    BP.renderuj(sc, p, 900, fmt="PNG")
    log("render", p)
    with open(os.path.join(wyj, ID + "_wynik.json"), "w", encoding="utf-8") as f:
        json.dump({"glb": glb, "trojkaty": tr, "wymiary": BP.wymiary(sk)}, f, ensure_ascii=False, indent=1)


# =========================================================================== obróbka (zwykły Python + PIL)
def ikona(wyj):
    """Surowy render ikony → 512 px: przycięcie, poświata w kolorze gemu, iskierki (jak WalkaIkonaOdlamek)."""
    from PIL import Image, ImageDraw, ImageFilter
    src = Image.open(os.path.join(wyj, ID + "_ikona_surowa.png")).convert("RGBA")
    bb = src.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    src = src.crop(bb)
    N = 512
    zapas = 0.13
    k = (N * (1 - 2 * zapas)) / max(src.size)
    src = src.resize((max(1, round(src.size[0] * k)), max(1, round(src.size[1] * k))), Image.LANCZOS)
    plotno = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    ox, oy = (N - src.size[0]) // 2, (N - src.size[1]) // 2
    # poświata: rozmyta maska w kolorze gemu, pod modelem
    maska = Image.new("L", (N, N), 0)
    maska.paste(src.getchannel("A"), (ox, oy))
    maska = maska.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(18))
    zielen = tuple(int(PALETA["zielen"][i:i + 2], 16) for i in (0, 2, 4))
    poswiata = Image.new("RGBA", (N, N), zielen + (0,))
    poswiata.putalpha(maska.point(lambda a: int(a * 0.55)))
    plotno = Image.alpha_composite(plotno, poswiata)
    plotno.alpha_composite(src, (ox, oy))
    d = ImageDraw.Draw(plotno)

    def iskra(cx, cy, r, kolor):
        w = r * 0.28
        d.polygon([(cx, cy - r), (cx + w, cy - w), (cx + r, cy), (cx + w, cy + w), (cx, cy + r), (cx - w, cy + w),
                   (cx - r, cy), (cx - w, cy - w)], fill=kolor)

    jasna = tuple(int(PALETA["jasny"][i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    for cx, cy, r in ((402, 92, 30), (108, 130, 20), (430, 372, 18), (86, 404, 24), (448, 220, 11)):
        iskra(cx, cy, r, jasna)
    for cx, cy, r in ((370, 60, 6), (70, 250, 7), (150, 460, 6)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=jasna)
    sciezka = os.path.join(wyj, ID + "_ikona.png")
    plotno.save(sciezka)
    return sciezka


def plansza(wyj):
    from PIL import Image, ImageDraw, ImageFont
    pola = [("ikona 512 px", ID + "_ikona.png"), ("przód", ID + "_przod.png"), ("3/4", ID + "_34.png"),
            ("skala w grze: gniazdo portalu + kot", ID + "_skala.png")]
    R = 520
    tlo = Image.new("RGB", (R * len(pola), R + 120), (238, 233, 246))
    d = ImageDraw.Draw(tlo)
    try:
        f1 = ImageFont.truetype("arialbd.ttf", 26)
        f2 = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    for i, (podpis, plik) in enumerate(pola):
        im = Image.open(os.path.join(wyj, plik)).convert("RGBA")
        im.thumbnail((R - 20, R - 20), Image.LANCZOS)
        if plik.endswith("_ikona.png"):
            szach = Image.new("RGBA", (R - 20, R - 20), (200, 210, 230, 255))
            szach.alpha_composite(im, ((R - 20 - im.size[0]) // 2, (R - 20 - im.size[1]) // 2))
            im = szach
        tlo.paste(im.convert("RGB"), (i * R + 10 + (R - 20 - im.size[0]) // 2, 10 + (R - 20 - im.size[1]) // 2))
        d.text((i * R + 16, R + 4), podpis, fill=(40, 30, 60), font=f2)
    d.text((16, R + 44), "%s — %s  (#25, Krysztal Straznika Lasu, propozycja do akceptacji)" % (NAZWA_GRY, OPIS_GRY),
           fill=(23, 18, 31), font=f1)
    sciezka = os.path.join(wyj, ID + "_plansza.jpg")
    tlo.save(sciezka, quality=90)
    return sciezka


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for nazwa, opis in czesci_opis():
        print("%-14s %s" % (nazwa, opis))
    if "--sucho" in sys.argv:
        return
    sys.path.insert(0, REPO)
    from swiat.biblioteka.podglad import blender_exe, zajmij_blender, zwolnij_blender
    os.makedirs(WYNIK, exist_ok=True)
    blok = zajmij_blender()
    try:
        t0 = time.time()
        r = subprocess.run([blender_exe(), "-b", "--factory-startup", "--python-exit-code", "1", "--python",
                            os.path.abspath(__file__), "--", "--wyj", WYNIK], capture_output=True, timeout=20 * 60,
                           creationflags=0x08000000 if os.name == "nt" else 0)
    finally:
        zwolnij_blender(blok)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    for linia in out.splitlines():
        if linia.startswith("KRYSZTAL |"):
            print(linia)
    if r.returncode != 0:
        print("\n".join(out.splitlines()[-40:]))
        raise SystemExit("Blender: błąd (kod %d)" % r.returncode)
    print("Blender: %.0f s" % (time.time() - t0))
    print("ikona:", ikona(WYNIK))
    print("plansza:", plansza(WYNIK))


if __name__ == "__main__":
    try:
        import bpy  # noqa: F401
        W_BLENDERZE = True
    except ImportError:
        W_BLENDERZE = False
    if W_BLENDERZE:
        _blender()
    else:
        main()
