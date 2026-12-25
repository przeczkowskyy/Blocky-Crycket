#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SET PRISM ARCHMAGE (legenda Maga za Robuxy, D-333) — budowa, kontrole i plansza. Status: propozycja; nic nie jest
wgrywane ani wstawiane. Wyniki: swiat/postacie/wynik/set_prism/ (modele/ — GLB w układzie potoków gładkich).
Wzór: set_lionheart.py (jego funkcje są importowane, pliki Lionheart bez zmian).

    python -B swiat/postacie/set_prism.py zbroja [rzecz,…]    # Blender: 5 części zbroi
    python -B swiat/postacie/set_prism.py bron                # Blender: kostur
    python -B swiat/postacie/set_prism.py koty [rasa,…]       # Blender: kot w komplecie i kadr z ataku kosturem
    python -B swiat/postacie/set_prism.py obraz-v3 [rasa,…]   # Blender: cały set na nowych kotach
    python -B swiat/postacie/set_prism.py plansza             # plansza dla człowieka (bez Blendera)
    python -B swiat/postacie/set_prism.py przeglad            # robocza plansza: same modele i koty (bez Blendera)
    python -B swiat/postacie/set_prism.py siatki              # GLB: otwarte krawędzie, normalne, ściany zerowe, budżet (bez Blendera)
    python -B swiat/postacie/set_prism.py kontrola [--bez-klipow]   # zbroja: 7 ras (bez Blendera)
    python -B swiat/postacie/set_prism.py walka [rasa,…]      # zbroja w klipach walki Maga, 7 ras (bez Blendera)
    python -B swiat/postacie/set_prism.py chwyt               # kostur względem zbroi i ciała w klipach (bez Blendera)
    python -B swiat/postacie/set_prism.py v3 [rasa,…]         # zbroja i kostur na nowym kocie rasy (bez Blendera)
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
from swiat.postacie import bronie_gladkie as BG  # noqa: E402
from swiat.postacie import bronie_gladkie_legendy as LG  # noqa: E402
from swiat.postacie import set_lionheart as SL  # noqa: E402
from swiat.postacie import set_prism_zbroja as Z  # noqa: E402
from swiat.postacie import set_prism_bron as B  # noqa: E402

WYNIK = os.path.join(TU, "wynik", "set_prism")
MODELE = os.path.join(WYNIK, "modele")
CACHE = os.path.join(tempfile.gettempdir(), "set_prism_rendery")
SID, BRON = Z.ZESTAW_ID, B.BRON
RASY_V3 = ("czlowiek", "polbog", "goblin", "elf", "mroczny_elf", "ork", "demon")
AKTOR, SPOCZYNEK, ATAK = "kot_mag", ("idle", 0), ("atak", 9)
BUDZET = {"prism_helm": {"*": 8300}, "prism_zbroja": {"*": 8300}, "prism_rekawice": {"*": 3500}, "prism_buty": {"*": 3500},
          "prism_pas": {"*": 4500}, BRON: {"*": 7000}}


