# -*- coding: utf-8 -*-
"""Scena, światło, kamera i ustawienia renderu (Cycles, OptiX) dla filmów serialu."""
import math
import os

import bpy
from mathutils import Matrix, Quaternion, Vector

import film as F

KL = 24                                    # klatek na sekundę


def nowa_scena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    F._mat.clear()
    sc = bpy.context.scene
    sc.render.fps = KL
    if os.environ.get("BC_PROCESOR"):                # mała próba składni, gdy karta graficzna jest zajęta
        sc.render.engine, sc.cycles.device = "CYCLES", "CPU"
        sc.render.threads_mode, sc.render.threads = "FIXED", 2
        return sc
    cp = bpy.context.preferences.addons["cycles"].preferences
    cp.compute_device_type = "OPTIX"
    cp.get_devices()
    for d in cp.devices:
        d.use = d.type == "OPTIX"
    if not any(d.type == "OPTIX" for d in cp.devices):
        raise SystemExit("brak OptiX — nie renderuję na procesorze")
    sc.render.engine, sc.cycles.device = "CYCLES", "GPU"
    return sc


def pierwszenstwo():
    """Render na karcie dostaje wyższy priorytet procesora (Windows): cudze obliczenia na wszystkich rdzeniach potrafią
    spowolnić go trzykrotnie. Próby na procesorze (BC_PROCESOR) zostają w tle."""
    if os.name != "nt" or os.environ.get("BC_PROCESOR"):
        return
    try:
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x8000)
    except Exception:
        pass


def ustaw(szer=1080, wys=1920, probki=48, ruch=True, mgla=True):
    pierwszenstwo()
    sc = bpy.context.scene
    r, c = sc.render, sc.cycles
    r.resolution_x, r.resolution_y, r.resolution_percentage = szer, wys, 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.use_persistent_data = True
    r.use_motion_blur = ruch
    r.motion_blur_shutter = 0.5
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = probki, True, 0.04
    c.use_denoising, c.denoiser, c.denoising_use_gpu = True, "OPENIMAGEDENOISE", not os.environ.get("BC_PROCESOR")
    c.denoising_input_passes, c.denoising_prefilter, c.denoising_quality = "RGB_ALBEDO_NORMAL", "FAST", "BALANCED"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 5, 2, 3
    c.transmission_bounces, c.transparent_max_bounces, c.volume_bounces = 4, 8, 0
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct = 6, 0
    try:
        c.volume_biased, c.volume_step_rate, c.volume_max_steps = True, 4, 96
    except AttributeError:
        pass
    c.use_animated_seed = True
    c.use_light_tree = True
    sc.cycles_curves.shape = "RIBBONS"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.0
    return sc


def swiat(kolor, moc):
    w = bpy.data.worlds.new("swiat")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
    if not nt.nodes.get("World Output"):
        o = nt.nodes.new("ShaderNodeOutputWorld")
        nt.links.new(bg.outputs[0], o.inputs[0])
    bg.inputs[0].default_value = F.hex_(kolor, 1)
    bg.inputs[1].default_value = moc
    bpy.context.scene.world = w
    return bg


def patrz(poz, cel, przechyl=0.0):
    return (Vector(cel) - Vector(poz)).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(przechyl))


def swiatlo(typ, poz, cel=(0, 0, 0), moc=100, kolor="FFFFFF", rozm=1.0, kat=45, rodzic=None, nazwa="swiatlo", miekko=0.6):
    d = bpy.data.lights.new(nazwa, typ)
    d.energy, d.color = moc, F.hex_(kolor)
    if typ == "AREA":
        d.shape, d.size = "DISK", rozm             # okrągły błysk w oku
    elif typ == "SUN":
        d.angle = rozm
    else:
        d.shadow_soft_size = rozm
    if typ == "SPOT":
        d.spot_size, d.spot_blend = math.radians(kat), miekko
    o = bpy.data.objects.new(nazwa, d)
    o.rotation_mode = "QUATERNION"
    o.location = poz
    o.rotation_quaternion = patrz(poz, cel)
    bpy.context.scene.collection.objects.link(o)
    if rodzic:
        o.parent = rodzic
    return o


_kam = {}


def kamera():
    sc = bpy.context.scene
    if sc.camera:
        return sc.camera
    d = bpy.data.cameras.new("kamera")
    o = bpy.data.objects.new("kamera", d)
    o.rotation_mode = "QUATERNION"
    sc.collection.objects.link(o)
    d.sensor_fit = "VERTICAL"              # pion: ogniskowa liczona od wysokości kadru
    d.sensor_height = 36
    d.clip_start, d.clip_end = 1.0, 200            # krople tuż przy obiektywie robiły jednoklatkową zasłonę
    d.dof.use_dof = True
    d.dof.aperture_blades = 7
    sc.camera = o
    return o


def kamera_stala(poz, cel, ogn=50, przysl=1.4, ostrosc=None, przechyl=0):
    o = kamera()
    o.location, o.rotation_quaternion = poz, patrz(poz, cel, przechyl)
    o.data.lens = ogn
    o.data.dof.aperture_fstop = przysl
    o.data.dof.focus_distance = ostrosc or (Vector(cel) - Vector(poz)).length
    return o


def kamera_klatka(kl, poz, cel, ogn, przysl, ostrosc, przechyl=0, reka=0.0, t=0.0):
    """Zapis kamery w klatce; `reka` = siła ruchu z ręki (stopnie)."""
    o = kamera()
    q = patrz(poz, cel, przechyl)
    if reka:
        from mathutils import Euler
        q = q @ Euler([math.radians(reka * F.szum(t, 11, 0.8)), math.radians(reka * F.szum(t, 23, 0.7)), math.radians(reka * 0.6 * F.szum(t, 37, 0.5))]).to_quaternion()
        poz = Vector(poz) + Vector((F.szum(t, 5, 0.6), F.szum(t, 6, 0.5), F.szum(t, 7, 0.7))) * 0.018 * reka
    if kl > 1 and o.rotation_quaternion.dot(q) < 0:
        q = -q
    o.location, o.rotation_quaternion = poz, q
    F.nagraj(o, kl)
    d = o.data
    d.lens, d.dof.aperture_fstop, d.dof.focus_distance = ogn, przysl, ostrosc
    d.keyframe_insert("lens", frame=kl)
    d.dof.keyframe_insert("focus_distance", frame=kl)
    d.dof.keyframe_insert("aperture_fstop", frame=kl)


def mgla(poz, rozm, gest=0.02, kolor="AEBBD6", anizo=0.35, szum=0.0):
    """Pudło mgły (objętość rozpraszająca) — widoczne snopy światła i głębia planów."""
    m, w, l, out = F._wezly("mgla%s%s" % (gest, poz))
    v = w("VolumeScatter", in_Color=F.hex_(kolor, 1), in_Density=gest, in_Anisotropy=anizo)
    if szum:
        ko = w("NewGeometry")
        n = w("TexNoise", in_Scale=szum, in_Detail=2.0)
        l(ko, n, "Position", "Vector")
        mr = w("MapRange", in_1=0.35, in_2=0.7, in_3=0.15 * gest, in_4=2.0 * gest)
        l(n, mr, 0), l(mr, v, 0, "Density")
    nt = m.node_tree
    nt.links.new(v.outputs[0], out.inputs["Volume"])
    vv, ff = F.klocek(*rozm, 0.01, 1)
    o = F.obiekt("mgla", F.siatka("mgla", vv, ff, m, False), poz=poz)
    return o
