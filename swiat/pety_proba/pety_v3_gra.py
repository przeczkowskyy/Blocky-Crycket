# -*- coding: utf-8 -*-
"""Gładkie pety krain (D-341, Paweł 24.12.2026) → pliki do wgrania i dane dla gry.

    python -B swiat/pety_proba/pety_v3_gra.py zbierz [<id>…]     # po pety_v3.py buduj + render danej krainy
    python -B swiat/pety_proba/pety_v3_gra.py maski  [<id>…]     # podgląd masek świecenia (katalog TEMP/pety_v3)

`zbierz` bierze GLB i siatki z TEMP/pety_v3 (robi je swiat/postacie/pety_v3.py), dokłada petom epickim i legendarnym maskę
świecenia (kanał metaliczności, w Studio SurfaceAppearance.EmissiveMask) i zapisuje:
    swiat/postacie/wynik/pety_v3/gra/<id>.glb     do wgrania (poza repo, *.glb)
    swiat/pety_proba/pety_v3_siatki.json          środek i wymiary siatki każdej kości (studa, przód +Z, skala 1), kolory Neon
Wgranie i wstawienie: pety_siatki.py. Kości, klipy, zaczepy i skala zostają z dzisiejszego peta (dane_petow.rig_klockow).
Świecenie = bryły z tabeli SWIECI, a w nich tylko podany zakres koloru, więc rama latarni czy kreski buzi nie świecą.
"""
import json
import os
import struct
import sys
import tempfile

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

CACHE = os.path.join(tempfile.gettempdir(), "pety_v3")
GRA = os.path.join(REPO, "swiat", "postacie", "wynik", "pety_v3", "gra")
SIATKI = os.path.join(TU, "pety_v3_siatki.json")
PETY = ["zoledziak", "mchowy_slimak", "lisciolis", "swietlikowka", "jelonek_gaju", "palkus", "nenufarek", "wazeczka", "ognik",
        "perlowa_wydra", "ananasik", "leniwczyk", "tukanik", "posazek", "jaguarek", "kaktusik", "fenek", "wielbladek",
        "skarabeusz", "sfinksik", "swistaczek", "owieczka_chmurka", "pandka", "irbis", "yeti_maluch"]
# kości, które w całości są światełkiem (Neon w kolorze, bez tekstury) — jak dziś w grze
NEON = {"swietlikowka": {"Swietlik1": "FFD94A", "Swietlik2": "FFD94A", "Swietlik3": "FFD94A"},
        "ognik": {"Iskra1": "8CFFB0", "Iskra2": "8CFFB0"}}
# zakresy koloru: (odcień od, do [stopnie], nasycenie od, jasność od)
TURKUS, ZOLTY, ZIELEN, LOD, WSZYSTKO = (160, 208, 0.3, 0.55), (30, 62, 0.4, 0.8), (120, 170, 0.25, 0.5), (185, 220, 0.12, 0.6), (0, 360, 0, 0.45)


def _aureola(P):
    r = np.hypot(P[:, 0], P[:, 1] - 7.55)
    return (P[:, 2] < -0.6) & (r > 2.95)


