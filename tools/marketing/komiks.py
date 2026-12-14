#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ruchoma strona komiksu (1080 × 1920) ze specyfikacji JSON — studio marketingowe B&C.

    python tools/marketing/komiks.py <strona.json> --wyjscie ujecia/ep/komiks.mp4 [--klatka 3.2 podglad.jpg]

Kadry komiksu „wbijają się” jeden po drugim na papier (skala z odbiciem, błysk, wstrząs kamery), obraz w kadrze powoli
płynie, a kamera jedzie po stronie między punktami kluczowymi. Podpisy i dymki rysuje ten skrypt (czcionka gry),
więc litery są zawsze poprawne — generator obrazu ich nie dotyka. Wynik to film bez dźwięku; dźwięk dodaje `montaz.py`.

Ścieżki względne liczą się od katalogu marketingu (jak w `montaz.py`). Współrzędne w pikselach strony 1080 × 1920.

{
  "fps": 30, "papier": "#F2E8CF",
  "strony": [
    {"od": 0.0, "do": 9.8,
     "kamera": [{"t": 0.0, "cx": 540, "cy": 400, "zoom": 1.4}, {"t": 3.0, "cx": 540, "cy": 700, "zoom": 1.2}],
     "panele": [
       {"obraz": "kadry/ep/p1.png", "wielokat": [[36,36],[1044,36],[1044,640],[36,740]], "start": 0.0,
        "dryf": [-1, 0],                       # kierunek powolnego ruchu obrazu w kadrze (x, y od -1 do 1)
        "napisy": [
          {"tekst": "HE TOOK THE KING'S CAT.", "x": 60, "y": 70, "start": 0.5, "szer": 560, "rozmiar": 54,
           "obrot": -3, "styl": "ramka" | "krzyk" | "sfx", "kolor": "#FFD23F", "koniec": 9.0}
        ]}
     ]}
  ]
}
"""
import argparse
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SZER, WYS = 1080, 1920
S = 2                                   # strona rysowana w podwójnej rozdzielczości — najazdy kamery zostają ostre
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CZCIONKA = os.path.join(REPO, "assets", "fonts", "LuckiestGuy-Regular.ttf")
CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0
CZAS_WBICIA = 0.30                      # ile trwa „wbicie” kadru
ZAPAS = 0.10                            # obraz w kadrze jest o 10% większy od kadru — tyle ma na dryf


def katalog_marketingu():
    env = os.environ.get("BC_MARKETING")
    if env:
        return env
    if os.name == "nt":
        root = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(root, "BlockyCrycket", "marketing")
    root = os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state")
    return os.path.join(root, "blocky-crycket", "marketing")


def sciezka(p):
    return p if os.path.isabs(p) else os.path.join(katalog_marketingu(), p)


def kolor(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def gladko(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def odbicie(x):
    """Wyjście z lekkim przestrzeleniem (easeOutBack)."""
    x = min(1.0, max(0.0, x))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


# --------------------------------------------------------------------------- napisy
def _zawin(tekst, czcionka, szer):
    wiersze = []
    for akapit in tekst.split("\n"):
        biezacy = ""
        for slowo in akapit.split():
            proba = (biezacy + " " + slowo).strip()
            if czcionka.getlength(proba) <= szer or not biezacy:
                biezacy = proba
            else:
                wiersze.append(biezacy)
                biezacy = slowo
        wiersze.append(biezacy)
    return wiersze


def kafel_napisu(n):
    """Gotowy obrazek RGBA napisu (ramka, dymek-krzyk albo litery efektu), już obrócony."""
    styl = n.get("styl", "ramka")
    rozmiar = int(n.get("rozmiar", 54)) * S
    czc = ImageFont.truetype(CZCIONKA, rozmiar)
    szer = int(n.get("szer", 560)) * S
    wiersze = _zawin(n["tekst"], czc, szer)
    odstep = int(rozmiar * 1.08)
    tw = int(max(czc.getlength(w) for w in wiersze))
    th = odstep * len(wiersze)
    if styl == "sfx":
        obrys = max(6, rozmiar // 9)
        pad = obrys * 2
        img = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for i, w in enumerate(wiersze):
            x = pad + (tw - czc.getlength(w)) / 2
            d.text((x + obrys * 0.7, pad + i * odstep + obrys * 0.7), w, font=czc, fill=(0, 0, 0, 255),
                   stroke_width=obrys, stroke_fill=(0, 0, 0, 255))
            d.text((x, pad + i * odstep), w, font=czc, fill=kolor(n.get("kolor", "#FF7A1A")) + (255,),
                   stroke_width=obrys, stroke_fill=(0, 0, 0, 255))
    elif styl == "krzyk":
        px, py = int(rozmiar * 1.25), int(rozmiar * 1.15)
        W, H = tw + px * 2, th + py * 2
        img = Image.new("RGBA", (W + 24 * S, H + 24 * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        cx, cy = W / 2, H / 2
        punkty, cien = [], []
        ile = 22
        for i in range(ile * 2):
            kat = math.pi * i / ile
            r = 1.0 if i % 2 == 0 else 0.76
            x, y = cx + math.cos(kat) * W / 2 * r, cy + math.sin(kat) * H / 2 * r
            punkty.append((x, y))
            cien.append((x + 8 * S, y + 8 * S))
        d.polygon(cien, fill=(0, 0, 0, 255))
        d.polygon(punkty, fill=kolor(n.get("kolor", "#FFFFFF")) + (255,))
        d.line(punkty + [punkty[0]], fill=(0, 0, 0, 255), width=5 * S, joint="curve")
        for i, w in enumerate(wiersze):
            d.text((cx - czc.getlength(w) / 2, py + i * odstep - rozmiar * 0.02), w, font=czc, fill=(10, 10, 10, 255))
    else:
        px, py = int(rozmiar * 0.42), int(rozmiar * 0.30)
        W, H = tw + px * 2, th + py * 2
        cien = 7 * S
        img = Image.new("RGBA", (W + cien, H + cien), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rectangle([cien, cien, W + cien - 1, H + cien - 1], fill=(0, 0, 0, 255))
        d.rectangle([0, 0, W - 1, H - 1], fill=kolor(n.get("kolor", "#FFD23F")) + (255,), outline=(0, 0, 0, 255), width=5 * S)
        for i, w in enumerate(wiersze):
            d.text((px, py + i * odstep + rozmiar * 0.06), w, font=czc, fill=(10, 10, 10, 255))
    obrot = float(n.get("obrot", 0))
    if obrot:
        img = img.rotate(obrot, resample=Image.BICUBIC, expand=True)
    return img


# --------------------------------------------------------------------------- panele
class Panel:
    def __init__(self, opis, koniec_strony):
        self.start = float(opis.get("start", 0))
        self.koniec = koniec_strony
        wk = [(int(x * S), int(y * S)) for x, y in opis["wielokat"]]
        xs, ys = [p[0] for p in wk], [p[1] for p in wk]
        self.x0, self.y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        self.bw, self.bh = x1 - self.x0, y1 - self.y0
        self.lokalny = [(x - self.x0, y - self.y0) for x, y in wk]
        self.ramka = int(opis.get("ramka", 7)) * S
        self.dryf = opis.get("dryf", [1, 0])
        # obraz dopasowany „na pokrycie” do kadru powiększonego o zapas na dryf
        src = Image.open(sciezka(opis["obraz"])).convert("RGB")
        cw, ch = int(self.bw * (1 + ZAPAS)), int(self.bh * (1 + ZAPAS))
        skala = max(cw / src.width, ch / src.height)
        src = src.resize((max(cw, int(src.width * skala + 0.5)), max(ch, int(src.height * skala + 0.5))), Image.LANCZOS)
        lx = (src.width - cw) // 2 + int(float(opis.get("przesun_x", 0)) * S)
        ly = (src.height - ch) // 2 + int(float(opis.get("przesun_y", 0)) * S)
        lx, ly = max(0, min(src.width - cw, lx)), max(0, min(src.height - ch, ly))
        self.obraz = src.crop((lx, ly, lx + cw, ly + ch))
        self.maska = Image.new("L", (self.bw, self.bh), 0)
        ImageDraw.Draw(self.maska).polygon(self.lokalny, fill=255)
        self.napisy = []
        for n in opis.get("napisy") or []:
            self.napisy.append((n, kafel_napisu(n)))

    def kafel(self, t):
        """Kadr w chwili t: obraz z dryfem, przycięty do wielokąta, z czarną ramką (RGBA)."""
        zycie = max(0.001, self.koniec - self.start)
        p = min(1.0, max(0.0, (t - self.start) / zycie))
        mx, my = self.obraz.width - self.bw, self.obraz.height - self.bh
        ox = int(mx * (0.5 + 0.5 * self.dryf[0] * (2 * p - 1)))
        oy = int(my * (0.5 + 0.5 * self.dryf[1] * (2 * p - 1)))
        k = self.obraz.crop((ox, oy, ox + self.bw, oy + self.bh)).convert("RGBA")
        k.putalpha(self.maska)
        if self.ramka:
            ImageDraw.Draw(k).line(self.lokalny + [self.lokalny[0]], fill=(0, 0, 0, 255), width=self.ramka, joint="curve")
        return k

    def rysuj(self, strona, t):
        if t < self.start:
            return 0.0
        k = self.kafel(t)
        wiek = t - self.start
        wstrzas = 0.0
        if wiek < CZAS_WBICIA:
            p = wiek / CZAS_WBICIA
            s = 1.32 - 0.32 * odbicie(p)
            if p < 0.45:                                   # błysk: kadr rozjaśniony na biało, szybko gaśnie
                biel = Image.new("RGBA", k.size, (255, 255, 255, 255))
                biel.putalpha(self.maska)
                k = Image.blend(k, biel, 0.85 * (1 - p / 0.45))
            nw, nh = int(self.bw * s), int(self.bh * s)
            k = k.resize((nw, nh), Image.BICUBIC)
            strona.paste(k, (self.x0 - (nw - self.bw) // 2, self.y0 - (nh - self.bh) // 2), k)
            wstrzas = (1 - p) ** 2
        else:
            # cień kadru (przesunięty czarny wielokąt) i sam kadr
            strona.paste(k, (self.x0, self.y0), k)
            if wiek < CZAS_WBICIA + 0.25:
                wstrzas = 0.35 * (1 - (wiek - CZAS_WBICIA) / 0.25)
        for n, kaf in self.napisy:
            ts = float(n.get("start", self.start + 0.4))
            tk = float(n.get("koniec", 1e9))
            if t < ts or t > tk:
                continue
            w = t - ts
            s = 0.2 + 0.8 * odbicie(w / 0.2) if w < 0.2 else 1.0
            if tk - t < 0.12:
                s *= max(0.05, (tk - t) / 0.12)
            kk = kaf if abs(s - 1) < 1e-3 else kaf.resize((max(2, int(kaf.width * s)), max(2, int(kaf.height * s))), Image.BICUBIC)
            cx, cy = int(n["x"] * S) + kaf.width // 2, int(n["y"] * S) + kaf.height // 2
            strona.paste(kk, (cx - kk.width // 2, cy - kk.height // 2), kk)
        return wstrzas


def papier(barwa):
    rng = np.random.default_rng(7)
    szum = rng.normal(0, 5.0, (WYS * S // 4, SZER * S // 4, 1))
    baza = np.array(kolor(barwa), dtype=np.float32)[None, None, :] + szum
    img = Image.fromarray(np.clip(baza, 0, 255).astype(np.uint8), "RGB").resize((SZER * S, WYS * S), Image.BICUBIC)
    return img


def kamera(klucze, t):
    if not klucze:
        return SZER / 2, WYS / 2, 1.0
    klucze = sorted(klucze, key=lambda k: k["t"])
    if t <= klucze[0]["t"]:
        k = klucze[0]
        return k["cx"], k["cy"], k["zoom"]
    for a, b in zip(klucze, klucze[1:]):
        if a["t"] <= t <= b["t"]:
            p = gladko((t - a["t"]) / max(1e-6, b["t"] - a["t"]))
            return (a["cx"] + (b["cx"] - a["cx"]) * p, a["cy"] + (b["cy"] - a["cy"]) * p,
                    a["zoom"] + (b["zoom"] - a["zoom"]) * p)
    k = klucze[-1]
    return k["cx"], k["cy"], k["zoom"]


def klatka(strona_opis, panele, tlo, t, numer):
    strona = tlo.copy()
    wstrzas = 0.0
    for p in panele:
        wstrzas = max(wstrzas, p.rysuj(strona, t))
    cx, cy, zoom = kamera(strona_opis.get("kamera"), t)
    zoom = max(1.0, zoom)
    if wstrzas > 0:
        moc = float(strona_opis.get("wstrzas", 16))
        cx += math.sin(numer * 2.4) * moc * wstrzas
        cy += math.cos(numer * 3.1) * moc * wstrzas
    w, h = SZER / zoom, WYS / zoom
    x0 = min(max(0.0, cx - w / 2), SZER - w)
    y0 = min(max(0.0, cy - h / 2), WYS - h)
    okno = strona.crop((int(x0 * S), int(y0 * S), int((x0 + w) * S), int((y0 + h) * S)))
    kadr = okno.resize((SZER, WYS), Image.LANCZOS)
    blysk = float(strona_opis.get("blysk", 0.12))           # biały błysk na wejściu strony (poza pierwszą)
    wiek = t - float(strona_opis["od"])
    if strona_opis.get("_blysk") and wiek < blysk:
        kadr = Image.blend(kadr, Image.new("RGB", kadr.size, (255, 255, 255)), 0.9 * (1 - wiek / blysk))
    return kadr


def renderuj(spec, wyjscie, podglady=()):
    fps = int(spec.get("fps", 30))
    tlo = papier(spec.get("papier", "#F2E8CF"))
    strony = sorted(spec["strony"], key=lambda s: s["od"])
    koniec = max(float(s["do"]) for s in strony)
    przygotowane = []
    for i, s in enumerate(strony):
        s["_blysk"] = i > 0
        przygotowane.append((s, [Panel(p, float(s["do"])) for p in s["panele"]]))
    for t, plik in podglady:
        for s, panele in przygotowane:
            if float(s["od"]) <= t < float(s["do"]) or (t >= koniec and s is przygotowane[-1][0]):
                klatka(s, panele, tlo, t, int(t * fps)).save(plik, quality=90)
                print("podgląd", t, plik)
                break
    if not wyjscie:
        return
    os.makedirs(os.path.dirname(os.path.abspath(wyjscie)), exist_ok=True)
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (SZER, WYS),
           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "13", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", wyjscie]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE, creationflags=CREATE_NO_WINDOW)
    n = int(round(koniec * fps))
    for i in range(n):
        t = i / fps
        s, panele = next(((s, p) for s, p in przygotowane if float(s["od"]) <= t < float(s["do"])), przygotowane[-1])
        ff.stdin.write(klatka(s, panele, tlo, t, i).tobytes())
        if i % 60 == 0:
            print("klatka %d / %d" % (i, n), flush=True)
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg zakończył się błędem")
    print("gotowe:", wyjscie, "%.2f s" % (n / fps))


def main():
    ap = argparse.ArgumentParser(description="Ruchoma strona komiksu ze specyfikacji JSON")
    ap.add_argument("spec")
    ap.add_argument("--wyjscie", help="plik MP4 (względem katalogu marketingu)")
    ap.add_argument("--klatka", nargs=2, action="append", metavar=("CZAS", "PLIK"), default=[],
                    help="zapisz pojedynczą klatkę z chwili CZAS do PLIK (można powtarzać)")
    a = ap.parse_args()
    with open(sciezka(a.spec), encoding="utf-8") as f:
        spec = json.load(f)
    renderuj(spec, sciezka(a.wyjscie) if a.wyjscie else None, [(float(t), sciezka(p)) for t, p in a.klatka])


if __name__ == "__main__":
    sys.exit(main())
