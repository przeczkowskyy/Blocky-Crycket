#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SET KITSUNE (legenda Zwiadowcy za Robuxy, D-333) — budowa, kontrole i plansza. Status: propozycja; nic nie jest
wgrywane ani wstawiane. Wyniki: swiat/postacie/wynik/set_kitsune/ (modele/ — GLB w układzie potoków gładkich).
Wzór: set_lionheart.py (jego funkcje są importowane, pliki Lionheart bez zmian).

    python -B swiat/postacie/set_kitsune.py zbroja [rzecz,…]   # Blender: 5 części zbroi
    python -B swiat/postacie/set_kitsune.py bron              # Blender: łuk
    python -B swiat/postacie/set_kitsune.py koty              # Blender: kot w komplecie i kadry z ataku łukiem
    python -B swiat/postacie/set_kitsune.py plansza           # plansza dla człowieka (bez Blendera)
    python -B swiat/postacie/set_kitsune.py kontrola [--bez-klipow]   # zbroja: 7 ras (bez Blendera)
    python -B swiat/postacie/set_kitsune.py walka             # zbroja w klipach walki Zwiadowcy, 7 ras (bez Blendera)
    python -B swiat/postacie/set_kitsune.py luk [rasa,…]      # łuk względem zbroi i ciała w klipach (bez Blendera)
    python -B swiat/postacie/set_kitsune.py obraz-v3 [rasa,…]  # Blender: cały set na nowych kotach
    python -B swiat/postacie/set_kitsune.py v3 <rasa,…>       # zbroja i łuk na nowym kocie rasy (bez Blendera)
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

from swiat.postacie import zbroje_gladkie as ZG  # noqa: E402
from swiat.postacie import klaty_nowe as KN  # noqa: E402
from swiat.postacie import bronie_gladkie as BG  # noqa: E402
from swiat.postacie import bronie_gladkie_legendy as LG  # noqa: E402
from swiat.postacie import set_lionheart as SL  # noqa: E402
from swiat.postacie import set_kitsune_zbroja as Z  # noqa: E402
try:
    from swiat.postacie import set_kitsune_bron as B  # noqa: E402
except ImportError:
    B = None

WYNIK = os.path.join(TU, "wynik", "set_kitsune")
MODELE = os.path.join(WYNIK, "modele")
CACHE = os.path.join(tempfile.gettempdir(), "set_kitsune_rendery")
SID, BRON = Z.ZESTAW_ID, "kitsune_bron"
RASY_V3 = ("czlowiek", "polbog", "goblin", "elf", "mroczny_elf", "ork", "demon")


