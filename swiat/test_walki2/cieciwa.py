# -*- coding: utf-8 -*-
"""CIĘCIWA ŁUKU W WALCE — wspólne liczby gry (zrodla/CieciwaLuku.luau) i planszy (testy/plansza_cieciwy.py).
Status: propozycja (3.12.2026, po uwadze Karola do filmu postawy łucznika: „broń nie ma fizyki… cięciwa się nie
napręża… kot trzyma łuk w jednej ręce, a nie w dwóch”).

Łuk nie ma cięciwy w siatce. Uchwyt łuku (Handle w ReplicatedStorage/BronieKlas) niesie zaczepy `Cieciwa_Gora`,
`Cieciwa_Dol` (końce łęczyska), `Cieciwa_Srodek` (punkt naciągu w spoczynku: cięciwa na wysokości chwytu) i ruchomy
`Cieciwa_Naciag` oraz dwa Beam: `Cieciwa_Gorna` (Gora → Naciag) i `Cieciwa_Dolna` (Naciag → Dol). W spoczynku Naciag
leży w Srodku — cięciwa jest prosta wszędzie, gdzie trafia klon uchwytu (przymierzalnia, świat, walka), bez kodu.
W walce moduł CieciwaLuku co klatkę obrazu przesuwa Naciag według klipu łuku:
  • od RAMPA klatek przed sięgnięciem do sięgnięcia cięciwa przychodzi do łapy (gładko),
  • od sięgnięcia do puszczenia Naciag jest w punkcie chwytu prawej łapy (zaczep RightGripAttachment) — V-ka,
    na cięciwie założona strzała (od łapy przez łuk),
  • po puszczeniu wraca do środka z drgnięciem: przesunięcie · e^(−TLUMIENIE·t) · cos(OMEGA·t) — przeskok na drugą
    stronę po ok. 2 klatkach (najwyżej PRZESKOK_MAX studa przed spoczynek: nie wchodzi w pięść na łuku), wygaszenie
    w ok. 8 klatkach.
Ramiona łuku przy pełnym naciągu uginają się: siatka łuku ściska się wzdłuż ramion o SCISK i pogłębia ku cięciwie
o GLEBIA (skala wokół środka siatki), zaczepy cięciwy skalują się z nią.

    python -B swiat/test_walki2/cieciwa.py            # klatki klipów, stan cięciwy co klatkę, cięciwy łuków gry
"""
import json
import math
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

FPS = 30
# klatki klipów łuku Kota-Zwiadowcy (swiat/postacie/kot_zwiadowca.py, strzal_luk: czasy[2], czasy[3], czasy[5]) —
# TE SAME liczby są w zrodla/CieciwaLuku.luau (test_aktorow pilnuje zgodności)
KLATKI = {"atak_luk": {"siega": 8, "naciag": 12, "puszcza": 18},
          "strzal_luk": {"siega": 11, "naciag": 17, "puszcza": 27},
          # proca (kot_zwiadowca.strzal, prawa łapa trzyma procę, LEWA naciąga): celuje, naciąga, puszcza
          "atak_proca": {"siega": 7, "naciag": 11, "puszcza": 16},
          "strzal": {"siega": 10, "naciag": 16, "puszcza": 27}}
# łapa, która naciąga (zaczep chwytu kota): łuk w lewej → prawa naciąga; proca w prawej → lewa naciąga
LAPA = {"luk": "RightGripAttachment", "proca": "LeftGripAttachment"}
RAMPA = 3                 # klatek: cięciwa przychodzi do łapy przed sięgnięciem
TLUMIENIE = 25.0          # 1/s — drgnięcie po puszczeniu (przeskok ok. −19% po 2 klatkach)
OMEGA = 47.0              # rad/s — półokres ok. 2 klatki
SCISK = 0.05              # ugięcie przy pełnym naciągu: ułamek wysokości łuku (końce bliżej siebie)
GLEBIA = 0.15             # … i ułamek głębokości (końce ku cięciwie)
SZEROKOSC_MIN = 0.035     # studa — najcieńsza cięciwa (Beam), żeby nie migotała z daleka


