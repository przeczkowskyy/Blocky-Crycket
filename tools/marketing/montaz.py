#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż pionowego klipu (TikTok / Instagram Reels, 1080 × 1920) ze scenariusza JSON — studio marketingowe B&C.

    python tools/marketing/montaz.py <scenariusz.json> --wyjscie gotowe/klip.mp4 [--miniatura gotowe/klip.jpg]
    python tools/marketing/montaz.py --sprawdz gotowe/klip.mp4        # wymiary, długość, ścieżki (ffprobe)

Sama biblioteka standardowa + ffmpeg/ffprobe w PATH. Ścieżki względne liczą się od katalogu marketingu
(`%LOCALAPPDATA%\\BlockyCrycket\\marketing`, zmienna BC_MARKETING nadpisuje) — media nie trafiają do repozytorium.

Scenariusz (wymagane jest `gra` albo `ujecia`; reszta opcjonalna):
{
  "uklad": "reakcja" | "pelny",          # reakcja: kamerka streamera u góry, gra pod spodem (klasyczny klip ze streamu)
                                         # pelny: obraz na cały ekran, reakcja (jeśli jest) w okienku
  "gra": {"plik": "nagrania/brama.mp4", "od": 2.0, "do": 14.0, "kadr": "przytnij" | "caly", "glosnosc": 1.0},
  "ujecia": [                            # zamiast `gra`: kilka ujęć po kolei (cięcia na ostro) — odcinki filmowe
    {"plik": "ujecia/ep01/1.mp4", "od": 0, "do": 4},
    {"plik": "kadry/ep01/2.png", "czas": 3, "najazd": 0.12}     # kadr nieruchomy z powolnym najazdem (ujemny = oddalanie)
  ],
  "reakcja": {"plik": "reakcje/krzykacz/szok_01.mp4", "start": 6.5, "od": 0, "do": 8, "glosnosc": 1.0, "kadr_y": 0.25},
  "seria": "THE LOCKED GATE · EP 1",     # mała stała etykieta u góry (rozpoznawalność serii)
  "hak": {"tekst": "Nobody has opened this gate in 100 years", "do": 2.5},
  "napisy": [{"od": 6.5, "do": 8.0, "tekst": "NO WAY!", "kolor": "zolty"}],   # wyskakują z animacją; kolor, rozmiar, y, x
  "lektor": {"plik": "lektor/ep01.mp3", "start": 0.2, "glosnosc": 1.0},
  "efekty": [{"plik": "efekty/whoosh.mp3", "start": 3.9, "glosnosc": 0.8, "czas": 2.5}],   # czas = utnij i wycisz
  "muzyka": {"plik": "muzyka/utwor.mp3", "start": 0, "glosnosc": 0.3, "sciszanie": true, "wejscie": 0.5, "wyjscie": 1.0},
  "znak_ai": "AI streamer",              # mała plakietka (domyślnie przy reakcji; przy filmach generowanych np. "AI")
  "koncowka": {"tekst": "BLOCKY & CRYCKET", "pod": "Play free on Roblox", "czas": 1.6},   # domyślnie BRAK planszy
  "czcionka_napisow": "gra",             # napisy czcionką gry (Luckiest Guy) zamiast Impact — spójnie z `komiks.py`
  "fps": 30                              # wymuszenie; domyślnie 60 dla płynnych nagrań, 24 dla ujęć filmowych, inaczej 30
}
Zasady jakości (studio marketingowe v2): bez logo i planszy na początku, hak w pierwszej klatce, koniec przechodzi
w początek (pętla) — plansza końcowa tylko wyjątkowo; nagrania z gry co najmniej 30 klatek/s (najlepiej 60).
Reakcja zaczyna się w chwili `start` klipu; przed nią i po niej kamerka pokazuje zatrzymaną pierwszą / ostatnią klatkę,
więc reakcję 8 s można wstawić w klip dowolnej długości. W trybie `ujecia` dźwięk ujęć jest pomijany (chyba że ujęcie
ma "dzwiek": true) — dźwięk dają lektor, muzyka i efekty. Emoji nie da się wypalić w obrazie — w napisach są pomijane
(w opisie posta mogą być).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

