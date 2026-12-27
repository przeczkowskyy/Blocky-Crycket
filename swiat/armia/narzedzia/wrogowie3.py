# -*- coding: utf-8 -*-
"""Przeciwnicy ogrodu i gabinetu weterynarza (modele/wrogowie3.js) → pliki do Robloxa, bez ruszania starych modeli. Uruchomić: python -B wrogowie3.py [siatki] [ikony]

siatki: wynik/armia/armia_wrogowie3.glb (r4_<rzecz>_<część>)
ikony : wynik/armia/ikony9.png i ikony10.png (po 16; miejsce ikony wynika z listy IKONY, więc nie zmienia się, gdy dochodzą modele)
Po każdym kroku powstaje gra/klient/DaneWrogow3.luau (układ jak w DaneLazienki.luau, do tego czuby i wyloty; krok pominięty zostawia swoją część).
Kolory TYLKO z palety gry (paleta.json); obcy kolor zamieniamy na najbliższy z tej samej klasy i wypisujemy, na jaki.
"""
import base64, io, json, os, sys, time
import numpy as np
from PIL import Image, ImageFilter
from eksport import Glb, KOM, SZER, WYNIK, KLIENT, luau, rgb, Przegladarka

# gęstość brył i limit trójkątów według rodzaju rzeczy; wyjątki w Q_RZECZY
BOSSOWIE = ["mikrofala", "mroz", "kosiarka", "pies", "transporter", "rekawica"]
OGROD, GABINET = ["zraszacz", "karmnik", "krasnal", "dyniarka", "dmuchawa", "grill"], ["strzykawka", "lampa", "stozkarka", "termometr", "pigularka", "sprej"]
POTWORY = ["mrowka", "slimak", "kret", "pchla", "kapsulka"]
CZAPKI = ["dod_korona", "dod_cylinder", "dod_rogi", "dod_kucharz", "dod_pirat", "dod_urodziny", "dod_sluchawki", "dod_kowboj"]
RODZAJ = {**{i: (.8, 16000) for i in BOSSOWIE}, **{i: (.7, 5000) for i in OGROD + GABINET}, **{i: (.68, 3000) for i in POTWORY}, **{i: (.66, 1500) for i in CZAPKI}}
Q_RZECZY = {"mikrofala": .7, "rekawica": .76, "dod_rogi": .6}
IKONY = [BOSSOWIE + OGROD + ["mrowka", "slimak", "kret", "pchla"], ["kapsulka"] + GABINET + CZAPKI + ["p_pilka"]]
IKONA = {"ry": -.42, "pelnia": .84}

