#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Skleja nagrania z tools/studio/film_walk_krain.py w ciągłe filmy: jeden na krainę i jeden z otwarciami bram.

    python -B tools/studio/film_walk_sklej.py <folder z nagraniami> las|bagno|dzungla|pustynia|gory|bramy [--szer 1600] [--mb 28]

Chwile z JSON-a (ms klienta) przelicza na czas w pliku od KOŃCA nagrania: „do” jest zapisywane tuż przed zatrzymaniem.
Każda walka dostaje podpis (kraina, numer, nazwa, poziom); kawałki jednej walki łączą się bez podpisu i bez przenikania.
Wynik: <folder>/gotowe/<nazwa>.mp4 (H.264, dźwięk AAC). Wymaga ffmpeg.
"""
import argparse
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(REPO, "assets", "fonts", "LuckiestGuy-Regular.ttf")
OPOZNIENIE = 0.05       # od odczytu „do” do prawdziwego końca nagrania

NAZWY = {
    "las": ("FOREST", ["s1", "m1", "w1", "t1", "straznik"]),
    "bagno": ("SWAMP", ["r1", "b1", "k1", "t1", "straznik"]),
    "dzungla": ("JUNGLE", ["z1", "g1", "o1", "t1", "straznik"]),
    "pustynia": ("DESERT", ["sr1", "sw1", "ts1", "t1", "straznik"]),
    "gory": ("PEAKS - TEST", ["baran_dzwonnik", "swistak_skalnik", "orzel_wichroskrzydly", "yeti_szronobrody", "kamienny_pasterz"]),
}
POTWORY = {
    "lesny_slime": "Forest Slime", "muchomornik": "Shroomling", "cierniowy_wilk": "Thorn Wolf", "lesny_troll": "Forest Troll",
    "straznik_lasu": "Grove Guardian", "rechotek": "Croaker", "bulgotnik": "Bubbler", "klodoklap": "Log Snapper",
    "ropucha_z_chatka": "Hut Toad", "straznik_topieli": "Mire Guardian", "zwijogon": "Curltail", "gebokwiat": "Chomp Flower",
    "kokosowy_silacz": "Coconut Brute", "pancernik_ruin": "Ruin Armadillo", "waz_stu_lian": "Vine Serpent",
    "skarabeusz_kulacz": "Scarab Roller", "piaskowir": "Sandwhirl", "skorpion_cierniogon": "Thorntail Scorpion",
    "kamienny_sfinks": "Sandstone Sphinx", "straznik_klepsydry": "Hourglass Guardian", "baran_dzwonnik": "Bellhorn Ram",
    "swistak_skalnik": "Cragtooth Marmot", "orzel_wichroskrzydly": "Galewing Eagle", "yeti_szronobrody": "Rimebeard Yeti",
    "kamienny_pasterz": "Stone Shepherd",
}
BRAMY = [("krol", "GATE 1: FOREST"), ("las", "GATE 2: SWAMP"), ("bagno", "GATE 3: JUNGLE"), ("dzungla", "GATE 4: DESERT")]


def ff(*a):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y"] + list(a), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("ffmpeg: " + r.stderr[-1500:])


def dlugosc(plik):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", plik],
                                capture_output=True, text=True).stdout.strip())


def dane(folder, kraina):
    with open(os.path.join(folder, kraina + ".json"), encoding="utf-8") as f:
        return json.load(f)


def tekst(s):
    return s.replace("\\", "").replace(":", "\\:").replace("'", "").replace("%", "\\%")


def podpis(wej, gora, dol, szer, sek):
    """Dwie linie w lewym dolnym rogu, przez pierwsze sekundy ujęcia."""
    f = FONT.replace("\\", "/").replace(":", "\\:")
    wsp = "fontfile='%s':fontcolor=white:borderw=%d:bordercolor=0x14142a:enable='lt(t,%.1f)'" % (f, max(3, szer // 400), sek)
    return ("%sdrawtext=text='%s':x=w*0.025:y=h*0.80:fontsize=%d:%s,drawtext=text='%s':x=w*0.025:y=h*0.80+%d:fontsize=%d:%s"
            % (wej, tekst(gora), szer // 58, wsp, tekst(dol), szer // 45, szer // 34, wsp))


def ujecia(folder, kraina, strefa, do_etapu=None):
    """[(plik, start, koniec)] w sekundach pliku."""
    d = dane(folder, kraina).get(strefa)
    if not d:
        return None, []
    w = []
    for k in d["kawalki"]:
        p = os.path.join(folder, k["plik"])
        dl = dlugosc(p)
        do = k["do"]
        a = max(0.0, dl - (do + OPOZNIENIE * 1000 - k["od"]) / 1000)
        b = dl
        if do_etapu:
            b = min(dl, dl - (do + OPOZNIENIE * 1000 - do_etapu) / 1000)
        w.append((p, a, b))
    return d, w


def sklej(folder, nazwa, lista, szer, mb):
    """lista: [(plik, a, b, (góra, dół) | None)]"""
    wys = int(round(szer * 1120 / 2544 / 2)) * 2
    wej, fil, lacz = [], [], ""
    for i, (p, a, b, pod) in enumerate(lista):
        wej += ["-ss", "%.3f" % a, "-t", "%.3f" % (b - a), "-i", p]
        v = "[%d:v]setpts=PTS-STARTPTS,fps=30,scale=%d:%d:flags=lanczos,setsar=1" % (i, szer, wys)
        if pod:
            v = podpis(v + ",", pod[0], pod[1], szer, 4.0)
        fil.append(v + "[v%d]" % i)
        fil.append("[%d:a]asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.04,afade=t=out:st=%.3f:d=0.04,apad,atrim=0:%.3f[a%d]"
                   % (i, max(0, b - a - 0.05), b - a, i))
        lacz += "[v%d][a%d]" % (i, i)
    fil.append(lacz + "concat=n=%d:v=1:a=1[v][a]" % len(lista))
    czas = sum(b - a for _, a, b, _ in lista)
    kbps = min(9000, int(mb * 8192 / czas) - 140)
    cel = os.path.join(folder, "gotowe", nazwa + ".mp4")
    os.makedirs(os.path.dirname(cel), exist_ok=True)
    opis = os.path.join(folder, "gotowe", nazwa + "_filtr.txt")
    with open(opis, "w", encoding="utf-8") as f:
        f.write(";\n".join(fil))
    ff(*wej, "-/filter_complex", opis, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
       "-maxrate", "%dk" % kbps, "-bufsize", "%dk" % (kbps * 2), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
       "-movflags", "+faststart", cel)
    os.remove(opis)
    print("%s: %.0f s, %.1f MB, %d ujęć" % (nazwa, czas, os.path.getsize(cel) / 1e6, len(lista)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folder")
    ap.add_argument("co", choices=list(NAZWY) + ["bramy"])
    ap.add_argument("--szer", type=int, default=1600)
    ap.add_argument("--mb", type=float, default=28)
    a = ap.parse_args()
    lista = []
    if a.co == "bramy":
        for kraina, tytul in BRAMY:
            for czesc in ("brama", "przelot"):
                d = dane(a.folder, kraina).get(czesc)
                if not d or (czesc == "przelot" and dane(a.folder, kraina)["brama"].get("cala")):
                    continue
                koniec = None
                if czesc == "brama" and not d.get("cala"):      # przelot jest z osobnego nagrania
                    koniec = next((ms for e, ms in d["etapy"] if e.split(":")[-1] == "przelot"), None)
                _, u = ujecia(a.folder, kraina, czesc, koniec)
                for i, (p, x, y) in enumerate(u):
                    lista.append((p, x, y, ("NEW REGION", tytul) if i == 0 and czesc == "brama" else None))
        nazwa = "bramy_wszystkie"
    else:
        tyt, strefy = NAZWY[a.co]
        for nr, s in enumerate(strefy, 1):
            d, u = ujecia(a.folder, a.co, s)
            if not u:
                print("BRAK nagrania:", s)
                continue
            naz = POTWORY.get(d["gatunek"], d["gatunek"].replace("_", " ").title())
            dol = naz + (" LV %s" % d["poziom"] if d.get("poziom") else "")
            for i, (p, x, y) in enumerate(u):
                lista.append((p, x, y, ("%s  %d/%d" % (tyt, nr, len(strefy)), dol) if i == 0 else None))
        nazwa = "walki_" + a.co
    sklej(a.folder, nazwa, lista, a.szer, a.mb)
    return 0


if __name__ == "__main__":
    sys.exit(main())
