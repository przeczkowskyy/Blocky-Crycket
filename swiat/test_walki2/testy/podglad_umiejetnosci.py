# -*- coding: utf-8 -*-
"""Umiejętność w kadrze z gry bez Studia: prawdziwy kod walki z dysku → Blender → arkusz klatek (ok. 30 s).

    python -B swiat/test_walki2/testy/podglad_umiejetnosci.py wojownik:lesny_troll:10:1:ogluszajace_uderzenie:wrog --wyj <plik.jpg>
    ... --licz                      same liczby: czasy, bryły w chwilach, ostrzeżenia (bez Blendera)
    ... --chwile h-0.05,h0.1,w0,0.3 własne chwile: h = od trafienia, w = od wypuszczenia, sama liczba = od początku tury
    ... --kadr cel|atakujacy|x0,y0,x1,y1    zbliżenie na postać albo wycinek kadru (ułamki, y od góry)
    ... --duze                      2 duże klatki w rzędzie       --bezui  bez pasków i napisów
    ... --film                      cała umiejętność jako .mp4 (15 klatek na sekundę; z --duze 30 i większy obraz, dużo dłużej)
    ... --tempo 4                   inne tempo walki
    ... --bron ID, --pasywki a,b    broń w łapie, pasywki         --pusto  bez areny (szybciej)
    python -B swiat/test_walki2/testy/podglad_umiejetnosci.py lesny_troll:10:ogluszajace_uderzenie --ziarna

Wpis jak w film_umiejetnosci.py: klasa:potwór:poziom:ziarno:umiejętność[:wrog]; zamiast umiejętności @cios, @krytyk, @unik.
--ziarna wypisuje ziarna, w których pierwsze użycie to trafienie, krytyk, unik albo blok.
Czego tu nie ma: cząstek, smug, świateł i dźwięku. Napisy z obrażeniami stoją orientacyjnie. Odbiór końcowy zawsze w Play.
"""
import argparse
import ast
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
for _s in (REPO, TU):
    if _s not in sys.path:
        sys.path.insert(0, _s)
import film_umiejetnosci as F  # noqa: E402
import walka_bez_studia as W  # noqa: E402

ASP = 1280 / 596                                                      # kadr nagrania z Play
BRYL_NA_SZCZYCIE = 130                                                # limit z test_efektow.py
KRAINA = {}


def przygotuj():
    if not KRAINA:
        KRAINA.update({k: v[1] for k, v in F.przeciwnicy_krain().items()})


def walka(p, ziarno=None):
    przygotuj()
    z = int(p[3] if ziarno is None else ziarno)
    return F.S.symuluj(F.bohater(p), {"potwor": p[1], "poziom": int(p[2])}, z)


# ------------------------------------------------------------------------------------------------ ziarna
def ziarna(wpis, sekundy=25):
    potwor, poziom, um = wpis.split(":")[:3]
    kto = "gracz" if wpis.count(":") > 2 and wpis.split(":")[3] == "gracz" else "wrog"
    szuk, t0 = {}, time.time()
    klasy = ["wojownik", "zwiadowca", "mag"]
    if kto == "gracz":                                                 # umiejętność gracza ma jedną klasę
        klasy = [k for k in klasy if k == F.S.UMIEJETNOSCI[um]["klasa"]]
    for klasa in klasy:
        for z in range(1, 80):
            if time.time() - t0 > sekundy * (1 + klasy.index(klasa)) / len(klasy):
                break
            w = walka([klasa, potwor, poziom, str(z), um, kto])
            zd = [(i, x) for i, x in enumerate(w["dziennik"]) if x["umiejetnosc"] == um and x["kto"] == kto and x["typ"] != "efekt_nalozony"]
            if zd:
                i, x = zd[0]
                co = "krytyk" if x["krytyk"] else {"umiejetnosc": "trafienie"}.get(x["typ"], x["typ"])
                for y in w["dziennik"][i + 1:i + 4]:                    # efekty nałożone tym ciosem stoją zaraz po nim
                    if y["typ"] != "efekt_nalozony":
                        break
                    co += "+" + y["efekt"]
                szuk.setdefault((klasa, co), []).append(z)
    if not szuk:
        print("nikt nie użył „%s” — zły poziom albo to umiejętność gracza (dopisz :gracz)" % um)
    for (klasa, co), l in sorted(szuk.items()):
        print("%-10s %-38s %s" % (klasa, co, ", ".join(map(str, l[:8]))))


