# -*- coding: utf-8 -*-
"""Modele gry → pliki do Robloxa. Uruchomić: python -B eksport.py [siatki] [ikony] [obrazki]   (bez argumentów: wszystko)

siatki : wynik/armia/*.glb (każda część osobno, środek w środku pudełka), paleta 512×512 (kolor, chropowatość, metal, świecenie,
         wersja złota i tęczowa) oraz gra/klient/DaneModeli.luau (które części, gdzie, jak duże).
ikony  : arkusze 1024×1024 z ikonami kotów, pudeł, przedmiotów i przycisków + gra/klient/DaneIkon.luau.
obrazki: kafelki podłogi i ścian, cząsteczki.
"""
import base64, colorsys, hashlib, io, json, math, os, struct, sys, time
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from modele import ARMIA, Przegladarka

WYNIK = os.path.join(os.path.dirname(ARMIA), "postacie", "wynik", "armia"); os.makedirs(WYNIK, exist_ok=True)
KLIENT = os.path.join(ARMIA, "gra", "klient")
KOM, SZER = 16, 32                              # komórka palety 16 px, 32 kolumny = 512 px
KLASY = {"fur": (.86, 0, 0), "matt": (.95, 0, 0), "gloss": (.2, 0, 0), "metal": (.3, .72, 0), "glow": (1, 0, 1), "szklo": (.05, 0, 0)}
Q = {"pokaz": .8, "armia": .4, "rzeczy": .66, "kuchnia": .62}
Q_RZECZY = {"krol": .8, "karton": .85, "puszka": .85, "zabawki": .85, "sejf": .85, "kosmos": .85, "spoon": .8, "slipper": .8, "duck": .85, "fish": .8, "laserek": .8, "opener": .8, "dot": .9, "ryba": .5, "fala": .9}

lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055)
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


class Glb:
    """Najprostszy zapis glTF: jedna siatka = jeden węzeł, bez materiałów i bez obrotów."""
    def __init__(self): self.bin, self.acc, self.vw, self.ms, self.nd = bytearray(), [], [], [], []
    def _dane(self, a, typ, comp, cel, mm=False):
        while len(self.bin) % 4: self.bin += b"\0"
        self.vw.append({"buffer": 0, "byteOffset": len(self.bin), "byteLength": a.nbytes, "target": cel}); self.bin += a.tobytes()
        d = {"bufferView": len(self.vw) - 1, "componentType": comp, "count": len(a) if a.ndim > 1 else a.size, "type": typ}
        if mm: d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        self.acc.append(d); return len(self.acc) - 1
    def dodaj(self, nazwa, P, N, UV, I):
        at = {"POSITION": self._dane(P.astype("<f4"), "VEC3", 5126, 34962, True), "NORMAL": self._dane(N.astype("<f4"), "VEC3", 5126, 34962), "TEXCOORD_0": self._dane(UV.astype("<f4"), "VEC2", 5126, 34962)}
        i = self._dane(I.astype("<u2") if len(P) < 65535 else I.astype("<u4"), "SCALAR", 5123 if len(P) < 65535 else 5125, 34963)
        self.ms.append({"name": nazwa, "primitives": [{"attributes": at, "indices": i, "material": 0}]}); self.nd.append({"name": nazwa, "mesh": len(self.ms) - 1})
    def zapisz(self, p):
        j = {"asset": {"version": "2.0", "generator": "armia"}, "scene": 0, "scenes": [{"name": "armia", "nodes": list(range(len(self.nd)))}], "nodes": self.nd, "meshes": self.ms, "materials": [{"name": "m", "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": .8}}],
             "accessors": self.acc, "bufferViews": self.vw, "buffers": [{"byteLength": len(self.bin)}]}
        t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4); b = bytes(self.bin) + b"\0" * (-len(self.bin) % 4)
        with open(p, "wb") as f: f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(t) + len(b)) + struct.pack("<II", len(t), 0x4E4F534A) + t + struct.pack("<II", len(b), 0x4E4942) + b)
        return os.path.getsize(p)


def luau(x, w=0):
    """dane Pythona → tabela Luau (krótko, liczby do 3 miejsc)"""
    if x is None: return "nil"
    if isinstance(x, bool): return "true" if x else "false"
    if isinstance(x, (int, float)): return ("%.3f" % x).rstrip("0").rstrip(".") if isinstance(x, float) else str(x)
    if isinstance(x, str): return json.dumps(x, ensure_ascii=False)
    if isinstance(x, (list, tuple)): return "{ " + ", ".join(luau(v) for v in x) + " }" if x else "{}"
    k = lambda n: n if n.replace("_", "a").isalnum() and not n[0].isdigit() else "[%s]" % json.dumps(n)
    if w: return "{\n" + "".join("%s%s = %s,\n" % ("\t" * w, k(n), luau(v, w - 1 if w > 1 else 0) if w > 1 else luau(v)) for n, v in x.items()) + "\t" * (w - 1) + "}"
    return "{ " + ", ".join("%s = %s" % (k(n), luau(v)) for n, v in x.items()) + " }" if x else "{}"


