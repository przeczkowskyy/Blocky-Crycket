#!/usr/bin/env python3
"""Części okien kuźni (FORGE, makieta 21), ulepszania ocen (UPGRADE, 22), koła ocen (23, 23b) i enchantera (24, 30–35)
w stylu Candy Sky, wygenerowane w Higgsfield według makiet (metoda Pawła z 2026-12-09: makieta jako wzór, części
generowane, w grze składane z żywymi napisami). Płyta okna jest wspólna z Indexem i sklepem (CandyOkna/OknoPlyta*).

Wejście (assets/raw/, poza repozytorium):
  KuzniaKomponenty/v1_1.png     arkusz 5504 × 3072: koło ze złotą obręczą i lampkami, wskazówka, panel kolumny, biały
                                wiersz, wiersz w złotej obwódce, granatowy tor, koniczyna, gniazdo z „+”, płyta okienka,
                                sylwetka miecza, niebieski i fioletowy okrągły guzik, pusty jasny kafel, podest
  EnchanterKomponenty/v1_1.png  arkusz 5504 × 3072: scena maga (fiolet, stół, krąg run, świece), niebieska pigułka
                                nagłówka, biała karta, zielony guzik ze słońcami, rama bębna, promienie, złota moneta,
                                czerwona naklejka

Wynik: assets/processed/CandyKuznia/*.png i kuznia.json (wymiary obrazów, promienie koła w ułamkach boku).

    python tools/kuznia_enchanter_candy_czesci.py
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eq_candy_okno import skaluj, wytnij  # noqa: E402
from indeks_sklep_candy_czesci import kawalki  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/processed/CandyKuznia"
RAW = ROOT / "assets/raw"


def zapisz(im, r, nazwa, wys=None, szer=None):
    c = im.crop(r)
    if wys:
        c = skaluj(c, wys * c.width / c.height, wys)
    elif szer:
        c = skaluj(c, szer, szer * c.height / c.width)
    c.save(OUT / f"{nazwa}.png")
    return [c.width, c.height]


def kolo(im, r):
    """Koło: kwadrat 1024 px; promienie złotej obręczy, granatowego toru i białego środka mierzone wzdłuż poziomej
    średnicy (w ułamkach boku), żeby łuk szansy w grze leżał dokładnie na torze."""
    x0, y0, x1, y1 = r
    bok = max(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    c = im.crop((cx - bok // 2, cy - bok // 2, cx + bok // 2, cy + bok // 2))
    c = c.resize((1024, 1024), Image.LANCZOS)
    c.save(OUT / "KuzKolo.png")
    a = np.asarray(c).astype(np.int16)
    wiersz = a[512]
    granat = (wiersz[:, 2] > 60) & (wiersz[:, 0] < 70) & (wiersz[:, 1] < 80) & (wiersz[:, 3] > 200)
    xs = np.where(granat[:512])[0]
    tor_zew, tor_wew = (512 - xs.min()) / 1024, (512 - xs.max() - 1) / 1024
    return {"torZew": round(float(tor_zew), 4), "torWew": round(float(tor_wew), 4)}


def kuznia():
    im, maska = wytnij(Image.open(RAW / "KuzniaKomponenty/v1_1.png"))
    r = kawalki(im, maska, prog=20000)
    assert len(r) == 14, r
    dane = {"kolo": kolo(im, r[0])}
    dane["KuzWskazowka"] = zapisz(im, r[1], "KuzWskazowka", szer=256)
    dane["KuzPanel"] = zapisz(im, r[2], "KuzPanel", szer=320)
    dane["KuzWiersz"] = zapisz(im, r[3], "KuzWiersz", wys=120)
    dane["KuzWierszZloty"] = zapisz(im, r[4], "KuzWierszZloty", wys=120)
    dane["KuzTor"] = zapisz(im, r[5], "KuzTor", wys=120)
    dane["KuzKoniczyna"] = zapisz(im, r[6], "KuzKoniczyna", szer=256)
    dane["KuzGniazdo"] = zapisz(im, r[7], "KuzGniazdo", szer=256)
    dane["KuzOkienko"] = zapisz(im, r[8], "KuzOkienko", szer=512)
    dane["KuzSylwetka"] = zapisz(im, r[9], "KuzSylwetka", szer=512)
    dane["KuzGuzikNiebieski"] = zapisz(im, r[10], "KuzGuzikNiebieski", szer=256)
    dane["KuzKafel"] = zapisz(im, r[11], "KuzKafel", szer=256)
    dane["KuzGuzikFioletowy"] = zapisz(im, r[12], "KuzGuzikFioletowy", szer=256)
    dane["KuzPodest"] = zapisz(im, r[13], "KuzPodest", szer=512)
    return dane


def promienie(src):
    """Promienie: szare na białym — przezroczystość z jasności (biel znika), kolor biały, do barwienia w grze."""
    a = np.asarray(src.convert("RGB")).astype(np.float32)
    l = a.mean(axis=2)
    alfa = np.clip((250 - l) / 70, 0, 1)
    ys, xs = np.where(alfa > 0.05)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    bok = int(max(xs.max() - xs.min(), ys.max() - ys.min()) * 1.04)
    out = np.zeros((bok, bok, 4), np.uint8)
    x0, y0 = int(cx - bok / 2), int(cy - bok / 2)
    wyc = alfa[max(0, y0):y0 + bok, max(0, x0):x0 + bok]
    out[:wyc.shape[0], :wyc.shape[1], :3] = 255
    out[:wyc.shape[0], :wyc.shape[1], 3] = (wyc * 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").resize((512, 512), Image.LANCZOS).save(OUT / "EncPromienie.png")
    return [512, 512]


def enchanter():
    src = Image.open(RAW / "EnchanterKomponenty/v1_1.png")
    im, maska = wytnij(src)
    r = kawalki(im, maska, prog=20000)
    duze = [x for x in r if (x[2] - x[0]) * (x[3] - x[1]) > 150000]
    assert len(duze) == 7, duze
    scena, pigulka, karta, guzik, beben, moneta, naklejka = duze
    dane = {}
    # scena bez własnej obwódki i zaokrągleń (w grze zaokrągla ją UICorner, a pod nią fiolet przedłuża tło na
    # nazwę broni i przycisk ENCHANT); kolor dołu sceny -> kolor tego przedłużenia
    x0, y0, x1, y1 = scena
    m = int((x1 - x0) * 0.018)
    dane["EncScena"] = zapisz(im, (x0 + m, y0 + m, x1 - m, y1 - m), "EncScena", szer=1024)
    s = np.asarray(Image.open(OUT / "EncScena.png").convert("RGB")).astype(np.int16)
    dol = s[-12:-4, :40].reshape(-1, 3).mean(axis=0)
    gora = s[4:12, :40].reshape(-1, 3).mean(axis=0)
    dane["scenaKolor"] = {"dol": "%02X%02X%02X" % tuple(int(v) for v in dol), "gora": "%02X%02X%02X" % tuple(int(v) for v in gora)}
    dane["EncPigulka"] = zapisz(im, pigulka, "EncPigulka", wys=120)
    dane["EncKarta"] = zapisz(im, karta, "EncKarta", szer=512)
    dane["EncGuzik"] = zapisz(im, guzik, "EncGuzik", wys=180)
    dane["EncBeben"] = zapisz(im, beben, "EncBeben", szer=1024)
    dane["EncMoneta"] = zapisz(im, moneta, "EncMoneta", szer=256)
    dane["EncNaklejka"] = zapisz(im, naklejka, "EncNaklejka", szer=256)
    # okno bębna (granatowe wnętrze) w ułamkach ramy — tam przewija się taśma
    b = np.asarray(Image.open(OUT / "EncBeben.png")).astype(np.int16)
    gr = (b[..., 2] > 75) & (b[..., 2] - b[..., 0] > 40) & (b[..., 0] < 70) & (b[..., 3] > 200)
    gr[:, :int(gr.shape[1] * 0.04)] = False
    gr[:, int(gr.shape[1] * 0.96):] = False
    ys, xs = np.where(gr)
    h, w = gr.shape
    dane["bebenOkno"] = [round(xs.min() / w, 4), round(ys.min() / h, 4), round((xs.max() + 1) / w, 4), round((ys.max() + 1) / h, 4)]
    # promienie: lewy dolny róg arkusza (wiele drobnych kawałków po wycięciu tła — liczone z oryginału)
    dane["EncPromienie"] = promienie(src.crop((250, 1900, 1550, 3072)))
    return dane


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    dane = {**kuznia(), **enchanter()}
    (OUT / "kuznia.json").write_text(json.dumps(dane, indent=1) + "\n", encoding="utf-8")
    nazwy = sorted(p.stem for p in OUT.glob("*.png") if not p.stem.startswith("_"))
    for n in nazwy:
        subprocess.run([sys.executable, "tools/manifest.py", "upsert", n, "category=frame", "status=awaiting_approval",
                        f"processed=assets/processed/CandyKuznia/{n}.png"], cwd=ROOT, capture_output=True)
    ark = Image.new("RGBA", (2000, 1000), (120, 60, 110, 255))
    x, y, rz = 20, 20, 0
    for n in nazwy:
        z = Image.open(OUT / f"{n}.png").convert("RGBA")
        z.thumbnail((330, 200), Image.LANCZOS)
        if x + z.width > 1980:
            x, y, rz = 20, y + rz + 20, 0
        ark.alpha_composite(z, (x, y))
        x += z.width + 20
        rz = max(rz, z.height)
    ark.convert("RGB").save(OUT / "_podglad_czesci.jpg", quality=90)
    print(json.dumps({k: v for k, v in dane.items() if not isinstance(v, list)}), len(nazwy))


if __name__ == "__main__":
    main()