def gladko(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def waga_naciagu(klip, f):
    """0 = cięciwa w spoczynku, 1 = w łapie; (waga, t po puszczeniu w s albo None)."""
    k = KLATKI.get(klip)
    if not k:
        return 0.0, None
    s, p = k["siega"], k["puszcza"]
    if f >= p:
        return 0.0, (f - p) / float(FPS)
    if f >= s:
        return 1.0, None
    return gladko((f - (s - RAMPA)) / float(RAMPA)), None


PRZESKOK = 0.4             # przeskok cięciwy przed spoczynek (ku majdanowi) słabszy — nie wchodzi w pięść na łuku
PRZESKOK_MAX = 0.03        # studa: … i najwyżej tyle przed spoczynek (runda 2, 3.12.2026: przy długim naciągu 0,4 ×
                           # drgnięcia to do 0,15 studa, a cięciwa w spoczynku jest 0,08–0,2 od pięści na łuku)


def drganie(t):
    """Mnożnik przesunięcia naciągu po puszczeniu (1 w chwili puszczenia; przeskok na drugą stronę × PRZESKOK)."""
    v = math.exp(-TLUMIENIE * t) * math.cos(OMEGA * t)
    return v * PRZESKOK if v < 0 else v


def skala_ugiecia(w):
    """Skala siatki łuku (x, y, z w układzie broni: ramiona +Y, głębokość Z) przy wadze naciągu w."""
    s = gladko(w)
    return (1.0, 1.0 - SCISK * s, 1.0 + GLEBIA * s)


# =========================================================================== cięciwy łuków gry
def cieciwa_broni(id_):
    """Cięciwa łuku gry w układzie broni ({gora, dol, srodek, promien, kolor, swieci}) albo None: łuk puli Lv 1–10
    (bronie_klas.CIECIWY), łuk gładki (wynik/bronie_gladkie/<id>_cieciwa.json z bronie_gladkie.cieciwa_osobno; gdy
    łuku jeszcze nie przebudowano — z opisu szablonu)."""
    from swiat.postacie import bronie_klas as BK
    if id_ in BK.BUDOWNICZE:
        c = BK.cieciwa(id_)
        return dict(c) if c else None
    from swiat.postacie import bronie_gladkie as BG
    c = BG.cieciwa(id_)
    if c is None and id_ in BG.BRONIE and BG.AKTORZY.get(id_, {}).get("chwyt") == "luk":
        c = BG.cieciwa_z_opisu(BG.BRONIE[id_]())
    return c


# chwyt broni w walce według rodzaju (= zbuduj.CHWYT_WALKI: proca od kowala trzymana jak proca startowa — tak liczone
# są klipy procy); inne rodzaje — chwyt z bronie_gladkie.korekta (rodzajowy albo własne pochylenie)
CHWYT_WALKI = {"proca": ("KosturAttachment", (-0.12, 0.03, 0.0), (-90.0, 0.0, 0.0))}


def korekta_walki(id_):
    """(zaczep kota, pos, rot) broni w walce."""
    from swiat.postacie import bronie_gladkie as BG
    ch = BG.AKTORZY[id_]["chwyt"]
    return CHWYT_WALKI[ch] if ch in CHWYT_WALKI else BG.korekta(id_)


# =========================================================================== geometria klatki (plansza, kontrola)
def _n(v):
    import numpy as np
    v = np.asarray(v, float)
    return v / max(1e-9, float(np.linalg.norm(v)))


def KW_fk(p, kl, f):
    """Ramki kości w klatce f klipu kl: {kość: (R, t)} (numpy)."""
    import numpy as np
    from swiat.postacie import kot_walka as KW
    return {k: (np.asarray(v[0]), np.asarray(v[1])) for k, v in KW.KM._fk(p, KW.KM._poza_klatki(p, kl, f)).items()}


def punkty_lapy(p, W, zaczep="RightGripAttachment"):
    """Punkt chwytu łapy (zaczep chwytu kota) w układzie modelu."""
    import numpy as np
    z = p.zaczepy[zaczep]
    R, t = W[z["kosc"]]
    return np.asarray(R) @ np.asarray(z["p"], float) + np.asarray(t)


def punkt_pocisku(p, W):
    """PociskLuk w układzie modelu: 0,5 studa przed chwytem łuku RODZAJU (aktorzy.punkt_luku) — zaczep łapy, nie modelu
    łuku, więc chwyt modelu (chwyty.LUK_W_LAPIE) go nie przesuwa."""
    import numpy as np
    from swiat.postacie import chwyty as CH
    from swiat.postacie import pula_wojownika as PW
    zaczep, pos, ob = CH.KOREKTY_KOTA["luk"]
    Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)
    R, t = W[p.zaczepy[zaczep]["kosc"]]
    return np.asarray(R) @ (np.asarray(Rs) @ np.array([0.0, 0.0, 0.5]) + np.asarray(ts)) + np.asarray(t)