# pet → [(bryła, zakres koloru, siła 0–1, warunek na środek trójkąta w jednostkach roboczych albo None)]
SWIECI = {
    "swietlikowka": [("Latarenka", ZOLTY, 1.0, None), ("Klamra", ZOLTY, 0.35, None)],
    "jelonek_gaju": [("Klejnot", TURKUS, 1.0, None), ("Poroze", TURKUS, 0.55, None), ("Korona", TURKUS, 1.0, None)],
    "ognik": [("Plomien", WSZYSTKO, 0.35, None), ("Plomyk", ZIELEN, 0.6, None), ("Smuga", ZIELEN, 0.3, None), ("Smuga2", ZIELEN, 0.5, None)],
    "perlowa_wydra": [("Perla", WSZYSTKO, 0.35, None), ("Korona", TURKUS, 1.0, None)],
    "posazek": [("Oczy", WSZYSTKO, 0.9, None)] + [(n, TURKUS, 1.0, None) for n in ("Glowa", "Tulow", "RekaL", "RekaP", "Kamien1", "Kamien2")],
    "jaguarek": [("Korale", TURKUS, 0.8, None), ("Wianek", ZOLTY, 0.7, None)],
    "skarabeusz": [("Slonce", WSZYSTKO, 0.55, None), ("Czulki", ZOLTY, 0.6, None), ("Glowa", TURKUS, 1.0, None)],
    "sfinksik": [("Nemes", ZOLTY, 0.55, _aureola), ("Nemes", TURKUS, 1.0, None), ("Kolnierz", TURKUS, 0.8, None), ("Skrzydla", TURKUS, 0.6, None)],
    "irbis": [("Krysztal czola", WSZYSTKO, 0.8, None)],
    "yeti_maluch": [("Krysztal", TURKUS, 1.0, None), ("Rogi", LOD, 0.45, None), ("Latarenka", ZOLTY, 1.0, None),
                    ("Sniezynka1", WSZYSTKO, 0.6, None), ("Sniezynka2", WSZYSTKO, 0.6, None)],
}


def siatki(pid):
    s = np.load(os.path.join(CACHE, pid + "_c.npz"))
    return [{k: s["%s%d" % (k, i)] for k in "VFU"} | {"kosc": str(s["k%d" % i]), "nazwa": str(s["n%d" % i])} for i in range(int(s["ile"]))]


def _pole_koloru(kolor, zakres):
    hsv = np.asarray(kolor.convert("HSV"), np.float32)
    h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    od, do, sm, vm = zakres
    return (h >= od) & (h <= do) & (s >= sm) & (v >= vm)


def maska(pid):
    """Obraz L (biel = świeci) w UV peta albo None; błąd, gdy któryś wpis tabeli nic nie zaznaczył."""
    if pid not in SWIECI:
        return None
    kolor = Image.open(os.path.join(CACHE, pid + "_kolor.png")).convert("RGB")
    R = kolor.width
    from swiat.postacie import pety_v3_wspolne as W
    sk = W.skala(pid)
    wyn = np.zeros((R, R), np.float32)
    S = siatki(pid)
    for nazwa, zakres, sila, warunek in SWIECI[pid]:
        br = [x for x in S if x["nazwa"] == nazwa]
        if not br:
            raise SystemExit("%s: nie ma bryły %s" % (pid, nazwa))
        im = Image.new("L", (R, R), 0)
        dr = ImageDraw.Draw(im)
        for x in br:
            srodki = x["V"][x["F"]].mean(1) / sk
            ok = np.ones(len(srodki), bool) if warunek is None else warunek(srodki)
            for uv in x["U"].reshape(-1, 3, 2)[ok]:              # UV są na rogach ścian, nie na wierzchołkach
                dr.polygon([(float(u) * R, (1 - float(v)) * R) for u, v in uv], fill=255, outline=255)
        zazn = (np.asarray(im.filter(ImageFilter.MaxFilter(3))) > 0) & _pole_koloru(kolor, zakres)
        if zazn.sum() < 40:
            raise SystemExit("%s: bryła %s — zakres koloru nic nie zaznaczył" % (pid, nazwa))
        wyn = np.maximum(wyn, zazn * sila)
    return Image.fromarray((wyn * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.8))


