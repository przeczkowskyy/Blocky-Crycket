#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plansza klipów petów: dla każdej pary pet:klip pasek 8 klatek ze Studio (Edit), sklejone w jeden obraz.

    python -B swiat/pety_proba/plansza_klipow.py plik.jpg zoledziak:psota lisciolis:psota ...
"""
import io
import os
import subprocess
import sys

from PIL import Image

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
    sys.path.insert(0, _s)
from cel_studio import wybierz_studio  # noqa: E402
from studio_mcp import StudioMCP  # noqa: E402


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cel, pary = sys.argv[1], sys.argv[2:]
    paski = []
    for i, para in enumerate(pary):
        subprocess.run([sys.executable, "-B", os.path.join(TU, "podglad_candy.py"), "--pasek", para, "--obrot", "15"],
                       check=True, stdout=subprocess.DEVNULL)
        with StudioMCP() as s:
            s.studios(wait=15)
            sid = wybierz_studio(s, None)
            r = s.call("screen_capture", {"studio_id": sid, "datamodel_type": "Edit", "capture_id": "Plansza_%d" % i,
                                          "camera_position": [1400, 306, -486], "look_at_position": [1400, 302.5, -466]})
        im = Image.open(io.BytesIO(r["images"][0]["data"] if isinstance(r["images"][0], dict) else r["images"][0])).convert("RGB")
        w, h = im.size
        paski.append(im.crop((int(w * 0.10), int(h * 0.33), int(w * 0.90), int(h * 0.62))))
        print(para)
    w, h = paski[0].size
    o = Image.new("RGB", (w, h * len(paski)))
    for i, p in enumerate(paski):
        o.paste(p, (0, i * h))
    o.save(cel, quality=88)


if __name__ == "__main__":
    main()