def stan(p, rama_luku, cc, klip, f, pamiec=None, srodek_siatki=(0.0, 0.0, 0.0), rodzaj="luk"):
    """Cięciwa w klatce f klipu (jak CieciwaLuku.luau): {gora, dol, naciag, chwyt, przod, waga, strzala (środek, kier)
    albo None} w układzie modelu. rama_luku(W) → (R, t) łuku w modelu; cc = cieciwa_broni(id). pamiec — słownik:
    ostatnie przesunięcie naciągu (układ łuku) przed puszczeniem. srodek_siatki = środek skrzynki siatki łuku (układ
    broni): wokół niego skaluje się ugięcie (jak MeshPart.Size w grze)."""
    import numpy as np
    from swiat.postacie import kot_walka as KW
    KM = KW.KM
    kl = {k.nazwa: k for k in p.klipy}[klip]
    W = {k: (np.asarray(v[0]), np.asarray(v[1])) for k, v in KM._fk(p, KM._poza_klatki(p, kl, f)).items()}
    R, t = rama_luku(W)
    w, tp = waga_naciagu(klip, f)
    if pamiec is not None and w <= 0 and tp is None:
        pamiec.pop("d0", None)
    sr = np.asarray(cc["srodek"], float)
    lapa_l = R.T @ (punkty_lapy(p, W, LAPA[rodzaj]) - t)      # łapa w układzie broni
    if w > 0:
        nac_l = sr + (lapa_l - sr) * w
        if pamiec is not None and w >= 1:
            pamiec["d0"] = lapa_l - sr
    elif tp is not None and pamiec is not None and "d0" in pamiec:
        v = drganie(tp)
        d = pamiec["d0"] * v
        if v < 0 and float(np.linalg.norm(d)) > PRZESKOK_MAX:          # przeskok przed spoczynek: najwyżej PRZESKOK_MAX
            d = d * (PRZESKOK_MAX / float(np.linalg.norm(d)))
        nac_l = sr + d
    else:
        nac_l = sr
    sk = np.asarray(skala_ugiecia(w) if rodzaj == "luk" else (1.0, 1.0, 1.0))
    c = np.asarray(srodek_siatki, float)
    g_l = c + (np.asarray(cc["gora"], float) - c) * sk
    d_l = c + (np.asarray(cc["dol"], float) - c) * sk
    M = lambda v: R @ v + t  # noqa: E731
    wyn = {"gora": M(g_l), "dol": M(d_l), "naciag": M(nac_l), "chwyt": M(np.zeros(3)), "przod": R @ np.array([0, 0, 1.0]),
           "waga": w, "strzala": None, "skala": [float(v) for v in sk], "kamyk": tp is None,
           "widly": (M(g_l) + M(d_l)) / 2}
    if w >= 1 and rodzaj == "luk":
        pocisk = punkt_pocisku(p, W)
        wyn["strzala"] = (wyn["naciag"], _n(pocisk - wyn["naciag"]))
    return wyn


# =========================================================================== kontrola przenikania (3.12.2026, runda 2)
# Karol 3.12: „Łuk może być za blisko ciała i jak będzie, to będzie bug”. Każda klatka klipów łuku i procy, gołe ciało
# odniesienia i kot rasy w koszulce (człowiek): odstęp POWIERZCHNI od powierzchni (cięciwa jako walec o promieniu
# połowy szerokości Beam, strzała z drzewcem 0,1 i lotkami 0,3, gumka, kieszonka z kamykiem, siatka broni, łapy).
# Wymóg: ≥ MARGINES w każdej klatce. Wyjątki (styk z założenia): łapa, która trzyma cięciwę / kieszonkę (od sięgnięcia
# do puszczenia), a przy niej (≤ 0,3 od naciągu) także jej przedramię — cięciwa i gumka wchodzą w łapkę tuż przy
# nadgarstku, kieszonka leży w łapce; lotki przy nocku względem łapy i przedramienia na cięciwie; drzewce względem pięści
# na łuku (strzała leży na pięści jak na półce); broń względem łapy, która ją trzyma. Włosy i wąsy (miękkie) — osobna
# kolumna, bez wymogu.
MARGINES = 0.05
CIALA = ("golas", "czlowiek")
KLIPY_LUKU = ("idle_luk", "chod_luk", "atak_luk", "strzal_luk")
KLIPY_PROCY = ("atak_proca", "strzal")
LUKI_PULI = ("zwiad_luk_z_wieszaka", "zwiad_luk_tropiciela")
PROCE = ("proca", "zwiad_proca_z_galezi", "bagno_proca_z_drewna")
MIEKKIE = ("Was", "Wlosy", "Warkocz", "Kosmyk", "Grzywka", "Kok", "Pasmo")
LAPY = ("LeftLowerArm", "LeftHand", "RightLowerArm", "RightHand")
RAMIONA = ("LeftUpperArm", "LeftLowerArm", "LeftHand", "RightUpperArm", "RightLowerArm", "RightHand")
FAZY = ("spoczynek", "chod", "przed", "rampa", "siega", "naciag", "puszczenie", "drgniecie", "powrot")
# części procy startowej (bronie_startowe.proca, plik Pawła — tylko czytamy), które w walce zastępuje gumka
GUMA_STARTOWEJ = ("Guma 0", "Guma 1", "Skorka", "Kamyk")