# ------------------------------------------------------------------------------------------------ obraz
def rzut(k, p):
    """Punkt świata → ułamki kadru (x, y od góry)."""
    c, kat = k["kamera"]
    d = [p[i] - c[i] for i in range(3)]
    v = [sum(c[3 + 3 * w + i] * d[w] for w in range(3)) for i in range(3)]
    tg = math.tan(math.radians(kat) / 2) * max(0.05, -v[2])
    return 0.5 + v[0] / (2 * tg * ASP), 0.5 - v[1] / (2 * tg)


def okno_postaci(k, w, strona):
    a = w.aktorzy[strona]
    x, y, z = a.ziemia.p.t()
    pp = [rzut(k, (x + dx, y + dy, z + dz)) for dx in (-1.9, 1.9) for dz in (-1.9, 1.9) for dy in (-0.3, a.wys + 2.6)]
    x0, x1, y0, y1 = min(q[0] for q in pp), max(q[0] for q in pp), min(q[1] for q in pp), max(q[1] for q in pp)
    s, h = max(x1 - x0, (y1 - y0) / ASP * 1.15), max(y1 - y0, (x1 - x0) * ASP / 1.15)
    x0 = min(max((x0 + x1 - s) / 2, 0), max(0, 1 - s))
    y0 = min(max((y0 + y1 - h) / 2, 0), max(0, 1 - h))
    return [x0, y0, min(1, x0 + s), min(1, y0 + h)]


def czcionka(r):
    from PIL import ImageFont
    return ImageFont.truetype("segoeuib.ttf", r)


KOLORY = {"magiczne": "#B07CFF", "zadane": "#FFFFFF", "tyk": "#8BEA4E", "efekt": "#8BEA4E", "pow": "#E5392B", "krytyk": "#FF8A1E", "krytykLiczba": "#FFD23F", "unik": "#49A6FF", "blok": "#9AA6B8"}


