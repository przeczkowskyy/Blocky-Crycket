#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Składa odcinek serii „Day N of turning you into a cat” z nagranych scenek (nagraj.py), napisów i ścieżki dźwiękowej.

    python -B swiat/seria_kot/montuj.py swiat/seria_kot/dni/dzien1.json [--bez-dzwieku] [--tylko-dzwiek]

Wejście: %LOCALAPPDATA%/BlockyCrycket/marketing/ujecia/<folder>/uNN.mp4 (1080 × 1920, 30 kl./s).
Wyjście: %LOCALAPPDATA%/BlockyCrycket/marketing/gotowe/<folder>.mp4, okładka i arkusz klatek do obejrzenia.
Plan dnia (JSON): `tytul` (dwa wiersze przez cały film), `ujecia` {n, czas}, `napisy` {u, od, do, tekst} i `dzwieki`
{plik, u, t, …} — chwile liczone od początku ujęcia `u` (jego miejsce w filmie, od 1), więc zmiana długości scenki nie rozsuwa dźwięku.
`plik` z „@” na początku = plik z repozytorium (muzyka i dźwięki gry). Reszta pól jak w tools/marketing/sciezka.py.
Napis stoi w polu, którego nie zasłania interfejs TikToka (dół od ok. y = 1440 i prawy brzeg zostają puste).
"""
import argparse
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
BAZA = os.path.join(os.environ["LOCALAPPDATA"], "BlockyCrycket", "marketing")
CNW = 0x08000000 if os.name == "nt" else 0
W, H, FPS = 1080, 1920, 30
CZC, EMO = r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\seguiemj.ttf"


def ff(*a):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *a], capture_output=True, creationflags=CNW)
    if r.returncode:
        raise SystemExit("ffmpeg: " + r.stderr.decode("utf-8", "replace")[-700:])


def emoji(z):
    return ord(z) >= 0x2600 and z not in "→←↑↓" or ord(z) in (0xFE0F, 0x200D)


def kawalki(tekst):
    """Dzieli wiersz na kawałki zwykłe i emoji (inna czcionka)."""
    out = []
    for z in tekst:
        e = emoji(z)
        if out and out[-1][1] == e:
            out[-1][0] += z
        else:
            out.append([z, e])
    return out


def wiersz(tekst, rozmiar, obrys=None):
    """Wiersz tekstu z obrysem i kolorowymi emoji → obraz RGBA przycięty do treści (z marginesem)."""
    o = obrys if obrys is not None else max(4, round(rozmiar * 0.075))
    f, fe = ImageFont.truetype(CZC, rozmiar), ImageFont.truetype(EMO, int(rozmiar * 0.92))
    im = Image.new("RGBA", (W * 2, rozmiar * 2 + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x, y = 40, 20 + int(rozmiar * 1.25)
    for t, e in kawalki(tekst):
        if e:
            d.text((x, y - int(rozmiar * 0.03)), t, font=fe, embedded_color=True, anchor="ls")
            x += d.textlength(t, font=fe)
        else:
            d.text((x, y), t, font=f, fill=(255, 255, 255, 255), stroke_width=o, stroke_fill=(0, 0, 0, 255), anchor="ls")
            x += d.textlength(t, font=f)
    return im.crop((40 - o - 2, 0, int(x) + o + 4, im.height))


def napis(wiersze, rozmiar, y, max_szer=1000, x=W // 2, tlo=False):
    """Wiersze wyśrodkowane na `x`, od linii pisma `y`; za szeroki wiersz dostaje mniejszą czcionkę. `tlo` = ciemna plakietka."""
    pl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    r = rozmiar
    while max(wiersz(t, r).width for t in wiersze) > max_szer and r > 30:
        r -= 2
    for i, t in enumerate(wiersze):
        w = wiersz(t, r)
        lewy, pismo = max(0, min(W - w.width, x - w.width // 2)), int(y + i * r * 1.2)
        if tlo:
            ImageDraw.Draw(pl).rounded_rectangle((lewy - r * .28, pismo - r * 1.02, lewy + w.width + r * .28, pismo + r * .36), r * .34, fill=(14, 14, 20, 205))
        pl.alpha_composite(w, (lewy, int(pismo - 20 - r * 1.25)))
    return pl, r


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--bez-dzwieku", action="store_true")
    ap.add_argument("--tylko-dzwiek", action="store_true")
    a = ap.parse_args()
    p = json.load(open(a.plan, encoding="utf-8"))
    fol = p["folder"]
    pocz, t = [], 0.0
    for u in p["ujecia"]:
        pocz.append(t)
        t += u["czas"]
    calosc = round(t, 3)
    rob = os.path.join(BAZA, "ujecia", fol)
    os.makedirs(rob, exist_ok=True)
    os.makedirs(os.path.join(BAZA, "muzyka", fol), exist_ok=True)
    os.makedirs(os.path.join(BAZA, "gotowe"), exist_ok=True)
    dzw = os.path.join(BAZA, "muzyka", fol, "sciezka.wav")
    if not a.bez_dzwieku:
        sc = []
        for d in p["dzwieki"]:
            e = {k: v for k, v in d.items() if k not in ("u", "t")}
            e.setdefault("grupa", "efekty")
            baza = pocz[d["u"] - 1]
            e["start"] = [round(baza + x, 4) for x in d["t"]] if isinstance(d["t"], list) else round(baza + d["t"], 4)
            if e["plik"].startswith("@"):
                e["plik"] = os.path.join(REPO, *e["plik"][1:].split("/"))
            sc.append(e)
        plan = {"czas": calosc, "glosnosc_lufs": p.get("glosnosc_lufs", -14), "ciecia": [round(x, 3) for x in pocz],
                "sciezki": sc}
        pj = os.path.join(BAZA, "muzyka", fol, "plan.json")
        json.dump(plan, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        r = subprocess.run([sys.executable, "-B", os.path.join(REPO, "tools", "marketing", "sciezka.py"), pj, "--wyjscie", dzw,
                            "--stemy", "--wykres", os.path.join(BAZA, "muzyka", fol, "wykres.png")],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        print((r.stdout + r.stderr).strip()[-900:])
        if r.returncode:
            return r.returncode
    if a.tylko_dzwiek:
        return 0
    # napisy
    warstwy = []
    im, r = napis(p["tytul"] or [""], 76, 236)  # pusty tytuł = wszystkie napisy są w `napisy`
    im.save(os.path.join(rob, "n00.png"))
    # `tytul_do`: duży tytuł tylko na początku (dalej krótki tytuł wpisany w `napisy`, żeby nie zasłaniał postaci)
    warstwy.append(("n00.png", 0, p.get("tytul_do", calosc)))
    print("tytuł: czcionka %d" % r)
    for i, n in enumerate(p["napisy"], 1):
        im, r = napis(n["tekst"].split("\n"), n.get("rozmiar", 62), n.get("y", 1390), x=n.get("x", W // 2), tlo=n.get("tlo", False))
        im.save(os.path.join(rob, "n%02d.png" % i))
        warstwy.append(("n%02d.png" % i, pocz[n["u"] - 1] + n["od"], pocz[n["u"] - 1] + n["do"]))
    # obraz: scenki jedna po drugiej, twarde cięcia
    wej, flt = [], []
    for i, u in enumerate(p["ujecia"]):
        wej += ["-i", os.path.join(rob, "u%02d.mp4" % u["n"])]
        # ujęcia są złożone z klatek JPEG (pełny zakres, macierz BT.601); telefony czytają pewnie tylko zwykły zakres i BT.709
        flt.append("[%d:v]trim=end_frame=%d,setpts=PTS-STARTPTS,fps=%d,scale=in_range=pc:out_range=tv:"
                   "in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v%d]" % (i, round(u["czas"] * FPS), FPS, i))
    n = len(p["ujecia"])
    flt.append("".join("[v%d]" % i for i in range(n)) + "concat=n=%d:v=1:a=0,eq=saturation=1.05:contrast=1.03[o0]" % n)
    for j, (pl, od, do) in enumerate(warstwy):
        wej += ["-i", os.path.join(rob, pl)]
        flt.append("[o%d][%d:v]overlay=0:0:enable='between(t,%.4f,%.4f)'[o%d]" % (j, n + j, od - 0.001, do - 0.002, j + 1))
    wyj = os.path.join(BAZA, "gotowe", fol + ".mp4")
    args = [*wej]
    if not a.bez_dzwieku or os.path.exists(dzw):
        args += ["-i", dzw]
        mapa = ["-map", "[o%d]" % len(warstwy), "-map", "%d:a" % (n + len(warstwy)), "-c:a", "aac", "-b:a", "256k", "-ar", "48000"]
    else:
        mapa = ["-map", "[o%d]" % len(warstwy)]
    ff(*args, "-filter_complex", ";".join(flt), *mapa, "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "12M",
       "-bufsize", "24M", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
       "-r", str(FPS), "-t", "%.3f" % calosc, "-movflags", "+faststart", wyj)
    print("gotowe: %s (%.1f s, %.1f MB)" % (wyj, calosc, os.path.getsize(wyj) / 1e6))
    # okładka: czysta klatka scenki i większy tytuł niżej (siatka profilu ucina górę i dół kadru do 3:4)
    ok = p.get("okladka")
    if ok:
        kl0 = os.path.join(rob, "okladka_klatka.png")
        ff("-ss", "%.3f" % ok["t"], "-i", os.path.join(rob, "u%02d.mp4" % ok.get("n") or p["ujecia"][ok["u"] - 1]["n"]), "-frames:v", "1",
           "-vf", "eq=saturation=1.08:contrast=1.04", kl0)
        obr = Image.open(kl0).convert("RGBA").resize((W, H), Image.LANCZOS)
        im, r = napis(ok["tekst"], ok.get("rozmiar", 120), ok.get("y", 480), 980)
        obr.alpha_composite(im)
        obr.convert("RGB").save(os.path.join(BAZA, "gotowe", fol + "_okladka.jpg"), quality=93)
        print("okładka: czcionka %d" % r)
    # arkusz klatek: 4 na ujęcie
    ark = os.path.join(rob, "arkusz.jpg")
    chw = [b + u["czas"] * f for b, u in zip(pocz, p["ujecia"]) for f in (0.06, 0.36, 0.66, 0.96)]
    kl = "+".join("eq(n\\,%d)" % int(c * FPS) for c in chw)
    ff("-i", wyj, "-vf", "select='%s',scale=270:-2,tile=8x%d" % (kl, (len(chw) + 7) // 8), "-fps_mode", "vfr", "-frames:v", "1", "-q:v", "3", ark)
    print("arkusz:", ark)
    return 0


if __name__ == "__main__":
    sys.exit(main())
