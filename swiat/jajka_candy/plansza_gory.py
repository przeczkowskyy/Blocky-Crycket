# -*- coding: utf-8 -*-
"""Plansze do oceny jajka Gór (Peak Egg) i jego petów — PROPOZYCJA (Paweł 21.12.2026). Renderuje w Blenderze
(bez okna) i składa w PIL.

    python -B swiat/jajka_candy/plansza_gory.py jajko      → filmy/gory_jajko_plansza.jpg
    python -B swiat/jajka_candy/plansza_gory.py pety       → filmy/gory_pety_plansza.jpg
    python -B swiat/jajka_candy/plansza_gory.py klipy      → filmy/gory_klipy_plansza.jpg + gory_klipy.mp4
                                                             (z gotowych wyników swiat/postacie/przebuduj.py)
"""
import glob
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
FILMY = os.path.join(TU, "filmy")
TLO, TUSZ, SZARY = (246, 244, 255), (46, 27, 62), (112, 100, 138)
RZADKOSC = {"pospolity": ("Common", "9AA3AE"), "zwykly": ("Uncommon", "3FB24A"), "rzadki": ("Rare", "2F8FE8"),
            "epicki": ("Epic", "9B4FE0"), "legendarny": ("Legendary", "E8A21E")}


def f(r, gruba=True):
    return ImageFont.truetype(r"C:\Windows\Fonts\segoeui%s.ttf" % ("b" if gruba else ""), r)


def srodek(d, x, y, t, fo, kol=TUSZ):
    d.text((x - d.textlength(t, font=fo) / 2, y), t, font=fo, fill=kol)


def karta(S, im, x, y, w, h):
    im = im.convert("RGB").resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, 2 * w - 1, 2 * h - 1), 44, fill=255)
    S.paste(im, (x, y), m.resize((w, h), Image.LANCZOS))


def blender(skrypt, wyj, *arg):
    exe = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))[-1]
    r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", skrypt, "--", wyj] + list(arg),
                       capture_output=True, timeout=1800)
    if r.returncode:
        print((r.stdout + r.stderr).decode("utf-8", "replace")[-4000:])
        raise SystemExit(1)


