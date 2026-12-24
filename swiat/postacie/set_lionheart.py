#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SET LIONHEART (legenda Wojownika za Robuxy, D-333) — budowa, kontrole i plansza. Status: propozycja; nic nie jest
wgrywane ani wstawiane. Wyniki: swiat/postacie/wynik/set_lionheart/ (modele/ — GLB w układzie potoków gładkich).

    python -B swiat/postacie/set_lionheart.py zbroja            # Blender: 5 części zbroi
    python -B swiat/postacie/set_lionheart.py bron              # Blender: miecz + kontrola chwytu w klipach
    python -B swiat/postacie/set_lionheart.py tarcza            # Blender: tarcza + kontrola z mieczem w klipach
    python -B swiat/postacie/set_lionheart.py koty              # Blender: kot w komplecie (człowiek i elf)
    python -B swiat/postacie/set_lionheart.py plansza           # plansza dla człowieka (bez Blendera)
    python -B swiat/postacie/set_lionheart.py kontrola [--bez-klipow]   # zbroja: 7 ras (bez Blendera)
    python -B swiat/postacie/set_lionheart.py walka             # peleryna i grzywa w klipach walki Wojownika
    python -B swiat/postacie/set_lionheart.py obraz-v3 [rasa,…]  # Blender: cały set na nowych kotach
    python -B swiat/postacie/set_lionheart.py chwyt bron|tarcza [--siatka …]   # broń i tarcza względem zbroi
    python -B swiat/postacie/set_lionheart.py v3 <rasa>         # zbroja, miecz i tarcza na nowym kocie rasy (tylko odczyt)
    python -B swiat/postacie/set_lionheart.py przenies [--zapisz]       # kopia do folderów potoku wdrożenia
    python -B swiat/postacie/set_lionheart.py roblox zbroja|bron plan|wgraj|wstaw [--studio <id>] [--nowa-wersja]
        # modele do gry prosto z wynik/set_lionheart/modele; zwykłe katalogi (kowal, kuźnia) o secie nie wiedzą —
        # dane przedmiotów daje sety_premium_sklep.py

