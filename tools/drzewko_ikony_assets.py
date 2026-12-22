#!/usr/bin/env python3
"""Nowe ikony drzewka heksagonalnego (bez kółek) i części okna sklepu Robux — Paweł 30.11.2026 (D-204, D-202).

Wejście (Higgsfield, Nano Banana 2.1, po 1 wariancie, assets/raw/): HexIkonyPlayer (arkusz 6×3), HexIkonyPets (4×3),
SklepRobuxCzesci (szyld z napisem, 2 zakładki, przycisk kupna, X, karta-kieszeń, wstęga nagłówka).
Wynik: assets/processed/DrzewkoHeksy/Hex*.png (512×512) i assets/processed/SklepRobux/Sklep*.png + contact_ikony.png.

Użycie: python tools/drzewko_ikony_assets.py            # wszystko
       python tools/drzewko_ikony_assets.py --klasy    # tylko arkusz HexIkonyKlasy (5.12.2026)
       python tools/drzewko_ikony_assets.py --walka    # tylko arkusz HexIkonyWalki (22.12.2026, D-320)
       python tools/drzewko_ikony_assets.py --sciezki  # ścieżki klas i nowe węzły petów (22.12.2026)
       python tools/drzewko_ikony_assets.py --nowe13   # 13 nowych heksów ścieżek, korona i szczyt (22.12.2026, D-325)
"""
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
OUT_H = ROOT / "assets/processed/DrzewkoHeksy"
OUT_S = ROOT / "assets/processed/SklepRobux"

PLAYER = ["HexHero", "HexStr", "HexCon", "HexInt", "HexDex", "HexArmor", "HexLuck", "HexAllStats", "HexGold", "HexExp",
          "HexTreasure", "HexSkillSlot", "HexPowerSlash", "HexShieldBlock", "HexCrushingBlow", "HexStoneSkin",
          "HexWarCry", "HexMana"]
PETS = ["HexPets", "HexEggFast", "HexEggDouble", "HexEggTriple", "HexEggLucky", "HexEggAuto", "HexPetBag",
        "HexPetCrates", "HexPetSlot", "HexPetPen", "HexFish", "HexEggDeal"]
# Paweł 5.12.2026: gałąź umiejętności według klasy — pasywki Wojownika, umiejętności i pasywki Zwiadowcy i Maga,
# zapas na legendarne Wskrzeszenie (arkusz 6×3 HexIkonyKlasy, Higgsfield nano_banana_2_1, 1 wariant, zadanie 3bdc784e)
KLASY = ["HexColossus", "HexRender", "HexBattleRhythm", "HexDiveStrike", "HexPoisonArrow", "HexFocus",
         "HexAgility", "HexHuntersEye", "HexAdrenaline", "HexFlurry", "HexFireball", "HexIceBolt",
         "HexBarrier", "HexPoisonStacks", "HexManaFlow", "HexFocusedMagic", "HexMagicMissile", "HexResurrect"]
# Karol 22.12.2026 (D-320): każdy heks gałęzi walki daje co innego — arkusz 5×2 HexIkonyWalki (nano_banana_2_1, v1)
WALKA = ["HexBigPaws", "HexThickFur", "HexIronGuard", "HexDeadlyAim", "HexManaSpark",
         "HexArmorBreak", "HexQuickDraw", "HexSpellPower", "HexCheapSpells", "HexNineLives"]
# Karol 22.12.2026 (ścieżki klas): arkusze 6×3 HexIkonySciezki v1 i v2 (nano_banana_2_1, 4k) — do każdego heksa lepszy
# z dwóch wariantów; 2×2 HexIkonyPety2 = nowe węzły petów
SCIEZKI = ["HexPathBerserker", "HexPathPaladin", "HexPathAssassin", "HexPathRanger", "HexPathWarlock", "HexPathArchmage",
           "HexFury", "HexCalm", "HexWeakSpots", "HexSwiftHands", "HexDarkPower", "HexManaWell",
           "HexBerserk", "HexSecondWind", "HexFinalStrike", "HexVenomMaster", "HexCursedFlame", "HexArcaneStorm"]
SCIEZKI_V2 = {"HexPathAssassin", "HexPathRanger", "HexWeakSpots", "HexSwiftHands", "HexBerserk", "HexSecondWind",
              "HexVenomMaster"}
