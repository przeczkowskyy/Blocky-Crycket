# -*- coding: utf-8 -*-
"""Rendery broni v3 na nowym kocie (kadr jak w przymiarce_v3 / w grze) i plansze. Nie nadpisuje arkuszy sesji głównej:
własne nazwy plików w %TEMP%/bronie_v3. Jedno uruchomienie Blendera na całą listę (blokada zajmij_blender).

    python -B swiat/postacie/bronie_v3_plansza.py proby            # próby skali 1,25 / 1,5 / 1,75 na czterech broniach
    python -B swiat/postacie/bronie_v3_plansza.py partia [rasa]    # ikona | dziś: spoczynek, atak | nowa: spoczynek, atak
    python -B swiat/postacie/bronie_v3_plansza.py zbroja [rasa] [zestaw]
"""
import copy
import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from swiat.postacie import bronie_v3 as V3  # noqa: E402

TMP = os.path.join(tempfile.gettempdir(), "bronie_v3")
PROBY = ("kot_rycerz_podworkowy_miecz", "zwiad_luk_z_wieszaka", "mag_rozdzka_z_patyka", "zwiad_noz_do_masla")


def czcionka(n):
    return ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", n)


def renderuj(rasa, zadania, zbroja=None):
    """zadania: [(klucz, id, glb)] → {(klucz, "sp"|"at"): png}. Jak przymiarka_v3.arkusz, z własnym GLB i zbroją."""
    from swiat.postacie import przymiarka_v3 as P, koty_ras_v3 as B, koty_ras_v3_rasy as R
    from swiat.postacie import zbroje_gladkie as Z, bron_w_zbroi as BZ, bronie_gladkie as BG
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, pakiet, razy_wektor, zapisz_json
    R.zaladuj(rasa)
    P.gra()
    os.makedirs(B.CACHE, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    tmp, png, cialo = B._dane_ciala(rasa)
    p, pak = B._pakiet(rasa, tmp, nowy=True)
    for kl in ("mag", "zwiadowca", "wojownik"):
        for k in BG.aktor("kot_" + kl).klipy:
            k = copy.deepcopy(k)
            k.nazwa = kl + ":" + k.nazwa
            p.klipy.append(k)
    pak = os.path.join(TMP, "pakiet_%s.json" % rasa)
    zapisz_json(pakiet([p]), pak)
    dl = {k.nazwa: k.dlugosc for k in p.klipy}
    ubranie = {"zbroje": []}
    if zbroja:
        prz = [Z._uzupelnij(q) for q in Z.opis_zestawu(zbroja)["przedmioty"]]
        ubranie = dict(zbroje=[{"glb": os.path.join(Z.WYNIK, q["id"] + ".glb"), "siatki": q["siatki"]} for q in prz],
                       ukrywa=[w for q in prz for w in (q.get("ukrywa") or ())],
                       zakrywa=sorted({w for q in prz for w in (q.get("zakrywa") or ())}),
                       uszy=next((q["uszy"] for q in prz if q.get("uszy")), None))
    kat, koty, wyn = P.katalog(), [], {}
    for klucz, i, glb in zadania:
        w = kat[i]
        kl = w["klasa"] if w["klasa"] in ("mag", "zwiadowca") else "wojownik"
        rodz = w.get("rodzaj") or {"wojownik": "miecz", "zwiadowca": "luk", "mag": "kostur"}[kl]
        naz = [n for n in BZ.klipy_walki(kl, rodz) if kl + ":" + n in dl]
        sp = next((n for n in naz if n.startswith("idle")), "idle")
        at = next((n for n in naz if n.startswith("atak")), sp)
        k = B._chwyt(w)
        kosc, Rk, t = p._ramka_zaczepu(k["zaczep"])
        v = razy_wektor(Rk, k["pos"])
        rzecz = [{"glb": glb, "kosc": kosc, "t0": [t[j] + v[j] for j in range(3)],
                  "R0": [list(r) for r in mnoz(Rk, macierz_obrotu(*k["rot"]))]}]
        c = os.path.splitext(glb)[0] + "_cieciwa.json"                                 # cięciwa łuku (w grze Beamy)
        if rodz == "luk" and os.path.isfile(c):
            with open(c, encoding="utf-8") as h:
                rzecz[0]["cieciwa"] = json.load(h)
        for nz, klip, f in (("sp", sp, 0), ("at", at, dl[kl + ":" + at] // 2)):
            wyj = os.path.join(TMP, "%s_%s_%s.png" % (rasa, klucz, nz))
            koty.append(dict({"nowy": True, "tmp": tmp, "klip": kl + ":" + klip, "klatka": f, "kierunek": _kadr(B.KADRY, nz, kosc.startswith("Left")),
                              "rozmiar": 420, "probki": 8, "wyj": wyj, "blisko": False, "plik_pakietu": pak, "id_modelu": p.id,
                              "przedmioty": rzecz, "margines": 1.1 if nz == "sp" else 1.45}, **ubranie))
            wyn[klucz, nz] = wyj
    B._blender({"wyj": TMP, "tmp": tmp, "cialo": cialo, "tekstura": png, "koty": koty, "glb": os.path.join(tmp, "x.glb")}, tmp)
    return wyn


def _kadr(kadry, nz, lewa):
    """Spoczynek: 3/4 jak w przymiarce. Atak: prawie z boku, jak kamera walki (z przodu broń celuje w obiektyw)."""
    if nz == "sp":
        return kadry["34" if lewa else "34p"]
    return (1.0 if lewa else -1.0, 0.16, 0.22)


def plansza(sciezka, naglowki, wiersze, S=300):
    """wiersze: [(opis, [plik|None …])]."""
    im = Image.new("RGB", (S * len(naglowki), 30 + (S + 24) * len(wiersze)), "white")
    d = ImageDraw.Draw(im)
    for x, n in enumerate(naglowki):
        d.text((x * S + 8, 4), n, font=czcionka(20), fill=(40, 20, 90))
    for y, (opis, pliki) in enumerate(wiersze):
        gora = 30 + y * (S + 24)
        d.text((6, gora), opis, font=czcionka(17), fill=(60, 30, 100))
        for x, f in enumerate(pliki):
            if not f:
                continue
            o = Image.open(f).convert("RGBA")
            o.thumbnail((S, S), Image.LANCZOS)
            im.paste(o, (x * S + (S - o.width) // 2, gora + 24 + (S - o.height) // 2), o)
    im.save(sciezka, quality=88)
    print(sciezka)


def dzis(i):
    return os.path.join(V3.ZRODLO, i + ".glb")


def main(argv):
    co = argv[0] if argv else "partia"
    rasa = argv[1] if len(argv) > 1 else "czlowiek"
    from swiat.postacie import przymiarka_v3 as P
    kat = P.katalog()
    if co in ("poprawki", "las"):
        _arkusze(co, argv[1:])
    elif co == "proby":
        zad = []
        for i in PROBY:
            zad.append(("dzis_" + i, i, dzis(i)))
            for s in (1.25, 1.5, 1.75):
                kat_s = os.path.join(TMP, "s%d" % (s * 100))
                V3.przerob(i, s, kat_s)
                zad.append(("s%d_%s" % (s * 100, i), i, os.path.join(kat_s, i + ".glb")))
        r = renderuj(rasa, zad)
        for nz in ("sp", "at"):
            plansza(os.path.join(V3.WYNIK, "proby_skali.jpg" if nz == "sp" else "proby_skali_atak.jpg"),
                    ["dziś", "skala 1,25", "skala 1,5", "skala 1,75"],
                    [(i, [r[k + "_" + i, nz] for k in ("dzis", "s125", "s150", "s175")]) for i in PROBY])
    else:
        zestaw = argv[2] if len(argv) > 2 else None
        ids = V3.GRUPY_ID
        zad = [(k + i, i, f(i)) for i in ids for k, f in (("d_", dzis), ("n_", lambda i: os.path.join(V3.WYNIK, i + ".glb")))]
        r = renderuj(rasa, zad, zestaw if co == "zbroja" else None)
        nazwa = "pierwsza_partia_2.jpg" if co == "partia" and rasa == "czlowiek" else \
            "partia_%s%s.jpg" % (rasa, "_" + zestaw if co == "zbroja" else "")
        plansza(os.path.join(V3.WYNIK, nazwa), ["ikona", "dziś: spoczynek", "dziś: atak", "NOWA: spoczynek", "NOWA: atak"],
                [("%s  (%s)" % (kat[i]["nazwa"], i),
                  [os.path.join(REPO, kat[i]["ikona"]), r["d_" + i, "sp"], r["d_" + i, "at"], r["n_" + i, "sp"], r["n_" + i, "at"]])
                 for i in ids])


POPRAWKI = ("mag_rozdzka_ze_swieczki", "kot_rycerz_podworkowy_miecz", "kot_rycerz_targowy_miecz")


def _arkusze(co, argv):
    """poprawki → poprawki_3.jpg; las [nr …] → las_1.jpg … (po 10 broni, ułożone rodzajami)."""
    from swiat.postacie import przymiarka_v3 as P, bronie_v3_kontrola as K
    kat, las = P.katalog(), K.bronie_lasu()
    if co == "poprawki":
        porcje = [("poprawki_3.jpg", [next(i for i in las if i == q or las[i][1] == q) for q in POPRAWKI])]
    else:
        ids = sorted(las, key=lambda i: (str(las[i][0].get("rodzaj")), str(las[i][0].get("stopien")), i))
        porcje = [("las_%d.jpg" % (n // 10 + 1), ids[n:n + 10]) for n in range(0, len(ids), 10)]
        if argv:
            porcje = [porcje[int(a) - 1] for a in argv]
    for nazwa, ids in porcje:
        zrodlo = {i: os.path.join(V3.ZRODLO, las[i][1] + ".glb") for i in ids}
        nowe = {i: os.path.join(V3.WYNIK, las[i][1] + ".glb") for i in ids}
        stale = {i for i in ids if not os.path.isfile(nowe[i])}
        zad = [("d_" + i, i, zrodlo[i]) for i in ids] + [("n_" + i, i, nowe[i]) for i in ids if i not in stale]
        r = renderuj("czlowiek", zad)
        wiersze = []
        for i in ids:
            w, ik = kat[i], kat[i].get("ikona")
            k = "d_" if i in stale else "n_"
            wiersze.append(("%s  (%s, %s)%s" % (w["nazwa"], i, w.get("stopien"), "   ZOSTAJE DZISIEJSZA" if i in stale else ""),
                            [os.path.join(REPO, ik) if ik else None, r["d_" + i, "sp"], r["d_" + i, "at"], r[k + i, "sp"], r[k + i, "at"]]))
        plansza(os.path.join(V3.WYNIK, nazwa), ["ikona", "dziś: spoczynek", "dziś: atak", "NOWA: spoczynek", "NOWA: atak"], wiersze)


if __name__ == "__main__":
    main(sys.argv[1:])
