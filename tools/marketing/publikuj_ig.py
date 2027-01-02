#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Publikowanie rolek na naszym Instagramie, prosto z harmonogramu w panelu (zgoda Karola, 1.01.2027).

    python tools/marketing/publikuj_ig.py plan                # co i kiedy wyjdzie
    python tools/marketing/publikuj_ig.py zgoda <id> [<id>…]  # dopisz filmy, które człowiek zaakceptował
    python tools/marketing/publikuj_ig.py wstrzymaj <id> [<id>…]  # człowiek powiedział „stop”; działa do ostatniej chwili
    python tools/marketing/publikuj_ig.py proba <id>          # wgraj bez publikowania i sprawdź, czy Instagram przyjmie
    python tools/marketing/publikuj_ig.py dziala              # pilnuj godzin i publikuj (w tle, jedno naraz)

Film, opis, pierwszy komentarz, okładka, termin i oznaczenie AI pochodzą z kolejki marketingu. Wychodzą tylko filmy
z listy zgody; sam wpis w harmonogramie nie wystarcza. Przed publikacją narzędzie sprawdza, czy filmu nie ma już na
koncie. Instagram nie planuje postów z API na później, więc o godzinę dba ten program i komputer musi być włączony.
Popularnej piosenki z biblioteki Instagrama nie da się tak dodać, a komentarza nie da się przypiąć.

Instagram pobiera film i okładkę z publicznego adresu, więc oba idą najpierw do Higgsfielda (wgranie jest darmowe).
Wgrywanie wprost z dysku (rupload) odrzucało filmy dłuższe niż około minuta: 51 s przeszło, 66 s nie (1.01.2027).
Stop: plik STOP_POSTY.txt w folderze danych, czyli „Instagram - zatrzymaj posty.cmd” w folderze z filmami.
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import komentarze as ig  # noqa: E402  (klucz i połączenie z Instagramem są wspólne)

STAN = os.path.join(ig.FOLDER, "publikacje.json")
ADRESY = os.path.join(ig.FOLDER, "adresy.json")
STOP = os.path.join(ig.FOLDER, "STOP_POSTY.txt")
ZAMEK = os.path.join(ig.FOLDER, "publikuje.txt")
PANEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "panel", "narzedzia", "marketing.py")
WCZESNIEJ = 600     # sekundy przed terminem, gdy zaczyna się wgrywanie
ODSTEP = 45 * 60    # najmniejsza przerwa przy nadrabianiu zaległości (części jednego odcinka mogą iść gęściej)


def mow(t):
    print("%s %s" % (dt.datetime.now().strftime("%d.%m %H:%M"), t), flush=True)


def klipy():
    w = {}
    for p in glob.glob(os.path.join(ig.DANE, "kolejka", "klip-*.json")):
        with open(p, encoding="utf-8") as f:
            k = json.load(f)
        w[k["id"]] = k
    return w


def _termin(k):
    return dt.datetime.fromisoformat(k["termin"]).timestamp() if k.get("termin") else None


def _wyszedl(k):
    return any(p.get("platforma") == "instagram" and p.get("stan") == "PUBLISHED" for p in (k.get("postiz") or {}).get("posty") or [])


def braki(k):
    """Czego brakuje filmowi, żeby mógł wyjść; pusty tekst = wszystko jest."""
    plik = os.path.join(ig.DANE, k.get("wideo") or "brak")
    opis = k.get("opis_instagram") or ""
    return ", ".join(t for t, zle in (
        ("nie jest na Instagram", "instagram" not in (k.get("platformy") or [])), ("nie ma filmu", not os.path.isfile(plik)),
        ("film ma ponad 300 MB", os.path.isfile(plik) and os.path.getsize(plik) > 300e6), ("nie ma opisu", not opis.strip()),
        ("opis ma ponad 2200 znaków", len(opis) > 2200), ("za dużo hashtagów", opis.count("#") > 30),
        ("nie ma okładki", not os.path.isfile(os.path.join(ig.DANE, k.get("miniatura") or "brak"))), ("nie ma terminu", not k.get("termin"))) if zle)


