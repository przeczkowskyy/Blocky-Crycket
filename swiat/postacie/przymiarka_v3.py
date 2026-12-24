# -*- coding: utf-8 -*-
"""PRZYMIARKA V3 — wszystkie przedmioty z gry na jednym nowym kocie (polecenie Pawła 24.12.2026: „posprawdzaj wszystkie
przedmioty jakie mamy w grze na modelu jednym przykładowym, jak coś nie pasuje to przerób”). Nic nie wgrywa.

    python -B swiat/postacie/przymiarka_v3.py bronie-buduj <grupa>   # brakujące GLB broni i tarcz z ich modułów, bez renderów
    python -B swiat/postacie/przymiarka_v3.py grupy                  # nazwy grup
    python -B swiat/postacie/przymiarka_v3.py klaty [nr/ile]            # 44 klaty z gry (D-251, klaty_nowe_*.py) do katalogu przymiarki
    python -B swiat/postacie/przymiarka_v3.py rzeczy <id przedmiotu …>  # pojedyncze części od nowa do tego katalogu
    python -B swiat/postacie/przymiarka_v3.py zloz                      # reszta zestawów z wynik/zbroje_gladkie do tego katalogu
    python -B swiat/postacie/przymiarka_v3.py zbroje <rasa> [zestaw …]  # przebicia, prześwity, ruch: wszystkie zestawy z plikami
    python -B swiat/postacie/przymiarka_v3.py bronie <rasa>             # klipy walki + luz w łapie: wszystkie bronie i tarcze z gry
    python -B swiat/postacie/przymiarka_v3.py arkusz zbroje|bronie <rasa> [id …]   # Blender: %TEMP%/koty_ras_v3/arkusz_*.jpg
    python -B swiat/postacie/przymiarka_v3.py kolczany plan|wgraj|wstaw <studio_id>  # same kołczany do Roblox, łuki bez zmian (tylko po „tak”)
Zbroje buduje zbroje_gladkie.py buduj <zestaw> --bez-kota (bez klat: 44 klaty w grze są z klaty_nowe_*.py, a stare klaty
z zbroje_gladkie_*.py nie są już w grze). GLB nie wchodzą do repozytorium (.gitignore); przymiarka czyta je z katalogu GRA.
"""
import os
import runpy
import sys
import tempfile
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
sys.dont_write_bytecode = True
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# grupa → (moduł, argumenty jego własnego uruchomienia)
GRUPY = {"zwykle": None, "dzungla": None, "dzungla_mag": None,
         "legendy": ("bronie_gladkie_legendy", ["wszystko"]), "unique": ("bronie_gladkie_unique", ["wszystko"]),
         "unique_gory": ("bronie_gladkie_unique_gory", ["wszystko"]), "unique_gory_tarcza": ("bronie_gladkie_unique_gory", ["tarcza", "wszystko"]),
         "gory_kostury": ("bronie_gladkie_gory_kostury", ["wszystko"]), "gory_luki": ("bronie_gladkie_gory_luki", ["wszystko"]),
         "gory_wojownik": ("bronie_gladkie_gory_wojownik", ["wszystko"]),
         "gory_tarcze": ("bronie_gladkie_gory_wojownik", ["tarcze", "wszystko"]),
         "las_epickie": ("bronie_gladkie_las_epickie", ["wszystko"]), "las_legendy": ("bronie_gladkie_las_legendy", ["wszystko"]),
         "pustynia": ("bronie_gladkie_pustynia", ["wszystko"]), "pustynia_reszta": ("bronie_gladkie_pustynia", ["wszystko", "--tylko",
                             "pustynia_epik_skarabeusz,pustynia_epik_cierniogon,pustynia_epik_piaskowir,pustynia_rzadki_karawana,"
                             "pustynia_rzadki_wydmy,pustynia_rzadki_astronom,pustynia_zwykly_piaskownica,pustynia_zwykly_kaktus,"
                             "pustynia_zwykly_latawiec,pustynia_zwykly_daktyle,pustynia_zwykly_plazowicz,pustynia_zwykly_zaklinacz"]),
         "pustynia_tarcze_reszta": ("bronie_gladkie_pustynia", ["tarcze", "wszystko", "--tylko",
                                    "zwiniety_skarabeusz,straznik_karawany,sito,lisc_opuncji"]),
         "pustynia_tarcze": ("bronie_gladkie_pustynia", ["tarcze", "wszystko"]),
         "kolczany": ("bronie_gladkie_stare_zestawy", ["wszystko", "--tylko", "zwiadowca_luk,zwiadowca_las_luk,zwiadowca_bagno_luk,"
                                                       "zwiadowca_dzungla_luk"]),
         "stare": ("bronie_gladkie_stare_zestawy", ["wszystko"]), "tarcze": ("bronie_gladkie_tarcze", ["wszystko"]),
         "tarcze_las": ("bronie_gladkie_tarcze_las", ["wszystko"])}


