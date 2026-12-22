# -*- coding: utf-8 -*-
"""Plansze szkiców Lodowca: karty przeciwników ze schematem ruchu, skala, porównanie sylwetek z poprzednimi krainami."""
import importlib
import os

from PIL import Image, ImageDraw, ImageFont

TU = os.path.dirname(os.path.abspath(__file__))
POD = os.path.join(TU, "podglad")
TLO, TUSZ, SZARY, ROZ, KARTA = (244, 249, 252), (33, 40, 74), (92, 104, 138), (214, 58, 140), (226, 239, 246)

OPIS = {
    "omszala_zgraja": (["Sylwetka: trzy kule, trzy osobne ciała", "Ruch: toczą się stadem; w walce wieża",
                        "Umie: Bowling (krwawienie), Totem (skupienie)", "Słabość: spowolnienie zabiera uniki; mało życia"],
                       "tocz się → wskocz → wieża"),
    "zorzoskop": (["Sylwetka: trójnóg z jednym okiem", "Ruch: kroczy jak cyrkiel, obrót na jednej nodze",
                   "Umie: Cold Flash (spowolnienie), Aurora Veil (bariera)", "Słabość: kruche nogi, ciosy fizyczne i krytyki"],
                  "obrót na nodze → obrót → błysk"),
    "glazomlot": (["Sylwetka: litera T, jedna noga, bez rąk", "Ruch: skacze i kiwa się jak wańka-wstańka",
                   "Umie: Topple (zdziera pancerz), Tuck In (osłona)", "Słabość: magia i ogień; nie robi uników"],
                  "kiwnięcie → podskok → pada jak młot"),
    "narwal_wiertlorog": (["Sylwetka: wieloryb z wiertłem, bez nóg", "Ruch: płynie pod lodem, widać samą płetwę",
                           "Umie: Breach (z góry), Brine Spout (zdarcie pancerza)", "Słabość: cienka skóra, zero uniku i bloku"],
                          "płetwa tnie lód → wynurzenie → skok"),
    "mamut_mrozokiel": (["Sylwetka: cały mamut, grzebień z lodu na grzbiecie", "Ruch: ciężki krok; trąba i kły zamiast rąk",
                         "Umie: Tusk Quake, Deep Breath, Refreeze", "Słabość: pęknięty lód = mniej pancerza"],
                        "krok → staje dęba → lód pęka"),
}


def f(r, gruba=True):
    return ImageFont.truetype(r"C:\Windows\Fonts\segoeui%s.ttf" % ("b" if gruba else ""), r)


def cien(sc, kolor=TUSZ, wys=None):
    """Sylwetka z renderu maski: jednolity kolor na przezroczystym tle, przycięta."""
    a = Image.open(sc).convert("RGBA").split()[3]
    a = a.crop(a.getbbox())
    if wys:
        a = a.resize((max(1, int(a.width * wys / a.height)), wys), Image.LANCZOS)
    s = Image.new("RGBA", a.size, kolor + (255,))
    s.putalpha(a)
    return s


def obr(im, kat):
    return im.rotate(kat, expand=True, resample=Image.BICUBIC)


