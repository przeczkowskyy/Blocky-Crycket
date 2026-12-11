# -*- coding: utf-8 -*-
"""Film otwarcia sakwy (D-271, wersja wybrana przez Pawła) — render w Blenderze + poświata, błysk, winieta, ffmpeg.

    python swiat/bizuteria_scenka/sakwa.py --kraina Las [--kolor FFC23D] [--tylko 1,50,90] [--fbx]
    python swiat/bizuteria_scenka/sakwa.py --kraina Las --gra   # model i ruch do gry (bez renderu)
Do gry: swiat/postacie/wynik/sakwa_gra/sakwa_<kraina>.glb (folder zatwierdzony w Studio do wgrywania) i
sakwa_ruch_<kraina>.json; dalej swiat/bizuteria_scenka/sakwa_roblox.py.
Wynik: wynik/sakwa_<kraina>.mp4 i .gif, wynik/sakwa_anim.json (klucze ruchu dla gry), wynik/sakwa_paleta_<kraina>.png.
"""
import argparse
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(TU, "..", "..")))
sys.path.insert(0, TU)
from swiat.biblioteka.podglad import blender_exe, zajmij_blender, zwolnij_blender  # noqa: E402
from scenka import ffmpeg  # noqa: E402

WYNIK = os.path.join(TU, "wynik")
GRA = os.path.abspath(os.path.join(TU, "..", "postacie", "wynik", "sakwa_gra"))
BLYSK = {80: 0.75, 81: 0.5, 82: 0.28, 83: 0.12, 84: 0.04}


def winieta(w, h):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.ellipse((-w * 0.15, -h * 0.25, w * 1.15, h * 1.25), fill=255)
    return m.filter(ImageFilter.GaussianBlur(min(w, h) * 0.18))


def obrob(im, klatka, win):
    jasne = im.convert("L").point(lambda v: 255 if v > 236 else int((v - 205) * 5) if v > 205 else 0)
    maska = Image.composite(im, Image.new("RGB", im.size), jasne)
    im = ImageChops.add(im, maska.filter(ImageFilter.GaussianBlur(9)))
    im = ImageChops.add(im, maska.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * 0.7)))
    ciemne = Image.blend(im, Image.new("RGB", im.size, (20, 12, 40)), 0.45)
    im = Image.composite(im, ciemne, win)
    if klatka in BLYSK:
        im = Image.blend(im, Image.new("RGB", im.size, (255, 250, 235)), BLYSK[klatka])
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kraina", default="Las")
    ap.add_argument("--kolor", default="FFC23D")
    ap.add_argument("--tylko", default="")
    ap.add_argument("--fbx", action="store_true")
    ap.add_argument("--gra", action="store_true")
    ap.add_argument("--szer", default="1280")
    ap.add_argument("--wys", default="720")
    a = ap.parse_args()
    kat = os.path.join(WYNIK, "klatki_sakwa_" + a.kraina)
    shutil.rmtree(kat, ignore_errors=True)
    os.makedirs(kat)
    pol = [blender_exe(), "-b", "--factory-startup", "--python", os.path.join(TU, "sakwa_blender.py"), "--",
           "--kraina", a.kraina, "--kolor", a.kolor, "--wyj", kat, "--szer", a.szer, "--wys", a.wys]
    if a.tylko:
        pol += ["--tylko", a.tylko]
    if a.fbx:
        pol += ["--fbx", os.path.join(WYNIK, "sakwa_%s.fbx" % a.kraina)]
    if a.gra:
        pol += ["--gra", GRA]
    blok = zajmij_blender()
    try:
        r = subprocess.run(pol, capture_output=True, text=True, encoding="utf-8", errors="replace")
    finally:
        zwolnij_blender(blok)
    if "GOTOWE" not in r.stdout:
        print(r.stdout[-4000:], r.stderr[-3000:])
        sys.exit("Blender padł")
    if a.gra:
        print("Gotowe (gra):", os.path.join(GRA, "sakwa_%s.glb" % a.kraina))
        return
    pliki = sorted(f for f in os.listdir(kat) if f.endswith(".png"))
    win = None
    wyj = os.path.join(WYNIK, "sakwa_klatki_" + a.kraina)
    shutil.rmtree(wyj, ignore_errors=True)
    os.makedirs(wyj)
    for i, f in enumerate(pliki):
        im = Image.open(os.path.join(kat, f)).convert("RGB")
        win = win or winieta(*im.size)
        obrob(im, int(f[2:6]), win).save(os.path.join(wyj, "p_%04d.png" % i))
    if a.tylko:
        print("Próbne:", wyj, len(pliki))
        return
    ff = ffmpeg()
    wzor = os.path.join(wyj, "p_%04d.png")
    mp4 = os.path.join(WYNIK, "sakwa_%s.mp4" % a.kraina)
    gif = os.path.join(WYNIK, "sakwa_%s.gif" % a.kraina)
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "30", "-i", wzor, "-vf",
                    "tpad=stop_mode=clone:stop_duration=1", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                    mp4], check=True)
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "30", "-i", wzor, "-vf",
                    "fps=15,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse",
                    gif], check=True)
    print("Gotowe:", mp4, gif)


if __name__ == "__main__":
    main()