GRA = os.path.join(tempfile.gettempdir(), "przymiarka_v3", "zbroje")      # siatki zbroi takie jak w grze


def _zestawy_z_gry():
    """Zestawy w zbroje_gladkie z podmianami, które są w grze: 44 klaty (klaty_nowe) i 7 kapturów bez maski (helmy_nowe)."""
    from swiat.postacie import klaty_nowe as KN, helmy_nowe as HN, zbroje_gladkie as Z
    KN._zarejestruj()
    for zid in HN.HELMY:
        if not hasattr(Z.ZESTAWY[zid], "_bez_podmiany"):
            def nowy(zid=zid):
                return HN.zestaw(zid)
            nowy._bez_podmiany, nowy._klata_nowa = Z.ZESTAWY[zid], True
            Z.ZESTAWY[zid] = nowy
    return Z, KN, HN


def gra():
    """Zestawy z gry i ich siatki z katalogu GRA (w każdym procesie osobno)."""
    Z = _zestawy_z_gry()[0]
    Z.WYNIK = GRA
    return Z


def klaty(czesc="1/1"):
    from swiat.postacie import klaty_nowe as KN, zbroje_gladkie as Z
    nr, ile = (int(x) for x in czesc.split("/"))
    with KN._Przelacz(), tempfile.TemporaryDirectory(prefix="kn_") as tmp:
        prz = [Z._uzupelnij(next(q for q in Z.opis_zestawu(z)["przedmioty"] if q["rzecz"] == "klata"))
               for z in sorted(KN.KLATY)[nr - 1::ile]]
        os.makedirs(GRA, exist_ok=True)
        Z._blender({"wyj": GRA, "tmp": tmp, "zbroje": [dict({k: v for k, v in q.items() if k != "efekty"}, ujecia=[]) for q in prz]}, tmp)
    print("klaty:", len(prz))


def rzeczy(ids):
    """Pojedyncze przedmioty zestawów (np. kaptury zmienione po zbudowaniu lokalnych plików) prosto do katalogu przymiarki."""
    Z = _zestawy_z_gry()[0]
    prz = [Z._uzupelnij(q) for zid in Z.ZESTAWY for q in Z.opis_zestawu(zid)["przedmioty"] if q["id"] in ids]
    os.makedirs(GRA, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="kn_") as tmp:
        Z._blender({"wyj": GRA, "tmp": tmp, "zbroje": [dict({k: v for k, v in q.items() if k != "efekty"}, ujecia=[]) for q in prz]}, tmp)
    print("zbudowane:", [q["id"] for q in prz], "| nieznane:", sorted(set(ids) - {q["id"] for q in prz}))