# czapka małego bossa na sprzęcie i miejsce, z którego wylatuje pocisk: kość, x, y, z (układ Robloxa: x i z ze zmienionym znakiem, tak jak kości), skala czapki
CZUBY = {
    "butelka": ["Glowka", 0, .7, -.3, .72], "laser": ["Glowka", 0, 1.35, .3, .75], "toster": ["Tosty", 0, 1.2, 0, .95], "ogorek": ["Lufa", 0, 1.5, .6, .72], "wiatrak": ["Glowka", 0, 3, -.8, .8], "czajnik": ["Korpus", 0, 8.85, 0, .8],
    "kaczka": ["Glowka", 0, 3.6, 0, .82], "banki": ["Glowka", 0, 2.75, .7, .8], "rolka": ["Tosty", 0, 1.9, 0, .95], "pasta": ["Lufa", 0, 2.6, .9, .75], "suszarka": ["Glowka", 0, 4.3, 1.2, .7], "prysznic": ["Pokrywka", 0, 1.5, .3, .8],
    "zraszacz": ["Glowka", 0, 2.6, .3, .74], "karmnik": ["Glowka", 0, 3.72, .5, .78], "krasnal": ["Tosty", 0, 2.5, .4, .72], "dyniarka": ["Lufa", 0, 5, .85, .72], "dmuchawa": ["Glowka", 0, 3.1, 1.7, .8], "grill": ["Pokrywka", 0, 4.55, 1.05, .8],
    "strzykawka": ["Glowka", 0, 2.45, .4, .72], "lampa": ["Glowka", 0, 3.45, .1, .8], "stozkarka": ["Glowka", 0, 3.1, -.2, .75], "termometr": ["Lufa", 0, 3.2, 1.5, .78], "pigularka": ["Tosty", 0, 1.55, 0, .9], "sprej": ["Pokrywka", 0, 1.8, 0, .72],
}
WYLOTY = {
    "mikrofala": ["Korpus", 3.2, 13, -8.5], "mroz": ["Korpus", 0, 12, -8], "kosiarka": ["Korpus", 0, 10, -12], "pies": ["Glowa", 0, 4, -13], "transporter": ["Korpus", 0, 10.5, -10], "rekawica": ["Strzykawka", 0, 13.6, 0],
    "zraszacz": ["Glowka", 0, -.55, -3.9], "karmnik": ["Glowka", 0, .3, -5.2], "krasnal": ["Korpus", 0, 10, .6], "dyniarka": ["Lufa", 0, .45, -4.6], "dmuchawa": ["Glowka", 0, 0, -3], "grill": ["Korpus", 0, 6.6, -4.6],
    "strzykawka": ["Glowka", 0, .65, -5.2], "lampa": ["Glowka", 0, .6, -3], "stozkarka": ["Glowka", 0, .7, -3.2], "termometr": ["Lufa", 0, .6, -4.6], "pigularka": ["Korpus", 0, 8.8, 0], "sprej": ["Pokrywka", 0, 1, -2.1],
}

P = {k: i for i, k in enumerate(json.load(open(os.path.join(WYNIK, "paleta.json"), encoding="utf-8")))}
PLIK = os.path.join(KLIENT, "DaneWrogow3.luau")
GLOWA = "--!nocheck\n-- Wygenerowane: narzedzia/wrogowie3.py. Nie edytować ręcznie. Układ jak w DaneModeli i DaneIkon (ikony = arkusze 9 i 10).\n-- czuby = gdzie na sprzęcie siedzi czapka małego bossa: kość, x, y, z, skala; wyloty = skąd leci pocisk: kość, x, y, z\nreturn {\n"
zamiany = {}


def numer(k):
    """numer koloru w palecie; obcy → najbliższy z tej samej klasy (matt i fur liczymy razem)"""
    if k in P: return P[k]
    kl = {"matt": ("matt", "fur"), "fur": ("fur", "matt")}.get(k[6:], (k[6:],)); c = rgb(k[:6])
    naj = min((q for q in P if q[6:] in kl), key=lambda q: float(((rgb(q[:6]) - c) * np.array([.55, .75, .4])) @ (rgb(q[:6]) - c)))
    zamiany["#" + k] = "#" + naj; return P[naj]


def moje(s):
    """lista rzeczy z wrogowie3.js; id zajęte gdzie indziej zgłaszamy od razu, bo późniejszy moduł przykryłby model"""
    L = s.evaluate("listy()"); ids = L["wrogowie3"]; inne = {i: n for n, l in L.items() if n != "wrogowie3" and isinstance(l, list) for i in l if isinstance(i, str)}
    zle = {i: inne[i] for i in ids if i in inne and inne[i] not in ("rzeczy", "RZECZY")}
    if zle: print("  UWAGA, id zajęte w innej liście:", zle)
    return ids


