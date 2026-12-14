"""Miniatura strony gry (16:9, 1920 x 1080) z PRAWDZIWEGO zrzutu ze Studio + elementy UI gry + napis czcionką gry.

Zasada (D-273, [[Algorytm Roblox 2026 — nowe zasady]]): kafelek gry pokazuje to, co gracz naprawdę zobaczy — tło to
zrzut sceny z modeli gry (Studio, kontener MiniaturaZrzut), a ozdoby to grafiki UI, które są w grze (ocena SSS,
rozbłysk i iskry kuźni, ikony przedmiotów, rybki). Bez generowanych ilustracji.

Użycie:
    python -B tools/marketing/miniatura.py <uklad.json> --wyjscie <plik.jpg>

Układ JSON (współrzędne w pikselach WYNIKU 1920 x 1080):
{
  "tlo": "ścieżka zrzutu", "kadr": [x0, y0, x1, y1] (w pikselach zrzutu; domyślnie środek 16:9),
  "kolor": {"nasycenie": 1.15, "kontrast": 1.06, "jasnosc": 1.02, "winieta": 0.35},
  "warstwy": [
    {"typ": "obraz", "plik": "...", "x": 960, "y": 540, "szer": 300, "obrot": 0, "krycie": 1.0,
     "barwa": "#RRGGBB" (opcjonalnie: przebarwienie), "tryb": "normalny" | "dodaj", "cien": true},
    {"typ": "kafel", "ikona": "...", "rzadkosc": "unique" | "legendary" | "epic" | "rare" | "common",
     "x": .., "y": .., "szer": 190, "obrot": -8},
    {"typ": "napis", "tekst": "FORGE", "x": 960, "y": 120, "rozmiar": 190, "obrot": -3,
     "gora": "#FFF27A", "dol": "#FFB020", "obrys": "#2A1440", "grubosc": 14, "cien": 10}
  ]
}
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
CZCIONKA = os.path.join(REPO, "assets", "fonts", "LuckiestGuy-Regular.ttf")
W, H = 1920, 1080

KOLORY_RZADKOSCI = {  # obwódki kafli jak w UI gry (D-195)
    "common": ("#B9C2CC", "#7D8794"),
    "rare": ("#5FB6FF", "#2F6FD0"),
    "epic": ("#C47BFF", "#7A3BD6"),
    "legendary": ("#FFD24A", "#F08A00"),
    "unique": None,  # tęcza
}


def sciezka(p: str) -> str:
    return p if os.path.isabs(p) else os.path.join(REPO, p)


def hex_rgb(h: str) -> tuple:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def tlo(u: dict) -> Image.Image:
    im = Image.open(sciezka(u["tlo"])).convert("RGB")
    if u.get("kadr"):
        im = im.crop(tuple(u["kadr"]))
    else:
        w, h = im.size
        cw = min(w, round(h * 16 / 9))
        ch = round(cw * 9 / 16)
        x0, y0 = (w - cw) // 2, (h - ch) // 2
        im = im.crop((x0, y0, x0 + cw, y0 + ch))
    im = im.resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    k = u.get("kolor", {})
    im = ImageEnhance.Color(im).enhance(k.get("nasycenie", 1.15))
    im = ImageEnhance.Contrast(im).enhance(k.get("kontrast", 1.06))
    im = ImageEnhance.Brightness(im).enhance(k.get("jasnosc", 1.02))
    win = k.get("winieta", 0.35)
    if win > 0:
        maska = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(maska)
        for i in range(60):
            t = i / 59
            a = int(255 * win * (1 - t) ** 2)
            d.rectangle((int(t * W * 0.22), int(t * H * 0.22), W - int(t * W * 0.22), H - int(t * H * 0.22)), outline=a,
                        width=int(W * 0.22 / 60) + 2)
        maska = maska.filter(ImageFilter.GaussianBlur(60))
        ciemne = Image.new("RGB", (W, H), (20, 12, 40))
        im = Image.composite(ciemne, im, maska)
    return im.convert("RGBA")


def przebarw(im: Image.Image, kolor: str) -> Image.Image:
    r, g, b = hex_rgb(kolor)
    a = im.getchannel("A")
    jas = im.convert("L")
    out = Image.merge("RGB", [jas.point(lambda v, c=c: int(v * c / 255)) for c in (r, g, b)])
    out.putalpha(a)
    return out


def wklej(baza: Image.Image, warstwa: Image.Image, x: float, y: float, tryb: str = "normalny", krycie: float = 1.0,
          cien: bool = False) -> None:
    if krycie < 1.0:
        a = warstwa.getchannel("A").point(lambda v: int(v * krycie))
        warstwa = warstwa.copy()
        warstwa.putalpha(a)
    px, py = int(x - warstwa.width / 2), int(y - warstwa.height / 2)
    if cien:
        s = Image.new("RGBA", warstwa.size, (25, 10, 45, 0))
        s.putalpha(warstwa.getchannel("A").point(lambda v: int(v * 0.55)))
        s = s.filter(ImageFilter.GaussianBlur(10))
        _wklej_poza(baza, s, px + 8, py + 12)
    if tryb == "dodaj":
        warstwa_rgb = Image.new("RGB", baza.size, (0, 0, 0))
        tmp = Image.new("RGBA", baza.size, (0, 0, 0, 0))
        _wklej_poza(tmp, warstwa, px, py)
        a = tmp.getchannel("A")
        warstwa_rgb.paste(tmp.convert("RGB"), (0, 0), a)
        rgb = baza.convert("RGB")
        from PIL import ImageChops
        dod = ImageChops.add(rgb, ImageChops.multiply(warstwa_rgb, Image.merge("RGB", [a, a, a])))
        baza.paste(dod.convert("RGBA"), (0, 0))
        return
    _wklej_poza(baza, warstwa, px, py)


def _wklej_poza(baza: Image.Image, warstwa: Image.Image, px: int, py: int) -> None:
    """alpha_composite, które znosi wyjście warstwy poza kadr."""
    x0, y0 = max(0, -px), max(0, -py)
    x1, y1 = min(warstwa.width, baza.width - px), min(warstwa.height, baza.height - py)
    if x1 <= x0 or y1 <= y0:
        return
    baza.alpha_composite(warstwa.crop((x0, y0, x1, y1)), (px + x0, py + y0))


def obraz(w: dict) -> Image.Image:
    im = Image.open(sciezka(w["plik"])).convert("RGBA")
    szer = w.get("szer", im.width)
    im = im.resize((int(szer), int(im.height * szer / im.width)), Image.LANCZOS)
    if w.get("barwa"):
        im = przebarw(im, w["barwa"])
    if w.get("obrot"):
        im = im.rotate(w["obrot"], resample=Image.BICUBIC, expand=True)
    return im


def teczowy_gradient(size: tuple) -> Image.Image:
    w, h = size
    kol = [(255, 90, 120), (255, 170, 60), (255, 235, 80), (110, 230, 120), (80, 190, 255), (170, 110, 255)]
    g = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(g)
    for x in range(-h, w):
        t = ((x + h) / (w + h)) * (len(kol) - 1)
        i = min(int(t), len(kol) - 2)
        f = t - i
        c = tuple(int(kol[i][k] * (1 - f) + kol[i + 1][k] * f) for k in range(3))
        d.line([(x, h), (x + h, 0)], fill=c, width=2)
    return g


def kafel(w: dict) -> Image.Image:
    """Kafel przedmiotu jak w oknach gry: zaokrąglony kwadrat w kolorze rzadkości, jasne wnętrze, ikona."""
    s = int(w.get("szer", 190))
    sc = 4
    S = s * sc
    r = int(S * 0.2)
    ob = int(S * 0.075)
    pelny = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    maska = Image.new("L", (S, S), 0)
    ImageDraw.Draw(maska).rounded_rectangle((0, 0, S - 1, S - 1), r, fill=255)
    rz = w.get("rzadkosc", "common")
    if KOLORY_RZADKOSCI.get(rz) is None:
        ramka = teczowy_gradient((S, S)).convert("RGBA")
    else:
        g1, g2 = (hex_rgb(c) for c in KOLORY_RZADKOSCI[rz])
        ramka = Image.new("RGBA", (S, S))
        d = ImageDraw.Draw(ramka)
        for y in range(S):
            t = y / (S - 1)
            d.line([(0, y), (S, y)], fill=tuple(int(g1[k] * (1 - t) + g2[k] * t) for k in range(3)) + (255,))
    pelny.paste(ramka, (0, 0), maska)
    wn = Image.new("L", (S, S), 0)
    ImageDraw.Draw(wn).rounded_rectangle((ob, ob, S - 1 - ob, S - 1 - ob), int(r * 0.75), fill=255)
    srodek = Image.new("RGBA", (S, S))
    d = ImageDraw.Draw(srodek)
    for y in range(S):
        t = y / (S - 1)
        d.line([(0, y), (S, y)], fill=(int(250 - 30 * t), int(248 - 25 * t), int(255 - 10 * t), 255))
    pelny.paste(srodek, (0, 0), wn)
    # połysk
    pol = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(pol).rounded_rectangle((ob * 2, ob * 1.6, S - ob * 2, S * 0.34), int(r * 0.5), fill=(255, 255, 255, 70))
    pelny.alpha_composite(pol)
    # gruby ciemny obrys całości
    obrys = Image.new("RGBA", (S + 2 * ob, S + 2 * ob), (0, 0, 0, 0))
    ImageDraw.Draw(obrys).rounded_rectangle((0, 0, S + 2 * ob - 1, S + 2 * ob - 1), r + ob, fill=(30, 20, 50, 255))
    obrys.alpha_composite(pelny, (ob, ob))
    ik = Image.open(sciezka(w["ikona"])).convert("RGBA")
    ik.thumbnail((int(S * 0.86), int(S * 0.86)), Image.LANCZOS)
    obrys.alpha_composite(ik, ((obrys.width - ik.width) // 2, (obrys.height - ik.height) // 2))
    out = obrys.resize((obrys.width // sc, obrys.height // sc), Image.LANCZOS)
    if w.get("obrot"):
        out = out.rotate(w["obrot"], resample=Image.BICUBIC, expand=True)
    return out


def napis(w: dict) -> Image.Image:
    font = ImageFont.truetype(CZCIONKA, int(w.get("rozmiar", 160)))
    tekst = w["tekst"]
    gr = int(w.get("grubosc", 14))
    l, t, r, b = font.getbbox(tekst)
    pw, ph = r - l + 4 * gr + 40, b - t + 4 * gr + 40
    ox, oy = -l + 2 * gr + 20, -t + 2 * gr + 20
    maska = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(maska).text((ox, oy), tekst, font=font, fill=255)
    obr = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(obr).text((ox, oy), tekst, font=font, fill=255, stroke_width=gr, stroke_fill=255)
    warstwa = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    # cień
    cien = int(w.get("cien", 10))
    if cien:
        sh = Image.new("RGBA", (pw, ph), hex_rgb(w.get("obrys", "#2A1440")) + (0,))
        sh.putalpha(obr.point(lambda v: int(v * 0.85)))
        warstwa.alpha_composite(sh, (0, cien))
    ob = Image.new("RGBA", (pw, ph), hex_rgb(w.get("obrys", "#2A1440")) + (255,))
    ob.putalpha(obr)
    warstwa.alpha_composite(ob)
    # wypełnienie: gradient góra -> dół
    g1, g2 = hex_rgb(w.get("gora", "#FFF27A")), hex_rgb(w.get("dol", "#FFB020"))
    grad = Image.new("RGBA", (pw, ph))
    d = ImageDraw.Draw(grad)
    y0, y1 = oy + t, oy + b
    for y in range(ph):
        f = min(1.0, max(0.0, (y - y0) / max(1, y1 - y0)))
        d.line([(0, y), (pw, y)], fill=tuple(int(g1[k] * (1 - f) + g2[k] * f) for k in range(3)) + (255,))
    grad.putalpha(maska)
    warstwa.alpha_composite(grad)
    # połysk w górnej części liter
    pol = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(pol).rectangle((0, 0, pw, y0 + (y1 - y0) * 0.42), fill=70)
    from PIL import ImageChops
    pol = ImageChops.multiply(pol, maska)
    bl = Image.new("RGBA", (pw, ph), (255, 255, 255, 0))
    bl.putalpha(pol)
    warstwa.alpha_composite(bl)
    if w.get("obrot"):
        warstwa = warstwa.rotate(w["obrot"], resample=Image.BICUBIC, expand=True)
    return warstwa


def zloz(u: dict) -> Image.Image:
    baza = tlo(u)
    for w in u.get("warstwy", []):
        typ = w.get("typ", "obraz")
        if typ == "obraz":
            im = obraz(w)
        elif typ == "kafel":
            im = kafel(w)
        elif typ == "napis":
            im = napis(w)
        else:
            raise SystemExit("nieznany typ warstwy: %s" % typ)
        wklej(baza, im, w["x"], w["y"], w.get("tryb", "normalny"), w.get("krycie", 1.0), w.get("cien", False) is True)
    return baza.convert("RGB")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("uklad")
    ap.add_argument("--wyjscie", required=True)
    ap.add_argument("--maly", action="store_true", help="dodatkowo podgląd 480 x 270 (tak widać kafel w wyszukiwarce)")
    a = ap.parse_args()
    with open(a.uklad, encoding="utf-8") as f:
        u = json.load(f)
    im = zloz(u)
    os.makedirs(os.path.dirname(os.path.abspath(a.wyjscie)) or ".", exist_ok=True)
    im.save(a.wyjscie, quality=92)
    print("zapisano", a.wyjscie, im.size)
    if a.maly:
        p = os.path.splitext(a.wyjscie)[0] + "_maly.jpg"
        im.resize((480, 270), Image.LANCZOS).save(p, quality=90)
        print("zapisano", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
