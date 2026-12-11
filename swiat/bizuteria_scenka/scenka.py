# -*- coding: utf-8 -*-
"""Porównanie dwóch wersji scenki otwierania (D-271): szkatułka i woreczek, obok siebie.

    python swiat/bizuteria_scenka/scenka.py                 # pełny film: wynik/porownanie.mp4 + .gif
    python swiat/bizuteria_scenka/scenka.py --tylko 1,40,80  # próbne klatki do sprawdzenia
    python swiat/bizuteria_scenka/scenka.py --kolor FFC23D   # kolor rzadkości kuli (domyślnie złoty = Legendary)

Klatki renderuje Blender (scenka_blender.py), poświatę (bloom) i podpisy dokłada tutaj PIL, film skleja ffmpeg.
"""
import argparse
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

TU = os.path.dirname(os.path.abspath(__file__))
KORZEN = os.path.abspath(os.path.join(TU, "..", ".."))
sys.path.insert(0, KORZEN)
from swiat.biblioteka.podglad import blender_exe, zajmij_blender, zwolnij_blender  # noqa: E402

WYNIK = os.path.join(TU, "wynik")
WERSJE = (("szkatulka", "A: SZKATULKA"), ("worek", "B: WOREK"))


def ffmpeg():
    w = shutil.which("ffmpeg")
    if w:
        return w
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        sys.exit("Brak ffmpeg")


def renderuj(wersja, kolor, tylko):
    kat = os.path.join(WYNIK, "klatki_" + wersja)
    if os.path.isdir(kat):
        shutil.rmtree(kat)
    os.makedirs(kat)
    pol = [blender_exe(), "-b", "--factory-startup", "--python", os.path.join(TU, "scenka_blender.py"), "--",
           "--wersja", wersja, "--wyj", kat, "--kolor", kolor]
    if tylko:
        pol += ["--tylko", tylko]
    r = subprocess.run(pol, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or "GOTOWE" not in r.stdout:
        print(r.stdout[-3000:], r.stderr[-3000:])
        sys.exit("Blender padł przy wersji " + wersja)
    return kat


def poswiata(im):
    """Prosty bloom: jasne piksele rozmyte i dodane z powrotem."""
    jasne = im.convert("L").point(lambda v: 255 if v > 238 else int((v - 200) * 4) if v > 200 else 0)
    maska = Image.composite(im, Image.new("RGB", im.size), jasne)
    b1 = maska.filter(ImageFilter.GaussianBlur(10))
    b2 = maska.filter(ImageFilter.GaussianBlur(28))
    return ImageChops.add(ImageChops.add(im, b1), b2.point(lambda v: int(v * 0.6)))


def czcionka(px):
    for f in ("C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/segoeuib.ttf"):
        if os.path.isfile(f):
            return ImageFont.truetype(f, px)
    return ImageFont.load_default()


def sklej(katalogi, wyj):
    os.makedirs(wyj, exist_ok=True)
    listy = [sorted(f for f in os.listdir(k) if f.endswith(".png")) for k, _ in katalogi]
    n = min(len(l) for l in listy)
    f = czcionka(30)
    for i in range(n):
        plotno = Image.new("RGB", (1920 + 12, 540), (27, 20, 48))
        for j, ((k, podpis), lista) in enumerate(zip(katalogi, listy)):
            im = poswiata(Image.open(os.path.join(k, lista[i])).convert("RGB"))
            d = ImageDraw.Draw(im)
            d.text((24, 18), podpis, font=f, fill="white", stroke_width=4, stroke_fill=(27, 20, 48))
            plotno.paste(im, (j * (960 + 12), 0))
        plotno.save(os.path.join(wyj, "p_%04d.png" % i))
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kolor", default="FFC23D")
    ap.add_argument("--tylko", default="")
    a = ap.parse_args()
    blok = zajmij_blender()
    try:
        katalogi = [(renderuj(w, a.kolor, a.tylko), p) for w, p in WERSJE]
    finally:
        zwolnij_blender(blok)
    pk = os.path.join(WYNIK, "porownanie_klatki")
    if os.path.isdir(pk):
        shutil.rmtree(pk)
    n = sklej(katalogi, pk)
    if a.tylko:
        print("Próbne klatki:", pk, n)
        return
    ff = ffmpeg()
    mp4, gif = os.path.join(WYNIK, "porownanie.mp4"), os.path.join(WYNIK, "porownanie.gif")
    wzor = os.path.join(pk, "p_%04d.png")
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "30", "-i", wzor, "-vf",
                    "tpad=stop_mode=clone:stop_duration=1,scale=1920:-2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "20", mp4], check=True)
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "30", "-i", wzor, "-vf",
                    "fps=15,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160[p];[b][p]paletteuse",
                    gif], check=True)
    print("Gotowe:", mp4, gif, n, "klatek")


if __name__ == "__main__":
    main()