def paleta(klucze):
    """kolejność: klasa, odcień, jasność — sąsiednie komórki mają podobny kolor, więc małe wersje obrazka nie brudzą"""
    def por(k):
        h, l, s = colorsys.rgb_to_hls(*rgb(k[:6])); return (list(KLASY).index(k[6:]), -1 if s < .12 else round(h * 24), l)
    return {k: i for i, k in enumerate(sorted(klucze, key=por))}


def rysuj_palete(P):
    n = SZER * KOM; ile = math.ceil(len(P) / SZER); assert ile <= SZER, "za dużo kolorów: %d" % len(P)
    kol, zlo, tec, ro, me, em = (np.zeros((n, n, 3)) for _ in range(6)); f = np.concatenate([[1], np.linspace(1, .4, KOM - 2), [.4]])[:, None, None]
    for k, i in P.items():
        y, x = (i // SZER) * KOM, (i % SZER) * KOM; c, kl = lin(rgb(k[:6])), k[6:]; L = float(c @ [.2126, .7152, .0722]); ramka = np.s_[y:y + KOM, x:x + KOM]
        kol[ramka] = srgb(c * f); r, m, e = KLASY[kl]; ro[ramka], me[ramka], em[ramka] = r, m, e
        oko = L < .03 or (kl == "glow" and L > .9)                                       # źrenice i błyski w oczach zostają
        s = float(np.clip(L ** .45, .12, 1)); z = lin(np.array([1, .5 + .42 * s, .06 + .5 * s ** 3])) * (.35 + .75 * s); zlo[ramka] = srgb(np.clip((c if oko else z) * f, 0, 1))
        t = np.full(3, .3 + .7 * s); tec[ramka] = srgb(np.clip((c if oko else t) * f, 0, 1))
    for a, nz in ((kol, "kolor"), (zlo, "zloto"), (tec, "tecza"), (ro, "szorstki"), (me, "metal"), (em, "swiatlo")):
        Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("uint8")).save(os.path.join(WYNIK, "paleta_%s.png" % nz))
    zm = np.where(np.arange(n * n).reshape(n, n, 1) >= 0, .55, 0) * np.ones((1, 1, 3)); Image.fromarray((zm * 255).astype("uint8")).save(os.path.join(WYNIK, "paleta_metal_zloty.png"))