def luki_gry():
    from swiat.postacie import bronie_gladkie as BG
    return [i for i in BG.AKTORZY if BG.AKTORZY[i]["chwyt"] == "luk"] + list(LUKI_PULI)


def faza(klip, f):
    k = KLATKI.get(klip)
    if not k:
        return "spoczynek" if klip.startswith("idle") else "chod"
    s, n, p = k["siega"], k["naciag"], k["puszcza"]
    if f < s - RAMPA:
        return "przed"
    if f < s:
        return "rampa"
    if f < n:
        return "siega"
    if f < p:
        return "naciag"
    if f < p + 2:
        return "puszczenie"
    if f < p + 8:
        return "drgniecie"
    return "powrot"


def guma_procy_startowej():
    """Gumka procy startowej (bronie_startowe.kocia(proca()), plik Pawła — tylko czytamy) w układzie broni, jak
    bronie_gladkie.guma_z_opisu: gora/dol = górne końce pasków „Guma 0”/„Guma 1” (przy ramionach widełek), srodek =
    skórka (kieszonka w spoczynku), kieszonka i kamyk z brył „Skorka” i „Kamyk”. W grze to samo liczy Aktorzy.luau
    (gumaProcyStartowej) z brył modelu, więc te liczby są tylko dla kontroli i planszy."""
    from swiat.postacie import kot_walka as KW
    from swiat.postacie.biblioteka.postac import macierz_obrotu, razy_wektor
    cz = {c["n"]: c for c in KW.bron("zwiadowca").czesci}

    def koniec(c):
        o = razy_wektor(macierz_obrotu(*c["r"]), (0.0, c["s"][1] / 2.0, 0.0))
        return [round(c["p"][i] + o[i], 4) for i in range(3)]
    sk, km = cz["Skorka"], cz["Kamyk"]
    return {"rodzaj": "proca", "gora": koniec(cz["Guma 0"]), "dol": koniec(cz["Guma 1"]),
            "srodek": [round(v, 4) for v in sk["p"]], "promien": round(cz["Guma 0"]["s"][0] / 2.0, 4),
            "kolor": "D23A2E", "swieci": False,
            "kieszonka": {"rozmiar": [round(v, 3) for v in sk["s"]], "kolor": "5C3A1C"},
            "kamyk": {"rozmiar": round(max(km["s"]), 3), "kolor": "8E8984"}}