def przygotuj():
    """Rejestracja setu w potokach i przekierowanie ich wyników do wynik/set_kitsune (tylko w tym procesie)."""
    os.makedirs(MODELE, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    ZG._dolacz()
    ZG.ZESTAWY[SID] = Z.zestaw
    ZG.ZESTAWY[BRON] = Z.zestaw
    from swiat.postacie import bronie_gladkie_unique as U
    BG.WYNIK = LG.WYNIK = ZG.WYNIK = U.WYNIK = MODELE
    ZG.CACHE, LG.CACHE = CACHE, CACHE
    ZG.SKRYPT = KN.SKRYPT                           # zbroje_gladkie_blender + części „siatka” (płaty klaty, ogony)
    # funkcje set_lionheart.py czytają globale modułu — w tym procesie wskazują na Kitsune
    SL.SID, SL.MODELE, SL.CACHE, SL.WYNIK = SID, MODELE, CACHE, WYNIK
    if B:
        B.zarejestruj(os.path.join(CACHE, "ikony"))


def _przedmioty():
    return [ZG._uzupelnij(p) for p in ZG.opis_zestawu(SID)["przedmioty"]]


def _luk_opis():
    """(id, zaczep, pos, rot) łuku — chwyt z set_kitsune_bron."""
    return (BRON,) + B.chwyt()


def koty():
    """Kot w komplecie: zbroja + łuk w spoczynku (idle_luk) i w ataku łukiem (atak_luk)."""
    from swiat.postacie import pula_wojownika_stroje as PS
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, pakiet, razy_wektor, zapisz_json
    prz = _przedmioty()
    wpisy = [{"uszy": p.get("uszy"), "ukrywa": p.get("ukrywa"), "zakrywa": p.get("zakrywa"), "bryly": []} for p in prz]
    zbroje = [{"glb": os.path.join(MODELE, p["id"] + ".glb"), "siatki": p["siatki"]} for p in prz]
    lapy_opis = [_luk_opis()] if B and os.path.isfile(os.path.join(MODELE, BRON + ".glb")) else []
    with tempfile.TemporaryDirectory(prefix="kitsune_koty_") as tmp:
        lista = []
        for rasa, ujecia in (("czlowiek", (("przod", "idle_luk", 0, (0.34, 0.14, 1.0)),
                                           ("bok", "idle_luk", 0, (1.0, 0.14, 0.12)),
                                           ("tyl", "idle_luk", 0, (-0.3, 0.22, -1.0)),
                                           ("atak", "atak_luk", 17, (-0.35, 0.2, 1.0)))),
                             ("elf", (("przod", "idle_luk", 0, (0.34, 0.14, 1.0)),
                                      ("atak", "atak_luk", 17, (-1.0, 0.18, 0.45))))):
            p = PS.postac_w_stroju(rasa, wpisy, "komplet_" + rasa, "Kot w komplecie")
            mam = {k.nazwa for k in p.klipy}
            p.klipy = list(p.klipy) + [copy.deepcopy(k) for k in BG.aktor("kot_zwiadowca").klipy if k.nazwa not in mam]
            lapy = []
            for id_, zz, ps, rr in lapy_opis:
                kosc, R, t = p._ramka_zaczepu(zz)
                v = razy_wektor(R, ps)
                lapy.append({"glb": os.path.join(MODELE, id_ + ".glb"), "kosc": kosc,
                             "R0": [list(q) for q in mnoz(R, macierz_obrotu(*rr))], "t0": [t[i] + v[i] for i in range(3)]})
            pak = os.path.join(tmp, "kot_%s.json" % rasa)
            zapisz_json(pakiet([p]), pak)
            for nazwa, klip, klatka, kier in ujecia:
                lista.append({"plik_pakietu": pak, "id_modelu": p.id, "zbroje": zbroje, "przedmioty": lapy, "tmp": tmp,
                              "klip": klip, "klatka": klatka, "kierunek": kier, "rozmiar": 900,
                              "wyj": os.path.join(CACHE, "komplet_%s_%s.jpg" % (rasa, nazwa))})
        ZG._blender({"wyj": MODELE, "tmp": tmp, "koty": lista}, tmp)


def plansza():
    """1080 px: przy każdej części ikona | model 3/4 | model z tyłu; kot w komplecie (przód, bok, tył, atak), rasy."""
    from PIL import Image, ImageDraw
    cz_ = SL._czcionka
    W, K, NAG = 1080, 360, 44
    czesci = [("KitsuneWeapon", BRON, "Łuk Lisiego Ognia", ("przod", "trzy_czwarte")),
              ("KitsuneHelmet", "kitsune_helm", "Kaptur z Lisią Maską", ("czesc", "tyl")),
              ("KitsuneChest", "kitsune_zbroja", "Płaszcz Dziewięciu Ogonów", ("czesc", "tyl")),
              ("KitsuneGloves", "kitsune_rekawice", "Rękawiczki Lisich Łap", ("czesc", "tyl")),
              ("KitsuneBelt", "kitsune_pas", "Szarfa z Dzwonkiem Duchów", ("czesc", "tyl")),
              ("KitsuneBoots", "kitsune_buty", "Buty Księżycowego Kroku", ("czesc", "tyl"))]
    rasy = os.path.join(WYNIK, "kitsune_nowe_koty.jpg")
    R = Image.open(rasy).convert("RGB") if os.path.isfile(rasy) else None
    if R:
        R = R.resize((W, round(R.height * W / R.width)), Image.LANCZOS)
    H = 110 + len(czesci) * (K + NAG) + 70 + W + W // 3 + 16 + (60 + R.height if R else 0)
    im = Image.new("RGB", (W, H), (32, 27, 46))
    d = ImageDraw.Draw(im)
    d.text((20, 14), "Kitsune (Zwiadowca) — modele 3D do oceny", font=cz_(40), fill=(120, 232, 216))
    d.text((20, 68), "od lewej: ikona · model · model z drugiej strony   (nic nie jest w grze)",
           font=cz_(26, False), fill=(205, 196, 225))

    def wklej(sc, x, y, w, h, tlo):
        d.rectangle((x + 3, y + 3, x + w - 3, y + h - 3), fill=tlo)
        if not os.path.isfile(sc):
            return
        o = Image.open(sc).convert("RGBA")
        if o.getbbox():
            o = o.crop(o.getchannel("A").getbbox())
        o.thumbnail((w - 16, h - 16), Image.LANCZOS)
        im.paste(o, (x + (w - o.width) // 2, y + (h - o.height) // 2), o)
    y = 110
    for ikona, id_, nazwa, widoki in czesci:
        d.text((16, y + 4), nazwa, font=cz_(30), fill=(255, 255, 255))
        y += NAG
        wklej(os.path.join(REPO, "assets", "processed", "SklepPremium", ikona + ".png"), 0, y, K, K, (232, 228, 240))
        for i, n in enumerate(widoki):
            wklej(os.path.join(CACHE, "%s_%s.png" % (id_, n)), (i + 1) * K, y, K, K, (168, 176, 196))
        y += K
    d.text((16, y + 18), "Cały set na kocie: przód, bok, tył, atak łukiem", font=cz_(32), fill=(120, 232, 216))
    y += 70

    def kadr(n, x, yy, s):
        sc = os.path.join(CACHE, "komplet_%s.jpg" % n)
        if os.path.isfile(sc):
            im.paste(Image.open(sc).convert("RGB").resize((s, s), Image.LANCZOS), (x, yy))
    kadr("czlowiek_przod", 0, y, W)
    y += W + 8
    for i, n in enumerate(("czlowiek_bok", "czlowiek_tyl", "czlowiek_atak")):
        kadr(n, i * (W // 3), y, W // 3 - 4)
    y += W // 3 + 8
    if R:
        d.text((16, y + 12), "Nowe koty ras: 3/4 i tył", font=cz_(32), fill=(120, 232, 216))
        im.paste(R, (0, y + 60))
    wyj = os.path.join(WYNIK, "kitsune_plansza.jpg")
    im.save(wyj, quality=90)
    print(wyj, im.size, "%.1f MB" % (os.path.getsize(wyj) / 1e6))


def walka(rasy=None):
    """Zbroja (bez części ruchomych — te liczy kontrola) w klipach walki Zwiadowcy: o ile klocek innej kości wchodzi
    w siatkę głębiej niż w spoczynku i niż w gołe ciało."""
    import numpy as np
    from swiat.postacie import pula_wojownika_stroje as S, bron_w_zbroi as BZ
    prz = _przedmioty()
    pw = [O for p in prz for O in ZG.powloki(p)]
    ruchome = {n for p in prz for n, o in p["siatki"].items() if o.get("ruch")}
    pw = [O for O in pw if O.nazwa.split("/")[-1] not in ruchome]
    sr = {k: np.array(v, float) for k, v in ZG.srodki().items()}
    nazwy = BZ.klipy_walki("zwiadowca", "luk")
    klipy = [k for k in BG.aktor("kot_zwiadowca").klipy if k.nazwa in nazwy]
    print("klipy:", [k.nazwa for k in klipy])
    zakryte = {k for p in prz for k in (p.get("zakrywa") or ())}
    ukryte = [w for p in prz for w in (p.get("ukrywa") or ())]              # włosy i rogi, które gra chowa pod kapturem
    wynik = {}
    for rasa in (rasy or S.RASY):
        p, bryly, _s = S.scena(rasa, [])
        W0 = S.KM._fk(p, {})
        rdzen = S._rdzen(bryly)
        cialo = [(b["kosc"], b["n"], S._swiat(W0, b["kosc"], S._punkty(b))) for b in bryly
                 if b["kosc"] not in zakryte and b["kosc"] not in ("LeftEar", "RightEar")
                 and not (b["kosc"] == "Head" and S._wzorzec(b["n"], ukryte))
                 and not b["n"].startswith(("Was", "Wlosy", "Warkocz", "Kosmyk", "Grzywka", "Kok", "Pasmo"))]

        def gl(W):
            g = {}
            for O in pw:
                R, t = [np.asarray(v, float) for v in W[O.kosc]]
                c = R @ (sr[O.kosc] - np.asarray(W0[O.kosc][1], float)) + t
                for k, n, Q0 in cialo:
                    if k == O.kosc:
                        continue
                    R0, t0, R1, t1 = (np.asarray(v, float) for v in (W0[k][0], W0[k][1], W[k][0], W[k][1]))
                    Q = (Q0 - t0) @ R0 @ R1.T + t1
                    q = (Q - c) @ R
                    m = np.linalg.norm(q, axis=1) < O.promien + 0.02
                    if not m.any():
                        continue
                    x = float(O.glebokosc(q[m], potwierdz=True).max())
                    if x <= 0:
                        continue
                    r = rdzen.get(O.kosc)
                    if r is not None:                                   # ciało i tak wchodzi w ciało tej kości
                        x -= max(0.0, float(S._glebokosc(r, S._lokalnie(W, O.kosc, Q[m])).max()))
                    if x > 0:
                        key = (O.nazwa.split("/")[-1], k)
                        g[key] = max(x, g.get(key, 0))
            return g
        g0, naj = gl(W0), {}
        for kl in klipy:
            for f in range(0, kl.dlugosc + 1, 4):
                for key, x in gl(S.KM._fk(p, S.KM._poza_klatki(p, kl, f))).items():
                    nad = x - g0.get(key, 0.0)
                    if nad > naj.get(key, (0.06, ""))[0]:
                        naj[key] = (round(nad, 3), "%s:%d" % (kl.nazwa, f))
        lista = sorted(((v[0], k[0], k[1], v[1]) for k, v in naj.items()), reverse=True)
        wynik[rasa] = lista
        print("%-12s par > 0,06: %d  %s" % (rasa, len(lista), lista[:6]))
    SL._tr(SID + "_walka.json", wynik)


def koty_v3(rasy):
    """Nowe koty (koty_ras_v3*, tylko odczyt): przebicia przez zbroję, ruch gorszy niż dzisiejszy kot, odsłonięcia, łuk."""
    from swiat.postacie import koty_ras_v3 as K, koty_ras_v3_rasy as R
    wynik = {}
    for rasa in rasy:
        if rasa != "elf":
            R.zaladuj(rasa)
        _z, przeb, gorzej, ile, odslania = K._zbroja((rasa, SID, 5))
        print("%s: powłok %d" % (rasa, ile))
        print("   przebicia w spoczynku:", len(przeb), sorted(przeb, key=lambda q: -q[2])[:10] or "brak")
        print("   ruch gorzej niż dzisiejszy kot (>0,03):", len(gorzej), gorzej[:6] or "brak")
        print("   odsłonięcia:", len(odslania), sorted(odslania, key=lambda q: -q[2])[:5] or "brak")
        wynik[rasa] = {"przebicia": przeb, "gorzej": gorzej, "odslania": odslania, "powlok": ile}
        if B and os.path.isfile(os.path.join(MODELE, BRON + ".glb")):
            zz, pos, rot = B.chwyt()
            w = K._bron((rasa, {"id": BRON, "klasa": "zwiadowca", "rodzaj": "luk",
                                "kot": {"zaczep": zz, "pos": pos, "rot": rot}}, os.path.join(MODELE, BRON + ".glb"), 3))
            print("   łuk: odstęp od (nowego kota, starego kota) = (%s, %s), klatka %s" % (w[1], w[2], w[3]))
            wynik[rasa]["luk"] = list(w[1:4])
    for rasa, w in wynik.items():
        SL._tr("v3_%s.json" % rasa, w)


def obraz_v3(rasy=("czlowiek", "goblin", "demon", "polbog")):
    """Blender: cały set na nowych kotach, 3/4 i tył → kitsune_nowe_koty.jpg."""
    from PIL import Image, ImageDraw
    from swiat.postacie import koty_ras_v3 as K, koty_ras_v3_rasy as R
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, pakiet, razy_wektor, zapisz_json
    lapy = [_luk_opis()] if B and os.path.isfile(os.path.join(MODELE, BRON + ".glb")) else []
    prz = _przedmioty()
    os.makedirs(K.CACHE, exist_ok=True)
    N, kafle = 540, []
    for rasa in rasy:
        if rasa != "elf":
            R.zaladuj(rasa)
        tmp, png, cialo = K._dane_ciala(rasa)
        p, pak = K._pakiet(rasa, tmp, nowy=True)
        mam = {k.nazwa for k in p.klipy}
        p.klipy = list(p.klipy) + [copy.deepcopy(k) for k in BG.aktor("kot_zwiadowca").klipy if k.nazwa not in mam]
        zapisz_json(pakiet([p]), pak)
        rzeczy = []
        for ident, zz, ps, rr in lapy:
            kosc, Rk, t = p._ramka_zaczepu(zz)
            v = razy_wektor(Rk, ps)
            rzeczy.append({"glb": os.path.join(MODELE, ident + ".glb"), "kosc": kosc, "t0": [t[i] + v[i] for i in range(3)],
                           "R0": [list(q) for q in mnoz(Rk, macierz_obrotu(*rr))]})
        koty = [{"nowy": True, "tmp": tmp, "klip": "idle_luk", "klatka": 0, "kierunek": K.KADRY[kadr], "rozmiar": N,
                 "probki": 16, "wyj": os.path.join(K.CACHE, "kitsune_v3_%s_%s.png" % (rasa, kadr)), "blisko": False,
                 "plik_pakietu": pak, "id_modelu": p.id,
                 "zbroje": [{"glb": os.path.join(MODELE, q["id"] + ".glb"), "siatki": q["siatki"]} for q in prz],
                 "ukrywa": [w for q in prz for w in (q.get("ukrywa") or ())],
                 "zakrywa": sorted({w for q in prz for w in (q.get("zakrywa") or ())}),
                 "uszy": next((q["uszy"] for q in prz if q.get("uszy")), None), "przedmioty": rzeczy, "margines": 1.1}
                for kadr in ("34", "tyl34")]
        K._blender({"wyj": K.CACHE, "tmp": tmp, "cialo": cialo, "tekstura": png, "koty": koty,
                    "glb": os.path.join(tmp, "x.glb")}, tmp)
        kafle.append((K.RASY[rasa]["nazwa"], [k["wyj"] for k in koty]))
    im = Image.new("RGB", (N * len(kafle), 2 * N + 50), "#201a2c")
    d = ImageDraw.Draw(im)
    for i, (nazwa, pl) in enumerate(kafle):
        d.text((N * i + 16, 8), nazwa, font=SL._czcionka(28), fill="#78e8d8")
        for j, w in enumerate(pl):
            im.paste(Image.open(w).convert("RGB").resize((N, N), Image.LANCZOS), (N * i, 50 + N * j))
    im.save(os.path.join(WYNIK, "kitsune_nowe_koty.jpg"), quality=88)


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    przygotuj()
    co = argv[0] if argv else ""
    arg = argv[1].split(",") if len(argv) > 1 and not argv[1].startswith("-") else None
    if co == "zbroja":
        SL.zbroja(arg)
    elif co == "bron":
        B.buduj()
    elif co == "koty":
        koty()
    elif co == "plansza":
        plansza()
    elif co == "kontrola":
        ZG.kontrola(SID, klipy="--bez-klipow" not in argv)
    elif co == "walka":
        walka(arg)
    elif co == "luk":
        B.kontrola(arg)
    elif co == "v3":
        koty_v3(arg or list(RASY_V3))
    elif co == "obraz-v3":
        obraz_v3(*([arg] if arg else []))
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
