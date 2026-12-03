# -*- coding: utf-8 -*-
"""BRONIE SETÓW BAGNA I DŻUNGLI — wspólna część (24 bronie zwykłe i epickie, po 4 na klasę i krainę).
Status: propozycja (nazwy i liczby z notatki sejfu „Sety epickie, legendarne i Unique — Bagno i Dżungla”, zlecenie
Pawła assets/refs/paczka_karol_sety_2026-12-02/ZLECENIE.md; Karol 3.12.2026: „modelujemy wszystko to co Paweł
wypushował — wedle ikon UI”).

Moduły z bryłami: bronie_bagna.py (12) i bronie_dzungli.py (12) — każdy ma własne ID, BRONIE i BUDOWNICZE, a tu
jest wszystko, co wspólne: akcesorium broni, przedmiot ekwipunku, kot z bronią do plansz, ekwipunek.json, plansze
(ikona z UI → model) i lista broni do gry (bronie_do_gry: wgranie, katalog kowala, kuźnia, walka).

Wpis BRONIE modułu: (id, nazwa, klasa, chwyt, rodzaj, klucz ikony, rzadkość, set)
  chwyt    — rodzaj CHWYTU (chwyty.py: jak broń leży w łapie): miecz, proca, luk (lewa łapa), drzewce, rozdzka
  rodzaj   — rodzaj BRONI (kot_bronie.py, D-222: jak kot nią walczy): miecz, szabla, maczeta, dzida, proca, luk,
             kostur, berlo, rozdzka, wedka, kij_do_selfie …
  ikona    — klucz ikony z UI: assets/processed/ZestawyIkony/<klucz>.png; numer obrazu w Roblox z ikony_zestawow.json
             (ikony z 29.11) albo z bronie_setow_ikony.json (epickie Bagna wycięte z arkusza 2.12)
  rzadkość — „zwykly” (sety 1–3) albo „epicki” (set epicki krainy)
  set      — nazwa setu klasy z notatki (premii za komplet silnik walki jeszcze nie zna — w danych gry zestaw = null)
Kontrakt broni jak w bronie_klas.py (EKWIPUNEK.md): (0, 0, 0) = środek chwytu w pięści, oś główna w +Y, lico do
przodu (+Z); łuki — majdan w lewej łapie, ramiona wygięte ku łucznikowi (−Z). Efekty z ikon (iskry, poświaty, dym,
bąbelki wokół) nie są geometrią. Broń ma jeden chwyt.
"""
import json
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from swiat.postacie import chwyty as CH  # noqa: E402
from swiat.postacie import pula_wojownika as PW  # noqa: E402
from swiat.postacie.biblioteka.postac import Akcesorium  # noqa: E402
from swiat.postacie.ekwipunek import Przedmiot, ubierz  # noqa: E402

KOREKTY_CHWYTU = PW.KOREKTY_CHWYTU
IKONY_ZESTAWOW = os.path.join(TU, "ikony_zestawow.json")
IKONY_SETOW = os.path.join(TU, "bronie_setow_ikony.json")       # epickie Bagna (wycięte z arkusza 2.12, wgrane 3.12)
FOLDER_IKON = os.path.join(REPO, "assets", "processed", "ZestawyIkony")
# kraina -> moduł z bryłami, stopień kowala, nazwa puli (kowal: broń z polem „pula” — kilka w jednym stopniu)
KRAINY = {
    "bagno": {"modul": "bronie_bagna", "stopien": "bagno", "pula": "Bagno, Lv 11-20", "nazwa": "Bagno"},
    "dzungla": {"modul": "bronie_dzungli", "stopien": "dzungla", "pula": "Dżungla, Lv 21-30", "nazwa": "Dżungla"},
}
# krainy, których bronie są już w grze (wgrane, w katalogu kowala, w kuźni i walce) — kolejna partia dochodzi tu
# dopiero po wgraniu modeli (bronie_klas_roblox.py wgraj) i przebudowie (przebuduj.py bronie_<kraina>)
W_GRZE = ("bagno", "dzungla")
KLASY = ("wojownik", "zwiadowca", "mag")
IKONA_OBROT = {"miecz": (0, 0, -45), "drzewce": (0, 0, -35), "rozdzka": (0, 0, -40), "proca": (0, 0, -30),
               "luk": (0, 90, -35)}          # łuk z boku, po skosie — jak na ikonach z UI


