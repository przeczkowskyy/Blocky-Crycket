#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Podgląd ekranu gry (interfejs) bez Studio: uruchamia prawdziwe moduły Interfejs/* na namiastce GUI (gui.luau) i rysuje je z wgranych obrazów.
LUAU=<luau.exe> PYTHONUTF8=1 python -B Crycket11/narzedzia/podglad/podglad_ekranu.py <scena.luau> <folder poza repo> [--plansza kolumny] [--tlo obraz.jpg]
Scena to kod Luau: ma `Interfejs`, `Katalog`, `Wzory`, `ekran(szer, wys, dotyk)`, `klatki(ile)` i `zdjecie("nazwa")`; przykład: ekran_scena.luau obok.
Pokazuje układ, nachodzenie i czytelność. Nie pokazuje ruchu przycisków, świata 3D ani prawdziwych czcionek zastępczych Robloxa."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
from functools import lru_cache
TU = os.path.dirname(os.path.abspath(__file__))
C11 = os.path.dirname(os.path.dirname(TU))
ZR = os.path.join(C11, "zrodla")
OBR = os.path.join(os.path.dirname(C11), "assets", "processed", "Crycket11")
S = 2  # rysowanie w podwójnej wielkości
FONTY = []
for d in (os.path.expandvars(r"%LOCALAPPDATA%\Roblox\Versions"), r"C:\Program Files (x86)\Roblox\Versions"):
    if os.path.isdir(d):
        FONTY += [os.path.join(d, v, "content", "fonts", "FredokaOne-Regular.ttf") for v in os.listdir(d)]
FONT = next(f for f in FONTY if os.path.exists(f))
ZAST = r"C:\Windows\Fonts\seguisym.ttf"


def tekst(p):
    return open(p, encoding="utf-8").read()


def sklej(scena):
    rbx = tekst(os.path.join(TU, "rbx.luau"))
    out = [rbx[:rbx.index("---------------------------------------------------------------- siatki")], tekst(os.path.join(TU, "gui.luau")),
           'local CR = Instance.new("Folder", RS) CR.Name = "Crycket" local INT = nil']
    w = os.path.join(ZR, "wspolne")
    for n in ("Katalog", "Wzory", "Liczby", "Skille", "Atlas", "Grafiki"):
        out.append('modul(CR, "%s", function(script)\n%s\nend)' % (n, tekst(os.path.join(w, n + ".luau"))))
    k = os.path.join(ZR, "klient", "Interfejs")
    out.append('INT = modul(nil, "Interfejs", function(script)\n%s\nend)' % tekst(os.path.join(k, "init.luau")))
    for f in sorted(os.listdir(k)):
        if f != "init.luau":
            out.append('modul(INT, "%s", function(script)\n%s\nend)' % (f[:-5], tekst(os.path.join(k, f))))
    out.append('''local Interfejs, Katalog, Wzory = require(INT), require(CR.Katalog), require(CR.Wzory)
local function ekran(szer, wys, dotyk, pad)
	EKRAN.w, EKRAN.h = szer, wys
	UIS.PreferredInput = if pad then "PreferredInput.Gamepad" elseif dotyk then "PreferredInput.Touch" else "PreferredInput.KeyboardAndMouse"
	kamera.ViewportSize = Vector2.new(szer, wys)
end
local function klatki(ile) for _ = 1, ile or 60 do czas(1 / 60) Interfejs.klatka(T, 1 / 60) end end
local function zdjecie(nazwa) zrzut(nazwa, { PG:FindFirstChild("Swiat"), PG:FindFirstChild("Crycket11") }) end''')
    out.append(tekst(scena))
    return "\n".join(out)


GRAF = {}
for l in tekst(os.path.join(ZR, "wspolne", "Grafiki.luau")).splitlines():
    c = l.split('"')
    if "rbxassetid" in l:
        GRAF[c[1]] = l.split("=")[0].strip()


@lru_cache(None)
def obraz(ident):
    p = os.path.join(OBR, "C11" + GRAF.get(ident, "?") + ".png")
    return Image.open(p).convert("RGBA") if os.path.exists(p) else None


@lru_cache(None)
def font(px, zast=False):
    return ImageFont.truetype(ZAST if zast else FONT, px)