def bron_kontroli(p, id_):
    """(kość, Rs, ts, punkty siatki w układzie broni (N×3), środek skrzynki, cięciwa / gumka) broni w łapie kota tak jak
    w walce: łuki — wspólny chwyt modelu (chwyty.LUK_W_LAPIE, lewa łapa), proce — chwyt walki procy startowej (prawa łapa)."""
    import copy
    import numpy as np
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie import bronie_klas as BK
    from swiat.postacie import chwyty as CH
    from swiat.postacie import kot_walka as KW
    from swiat.postacie import pula_wojownika as PW
    KM = KW.KM
    if id_ == "proca":
        akc, (zaczep, pos, ob), cc = KW.bron("zwiadowca"), (KW.ZACZEP_BRONI, KW.POS_BRONI, KW.OBROT_BRONI), \
            guma_procy_startowej()
        akc.czesci = [c for c in akc.czesci if c["n"] not in GUMA_STARTOWEJ]
    elif id_ in BK.BUDOWNICZE:
        akc = next(a for a in BK.akcesoria() if a.id == id_)
        zaczep, pos, ob = CH.LUK_W_LAPIE if akc.chwyt == "luk" else korekta_walki_puli(akc.chwyt)
        cc = cieciwa_broni(id_)
        akc = None if akc.chwyt == "luk" else akc
    else:
        zaczep, pos, ob = korekta_walki(id_)
        akc, cc = None, cieciwa_broni(id_)
    Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)
    kosc = p.zaczepy[zaczep]["kosc"]
    if id_ in BK.BUDOWNICZE and akc is None:                 # łuk puli: bryły z bronie_klas (jak kontrola_luku)
        _k, Pk = KW._luk_na_postaci(p, id_)
        P = (np.asarray(Pk) - ts) @ Rs
    elif akc is not None:                                    # proca z brył (startowa, z puli)
        q = copy.deepcopy(p)
        q._bryly = None
        q.zalozone = []
        q.zaloz(akc, zaczep=zaczep, pos=pos, obrot=ob)
        br = [b for b in KM._bryly(q) if b["zrodlo"] == akc.id]
        P = (np.concatenate([np.array(KM._siatka(b, 0.05)) for b in br]) - ts) @ Rs
    else:
        P = KW._punkty_glb(os.path.join(BG.WYNIK, id_ + ".glb"))
    c = (P.min(0) + P.max(0)) / 2.0
    return kosc, Rs, ts, P, c, cc


def korekta_walki_puli(chwyt):
    return CHWYT_WALKI[chwyt] if chwyt in CHWYT_WALKI else None


def _odcinek_pkt(a, b, n=24):
    import numpy as np
    t = np.linspace(0.0, 1.0, n)[:, None]
    return np.asarray(a) + (np.asarray(b) - np.asarray(a)) * t


def _elipsoida(srodek, osie, polowy, n=10):
    """Punkty na powierzchni elipsoidy (kieszonka procy) — osie: 3 kolumny (X, Y, Z) w świecie."""
    import numpy as np
    wyn = []
    for e in np.linspace(-math.pi / 2, math.pi / 2, n):
        for a in np.linspace(0, 2 * math.pi, 2 * n, endpoint=False):
            wyn.append((polowy[0] * math.cos(e) * math.cos(a), polowy[1] * math.sin(e), polowy[2] * math.cos(e) * math.sin(a)))
    return np.asarray(wyn) @ np.asarray(osie).T + np.asarray(srodek)


def _ciala(rasy):
    import copy
    from swiat.postacie import kot_walka as KW
    from swiat.postacie import kot_zwiadowca as KZ
    odn = KZ.odniesienie()
    for rasa in rasy:
        if rasa == "golas":
            p = copy.deepcopy(odn)
            p.zalozone = []
        else:
            p = KW.na_rasie(rasa, "zwiadowca", odn)
            p.zalozone = [z for z in p.zalozone if z[1] != KW.ZACZEP_BRONI]
        p._bryly = None
        yield rasa, p


