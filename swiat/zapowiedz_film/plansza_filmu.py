"""Plansza kontrolna z gotowego pliku filmu: klatki w podanych sekundach, podpisane czasem.

    python swiat/zapowiedz_film/plansza_filmu.py <film.mp4> <prefiks wyjścia> <kolumny> "t1,t2,…" ["t…" druga plansza]
"""
import sys, subprocess, io
from PIL import Image, ImageDraw
film, pref, kol = sys.argv[1], sys.argv[2], int(sys.argv[3])
for nr, lista in enumerate(sys.argv[4:]):
    kafle = []
    for t in lista.split(","):
        d = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", t, "-i", film, "-frames:v", "1", "-vf", "scale=320:-1", "-f", "image2pipe", "-vcodec", "mjpeg", "-q:v", "3", "-"], capture_output=True).stdout
        im = Image.open(io.BytesIO(d)).convert("RGB")
        dr = ImageDraw.Draw(im)
        dr.rectangle((0, 0, 58, 18), fill=(0, 0, 0))
        dr.text((4, 3), t, fill=(255, 255, 0))
        kafle.append(im)
    w, h = kafle[0].size
    wier = (len(kafle) + kol - 1) // kol
    out = Image.new("RGB", (w * kol, h * wier))
    for i, k in enumerate(kafle):
        out.paste(k, ((i % kol) * w, (i // kol) * h))
    p = "%s_%s.jpg" % (pref, "AB"[nr] if nr < 2 else str(nr))
    out.save(p, quality=84)
    print(p, out.size)
