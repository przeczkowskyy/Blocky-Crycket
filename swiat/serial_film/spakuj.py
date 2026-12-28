"""Pakuje klatki skończonego odcinka (PNG) do prawie bezstratnego wideo, żeby odzyskać miejsce na dysku, i rozpakowuje je z powrotem.

  python -B swiat/serial_film/spakuj.py <katalog klatek> [--usun] [--tylko 1,2] [--jakosc 6] [--prog 44]
  python -B swiat/serial_film/spakuj.py <katalog klatek> --rozpakuj [--tylko 1,2]

Folder uNN (0001.png, 0002.png …) zamienia się w plik uNN.mkv obok niego: H.264 w RGB, bez gubienia koloru. Potem każda klatka wideo jest porównana
z oryginałem. PNG znikają tylko z `--usun` i tylko wtedy, gdy liczba klatek się zgadza, a najgorsza klatka ma co najmniej `--prog` dB
(od ok. 40 dB różnicy nie widać). Folder z dziurą w numerach zostaje nietknięty. `--rozpakuj` odtwarza brakujące PNG, gdyby odcinek trzeba było
zmontować od nowa; istniejących nie nadpisuje."""
import argparse
import os
import re
import subprocess
import sys

NISKI = 0x00004000 if os.name == "nt" else 0                                                 # niższy priorytet: komputer ma zostać używalny


def ff(*a, tekst=False):
    w = subprocess.run(["ffmpeg", "-v", "error", "-y", *a], capture_output=True, text=True, creationflags=NISKI)
    if w.returncode:
        sys.exit("ffmpeg: " + w.stderr.strip()[-400:])
    return w.stdout if tekst else None


def numery(fol):
    return sorted(int(p[:-4]) for p in os.listdir(fol) if re.fullmatch(r"\d{4}\.png", p)) if os.path.isdir(fol) else []


def spakuj(kat, u, o):
    fol, wid = os.path.join(kat, u), os.path.join(kat, u + ".mkv")
    nr = numery(fol)
    if not nr:
        return print(u, "brak klatek PNG, pomijam")
    if nr != list(range(nr[0], nr[0] + len(nr))) or nr[0] != 1:
        return print(u, "dziura w numerach, zostaje bez zmian")
    wzor = os.path.join(fol, "%04d.png")
    mb = sum(os.path.getsize(os.path.join(fol, "%04d.png" % i)) for i in nr) / 1e6
    ff("-framerate", "24", "-start_number", "1", "-i", wzor, "-c:v", "libx264rgb", "-preset", "medium", "-crf", str(o.jakosc), "-pix_fmt", "rgb24", "-threads", str(o.watki), wid)
    st = ff("-i", wid, "-framerate", "24", "-start_number", "1", "-i", wzor, "-lavfi",
            "[0:v]settb=1/24,setpts=N,format=gbrp[a];[1:v]settb=1/24,setpts=N,format=gbrp[b];[a][b]psnr=stats_file=-", "-f", "null", "-", tekst=True)
    db = [999.0 if x == "inf" else float(x) for x in re.findall(r"psnr_avg:(\S+)", st)]
    po = os.path.getsize(wid) / 1e6
    ok = len(db) == len(nr) and min(db) >= o.prog
    print("%s %d klatek, %.0f MB -> %.0f MB, najgorsza klatka %.1f dB, srednio %.1f dB: %s" % (u, len(nr), mb, po, min(db or [0]), sum(db) / max(1, len(db)), "zgadza sie" if ok else "NIE ZGADZA SIE (%d klatek w wideo)" % len(db)), flush=True)
    if ok and o.usun:
        for i in nr:
            os.remove(os.path.join(fol, "%04d.png" % i))
        if not os.listdir(fol):
            os.rmdir(fol)
    return mb - po if ok and o.usun else 0


def rozpakuj(kat, u, o):
    fol, wid = os.path.join(kat, u), os.path.join(kat, u + ".mkv")
    if not os.path.exists(wid):
        return print(u, "nie ma pliku wideo, pomijam")
    if numery(fol):
        return print(u, "sa juz klatki PNG, nie nadpisuje")
    os.makedirs(fol, exist_ok=True)
    ff("-i", wid, "-start_number", "1", "-pix_fmt", "rgb24", "-threads", str(o.watki), os.path.join(fol, "%04d.png"))
    print(u, "odtworzone", len(numery(fol)), "klatek", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("katalog")
    p.add_argument("--usun", action="store_true")
    p.add_argument("--rozpakuj", action="store_true")
    p.add_argument("--tylko", default="")
    p.add_argument("--jakosc", type=int, default=6)
    p.add_argument("--prog", type=float, default=44.0)
    p.add_argument("--watki", type=int, default=3)
    o = p.parse_args()
    lista = ["u%02d" % int(x) for x in o.tylko.split(",") if x] or sorted({x[:3] for x in os.listdir(o.katalog) if re.match(r"u\d\d(\.mkv)?$", x)})
    zysk = [(rozpakuj if o.rozpakuj else spakuj)(o.katalog, u, o) or 0 for u in lista]
    if not o.rozpakuj:
        print("odzyskane: %.1f GB" % (sum(zysk) / 1000))
