#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Arkusz WSZYSTKIEGO, co jest wymodelowane z ekwipunku kota: bronie (Las, Bagno, Dżungla, Unique), tarcze i zestawy
zbroi na kocie — jedna plansza JPG z jednolitych renderów Blendera (to samo światło i kąt 3/4, przedmiot wypełnia
kafelek, ciemne neutralne tło), z nazwą po polsku i paskiem koloru rzadkości (zwykły szary, rzadki niebieski,
epicki fioletowy, legendarny złoty, Unique tęczowy).

    # z głównego folderu repozytorium; Blender 5.0 w tle pod wspólną blokadą (jedna instancja naraz), Pillow
    python -B swiat/postacie/arkusz_wszystkiego.py                     # oba pliki do swiat/postacie/wynik/_zestawienie/
    python -B swiat/postacie/arkusz_wszystkiego.py --data 0312         # przyrostek nazwy pliku (domyślnie dzisiejsza DDMM)
    python -B swiat/postacie/arkusz_wszystkiego.py --odnow             # wyrenderuj wszystko od nowa (zwykle tylko zmienione)
    python -B swiat/postacie/arkusz_wszystkiego.py --bez-renderu       # tylko złożenie arkusza z rendererów roboczych
    python -B swiat/postacie/arkusz_wszystkiego.py --wyj <folder> --robocze <folder>

Wynik: wszystko_<DDMM>.jpg (ok. 3840 px szerokości: bronie trzech krain obok siebie, Unique i tarcze w jednym pasie,
zestawy na kocie w dwóch rzędach) oraz wszystko_<DDMM>_telefon.jpg (1600 px: te same kafelki w pięciu kolumnach,
krainy jedna pod drugą).

Skąd dane (nic nie jest tu wpisane na stałe poza nazwami zestawów i napisami arkusza):
  - bronie i tarcze: swiat/postacie/bronie_klas_roblox.bronie() — lista modeli, które gra faktycznie wgrywa (pliki GLB,
    wszystkie siatki: bryła główna, Swiec_*, Orbita_*, Cieciwa; cięciwa łuku spoza siatki dorysowana z danych modelu),
    nazwy, klasy i rzadkość z bronie_klas_sklep.json i bronie_unique_sklep.json (brak pola rzadkosc = zwykły);
  - zestawy na kocie: Wojownik z pula_wojownika_stroje.przedmioty_gry() (moduł StrojeKotaWojownika.luau), Mag i
    Zwiadowca z modułu Pawła src/shared/StrojeKota.luau (tylko odczyt) z poprawkami nakryć głowy z naszego modułu;
    kot rasy „czlowiek” (zwykły kot) w pozie spoczynkowej, wszystkie w tej samej skali (pula_wojownika_stroje.
    postac_w_stroju).
