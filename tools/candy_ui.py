#!/usr/bin/env python3
"""Wspólne klocki builderów okien w stylu Candy Sky (D-249): napisy, ramki, guziki-pigułki, kafelki rzadkości,
rama okna z banerem i X oraz rysownik obrazu kontrolnego (bez Studio, z plików na dysku).

Używają tego: tools/hud_candy_build_gui.py, tools/okno_petow_candy_build_gui.py i kolejne buildery okien.
Części graficzne: tools/candy_kit.py (assets/processed/CandyKit/, wymiary w kit.json), ID z assets/manifest.json.
Wszystko w Scale; wymiary podaje się w pikselach makiety (okno 1740 × 1000 na ekranie 1920 × 1080) i przelicza na ułamki.
Kroje: Luckiest Guy w tytułach i liczbach, Fredoka w tekście (D-254).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shop_build_gui as S  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
node, ud, c3, corner = S.node, S.ud, S.c3, S.corner
LG = S.FONT
FREDOKA = {"Font": {"family": "rbxasset://fonts/families/FredokaOne.json", "weight": "Regular", "style": "Normal"}}
INK, GRANAT, CIEMNY = "100E14", "1A2C58", "1E3456"
BIALY, BRZEG, PANEL, NIEB_TXT = "FAFDFF", "84B2D6", "DEF0FC", "4E7AAC"
PODGLAD = False  # True: obrazy to znaczniki „podglad:<Nazwa>” czytane z dysku (rysownik niżej)
_KIT = ROOT / "assets/processed/CandyKit/kit.json"
KIT = json.loads(_KIT.read_text(encoding="utf-8")) if _KIT.exists() else {}
OW, OH = 1740.0, 1000.0  # okno z banerem i przyciskiem X na ekranie 1920 × 1080


def img(name):
    if PODGLAD:
        return "podglad:" + name
    i = S.MAN.get(name, {}).get("roblox_image")
    return f"rbxassetid://{i}" if i else ""


def brak_w_roblox(nazwy):
    return [n for n in nazwy if not S.MAN.get(n, {}).get("roblox_image")]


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


def tresc(nazwa, r, tekst, px, kolor=CIEMNY, wyrown="Left", z=5):
    """Zwykły tekst (Fredoka), bez obrysu."""
    return napis(nazwa, r, tekst, px, kolor, wyrown, z, FREDOKA, obrys=False)


def obraz(nazwa, r, plik, z=1, skala="Stretch", **inne):
    return node(nazwa, "ImageLabel", {**ud(*r), "BackgroundTransparency": 1, "Image": img(plik) if plik else "", "ScaleType": skala,
                                      "Active": False, "ZIndex": z, **inne})


def ramka(nazwa, r, kolor, rog, z=1, obrys=None, grubosc=3, dzieci=None, **inne):
    dz = [corner(rog)]
    if obrys:
        dz.append(node("UIStroke", "UIStroke", {"Color": c3(obrys), "Thickness": grubosc, "LineJoinMode": "Round"}))
    return node(nazwa, "Frame", {**ud(*r), "BackgroundColor3": c3(kolor), "ZIndex": z, **inne}, dz + (dzieci or []))


def znajdz(n, nazwa):
    if n.get("Name") == nazwa:
        return n
    for c in n.get("Children", []):
        w = znajdz(c, nazwa)
        if w:
            return w
    return None


def w_oknie(x, y, w, h):
    """Prostokąt w pikselach okna 1740 × 1000 -> ułamki panelu okna."""
    return (x / OW, y / OH, w / OW, h / OH)


def w_ramce(rx, ry, rw, rh):
    """Zwraca funkcję: prostokąt w pikselach okna -> ułamki rodzica leżącego w (rx, ry, rw, rh)."""
    return lambda x, y, w, h: ((x - rx) / rw, (y - ry) / rh, w / rw, h / rh)


def guzik(nazwa, r, wh, kolor, tekst, px, ikona=None, z=5):
    """Guzik-pigułka (CandyPill<Kolor>): końce bez zniekształcenia, środek rozciągnięty — trzy wycinki jednego obrazu.
    r = prostokąt w ułamkach rodzica, wh = jego rozmiar w pikselach makiety (do proporcji końcówek)."""
    w, h = wh
    sw, sh = KIT["pigulki"][kolor]
    kap_zr = round(sh * 0.62)
    kap = 0.62 * h / w
    plik = "CandyPill" + kolor
    dz = [
        node("UIScale", "UIScale", {"Scale": 1}),
        obraz("ArtM", (kap - 0.01, 0, 1 - 2 * kap + 0.02, 1), plik, z, ImageRectOffset=[kap_zr + 3, 0], ImageRectSize=[sw - 2 * kap_zr - 6, sh]),
        obraz("ArtL", (0, 0, kap, 1), plik, z + 1, ImageRectOffset=[0, 0], ImageRectSize=[kap_zr, sh]),
        obraz("ArtR", (1 - kap, 0, kap, 1), plik, z + 1, ImageRectOffset=[sw - kap_zr, 0], ImageRectSize=[kap_zr, sh]),
    ]
    if ikona:
        bok = h * 0.68
        dz.append(obraz("Icon", (0.24 - bok / w / 2, 0.47 - bok / h / 2, bok / w, bok / h), ikona, z + 2, "Fit"))
        dz.append(napis("Label", (0.32, 0.2, 0.6, 0.56), tekst, px, z=z + 2))
    else:
        dz.append(napis("Label", (18 / w, 0.2, 1 - 36 / w, 0.56), tekst, px, z=z + 2))
    return node(nazwa, "ImageButton", {"AnchorPoint": [0.5, 0.5], **ud(r[0] + r[2] / 2, r[1] + r[3] / 2, r[2], r[3]),
                                       "BackgroundTransparency": 1, "Image": "", "AutoButtonColor": False, "ZIndex": z}, dz)


# Ramka rzadkości jak w makietach (ramka9, wzorzec 68 px): obwódka ok. 5 px na ekranie 1920 bez względu na wielkość kafelka.
_RW, _RH = (KIT.get("ramki", {}).get("rare") or [182, 185])
RAMKA9 = {"SliceCenter": {"Rect": [[round(_RW * 0.34), round(_RH * 0.34)], [round(_RW * 0.66), round(_RH * 0.66)]]},
          "SliceScale": round(68 / _RW, 4)}


def kafel(nazwa, r, z=5, klasa="ImageButton", dzieci=None, **inne):
    """Kafelek: ramka rzadkości (obraz ustawia klient; domyślnie pusty slot) i ikona w środku (80 % boku)."""
    dz = [obraz("Frame", (0, 0, 1, 1), "CandySlotEmpty", z, "Slice", **RAMKA9),
          obraz("Icon", (0.1, 0.1, 0.8, 0.8), None, z + 1, "Fit")] + (dzieci or [])
    p = {**ud(*r), "BackgroundTransparency": 1, "ZIndex": z, **inne}
    if klasa == "ImageButton":
        p.update({"Image": "", "AutoButtonColor": False})
    return node(nazwa, klasa, p, dz)


def plakietka(nazwa, r, tekst, px, z=8, **inne):
    """Granatowa plakietka z napisem (licznik kopii „x2”, liczby w nagłówku)."""
    return ramka(nazwa, r, GRANAT, 0.5, z, INK, 3, [napis("Text", (0.08, 0.1, 0.84, 0.84), tekst, px, z=z + 1)], **inne)


def okno(tytul, dzieci, kolejnosc=25):
    """ScreenGui z ramą okna Candy Sky: przyciemnione tło, panel 1740 × 1000 (cztery kafle ramy), tytuł na banerze,
    przycisk X. Dzieci w ułamkach panelu (w_oknie). Nazwy stałe: Backdrop, Panel, Panel/CloseButton, Panel/Title."""
    xx, xy, xw, xh = KIT["x"]
    tx, ty = KIT["tytul"]
    # Panel ma stały rozmiar w pikselach projektu (ekran 1920 × 1080), a do ekranu zmniejsza go UIScale ustawiany przez
    # Shared.CandyOkno.dopasuj — dzięki temu obrysy, rogi i ramki 9-polowe chudną razem z oknem (D-257: cienkie ramki).
    panel = node("Panel", "Frame", {"AnchorPoint": [0.5, 0.5], "Position": {"UDim2": [[0.5, 0], [0.5, 0]]},
                                    "Size": {"UDim2": [[0, int(OW)], [0, int(OH)]]}, "BackgroundTransparency": 1}, [
        node("UIScale", "UIScale", {"Scale": 1}),
        node("InputBlocker", "TextButton", {**ud(0, 0, 1, 1), "BackgroundTransparency": 1, "Text": "", "AutoButtonColor": False}),
        node("Art", "Frame", {**ud(0, 0, 1, 1), "BackgroundTransparency": 1, "ZIndex": 1}, [
            obraz(f"Tile{n}", (cx * 0.5, cy * 0.5, 0.5, 0.5), f"CandyOkno{n}", 1)
            for n, (cx, cy) in enumerate([(0, 0), (1, 0), (0, 1), (1, 1)], 1)]),
        napis("Title", w_oknie(tx - 260, ty - 36, 520, 76), tytul, 62, z=4),
        node("CloseButton", "ImageButton", {"AnchorPoint": [0.5, 0.5], **ud(*w_oknie(xx + xw / 2, xy + xh / 2, xw, xh)),
                                            "BackgroundTransparency": 1, "Image": img("CandyX"), "ScaleType": "Fit",
                                            "AutoButtonColor": False, "ZIndex": 6}, [node("UIScale", "UIScale", {"Scale": 1})]),
        *dzieci,
    ])
    return {"ClassName": "ScreenGui",
            "Properties": {"Enabled": False, "ResetOnSpawn": False, "IgnoreGuiInset": True, "ZIndexBehavior": "Sibling",
                           "DisplayOrder": kolejnosc},
            "Children": [node("Backdrop", "TextButton", {**ud(0, 0, 1, 1), "BackgroundColor3": [0, 0, 0],
                                                         "BackgroundTransparency": 0.45, "Text": "", "AutoButtonColor": False}),
                         panel]}


CZESCI_OKNA = ["CandyOkno1", "CandyOkno2", "CandyOkno3", "CandyOkno4", "CandyX"]


# ---------------------------------------------------------------- rysownik obrazu kontrolnego (tylko Scale)
def rysuj_podglad(dzieci, wyjscie, rozmiary=((1920, 1080), (812, 375)), lokalne=None, tlo=None, kadr=None):
    """Rysuje drzewo modelu (lista węzłów najwyższego poziomu) na tle zrzutu z gry, po jednym obrazie na rozmiar ekranu,
    i skleja je w jedną planszę. Rozumie: Frame, ImageLabel/ImageButton, TextLabel/TextButton (tło), UICorner, UIStroke
    na ramkach, UIGradient (pionowy), UIAspectRatioConstraint, UIGridLayout (pionowy), ImageRect, ScaleType, ZIndex."""
    from PIL import Image, ImageDraw, ImageFont
    fonty = ROOT / "assets/makiety/candy-sky/kod/fonty"
    lokalne = lokalne or {}
    pamiec = {}

    def plik(znacznik):
        nazwa = znacznik.split(":", 1)[1]
        if nazwa not in pamiec:
            p = lokalne.get(nazwa)
            if p is None:
                kandydaci = [ROOT / f"assets/processed/CandyKit/{nazwa}.png", ROOT / f"assets/processed/CandyHud/{nazwa}.png"]
                p = next((k for k in kandydaci if k.exists()), None) or ROOT / S.MAN[nazwa]["processed"]
            pamiec[nazwa] = Image.open(p).convert("RGBA")
        return pamiec[nazwa]

    def u(p, klucz):
        v = p.get(klucz)
        return v.get("UDim2", v) if v else None

    def kolor(k, alfa=1.0):
        return tuple(round(x * 255) for x in k) + (round(255 * alfa),)

    def dziecko(n, klasa):
        return next((c for c in n.get("Children", []) if c["ClassName"] == klasa), None)

    def rog(n, w, h):
        c = dziecko(n, "UICorner")
        if not c:
            return 0
        s, o = c["Properties"]["CornerRadius"]["UDim"]
        return min(s * min(w, h) + o, min(w, h) / 2)

    def rysuj(n, ob, rodz, narzucony=None):
        p = n.get("Properties", {})
        if n["ClassName"].startswith("UI") or p.get("Visible") is False:
            return
        rx, ry, rw, rh = rodz
        if narzucony:
            x, y, w, h = narzucony
        else:
            poz, roz = u(p, "Position") or [[0, 0], [0, 0]], u(p, "Size") or [[0, 0], [0, 0]]
            sk = min(ob.width / 1920, ob.height / 1080)  # offsety = piksele projektu (UIScale panelu)
            w, h = roz[0][0] * rw + roz[0][1] * sk, roz[1][0] * rh + roz[1][1] * sk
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
            x, y = rx + poz[0][0] * rw + poz[0][1] * sk - ax * w, ry + poz[1][0] * rh + poz[1][1] * sk - ay * h
        skala = min(ob.width / 1920, ob.height / 1080)
        xi, yi, wi, hi = round(x), round(y), max(1, round(w)), max(1, round(h))
        r = rog(n, w, h)
        kl = n["ClassName"]
        if kl in ("Frame", "TextButton", "TextLabel", "ImageButton") and p.get("BackgroundTransparency", 0) < 1 and w >= 1 and h >= 1:
            war = Image.new("RGBA", (wi, hi), kolor(p.get("BackgroundColor3", [1, 1, 1]), 1 - p.get("BackgroundTransparency", 0)))
            gr = dziecko(n, "UIGradient")
            if gr:
                k0, k1 = [k["color"] for k in gr["Properties"]["Color"]["ColorSequence"]["keypoints"]]
                for j in range(hi):
                    t = j / max(1, hi - 1)
                    ImageDraw.Draw(war).line((0, j, wi, j), fill=kolor([k0[i] + (k1[i] - k0[i]) * t for i in range(3)]))
            maska = Image.new("L", (wi, hi), 0)
            ImageDraw.Draw(maska).rounded_rectangle((0, 0, wi - 1, hi - 1), radius=r, fill=255)
            war.putalpha(Image.composite(war.getchannel("A"), Image.new("L", (wi, hi), 0), maska))
            warstwa = Image.new("RGBA", ob.size, (0, 0, 0, 0))
            warstwa.paste(war, (xi, yi))
            ob.alpha_composite(warstwa)
        if kl in ("Frame", "ImageButton"):
            st = dziecko(n, "UIStroke")
            if st and w >= 1:
                g = max(1, round(st["Properties"]["Thickness"] * skala))
                war = Image.new("RGBA", ob.size, (0, 0, 0, 0))
                ImageDraw.Draw(war).rounded_rectangle((xi - g, yi - g, xi + wi - 1 + g, yi + hi - 1 + g), radius=r + g, width=g,
                                                      outline=kolor(st["Properties"]["Color"], 1 - st["Properties"].get("Transparency", 0)))
                ob.alpha_composite(war)
        if kl in ("ImageLabel", "ImageButton") and str(p.get("Image", "")).startswith("podglad:") and w >= 1 and h >= 1:
            im = plik(p["Image"])
            if "ImageRectSize" in p:
                ox, oy = p.get("ImageRectOffset", [0, 0])
                im = im.crop((ox, oy, ox + p["ImageRectSize"][0], oy + p["ImageRectSize"][1]))
            tryb = p.get("ScaleType", "Stretch")
            if tryb == "Slice":
                (sx0, sy0), (sx1, sy1) = p["SliceCenter"]["Rect"]
                k = p.get("SliceScale", 1) * skala
                zr_x, zr_y = [0, sx0, sx1, im.width], [0, sy0, sy1, im.height]
                lw, pw = min(round(sx0 * k), wi // 2), min(round((im.width - sx1) * k), wi // 2)
                gh, dh = min(round(sy0 * k), hi // 2), min(round((im.height - sy1) * k), hi // 2)
                do_x, do_y = [0, lw, wi - pw, wi], [0, gh, hi - dh, hi]
                zl = Image.new("RGBA", (wi, hi), (0, 0, 0, 0))
                for j in range(3):
                    for i in range(3):
                        dw, dh_ = do_x[i + 1] - do_x[i], do_y[j + 1] - do_y[j]
                        if dw > 0 and dh_ > 0:
                            zl.paste(im.crop((zr_x[i], zr_y[j], zr_x[i + 1], zr_y[j + 1])).resize((dw, dh_), Image.LANCZOS),
                                     (do_x[i], do_y[j]))
                im, px_, py_ = zl, xi, yi
            elif tryb == "Stretch":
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
            if p.get("ImageColor3"):
                kr, kg, kb = p["ImageColor3"]
                pasma = im.split()
                im = Image.merge("RGBA", (pasma[0].point(lambda v: round(v * kr)), pasma[1].point(lambda v: round(v * kg)),
                                          pasma[2].point(lambda v: round(v * kb)), pasma[3]))
            if p.get("ImageTransparency"):
                im.putalpha(im.getchannel("A").point(lambda v: round(v * (1 - p["ImageTransparency"]))))
            warstwa = Image.new("RGBA", ob.size, (0, 0, 0, 0))
            warstwa.paste(im, (px_, py_))
            ob.alpha_composite(warstwa)
        if kl == "TextLabel" and p.get("Text"):
            ogr, st = dziecko(n, "UITextSizeConstraint"), dziecko(n, "UIStroke")
            fredoka = "Fredoka" in p["FontFace"]["Font"]["family"]
            px = min((ogr["Properties"]["MaxTextSize"] if ogr else 100) * skala, h * 0.92)  # piksele projektu × skala okna
            d = ImageDraw.Draw(ob)
            tekst = p["Text"].replace("✓", "v")

            def kroj(rozmiar):
                f = ImageFont.truetype(str(fonty / ("Fredoka.ttf" if fredoka else "LuckiestGuy.ttf")), max(6, round(rozmiar)))
                if fredoka:
                    f.set_variation_by_name("SemiBold")
                return f

            f = kroj(px)
            while d.textlength(tekst, font=f) > w and px > 6:
                px -= 1
                f = kroj(px)
            g = max(1, round(st["Properties"]["Thickness"] * skala)) if st else 0
            wyr = p.get("TextXAlignment", "Center")
            tx = {"Left": x, "Center": x + w / 2, "Right": x + w}[wyr]
            d.text((tx, y + h / 2 + (px * 0.06 if not fredoka else 0)), tekst, font=f, fill=kolor(p["TextColor3"]),
                   anchor={"Left": "lm", "Center": "mm", "Right": "rm"}[wyr], stroke_width=g, stroke_fill=kolor(c3(INK)))
        siatka = dziecko(n, "UIGridLayout")
        potomne = [c for c in n.get("Children", []) if not c["ClassName"].startswith("UI")]
        if siatka:
            cs, cp = u(siatka["Properties"], "CellSize"), u(siatka["Properties"], "CellPadding")
            widoczne = sorted((c for c in potomne if c.get("Properties", {}).get("Visible") is not False),
                              key=lambda c: c["Properties"].get("LayoutOrder", 0))
            for i, c in enumerate(widoczne):
                ch = cs[1][0] * h
                rysuj(c, ob, (x, y, w, h), (x, y + i * (ch + cp[1][0] * h), cs[0][0] * w, ch))
        else:
            for c in sorted(potomne, key=lambda c: c.get("Properties", {}).get("ZIndex", 1)):
                rysuj(c, ob, (x, y, w, h))

    tlo_im = Image.open(tlo or ROOT / "assets/makiety/candy-sky/kod/wejscie/tlo_miasteczko.jpg").convert("RGBA")
    if kadr:
        tlo_im = tlo_im.crop(tuple(round(v * (tlo_im.width if i % 2 == 0 else tlo_im.height)) for i, v in enumerate(kadr)))
    obrazy = []
    for szer, wys in rozmiary:
        ob = tlo_im.resize((szer, wys), Image.LANCZOS)
        for c in dzieci:
            rysuj(c, ob, (0, 0, szer, wys))
        obrazy.append(ob.convert("RGB"))
    plansza = Image.new("RGB", (max(o.width for o in obrazy), sum(o.height for o in obrazy) + 20 * (len(obrazy) - 1)), (24, 30, 52))
    y = 0
    for o in obrazy:
        plansza.paste(o, (0, y))
        y += o.height + 20
    plansza.save(wyjscie, quality=90)
    print("ok", wyjscie)