def zloz():
    import shutil
    Z, KN, HN = _zestawy_z_gry()
    os.makedirs(GRA, exist_ok=True)
    n = 0
    for zid in Z.ZESTAWY:
        for q in Z.opis_zestawu(zid)["przedmioty"]:
            if (q["rzecz"] == "klata" and zid in KN.KLATY) or (q["rzecz"] == "helm" and zid in HN.HELMY):
                continue
            for r in (".glb", "_siatki.json"):
                skad = os.path.join(Z.WYNIK, q["id"] + r)
                cel = os.path.join(GRA, os.path.basename(skad))
                if os.path.isfile(skad) and not (os.path.isfile(cel) and os.path.getmtime(cel) >= os.path.getmtime(skad)):
                    shutil.copy2(skad, GRA)
                    n += r == ".glb"
    print("skopiowane przedmioty:", n)


def _zbroja_g(arg):
    from swiat.postacie import koty_ras_v3_rasy as R
    gra()
    return R._zbroja_r(arg)


class _Gotowe(Exception):
    """Modele zapisane; reszta modułu (koty, plansze) niepotrzebna."""


def bronie_buduj(grupa):
    from swiat.postacie import bronie_gladkie as BG
    prawdziwy = BG.blender

    def blender(opis, tmp):
        if "koty" in opis:
            raise _Gotowe
        prawdziwy(dict(opis, bronie=[dict(d, ujecia=[]) for d in opis["bronie"]]), tmp)
    BG.blender = blender
    t0 = time.time()
    try:
        if GRUPY[grupa] is None:
            from swiat.postacie import bronie_gladkie_dzungla as D, bronie_gladkie_dzungla_mag as DM
            wlasne = {"dzungla": D, "dzungla_mag": DM}         # własne typy części w skryptach Blendera
            m = wlasne.get(grupa)
            ids = [i for i in (m or BG).BRONIE if not os.path.isfile(os.path.join(BG.WYNIK, i + ".glb"))
                   and (m or not any(i in w.BRONIE for w in wlasne.values()))]
            if not ids:
                print("GRUPA %s: nic nie brakuje" % grupa)
                return 0
            with tempfile.TemporaryDirectory(prefix="gladkie_") as tmp:
                (m or BG).buduj(ids, tmp)
        else:
            modul, sys.argv = GRUPY[grupa][0], [GRUPY[grupa][0]] + GRUPY[grupa][1]
            runpy.run_module("swiat.postacie." + modul, run_name="__main__")
    except _Gotowe:
        print("GRUPA %s: modele gotowe, %.0f s" % (grupa, time.time() - t0))
        return 0
    print("GRUPA %s: moduł skończył bez renderu kotów — sprawdź" % grupa)
    return 1


def katalog():
    """{id: wpis} broni i tarcz, które mają model w grze (ReplicatedStorage/BronieKlas); premium ma na razie same ikony."""
    import glob
    import json
    wyn = {}
    for f in sorted(glob.glob(os.path.join(TU, "bronie*_sklep.json"))):
        if "premium" in f:
            continue
        with open(f, encoding="utf-8") as h:
            for w in json.load(h)["przedmioty"]:
                if w.get("slot") in ("Weapon", "OffHand"):
                    wyn[w["id"]] = w
                if w.get("kolczan"):                             # kołczan łuku na plecach (osobna część akcesorium)
                    k = w["kolczan"]
                    wyn[k["model"]] = dict(w, id=k["model"], stare_id=None, kolczan=None, kot={n: k[n] for n in ("zaczep", "pos", "rot")})
    return wyn


def glb_broni(w):
    from swiat.postacie import bronie_gladkie as BG
    for i in (w["id"], w.get("stare_id") or ""):
        p = os.path.join(BG.WYNIK, i + ".glb")
        if i and os.path.isfile(p):
            return p
    return None


