# -*- coding: utf-8 -*-
"""Koty i pudła z dwóch nowych pudeł (modele/koty2.js) → pliki do Robloxa, bez ruszania starych modeli. Uruchomić: python -B koty2.py [siatki] [ikony]

siatki: wynik/armia/armia_koty3.glb  (k_<id>_<część> do pokazu, a_<id>_<część> do walki), armia_pudla2.glb (r3_<rzecz>_<część>)
ikony : wynik/armia/ikony7.png (kot_<id>, bomba, lodowka)
Po każdym kroku powstaje gra/klient/DaneKotow2.luau (krok pominięty zostawia swoją część pliku). Kolory TYLKO z palety gry (paleta.json);
obcy kolor zamieniamy na najbliższy z tej samej klasy i wypisujemy, na jaki.
"""
import base64, hashlib, io, json, os, sys, time
import numpy as np
from PIL import Image, ImageFilter
from eksport import Glb, KOM, SZER, WYNIK, KLIENT, luau, rgb, Przegladarka

Q = {"koty": .8, "armia": .4, "rzeczy": .85}
LIMIT = {"koty": 14000, "armia": 4000, "bomba": 6000, "lodowka": 12000, "wanienka": 4000, "piana": 2500}
IKONA = {"ry": -.42, "pelnia": .84}
KLATKI = {"mermaid": {"t": .75}, "towel": {"ry": -.3}}   # id → inna klatka albo obrót ikony niż wiwat .4
P = {k: i for i, k in enumerate(json.load(open(os.path.join(WYNIK, "paleta.json"), encoding="utf-8")))}
PLIK = os.path.join(KLIENT, "DaneKotow2.luau")
GLOWA = "--!nocheck\n-- Wygenerowane: narzedzia/koty2.py. Nie edytować ręcznie. Układ jak w DaneModeli i DaneIkon (ikony = arkusz 7).\nreturn {\n"
zamiany = {}


def numer(k):
    """numer koloru w palecie; obcy → najbliższy z tej samej klasy (matt i fur liczymy razem)"""
    if k in P: return P[k]
    kl = {"matt": ("matt", "fur"), "fur": ("fur", "matt")}.get(k[6:], (k[6:],)); c = rgb(k[:6])
    naj = min((q for q in P if q[6:] in kl), key=lambda q: float(((rgb(q[:6]) - c) * np.array([.55, .75, .4])) @ (rgb(q[:6]) - c)))
    zamiany["#" + k] = "#" + naj; return P[naj]


