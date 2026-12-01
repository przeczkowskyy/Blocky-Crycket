#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nagranie rozgrywki z Roblox Studio do klipów marketingowych (obraz i dźwięk z widoku gracza w Play).

    python tools/marketing/nagraj.py --sekundy 20 --nazwa brama            # Studio już w Play (ktoś gra) — samo nagranie
    python tools/marketing/nagraj.py --sekundy 25 --nazwa wyklucie --play  # skrypt sam włącza i wyłącza Play
    python tools/marketing/nagraj.py ... --studio <studio_id>              # gdy otwartych okien Studio jest kilka

Plik ląduje w katalogu marketingu (`%LOCALAPPDATA%\\BlockyCrycket\\marketing\\nagrania\\RRRRMMDD-GGMM_<nazwa>.mp4`),
poza repozytorium. Dalej: scenariusz montażu (`tools/marketing/montaz.py`) i kolejka (`panel/narzedzia/marketing.py`).

Zasady: Studio jest wspólne (Team Create) — Play jest lokalny, ale nagrywaj tylko, gdy okno Studio nie jest zajęte
inną pracą (sprawdź `python panel/narzedzia/praca.py kolizje`). `--play` idzie przez tools/studio_mcp.py, czyli ze
znacznikiem próby (D-110): prawdziwy zapis postępu gracza nie jest czytany ani zmieniany.
Wzór: swiat/pet_arena/testy/demo_wideo.py (narzędzie MCP `video_capture`, widok Client).
"""
import argparse
import json
import os
import re
import shutil
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, TU)

from studio_mcp import StudioError, StudioMCP, first_studio_id  # noqa: E402
from montaz import katalog_marketingu, zbadaj  # noqa: E402


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Nagranie rozgrywki z Roblox Studio (video_capture) do klipów.")
    ap.add_argument("--sekundy", type=float, default=20.0)
    ap.add_argument("--nazwa", required=True, help="krótka nazwa sceny, np. brama, wyklucie, straznik")
    ap.add_argument("--studio", default=None, help="studio_id (domyślnie pierwsze okno z otwartym miejscem)")
    ap.add_argument("--play", action="store_true", help="włącz Play przed nagraniem i wyłącz po nim")
    a = ap.parse_args()
    nazwa = re.sub(r"[^\w-]", "_", a.nazwa, flags=re.UNICODE)[:40] or "scena"
    cel_kat = os.path.join(katalog_marketingu(), "nagrania")
    os.makedirs(cel_kat, exist_ok=True)
    cel = os.path.join(cel_kat, "%s_%s.mp4" % (time.strftime("%Y%m%d-%H%M"), nazwa))

    with StudioMCP(timeout=300) as s:
        sid = a.studio or first_studio_id(s)
        if not sid:
            print("BŁĄD: nie widzę otwartego okna Studio z miejscem", file=sys.stderr)
            return 2

        def call(narzedzie, argi=None, timeout=None):
            x = dict(argi or {}, studio_id=sid)
            return s.call(narzedzie, x, timeout=timeout)

        stan = call("get_studio_state")["text"]
        w_play = "Current Studio Mode: Edit" not in stan
        wlaczylem = False
        try:
            if not w_play:
                if not a.play:
                    print("BŁĄD: Studio jest w trybie Edit — włącz Play i graj albo dodaj --play", file=sys.stderr)
                    return 2
                print("Play…", call("start_stop_play", {"is_start": True})["text"][:80], flush=True)
                wlaczylem = True
                time.sleep(6.0)                                # gra się ładuje, ekran ładowania znika
            r = call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            if r["is_error"]:
                raise StudioError("video_capture start: %s" % r["text"][:300])
            print("nagrywam %.0f s…" % a.sekundy, flush=True)
            time.sleep(max(1.0, a.sekundy))
            r = call("video_capture", {"is_start": False, "datamodel_type": "Client"}, timeout=300)
            try:
                w = json.loads(r["text"])
            except ValueError:
                raise StudioError("video_capture stop: %s" % r["text"][:300])
            shutil.copyfile(w["artifacts"]["video"], cel)
        finally:
            if wlaczylem:
                print("Stop…", call("start_stop_play", {"is_start": False})["text"][:80], flush=True)
    info = zbadaj(cel)
    print(json.dumps({"plik": cel, "wzgledny": "nagrania/" + os.path.basename(cel), "czas": round(info["czas"], 2),
                      "w": info["w"], "h": info["h"], "audio": info["audio"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except StudioError as e:
        print("BŁĄD Studio: %s" % e, file=sys.stderr)
        sys.exit(2)