def _luz(arg):
    """Luz w łapie: najmniejsza odległość broni od dłoni i przedramienia, które ją trzymają (nowy kot, dzisiejszy kot),
    i jaka część uchwytu schowana dziś w dłoni wychodzi na wierzch."""
    rasa, w, glb = arg
    import numpy as np
    from scipy.spatial import cKDTree
    from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_rasy as R, bronie_gladkie_tarcze as TT, zbroje_gladkie as Z
    from swiat.postacie.biblioteka.postac import macierz_obrotu
    R.zaladuj(rasa)
    S, p, bryly, W0 = B.stary(rasa)
    kot = B._chwyt(w)
    kosc, Rk, t = p._ramka_zaczepu(kot["zaczep"])
    kosc = "RightHand" if kosc == "StaffPivot" else kosc     # przegub kostura siedzi w prawej dłoni
    P = TT.powierzchnia_glb(glb)[:6000] @ np.array(macierz_obrotu(*kot["rot"]), float).T + np.array(kot["pos"], float)
    P = P @ np.array(Rk, float).T + np.array(t, float)
    lapa = (kosc, kosc.replace("Hand", "LowerArm"))
    sr = {k: np.array(v, float) for k, v in Z.srodki().items()}
    st = [b for b in bryly if b["kosc"] in lapa]
    no = [s for s in B.siatki(rasa).values() if s["kosc"] in lapa]
    ds = cKDTree(np.vstack([S._swiat(W0, b["kosc"], S._punkty(b, 0.03)) for b in st])).query(P)[0].min()
    dn = cKDTree(np.vstack([B._probki(s["V"], s["F"], 0.03) for s in no])).query(P)[0].min()
    w_st = np.max([S._glebokosc(b, S._lokalnie(W0, b["kosc"], P)) for b in st], axis=0) > 0.01
    w_no = np.max([Z.Powloka("x", s["kosc"], s["V"] - sr[s["kosc"]], s["F"]).glebokosc(P - sr[s["kosc"]]) for s in no], axis=0) > -0.02
    return w["id"], round(float(dn), 3), round(float(ds), 3), int(w_st.sum()), round(float((w_st & ~w_no).sum() / max(1, w_st.sum())), 2)


def _zapisz(rasa, co, dane):
    import json
    from swiat.postacie import koty_ras_v3 as B
    with open(os.path.join(B.WYNIK, "przymiarka_%s_%s.json" % (rasa, co)), "w", encoding="utf-8", newline="\n") as f:
        json.dump(dane, f, ensure_ascii=False, indent=1)


def zbroje(rasa, wybor=()):
    from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_rasy as R
    R.zaladuj(rasa)
    gra()
    zest = list(wybor) or B.dostepne()
    with R.Kolejka(), R._Pula() as ex:
        wyn = list(ex.map(_zbroja_g, [(rasa, z, 5) for z in zest]))
    for zid, pb, ru, _n, od in wyn:
        if pb or ru or od:
            print("%-28s przebicia %s | prześwity %s | ruch %s" % (zid, pb or 0, [o for o in od if o[2] > 0.03] or 0, ru[:3] or 0))
    print("zestawów: %d, z przebiciem: %d, gorzej w ruchu: %d, prześwit ponad 0,03: %d" % (
        len(wyn), sum(bool(w[1]) for w in wyn), sum(bool(w[2]) for w in wyn), sum(any(o[2] > 0.03 for o in w[4]) for w in wyn)))
    if not wybor:
        _zapisz(rasa, "zbroje", {w[0]: {"przebicia": w[1], "ruch": w[2], "przeswity": w[4]} for w in wyn})