@lru_cache(None)
def ma_znak(z):
    f = font(40)
    return z == " " or f.getmask(z).getbbox() is not None and bytes(f.getmask(z)) != bytes(f.getmask("\uffff"))


EM = sum(font(1000).getmetrics()) / 1000  # wielkość tekstu w Robloxie to wysokość wiersza


def szer(t, px):
    f, z = font(px), font(px, True)
    return sum((f if ma_znak(c) else z).getlength(c) for c in t) if not all(map(ma_znak, t)) else f.getlength(t)


def lam(t, px, w):
    wiersze, b = [], ""
    for s in t.split(" "):
        n = (b + " " + s) if b else s
        if b and szer(n, px) > w:
            wiersze.append(b)
            b = s
        else:
            b = n
    return wiersze + [b]


def napis(plotno, n, x, y, w, h, sk):
    t = n["t"]
    if w < 2 or h < 2:
        return
    rozm = int(min(100 * S, h)) if t["sk"] else int(t["ts"] * sk)
    while rozm > 4:
        px = max(4, round(rozm / EM))
        wi = lam(t["t"], px, w)
        if not t["sk"] or (len(wi) * rozm <= h + 0.5 and max(szer(a, px) for a in wi) <= w):
            break
        rozm -= 1
    ob = n.get("ob")
    g = round(ob["g"] * sk) if ob and not ob["ramka"] else 0
    lay = Image.new("RGBA", (int(w + 4 * g + 8), int(len(wi) * rozm + 4 * g + 8)), (0, 0, 0, 0))
    maska, mob = Image.new("L", lay.size), Image.new("L", lay.size)
    d, do = ImageDraw.Draw(maska), ImageDraw.Draw(mob)
    asc = font(px).getmetrics()[0]
    for i, a in enumerate(wi):
        dl = szer(a, px)
        xx = 2 * g + 4 + {"Left": 0, "Right": w - dl}.get(t["x"], (w - dl) / 2)
        yy = 2 * g + 4 + i * rozm
        for c in ([a] if all(map(ma_znak, a)) else a):
            f = font(px, not ma_znak(c[0]) if len(c) == 1 else False)
            pol = (xx, yy + asc)
            d.text(pol, c, font=f, fill=255, anchor="ls")
            if g:
                do.text(pol, c, font=f, fill=255, anchor="ls", stroke_width=g)
            xx += f.getlength(c)
    if g:
        lay.paste(tuple(round(q * 255) for q in ob["c"]) + (255,), (0, 0), mob.point(lambda v: round(v * (1 - ob["a"]))))
    kol = Image.new("RGBA", lay.size, tuple(round(q * 255) for q in t["c"]) + (0,))
    kol.putalpha(maska.point(lambda v: round(v * (1 - t["a"]))))
    lay.alpha_composite(kol)
    naloz(plotno, lay, x - 2 * g - 4, y + (h - len(wi) * rozm) / 2 - 2 * g - 4)


def naloz(plotno, im, x, y):
    x, y = round(x), round(y)
    a, b, c, d = max(0, x), max(0, y), min(plotno.width, x + im.width), min(plotno.height, y + im.height)
    if c > a and d > b:
        plotno.alpha_composite(im.crop((a - x, b - y, c - x, d - y)), (a, b))


def zmniejsz(im, w, h):
    w, h = max(1, round(w)), max(1, round(h))
    return im.convert("RGBa").resize((w, h), Image.LANCZOS if w < im.width else Image.BICUBIC).convert("RGBA")