def jajko(tmp):
    blender(os.path.join(TU, "jajko_gory_blender.py"), tmp)
    S = Image.new("RGB", (1600, 1240), TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Peak Egg — jajko Gór (szkic do oceny)", font=f(42), fill=TUSZ)
    for j, (k, t) in enumerate((("przod", "przód"), ("34", "3/4"), ("tyl", "tył"), ("z_gory", "z góry (kamera gracza)"))):
        karta(S, Image.open(os.path.join(tmp, "j_gory_%s.png" % k)).crop((40, 0, 740, 760)), 20 + j * 392, 80, 384, 417)
        srodek(d, 20 + j * 392 + 192, 502, t, f(22, False), SZARY)
    opis = ["Skorupa: liliowa skała w łuski jak dachówki, ku dołowi ciemniej.",
            "Czapa śniegu jak bita śmietana spływa językami; przy wybuchu wylatuje w górę.",
            "Wełniany pas z norweskim wzorem (czerwień i krem); pęknięcia świecą bielą z błękitem.",
            "Gniazdo: krąg liliowych głazów ze śniegiem, szarotki, wrzos, dwie chorągiewki, dzwonek."]
    for i, t in enumerate(opis):
        d.text((32, 548 + i * 34), "•  " + t, font=f(24, False), fill=TUSZ)
    d.text((24, 700), "Obok jajek, które już są w grze", font=f(28), fill=TUSZ)
    karta(S, Image.open(os.path.join(tmp, "j_rzad.png")), 20, 746, 1560, 420)
    for i, t in enumerate(("Las", "Bagno", "Dżungla", "Pustynia", "Góry")):
        srodek(d, 20 + 1560 * (0.5 + (i - 2) * 0.2025), 1176, t, f(28))
    os.makedirs(FILMY, exist_ok=True)
    S.save(os.path.join(FILMY, "gory_jajko_plansza.jpg"), quality=90)
    print("ok", os.path.join(FILMY, "gory_jajko_plansza.jpg"))


def pety(tmp):
    sys.path.insert(0, REPO)
    from swiat.postacie import pety_gor_candy as P
    blender(os.path.join(TU, "pety_gor_blender.py"), tmp)
    ids = list(P.PETY)
    kol_w, wys_k = 312, 330
    S = Image.new("RGB", (1600, 1570), TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Pety Peak Egg — szkic modeli do oceny", font=f(42), fill=TUSZ)
    for i, pid in enumerate(ids):
        o = P.PETY[pid]
        x = 20 + i * (kol_w + 4)
        nazwa, kol = RZADKOSC[o["rzadkosc"]]
        for j, k in enumerate(("przod", "34", "tyl")):
            karta(S, Image.open(os.path.join(tmp, "p_%s_%s.png" % (pid, k))), x, 80 + j * (wys_k + 8), kol_w, wys_k)
        y = 80 + 3 * (wys_k + 8) + 4
        srodek(d, x + kol_w / 2, y, o["nazwa"], f(30))
        fo = f(22)
        dl = d.textlength(nazwa, font=fo)
        d.rounded_rectangle((x + kol_w / 2 - dl / 2 - 14, y + 44, x + kol_w / 2 + dl / 2 + 14, y + 76), 16, fill="#" + kol)
        d.text((x + kol_w / 2 - dl / 2, y + 44), nazwa, font=fo, fill="white")
        srodek(d, x + kol_w / 2, y + 84, o.get("pl", ""), f(20, False), SZARY)
    d.text((24, 1210), "Skala: pięć petów obok Little Sphinx z Pustyni (pierwszy z lewej)", font=f(26), fill=TUSZ)
    karta(S, Image.open(os.path.join(tmp, "p_skala.png")), 20, 1250, 1560, 300)
    S.save(os.path.join(FILMY, "gory_pety_plansza.jpg"), quality=90)
    print("ok", os.path.join(FILMY, "gory_pety_plansza.jpg"))


def klipy(tmp):
    """Popisowe klipy petów (psota Common–Rare, popis Epic/Legendary): plansza klatek i jeden film po kolei."""
    sys.path.insert(0, REPO)
    from swiat.postacie import pety_gor_candy as P
    import shutil
    ff = shutil.which("ffmpeg")
    WYN = os.path.join(REPO, "swiat", "postacie", "wynik")
    ids = list(P.PETY)
    S = Image.new("RGB", (1000, 90 + len(ids) * 540), TLO)
    d = ImageDraw.Draw(S)
    d.text((24, 10), "Pety Peak Egg — popisowe klipy (szkic)", font=f(40), fill=TUSZ)
    czesci = []
    for i, pid in enumerate(ids):
        o = P.PETY[pid]
        klip = "popis" if o["rzadkosc"] in ("epicki", "legendarny") else "psota"
        nazwa, kol = RZADKOSC[o["rzadkosc"]]
        y = 80 + i * 540
        d.text((24, y), "%s  ·  %s  ·  %s" % (o["nazwa"], nazwa, klip), font=f(30), fill="#" + kol)
        karta(S, Image.open(os.path.join(WYN, pid, "%s_%s_klatki.jpg" % (pid, klip))), 20, y + 46, 960, 480)
        # film: pasek z nazwą nad klipem
        pas = Image.new("RGB", (480, 64), TLO)
        dp = ImageDraw.Draw(pas)
        srodek(dp, 240, 4, o["nazwa"], f(26))
        srodek(dp, 240, 36, "%s · %s" % (nazwa, klip), f(18), "#" + kol)
        pp = os.path.join(tmp, "pas%d.png" % i)
        pas.save(pp)
        wy = os.path.join(tmp, "c%d.mp4" % i)
        subprocess.run([ff, "-y", "-v", "error", "-i", os.path.join(WYN, pid, "%s_%s.mp4" % (pid, klip)), "-i", pp,
                        "-filter_complex", "[0:v]scale=480:480,pad=480:544:0:64[a];[a][1:v]overlay=0:0,fps=30,format=yuv420p",
                        "-an", "-c:v", "libx264", "-crf", "20", wy], check=True)
        czesci.append(wy)
    S.save(os.path.join(FILMY, "gory_klipy_plansza.jpg"), quality=88)
    lista = os.path.join(tmp, "lista.txt")
    with open(lista, "w", encoding="utf-8") as fl:
        fl.write("".join("file '%s'\n" % c.replace("\\", "/") for c in czesci))
    subprocess.run([ff, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy",
                    os.path.join(FILMY, "gory_klipy.mp4")], check=True)
    print("ok", os.path.join(FILMY, "gory_klipy_plansza.jpg"), os.path.join(FILMY, "gory_klipy.mp4"))


if __name__ == "__main__":
    co = sys.argv[1] if len(sys.argv) > 1 else "jajko"
    with tempfile.TemporaryDirectory() as tmp:
        {"jajko": jajko, "pety": pety, "klipy": klipy}[co](tmp)