def przygotuj():
    """Rejestracja setu w potokach i przekierowanie ich wyników do wynik/set_prism (tylko w tym procesie)."""
    os.makedirs(MODELE, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    ZG._dolacz()
    ZG.ZESTAWY[SID] = Z.zestaw
    ZG.ZESTAWY[BRON] = Z.zestaw                      # bron_w_zbroi.py szuka zbroi po id broni
    from swiat.postacie import bronie_gladkie_unique as U
    BG.WYNIK = LG.WYNIK = ZG.WYNIK = U.WYNIK = MODELE
    ZG.CACHE, LG.CACHE = CACHE, CACHE
    ZG.SKRYPT = os.path.join(TU, "set_prism_blender.py")
    SL.SID, SL.MODELE, SL.CACHE, SL.WYNIK = SID, MODELE, CACHE, WYNIK      # funkcje set_lionheart.py czytają globale modułu
    B.zarejestruj(os.path.join(CACHE, "ikony"))


def _przedmioty():
    return [ZG._uzupelnij(p) for p in ZG.opis_zestawu(SID)["przedmioty"]]


def _kostur(p):
    """Kostur w łapie postaci p: chwyt „drzewce” z chwyty.py, ten sam co dzisiejsze kostury w grze."""
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, razy_wektor
    zz, ps, rr = BG.korekta(BRON)
    glb = os.path.join(MODELE, BRON + ".glb")
    if not os.path.isfile(glb):
        return []
    kosc, R, t = p._ramka_zaczepu(zz)
    v = razy_wektor(R, ps)
    return [{"glb": glb, "kosc": kosc, "R0": [list(q) for q in mnoz(R, macierz_obrotu(*rr))], "t0": [t[i] + v[i] for i in range(3)]}]


def koty(tylko=None):
    from swiat.postacie import pula_wojownika_stroje as PS
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    prz = _przedmioty()
    wpisy = [{"uszy": p.get("uszy"), "ukrywa": p.get("ukrywa"), "zakrywa": p.get("zakrywa"), "bryly": []} for p in prz]
    zbroje = [{"glb": os.path.join(MODELE, p["id"] + ".glb"), "siatki": p["siatki"]} for p in prz]
    with tempfile.TemporaryDirectory(prefix="prism_koty_") as tmp:
        lista = []
        for rasa, ujecia in (("czlowiek", (("przod",) + SPOCZYNEK + ((0.30, 0.14, 1.0),), ("bok",) + SPOCZYNEK + ((1.0, 0.14, 0.12),),
                                           ("tyl",) + SPOCZYNEK + ((-0.3, 0.24, -1.0),), ("atak",) + ATAK + ((-0.85, 0.55, 0.25),))),):
            if tylko and rasa not in tylko:
                continue
            p = PS.postac_w_stroju(rasa, wpisy, "komplet_" + rasa, "Kot w komplecie")
            mam = {k.nazwa for k in p.klipy}
            p.klipy = list(p.klipy) + [copy.deepcopy(k) for k in BG.aktor(AKTOR).klipy if k.nazwa not in mam]
            pak = os.path.join(tmp, "kot_%s.json" % rasa)
            zapisz_json(pakiet([p]), pak)
            for nazwa, klip, klatka, kier in ujecia:
                lista.append({"plik_pakietu": pak, "id_modelu": p.id, "zbroje": zbroje, "przedmioty": _kostur(p), "tmp": tmp, "klip": klip,
                              "klatka": klatka, "kierunek": kier, "rozmiar": 900, "wyj": os.path.join(CACHE, "komplet_%s_%s.jpg" % (rasa, nazwa))})
        ZG._blender({"wyj": MODELE, "tmp": tmp, "koty": lista}, tmp)


def obraz_v3(rasy=("czlowiek", "goblin", "demon", "polbog")):
    """Blender: cały set na nowych kotach, 3/4 i tył → prism_nowe_koty.jpg."""
    from PIL import Image, ImageDraw
    from swiat.postacie import koty_ras_v3 as K, koty_ras_v3_rasy as R
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    prz = _przedmioty()
    os.makedirs(K.CACHE, exist_ok=True)
    N, kafle = 540, []
    for rasa in rasy:
        if rasa != "elf":
            R.zaladuj(rasa)
        tmp, png, cialo = K._dane_ciala(rasa)
        p, pak = K._pakiet(rasa, tmp, nowy=True)
        mam = {k.nazwa for k in p.klipy}
        p.klipy = list(p.klipy) + [copy.deepcopy(k) for k in BG.aktor(AKTOR).klipy if k.nazwa not in mam]
        zapisz_json(pakiet([p]), pak)
        koty_ = [{"nowy": True, "tmp": tmp, "klip": SPOCZYNEK[0], "klatka": 0, "kierunek": K.KADRY[kadr], "rozmiar": N, "probki": 16,
                  "wyj": os.path.join(K.CACHE, "prism_v3_%s_%s.png" % (rasa, kadr)), "blisko": False, "plik_pakietu": pak, "id_modelu": p.id,
                  "zbroje": [{"glb": os.path.join(MODELE, q["id"] + ".glb"), "siatki": q["siatki"]} for q in prz],
                  "ukrywa": [w for q in prz for w in (q.get("ukrywa") or ())],
                  "zakrywa": sorted({w for q in prz for w in (q.get("zakrywa") or ())}),
                  "uszy": next((q["uszy"] for q in prz if q.get("uszy")), None), "przedmioty": _kostur(p), "margines": 1.1}
                 for kadr in ("34", "tyl34")]
        K._blender({"wyj": K.CACHE, "tmp": tmp, "cialo": cialo, "tekstura": png, "koty": koty_, "glb": os.path.join(tmp, "x.glb")}, tmp)
        kafle.append((K.RASY[rasa]["nazwa"], [k["wyj"] for k in koty_]))
    im = Image.new("RGB", (N * len(kafle), 2 * N + 50), "#201a2c")
    d = ImageDraw.Draw(im)
    for i, (nazwa, pl) in enumerate(kafle):
        d.text((N * i + 16, 8), nazwa, font=SL._czcionka(28), fill="#9ff2ff")
        for j, w in enumerate(pl):
            im.paste(Image.open(w).convert("RGB").resize((N, N), Image.LANCZOS), (N * i, 50 + N * j))
    im.save(os.path.join(WYNIK, "prism_nowe_koty.jpg"), quality=88)


# =========================================================================== PLANSZE
CZESCI = [("PrismWeapon", BRON, "Pryzmatyczny Kostur", ("przod", "trzy_czwarte")), ("PrismHelmet", "prism_helm", "Kapelusz z Koroną Pryzmatu", ("czesc", "tyl")),
          ("PrismChest", "prism_zbroja", "Szata z Pryzmatycznej Przędzy", ("czesc", "tyl")),
          ("PrismGloves", "prism_rekawice", "Rękawiczki z Odłamków Światła", ("czesc", "tyl")),
          ("PrismBelt", "prism_pas", "Pas z Tęczowym Rdzeniem", ("czesc", "tyl")), ("PrismBoots", "prism_buty", "Kryształowe Buty", ("czesc", "tyl"))]


def _wklej(im, sc, x, y, w, h, tlo):
    from PIL import Image, ImageDraw
    ImageDraw.Draw(im).rectangle((x + 3, y + 3, x + w - 3, y + h - 3), fill=tlo)
    if not os.path.isfile(sc):
        return
    o = Image.open(sc).convert("RGBA")
    if o.getchannel("A").getbbox():
        o = o.crop(o.getchannel("A").getbbox())
    s = min((w - 16) / o.width, (h - 16) / o.height)
    o = o.resize((max(1, round(o.width * s)), max(1, round(o.height * s))), Image.LANCZOS)
    im.paste(o, (x + (w - o.width) // 2, y + (h - o.height) // 2), o)


def _ikona(n):
    return os.path.join(REPO, "assets", "processed", "SklepPremium", n + ".png")


def przeglad():
    """Robocza plansza rundy: ikona, przód i tył każdej części w dwóch kolumnach, obok koty."""
    from PIL import Image
    K = 300
    im = Image.new("RGB", (6 * K, 3 * K + 2 * K), (32, 27, 46))
    for i, (ikona, id_, _n, widoki) in enumerate(CZESCI):
        x, y = (i % 2) * 3 * K, (i // 2) * K
        _wklej(im, _ikona(ikona), x, y, K, K, (232, 228, 240))
        for j, n in enumerate(widoki):
            _wklej(im, os.path.join(CACHE, "%s_%s.png" % (id_, n)), x + (j + 1) * K, y, K, K, (168, 176, 196))
    for i, n in enumerate(("przod", "tyl", "atak")):
        sc = os.path.join(CACHE, "komplet_czlowiek_%s.jpg" % n)
        if os.path.isfile(sc):
            im.paste(Image.open(sc).convert("RGB").resize((2 * K - 4, 2 * K - 4), Image.LANCZOS), (i * 2 * K, 3 * K + 2))
    wyj = os.path.join(CACHE, "przeglad.jpg")
    im.save(wyj, quality=90)
    print(wyj)


def plansza():
    """1080 px: przy każdej części ikona | model 3/4 | model z tyłu; kot w komplecie (przód, bok, tył, atak), rasy."""
    from PIL import Image, ImageDraw
    cz_ = SL._czcionka
    W, K, NAG = 1080, 360, 44
    rasy = os.path.join(WYNIK, "prism_nowe_koty.jpg")
    R = Image.open(rasy).convert("RGB") if os.path.isfile(rasy) else None
    if R:
        R = R.resize((W, round(R.height * W / R.width)), Image.LANCZOS)
    H = 110 + len(CZESCI) * (K + NAG) + 70 + W + W // 3 + 16 + (60 + R.height if R else 0)
    im = Image.new("RGB", (W, H), (32, 27, 46))
    d = ImageDraw.Draw(im)
    d.text((20, 14), "Prism Archmage (Mag) — modele 3D do oceny", font=cz_(40), fill=(159, 242, 255))
    d.text((20, 68), "od lewej: ikona · model · model z drugiej strony   (nic nie jest w grze)", font=cz_(26, False), fill=(205, 196, 225))
    y = 110
    for ikona, id_, nazwa, widoki in CZESCI:
        d.text((16, y + 4), nazwa, font=cz_(30), fill=(255, 255, 255))
        y += NAG
        _wklej(im, _ikona(ikona), 0, y, K, K, (232, 228, 240))
        for i, n in enumerate(widoki):
            _wklej(im, os.path.join(CACHE, "%s_%s.png" % (id_, n)), (i + 1) * K, y, K, K, (168, 176, 196))
        y += K
    d.text((16, y + 18), "Cały set na kocie: przód, bok, tył, atak kosturem", font=cz_(32), fill=(159, 242, 255))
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
        d.text((16, y + 12), "Nowe koty ras: 3/4 i tył", font=cz_(32), fill=(159, 242, 255))
        im.paste(R, (0, y + 60))
    wyj = os.path.join(WYNIK, "prism_plansza.jpg")
    im.save(wyj, quality=90)
    print(wyj, im.size, "%.1f MB" % (os.path.getsize(wyj) / 1e6))


# =========================================================================== KONTROLE
def siatki():
    """Gotowe GLB: otwarte i potrójne krawędzie, ściany zerowe, normalne przeciwne do ściany, składowe nawinięte do środka, budżet."""
    import numpy as np
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from swiat.postacie.bronie_v3 import czytaj_glb
    zle = 0
    for id_ in [p["id"] for p in _przedmioty()] + [BRON]:
        j, dane = czytaj_glb(os.path.join(MODELE, id_ + ".glb"))

        def pole_(nr, typ, k, j=j, dane=dane):
            a = j["accessors"][nr]
            o = j["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
            return np.frombuffer(bytes(dane), typ, a["count"] * {"SCALAR": 1, "VEC3": 3}[a["type"]], o).reshape(-1, k)
        razem = 0
        for m_ in j["meshes"]:
            n, pr = m_["name"], m_["primitives"][0]
            v, nn = pole_(pr["attributes"]["POSITION"], "<f4", 3).astype(float), pole_(pr["attributes"]["NORMAL"], "<f4", 3).astype(float)
            f = pole_(pr["indices"], {5123: "<u2", 5125: "<u4"}[j["accessors"][pr["indices"]]["componentType"]], 3).astype(int)
            razem += len(f)
            _u, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True)
            q = inv.reshape(-1)[f]
            zero = int(((q[:, 0] == q[:, 1]) | (q[:, 1] == q[:, 2]) | (q[:, 0] == q[:, 2])).sum())
            q = q[(q[:, 0] != q[:, 1]) & (q[:, 1] != q[:, 2]) & (q[:, 0] != q[:, 2])]
            kr = np.sort(np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 0]]]), axis=1)
            _k, ile = np.unique(kr, axis=0, return_counts=True)
            fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
            pole = np.linalg.norm(fn, axis=1)
            vn = nn[f].mean(axis=1)
            odwr = int(((fn * vn).sum(axis=1) < -0.2 * pole * np.linalg.norm(vn, axis=1))[pole > 1e-7].sum())
            kto = connected_components(coo_matrix((np.ones(len(kr)), (kr[:, 0], kr[:, 1])), shape=(len(_u), len(_u))), directed=False)[1][q[:, 0]]
            a, b, c = _u[q[:, 0]], _u[q[:, 1]], _u[q[:, 2]]
            sr = np.array([_u[q[kto == s]].reshape(-1, 3).mean(axis=0) for s in range(kto.max() + 1) if (kto == s).any()])
            nr_ = np.unique(kto, return_inverse=True)[1]
            obj = np.bincount(nr_, (np.cross(a - sr[nr_], b - sr[nr_]) * (c - sr[nr_])).sum(axis=1) / 6.0)
            wn = int((obj < -1e-7).sum())                                 # bryła nawinięta do środka
            otw, pot = int((ile == 1).sum()), int((ile > 2).sum())
            zle += otw + odwr + wn
            print("  %-14s %-15s tr %5d  otwarte %d  potrójne %d  zerowe %d  normalne przeciwne %d  wywinięte bryły %d  x[%.2f %.2f] y[%.2f %.2f] z[%.2f %.2f]" % (
                (id_, n, len(f), otw, pot, zero, odwr, wn) + tuple(np.column_stack([v.min(0), v.max(0)]).ravel())))
        b = BUDZET[id_]["*"]
        print("%-14s razem %d / %d %s" % (id_, razem, b, "OK" if razem <= b else "PONAD BUDŻET"))
    print("błędów siatek:", zle)


