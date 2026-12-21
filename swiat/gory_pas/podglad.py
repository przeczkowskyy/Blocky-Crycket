#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plansze poglądowe Gór-pasa z Blendera (bez okna, wspólna blokada z swiat/biblioteka/podglad.py).

    python -B swiat/gory_pas/podglad.py                       # trzy plansze → swiat/gory_pas/podglad/*.jpg (kolory projektu)
    python -B swiat/gory_pas/podglad.py --kolory-gry --robocze   # klatki z czesci.json (kolory dosycone pod światło gry)
    python -B swiat/gory_pas/podglad.py --robocze --tylko oczy_krag,z_gory_3   # klatki próbne do folderu tymczasowego

Plansze:
  plansza_pas.jpg       cały pas z góry (rzut prostokątny, strefy podpisane) i cztery widoki z ukosa
  plansza_strefy.jpg    z wysokości kamery gracza: landmark każdej strefy i arena Strażnika
  plansza_landmarki.jpg zbliżenia z ukosa na landmarki
Do klatek dokładane są tylko na czas renderu (NIE do czesci.json) sylwetki skali: gracz 5 st i bryły o wymiarach
potworów (grupa „_Skala”) — żeby było widać, czy areny je mieszczą.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.biblioteka.scena import Scena  # noqa: E402
from swiat.gory_pas import plan as plan_gor  # noqa: E402
from swiat.gory_pas.kontekst import PALETA  # noqa: E402

U0, X0, Z0 = plan_gor.U0, plan_gor.X0, plan_gor.Z0
OGN_GRACZ = 17.0          # mm; kamera Roblox ma pionowe pole 70° (ok. 14,5 mm) — tu odrobinę ciaśniej


def sw(o, y, v):
    return [X0 + U0 + o, y, Z0 + v]


def os_v(o):
    return plan_gor.os_szlaku(U0 + o)


# z oczu gracza: (nazwa, o kamery, cel (o, y, v), podpis)
OCZY = [
    ("oczy_oboz", 7, (70, 6.5, 3), "0 · Base Camp — stacja kolejki (prawo), szałas, Kamień Powrotu, gniazdo jajka"),
    ("oczy_hala", 84, (132, 8.5, 12), "1 · Bell Meadows — Drzewo Dzwonków na tle nieba, zagroda z murków po lewej"),
    ("oczy_potok", 258, (300, 5.0, -4), "przejście · potok z kładką z bali"),
    ("oczy_nory", 309, (340, 7.5, -19), "2 · Whistle Burrows — Zębata Skała z kryształowymi siekaczami"),
    ("oczy_wrota", 458, (496, 10.0, 0), "przejście · Skalne Wrota — wejście na przełęcz"),
    ("oczy_przelecz", 503, (546, 15.0, -30), "3 · Windy Pass — Wodospad Welon w lewej ścianie"),
    ("oczy_most", 672, (704, 6.0, 0), "przejście · most linowy nad szczeliną"),
    ("oczy_polka", 713, (762, 8.5, -24), "4 · Avalanche Ledge — Jaskinia Sopli pod nawisem śniegu"),
    ("oczy_krag", 832, (888, 15.0, -10), "5 · Shepherd's Ring — krąg menhirów, Wielki Dzwon, Krzywy Róg"),
    ("oczy_arena", 858, (892, 11.0, -6), "5 · arena Strażnika z bliska (sylwetka 16 × 17 st)"),
    ("oczy_brama", 906, (942, 10.0, 0), "6 · Gate to the Glacier"),
    ("oczy_rog", 792, (922, 58.0, -66), "5 · The Crooked Horn — widziany sprzed Bramy Kopczyków"),
]
# z ukosa: (nazwa, kamera (o, y, v), cel (o, y, v), ogniskowa, podpis)
UKOS = [
    ("ukos_1", (-30, 95, 150), (120, 0, -12), 30.0, "Base Camp i Bell Meadows"),
    ("ukos_2", (210, 95, 150), (360, 0, -12), 30.0, "potok, Whistle Burrows, Skalne Wrota"),
    ("ukos_3", (450, 100, 150), (600, 4, -14), 30.0, "Windy Pass, szczelina z mostem"),
    ("ukos_4", (690, 110, 160), (850, 14, -16), 30.0, "Avalanche Ledge, Shepherd's Ring, Gate to the Glacier"),
]
LAND = [
    ("land_kolejka", (10, 22, 62), (46, 6, 18), 28.0, "stacja kolejki i Obóz"),
    ("land_drzewo", (96, 16, 58), (124, 8, 24), 30.0, "Drzewo Dzwonków"),
    ("land_zebata", (302, 12, 6), (332, 6.5, -27), 30.0, "Zębata Skała"),
    ("land_wodospad", (500, 26, 30), (540, 17, -46), 28.0, "Wodospad Welon"),
    ("land_jaskinia", (728, 12, 8), (760, 8, -36), 28.0, "Jaskinia Sopli"),
    ("land_krag", (828, 46, 62), (890, 10, -14), 26.0, "Krąg Pasterza, Wielki Dzwon, Krzywy Róg"),
    ("land_rog", (700, 30, 60), (892, 60, -62), 35.0, "Krzywy Róg z daleka (z Półki Lawin)"),
    ("land_brama", (902, 20, 30), (944, 8, 0), 28.0, "Brama Lodowca i zapowiedź Lodowca"),
]
GORA = [("z_gory_%d" % (i + 1), 122 + 244 * i) for i in range(4)]          # cztery kwadraty 250 × 250 st


