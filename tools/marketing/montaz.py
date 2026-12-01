#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Montaż pionowego klipu (TikTok / Instagram Reels, 1080 × 1920) ze scenariusza JSON — studio marketingowe B&C.

    python tools/marketing/montaz.py <scenariusz.json> --wyjscie gotowe/klip.mp4 [--miniatura gotowe/klip.jpg]
    python tools/marketing/montaz.py --sprawdz gotowe/klip.mp4        # wymiary, długość, ścieżki (ffprobe)

Sama biblioteka standardowa + ffmpeg/ffprobe w PATH. Ścieżki względne liczą się od katalogu marketingu
(`%LOCALAPPDATA%\\BlockyCrycket\\marketing`, zmienna BC_MARKETING nadpisuje) — media nie trafiają do repozytorium.

Scenariusz (wszystko poza `gra` jest opcjonalne):
{
  "uklad": "reakcja" | "pelny",          # reakcja: kamerka streamera u góry, gra pod spodem (klasyczny klip ze streamu)
                                         # pelny: gra na cały ekran, reakcja (jeśli jest) w okienku
  "gra": {"plik": "nagrania/brama.mp4", "od": 2.0, "do": 14.0, "kadr": "przytnij" | "caly", "glosnosc": 1.0},
  "reakcja": {"plik": "reakcje/max_szok.mp4", "start": 6.5, "od": 0, "do": 8, "glosnosc": 1.0, "kadr_y": 0.25},
  "hak": {"tekst": "He was NOT ready for this", "do": 2.5},
  "napisy": [{"od": 6.5, "do": 8.0, "tekst": "NO WAY!"}],
  "muzyka": {"plik": "muzyka/utwor.mp3", "start": 0, "glosnosc": 0.3, "sciszanie": true, "wejscie": 0.5, "wyjscie": 1.0},
  "znak_ai": "AI streamer",              # mała plakietka na kamerce (domyślnie, gdy jest reakcja)
  "koncowka": {"tekst": "BLOCKY & CRYCKET", "pod": "Play free on Roblox", "czas": 1.6}
}
Reakcja zaczyna się w chwili `start` klipu; przed nią i po niej kamerka pokazuje zatrzymaną pierwszą / ostatnią klatkę,
więc reakcję 8 s można wstawić w klip dowolnej długości. Emoji nie da się wypalić w obrazie — w napisach są pomijane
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


def _kopiuj_czcionki(tmp):
    for cel, kandydaci in CZCIONKI.items():
        for kat in _katalogi_czcionek():
            zrodlo = next((os.path.join(kat, k) for k in kandydaci if os.path.isfile(os.path.join(kat, k))), None)
            if zrodlo:
                shutil.copyfile(zrodlo, os.path.join(tmp, cel))
                break
        else:
            raise BladMontazu("brak czcionki dla %s (szukane: %s)" % (cel, ", ".join(kandydaci)))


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