def z_maska(glb, m, szorstkosc):
    """GLB z maską świecenia w kanale metaliczności (B) mapy szorstkości. Importer Robloxa pomija emissiveTexture (sprawdzone
    24.12.2026), a metaliczność zapisuje jako osobny obraz — pety_siatki.py podpina go potem jako EmissiveMask."""
    import io
    dl = struct.unpack("<I", glb[12:16])[0]
    g, dane = json.loads(glb[20:20 + dl]), bytearray(glb[20 + dl + 8:])
    mat = next(x for x in g["materials"] if "baseColorTexture" in x.get("pbrMetallicRoughness", {}))["pbrMetallicRoughness"]
    r = szorstkosc.convert("L")
    b = io.BytesIO()
    Image.merge("RGB", (Image.new("L", r.size, 255), r, m.resize(r.size))).save(b, "PNG", optimize=True)
    while len(dane) % 4:
        dane.append(0)
    g["bufferViews"].append({"buffer": 0, "byteOffset": len(dane), "byteLength": len(b.getvalue())})
    dane += b.getvalue()
    while len(dane) % 4:
        dane.append(0)
    obraz = g["images"][g["textures"][mat["metallicRoughnessTexture"]["index"]]["source"]]
    obraz.update(bufferView=len(g["bufferViews"]) - 1, mimeType="image/png", name=obraz.get("name", "mat") + "_swieci")
    mat["metallicFactor"] = 1
    g["buffers"][0]["byteLength"] = len(dane)
    j = json.dumps(g, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    return (struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(dane)) + struct.pack("<I4s", len(j), b"JSON") + j
            + struct.pack("<I4s", len(dane), b"BIN\0") + bytes(dane))


def zbierz(ids):
    os.makedirs(GRA, exist_ok=True)
    wyn = json.load(open(SIATKI, encoding="utf-8")) if os.path.isfile(SIATKI) else {}
    for pid in ids:
        with open(os.path.join(CACHE, pid + ".glb"), "rb") as f:
            glb = f.read()
        m = maska(pid)
        if m:
            glb = z_maska(glb, m, Image.open(os.path.join(CACHE, pid + "_mat.png")))
        with open(os.path.join(GRA, pid + ".glb"), "wb") as f:
            f.write(glb)
        kosci = {}
        for x in siatki(pid):
            kosci.setdefault(x["kosc"], []).append(x["V"][np.unique(x["F"])])
        d = {}
        for k, l in kosci.items():
            V = np.concatenate(l)
            a, c = V.min(0), V.max(0)
            d[k] = {"srodek": [round(float(v), 4) for v in (a + c) / 2], "rozmiar": [round(float(v), 4) for v in c - a]}
            if k in NEON.get(pid, {}):
                d[k]["neon"] = NEON[pid][k]
        wyn[pid] = {"trojkaty": int(sum(len(x["F"]) for x in siatki(pid))), "swieci": bool(m), "kosci": d}
        print("  %s: %d siatek, %d trójkątów, GLB %d KB%s" % (pid, len(d), wyn[pid]["trojkaty"], len(glb) // 1024, ", z maską" if m else ""))
    with open(SIATKI, "w", encoding="utf-8", newline="\n") as f:
        json.dump({p: wyn[p] for p in PETY if p in wyn}, f, ensure_ascii=False, indent=1)


def podglad_masek(ids):
    ids = [p for p in ids if p in SWIECI]
    im = Image.new("RGB", (400 * min(5, len(ids)), 400 * ((len(ids) + 4) // 5)))
    for i, pid in enumerate(ids):
        k = Image.open(os.path.join(CACHE, pid + "_kolor.png")).convert("RGB")
        m = np.asarray(maska(pid), np.float32)[..., None] / 255
        a = np.asarray(k, np.float32) * (0.18 + 0.82 * m)
        im.paste(Image.fromarray(a.astype(np.uint8)).resize((400, 400)), (i % 5 * 400, i // 5 * 400))
    p = os.path.join(CACHE, "maski.jpg")
    im.save(p, quality=85)
    print(p)


if __name__ == "__main__":
    for st_ in (sys.stdout, sys.stderr):
        st_.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2 or sys.argv[1] not in ("zbierz", "maski") or any(p not in PETY for p in sys.argv[2:]):
        sys.exit(__doc__)
    {"zbierz": zbierz, "maski": podglad_masek}[sys.argv[1]](sys.argv[2:] or PETY)
