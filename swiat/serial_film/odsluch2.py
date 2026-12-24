#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd do odsłuchu odcinka 2: gotowa ścieżka i opis każdego ujęcia na planszy. Bez Blendera i bez karty graficznej.

    python -B swiat/serial_film/odsluch2.py <plik.mp4>
Tła to mocno rozmyte kadry odcinka 1 (tylko nastrój). Napisy i licznik puknięć biorą czasy z czasy2.py.
"""
import os
import subprocess
import sys
import tempfile
import textwrap

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from czasy2 import CZAS, LEKTOR, NAPISY, T, UJECIA  # noqa: E402

M = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing")
GRA = os.path.join(TU, "..", "..", "assets", "fonts", "LuckiestGuy-Regular.ttf")
W, H = 720, 1280
OPIS = {  # numer: (kadr odcinka 1 na tło, opis obrazu)
    1: (31.3, "Świt po burzy. Młotek wbija gwóźdź tuż przed kamerą. Babcia klęczy pod bramą."),
    2: (28.5, "Dziura zabita deską. Crycket stoi za babcią."),
    3: (57, "Babcia odwraca się z gwoździami w zębach i słodko się uśmiecha."),
    4: (14.5, "Crycket kiwa głową. Za plecami trzyma talerz."),
    5: (33.2, "Łapa przechyla talerz do światła. Wydrapane pazurem: DON'T LOOK FOR ME"),
    6: (13, "Noc, namiot z kołdry, świeca. Crycket wiąże kamień do kija. ROCK ON A STICK · LV. 1"),
    7: (17.5, "Skrada się obok śpiącej babci. Podłoga skrzypi, druty milkną. Zastyga. Druty ruszają dalej."),
    8: (25.5, "Plac we mgle i księżyc. Mały kot pod wielką bramą."),
    9: (34.2, "Łapa puka w deskę."),
    10: (51.5, "Ucho przy desce. Coś odpukuje trzy razy. Szeroki uśmiech."),
    11: (39.2, "Cięcie równo z czwartym puknięciem. Uśmiech znika."),
    12: (38, "Powolny najazd na szparę w desce. Zza niej jego własny głos."),
    13: (41, "Trzy gwoździe wyskakują jeden po drugim. Deska pada. W czerni otwierają się oczy."),
    14: (43, "Crycket unosi broń. Przez dziurę przeciska się mały slime. FOREST SLIME · LV. 1"),
    15: (49.8, "Patrzą na siebie. Slime powtarza za lektorem."),
    16: (53.5, "Slime nieruchomieje i gwiżdże kołysankę taty. W środku zapala się turkus."),
    17: (48.5, "Slime otwiera pyszczek i mówi głosem taty."),
    18: (45.8, "Broń wypada z łap. Odpowiada ktoś z głębi. Podmuch gasi latarnię."),
}
INNE = [(T["glos_zza"], 1.6, "“Daddy?”"), (50.35, 0.8, "“Knock.”"), (54.72, 1.15, "“…everything they hear.”"), (64.95, 1.9, "“…A son?”")]


def font(n, r):
    return ImageFont.truetype(n, r)


def srodek(d, y, tekst, f, kolor, szer, odstep=1.18, obrys=0):
    for w in textwrap.wrap(tekst, szer):
        b = d.textbbox((0, 0), w, font=f)
        d.text(((W - b[2]) / 2, y), w, font=f, fill=kolor, stroke_width=obrys, stroke_fill=(0, 0, 0))
        y += int(f.size * odstep)
    return y


def main():
    wyj = sys.argv[1]
    tmp = tempfile.mkdtemp(prefix="odsluch2_")
    film = os.path.join(M, "ujecia", "s1e1", "odcinek1_master.mp4")
    seg = r"C:\Windows\Fonts\seguisb.ttf"
    f_op, f_ma, f_na, f_pu = font(seg, 40), font(seg, 25), font(GRA, 50), font(GRA, 120)
    dl = {k: min(4.0, 0.45 + len(v) * 0.062) for k, v in NAPISY.items()}
    nap = [(LEKTOR[k], LEKTOR[k] + dl[k], v) for k, v in NAPISY.items()] + [(a, a + b, c) for a, b, c in INNE]
    puk = [(t, t + 0.45, "KNOCK %d" % (i + 1), (255, 255, 255)) for i, t in enumerate(T["puk"])]
    puk += [(t, t + 0.5, "KNOCK %d" % (i + 1), (255, 196, 90)) for i, t in enumerate(T["odpuk"])] + [(T["odpuk4"], T["odpuk4"] + 1.0, "KNOCK 4", (255, 50, 50))]
    chwile = sorted({0.0, CZAS, 67.7} | {u[1] for u in UJECIA} | {x for n in nap + puk for x in n[:2]})
    tla = {}
    for n, (t, _) in OPIS.items():
        p = os.path.join(tmp, "t%d.jpg" % n)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "1", "-ss", str(t), "-i", film, "-frames:v", "1", "-vf", "scale=180:-2", p], check=True)
        tla[n] = ImageEnhance.Brightness(Image.open(p).convert("RGB").resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(34))).enhance(0.55)
    lista = []
    for i, (a, b) in enumerate(zip(chwile, chwile[1:])):
        s = (a + b) / 2
        if s > 67.7:
            im = Image.new("RGB", (W, H))
            d = ImageDraw.Draw(im)
            srodek(d, 560, "WHO HEARD THAT?", f_na, (255, 255, 255), 20)
            srodek(d, 650, "EP. 3 SOON", f_ma, (255, 210, 80), 30)
        else:
            u = [q for q in UJECIA if q[1] <= s < q[2]][0]
            im = tla[u[0]].copy()
            d = ImageDraw.Draw(im)
            srodek(d, 70, "ODSŁUCH DŹWIĘKU · obraz powstanie później", f_ma, (190, 200, 215), 60)
            srodek(d, 150, "UJĘCIE %d z 18" % u[0], f_ma, (255, 210, 80), 40)
            srodek(d, 200, OPIS[u[0]][1], f_op, (255, 255, 255), 31)
            for x, y, t, k in puk:
                if x <= s < y:
                    srodek(d, 600, t, f_pu, k, 12, obrys=6)
            for x, y, t in nap:
                if x <= s < y:
                    srodek(d, 860, t.upper().replace("“", '"').replace("”", '"').replace("…", "..."), f_na, (255, 255, 255), 22, obrys=5)
        d.rectangle([0, H - 10, int(W * a / CZAS), H], fill=(255, 210, 80))
        p = os.path.join(tmp, "k%03d.png" % i)
        im.save(p)
        lista.append("file '%s'\nduration %.3f\n" % (p.replace("\\", "/"), b - a))
    lista.append("file '%s'\n" % p.replace("\\", "/"))
    with open(os.path.join(tmp, "l.txt"), "w", encoding="utf-8") as f:
        f.writelines(lista)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-i",
                    os.path.join(M, "muzyka", "s1e2", "sciezka.wav"), "-r", "25", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-threads", "2",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "224k", "-t", str(CZAS), "-movflags", "+faststart", wyj], check=True)


if __name__ == "__main__":
    main()
