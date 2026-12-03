# -*- coding: utf-8 -*-
"""Plansza porównania broni setów z ikoną z UI z trzech ujęć (Karol 3.12.2026: „model obok ikony, 2–3 ujęcia”).

    python -B swiat/postacie/bronie_setow_ujecia.py bagno     # rendery (Blender, ok. 30 s) + plansza
        → swiat/postacie/wynik/bronie_<kraina>/bronie_<kraina>_ujecia.jpg

Dla podglad_postaci.py ten plik jest też modułem z zbuduj(): kopie akcesoriów broni krainy (zmienna środowiska
BRONIE_UJECIA_KRAINA) z trzema obrotami ikony — przód jak na ikonie z UI, bok (grubość, profil), 3/4 z góry.
Rendery idą do folderu tymczasowego; w repozytorium zostaje sama plansza.
"""
import copy
import os
import subprocess
import sys
import tempfile

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

# chwyt -> trzy obroty ikony (stopnie): przód jak ikona z UI, bok, 3/4 z góry
UJECIA = {
    "miecz": [(0, 0, -45), (0, 75, -45), (-35, -35, -40)],
    "drzewce": [(0, 0, -35), (0, 80, -35), (-30, -40, -30)],
    "rozdzka": [(0, 0, -40), (0, 80, -40), (-30, -40, -35)],
    "proca": [(0, 0, -30), (0, 70, -30), (-35, -35, -25)],
    "luk": [(0, 90, -35), (0, -90, 35), (-25, 60, -30)],
}


def zbuduj():
    from swiat.postacie import bronie_setow as BS
    m = BS.modul(os.environ.get("BRONIE_UJECIA_KRAINA", "bagno"))
    wynik = []
    for a in BS.akcesoria(m):
        for i, ob in enumerate(UJECIA[a.chwyt]):
            k = copy.deepcopy(a)
            k.id = "%s_w%d" % (a.id, i)
            k.ikona_obrot = tuple(float(v) for v in ob)
            wynik.append(k)
    return wynik


def plansza(m, rendery, cel, bok=300, kolumny=2):
    """Rząd na broń: ikona z UI | przód | bok | 3/4; epickie na fioletowym tle."""
    from PIL import Image, ImageDraw, ImageFont
    from swiat.postacie import bronie_setow as BS
    try:
        fb = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 22)
        fn = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 18)
    except OSError:
        fb = fn = ImageFont.load_default()
    W, H = 4 * bok + 20, bok + 44
    rzedy = (len(m.BRONIE) + kolumny - 1) // kolumny
    im = Image.new("RGB", (kolumny * W, rzedy * H + 50), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((14, 12), "Bronie setów: %s — ikona z UI | model 3D: przód, bok, 3/4 (propozycja)"
            % BS.KRAINY[m.KRAINA]["nazwa"], font=fb, fill="#ffffff")
    for n, b in enumerate(m.BRONIE):
        x0, y0 = (n % kolumny) * W, (n // kolumny) * H + 48
        dr.rounded_rectangle((x0 + 5, y0, x0 + W - 5, y0 + H - 6), radius=10,
                             fill="#3a2a52" if b[6] == "epicki" else "#2c2540")
        pliki = [BS.plik_ikony_ui(b[5])] + [os.path.join(rendery, "%s_w%d_ikona.png" % (b[0], i)) for i in range(3)]
        for j, p in enumerate(pliki):
            if not os.path.isfile(p):
                continue
            ob = Image.open(p).convert("RGBA")
            ob.thumbnail((bok - 10, bok - 10), Image.LANCZOS)
            im.paste(ob, (x0 + 10 + j * bok + (bok - 10 - ob.width) // 2, y0 + 34 + (bok - 10 - ob.height) // 2), ob)
        dr.text((x0 + 14, y0 + 6), "%s%s" % (b[1], " (epicka)" if b[6] == "epicki" else ""), font=fb, fill="#ffffff")
        t = "%s · rodzaj „%s” · set %s" % (b[2], b[4], b[7])
        dr.text((x0 + W - 14 - dr.textlength(t, font=fn), y0 + 10), t, font=fn, fill="#b8aed6")
    im.save(cel, quality=90)
    return cel


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    from swiat.postacie import bronie_setow as BS
    kraina = argv[0] if argv else "bagno"
    m = BS.modul(kraina)
    with tempfile.TemporaryDirectory(prefix="ujecia_") as tmp:
        env = dict(os.environ, BRONIE_UJECIA_KRAINA=kraina)
        r = subprocess.run([sys.executable, "-B", os.path.join(TU, "biblioteka", "podglad_postaci.py"), "--modul",
                            os.path.abspath(__file__), "--wyj", tmp, "--ikony"], cwd=REPO, env=env,
                           capture_output=True)
        if r.returncode != 0:
            print((r.stdout + r.stderr).decode("utf-8", "replace")[-3000:])
            return 1
        cel = os.path.join(TU, "wynik", m.ID, m.ID + "_ujecia.jpg")
        print(plansza(m, tmp, cel))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
