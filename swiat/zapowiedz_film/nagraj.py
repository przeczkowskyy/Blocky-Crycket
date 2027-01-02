#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nagrywa ujęcia zapowiedzi w miejscu filmowym (Play → Film.graj → video_capture → skladaj.py).

    python -B swiat/zapowiedz_film/nagraj.py 1-14 [--skala 0.5] [--wyj <folder>] [--studio <id>] [--bez-play]
    python -B swiat/zapowiedz_film/nagraj.py 5 --stopklatka 0.5     # zrzut ekranu ujęcia 5 w chwili 0,5 s (bez filmu)

Jedna sesja Play na wszystkie podane ujęcia. Wynik: <wyj>/uNN.mp4 (1080 × 1920, 30 kl./s) i <wyj>/uNN_k.jpg
(arkusz 6 klatek do szybkiego obejrzenia). Wypisuje po jednym wierszu na ujęcie — reszta zostaje w plikach.
Okno Studio musi być na wierzchu (zaciemnienie ekranu nie przeszkadza).
Inny film w tym samym miejscu: `--modul UjeciaKot` (moduł z tym samym układem co `Ujecia`: graj, stopklatka, czasy).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, os.path.join(REPO, "tools"))
from studio_mcp import StudioMCP, first_studio_id  # noqa: E402

WYJ = os.path.join(os.environ.get("LOCALAPPDATA", ""), "BlockyCrycket", "marketing", "ujecia", "zap1")
CZASY = [3.5, 1.2, 1.2, 1.1, 3.0, 3.5, 2.0, 2.0, 2.0, 2.0, 2.0, 3.5, 2.5, 4.0]


def lista(spec):
    out = []
    for cz in spec.split(","):
        if "-" in cz:
            a, b = cz.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(cz))
    return out


def luau(s, sid, kod, dm="Client", timeout=120):
    r = s._call("execute_luau", {"studio_id": sid, "code": kod, "datamodel_type": dm}, timeout)
    if r["is_error"]:
        raise RuntimeError("luau: " + r["text"][-600:])
    return r["text"]


def czekaj_na_klienta(s, sid, limit=90, modul="Ujecia"):
    t0 = time.time()
    kod = ('local RS=game:GetService("ReplicatedStorage") '
           'if not game:IsLoaded() then return "czekam" end '
           'local f=RS:FindFirstChild("FilmZapowiedz") local w=workspace:FindFirstChild("FilmZapowiedz") '
           'if not (f and f:FindFirstChild("Ujecia") and w and w:FindFirstChild("Plany")) then return "czekam" end '
           'require(f:WaitForChild("%s")) return "gotowe"' % modul)
    while time.time() - t0 < limit:
        try:
            if "gotowe" in luau(s, sid, kod, timeout=30):
                return True
        except Exception as e:  # noqa: BLE001 — klient jeszcze nie wstał
            ostatni = str(e)
        time.sleep(1.5)
    raise RuntimeError("klient Play nie gotowy w %d s" % limit)


def sciezki(tekst):
    mp4 = re.findall(r"[A-Za-z]:[\\/][^\"'\n<>|]*?\.mp4", tekst)
    pts = re.findall(r"[A-Za-z]:[\\/][^\"'\n<>|]*?pts\.json", tekst)
    if not pts and mp4:
        kand = os.path.join(os.path.dirname(mp4[0]), "pts.json")
        if os.path.exists(kand):
            pts = [kand]
    return (mp4[0] if mp4 else None), (pts[0] if pts else None)