def walka(rasy=None):
    """Zbroja (bez części ruchomych — te liczy kontrola) w klipach walki Maga: o ile klocek innej kości wchodzi w siatkę głębiej
    niż w spoczynku i niż w gołe ciało."""
    import numpy as np
    from swiat.postacie import pula_wojownika_stroje as S, bron_w_zbroi as BZ
    prz = _przedmioty()
    pw = [O for p in prz for O in ZG.powloki(p)]
    ruchome = {n for p in prz for n, o in p["siatki"].items() if o.get("ruch")}
    pw = [O for O in pw if O.nazwa.split("/")[-1] not in ruchome]
    sr = {k: np.array(v, float) for k, v in ZG.srodki().items()}
    nazwy = BZ.klipy_walki("mag", "kostur")
    klipy = [k for k in BG.aktor(AKTOR).klipy if k.nazwa in nazwy]
    print("klipy:", [k.nazwa for k in klipy])
    zakryte = {k for p in prz for k in (p.get("zakrywa") or ())}
    wynik = {}
    for rasa in (rasy or S.RASY):
        p, bryly, _s = S.scena(rasa, [])
        W0 = S.KM._fk(p, {})
        rdzen = S._rdzen(bryly)
        cialo = [(b["kosc"], b["n"], S._swiat(W0, b["kosc"], S._punkty(b))) for b in bryly
                 if b["kosc"] not in zakryte and b["kosc"] not in ("LeftEar", "RightEar")
                 and not b["n"].startswith(("Was", "Wlosy", "Warkocz", "Kosmyk", "Grzywka", "Kok", "Pasmo"))]

        def gl(W):
            g = {}
            for O in pw:
                R, t = [np.asarray(v, float) for v in W[O.kosc]]
                c = R @ (sr[O.kosc] - np.asarray(W0[O.kosc][1], float)) + t
                for k, _n, Q0 in cialo:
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
    """Nowe koty (koty_ras_v3*, tylko odczyt): przebicia przez zbroję, ruch gorszy niż dzisiejszy kot, odsłonięcia, kostur."""
    from swiat.postacie import koty_ras_v3 as K, koty_ras_v3_rasy as R
    glb = os.path.join(MODELE, BRON + ".glb")
    for rasa in rasy:
        if rasa != "elf":
            R.zaladuj(rasa)
        _z, przeb, gorzej, ile, odslania = K._zbroja((rasa, SID, 5))
        print("%s: powłok %d" % (rasa, ile))
        print("   przebicia w spoczynku:", len(przeb), sorted(przeb, key=lambda q: -q[2])[:10] or "brak")
        print("   ruch gorzej niż dzisiejszy kot (>0,03):", len(gorzej), gorzej[:6] or "brak")
        print("   odsłonięcia:", len(odslania), sorted(odslania, key=lambda q: -q[2])[:5] or "brak")
        w = {"przebicia": przeb, "gorzej": gorzej, "odslania": odslania, "powlok": ile}
        if os.path.isfile(glb):
            zz, pos, rot = BG.korekta(BRON)
            b = K._bron((rasa, {"id": BRON, "klasa": "mag", "rodzaj": "kostur", "kot": {"zaczep": zz, "pos": pos, "rot": rot}}, glb, 3))
            print("   kostur: odstęp od (nowego kota, starego kota) = (%s, %s), klatka %s" % (b[1], b[2], b[3]))
            w["kostur"] = list(b[1:4])
        SL._tr("v3_%s.json" % rasa, w)


def chwyt():
    from swiat.postacie import bron_w_zbroi as BZ
    s = BZ.Scena(BRON, "bron")
    BZ.wypisz(s, s.obecne(), 12)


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
        koty(arg)
    elif co == "obraz-v3":
        obraz_v3(*([arg] if arg else []))
    elif co == "plansza":
        plansza()
    elif co == "przeglad":
        przeglad()
    elif co == "siatki":
        siatki()
    elif co == "kontrola":
        ZG.kontrola(SID, klipy="--bez-klipow" not in argv)
    elif co == "walka":
        walka(arg)
    elif co == "chwyt":
        chwyt()
    elif co == "v3":
        koty_v3(arg or list(RASY_V3))
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
