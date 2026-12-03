#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nagranie rozgrywki z Roblox Studio do klipów marketingowych (obraz i dźwięk z widoku gracza w Play).

    python tools/marketing/nagraj.py --sekundy 20 --nazwa brama            # Studio już w Play (ktoś gra) — samo nagranie
    python tools/marketing/nagraj.py --sekundy 25 --nazwa wyklucie --play  # skrypt sam włącza i wyłącza Play
    python tools/marketing/nagraj.py ... --studio <studio_id>              # gdy otwartych okien Studio jest kilka
    python tools/marketing/nagraj.py --nazwa jajko --czekaj-na-play 120 --do-wiersza proba.log "L3 (OK|B)" --po 14
        # obok cudzej próby w Play: zaczyna, gdy Play ruszy, kończy `--po` s po pojawieniu się wzorca w logu próby
        # (albo po --sekundy, jeśli wzorzec się nie pojawi) — nagranie kończy się, zanim próba wyłączy Play
    Uwaga: narzędzie Studio zapisuje najwyżej 30 s od startu nagrania. Dłuższą próbę nagrywaj od kroku tuż przed sceną:
        --od-wiersza proba.log " L2 OK" --do-wiersza proba.log " L8 " --po 1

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
    ap.add_argument("--czekaj-na-play", type=float, default=0.0, help="ile sekund czekać, aż ktoś inny włączy Play")
    ap.add_argument("--do-wiersza", nargs=2, metavar=("LOG", "WZORZEC"), default=None,
                    help="zakończ nagranie, gdy w pliku LOG pojawi się wiersz pasujący do WZORCA (wyrażenie regularne)")
    ap.add_argument("--po", type=float, default=3.0, help="ile sekund nagrywać jeszcze po wzorcu z --do-wiersza")
    ap.add_argument("--opoznienie", type=float, default=0.0, help="ile sekund odczekać po starcie cudzego Play")
    ap.add_argument("--od-wiersza", nargs=2, metavar=("LOG", "WZORZEC"), default=None,
                    help="zacznij nagranie dopiero, gdy w pliku LOG pojawi się wiersz pasujący do WZORCA "
                         "(narzędzie Studio zapisuje tylko pierwsze 30 s nagrania — zaczynaj tuż przed sceną)")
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
        t_czek = time.time()
        while not w_play and not a.play and time.time() - t_czek < a.czekaj_na_play:
            time.sleep(1.0)
            w_play = "Current Studio Mode: Edit" not in call("get_studio_state")["text"]
        wlaczylem = False
        try:
            if not w_play:
                if not a.play:
                    print("BŁĄD: Studio jest w trybie Edit — włącz Play i graj albo dodaj --play", file=sys.stderr)
                    return 2
                print("Play…", call("start_stop_play", {"is_start": True})["text"][:80], flush=True)
                wlaczylem = True
                time.sleep(6.0)                                # gra się ładuje, ekran ładowania znika
            if a.opoznienie > 0 and not wlaczylem:
                time.sleep(a.opoznienie)
            if a.od_wiersza:
                log_start, wz_start = a.od_wiersza[0], re.compile(a.od_wiersza[1])
                t_od = time.time()
                while time.time() - t_od < 300:
                    try:
                        with open(log_start, encoding="utf-8", errors="replace") as f:
                            if any(wz_start.search(w) for w in f):
                                break
                    except OSError:
                        pass
                    time.sleep(0.25)
                else:
                    raise StudioError("wzorzec startu nie pojawił się w logu przez 300 s")
            # tuż po starcie Play klient gry bywa jeszcze nieosiągalny — próbujemy do 25 s
            for proba in range(25):
                r = call("video_capture", {"is_start": True, "datamodel_type": "Client"})
                if not r["is_error"]:
                    break
                time.sleep(1.0)
            if r["is_error"]:
                raise StudioError("video_capture start: %s" % r["text"][:300])
            print("nagrywam do %.0f s…" % a.sekundy, flush=True)
            t_start = time.time()
            if a.do_wiersza:
                log_plik, wzorzec = a.do_wiersza[0], re.compile(a.do_wiersza[1])
                while time.time() - t_start < max(1.0, a.sekundy):
                    try:
                        with open(log_plik, encoding="utf-8", errors="replace") as f:
                            if any(wzorzec.search(w) for w in f):
                                print("wzorzec w logu po %.0f s — jeszcze %.0f s" % (time.time() - t_start, a.po), flush=True)
                                time.sleep(max(0.0, a.po))
                                break
                    except OSError:
                        pass
                    time.sleep(0.5)
            else:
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