SZER, WYS = 1080, 1920
FPS = 30
WYS_KAMERY = 760                       # układ „reakcja”: kamerka 1080 × 760 u góry, gra 1080 × 1160 pod spodem
WYS_GRY = WYS - WYS_KAMERY
CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0
CZCIONKI = {                           # plik w katalogu tymczasowym -> kandydaci w systemie (pierwszy istniejący)
    "napis.ttf": ["impact.ttf", "ariblk.ttf", "arialbd.ttf"],
    "hak.ttf": ["seguibl.ttf", "ariblk.ttf", "arialbd.ttf"],
    "maly.ttf": ["segoeuib.ttf", "arialbd.ttf"],
}


class BladMontazu(RuntimeError):
    pass


# --------------------------------------------------------------------------- ścieżki
def katalog_marketingu():
    env = os.environ.get("BC_MARKETING")
    if env:
        return env
    if os.name == "nt":
        root = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(root, "BlockyCrycket", "marketing")
    root = os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state")
    return os.path.join(root, "blocky-crycket", "marketing")


def sciezka(p):
    if not p:
        return None
    p = os.path.expandvars(str(p))
    return p if os.path.isabs(p) else os.path.join(katalog_marketingu(), p)


def _katalogi_czcionek():
    if os.name == "nt":
        return [os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"),
                os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts")]
    return ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts", "/Library/Fonts", os.path.expanduser("~/.fonts")]


CZCIONKA_GRY = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                            "assets", "fonts", "LuckiestGuy-Regular.ttf")
RODZINY = {"impact.ttf": "Impact", "ariblk.ttf": "Arial Black", "arialbd.ttf": "Arial", "seguibl.ttf": "Segoe UI Black",
           "segoeuib.ttf": "Segoe UI"}


def _kopiuj_czcionki(tmp):
    """Kopiuje czcionki do katalogu roboczego. Zwraca {plik roboczy: nazwa rodziny} (dla napisów ASS)."""
    rodziny = {}
    for cel, kandydaci in CZCIONKI.items():
        for kat in _katalogi_czcionek():
            zrodlo = next((os.path.join(kat, k) for k in kandydaci if os.path.isfile(os.path.join(kat, k))), None)
            if zrodlo:
                shutil.copyfile(zrodlo, os.path.join(tmp, cel))
                rodziny[cel] = RODZINY.get(os.path.basename(zrodlo).lower(), "Arial")
                break
        else:
            raise BladMontazu("brak czcionki dla %s (szukane: %s)" % (cel, ", ".join(kandydaci)))
    return rodziny


