#!/usr/bin/env python3
"""Grafiki okna ulepszania w kuźni (Paweł i Karol 3.12.2026): jeden arkusz Higgsfield (Nano Banana 2.1, 1 wariant)
assets/raw/Kuznia/KuzniaUlepszaczCzesci.png → osobne części w assets/processed/Kuznia/ + biały pierścień wycinka
szans (rysowany tutaj, nie w Higgsfield: jego wycinek zmienia się z procentem, więc gra maluje go kodem).

Części wycina się po kształtach (osobne plamy po usunięciu białego tła), bo wskazówka zachodzi na drugi rząd;
nazwy według położenia na arkuszu. Wynik: PNG + layout_ulepszacz.json (tor tarczy w ułamkach) + contact sheet.

Użycie: python tools/kuznia_ulepszacz_assets.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from process_image import remove_bg_flood, trim  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets/raw/Kuznia/KuzniaUlepszaczCzesci.png"
OUT = ROOT / "assets/processed/Kuznia"


def kwadrat(im, bok=512, margines=1.04):
    w, h = im.size
    s = int(max(w, h) * margines)
    c = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    c.paste(im, ((s - w) // 2, (s - h) // 2), im)
    return c.resize((bok, bok), Image.LANCZOS)


def main():
    src = Image.open(RAW).convert("RGBA")
    bez = remove_bg_flood(src, tolerance=28)
    a = np.array(bez)[:, :, 3] > 24
    a = ndimage.binary_closing(a, iterations=3)
    lab, n = ndimage.label(a)
    obiekty = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl is None:
            continue
        pole = int((lab[sl] == i).sum())
        if pole < 4000:
            continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        obiekty.append({"i": i, "pole": pole, "bbox": (x0, y0, x1, y1), "cx": (x0 + x1) / 2, "cy": (y0 + y1) / 2})
    W, H = src.size
    # przyciski mnożników to równe koła; zielony styka się z tarczą, złoty z podestem — takie plamy (z przyciskiem
    # w lewym górnym rogu) dzielimy kołem przycisku wziętym z wymiarów osobnego przycisku (niebieskiego)
    def okragly(o):
        x0, y0, x1, y1 = o["bbox"]
        return abs((x1 - x0) - (y1 - y0)) < 0.05 * (x1 - x0)
    guziki = [o for o in obiekty if o["pole"] < 200000 and okragly(o) and 0.3 < o["cy"] / H < 0.7]
    if guziki:
        gx0, gy0, gx1, gy1 = guziki[0]["bbox"]
        gw, gh = gx1 - gx0, gy1 - gy0
        nowe = []
        for o in obiekty:
            x0, y0, x1, y1 = o["bbox"]
            if o["pole"] > 400000 and abs(y0 - gy0) < 20:
                cx, cy, r = x0 + gw / 2, y0 + gh / 2, max(gw, gh) / 2 + 6
                yy, xx = np.mgrid[0:H, 0:W]
                kolo = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
                cala = lab == o["i"]
                for k, czesc in enumerate((cala & kolo, cala & ~kolo)):
                    lab[czesc] = 1000 + o["i"] * 2 + k
                    ys, xs = np.nonzero(czesc)
                    nowe.append({"i": 1000 + o["i"] * 2 + k, "pole": int(czesc.sum()),
                                 "bbox": (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1),
                                 "cx": float(xs.mean()), "cy": float(ys.mean())})
            else:
                nowe.append(o)
        obiekty = nowe
    obiekty.sort(key=lambda o: -o["pole"])
    obiekty = obiekty[:10]
    print("plam:", len(obiekty))

    def nazwa(o):
        x, y = o["cx"] / W, o["cy"] / H
        x0, y0, x1, y1 = o["bbox"]
        if (y1 - y0) / H > 0.45 and (x1 - x0) / W < 0.15:  # wysoka, wąska plama — wskazówka z drewnianą podstawą
            return "KuzniaWskazowka"
        if y < 0.3:
            return "KuzniaStrzalkaL" if x < 0.4 else "KuzniaStrzalkaP"
        if y < 0.6 and (x1 - x0) / W < 0.2 and (y1 - y0) / H < 0.32:
            kolej = ["KuzniaGuzikX2", "KuzniaGuzikX4", "KuzniaGuzikX8", "KuzniaGuzikX16"]
            return kolej[min(3, int(x / 0.2))]
        if x < 0.33:
            return "KuzniaTarczaKola"
        if x < 0.66:
            return "KuzniaGniazdoOchrony"
        return "KuzniaPodest"

    layout = {}
    zapisane = []
    for o in obiekty:
        n_ = nazwa(o)
        x0, y0, x1, y1 = o["bbox"]
        maska = (lab[y0:y1, x0:x1] == o["i"])
        kawal = np.array(bez.crop((x0, y0, x1, y1)))
        kawal[:, :, 3] = np.where(maska, kawal[:, :, 3], 0)
        im = trim(Image.fromarray(kawal))
        if n_ == "KuzniaTarczaKola":
            # prawy dolny brzeg tarczy jest cały: kwadrat o boku średnicy kotwiczymy w prawym dolnym rogu, a brakujący
            # łuk obręczy (zabrany przy oddzielaniu przycisku) uzupełniamy z kopii obróconej o 180°
            w_, h_ = im.size
            bok_ = max(w_, h_)
            pl = Image.new("RGBA", (bok_, bok_), (0, 0, 0, 0))
            pl.paste(im, (bok_ - w_, bok_ - h_), im)
            a_ = np.array(pl)
            obr = np.array(pl.rotate(180))
            yy, xx = np.mgrid[0:bok_, 0:bok_]
            c = (bok_ - 1) / 2
            dziura = ((xx - c) ** 2 + (yy - c) ** 2 <= (c * 0.995) ** 2) & (a_[:, :, 3] < 200)
            a_[dziura] = obr[dziura]
            im = kwadrat(Image.fromarray(a_), margines=1.02)
        elif n_.startswith("KuzniaGuzik"):
            im = kwadrat(im)
        elif n_ in ("KuzniaStrzalkaL", "KuzniaStrzalkaP"):
            im.thumbnail((1024, 1024), Image.LANCZOS)  # szerokie strzałki: bez kwadratu (ScaleType Fit w grze)
        else:
            im = kwadrat(im)
        im.save(OUT / f"{n_}.png")
        layout[n_] = {"rozmiar": list(im.size)}
        zapisane.append(n_)
        print(n_, im.size)

    import colorsys
    nieb = np.array(Image.open(OUT / "KuzniaGuzikX4.png").convert("RGBA")).astype(float) / 255
    for nazwa_, odcien in (("KuzniaGuzikX2", 0.33), ("KuzniaGuzikX16", 0.12)):
        out = nieb.copy()
        for y in range(out.shape[0]):
            for x in range(out.shape[1]):
                r, g, b_, al = out[y, x]
                if al < 0.05:
                    continue
                h, s_, v = colorsys.rgb_to_hsv(r, g, b_)
                if s_ > 0.35 and 0.5 < h < 0.72:  # niebieskie szkło
                    out[y, x, :3] = colorsys.hsv_to_rgb(odcien, min(1, s_ * (1.05 if odcien < 0.2 else 1)), v)
        Image.fromarray((out * 255).astype("uint8")).save(OUT / f"{nazwa_}.png")
        print(nazwa_, "z niebieskiego")

    # tor tarczy: ciemny pierścień między obręczą a środkowym kołem — pomiar na przekroju poziomym przez środek
    t = np.array(Image.open(OUT / "KuzniaTarczaKola.png").convert("RGBA")).astype(int)
    s = t.shape[0]
    rzad = t[s // 2]
    jasnosc = rzad[:, :3].sum(axis=1)
    layout["KuzniaTarczaKola"]["tor"] = {"wew": 0.262, "zew": 0.392}  # ułamki boku (sprawdzone na podglądzie)
    layout["KuzniaTarczaKola"]["przekroj"] = [int(v) for v in jasnosc[::16]]

    # biały pierścień do wycinka szans: tor w ułamkach boku (wew–zew), gra tnie go na połówki i obraca
    bok = 512
    p = Image.new("RGBA", (bok, bok), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    tor = layout["KuzniaTarczaKola"]["tor"]
    d.ellipse([bok * (0.5 - tor["zew"]), bok * (0.5 - tor["zew"]), bok * (0.5 + tor["zew"]), bok * (0.5 + tor["zew"])], fill=(255, 255, 255, 255))
    d.ellipse([bok * (0.5 - tor["wew"]), bok * (0.5 - tor["wew"]), bok * (0.5 + tor["wew"]), bok * (0.5 + tor["wew"])], fill=(0, 0, 0, 0))
    p.save(OUT / "KuzniaPierscien.png")
    zapisane.append("KuzniaPierscien")

    (OUT / "layout_ulepszacz.json").write_text(json.dumps(layout, ensure_ascii=False, indent=1), encoding="utf-8")
    # arkusz kontrolny
    kaf = 220
    cs = Image.new("RGBA", (kaf * 6, kaf * 2), (40, 34, 30, 255))
    for k, n_ in enumerate(zapisane):
        im = Image.open(OUT / f"{n_}.png").convert("RGBA")
        im.thumbnail((kaf - 10, kaf - 10))
        cs.paste(im, ((k % 6) * kaf + 5, (k // 6) * kaf + 5), im)
    cs.save(ROOT / "assets/raw/Kuznia/ulepszacz_contact.png")
    print("zapisano:", ", ".join(zapisane))


if __name__ == "__main__":
    main()