def zbuduj_polecenie(scen, wyjscie, tmp):
    """Zwraca (argumenty ffmpeg, długość klipu w sekundach). Rzuca BladMontazu przy złym scenariuszu."""
    uklad = scen.get("uklad") or ("reakcja" if scen.get("reakcja") else "pelny")
    if uklad not in ("reakcja", "pelny"):
        raise BladMontazu("nieznany układ %r (reakcja | pelny)" % uklad)
    gra = scen.get("gra") or {}
    plik_gry = sciezka(gra.get("plik"))
    if not plik_gry or not os.path.isfile(plik_gry):
        raise BladMontazu("brak nagrania gry: %s" % gra.get("plik"))
    info_gry = zbadaj(plik_gry)
    od = max(0.0, _liczba(gra.get("od"), 0))
    do = _liczba(gra.get("do"), info_gry["czas"]) or info_gry["czas"]
    do = min(do, info_gry["czas"]) if info_gry["czas"] else do
    if do - od < 1.0:
        raise BladMontazu("fragment gry krótszy niż 1 s (od %.2f do %.2f)" % (od, do))
    kon = scen.get("koncowka") or None
    k_czas = max(0.0, _liczba((kon or {}).get("czas"), 1.6)) if kon else 0.0
    d_gry = do - od
    d = d_gry + k_czas

    reakcja = scen.get("reakcja") or None
    if uklad == "reakcja" and not reakcja:
        raise BladMontazu("układ „reakcja” wymaga pola reakcja")
    teksty = _Teksty(tmp)
    args = ["ffmpeg", "-hide_banner", "-v", "error", "-y", "-ss", _czas_ok(od), "-t", _czas_ok(d_gry), "-i", plik_gry]
    wejscia_audio = []
    etykiety = []                      # końcowe ścieżki dźwięku do zmiksowania: [ga] gra, [va] głos, [ma] muzyka
    f = []

    # --- obraz gry
    f.append("[0:v]fps=%d,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=%s[g0]" % (FPS, _czas_ok(k_czas)))
    kadr = gra.get("kadr") or "przytnij"
    if info_gry["audio"]:
        wejscia_audio.append("[0:a]asetpts=PTS-STARTPTS,volume=%.3f,apad=whole_dur=%s[ga]" % (
            _liczba(gra.get("glosnosc"), 1.0), _czas_ok(d)))
        etykiety.append("[ga]")

    # --- reakcja
    idx = 1
    ma_glos = False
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
        args += ["-i", plik_r]
        f.append(("[%d:v]trim=%s:%s,setpts=PTS-STARTPTS,fps=%d,tpad=start_mode=clone:start_duration=%s:stop_mode=clone:"
                  "stop_duration=%s,trim=0:%s,setpts=PTS-STARTPTS[r0]") % (
            idx, _czas_ok(r_od), _czas_ok(r_do), FPS, _czas_ok(start), _czas_ok(d + 1), _czas_ok(d)))
        if uklad == "reakcja":
            f.append("[r0]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d:'(iw-%d)/2':'(ih-%d)*%.3f',setsar=1[kam]" % (
                SZER, WYS_KAMERY, SZER, WYS_KAMERY, SZER, WYS_KAMERY, kadr_y))
            f.append(_dopasuj("g0", SZER, WYS_GRY, kadr, "gra"))
            f.append("[kam][gra]vstack=inputs=2,drawbox=x=0:y=%d:w=%d:h=6:color=black@1:t=fill[v0]" % (WYS_KAMERY - 3, SZER))
            ai_x, ai_y = "28", "28"
        else:
            okno = 400
            f.append(("[r0]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d:'(iw-%d)/2':'(ih-%d)*%.3f',"
                      "drawbox=x=0:y=0:w=%d:h=%d:color=white@1:t=6,setsar=1[kam]") % (
                okno, okno, okno, okno, okno, okno, kadr_y, okno, okno))
            f.append(_dopasuj("g0", SZER, WYS, kadr, "gra"))
            f.append("[gra][kam]overlay=40:%d[v0]" % (WYS - okno - 420))
            ai_x, ai_y = "58", str(WYS - okno - 420 + 18)
        if info_r["audio"]:
            ma_glos = True
            wejscia_audio.append("[%d:a]atrim=%s:%s,asetpts=PTS-STARTPTS,volume=%.3f,adelay=%d:all=1,apad=whole_dur=%s[va]" % (
                idx, _czas_ok(r_od), _czas_ok(r_do), _liczba(reakcja.get("glosnosc"), 1.0), int(start * 1000), _czas_ok(d)))
            etykiety.append("[va]")
        idx += 1
    else:
        f.append(_dopasuj("g0", SZER, WYS, kadr, "v0"))
        ai_x = ai_y = None

    # --- napisy, hak, plakietka AI, końcówka
    warstwy = []
    znak = scen.get("znak_ai", "AI streamer" if reakcja else None)
    if znak and ai_x is not None:
        warstwy.append(_drawtext(teksty.plik(czysty_tekst(znak)), "maly.ttf", 30, ai_x, ai_y, pudelko=("black@0.55", 12)))
    hak = scen.get("hak") or None
    if hak and czysty_tekst(hak.get("tekst")):
        y_haka = (WYS_KAMERY - 40) if uklad == "reakcja" else 240
        warstwy.append(_drawtext(teksty.plik(zawin(czysty_tekst(hak.get("tekst")), 22)), "hak.ttf", 58, "(w-text_w)/2",
                                 str(y_haka), kolor="black", pudelko=("white@0.96", 22), od=0,
                                 do=min(d_gry, _liczba(hak.get("do"), 2.5))))
    y_napisu = (WYS_KAMERY + 520) if uklad == "reakcja" else (860 if reakcja else 1180)   # nad okienkiem reakcji
    for n in scen.get("napisy") or []:
        t = czysty_tekst(n.get("tekst"))
        if not t:
            continue
        warstwy.append(_drawtext(teksty.plik(zawin(t, 16)), "napis.ttf", 92, "(w-text_w)/2", str(y_napisu), obrys=7,
                                 od=_liczba(n.get("od"), 0), do=_liczba(n.get("do"), d_gry)))
    if kon:
        warstwy.append("drawbox=x=0:y=0:w=iw:h=ih:color=black@0.74:t=fill:enable='gte(t,%s)'" % _czas_ok(d_gry))
        if czysty_tekst(kon.get("tekst")):
            warstwy.append(_drawtext(teksty.plik(zawin(czysty_tekst(kon.get("tekst")), 14)), "hak.ttf", 120, "(w-text_w)/2",
                                     "(h-text_h)/2-90", kolor="0xF5B82E", obrys=8, od=d_gry, do=d + 1))
        if czysty_tekst(kon.get("pod")):
            warstwy.append(_drawtext(teksty.plik(zawin(czysty_tekst(kon.get("pod")), 26)), "maly.ttf", 58, "(w-text_w)/2",
                                     "(h/2)+120", od=d_gry, do=d + 1))
    f.append("[v0]" + (",".join(warstwy) if warstwy else "null") + ",format=yuv420p[v]")

    # --- muzyka
    muz = scen.get("muzyka") or None
    if muz and muz.get("plik"):
        plik_m = sciezka(muz.get("plik"))
        if not os.path.isfile(plik_m):
            raise BladMontazu("brak pliku muzyki: %s" % muz.get("plik"))
        args += ["-ss", _czas_ok(_liczba(muz.get("start"), 0)), "-i", plik_m]
        wej = max(0.0, _liczba(muz.get("wejscie"), 0.4))
        wyj = max(0.0, _liczba(muz.get("wyjscie"), 1.0))
        lancuch = "[%d:a]asetpts=PTS-STARTPTS,atrim=0:%s,volume=%.3f" % (idx, _czas_ok(d), _liczba(muz.get("glosnosc"), 0.3))
        if wej > 0:
            lancuch += ",afade=t=in:d=%s" % _czas_ok(wej)
        if wyj > 0:
            lancuch += ",afade=t=out:st=%s:d=%s" % (_czas_ok(max(0.0, d - wyj)), _czas_ok(wyj))
        lancuch += ",apad=whole_dur=%s" % _czas_ok(d)
        if muz.get("sciszanie", True) and ma_glos:
            wejscia_audio = [w.replace("[va]", "[va_]") for w in wejscia_audio]
            wejscia_audio.append("[va_]asplit=2[va][vsc]")
            wejscia_audio.append(lancuch + "[m0]")
            wejscia_audio.append("[m0][vsc]sidechaincompress=threshold=0.03:ratio=10:attack=15:release=350[ma]")
        else:
            wejscia_audio.append(lancuch + "[ma]")
        etykiety.append("[ma]")
        idx += 1

    if etykiety:
        f += wejscia_audio
        f.append("%samix=inputs=%d:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:%s[a]" % (
            "".join(etykiety), len(etykiety), _czas_ok(d)))
    else:
        args += ["-f", "lavfi", "-t", _czas_ok(d), "-i", "anullsrc=r=48000:cl=stereo"]
        f.append("[%d:a]anull[a]" % idx)

    args += ["-filter_complex", ";".join(f), "-map", "[v]", "-map", "[a]", "-t", _czas_ok(d),
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS), "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", wyjscie]
    return args, d


def zmontuj(scen, wyjscie, miniatura=None):
    """Montuje klip. Zwraca {"wideo", "miniatura", "czas", "rozmiar"}. Plik powstaje atomowo (najpierw .tmp.mp4)."""
    wyjscie = os.path.abspath(sciezka(wyjscie))
    os.makedirs(os.path.dirname(wyjscie), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="bc_montaz_")
    try:
        _kopiuj_czcionki(tmp)
        roboczy = os.path.join(tmp, "klip.mp4")
        args, d = zbuduj_polecenie(scen, roboczy, tmp)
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
        return {"wideo": wyjscie, "miniatura": mini, "czas": round(d, 2), "rozmiar": os.path.getsize(wyjscie)}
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