def pas_ruchu(S, d, x, y, w, h, n, tmp):
    """Trzy klatki ruchu z sylwetek (rysunek poglądowy, nie klip)."""
    d.rounded_rectangle((x, y, x + w, y + h), 18, fill=KARTA)
    ziemia = y + h - 46
    d.rectangle((x + 14, ziemia, x + w - 14, ziemia + 4), fill=(127, 184, 214))
    M = lambda pl, wys, kol=TUSZ: cien(os.path.join(tmp, pl), kol, wys)
    m, st, kl = "m_%s.png" % n, w // 3, []
    if n == "omszala_zgraja":
        a = M(m, 74)
        kl = [(a, 0), (a, 0), (M("m_totem.png", 138), 0)]
    elif n == "zorzoskop":
        kl = [(M(m, 128), 0), (M("m_zorzoskop_b.png", 128), 0), (M(m, 128), 0)]
    elif n == "glazomlot":
        a = M(m, 122)
        kl = [(obr(a, 16), 0), (a, 14), (obr(a, 84), 0)]
    elif n == "narwal_wiertlorog":
        a = M("m_narwal_bok.png", 122)
        ogon = a.crop((0, int(a.height * 0.36), int(a.width * 0.2), int(a.height * 0.8)))
        kl = [(ogon, 0), (a, 0), (obr(a.resize((int(a.width * 0.8), int(a.height * 0.8))), 24), 12)]
    else:
        a = M("m_mamut_bok.png", 128)
        kl = [(a, 0), (obr(a, 17), 0), (a, 0)]
    for i, (im, up) in enumerate(kl):
        if im.width > st - 16:
            im = im.resize((st - 16, int(im.height * (st - 16) / im.width)), Image.LANCZOS)
        px, py = x + st * i + (st - im.width) // 2, ziemia - im.height - up + 2
        S.paste(im, (px, py), im)
        if i:
            d.text((x + st * i - 13, y + 8), "→", font=f(28), fill=ROZ)
    if n == "zorzoskop":
        d.ellipse((x + st * 2 + st // 2 + 16, y + 6, x + st * 2 + st // 2 + 62, y + 52), fill=(255, 175, 220))
    if n == "mamut_mrozokiel":                                              # pęknięcie w górze lodu
        cx = x + st * 2 + 70
        d.line([(cx, ziemia - 118), (cx + 12, ziemia - 98), (cx - 2, ziemia - 80), (cx + 12, ziemia - 60)], fill=(255, 120, 190), width=5)
    t = OPIS[n][1]
    d.text((x + (w - d.textlength(t, font=f(20))) / 2, ziemia + 8), t, font=f(20), fill=SZARY)


def karty(tmp, POTWORY):
    W, Hk = 1640, 470
    S = Image.new("RGB", (W, 120 + Hk * len(POTWORY)), TLO)
    d = ImageDraw.Draw(S)
    d.text((26, 10), "Lodowiec — pięciu przeciwników (szkice)", font=f(42), fill=TUSZ)
    d.text((26, 68), "„Zguby lodowca”: rzecz, którą lód połknął i oddaje. Szkice z brył w Blenderze, to nie są modele do gry", font=f(24, False), fill=SZARY)
    for j, (n, en, pl, rola) in enumerate(POTWORY):
        y = 116 + Hk * j
        for i in range(2):
            S.paste(Image.open(os.path.join(tmp, "k_%s_%d.png" % (n, i))).convert("RGB"), (26 + 416 * i, y))
        x = 872
        d.text((x, y - 6), en, font=f(36), fill=TUSZ)
        d.text((x, y + 38), pl + " · " + rola, font=f(20, False), fill=ROZ)
        for i, t in enumerate(OPIS[n][0]):
            a, b = t.split(": ", 1)
            d.text((x, y + 76 + 34 * i), a + ":", font=f(23), fill=TUSZ)
            d.text((x + d.textlength(a + ": ", font=f(23)), y + 76 + 34 * i), b, font=f(23, False), fill=TUSZ)
        pas_ruchu(S, d, x, y + 226, W - x - 26, 214, n, tmp)
    S.save(os.path.join(POD, "przeciwnicy.jpg"), quality=88)


def skala(tmp, POTWORY):
    from swiat.pustynia_potwory import plansze as pp
    S = Image.new("RGB", (1640, 800), TLO)
    d = ImageDraw.Draw(S)
    d.text((26, 10), "Jedna skala: gracz, pięciu przeciwników Lodowca, Strażnik Gór", font=f(36), fill=TUSZ)
    podpisy = {"kot_mag": "Gracz", "gory:kamienny_pasterz": "Stone Shepherd\n(Góry)"}
    podpisy.update({n: en.replace(" ", "\n", 1) for n, en, _, _ in POTWORY})
    pp.rzad(S, tmp, "skala.png", 76, podpisy, 21)
    S.save(os.path.join(POD, "skala.jpg"), quality=88)


KRAINY = [("Las", "swiat.las_potwory_candy.", ["lesny_slime", "muchomornik", "cierniowy_wilk", "lesny_troll", "straznik_gaju"]),
          ("Bagno", "swiat.bagno_potwory_candy.", ["bulgotnik", "rechotek", "klodoklap", "ropucha_z_chatka", "straznik_topieli"]),
          ("Dżungla", "swiat.dzungla_potwory_candy.", ["gebokwiat", "zwijogon", "kokosowy_silacz", "pancernik_ruin", "waz_stu_lian"]),
          ("Pustynia", "swiat.pustynia_potwory.", ["skarabeusz_kulacz", "piaskowir", "skorpion_cierniogon", "kamienny_sfinks", "straznik_klepsydry"]),
          ("Góry", "swiat.gory_potwory.", ["baran_dzwonnik", "swistak_skalnik", "orzel_wichroskrzydly", "yeti_szronobrody", "kamienny_pasterz"])]


def dawny(n):
    """Model potwora poprzedniej krainy (tylko do odczytu)."""
    for _, mod, ids in KRAINY:
        if n in ids:
            p = importlib.import_module(mod + n).zbuduj()
            return (next(x for x in p if x.id == n) if isinstance(p, (list, tuple)) else p).json()
    raise KeyError(n)


def sylwetki(tmp, POTWORY):
    KW, KH = 268, 206
    S = Image.new("RGB", (1500, 96 + (KH + 14) * 6 + 20), TLO)
    d = ImageDraw.Draw(S)
    d.text((26, 8), "Sylwetki: 25 dotychczasowych potworów i Lodowiec", font=f(38), fill=TUSZ)
    d.text((26, 58), "Każda wpisana w ramkę tej samej wielkości, więc widać kształt, a nie rozmiar", font=f(22, False), fill=SZARY)
    rzedy = [(k, ids, TUSZ) for k, _, ids in KRAINY] + [("Lodowiec", [x[0] for x in POTWORY], ROZ)]
    for j, (k, ids, kol) in enumerate(rzedy):
        y = 96 + (KH + 14) * j
        d.text((26, y + KH // 2 - 16), k, font=f(25), fill=kol)
        for i, n in enumerate(ids):
            x = 146 + KW * i
            d.rounded_rectangle((x, y, x + KW - 12, y + KH), 16, fill=(253, 228, 241) if kol == ROZ else KARTA)
            im = cien(os.path.join(tmp, "m_%s.png" % n), kol)
            sk = min((KW - 44) / im.width, (KH - 26) / im.height)
            im = im.resize((int(im.width * sk), int(im.height * sk)), Image.LANCZOS)
            S.paste(im, (x + (KW - 12 - im.width) // 2, y + KH - 13 - im.height), im)
    S.save(os.path.join(POD, "sylwetki.jpg"), quality=88)


def zrob(model, blender, tmp, POTWORY, tylko=None, bez_renderu=False):
    ids = [x[0] for x in POTWORY]
    stare = [n for _, _, l in KRAINY for n in l]
    uj = [{"t": "portret", "ids": [n], "plik": "k_%s_%d.png" % (n, i), "kier": k, "wym": [408, 440], "margines": 1.1}
          for n in ids for i, k in enumerate(((0.55, 0.22, 1.0), (-0.95, 0.2, 0.1)))]
    uj.append({"t": "rzad", "ids": ["kot_mag"] + ids + ["gory:kamienny_pasterz"], "plik": "skala.png", "wym": [1588, 640], "odstep": 1.6, "margines": 1.04})

    def mk(n, plik, kier):
        uj.append({"t": "portret", "ids": [n], "plik": plik, "kier": kier, "wym": [420, 420], "maska": True})
    for n in ids + stare:
        mk(n, "m_%s.png" % n, (0.8, 0.12, 1.0))
    mk("omszala_zgraja:totem", "m_totem.png", (0.4, 0.1, 1.0))
    mk("zorzoskop", "m_zorzoskop_b.png", (-1.0, 0.12, 0.25))
    mk("narwal_wiertlorog", "m_narwal_bok.png", (-1.0, 0.03, 0.0))
    mk("mamut_mrozokiel", "m_mamut_bok.png", (-1.0, 0.03, 0.0))
    if tylko:                                                           # szybka poprawka: tylko wskazane potwory i wspólna skala
        uj = [u for u in uj if u["t"] == "rzad" or u["ids"][0].split(":")[0] in tylko]
    if not bez_renderu:
        M = {n: dawny(n.split(":")[-1]) if n.split(":")[-1] in stare else model(n) for n in {i for u in uj for i in u["ids"]}}
        blender({"modele": M, "ujecia": uj})
    os.makedirs(POD, exist_ok=True)
    karty(tmp, POTWORY)
    skala(tmp, POTWORY)
    sylwetki(tmp, POTWORY)
    print("plansze:", POD)