Dla Kitsune i Prism: skopiuj ten plik i set_lionheart_zbroja / _bron, zmień id, nazwy ikon i bryły.
"""
import glob
import json
import os
import shutil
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
from swiat.postacie import bronie_gladkie_legendy as L  # noqa: E402
from swiat.postacie import bronie_gladkie_tarcze as TT  # noqa: E402
from swiat.postacie import tarcze_gra as TG  # noqa: E402
from swiat.postacie import set_lionheart_zbroja as Z  # noqa: E402
from swiat.postacie import set_lionheart_bron as B  # noqa: E402

WYNIK = os.path.join(TU, "wynik", "set_lionheart")
MODELE = os.path.join(WYNIK, "modele")
CACHE = os.path.join(tempfile.gettempdir(), "set_lionheart_rendery")
SID, BRON, TARCZA = Z.ZESTAW_ID, B.BRON, B.TARCZA
# chwyt z przeszukania (komendy `chwyt bron` / `chwyt tarcza`) — te same liczby ma tarcze_gra.py (katalog gry)
# lew zwrócony do przodu (−18°, −50°), a płyta odsunięta tak, by futrzany mankiet rękawicy jej nie przebijał
TARCZA_POCHYLENIE, TARCZA_PRZESUNIECIE = (-18.0, -50.0), (0.0, -0.33, 0.30)


def przygotuj():
    """Rejestracja setu w potokach i przekierowanie ich wyników do wynik/set_lionheart (tylko w tym procesie)."""
    os.makedirs(MODELE, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    ZG._dolacz()
    ZG.ZESTAWY[SID] = Z.zestaw
    ZG.ZESTAWY[BRON] = Z.zestaw                     # bron_w_zbroi.py szuka zbroi po id broni
    from swiat.postacie import bronie_gladkie_unique as U
    BG.WYNIK = L.WYNIK = TT.WYNIK = ZG.WYNIK = U.WYNIK = MODELE
    ZG.CACHE, L.CACHE, TT.CACHE = CACHE, CACHE, CACHE
    ZG.SKRYPT = KN.SKRYPT                           # zbroje_gladkie_blender + części „siatka” (płaty klaty)
    B.zarejestruj(os.path.join(CACHE, "ikony"))
    TG.POCHYLENIE_W_LAPIE[TARCZA] = TARCZA_POCHYLENIE
    TG.PRZESUNIECIE[TARCZA] = TARCZA_PRZESUNIECIE


def _tr(plik, dane):
    with open(os.path.join(MODELE, plik), "w", encoding="utf-8", newline="\n") as f:
        json.dump(dane, f, ensure_ascii=False, indent=1)


def zbroja(tylko=None):
    z = ZG.opis_zestawu(SID)
    prz = [ZG._uzupelnij(p) for p in z["przedmioty"]]
    if tylko:
        prz = [p for p in prz if p["rzecz"] in tylko]
    with tempfile.TemporaryDirectory(prefix="lionheart_") as tmp:
        ZG._blender({"wyj": MODELE, "tmp": tmp, "zbroje": [{k: v for k, v in p.items() if k != "efekty"} for p in prz]},
                    tmp)
        with open(os.path.join(tmp, "zbroje_wynik.json"), encoding="utf-8") as f:
            wynik = json.load(f)
        for p in prz:
            for n in ("czesc", "tyl"):
                shutil.copyfile(os.path.join(tmp, "%s_%s.png" % (p["id"], n)),
                                os.path.join(CACHE, "%s_%s.png" % (p["id"], n)))
            _tr(p["id"] + "_efekty.json", p["efekty"])
    sc = os.path.join(MODELE, SID + "_trojkaty.json")
    tr = {}
    if os.path.isfile(sc):
        with open(sc, encoding="utf-8") as f:
            tr = json.load(f)
    tr.update({i: w["trojkaty"] for i, w in wynik.items()})
    _tr(SID + "_trojkaty.json", tr)
    for i, t in tr.items():
        print(i, sum(t.values()), t)


def koty():
    """Kot w komplecie (wzór kot_w_komplecie.py): zbroja + miecz + tarcza z chwytem takim jak w grze."""
    import copy
    from swiat.postacie import pula_wojownika_stroje as PS
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, pakiet, razy_wektor, zapisz_json
    z = ZG.opis_zestawu(SID)
    prz = [ZG._uzupelnij(p) for p in z["przedmioty"]]
    wpisy = [{"uszy": p.get("uszy"), "ukrywa": p.get("ukrywa"), "zakrywa": p.get("zakrywa"), "bryly": []} for p in prz]
    zbroje = [{"glb": os.path.join(MODELE, p["id"] + ".glb"), "siatki": p["siatki"]} for p in prz]
    zacz, pos, rot = BG.korekta(BRON)
    lapy_opis = [(BRON, zacz, pos, rot)]
    TT.zarejestruj()
    zt, pt, rt = BG.korekta(TARCZA)
    pos2, rot2 = TG.kot_tarczy(pt, rt, TARCZA)
    lapy_opis.append((TARCZA, zt, pos2, rot2))
    with tempfile.TemporaryDirectory(prefix="lionheart_koty_") as tmp:
        lista = []
        for rasa, ujecia in (("czlowiek", (("przod", "idle_miecz", 0, (0.36, 0.14, 1.0)),
                                           ("tyl", "idle_miecz", 0, (0.55, 0.24, -1.0)),
                                           ("cios", "atak", 10, (-0.5, 0.16, 1.0)))),
                             ("elf", (("przod", "idle_miecz", 0, (0.36, 0.14, 1.0)),
                                      ("bok", "idle_miecz", 0, (-1.0, 0.14, 0.3))))):
            p = PS.postac_w_stroju(rasa, wpisy, "komplet_" + rasa, "Kot w komplecie")
            mam = {k.nazwa for k in p.klipy}
            p.klipy = list(p.klipy) + [copy.deepcopy(k) for k in BG.aktor("kot_wojownik").klipy if k.nazwa not in mam]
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


def _czcionka(r, gruba=True):
    from PIL import ImageFont
    return ImageFont.truetype(r"C:\Windows\Fonts\%s" % ("segoeuib.ttf" if gruba else "segoeui.ttf"), r)


def plansza():
    """1080 px (telefon): przy każdej części ikona | model 3/4 | model z tyłu; na dole kot w pełnym secie."""
    from PIL import Image, ImageDraw
    W, K, NAG = 1080, 360, 44
    czesci = (("LionheartWeapon", BRON, "Ostrze Lwiego Serca", ("trzy_czwarte", "bok")),
              ("LionheartOffHand", TARCZA, "Rycząca Tarcza", ("trzy_czwarte", "tyl")),
              ("LionheartHelmet", "lionheart_helm", "Hełm z Lwią Grzywą", ("czesc", "tyl")),
              ("LionheartChest", "lionheart_zbroja", "Królewska Lwia Zbroja", ("czesc", "tyl")),
              ("LionheartGloves", "lionheart_rekawice", "Rękawice Złotych Pazurów", ("czesc", "tyl")),
              ("LionheartBelt", "lionheart_pas", "Pas Lwiego Stada", ("czesc", "tyl")),
              ("LionheartBoots", "lionheart_buty", "Nagolenniki Lwich Łap", ("czesc", "tyl")))
    H = 110 + len(czesci) * (K + NAG) + 70 + W + W // 2 + 10
    im = Image.new("RGB", (W, H), (32, 27, 46))
    d = ImageDraw.Draw(im)
    d.text((20, 14), "Lwie Serce (Lionheart) — modele 3D do oceny", font=_czcionka(40), fill=(255, 210, 90))
    d.text((20, 68), "od lewej: ikona · model 3/4 · model z tyłu   (nic nie jest jeszcze w grze)",
           font=_czcionka(26, False), fill=(205, 196, 225))

    def wklej(sc, x, y, w, h, tlo=None, przytnij=True):
        o = Image.open(sc).convert("RGBA")
        if przytnij and o.getbbox():
            o = o.crop(o.getchannel("A").getbbox())
        o.thumbnail((w - 16, h - 16), Image.LANCZOS)
        if tlo:
            d.rectangle((x + 3, y + 3, x + w - 3, y + h - 3), fill=tlo)
        im.paste(o, (x + (w - o.width) // 2, y + (h - o.height) // 2), o)
    y = 110
    for ikona, id_, nazwa, widoki in czesci:
        d.text((16, y + 4), nazwa, font=_czcionka(30), fill=(255, 255, 255))
        y += NAG
        wklej(os.path.join(REPO, "assets", "processed", "SklepPremium", ikona + ".png"), 0, y, K, K, (232, 228, 240))
        for i, n in enumerate(widoki):
            wklej(os.path.join(CACHE, "%s_%s.png" % (id_, n)), (i + 1) * K, y, K, K, (168, 176, 196))
        y += K
    d.text((16, y + 18), "Cały set na kocie: przód, tył, cios", font=_czcionka(32), fill=(255, 210, 90))
    y += 70
    im.paste(Image.open(os.path.join(CACHE, "komplet_czlowiek_przod.jpg")).convert("RGB").resize((W, W), Image.LANCZOS),
             (0, y))
    y += W + 10
    for i, n in enumerate(("tyl", "cios")):
        sc = os.path.join(CACHE, "komplet_czlowiek_%s.jpg" % n)
        im.paste(Image.open(sc).convert("RGB").resize((W // 2 - 4, W // 2 - 4), Image.LANCZOS), (i * (W // 2 + 4), y))
    wyj = os.path.join(WYNIK, "lionheart_plansza.jpg")
    im.save(wyj, quality=90)
    print(wyj, im.size, "%.1f MB" % (os.path.getsize(wyj) / 1e6))


def walka():
    """Peleryna, grzywa i reszta zbroi względem ciała w klipach walki Wojownika (człowiek i ork): o ile klocek innej
    kości wchodzi w siatkę głębiej niż w spoczynku."""
    import numpy as np
    from swiat.postacie import pula_wojownika_stroje as S, bron_w_zbroi as BZ
    z = ZG.opis_zestawu(SID)
    prz = [ZG._uzupelnij(p) for p in z["przedmioty"]]
    pw = [O for p in prz for O in ZG.powloki(p) if any(n in O.nazwa for n in ("Peleryna", "Helm", "Klata"))]
    sr = {k: np.array(v, float) for k, v in ZG.srodki().items()}
    nazwy = BZ.klipy_walki("wojownik", "miecz")
    klipy = [k for k in BG.aktor("kot_wojownik").klipy if k.nazwa in nazwy]
    zakryte = {k for p in prz for k in (p.get("zakrywa") or ())}
    for rasa in ("czlowiek", "ork"):
        p, bryly, _s = S.scena(rasa, [])
        W0 = S.KM._fk(p, {})
        cialo = [(b["kosc"], b["n"], S._swiat(W0, b["kosc"], S._punkty(b))) for b in bryly
                 if b["kosc"] not in zakryte and b["kosc"] not in ("LeftEar", "RightEar")
                 and not b["n"].startswith(("Was", "Wlosy", "Warkocz", "Kosmyk", "Grzywka", "Kok", "Pasmo"))]

        def gl(W):
            g = {}
            for O in pw:
                R, t = [np.asarray(v, float) for v in W[O.kosc]]
                c = R @ (sr[O.kosc] - np.asarray(W0[O.kosc][1], float)) + t
                for k, n, Q0 in cialo:
                    if (k == O.kosc) or (O.kosc == "Head" and k == "Head"):
                        continue
                    R0, t0, R1, t1 = (np.asarray(v, float) for v in (W0[k][0], W0[k][1], W[k][0], W[k][1]))
                    q = ((Q0 - t0) @ R0 @ R1.T + t1 - c) @ R
                    q = q[np.linalg.norm(q, axis=1) < O.promien + 0.02]
                    if len(q):
                        x = float(O.glebokosc(q, potwierdz=True).max())
                        if x > 0:
                            g[(O.nazwa.split("/")[-1], k)] = max(x, g.get((O.nazwa.split("/")[-1], k), 0))
            return g
        g0, naj = gl(W0), {}
        for kl in klipy:
            for f in range(0, kl.dlugosc + 1, 4):
                for key, x in gl(S.KM._fk(p, S.KM._poza_klatki(p, kl, f))).items():
                    nad = x - g0.get(key, 0.0)
                    if nad > naj.get(key, (0.06, ""))[0]:
                        naj[key] = (round(nad, 3), "%s:%d" % (kl.nazwa, f))
        print(rasa, "klipy", [k.nazwa for k in klipy])
        print("   ponad spoczynek > 0,06:", sorted(((v[0], k[0], k[1], v[1]) for k, v in naj.items()), reverse=True)[:10])


def koty_v3(rasa="elf"):
    """Nowe koty (koty_ras_v3*, tylko odczyt; od 24.12.2026 w Studio): przebicia przez zbroję i odstęp miecza i tarczy w klipach walki."""
    from swiat.postacie import koty_ras_v3 as K, koty_ras_v3_rasy as R
    R.zaladuj(rasa)
    _z, przeb, gorzej, ile, odslania = K._zbroja((rasa, SID, 5))
    print("%s: powłok %d" % (rasa, ile))
    print("   przebicia w spoczynku:", przeb or "brak")
    print("   ruch gorzej niż dzisiejszy kot (>0,03):", gorzej[:8] or "brak")
    print("   odsłonięcia:", odslania[:8] or "brak")
    TT.zarejestruj()
    zt, pt, rt = BG.korekta(TARCZA)
    pos, rot = TG.kot_tarczy(pt, rt, TARCZA)
    for wpis, ident in (({"id": BRON, "klasa": "wojownik", "rodzaj": "miecz"}, BRON),
                        ({"id": TARCZA, "klasa": "wojownik", "rodzaj": "tarcza",
                          "kot": {"zaczep": zt, "pos": pos, "rot": rot}}, TARCZA)):
        w = K._bron((rasa, wpis, os.path.join(MODELE, ident + ".glb"), 3))
        print("   %s: odstęp od (nowego kota, starego kota) = (%s, %s), klatka %s" % (ident, w[1], w[2], w[3]))


def obraz_v3(rasy=("czlowiek", "elf", "ork", "polbog")):
    """Blender: cały set (zbroja, miecz, tarcza) na nowych kotach, przód i tył → lionheart_nowe_koty.jpg."""
    import copy
    from PIL import Image, ImageDraw
    from swiat.postacie import koty_ras_v3 as K, koty_ras_v3_rasy as R
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, pakiet, razy_wektor, zapisz_json
    TT.zarejestruj()
    zt, pt, rt = BG.korekta(TARCZA)
    lapy = ((BRON,) + tuple(BG.korekta(BRON)), (TARCZA, zt) + tuple(TG.kot_tarczy(pt, rt, TARCZA)))
    prz = [ZG._uzupelnij(q) for q in ZG.opis_zestawu(SID)["przedmioty"]]
    os.makedirs(K.CACHE, exist_ok=True)
    N, kafle = 540, []
    for rasa in rasy:
        R.zaladuj(rasa)
        tmp, png, cialo = K._dane_ciala(rasa)
        p, pak = K._pakiet(rasa, tmp, nowy=True)
        mam = {k.nazwa for k in p.klipy}
        p.klipy = list(p.klipy) + [copy.deepcopy(k) for k in BG.aktor("kot_wojownik").klipy if k.nazwa not in mam]
        zapisz_json(pakiet([p]), pak)
        rzeczy = []
        for ident, zz, ps, rr in lapy:
            kosc, Rk, t = p._ramka_zaczepu(zz)
            v = razy_wektor(Rk, ps)
            rzeczy.append({"glb": os.path.join(MODELE, ident + ".glb"), "kosc": kosc, "t0": [t[i] + v[i] for i in range(3)],
                           "R0": [list(q) for q in mnoz(Rk, macierz_obrotu(*rr))]})
        koty = [{"nowy": True, "tmp": tmp, "klip": "idle_miecz", "klatka": 0, "kierunek": K.KADRY[kadr], "rozmiar": N, "probki": 16,
                 "wyj": os.path.join(K.CACHE, "lionheart_v3_%s_%s.png" % (rasa, kadr)), "blisko": False, "plik_pakietu": pak, "id_modelu": p.id,
                 "zbroje": [{"glb": os.path.join(MODELE, q["id"] + ".glb"), "siatki": q["siatki"]} for q in prz],
                 "ukrywa": [w for q in prz for w in (q.get("ukrywa") or ())],
                 "zakrywa": sorted({w for q in prz for w in (q.get("zakrywa") or ())}),
                 "uszy": next((q["uszy"] for q in prz if q.get("uszy")), None), "przedmioty": rzeczy, "margines": 1.1} for kadr in ("34", "tyl34")]
        K._blender({"wyj": K.CACHE, "tmp": tmp, "cialo": cialo, "tekstura": png, "koty": koty, "glb": os.path.join(tmp, "x.glb")}, tmp)
        kafle.append((K.RASY[rasa]["nazwa"], [k["wyj"] for k in koty]))
    im = Image.new("RGB", (N * len(kafle), 2 * N + 50), "#201a2c")
    d = ImageDraw.Draw(im)
    for i, (nazwa, pl) in enumerate(kafle):
        d.text((N * i + 16, 8), nazwa, font=_czcionka(28), fill="#ffd45e")
        for j, w in enumerate(pl):
            im.paste(Image.open(w).convert("RGB").resize((N, N), Image.LANCZOS), (N * i, 50 + N * j))
    im.save(os.path.join(WYNIK, "lionheart_nowe_koty.jpg"), quality=88)


def chwyt(argv):
    from swiat.postacie import bron_w_zbroi as BZ
    co = argv[0]
    s = BZ.Scena(BRON, co)
    if co == "tarcza":
        TG.POCHYLENIE_W_LAPIE[TARCZA], TG.PRZESUNIECIE[TARCZA] = TARCZA_POCHYLENIE, TARCZA_PRZESUNIECIE
    if "--siatka" in argv:
        g = argv[argv.index("--siatka") + 1]
        for x in BZ.szukaj(s, [[float(v) for v in q.split(",")] for q in g.split(";")], 8, 0.05)[:2]:
            BZ.wypisz(s, x[1], 6)
    else:
        BZ.wypisz(s, s.obecne(), 8)


def przenies(zapisz):
    """Kopia modeli do folderów potoków wdrożenia (po zgodzie Pawła). Bez --zapisz tylko lista."""
    zbr = os.path.join(TU, "wynik", "zbroje_gladkie")
    bro = os.path.join(TU, "wynik", "bronie_gladkie")
    for sc in sorted(glob.glob(os.path.join(MODELE, "*"))):
        n = os.path.basename(sc)
        if not n.startswith(("lionheart_", SID)):
            continue
        cel = os.path.join(bro if n.startswith((BRON, TARCZA)) else zbr, n)
        print(n, "->", os.path.relpath(cel, REPO), "(już jest)" if os.path.exists(cel) else "")
        if zapisz:
            (shutil.copytree(sc, cel, dirs_exist_ok=True) if os.path.isdir(sc) else shutil.copyfile(sc, cel))


def roblox(argv):
    """Wgranie i wstawienie setu tymi samymi narzędziami co reszta przedmiotów (zbroje_gladkie_roblox, bronie_klas_roblox).
    Broń i tarczę podajemy narzędziu tylko w tym procesie, dlatego nie trafiają do puli kowala, kuźni ani łupu."""
    grupa, co, reszta = argv[0], argv[1], argv[2:]
    if grupa == "zbroja":
        from swiat.postacie import zbroje_gladkie_roblox as ZR
        sys.argv = ["zbroje_gladkie_roblox.py", co, SID] + reszta
        ZR.main()
        return
    from swiat.postacie import bronie_gladkie_unique as U
    from swiat.postacie import bronie_klas_roblox as BKR
    from swiat.postacie import sety_premium_sklep as SP
    kat = {b["id"]: b for b in SP.wpisy()[1]}

    def dane(plik):
        with open(os.path.join(MODELE, plik), encoding="utf-8") as f:
            return json.load(f)

    def numer(i):
        return kat[i]["ikona_roblox"].replace("rbxassetid://", "")

    def bronie_do_gry(tylko=None):
        d, b = dane(BRON + "_efekty.json"), kat[BRON]
        d["gra"] = {"w_grze": True, "klasa": b["klasa"], "chwyt": b["chwyt"], "rodzaj": b["rodzaj"], "glowna": BRON,
                    "kot": b["kot"], "kraina": b["kraina"], "ikona_roblox": numer(BRON)}
        return [{"id": BRON, "nazwa": b["nazwa"], "glb": os.path.join(MODELE, BRON + ".glb"), "efekty": None, "dane": d}]

    def tarcze_do_gry(tylko=None):
        b = kat[TARCZA]
        return [{"id": TARCZA, "nazwa": b["nazwa"], "klasa": b["klasa"], "glb": os.path.join(MODELE, TARCZA + ".glb"),
                 "rzadkosc": b["rzadkosc"], "kraina": b["kraina"], "zestaw": b["set"], "kot": b["kot"],
                 "efekty": dane(TARCZA + "_efekty.json")}]

    stare = BKR.bronie

    def bronie(tylko=None):
        w = [x for x in stare(tylko) if x["id"] in (BRON, TARCZA)]
        for x in w:
            x["ikona"], x["zrodlo"] = numer(x["id"]), "swiat/postacie/set_lionheart.py (set za Robuxy, D-333)"
        return w
    U.bronie_do_gry, TG.tarcze_do_gry, BKR.bronie = bronie_do_gry, tarcze_do_gry, bronie
    sys.argv = ["bronie_klas_roblox.py", co, "--tylko", BRON + "," + TARCZA] + reszta
    BKR.main()


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    przygotuj()
    co = argv[0] if argv else ""
    if co == "zbroja":
        zbroja(argv[1].split(",") if len(argv) > 1 else None)
    elif co == "bron":
        L.main(["wszystko", "--tylko", BRON])
    elif co == "tarcza":
        TT.main(["wszystko", "--tylko", TARCZA])
    elif co == "koty":
        koty()
    elif co == "plansza":
        plansza()
    elif co == "kontrola":
        ZG.kontrola(SID, klipy="--bez-klipow" not in argv)
    elif co == "walka":
        walka()
    elif co == "v3":
        koty_v3(*argv[1:2])
    elif co == "obraz-v3":
        obraz_v3(*([argv[1].split(",")] if len(argv) > 1 else []))
    elif co == "chwyt":
        chwyt(argv[1:])
    elif co == "roblox":
        roblox(argv[1:])
    elif co == "przenies":
        przenies("--zapisz" in argv)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
