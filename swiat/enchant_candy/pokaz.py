#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd scenki enchantu w stylu Candy Sky w Roblox Studio (tryb Edit, nic w grze się nie zmienia).

    python -B swiat/enchant_candy/pokaz.py kadry [--wyj <folder>] [--czasy 0.6,1.6,3.0,4.6]
        # dla każdego czasu: scenka.luau ustawia kadr, zrzut ekranu z kamery podglądu → JPG, na koniec plansza 2×2
    python -B swiat/enchant_candy/pokaz.py graj [--bron dzungla_ostrze_slonca]    # kamera na scenkę i odegranie całej scenki (ok. 5,6 s)
    python -B swiat/enchant_candy/pokaz.py film [--wyj <folder>] [--fps 12]    # klatki z Edit → film.mp4
    python -B swiat/enchant_candy/pokaz.py sprzataj

Wymaga zbudowanej scenografii: python tools/studio_buduj.py swiat/enchant_candy/czesci.json
Okno Studio musi być widoczne (w tle zrzut wychodzi czarny).
"""
import argparse
import os
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, os.path.join(REPO, "tools"))
from studio_mcp import StudioMCP, first_studio_id  # noqa: E402

SRODEK = (0.0, 400.0, 5600.0)
KAMERA = (0.6, 6.6, 9.6)            # to samo co KAMERA w scenka.luau
CEL = (0.2, 5.6, -1.5)
PODPISY = ("1. Zapowiedź", "2. Kanał", "3. Napięcie", "4. Rozbłysk")


def swiat(p):
    return [SRODEK[0] + p[0], SRODEK[1] + p[1], SRODEK[2] + p[2]]


BRON = ""  # id broni z ReplicatedStorage/BronieKlas (puste = kryształowy miecz z części)


def kod(tryb, t=0.0):
    with open(os.path.join(TU, "scenka.luau"), encoding="utf-8") as f:
        src = f.read()
    return src.replace("__TRYB__", tryb).replace("__T__", "%.3f" % t).replace("__BRON__", BRON)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("tryb", choices=["kadry", "graj", "sprzataj", "film"])
    ap.add_argument("--fps", type=int, default=12)
    ap.add_argument("--wyj", default=os.path.join(TU, "podglad"))
    ap.add_argument("--czasy", default="0.62,1.7,3.25,4.7")
    ap.add_argument("--bron", default="", help="id broni z gry, np. dzungla_ostrze_slonca (puste = kryształowy miecz)")
    a = ap.parse_args()
    global BRON
    BRON = a.bron
    with StudioMCP() as s:
        sid = first_studio_id(s)
        if not sid:
            sys.exit("Roblox Studio nie jest podłączone.")

        def luau(code):
            r = s.call("execute_luau", {"studio_id": sid, "datamodel_type": "Edit", "code": code}, timeout=120)
            if r["is_error"]:
                sys.exit("BŁĄD Studio: " + (r["text"] or "")[:600])
            return r["text"]

        if a.tryb == "sprzataj":
            print(luau('local k = workspace:FindFirstChild("EnchantCandyPodglad"); local s = k and k:FindFirstChild("Scenka");'
                       ' if s then s:Destroy() end; return "posprzątane"'))
            return
        if a.tryb == "graj":
            print(luau('local c = workspace.CurrentCamera; c.CameraType = Enum.CameraType.Fixed;'
                       ' c.CFrame = CFrame.lookAt(Vector3.new(%s), Vector3.new(%s)); return "kamera"'
                       % (",".join("%.2f" % v for v in swiat(KAMERA)), ",".join("%.2f" % v for v in swiat(CEL)))))
            print(luau(kod("graj")))
            return
        os.makedirs(a.wyj, exist_ok=True)
        from PIL import Image, ImageDraw, ImageFont
        if a.tryb == "film":  # klatka po klatce w Edit (scenka liczona z czasu), potem MP4 przez ffmpeg
            import shutil
            import subprocess
            kl = os.path.join(a.wyj, "klatki")
            shutil.rmtree(kl, ignore_errors=True)
            os.makedirs(kl)
            n = int(round(5.6 * a.fps)) + a.fps // 2
            for i in range(n):
                luau(kod("kadr", min(i / float(a.fps), 5.6)))
                # scenka stawia światła od nowa w każdej klatce — silnik przelicza je z opóźnieniem; bez pauzy
                # część klatek wychodziła ciemnoniebieska i film „mrugał” (Paweł 10.12)
                time.sleep(0.7)
                r = s.call("screen_capture", {"studio_id": sid, "capture_id": "film_%d" % i,
                                              "camera_position": swiat(KAMERA), "look_at_position": swiat(CEL)}, timeout=120)
                if r["is_error"] or not r["images"]:
                    sys.exit("BŁĄD zrzutu: " + (r["text"] or "brak obrazu")[:300])
                with open(os.path.join(kl, "k%04d.png" % i), "wb") as f:
                    f.write(r["images"][0])
                # zrzut Studio nie zawsze jest zwykłym PNG, którego ffmpeg czyta — przepis przez PIL na JPG
                Image.open(os.path.join(kl, "k%04d.png" % i)).convert("RGB").save(os.path.join(kl, "k%04d.jpg" % i), quality=92)
                if i == 0:  # okno Studio zasłonięte → czarna klatka; nie ma sensu nagrywać dalej
                    from PIL import ImageStat
                    if ImageStat.Stat(Image.open(os.path.join(kl, "k0000.png")).convert("L")).mean[0] < 40:
                        sys.exit("Czarna klatka: okno Studio musi być na wierzchu i niezasłonięte.")
                if i % 10 == 0:
                    print("  klatka %d/%d" % (i + 1, n), flush=True)
            ff = shutil.which("ffmpeg") or "ffmpeg"
            out = os.path.join(a.wyj, "film.mp4")
            subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", os.path.join(kl, "k%04d.jpg"),
                            "-vf", "scale=1280:-2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "26", "-r", "30", out], check=True)
            print("film:", out)
            return
        pliki = []
        for i, t in enumerate(float(x) for x in a.czasy.split(",")):
            print(luau(kod("kadr", t)))
            time.sleep(0.7)  # światła muszą się przeliczyć przed zrzutem
            r = s.call("screen_capture", {"studio_id": sid, "capture_id": "enchant_%d" % i,
                                          "camera_position": swiat(KAMERA), "look_at_position": swiat(CEL)}, timeout=120)
            if r["is_error"] or not r["images"]:
                sys.exit("BŁĄD zrzutu: " + (r["text"] or "brak obrazu")[:300])
            png = os.path.join(a.wyj, "kadr_%d.png" % (i + 1))
            with open(png, "wb") as f:
                f.write(r["images"][0])
            jpg = png[:-4] + ".jpg"
            Image.open(png).convert("RGB").save(jpg, quality=90)
            os.remove(png)
            pliki.append(jpg)
            print("  kadr %d (t=%.2f s) -> %s" % (i + 1, t, jpg))
        ims = [Image.open(p) for p in pliki]
        w, h = ims[0].size
        kol = 2
        rz = (len(ims) + 1) // 2
        ark = Image.new("RGB", (w * kol + 12 * (kol + 1), h * rz + 12 * (rz + 1)), (58, 24, 80))
        try:
            font = ImageFont.truetype("arialbd.ttf", 30)
        except OSError:
            font = ImageFont.load_default()
        d = ImageDraw.Draw(ark)
        for i, im in enumerate(ims):
            x, y = 12 + (i % kol) * (w + 12), 12 + (i // kol) * (h + 12)
            ark.paste(im, (x, y))
            if i < len(PODPISY):
                d.rounded_rectangle((x + 14, y + 14, x + 250, y + 62), 12, fill=(255, 255, 255))
                d.text((x + 28, y + 22), PODPISY[i], fill=(58, 24, 80), font=font)
        out = os.path.join(a.wyj, "plansza.jpg")
        ark.save(out, quality=88)
        print("plansza:", out)


if __name__ == "__main__":
    main()