def naloz_ui(ob, k):
    """Paski, pastylka tury, wstęga i przyciski (zmierzone na nagraniu 1280 × 596) oraz świeże napisy nad postaciami."""
    from PIL import Image, ImageDraw
    w, h = ob.size
    M = Image.new("RGBA", ob.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(M)
    sx, sy = w / 1280, h / 596
    for x0, y0, x1, y1, kol in ((34, 84, 457, 196, (150, 195, 235, 170)), (376, 58, 450, 92, (250, 210, 70, 170)), (824, 84, 1246, 196, (150, 195, 235, 170)), (830, 58, 903, 92, (250, 210, 70, 170)),
                                (596, 80, 684, 166, (215, 80, 30, 170)), (557, 10, 722, 44, (30, 40, 90, 170)), (26, 503, 575, 572, (225, 40, 60, 170)), (993, 501, 1060, 569, (60, 120, 200, 170)), (1070, 501, 1246, 568, (245, 205, 50, 170))):
        d.rounded_rectangle([x0 * sx, y0 * sy, x1 * sx, y1 * sy], 10 * sx, fill=kol)
    wiersz = 0
    for poz, tekst, styl in k["napisy"]:
        x, y = rzut(k, poz)
        cz = czcionka(int((30 if styl in ("tyk", "efekt", "zadane", "magiczne", "krytykLiczba") else 24) * sy))
        d.text((min(w * 0.86, x * w + 62 * sx), y * h + (18 + 36 * wiersz) * sy), tekst, font=cz, fill=KOLORY.get(styl, "#FFFFFF") + "D0", stroke_width=max(1, int(3 * sx)), stroke_fill="#201A3CD0")
        wiersz += 1
    return Image.alpha_composite(ob.convert("RGBA"), M).convert("RGB")


def model(aktor):
    """Model do Blendera. Kot w grze ma wygląd rasy (rudy, koszulka i spodenki) i broń startową klasy, bez stroju klasy."""
    d = aktor.postac()
    if aktor.klucz in ("wojownik", "zwiadowca", "mag"):
        from swiat.postacie import kot_demon
        goly = kot_demon.czlowiek_podstawowy().json()
        goly["akcesoria"] = [x for x in d["akcesoria"] if x["kosc"] != "HatPivot"]
        goly["materialy"] = dict(d["materialy"], **goly["materialy"]) if isinstance(goly["materialy"], dict) else goly["materialy"]
        d = goly
    return d


def uruchom_blender(zad):
    """Blender bez okna (podglad_blender.py) dla jednego zadania; naraz działa jeden na całym komputerze."""
    from swiat.lodowiec_potwory import render as rr
    pj = os.path.join(zad["wyj"], "zadanie.json")
    json.dump(zad, open(pj, "w", encoding="utf-8"))
    exe = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))
    if not exe:
        raise SystemExit("nie ma Blendera w C:\\Program Files\\Blender Foundation (liczby bez obrazu: --licz)")
    blok = rr.zajmij_blender()
    try:
        r = subprocess.run([exe[-1], "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(TU, "podglad_blender.py"), "--", pj], capture_output=True, timeout=1500)
    finally:
        rr.zwolnij_blender(blok)
    if r.returncode:
        raise SystemExit((r.stdout + r.stderr).decode("utf-8", "replace")[-3000:])


def blender(w, klatki, a, rozm, probki, granice):
    """Renderuje klatki → lista plików JPG w folderze tymczasowym."""
    tmp = tempfile.mkdtemp(prefix="bc_podglad_")
    zad = {"wyj": tmp, "probki": probki, "arena": None if a.pusto else a.arena, "srodek": w.start, "modele": {s: model(x) for s, x in w.aktorzy.items()},
           "klatki": [{"plik": "%04d.jpg" % i, "rozm": rozm, "granice": granice(k), "kosci": k["kosci"], "bryly": k["bryly"], "blyski": k["blyski"], "kamera": k["kamera"]} for i, k in enumerate(klatki)]}
    uruchom_blender(zad)
    return tmp, [os.path.join(tmp, "%04d.jpg" % i) for i in range(len(klatki))]


# poprawka barw do nagrań z Play (Las, 23.12.2026): kanał = suma kanałów podglądu i stałej, w barwach liniowych
BARWY = ((1.02, 0.0, 0.0, 0.0), (0.0, 1.04, 0.0, 0.004), (0.02, 0.06, 1.04, 0.012))


def jak_w_grze(ob, neony=(), szer=1.0):
    """Klatka z Blendera → barwy z gry; szer = jaka część szerokości kadru jest na obrazie (zbliżenia)."""
    import numpy as np
    from PIL import Image, ImageFilter
    x = np.asarray(ob, np.float32) / 255
    x = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
    m = np.array(BARWY, np.float32)
    x = np.clip(x @ m[:, :3].T + m[:, 3], 0, 1)
    if neony:                                                         # poświata: rozmyte piksele o barwach świecących brył tej klatki
        maska = np.zeros(x.shape[:2], bool)
        for k in neony:
            k = np.array([(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in k], np.float32)
            maska |= (np.abs(x - np.clip(m[:, :3] @ k + m[:, 3], 0, 1)) < 0.035).all(-1)
        if maska.any():
            r = max(2.0, ob.size[0] * szer / 100)
            pas = [np.asarray(Image.fromarray((np.where(maska, x[..., c], 0) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255 for c in range(3)]
            x = np.clip(x + 0.6 * np.stack(pas, -1), 0, 1)
    x = np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)
    return Image.fromarray((x * 255 + 0.5).astype(np.uint8))


def barwy_neonu(k):
    """Barwy (0–1) świecących brył klatki na ekranie gry; tabela NEON jest w podglad_blender.py (moduł Blendera, więc czytana z pliku)."""
    import numpy as np
    if "NEON" not in KRAINA:
        t = open(os.path.join(TU, "podglad_blender.py"), encoding="utf-8").read()
        KRAINA["NEON"] = tuple(zip(*ast.literal_eval(re.search(r"^NEON = (.+)$", t, re.M).group(1))))
    return {tuple(float(np.interp(int(b[2][i:i + 2], 16), *KRAINA["NEON"])) / 255 for i in (0, 2, 4)) for b in k["bryly"] if b[4] and b[3] < 0.02}


def arkusz(pliki, opisy, wyj, kol):
    from PIL import Image, ImageDraw
    ob = [Image.open(p).convert("RGB") if isinstance(p, str) else p for p in pliki]
    s, h = max(o.size[0] for o in ob), max(o.size[1] for o in ob)
    A = Image.new("RGB", (s * kol, h * math.ceil(len(ob) / kol)), (24, 20, 40))
    for i, o in enumerate(ob):
        A.paste(o, (s * (i % kol), h * (i // kol)))
        ImageDraw.Draw(A).text((s * (i % kol) + 6, h * (i // kol) + 2), opisy[i], fill=(255, 255, 255), stroke_width=2, stroke_fill=(30, 26, 60), font=czcionka(max(13, s // 42)))
    A.save(wyj, quality=88)
    print(wyj, A.size)


# ------------------------------------------------------------------------------------------------ przebieg
def chwile_domyslne(c):
    t0, wyp, hit = c["zdarzenie"], c.get("wypuszczenie"), c["trafienie"]
    if wyp is not None and wyp < hit - 0.05:
        w = [t0 + (wyp - t0) * u for u in (0.3, 0.65, 0.93)] + [wyp + (hit - wyp) * u for u in (0.12, 0.45, 0.85)]
    else:
        w = [t0 + (hit - t0) * u for u in (0.15, 0.35, 0.55, 0.75, 0.88, 0.97)]
    return w + [hit + u for u in (0.04, 0.1, 0.18, 0.3, 0.45, 0.65, 0.85, 1.1, 1.5, 1.9)]


def chwile_wlasne(tekst, c):
    w = []
    for x in tekst.split(","):
        x = x.strip()
        od = {"h": c["trafienie"], "w": c.get("wypuszczenie") or c["klip"]}.get(x[0], c["zdarzenie"])
        w.append(od + float(x[1:] if x[0] in "hw" else x))
    return sorted(w)


def podpis(k, c):
    for n, lit in (("trafienie", "trafienie"), ("wypuszczenie", "wylot")):
        if c.get(n) is not None and k["tau"] >= c[n] - 1e-3:
            return "%s +%.2f" % (lit, k["tau"] - c[n])
    return "start +%.2f" % (k["tau"] - c["zdarzenie"])


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("wpis")
    ap.add_argument("--wyj")
    ap.add_argument("--chwile")
    ap.add_argument("--kadr")
    ap.add_argument("--tempo", type=int, default=1)
    ap.add_argument("--bron")
    ap.add_argument("--pasywki", default="")
    ap.add_argument("--arena")
    ap.add_argument("--kol", type=int)
    for n in ("licz", "duze", "bezui", "film", "ziarna", "pusto"):
        ap.add_argument("--" + n, action="store_true")
    a = ap.parse_args()
    if a.ziarna:
        return ziarna(a.wpis)
    p = a.wpis.split(":")
    kto = p[5] if len(p) > 5 else "gracz"
    wyj = a.wyj or os.path.join(tempfile.gettempdir(), "podglad_%s_%s.jpg" % (p[1] if kto == "wrog" else p[0], p[4].strip("@")))
    czas = time.time()
    w = W.Walka(p[0], p[1], int(p[2]), int(p[3]), walka=walka(p), tempo=a.tempo, bron=a.bron, pasywki=[x for x in a.pasywki.split(",") if x])
    a.arena = a.arena or KRAINA.get(p[1], "las")
    nr, z = w.zdarzenie(p[4], kto)
    if not nr:
        raise SystemExit("w tej walce nie ma „%s” (%s) — znajdź ziarno: --ziarna" % (p[4], kto))
    c = w.czasy(nr)
    print("%s, krytyk %s | styl %s, scenka %s, klip ×%.2f | start 0, wylot %s, trafienie %.2f, koniec %.2f s" % (
        z["typ"], "tak" if z["krytyk"] else "nie", c["styl"], c["scenka"] or "—", c["predkosc"] or 1, "%.2f" % (c["wypuszczenie"] - c["zdarzenie"]) if "wypuszczenie" in c else "—",
        c["trafienie"] - c["zdarzenie"], c["koniec"] - c["zdarzenie"]))
    if c["brak_scenki"]:
        print("UWAGA: nie ma scenki „%s” (literówka albo błąd w pliku Scenka…, patrz ostrzeżenia) — gra stary efekt" % c["scenka"])
    ch = chwile_wlasne(a.chwile, c) if a.chwile else chwile_domyslne(c)
    od, do_ = min(ch[0], c["zdarzenie"]) - 0.02, max(ch[-1], c["trafienie"] + 1.6)
    klatki = w.zagraj(od, do_, chwile=None if a.film else ch)
    szczyt = max(klatki, key=lambda k: k["ile"])
    print("brył naraz: najwięcej %d z %d (%s) | co 0,1 s: %s" % (szczyt["ile"], BRYL_NA_SZCZYCIE, podpis(szczyt, c), " ".join(str(k["ile"]) for k in klatki[::3])))
    if szczyt["ile"] > BRYL_NA_SZCZYCIE:
        print("UWAGA: ponad limit — rozłóż pojawianie w czasie albo zabierz część brył")
    for o in w.s.ostrzezenia[:8]:
        print("OSTRZEŻENIE z kodu gry:", o[:300])
    if a.licz:
        w.zamknij()
        return None
    wyb = klatki[::1 if a.duze else 2] if a.film else [k for k in klatki if k["wybrana"]]
    roz, granice = [1280, 596] if a.duze else [960, 448] if a.film else [640, 298], lambda _k: None
    if a.kadr:
        roz = [2560, 1192]
        if a.kadr in ("cel", "atakujacy"):
            st = {"atakujacy": kto, "cel": z["cel"]}[a.kadr]
            stale = [okno_postaci(k, w, st) for k in wyb]
            granice = lambda k: next(g for q, g in zip(wyb, stale) if q is k)
        else:
            g = [float(x) for x in a.kadr.split(",")]
            granice = lambda _k: g
    tmp, pl = blender(w, wyb, a, roz, 4 if a.film else 6, granice)
    w.zamknij()
    try:
        from PIL import Image
        ob = [jak_w_grze(Image.open(x).convert("RGB"), barwy_neonu(k), 1 / max(0.05, (g or (0, 0, 1, 1))[2] - (g or (0, 0, 1, 1))[0])) for x, k, g in zip(pl, wyb, map(granice, wyb))]
        if not a.bezui and not a.kadr:
            ob = [naloz_ui(o, k) for o, k in zip(ob, wyb)]
        if a.film:
            from swiat.lodowiec_potwory import podglad_klipu as pk
            for o, x in zip(ob, pl):
                o.save(x, quality=93)
            pk.zloz_film(pl, [""] * len(pl), os.path.splitext(wyj)[0] + ".mp4", fps=30 if a.duze else 15, crf=20)
        else:
            if a.kadr:
                s = 700 if a.duze else 480
                ob = [o.resize((s, round(o.size[1] * s / o.size[0])), Image.LANCZOS) for o in ob]
            arkusz(ob, ["%s | %d brył | %s" % (podpis(k, c), k["ile"], k["ujecie"]) for k in wyb], wyj, a.kol or (2 if a.duze and not a.kadr else 4))
        del ob
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("razem %.0f s" % (time.time() - czas))
    return None


if __name__ == "__main__":
    main()