def do_wyjscia(stan, wszystkie=None):
    wszystkie = wszystkie or klipy()
    w = [wszystkie[i] for i in stan.get("zgoda", []) if i in wszystkie]
    return sorted((k for k in w if not _wyszedl(k) and k["id"] not in stan.get("wyszly", {}) and k.get("termin")), key=_termin)


def nastepny(stan, teraz):
    """Film, za który trzeba się teraz zabrać, i moment publikacji; albo (None, None)."""
    for k in do_wyjscia(stan):
        if stan.get("bledy", {}).get(k["id"], 0) >= 3 or braki(k):
            continue
        kiedy = _termin(k)
        if stan.get("ostatni"):  # po przerwie (wyłączony komputer) nie wrzucamy wszystkiego naraz
            kiedy = max(kiedy, stan["ostatni"]["kiedy"] + min(ODSTEP, max(60, abs(_termin(k) - stan["ostatni"]["termin"]))))
        return (k, kiedy) if teraz >= kiedy - WCZESNIEJ else (None, None)
    return None, None


# ------------------------------------------------------------------ Instagram

def juz_na_koncie(klucz, k):
    """Link do tego samego filmu, jeśli człowiek wrzucił go ręcznie (po pierwszym wierszu opisu)."""
    def wiersz(t):
        return re.sub(r"\W+", " ", (t or "").strip().split("\n")[0]).strip().lower()
    for m in ig._strony(klucz, "%s/%s/media" % (ig.WERSJA, klucz["konto"]), najwyzej=1, fields="caption,permalink", limit=60):
        if wiersz(m.get("caption")) and wiersz(m.get("caption")) == wiersz(k["opis_instagram"]):
            return m.get("permalink") or "jest"
    return None


def wystaw(plik):
    """Publiczny adres pliku; raz wystawiony plik nie idzie drugi raz."""
    znak = "%s-%d-%d" % (os.path.basename(plik), os.path.getsize(plik), int(os.path.getmtime(plik)))
    adresy = ig._czytaj(ADRESY, {})
    if znak not in adresy:
        sr = dict(os.environ)
        konto2 = os.path.join(ig.DANE, "higgsfield_konto2")
        if os.path.isdir(konto2):
            sr.update(HIGGSFIELD_CREDENTIALS_PATH=os.path.join(konto2, "credentials.json"), HIGGSFIELD_CONFIG_PATH=os.path.join(konto2, "config.json"))
        try:
            w = subprocess.run([shutil.which("higgsfield") or "higgsfield", "upload", "create", plik, "--json"], capture_output=True, text=True, encoding="utf-8", env=sr, timeout=600)
            adresy[znak] = json.loads(w.stdout)["url"]
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            raise ig.Blad("nie udało się wystawić pliku %s" % os.path.basename(plik)) from None
        ig._zapisz(ADRESY, adresy)
    return adresy[znak]


def plik_na_instagram(k):
    """Instagram przyjmuje filmy do 25 Mb/s; dla cięższych robi lżejszą kopię, oryginał zostaje."""
    plik = os.path.join(ig.DANE, k["wideo"])
    try:
        w = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=bit_rate", "-of", "csv=p=0", plik], capture_output=True, text=True, timeout=60)
        if int(w.stdout.strip() or 0) <= 20e6:
            return plik
    except (OSError, ValueError, subprocess.SubprocessError):
        return plik
    kopia = os.path.join(ig.FOLDER, "filmy", "%s-%d.mp4" % (k["id"], int(os.path.getmtime(plik))))
    if not os.path.isfile(kopia):
        os.makedirs(os.path.dirname(kopia), exist_ok=True)
        w = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", plik, "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-maxrate", "18M", "-bufsize", "24M", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", kopia + ".tmp.mp4"], capture_output=True, timeout=900)
        if w.returncode:
            raise ig.Blad("nie udało się zrobić lżejszej kopii filmu")
        os.replace(kopia + ".tmp.mp4", kopia)
    return kopia