def modul(kraina):
    import importlib
    return importlib.import_module("swiat.postacie." + KRAINY[kraina]["modul"])


def wpis(m, id_):
    return next(b for b in m.BRONIE if b[0] == id_)


# --------------------------------------------------------------------------- budowa
def akc(m, id_, ikona_obrot=None):
    """Akcesorium broni na zaczepie dłoni (łuk — lewa łapa)."""
    _i, nazwa, _k, chwyt, _r, _ik, _rz, _s = wpis(m, id_)
    zaczep = "LeftGripAttachment" if CH.RODZAJE[chwyt]["lapa"] == "lewa" else "RightGripAttachment"
    return Akcesorium(id_, nazwa, zaczep=zaczep, typ="Bron", paleta=m.PALETA,
                      ikona_obrot=ikona_obrot or IKONA_OBROT[chwyt], chwyt=chwyt)


def akcesoria(m):
    return [m.BUDOWNICZE[b[0]]() for b in m.BRONIE]


def przedmiot(m, id_, a=None):
    """Przedmiot ekwipunku: jedna część na zaczepie dłoni (cialo w danych = „dowolne”); bez zestawu (premii za
    komplet gra jeszcze nie liczy — set jest tylko w opisie)."""
    _i, nazwa, klasa, _ch, _r, _ik, _rz, _s = wpis(m, id_)
    prz = Przedmiot(id_, nazwa, "Weapon", "Weapons", PW.MIARA, cialo=PW.KM.CIALO_TYP, klasy=(klasa,), zestaw=None,
                    paleta=m.PALETA)
    prz.na_zaczepie(a or m.BUDOWNICZE[id_]())
    return prz


def postac(m, id_, a=None, klipy=("idle",)):
    """Goły kot (ciało Kota-Maga, jak w puli wojownika) z jedną bronią — korekty kota według rodzaju chwytu."""
    p = ubierz(PW.cialo(), [przedmiot(m, id_, a)], id="na_kocie_" + id_, nazwa="Kot — %s" % wpis(m, id_)[1],
               korekty=KOREKTY_CHWYTU)
    if klipy:
        p.klipy = [k for k in p.klipy if k.nazwa in klipy]
        p.ustaw_poze_renderu("idle", 0)
    return p


def zbuduj(m):
    """Dla przebuduj.py: koty z bronią (tylko plansze) i bronie (GLB/FBX, ikony)."""
    aa = akcesoria(m)
    return [postac(m, a.id, a) for a in aa] + aa


# --------------------------------------------------------------------------- ikony z UI
def _json(sciezka):
    if not os.path.isfile(sciezka):
        return {}
    with open(sciezka, encoding="utf-8") as f:
        return json.load(f)


def ikony_roblox():
    """{klucz ikony: {"obraz": "rbxassetid://…", "moderacja": …}} z ikony_zestawow.json i bronie_setow_ikony.json."""
    wynik = {}
    for k, e in (_json(IKONY_ZESTAWOW).get("ikony") or {}).items():
        if k.startswith("Bron_") and e.get("obraz"):
            wynik[k] = {"obraz": "rbxassetid://" + str(e["obraz"]), "moderacja": e.get("moderacja")}
    for k, e in (_json(IKONY_SETOW).get("obrazy") or {}).items():     # rejestr tools/wgraj_obrazy.py
        if e.get("obraz"):
            wynik[k] = {"obraz": "rbxassetid://" + str(e["obraz"]), "moderacja": e.get("moderacja")}
    # legendy, Unique i tarcze Wojownika (3.12.2026): klucz = id broni, rejestr bronie_efekty_ikony.json
    from swiat.postacie import bronie_efekty_ikony as BEI
    wynik.update(BEI.ikony_roblox())
    return wynik


def plik_ikony_ui(klucz):
    return os.path.join(FOLDER_IKON, klucz + ".png")


# --------------------------------------------------------------------------- dane dla gry
def gladkie():
    """{id: ścieżka GLB} broni przebudowanych metodą gładką (swiat/postacie/bronie_gladkie.py, Karol 3.12.2026) —
    ich GLB zastępuje model z brył w wynik/bronie_<kraina>/przedmioty, a chwyt może mieć własny obrót."""
    from swiat.postacie import bronie_gladkie as BG
    return {i: os.path.join(BG.WYNIK, i + ".glb") for i in BG.BRONIE if os.path.isfile(os.path.join(BG.WYNIK, i + ".glb"))}