def bronie(rasa, wybor=()):
    from swiat.postacie import koty_ras_v3_rasy as R
    kat = {i: w for i, w in katalog().items() if not wybor or i in wybor}
    brak = [i for i, w in kat.items() if not glb_broni(w)]
    zad = [(rasa, w, glb_broni(w)) for w in kat.values() if glb_broni(w)]
    with R.Kolejka(), R._Pula() as ex:
        walka = list(ex.map(R._bron_r, [z + (3,) for z in zad]))
        luz = {l[0]: l[1:] for l in ex.map(_luz, zad)}
    zle = 0
    for i, dn, ds, kl in walka:
        gorzej = dn < 0.03 and dn < ds - 0.01
        ln, ls, n, odkr = luz[i]
        wisi = ln > max(ls, 0.0) + 0.03 or (n > 20 and odkr > 0.25)
        zle += gorzej or wisi
        if gorzej or wisi:
            print("%-30s %s%s" % (i, "klip %s: %.3f, dziś %.3f  " % (kl, dn, ds) if gorzej else "",
                                  "luz w łapie %.3f, dziś %.3f, odkryte %.0f%% uchwytu" % (ln, ls, 100 * odkr) if wisi else ""))
    print("broni i tarcz: %d, do obejrzenia: %d, bez pliku: %s" % (len(walka), zle, brak or 0))
    if not wybor:
        _zapisz(rasa, "bronie", {i: {"klip": kl, "nowy": dn, "dzis": ds, "luz": luz[i][0], "luz_dzis": luz[i][1], "odkryte": luz[i][3]}
                                 for i, dn, ds, kl in walka})