def siatki():
    t0 = time.time(); G, DANE, spis = Glb(), {}, {}
    with Przegladarka(400, 300) as s:
        for id in moje(s):
            q, lim = RODZAJ.get(id, (.66, 1000)); q = Q_RZECZY.get(id, q); o = s.evaluate("([i,q])=>eksportRzeczy(i,q)", [id, q]); W, tr = {}, 0
            for cz, c in o["cz"].items():
                p, nn, I, F = np.array(c["P"], "f8").reshape(-1, 3), np.array(c["N"], "f8").reshape(-1, 3), np.array(c["I"], "u4"), np.array(c["F"], "f8"); uv = np.zeros((len(p), 2))
                assert np.isfinite(p).all() and np.isfinite(nn).all() and len(I) and I.max() < len(p), (id, cz)
                for a, b, k in c["K"]: i = numer(k); uv[a:b, 0] = ((i % SZER) + .5) / SZER; uv[a:b, 1] = ((i // SZER) * KOM + 1.5 + (1 - np.clip(F[a:b], .4, 1)) / .6 * (KOM - 3)) / (SZER * KOM)
                n = "r4_%s_%s" % (id, cz); G.dodaj(n, p, nn, uv, I); W[cz] = [n, *c["o"], *c["r"]]; tr += len(I) // 3
            d = {"cz": W}
            if o.get("kosci"):
                k = {n: v for n, v in o["kosci"].items() if n not in W or any(v[1:]) or v[0]}
                if k: d["kosci"] = k
            DANE[id] = d; spis[id] = (tr, lim)
    roz = G.zapisz(os.path.join(WYNIK, "armia_wrogowie3.glb"))
    print("  armia_wrogowie3.glb: %d rzeczy, %d siatek, %.1f MB, %.0f s" % (len(spis), len(G.ms), roz / 1e6, time.time() - t0)); print("  trójkąty:", " ".join("%s %d%s" % (i, t, " ZA DUŻO" if t > l else "") for i, (t, l) in spis.items()))
    if zamiany: print("  obce kolory → z palety:", ", ".join("%s→%s" % x for x in sorted(zamiany.items())))
    return "\trzeczy = {\n%s\t},\n" % "".join("\t\t%s = {\n%s\t\t},\n" % (id, "".join("\t\t\t%s = %s,\n" % (n, luau(x)) for n, x in v.items())) for id, v in DANE.items())


def ikony():
    t0 = time.time(); kom, na, spis = 256, 4, {}
    with Przegladarka(400, 300) as s:
        sa = s.evaluate("listy()")["wrogowie3"]
        for a, lista in enumerate(IKONY):
            ark = Image.new("RGBA", (kom * na, kom * na))
            for nr, id in enumerate(lista):
                if id not in sa: continue
                im = Image.open(io.BytesIO(base64.b64decode(s.evaluate("([t,i,p,o])=>ikona(t,i,p,o)", ["rzecz", id, 640, IKONA]).split(",")[1]))).convert("RGBA").resize((kom - 8, kom - 8), Image.LANCZOS)
                pl = Image.new("RGBA", (kom, kom)); pl.alpha_composite(im, (4, 4)); obr = pl.getchannel("A").filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.1))
                w = Image.new("RGBA", (kom, kom), (38, 22, 34, 0)); w.putalpha(obr); w.alpha_composite(pl); x, y = nr % na * kom, nr // na * kom; ark.paste(w, (x, y)); spis[id] = [9 + a, x, y]
            ark.save(os.path.join(WYNIK, "ikony%d.png" % (9 + a)))
    print("  ikon: %d, %.1f s" % (len(spis), time.time() - t0)); return "\tikony = %s,\n" % luau(spis)


def stale(nazwa, D): return "\t%s = {\n%s\t},\n" % (nazwa, "".join("\t\t%s = %s,\n" % (i, luau(v)) for i, v in D.items()))


if __name__ == "__main__":
    co = [c for c in sys.argv[1:] if c in ("siatki", "ikony")] or ["siatki", "ikony"]; stary = open(PLIK, encoding="utf-8").read() if os.path.isfile(PLIK) else ""
    a, b, c = stary.find("\trzeczy = "), stary.find("\tikony = "), stary.find("\tczuby = "); cz = {"siatki": stary[a:b] if 0 <= a < b else "\trzeczy = {},\n", "ikony": stary[b:c] if 0 <= b < c else "\tikony = {},\n"}
    for k in co: print(k); cz[k] = {"siatki": siatki, "ikony": ikony}[k]()
    open(PLIK, "w", encoding="utf-8", newline="\n").write(GLOWA + cz["siatki"] + cz["ikony"] + stale("czuby", CZUBY) + stale("wyloty", WYLOTY) + "}\n")