def kontrola(rasy=CIALA, bronie=None, klipy_luku=KLIPY_LUKU, klipy_procy=KLIPY_PROCY, krok=1, ciala=None, max_pkt=4000):
    """Najmniejsze odstępy (powierzchnia–powierzchnia) w każdej klatce klipów łuku i procy, wiersze
    {(rasa, broń, klip, faza, co): (odstęp, bryła ciała, klatka)}; co: luk / proca (siatka broni), cieciwa / guma,
    strzala, kieszonka, lapa_prawa, lapa_lewa (łapy niezależne od broni: broń „lapy”), miekkie (włosy i wąsy: cokolwiek),
    kat (strzała / kamyk względem celu, stopnie: (kąt, "", klatka)). ciala — gotowe [(rasa, p)] (przeszukanie)."""
    import numpy as np
    from swiat.postacie import kot_walka as KW
    from swiat.postacie import pula_wojownika as PW
    KM = KW.KM
    bronie = list(bronie) if bronie is not None else luki_gry() + list(PROCE)
    wyn = {}

    def zapisz(klucz, od, gdzie, f):
        if klucz not in wyn or od < wyn[klucz][0]:
            wyn[klucz] = (round(float(od), 3), gdzie, f)
    for rasa, p in (ciala if ciala is not None else _ciala(rasy)):
        br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo"]
        # promień otoczki bryły (wstępny odsiew) i punkty łap
        for b in br:
            b.setdefault("_r", float(np.linalg.norm(b["h"])))
        lapy = {}
        for b in br:
            if b["kosc"] in LAPY:
                lapy.setdefault(b["kosc"], []).append(np.array(KM._siatka(b, 0.05)))
        lapy = {k: np.concatenate(v) for k, v in lapy.items()}
        kl_ = {k.nazwa: k for k in p.klipy}
        Wc = {}

        def W_(klip, f):
            if (klip, f) not in Wc:
                Wc[(klip, f)] = {k: (np.asarray(v[0]), np.asarray(v[1]))
                                 for k, v in KM._fk(p, KM._poza_klatki(p, kl_[klip], f)).items()}
            return Wc[(klip, f)]

        def odstepy(W, S, pomin=(), grubosc=0.0):
            """(najmniejszy odstęp od twardych brył, bryła), (… od miękkich) — S: punkty w świecie modelu."""
            lo, hi = S.min(0), S.max(0)
            twarde, miekkie = (9.0, ""), (9.0, "")
            for b in br:
                if b["kosc"] in pomin:
                    continue
                Rk, tk = W[b["kosc"]]
                cw = Rk @ np.asarray(b["c"]) + tk
                if np.any(cw < lo - b["_r"] - 0.5) or np.any(cw > hi + b["_r"] + 0.5):
                    continue
                od = float(PW._odleglosc(b, (S - tk) @ Rk).min()) - grubosc
                if b["n"].startswith(MIEKKIE):
                    if od < miekkie[0]:
                        miekkie = (od, "%s/%s" % (b["n"], b["kosc"]))
                elif od < twarde[0]:
                    twarde = (od, "%s/%s" % (b["n"], b["kosc"]))
            return twarde, miekkie
        # łapy względem ciała (bez ramion) — raz na klip
        klipy_wszystkie = [k for k in tuple(klipy_luku) + tuple(klipy_procy) if k in kl_]
        for klip in klipy_wszystkie:
            for f in range(0, kl_[klip].dlugosc + 1, krok):
                W = W_(klip, f)
                fz = faza(klip, f)
                for kosc, P in lapy.items():
                    S = P @ W[kosc][0].T + W[kosc][1]
                    (od, gdzie), (odm, gm) = odstepy(W, S, RAMIONA)
                    co = "lapa_prawa" if kosc.startswith("Right") else "lapa_lewa"
                    zapisz((rasa, "lapy", klip, fz, co), od, "%s→%s" % (kosc, gdzie), f)
                    zapisz((rasa, "lapy", klip, fz, "miekkie"), odm, "%s→%s" % (kosc, gm), f)
        for id_ in bronie:
            kosc, Rs, ts, P, c, cc = bron_kontroli(p, id_)
            proca = (cc or {}).get("rodzaj") == "proca"
            klipy = klipy_procy if proca else klipy_luku
            lapa_broni = ("RightUpperArm", "RightLowerArm", "RightHand") if proca else \
                ("LeftUpperArm", "LeftLowerArm", "LeftHand")
            if len(P) > max_pkt:
                P = P[np.linspace(0, len(P) - 1, max_pkt).astype(int)]

            def rama(W):
                R, t = W[kosc]
                return R @ Rs, R @ ts + t
            for klip in klipy:
                if klip not in kl_:
                    continue
                pamiec = {}
                for f in range(0, kl_[klip].dlugosc + 1):
                    st = stan(p, rama, cc, klip, f, pamiec, c, "proca" if proca else "luk") if cc else None
                    if f % krok:
                        continue
                    W = W_(klip, f)
                    fz = faza(klip, f)
                    R, t = rama(W)
                    sk = np.asarray(st["skala"]) if st else np.ones(3)
                    S = ((P - c) * sk + c) @ R.T + t
                    (od, gdzie), (odm, gm) = odstepy(W, S, lapa_broni)
                    zapisz((rasa, id_, klip, fz, "proca" if proca else "luk"), od, gdzie, f)
                    zapisz((rasa, id_, klip, fz, "miekkie"), odm, gm, f)
                    if not st:
                        continue
                    # w chwili puszczenia (klatka „puszcza”) cięciwa jest jeszcze w łapce (w grze d0 to położenie łapki
                    # z ostatniej klatki obrazu przed puszczeniem), odrywa się od niej dopiero w następnych klatkach
                    trzyma = st["waga"] > 0 or (f <= KLATKI[klip]["puszcza"] if klip in KLATKI else False)
                    wolna = "LeftHand" if proca else "RightHand"
                    pomin = (wolna,) if trzyma else ()
                    pr = max(cc.get("promien") or 0.0, (0.05 if proca else SZEROKOSC_MIN) / 2.0)
                    Sc = np.vstack([_odcinek_pkt(st["gora"], st["naciag"]), _odcinek_pkt(st["naciag"], st["dol"])])
                    (od, gdzie), (odm, gm) = odstepy(W, Sc, pomin, pr)
                    if trzyma:
                        # cięciwa / gumka przy łapie, która ją trzyma (≤ 0,3 od naciągu): bez przedramienia tej łapy
                        # (cięciwa wchodzi w łapkę tuż przy nadgarstku); dalej — z przedramieniem
                        blisko = np.linalg.norm(Sc - np.asarray(st["naciag"]), axis=1) < 0.3
                        (od, gdzie), (odm, gm) = odstepy(W, Sc[~blisko], pomin, pr)
                        (od2, gdzie2), (odm2, gm2) = odstepy(W, Sc[blisko], pomin + (wolna.replace("Hand", "LowerArm"),),
                                                             pr)
                        if od2 < od:
                            od, gdzie = od2, gdzie2
                        if odm2 < odm:
                            odm, gm = odm2, gm2
                    co = "guma" if proca else "cieciwa"
                    zapisz((rasa, id_, klip, fz, co), od, gdzie, f)
                    zapisz((rasa, id_, klip, fz, "miekkie"), odm, gm, f)
                    if proca:
                        widly = np.asarray(st["widly"])
                        nac = np.asarray(st["naciag"])
                        d = nac - widly
                        if np.linalg.norm(d) > 0.3 and st["waga"] >= 1:
                            kier = _n(widly - nac)
                            zapisz((rasa, id_, klip, fz, "kat"), math.degrees(math.acos(min(1.0, kier[2]))), "", f)
                        if st.get("kamyk"):
                            from swiat.test_walki2.testy import plansza_cieciwy as PC  # noqa: F401
                            o = PC._osie(_n(d) if np.linalg.norm(d) > 1e-3 else np.array([0.0, -1.0, 0.0]))
                            k = cc.get("kieszonka") or {"rozmiar": [0.24, 0.16, 0.2]}
                            Sk = _elipsoida(nac, np.asarray(o).T, [v / 2.0 for v in k["rozmiar"]])
                            # kieszonka w łapce: bez łapy, która ją trzyma, i jej przedramienia
                            pk = pomin + (("LeftLowerArm",) if trzyma else ())
                            (od, gdzie), (odm, gm) = odstepy(W, Sk, pk)
                            zapisz((rasa, id_, klip, fz, "kieszonka"), od, gdzie, f)
                    elif st["strzala"] is not None:
                        nock, kier = st["strzala"]
                        zapisz((rasa, id_, klip, fz, "kat"), math.degrees(math.acos(min(1.0, float(kier[2])))), "", f)
                        # drzewce (0,1 × 0,1) od nocka do grotu (1,89): bez łapy na cięciwie i pięści na łuku (strzała
                        # leży na pięści); lotki — krzyż dwóch płytek 0,3 × 0,03 przy nocku (0,02–0,34 od nocka, osie
                        # jak w CieciwaLuku: X poziomo, Y w górę), także bez przedramienia łapy na cięciwie (lotki
                        # przy nocku dotykają łapy, która go trzyma — jak u łucznika)
                        Sd = nock + kier[None, :] * np.linspace(0.05, 1.89, 38)[:, None]
                        from swiat.test_walki2.testy import plansza_cieciwy as PC
                        X, Y, _Z = (np.asarray(v) for v in PC._osie(kier))
                        Sl = np.asarray([nock + kier * t + osx * s_ for t in np.linspace(0.02, 0.34, 6)
                                         for s_ in np.linspace(-0.15, 0.15, 9) for osx in (X, Y)])
                        pom = ("RightHand", "LeftHand")
                        (od, gdzie), (odm, gm) = odstepy(W, Sd, pom, 0.05)
                        (od2, gdzie2), (odm2, gm2) = odstepy(W, Sl, pom + ("RightLowerArm",), 0.015)
                        if od2 < od:
                            od, gdzie = od2, gdzie2 + " (lotki)"
                        zapisz((rasa, id_, klip, fz, "strzala"), od, gdzie, f)
                        zapisz((rasa, id_, klip, fz, "miekkie"), min(odm, odm2), gm if odm <= odm2 else gm2, f)
    return wyn


