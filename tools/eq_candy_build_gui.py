#!/usr/bin/env python3
"""Okno ekwipunku w stylu Candy Sky -> src/gui/EquipmentPanel.model.json — układ makiety 02 (D-254, D-255, D-257, D-258).

Okno jest złożone z części wygenerowanych według makiety (tools/eq_candy_okno.py): tło okna (rama, baner, białe karty,
panel statystyk z kaflami, pigułka nagłówka), cztery kolorowe zakładki boczne, strzałki stron i plakietka poziomu.
Na tle leżą żywe elementy w miejscach zmierzonych na makiecie 02 (ekran 1920 × 1080):
- 10 slotów: lewa kolumna hełm, zbroja, rękawice, buty; prawa naszyjnik, pas, pierścień, talizman; broń i tarcza na środku
  pod portretem; puste sloty mają sylwetki (EqSylwetka<Slot>, tools/eq_candy_czesci.py);
- sześć kafli statystyk: ikona ze wspólnego arkusza StatIkonyArkusz (D-256), skrót nazwy i liczba, która sama maleje;
- plecak: siatka 6 × 3, strzałki i kropki stron; zakładki boczne broń / pancerz / naszyjnik / torba — aktywna leży
  na ramie okna i dochodzi do karty, pozostałe chowają się pod ramę (klient zmienia ZIndex);
- ramki rzadkości cienkie, 9-polowe (D-257), X jako osobna część (D-258), kroje Luckiest Guy i Fredoka (D-254).

Nazwy węzłów, na których stoi EquipmentPanelClient: Panel/Tab<Kategoria>, Panel/Character/{Portrait/Head, LevelBar/Fill,
LevelBadge/LevelText, EquipSlots/Slot_<Slot>}, Panel/Stats/Card_<Stat>/{StatName, StatValue}, Panel/BackpackGrid/BagSlotNN,
Panel/Pages/{PrevPage, NextPage, Dots/DotN}. Slot = ImageButton z dziećmi Tlo, Sylwetka (sloty postaci), RamkaRzadkosci, Icon.

    python tools/eq_candy_build_gui.py            buduje model (wymaga wgranych części)
    python tools/eq_candy_build_gui.py podglad    obraz kontrolny assets/processed/CandyEq/_podglad_okno.jpg
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import candy_ui as C  # noqa: E402

ROOT = C.ROOT
node, ud, c3, corner = C.node, C.ud, C.c3, C.corner
OUT = ROOT / "src/gui/EquipmentPanel.model.json"
G = json.loads((ROOT / "assets/processed/CandyEq/eq_okno.json").read_text(encoding="utf-8"))
PX0, PY0, PX1, PY1 = G["panel"]
PW, PH = PX1 - PX0, PY1 - PY0
SLOTY = ("Helmet", "Chest", "Gloves", "Boots", "Weapon", "OffHand", "Amulet", "Belt", "Ring", "Trinket")
ZAKLADKI = ("Weapons", "Armor", "Jewelry", "Others")
WYMAGANE = (["EqOkno1", "EqOkno2", "EqOkno3", "EqOkno4", "CandyX", "EqStrzalkaL", "EqStrzalkaP", "EqPoziom",
             "CandySlotEmpty", "CandyFrameRare", "StatIkonyArkusz"] + ["EqZakladka" + z for z in ZAKLADKI]
            + ["EqSylwetka" + s for s in SLOTY])

SYLWETKA_KOLOR = "96BAD8"
# wymiary z makiety 02 (ekran 1920 × 1080); karty makiety służą do przeniesienia ich na karty wygenerowanego tła
MK_L, MK_P = (212, 255, 830, 731), (863, 255, 1623, 929)
SLOT = 102
KOL_L, KOL_P, WIERSZE = 239, 703, (280, 392, 505, 617)
BRON, TARCZA = (414, 617), (526, 617)
PORTRET = (402, 284, 641, 552)          # wnętrze ramki portretu (obwódka 4 px na zewnątrz)
PASEK = (430, 570, 648, 594)            # wnętrze paska poziomu (obwódka 3 px na zewnątrz)
PLAKIETKA = (407, 582, 54)              # środek i średnica plakietki poziomu
KAFEL, KAFLE_X, KAFLE_Y = 110, (889, 1008, 1128, 1248, 1368, 1487), (401, 523, 644)
STRZALKI = ((1046, 805, 98, 100), (1341, 805, 98, 100))
KROPKI, KROPKA = ((1191, 855), (1243, 855), (1295, 855)), 28
X_GUZIK = (1639, 186, 92)               # środek i bok przycisku X
STATY = [("Strength", "STR", (0, 0), 46), ("Constitution", "CON", (128, 0), 52), ("Intelligence", "INT", (256, 0), 40),
         ("Dexterity", "DEX", (384, 0), 48), ("Luck", "LUCK", (0, 128), 60), ("Armor", "ARM", (128, 128), 50)]


def P(x, y, w, h):
    """Prostokąt w pikselach ekranu makiety -> ułamki panelu okna."""
    return ((x - PX0) / PW, (y - PY0) / PH, w / PW, h / PH)


def przenies(mk, karta):
    """Punkt z karty makiety -> ten sam punkt na karcie wygenerowanego tła (karty różnią się o kilka pikseli)."""
    sx, sy = (karta[2] - karta[0]) / (mk[2] - mk[0]), (karta[3] - karta[1]) / (mk[3] - mk[1])
    return lambda x, y: (karta[0] + (x - mk[0]) * sx, karta[1] + (y - mk[1]) * sy)


L, R = przenies(MK_L, G["karta_l"]), przenies(MK_P, G["karta_p"])


def slot(nazwa, x, y, bok, sylwetka=None, z=4):
    """Slot przedmiotu: pusty kafelek, sylwetka (gdy pusty), cienka ramka rzadkości (gdy pełny), ikona."""
    dz = [C.obraz("Tlo", (0, 0, 1, 1), "CandySlotEmpty", z, "Slice", **C.RAMKA9)]
    if sylwetka:
        dz.append(C.obraz("Sylwetka", (0.2, 0.2, 0.6, 0.6), sylwetka, z + 1, "Fit", ImageColor3=c3(SYLWETKA_KOLOR)))
    dz += [C.obraz("RamkaRzadkosci", (0, 0, 1, 1), "CandyFrameRare", z + 1, "Slice", Visible=False, **C.RAMKA9),
           C.obraz("Icon", (0.11, 0.11, 0.78, 0.78), None, z + 2, "Fit")]
    return node(nazwa, "ImageButton", {**ud(*P(x, y, bok, bok)), "BackgroundTransparency": 1, "Image": "",
                                       "AutoButtonColor": False, "ZIndex": z}, dz)


def postac():
    sloty = [slot("Slot_" + n, *L(KOL_L, y), SLOT, "EqSylwetka" + n) for n, y in zip(("Helmet", "Chest", "Gloves", "Boots"), WIERSZE)]
    sloty += [slot("Slot_" + n, *L(KOL_P, y), SLOT, "EqSylwetka" + n) for n, y in zip(("Amulet", "Belt", "Ring", "Trinket"), WIERSZE)]
    sloty += [slot("Slot_Weapon", *L(*BRON), SLOT, "EqSylwetkaWeapon"), slot("Slot_OffHand", *L(*TARCZA), SLOT, "EqSylwetkaOffHand")]
    (px, py), (px1, py1) = L(*PORTRET[:2]), L(*PORTRET[2:])
    portret = node("Portrait", "Frame", {**ud(*P(px, py, px1 - px, py1 - py)), "BackgroundColor3": c3("8CCBF2"),
                                         "ClipsDescendants": True, "ZIndex": 3}, [
        corner(0.05), node("UIStroke", "UIStroke", {"Color": c3("5E8FBE"), "Thickness": 4, "LineJoinMode": "Round"}),
        node("UIGradient", "UIGradient", {"Rotation": 90, "Color": {"ColorSequence": {"keypoints": [
            {"time": 0, "color": c3("6DB8EE")}, {"time": 1, "color": c3("D6EEFC")}]}}}),
        node("Head", "ImageLabel", {**ud(0, 0, 1, 1), "BackgroundTransparency": 1, "Image": "", "ScaleType": "Crop", "Active": False,
                                    "ZIndex": 4}, [corner(0.05)]),
    ])
    (bx, by), (bx1, by1) = L(*PASEK[:2]), L(*PASEK[2:])
    pasek = C.ramka("LevelBar", P(bx, by, bx1 - bx, by1 - by), C.GRANAT, 0.5, 3, C.INK, 3, [
        node("Fill", "Frame", {**ud(0, 0, 0.6, 1), "BackgroundColor3": c3("62D648"), "ZIndex": 4}, [
            corner(0.5), node("Shine", "Frame", {**ud(0.06, 0.16, 0.88, 0.22), "BackgroundColor3": c3("C0F598"), "ZIndex": 5}, [corner(0.5)])])],
        ClipsDescendants=True)
    cx, cy = L(*PLAKIETKA[:2])
    d = PLAKIETKA[2]
    plak = node("LevelBadge", "ImageLabel", {**ud(*P(cx - d / 2, cy - d / 2, d, d)), "BackgroundTransparency": 1,
                                             "Image": C.img("EqPoziom"), "ScaleType": "Fit", "Active": False, "ZIndex": 5}, [
        C.napis("LevelText", (0.1, 0.16, 0.8, 0.72), "1", 26, z=6)])
    return [node("Character", "Frame", {**ud(0, 0, 1, 1), "BackgroundTransparency": 1, "ZIndex": 3}, [
        portret, pasek, plak,
        node("EquipSlots", "Frame", {**ud(0, 0, 1, 1), "BackgroundTransparency": 1, "ZIndex": 3}, sloty)])]


def statystyki():
    karty = []
    for (stat, skrot, (ox, oy), szer_nazwy), (x0, y0, x1, y1) in zip(STATY, G["kafle_statystyk"]):
        w, h = x1 - x0, y1 - y0
        nx = 58
        karty.append(node("Card_" + stat, "Frame", {**ud(*P(x0, y0, w, h)), "BackgroundTransparency": 1, "ZIndex": 3}, [
            C.obraz("Icon", (11 / w, (h - 40) / 2 / h, 40 / w, 40 / h), "StatIkonyArkusz", 4, "Fit",
                    ImageRectOffset=[ox, oy], ImageRectSize=[128, 128]),
            # nazwa ma pole na swoją szerokość, liczba resztę kafla — duża liczba sama maleje (D-255)
            C.tresc("StatName", (nx / w, 0.22, szer_nazwy / w, 0.56), skrot, 25, C.CIEMNY, "Left", 4),
            C.napis("StatValue", ((nx + szer_nazwy + 5) / w, 0.32, (w - nx - szer_nazwy - 5 - 16) / w, 0.5), "0", 23, kolor="FFFFFF", wyrown="Center", z=4),  # agent Pawła, 14.12 (playtest #14a): liczba wyśrodkowana, biała z czarną obwódką (Paweł), margines 16 px, środek na 0.57 wysokości (Paweł: „lekko za wysoko”), wysokość 0.5 (Paweł: „lekko mniejsze”)
        ]))
    return [node("Stats", "Frame", {**ud(0, 0, 1, 1), "BackgroundTransparency": 1, "ZIndex": 3}, karty)]


def zakladki():
    """Zakładki boczne: obraz przylega lewym brzegiem do prawej karty. ZIndex 0 = pod ramą okna, 2 = na ramie (aktywna)."""
    wynik = []
    for kat in ZAKLADKI:
        x, y, w, h = G["zakladki"][kat]
        wynik.append(node("Tab" + kat, "ImageButton", {
            "AnchorPoint": [0, 0.5], **ud((x - PX0) / PW, (y + h / 2 - PY0) / PH, w / PW, h / PH), "BackgroundTransparency": 1,
            "Image": C.img("EqZakladka" + kat), "ScaleType": "Stretch", "AutoButtonColor": False,
            "ZIndex": 2 if kat == "Weapons" else 0}, [node("UIScale", "UIScale", {"Scale": 1})]))
    return wynik


def plecak():
    sloty = []
    for k in range(18):
        x, y = R(KAFLE_X[k % 6], KAFLE_Y[k // 6])
        sloty.append(slot(f"BagSlot{k + 1:02d}", x, y, KAFEL))

    def strzalka(nazwa, obraz_, r):
        (x, y), (w, h) = R(r[0], r[1]), r[2:]
        return node(nazwa, "ImageButton", {"AnchorPoint": [0.5, 0.5], **ud(*P(x + w / 2, y + h / 2, w, h)), "BackgroundTransparency": 1,
                                           "Image": C.img(obraz_), "ScaleType": "Fit", "AutoButtonColor": False, "ZIndex": 4},
                    [node("UIScale", "UIScale", {"Scale": 1})])

    kropki = []
    for i, (kx, ky) in enumerate(KROPKI):
        x, y = R(kx, ky)
        kropki.append(C.ramka(f"Dot{i + 1}", P(x - KROPKA / 2, y - KROPKA / 2, KROPKA, KROPKA), "6FAEDD", 0.5, 4, "4E86B8", 4))
    strony = node("Pages", "Frame", {**ud(0, 0, 1, 1), "BackgroundTransparency": 1, "ZIndex": 3}, [
        strzalka("PrevPage", "EqStrzalkaL", STRZALKI[0]), strzalka("NextPage", "EqStrzalkaP", STRZALKI[1]),
        node("Dots", "Frame", {**ud(0, 0, 1, 1), "BackgroundTransparency": 1, "ZIndex": 4}, kropki)])
    nx0, ny0, nx1, ny1 = G["naglowek"]
    naglowek = node("BackpackTitle", "Frame", {**ud(*P(nx0, ny0, nx1 - nx0, ny1 - ny0)), "BackgroundTransparency": 1, "ZIndex": 3}, [
        C.napis("Text", (0.1, 0.16, 0.8, 0.72), "BACKPACK", 44, z=4)])
    return [naglowek, node("BackpackGrid", "Frame", {**ud(0, 0, 1, 1), "BackgroundTransparency": 1, "ZIndex": 3}, sloty), strony]


def buduj():
    tx0, ty0, tx1, ty1 = G["tlo"]
    bx0, by0, bx1, by1 = G["baner"]
    xx, xy, xb = X_GUZIK
    # Panel ma stały rozmiar w pikselach makiety; do ekranu dopasowuje go UIScale (Shared.CandyOkno.dopasuj) — obrysy,
    # rogi i ramki 9-polowe chudną razem z oknem (D-257).
    panel = node("Panel", "Frame", {"AnchorPoint": [0.5, 0.5], "Position": {"UDim2": [[0.5, 0], [0.5, 0]]},
                                    "Size": {"UDim2": [[0, PW], [0, PH]]}, "BackgroundTransparency": 1}, [
        node("UIScale", "UIScale", {"Scale": 1}),
        node("InputBlocker", "TextButton", {**ud(*P(G["rama"][0], G["rama"][1], G["rama"][2] - G["rama"][0], G["rama"][3] - G["rama"][1])),
                                            "BackgroundTransparency": 1, "Text": "", "AutoButtonColor": False, "ZIndex": 0}),
        *zakladki(),
        node("Art", "Frame", {**ud(*P(tx0, ty0, tx1 - tx0, ty1 - ty0)), "BackgroundTransparency": 1, "ZIndex": 1}, [
            C.obraz(f"Tile{n}", (cx * 0.5, cy * 0.5, 0.5, 0.5), f"EqOkno{n}", 1)
            for n, (cx, cy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)], 1)]),
        C.napis("Title", P(bx0 + 40, by0 + 12, bx1 - bx0 - 80, by1 - by0 - 26), "EQUIPMENT", 62, z=4),
        node("CloseButton", "ImageButton", {"AnchorPoint": [0.5, 0.5], **ud(*P(xx, xy, xb, xb)), "BackgroundTransparency": 1,
                                            "Image": C.img("CandyX"), "ScaleType": "Fit", "AutoButtonColor": False, "ZIndex": 6},
             [node("UIScale", "UIScale", {"Scale": 1})]),
        *postac(), *statystyki(), *plecak(),
    ])
    return {"ClassName": "ScreenGui",
            "Properties": {"Enabled": False, "ResetOnSpawn": False, "IgnoreGuiInset": True, "ZIndexBehavior": "Sibling", "DisplayOrder": 20},
            "Children": [node("Backdrop", "TextButton", {**ud(0, 0, 1, 1), "BackgroundColor3": [0, 0, 0],
                                                         "BackgroundTransparency": 0.45, "Text": "", "AutoButtonColor": False}),
                         panel]}


def podglad(wyjscie):
    """Obraz kontrolny w stanie z makiety 02: te same przedmioty, statystyki 10.95K, poziom 12, pierwsza strona."""
    C.PODGLAD = True
    g = buduj()
    z = C.znajdz
    panel = g["Children"][1]
    lokalne = {}
    przyklady = [("BagSlot01", "Common", "IkonyPrzedmiotow/rycerz_buty"), ("BagSlot02", "Uncommon", "IkonyPrzedmiotow/kot_mag_las_kapelusz"),
                 ("BagSlot03", "Rare", "IkonyPrzedmiotow/rycerz_bagno_zbroja"), ("BagSlot04", "Epic", "IkonyPrzedmiotow/kot_mag_dzungla_kostur"),
                 ("BagSlot05", "Legendary", "BronieEfektyIkony/legenda_jaguar"), ("BagSlot06", "Unique", "BronieEfektyIkony/unique_smok"),
                 ("Slot_Helmet", "Uncommon", "IkonyPrzedmiotow/rycerz_las_helm"), ("Slot_Weapon", "Rare", "IkonyPrzedmiotow/rycerz_bagno_miecz")]
    for nazwa, rz, ikona in przyklady:
        s = z(panel, nazwa)
        p = ROOT / f"assets/processed/{ikona}.png"
        if not p.exists():
            continue
        lokalne["ik_" + nazwa] = p
        z(s, "Icon")["Properties"]["Image"] = "podglad:ik_" + nazwa
        r = z(s, "RamkaRzadkosci")["Properties"]
        r["Image"], r["Visible"] = "podglad:CandyFrame" + rz, True
        syl = z(s, "Sylwetka")
        if syl:
            syl["Properties"]["Visible"] = False
    for stat, _, _, _ in STATY:
        z(z(panel, "Card_" + stat), "StatValue")["Properties"]["Text"] = "10.95K"
    z(panel, "LevelText")["Properties"]["Text"] = "12"
    glowa = ROOT / "assets/processed/RacePortraits/PortraitHuman_v2.png"
    if glowa.exists():
        lokalne["glowa"] = glowa
        z(panel, "Head")["Properties"]["Image"] = "podglad:glowa"
    k = z(panel, "Dot1")
    k["Properties"]["BackgroundColor3"] = c3("FFD23E")
    C.znajdz(k, "UIStroke")["Properties"]["Color"] = c3("A8821E")
    C.rysuj_podglad(g["Children"], wyjscie, rozmiary=((1920, 1080),), lokalne=lokalne, kadr=(0.3, 0.3, 0.74, 0.74))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "podglad":
        podglad(ROOT / "assets/processed/CandyEq/_podglad_okno.jpg")
        return
    brak = C.brak_w_roblox(WYMAGANE)
    if brak:
        raise SystemExit("Brak w Roblox: " + ", ".join(brak))
    OUT.write_text(json.dumps(buduj(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("ok", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
