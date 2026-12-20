# -*- coding: utf-8 -*-
"""Filmy i arkusze klatek klipów potworów Gór (Blender bez okna).

    python -B swiat/gory_potwory/podglad_klipu.py <id> <folder_wyników> <klip>[,<klip>…]|wszystkie [szerokość]
    python -B swiat/gory_potwory/podglad_klipu.py <id> <folder_wyników> --zloz      # arkusz wszystkich klipów + film do podglad/

`--zloz` skleja gotowe wyniki: <folder>/<id>_arkusz.jpg (wszystkie klipy, po 8 klatek) i podglad/klipy_<id>.mp4.
"""
import importlib
import os
import subprocess
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, REPO)
from swiat.postacie.biblioteka import podglad_postaci as pp  # noqa: E402

pp.SKRYPT = os.path.join(REPO, "swiat", "pustynia_potwory", "blender_gladkie.py")


def nazwy(mid):
    os.environ.pop("GORY_KLIP", None)
    return [k.nazwa for k in importlib.import_module("swiat.gory_potwory." + mid).zbuduj().klipy]


def zloz(mid, wyj):
    from PIL import Image, ImageDraw
    kl = [k for k in nazwy(mid) if os.path.exists(os.path.join(wyj, "%s_%s_klatki.jpg" % (mid, k)))]
    obr = [Image.open(os.path.join(wyj, "%s_%s_klatki.jpg" % (mid, k))).convert("RGB") for k in kl]
    W = 1500
    obr = [o.resize((W, int(o.height * W / o.width))) for o in obr]
    S = Image.new("RGB", (W, sum(o.height + 26 for o in obr)), (255, 246, 226))
    d, y = ImageDraw.Draw(S), 0
    for k, o in zip(kl, obr):
        d.text((8, y + 4), "%s · %s" % (mid, k), fill=(40, 30, 60))
        S.paste(o, (0, y + 26))
        y += o.height + 26
    S.save(os.path.join(wyj, mid + "_arkusz.jpg"), quality=85)
    lista = os.path.join(wyj, mid + "_lista.txt")
    with open(lista, "w", encoding="utf-8") as f:
        for k in kl:
            f.write("file '%s'\n" % os.path.join(wyj, "%s_%s.mp4" % (mid, k)).replace("\\", "/"))
    film = os.path.join(TU, "podglad", "klipy_%s.mp4" % mid)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-vf", "scale=480:-2", "-c:v", "libx264",
                    "-crf", "30", "-pix_fmt", "yuv420p", film], check=True)
    print(os.path.join(wyj, mid + "_arkusz.jpg"))
    print(film, os.path.getsize(film) // 1024, "KB")


def main():
    mid, wyj, co = sys.argv[1], sys.argv[2], sys.argv[3]
    if co == "--zloz":
        return zloz(mid, wyj)
    szer = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4].isdigit() else "420"
    for k in (nazwy(mid) if co == "wszystkie" else co.split(",")):
        os.environ["GORY_KLIP"] = k                                 # kadr liczony tylko z tego klipu
        sys.argv = ["podglad_postaci.py", "--modul", os.path.join(TU, mid + ".py"), "--wyj", wyj, "--klip", k, "--szer", szer]
        pp.main()


if __name__ == "__main__":
    main()
