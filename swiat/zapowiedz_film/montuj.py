#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż gotowej zapowiedzi „In this town” (20 s, 1080 × 1920) z nagranych ujęć `ujecia/zap1/uNN.mp4`.

    python -B swiat/zapowiedz_film/montuj.py [--scenariusz scenariusze/zap1_final.json]
                                             [--wyjscie gotowe/zapowiedz1_in_this_town.mp4]

1. `tools/marketing/montaz.py` skleja 14 ujęć, kładzie napisy czcionką gry i ścieżkę dźwiękową A (lektor, muzyka, efekty).
2. Plansza końcowa (od 16,5 s, ujęcie 14): łagodne przyciemnienie środka kadru pod napisami i logo CATCRAFTIA
   (`assets/processed/LogoCatcraftia.png`), które wjeżdża z góry w 16,75 s.
Ścieżki względne liczą się od katalogu marketingu (`%LOCALAPPDATA%\\BlockyCrycket\\marketing`).
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MARK = os.environ.get("BC_MARKETING") or os.path.join(os.environ.get("LOCALAPPDATA", ""), "BlockyCrycket", "marketing")
LOGO = os.path.join(REPO, "assets", "processed", "LogoCatcraftia.png")
CNW = 0x08000000 if os.name == "nt" else 0
START_PLANSZY = 16.5
START_LOGO = 16.75


def sc(p):
    return p if os.path.isabs(p) else os.path.join(MARK, p)


def cien(plik):
    """Pionowy gradient: przezroczysty u góry i na dole, do 45 % czerni za logo i napisami."""
    from PIL import Image
    w, h = 1080, 1920
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(h):
        # środek ciemnienia między logo (ok. 700) a napisami (ok. 1400)
        d = abs(y - 1050) / 760.0
        a = int(115 * max(0.0, 1.0 - d * d))
        for x in range(w):
            px[x, y] = (8, 6, 20, a)
    im.save(plik)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenariusz", default="scenariusze/zap1_final.json")
    ap.add_argument("--wyjscie", default="gotowe/zapowiedz1_in_this_town.mp4")
    a = ap.parse_args()
    wyj = sc(a.wyjscie)
    os.makedirs(os.path.dirname(wyj), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        robocze = os.path.join(tmp, "robocze.mp4")
        r = subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "montaz.py"),
                            sc(a.scenariusz), "--wyjscie", robocze, "--miniatura", os.path.join(tmp, "m.jpg")],
                           capture_output=True, text=True, encoding="utf-8", creationflags=CNW)
        if r.returncode != 0:
            raise SystemExit("montaz.py: " + (r.stderr or r.stdout)[-600:])
        grad = os.path.join(tmp, "cien.png")
        cien(grad)
        f = ("[1:v]format=rgba,fade=t=in:st=%.2f:d=0.35:alpha=1[c];"
             "[2:v]scale=930:-1,format=rgba,fade=t=in:st=%.2f:d=0.25:alpha=1[l];"
             "[0:v][c]overlay=0:0:enable='gte(t,%.2f)'[v1];"
             "[v1][l]overlay=x=(W-w)/2:y='600-70*max(0,1-(t-%.2f)/0.3)':enable='gte(t,%.2f)'[v]"
             % (START_PLANSZY, START_LOGO, START_PLANSZY, START_LOGO, START_LOGO))
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", robocze,
                            "-loop", "1", "-t", "20", "-i", grad, "-loop", "1", "-t", "20", "-i", LOGO,
                            "-filter_complex", f, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "slow",
                            "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "copy", "-shortest",
                            "-movflags", "+faststart", wyj], capture_output=True, text=True, creationflags=CNW)
        if r.returncode != 0:
            raise SystemExit("ffmpeg: " + r.stderr[-600:])
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate"
                        ":format=duration,size", "-of", "json", wyj], capture_output=True, text=True, creationflags=CNW)
    d = json.loads(p.stdout)
    print(json.dumps({"plik": wyj, "czas": d["format"]["duration"], "rozmiar": d["format"]["size"],
                      "strumienie": d["streams"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