def ujecia():
    out = []
    for n, o, cel, _ in OCZY:
        out.append([n, sw(o, 6.0, os_v(o)), sw(*cel), OGN_GRACZ, None])
    for n, kam, cel, ogn, _ in UKOS + LAND:
        out.append([n, sw(*kam), sw(*cel), ogn, None])
    for n, o in GORA:
        out.append([n, sw(o, 400.0, 0.0), sw(o, 0.0, 0.0), 35.0, 250.0])
    return out


def skala(d):
    """Dokłada do słownika części (kopii!) grupę _Skala: gracza na Szlaku przed każdą kamerą i bryły wielkości potworów."""
    P = plan_gor.zbuduj()
    s = Scena(plan_gor.KONTENER, paleta=PALETA)

    def gracz(o, v):
        with s.uklad(pos=(X0 + U0 + o, 0.0, Z0 + v), grupa="_Skala"):
            s.blok("Gracz", (0, 1.1, 0), (1.9, 2.2, 1.0), "7A4FD0")
            s.blok("Gracz", (0, 3.1, 0), (2.4, 1.9, 1.3), "E8893A")
            s.blok("Gracz", (0, 4.5, 0), (2.0, 1.1, 1.6), "7A4FD0")

    for n, o, cel, _ in OCZY:
        gracz(o + 15, os_v(o + 15))
    R = P["rozmiary"]
    with s.grupa("_Skala"):
        for st in P["strefy"]:
            if not st["id"].endswith("1"):
                continue
            r = R[st["potwor"]]
            u, v = st["trasa"][2]
            u2, v2 = st["trasa"][6]
            for (uu, vv) in ((u, v), (u2, v2)):
                s.blok("Potwór (skala)", (X0 + uu, r["wys"] / 2.0, Z0 + vv), (r.get("dl", r.get("szer", 3.0)), r["wys"], min(r.get("szer", 3.0), 4.0)), "4F4B66")
                s.blok("Potwór (skala) oczy", (X0 + uu, r["wys"] * 0.78, Z0 + vv), (r.get("dl", r.get("szer", 3.0)) + 0.1, 0.4, 1.2), "6CCBFF", "Neon")
        g = P["straznik"]["miejsce"]
        r = R["Stone Shepherd"]
        # Strażnik jako rama 9 × 17 × 16 st (sama krawędź — nie zasłania areny) z kosturem
        gx, gz = X0 + g[0], Z0 + g[1]
        for dx in (-4.5, 4.5):
            for dz in (-8.5, 8.5):
                s.blok("Strażnik (skala)", (gx + dx, 0.3 + 8.0, gz + dz), (0.6, 16.0, 0.6), "4F4B66")
        for dz in (-8.5, 8.5):
            s.blok("Strażnik (skala)", (gx, 0.3 + 16.0, gz + dz), (9.6, 0.6, 0.6), "4F4B66")
        for dx in (-4.5, 4.5):
            s.blok("Strażnik (skala)", (gx + dx, 0.3 + 16.0, gz), (0.6, 0.6, 17.6), "4F4B66")
            s.blok("Strażnik (skala)", (gx + dx, 0.3 + 8.0, gz), (0.4, 0.4, 17.0), "5F5B7A")
        s.blok("Strażnik (skala) oczy", (gx - 4.5, 0.3 + 11.0, gz), (0.5, 0.6, 3.4), "6CCBFF", "Neon")
        s.walec("Strażnik (skala) kostur", (gx - 1.0, 0.3 + 8.0, gz + 9.6), 0.45, 16.0, "6E4C36")
    baza_g, baza_m = len(d["grupy"]), {m: i for i, m in enumerate(d["materialy"])}
    for g in s.grupy:
        d["grupy"].append(g)
    for c in s.czesci:
        c = list(c)
        c[1] += baza_g
        m = s.materialy[c[12]]
        if m not in baza_m:
            d["materialy"].append(m)
            baza_m[m] = len(d["materialy"]) - 1
        c[12] = baza_m[m]
        d["czesci"].append(c)
    return d