# --------------------------------------------------------------------------- ffprobe
def zbadaj(plik):
    """{"czas": s, "w": px, "h": px, "audio": bool, "fps": float} dla pliku audio/wideo."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate",
                        "-of", "json", plik], capture_output=True, text=True, creationflags=CREATE_NO_WINDOW)
    if r.returncode != 0:
        raise BladMontazu("ffprobe nie czyta pliku %s: %s" % (plik, r.stderr.strip()[:300]))
    d = json.loads(r.stdout or "{}")
    wideo = [s for s in d.get("streams", []) if s.get("codec_type") == "video"]
    fps = 0.0
    if wideo and wideo[0].get("r_frame_rate"):
        try:
            a, b = wideo[0]["r_frame_rate"].split("/")
            fps = float(a) / float(b or 1)
        except (ValueError, ZeroDivisionError):
            fps = 0.0
    return {"czas": float((d.get("format") or {}).get("duration") or 0), "w": wideo[0].get("width") if wideo else None,
            "h": wideo[0].get("height") if wideo else None, "fps": fps,
            "audio": any(s.get("codec_type") == "audio" for s in d.get("streams", []))}


# --------------------------------------------------------------------------- tekst
_EMOJI = re.compile("[\U00010000-\U0010FFFF\u2600-\u27BF\uFE0F\u200D\u2B00-\u2BFF]")


def czysty_tekst(t):
    """Tekst do wypalenia w obrazie: bez emoji i znaków sterujących, pojedyncze spacje."""
    t = _EMOJI.sub("", str(t or ""))
    t = re.sub(r"[\x00-\x09\x0b-\x1f]", "", t)
    return "\n".join(re.sub(r"\s+", " ", w).strip() for w in t.split("\n")).strip()


def zawin(t, maks):
    """Łamie tekst na linie do `maks` znaków (słowa nie są dzielone)."""
    linie = []
    for akapit in t.split("\n"):
        biezaca = ""
        for slowo in akapit.split(" "):
            if biezaca and len(biezaca) + 1 + len(slowo) > maks:
                linie.append(biezaca)
                biezaca = slowo
            else:
                biezaca = (biezaca + " " + slowo).strip()
        if biezaca:
            linie.append(biezaca)
    return "\n".join(linie)


class _Teksty:
    """Pliki tekstowe dla drawtext (textfile= omija całe escapowanie dwukropków, apostrofów i procentów)."""

    def __init__(self, tmp):
        self.tmp, self.n = tmp, 0

    def plik(self, tekst):
        self.n += 1
        nazwa = "t%02d.txt" % self.n
        with open(os.path.join(self.tmp, nazwa), "w", encoding="utf-8", newline="\n") as f:
            f.write(tekst)
        return nazwa


def _liczba(v, domyslnie=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float(domyslnie)


def _czas_ok(t):
    return "%.3f" % max(0.0, t)


# --------------------------------------------------------------------------- filtry
def _dopasuj(wejscie, w, h, kadr, wyjscie):
    """Łańcuch skalowania do prostokąta w×h: „przytnij” (wypełnia i ucina brzegi) albo „caly” (cały kadr na rozmytym tle)."""
    if kadr == "caly":
        return ("[%s]split=2[%s_a][%s_b];[%s_a]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,boxblur=24:2,"
                "eq=brightness=-0.12[%s_t];[%s_b]scale=%d:%d:force_original_aspect_ratio=decrease[%s_p];"
                "[%s_t][%s_p]overlay=(W-w)/2:(H-h)/2,setsar=1[%s]") % (
            wejscie, wyjscie, wyjscie, wyjscie, w, h, w, h, wyjscie, wyjscie, w, h, wyjscie, wyjscie, wyjscie, wyjscie)
    return "[%s]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1[%s]" % (wejscie, w, h, w, h, wyjscie)


def _drawtext(plik_tekstu, czcionka, rozmiar, x, y, kolor="white", obrys=0, obrys_kolor="black", pudelko=None,
              od=None, do=None):
    czesci = ["drawtext=fontfile=%s" % czcionka, "textfile=%s" % plik_tekstu, "fontsize=%d" % rozmiar,
              "fontcolor=%s" % kolor, "x=%s" % x, "y=%s" % y, "text_align=C", "line_spacing=8", "expansion=none"]
    if obrys:
        czesci += ["borderw=%d" % obrys, "bordercolor=%s" % obrys_kolor]
    if pudelko:
        czesci += ["box=1", "boxcolor=%s" % pudelko[0], "boxborderw=%d" % pudelko[1]]
    if od is not None and do is not None:
        czesci.append("enable='between(t,%s,%s)'" % (_czas_ok(od), _czas_ok(do)))
    return ":".join(czesci)


OBRAZY = (".jpg", ".jpeg", ".png", ".webp")
KOLORY_NAPISOW = {"bialy": "&H00FFFFFF", "zolty": "&H0000E6FF", "zielony": "&H008ECF3E", "czerwony": "&H005A5AFF",
                  "niebieski": "&H00FFA84E", "zloty": "&H002EB8F5"}


def _fps_wyjscia(lista):
    """Klatki na sekundę wyniku: 60 dla płynnych nagrań z gry, 24 dla ujęć filmowych (bez dublowania klatek), inaczej 30."""
    lista = [x for x in lista if x]
    if lista and all(23 <= x <= 25.5 for x in lista):
        return 24
    if any(x >= 50 for x in lista):
        return 60
    return 30


def _czas_ass(t):
    t = max(0.0, t)
    return "%d:%02d:%05.2f" % (int(t // 3600), int(t % 3600 // 60), t % 60)


def _napisy_ass(napisy, y, rodzina, tmp, d):
    """Plik ASS z napisami, które „wyskakują” (70% → 110% → 100% w 0,2 s) — styl napisów z viralowych klipów.
    Pole `kolor` (bialy, zolty, zielony, czerwony, niebieski, zloty) wyróżnia napis; `rozmiar` zmienia wielkość."""
    linie = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: %d" % SZER, "PlayResY: %d" % WYS, "WrapStyle: 2",
             "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
             "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
             "MarginR, MarginV, Encoding",
             "Style: Napis,%s,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,8,4,5,40,40,40,1" % rodzina,
             "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    ile = 0
    for n in napisy or []:
        t = czysty_tekst(n.get("tekst")).replace("{", "(").replace("}", ")").replace("\\", "/")
        if not t:
            continue
        od = max(0.0, _liczba(n.get("od"), 0))
        do = min(d, _liczba(n.get("do"), d) or d)
        if do <= od:
            continue
        znaczniki = "\\an5\\pos(%d,%d)" % (int(_liczba(n.get("x"), SZER // 2)), int(_liczba(n.get("y"), y)))
        if n.get("kolor") in KOLORY_NAPISOW:
            znaczniki += "\\1c%s&" % KOLORY_NAPISOW[n["kolor"]].replace("&H00", "&H")
        if n.get("rozmiar"):
            znaczniki += "\\fs%d" % int(_liczba(n.get("rozmiar"), 96))
        znaczniki += "\\fscx70\\fscy70\\t(0,110,\\fscx110\\fscy110)\\t(110,200,\\fscx100\\fscy100)"
        linie.append("Dialogue: 0,%s,%s,Napis,,0,0,0,,{%s}%s" % (
            _czas_ass(od), _czas_ass(do), znaczniki, zawin(t, int(_liczba(n.get("szerokosc"), 16))).replace("\n", "\\N")))
        ile += 1
    if not ile:
        return None
    with open(os.path.join(tmp, "napisy.ass"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(linie) + "\n")
    return "napisy.ass"


def zbuduj_polecenie(scen, wyjscie, tmp, rodziny=None):
    """Zwraca (argumenty ffmpeg, długość klipu w sekundach, klatki na sekundę). Rzuca BladMontazu przy złym scenariuszu."""
    rodziny = rodziny or {}
    uklad = scen.get("uklad") or ("reakcja" if scen.get("reakcja") else "pelny")
    if uklad not in ("reakcja", "pelny"):
        raise BladMontazu("nieznany układ %r (reakcja | pelny)" % uklad)
    reakcja = scen.get("reakcja") or None
    if uklad == "reakcja" and not reakcja:
        raise BladMontazu("układ „reakcja” wymaga pola reakcja")
    ujecia = [u for u in (scen.get("ujecia") or ([scen["gra"]] if scen.get("gra") else [])) if isinstance(u, dict)]
    if not ujecia:
        raise BladMontazu("scenariusz nie ma ani pola gra, ani listy ujecia")
    wys_gry = WYS_GRY if uklad == "reakcja" else WYS

    args = ["ffmpeg", "-hide_banner", "-v", "error", "-y"]
    licznik = {"n": 0}

    def wejscie(*opcje):
        args.extend(opcje)
        licznik["n"] += 1
        return licznik["n"] - 1

    # --- ujęcia: plan (pliki, czasy), potem klatki na sekundę wyniku
    plan, lista_fps = [], []
    for u in ujecia:
        plik = sciezka(u.get("plik"))
        if not plik or not os.path.isfile(plik):
            raise BladMontazu("brak pliku ujęcia: %s" % u.get("plik"))
        if plik.lower().endswith(OBRAZY):
            czas = _liczba(u.get("czas"), 3.0)
            if czas < 0.3:
                raise BladMontazu("kadr nieruchomy krótszy niż 0,3 s: %s" % u.get("plik"))
            plan.append({"plik": plik, "obraz": True, "czas": czas, "u": u, "audio": False})
            continue
        info = zbadaj(plik)
        od = max(0.0, _liczba(u.get("od"), 0))
        do = _liczba(u.get("do"), info["czas"]) or info["czas"]
        do = min(do, info["czas"]) if info["czas"] else do
        if do - od < 0.3:
            raise BladMontazu("ujęcie krótsze niż 0,3 s (%s, od %.2f do %.2f)" % (u.get("plik"), od, do))
        lista_fps.append(info["fps"])
        plan.append({"plik": plik, "obraz": False, "od": od, "czas": do - od, "u": u, "audio": info["audio"]})
    fps = int(_liczba(scen.get("fps"), 0)) or _fps_wyjscia(lista_fps)
    d_gry = sum(x["czas"] for x in plan)
    if d_gry < 1.0:
        raise BladMontazu("klip krótszy niż 1 s")
    kon = scen.get("koncowka") or None
    k_czas = max(0.0, _liczba((kon or {}).get("czas"), 1.6)) if kon else 0.0
    d = d_gry + k_czas

    f = []
    tla, glosy = [], []                # ścieżki dźwięku: tło (dźwięk gry), głosy (reakcja, lektor)
    etykiety_ujec = []
    for i, x in enumerate(plan):
        u = x["u"]
        kadr = u.get("kadr") or scen.get("kadr") or "przytnij"
        if x["obraz"]:
            idx = wejscie("-loop", "1", "-framerate", str(fps), "-t", _czas_ok(x["czas"]), "-i", x["plik"])
            klatki = max(1, int(round(x["czas"] * fps)))
            najazd = _liczba(u.get("najazd"), 0.10)            # 0.10 = powolne przybliżenie o 10%; ujemne = oddalanie
            z = "1+%.4f*on/%d" % (najazd, klatki) if najazd >= 0 else "%.4f-%.4f*on/%d" % (1 - najazd, -najazd, klatki)
            f.append(("[%d:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,zoompan=z='%s':"
                      "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=%dx%d:fps=%d,setsar=1,setpts=PTS-STARTPTS[s%d]") % (
                idx, SZER * 2, wys_gry * 2, SZER * 2, wys_gry * 2, z, SZER, wys_gry, fps, i))
        else:
            idx = wejscie("-ss", _czas_ok(x["od"]), "-t", _czas_ok(x["czas"]), "-i", x["plik"])
            f.append("[%d:v]fps=%d,setpts=PTS-STARTPTS[u%d]" % (idx, fps, i))
            f.append(_dopasuj("u%d" % i, SZER, wys_gry, kadr, "s%d" % i))
            if x["audio"] and (len(plan) == 1 or u.get("dzwiek")):
                opoznienie = int(sum(y["czas"] for y in plan[:i]) * 1000)
                f.append("[%d:a]asetpts=PTS-STARTPTS,volume=%.3f,adelay=%d:all=1,apad=whole_dur=%s[ga%d]" % (
                    idx, _liczba(u.get("glosnosc"), 1.0), opoznienie, _czas_ok(d), i))
                tla.append("[ga%d]" % i)
        etykiety_ujec.append("[s%d]" % i)
    if len(etykiety_ujec) > 1:
        f.append("%sconcat=n=%d:v=1:a=0[gc]" % ("".join(etykiety_ujec), len(etykiety_ujec)))
    else:
        f.append("%snull[gc]" % etykiety_ujec[0])
    f.append("[gc]tpad=stop_mode=clone:stop_duration=%s[g0]" % _czas_ok(k_czas) if k_czas else "[gc]null[g0]")

    # --- reakcja
    ai_x = ai_y = None
    if reakcja:
        plik_r = sciezka(reakcja.get("plik"))
        if not plik_r or not os.path.isfile(plik_r):
            raise BladMontazu("brak pliku reakcji: %s" % reakcja.get("plik"))
        info_r = zbadaj(plik_r)
        r_od = max(0.0, _liczba(reakcja.get("od"), 0))
        r_do = _liczba(reakcja.get("do"), info_r["czas"]) or info_r["czas"]
        r_do = min(r_do, info_r["czas"]) if info_r["czas"] else r_do
        start = min(max(0.0, _liczba(reakcja.get("start"), 0)), max(0.0, d_gry - 0.5))
        kadr_y = min(1.0, max(0.0, _liczba(reakcja.get("kadr_y"), 0.25)))
        idx = wejscie("-i", plik_r)
        f.append(("[%d:v]trim=%s:%s,setpts=PTS-STARTPTS,fps=%d,tpad=start_mode=clone:start_duration=%s:stop_mode=clone:"
                  "stop_duration=%s,trim=0:%s,setpts=PTS-STARTPTS[r0]") % (
            idx, _czas_ok(r_od), _czas_ok(r_do), fps, _czas_ok(start), _czas_ok(d + 1), _czas_ok(d)))
        if uklad == "reakcja":
            f.append("[r0]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d:'(iw-%d)/2':'(ih-%d)*%.3f',setsar=1[kam]" % (
                SZER, WYS_KAMERY, SZER, WYS_KAMERY, SZER, WYS_KAMERY, kadr_y))
            f.append("[kam][g0]vstack=inputs=2,drawbox=x=0:y=%d:w=%d:h=6:color=black@1:t=fill[v0]" % (WYS_KAMERY - 3, SZER))
            ai_x, ai_y = "28", "28"
        else:
            okno = 400
            f.append(("[r0]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d:'(iw-%d)/2':'(ih-%d)*%.3f',"
                      "drawbox=x=0:y=0:w=%d:h=%d:color=white@1:t=6,setsar=1[kam]") % (
                okno, okno, okno, okno, okno, okno, kadr_y, okno, okno))
            f.append("[g0][kam]overlay=40:%d[v0]" % (WYS - okno - 420))
            ai_x, ai_y = "58", str(WYS - okno - 420 + 18)
        if info_r["audio"]:
            f.append("[%d:a]atrim=%s:%s,asetpts=PTS-STARTPTS,volume=%.3f,adelay=%d:all=1,apad=whole_dur=%s[gl_r]" % (
                idx, _czas_ok(r_od), _czas_ok(r_do), _liczba(reakcja.get("glosnosc"), 1.0), int(start * 1000), _czas_ok(d)))
            glosy.append("[gl_r]")
    else:
        f.append("[g0]null[v0]")

    # --- warstwy tekstu: plakietka AI, etykieta serii, hak, napisy (ASS), plansza końcowa
    teksty = _Teksty(tmp)
    warstwy = []
    znak = scen.get("znak_ai", "AI streamer" if reakcja else None)
    if znak:
        x_z, y_z = (ai_x, ai_y) if ai_x is not None else ("40", "230")     # poza paskami aplikacji (dół zasłania opis)
        warstwy.append(_drawtext(teksty.plik(czysty_tekst(znak)), "maly.ttf", 30, x_z, y_z, pudelko=("black@0.55", 12)))
    seria = czysty_tekst(scen.get("seria"))
    if seria:
        warstwy.append(_drawtext(teksty.plik(seria), "maly.ttf", 34, "(w-text_w)/2", "150", kolor="white@0.92",
                                 obrys=3, od=0, do=d_gry))
    hak = scen.get("hak") or None
    if hak and czysty_tekst(hak.get("tekst")):
        y_haka = (WYS_KAMERY - 40) if uklad == "reakcja" else 300
        warstwy.append(_drawtext(teksty.plik(zawin(czysty_tekst(hak.get("tekst")), 22)), "hak.ttf", 58, "(w-text_w)/2",
                                 str(y_haka), kolor="black", pudelko=("white@0.96", 22), od=0,
                                 do=min(d_gry, _liczba(hak.get("do"), 2.5))))
    y_napisu = (WYS_KAMERY + 560) if uklad == "reakcja" else (900 if reakcja else 1240)
    ass = _napisy_ass(scen.get("napisy"), y_napisu, rodziny.get("napis.ttf", "Impact"), tmp, d_gry)
    if ass:
        warstwy.append("subtitles=filename=%s:fontsdir=." % ass)
    if kon:
        warstwy.append("drawbox=x=0:y=0:w=iw:h=ih:color=black@0.74:t=fill:enable='gte(t,%s)'" % _czas_ok(d_gry))
        if czysty_tekst(kon.get("tekst")):
            warstwy.append(_drawtext(teksty.plik(zawin(czysty_tekst(kon.get("tekst")), 14)), "hak.ttf", 120, "(w-text_w)/2",
                                     "(h-text_h)/2-90", kolor="0xF5B82E", obrys=8, od=d_gry, do=d + 1))
        if czysty_tekst(kon.get("pod")):
            warstwy.append(_drawtext(teksty.plik(zawin(czysty_tekst(kon.get("pod")), 26)), "maly.ttf", 58, "(w-text_w)/2",
                                     "(h/2)+120", od=d_gry, do=d + 1))
    f.append("[v0]" + (",".join(warstwy) if warstwy else "null") + ",format=yuv420p[v]")

    # --- lektor i efekty dźwiękowe
    lektor = scen.get("lektor") or None
    if lektor and lektor.get("plik"):
        plik_l = sciezka(lektor.get("plik"))
        if not os.path.isfile(plik_l):
            raise BladMontazu("brak pliku lektora: %s" % lektor.get("plik"))
        idx = wejscie("-i", plik_l)
        f.append("[%d:a]asetpts=PTS-STARTPTS,volume=%.3f,adelay=%d:all=1,apad=whole_dur=%s[gl_l]" % (
            idx, _liczba(lektor.get("glosnosc"), 1.0), int(max(0.0, _liczba(lektor.get("start"), 0)) * 1000), _czas_ok(d)))
        glosy.append("[gl_l]")
    efekty = []
    for i, e in enumerate(scen.get("efekty") or []):
        plik_e = sciezka(e.get("plik"))
        if not plik_e or not os.path.isfile(plik_e):
            raise BladMontazu("brak pliku efektu: %s" % e.get("plik"))
        idx = wejscie("-i", plik_e)
        przytnij = ""
        if e.get("czas"):                                      # efekt dłuższy niż potrzeba: utnij i wycisz końcówkę
            c = max(0.2, _liczba(e.get("czas"), 1.0))
            przytnij = "atrim=0:%s,afade=t=out:st=%s:d=%s," % (_czas_ok(c), _czas_ok(c * 0.6), _czas_ok(c * 0.4))
        f.append("[%d:a]asetpts=PTS-STARTPTS,%svolume=%.3f,adelay=%d:all=1,apad=whole_dur=%s[ef%d]" % (
            idx, przytnij, _liczba(e.get("glosnosc"), 0.8), int(max(0.0, _liczba(e.get("start"), 0)) * 1000), _czas_ok(d), i))
        efekty.append("[ef%d]" % i)

    # --- głosy razem (do miksu i do ściszania muzyki)
    ma_glos = bool(glosy)
    if len(glosy) > 1:
        f.append("%samix=inputs=%d:duration=longest:normalize=0[va]" % ("".join(glosy), len(glosy)))
    elif glosy:
        f.append("%sanull[va]" % glosy[0])

    # --- muzyka
    do_miksu = list(tla) + efekty
    muz = scen.get("muzyka") or None
    if muz and muz.get("plik"):
        plik_m = sciezka(muz.get("plik"))
        if not os.path.isfile(plik_m):
            raise BladMontazu("brak pliku muzyki: %s" % muz.get("plik"))
        idx = wejscie("-ss", _czas_ok(_liczba(muz.get("start"), 0)), "-i", plik_m)
        wej = max(0.0, _liczba(muz.get("wejscie"), 0.4))
        wyj = max(0.0, _liczba(muz.get("wyjscie"), 1.0))
        lancuch = "[%d:a]asetpts=PTS-STARTPTS,atrim=0:%s,volume=%.3f" % (idx, _czas_ok(d), _liczba(muz.get("glosnosc"), 0.3))
        if wej > 0:
            lancuch += ",afade=t=in:d=%s" % _czas_ok(wej)
        if wyj > 0:
            lancuch += ",afade=t=out:st=%s:d=%s" % (_czas_ok(max(0.0, d - wyj)), _czas_ok(wyj))
        lancuch += ",apad=whole_dur=%s" % _czas_ok(d)
        if muz.get("sciszanie", True) and ma_glos:
            f.append("[va]asplit=2[va1][vsc]")
            f.append(lancuch + "[m0]")
            f.append("[m0][vsc]sidechaincompress=threshold=0.03:ratio=10:attack=15:release=350[ma]")
            do_miksu.append("[va1]")
        else:
            f.append(lancuch + "[ma]")
            if ma_glos:
                do_miksu.append("[va]")
        do_miksu.append("[ma]")
    elif ma_glos:
        do_miksu.append("[va]")

    if do_miksu:
        f.append("%samix=inputs=%d:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:%s[a]" % (
            "".join(do_miksu), len(do_miksu), _czas_ok(d)))
    else:
        idx = wejscie("-f", "lavfi", "-t", _czas_ok(d), "-i", "anullsrc=r=48000:cl=stereo")
        f.append("[%d:a]anull[a]" % idx)

    args += ["-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]", "-t", _czas_ok(d),
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(fps), "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", wyjscie]
    return args, d, fps


def zmontuj(scen, wyjscie, miniatura=None):
    """Montuje klip. Zwraca {"wideo", "miniatura", "czas", "rozmiar"}. Plik powstaje atomowo (najpierw .tmp.mp4)."""
    wyjscie = os.path.abspath(sciezka(wyjscie))
    os.makedirs(os.path.dirname(wyjscie), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="bc_montaz_")
    try:
        rodziny = _kopiuj_czcionki(tmp)
        if scen.get("czcionka_napisow") == "gra" and os.path.isfile(CZCIONKA_GRY):     # napisy czcionką gry (jak w komiksie)
            shutil.copyfile(CZCIONKA_GRY, os.path.join(tmp, "napis.ttf"))
            rodziny["napis.ttf"] = "Luckiest Guy"
        roboczy = os.path.join(tmp, "klip.mp4")
        args, d, fps = zbuduj_polecenie(scen, roboczy, tmp, rodziny)
        r = subprocess.run(args, cwd=tmp, capture_output=True, text=True, creationflags=CREATE_NO_WINDOW)
        if r.returncode != 0 or not os.path.isfile(roboczy):
            raise BladMontazu("ffmpeg: %s" % (r.stderr.strip()[-1500:] or "kod %s" % r.returncode))
        if os.path.exists(wyjscie):
            os.remove(wyjscie)
        shutil.move(roboczy, wyjscie)
        mini = None
        if miniatura is not False:
            mini = os.path.abspath(sciezka(miniatura)) if miniatura else os.path.splitext(wyjscie)[0] + ".jpg"
            hak = scen.get("hak") or {}
            t = min(max(0.3, _liczba(hak.get("do"), 1.0) * 0.5), max(0.3, d - 0.2))
            subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-ss", _czas_ok(t), "-i", wyjscie,
                            "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "4", mini],
                           capture_output=True, creationflags=CREATE_NO_WINDOW)
            if not os.path.isfile(mini):
                mini = None
        return {"wideo": wyjscie, "miniatura": mini, "czas": round(d, 2), "fps": fps, "rozmiar": os.path.getsize(wyjscie)}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Montaż pionowego klipu ze scenariusza JSON (studio marketingowe B&C).")
    ap.add_argument("scenariusz", nargs="?", help="plik JSON scenariusza")
    ap.add_argument("--wyjscie", help="plik MP4 (względny = w katalogu marketingu)")
    ap.add_argument("--miniatura", help="plik JPG miniatury (domyślnie obok MP4)")
    ap.add_argument("--sprawdz", metavar="MP4", help="tylko pokaż parametry gotowego pliku")
    a = ap.parse_args()
    if a.sprawdz:
        print(json.dumps(zbadaj(sciezka(a.sprawdz)), ensure_ascii=False))
        return 0
    if not a.scenariusz or not a.wyjscie:
        ap.error("podaj scenariusz i --wyjscie")
    with open(sciezka(a.scenariusz), encoding="utf-8-sig") as f:
        scen = json.load(f)
    try:
        wynik = zmontuj(scen, a.wyjscie, a.miniatura)
    except BladMontazu as e:
        print("BŁĄD: %s" % e, file=sys.stderr)
        return 2
    print(json.dumps(wynik, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
