#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KOT W KOMPLECIE — plansza jednego setu tak, jak zobaczy go gracz: kot w całej zbroi, z bronią (i tarczą) w łapach,
w spoczynku z bronią i w ciosie. Do pokazania człowiekowi (Karol 22.12.2026, zadanie: Góry — D-319).

    python -B swiat/postacie/kot_w_komplecie.py <id zestawu> [<id> …] [--rasa czlowiek]     # wynik/komplety/<id>.jpg
    python -B swiat/postacie/kot_w_komplecie.py zbiorcza <nazwa> <id> <id> …                  # jedna plansza z gotowych

Zbroja: GLB z wynik/zbroje_gladkie, broń i tarcza: wpisy katalogu z sety_gory_sklep.py (chwyt kota dokładnie taki jak
w grze: zaczep, pos, rot — z przesunięciem i pochyleniem tarczy), klipy: aktor klasy (kot_wojownik / kot_zwiadowca /
kot_mag). Renderuje Blender (zbroje_gladkie_blender.py, pole „przedmioty” kota). Studio niepotrzebne.
"""
import copy
import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
WYNIK = os.path.join(TU, "wynik", "komplety")
BRONIE = os.path.join(TU, "wynik", "bronie_gladkie")
AKTOR = {"wojownik": "kot_wojownik", "zwiadowca": "kot_zwiadowca", "mag": "kot_mag"}
# klasa / rodzaj broni → (klip spoczynku, klip ciosu, klatka ciosu)
KLIPY = {"mlot": ("idle_miecz", "atak_mlot", 13), "topor": ("idle_miecz", "atak_topor", 14),
         "wojownik": ("idle_miecz", "atak", 10), "zwiadowca": ("idle_luk", "atak_luk", 16), "mag": ("idle", "atak", 9)}
# (nazwa ujęcia, poza, kierunek kamery) — pierwsze ujęcie jest duże
UJECIA = (("bohater", "spoczynek", (0.42, 0.14, 1.0)), ("cios", "cios", (-0.45, 0.16, 1.0)),
          ("bok", "spoczynek", (-1.0, 0.14, 0.35)), ("tyl", "spoczynek", (0.55, 0.24, -1.0)))


TARCZE_UNIQUE = {"unique_kapitan": "ster_okretu"}


def _lapy_unique(zid):
    """Broń setu Unique z sekcji „gra” pliku <id>_efekty.json, tarcza z tarcze_wdrozenie.json (pochylenie jak w grze)."""
    from swiat.postacie import tarcze_gra as TG
    with open(os.path.join(BRONIE, zid + "_efekty.json"), encoding="utf-8") as f:
        g = json.load(f)["gra"]
    k = g["kot"]
    w = [(zid, os.path.join(BRONIE, zid + ".glb"), k["zaczep"], k["pos"], k["rot"], g["klasa"])]
    if zid in TARCZE_UNIQUE:
        with open(TG.WDROZENIE, encoding="utf-8") as f:
            t = json.load(f)[TARCZE_UNIQUE[zid]]
        c = t["chwyt"]
        pos, rot = TG.kot_tarczy(c["pos"], c["rot"], TARCZE_UNIQUE[zid])
        w.append((t["id"], os.path.join(BRONIE, t["id"] + ".glb"), c["zaczep"], pos, rot, "tarcza"))
    return w


def przedmioty_w_lapach(zid):
    """[(id, plik GLB, zaczep, pos, rot, rodzaj)] broni i tarczy setu — z tych samych wpisów, z których korzysta gra."""
    from swiat.postacie import sety_gory_sklep as SG
    if zid.startswith("unique_"):                       # Unique nie ma w katalogu krainy: chwyt z danych broni i tarczy
        return _lapy_unique(zid)
    SG.ustaw(zbroja=False)
    w = []
    for b in SG.S.wpisy_broni():
        tarcza = SG.S.TARCZE.get(b["id"][7:]) if b["id"].startswith("tarcza_") else None
        if b["id"] == zid or (tarcza and tarcza[1] == zid):
            k = b["kot"]
            w.append((b["id"], os.path.join(BRONIE, b["id"] + ".glb"), k["zaczep"], k["pos"], k["rot"], b["rodzaj"]))
    return w


def rendery(zid, rasa="czlowiek", rozmiar=900):
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie import pula_wojownika_stroje as PS
    from swiat.postacie import zbroje_gladkie as ZG
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, pakiet, razy_wektor, zapisz_json
    z = ZG.opis_zestawu(zid)
    prz = [ZG._uzupelnij(p) for p in z["przedmioty"]]
    wpisy = [{"uszy": p.get("uszy"), "ukrywa": p.get("ukrywa"), "zakrywa": p.get("zakrywa"), "bryly": []} for p in prz]
    p = PS.postac_w_stroju(rasa, wpisy, "komplet_%s" % zid, "Kot w komplecie")
    mam = {k.nazwa for k in p.klipy}
    p.klipy = list(p.klipy) + [copy.deepcopy(k) for k in BG.aktor(AKTOR[z["klasa"]]).klipy if k.nazwa not in mam]
    lapy, rodzaj = [], None
    for id_, glb, zaczep, pos, rot, rodz in przedmioty_w_lapach(zid):
        kosc, R, t = p._ramka_zaczepu(zaczep)
        v = razy_wektor(R, pos)
        lapy.append({"glb": glb, "kosc": kosc, "R0": [list(r) for r in mnoz(R, macierz_obrotu(*rot))],
                     "t0": [t[i] + v[i] for i in range(3)]})
        if rodz != "tarcza":
            rodzaj = rodz
    spocz, cios, klatka = KLIPY.get(rodzaj) or KLIPY[z["klasa"]]
    zbroje = [{"glb": os.path.join(ZG.WYNIK, q["id"] + ".glb"), "siatki": q["siatki"]} for q in prz]
    wyj = {}
    os.makedirs(WYNIK, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="komplet_") as tmp:
        pak = os.path.join(tmp, "kot.json")
        zapisz_json(pakiet([p]), pak)
        koty = []
        for nazwa, poza, kier in UJECIA:
            wyj[nazwa] = os.path.join(ZG.CACHE, "komplet_%s_%s.jpg" % (zid, nazwa))
            koty.append({"plik_pakietu": pak, "id_modelu": p.id, "zbroje": zbroje, "przedmioty": lapy, "tmp": tmp,
                         "klip": cios if poza == "cios" else spocz, "klatka": klatka if poza == "cios" else 0,
                         "kierunek": kier, "rozmiar": rozmiar, "wyj": wyj[nazwa]})
        ZG._blender({"wyj": ZG.WYNIK, "tmp": tmp, "koty": koty}, tmp)
    return wyj


def _czcionka(roz, gruba=True):
    from PIL import ImageFont
    for n in ((r"C:\Windows\Fonts\segoeuib.ttf" if gruba else r"C:\Windows\Fonts\segoeui.ttf"),):
        if os.path.isfile(n):
            return ImageFont.truetype(n, roz)
    return ImageFont.load_default()


def plansza(zid, wyj):
    """Pion pod telefon: nazwa, siedem ikon, kot duży z przodu, pod nim cios, bok i tył."""
    from PIL import Image, ImageDraw
    from swiat.postacie import sety_gory_sklep as SG
    with open(SG.KOMPLET, encoding="utf-8") as f:
        s = json.load(f)["sety"]
    m = next(x for x in (s.values() if isinstance(s, dict) else s) if x["id_gry"] == zid)
    W, IK = 1200, 170
    im = Image.new("RGB", (W, 90 + IK + 1160 + 404), (30, 25, 42))
    d = ImageDraw.Draw(im)
    d.text((24, 12), "%s / %s" % (m["pl"], m["nazwa"]), font=_czcionka(38), fill=(255, 255, 255))
    pod = "%s · %s%s" % (m["klasa"], {"Common": "zwykły", "Rare": "rzadki", "Epic": "epik", "Legendary": "legenda",
                                      "Unique": "Unique"}[m["rzadkosc"]], " · Lv %d" % m["lv"] if m["lv"] else "")
    d.text((24, 56), pod, font=_czcionka(22, False), fill=(200, 190, 220))
    d.rectangle((0, 90, W, 90 + IK), fill=(255, 255, 255))
    ark = Image.open(os.path.join(REPO, "assets", "refs", "przedmioty_gory", "sety", zid + ".jpg")).convert("RGB")
    ile = ark.width // 900
    for i in range(ile):
        c = ark.crop((900 * i, 0, 900 * (i + 1), 900)).resize((IK - 8, IK - 8), Image.LANCZOS)
        im.paste(c, (int((i + 0.5) * W / ile - (IK - 8) / 2), 94))
    y = 90 + IK
    duzy = Image.open(wyj["bohater"]).convert("RGB")
    duzy = duzy.resize((1200, 1200), Image.LANCZOS).crop((0, 20, 1200, 1180))
    im.paste(duzy, (0, y))
    for i, n in enumerate(("cios", "bok", "tyl")):
        im.paste(Image.open(wyj[n]).convert("RGB").resize((398, 398), Image.LANCZOS), (i * 401, y + 1163))
    sc = os.path.join(WYNIK, zid + ".jpg")
    im.save(sc, quality=90)
    print("plansza:", os.path.relpath(sc, REPO))
    return sc


def zbiorcza(nazwa, ids):
    """Gotowe rendery kilku setów obok siebie (kot z przodu i w ciosie)."""
    from PIL import Image, ImageDraw
    from swiat.postacie import sety_gory_sklep as SG
    from swiat.postacie import zbroje_gladkie as ZG
    with open(SG.KOMPLET, encoding="utf-8") as f:
        s = json.load(f)["sety"]
    opis = {x["id_gry"]: x for x in (s.values() if isinstance(s, dict) else s)}
    K, kol = 560, 3 if len(ids) > 2 else len(ids)
    w = (len(ids) + kol - 1) // kol
    im = Image.new("RGB", (kol * K + (kol + 1) * 10, w * (K + 60) + 10), (30, 25, 42))
    d = ImageDraw.Draw(im)
    for i, zid in enumerate(ids):
        x, y = 10 + (i % kol) * (K + 10), 10 + (i // kol) * (K + 60)
        im.paste(Image.open(os.path.join(ZG.CACHE, "komplet_%s_bohater.jpg" % zid)).convert("RGB").resize(
            (K, K), Image.LANCZOS), (x, y))
        d.text((x + 8, y + K + 6), "%s / %s" % (opis[zid]["pl"], opis[zid]["nazwa"]), font=_czcionka(24), fill=(255, 255, 255))
    sc = os.path.join(WYNIK, "_%s.jpg" % nazwa)
    im.save(sc, quality=90)
    print("plansza:", os.path.relpath(sc, REPO), im.size)


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if argv and argv[0] == "zbiorcza":
        zbiorcza(argv[1], argv[2:])
        return 0
    rasa = argv[argv.index("--rasa") + 1] if "--rasa" in argv else "czlowiek"
    ids = [a for a in argv if not a.startswith("--") and a != rasa]
    if not ids:
        print(__doc__)
        return 1
    for zid in ids:
        plansza(zid, rendery(zid, rasa))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
