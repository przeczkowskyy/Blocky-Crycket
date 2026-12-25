#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tnie arkusze pełnej gry (assets/raw/Crycket11/gra1…gra5) na kilka wspólnych obrazów, żeby telefon pobierał mało plików.

python -B Crycket11/narzedzia/ui_tnij3.py     # zapisuje assets/processed/Crycket11/C11A*.png, Crycket11/zrodla/wspolne/Atlas.luau i podgląd
Atlas.luau mówi, gdzie w obrazie leży każda część: { obraz, x, y, szerokość, wysokość, { lewy, górny, prawy, dolny brzeg do rozciągania } }.
"""
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as nd
KORZEN = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW, WY = os.path.join(KORZEN, "assets", "raw", "Crycket11"), os.path.join(KORZEN, "assets", "processed", "Crycket11")
LUA = os.path.join(KORZEN, "Crycket11", "zrodla", "wspolne", "Atlas.luau")
SIATKI = {  # arkusz: (nazwa obrazu, kolumny, rzędy, bok komórki, nazwy)
    "gra1_buty": ("C11ABoots", 4, 3, 256, ["but%02d" % i for i in range(1, 13)]),
    "gra2_bramki": ("C11AGoals", 3, 3, 340, ["bramka%02d" % i for i in range(1, 10)]),
    "gra3_zwierzaki": ("C11APets", 4, 3, 256, ["krolik", "kaczka", "lis", "jelen", "jez", "fenek", "skarabeusz", "sfinks", "mis", "chomik", "owca", "smoczek"]),
    "gra4_ikony": ("C11AIcons", 5, 4, 204, ["moneta", "monety", "koniczyna", "kop", "szybkosc", "plecak", "notes1", "notes2", "notes3", "bramka",
                                            "kapsula", "kapsula2", "zagadka", "klodka", "ptaszek", "korona", "lapka", "plotek", "obronca", "puchar"]),
}
DZIURY = {"klodka", "puchar", "korona", "bramka", "plotek"} | {"bramka%02d" % i for i in range(1, 10)}
SWIECA = {"notes3", "slotG"}  # żółta poświata wokół części: krycie z niebieskiego kanału


def wczytaj(n):
    a = np.asarray(Image.open(os.path.join(RAW, n + ".png")).convert("RGB"))
    tlo = a.min(axis=2) > 243
    et, _ = nd.label(tlo)
    brzeg = np.unique(np.concatenate([et[0], et[-1], et[:, 0], et[:, -1]]))
    zew = np.isin(et, brzeg[brzeg > 0])
    return a, tlo, zew


def wytnij(a, tlo, zew, box, nazwa=""):
    """Wycinek z kryciem 0–1. Barwa brzegu bierze się z najbliższego punktu w głębi, więc działa też bez ciemnego obrysu."""
    m = 40
    y0, y1, x0, x1 = max(0, box[0] - m), min(a.shape[0], box[1] + m), max(0, box[2] - m), min(a.shape[1], box[3] + m)
    c, pusto = a[y0:y1, x0:x1].astype(float), zew[y0:y1, x0:x1].copy()
    et, n = nd.label(~pusto)  # skrawki sąsiednich części, które weszły w margines
    for i, b in enumerate(nd.find_objects(et), 1):
        if b[0].start + y0 < box[0] or b[0].stop + y0 > box[1] or b[1].start + x0 < box[2] or b[1].stop + x0 > box[3]:
            pusto[b] |= et[b] == i
            c[b][et[b] == i] = 255
    if nazwa in DZIURY:
        et, n = nd.label(tlo[y0:y1, x0:x1] & ~pusto)
        pola = nd.sum(et > 0, et, range(1, n + 1))
        for i, b in enumerate(nd.find_objects(et), 1):
            if pola[i - 1] > 900 and not (nazwa == "bramka07" and (b[0].start + b[0].stop) / 2 < 0.27 * c.shape[0]):  # u góry siódmej bramki to odblask lukru
                pusto |= et == i
    if nazwa in SWIECA:
        jasne = (c[..., 0] > 236) & (c[..., 1] > 196)
        et, _ = nd.label(jasne)
        b = np.unique(np.concatenate([et[0], et[-1], et[:, 0], et[:, -1]]))
        poza = np.isin(et, b[b > 0])
        alfa = np.where(poza, np.clip((250 - c[..., 2]) / 170, 0, 1) * 0.95, 1.0)
        c[poza] = (255, 214, 74)
        return c, alfa
    odl = nd.distance_transform_edt(~pusto)
    gleb = odl >= 6
    _, idx = nd.distance_transform_edt(~gleb, return_indices=True)
    F = c[idx[0], idx[1]]
    alfa = np.where(pusto, 0.0, 1.0)
    pas = (odl > 0) & (odl < 6)
    d = 255 - F
    al = ((255 - c) * d).sum(axis=2) / np.maximum((d * d).sum(axis=2), 1)
    alfa[pas] = np.clip(al[pas], 0, 1)
    c[pas] = F[pas]
    c[pusto] = F[pusto]
    return c, alfa


def przytnij(c, alfa, prog=0.02):
    ys, xs = np.where(alfa > prog)
    s = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return c[s], alfa[s]


def zmniejsz(c, alfa, roz):
    kan = [Image.fromarray((c[..., k] * alfa).astype(np.float32), "F") for k in range(3)] + [Image.fromarray((alfa * 255).astype(np.float32), "F")]
    kan = [np.asarray(k.resize(roz, Image.LANCZOS)) for k in kan]
    A = np.clip(kan[3], 0, 255)
    rgb = np.clip(np.dstack(kan[:3]) / np.maximum(A[..., None] / 255, 1e-3), 0, 255)
    return Image.fromarray(np.dstack([rgb, A]).round().astype(np.uint8), "RGBA")


def rozlej(im):
    """Barwa pod przezroczystością = barwa brzegu, żeby skalowanie w grze nie robiło obwódki."""
    b = np.asarray(im).copy()
    _, idx = nd.distance_transform_edt(b[..., 3] < 8, return_indices=True)
    b[..., :3] = b[idx[0], idx[1], :3]
    return Image.fromarray(b, "RGBA")


def siatka(ark):
    obraz, kol, rz, bok, nazwy = SIATKI[ark]
    a, tlo, zew = wczytaj(ark)
    et, n = nd.label(~zew)
    pola = nd.sum(~zew, et, range(1, n + 1))
    W, H, wpisy = kol * bok, rz * bok, {}
    kom = {}
    for i, s in enumerate(nd.find_objects(et), 1):
        if pola[i - 1] < 1200:
            continue
        kx, ky = (s[1].start + s[1].stop) / 2 / a.shape[1] * kol, (s[0].start + s[0].stop) / 2 / a.shape[0] * rz
        k = (min(rz - 1, int(ky)), min(kol - 1, int(kx)))
        b = kom.get(k)
        n_ = (s[0].start, s[0].stop, s[1].start, s[1].stop)
        kom[k] = n_ if not b else (min(b[0], n_[0]), max(b[1], n_[1]), min(b[2], n_[2]), max(b[3], n_[3]))
    assert len(kom) == len(nazwy), (ark, len(kom))
    t = Image.new("RGBA", (W, H), (34, 14, 72, 0))
    for (r, k), box in sorted(kom.items()):
        nazwa = nazwy[r * kol + k]
        c, al = przytnij(*wytnij(a, tlo, zew, box, nazwa), 0.45 if nazwa in SWIECA else 0.02)
        s = (bok - 10) / max(c.shape[:2])
        im = zmniejsz(c, al, (round(c.shape[1] * s), round(c.shape[0] * s)))
        t.paste(im, (k * bok + (bok - im.width) // 2, r * bok + (bok - im.height) // 2))
        wpisy[nazwa] = [obraz, k * bok, r * bok, bok, bok]
    rozlej(t).save(os.path.join(WY, obraz + ".png"), optimize=True)
    return wpisy


# arkusz 5: środek części w pikselach przy szerokości 1600 → nazwa
CZ5 = {"okno": (415, 385), "kartaGreen": (1181, 106), "kartaBlue": (1181, 256), "kartaPink": (1181, 406), "kartaGold": (1181, 556), "kartaGrey": (1181, 706),
       "pasek": (415, 809), "pasekZ": (415, 918), "fart": (1181, 884), "slot": (148, 1077), "slotG": (358, 1077), "plyta": (725, 1077),
       "zakl": (1136, 1032), "zakl2": (1414, 1032), "guzG": (1085, 1125), "guzO": (1274, 1125), "guzS": (1463, 1125)}


def okna():
    a, tlo, zew = wczytaj("gra5_okna")
    sk = a.shape[1] / 1600
    et, n = nd.label(~zew)
    pola = nd.sum(~zew, et, range(1, n + 1))
    cz = {}
    for i, s in enumerate(nd.find_objects(et), 1):
        if pola[i - 1] < 20000:
            continue
        sr = ((s[1].start + s[1].stop) / 2 / sk, (s[0].start + s[0].stop) / 2 / sk)
        nazwa = min(CZ5, key=lambda k: (CZ5[k][0] - sr[0]) ** 2 + (CZ5[k][1] - sr[1]) ** 2)
        if sr[1] > 1000 and (s[1].stop - s[1].start) / sk > 500:  # zakładki stykają się obrysem
            x = round(1275 * sk)
            cz["zakl"], cz["zakl2"] = (s[0].start, s[0].stop, s[1].start, x), (s[0].start, s[0].stop, x, s[1].stop)
            continue
        cz[nazwa] = (s[0].start, s[0].stop, s[1].start, s[1].stop)
    assert not set(CZ5) - set(cz), set(CZ5) - set(cz)
    B = {k: przytnij(*wytnij(a, tlo, zew, b, k)) if k not in ("zakl", "zakl2") else zakladka(a, tlo, zew, b) for k, b in cz.items()}
    wpisy = {}
    # okno: środek wstęgi i ramy powielony, żeby okno było szersze
    c, al = B.pop("okno")
    H, W = al.shape
    dod, x = int(H * 1.46) - W, W // 2
    c = np.concatenate([c[:, :x], np.repeat(c[:, x:x + 1], dod, axis=1), c[:, x:]], axis=1)
    al = np.concatenate([al[:, :x], np.repeat(al[:, x:x + 1], dod, axis=1), al[:, x:]], axis=1)
    im = zmniejsz(c, al, (1016, round(1016 * H / al.shape[1])))
    t = Image.new("RGBA", (1024, im.height + 8), (34, 14, 72, 0))
    t.paste(im, (4, 4))
    rozlej(t).save(os.path.join(WY, "C11AWindow.png"), optimize=True)
    wpisy["okno"] = ["C11AWindow", 0, 0, t.width, t.height, [500, 340, 500, 344]]
    # karty: pod spodem jedna pod drugą
    t, y = Image.new("RGBA", (1024, 984), (34, 14, 72, 0)), 2
    for k in ("Green", "Blue", "Pink", "Gold", "Grey"):
        im = zmniejsz(*B.pop("karta" + k), (1016, 190))
        t.paste(im, (4, y))
        wpisy["karta" + k] = ["C11ACards", 4, y, 1016, 190, [190, 60, 60, 60]]
        y += 196
    rozlej(t).save(os.path.join(WY, "C11ACards.png"), optimize=True)
    # wskaźnik szczęścia: złoty środek osobno, tor zostaje ciemny
    c, al = B["fart"]
    szer = c.shape[1] / 745
    y1, y2 = round(47 * szer), round(127 * szer)
    zl = c[y1:y2]
    zolte = (zl[..., 0] > 200) & (zl[..., 1] > 140) & (zl[..., 2] < 190)
    kol = zolte.mean(axis=0) > 0.5
    x1, x2 = round(160 * szer), np.where(kol[:round(690 * szer)])[0].max() + 1
    w2 = (x2 - x1) // 2
    pr = c[y1:y2, x2 - w2:x2 + 4]
    ciemne = np.abs(pr - np.array([36, 28, 84])).sum(axis=2) < 90
    apr = np.where(ciemne, 0.0, 1.0)
    et2, _ = nd.label(apr > 0)
    apr = np.where(et2 == et2[pr.shape[0] // 2, 10], 1.0, 0.0)
    apr = nd.gaussian_filter(apr, 1.2)
    _, idx = nd.distance_transform_edt(apr < 0.97, return_indices=True)
    pr = pr[idx[0], idx[1]]
    B["fartZ"] = przytnij(np.concatenate([pr[:, ::-1], pr], axis=1), np.concatenate([apr[:, ::-1], apr], axis=1))
    wzor = round((x2 / szer + 8) * szer)
    c2 = c.copy()
    yy, xx = np.mgrid[y1 - 2:y2 + 2, round(120 * szer):wzor]
    m = np.hypot(xx / szer - 84, yy / szer - 87) > 71.5  # wszystko na prawo od okrągłej obręczy
    c2[y1 - 2:y2 + 2, round(120 * szer):wzor][m] = np.broadcast_to(c[y1 - 2:y2 + 2, wzor:wzor + 1], m.shape + (3,))[m]
    B["fart"] = (c2, al)
    # zielone wypełnienie: samo wnętrze paska, zaokrąglone
    c, al = B["pasekZ"]
    szer = c.shape[1] / 717
    c = c[round(19 * szer):round(67 * szer), round(24 * szer):round(693 * szer)]
    h, w = c.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    r = 14 * szer
    dx, dy = np.maximum(r - np.minimum(xx, w - 1 - xx), 0), np.maximum(r - np.minimum(yy, h - 1 - yy), 0)
    B["pasekZ"] = (c, np.clip(r - np.hypot(dx, dy) + 0.5, 0, 1))
    roz = {"pasek": 500, "pasekZ": 470, "fart": 880, "fartZ": 440, "slot": 180, "slotG": 214, "plyta": 480, "zakl": 260, "zakl2": 260, "guzG": 240, "guzO": 240, "guzS": 240}
    brz = {"pasek": [36, 28, 36, 28], "pasekZ": [22, 18, 22, 18], "fartZ": [36, 26, 36, 26], "slot": [54, 54, 54, 54], "slotG": [70, 70, 70, 70],
           "plyta": [140, 60, 70, 60], "zakl": [50, 34, 50, 26], "zakl2": [50, 34, 50, 26], "guzG": [52, 46, 52, 46], "guzO": [52, 46, 52, 46], "guzS": [52, 46, 52, 46], "fart": [195, 80, 90, 80]}
    t, x, y, rz = Image.new("RGBA", (1024, 1024), (34, 14, 72, 0)), 4, 4, 0
    ims = {k: zmniejsz(*v, (roz[k], round(roz[k] * v[1].shape[0] / v[1].shape[1]))) for k, v in B.items()}
    for k in sorted(ims, key=lambda k: -ims[k].height):
        im = ims[k]
        if x + im.width > 1020:
            x, y, rz = 4, y + rz + 8, 0
        t.paste(im, (x, y))
        wpisy[k] = ["C11AParts", x, y, im.width, im.height, brz[k]]
        x, rz = x + im.width + 8, max(rz, im.height)
    assert y + rz < 1024, y + rz
    rozlej(t.crop((0, 0, 1024, y + rz + 4))).save(os.path.join(WY, "C11AParts.png"), optimize=True)
    return wpisy


def zakladka(a, tlo, zew, b):
    return przytnij(*wytnij(a[:, b[2]:b[3]], tlo[:, b[2]:b[3]], zew[:, b[2]:b[3]], (b[0], b[1], 0, b[3] - b[2])))


def jeden(ark):
    return siatka(ark) if ark in SIATKI else okna()


def main():
    w = {}
    with ProcessPoolExecutor(3) as pula:  # każdy arkusz osobno, trzy naraz
        for r in list(pula.map(jeden, ["gra5_okna"] + list(SIATKI))):
            w.update(r)
    w["kafel"] = ["C11ATile", 0, 0, 256, 256, [74, 74, 74, 80]]  # ten obraz nie pochodzi z arkuszy: jasny kafelek do barwienia i biała obwódka
    w["kafelO"] = ["C11ATile", 256, 0, 256, 256, [80, 80, 80, 80]]
    lin = ["-- Pisze Crycket11/narzedzia/ui_tnij3.py. Część: { obraz, x, y, szerokość, wysokość, brzegi do rozciągania }", "return {"]
    for k, v in w.items():
        lin.append('\t%s = { "%s", %d, %d, %d, %d%s },' % (k, v[0][3:], *v[1:5], ", { %d, %d, %d, %d }" % tuple(v[5]) if len(v) > 5 else ""))
    open(LUA, "w", encoding="utf8", newline="\n").write("\n".join(lin + ["}", ""]))
    ob = sorted({v[0] for v in w.values()} - {"C11ATile"})
    y, t = 0, Image.new("RGB", (2080, 4120), (96, 200, 130))
    for i, n in enumerate(ob):
        im = Image.open(os.path.join(WY, n + ".png"))
        t.paste(im, ((i % 2) * 1040, (i // 2) * 1030), im)
        subprocess.run([sys.executable, os.path.join(KORZEN, "tools", "manifest.py"), "upsert", n, "category=button", "status=processed", "processed=assets/processed/Crycket11/%s.png" % n,
                        "usage=Crycket 11: UI pełnej gry z arkuszy z 25.12.2026, Crycket11/narzedzia/ui_tnij3.py"], cwd=KORZEN, check=True, stdout=subprocess.DEVNULL)
        print(n, im.size, os.path.getsize(os.path.join(WY, n + ".png")) // 1024, "KB")
    t.crop((0, 0, 2080, 1030 * ((len(ob) + 1) // 2))).resize((1300, 644 * ((len(ob) + 1) // 2))).save(os.path.join(WY, "_podglad3.jpg"), quality=88)


if __name__ == "__main__":
    main()