def kopiuj_gladkie(m, cel):
    """Gładkie GLB do cel/przedmioty (po przebudowie krainy — przebudowa brył ich nie nadpisze). Zwraca listę id."""
    import shutil
    ids = [b[0] for b in m.BRONIE]
    wynik = []
    for i, glb in gladkie().items():
        if i in ids:
            os.makedirs(os.path.join(cel, "przedmioty"), exist_ok=True)
            shutil.copyfile(glb, os.path.join(cel, "przedmioty", i + ".glb"))
            wynik.append(i)
    return wynik


def ekwipunek_json(m, cel):
    """Dane broni dla gry (format ekwipunek.json bronie_klas.py): korekta kota według rodzaju chwytu (broń gładka
    z własnym obrotem w łapie: bronie_gladkie.korekta), korekta upadku, ikona z UI w Roblox, pliki modelu,
    attachment_pos i wymiary z GLB."""
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie import bronie_klas as BK
    gl = gladkie()
    ik = ikony_roblox()
    opisy = []
    for b in m.BRONIE:
        id_, nazwa, klasa, chwyt, rodzaj, klucz, rzadkosc, set_ = b
        prz = przedmiot(m, id_)
        o = prz.opis(KOREKTY_CHWYTU)
        a = prz.segmenty[0]["akc"]
        cz = o["czesci"][0]
        cz["zaczep_standardowy"] = a.zaczep
        kor = PW.korekta_upadku(a)
        cz["korekta_upadku"] = None if kor is None else {k: kor[k] for k in ("grupa", "od_klatki", "do_klatki", "pos",
                                                                              "rot")}
        for kon in ("fbx", "glb"):
            cz[kon] = "wynik/%s/przedmioty/%s.%s" % (m.ID, id_, kon)
        if id_ in gl:                                       # model gładki: tylko GLB, chwyt z bronie_gladkie
            cz["fbx"] = None
            cz["model"] = "gladki (swiat/postacie/bronie_gladkie.py)"
            if id_ in BG.AKTORZY:
                zz, pos, rot = BG.korekta(id_)
                cz["zaczep"], cz["pos"], cz["rot"] = zz, [round(v, 4) for v in pos], [round(v, 3) for v in rot]
        glb = os.path.join(cel, "przedmioty", id_ + ".glb")
        if os.path.isfile(glb):
            mn, mx, tr = BK.glb_dane(glb)
            cz["trojkaty"] = tr
            cz["attachment_pos"] = [round(-(mn[i] + mx[i]) / 2, 4) + 0.0 for i in range(3)]
            cz["wymiary"] = [round(mx[i] - mn[i], 3) for i in range(3)]
        o.update({"rodzaj": rodzaj, "rzadkosc": rzadkosc, "set": set_, "kraina": m.KRAINA,
                  "plik_ikony": "wynik/%s/ikony/%s_ikona.png" % (m.ID, id_), "ikona_klucz": klucz,
                  "ikona_ui": "assets/processed/ZestawyIkony/%s.png" % klucz})
        if klucz in ik:
            o["ikona"] = ik[klucz]["obraz"]
        opisy.append(o)
    return {"modul": m.ID, "pula": KRAINY[m.KRAINA]["pula"], "kraina": m.KRAINA, "klasy": list(KLASY),
            "status": "propozycja",
            "korekty_chwytu": {k: {"zaczep": zz, "pos": list(pos), "rot": list(ob)}
                               for k, (zz, pos, ob) in KOREKTY_CHWYTU.items()},
            "rodzaje_chwytu": CH.dla_gry(KOREKTY_CHWYTU), "upadek": CH.upadek_dla_gry(), "przedmioty": opisy}


def bronie_do_gry(krainy=None):
    """Bronie setów w grze (jak pula_wojownika.bronie_do_gry, z dodatkami): lista słowników {id, nazwa, klasa,
    chwyt, rodzaj, ikona_klucz, rzadkosc, set, kraina, stopien, pula, glb, ekwipunek}. Czytają:
    bronie_klas_roblox.py (wgranie, BronieKlas), bronie_klas_sklep.py (katalog kowala → kuźnia, walka)."""
    wynik = []
    for kr in (krainy or W_GRZE):
        m = modul(kr)
        katalog = os.path.join(TU, "wynik", m.ID)
        for id_, nazwa, klasa, chwyt, rodzaj, klucz, rzadkosc, set_ in m.BRONIE:
            wynik.append({"id": id_, "nazwa": nazwa, "klasa": klasa, "chwyt": chwyt, "rodzaj": rodzaj,
                          "ikona_klucz": klucz, "rzadkosc": rzadkosc, "set": set_, "kraina": kr,
                          "stopien": KRAINY[kr]["stopien"], "pula": KRAINY[kr]["pula"],
                          "glb": os.path.join(katalog, "przedmioty", id_ + ".glb"),
                          "ekwipunek": os.path.join(katalog, "ekwipunek.json")})
    return wynik