@lru_cache(4000)
def grafika(o, r, typ, ss, sc, w, h, c, a):
    im = obraz(o)
    if im is None:
        im = Image.new("RGBA", (64, 64), (255, 0, 255, 255))
        r = (0, 0, 0, 0)
    if r[2] > 0:
        im = im.crop((int(r[0]), int(r[1]), int(r[0] + r[2]), int(r[1] + r[3])))
    if typ == "Slice" and sc:
        wy = Image.new("RGBA", (max(1, round(w)), max(1, round(h))))
        l, g, p, d = sc[0] * ss, sc[1] * ss, (im.width - sc[2]) * ss, (im.height - sc[3]) * ss
        f = min(1, w / max(1, l + p), h / max(1, g + d))
        l, g, p, d = l * f, g * f, p * f, d * f
        xs, ys = [0, l, wy.width - p, wy.width], [0, g, wy.height - d, wy.height]
        zx, zy = [0, sc[0], sc[2], im.width], [0, sc[1], sc[3], im.height]
        xs, ys = [round(v) for v in xs], [round(v) for v in ys]
        for i in range(3):
            for j in range(3):
                if xs[i + 1] > xs[i] and ys[j + 1] > ys[j] and zx[i + 1] > zx[i] and zy[j + 1] > zy[j]:
                    wy.paste(zmniejsz(im.crop((int(zx[i]), int(zy[j]), int(zx[i + 1]), int(zy[j + 1]))), xs[i + 1] - xs[i], ys[j + 1] - ys[j]), (xs[i], ys[j]))
        im = wy
    elif typ == "Fit":
        f = min(w / im.width, h / im.height)
        im = zmniejsz(im, im.width * f, im.height * f)
    else:
        im = zmniejsz(im, w, h)
    if c != (1, 1, 1) or a > 0:
        q = np.asarray(im).astype(np.float32) * np.array([c[0], c[1], c[2], 1 - a], np.float32)
        im = Image.fromarray(q.round().clip(0, 255).astype(np.uint8), "RGBA")
    return im


def tlo(plotno, n, x, y, w, h, sk):
    r = n.get("rog")
    pr = min(w, h) * r[0] + r[1] * sk if r else 0
    pr = min(pr, w / 2, h / 2)
    ob = n.get("ob")
    g = ob["g"] * sk if ob and (ob["ramka"] or not n["k"].startswith("Text")) else 0
    m = int(g + 2)
    W, H = int(w) + 2 * m, int(h) + 2 * m
    if W < 1 or H < 1 or W > 6000 or H > 6000:
        W, H = min(W, 6000), min(H, 6000)
    if g:
        l = Image.new("L", (W, H))
        d = ImageDraw.Draw(l)
        d.rounded_rectangle([m - g, m - g, m + w + g, m + h + g], pr + g, fill=255)
        if n["bt"] > 0:
            d.rounded_rectangle([m, m, m + w, m + h], pr, fill=0)
        k = Image.new("RGBA", (W, H), tuple(round(q * 255) for q in ob["c"]) + (0,))
        k.putalpha(l.point(lambda v: round(v * (1 - ob["a"]))))
        naloz(plotno, k, x - m, y - m)
    if n["bt"] < 1:
        l = Image.new("L", (W, H))
        ImageDraw.Draw(l).rounded_rectangle([m, m, m + w - 1, m + h - 1], pr, fill=round(255 * (1 - n["bt"])))
        if n.get("gr"):
            ts, vs = [q[0] for q in n["gr"]], [1 - q[1] for q in n["gr"]]
            pas = np.interp(np.linspace(0, 1, H), ts, vs)[:, None]
            l = Image.fromarray((np.asarray(l) * pas).astype(np.uint8), "L")
        k = Image.new("RGBA", (W, H), tuple(round(q * 255) for q in n["bc"]) + (0,))
        k.putalpha(l)
        naloz(plotno, k, x - m, y - m)


