#!/usr/bin/env python3
"""Ekran wyboru klasy i rasy w stylu Candy Sky (makiety assets/makiety/candy-sky/13_wybor_klasy.jpg i 14_wybor_rasy.jpg;
polecenie Pawła 2026-12-10: „wedle makiety uzupełniamy też UI wyboru postaci […] możesz sobie je wygenerować i poskładać”).

Jedno drzewo elementów w pikselach makiety 1920 × 1080 służy do dwóch rzeczy:
  python tools/wybor_candy_gui.py podglad     → assets/processed/CandyWybor/_podglad_klasa.jpg i _podglad_rasa.jpg
                                                 (PIL składa te same części w tych samych miejscach co gra)
  python tools/wybor_candy_gui.py gui         → src/gui/ClassSelect.model.json + src/shared/CandyWybor.luau (ID z manifestu)

Części: tools/wybor_candy_czesci.py (jeden arkusz Higgsfield). Paski, nagłówki i kafle są składane z trzech kawałków
ImageRect (lewy koniec, rozciągany środek, prawy koniec) — końce w skali wysokości, jak w CandyMale (ScaleType.Slice ucinał
dół niskich pigułek). Każdy panel trzyma proporcję (UIAspectRatioConstraint), więc ułamki kawałków są stałe; zmienną
szerokość ma tylko wypełnienie pasków statystyk — kawałki przelicza wtedy ClassSelectClient (atrybut Kap).
Logika ekranu: src/client/ClassSelectClient.client.luau. Projekt: B&C/UI/Selektor bohatera.md.
Zastępuje tools/classselect_build_gui.py (drewniana tabliczka i karta z 16–17.11).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CZ = ROOT / "assets/processed/CandyWybor"
INFO = json.loads((CZ / "wybor.json").read_text(encoding="utf-8"))
MAN = json.loads((ROOT / "assets/manifest.json").read_text(encoding="utf-8"))["assets"]
OUT_GUI = ROOT / "src/gui/ClassSelect.model.json"
OUT_LUAU = ROOT / "src/shared/CandyWybor.luau"
FONTY = ROOT / "assets/makiety/candy-sky/kod/fonty"
SW, SH = 1920, 1080
INK = "1A1B3A"
LG = "rbxasset://fonts/families/LuckiestGuy.json"
FR = "rbxasset://fonts/families/FredokaOne.json"
STATS = ["STRENGTH", "CONSTITUTION", "INTELLIGENCE", "DEXTERITY", "LUCK", "ARMOR"]
# kolejność i ikony jak w RaceData (ikony: istniejące RaceIcons, przycięte kołem w grze)
# 16.12.2026 (D-287): rudy kot (id Human) podpisany GINGER
RASY = [("Human", "GINGER"), ("Demon", "DEMON"), ("DarkElf", "DARK ELF"), ("Elf", "ELF"), ("Orc", "ORC"),
        ("Goblin", "GOBLIN"), ("Demigod", "DEMIGOD")]
IKONY_RAS = {"Human": "RaceHuman_v2", "Demon": "RaceDemon_v2", "DarkElf": "RaceDarkElf_v2", "Elf": "RaceElf_v2",
             "Orc": "RaceOrc_v2", "Goblin": "RaceGoblin_v2", "Demigod": "RaceDemigod_v2"}
# końce kawałków w pikselach obrazów (lewy, prawy); None = pół wysokości (pigułka)
KONCE = {"WybKafel": (90, 90), "WybPasekTor": (None, None), "WybPasekFill": (None, None),
         "WybPasekFillBialy": (None, None)}
for n in INFO:
    if n.startswith("WybNaglowek"):
        KONCE[n] = (110, 110)
OBRAZ_KLASY = {"Warrior": "WybNaglowekNiebieski", "Scout": "WybNaglowekZielony", "Mage": "WybNaglowekFioletowy"}


def c3(h):
    return [round(int(h[i:i + 2], 16) / 255, 4) for i in (0, 2, 4)]


# ------------------------------------------------------------------ węzły (prostokąty w pikselach makiety, absolutne)
def wezel(nazwa, klasa, rect, **kw):
    return {"n": nazwa, "k": klasa, "r": rect, "p": kw.pop("props", {}), "dz": [], **kw}


def obraz(nazwa, czesc, rect, klasa="ImageLabel", **kw):
    w = wezel(nazwa, klasa, rect, **kw)
    w["img"] = czesc
    return w


def napis(nazwa, tekst, rect, font=LG, kolor="FFFFFF", obrys=3.0, xal="Center", **kw):
    w = wezel(nazwa, "TextLabel", rect, **kw)
    w.update(t=tekst, font=font, kol=kolor, obrys=obrys, xal=xal)
    return w


def kawalki(nazwa, czesc, rect, klasa="Frame", bez_prawego=False, **kw):
    """Element z trzech kawałków ImageRect: L | M | R (końce w skali wysokości)."""
    x, y, w, h = rect
    W, H = INFO[czesc]["w"], INFO[czesc]["h"]
    lw, pw = KONCE.get(czesc, (None, None))
    lw = lw or H // 2 - 1
    pw = 0 if bez_prawego else (pw or H // 2 - 1)
    k = h / H
    root = wezel(nazwa, klasa, rect, **kw)
    root["kap"] = (lw * k, pw * k)       # szerokości końców w pikselach makiety (do przeliczeń w kliencie)
    lx, px = lw * k, pw * k
    root["dz"].append(obraz("L", czesc, (x, y, lx, h), rect_img=(0, 0, lw, H), szew=1))
    root["dz"].append(obraz("M", czesc, (x + lx, y, w - lx - px, h), rect_img=(lw, 0, W - lw - pw, H), szew=1 if pw else 0))
    if pw:
        root["dz"].append(obraz("R", czesc, (x + w - px, y, px, h), rect_img=(W - pw, 0, pw, H)))
    return root


def kolko(nazwa, ikona, cx, cy, d, klasa="ImageButton", obrys=True):
    """Portret w kole: ikona z gry przycięta kołem (CanvasGroup), bez złotej obwódki ikony."""
    # kotwica w środku: ClassSelectClient ustawia SelectedRing (też kotwica 0,5) na Position wybranego przycisku
    b = wezel(nazwa, klasa, (cx - d / 2, cy - d / 2, d, d), kwadrat=True, przyc=klasa == "ImageButton", kotwica=(0.5, 0.5))
    clip = wezel("Clip", "CanvasGroup", (cx - d / 2, cy - d / 2, d, d), kolo=True, obrysk=obrys)
    clip["dz"].append(obraz("Portrait", ikona, (cx - d * 0.61, cy - d * 0.61, d * 1.22, d * 1.22), manifest=True))
    b["dz"].append(clip)
    return b


def drzewo():
    gui = wezel("ClassSelect", "ScreenGui", (0, 0, SW, SH))
    gui["dz"].append(wezel("Vignette", "Frame", (0, 0, SW, SH), tlo=("000000", 1), z=1, pelny=True))
    # tytuł
    tw, th = 760, 760 * INFO["WybTytul"]["h"] / INFO["WybTytul"]["w"]
    tyt = obraz("TitlePlank", "WybTytul", (SW / 2 - tw / 2, 30, tw, th), kotwica=(0.5, 0), z=2)
    tyt["dz"].append(napis("Title", "CHOOSE YOUR CLASS", (SW / 2 - tw * 0.42, 30 + th * 0.17, tw * 0.84, th * 0.6), obrys=3.5))
    gui["dz"].append(tyt)
    # karta klasy (lewa)
    X, Y, W, H = 47, 207, 446, 663
    karta = obraz("StatsCard", "WybPanel", (X, Y, W, H), z=2, uiscale=True)
    karta["dz"].append(kawalki("Header", "WybNaglowekNiebieski", (X + 23, Y + 33, 400, 110)))
    karta["dz"].append(kolko("EmblemClip", "CsEmblemWarrior", X + 81, Y + 88, 84, klasa="Frame"))
    karta["dz"][-1]["dz"][0]["n"] = "EmblemClipInner"
    karta["dz"].append(napis("ClassTitle", "WARRIOR", (X + 132, Y + 50, 272, 50), obrys=3.5))
    karta["dz"].append(napis("Subtitle", "SHIELD & SWORD", (X + 132, Y + 104, 272, 26), font=FR, obrys=2.5))
    # wnętrze karty (linia ramki w WybPanel): x X+40 … X+406, y Y+52 … Y+615 — kafle mieszczą się w nim z marginesem
    # (Paweł 10.12: ramki statystyk wystawały za kartę, ostatnia wchodziła na dolny pasek)
    for i, st in enumerate(STATS, 1):
        ty = Y + 152 + (i - 1) * 76
        karta["dz"].append(kawalki("Tile%d" % i, "WybKafel", (X + 48, ty, 350, 66)))
        karta["dz"].append(napis("Label%d" % i, st, (X + 64, ty + 8, 310, 22), font=FR, kolor="2D4C8C", obrys=0, xal="Left"))
        bar = kawalki("Bar%d" % i, "WybPasekTor", (X + 64, ty + 35, 318, 22))
        fill = kawalki("Fill", "WybPasekFillBialy", (X + 65, ty + 36.5, 316 * 0.6, 19))
        fill["pelna"] = 316
        bar["dz"].append(fill)
        karta["dz"].append(bar)
    gui["dz"].append(karta)
    # panel ras (prawy, ukryty do wyboru rasy)
    X = 1427
    rp = obraz("RacePanel", "WybPanel", (X, Y, W, H), z=2, uiscale=True, ukryty=True, kotwica=(1, 0))
    rp["dz"].append(kawalki("Header", "WybNaglowekCzerwony", (X + 23, Y + 33, 400, 110)))
    rp["dz"].append(napis("RaceName", "DEMON", (X + 40, Y + 50, 366, 50), obrys=3.5))
    rp["dz"].append(napis("RaceSub", "RACE", (X + 40, Y + 104, 366, 26), font=FR, obrys=2.5))
    # pasek premii rasy we wnętrzu karty (Paweł 10.12: był za szeroki, wyjeżdżał za ramkę)
    rp["dz"].append(kawalki("BonusTile", "WybKafel", (X + 48, Y + 154, 350, 68)))
    rp["dz"].append(napis("BonusLabel", "RACE BONUS", (X + 66, Y + 163, 300, 18), font=FR, kolor="4F6FA8", obrys=0, xal="Left"))
    rp["dz"].append(napis("RaceTrait", "MORE HEALTH & STRENGTH", (X + 66, Y + 185, 316, 27), font=FR, kolor="1E2F5C",
                          obrys=0, xal="Left"))
    srodki = [(91, 296), (223, 296), (354, 296), (91, 433), (223, 433), (354, 433), (223, 568)]
    D = 100
    for (rid, nazwa), (cx, cy) in zip(RASY, srodki):
        b = kolko("Race" + rid, IKONY_RAS[rid], X + cx, Y + cy, D)
        b["uiscale"] = True
        if rid == "Demigod":
            b["dz"][0]["szary"] = True
            b["dz"].append(obraz("Lock", "WybKlodka", (X + cx - 19, Y + cy - 24, 38, 49)))
            prem = obraz("PremiumBadge", "WybPremium", (X + cx - 58, Y + cy + 50, 116, 41))
            prem["dz"].append(napis("Text", "PREMIUM", (X + cx - 46, Y + cy + 58, 92, 24), obrys=2))
            b["dz"].append(prem)
        else:
            b["dz"].append(napis("NameLabel", nazwa, (X + cx - 64, Y + cy + 58, 128, 24), obrys=2.5))
        rp["dz"].append(b)
    sel = obraz("SelectedRing", "WybPierscienWybrany", (X + 223 - 57, Y + 296 - 57, 114, 114), kotwica=(0.5, 0.5), z=2)
    rp["dz"].append(sel)
    gui["dz"].append(rp)
    # strzałki, kropki klas, PLAY
    for nazwa, czesc, cx in (("ArrowLeft", "WybStrzalkaL", 652), ("ArrowRight", "WybStrzalkaP", 1268)):
        gui["dz"].append(obraz(nazwa, czesc, (cx - 58, 845 - 58, 116, 116), klasa="ImageButton", kotwica=(0.5, 0.5),
                               uiscale=True, z=3))
    kr = wezel("Dots", "Frame", (913 - 16, 867, 125, 32), kotwica=(0.5, 0.5), z=3)
    for i, cx in enumerate((913, 960, 1007), 1):
        kr["dz"].append(obraz("Dot%d" % i, "WybKropka" if i == 1 else "WybKropkaPusta", (cx - 14, 869, 28, 28)))
    gui["dz"].append(kr)
    pw, ph = 440, 440 * INFO["WybPlay"]["h"] / INFO["WybPlay"]["w"]
    play = obraz("PlayButton", "WybPlay", (SW / 2 - pw / 2, 1042 - ph, pw, ph), klasa="ImageButton", kotwica=(0.5, 1),
                 uiscale=True, z=3)
    play["dz"].append(napis("Label", "PLAY", (SW / 2 - pw * 0.35, 1042 - ph + ph * 0.14, pw * 0.7, ph * 0.62), obrys=4))
    gui["dz"].append(play)
    return gui


# ------------------------------------------------------------------ ID obrazów
def asset(nazwa):
    i = MAN.get(nazwa, {}).get("roblox_image")
    return "rbxassetid://%s" % i if i else "rbxassetid://0"


# ------------------------------------------------------------------ Rojo JSON
def udim(rect, rodzic, kotwica=(0, 0)):
    x, y, w, h = rect
    px, py, pw, ph = rodzic
    return ({"UDim2": [[(x - px + kotwica[0] * w) / pw, 0], [(y - py + kotwica[1] * h) / ph, 0]]},
            {"UDim2": [[w / pw, 0], [h / ph, 0]]})


def do_json(w, rodzic=None, top=False):
    props = dict(w["p"])
    dz = []
    if w["k"] == "ScreenGui":
        props.update(Enabled=False, ResetOnSpawn=False, IgnoreGuiInset=True, ZIndexBehavior="Sibling", DisplayOrder=30)
    else:
        kot = w.get("kotwica", (0, 0))
        poz, roz = udim(w["r"], rodzic["r"], kot)
        if w.get("szew"):   # 1 px zakładki na styku kawałków (bez szczelin)
            roz["UDim2"][0][1] = 1
        props.update(Position=poz, Size=roz, BorderSizePixel=0)
        if kot != (0, 0):
            props["AnchorPoint"] = list(kot)
        if w["k"] != "CanvasGroup" or True:
            kol, przez = w.get("tlo", ("FFFFFF", 1))
            props.update(BackgroundColor3=c3(kol), BackgroundTransparency=przez)
        if w.get("z"):
            props["ZIndex"] = w["z"]
        if w.get("ukryty"):
            props["Visible"] = False
        if "img" in w:
            props.update(Image=asset(w["img"]), ScaleType="Crop" if w.get("crop") else "Stretch")
            if w.get("rect_img"):
                ox, oy, iw, ih = w["rect_img"]
                props.update(ImageRectOffset=[ox, oy], ImageRectSize=[iw, ih])
        elif w["k"] in ("ImageButton",):
            props.update(Image="", AutoButtonColor=False)
        if w["k"] == "TextLabel":
            props.update(Text=w["t"], TextScaled=True, TextColor3=c3(w["kol"]), TextXAlignment=w["xal"],
                         FontFace={"Font": {"family": w["font"], "weight": "Regular", "style": "Normal"}})
            if w["obrys"]:
                dz.append({"Name": "UIStroke", "ClassName": "UIStroke", "Properties": {
                    "Color": c3(INK), "Thickness": w["obrys"], "LineJoinMode": "Round"},
                    "Attributes": {"BaseThickness": w["obrys"]}})
        if w["k"] == "CanvasGroup":
            if w.get("kolo"):
                dz.append({"Name": "UICorner", "ClassName": "UICorner", "Properties": {"CornerRadius": {"UDim": [0.5, 0]}}})
            if w.get("obrysk"):
                dz.append({"Name": "UIStroke", "ClassName": "UIStroke", "Properties": {
                    "Color": c3(INK), "Thickness": 3, "ApplyStrokeMode": "Border"}, "Attributes": {"BaseThickness": 3}})
            if w.get("szary"):
                props["GroupColor3"] = c3("9A9AA6")
        if (top and not w.get("pelny")) or w.get("kwadrat"):
            x, y, ww, hh = w["r"]
            dz.append({"Name": "UIAspectRatioConstraint", "ClassName": "UIAspectRatioConstraint",
                       "Properties": {"AspectRatio": round(ww / hh, 4), "AspectType": "FitWithinMaxSize"}})
        if w.get("gradient"):   # ciemny pas u dołu: przezroczysty u góry, kryjący u dołu
            dz.append({"Name": "UIGradient", "ClassName": "UIGradient", "Properties": {"Rotation": 90,
                       "Transparency": {"NumberSequence": {"keypoints": [{"time": 0, "value": 1, "envelope": 0},
                                                                         {"time": 1, "value": 0, "envelope": 0}]}}}})
        if w.get("uiscale"):
            dz.append({"Name": "UIScale", "ClassName": "UIScale", "Properties": {"Scale": 1}})
    wynik = {"ClassName": w["k"], "Properties": props}
    if w["k"] != "ScreenGui":
        wynik = {"Name": w["n"], **wynik}
    atr = {}
    if "kap" in w:
        atr["KapL"], atr["KapP"] = round(w["kap"][0] / w["r"][2], 5), round(w["kap"][1] / w["r"][2], 5)
    if "pelna" in w:   # wypełnienie paska: końce jako ułamek PEŁNEJ szerokości toru (klient dzieli przez postęp)
        atr["KapL"], atr["KapP"] = round(w["kap"][0] / w["pelna"], 5), round(w["kap"][1] / w["pelna"], 5)
        atr["Pelna"] = round(w["pelna"] / rodzic["r"][2], 5)   # pełna szerokość wypełnienia jako ułamek toru
    if atr:
        wynik["Attributes"] = atr
    dz += [do_json(c, w, top=(w["k"] == "ScreenGui")) for c in w["dz"]]
    if dz:
        wynik["Children"] = dz
    return wynik


# ------------------------------------------------------------------ ekran ładowania (makieta 15)
KONCE["LadTor"] = (None, None)
KONCE["LadFill"] = (None, 0)
KONCE["LadWskazowka"] = (300, None)
TLO_LADOWANIA = "KeyArtKoty"
# 10.12 (Paweł: pasek z tipami „pogliczowany”): całość wyżej — dolna ramka paska wskazówek wychodziła poza ekran
LAD_TOR = (372, 926, 1176, 62)


def drzewo_ladowania():
    gui = wezel("LoadingScreen", "ScreenGui", (0, 0, SW, SH))
    tlo = obraz("Background", TLO_LADOWANIA, (0, 0, SW, SH), manifest=True, crop=True, z=1, pelny=True)
    # Karol 17.12 (zadanie: grafiki w niskiej rozdzielczości): Roblox zmniejsza każdy obraz do 1024 px, więc tło
    # 2752×1536 jest pocięte na 6 kafli (3×2, KeyArtKoty_K1..K6, każdy ≤1024 px). Kafle leżą na starym tle, prawie
    # przezroczyste; klient (ekran_ladowania_klient.luau) dopasowuje ramkę jak ScaleType Crop i pokazuje je, gdy
    # wszystkie się wczytają — do tego czasu widać stare tło w 1024 px.
    kafle = wezel("Kafle", "Frame", (0, 0, SW, SH), kotwica=(0.5, 0.5), z=1)
    for r in range(2):
        for c in range(3):
            kafle["dz"].append(obraz("K%d" % (r * 3 + c + 1), "%s_K%d" % (TLO_LADOWANIA, r * 3 + c + 1),
                                     (c * SW / 3, r * SH / 2, SW / 3 + 1, SH / 2 + 1), z=1,
                                     props={"ImageTransparency": 0.99}))
    tlo["dz"].append(kafle)
    gui["dz"].append(tlo)
    # logo w miejscu „GAME LOGO HERE” z makiety: CATCRAFTIA + „FORGE • UPGRADE • FIGHT” (Paweł 10.12: „tak, upload logo”)
    lw_, lh_ = 768, 768 * 317 / 1024
    gui["dz"].append(obraz("Logo", "LogoCatcraftia", (SW / 2 - lw_ / 2, 18, lw_, lh_), manifest=True, z=3,
                           kotwica=(0.5, 0)))
    gui["dz"].append(wezel("BottomShade", "Frame", (0, 860, SW, 220), tlo=("0B1030", 0.35), gradient=True, z=2,
                            pelny=True))
    x, y, w, h = LAD_TOR
    tw, th, tgap = 900, 50, 12
    # ramka paska kończy się na dolnej krawędzi paska wskazówek (wcześniej sięgała 12 px pod ekran)
    pas = wezel("ProgressBar", "Frame", (x, y - 44, w, 44 + h + tgap + th), z=3, kotwica=(0.5, 1))
    pas["dz"].append(napis("Loading", "LOADING...", (x + 10, y - 40, 260, 34), obrys=3))
    tor = kawalki("Track", "LadTor", (x, y, w, h))
    fh = h * 0.74
    fill = kawalki("Fill", "LadFill", (x + h * 0.13, y + (h - fh) / 2, (w - h * 0.26) * 0.64, fh), bez_prawego=True)
    fill["pelna"] = w - h * 0.26
    tor["dz"].append(fill)
    pas["dz"].append(tor)
    d = h * 1.32
    kx = x + h * 0.13 + (w - h * 0.26) * 0.64
    pas["dz"].append(obraz("Knob", "LadLapka", (kx - d / 2, y + h / 2 - d / 2, d, d), kotwica=(0.5, 0.5)))
    pas["dz"].append(napis("Percent", "64%", (x + w / 2 - 80, y + h * 0.18, 160, h * 0.64), obrys=3))
    tx, ty = SW / 2 - tw / 2, y + h + tgap
    tip = kawalki("TipBar", "LadWskazowka", (tx, ty, tw, th))
    # żółta etykieta w grafice: x 10–235 i y 32–160 z 1024×199 → napis TIP na jej środku (bez grotu)
    k = th / 199
    tip["dz"].append(napis("TipTag", "TIP", (tx + 14 * k, ty + 44 * k, 200 * k, 100 * k), kolor="1E2558", obrys=0))
    tip["dz"].append(napis("Tip", "Pets in your team give bonuses in every fight", (tx + 76, ty + th * 0.24, tw - 112, th * 0.52),
                           font=FR, obrys=0))
    pas["dz"].append(tip)
    gui["dz"].append(pas)
    return gui


def luau_wartosc(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(round(v, 5))
    if isinstance(v, str):
        return json.dumps(v, ensure_ascii=False)
    if isinstance(v, dict) and "UDim2" in v:
        (a, b), (c, d) = v["UDim2"]
        return "UDim2.new(%s, %s, %s, %s)" % tuple(luau_wartosc(t) for t in (a, b, c, d))
    if isinstance(v, dict) and "UDim" in v:
        return "UDim.new(%s, %s)" % tuple(luau_wartosc(t) for t in v["UDim"])
    if isinstance(v, dict) and "NumberSequence" in v:
        return "NumberSequence.new({%s})" % ", ".join("NumberSequenceKeypoint.new(%s, %s)" % (k["time"], k["value"])
                                                    for k in v["NumberSequence"]["keypoints"])
    if isinstance(v, dict) and "Font" in v:
        return "Font.new(%s)" % json.dumps(v["Font"]["family"])
    raise ValueError(v)


ENUMY = {"ScaleType": "ScaleType", "TextXAlignment": "TextXAlignment", "LineJoinMode": "LineJoinMode",
         "ApplyStrokeMode": "ApplyStrokeMode", "AspectType": "AspectType", "ZIndexBehavior": "ZIndexBehavior"}
KOLORY = {"BackgroundColor3", "TextColor3", "Color", "GroupColor3", "ImageColor3"}
WEKTORY = {"AnchorPoint", "ImageRectOffset", "ImageRectSize"}


def do_luau(j, rodzic, linie, licz=[0]):
    """Węzeł w formacie Rojo JSON -> linie Luau tworzące instancję (dla ReplicatedFirst, którego Rojo nie mapuje)."""
    licz[0] += 1
    v = "o%d" % licz[0]
    linie.append('local %s = Instance.new("%s")' % (v, j["ClassName"]))
    if "Name" in j:
        linie.append("%s.Name = %s" % (v, json.dumps(j["Name"], ensure_ascii=False)))
    for k, val in j.get("Properties", {}).items():
        if k in KOLORY:
            s = "Color3.new(%s, %s, %s)" % tuple(val)
        elif k in WEKTORY:
            s = "Vector2.new(%s, %s)" % tuple(val)
        elif k in ENUMY:
            s = "Enum.%s.%s" % (ENUMY[k], val)
        else:
            s = luau_wartosc(val)
        linie.append("%s.%s = %s" % (v, k, s))
    for k, val in j.get("Attributes", {}).items():
        linie.append('%s:SetAttribute("%s", %s)' % (v, k, luau_wartosc(val)))
    for c in j.get("Children", []):
        do_luau(c, v, linie)
    linie.append("%s.Parent = %s" % (v, rodzic))
    return v


def ladowanie():
    """tools/studio/build_loading_screen.luau = budowa GUI (z drzewa) + klient (tools/studio/ekran_ladowania_klient.luau)."""
    j = do_json(drzewo_ladowania())
    j["Properties"].update(DisplayOrder=100, Enabled=True)
    j["Name"] = "LoadingScreen"
    linie = []
    do_luau(j, "RF", linie)
    klient = (ROOT / "tools/studio/ekran_ladowania_klient.luau").read_text(encoding="utf-8")
    assert "]==]" not in klient
    wynik = "\n".join([
        "--[[",
        "\tBLOCKY & CRYCKET — ekran ładowania w stylu Candy Sky (makieta assets/makiety/candy-sky/15_ekran_ladowania.jpg,",
        "\tPaweł 10.12.2026: „założyć nowego loading screena […] z makiety”; nazwy gry jeszcze nie ma — miejsce na logo puste).",
        "\tWYGENEROWANE przez: python tools/wybor_candy_gui.py ladowanie  (GUI z drzewa w tym narzędziu, klient z",
        "\ttools/studio/ekran_ladowania_klient.luau) — nie edytuj ręcznie. Uruchom w Studio (Edit):",
        "\t\tpython tools/studio_mcp.py luau tools/studio/build_loading_screen.luau",
        "\tTworzy TYLKO ReplicatedFirst.LoadingScreen (szablon ScreenGui) i ReplicatedFirst.LoadingClient (LocalScript).",
        "\tReplicatedFirst nie jest mapowany przez Rojo. Notatka: B&C/UI/Ekran ładowania.md",
        "]]",
        'local CHS = game:GetService("ChangeHistoryService")',
        'local RF = game:GetService("ReplicatedFirst")',
        'CHS:SetWaypoint("Ekran ladowania: przed")',
        'for _, n in ipairs({ "LoadingScreen", "LoadingClient" }) do',
        "\tlocal o = RF:FindFirstChild(n)",
        "\tif o then o:Destroy() end",
        "end",
    ] + linie + [
        'local client = Instance.new("LocalScript")',
        'client.Name = "LoadingClient"',
        "client.Source = [==[\n" + klient + "]==]",
        "client.Parent = RF",
        'CHS:SetWaypoint("Ekran ladowania: po")',
        'return "OK: ReplicatedFirst.LoadingScreen + LoadingClient (Candy Sky)"',
    ]) + "\n"
    (ROOT / "tools/studio/build_loading_screen.luau").write_text(wynik, encoding="utf-8")
    print("ok: tools/studio/build_loading_screen.luau (%d linii)" % wynik.count("\n"))


def gui():
    t = drzewo()
    OUT_GUI.write_text(json.dumps(do_json(t), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    braki = sorted({n for n in INFO if not MAN.get(n, {}).get("roblox_image")})
    linie = ["-- WYGENEROWANE przez tools/wybor_candy_gui.py gui z assets/manifest.json — nie edytuj ręcznie.",
             "-- Części ekranów wyboru klasy i rasy oraz ekranu ładowania (Candy Sky, 10.12.2026).", "return {"]
    for n in sorted(INFO):
        linie.append('\t%s = "%s",' % (n, asset(n)))
    linie.append("}")
    OUT_LUAU.write_text("\n".join(linie) + "\n", encoding="utf-8")
    print("ok: %s, %s%s" % (OUT_GUI.name, OUT_LUAU.name, ("  (bez ID: %s)" % ", ".join(braki)) if braki else ""))


# ------------------------------------------------------------------ podgląd w PIL
def podglad():
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    tlo_zr = ROOT / "assets/makiety/candy-sky/19_sala_model.jpg"
    cache = {}

    def plik(n):
        if n not in cache:
            p = CZ / (n + ".png")
            if not p.exists():
                p = ROOT / MAN[n]["processed"]
            cache[n] = Image.open(p).convert("RGBA")
        return cache[n]

    def font(f, px):
        ft = ImageFont.truetype(str(FONTY / ("LuckiestGuy.ttf" if f == LG else "Fredoka.ttf")), max(6, int(px)))
        if f == FR:
            try:   # Fredoka.ttf jest zmienny — w grze FredokaOne jest gruby
                ft.set_variation_by_name("Bold")
            except Exception:
                pass
        return ft

    def rysuj(can, w, stan, maska=None):
        x, y, ww, hh = [float(v) for v in w["r"]]
        if w["k"] == "ScreenGui":
            pass
        elif w.get("ukryty") and not stan.get(w["n"]):
            return
        if w["k"] == "CanvasGroup":
            war = Image.new("RGBA", can.size, (0, 0, 0, 0))
            for c in w["dz"]:
                rysuj(war, c, stan)
            m = Image.new("L", can.size, 0)
            ImageDraw.Draw(m).ellipse((x, y, x + ww, y + hh), fill=255)
            if w.get("szary"):
                g = ImageOps.grayscale(war.convert("RGB")).convert("RGBA")
                g.putalpha(war.getchannel("A"))
                war = g
            war.putalpha(Image.fromarray(__import__("numpy").minimum(__import__("numpy").asarray(war.getchannel("A")),
                                                                    __import__("numpy").asarray(m))))
            can.alpha_composite(war)
            if w.get("obrysk"):
                ImageDraw.Draw(can).ellipse((x, y, x + ww, y + hh), outline="#" + INK, width=3)
            return
        if w["k"] == "Frame" and w.get("tlo") and w["tlo"][1] < 1 and ww >= 1:
            kol = tuple(int(w["tlo"][0][i:i + 2], 16) for i in (0, 2, 4))
            g = Image.new("RGBA", (round(ww), round(hh)), kol + (0,))
            al = g.getchannel("A")
            for yy in range(round(hh)):
                v = (1 - w["tlo"][1]) * (yy / max(1, hh - 1) if w.get("gradient") else 1)
                al.paste(round(255 * v), (0, yy, round(ww), yy + 1))
            g.putalpha(al)
            can.alpha_composite(g, (round(x), round(y)))
        if "img" in w:
            n = stan.get("img:" + w["n"], w["img"]) if w["n"] in ("L", "M", "R") else stan.get("img:" + w["n"], w["img"])
            im = plik(n)
            if w.get("rect_img"):
                ox, oy, iw, ih = w["rect_img"]
                im = im.crop((ox, oy, ox + iw, oy + ih))
            if ww >= 1 and hh >= 1:
                im = im.resize((max(1, round(ww + (1 if w.get("szew") else 0))), max(1, round(hh))), Image.LANCZOS)
                if stan.get("tint") and w.get("_tint"):
                    t = Image.new("RGBA", im.size, stan["tint"] + (255,))
                    im = Image.composite(Image.blend(im, Image.blend(im, t, 0), 0), im, im.getchannel("A"))
                can.alpha_composite(im, (round(x), round(y)))
        if w["k"] == "TextLabel":
            tekst = stan.get("t:" + w["n"], w["t"])
            px = hh
            f = font(w["font"], px)
            while f.getlength(tekst) > ww and px > 6:
                px -= 1
                f = font(w["font"], px)
            d = ImageDraw.Draw(can)
            tw = f.getlength(tekst)
            tx = x if w["xal"] == "Left" else x + (ww - tw) / 2
            kol = stan.get("k:" + w["n"], w["kol"])
            d.text((tx, y + hh / 2), tekst, font=f, anchor="lm", fill="#" + kol,
                   stroke_width=round(w["obrys"]) if w["obrys"] else 0, stroke_fill="#" + INK)
        for c in w["dz"]:
            rysuj(can, c, stan)

    def zrob(stan, wyj):
        tlo = Image.open(tlo_zr).convert("RGBA").resize((SW, SH))
        t = drzewo()
        # stan kart: kolor nagłówka, wypełnienie pasków, tytuły
        rysuj_drzewo = przygotuj(t, stan)
        rysuj(tlo, rysuj_drzewo, stan)
        tlo.convert("RGB").save(wyj, quality=90)
        print("podgląd:", wyj)

    def przygotuj(t, stan):
        import copy
        t = copy.deepcopy(t)

        def idz(w, sciezka):
            s = sciezka + "/" + w["n"]
            for c in w["dz"]:
                idz(c, s)
            if w["n"] == "Header" and stan.get(sciezka.split("/")[-1] + ".header"):
                for c in w["dz"]:
                    c["img"] = stan[sciezka.split("/")[-1] + ".header"]
            if w["n"] == "Fill":
                p = stan.get("fill", {}).get(sciezka.split("/")[-1], 0.5)
                x, y, ww, hh = w["r"]
                nw = w["pelna"] * p
                lx, px = w["kap"]
                w["r"] = (x, y, nw, hh)
                L, M = w["dz"][0], w["dz"][1]
                L["r"] = (x, y, lx, hh)
                M["r"] = (x + lx, y, nw - lx - px, hh)
                if len(w["dz"]) > 2:
                    w["dz"][2]["r"] = (x + nw - px, y, px, hh)
                kol = stan.get("barkolor")
                if kol:
                    for c in w["dz"]:
                        c["tint_rgb"] = kol
            if w["n"] == "EmblemClipInner":
                w["dz"][0]["img"] = stan.get("emblem", w["dz"][0]["img"])
            if w["n"] == "SelectedRing" and stan.get("selected"):
                cx, cy = stan["selected"]
                w["r"] = (cx - 57, cy - 57, 114, 114)
        idz(t, "")
        return t

    # barwienie białych części: mnożenie przez kolor
    stary_alpha = Image.Image.alpha_composite

    def tinted(can, w, stan):
        pass

    # prosta obsługa barwienia: podmiana plików białych na barwione w cache
    def barw(n, rgb):
        key = "%s@%s" % (n, rgb)
        if key not in cache:
            im = plik(n)
            r, g, b, a = im.split()
            r = r.point(lambda v: v * rgb[0] // 255)
            g = g.point(lambda v: v * rgb[1] // 255)
            b = b.point(lambda v: v * rgb[2] // 255)
            cache[key] = Image.merge("RGBA", (r, g, b, a))
        return key

    from PIL import Image as _I  # noqa: F401
    warrior = (78, 142, 245)
    stats_w = [25, 27, 6, 9, 9, 24]
    fill = {"Bar%d" % (i + 1): max(0.07, v / 32) for i, v in enumerate(stats_w)}
    biale = barw("WybPasekFillBialy", warrior)
    INFO[biale] = INFO["WybPasekFillBialy"]

    def podmien_fill(t):
        def idz(w):
            if w["n"] == "Fill":
                for c in w["dz"]:
                    c["img"] = biale
            for c in w["dz"]:
                idz(c)
        idz(t)
        return t

    global drzewo
    orig = drzewo

    def drzewo_b():
        return podmien_fill(orig())
    drzewo = drzewo_b
    zrob({"fill": fill, "emblem": "CsEmblemWarrior"}, CZ / "_podglad_klasa.jpg")
    zrob({"fill": fill, "emblem": "CsEmblemWarrior", "RacePanel": True, "t:Title": "CHOOSE YOUR RACE",
          "selected": (1427 + 223, 207 + 296)}, CZ / "_podglad_rasa.jpg")
    drzewo = orig
    lad = przygotuj(drzewo_ladowania(), {"fill": {"Track": 0.64}})
    can = Image.new("RGBA", (SW, SH), (0, 0, 0, 255))
    rysuj(can, lad, {})
    can.convert("RGB").save(CZ / "_podglad_ladowanie.jpg", quality=90)
    print("podgląd:", CZ / "_podglad_ladowanie.jpg")


if __name__ == "__main__":
    tryb = sys.argv[1] if len(sys.argv) > 1 else "podglad"
    {"podglad": podglad, "gui": gui, "ladowanie": ladowanie}[tryb]()