def wypisz_kontrole(wyn, plik=None, naglowek=""):
    """Tabela: broń × klip × faza, kolumny co, najmniejszy odstęp z obu ciał (ciało, bryła, klatka)."""
    wiersze = {}
    for (rasa, bron, klip, fz, co), (od, gdzie, f) in wyn.items():
        k = (bron, klip, fz)
        w = wiersze.setdefault(k, {})
        if co not in w or (od < w[co][0] if co != "kat" else od > w[co][0]):
            w[co] = (od, gdzie, f, rasa)
    linie = [naglowek] if naglowek else []
    zle = []
    kolejnosc = {f: i for i, f in enumerate(FAZY)}
    for (bron, klip, fz) in sorted(wiersze, key=lambda k: (k[0] != "lapy", k[0], k[1], kolejnosc.get(k[2], 99))):
        for co, (od, gdzie, f, rasa) in sorted(wiersze[(bron, klip, fz)].items()):
            zly = co not in ("kat", "miekkie") and od < MARGINES
            if zly:
                zle.append((bron, klip, fz, co, od))
            linie.append("%-22s %-10s %-10s %-10s %+7.3f %-8s kl.%-3d %s%s" % (
                bron, klip, fz, co, od, rasa, f, gdzie, "   <-- PONIŻEJ %.2f" % MARGINES if zly else ""))
    tekst = "\n".join(linie)
    if plik:
        os.makedirs(os.path.dirname(plik), exist_ok=True)
        with open(plik, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(tekst + "\n")
    return tekst, zle


def podsumowanie(wyn):
    """{(co, faza): (odstęp, broń, klip, ciało, klatka, bryła)} — najmniejszy odstęp z wszystkich broni i ciał."""
    s = {}
    for (rasa, bron, klip, fz, co), (od, gdzie, f) in wyn.items():
        k = (co, fz)
        if co == "kat":
            if k not in s or od > s[k][0]:
                s[k] = (od, bron, klip, rasa, f, gdzie)
        elif k not in s or od < s[k][0]:
            s[k] = (od, bron, klip, rasa, f, gdzie)
    return s


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if "--kontrola" in sys.argv:
        a = sys.argv[1:]
        rasy = a[a.index("--rasy") + 1].split(",") if "--rasy" in a else CIALA
        bronie = a[a.index("--bronie") + 1].split(",") if "--bronie" in a else None
        wyj = a[a.index("--wyj") + 1] if "--wyj" in a else os.path.join(
            REPO, "swiat", "postacie", "wynik", "kot_zwiadowca", "cieciwa", "kontrola.txt")
        wyn = kontrola(rasy=rasy, bronie=bronie)
        tekst, zle = wypisz_kontrole(wyn, wyj, "Łuk i proca Kota-Zwiadowcy — najmniejszy odstęp powierzchni w każdej "
                                     "fazie (swiat/test_walki2/cieciwa.py --kontrola; ciała: %s; ujemny = wchodzi; "
                                     "wymóg ≥ %+.2f; kat = stopnie od kierunku do celu)" % (",".join(rasy), MARGINES))
        s = podsumowanie(wyn)
        print("Najmniejsze odstępy (wszystkie bronie i ciała):")
        for (co, fz) in sorted(s, key=lambda k: (k[0], FAZY.index(k[1]) if k[1] in FAZY else 99)):
            od, bron, klip, rasa, f, gdzie = s[(co, fz)]
            print("  %-11s %-10s %+7.3f  %s %s %s kl.%d %s" % (co, fz, od, bron, klip, rasa, f, gdzie))
        print("poniżej %.2f: %d wierszy -> %s" % (MARGINES, len(zle), wyj))
        return 1 if zle else 0
    for klip, k in KLATKI.items():
        n = k["puszcza"] + 10
        print(klip, k, " ".join("%d:%s" % (f, ("%.2f" % waga_naciagu(klip, f)[0]) if waga_naciagu(klip, f)[1] is None
                                            else "d%+.2f" % drganie(waga_naciagu(klip, f)[1])) for f in range(n)))
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie import bronie_klas as BK
    luki = [i for i in BG.AKTORZY if BG.AKTORZY[i]["chwyt"] == "luk"] + [b[0] for b in BK.BRONIE if b[3] == "luk"]
    for i in luki:
        print(i, json.dumps(cieciwa_broni(i), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