Rendery robocze (PNG) leżą poza repozytorium (folder tymczasowy) i są używane ponownie, dopóki model albo moduły
strojów nie zmieniły się później niż render — po nowych modelach wystarczy puścić to samo polecenie.
Nic nie jest wgrywane do Roblox i nie dotyka Studio; katalogi, moduły Luau i modele pozostają bez zmian.
"""
import argparse
import colorsys
import datetime
import json
import math
import os
import subprocess
import sys
import tempfile

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True

from swiat.biblioteka.podglad import blender_exe, zajmij_blender, zwolnij_blender  # noqa: E402

SKRYPT = os.path.join(TU, "arkusz_wszystkiego_blender.py")
WYNIK = os.path.join(TU, "wynik", "_zestawienie")
KATALOG_KLAS = os.path.join(TU, "bronie_klas_sklep.json")
KATALOG_UNIQUE = os.path.join(TU, "bronie_unique_sklep.json")
MODULY_STROJOW = (os.path.join(REPO, "src", "shared", "StrojeKota.luau"),
                  os.path.join(REPO, "swiat", "stroje_proba", "zrodla", "StrojeKotaWojownika.luau"),
                  os.path.join(TU, "pula_wojownika.py"), os.path.join(TU, "pula_wojownika_stroje.py"))

DATA_ARKUSZA = "3.12.2026"
BRAKI = "Jeszcze nie ma: zbroje Bagna i Dżungli (wszystkie klasy) i zbroje Unique — robi agent Pawła"
RASA_KOTA = "czlowiek"                                   # zwykły kot
KIERUNEK_PRZEDMIOTU = (-0.8, 0.30, 1.0)                  # dane (Y w górę, przód +Z): od przedmiotu ku kamerze, kąt 3/4
KIERUNEK_KOTA = (-0.75, 0.1, 1.0)                        # jak „trzy_czwarte” w rasy_plansze.py
WYS_KOTA = (-0.35, 7.9)                                  # zakres wysokości kadru kota (stud): stopy … czubek nakrycia
SZER_KOTA = 5.4                                          # szerokość wycinka kadru kota (stud)
KRAINY = (("las", "Las"), ("bagno", "Bagno"), ("dzungla", "Dżungla"))
KLASY = (("wojownik", "Wojownik"), ("zwiadowca", "Zwiadowca"), ("mag", "Mag"))
RANGA = {"zwykly": 0, "rzadki": 1, "epicki": 2, "legendary": 3, "unique": 4}
KOLOR_RZADKOSCI = {"zwykly": "#9AA1AD", "rzadki": "#3C8CF0", "epicki": "#A855F7", "legendary": "#F5B301"}
OPIS_RZADKOSCI = (("zwykly", "zwykły"), ("rzadki", "rzadki"), ("epicki", "epicki"), ("legendary", "legendarny"),
                  ("unique", "Unique"))
ZESTAWY_WOJOWNIKA = (("podworkowy", "Podwórkowy"), ("targowy", "Targowy"), ("kuchenny", "Kuchenny"),
                     ("mleczarz", "Mleczarz"), ("giermek", "Giermek"))
POZIOM_WOJOWNIKA = {"podworkowy": 1, "targowy": 3, "kuchenny": 5, "mleczarz": 7, "giermek": 10}
POZIOM_MAGA_ZWIADOWCY = (1, 3, 6, 9)
TLO, KARTA, TEKST, TEKST2 = "#14151B", "#1F2028", "#ECEEF4", "#9AA0AD"


def log(*a):
    print("ARKUSZ |", *a, flush=True)


# ------------------------------------------------------------------------------------------------ dane
def zbierz_przedmioty():
    """[{id, nazwa, klasa, chwyt, kraina (las|bagno|dzungla|unique), slot, rzadkosc, glb, cieciwa, kierunek}] —
    bronie i tarcze w kolejności: kraina, klasa, ranga rzadkości, kolejność katalogu."""
    from swiat.postacie import bronie_klas_roblox as R
    katalog = {}
    for sciezka in (KATALOG_KLAS, KATALOG_UNIQUE):
        with open(sciezka, encoding="utf-8") as f:
            for v in json.load(f)["przedmioty"]:
                katalog[v["id"]] = v
    wynik = []
    for nr, b in enumerate(R.bronie()):
        m = katalog[b["id"]]
        rz = m.get("rzadkosc") or "zwykly"
        kraina = "unique" if rz == "unique" else (m.get("kraina") or m.get("stopien") or "las")
        wynik.append({"id": b["id"], "nazwa": m["nazwa"], "klasa": m["klasa"], "chwyt": b["chwyt"], "kraina": kraina,
                      "slot": m["slot"], "rzadkosc": rz, "glb": b["glb"], "cieciwa": b.get("cieciwa"), "nr": nr,
                      "kierunek": list(KIERUNEK_PRZEDMIOTU)})
    kol_kl = [k for k, _ in KLASY]
    kol_kr = [k for k, _ in KRAINY] + ["unique"]
    wynik.sort(key=lambda p: (kol_kr.index(p["kraina"]), kol_kl.index(p["klasa"]), RANGA[p["rzadkosc"]], p["nr"]))
    return wynik


def _wpis_stroju(d, bryly_ze_spec):
    return {"bryly": bryly_ze_spec(d["czesci"]), "uszy": d.get("uszy"), "ukrywa": d.get("ukrywa"),
            "zakrywa": d.get("zakrywa")}


def zbierz_zestawy():
    """[{id, klasa, zestaw, nazwa, nazwa_pl, poziom, wpisy}] — 5 zestawów Wojownika, 4 Maga, 4 Zwiadowcy (każdy: hełm,
    klata, rękawice, pas, buty jako wpisy dla pula_wojownika_stroje.postac_w_stroju)."""
    from swiat.postacie import pula_wojownika_stroje as S
    wynik = []
    gra = S.przedmioty_gry()
    for z, nazwa in ZESTAWY_WOJOWNIKA:
        wynik.append({"id": "wszystko_wojownik_" + z, "klasa": "wojownik", "zestaw": z, "nazwa": nazwa,
                      "poziom": POZIOM_WOJOWNIKA[z],
                      "wpisy": [dict(w, bryly=w["bryly"]) for pid, zz, r, w in gra if zz == z]})
    nakrycia, _ = S.nakrycia_glowy()                      # hełmy z poprawkami naszego modułu (tak jak w grze)
    pawel = S._luau_dane(S.MODUL_PAWLA, 'local FOLDER = "StrojKota"')
    przedm = pawel["przedmioty"]
    kolory = S.kolory_pawla()
    for d in przedm.values():
        if d.get("uszy"):
            d["uszy"] = {k: S._kolor(v, kolory) for k, v in d["uszy"].items()}
    for klasa in ("mag", "zwiadowca"):
        nr = 0
        for z in pawel["kolejnoscZestawow"]:
            if z in (pawel.get("wyjatkowe") or {}) or not z.startswith("mag" if klasa == "mag" else "zwiad"):
                continue
            ids = pawel["zestawy"][z]
            wpisy = [_wpis_stroju(nakrycia.get(i, przedm[i]) if przedm[i].get("slot") == "Helmet" else przedm[i],
                                  S.bryly_ze_spec) for i in ids]
            wynik.append({"id": "wszystko_" + z, "klasa": klasa, "zestaw": z, "nazwa": pawel["nazwyZestawow"][z],
                          "poziom": POZIOM_MAGA_ZWIADOWCY[nr], "wpisy": wpisy})
            nr += 1
    return wynik


def najnowszy(sciezki):
    return max((os.path.getmtime(s) for s in sciezki if os.path.isfile(s)), default=0.0)


# ------------------------------------------------------------------------------------------------ rendery
def renderuj(przedmioty, zestawy, robocze, odnow, probki, rozmiar_p=1100, rozmiar_k=1500):
    """Brakujące albo nieaktualne rendery PNG (jedno uruchomienie Blendera pod wspólną blokadą)."""
    os.makedirs(robocze, exist_ok=True)
    podpis = json.dumps([KIERUNEK_PRZEDMIOTU, KIERUNEK_KOTA, WYS_KOTA, rozmiar_p, rozmiar_k])
    plik_podpisu = os.path.join(robocze, "podpis.json")
    try:
        with open(plik_podpisu, encoding="utf-8") as f:
            odnow = odnow or f.read() != podpis             # zmienione ustawienia kadru → wszystko od nowa
    except OSError:
        odnow = True
    with open(plik_podpisu, "w", encoding="utf-8") as f:
        f.write(podpis)
    zad_p, zad_k, mod_k = [], {}, najnowszy(MODULY_STROJOW)
    for p in przedmioty:
        p["png"] = os.path.join(robocze, "p_%s.png" % p["id"])
        akt = os.path.isfile(p["png"]) and os.path.getmtime(p["png"]) >= os.path.getmtime(p["glb"])
        if p.get("cieciwa"):                              # cięciwa jest w danych modelu, nie w GLB
            akt = akt and os.path.getmtime(p["png"]) >= najnowszy([os.path.join(TU, "bronie_klas.py"),
                                                                    os.path.join(TU, "bronie_gladkie.py")])
        akt = akt and os.path.getmtime(p["png"]) >= os.path.getmtime(SKRYPT)
        if odnow or not akt:
            zad_p.append({"id": p["id"], "glb": p["glb"], "kierunek": p["kierunek"], "wyj": p["png"],
                          "rozmiar": rozmiar_p, "cieciwa": p.get("cieciwa")})
    modele = []
    for z in zestawy:
        z["png"] = os.path.join(robocze, "k_%s.png" % z["id"])
        akt = os.path.isfile(z["png"]) and os.path.getmtime(z["png"]) >= max(mod_k, os.path.getmtime(SKRYPT))
        if odnow or not akt:
            from swiat.postacie import pula_wojownika_stroje as S
            modele.append(S.postac_w_stroju(RASA_KOTA, z["wpisy"], z["id"], "Kot w zestawie " + z["nazwa"]))
            zad_k[z["id"]] = z["png"]
    if not zad_p and not zad_k:
        log("rendery robocze aktualne (%d przedmiotów, %d zestawów)" % (len(przedmioty), len(zestawy)))
        return
    zadania = {"probki": probki, "przedmioty": zad_p}
    if zad_k:
        from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
        plik_pak = os.path.join(robocze, "pakiet_kotow.json")
        zapisz_json(pakiet(modele), plik_pak)
        zadania["koty"] = {"pakiet": plik_pak, "rozmiar": rozmiar_k, "wys": list(WYS_KOTA),
                           "kierunek": list(KIERUNEK_KOTA), "modele": zad_k}
    plik_zad = os.path.join(robocze, "zadania.json")
    with open(plik_zad, "w", encoding="utf-8") as f:
        json.dump(zadania, f, ensure_ascii=False)
    log("Blender: %d przedmiotów, %d zestawów na kocie do wyrenderowania" % (len(zad_p), len(zad_k)))
    polecenie = [blender_exe(), "-b", "--factory-startup", "--python-exit-code", "1", "--python", SKRYPT, "--",
                 plik_zad]
    blokada = zajmij_blender()
    try:
        r = subprocess.run(polecenie, capture_output=True, timeout=60 * 60,
                           creationflags=0x08000000 if os.name == "nt" else 0)
    finally:
        zwolnij_blender(blokada)
    tekst = (r.stdout + r.stderr).decode("utf-8", "replace")
    bledy = [l for l in tekst.splitlines() if "BLAD" in l]
    for l in bledy:
        log(l)
    if r.returncode != 0:
        print("\n".join(tekst.splitlines()[-30:]))
        raise SystemExit("arkusz_wszystkiego: Blender zakończył się błędem (kod %d)" % r.returncode)


# ------------------------------------------------------------------------------------------------ rysowanie (Pillow)
def _czcionka(rozmiar, gruba=False):
    from PIL import ImageFont
    for nazwa in (("segoeuib.ttf" if gruba else "segoeui.ttf"), ("arialbd.ttf" if gruba else "arial.ttf")):
        try:
            return ImageFont.truetype(os.path.join(r"C:\Windows\Fonts", nazwa), rozmiar)
        except OSError:
            continue
    return ImageFont.load_default()


def _zawin(tekst, font, maks, linie=2):
    """Zawija tekst do `linie` linii o szerokości do `maks` px; zwraca listę linii albo None, gdy się nie mieści."""
    from PIL import Image, ImageDraw
    dr = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    slowa, wynik, bie = tekst.split(), [], ""
    for s in slowa:
        probna = (bie + " " + s).strip()
        if dr.textlength(probna, font=font) <= maks or not bie:
            bie = probna
        else:
            wynik.append(bie)
            bie = s
    wynik.append(bie)
    if len(wynik) > linie or any(dr.textlength(l, font=font) > maks for l in wynik):
        return None
    return wynik


def tekst_w_ramce(tekst, maks, linie=2, od=24, do=15, gruba=True):
    """(font, linie) — największy font z przedziału, przy którym tekst mieści się w `linie` liniach o szerokości maks."""
    for rozm in range(od, do - 1, -1):
        f = _czcionka(rozm, gruba)
        w = _zawin(tekst, f, maks, linie)
        if w:
            return f, w
    f = _czcionka(do, gruba)
    return f, [tekst]


def pasek_teczowy(w, h):
    import numpy as np
    from PIL import Image
    t = np.linspace(0.0, 1.0, w)
    kol = np.array([colorsys.hsv_to_rgb(0.95 * x, 0.85, 1.0) for x in t])
    return Image.fromarray((np.tile(kol[None, :, :], (h, 1, 1)) * 255).astype("uint8"), "RGB")


def tlo_karty(w, h, promien):
    """Karta kafelka: ciemne neutralne tło z delikatnym rozjaśnieniem za przedmiotem, zaokrąglone rogi."""
    import numpy as np
    from PIL import Image, ImageDraw
    yy, xx = np.mgrid[0:h, 0:w].astype("float32")
    d = np.sqrt(((xx - w / 2) / (w * 0.75)) ** 2 + ((yy - h * 0.42) / (h * 0.65)) ** 2)
    jas = np.clip(1.0 - d, 0.0, 1.0)[..., None]
    krawedz, srodek = np.array((27, 28, 36), "float32"), np.array((52, 54, 68), "float32")
    obraz = Image.fromarray((krawedz + (srodek - krawedz) * jas).astype("uint8"), "RGB").convert("RGBA")
    maska = Image.new("L", (w, h), 0)
    ImageDraw.Draw(maska).rounded_rectangle((0, 0, w - 1, h - 1), promien, fill=255)
    obraz.putalpha(maska)
    return obraz


def wytnij_przedmiot(sciezka):
    """Render przedmiotu przycięty do widocznej części."""
    from PIL import Image
    im = Image.open(sciezka).convert("RGBA")
    bb = im.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox()
    return im.crop(bb) if bb else im


KADR_KOTA = None                                       # wspólny wycinek kadru kotów (ustala ustal_kadr_kotow)


def ustal_kadr_kotow(zestawy, margines=0.04):
    """Jeden wycinek dla wszystkich zestawów: suma widocznych części ze wszystkich renderów kotów (te same kadry
    ortogonalne, więc jedna skala i wspólna linia stóp) plus margines."""
    global KADR_KOTA
    from PIL import Image
    x0 = y0 = 10 ** 9
    x1 = y1 = -1
    for z in zestawy:
        im = Image.open(z["png"]).convert("RGBA")
        bb = im.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox()
        if bb:
            x0, y0, x1, y1 = min(x0, bb[0]), min(y0, bb[1]), max(x1, bb[2]), max(y1, bb[3])
    m = round(margines * (x1 - x0))
    KADR_KOTA = (max(0, x0 - m), max(0, y0 - m), min(im.width, x1 + m), min(im.height, y1 + m))
    return KADR_KOTA


def wytnij_kota(sciezka):
    """Wspólny wycinek kadru kota (ta sama skala i linia stóp dla wszystkich zestawów); bez ustal_kadr_kotow() —
    pełna wysokość i środkowa część o szerokości SZER_KOTA studa."""
    from PIL import Image
    im = Image.open(sciezka).convert("RGBA")
    if KADR_KOTA:
        return im.crop(KADR_KOTA)
    bok = WYS_KOTA[1] - WYS_KOTA[0]
    w = round(im.width * SZER_KOTA / bok)
    x0 = (im.width - w) // 2
    return im.crop((x0, 0, x0 + w, im.height))


def kafelek(sciezka, w, h, nazwa, rzadkosc, kot=False, podpis2=None, podpis_wys=None, pasek=None, kadr=None):
    """Karta: render przedmiotu (wypełnia pole obrazu) + nazwa po polsku + pasek koloru rzadkości na dole."""
    from PIL import Image, ImageDraw, ImageFilter
    pasek = pasek or max(8, round(w * 0.04))
    podpis_wys = podpis_wys or (round(w * 0.30) if not podpis2 else round(w * 0.36))
    k = tlo_karty(w, h, round(w * 0.05))
    pole_h = h - podpis_wys - pasek
    pad = round(w * 0.045)
    if kot:
        im = kadr or wytnij_kota(sciezka)
        skala = (pole_h - pad) / im.height
        sz = (max(1, round(im.width * skala)), max(1, round(im.height * skala)))
        im = im.resize(sz, Image.LANCZOS)
        poz = ((w - sz[0]) // 2, pole_h - sz[1])
        cien = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(cien).ellipse((w * 0.2, pole_h - pad * 1.1, w * 0.8, pole_h + pad * 0.55), fill=(0, 0, 0, 150))
        k = Image.alpha_composite(k, cien.filter(ImageFilter.GaussianBlur(pad * 0.5)))
    else:
        im = kadr or wytnij_przedmiot(sciezka)
        skala = min((w - 2 * pad) / im.width, (pole_h - 2 * pad) / im.height)
        sz = (max(1, round(im.width * skala)), max(1, round(im.height * skala)))
        im = im.resize(sz, Image.LANCZOS)
        poz = ((w - sz[0]) // 2, (pole_h - sz[1]) // 2)
        cien = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        cien.paste((0, 0, 0, 190), (poz[0] + round(w * 0.012), poz[1] + round(w * 0.018)), im.getchannel("A").point(
            lambda v: 255 if v > 40 else 0))
        k = Image.alpha_composite(k, cien.filter(ImageFilter.GaussianBlur(max(2, w * 0.012))))
    warstwa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    warstwa.paste(im, poz, im)
    k = Image.alpha_composite(k, warstwa)
    dr = ImageDraw.Draw(k)
    maks = w - 2 * pad
    if podpis2:
        f1, l1 = tekst_w_ramce(nazwa, maks, 1, od=round(w * 0.075), do=round(w * 0.05))
        f2 = _czcionka(max(13, round(w * 0.052)), False)
        y = pole_h + round(podpis_wys * 0.12)
        for l in l1:
            dr.text((w / 2 - dr.textlength(l, font=f1) / 2, y), l, font=f1, fill=TEKST)
            y += f1.size + 3
        dr.text((w / 2 - dr.textlength(podpis2, font=f2) / 2, y + 2), podpis2, font=f2, fill=TEKST2)
    else:
        f1, l1 = tekst_w_ramce(nazwa, maks, 2, od=round(w * 0.092), do=round(w * 0.058))
        wys = len(l1) * (f1.size + 3)
        y = pole_h + (podpis_wys - wys) // 2
        for l in l1:
            dr.text((w / 2 - dr.textlength(l, font=f1) / 2, y), l, font=f1, fill=TEKST)
            y += f1.size + 3
    if rzadkosc == "unique":
        k.paste(pasek_teczowy(w, pasek), (0, h - pasek))
    else:
        dr.rectangle((0, h - pasek, w, h), fill=KOLOR_RZADKOSCI[rzadkosc])
    maska = Image.new("L", (w, h), 0)                                  # przytnij pasek do zaokrąglonych rogów karty
    ImageDraw.Draw(maska).rounded_rectangle((0, 0, w - 1, h - 1), round(w * 0.05), fill=255)
    k.putalpha(Image.composite(k.getchannel("A"), Image.new("L", (w, h), 0), maska))
    return k


class Plotno:
    """Duże płótno z kursorem pionowym; po złożeniu przycinane do zajętej wysokości."""

    def __init__(self, szer, wys_maks=16000):
        from PIL import Image, ImageDraw
        self.W = szer
        self.im = Image.new("RGB", (szer, wys_maks), TLO)
        self.dr = ImageDraw.Draw(self.im)
        self.y = 0

    def tekst(self, x, y, t, rozm, kolor=TEKST, gruba=False, kotwica="la"):
        self.dr.text((x, y), t, font=_czcionka(rozm, gruba), fill=kolor, anchor=kotwica)

    def szerokosc(self, t, rozm, gruba=False):
        return self.dr.textlength(t, font=_czcionka(rozm, gruba))

    def kafelek(self, k, x, y):
        self.im.paste(k, (round(x), round(y)), k)

    def naglowek(self, x, y, szer, tytul, licznik, rozm=52, kolor="#2E3142"):
        """Pasek sekcji: tytuł po lewej, liczba po prawej."""
        h = round(rozm * 1.5)
        self.dr.rounded_rectangle((x, y, x + szer, y + h), round(h * 0.2), fill=kolor)
        self.tekst(x + rozm * 0.5, y + h / 2, tytul, rozm, TEKST, True, "lm")
        if licznik:
            self.tekst(x + szer - rozm * 0.5, y + h / 2, licznik, round(rozm * 0.72), TEKST2, False, "rm")
        return y + h

    def podnaglowek(self, x, y, szer, tytul, licznik="", rozm=34):
        self.tekst(x, y, tytul, rozm, TEKST, True)
        if licznik:
            self.tekst(x + self.szerokosc(tytul, rozm, True) + rozm * 0.6, y + rozm * 0.12, licznik, round(rozm * 0.75),
                       TEKST2)
        self.dr.line((x, y + rozm * 1.45, x + szer, y + rozm * 1.45), fill="#3A3D50", width=2)
        return y + round(rozm * 1.75)

    def zapisz(self, sciezka, y_koniec, jakosc=85, limit_mb=4.0):
        im = self.im.crop((0, 0, self.W, y_koniec))
        for q in (jakosc, 82, 78, 74, 70):
            im.save(sciezka, "JPEG", quality=q, optimize=True, progressive=True)
            if os.path.getsize(sciezka) <= limit_mb * 1024 * 1024:
                break
        return im.size


def legenda(pl, x, y, rozm=26):
    """Rząd: kwadraciki kolorów rzadkości z nazwami. Zwraca x końca."""
    x, y = round(x), round(y)
    for kl, nazwa in OPIS_RZADKOSCI:
        if kl == "unique":
            pl.im.paste(pasek_teczowy(rozm, rozm), (x, y))
        else:
            pl.dr.rectangle((x, y, x + rozm, y + rozm), fill=KOLOR_RZADKOSCI[kl])
        pl.tekst(x + rozm * 1.35, y + rozm / 2, nazwa, round(rozm * 0.95), TEKST2, False, "lm")
        x += round(rozm * 1.35 + pl.szerokosc(nazwa, round(rozm * 0.95)) + rozm * 1.2)
    return x


def liczby(przedmioty, zestawy):
    bronie = [p for p in przedmioty if p["slot"] != "OffHand"]
    tarcze = [p for p in przedmioty if p["slot"] == "OffHand"]
    kraina = {k: len([p for p in bronie if p["kraina"] == k]) for k in [k for k, _ in KRAINY] + ["unique"]}
    return {"bronie": len(bronie), "tarcze": len(tarcze), "zestawy": len(zestawy), "czesci": 5 * len(zestawy),
            "kraina": kraina, "modele": len(przedmioty)}


def nazwa_klasy(k):
    return dict(KLASY)[k]


def naglowek_arkusza(pl, n, M, tel):
    t = "BLOCKY & CRYCKET — wszystko wymodelowane (%s)" % DATA_ARKUSZA
    if tel:
        pl.tekst(M, M * 0.8, "BLOCKY & CRYCKET", 58, TEKST, True)
        pl.tekst(M, M * 0.8 + 70, "wszystko wymodelowane (%s)" % DATA_ARKUSZA, 40, TEKST, True)
        y = M * 0.8 + 130
    else:
        pl.tekst(M, M * 0.55, t, 92, TEKST, True)
        y = M * 0.55 + 118
    k = n["kraina"]
    linia = ("Bronie %d (Las %d · Bagno %d · Dżungla %d · Unique %d)  |  Tarcze %d  |  Zestawy na kocie %d (%d części)"
             % (n["bronie"], k["las"], k["bagno"], k["dzungla"], k["unique"], n["tarcze"], n["zestawy"], n["czesci"]))
    if tel:
        for l in ("Bronie %d: Las %d · Bagno %d · Dżungla %d · Unique %d" % (n["bronie"], k["las"], k["bagno"],
                                                                              k["dzungla"], k["unique"]),
                  "Tarcze %d  |  Zestawy na kocie %d (%d części)" % (n["tarcze"], n["zestawy"], n["czesci"])):
            pl.tekst(M, y, l, 30, TEKST2)
            y += 40
        y += 6
        legenda(pl, M, y, 22)
        return round(y + 50)
    pl.tekst(M, y, linia, 44, TEKST2)
    legenda(pl, M, y + 66, 30)
    return round(y + 66 + 68)


# ------------------------------------------------------------------------------------------------ układ: komputer
def zloz_pc(przedmioty, zestawy, n, cel):
    W, M, LEWA, ODSTEP = 3840, 44, 64, 40
    pl = Plotno(W)
    y = round(naglowek_arkusza(pl, n, M, False))
    bronie = [p for p in przedmioty if p["slot"] != "OffHand" and p["kraina"] != "unique"]
    uniq = [p for p in przedmioty if p["slot"] != "OffHand" and p["kraina"] == "unique"]
    tarcze = [p for p in przedmioty if p["slot"] == "OffHand"]
    tarcze.sort(key=lambda p: (["bagno", "dzungla", "unique"].index(p["kraina"]), RANGA[p["rzadkosc"]], p["nr"]))
    # --- bronie: trzy krainy obok siebie, rzędy = klasy
    y = pl.naglowek(M, y, W - 2 * M, "Bronie — Las / Bagno / Dżungla", "%d broni  ·  rzędy: Wojownik, Zwiadowca, Mag"
                    % len(bronie)) + 22
    dost = W - 2 * M - LEWA - 2 * ODSTEP
    krok = dost / 15.0
    kw, kh = round(krok - 10), 400
    y_blokow = y
    for ik, (kr, nazwa_kr) in enumerate(KRAINY):
        x0 = M + LEWA + ik * (5 * krok + ODSTEP)
        lista = [p for p in bronie if p["kraina"] == kr]
        yy = pl.podnaglowek(round(x0), y_blokow, round(5 * krok - 10), nazwa_kr, "%d broni" % len(lista), 38)
        for ir, (kl, nazwa_kl) in enumerate(KLASY):
            wiersz = [p for p in lista if p["klasa"] == kl]
            for ic, p in enumerate(wiersz):
                pl.kafelek(kafelek(p["png"], kw, kh, p["nazwa"], p["rzadkosc"]), round(x0 + ic * krok),
                           yy + ir * (kh + 12))
            if ik == 0:                                                   # podpis klasy z lewej strony (obrócony)
                from PIL import Image, ImageDraw
                f = _czcionka(34, True)
                t = nazwa_kl.upper()
                tw = round(pl.dr.textlength(t, font=f)) + 8
                tmp = Image.new("RGBA", (tw, 46), (0, 0, 0, 0))
                ImageDraw.Draw(tmp).text((4, 2), t, font=f, fill=TEKST2)
                tmp = tmp.rotate(90, expand=True)
                pl.im.paste(tmp, (M + 8, yy + ir * (kh + 12) + (kh - tmp.height) // 2), tmp)
        y_koniec_bloku = yy + 3 * (kh + 12)
    y = y_koniec_bloku + 24
    # --- Unique i tarcze w jednym pasie
    x_u = M + LEWA
    x_t = x_u + 3 * krok + ODSTEP
    y0 = y
    pl.dr.rounded_rectangle((M, y0, W - M, y0 + 66), 14, fill="#2E3142")
    pl.tekst(M + 26, y0 + 33, "Bronie Unique", 46, TEKST, True, "lm")
    pl.tekst(x_u + 3 * krok - 20, y0 + 33, "%d" % len(uniq), 32, TEKST2, False, "rm")
    pl.tekst(x_t, y0 + 33, "Tarcze", 46, TEKST, True, "lm")
    pl.tekst(W - M - 26, y0 + 33, "%d tarcz (w tym %d Unique)" % (len(tarcze),
                                                               len([t for t in tarcze if t["rzadkosc"] == "unique"])),
             32, TEKST2, False, "rm")
    y = y0 + 66 + 22
    for ic, p in enumerate(uniq):
        pl.kafelek(kafelek(p["png"], kw, kh, p["nazwa"], p["rzadkosc"]), round(x_u + ic * krok), y)
    for ic, p in enumerate(tarcze):
        pl.kafelek(kafelek(p["png"], kw, kh, p["nazwa"], p["rzadkosc"]), round(x_t + ic * krok), y)
    y += kh + 40
    # --- zestawy na kocie: 8 kolumn, wiersz 1 Wojownik, wiersz 2 Mag + Zwiadowca
    y = pl.naglowek(M, y, W - 2 * M, "Zestawy na kocie (Las)", "%d zestawów × 5 części (hełm, klata, rękawice, pas, buty)"
                    % len(zestawy)) + 20
    krok_z = (W - 2 * M) / 8.0
    zw, zh, pole = round(krok_z - 16), 800, 800
    grupy = [("wojownik", 0, 0), ("mag", 0, 1), ("zwiadowca", 4, 1)]
    wys_wiersza = {0: None, 1: None}
    yy = {0: y, 1: None}
    for kl, kol0, wiersz in grupy:
        if yy[wiersz] is None:
            yy[wiersz] = yy[0] + (zh + 76) * wiersz
        lista = [z for z in zestawy if z["klasa"] == kl]
        x0 = M + kol0 * krok_z
        pl.podnaglowek(round(x0), yy[wiersz], round(len(lista) * krok_z - 16), nazwa_klasy(kl), "%d zestawów" % len(lista),
                       36)
        for i, z in enumerate(lista):
            pl.kafelek(kafelek(z["png"], zw, zh, z["nazwa"], "zwykly", kot=True,
                               podpis2="%s · Lv %d" % (nazwa_klasy(kl), z["poziom"])),
                       round(x0 + i * krok_z), yy[wiersz] + 64)
    # notatka w wolnym miejscu wiersza Wojownika
    nx = round(M + 5 * krok_z + 30)
    for i, l in enumerate(("Kot: zwykły kot (rasa „człowiek”), pose spoczynkowa,",
                           "widok 3/4, wszystkie zestawy w tej samej skali.",
                           "Hełm, klata, rękawice, pas i buty każdego zestawu",
                           "na jednym kocie. Mag i Zwiadowca: moduł Pawła;",
                           "Wojownik: nasz moduł (hełmy odświeżone 3.12).")):
        pl.tekst(nx, yy[0] + 110 + i * 46, l, 32, TEKST2)
    y = yy[1] + 64 + zh + 36
    pl.dr.line((M, y, W - M, y), fill="#3A3D50", width=2)
    pl.tekst(M, y + 22, BRAKI, 48, "#F5B301", True)
    pl.tekst(M, y + 96, "arkusz_wszystkiego.py · %d modeli GLB + %d zestawów na kocie · rendery Blender, to samo światło i kąt"
             % (n["modele"], n["zestawy"]), 28, TEKST2)
    return pl.zapisz(cel, y + 150)


# ------------------------------------------------------------------------------------------------ układ: telefon
def zloz_tel(przedmioty, zestawy, n, cel):
    W, M = 1600, 22
    pl = Plotno(W)
    y = round(naglowek_arkusza(pl, n, M, True))
    krok = (W - 2 * M) / 5.0
    kw, kh = round(krok - 10), 460
    bronie = [p for p in przedmioty if p["slot"] != "OffHand" and p["kraina"] != "unique"]
    uniq = [p for p in przedmioty if p["slot"] != "OffHand" and p["kraina"] == "unique"]
    tarcze = [p for p in przedmioty if p["slot"] == "OffHand"]
    tarcze.sort(key=lambda p: (["bagno", "dzungla", "unique"].index(p["kraina"]), RANGA[p["rzadkosc"]], p["nr"]))
    for kr, nazwa_kr in KRAINY:
        lista = [p for p in bronie if p["kraina"] == kr]
        y = pl.naglowek(M, y, W - 2 * M, "Bronie — " + nazwa_kr, "%d" % len(lista), 44) + 14
        for kl, nazwa_kl in KLASY:
            wiersz = [p for p in lista if p["klasa"] == kl]
            pl.tekst(M + 6, y, nazwa_kl.upper(), 28, TEKST2, True)
            y += 40
            for ic, p in enumerate(wiersz):
                pl.kafelek(kafelek(p["png"], kw, kh, p["nazwa"], p["rzadkosc"]), round(M + ic * krok), y)
            y += kh + 14
        y += 14
    y = pl.naglowek(M, y, W - 2 * M, "Bronie Unique", "%d" % len(uniq), 44) + 14
    for ic, p in enumerate(uniq):
        pl.kafelek(kafelek(p["png"], kw, kh, p["nazwa"], p["rzadkosc"]), round(M + ic * krok), y)
    y += kh + 28
    y = pl.naglowek(M, y, W - 2 * M, "Tarcze", "%d" % len(tarcze), 44) + 14
    for i in range(0, len(tarcze), 5):
        for ic, p in enumerate(tarcze[i:i + 5]):
            pl.kafelek(kafelek(p["png"], kw, kh, p["nazwa"], p["rzadkosc"]), round(M + ic * krok), y)
        y += kh + 14
    y += 14
    y = pl.naglowek(M, y, W - 2 * M, "Zestawy na kocie (Las)", "%d zestawów" % len(zestawy), 44) + 14
    zh = 640
    for kl, nazwa_kl in KLASY:
        lista = [z for z in zestawy if z["klasa"] == kl]
        pl.tekst(M + 6, y, nazwa_kl.upper(), 28, TEKST2, True)
        y += 40
        for ic, z in enumerate(lista):
            pl.kafelek(kafelek(z["png"], kw, zh, z["nazwa"], "zwykly", kot=True, podpis2="%s · Lv %d" % (nazwa_kl, z["poziom"])),
                       round(M + ic * krok), y)
        y += zh + 14
    y += 18
    pl.dr.line((M, y, W - M, y), fill="#3A3D50", width=2)
    f, linie = tekst_w_ramce(BRAKI, W - 2 * M, 2, od=36, do=26)
    for i, l in enumerate(linie):
        pl.tekst(M, y + 20 + i * 48, l, f.size, "#F5B301", True)
    return pl.zapisz(cel, y + 40 + len(linie) * 48)


# ------------------------------------------------------------------------------------------------ główna
def main():
    ap = argparse.ArgumentParser(description="Arkusz wszystkiego, co wymodelowane: bronie, tarcze, zestawy na kocie")
    ap.add_argument("--wyj", default=WYNIK, help="folder wyników (domyślnie swiat/postacie/wynik/_zestawienie)")
    ap.add_argument("--robocze", default="", help="folder na rendery robocze (domyślnie tymczasowy, poza repozytorium)")
    ap.add_argument("--data", default=datetime.date.today().strftime("%d%m"), help="przyrostek nazwy pliku (DDMM)")
    ap.add_argument("--odnow", action="store_true", help="wyrenderuj wszystko od nowa")
    ap.add_argument("--bez-renderu", action="store_true", help="tylko złożenie arkusza z renderów roboczych")
    ap.add_argument("--probki", type=int, default=24, help="próbki renderu EEVEE")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    robocze = a.robocze or os.path.join(tempfile.gettempdir(), "arkusz_wszystkiego")
    przedmioty = zbierz_przedmioty()
    zestawy = zbierz_zestawy()
    log("przedmioty: %d, zestawy: %d" % (len(przedmioty), len(zestawy)))
    brak = [p["id"] for p in przedmioty if not os.path.isfile(p["glb"])]
    if brak:
        raise SystemExit("Brak plików GLB: " + ", ".join(brak))
    if a.bez_renderu:
        for p in przedmioty:
            p["png"] = os.path.join(robocze, "p_%s.png" % p["id"])
        for z in zestawy:
            z["png"] = os.path.join(robocze, "k_%s.png" % z["id"])
    else:
        renderuj(przedmioty, zestawy, robocze, a.odnow, a.probki)
    puste = [p["id"] for p in przedmioty + zestawy if not os.path.isfile(p["png"])]
    if puste:
        raise SystemExit("Brak renderów: " + ", ".join(puste))
    n = liczby(przedmioty, zestawy)
    log("wspólny kadr kotów (px):", ustal_kadr_kotow(zestawy))
    os.makedirs(a.wyj, exist_ok=True)
    cel_pc = os.path.join(a.wyj, "wszystko_%s.jpg" % a.data)
    cel_tel = os.path.join(a.wyj, "wszystko_%s_telefon.jpg" % a.data)
    r1 = zloz_pc(przedmioty, zestawy, n, cel_pc)
    log("gotowe", cel_pc, r1, "%.2f MB" % (os.path.getsize(cel_pc) / 1048576.0))
    r2 = zloz_tel(przedmioty, zestawy, n, cel_tel)
    log("gotowe", cel_tel, r2, "%.2f MB" % (os.path.getsize(cel_tel) / 1048576.0))
    log("liczby:", json.dumps(n, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
