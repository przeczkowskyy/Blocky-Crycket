#!/usr/bin/env python3
"""HUD w stylu Candy Sky (D-249; makiety assets/makiety/candy-sky/01_hud.jpg i 38_szuflada_questow.jpg) — etap 1
wdrażania makiet do gry (Paweł 9.12.2026). Przebudowuje w src/gui/HUD.model.json: panel gracza (ramka portretu
i dwa liczniki), długi pasek doświadczenia na dole ekranu, kolumnę sześciu guzików i szufladę questów.
Części: assets/processed/CandyHud/ (wycięte z arkusza Candy Sky), ID z assets/manifest.json.

Wymiary są przepisane z kodu makiety (assets/makiety/candy-sky/kod/archiwum/hud_candy_podglad2.py, ekran 1920 × 1080)
i zamienione na ułamki — w modelu wszystko jest w Scale, jak w dotychczasowym HUD (tools/hud_pety_build_gui.py).
Nazwy, których szukają skrypty, zostają: PlayerPanel/{FrameArt, Gold, Gems}, LeftColumn/<Nazwa>Slot/<Nazwa>
(wskazówki Karola: HUD/LeftColumn/TeleportSlot/Teleport), QuestDrawer/{Tab, TabOpenArt, Quest1..3}. Nowe: XPPanel
(pasek z poziomem na dole: XPBar/XPFill, Level, XPText), PlayerPanel/Portrait (głowa rasy, obraz ustawia klient).
Po XPPanel klient rozpoznaje nowy układ.

Użycie:
  python tools/hud_candy_build_gui.py czesci              zakładka „schowaj” (strzałka w prawo) z zakładki „wysuń”
  python tools/hud_candy_build_gui.py podglad [plik.jpg]  obraz kontrolny z lokalnych plików — niczego nie zapisuje w grze
  python tools/hud_candy_build_gui.py                     zapis src/gui/HUD.model.json; odmawia, gdy części nie są w Roblox
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shop_build_gui as S  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HUD = ROOT / "src/gui/HUD.model.json"
CZESCI = ROOT / "assets/processed/CandyHud"
node, ud, c3, corner = S.node, S.ud, S.c3, S.corner
LG = S.FONT  # Luckiest Guy: tytuły i liczby (D-254)
FREDOKA = {"Font": {"family": "rbxasset://fonts/families/FredokaOne.json", "weight": "Regular", "style": "Normal"}}
INK, GRANAT, CIEMNY = "100E14", "1A2C58", "1E3456"
BIALY, BRZEG = "FAFDFF", "84B2D6"
PRZYCISKI = ["Teleport", "Equipment", "Skills", "Pets", "Index", "Shop"]
RASY = ["Human", "Demon", "DarkElf", "Elf", "Orc", "Goblin", "Demigod"]
PODGLAD = False  # w podglądzie obrazy to znaczniki „podglad:<Nazwa>”, czytane z dysku

# ---------------------------------------------------------------- wymiary z makiety (ekran 1920 × 1080)
EW, EH = 1920.0, 1080.0
RAMKA_W, RAMKA_H = 140.0, 140.0 * 1024 / 838  # CandyHudPortraitFrame 838 × 1024
PW, PH = 396.0, RAMKA_H  # panel gracza: ramka + 12 px odstępu + licznik 244 px
GUZIK_W, GUZIK_H, GUZIK_ODSTEP = 272.0, 272.0 * 227 / 813, 8.0  # CandyHudBtn* 813 × 227
KOLUMNA_Y = 28 + RAMKA_H + 16
XW, XH = 820.0, 66.0  # pasek doświadczenia; grafika 897 × 195 rozciągana środkiem (końce bez zmian)
XP_SRC = (897, 195, 323, 771)  # szerokość, wysokość, koniec lewej części, początek prawej
XP_TOR = (0.08, 0.273, 0.896, 0.5)  # tor paska jako ułamek XPPanel — zmierzony poleceniem „czesci”
SW, SH = 512.0, 542.0  # szuflada questów z trzema questami (96 nagłówek + 3 × (132 + 12) + 14)
WIERSZ_H, WIERSZ_ODSTEP = 132.0, 12.0


def img(name):
    if PODGLAD:
        return "podglad:" + name
    i = S.MAN.get(name, {}).get("roblox_image")
    return f"rbxassetid://{i}" if i else ""


def napis(nazwa, r, tekst, px, kolor="FFFFFF", wyrown="Center", z=5, font=None, obrys=True, srodek=False):
    """Napis w Scale. px = wysokość liter na ekranie 1080 (górna granica), r = (x, y, w, h) w ułamkach rodzica.
    srodek=True: r podaje środek zamiast lewego górnego rogu, a napis dostaje UIScale (podskok przy zmianie)."""
    dz = [node("UITextSizeConstraint", "UITextSizeConstraint", {"MaxTextSize": max(8, round(px)), "MinTextSize": 6})]
    if obrys:
        dz.append(node("UIStroke", "UIStroke", {"Color": c3(INK), "Thickness": round(max(2.0, px * 0.09), 1),
                                                "LineJoinMode": "Round", "ApplyStrokeMode": "Contextual"}))
    p = {**ud(*r), "BackgroundTransparency": 1, "Text": tekst, "TextColor3": c3(kolor), "FontFace": font or LG,
         "TextScaled": True, "TextXAlignment": wyrown, "TextYAlignment": "Center", "Active": False, "ZIndex": z}
    if srodek:
        p["AnchorPoint"] = [0.5, 0.5]
        dz.append(node("UIScale", "UIScale", {"Scale": 1}))
    return node(nazwa, "TextLabel", p, dz)


def obraz(nazwa, r, plik, z=1, skala="Stretch", **inne):
    return node(nazwa, "ImageLabel", {**ud(*r), "BackgroundTransparency": 1, "Image": img(plik), "ScaleType": skala,
                                      "Active": False, "ZIndex": z, **inne})


def ramka(nazwa, r, kolor, rog, z=1, obrys=None, grubosc=3, dzieci=None, **inne):
    dz = [corner(rog)]
    if obrys:
        dz.append(node("UIStroke", "UIStroke", {"Color": c3(obrys), "Thickness": grubosc, "LineJoinMode": "Round"}))
    return node(nazwa, "Frame", {**ud(*r), "BackgroundColor3": c3(kolor), "ZIndex": z, **inne}, dz + (dzieci or []))


# ---------------------------------------------------------------- panel gracza: portret i liczniki
def panel_gracza():
    fw = RAMKA_W / PW
    dz = [
        node("UIAspectRatioConstraint", "UIAspectRatioConstraint", {"AspectRatio": round(PW / PH, 5), "DominantAxis": "Height"}),
        obraz("FrameArt", (0, 0, fw, 1), "CandyHudPortraitFrame", 1),
        # okno ramki: 10,5–89,5 % szerokości i 9–90,5 % wysokości grafiki; głowę rasy wstawia HUDClient
        node("Portrait", "ImageLabel", {**ud(fw * 0.105, 0.09, fw * 0.79, 0.815), "BackgroundTransparency": 1,
                                        "Image": img("CandyPortraitHuman") if PODGLAD else "", "ScaleType": "Crop",
                                        "Active": False, "ZIndex": 2}, [corner(0.11)]),
    ]
    x, w = (RAMKA_W + 12) / PW, 244 / PW
    for nazwa, plik, y, wys in (("Gold", "CandyHudCounterFish", 6, 220), ("Gems", "CandyHudCounterGems", 88, 222)):
        h = 244 * wys / 702 / PH
        dz.append(obraz(nazwa + "Pill", (x, y / PH, w, h), plik, 2))
        dz.append(napis(nazwa, (x + w * 0.62, y / PH + h * 0.5, w * 0.56, h * 0.62), "0", h * PH * 0.5, z=4, srodek=True))
    return node("PlayerPanel", "Frame", {"BackgroundTransparency": 1, "Position": {"UDim2": [[round(40 / EW, 5), 0], [round(28 / EH, 5), 0]]},
                                         "Size": {"UDim2": [[0.5, 0], [round(PH / EH, 5), 0]]}}, dz)


# ---------------------------------------------------------------- pasek doświadczenia na dole ekranu
def pasek_xp():
    sw, sh, lewy, prawy = XP_SRC
    k = XH / sh
    lw, pw = lewy * k / XW, (sw - prawy) * k / XW
    tx, ty, tw, th = XP_TOR

    def kawalek(nazwa, r, x0, x1, z):
        return obraz(nazwa, r, "CandyHudXpBar", z, ImageRectOffset=[x0, 0], ImageRectSize=[x1 - x0, sh])

    znaczek = round(sh * 1.02)  # żółty znaczek poziomu wraca na wierzch, nad wypełnienie
    dz = [
        node("UIAspectRatioConstraint", "UIAspectRatioConstraint", {"AspectRatio": round(XW / XH, 4)}),
        # środek o włos szerszy niż przerwa między końcami, żeby na łączeniach nie było szczeliny
        kawalek("ArtM", (lw - 0.004, 0, 1 - lw - pw + 0.008, 1), lewy + 4, prawy - 4, 1),
        kawalek("ArtL", (0, 0, lw, 1), 0, lewy, 2),
        kawalek("ArtR", (1 - pw, 0, pw, 1), prawy, sw, 2),
        node("XPBar", "Frame", {**ud(tx, ty, tw, th), "BackgroundTransparency": 1, "ZIndex": 3}, [
            node("XPFill", "Frame", {"Size": {"UDim2": [[0, 0], [1, 0]]}, "BackgroundColor3": c3("62D648"), "Visible": False,
                                     "ZIndex": 3}, [corner(0.5), ramka("Highlight", (0.03, 0.14, 0.94, 0.2), "BEF596", 0.5, 4)])]),
        kawalek("Badge", (0, 0, znaczek * k / XW, 1), 0, znaczek, 5),
        napis("Level", (XH * 0.5 / XW, 0.52, XH * 0.84 / XW, 0.62), "1", XH * 0.5, z=6, srodek=True),
        napis("XPText", (tx + tw * 0.1, ty + th * 0.08, tw * 0.8, th * 0.84), "0 / 100 XP", th * XH * 0.66, z=6),
    ]
    return node("XPPanel", "Frame", {"BackgroundTransparency": 1, "AnchorPoint": [0.5, 1],
                                     "Position": {"UDim2": [[0.5, 0], [round(1 - 16 / EH, 5), 0]]},
                                     "Size": {"UDim2": [[round(XW / EW, 5), 0], [round(XH / EH, 5), 0]]}}, dz)


# ---------------------------------------------------------------- kolumna guzików
def slot(nazwa, kolejnosc):
    px = GUZIK_H * 0.40
    pole = (0.635 - 0.29, 0.5 - 0.26, 0.58, 0.52)  # środek napisu 63,5 % szerokości guzika, najwyżej 58 % szerokości
    cien = napis("LabelShadow", (pole[0], pole[1] + 0.05, pole[2], pole[3]), nazwa.upper(), px, INK, z=2)
    return node(nazwa + "Slot", "Frame", {"BackgroundTransparency": 1, "LayoutOrder": kolejnosc}, [
        node(nazwa, "ImageButton", {"AnchorPoint": [0.5, 0.5], **ud(0.5, 0.5, 1, 1), "BackgroundTransparency": 1,
                                    "Image": img("CandyHudBtn" + nazwa), "ScaleType": "Stretch", "AutoButtonColor": False},
             [node("UIScale", "UIScale", {"Scale": 1}), cien, napis("Label", pole, nazwa.upper(), px, z=3)])])


def kolumna(stary):
    n = len(PRZYCISKI)
    odstep = GUZIK_ODSTEP / GUZIK_H
    jedn = n + (n - 1) * odstep
    wys = jedn * GUZIK_H
    dz = [
        node("UIAspectRatioConstraint", "UIAspectRatioConstraint", {"AspectRatio": round(GUZIK_W / wys, 4),
                                                                     "AspectType": "ScaleWithParentSize", "DominantAxis": "Height"}),
        node("UIGridLayout", "UIGridLayout", {"FillDirection": "Vertical", "FillDirectionMaxCells": n, "SortOrder": "LayoutOrder",
                                              "StartCorner": "TopLeft", "HorizontalAlignment": "Left", "VerticalAlignment": "Top",
                                              "CellSize": {"UDim2": [[1, 0], [round(1 / jedn, 5), 0]]},
                                              "CellPadding": {"UDim2": [[0, 0], [round(odstep / jedn, 5), 0]]}}),
    ] + [slot(nazwa, k) for k, nazwa in enumerate(PRZYCISKI, 1)]
    gildie = znajdz(stary, "GuildsSlot")  # gildie wyłączone „na razie” (Paweł 25.11): ukryty przycisk zostaje w modelu
    if gildie:
        gildie = copy.deepcopy(gildie)
        gildie["Properties"].update({"Visible": False, "LayoutOrder": 99})
        dz.append(gildie)
    return node("LeftColumn", "Frame", {"BackgroundTransparency": 1, "AnchorPoint": [0, 0.5],
                                        "Position": {"UDim2": [[round(40 / EW, 5), 0], [round((KOLUMNA_Y + wys / 2) / EH, 4), 0]]},
                                        "Size": {"UDim2": [[1, 0], [round(wys / EH, 4), 0]]}}, dz)


# ---------------------------------------------------------------- szuflada questów
def wiersz_questa(i):
    w, h = SW - 36, WIERSZ_H

    def f(x, y, ww, hh):
        return (x / w, y / h, ww / w, hh / h)

    return ramka(f"Quest{i}", (18 / SW, (96 + (i - 1) * (WIERSZ_H + WIERSZ_ODSTEP)) / SH, w / SW, h / SH), BIALY, 0.2, 3, BRZEG, 3, [
        napis("Name", f(22, 12, 330, 36), "", 28, wyrown="Left", z=5),
        napis("Desc", f(24, 50, 330, 26), "", 19, CIEMNY, "Left", 5, FREDOKA, obrys=False),
        ramka("Bar", f(22, WIERSZ_H - 44, 282, 30), GRANAT, 0.5, 4, INK, 3, [
            ramka("Fill", (0, 0, 0, 1), "62D056", 0.5, 5, Visible=False),
            napis("Text", (0.05, 0.08, 0.9, 0.84), "", 20, z=6)]),
        napis("Reward", f(312, WIERSZ_H - 47, 78, 36), "", 30, "FFD450", "Right", 5),
        node("RewardIcon", "ImageLabel", {**ud(*f(396, WIERSZ_H - 51, 44, 44)), "BackgroundTransparency": 1, "Image": "",
                                          "ScaleType": "Fit", "ZIndex": 5}),
        ramka("Check", f(410, 10, 52, 52), "4AB84E", 0.5, 6, INK, 3, [napis("Mark", (0.1, 0.1, 0.8, 0.8), "✓", 30, z=7, obrys=False)],
              Visible=False),
    ])


def szuflada():
    def f(x, y, ww, hh):
        return (x / SW, y / SH, ww / SW, hh / SH)

    gradient = node("UIGradient", "UIGradient", {"Rotation": 90, "Color": {"ColorSequence": {"keypoints": [
        {"time": 0, "color": c3("C4E6FD")}, {"time": 1, "color": c3("88C2F0")}]}}})
    dz = [
        node("UIAspectRatioConstraint", "UIAspectRatioConstraint", {"AspectRatio": round(SW / SH, 4), "DominantAxis": "Height"}),
        # zakładka wystaje w lewo spod panelu; gdy szuflada jest schowana, widać tylko ją (QuestyClient)
        node("Tab", "ImageButton", {"AnchorPoint": [1, 0.5], **ud(0.02, 0.5, 84 / SW, 84 * 300 / 283 / SH), "BackgroundTransparency": 1,
                                    "Image": img("CandyHudQuestTab"), "ScaleType": "Fit", "AutoButtonColor": False, "ZIndex": 1}, [
            node("UIScale", "UIScale", {"Scale": 1}),
            ramka("Dot", (0.62, -0.1, 0.44, 0.44 * 283 / 300), "E84E46", 0.5, 3, INK, 3,
                  [napis("Count", (0.1, 0.12, 0.8, 0.8), "1", 22, z=4)], Visible=False)]),
        node("TabOpenArt", "ImageLabel", {**ud(0, 0, 0, 0), "BackgroundTransparency": 1, "Visible": False,
                                          "Image": img("CandyHudQuestTabOpen")}),
        # panel: karta Candy Sky (jasnoniebieski gradient, ciemny obrys, cienka jasna ramka w środku)
        node("Panel", "Frame", {**ud(0, 0, 1, 1), "BackgroundColor3": c3("FFFFFF"), "ZIndex": 2}, [
            corner(0.07), gradient, node("UIStroke", "UIStroke", {"Color": c3(INK), "Thickness": 5, "LineJoinMode": "Round"}),
            node("Inner", "Frame", {**ud(12 / SW, 12 / SH, 1 - 24 / SW, 1 - 24 / SH), "BackgroundTransparency": 1, "ZIndex": 2}, [
                corner(0.052), node("UIStroke", "UIStroke", {"Color": c3("FFFFFF"), "Transparency": 0.5, "Thickness": 3})])]),
        obraz("Icon", f(22, 18, 64, 64), "QuestIkonaDzienne", 4, "Fit"),
        napis("Title", f(96, 26, 200, 50), "QUESTS", 40, wyrown="Left", z=4),
        ramka("Ready", f(SW - 196, 27, 176, 46), "FFD646", 0.5, 4, INK, 4, [napis("Text", (0.06, 0.12, 0.88, 0.8), "1 READY", 24, z=5)],
              Visible=False),
        ramka("Empty", f(18, 96, SW - 36, 140), BIALY, 0.18, 3, BRZEG, 3, [
            napis("Title", (0.05, 0.14, 0.9, 0.36), "NO QUESTS YET", 32, z=5),
            napis("Hint", (0.05, 0.56, 0.9, 0.26), "Pick up to 3 at the quest board", 22, CIEMNY, z=5, font=FREDOKA, obrys=False)],
              Visible=False),
    ] + [wiersz_questa(i) for i in (1, 2, 3)]
    return node("QuestDrawer", "Frame", {"AnchorPoint": [1, 0.5], "Position": {"UDim2": [[1, 0], [0.482, 0]]},
                                         "Size": {"UDim2": [[0.34, 0], [round(SH / EH, 4), 0]]}, "BackgroundTransparency": 1}, dz)


def znajdz(n, nazwa):
    if n.get("Name") == nazwa:
        return n
    for c in n.get("Children", []):
        w = znajdz(c, nazwa)
        if w:
            return w
    return None


def zloz():
    g = json.loads(HUD.read_text(encoding="utf-8"))
    nowe = [panel_gracza(), pasek_xp(), kolumna(g), szuflada()]
    g["Children"] = nowe + [c for c in g["Children"] if c.get("Name") not in (
        "PlayerPanel", "XPPanel", "LeftColumn", "RightColumn", "BottomRow", "ButtonGrid", "QuestDrawer")]
    return g


WYMAGANE = (["CandyHudPortraitFrame", "CandyHudCounterFish", "CandyHudCounterGems", "CandyHudXpBar", "CandyHudQuestTab",
             "CandyHudQuestTabOpen", "QuestIkonaDzienne"] + ["CandyHudBtn" + n for n in PRZYCISKI]
            + ["CandyPortrait" + r for r in RASY])


# ---------------------------------------------------------------- części pochodne i pomiar
def czesci():
    import numpy as np
    from PIL import Image
    # zakładka „schowaj”: ta sama zakładka, strzałka odbita w poziomie (pole strzałki z zapasem na obrys)
    t = Image.open(CZESCI / "CandyHudQuestTab.png").convert("RGBA")
    a = np.asarray(t).astype(int)
    zolte = (a[..., 3] > 200) & (a[..., 0] > 200) & (a[..., 1] > 150) & (a[..., 2] < 120)
    ys, xs = np.where(zolte)
    z = 20
    pole = (max(0, xs.min() - z), max(0, ys.min() - z), min(t.width, xs.max() + z), min(t.height, ys.max() + z))
    t.paste(t.crop(pole).transpose(Image.FLIP_LEFT_RIGHT), pole[:2])
    t.save(CZESCI / "CandyHudQuestTabOpen.png")
    print("ok", (CZESCI / "CandyHudQuestTabOpen.png").relative_to(ROOT), "pole strzałki", pole)
    # tor paska doświadczenia po rozciągnięciu do 820 × 66 — ułamki dla XP_TOR
    sw, sh, lewy, prawy = XP_SRC
    src = Image.open(CZESCI / "CandyHudXpBar.png").convert("RGBA")
    assert src.size == (sw, sh), src.size
    k = XH / sh
    L = src.crop((0, 0, lewy, sh)).resize((round(lewy * k), int(XH)), Image.LANCZOS)
    P = src.crop((prawy, 0, sw, sh)).resize((round((sw - prawy) * k), int(XH)), Image.LANCZOS)
    M = src.crop((lewy, 0, prawy, sh)).resize((int(XW) - L.width - P.width, int(XH)), Image.LANCZOS)
    b = Image.new("RGBA", (int(XW), int(XH)))
    b.paste(L, (0, 0)); b.paste(M, (L.width, 0)); b.paste(P, (L.width + M.width, 0))
    pa = np.asarray(b).astype(int)
    tor = (pa[..., 3] > 200) & (pa[..., 2] > pa[..., 0] + 18) & (pa[..., 2] < 120) & (pa[..., 0] < 70)
    wiersze, kolumny = tor.sum(1), tor.sum(0)
    yy = np.where(wiersze > wiersze.max() * 0.9)[0]
    xx = np.where(kolumny > kolumny.max() * 0.9)[0]
    x0, x1, y0, y1 = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1
    print("tor paska px:", x0, y0, x1, y1, "-> XP_TOR =", tuple(round(float(v), 3) for v in (x0 / XW, y0 / XH, (x1 - x0) / XW, (y1 - y0) / XH)))


# ---------------------------------------------------------------- podgląd: prosty rysownik modelu (tylko Scale)
def podglad(wyjscie):
    from PIL import Image, ImageDraw, ImageFont
    fonty = ROOT / "assets/makiety/candy-sky/kod/fonty"
    lokalne = {"CandyPortrait" + r: ROOT / f"assets/processed/RacePortraits/Portrait{r}_v2.png" for r in RASY}

    def plik(znacznik):
        nazwa = znacznik.split(":", 1)[1]
        p = lokalne.get(nazwa) or CZESCI / f"{nazwa}.png"
        if not p.exists():
            p = ROOT / S.MAN[nazwa]["processed"]
        return Image.open(p).convert("RGBA")

    def u(p, klucz):
        v = p.get(klucz)
        return v.get("UDim2", v) if v else None

    def kolor(k, alfa=1.0):
        return tuple(round(x * 255) for x in k) + (round(255 * alfa),)

    def rog(n, w, h):
        for c in n.get("Children", []):
            if c["ClassName"] == "UICorner":
                s, o = c["Properties"]["CornerRadius"]["UDim"]
                return min(s * min(w, h) + o, min(w, h) / 2)
        return 0

    def dziecko(n, klasa):
        return next((c for c in n.get("Children", []) if c["ClassName"] == klasa), None)

    def rysuj(n, ob, rodz, narzucony=None):
        p = n.get("Properties", {})
        if n["ClassName"].startswith("UI") or p.get("Visible") is False:
            return
        rx, ry, rw, rh = rodz
        if narzucony:
            x, y, w, h = narzucony
        else:
            poz, roz = u(p, "Position") or [[0, 0], [0, 0]], u(p, "Size") or [[0, 0], [0, 0]]
            w, h = roz[0][0] * rw + roz[0][1], roz[1][0] * rh + roz[1][1]
            asp = dziecko(n, "UIAspectRatioConstraint")
            if asp and w > 0 and h > 0:
                a, ap = asp["Properties"]["AspectRatio"], asp["Properties"]
                if ap.get("AspectType") == "ScaleWithParentSize":
                    if ap.get("DominantAxis") == "Height":
                        w = h * a
                    else:
                        h = w / a
                elif w / h > a:
                    w = h * a
                else:
                    h = w / a
            ax, ay = p.get("AnchorPoint", [0, 0])
            x, y = rx + poz[0][0] * rw + poz[0][1] - ax * w, ry + poz[1][0] * rh + poz[1][1] - ay * h
        skala = ob.height / 1080
        xi, yi, wi, hi = round(x), round(y), max(1, round(w)), max(1, round(h))
        r = rog(n, w, h)
        kl = n["ClassName"]
        if kl == "Frame" and p.get("BackgroundTransparency", 0) < 1 and w >= 1 and h >= 1:
            war = Image.new("RGBA", (wi, hi), kolor(p.get("BackgroundColor3", [1, 1, 1])))
            gr = dziecko(n, "UIGradient")
            if gr:
                k0, k1 = [k["color"] for k in gr["Properties"]["Color"]["ColorSequence"]["keypoints"]]
                for j in range(hi):
                    t = j / max(1, hi - 1)
                    ImageDraw.Draw(war).line((0, j, wi, j), fill=kolor([k0[i] + (k1[i] - k0[i]) * t for i in range(3)]))
            maska = Image.new("L", (wi, hi), 0)
            ImageDraw.Draw(maska).rounded_rectangle((0, 0, wi - 1, hi - 1), radius=r, fill=255)
            ob.paste(war, (xi, yi), maska)
        if kl in ("Frame",):
            st = dziecko(n, "UIStroke")
            if st and w >= 1:
                g = max(1, round(st["Properties"]["Thickness"] * skala))
                war = Image.new("RGBA", ob.size, (0, 0, 0, 0))
                ImageDraw.Draw(war).rounded_rectangle((xi - g, yi - g, xi + wi - 1 + g, yi + hi - 1 + g), radius=r + g,
                                                      outline=kolor(st["Properties"]["Color"], 1 - st["Properties"].get("Transparency", 0)), width=g)
                ob.alpha_composite(war)
        if kl in ("ImageLabel", "ImageButton") and str(p.get("Image", "")).startswith("podglad:") and w >= 1 and h >= 1:
            im = plik(p["Image"])
            if "ImageRectSize" in p:
                ox, oy = p.get("ImageRectOffset", [0, 0])
                im = im.crop((ox, oy, ox + p["ImageRectSize"][0], oy + p["ImageRectSize"][1]))
            tryb = p.get("ScaleType", "Stretch")
            if tryb == "Stretch":
                im, px_, py_ = im.resize((wi, hi), Image.LANCZOS), xi, yi
            else:
                k = (min if tryb == "Fit" else max)(w / im.width, h / im.height)
                im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
                if tryb == "Crop":
                    lx, ty = (im.width - wi) // 2, (im.height - hi) // 2
                    im, px_, py_ = im.crop((lx, ty, lx + wi, ty + hi)), xi, yi
                else:
                    px_, py_ = xi + (wi - im.width) // 2, yi + (hi - im.height) // 2
            if r:
                maska = Image.new("L", im.size, 0)
                ImageDraw.Draw(maska).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=r, fill=255)
                im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", im.size, 0), maska))
            ob.alpha_composite(im, (px_, py_))
        if kl == "TextLabel" and p.get("Text"):
            ogr, st = dziecko(n, "UITextSizeConstraint"), dziecko(n, "UIStroke")
            fredoka = "Fredoka" in p["FontFace"]["Font"]["family"]
            px = min(ogr["Properties"]["MaxTextSize"] if ogr else 100, h * 0.92)
            d = ImageDraw.Draw(ob)

            def krój(rozmiar):
                f = ImageFont.truetype(str(fonty / ("Fredoka.ttf" if fredoka else "LuckiestGuy.ttf")), max(6, round(rozmiar)))
                if fredoka:
                    f.set_variation_by_name("SemiBold")
                return f

            f = krój(px)
            while d.textlength(p["Text"].replace("✓", "v"), font=f) > w and px > 6:
                px -= 1
                f = krój(px)
            g = max(1, round(st["Properties"]["Thickness"] * skala)) if st else 0
            wyr = p.get("TextXAlignment", "Center")
            tx = {"Left": x, "Center": x + w / 2, "Right": x + w}[wyr]
            d.text((tx, y + h / 2 + (px * 0.06 if not fredoka else 0)), p["Text"].replace("✓", "v"), font=f, fill=kolor(p["TextColor3"]),
                   anchor={"Left": "lm", "Center": "mm", "Right": "rm"}[wyr], stroke_width=g, stroke_fill=kolor(c3(INK)))
        siatka = dziecko(n, "UIGridLayout")
        dzieci = [c for c in n.get("Children", []) if not c["ClassName"].startswith("UI")]
        if siatka:
            cs, cp = u(siatka["Properties"], "CellSize"), u(siatka["Properties"], "CellPadding")
            widoczne = sorted((c for c in dzieci if c.get("Properties", {}).get("Visible") is not False),
                              key=lambda c: c["Properties"].get("LayoutOrder", 0))
            for i, c in enumerate(widoczne):
                ch = cs[1][0] * h
                rysuj(c, ob, (x, y, w, h), (x, y + i * (ch + cp[1][0] * h), cs[0][0] * w, ch))
        else:
            for c in sorted(dzieci, key=lambda c: c.get("Properties", {}).get("ZIndex", 1)):
                rysuj(c, ob, (x, y, w, h))

    g = zloz()
    # stan przykładowy jak na makietach: liczby, wypełniony pasek, trzy questy, szuflada wysunięta
    for nazwa, wartosc in (("Gold", "32.02K"), ("Gems", "120"), ("Level", "12"), ("XPText", "340 / 500 XP")):
        znajdz(g, nazwa)["Properties"]["Text"] = wartosc
    wyp = znajdz(g, "XPFill")
    wyp["Properties"].update({"Visible": True, "Size": {"UDim2": [[0.68, 0], [1, 0]]}})
    sz = znajdz(g, "QuestDrawer")
    sz["Properties"]["Position"] = {"UDim2": [[1 - 8 / EW, 0], [0.482, 0]]}
    znajdz(sz, "Tab")["Properties"]["Image"] = "podglad:CandyHudQuestTabOpen"
    znajdz(sz, "Ready")["Properties"]["Visible"] = True
    for i, (naz, opis, po, cel, nag, wal, got) in enumerate((("FOREST PATROL", "Win fights in the forest", 2, 5, "+200", "Fish", False),
                                                             ("EGG HUNTER", "Hatch eggs", 3, 3, "+300", "Fish", True),
                                                             ("FISH MARKET", "Earn fish", 210, 500, "+3", "Gem", False)), 1):
        w = znajdz(sz, f"Quest{i}")
        znajdz(w, "Name")["Properties"]["Text"] = naz
        znajdz(w, "Desc")["Properties"]["Text"] = opis
        pasek = znajdz(w, "Bar")
        znajdz(pasek, "Text")["Properties"]["Text"] = f"{po} / {cel}"
        znajdz(pasek, "Fill")["Properties"].update({"Visible": True, "Size": {"UDim2": [[po / cel, 0], [1, 0]]},
                                                    "BackgroundColor3": c3("FFC82E" if got else "62D056")})
        znajdz(w, "Reward")["Properties"]["Text"] = nag
        znajdz(w, "RewardIcon")["Properties"]["Image"] = "podglad:" + wal
        if got:
            znajdz(w, "Check")["Properties"]["Visible"] = True
            w["Properties"]["BackgroundColor3"] = c3("ECFCE2")
    tlo = Image.open(ROOT / "assets/makiety/candy-sky/kod/wejscie/tlo_miasteczko.jpg").convert("RGBA")
    # zrzut tła ma stary HUD przy brzegach — do podglądu bierzemy sam środek kadru
    tlo = tlo.crop((round(tlo.width * 0.3), round(tlo.height * 0.3), round(tlo.width * 0.74), round(tlo.height * 0.74)))
    arkusz = []
    for szer, wys in ((1920, 1080), (812, 375)):
        ob = tlo.resize((szer, wys), Image.LANCZOS)
        for c in g["Children"]:
            rysuj(c, ob, (0, 0, szer, wys))
        arkusz.append(ob.convert("RGB"))
    duzy, maly = arkusz
    plansza = Image.new("RGB", (1920, 1080 + 20 + 375), (24, 30, 52))
    plansza.paste(duzy, (0, 0))
    plansza.paste(maly, (0, 1100))
    plansza.save(wyjscie, quality=90)
    print("ok", wyjscie)


def main():
    global PODGLAD
    if sys.argv[1:2] == ["czesci"]:
        return czesci()
    if sys.argv[1:2] == ["podglad"]:
        PODGLAD = True
        return podglad(sys.argv[2] if len(sys.argv) > 2 else str(CZESCI / "_podglad_hud.jpg"))
    brak = [n for n in WYMAGANE if not S.MAN.get(n, {}).get("roblox_image")]
    if brak:
        sys.exit("Brak w Roblox (assets/manifest.json bez roblox_image): " + ", ".join(brak)
                 + "\nNajpierw wgranie po zgodzie człowieka; do tego czasu: python tools/hud_candy_build_gui.py podglad")
    HUD.write_text(json.dumps(zloz(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("ok", HUD.relative_to(ROOT))


if __name__ == "__main__":
    main()
