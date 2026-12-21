#!/usr/bin/env python3
"""Arkusze ikon -> pojedyncze ikony na przezroczystym tle (kontur Glossy Ink, białe tło).

Użycie: python -B tools/arkusze_wytnij.py <komplet.json> [--tylko set1,set2] [--bok 512] [--wyjscie folder]
komplet.json: {"wyjscie": folder, "arkusze": {id: {"plik", "rzedy": [liczba sztuk w rzędzie, ...]}},
  "margines": 0.06 (część boku; sylwetka w grze zajmuje 88%), "sety": {id: {..., "czesci": {slot: [arkusz, rząd, kolumna] albo [arkusz, [x0, y0, x1, y1]]}}}}
W secie "na_wylot": [sloty] = duże białe pole w środku zawsze jest prześwitem (łuk z cienką albo świecącą cięciwą).
Klata nigdy nie ma prześwitów (białe łatki i śnieg to nie dziury).
Pole [x0..y1] liczy się w skali arkusza o szerokości 1500 px. Kolumny i rzędy od 0.

Wycinanie: tło zalewa się od brzegu aż do czarnego konturu (razem z poświatą poza konturem),
prześwity w środku (otwór pasa, dół hełmu, środek łuku) to czysto białe pola otoczone konturem.
Zapisuje <wyjscie>/<set>/<slot>.png i kontrolę.json (udział prześwitów, ostrzeżenie o przecieku zalewania).
"""
import argparse, json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
from PIL import Image
from scipy import ndimage as nd

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S8 = np.ones((3, 3), bool)


def elementy(im):
    """Plamy arkusza w skali 1500 px: mapa numerów i lista (numer, pudełko)."""
    s = 1500 / im.width
    m = np.asarray(im.resize((1500, round(im.height * s)), Image.LANCZOS)).min(axis=2) < 235
    L, _ = nd.label(nd.binary_dilation(m, iterations=4), S8)
    out = []
    for i, sl in enumerate(nd.find_objects(L), 1):
        x0, y0, x1, y1 = sl[1].start, sl[0].start, sl[1].stop, sl[0].stop
        if (x1 - x0) * (y1 - y0) >= 400:
            out.append((i, (x0, y0, x1, y1)))
    return L, out


def siatka(plamy, rzedy, wys):
    """Dzieli plamy na rzędy (równe pasy) i skleja w rzędzie najbliższe, aż zostanie tyle grup, ile sztuk."""
    wynik = []
    for r, ile in enumerate(rzedy):
        y0, y1 = wys * r / len(rzedy), wys * (r + 1) / len(rzedy)
        g = [([i], list(b)) for i, b in sorted(plamy, key=lambda p: p[1][0]) if y0 <= (b[1] + b[3]) / 2 < y1]
        while len(g) > ile:
            k = min(range(len(g) - 1), key=lambda n: g[n + 1][1][0] - g[n][1][2])
            a, b = g[k], g.pop(k + 1)
            g[k] = (a[0] + b[0], [min(a[1][0], b[1][0]), min(a[1][1], b[1][1]), max(a[1][2], b[1][2]), max(a[1][3], b[1][3])])
        wynik.append(g)
    return wynik


