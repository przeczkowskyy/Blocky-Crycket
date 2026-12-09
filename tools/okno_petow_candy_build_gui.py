#!/usr/bin/env python3
"""Okno petów w stylu Candy Sky (D-249, D-259; makieta assets/makiety/candy-sky/10_okno_petow.jpg) -> src/gui/OknoPetow.model.json.

Układ przepisany z kodu makiety (assets/makiety/candy-sky/kod/pety_candy_makieta.py): pojemność plecaka z „+”, licznik
założonych, pas EQUIPPED z premią drużyny, plecak 6 × 3 (ikony 2D petów), karta wybranego peta (SELL / EQUIP), trzy guziki
na dole. Rama okna i guziki: tools/candy_ui.py + tools/candy_kit.py. Skrypt: src/client/OknoPetowClient.client.luau.

Użycie:
  python tools/okno_petow_candy_build_gui.py podglad [plik.jpg]   obraz kontrolny z plików na dysku
  python tools/okno_petow_candy_build_gui.py                      zapis modelu; odmawia, gdy części nie są w Roblox
"""
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import candy_ui as C  # noqa: E402

ROOT = C.ROOT
OUT = ROOT / "src/gui/OknoPetow.model.json"
node, ud, c3 = C.node, C.ud, C.c3
W = C.w_oknie

# ---------------------------------------------------------------- wymiary z makiety (piksele okna 1740 × 1000)
X0, Y0, X1, Y1 = C.KIT["wnetrze"] if C.KIT else (67, 162, 1659, 928)
PAS_Y = C.KIT.get("pas_y", 104.9)
M, KW = 18, 452
LX0, LX1 = X0 + M, X1 - M - KW - 16
GY0, ZH, BH = Y0 + 14, 174, 74
SY0, SY1 = GY0 + ZH + 12, Y1 - 14 - BH - 10
KOL, WIER = 6, 3
CW, CH = (LX1 - LX0 - 24) / KOL, (SY1 - SY0 - 16) / WIER
KX0, KY0, KY1 = X1 - M - KW, GY0, Y1 - 14
IKONY = ["PetyOknoKlodka", "PetyOknoPlecak", "PetyOknoPtaszek", "PetyOknoPlus", "PetyOknoLapa", "PetyOknoGwiazda", "PetyOknoMetka"]
WYMAGANE = C.CZESCI_OKNA + ["CandyPillYellow", "CandyPillBlue", "CandyPillGreen", "CandyPillRed", "CandySlotEmpty"] + \
    ["CandyFrame" + r.capitalize() for r in ("common", "uncommon", "rare", "epic", "legendary", "unique")] + IKONY


def naglowek():
    x = int(C.KIT.get("naglowek_lewy_x", 36.5))
    ew = 236
    ex = int(C.KIT.get("naglowek_prawy_x", 1535.8) - ew)
    return [
        # pojemność plecaka petów i „+” (więcej miejsc: ulepszenie Pet Bag w drzewku, D-203)
        C.ramka("Capacity", W(x + 18, PAS_Y - 28, 268, 56), C.GRANAT, 0.5, 4, C.INK, 4, [
            C.napis("Text", (0.3, 0.14, 0.62, 0.76), "0 / 50", 32, z=5)]),
        C.obraz("CapacityIcon", W(x + 30 - 39, PAS_Y - 2 - 39, 78, 78), "PetyOknoPlecak", 6, "Fit"),
        node("PlusButton", "ImageButton", {"AnchorPoint": [0.5, 0.5], **ud(*W(x + 18 + 268 + 14, PAS_Y, 58, 58)), "BackgroundTransparency": 1,
                                           "Image": C.img("PetyOknoPlus"), "ScaleType": "Fit", "AutoButtonColor": False, "ZIndex": 6},
             [node("UIScale", "UIScale", {"Scale": 1})]),
        C.ramka("Equipped", W(ex, PAS_Y - 28, ew, 56), C.GRANAT, 0.5, 4, C.INK, 4, [
            C.napis("Text", (0.3, 0.16, 0.64, 0.72), "EQUIPPED 0/2", 25, z=5)]),
        C.obraz("EquippedIcon", W(ex + 14 - 33, PAS_Y - 1 - 33, 66, 66), "PetyOknoLapa", 6, "Fit"),
    ]


