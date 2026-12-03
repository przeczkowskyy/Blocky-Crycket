#!/usr/bin/env python3
"""Poprawione grafiki okna ulepszania w kuźni (uwagi Pawła 3.12.2026: tarcza i podest źle wycięte, pasek szans
nie pasuje do tarczy, przycisk UPGRADE z cudzą ikoną). Jeden arkusz Higgsfield (Nano Banana 2.1, 1 wariant, cztery
części daleko od siebie): assets/raw/Kuznia/KuzniaUlepszaczCzesci2.png → assets/processed/Kuznia/:

  KuzniaKoloTarcza  — tarcza koła (kwadrat, środek koła w środku obrazka)
  KuzniaKoloLawa    — pasek szans z lawy (obowiązuje; pierścień z osobnej generacji przeniesiony na promienie toru)
  KuzniaKoloPasek   — (zapas, barwiony) pasek szans: pierścień dokładnie w torze tarczy (tor MIERZONY z obrazka, nie wpisany ręcznie),
                      biały z ciemnym obrysem i cieniem — gra barwi go kolorem mnożnika i tnie na wycinek
  KuzniaKoloPolysk  — biały połysk paska (osobno, bo barwienie w grze tylko przyciemnia)
  KuzniaOltarz      — podest pod przedmiot (bez poświaty; poświatę robi gra)
  KuzniaUlepsz / KuzniaUlepszOff — przycisk UPGRADE (wyłączony = odbarwiona kopia)
  KuzniaZnacznik    — znacznik krążący po obręczy (grot w dół)
  KuzniaPoswiata    — miękka biała poświata (rysowana tutaj)

Wynik dodatkowy: layout_ulepszacz2.json (tor i pasek w ułamkach boku tarczy — te same liczby ma OknoUlepszania.luau)
i podgląd assets/raw/Kuznia/ulepszacz2_podglad.png (koło złożone tak jak w grze, na ciemnym tle).

Użycie: python tools/kuznia_ulepszacz2_assets.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from process_image import remove_bg_flood, trim  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets/raw/Kuznia/KuzniaUlepszaczCzesci2.png"
OUT = ROOT / "assets/processed/Kuznia"
RAW_LAWA = ROOT / "assets/raw/Kuznia/KuzniaKoloLawaRaw.png"   # osobna generacja: sam pierścień lawy
BOK = 1024          # tarcza i pasek
MARGINES = 1.02     # kwadrat tarczy = średnica × margines
ODSTEP = 0.07       # pasek węższy od toru o ten ułamek szerokości toru z każdej strony
OBRYS = 0.0075      # grubość ciemnego obrysu paska (ułamek boku)


def plamy(bez):
    a = np.array(bez)[:, :, 3] > 24
    a = ndimage.binary_closing(a, iterations=2)
    a = ndimage.binary_fill_holes(a)
    lab, _ = ndimage.label(a)
    wynik = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        pole = int((lab[sl] == i).sum())
        if pole < 20000:
            continue
        wynik.append({"i": i, "pole": pole, "bbox": (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)})
    wynik.sort(key=lambda o: -o["pole"])
    return lab, wynik[:4]


def wytnij(bez, lab, o):
    x0, y0, x1, y1 = o["bbox"]
    kawal = np.array(bez.crop((x0, y0, x1, y1)))
    kawal[:, :, 3] = np.where(lab[y0:y1, x0:x1] == o["i"], kawal[:, :, 3], 0)
    return Image.fromarray(kawal)


def tor_tarczy(im):
    """Ciemny tor między obręczą a środkową płytą: mediana jasności na okręgach o rosnącym promieniu."""
    t = np.array(im.convert("RGBA")).astype(float)
    s = t.shape[0]
    c = (s - 1) / 2
    katy = np.linspace(0, 2 * math.pi, 720, endpoint=False)
    profil = []
    for k in range(0, int(s * 0.5)):
        xs = np.clip((c + k * np.cos(katy)).round().astype(int), 0, s - 1)
        ys = np.clip((c + k * np.sin(katy)).round().astype(int), 0, s - 1)
        px = t[ys, xs]
        jas = px[:, :3].mean(axis=1)
        nasyc = px[:, :3].max(axis=1) - px[:, :3].min(axis=1)
        profil.append((float(np.median(jas)), float(np.median(nasyc)), float(np.median(px[:, 3]))))
    # tor: najdłuższy ciąg promieni ciemnych (ale nie czarny obrys) i nienasyconych
    najl, start = (0, 0), None
    for k, (j, n_, al) in enumerate(profil + [(255, 0, 0)]):
        ok = al > 200 and 22 <= j <= 62 and n_ < 26
        if ok and start is None:
            start = k
        elif not ok and start is not None:
            if k - start > najl[1] - najl[0]:
                najl = (start, k)
            start = None
    return najl[0] / s, najl[1] / s, profil


def pierscien(wew, zew, bok=BOK, nad=4):
    """(pasek, połysk): pasek biały z ciemnym obrysem i ciemniejszym pasem przy środku; połysk = cienka biała smuga."""
    s = bok * nad
    yy, xx = np.mgrid[0:s, 0:s]
    r = np.hypot(xx - (s - 1) / 2, yy - (s - 1) / 2) / s
    w = (r >= wew) & (r <= zew)
    jas = np.full((s, s), 232.0)
    jas[r < wew + (zew - wew) * 0.34] = 186.0                      # cień cel-shading od strony środka
    jas[(r < wew + OBRYS) | (r > zew - OBRYS)] = 18.0              # obrys
    pas = np.zeros((s, s, 4), dtype=np.uint8)
    pas[:, :, 0] = pas[:, :, 1] = pas[:, :, 2] = jas.astype(np.uint8)
    pas[:, :, 3] = np.where(w, 255, 0)
    g0, g1 = zew - OBRYS - (zew - wew) * 0.30, zew - OBRYS - (zew - wew) * 0.14
    pol = np.zeros((s, s, 4), dtype=np.uint8)
    pol[:, :, :3] = 255
    pol[:, :, 3] = np.where((r >= g0) & (r <= g1), 150, 0)
    zm = lambda a: Image.fromarray(a).resize((bok, bok), Image.LANCZOS)  # noqa: E731
    return zm(pas), zm(pol)


def lawa(wew, zew, bok=BOK, nad=2):
    """Pasek z lawy (prośba Pawła 3.12.2026): wygenerowany pierścień lawy przeniesiony DOKŁADNIE na promienie paska.
    Dla każdego kąta mierzymy wewnętrzną i zewnętrzną krawędź narysowanego pierścienia (ręczny rysunek nie jest
    idealnym kołem) i rozciągamy jego przekrój na [wew, zew] — obrys trafia równo na krawędzie toru."""
    src = np.array(Image.open(RAW_LAWA).convert("RGB")).astype(float)
    H, W = src.shape[:2]
    kolor = src.min(axis=2) < 232
    kolor = ndimage.binary_opening(kolor, iterations=2)
    ys, xs = np.nonzero(kolor)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    n = 1440
    katy = np.linspace(0, 2 * math.pi, n, endpoint=False)      # 0 = godzina 12, rośnie zgodnie z zegarem
    rmax = int(min(cx, cy, W - cx, H - cy)) - 2
    rr = np.arange(rmax)
    rin, rout = np.zeros(n), np.zeros(n)
    for i, k in enumerate(katy):
        px = np.clip((cx + rr * math.sin(k)).round().astype(int), 0, W - 1)
        py = np.clip((cy - rr * math.cos(k)).round().astype(int), 0, H - 1)
        gdzie = np.nonzero(kolor[py, px])[0]
        rin[i], rout[i] = gdzie.min(), gdzie.max()
    wygl = lambda a: ndimage.median_filter(a, size=15, mode="wrap")  # noqa: E731
    rin, rout = wygl(rin) + 1.0, wygl(rout) - 1.0
    print("lawa: środek %.0f,%.0f  r_wew %.0f–%.0f  r_zew %.0f–%.0f" % (cx, cy, rin.min(), rin.max(), rout.min(), rout.max()))
    s = bok * nad
    yy, xx = np.mgrid[0:s, 0:s]
    dx, dy = (xx - (s - 1) / 2) / s, (yy - (s - 1) / 2) / s
    r = np.hypot(dx, dy)
    kat = (np.arctan2(dx, -dy) + 2 * math.pi) % (2 * math.pi)
    idx = kat / (2 * math.pi) * n
    i0 = np.floor(idx).astype(int) % n
    i1 = (i0 + 1) % n
    f = idx - np.floor(idx)
    ri = rin[i0] * (1 - f) + rin[i1] * f
    ro = rout[i0] * (1 - f) + rout[i1] * f
    t = np.clip((r - wew) / (zew - wew), 0, 1)
    rs = ri + t * (ro - ri)
    sx, sy = cx + rs * np.sin(kat), cy - rs * np.cos(kat)
    out = np.zeros((s, s, 4), dtype=np.uint8)
    for c in range(3):
        out[:, :, c] = ndimage.map_coordinates(src[:, :, c], [sy, sx], order=1, mode="nearest").clip(0, 255).astype(np.uint8)
    out[:, :, 3] = np.where((r >= wew) & (r <= zew), 255, 0)
    return Image.fromarray(out).resize((bok, bok), Image.LANCZOS)


def main():
    src = Image.open(RAW).convert("RGBA")
    bez = remove_bg_flood(src, tolerance=28)
    lab, ob = plamy(bez)
    W, H = src.size
    assert len(ob) == 4, f"oczekiwano 4 części, jest {len(ob)}"
    tarcza_o = ob[0]
    reszta = sorted(ob[1:], key=lambda o: o["bbox"][1])  # prawa kolumna od góry: podest, przycisk, znacznik
    layout = {}

    # tarcza: kwadrat o boku średnicy, środek koła w środku
    im = wytnij(bez, lab, tarcza_o)
    w, h = im.size
    print("tarcza: szer/wys =", w, h, "(różnica %.1f%%)" % (abs(w - h) / max(w, h) * 100))
    if abs(w - h) / max(w, h) > 0.012:   # lekka elipsa — wyrównujemy do koła
        d = max(w, h)
        im = im.resize((d, d), Image.LANCZOS)
        w = h = d
    s = int(round(max(w, h) * MARGINES))
    kw = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    kw.paste(im, ((s - w) // 2, (s - h) // 2), im)
    tarcza = kw.resize((BOK, BOK), Image.LANCZOS)
    tarcza.save(OUT / "KuzniaKoloTarcza.png")
    twew, tzew, _ = tor_tarczy(tarcza)
    szer = tzew - twew
    pwew, pzew = round(twew + szer * ODSTEP, 4), round(tzew - szer * ODSTEP, 4)
    layout["KuzniaKoloTarcza"] = {"rozmiar": [BOK, BOK], "tor": {"wew": round(twew, 4), "zew": round(tzew, 4)},
                                  "pasek": {"wew": pwew, "zew": pzew}, "obrecz_zew": round(0.5 / MARGINES, 4)}
    print("tor:", round(twew, 4), round(tzew, 4), "pasek:", pwew, pzew)
    pas, pol = pierscien(pwew, pzew)
    pas.save(OUT / "KuzniaKoloPasek.png")
    pol.save(OUT / "KuzniaKoloPolysk.png")
    law = None
    if RAW_LAWA.exists():
        law = lawa(pwew, pzew)
        law.save(OUT / "KuzniaKoloLawa.png")
        layout["KuzniaKoloLawa"] = {"rozmiar": [BOK, BOK]}

    for nazwa, o, maks in (("KuzniaOltarz", reszta[0], 768), ("KuzniaUlepsz", reszta[1], 900), ("KuzniaZnacznik", reszta[2], 256)):
        cz = trim(wytnij(bez, lab, o))
        cz.thumbnail((maks, maks), Image.LANCZOS)
        cz.save(OUT / f"{nazwa}.png")
        layout[nazwa] = {"rozmiar": list(cz.size), "proporcja": round(cz.size[0] / cz.size[1], 4)}
        print(nazwa, cz.size)
    # wyłączony przycisk: odbarwiony i przyciemniony
    b = np.array(Image.open(OUT / "KuzniaUlepsz.png").convert("RGBA")).astype(float)
    szary = b[:, :, :3].mean(axis=2, keepdims=True)
    b[:, :, :3] = (b[:, :, :3] * 0.12 + szary * 0.88) * 0.86
    Image.fromarray(b.clip(0, 255).astype("uint8")).save(OUT / "KuzniaUlepszOff.png")
    layout["KuzniaUlepszOff"] = dict(layout["KuzniaUlepsz"])
    # miękka okrągła poświata (biała, gra ją barwi): za przedmiotem na podeście i za kołem
    n = 384
    yy, xx = np.mgrid[0:n, 0:n]
    rr = np.hypot(xx - (n - 1) / 2, yy - (n - 1) / 2) / (n / 2)
    po = np.zeros((n, n, 4), dtype=np.uint8)
    po[:, :, :3] = 255
    po[:, :, 3] = (np.clip(1 - rr, 0, 1) ** 1.8 * 255).astype(np.uint8)
    Image.fromarray(po).save(OUT / "KuzniaPoswiata.png")
    layout["KuzniaPoswiata"] = {"rozmiar": [n, n]}
    (OUT / "layout_ulepszacz2.json").write_text(json.dumps(layout, ensure_ascii=False, indent=1), encoding="utf-8")

    # podgląd: koło złożone jak w grze (wycinek 30% od godziny 12, znacznik na obręczy) + podest + przyciski
    tlo = Image.new("RGBA", (1700, 1080), (38, 33, 31, 255))
    kolo = tarcza.copy()
    yy, xx = np.mgrid[0:BOK, 0:BOK]
    kat = (np.degrees(np.arctan2(xx - (BOK - 1) / 2, -(yy - (BOK - 1) / 2))) + 360) % 360
    for obraz, barwa in (((law, (255, 255, 255)),) if law is not None else ((pas, (90, 170, 255)), (pol, (255, 255, 255)))):
        a = np.array(obraz).astype(float)
        a[:, :, :3] = a[:, :, :3] * np.array(barwa) / 255
        a[:, :, 3] = np.where(kat <= 108, a[:, :, 3], 0)
        kolo.alpha_composite(Image.fromarray(a.astype("uint8")))
    d = ImageDraw.Draw(kolo)
    for stopnie in (0, 108):  # końce wycinka
        rad = math.radians(stopnie)
        p = lambda rr: (BOK / 2 + rr * BOK * math.sin(rad), BOK / 2 - rr * BOK * math.cos(rad))  # noqa: E731
        d.line([p(pwew), p(pzew)], fill=(18, 18, 18, 255), width=int(OBRYS * BOK * 1.4))
    zn = Image.open(OUT / "KuzniaZnacznik.png").convert("RGBA")
    zh = int(BOK * 0.15)
    zn = zn.resize((int(zn.size[0] * zh / zn.size[1]), zh), Image.LANCZOS)
    uchwyt = Image.new("RGBA", (BOK, BOK), (0, 0, 0, 0))
    uchwyt.alpha_composite(zn, ((BOK - zn.size[0]) // 2, int(BOK * (0.5 - pzew)) - int(zh * 0.72)))
    kolo.alpha_composite(uchwyt.rotate(-205, resample=Image.BICUBIC))
    kolo = kolo.resize((900, 900), Image.LANCZOS)
    tlo.alpha_composite(kolo, (40, 90))
    y = 60
    for n_ in ("KuzniaOltarz", "KuzniaUlepsz", "KuzniaUlepszOff"):
        cz = Image.open(OUT / f"{n_}.png").convert("RGBA")
        cz.thumbnail((620, 330), Image.LANCZOS)
        tlo.alpha_composite(cz, (1010, y))
        y += cz.size[1] + 40
    tlo.convert("RGB").save(ROOT / "assets/raw/Kuznia/ulepszacz2_podglad.png")
    print("zapisano podgląd")


if __name__ == "__main__":
    main()