def renderuj(czesci, folder, szer, probki, tylko):
    """Klatki w Blenderze przez swiat/biblioteka/podglad.py (blokada kolejki Blendera jest tam)."""
    os.makedirs(folder, exist_ok=True)
    with open(czesci, encoding="utf-8") as f:
        d = skala(json.load(f))
    kopia = os.path.join(folder, "_czesci_ze_skala.json")
    with open(kopia, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
    uj = os.path.join(folder, "_ujecia.json")
    with open(uj, "w", encoding="utf-8") as f:
        json.dump(ujecia(), f, ensure_ascii=False)
    pol = [sys.executable, "-B", os.path.join(REPO, "swiat", "biblioteka", "podglad.py"), "--json", kopia, "--wyj", folder, "--ujecia", uj,
           "--szer", str(szer), "--probki", str(probki)]
    if tylko:
        pol += ["--tylko", tylko]
    r = subprocess.run(pol)
    return r.returncode


def _font(px, gruby=False):
    from PIL import ImageFont
    for n in (("segoeuib.ttf", "arialbd.ttf") if gruby else ("segoeui.ttf", "arial.ttf")):
        try:
            return ImageFont.truetype(n, px)
        except OSError:
            pass
    return ImageFont.load_default()


TLO, TUSZ, SZARY = (255, 247, 232), (44, 32, 66), (110, 96, 130)


def _siatka(folder, lista, kolumny, szer_kafla, tytul, podtytul, wyj):
    """Plansza z kafli (nazwa pliku, podpis) w siatce."""
    from PIL import Image, ImageDraw
    kafle = []
    for n, podpis in lista:
        p = os.path.join(folder, n + ".jpg")
        if os.path.isfile(p):
            im = Image.open(p).convert("RGB")
            kafle.append((im.resize((szer_kafla, int(im.height * szer_kafla / im.width)), Image.LANCZOS), podpis))
    if not kafle:
        return None
    wk = kafle[0][0].height
    odst, mar, gora, pod = 14, 24, 96, 34
    wiersze = (len(kafle) + kolumny - 1) // kolumny
    W = mar * 2 + kolumny * szer_kafla + (kolumny - 1) * odst
    H = gora + wiersze * (wk + pod + odst) + mar
    pl = Image.new("RGB", (W, H), TLO)
    dr = ImageDraw.Draw(pl)
    dr.text((mar, 16), tytul, fill=TUSZ, font=_font(40, True))
    dr.text((mar, 62), podtytul, fill=SZARY, font=_font(22))
    for i, (im, podpis) in enumerate(kafle):
        x = mar + (i % kolumny) * (szer_kafla + odst)
        y = gora + (i // kolumny) * (wk + pod + odst)
        pl.paste(im, (x, y))
        dr.text((x + 4, y + wk + 4), podpis, fill=TUSZ, font=_font(21, True))
    pl.save(wyj, quality=88)
    return wyj


def plansza_pas(folder, wyj, liczba_czesci):
    """Cały pas z góry (cztery kwadraty sklejone, strefy podpisane) + cztery widoki z ukosa."""
    from PIL import Image, ImageDraw
    kw = [Image.open(os.path.join(folder, n + ".jpg")).convert("RGB") for n, _ in GORA if os.path.isfile(os.path.join(folder, n + ".jpg"))]
    if len(kw) != 4:
        return None
    px = kw[0].width / 250.0                                    # pikseli na stud
    wyc_w, wyc_h = int(round(244 * px)), int(round(190 * px))
    pas = Image.new("RGB", (wyc_w * 4, wyc_h), TLO)
    for i, im in enumerate(kw):
        x0, y0 = (im.width - wyc_w) // 2, (im.height - wyc_h) // 2
        pas.paste(im.crop((x0, y0, x0 + wyc_w, y0 + wyc_h)), (i * wyc_w, 0))
    W = 2600
    sk = W / float(pas.width)
    pas = pas.resize((W, int(pas.height * sk)), Image.LANCZOS)
    ukosy = [(n, p) for n, _, _, _, p in UKOS if os.path.isfile(os.path.join(folder, n + ".jpg"))]
    kaf_w = (W - 14) // 2
    kaf = [(Image.open(os.path.join(folder, n + ".jpg")).convert("RGB"), p) for n, p in ukosy]
    kaf = [(im.resize((kaf_w, int(im.height * kaf_w / im.width)), Image.LANCZOS), p) for im, p in kaf]
    kh = kaf[0][0].height if kaf else 0
    mar, gora, etyk = 24, 100, 86
    H = gora + etyk + pas.height + 40 + ((len(kaf) + 1) // 2) * (kh + 48) + mar
    pl = Image.new("RGB", (W + 2 * mar, H), TLO)
    dr = ImageDraw.Draw(pl)
    dr.text((mar, 16), "Góry — Whipcream Peaks: szkic 2 pasa mapy (swiat/gory_pas)", fill=TUSZ, font=_font(40, True))
    dr.text((mar, 64), "Rzut z góry: wejście z Pustyni po lewej, brama Lodowca po prawej; u góry lewa ściana tarasów, u dołu urwisko i morze chmur. "
                       "%d części, pas 940 st. Kolory projektu — czesci.json ma je dosycone pod światło gry." % liczba_czesci, fill=SZARY, font=_font(21))
    y_pas = gora + etyk
    pl.paste(pas, (mar, y_pas))
    na_stud = W / 976.0                                         # sklejka obejmuje o 0…976
    for i, (sid, nazwa, robocza, a, b, kolor) in enumerate(plan_gor.STREFY):
        x1, x2 = mar + a * na_stud, mar + b * na_stud
        rgb = tuple(int(kolor[k:k + 2], 16) for k in (0, 2, 4))
        dr.rectangle((x1, gora + 46, x2, gora + 58), fill=rgb, outline=TUSZ)
        for dy, napis, kol, f in ((2, "%d · %s" % (i, nazwa), TUSZ, _font(21, True)), (26, "%s · %d st" % (robocza, b - a), SZARY, _font(16))):
            if dr.textlength(napis, font=f) > x2 - x1:                        # wąska strefa: mniejsza czcionka
                f = _font(15, dy == 2)
            xt = min(x1 + 2, pl.width - mar - dr.textlength(napis, font=f))   # ostatnia strefa: podpis dosunięty do prawej
            dr.text((xt, gora + dy), napis, fill=kol, font=f)
        dr.line((x1, gora + 58, x1, y_pas + pas.height), fill=(255, 255, 255), width=1)
    for pid, nazwa, robocza, a, b, _, _, _ in plan_gor.PRZEJSCIA:
        xm = mar + (a + b) / 2.0 * na_stud
        dr.text((xm - 40, y_pas + pas.height + 6), robocza.split(" z ")[0], fill=SZARY, font=_font(15))
        dr.line((xm, y_pas + pas.height - 6, xm, y_pas + pas.height + 6), fill=TUSZ, width=2)
    for z in plan_gor.LANDMARKI:                                # landmarki na rzucie
        x, y = mar + z[3] * na_stud, y_pas + pas.height / 2.0 + z[4] * na_stud
        dr.ellipse((x - 5, y - 5, x + 5, y + 5), outline=(216, 69, 46), width=3)
        f = _font(16, True)
        xt = x + 8 if x + 12 + dr.textlength(z[2], font=f) < pl.width - mar else x - 8 - dr.textlength(z[2], font=f)
        dr.text((xt, y - 11), z[2], fill=(255, 255, 255), font=f, stroke_width=2, stroke_fill=TUSZ)
    y = y_pas + pas.height + 40
    for i, (im, p) in enumerate(kaf):
        x = mar + (i % 2) * (kaf_w + 14)
        yy = y + (i // 2) * (kh + 48)
        pl.paste(im, (x, yy))
        dr.text((x + 4, yy + kh + 6), "z ukosa (od strony urwiska): " + p, fill=TUSZ, font=_font(21, True))
    pl.save(wyj, quality=88)
    return wyj


def main():
    ap = argparse.ArgumentParser(description="Plansze poglądowe Gór-pasa (Blender w tle)")
    ap.add_argument("--czesci", default=None, help="plik części; domyślnie świeża kopia w KOLORACH PROJEKTU (generuj.py --bez-swiatla)")
    ap.add_argument("--kolory-gry", action="store_true", help="renderuj czesci.json z repozytorium (kolory dosycone pod światło gry)")
    ap.add_argument("--robocze", action="store_true", help="tylko klatki do folderu tymczasowego, bez plansz w repozytorium")
    ap.add_argument("--folder", default=os.path.join(tempfile.gettempdir(), "gory_pas_robocze", "klatki"))
    ap.add_argument("--szer", type=int, default=None)
    ap.add_argument("--probki", type=int, default=None)
    ap.add_argument("--tylko", default="")
    ap.add_argument("--bez-renderu", action="store_true", help="złóż plansze z klatek, które już są w --folder")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    szer = a.szer or (640 if a.robocze else 1280)
    probki = a.probki or (8 if a.robocze else 24)
    if a.kolory_gry:
        a.czesci = os.path.join(TU, "czesci.json")
    elif not a.czesci:
        # Blender nie ma światła gry: plansze pokazują kolory projektu, a czesci.json w repozytorium ma je dosycone (swiatlo.py)
        a.czesci = os.path.join(os.path.dirname(a.folder), "czesci_projekt.json")
        if not a.bez_renderu:
            r = subprocess.run([sys.executable, "-B", os.path.join(TU, "generuj.py"), "--bez-swiatla", "--wyj", a.czesci], stdout=subprocess.DEVNULL)
            if r.returncode:
                return r.returncode
    if not a.bez_renderu:
        kod = renderuj(a.czesci, a.folder, szer, probki, a.tylko)
        if kod:
            return kod
    if a.robocze:
        print("klatki próbne:", a.folder)
        return 0
    wyj = os.path.join(TU, "podglad")
    os.makedirs(wyj, exist_ok=True)
    with open(a.czesci, encoding="utf-8") as f:
        n = len(json.load(f)["czesci"])
    print(plansza_pas(a.folder, os.path.join(wyj, "plansza_pas.jpg"), n))
    print(_siatka(a.folder, [(x[0], x[3]) for x in OCZY], 3, 860, "Góry — z wysokości kamery gracza (szkic 2)",
                  "Kamera 6 st nad Szlakiem Dzwonków, patrzy wzdłuż pasa. Fioletowo-pomarańczowa figurka = gracz (5 st); ciemne bryły z błękitnym "
                  "paskiem = wymiary potworów (Ram 5 × 8, Marmot 3,5, Windcairn 5,8, Yeti 7,7 × 10,7, Strażnik 16 × 17).", os.path.join(wyj, "plansza_strefy.jpg")))
    print(_siatka(a.folder, [(x[0], x[4]) for x in LAND], 2, 1290, "Góry — landmarki z ukosa (szkic 2)",
                  "Jeden landmark na strefę + Krzywy Róg jako punkt orientacyjny całej krainy.", os.path.join(wyj, "plansza_landmarki.jpg")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