def rysuj(plotno, n, dx=0, dy=0):
    x, y, w, h = [q * S for q in n["r"]]
    x, y, sk = x - dx, y - dy, n["s"] * S
    if n["k"] != "ScreenGui" and abs(n["rot"]) > 0.05:  # obrót całego poddrzewa wokół środka
        b = int(3 * max(w, h) + 80)  # z zapasem na to, co wystaje poza rodzica
        l = Image.new("RGBA", (b, b), (0, 0, 0, 0))
        rot, n = n["rot"], dict(n, rot=0)
        cx, cy = x + w / 2, y + h / 2
        rysuj(l, n, n["r"][0] * S - (b - w) / 2, n["r"][1] * S - (b - h) / 2)
        return naloz(plotno, l.rotate(-rot, Image.BICUBIC), cx - b / 2, cy - b / 2)
    dz = sorted(n["d"], key=lambda q: q["z"])
    cel, x0, y0 = plotno, 0, 0
    if n["k"] != "ScreenGui":
        for q in dz:
            if q["z"] < 0:
                rysuj(cel, q, dx, dy)
        tlo(plotno, n, x, y, w, h, sk)
        i = n.get("i")
        if i and w >= 1 and h >= 1:
            sc = i.get("sc")
            im = grafika(i["o"], tuple(i["r"]), i["typ"], i["ss"] * sk, tuple(sc) if sc else None, round(w), round(h), tuple(i["c"]), i["a"])
            naloz(plotno, im, x + (w - im.width) / 2, y + (h - im.height) / 2)
        if n.get("t"):
            napis(plotno, n, x, y, w, h, sk)
        if n["clip"]:
            if w < 1 or h < 1:
                return
            x0, y0 = round(x), round(y)
            cel = Image.new("RGBA", (round(w), round(h)), (0, 0, 0, 0))
    for q in dz:
        if q["z"] >= 0 or n["k"] == "ScreenGui":
            rysuj(cel, q, dx + x0, dy + y0)
    if cel is not plotno:
        naloz(plotno, cel, x0, y0)
        b = n.get("bar")
        if b and b[1] * S > h + 1:
            u = h / (b[1] * S)
            g = b[2] * S * n["s"]
            ImageDraw.Draw(plotno).rounded_rectangle([x + w - g, y + b[0] * S * u, x + w, y + b[0] * S * u + h * u], g / 2, fill=(196, 140, 255, 255))


def tlo_gry(w, h, plik=None):
    if plik:
        im = Image.open(plik).convert("RGB")
        f = max(w / im.width, h / im.height)
        im = im.resize((round(im.width * f), round(im.height * f)))
        return im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h)).convert("RGBA")
    a = np.zeros((h, w, 3), np.uint8)
    g = int(h * 0.42)
    a[:g] = np.linspace([120, 196, 255], [206, 236, 255], g)[:, None]
    a[g:] = np.linspace([150, 222, 110], [96, 190, 74], h - g)[:, None]
    p = (np.arange(h - g)[:, None] // max(1, h // 14)) % 2 == 0
    a[g:] = np.where(p[..., None], a[g:] * 0.93, a[g:])
    return Image.fromarray(a).convert("RGBA")


def main():
    a = sys.argv[1:]
    op = {"--plansza": "2", "--tlo": None}
    for k in list(op):
        if k in a:
            i = a.index(k)
            op[k] = a[i + 1]
            del a[i:i + 2]
    scena, out = a[0], a[1]
    os.makedirs(out, exist_ok=True)
    kod = os.path.join(out, "ekran_kod.luau")
    open(kod, "w", encoding="utf-8").write(sklej(scena))
    r = subprocess.run([os.environ.get("LUAU") or "luau", kod], capture_output=True, text=True, encoding="utf-8", timeout=60)
    if r.stderr or r.returncode:
        print("BŁĄD:", (r.stderr or r.stdout)[-1500:])
    zdj = []
    for l in r.stdout.splitlines():
        if not l.startswith("Z|"):
            print(l)
            continue
        _, nazwa, w, h, j = l.split("|", 4)
        w, h = int(w), int(h)
        im = tlo_gry(w * S, h * S, op["--tlo"])
        for k in json.loads(j):
            rysuj(im, k)
        im = im.convert("RGB").resize((w, h), Image.LANCZOS)
        ImageDraw.Draw(im).text((w // 2 - 60, h - 12), nazwa, fill=(255, 0, 0))
        im.save(os.path.join(out, nazwa + ".png"))
        zdj.append(im)
    if zdj:
        kol = int(op["--plansza"])
        W, H = max(i.width for i in zdj), max(i.height for i in zdj)
        pl = Image.new("RGB", (kol * (W + 6), -(-len(zdj) // kol) * (H + 6)), (255, 255, 255))
        for i, im in enumerate(zdj):
            pl.paste(im, (i % kol * (W + 6), i // kol * (H + 6)))
        pl.save(os.path.join(out, "plansza.jpg"), quality=90)
        print("plansza: %d zdjęć, %s" % (len(zdj), pl.size))


if __name__ == "__main__":
    main()