def wgraj(klucz, k):
    """Wgrywa film jako poczekalnię (jeszcze niewidoczną). Zwraca jej numer, gdy Instagram powie, że jest gotowa."""
    pola = dict(media_type="REELS", video_url=wystaw(plik_na_instagram(k)), cover_url=wystaw(os.path.join(ig.DANE, k["miniatura"])),
                caption=k["opis_instagram"], share_to_feed=True)
    if k.get("ai"):
        pola["is_ai_generated"] = True
    nr = ig._wyslij(klucz, "%s/%s/media" % (ig.WERSJA, klucz["konto"]), **pola)["id"]
    for _ in range(60):
        s = ig._ig(klucz, "%s/%s" % (ig.WERSJA, nr), fields="status_code,status")
        if s.get("status_code") == "FINISHED":
            return nr
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            raise ig.Blad("Instagram odrzucił film: %s" % s.get("status", "bez opisu"))
        czekaj(10)
    raise ig.Blad("Instagram nie skończył przetwarzać filmu w 10 minut")


def czekaj(s):
    time.sleep(s)


def opublikuj(klucz, nr, k):
    """Publikuje poczekalnię. Po niejasnym błędzie sprawdza, czy film jednak nie wyszedł. Zwraca (numer, link)."""
    try:
        m = ig._wyslij(klucz, "%s/%s/media_publish" % (ig.WERSJA, klucz["konto"]), creation_id=nr)["id"]
    except ig.Blad:
        czekaj(20)
        if ig._ig(klucz, "%s/%s" % (ig.WERSJA, nr), fields="status_code").get("status_code") != "PUBLISHED":
            raise
        return None, juz_na_koncie(klucz, k) or ""
    try:
        return m, ig._ig(klucz, "%s/%s" % (ig.WERSJA, m), fields="permalink").get("permalink", "")
    except ig.Blad:
        return m, ""