def pas_zalozonych():
    f = C.w_ramce(LX0, GY0, LX1 - LX0, ZH)
    bok = 106
    dz = [C.napis("Label", f(LX0 + 24, GY0 + 12, 200, 38), "EQUIPPED", 28, wyrown="Left", z=4)]
    for i in range(4):
        cx, cy = LX0 + 24 + bok / 2 + i * (bok + 16), GY0 + 52 + bok / 2
        dz.append(C.kafel(f"Slot{i + 1}", f(cx - bok / 2, cy - bok / 2, bok, bok), 4, dzieci=[
            C.obraz("Lock", (0.5 - 27 / bok, (53 - 9 - 27) / bok, 54 / bok, 54 / bok), "PetyOknoKlodka", 6, "Fit", Visible=False),
            C.tresc("LockText", (0.05, (53 + 35 - 11) / bok, 0.9, 22 / bok), "LOCKED", 16, "789CC4", "Center", 6),
        ]))
    tx = LX0 + 24 + 4 * (bok + 16) + 14
    dz.append(C.napis("BonusLabel", f(tx, GY0 + 13, 260, 34), "TEAM BONUS", 24, "FFEC96", "Left", 4))
    for i in range(2):
        yy = GY0 + 74 + i * 50
        dz.append(C.ramka(f"Bonus{i + 1}", f(tx, yy - 22, LX1 - tx - 20, 44), C.BIALY, 0.32, 4, C.BRZEG, 3, [
            C.tresc("Text", (0.026, 0.14, 0.95, 0.72), "", 20, C.CIEMNY, "Left", 5)], Visible=False))
    return C.ramka("EquippedStrip", W(LX0, GY0, LX1 - LX0, ZH), C.PANEL, 0.14, 2, C.BRZEG, 3, dz)


def komorka(k):
    """Jedna komórka plecaka: kafelek 96 px, pod nim nazwa i dochód w zagrodzie; licznik kopii i znaczek założenia w rogach."""
    bok = 96
    kol, wier = k % KOL, k // KOL
    x, y = LX0 + 12 + kol * CW, SY0 + 10 + wier * CH
    f = C.w_ramce(x, y, CW, CH)
    cx, cy = x + CW / 2, y + 6 + bok / 2
    return node(f"Pet{k + 1:02d}", "ImageButton", {**ud(*C.w_ramce(LX0, SY0, LX1 - LX0, SY1 - SY0)(x, y, CW, CH)),
                                                   "BackgroundTransparency": 1, "Image": "", "AutoButtonColor": False, "ZIndex": 3}, [
        C.ramka("Glow", f(cx - bok / 2 - 8, cy - bok / 2 - 8, bok + 16, bok + 16), "FFD640", 0.2, 3, C.INK, 3, Visible=False),
        C.kafel("Tile", f(cx - bok / 2, cy - bok / 2, bok, bok), 4, klasa="Frame"),
        C.plakietka("Count", f(cx + bok / 2 - 34, cy - bok / 2 + 4, 46, 30), "x2", 19, 8, Visible=False),  # +4: nie zasłania dochodu z rzędu wyżej
        C.obraz("Mark", f(cx - bok / 2 + 8 - 20, cy - bok / 2 + 8 - 20, 40, 40), "PetyOknoPtaszek", 8, "Fit", Visible=False),
        C.napis("PetName", f(x + 5, cy + bok / 2 + 2, CW - 10, 26), "", 20, z=6),
        C.obraz("IncomeIcon", f(cx - 45, cy + bok / 2 + 22, 26, 26), "Fish", 6, "Fit", Visible=False),
        C.tresc("Income", f(cx - 14, cy + bok / 2 + 23, 80, 24), "", 17, "2E8A3E", "Left", 6),
    ])


def plecak():
    return C.ramka("Backpack", W(LX0, SY0, LX1 - LX0, SY1 - SY0), C.PANEL, 0.052, 2, C.BRZEG, 3,
                   [komorka(k) for k in range(KOL * WIER)] + [
                       # krótki komunikat nad dolną krawędzią plecaka (odpowiedzi serwera, podpowiedzi)
                       C.ramka("Message", (0.2, 0.905, 0.6, 0.075), C.GRANAT, 0.5, 20, C.INK, 3, [
                           C.tresc("Text", (0.04, 0.12, 0.92, 0.76), "", 19, "FFFFFF", "Center", 21)], Visible=False)])


def guziki_dolu():
    by = Y1 - 14 - BH / 2
    sz = (LX1 - LX0 - 2 * 14) / 3
    h = 66
    return [
        C.guzik("EquipBestButton", W(LX0, by - h / 2, sz, h), (sz, h), "Yellow", "EQUIP BEST", 30, "PetyOknoGwiazda"),
        C.guzik("UnequipButton", W(LX0 + sz + 14, by - h / 2, sz, h), (sz, h), "Blue", "UNEQUIP ALL", 30),
        C.guzik("SellModeButton", W(LX0 + 2 * (sz + 14), by - h / 2, sz, h), (sz, h), "Red", "SELL PETS", 30, "PetyOknoMetka"),
    ]


