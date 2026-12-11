# -*- coding: utf-8 -*-
"""Biżuteria (D-271): tnie trzy arkusze ikon z Higgsfield (siatka 4 x 3, ostatnia komórka pusta) na 33 pliki
i obrabia je tools/process_image.py (wycięcie białego tła, trim, kwadrat, podglądy).

    python tools/bizuteria_ikony.py            # assets/raw/Bizuteria/{naszyjniki,pierscienie,talizmany}_v1.png
    python tools/bizuteria_ikony.py --podglad  # tylko plansza podglądu assets/processed/Bizuteria/_podglad.jpg

Kolejność komórek = kolejność w notatce „Biżuteria — szkatułki, lista i łączenie duplikatów” (4 Common, 3 Rare,
2 Epic, 1 Legendary, 1 Unique). Nazwy plików: Biz<Typ><nr> (N = naszyjnik, P = pierścień, T = talizman).
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW = os.path.join(REPO, "assets", "raw", "Bizuteria")
OUT = os.path.join(REPO, "assets", "processed", "Bizuteria")
ARKUSZE = (("naszyjniki_v1.png", "N"), ("pierscienie_v1.png", "P"), ("talizmany_v1.png", "T"))
KOL, WIER, ILE = 4, 3, 11


def tnij():
    os.makedirs(OUT, exist_ok=True)
    tmp = tempfile.mkdtemp()
    for plik, typ in ARKUSZE:
        im = Image.open(os.path.join(RAW, plik)).convert("RGB")
        W, H = im.size
        cw, ch = W / KOL, H / WIER
        for i in range(ILE):
            r, c = divmod(i, KOL)
            box = (int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch))
            sciezka = os.path.join(tmp, "%s%02d.png" % (typ, i + 1))
            im.crop(box).save(sciezka)
            cel = os.path.join(OUT, "Biz%s%02d.png" % (typ, i + 1))
            subprocess.run([sys.executable, os.path.join(REPO, "tools", "process_image.py"), sciezka, cel,
                            "--category", "item", "--bg", "flood", "--tolerance", "60"], check=True,
                           stdout=subprocess.DEVNULL)
            dziury(cel)
            print("ok", os.path.relpath(cel, REPO))


def dziury(sciezka, prog=236, min_frac=0.0015):
    """Zamknięte białe plamy (wnętrze pętli sznurka, oczko pierścienia) — flood od krawędzi ich nie sięga.
    Plama prawie białych pikseli większa niż min_frac obrazu = tło (odblaski są mniejsze) → przezroczysta.
    Te same pliki @128 / @64 przelicza się z dużego."""
    im = Image.open(sciezka).convert("RGBA")
    W, H = im.size
    px = im.load()
    bial = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            r, g, b, a = px[x, y]
            bial[y][x] = a > 0 and r >= prog and g >= prog and b >= prog
    widz = [[False] * W for _ in range(H)]
    minimum = int(W * H * min_frac)
    for y0 in range(H):
        for x0 in range(W):
            if not bial[y0][x0] or widz[y0][x0]:
                continue
            stos, plama = [(x0, y0)], []
            widz[y0][x0] = True
            while stos:
                x, y = stos.pop()
                plama.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < W and 0 <= ny < H and bial[ny][nx] and not widz[ny][nx]:
                        widz[ny][nx] = True
                        stos.append((nx, ny))
            if len(plama) >= minimum:
                for x, y in plama:
                    px[x, y] = (255, 255, 255, 0)
    im.save(sciezka)
    baza, ext = os.path.splitext(sciezka)
    for n in (128, 64):
        if os.path.exists("%s@%d%s" % (baza, n, ext)):
            im.resize((n, n), Image.LANCZOS).save("%s@%d%s" % (baza, n, ext))


def podglad():
    pliki = ["Biz%s%02d.png" % (t, i) for _, t in ARKUSZE for i in range(1, ILE + 1)]
    s = 150
    o = Image.new("RGB", (ILE * s, 3 * s), (60, 70, 110))
    d = ImageDraw.Draw(o)
    for k, f in enumerate(pliki):
        r, c = divmod(k, ILE)
        d.rectangle((c * s + 4, r * s + 4, c * s + s - 4, r * s + s - 4), fill=(225, 238, 250))
        im = Image.open(os.path.join(OUT, f)).convert("RGBA")
        im.thumbnail((s - 16, s - 16))
        o.paste(im, (c * s + (s - im.width) // 2, r * s + (s - im.height) // 2), im)
    o.save(os.path.join(OUT, "_podglad.jpg"), quality=88)
    print("podgląd:", os.path.relpath(os.path.join(OUT, "_podglad.jpg"), REPO))


if __name__ == "__main__":
    if "--dziury" in sys.argv:
        for f in sorted(os.listdir(OUT)):
            if f.startswith("Biz") and "@" not in f:
                dziury(os.path.join(OUT, f))
    elif "--podglad" not in sys.argv:
        tnij()
    podglad()