def wpisz_do_panelu(k, link):
    w = subprocess.run([sys.executable, PANEL, "opublikowany", k["id"], "--platforma", "instagram", "--kiedy", dt.datetime.now().strftime("%Y-%m-%d %H:%M")]
                       + (["--link", link] if link.startswith("https://") else []), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return w.returncode == 0


def zapisz(stan):
    """Zapis z listą zgód prosto z dysku: człowiek mógł ją zmienić, gdy program czekał na godzinę publikacji."""
    if os.path.isfile(STAN):
        stan["zgoda"] = ig._czytaj(STAN, {}).get("zgoda", [])
    ig._zapisz(STAN, stan)


def wycofany(k):
    """Czy w czasie czekania ktoś cofnął zgodę, skasował termin albo przesunął film na później."""
    teraz = klipy().get(k["id"])
    return not teraz or k["id"] not in ig._czytaj(STAN, {}).get("zgoda", []) or not teraz.get("termin") or _termin(teraz) > _termin(k)


def zrob(k, kiedy, stan):
    """Cała droga jednego filmu: okładka, wgranie, publikacja o czasie, pierwszy komentarz, wpis w panelu."""
    klucz, media = ig.wez_klucz(), None
    link = juz_na_koncie(klucz, k)
    if link:
        mow("już jest na Instagramie, pomijam: %s" % k["tytul"])
    else:
        mow("wgrywam: %s" % k["tytul"])
        nr = wgraj(klucz, k)
        while time.time() < kiedy:
            czekaj(min(15, max(0.01, kiedy - time.time())))
        if os.path.exists(STOP):
            return
        if wycofany(k):
            mow("WSTRZYMANE w ostatniej chwili, nie publikuję: %s" % k["tytul"])
            return
        media, link = opublikuj(klucz, nr, k)
        mow("OPUBLIKOWANE: %s %s" % (k["tytul"], link))
        stan["ostatni"] = {"kiedy": time.time(), "termin": _termin(k)}
    stan.setdefault("wyszly", {})[k["id"]] = {"link": link, "kiedy": dt.datetime.now().isoformat(timespec="minutes")}
    zapisz(stan)  # zaraz po publikacji, żeby nic nie wyszło drugi raz
    if not wpisz_do_panelu(k, link):
        mow("UWAGA: nie udało się wpisać do panelu: %s" % k["id"])
    if k.get("komentarz") and media:
        try:
            stan["wyszly"][k["id"]]["komentarz"] = ig._wyslij(klucz, "%s/%s/comments" % (ig.WERSJA, media), message=k["komentarz"]).get("id")
            zapisz(stan)
        except ig.Blad as e:
            mow("UWAGA: film wyszedł, ale bez pierwszego komentarza: %s" % e)


def dziala(raz=False):
    z = ig.zamek(ZAMEK)
    if not z:
        return "publikowanie już działa w innym oknie"
    try:
        for k in do_wyjscia(ig._czytaj(STAN, {})):
            mow("w planie na %s: %s%s" % (dt.datetime.fromisoformat(k["termin"]).strftime("%d.%m %H:%M"), k["tytul"], "  ! NIE WYJDZIE: " + braki(k) if braki(k) else ""))
        while True:
            if os.path.exists(STOP):
                return "zatrzymane plikiem STOP_POSTY.txt"
            stan = ig._czytaj(STAN, {})
            k, kiedy = nastepny(stan, time.time())
            if k:
                try:
                    zrob(k, kiedy, stan)
                except ig.Blad as e:
                    ile = stan.setdefault("bledy", {})[k["id"]] = stan.get("bledy", {}).get(k["id"], 0) + 1
                    zapisz(stan)
                    mow("BŁĄD (%d z 3) przy „%s”: %s" % (ile, k["tytul"], e))
                    if e.kod == 190:
                        return "STOP: klucz nie działa, trzeba wkleić nowy"
                    czekaj(120)
            elif raz:
                return "na teraz nie ma nic"
            elif not do_wyjscia(stan):
                return "wszystkie filmy z listy zgody wyszły"
            else:
                czekaj(20)
    finally:
        z.close()


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="polecenie", required=True)
    sub.add_parser("plan")
    sub.add_parser("dziala")
    for n in ("zgoda", "wstrzymaj", "proba"):
        sub.add_parser(n).add_argument("id", nargs="+")
    a = ap.parse_args()
    stan = ig._czytaj(STAN, {})
    try:
        if a.polecenie == "dziala":
            powod = dziala()
            print(powod, flush=True)
            return 1 if powod.startswith("STOP") else 0
        if a.polecenie == "zgoda":
            znane = klipy()
            for i in a.id:
                if i not in znane:
                    raise ig.Blad("nie ma takiego filmu: %s" % i)
                if i not in stan.setdefault("zgoda", []):
                    stan["zgoda"].append(i)
            ig._zapisz(STAN, stan)
        if a.polecenie == "wstrzymaj":
            stan["zgoda"] = [i for i in stan.get("zgoda", []) if i not in a.id]
            ig._zapisz(STAN, stan)
        if a.polecenie == "proba":
            for i in a.id:
                k = klipy()[i]
                t = time.time()
                wgraj(ig.wez_klucz(), k)
                print("przyjęty, NIE opublikowany (%d s): %s" % (time.time() - t, k["tytul"]), flush=True)
            return 0
        for k in do_wyjscia(stan):
            print("%s  %s%s" % (dt.datetime.fromisoformat(k["termin"]).strftime("%d.%m %H:%M"), k["tytul"], "  ! " + braki(k) if braki(k) else ""))
    except ig.Blad as e:
        print("BŁĄD: %s" % e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
