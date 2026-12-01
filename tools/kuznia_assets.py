#!/usr/bin/env python3
"""Grafiki okien kuźni i enchantera (propozycja Pawła 1.12.2026, pytanie 145) — obróbka generacji Higgsfield
(Nano Banana 2.1, po 1 wariancie, assets/raw/): ramy okien, arkusze części, sylwetki, składniki, ikony zaklęć.
Wynik: assets/processed/Kuznia/*.png + layout.json (wnętrza ram i okno bębna w ułamkach) + contact.png.

Użycie: python tools/kuznia_assets.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from process_image import remove_bg_flood, trim  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets/raw"
OUT = ROOT / "assets/processed/Kuznia"

SIATKI = {
    "KuzniaSylwetki": (3, 2, ["KuzniaSylMiecz", "KuzniaSylHelm", "KuzniaSylNapiersnik", "KuzniaSylRekawice", "KuzniaSylButy", "KuzniaSylPas"]),
    "KuzniaSkladniki": (4, 2, ["KuzniaSklSluz", "KuzniaSklKiel", "KuzniaSklKosc", "KuzniaSklGrzyb", "KuzniaSklSkrzydlo", "KuzniaSklJedwab",
                               "KuzniaSklSerce", "KuzniaSklLuska"]),
    # 1.12.2026 wieczór: składniki przypisane do potworów gry (swiat/kuznia/ustawienia.json, D-214) + ikona krwawienia
    "KuzniaSkladnikiPotworow": (4, 4, ["KuzniaSklKulaSlime", "KuzniaSklGrzybek", "KuzniaSklKielWilka", "KuzniaSklMechTrolla", "KuzniaSklSerceGaju",
                                       "KuzniaSklPecherz", "KuzniaSklZarodnik", "KuzniaSklKora", "KuzniaSklKomin", "KuzniaSklPerla", "KuzniaSklLisc",
                                       "KuzniaSklPylek", "KuzniaSklLupina", "KuzniaSklPlyta", "KuzniaSklLuskaWeza", "EnchanterZakKrew"]),
    "EnchanterIkony2": (3, 2, ["EnchanterZakObrazenia", "EnchanterZakKrytyk", "EnchanterZakWampiryzm", "EnchanterZakSzansaKryt", "EnchanterZakMana",
                               "EnchanterZakPrzebicie"]),
    "EnchanterZaklecia": (3, 2, ["EnchanterZakOgien", "EnchanterZakTrucizna", "EnchanterZakLod", "EnchanterZakPiorun", "EnchanterZakCien",
                                 "EnchanterZakSwiatlo"]),
}
CZESCI = {
    "KuzniaCzesci": ([4, 3, 3], ["KuzniaTabOn", "KuzniaTabOff", "KuzniaX", "KuzniaPytajnik", "KuzniaForge", "KuzniaForgeOff", "KuzniaPasek",
                                 "KuzniaGniazdo", "KuzniaKafel", "KuzniaPlyta"]),
    # 1.12.2026 noc: kafle rzadkości do bębna (kolejność jak na arkuszu: szary, złoty, niebieski, różowy, fioletowy),
    # ramy bębna na jedno pole, części listy zaklęć
    "LosCzesci": ([5, 2], ["LosPlytaCommon", "LosPlytaLegendary", "LosPlytaRare", "LosPlytaUnique", "LosPlytaEpic", "KuzniaBeben1", "EnchanterBeben1"]),
    "EnchanterListaCzesci": ([3], ["EnchanterListaPanel", "EnchanterListaWiersz", "EnchanterKsiega"]),
    # 1.12.2026 noc: menu kołowe — dwa pierścienie (kuźnia, przedmiot) i ikony „sprzedaj” / „zaklnij”
    "MenuKolowe": ([4], ["MenuPierscienKuznia", "MenuPierscienPrzedmiot", "MenuIkonaSprzedaj", "MenuIkonaEnchant"]),
    "EnchanterCzesci": ([4, 2, 2], ["EnchanterGuzik", "EnchanterGuzikOff", "EnchanterX", "EnchanterPytajnik", "EnchanterStol", "EnchanterBeben",
                                    "EnchanterPlyta", "EnchanterEtykieta"]),
}
RAMY = ["KuzniaOkno", "EnchanterOkno", "KuzniaBeben"]


def kwadrat(im, bok=512, margines=1.06):
    b = int(max(im.size) * margines)
    k = Image.new("RGBA", (b, b), (0, 0, 0, 0))
    k.paste(im, ((b - im.width) // 2, (b - im.height) // 2))
    return k.resize((bok, bok), Image.LANCZOS)


def wnetrze(im):
    """Prostokąt jednolitego wnętrza wokół środka obrazu (ułamki): piksele podobne do koloru środka, spójne ze środkiem."""
    a = np.array(im.convert("RGB")).astype(int)
    h, w = a.shape[:2]
    c = a[h // 2 - 4:h // 2 + 4, w // 2 - 4:w // 2 + 4].reshape(-1, 3).mean(axis=0)
    maska = np.abs(a - c).sum(axis=2) < 60
    et, _ = ndimage.label(maska)
    reg = et == et[h // 2, w // 2]
    wiersze = np.where(reg.mean(axis=1) > 0.45 * reg.mean(axis=1).max())[0]
    kolumny = np.where(reg.mean(axis=0) > 0.45 * reg.mean(axis=0).max())[0]
    return [round(kolumny[0] / w, 4), round(wiersze[0] / h, 4), round(kolumny[-1] / w, 4), round(wiersze[-1] / h, 4)]


def siatka(nazwa, kol, wier, nazwy):
    ark = remove_bg_flood(Image.open(RAW / nazwa / "v1.png").convert("RGBA"), 28)
    cw, ch = ark.width / kol, ark.height / wier
    for i, n in enumerate(nazwy):
        x, y = i % kol, i // kol
        kom = ark.crop((int(x * cw), int(y * ch), int((x + 1) * cw), int((y + 1) * ch)))
        # sam obiekt: zostaje skupisko z największą plamą (generator dopisał pod ikonami podpisy — wypadają jako osobne skupiska)
        px = np.array(kom)
        alfa = px[..., 3] > 40
        et, ile = ndimage.label(ndimage.binary_dilation(alfa, iterations=10))
        if ile > 1:
            pola = ndimage.sum(alfa, et, range(1, ile + 1))
            px[et != (int(np.argmax(pola)) + 1)] = (255, 255, 255, 0)
            kom = Image.fromarray(px, "RGBA")
        kwadrat(trim(kom)).save(OUT / f"{n}.png")


def czesci(nazwa, rzedy, nazwy):
    ark = remove_bg_flood(Image.open(RAW / nazwa / "v1.png").convert("RGBA"), 28)
    alfa = np.array(ark.split()[3]) > 40
    et, n = ndimage.label(ndimage.binary_dilation(alfa, iterations=8))
    pola = ndimage.find_objects(et)
    pole = lambda i: (pola[i][0].stop - pola[i][0].start) * (pola[i][1].stop - pola[i][1].start)
    duze = sorted(sorted(range(n), key=lambda i: -pole(i))[:len(nazwy)], key=lambda i: (pola[i][0].start + pola[i][0].stop) / 2)
    kolej, k = [], 0
    for ile in rzedy:  # kolejne rzędy od góry, w rzędzie od lewej
        kolej += sorted(duze[k:k + ile], key=lambda i: pola[i][1].start)
        k += ile
    wynik = {}
    for nz, i in zip(nazwy, kolej):
        ys, xs = pola[i]
        # sama część: piksele innych części, które wchodzą w jej prostokąt, znikają
        px = np.array(ark)
        px[et != i + 1] = (255, 255, 255, 0)
        kom = trim(Image.fromarray(px, "RGBA").crop((xs.start, ys.start, xs.stop, ys.stop)))
        if nz.startswith("MenuPierscien"):  # otwór pierścienia: biel zamknięta w środku — wycinana od środka
            a = np.array(kom)
            biale = a[..., :3].min(axis=2) > 232
            e2, _ = ndimage.label(biale)
            srodek = e2[a.shape[0] // 2, a.shape[1] // 2]
            if srodek:
                a[e2 == srodek] = (255, 255, 255, 0)
            kom = Image.fromarray(a, "RGBA")
        kom.thumbnail((1024, 1024), Image.LANCZOS)
        kom.save(OUT / f"{nz}.png")
        wynik[nz] = list(kom.size)
    return wynik


def ramki_rzadkosci():
    """Arkusz pięciu ramek przedmiotu (LosRamki): każda dostaje nazwę po odcieniu obramowania, nie po kolejności na arkuszu."""
    import colorsys
    ark = remove_bg_flood(Image.open(RAW / "LosRamki/v1.png").convert("RGBA"), 28)
    alfa = np.array(ark.split()[3]) > 40
    et, n = ndimage.label(ndimage.binary_dilation(alfa, iterations=8))
    pola = ndimage.find_objects(et)
    duze = sorted(range(n), key=lambda i: -(pola[i][0].stop - pola[i][0].start) * (pola[i][1].stop - pola[i][1].start))[:5]
    wynik = {}
    for i in duze:
        ys, xs = pola[i]
        kom = trim(ark.crop((xs.start, ys.start, xs.stop, ys.stop)))
        px = np.array(kom.convert("RGB")).reshape(-1, 3) / 255.0
        a = np.array(kom.split()[3]).reshape(-1) > 200
        hsv = np.array([colorsys.rgb_to_hsv(*c) for c in px[a][::37]])
        jasne = hsv[hsv[:, 2] > 0.55]
        nasyc = float(np.median(jasne[:, 1]))
        h = float(np.median(jasne[jasne[:, 1] > 0.35][:, 0])) if nasyc > 0.25 else -1
        nazwa = ("Common" if h < 0 else "Legendary" if 0.04 <= h < 0.2 else "Rare" if 0.5 <= h < 0.68 else "Epic" if 0.68 <= h < 0.82 else "Unique")
        assert nazwa not in wynik, ("dwie ramki tego samego koloru", nazwa, h)
        bok = max(kom.size)
        kw = Image.new("RGBA", (bok, bok), (0, 0, 0, 0))
        kw.paste(kom, ((bok - kom.width) // 2, (bok - kom.height) // 2))
        kw = kw.resize((512, 512), Image.LANCZOS)
        kw.save(OUT / f"LosRamka{nazwa}.png")
        wynik[nazwa] = wnetrze(kw)
    return wynik


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    layout = {"rozmiary": {}}
    for nazwa in RAMY:
        im = trim(remove_bg_flood(Image.open(RAW / nazwa / "v1.png").convert("RGBA"), 28))
        im.thumbnail((1024, 1024), Image.LANCZOS)
        im.save(OUT / f"{nazwa}.png")
        layout[nazwa] = {"size": list(im.size), "wnetrze": wnetrze(im)}
    for nazwa, (kol, wier, nazwy) in SIATKI.items():
        siatka(nazwa, kol, wier, nazwy)
    for nazwa, (rzedy, nazwy) in CZESCI.items():
        layout["rozmiary"].update(czesci(nazwa, rzedy, nazwy))
    layout["EnchanterBeben"] = wnetrze(Image.open(OUT / "EnchanterBeben.png"))
    for n in ("KuzniaBeben1", "EnchanterBeben1", "EnchanterListaPanel"):
        layout[n] = wnetrze(Image.open(OUT / f"{n}.png"))
    ramki = ramki_rzadkosci()
    layout["LosRamki"] = ramki
    # jedno wspólne wnętrze dla wszystkich ramek: najciaśniejsze (ikona mieści się w każdej)
    layout["LosRamka"] = [max(r[0] for r in ramki.values()), max(r[1] for r in ramki.values()),
                          min(r[2] for r in ramki.values()), min(r[3] for r in ramki.values())]
    layout["KuzniaBebenSize"] = layout["KuzniaBeben"]["size"]
    layout["KuzniaBeben"] = layout["KuzniaBeben"]["wnetrze"]
    (OUT / "layout.json").write_text(json.dumps(layout, indent=1) + "\n", encoding="utf-8")
    pliki = sorted(p for p in OUT.glob("*.png") if p.name != "contact.png")
    kom, kol = 170, 9
    p = Image.new("RGB", (kol * kom, math.ceil(len(pliki) / kol) * kom), (70, 74, 96))
    for i, f in enumerate(pliki):
        im = Image.open(f).convert("RGBA")
        im.thumbnail((kom - 14, kom - 14), Image.LANCZOS)
        p.paste(im, ((i % kol) * kom + (kom - im.width) // 2, (i // kol) * kom + (kom - im.height) // 2), im)
    p.save(OUT / "contact.png")
    print(json.dumps(layout))


if __name__ == "__main__":
    main()
