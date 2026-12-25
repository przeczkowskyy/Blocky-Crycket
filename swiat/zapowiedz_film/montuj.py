#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż gotowej zapowiedzi „In this town” (1080 × 1920) z nagranych ujęć `ujecia/zapN/uNN.mp4`.

    wersja 1 (20 s):   python -B swiat/zapowiedz_film/montuj.py
    wersja 2 (33,5 s): python -B swiat/zapowiedz_film/montuj.py --scenariusz scenariusze/zap2_final.json
                           --wyjscie gotowe/zapowiedz1_v2.mp4 --start-planszy 29.5 --logo-po 0.1 --logo-y 170
                           --cien-srodek 430 --cien-zasieg 560
    na premierę:       to samo ze scenariuszem scenariusze/zap4_premiera.json (plansza „OUT NOW”)

1. `tools/marketing/montaz.py` skleja 14 ujęć, kładzie napisy czcionką gry i ścieżkę dźwiękową A (lektor, muzyka, efekty).
2. Plansza końcowa (ujęcie 14, `--start-planszy`): łagodne przyciemnienie kadru pod napisami i logo CATCRAFTIA
   (`assets/processed/LogoCatcraftia.png`), które wjeżdża z góry `--logo-po` sekundy później. W wersji 2 logo i napisy
   stoją u góry kadru (nad bramą), a dół zostaje wolny dla sceny w bramie. Napisy, które zaczynają się na planszy,
   kładziemy na końcu, nad cieniem — inaczej cień je przygasza (tak było do wersji 3b).
Ścieżki względne liczą się od katalogu marketingu (`%LOCALAPPDATA%\\BlockyCrycket\\marketing`).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MARK = os.environ.get("BC_MARKETING") or os.path.join(os.environ.get("LOCALAPPDATA", ""), "BlockyCrycket", "marketing")
sys.path.insert(0, os.path.join(REPO, "tools", "marketing"))
import montaz as mt  # noqa: E402

LOGO = os.path.join(REPO, "assets", "processed", "LogoCatcraftia.png")
CNW = 0x08000000 if os.name == "nt" else 0
START_PLANSZY = 16.5
START_LOGO = 16.75


def sc(p):
    return p if os.path.isabs(p) else os.path.join(MARK, p)


def cien(plik, srodek=1050, zasieg=760.0):
    """Pionowy gradient: do 45 % czerni za logo i napisami (najciemniej w `srodek`, zanika w odległości `zasieg`)."""
    from PIL import Image
    w, h = 1080, 1920
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y in range(h):
        # środek ciemnienia między logo (ok. 700) a napisami (ok. 1400)
        d = abs(y - srodek) / float(zasieg)
        a = int(115 * max(0.0, 1.0 - d * d))
        for x in range(w):
            px[x, y] = (8, 6, 20, a)
    im.save(plik)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenariusz", default="scenariusze/zap1_final.json")
    ap.add_argument("--wyjscie", default="gotowe/zapowiedz1_in_this_town.mp4")
    ap.add_argument("--start-planszy", type=float, default=START_PLANSZY)
    ap.add_argument("--logo-po", type=float, default=START_LOGO - START_PLANSZY, help="logo wjeżdża tyle sekund po starcie planszy")
    ap.add_argument("--logo-y", type=int, default=600, help="górna krawędź logo (piksele)")
    ap.add_argument("--cien-srodek", type=int, default=1050)
    ap.add_argument("--cien-zasieg", type=float, default=760.0)
    a = ap.parse_args()
    wyj = sc(a.wyjscie)
    os.makedirs(os.path.dirname(wyj), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        robocze, film = os.path.join(tmp, "robocze.mp4"), os.path.join(tmp, "film.json")
        with open(sc(a.scenariusz), encoding="utf-8") as p:
            scen = json.load(p)
        na_planszy = [n for n in scen.get("napisy") or [] if float(n.get("od") or 0) >= a.start_planszy]
        scen["napisy"] = [n for n in scen.get("napisy") or [] if n not in na_planszy]
        with open(film, "w", encoding="utf-8") as p:
            json.dump(scen, p, ensure_ascii=False)
        r = subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "montaz.py"),
                            film, "--wyjscie", robocze, "--miniatura", os.path.join(tmp, "m.jpg")],
                           capture_output=True, text=True, encoding="utf-8", creationflags=CNW)
        if r.returncode != 0:
            raise SystemExit("montaz.py: " + (r.stderr or r.stdout)[-600:])
        grad = os.path.join(tmp, "cien.png")
        cien(grad, a.cien_srodek, a.cien_zasieg)
        start_p, start_l = a.start_planszy, a.start_planszy + a.logo_po
        ass = mt._napisy_ass(na_planszy, 1240, "Luckiest Guy", tmp, 1e6)
        shutil.copyfile(mt.CZCIONKA_GRY, os.path.join(tmp, "napis.ttf"))
        f = ("[1:v]format=rgba,fade=t=in:st=%.2f:d=0.35:alpha=1[c];"
             "[2:v]scale=930:-1,format=rgba,fade=t=in:st=%.2f:d=0.25:alpha=1[l];"
             "[0:v][c]overlay=0:0:enable='gte(t,%.2f)'[v1];"
             "[v1][l]overlay=x=(W-w)/2:y='%d-70*max(0,1-(t-%.2f)/0.3)':enable='gte(t,%.2f)'%s[v]"
             % (start_p, start_l, start_p, a.logo_y, start_l, start_l, ",subtitles=filename=%s:fontsdir=." % ass if ass else ""))
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", robocze,
                            "-loop", "1", "-t", "90", "-i", grad, "-loop", "1", "-t", "90", "-i", LOGO,
                            "-filter_complex", f, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "slow",
                            "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "copy", "-shortest",
                            "-movflags", "+faststart", wyj], cwd=tmp, capture_output=True, text=True, creationflags=CNW)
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