def karta():
    """Karta wybranego peta. Kolory ramki i belki ustawia klient według rzadkości."""
    wys = KY1 - KY0
    f = C.w_ramce(KX0, KY0, KW, wys)
    kcx = KX0 + KW / 2
    du = 236
    y = KY0 + 92 + du + 30
    gy = KY1 - 20 - 33
    sw, ew = (KW - 52) * 0.36, (KW - 52) * 0.64
    dz = [
        C.ramka("Header", f(KX0 + 10, KY0 + 10, KW - 20, 62), "2C84E2", 0.29, 3),
        C.napis("PetName", f(KX0 + 30, KY0 + 18, KW - 60, 46), "", 36, z=5),
        C.kafel("Tile", f(kcx - du / 2, KY0 + 92, du, du), 4, klasa="Frame"),
        C.plakietka("Count", f(kcx + du / 2 - 34, KY0 + 92 - 10, 46, 30), "x2", 19, 8, Visible=False),
        C.tresc("Rarity", f(KX0 + 20, y - 16, KW - 40, 32), "", 26, "2C84E2", "Center", 5),
    ]
    for i, (nazwa, etykieta) in enumerate((("Bonus", "BONUS"), ("Pen", "IN PET PEN"), ("Owned", "OWNED"))):
        yy = y + 30 + i * 72
        dz.append(C.ramka(nazwa, f(KX0 + 20, yy, KW - 40, 64), C.PANEL, 0.25, 3, C.BRZEG, 3, [
            C.tresc("Label", (16 / (KW - 40), 8 / 64, 0.8, 22 / 64), etykieta, 16, C.NIEB_TXT, "Left", 5),
            C.tresc("Text", (16 / (KW - 40), 29 / 64, 1 - 32 / (KW - 40), 28 / 64), "", 22, C.CIEMNY, "Left", 5)]))
    dz += [
        C.tresc("SellHint", f(KX0 + 20, gy - 64, KW - 40, 24), "", 18, C.NIEB_TXT, "Center", 5),
        C.guzik("SellButton", f(KX0 + 20, gy - 33, sw, 66), (sw, 66), "Red", "SELL", 28),
        C.guzik("EquipButton", f(KX0 + 20 + sw + 12, gy - 33, ew, 66), (ew, 66), "Green", "EQUIP", 34),
        # gdy nic nie jest wybrane (pusty plecak): podpowiedź zamiast treści
        C.tresc("Empty", f(KX0 + 30, KY0 + wys * 0.42, KW - 60, 70), "Tap a pet to see its details", 22, C.NIEB_TXT, "Center", 5),
    ]
    return C.ramka("Card", W(KX0, KY0, KW, wys), C.BIALY, 0.058, 2, "2C84E2", 5, dz)


def zloz():
    return C.okno("PETS", naglowek() + [pas_zalozonych(), plecak(), *guziki_dolu(), karta()])


