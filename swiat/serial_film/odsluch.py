#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd do odsłuchu odcinka: gotowa ścieżka i opis każdego ujęcia na planszy. Bez Blendera i bez karty graficznej.

    python -B swiat/serial_film/odsluch3.py <plik.mp4>      # każdy odcinek ma swój plik z danymi i woła zloz()
Tła to mocno rozmyte kadry odcinka 1 (tylko nastrój). Czasy ujęć, napisów i zdarzeń pochodzą z czasyN.py.
"""
import os
import subprocess
import tempfile
import textwrap

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

TU = os.path.dirname(os.path.abspath(__file__))
M = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing")
GRA = os.path.join(TU, "..", "..", "assets", "fonts", "LuckiestGuy-Regular.ttf")
SEG = r"C:\Windows\Fonts\seguisb.ttf"
W, H = 720, 1280


def srodek(d, y, tekst, f, kolor, szer, odstep=1.18, obrys=0):
    linie = textwrap.wrap(tekst, szer)
    naj = max((d.textbbox((0, 0), w, font=f)[2] for w in linie), default=0)
    if naj > W - 50:                                                             # za szeroki napis: ta sama czcionka, mniejszy rozmiar
        f = ImageFont.truetype(f.path, int(f.size * (W - 50) / naj))
    for w in linie:
        b = d.textbbox((0, 0), w, font=f)
        d.text(((W - b[2]) / 2, y), w, font=f, fill=kolor, stroke_width=obrys, stroke_fill=(0, 0, 0))
        y += int(f.size * odstep)
    return y


def napisy(lektor, teksty, inne=()):
    """Napisy lektora i postaci z czasem trwania liczonym z długości tekstu; `inne` to gotowe (start, długość, tekst)."""
    return [(lektor[k], lektor[k] + min(4.0, 0.45 + len(v) * 0.062), v) for k, v in teksty.items()] + [(a, a + b, c) for a, b, c in inne]


def zloz(odc, wyj, czasy, opis, nap, duze, koniec, pytanie, nastepny, film=None):
    """opis: {ujęcie: (sekunda odcinka 1 na tło, opis obrazu)}; duze: [(od, do, tekst, kolor)]; koniec: sekunda czerni.
    odc: numer odcinka albo nazwa kodowa krótkiego filmu („t1”); film: plik na rozmyte tła, domyślnie odcinek 1."""
    tmp, sciezka = tempfile.mkdtemp(prefix="odsluch%s_" % odc), "s1e%d" % odc if isinstance(odc, int) else odc
    film = os.path.join(M, film or "ujecia/s1e1/odcinek1_master.mp4")
    f_op, f_ma, f_na, f_pu = (ImageFont.truetype(n, r) for n, r in ((SEG, 40), (SEG, 25), (GRA, 50), (GRA, 120)))
    chwile = sorted({0.0, czasy.CZAS, koniec} | {u[1] for u in czasy.UJECIA} | {x for n in nap + duze for x in n[:2]})
    tla = {}
    for n, (t, _) in opis.items():
        p = os.path.join(tmp, "t%d.jpg" % n)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "1", "-ss", str(t), "-i", film, "-frames:v", "1", "-vf", "scale=180:-2", p], check=True)
        tla[n] = ImageEnhance.Brightness(Image.open(p).convert("RGB").resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(34))).enhance(0.55)
    lista = []
    for i, (a, b) in enumerate(zip(chwile, chwile[1:])):
        s = (a + b) / 2
        if s > koniec:
            im = Image.new("RGB", (W, H))
            d = ImageDraw.Draw(im)
            y = srodek(d, 560, pytanie, f_na, (255, 255, 255), 20)
            srodek(d, y + 31, nastepny, f_ma, (255, 210, 80), 30)
        else:
            u = [q for q in czasy.UJECIA if q[1] <= s < q[2]][0]
            im = tla[u[0]].copy()
            d = ImageDraw.Draw(im)
            srodek(d, 70, "ODSŁUCH DŹWIĘKU · obraz powstanie później", f_ma, (190, 200, 215), 60)
            srodek(d, 150, "UJĘCIE %d z %d" % (u[0], len(czasy.UJECIA)), f_ma, (255, 210, 80), 40)
            srodek(d, 200, opis[u[0]][1], f_op, (255, 255, 255), 31)
            for x, y, t, k in duze:
                if x <= s < y:
                    srodek(d, 600 - 141 * max(0, len(textwrap.wrap(t, 12)) - 2), t, f_pu, k, 12, obrys=6)   # trzy wiersze zaczynają się wyżej, żeby nie wejść w napisy
            for x, y, t in nap:
                if x <= s < y:
                    srodek(d, 860, t.upper().replace("“", '"').replace("”", '"').replace("…", "..."), f_na, (255, 255, 255), 22, obrys=5)
        d.rectangle([0, H - 10, int(W * a / czasy.CZAS), H], fill=(255, 210, 80))
        p = os.path.join(tmp, "k%03d.png" % i)
        im.save(p)
        lista.append("file '%s'\nduration %.3f\n" % (p.replace("\\", "/"), b - a))
    lista.append("file '%s'\n" % p.replace("\\", "/"))
    with open(os.path.join(tmp, "l.txt"), "w", encoding="utf-8") as f:
        f.writelines(lista)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "l.txt"), "-i",
                    os.path.join(M, "muzyka", sciezka, "sciezka.wav"), "-r", "25", "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-threads", "2",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "224k", "-t", str(czasy.CZAS), "-movflags", "+faststart", wyj], check=True)
    return tmp