# --------------------------------------------------------------------------- plansze (po przebudowie, bez Blendera)
def _czcionki():
    from PIL import ImageFont
    try:
        return (ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 19),
                ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 26))
    except OSError:
        f = ImageFont.load_default()
        return f, f


def _siatka(m):
    """Kolejność kratek jak na arkuszach Pawła: rzędy W, Z, M; kolumny set 1, 2, 3, epicki."""
    return [[b for b in m.BRONIE if b[2] == k] for k in KLASY]


def plansza_porownania(m, cel_png, wynik, szer=2400):
    """Siatka 4 × 3 (rzędy W, Z, M; kolumny sety 1–3 i epicki): ikona z UI → render modelu, podpis pod spodem."""
    from PIL import Image, ImageDraw
    fn, fb = _czcionki()
    rzedy = _siatka(m)
    kol, K = 4, szer // 4
    B = (K - 46) // 2
    H = B + 70
    im = Image.new("RGB", (kol * K, len(rzedy) * H + 60), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((14, 14), "Bronie setów: %s — ikona z UI → model 3D (Blender), propozycja" % KRAINY[m.KRAINA]["nazwa"],
            font=fb, fill="#ffffff")
    for r, rzad in enumerate(rzedy):
        for c, b in enumerate(rzad):
            id_, nazwa, klasa, chwyt, rodzaj, klucz, rzadkosc, _s = b
            x0, y0 = c * K, 56 + r * H
            dr.rounded_rectangle((x0 + 6, y0 + 4, x0 + K - 6, y0 + H - 6), radius=12,
                                 fill="#3a2a52" if rzadkosc == "epicki" else "#2c2540")
            for j, p in enumerate((plik_ikony_ui(klucz), os.path.join(wynik, "ikony", id_ + "_ikona.png"))):
                if not os.path.isfile(p):
                    continue
                ob = Image.open(p).convert("RGBA")
                ob.thumbnail((B, B), Image.LANCZOS)
                px = x0 + 12 + j * (B + 22)
                im.paste(ob, (px + (B - ob.width) // 2, y0 + 10 + (B - ob.height) // 2), ob)
            dr.text((x0 + 12 + B + 2, y0 + 10 + B // 2 - 14), "→", font=fb, fill="#d9d0ee")
            t = "%s%s" % (nazwa, " (epicka)" if rzadkosc == "epicki" else "")
            dr.text((x0 + (K - dr.textlength(t, font=fn)) // 2, y0 + B + 16), t, font=fn, fill="#ffffff")
            t2 = "%s · rodzaj „%s” · chwyt „%s”" % (klasa, rodzaj, chwyt)
            dr.text((x0 + (K - dr.textlength(t2, font=fn)) // 2, y0 + B + 38), t2, font=fn, fill="#b8aed6")
    im.save(cel_png)
    return cel_png


def plansza_na_kocie(m, cel, wynik, szer=2400):
    """Siatka 4 × 3 kadrów 3/4 (lewa górna ćwiartka planszy) kota z każdą bronią w spoczynku."""
    from PIL import Image, ImageDraw
    fn, fb = _czcionki()
    rzedy = _siatka(m)
    kol, K = 4, szer // 4
    H = K + 40
    im = Image.new("RGB", (kol * K, len(rzedy) * H + 60), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((14, 14), "Bronie setów: %s — na gołym kocie (spoczynek, korekta chwytu według rodzaju)"
            % KRAINY[m.KRAINA]["nazwa"], font=fb, fill="#ffffff")
    for r, rzad in enumerate(rzedy):
        for c, b in enumerate(rzad):
            p = os.path.join(wynik, "na_kocie_%s_plansza.jpg" % b[0])
            if not os.path.isfile(p):
                continue
            ob = Image.open(p).convert("RGB")
            ob = ob.crop((0, 0, ob.width // 2, ob.height // 2))
            ob.thumbnail((K - 12, K - 12), Image.LANCZOS)
            x0, y0 = c * K, 56 + r * H
            im.paste(ob, (x0 + (K - ob.width) // 2, y0))
            t = "%s · „%s”" % (b[1], b[4])
            dr.text((x0 + (K - dr.textlength(t, font=fn)) // 2, y0 + ob.height + 6), t, font=fn, fill="#ffffff")
    im.save(cel, quality=90)
    return cel


def po_przebudowie(m, cel):
    """przebuduj.py: ekwipunek.json (z attachment_pos z GLB) i dwie plansze do oceny w wynik/<moduł>/; najpierw
    gładkie GLB (bronie_gladkie.py) zastępują modele z brył tych samych broni."""
    kopiuj_gladkie(m, cel)
    with open(os.path.join(cel, "ekwipunek.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(ekwipunek_json(m, cel), f, ensure_ascii=False, indent=1)
    plansza_porownania(m, os.path.join(cel, m.ID + "_porownanie.png"), cel)
    plansza_na_kocie(m, os.path.join(cel, m.ID + "_na_kocie.jpg"), cel)
    return ["ekwipunek.json", m.ID + "_porownanie.png", m.ID + "_na_kocie.jpg"]


# --------------------------------------------------------------------------- wiersz poleceń modułu krainy
def cli(m, argv):
    """python -B swiat/postacie/bronie_<kraina>.py [--ruch | --ekwipunek | --plansza <png>] — jak bronie_klas.py."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    wynik = os.path.join(TU, "wynik", m.ID)
    if "--ekwipunek" in argv:
        with open(os.path.join(wynik, "ekwipunek.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(ekwipunek_json(m, wynik), f, ensure_ascii=False, indent=1)
        print(os.path.relpath(os.path.join(wynik, "ekwipunek.json"), REPO))
        return 0
    if "--plansza" in argv:
        print(plansza_porownania(m, argv[argv.index("--plansza") + 1], wynik))
        return 0
    if "--ruch" in argv:
        zle = zle_up = 0
        print("RUCH — broń względem całego gołego kota i ziemi, klatka po klatce (pula_wojownika.bron_w_ruchu); "
              "kryterium chodu i spoczynku: zapas ≥ %.2f studa (łuki w lewej łapie — informacyjnie)" % PW.ZAPAS_RUCHU)
        tylko = set(argv[argv.index("--tylko") + 1].split(",")) if "--tylko" in argv else None
        for b in m.BRONIE:
            if tylko and b[0] not in tylko:
                continue
            p = postac(m, b[0], klipy=None)
            dlon = "LeftHand" if CH.RODZAJE[b[3]]["lapa"] == "lewa" else "RightHand"
            w = PW.bron_w_ruchu(p, b[0], dlon)
            PW.wypisz_ruch("%s (%s, chwyt „%s”)" % (b[1], b[0], b[3]), w)
            if dlon == "RightHand":
                zle += sum(1 for kl in PW.KLIPY_RUCHU if min(w[kl]["cialo"][0], w[kl]["ziemia"][0]) < PW.ZAPAS_RUCHU)
            zle_up += PW.wypisz_upadek(b[1], PW.upadek_na_postaci(postac(m, b[0], klipy=None)))
        print("broń prawej łapy: klipów chodu/spoczynku poniżej zapasu %.2f: %d; upadek pod progiem: %d"
              % (PW.ZAPAS_RUCHU, zle, zle_up))
        return 1 if zle or zle_up else 0
    from swiat.postacie.biblioteka.postac import pudelko
    from swiat.postacie.biblioteka.roblox_klocki import rozloz
    print("%-36s %-30s %-9s %-8s %-12s %5s %6s  %s" % ("id", "nazwa", "klasa", "chwyt", "rodzaj", "bryły", "części",
                                                       "skrzynka (min … max, studa)"))
    bledy = 0
    for a, b in zip(akcesoria(m), m.BRONIE):
        pud = pudelko(a.czesci_w())
        bl, uw = a.sprawdz()
        bledy += len(bl)
        print("%-36s %-30s %-9s %-8s %-12s %5d %6d  %s … %s%s" % (
            b[0], b[1], b[2], b[3], b[4], len(a.czesci), sum(len(rozloz(c)) for c in a.czesci),
            [round(v, 2) for v in pud[0]], [round(v, 2) for v in pud[1]], ("  BŁĘDY: %s" % bl) if bl else ""))
        for x in uw[:3]:
            print("    uwaga:", x)
    return 1 if bledy else 0