def siatki():
    t0 = time.time(); surowe = {}
    with Przegladarka(400, 300) as s:
        L = s.evaluate("listy()")
        for id in L["koty"]:
            for g in ("pokaz", "armia"): surowe[("kot", id, g)] = s.evaluate("([i,q])=>eksportKota(i,q)", [id, Q[g]])
        for zb in ("rzeczy", "kuchnia"):
            for id in L[zb]: surowe[(zb, id, "")] = s.evaluate("([i,q])=>eksportRzeczy(i,q)", [id, Q_RZECZY.get(id, Q[zb])])
    P = paleta({k[2] for o in surowe.values() for c in o["cz"].values() for k in c["K"]}); rysuj_palete(P)
    glb = {n: Glb() for n in ("koty1", "koty2", "armia", "rzeczy", "kuchnia")}; juz, DANE = {}, {"koty": {}, "armia": {}, "rzeczy": {}, "kuchnia": {}}; ile = {n: 0 for n in glb}
    for (typ, id, g), o in surowe.items():
        cel = typ if typ != "kot" else "armia" if g == "armia" else "koty1" if L["koty"].index(id) < 13 else "koty2"; W = {}
        for cz, c in o["cz"].items():
            p, nn, I, F = np.array(c["P"], "f8").reshape(-1, 3), np.array(c["N"], "f8").reshape(-1, 3), np.array(c["I"], "u4"), np.array(c["F"], "f8"); uv = np.zeros((len(p), 2))
            for a, b, k in c["K"]: i = P[k]; uv[a:b, 0] = ((i % SZER) + .5) / SZER; uv[a:b, 1] = ((i // SZER) * KOM + 1.5 + (1 - np.clip(F[a:b], .4, 1)) / .6 * (KOM - 3)) / (SZER * KOM)
            klucz = hashlib.md5(np.round(p, 3).tobytes() + np.round(uv, 4).tobytes() + I.tobytes()).hexdigest()
            if klucz not in juz:
                n = "%s_%s_%s" % ({"kot": "a" if g == "armia" else "k", "rzeczy": "r", "kuchnia": "u"}[typ], id, cz); juz[klucz] = n; glb[cel].dodaj(n, p, nn, uv, I); ile[cel] += len(I) // 3
            W[cz] = [juz[klucz], *c["o"], *c["r"]]
        d = {"cz": W}
        if o.get("kosci"): d["kosci"] = {n: v for n, v in o["kosci"].items() if n not in W or any(v[1:]) or v[0]}
        if o.get("rest"): d["rest"] = o["rest"]
        if o.get("okoZ"): d["okoZ"] = o["okoZ"]
        DANE["armia" if g == "armia" else "koty" if typ == "kot" else typ][id] = d
    for n, g in glb.items(): print("  %s: %d siatek, %d trójkątów, %.1f MB" % (n, len(g.ms), ile[n], g.zapisz(os.path.join(WYNIK, "armia_%s.glb" % n)) / 1e6))
    os.makedirs(KLIENT, exist_ok=True)
    with open(os.path.join(KLIENT, "DaneModeli.luau"), "w", encoding="utf-8", newline="\n") as f:
        f.write("--!nocheck\n-- Wygenerowane: narzedzia/eksport.py. Nie edytować ręcznie.\n-- cz: część = { nazwa siatki, środek względem kości x y z, rozmiar x y z }; kosci: { rodzic, x, y, z }; rest: inna pozycja stawu niż w szkielecie\nreturn {\n")
        for zb, d in DANE.items():
            f.write("\t%s = {\n" % zb)
            for id, v in d.items(): f.write("\t\t%s = {\n%s\t\t},\n" % (id if id.isidentifier() else '["%s"]' % id, "".join("\t\t\t%s = %s,\n" % (n, luau(x)) for n, x in v.items())))
            f.write("\t},\n")
        f.write("}\n")
    json.dump({"siatki": {n: [m["name"] for m in g.ms] for n, g in glb.items()}, "kolory": len(P)}, open(os.path.join(WYNIK, "spis.json"), "w"), indent=0)
    print("  kolorów w palecie: %d, części po usunięciu powtórek: %d, %.1f s" % (len(P), len(juz), time.time() - t0))


KLATKI = {"box": ("wiwat", .4), "loaf": (None, 0), "sushi": (None, 0), "rocket": ("wiwat", .4), "plane": ("wiwat", .4)}
def ikony():
    t0 = time.time(); kom, na = 256, 4; spis, ark = {}, []
    with Przegladarka(400, 300) as s:
        L = s.evaluate("listy()"); lista = [("kot", i, "kot_" + i) for i in L["koty"]] + [("rzecz", i, i) for i in ("karton", "puszka", "zabawki", "sejf", "kosmos", "spoon", "slipper", "duck", "fish", "laserek", "opener", "dot", "ryba", "korona", "butelka", "laser", "toster", "ogorek", "wiatrak", "czajnik", "krol", "blizniak", "kurz", "gabka", "robot")] + [("rzecz", i, i) for i in L["ikony"]]
        for nr, (typ, id, nazwa) in enumerate(lista):
            o = {"ry": -.42, "pelnia": .84}
            if typ == "kot": k, t = KLATKI.get(id, ("wiwat", .4)); o.update({"klip": k, "t": t} if k else {})
            if id.startswith("i_"): o.update(ry=-.3, dir=[0, .16, 1])
            if id in ("spoon", "slipper", "fish", "laserek", "opener"): o.update(ry=-.5, dir=[0, .1, 1])
            if id == "ryba": o.update(ry=.25, dir=[0, .1, 1])
            im = Image.open(io.BytesIO(base64.b64decode(s.evaluate("([t,i,p,o])=>ikona(t,i,p,o)", [typ, id, 640, o]).split(",")[1]))).convert("RGBA").resize((kom - 8, kom - 8), Image.LANCZOS)
            pl = Image.new("RGBA", (kom, kom)); pl.alpha_composite(im, (4, 4)); a = pl.getchannel("A")
            obr = lambda r: a.filter(ImageFilter.MaxFilter(2 * r + 1)).filter(ImageFilter.GaussianBlur(1.1)); w = Image.new("RGBA", (kom, kom), (38, 22, 34, 0)); w.putalpha(obr(4)); w.alpha_composite(pl)
            if nr % (na * na) == 0: ark.append(Image.new("RGBA", (kom * na, kom * na)))
            x, y = nr % na * kom, nr // na % na * kom; ark[-1].paste(w, (x, y)); spis[nazwa] = [len(ark), x, y]
    for i, im in enumerate(ark):
        # pod przezroczystością kolor obrysu, żeby brzegi nie świeciły na biało
        im.save(os.path.join(WYNIK, "ikony%d.png" % (i + 1)))
    with open(os.path.join(KLIENT, "DaneIkon.luau"), "w", encoding="utf-8", newline="\n") as f: f.write("-- Wygenerowane: narzedzia/eksport.py. Ikona = { arkusz, x, y }, komórka %d px.\nreturn {\n%s}\n" % (kom, "".join("\t%s = %s,\n" % (n, luau(v)) for n, v in spis.items())))
    print("  ikon: %d na %d arkuszach, %.1f s" % (len(spis), len(ark), time.time() - t0))


def obrazki():
    r = np.random.default_rng(3); hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    def kafle(nazwa, n, A, B, fuga, px=1024, blask=.2):
        im = Image.new("RGB", (px, px), hx(fuga)); s = px // n; yy, xx = np.mgrid[0:s, 0:s] / s; gr = 4 if px >= 1024 else 3
        for y in range(n):
            for x in range(n):
                c = np.array(hx(A if (x + y) % 2 == 0 else B), "f8") * (1 + r.uniform(-.025, .025)); q = (xx + yy) / 2; k = c * (1 + (.5 - q) * blask)[..., None]; k += np.clip(1 - np.abs(q - .26) * 9, 0, 1)[..., None] * 9
                t = Image.fromarray(np.clip(k, 0, 255).astype("uint8")); m = Image.new("L", (s, s)); ImageDraw.Draw(m).rounded_rectangle([gr, gr, s - gr - 1, s - gr - 1], s // 14, fill=255); im.paste(t, (x * s, y * s), m)
                d = ImageDraw.Draw(im); d.line([(x * s + gr + 10, y * s + gr + 4), (x * s + s - gr - 14, y * s + gr + 4)], fill=tuple(int(min(255, v * 1.09)) for v in c), width=3)
        im.save(os.path.join(WYNIK, "%s.png" % nazwa))
    kafle("podloga", 4, "#FFF1D8", "#F2CDA0", "#C99A6A"); kafle("tor", 4, "#FFF7E6", "#8FD9CC", "#6BB3A6"); kafle("sciana", 8, "#FFFDF4", "#FDF3DF", "#E3D2B4", blask=.1)
    # tapeta w łapki
    im = Image.new("RGB", (1024, 1024), hx("#FFE3C9")); d = ImageDraw.Draw(im)
    for x in range(0, 1024, 128): d.rectangle([x, 0, x + 63, 1023], fill=hx("#FFDABB"))
    for i, (x, y) in enumerate([(96, 128), (352, 384), (608, 128), (864, 384), (96, 640), (352, 896), (608, 640), (864, 896)]):
        for ex, ey, rx, ry in [(0, 14, 28, 22), (-32, -12, 10, 13), (-12, -30, 11, 15), (12, -30, 11, 15), (32, -12, 10, 13)]: d.ellipse([x + ex - rx, y + ey - ry, x + ex + rx, y + ey + ry], fill=hx("#FFC9A3"))
    im.save(os.path.join(WYNIK, "tapeta.png"))
    # cząsteczki: białe kształty na przezroczystym tle, w siatce 4×4 po 256 px
    kom = 256; ark = Image.new("RGBA", (1024, 1024)); yy, xx = np.mgrid[0:kom, 0:kom]; X, Y = (xx - 127.5) / 127.5, (yy - 127.5) / 127.5; R = np.hypot(X, Y); A = np.arctan2(Y, X)
    def daj(nr, a, c=None): c = np.ones((kom, kom, 3)) if c is None else c; ark.paste(Image.fromarray((np.clip(np.dstack([c, a]), 0, 1) * 255).astype("uint8"), "RGBA"), (nr % 4 * kom, nr // 4 * kom))
    def ksztalt(P, rozm=4): m = Image.new("L", (kom * rozm, kom * rozm)); ImageDraw.Draw(m).polygon([((x + 1) * 128 * rozm, (y + 1) * 128 * rozm) for x, y in P], fill=255); return np.asarray(m.resize((kom, kom), Image.LANCZOS)) / 255.
    gw = lambda n, a, b, o=-math.pi / 2: [(math.cos(o + i * math.pi / n) * (a if i % 2 == 0 else b), math.sin(o + i * math.pi / n) * (a if i % 2 == 0 else b)) for i in range(n * 2)]
    daj(0, np.clip(1 - R, 0, 1) ** 2); daj(1, np.clip(1 - np.abs(R - .78) / .16, 0, 1) ** .8 * np.clip((.99 - R) * 20, 0, 1)); daj(2, ksztalt(gw(5, .92, .44))); daj(3, np.clip(1 - np.abs(X) * 14 * (.25 + R), 0, 1) * np.clip(1 - np.abs(Y), 0, 1) + np.clip(1 - np.abs(Y) * 14 * (.25 + R), 0, 1) * np.clip(1 - np.abs(X), 0, 1) + np.clip(1 - R * 3, 0, 1))
    obl = np.zeros((kom, kom))
    for (x, y, q) in [(0, .05, .56), (-.42, .2, .36), (.44, .16, .38), (-.2, -.34, .4), (.26, -.3, .4), (.02, .42, .36)]: obl = np.maximum(obl, np.clip((q - np.hypot(X - x, Y - y)) * 16, 0, 1))
    cien = np.clip(.8 + (-Y - X * .4) * .26, .62, 1); daj(4, obl, np.dstack([cien] * 3)); daj(5, np.clip((.86 - R) * 30, 0, 1) * (.24 + .76 * np.clip((R - .6) * 4, 0, 1)) + np.clip(1 - np.hypot(X + .32, Y + .34) * 6, 0, 1))
    pas = np.clip((np.sin(A * 12) + .3) * 3, 0, 1) * np.clip(1 - R, 0, 1) ** .7; daj(6, pas); daj(7, ksztalt(gw(9, .96, .55))); daj(8, np.clip(1 - np.abs(X) * (3 + 5 * (Y + 1) / 2), 0, 1) ** 1.5 * np.clip((1 - np.abs(Y)) * 3, 0, 1)); daj(9, ksztalt([(-.5, -.7), (.5, -.7), (.5, .7), (-.5, .7)]))
    s2 = Image.new("L", (kom * 4, kom * 4)); d = ImageDraw.Draw(s2); q = kom * 4; d.ellipse([q * .08, q * .12, q * .52, q * .56], fill=255); d.ellipse([q * .48, q * .12, q * .92, q * .56], fill=255); d.polygon([(q * .105, q * .43), (q * .895, q * .43), (q * .5, q * .92)], fill=255); daj(10, np.asarray(s2.resize((kom, kom), Image.LANCZOS)) / 255.)
    s2 = Image.new("L", (q, q)); d = ImageDraw.Draw(s2); [d.ellipse([q * (x - a), q * (y - b), q * (x + a), q * (y + b)], fill=255) for x, y, a, b in [(.5, .66, .23, .19), (.21, .44, .09, .12), (.39, .27, .1, .13), (.61, .27, .1, .13), (.79, .44, .09, .12)]]; daj(11, np.asarray(s2.resize((kom, kom), Image.LANCZOS)) / 255.)
    daj(12, np.clip(1 - np.abs(np.hypot(X, Y + .55) - .98) * 9 * (1.15 + X), 0, 1) * np.clip((Y + .1) * 3, 0, 1)); daj(13, np.clip((1 - np.abs(Y)) * 1.2, 0, 1) * np.clip(1 - np.abs(X), 0, 1) ** 2); daj(14, np.clip((.7 - np.hypot(X, Y * .8 + .1 - .3 * np.abs(X))) * 20, 0, 1)); daj(15, np.ones((kom, kom)))
    # przezroczyste piksele białe, żeby nie było ciemnych obwódek
    b = np.array(ark); b[b[..., 3] == 0, :3] = 255; Image.fromarray(b).save(os.path.join(WYNIK, "czastki.png"))
    for nr, n in ((0, "blask"), (1, "krag"), (2, "gwiazda"), (3, "iskra"), (4, "dym"), (5, "banka"), (6, "promienie"), (7, "bum"), (8, "smuga"), (10, "serce"), (11, "lapa"), (12, "pazur")): Image.fromarray(b[nr // 4 * kom:nr // 4 * kom + kom, nr % 4 * kom:nr % 4 * kom + kom]).save(os.path.join(WYNIK, "cz_%s.png" % n))
    print("  obrazki gotowe")


if __name__ == "__main__":
    co = sys.argv[1:] or ["siatki", "ikony", "obrazki"]
    for c in co: print(c); {"siatki": siatki, "ikony": ikony, "obrazki": obrazki}[c]()
