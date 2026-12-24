#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tnie arkusze UI (assets/raw/Crycket11/arkusz*.png) na części z przezroczystym tłem: assets/processed/Crycket11/C11*.png.

python -B Crycket11/narzedzia/ui_tnij.py            # tnie, zapisuje wpisy w assets/manifest.json i podgląd na ciemnym tle
Kolejność części to kolejność na arkuszu: rzędami od góry, w rzędzie od lewej (przy arkuszu 2: według środka części).
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
KORZEN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW, WY = os.path.join(KORZEN, "assets", "raw", "Crycket11"), os.path.join(KORZEN, "assets", "processed", "Crycket11")
OBRYS = np.array([34, 14, 72], float)
# nazwa: (dłuższy bok w pikselach, rodzaj)
ARK1 = [
    [("C11PillPink", 640), ("C11PillBlue", 640), ("C11PillGreen", 640), ("C11PillViolet", 640)],
    [("C11BtnHome", 256), ("C11BtnSkills", 256), ("C11BtnGear", 256), ("C11BtnClose", 256), ("C11BtnBack", 256)],
    [("C11SkillDzwiek", 420), ("C11SkillZycia", 420), ("C11SkillSmok", 420), ("C11SkillCzas", 420), ("C11SkillKlebek", 420)],
    [("C11IconBall", 256), ("C11IconGlove", 256), ("C11IconLock", 256), ("C11IconBolt", 256), ("C11IconStar", 256), ("C11IconTrophy", 256)],
]
DZIURY = {"C11IconLock", "C11IconTrophy"}  # w środku tych części prześwituje tło


def maska(a):
    tlo = (a.min(axis=2) > 246)
    et, _ = nd.label(tlo)
    brzeg = set(np.unique(np.concatenate([et[0], et[-1], et[:, 0], et[:, -1]]))) - {0}
    return tlo, np.isin(et, list(brzeg))


def wytnij(a, zew, tlo, box, nazwa, bok):
    y0, y1, x0, x1 = box
    m = 14
    y0, x0 = max(0, y0 - m), max(0, x0 - m)
    y1, x1 = min(a.shape[0], y1 + m), min(a.shape[1], x1 + m)
    c, pusto = a[y0:y1, x0:x1].astype(float), zew[y0:y1, x0:x1].copy()
    if nazwa in DZIURY:
        et, n = nd.label(tlo[y0:y1, x0:x1] & ~pusto)
        for i in range(1, n + 1):
            if (et == i).sum() > 1500:
                pusto |= et == i
    # brzeg: mieszanka obrysu z bielą → krycie z jasności, barwa obrysu
    blisko = nd.distance_transform_edt(~pusto)
    kryc = np.clip((255 - c.mean(axis=2)) / (255 - OBRYS.mean()), 0, 1)
    alfa = np.where(pusto, 0.0, 1.0)
    pas = (blisko > 0) & (blisko < 5)
    alfa[pas] = np.maximum(kryc[pas], np.clip((blisko[pas] - 3.5) / 1.5, 0, 1) * (c.mean(axis=2)[pas] < 200))
    c[pas] = np.where((alfa[pas] < 0.98)[:, None], OBRYS, c[pas])
    c[pusto] = OBRYS
    im = np.dstack([c * alfa[..., None], alfa * 255])  # mnożone przez krycie, żeby zmniejszanie nie robiło białej obwódki
    kan = [Image.fromarray(im[..., k].astype(np.float32), "F") for k in range(4)]
    s = bok / max(c.shape[:2])
    roz = (max(1, round(c.shape[1] * s)), max(1, round(c.shape[0] * s)))
    kan = [np.asarray(k.resize(roz, Image.LANCZOS)) for k in kan]
    A = np.clip(kan[3], 0, 255)
    rgb = np.dstack(kan[:3]) / np.maximum(A[..., None] / 255, 1e-3)
    wyn = np.dstack([np.clip(rgb, 0, 255), A]).round().astype(np.uint8)
    return Image.fromarray(wyn, "RGBA")


def czesci(plik, prog=20000):
    a = np.asarray(Image.open(plik).convert("RGB"))
    tlo, zew = maska(a)
    et, n = nd.label(~zew)
    bl = nd.find_objects(et)
    pola = nd.sum(~zew, et, range(1, n + 1))
    out = []
    for i, s in enumerate(bl):
        if pola[i] > prog:
            out.append((s[0].start, s[0].stop, s[1].start, s[1].stop))
    return a, tlo, zew, out


def rzedy(boxy, ile):
    """dzieli części na rzędy o znanej liczbie elementów"""
    boxy = sorted(boxy, key=lambda b: (b[0] + b[1]) / 2)
    out, i = [], 0
    for n in ile:
        out.append(sorted(boxy[i:i + n], key=lambda b: b[2]))
        i += n
    return out


def podglad(nazwy, plik):
    W, H, x, y, rz = 1500, 1500, 10, 10, 0
    t = Image.new("RGB", (W, H), (96, 200, 130))
    d = ImageDraw.Draw(t)
    for n in nazwy:
        im = Image.open(os.path.join(WY, n + ".png"))
        im.thumbnail((230, 230))
        if x + im.width > W - 10:
            x, y, rz = 10, y + rz + 26, 0
        t.paste(im, (x, y), im)
        d.text((x, y + im.height + 2), n, fill=(20, 10, 40))
        x, rz = x + max(im.width, 90) + 14, max(rz, im.height)
    t.crop((0, 0, W, min(H, y + rz + 30))).save(plik, quality=90)


def main():
    os.makedirs(WY, exist_ok=True)
    zrob = []
    a, tlo, zew, boxy = czesci(os.path.join(RAW, "arkusz1.png"))
    print("arkusz 1:", len(boxy))
    for rz, opis in zip(rzedy(boxy, [len(r) for r in ARK1]), ARK1):
        for box, (nazwa, bok) in zip(rz, opis):
            wytnij(a, zew, tlo, box, nazwa, bok).save(os.path.join(WY, nazwa + ".png"))
            zrob.append(nazwa)
    p2 = os.path.join(RAW, "arkusz2.png")
    if os.path.exists(p2):
        import ui_tnij2
        zrob += ui_tnij2.zrob(sys.modules[__name__], p2)
    podglad(zrob, os.path.join(WY, "_podglad.jpg"))
    for n in zrob:
        subprocess.run([sys.executable, os.path.join(KORZEN, "tools", "manifest.py"), "upsert", n, "category=button", "status=processed",
                        "processed=assets/processed/Crycket11/%s.png" % n, "usage=Crycket 11 (prototyp): UI z arkuszy z 25.12.2026, Crycket11/narzedzia/ui_tnij.py"],
                       cwd=KORZEN, check=True, stdout=subprocess.DEVNULL)
    print(len(zrob), "części")


if __name__ == "__main__":
    main()