def plansza(s, sid, spec, wyj, przed="", kafel=300, modul="Ujecia", plik="plansza.jpg", postoj=0.35):
    """Stopklatki ujęć w chwilach z `spec` („7:0.5,8:0.62”) obrócone do pionu (jak w gotowym filmie), w jednej
    planszy `plansza.jpg` po 4 w rzędzie, z podpisem n:t i ewentualnym błędem ujęcia — jeden obraz do przeglądu."""
    import io
    from PIL import Image, ImageDraw
    kafle = []
    for i, para in enumerate(x for x in spec.split(",") if x.strip()):
        n, t = para.split(":")[:2]
        wariant = para.split(":")[2] if para.count(":") >= 2 else ""
        wynik = luau(s, sid, 'local F = game.ReplicatedStorage.FilmZapowiedz\nlocal U = require(F.' + modul + ')\n'
                     'local WARIANT = %r\n%s\n'
                     'U.stopklatka(%d, %f)\ntask.wait(%f)\n'
                     'return tostring(require(F.Film).blad)' % (wariant, przed, int(n), float(t), postoj))
        r = s._call("screen_capture", {"studio_id": sid, "datamodel_type": "Client", "capture_id": "Plansza_%d" % i}, 60)
        if not r.get("images"):
            print("%s: brak zrzutu" % para)
            continue
        im = Image.open(io.BytesIO(r["images"][0])).convert("RGB").transpose(Image.Transpose.ROTATE_270)
        cw = int(im.width * 1052 / 1120)      # ten sam środkowy kadr 9:16 co w nagraniu (skladaj.py)
        ch = min(im.height, int(cw * 16 / 9))
        im = im.crop(((im.width - cw) // 2, (im.height - ch) // 2, (im.width - cw) // 2 + cw, (im.height - ch) // 2 + ch))
        im = im.resize((kafel, int(kafel * im.height / im.width)))
        ImageDraw.Draw(im).text((6, 6), para + ("" if "nil" in wynik else " BŁĄD"), fill=(255, 0, 255))
        if "nil" not in wynik:
            print("%s: %s" % (para, wynik.strip()[-300:]))
        kafle.append(im)
    if not kafle:
        return None
    w, h = kafle[0].size
    kol = min(4, len(kafle))
    rzedy = (len(kafle) + kol - 1) // kol
    out = Image.new("RGB", (kol * w, rzedy * h), (0, 0, 0))
    for i, k in enumerate(kafle):
        out.paste(k, ((i % kol) * w, (i // kol) * h))
    plik = os.path.join(wyj, plik)
    out.save(plik, quality=82)
    print("plansza:", plik)
    return plik


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("ujecia")
    ap.add_argument("--skala", type=float, default=0.5)
    ap.add_argument("--wyj", default=WYJ)
    ap.add_argument("--studio")
    ap.add_argument("--bez-play", action="store_true", help="Play już trwa — nie startuj i nie zatrzymuj")
    ap.add_argument("--stopklatka", type=float, help="zamiast filmu zrzut ekranu w chwili t ujęcia")
    ap.add_argument("--zostaw-play", action="store_true")
    ap.add_argument("--przed", help="kod Luau przed każdą stopklatką (zmienna WARIANT = trzecie pole n:t:wariant)")
    ap.add_argument("--rozbieg", type=float, default=1.0,
                    help="sekundy od zbudowania ujęcia do startu zegara (światło po przeskoku kamery dochodzi kilka sekund)")
    ap.add_argument("--jakosc", action="store_true",
                    help="na czas tego Play wymuś najwyższą jakość grafiki (w Studio jest automat, który waha się z obciążeniem)")
    ap.add_argument("--kafel", type=int, default=300, help="szerokość jednej stopklatki na planszy (piksele)")
    ap.add_argument("--stopklatki", help="seria stopklatek „n:t,n:t,…” złożona w jedną planszę (pion jak w filmie)")
    ap.add_argument("--modul", default="Ujecia", help="moduł ujęć w ReplicatedStorage.FilmZapowiedz")
    ap.add_argument("--plansza", default="plansza.jpg", help="nazwa pliku planszy stopklatek")
    ap.add_argument("--postoj", type=float, default=0.35,
                    help="ile sekund stopklatka czeka przed zrzutem (światło dochodzi 2–3 s; do oceny jasności daj 2.5)")
    a = ap.parse_args()
    os.makedirs(a.wyj, exist_ok=True)
    nr = lista(a.ujecia)
    with StudioMCP(timeout=180) as s:
        s.studios()
        sid = a.studio or first_studio_id(s)
        if not a.bez_play:
            s._call("start_stop_play", {"studio_id": sid, "is_start": True}, 120)
        try:
            czekaj_na_klienta(s, sid, modul=a.modul)
            czasy = CZASY
            if a.modul != "Ujecia":
                tk = luau(s, sid, 'return game:GetService("HttpService"):JSONEncode('
                          'require(game.ReplicatedStorage.FilmZapowiedz.%s).czasy)' % a.modul)
                czasy = json.loads(re.search(r"\[[\d.,\s]*\]", tk).group(0))
            if a.jakosc:
                luau(s, sid, 'pcall(function() settings().Rendering.QualityLevel = Enum.QualityLevel.Level21 end) '
                             'return tostring(settings().Rendering.QualityLevel)')
            if a.stopklatki:
                plansza(s, sid, a.stopklatki, a.wyj, a.przed or "", a.kafel, a.modul, a.plansza, a.postoj)
                return 0
            for n in nr:
                if a.stopklatka is not None:
                    luau(s, sid, 'require(game.ReplicatedStorage.FilmZapowiedz.%s).stopklatka(%d, %f) return "ok"'
                         % (a.modul, n, a.stopklatka))
                    time.sleep(0.6)
                    r = s._call("screen_capture", {"studio_id": sid, "datamodel_type": "Client",
                                                   "capture_id": "Stop_%d" % n}, 60)
                    if r["images"]:
                        plik = os.path.join(a.wyj, "s%02d_%.2f.png" % (n, a.stopklatka))
                        with open(plik, "wb") as f:
                            f.write(r["images"][0])
                        print("ujęcie %d t=%.2f: %s" % (n, a.stopklatka, plik))
                    continue
                czas = czasy[n - 1]
                s._call("video_capture", {"studio_id": sid, "datamodel_type": "Client", "is_start": True}, 60)
                time.sleep(0.3)
                wynik = luau(s, sid, 'return tostring(require(game.ReplicatedStorage.FilmZapowiedz.%s).graj(%d, %f, %f))'
                             % (a.modul, n, a.skala, a.rozbieg))
                # zegar rusza dopiero, gdy scena stoi: budowa 98 kotów trwa ok. 4 s i bez tego uciekał koniec ujęcia
                t_start = time.time()
                trwa = a.rozbieg + czas / a.skala + 0.7
                time.sleep(max(0.0, trwa - (time.time() - t_start)))
                r = s._call("video_capture", {"studio_id": sid, "datamodel_type": "Client", "is_start": False}, 120)
                mp4, pts = sciezki(r["text"])
                if not mp4 or not pts:
                    print("ujęcie %d: BRAK PLIKÓW nagrania — %s" % (n, r["text"][:300]))
                    continue
                cel = os.path.join(a.wyj, "u%02d.mp4" % n)
                kon = os.path.join(a.wyj, "u%02d_k.jpg" % n)
                shutil.copyfile(mp4, os.path.join(a.wyj, "u%02d_surowe.mp4" % n))
                shutil.copyfile(pts, os.path.join(a.wyj, "u%02d_pts.json" % n))
                w = subprocess.run([sys.executable, "-B", os.path.join(TU, "skladaj.py"), mp4, pts, "--czas", str(czas),
                                    "--skala", str(a.skala), "--wyjscie", cel, "--kontakt", kon],
                                   capture_output=True, text=True, encoding="utf-8")
                linia = (w.stdout.strip().splitlines() or [""])[-1] if w.returncode == 0 else ("BŁĄD " + w.stderr[-300:])
                print("ujęcie %d (graj→%s): %s" % (n, wynik.strip()[:20], linia.replace(cel, "uNN.mp4")))
        finally:
            if not a.bez_play and not a.zostaw_play:
                s._call("start_stop_play", {"studio_id": sid, "is_start": False}, 120)
    return 0


if __name__ == "__main__":
    sys.exit(main())