def arkusz(co, rasa, wybor=(), S=300, kol=10, partia=40, nowy=True):
    """Każdy przedmiot na kocie: zbroje z przodu i z tyłu, bronie w spoczynku i w ataku. Osobny obraz na 40 kafli × 2.
    nowy=False: ten sam arkusz broni na dzisiejszym kocie z klocków (do porównania)."""
    import copy
    from PIL import Image, ImageDraw, ImageFont
    from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_rasy as R, zbroje_gladkie as Z, bron_w_zbroi as BZ, bronie_gladkie as BG
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, pakiet, razy_wektor, zapisz_json
    R.zaladuj(rasa)
    gra()
    os.makedirs(B.CACHE, exist_ok=True)
    tmp, png, cialo = B._dane_ciala(rasa)
    p, pak = B._pakiet(rasa, tmp, nowy=nowy)
    kat, koty = katalog(), []
    if co == "bronie":
        for kl in ("mag", "zwiadowca", "wojownik"):
            for k in BG.aktor("kot_" + kl).klipy:
                k = copy.deepcopy(k)
                k.nazwa = kl + ":" + k.nazwa
                p.klipy.append(k)
        zapisz_json(pakiet([p]), pak)
    dl = {k.nazwa: k.dlugosc for k in p.klipy}

    def wspolne(nazwa, kadr, klip, klatka):
        return {"nowy": nowy, "tmp": tmp, "klip": klip, "klatka": klatka, "kierunek": B.KADRY[kadr], "rozmiar": 420, "probki": 8,
                "wyj": os.path.join(B.CACHE, "ark_%s%s_%s.png" % (rasa, "" if nowy else "_dzis", nazwa)), "zbroje": [], "blisko": False,
                "plik_pakietu": pak, "id_modelu": p.id}
    lista = list(wybor) or (B.dostepne() if co == "zbroje" else [i for i, w in kat.items() if glb_broni(w)])
    for i in lista:
        if co == "zbroje":
            prz = [Z._uzupelnij(q) for q in Z.opis_zestawu(i)["przedmioty"]]
            for kadr in ("34", "tyl34"):
                koty.append(dict(wspolne(i + "_" + kadr, kadr, "idle", 0),
                                 zbroje=[{"glb": os.path.join(Z.WYNIK, q["id"] + ".glb"), "siatki": q["siatki"]} for q in prz],
                                 ukrywa=[w for q in prz for w in (q.get("ukrywa") or ())],
                                 zakrywa=sorted({w for q in prz for w in (q.get("zakrywa") or ())}),
                                 uszy=next((q["uszy"] for q in prz if q.get("uszy")), None)))
        else:
            w = kat[i]
            kl = w["klasa"] if w["klasa"] in ("mag", "zwiadowca") else "wojownik"
            rodz = w.get("rodzaj") if w.get("rodzaj") not in (None, "tarcza") else {"wojownik": "miecz", "zwiadowca": "luk", "mag": "kostur"}[kl]
            naz = [n for n in BZ.klipy_walki(kl, rodz) if kl + ":" + n in dl]
            sp = next((n for n in naz if n.startswith("idle")), "idle")
            at = next((n for n in naz if n.startswith("atak")), sp)
            k = B._chwyt(w)
            kosc, Rk, t = p._ramka_zaczepu(k["zaczep"])
            v = razy_wektor(Rk, k["pos"])
            rzecz = [{"glb": glb_broni(w), "kosc": kosc, "t0": [t[j] + v[j] for j in range(3)],
                      "R0": [list(r) for r in mnoz(Rk, macierz_obrotu(*k["rot"]))]}]
            kadr = "34" if kosc.startswith("Left") else "34p"
            for nz, klip, f in (("sp", sp, 0), ("at", at, dl[kl + ":" + at] // 2)):
                koty.append(dict(wspolne(i + "_" + nz, kadr, kl + ":" + klip, f), przedmioty=rzecz, margines=1.1))
    fnt = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 17)
    for a in range(0, len(lista), partia):
        cz = koty[2 * a:2 * (a + partia)]
        B._blender({"wyj": B.CACHE, "tmp": tmp, "cialo": cialo, "tekstura": png, "koty": cz, "glb": os.path.join(tmp, "x.glb")}, tmp)
        w_rz = kol // 2
        wys = -(-len(cz) // kol)
        im = Image.new("RGB", (S * kol, (S + 22) * wys), "white")
        d = ImageDraw.Draw(im)
        for j, k in enumerate(cz):
            x, y = j % kol * S, j // kol * (S + 22)
            im.paste(Image.open(k["wyj"]).convert("RGB").resize((S, S), Image.LANCZOS), (x, y + 22))
            if j % 2 == 0:
                d.text((x + 4, y), lista[a + j // 2], font=fnt, fill=(60, 30, 100))
        wyj = os.path.join(B.CACHE, "arkusz_%s%s_%s_%d.jpg" % (rasa, "" if nowy else "_dzis", co, a // partia + 1))
        im.save(wyj, quality=88)
        print(wyj, flush=True)


def kolczany(co, studio):
    """Nowe GLB czterech kołczanów → nowe zasoby i podmiana części Kolczan w łukach BronieKlas; łuku nie rusza."""
    from swiat.postacie import bronie_klas_roblox as K, bronie_stare_zestawy_sklep as SK
    lista = [x for x in SK.lista_roblox() if x.get("kolczan_luku")]
    K.bronie = lambda _tylko=None: lista
    sys.argv = ["bronie_klas_roblox.py", co, "--studio", studio, "--tylko", ",".join(x["id"] for x in lista)]
    sys.argv += ["--nowa-wersja"] if co == "wgraj" else []
    K.main()
    if co == "wstaw":
        SK.scal_kolczany(lista, studio)


def main(argv):
    if argv[:1] == ["grupy"]:
        print(" ".join(GRUPY))
    elif argv[:1] == ["bronie-buduj"] and len(argv) == 2:
        return bronie_buduj(argv[1])
    elif argv[:1] == ["klaty"]:
        klaty(*argv[1:2])
    elif argv[:1] == ["rzeczy"]:
        rzeczy(argv[1:])
    elif argv[:1] == ["zloz"]:
        zloz()
    elif argv[:1] == ["zbroje"] and len(argv) > 1:
        zbroje(argv[1], argv[2:])
    elif argv[:1] == ["bronie"] and len(argv) > 1:
        bronie(argv[1], argv[2:])
    elif argv[:1] == ["kolczany"] and len(argv) == 3 and argv[1] in ("plan", "wgraj", "wstaw"):
        kolczany(argv[1], argv[2])
    elif argv[:1] == ["arkusz"] and len(argv) > 2:
        arkusz(argv[1], argv[2], argv[3:])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    from swiat.postacie import przymiarka_v3 as _P           # funkcje potomne muszą mieć pełną nazwę modułu
    sys.exit(_P.main(sys.argv[1:]))
