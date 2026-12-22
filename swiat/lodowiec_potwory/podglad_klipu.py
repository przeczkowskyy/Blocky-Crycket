# -*- coding: utf-8 -*-
"""Arkusze i filmy klipów przeciwników Lodowca (Blender bez okna, jeden start na wszystkie modele).

    python -B swiat/lodowiec_potwory/podglad_klipu.py arkusz [id,id] [klip,klip]   # po 8 klatek z klipu → <TMP>/arkusz_<id>.jpg
    python -B swiat/lodowiec_potwory/podglad_klipu.py ziemia                       # czy nogi nie wchodzą pod lód i nie wiszą
    python -B swiat/lodowiec_potwory/podglad_klipu.py film [id,id]                 # wszystkie klipy → podglad/klipy_<id>.mp4
"""
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(TU)))
from swiat.lodowiec_potwory import render as rr  # noqa: E402

KIER = (0.75, 0.3, 1.0)
PODPISY = {"idle": "spoczynek", "ruch": "ruch", "atak": "atak", "trafienie": "dostaje cios", "unik": "unik", "upadek": "przegrywa", "wiwat": "wygrywa",
           "przebudzenie": "budzi się", "oddaje_klucz": "oddaje klucz (po walce)", "pekniecie": "pęka lód na grzbiecie"}
NAZWY_UM = {("omszala_zgraja", "umiejetnosc"): "Bowling", ("omszala_zgraja", "skupienie"): "Totem", ("zorzoskop", "umiejetnosc"): "Cold Flash", ("zorzoskop", "bariera"): "Aurora Veil",
            ("glazomlot", "miazdzacy_cios"): "Topple", ("glazomlot", "kamienna_skora"): "Tuck In", ("narwal_wiertlorog", "umiejetnosc"): "Breach", ("narwal_wiertlorog", "kwasny_plusk"): "Brine Spout",
            ("mamut_mrozokiel", "ogluszajace_uderzenie"): "Tusk Quake", ("mamut_mrozokiel", "lodowy_pocisk"): "Deep Breath", ("mamut_mrozokiel", "kamienna_skora"): "Refreeze"}


def uruchom(zad, czas=900):
    import glob
    pj = os.path.join(rr.TMP, "klatki.json")
    os.makedirs(rr.TMP, exist_ok=True)
    zad["wyj"] = rr.TMP
    with open(pj, "w", encoding="utf-8") as f:
        json.dump(zad, f)
    exe = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))[-1]
    blok = rr.zajmij_blender()
    try:
        r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(TU, "klatki_blender.py"), "--", pj], capture_output=True, timeout=czas)
    finally:
        rr.zwolnij_blender(blok)
    w = (r.stdout + r.stderr).decode("utf-8", "replace")
    print("\n".join(x for x in w.splitlines() if x.startswith("K |")))
    if r.returncode:
        raise SystemExit(w[-3000:])
    return [json.loads(x[3:]) for x in w.splitlines() if x.startswith("P |")]


STOPY = {"omszala_zgraja": ["Klab1", "Klab2", "Klab3"], "zorzoskop": ["Noga1", "Noga2", "Noga3", "Glowa"], "glazomlot": ["Noga", "Plyta"],
         "mamut_mrozokiel": ["NogaPL", "NogaPP", "NogaTL", "NogaTP", "KielL", "KielP", "Traba2", "Cialo"]}


def ziemia(ids):
    """Kontrola podłoża: najniższy punkt nóg w każdej 3. klatce. Wypisuje tylko klipy, w których coś wchodzi pod lód albo wszystko wisi."""
    mod = []
    for mid in ids:
        if mid in STOPY:                                             # narwal z założenia pływa pod lodem
            d = rr.model(mid)
            mod.append({"d": d, "ujecia": [{"klip": k["n"], "klatki": list(range(0, int(k["dlugosc"]) + 1, 3)), "pomiar": STOPY[mid]} for k in d["klipy"]]})
    for w in uruchom({"modele": mod}):
        dno = [min(r) for r in w["y"]]
        opis = []
        for i, k in enumerate(w["kosci"]):
            kol = [r[i] for r in w["y"]]
            if min(kol) < -0.5:
                opis.append("%s pod lodem %.2f (kl. %d)" % (k, min(kol), w["klatki"][kol.index(min(kol))]))
        print("%-18s %-22s najniżej %.2f…%.2f %s" % (w["id"], w["klip"], min(dno), max(dno), "; ".join(opis)))