PETY2 = ["HexLuckyNest", "HexTwinYolk", "HexPetBond", "HexMergeDeal"]
# Karol 22.12.2026 (D-325): czwarte umiejętności, sześć super-umiejętności i heks obu ścieżek — arkusze 5×3 HexIkony13 v1 i v2;
# HexUltimate = znak super-umiejętności, HexPeak = znak Gór przy warunku odblokowania
NOWE13 = ["HexWildClaws", "HexShieldBash", "HexShadowStep", "HexSnareTrap", "HexDarkCurse",
          "HexChainLightning", "HexSkyBlade", "HexSunHammer", "HexShadowDance", "HexArrowStorm",
          "HexBlackHole", "HexFallingStar", "HexTwoPaths", "HexUltimate", "HexPeak"]
NOWE13_V2 = {"HexShieldBash", "HexSunHammer", "HexArrowStorm", "HexBlackHole", "HexFallingStar", "HexTwoPaths"}
PRZESWIT = {"HexCalm"}  # białe pole zamknięte konturem jest prześwitem (środek aureoli)
CZESCI = ["SklepSzyld", "SklepTabOn", "SklepTabOff", "SklepKup", "SklepX", "SklepKarta", "SklepNaglowek"]


def kwadrat(im, bok=512, margines=1.06):
    b = int(max(im.size) * margines)
    k = Image.new("RGBA", (b, b), (0, 0, 0, 0))
    k.paste(im, ((b - im.width) // 2, (b - im.height) // 2))
    return k.resize((bok, bok), Image.LANCZOS)


def siatka(plik, kol, wier, nazwy):
    ark = remove_bg_flood(Image.open(plik).convert("RGBA"), 28)
    cw, ch = ark.width / kol, ark.height / wier
    for i, nazwa in enumerate(nazwy):
        x, y = i % kol, i // kol
        kom = trim(ark.crop((int(x * cw), int(y * ch), int((x + 1) * cw), int((y + 1) * ch))))
        if nazwa == "HexSkillSlot":  # puste gniazdo: białe wnętrze ramki jest zamknięte, więc zalewanie tła go nie zdjęło
            px = np.array(kom)
            px[(px[..., :3].min(axis=2) > 236)] = (255, 255, 255, 0)
            kom = Image.fromarray(px, "RGBA")
        kwadrat(kom).save(OUT_H / f"{nazwa}.png")


def siatka_ksztaltow(plik, kol, wier, nazwy, male_do_najblizszej=False):
    """Arkusz o nierównych odstępach: plamy (po zalaniu tła) przypisane do pola siatki według środka; wycinek bierze
    tylko piksele plam swojego pola, więc kawałki sąsiednich ikon do niego nie wpadają."""
    ark = remove_bg_flood(Image.open(plik).convert("RGBA"), 28)
    px = np.array(ark)
    alfa = px[..., 3] > 24
    etykiety, n = ndimage.label(ndimage.binary_dilation(alfa, iterations=5))
    srodki = ndimage.center_of_mass(alfa, etykiety, range(1, n + 1))
    cw, ch = ark.width / kol, ark.height / wier
    pola = {}
    for i, (cy, cx) in enumerate(srodki, start=1):
        if cy != cy:  # pusta plama (sama otoczka)
            continue
        k = min(kol - 1, int(cx // cw)) + kol * min(wier - 1, int(cy // ch))
        pola.setdefault(k, []).append(i)
    if male_do_najblizszej:  # odłamki przy granicy pola należą do najbliższej dużej plamy, nie do pola siatki
        ile = ndimage.sum(alfa, etykiety, range(1, n + 1))
        duze = {k: max(p, key=lambda i: ile[i - 1]) for k, p in pola.items()}
        odl = {k: ndimage.distance_transform_edt(etykiety != i) for k, i in duze.items()}
        male = [i for p in pola.values() for i in p if i not in duze.values()]
        pola = {k: [i] for k, i in duze.items()}
        for i in male:
            pola[min(odl, key=lambda k: odl[k][etykiety == i].min())].append(i)
    for k, nazwa in enumerate(nazwy):
        maska = np.isin(etykiety, pola.get(k, [])) & (px[..., 3] > 0)
        kom = px.copy()
        kom[~maska] = (0, 0, 0, 0)
        kwadrat(trim(Image.fromarray(kom, "RGBA"))).save(OUT_H / f"{nazwa}.png")


def przeswity(nazwa):
    """Czysto białe pola zamknięte konturem (środek aureoli) robi przezroczyste."""
    p = OUT_H / f"{nazwa}.png"
    px = np.array(Image.open(p).convert("RGBA"))
    e, n = ndimage.label((px[..., :3].min(axis=2) > 246) & (px[..., 3] > 200))
    for i, ile in enumerate(ndimage.sum(np.ones(e.shape), e, range(1, n + 1)), 1):
        if ile > 900:
            px[ndimage.binary_dilation(e == i, iterations=2) & (px[..., :3].min(axis=2) > 200)] = 0
    Image.fromarray(px, "RGBA").save(p)


def sciezki():
    """Ikony ścieżek: oba warianty arkusza wycięte, z v2 zostają nazwy z SCIEZKI_V2; do tego arkusz petów."""
    siatka_ksztaltow(RAW / "HexIkonySciezki/v2.png", 6, 3, SCIEZKI, male_do_najblizszej=True)
    z_v2 = {n: Image.open(OUT_H / f"{n}.png").copy() for n in SCIEZKI_V2}
    siatka_ksztaltow(RAW / "HexIkonySciezki/v1.png", 6, 3, SCIEZKI, male_do_najblizszej=True)
    for n, im in z_v2.items():
        im.save(OUT_H / f"{n}.png")
    siatka_ksztaltow(RAW / "HexIkonyPety2/v1.png", 2, 2, PETY2, male_do_najblizszej=True)
    for n in PRZESWIT:
        przeswity(n)


def nowe13():
    """Ikony 13 nowych heksów: z v2 zostają nazwy z NOWE13_V2, reszta z v1; w potrzasku prześwity między szczękami.
    Odstępy arkusza są równe, a deszcz strzał to osobne plamy — każda plama zostaje w swoim polu siatki."""
    siatka_ksztaltow(RAW / "HexIkony13/v2.png", 5, 3, NOWE13)
    z_v2 = {n: Image.open(OUT_H / f"{n}.png").copy() for n in NOWE13_V2}
    siatka_ksztaltow(RAW / "HexIkony13/v1.png", 5, 3, NOWE13)
    for n, im in z_v2.items():
        im.save(OUT_H / f"{n}.png")
    for n in ("HexSnareTrap", "HexChainLightning", "HexShadowDance"):
        przeswity(n)


def czesci(plik):
    ark = remove_bg_flood(Image.open(plik).convert("RGBA"), 28)
    alfa = np.array(ark.split()[3]) > 40
    etykiety, n = ndimage.label(ndimage.binary_dilation(alfa, iterations=6))
    pola = ndimage.find_objects(etykiety)
    duze = sorted(range(n), key=lambda i: -(pola[i][0].stop - pola[i][0].start) * (pola[i][1].stop - pola[i][1].start))[:len(CZESCI)]
    # kolejność czytania: wiersz (środek y w trzech pasach), potem x
    def klucz(i):
        ys, xs = pola[i]
        return (round((ys.start + ys.stop) / 2 / ark.height * 3.4 - 0.2), xs.start)
    wynik = {}
    for nazwa, i in zip(CZESCI, sorted(duze, key=klucz)):
        ys, xs = pola[i]
        kom = trim(ark.crop((xs.start, ys.start, xs.stop, ys.stop)))
        kom.thumbnail((1024, 1024), Image.LANCZOS)
        kom.save(OUT_S / f"{nazwa}.png")
        wynik[nazwa] = kom.size
    return wynik


def plansza():
    pliki = [OUT_H / f"{n}.png" for n in PLAYER + PETS] + [OUT_S / f"{n}.png" for n in CZESCI]
    kom, kol = 150, 10
    p = Image.new("RGB", (kol * kom, math.ceil(len(pliki) / kol) * kom), (40, 52, 96))
    for i, f in enumerate(pliki):
        im = Image.open(f).convert("RGBA")
        im.thumbnail((kom - 14, kom - 14), Image.LANCZOS)
        p.paste(im, ((i % kol) * kom + (kom - im.width) // 2, (i // kol) * kom + (kom - im.height) // 2), im)
    p.save(OUT_H / "contact_ikony.png")


def main():
    if "--klasy" in sys.argv:  # tylko nowy arkusz (5.12) — starych ikon nie przepisujemy
        siatka_ksztaltow(RAW / "HexIkonyKlasy/v1.png", 6, 3, KLASY)
        return
    if "--walka" in sys.argv:  # tylko ikony heksów walki (22.12)
        siatka_ksztaltow(RAW / "HexIkonyWalki/v1.png", 5, 2, WALKA, male_do_najblizszej=True)
        return
    if "--sciezki" in sys.argv:  # ścieżki klas i nowe węzły petów (22.12)
        sciezki()
        return
    if "--nowe13" in sys.argv:  # 13 nowych heksów (22.12, D-325)
        nowe13()
        return
    siatka(RAW / "HexIkonyPlayer/v1.png", 6, 3, PLAYER)
    siatka(RAW / "HexIkonyPets/v1.png", 4, 3, PETS)
    print(czesci(RAW / "SklepRobuxCzesci/v1.png"))
    plansza()


if __name__ == "__main__":
    main()