def wytnij(im, L, numery, bok, na_wylot=False, pelne=False, margines=0.04):
    s = im.width / 1500
    m = np.isin(L, numery)
    ys, xs = np.where(m)
    x0, x1, y0, y1 = xs.min() - 6, xs.max() + 7, ys.min() - 6, ys.max() + 7
    pole = im.crop((round(x0 * s), round(y0 * s), round(x1 * s), round(y1 * s)))
    if min(x0, y0) < 0 or x1 > L.shape[1] or y1 > L.shape[0]:  # przy brzegu arkusza crop dopełnia czernią
        bialy = Image.new("RGB", pole.size, "white")
        ox, oy = max(0, round(-x0 * s)), max(0, round(-y0 * s))
        cx, cy = min(pole.width, im.width - round(x0 * s)), min(pole.height, im.height - round(y0 * s))
        bialy.paste(pole.crop((ox, oy, cx, cy)), (ox, oy)); pole = bialy
    mm = np.pad(m, 8)[y0 + 8:y1 + 8, x0 + 8:x1 + 8]
    k = 2 * bok / max(pole.size)
    rozm = (max(1, round(pole.width * k)), max(1, round(pole.height * k)))
    a = np.asarray(pole.resize(rozm, Image.LANCZOS)).astype(np.int16).copy()
    obcy = ~np.asarray(Image.fromarray((mm * 255).astype("uint8")).resize(rozm, Image.BILINEAR)).astype(bool)
    a[obcy] = 255
    mn, mx = a.min(axis=2), a.max(axis=2)

    def od_brzegu(jasne):
        j = np.pad(jasne, 1, constant_values=True)
        l, _ = nd.label(j)
        return (l == l[0, 0])[1:-1, 1:-1]

    scisle, luzne = od_brzegu(mn >= 240), od_brzegu((mn >= 135) & (mx >= 215))
    ksztalt = (~scisle).sum()
    przeciek = (luzne & ~scisle).sum() / max(1, ksztalt)
    # prześwity: czysta biel zamknięta konturem
    l, n = nd.label((mn >= 250) & ~luzne)
    dziury = np.zeros_like(luzne)
    udzial = 0.0
    if n and not pelne:
        pola = nd.sum(np.ones_like(l), l, range(1, n + 1))
        for i in range(1, n + 1):
            if pola[i - 1] < (0.05 if na_wylot else 0.0008) * ksztalt:
                continue
            p = l == i
            r = nd.binary_dilation(p, iterations=8) & ~nd.binary_dilation(p, iterations=4)
            # mx, nie mn: czerwień ma ciemne minimum, a kontur tuszem jest ciemny we wszystkich kanałach
            if na_wylot or ((mx[r] < 120).mean() > 0.70 and a[p].mean() >= 252.5):
                jasne = nd.binary_dilation(p, iterations=40 if na_wylot else 6, mask=(mn >= 135))
                dziury |= jasne; udzial += pola[i - 1] / ksztalt
    tlo = luzne | dziury
    # brzeg: czarny kontur wygładzony z bielą -> przezroczystość zamiast jasnej obwódki
    alfa = np.where(tlo, 0.0, 1.0)
    blisko = nd.binary_dilation(tlo, iterations=3) & nd.binary_dilation(~tlo, iterations=1)
    brzeg = blisko & (mn > 40)
    alfa = np.where(brzeg, np.clip((250 - mn) / 210.0, 0, 1), alfa)
    ciemny = np.stack([nd.minimum_filter(a[..., c], 7) for c in range(3)], axis=2)
    kol = np.where(brzeg[..., None], ciemny, a)
    kol = np.where(tlo[..., None], ciemny, kol)
    rgba = np.dstack([np.clip(kol, 0, 255), alfa * 255]).astype("uint8")
    w = Image.fromarray(rgba, "RGBA")
    w = w.crop(w.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
    # zmniejszanie na kolorach przemnożonych przez alfę, żeby brzeg nie zszarzał
    q = (bok - 2 * round(bok * margines)) / max(w.size)
    w = w.convert("RGBa").resize((max(1, round(w.width * q)), max(1, round(w.height * q))), Image.LANCZOS).convert("RGBA")
    c = Image.new("RGBA", (bok, bok), (0, 0, 0, 0))
    c.paste(w, ((bok - w.width) // 2, (bok - w.height) // 2))
    return c, round(float(przeciek), 3), round(float(udzial), 3)


def main():
    p = argparse.ArgumentParser(); p.add_argument("komplet"); p.add_argument("--tylko"); p.add_argument("--bok", type=int, default=512); p.add_argument("--wyjscie")
    o = p.parse_args()
    d = json.load(open(o.komplet, encoding="utf-8")); wyj = os.path.join(REPO, o.wyjscie or d["wyjscie"]); os.makedirs(wyj, exist_ok=True)
    pamiec, kontrola, bledy = {}, {}, 0
    for sid, zestaw in d["sety"].items():
        if o.tylko and sid not in o.tylko.split(","):
            continue
        os.makedirs(os.path.join(wyj, sid), exist_ok=True)
        for slot, skad in zestaw["czesci"].items():
            ark = d["arkusze"][skad[0]]
            if skad[0] not in pamiec:
                im = Image.open(os.path.join(REPO, ark["plik"])).convert("RGB"); L, e = elementy(im)
                pamiec[skad[0]] = (im, L, e, siatka(e, ark["rzedy"], L.shape[0]))
            im, L, e, sia = pamiec[skad[0]]
            if len(skad) == 2:
                b = skad[1]; nr = [i for i, q in e if b[0] <= (q[0] + q[2]) / 2 <= b[2] and b[1] <= (q[1] + q[3]) / 2 <= b[3]]
            else:
                nr = sia[skad[1]][skad[2]][0] if skad[2] < len(sia[skad[1]]) else []
            if not nr:
                print(f"BRAK: {sid}/{slot} {skad}"); bledy += 1; continue
            ik, prz, dz = wytnij(im, L, nr, o.bok, slot in zestaw.get("na_wylot", []), slot == "klata", d.get("margines", 0.04))
            ik.save(os.path.join(wyj, sid, slot + ".png"))
            kontrola[f"{sid}/{slot}"] = {"przeciek": prz, "przeswity": dz}
            if prz > 0.04:
                print(f"SPRAWDŹ {sid}/{slot}: zalewanie zjadło {prz:.0%} jasnych pól przy brzegu")
    json.dump(kontrola, open(os.path.join(wyj, "kontrola.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"ikon: {len(kontrola)}, braków: {bledy}")
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