def podpis(mid, kl):
    return NAZWY_UM.get((mid, kl)) or PODPISY.get(kl, kl)


def czcionka(r):
    from PIL import ImageFont
    for n in ("segoeuib.ttf", "arialbd.ttf"):
        try:
            return ImageFont.truetype(n, r)
        except OSError:
            pass
    return ImageFont.load_default()


def zloz_film(pliki, podpisy, wyj, fps=30, crf=27, szer=None):
    """Klatki JPG z podpisem w rogu → mp4. `podpisy` ma tyle pozycji co `pliki`."""
    from PIL import Image, ImageDraw
    p0 = Image.open(pliki[0])
    w, h = p0.size
    cz = czcionka(max(13, h // 20))
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (w, h), "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", str(crf),
                           "-pix_fmt", "yuv420p", "-movflags", "+faststart", wyj], stdin=subprocess.PIPE)
    for pl, t in zip(pliki, podpisy):
        o = Image.open(pl).convert("RGB")
        d = ImageDraw.Draw(o)
        d.text((12, 8), t, fill=(255, 255, 255), font=cz, stroke_width=3, stroke_fill=(32, 28, 60))
        pr.stdin.write(o.tobytes())
    pr.stdin.close()
    if pr.wait():
        raise SystemExit("ffmpeg nie zapisał filmu")
    print(wyj, os.path.getsize(wyj) // 1024, "KB")


def main():
    from PIL import Image, ImageDraw
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    tryb = sys.argv[1] if len(sys.argv) > 1 else "arkusz"
    ids = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] != "-" else rr.IDS
    if tryb == "wymiary":
        for w in uruchom({"modele": [{"d": rr.model(m), "ujecia": [{"klip": "idle", "klatki": [0], "pomiar": ["x"], "wymiary": 1}]} for m in ids]}):
            if "wym" in w:
                print(w["id"], w["wym"])
        return None
    if tryb == "ziemia":
        return ziemia(ids)
    tylko = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    R = 230 if tryb == "arkusz" else 400
    modele, plan = [], {}
    for mid in ids:
        d = rr.model(mid)
        uj = []
        for kl in d["klipy"]:
            if tylko and kl["n"] not in tylko:
                continue
            n = int(kl["dlugosc"])
            kl_ = ([round(n * i / (8 if kl["petla"] else 7)) for i in range(8)] if tryb == "arkusz" else list(range(n)) * (2 if kl["petla"] and n < 70 else 1) + ([] if kl["petla"] else [n] * 9))
            uj.append({"klip": kl["n"], "klatki": kl_, "plik": "k_%s_%s_%%03d.jpg" % (mid, kl["n"]), "rozm": [R, R], "kier": KIER})
        modele.append({"d": d, "ujecia": uj})
        plan[mid] = uj
    uruchom({"modele": modele})
    for mid, uj in plan.items():
        if tryb == "arkusz":
            S = Image.new("RGB", (R * 8, (R + 20) * len(uj)), (255, 246, 226))
            dr = ImageDraw.Draw(S)
            for j, u in enumerate(uj):
                dr.text((6, j * (R + 20) + 2), "%s — %s" % (u["klip"], podpis(mid, u["klip"])), fill=(40, 30, 60), font=czcionka(14))
                for i, f in enumerate(u["klatki"]):
                    S.paste(Image.open(os.path.join(rr.TMP, u["plik"] % i)), (R * i, j * (R + 20) + 20))
                    dr.text((R * i + 4, j * (R + 20) + 22), str(f), fill=(255, 255, 255), font=czcionka(12))
            S.save(os.path.join(rr.TMP, "arkusz_%s.jpg" % mid), quality=84)
            print(os.path.join(rr.TMP, "arkusz_%s.jpg" % mid))
        else:
            pl = [os.path.join(rr.TMP, u["plik"] % i) for u in uj for i in range(len(u["klatki"]))]
            po = [podpis(mid, u["klip"]) for u in uj for _ in u["klatki"]]
            zloz_film(pl, po, os.path.join(TU, "podglad", "klipy_%s.mp4" % mid))


if __name__ == "__main__":
    main()