def siatki():
    t0 = time.time(); surowe = {}
    with Przegladarka(400, 300) as s:
        L = s.evaluate("listy()")
        for zb in ("koty", "armia"):
            for id in L["koty2"]: surowe[(zb, id)] = s.evaluate("([i,q])=>eksportKota(i,q)", [id, Q[zb]])
        for id in L["pudla2"]: surowe[("rzeczy", id)] = s.evaluate("([i,q])=>eksportRzeczy(i,q)", [id, Q["rzeczy"]])
    glb = {"koty3": Glb(), "pudla2": Glb()}; juz, DANE, tr = {}, {"koty": {}, "armia": {}, "rzeczy": {}}, {}
    for (zb, id), o in surowe.items():
        W = {}
        for cz, c in o["cz"].items():
            p, nn, I, F = np.array(c["P"], "f8").reshape(-1, 3), np.array(c["N"], "f8").reshape(-1, 3), np.array(c["I"], "u4"), np.array(c["F"], "f8"); uv = np.zeros((len(p), 2))
            assert np.isfinite(p).all() and np.isfinite(nn).all() and len(I) and I.max() < len(p), (zb, id, cz)
            for a, b, k in c["K"]: i = numer(k); uv[a:b, 0] = ((i % SZER) + .5) / SZER; uv[a:b, 1] = ((i // SZER) * KOM + 1.5 + (1 - np.clip(F[a:b], .4, 1)) / .6 * (KOM - 3)) / (SZER * KOM)
            klucz = hashlib.md5(np.round(p, 3).tobytes() + np.round(uv, 4).tobytes() + I.tobytes()).hexdigest()
            if klucz not in juz: n = juz[klucz] = "%s_%s_%s" % ({"koty": "k", "armia": "a", "rzeczy": "r3"}[zb], id, cz); glb["pudla2" if zb == "rzeczy" else "koty3"].dodaj(n, p, nn, uv, I)
            W[cz] = [juz[klucz], *c["o"], *c["r"]]; tr[(zb, id)] = tr.get((zb, id), 0) + len(I) // 3
        d = {"cz": W}
        if o.get("kosci"):
            q = {n: v for n, v in o["kosci"].items() if n not in W or any(v[1:]) or v[0]}
            if q: d["kosci"] = q
        if o.get("rest"): d["rest"] = o["rest"]
        if o.get("okoZ"): d["okoZ"] = o["okoZ"]
        DANE[zb][id] = d
    for n, g in glb.items(): print("  armia_%s.glb: %d siatek, %.1f MB" % (n, len(g.ms), g.zapisz(os.path.join(WYNIK, "armia_%s.glb" % n)) / 1e6))
    for zb in DANE:
        print("  %s:" % zb, " ".join("%s %d%s" % (id, tr[(zb, id)], " ZA DUŻO" if tr[(zb, id)] > LIMIT.get(id, LIMIT.get(zb, 0)) else "") for id in DANE[zb]))
    if zamiany: print("  obce kolory -> z palety (%d):" % len(zamiany), ", ".join("%s->%s" % x for x in sorted(zamiany.items())))
    print("  %.1f s" % (time.time() - t0)); t = ""
    for zb, d in DANE.items(): t += "\t%s = {\n%s\t},\n" % (zb, "".join("\t\t%s = {\n%s\t\t},\n" % (id, "".join("\t\t\t%s = %s,\n" % (n, luau(x)) for n, x in v.items())) for id, v in d.items()))
    return t


def ikony():
    t0 = time.time(); kom, na = 256, 4; ark, spis = Image.new("RGBA", (kom * na, kom * na)), {}
    with Przegladarka(400, 300) as s:
        s.evaluate("import('/modele/koty2.js').then(m=>{m.POZA.ikona=1})")
        for nr, (typ, id) in enumerate([("kot", i) for i in s.evaluate("listy()")["koty2"]] + [("rzecz", "bomba"), ("rzecz", "lodowka")]):
            o = {**IKONA, **({"klip": "wiwat", "t": .4} if typ == "kot" else {}), **KLATKI.get(id, {})}
            im = Image.open(io.BytesIO(base64.b64decode(s.evaluate("([t,i,p,o])=>ikona(t,i,p,o)", [typ, id, 640, o]).split(",")[1]))).convert("RGBA").resize((kom - 8, kom - 8), Image.LANCZOS)
            pl = Image.new("RGBA", (kom, kom)); pl.alpha_composite(im, (4, 4)); a = pl.getchannel("A"); obr = a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.1))
            w = Image.new("RGBA", (kom, kom), (38, 22, 34, 0)); w.putalpha(obr); w.alpha_composite(pl); x, y = nr % na * kom, nr // na * kom; ark.paste(w, (x, y)); spis[("kot_" if typ == "kot" else "") + id] = [7, x, y]
    ark.save(os.path.join(WYNIK, "ikony7.png")); print("  ikon: %d, %.1f s" % (len(spis), time.time() - t0)); return "\tikony = %s,\n" % luau(spis)


if __name__ == "__main__":
    co = [c for c in sys.argv[1:] if c in ("siatki", "ikony")] or ["siatki", "ikony"]; s, _, i = (open(PLIK, encoding="utf-8").read()[len(GLOWA):-2] if os.path.isfile(PLIK) else "").partition("\tikony = "); cz = {"siatki": s, "ikony": _ + i}
    for c in co: print(c); cz[c] = {"siatki": siatki, "ikony": ikony}[c]()
    open(PLIK, "w", encoding="utf-8", newline="\n").write(GLOWA + cz["siatki"] + cz["ikony"] + "}\n")