def podglad(wyjscie):
    g = zloz()
    z = C.znajdz
    PETY = {  # jak na makiecie: id -> (nazwa, rzadkość, premia, dochód)
        "zoledziak": ("Acorny", "common", "+2% fish from fights", "+0.02/s"), "mchowy_slimak": ("Mossy Snail", "uncommon", "+3% Armor", "+0.03/s"),
        "lisciolis": ("Leaf Fox", "rare", "+15% Dexterity and Luck", "+0.06/s"), "swietlikowka": ("Glow Owl", "epic", "Light: faster mana", "+0.10/s"),
        "palkus": ("Cattail", "common", "+3% Strength", "+0.04/s"), "nenufarek": ("Lily Turtle", "uncommon", "+3% Constitution", "+0.06/s"),
        "ognik": ("Wisp", "epic", "Fire: sets enemy ablaze", "+0.18/s"), "ananasik": ("Pineapplet", "common", "+3% Dexterity", "+0.07/s")}
    PLECAK = [("ognik", 1), ("swietlikowka", 1), ("lisciolis", 2), ("nenufarek", 3), ("mchowy_slimak", 4), ("ananasik", 1), ("palkus", 5), ("zoledziak", 6)]
    ZAL, WYB = ["ognik", "swietlikowka"], "lisciolis"
    kol = C.KIT["kolory_rzadkosci"]
    lokalne = {"PET_" + p: ROOT / f"assets/processed/PetyIkony2D/{p}.png" for p in PETY}
    lokalne.update({n: ROOT / S_IKONY[n] for n in S_IKONY})

    def ustaw_kafel(kafelek, pid):
        z(kafelek, "Frame")["Properties"]["Image"] = "podglad:CandyFrame" + PETY[pid][1].capitalize()
        z(kafelek, "Icon")["Properties"]["Image"] = "podglad:PET_" + pid

    z(z(g, "Capacity"), "Text")["Properties"]["Text"] = "23 / 30"
    z(z(g, "Equipped"), "Text")["Properties"]["Text"] = "EQUIPPED 2/2"
    for i in range(4):
        s = z(g, f"Slot{i + 1}")
        if i < 2:
            ustaw_kafel(s, ZAL[i])
            z(s, "LockText")["Properties"]["Text"] = ""
            b = z(g, f"Bonus{i + 1}")
            b["Properties"]["Visible"] = True
            z(b, "Text")["Properties"]["Text"] = PETY[ZAL[i]][2]
            z(b, "UIStroke")["Properties"]["Color"] = c3(kol[PETY[ZAL[i]][1]])
        else:
            z(s, "Lock")["Properties"]["Visible"] = True
    for k, (pid, ile) in enumerate(PLECAK):
        kom = z(g, f"Pet{k + 1:02d}")
        ustaw_kafel(z(kom, "Tile"), pid)
        z(kom, "PetName")["Properties"]["Text"] = PETY[pid][0].upper()
        z(kom, "Income")["Properties"]["Text"] = PETY[pid][3]
        z(kom, "IncomeIcon")["Properties"]["Visible"] = True
        if ile > 1:
            z(kom, "Count")["Properties"]["Visible"] = True
            z(z(kom, "Count"), "Text")["Properties"]["Text"] = f"x{ile}"
        z(kom, "Mark")["Properties"]["Visible"] = pid in ZAL
        z(kom, "Glow")["Properties"]["Visible"] = pid == WYB
    k = z(g, "Card")
    n, rz, premia, dochod = PETY[WYB]
    z(k, "UIStroke")["Properties"]["Color"] = c3(kol[rz])
    z(k, "Header")["Properties"]["BackgroundColor3"] = c3(kol[rz])
    z(k, "PetName")["Properties"]["Text"] = n.upper()
    ustaw_kafel(z(k, "Tile"), WYB)
    z(k, "Count")["Properties"]["Visible"] = True
    z(k, "Rarity")["Properties"].update({"Text": rz.upper(), "TextColor3": c3(kol[rz])})
    for nazwa, tekst in (("Bonus", premia), ("Pen", dochod.replace("/s", " fish / s")), ("Owned", "2 copies, none equipped")):
        z(z(k, nazwa), "Text")["Properties"]["Text"] = tekst
    z(k, "SellHint")["Properties"]["Text"] = "Sell one copy: 120"
    z(k, "Empty")["Properties"]["Text"] = ""
    g["Children"][0]["ClassName"] = "Frame"  # przyciemnienie tła jako zwykła ramka dla rysownika
    C.rysuj_podglad(g["Children"], wyjscie, rozmiary=((1920, 1080),), lokalne=lokalne, kadr=(0.3, 0.3, 0.74, 0.74))


S_IKONY = {"PetyOknoKlodka": "assets/processed/PetyOknoIkony/klodka.png", "PetyOknoPlecak": "assets/processed/PetyOknoIkony/plecak.png",
           "PetyOknoPtaszek": "assets/processed/PetyOknoIkony/ptaszek.png", "PetyOknoPlus": "assets/processed/PetyOknoIkony/plus.png",
           "PetyOknoLapa": "assets/processed/PetyOknoIkony/lapa.png", "PetyOknoGwiazda": "assets/processed/PetyOknoIkony/gwiazda.png",
           "PetyOknoMetka": "assets/processed/PetyOknoIkony/metka.png"}


def main():
    if sys.argv[1:2] == ["podglad"]:
        C.PODGLAD = True
        return podglad(sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "assets/processed/CandyKit/_podglad_okno_petow.jpg"))
    brak = C.brak_w_roblox(WYMAGANE)
    if brak:
        sys.exit("Brak w Roblox (assets/manifest.json bez roblox_image): " + ", ".join(brak)
                 + "\nNajpierw wgranie po zgodzie człowieka; do tego czasu: python tools/okno_petow_candy_build_gui.py podglad")
    OUT.write_text(json.dumps(zloz(), indent=1, ensure_ascii=False), encoding="utf-8")
    print("ok", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
