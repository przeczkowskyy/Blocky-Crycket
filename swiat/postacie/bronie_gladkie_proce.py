# -*- coding: utf-8 -*-
"""BRONIE GŁADKIE — PROCE ZWIADOWCY z gumką i koszyczkiem (Karol 5.12.2026 po pierwszym przejeździe gry: „trzeba lekko
poprawić proce”). Status: propozycja (ocena Karola na planszy przed/po).

Dwie proce Zwiadowcy według ikon UI, gładko:
  zwiad_proca_z_galezi   — broń STARTOWA: brązowy konar w Y (trzon, dwa ramiona z linii środkowych ikony, czerwone
                           owijki pod ściętymi końcami, pierścienie kory); ikona nie ma gumki, więc czerwona gumka
                           (kolor owijek) i skórzany koszyczek są dodane jak w całej grze (w grze to i tak jedyna proca
                           z kamykiem w skórce)
  bagno_proca_z_drewna   — ten sam konar co w bronie_gladkie_bagno.proca_z_drewna (bez zmian siatki drewna), ale
                           zielona gumka i zielona siateczka-koszyczek z ikony wracają (dawniej koszyczek był białą
                           kulką z Roblox, a render planszy nie pokazywał nic)

Jak to działa w grze (nie ruszamy klientów walki):
  • gumka to dwa Beam (Guma_Gorna, Guma_Dolna) od końców ramion (zaczepy Guma_Gora, Guma_Dol) do zaczepu Guma_Naciag;
    w spoczynku Guma_Naciag = Guma_Srodek (środek koszyczka), w walce naciąga go lewa łapa (CieciwaLuku.luau) —
    gumka NIE jest w siatce drewna (bronie_gladkie.guma_osobno);
  • koszyczek to teraz SIATKA Guma_Kieszonka w tym samym GLB (gładkie jajko z zielonymi południkami i równoleżnikami
    albo skórzane ze szwami) — bronie_klas_roblox.py wstawia ją jako część uchwytu ze spawem RuchEfektu, a CieciwaLuku
    przesuwa ją za gumką jak dawną kulkę. Kamyk (Guma_Kamyk) zostaje częścią z Roblox.

    python -B swiat/postacie/bronie_gladkie_proce.py wszystko      # Blender: GLB, rendery, kontrola, plansze
    python -B swiat/postacie/bronie_gladkie_proce.py pochylenie    # szukanie pochylenia w łapie (siatka kątów)
    python -B swiat/postacie/bronie_gladkie_proce.py przedpo       # plansza zbiorcza przed / po obu proc
"""
import json
import math
import os
import subprocess
import sys
import time

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

BG = None
TIP_Z = {"lewy": 1.0, "prawy": -0.8}        # z końca gumki w ułamku promienia owijki (Bagno: lewa z przodu, prawa z tyłu)
SR_NADPISZ = {}                              # {id: [x, y, z]} — położenie koszyczka w spoczynku (szukanie, komenda polozenie)
IKONA_ZWIAD = os.path.join(TU, "wynik", "bronie_klas", "ikony", "zwiad_proca_z_galezi_ikona").replace("\\", "/")
SKRYPT = os.path.join(TU, "bronie_gladkie_proce_blender.py")
POUCH = "Guma_Kieszonka"                     # nazwa siatki koszyczka w GLB (= nazwa części uchwytu w Roblox)


def _bg():
    global BG
    if BG is None:
        from swiat.postacie import bronie_gladkie as _m
        BG = _m
    return BG


def _b():
    from swiat.postacie import bronie_gladkie_bagno as B
    return B


def _r(v, n=4):
    return round(float(v), n)


# =========================================================================== koszyczek: siatka poza drewnem
def koszyczek(srodek, rx, ry, rz, rodzaj):
    """Koszyczek procy jako OSOBNA SIATKA `Guma_Kieszonka`: elipsoida obrotowa wokół osi Z broni (kierunek naciągu — w walce
    CieciwaLuku obraca część tak, że −Z patrzy od widełek, więc kształt symetryczny względem osi Z nie zależy od
    obrotu importera). rodzaj: "siatka" (zielone południki i równoleżniki na białym, jak ikona Bagna) albo
    "skora" (szwy i łata skórzanego koszyczka)."""
    B = _b()
    N = 22
    pk, a, b = [], [], []
    for i in range(N + 1):
        u = -0.965 + 1.93 * i / N
        f = math.sqrt(max(0.0, 1.0 - u * u))
        pk.append([_r(srodek[0]), _r(srodek[1]), _r(srodek[2] + rz * u)])
        a.append(_r(max(0.02, rx * f)))
        b.append(_r(max(0.02, ry * f)))
    if rodzaj == "siatka":
        tony = (B.poludniki(8, "zielony", 14.0, 7.5) + B.pasy(0.1, 0.94, 6, "zielony", 0.34) +
                [{"ton": "zielony_ciemny", "t": [0.0, 0.05]}, {"ton": "zielony_ciemny", "t": [0.95, 1.0]}])
        ton = "siatka"
    else:
        tony = ([{"ton": "skora_jasna", "kat": [200, 260], "t": [0.18, 0.82]},
                 {"ton": "skora_szew", "t": [0.47, 0.53]}, {"ton": "skora_szew", "t": [0.25, 0.28]},
                 {"ton": "skora_szew", "t": [0.72, 0.75]},
                 {"ton": "skora_ciemna", "t": [0.0, 0.06]}, {"ton": "skora_ciemna", "t": [0.94, 1.0]}])
        ton = "skora"
    return {"typ": "loft", "nazwa": "koszyczek", "siatka": POUCH, "punkty": pk, "a": a, "b": b, "n": 2.0, "segm": 24,
            "szer": (1, 0, 0), "konce": ["kopula", "kopula"], "kopula": 1.0, "ton": ton, "tony": tony,
            "bez_decymacji": True}


def gumki(tip_l, tip_p, srodek, r, ton, ton_jasny):
    """Dwie gumki (tylko dane dla guma_osobno): od końców ramion do środka koszyczka; prawa za lewym ramieniem."""
    B = _b()
    wyn = []
    for strona, tip in (("lewy", tip_l), ("prawy", tip_p)):
        mid = [(tip[0] + srodek[0]) / 2, (tip[1] + srodek[1]) / 2, (tip[2] + srodek[2]) / 2]
        wyn.append(B.rurka("gumka " + strona, [tip, mid, srodek], r, ton, [{"ton": ton_jasny, "kat": [60, 120]}],
                           konce=("plaski", "plaski")))
    return wyn


# =========================================================================== ZWIADOWCA 1: Proca z Gałęzi (z ikony)
def proca_z_galezi():
    """Brązowy konar w Y z ikony: trzon z pierścieniami kory, dwa ramiona (linie środkowe i grubość z ikony wiersz po
    wierszu), czerwone owijki pod ściętymi końcami (dwa pasy z ciemną szczeliną jak na ikonie), jasne ścięcia.
    Gumka czerwona i skórzany koszyczek: poza siatką drewna (w grze Beam + część Guma_Kieszonka). Chwyt w połowie trzonu,
    widełki w górę."""
    import numpy as np
    import cv2
    B = _b()
    bg = _bg()
    bg.FOLDER_IKON = os.path.join(REPO, "assets", "processed", "ZestawyIkony")
    # ikona leży poza folderem zestawów — ścieżka bezwzględna działa w os.path.join
    im = B.ikona_cala(IKONA_ZWIAD)
    alfa = im[..., 3] > 128
    czerwone = bg.maska(im, h=(345, 14), s=(0.55, 1), v=(0.6, 1), domknij=1)
    czerwone_o = bg.maska(im, h=(345, 14), s=(0.55, 1), v=(0.6, 1), domknij=2, otworz=3)   # pasy bez rozsianych kropek
    drewno0 = (bg.maska(im, h=(8, 42), s=(0.28, 1.0), v=(0.16, 0.8)) & ~czerwone) | czerwone
    jasne = bg.maska(im, h=(15, 50), s=(0.1, 0.65), v=(0.7, 1.0))
    drewno = bg.maska(np.dstack([im[..., :3], (((drewno0 | jasne) & alfa) * 255).astype(np.uint8)]), domknij=4)
    ys_a = np.nonzero(alfa.any(1))[0]
    y_top, y_dol = int(ys_a.min()), int(ys_a.max())
    yd = np.nonzero(drewno.any(1))[0]
    yw0, yw1 = int(yd.min()), int(yd.max())

    def jeden(y):
        return len([o for o in B.odcinki(drewno[y]) if o[1] - o[0] >= 12]) == 1
    y_kr = next(y for y in range(int(yw0 + 0.3 * (yw1 - yw0)), yw1) if all(jeden(y + k) for k in range(6)))
    s = 1.72 / float(y_dol - y_top)
    yh, Lh, Rh = bg.profil_szerokosci(drewno, y_kr + 2, yw1 - 2, tol=3.0, zewnatrz=True)
    x_dziel = float(np.median((Lh[:25] + Rh[:25]) / 2))
    Lh, Rh = bg.wygladz(Lh, 9), bg.wygladz(Rh, 9)
    yg = (y_kr + yw1) / 2.0
    xg = float(np.interp(yg, yh, (Lh + Rh) / 2))
    S = bg.Skala(s, xg, yg)
    czesci = []
    tony_d = [{"ton": "kora_ciemna", "kat": [300, 60]}, {"ton": "kora_jasna", "kat": [150, 210]}]
    # trzon: od dołu do rozwidlenia, z pierścieniami kory (progi z ikony: ciemne wcięcia w poprzek)
    j = B.probki(len(yh), 10)[::-1]
    pt = [S.p((Lh[i] + Rh[i]) / 2, yh[i]) for i in j]
    rt = [_r(S.d((Rh[i] - Lh[i]) / 2 + 1.5)) for i in j]
    pt.append(S.p((Lh[0] + Rh[0]) / 2, y_kr - 22))
    rt.append(_r(rt[-1] * 1.05))
    y_gora_trzonu = y_kr - 22.0
    pierscienie = []
    for y_p in (yw1 - 0.2 * (yw1 - y_kr), yw1 - 0.58 * (yw1 - y_kr)):
        t0 = (yw1 - y_p) / (yw1 - y_gora_trzonu)
        pierscienie.append({"ton": "kora_ciemna", "t": [_r(t0 - 0.018), _r(t0 + 0.018)]})
    czesci.append({"typ": "loft", "nazwa": "trzon", "punkty": pt, "a": rt, "b": [_r(r * 0.94) for r in rt], "n": 2.0,
                   "segm": 16, "szer": (1, 0, 0), "konce": ["plaski", "kopula"], "ton": "kora",
                   "tony": tony_d + pierscienie + [{"ton": "ciecie", "koniec": True, "t": [0.0, 0.3]}],
                   "waga_budzetu": 1.0})
    ramiona = {}
    tipy = {}
    for strona in ("lewy", "prawy"):
        ys, xs, ws = B.srodki(drewno, yw0 + 2, y_kr + 2, "najdluzszy", min_dl=6,
                              x_do=x_dziel if strona == "lewy" else None, x_od=x_dziel if strona == "prawy" else None)
        xs = bg.wygladz(xs, 9)
        ws = bg.wygladz(B.poprawka_skosu(xs, ys, ws), 9)
        jj = B.probki(len(ys), 10)[::-1]
        pr = [S.p((Lh[0] + Rh[0]) / 2, y_kr + 12)] + [S.p(xs[i], ys[i]) for i in jj]
        rr = [_r(rt[-1] * 0.9)] + [_r(max(0.06, S.d(ws[i] / 2 + 1.5))) for i in jj]
        r_med = float(np.median(rr[2:-2]))
        rr = [rr[0]] + [_r(min(v, 1.1 * r_med)) for v in rr[1:]]          # przy rozwidleniu szerokość obejmuje oba ramiona
        rr = rr[:-3] + [_r(max(v, 0.92 * r_med)) for v in rr[-3:]]        # ścięty koniec ramienia nie zwęża się
        czesci.append({"typ": "loft", "nazwa": "ramie " + strona, "punkty": pr, "a": rr, "b": [_r(r * 0.94) for r in rr],
                       "n": 2.0, "segm": 14, "szer": (1, 0, 0), "konce": ["kopula", "plaski"], "ton": "kora",
                       "tony": tony_d + [{"ton": "ciecie", "koniec": True, "t": [0.7, 1.0]}], "waga_budzetu": 1.0})
        # owijka: czerwone wiersze przy końcu ramienia (dwa pasy ze szczeliną)
        xc = lambda y: int(np.interp(y, ys, xs))        # noqa: E731
        y_k0 = int(ys.min())                              # koniec ramienia (prawe jest niższe niż lewe)
        wz = [y for y in range(y_k0, int(y_k0 + 0.6 * (y_kr - y_k0)))
              if czerwone_o[y, max(0, xc(y) - 36):xc(y) + 36].sum() > 12]
        if wz:
            o0, o1 = min(wz), max(wz)
            yo = np.linspace(o1 - 0.14 * (o1 - o0), o0 + 0.14 * (o1 - o0), 7)
            po = [S.p(float(np.interp(y, ys, xs)), y) for y in yo]
            ro = [_r(max(0.06, S.d(float(np.interp(y, ys, ws)) / 2 + 1.5)) + 0.014) for y in yo]
            czesci.append({"typ": "loft", "nazwa": "owijka " + strona, "punkty": po, "a": ro, "b": ro, "n": 2.0,
                           "segm": 14, "szer": (1, 0, 0), "konce": ["plaski", "plaski"], "ton": "guma",
                           "tony": [{"ton": "guma_ciemna", "t": [0.45, 0.55]}, {"ton": "guma_jasna", "kat": [150, 210]},
                                    {"ton": "guma_ciemna", "kat": [300, 60]}],
                           "bez_decymacji": True})
            r_ow = max(ro)
            tipy[strona] = [S.x(float(np.interp(o1, ys, xs))) + (0.5 if strona == "lewy" else -0.5) * r_ow, S.y(o1),
                            0.8 * r_ow]                    # gumka wychodzi z przodu owijki, nie z wnętrza drewna
        ramiona[strona] = (ys, xs, ws)
    # gumka: od dolnego brzegu owijek (zatrzask pod owijką) do koszyczka, który wisi między ramionami przed licem
    tl, tp = tipy["lewy"], tipy["prawy"]
    # koszyczek w spoczynku: między ramionami, przed licem (z > 0), na wysokości końców ramion — przeszukanie położeń
    # (wymóg: odstęp gumki i koszyczka od ciała Kota-Zwiadowcy w całej walce, swiat/test_walki2/cieciwa.py): niżej albo
    # w płaszczyźnie widełek (z = 0) koszyczek wchodził w tułów i przedramię w klatkach przed sięgnięciem
    sr = SR_NADPISZ.get("zwiad_proca_z_galezi") or [_r((tl[0] + tp[0]) / 2.0), 0.70, 0.30]
    czesci += gumki([_r(v) for v in tl], [_r(v) for v in tp], sr, 0.025, "guma", "guma_jasna")
    czesci.append(koszyczek(sr, 0.12, 0.09, 0.16, "skora"))
    paleta = {"kora": "7A4B2E", "kora_ciemna": "52331F", "kora_jasna": "9A6840", "ciecie": "F2CE9F",
              "guma": "D9362C", "guma_ciemna": "A0241C", "guma_jasna": "F0594A",
              "skora": "6B4423", "skora_jasna": "8A5E34", "skora_szew": "3D2612", "skora_ciemna": "4A2E16"}
    return {"id": "zwiad_proca_z_galezi", "klucz": IKONA_ZWIAD, "paleta": paleta, "budzet": 3200,
            "czesci": czesci, "zaczep": "RightGripAttachment", "skala_px": s,
            "ujecia": [{"nazwa": "przod", "obrot": (0, 0, -20), "kamera": (0.0, 0.15, 1.0)},
                       {"nazwa": "bok", "obrot": (0, 80, -20), "kamera": (0.0, 0.15, 1.0)},
                       {"nazwa": "trzy_czwarte", "obrot": (-25, -40, -15), "kamera": (0.0, 0.1, 1.0)}]}


# =========================================================================== ZWIADOWCA 2: Proca z Wyrzuconego Drewna
def proca_z_drewna():
    """Siatka drewna i owijek jak w bronie_gladkie_bagno.proca_z_drewna (bez zmian); gumka zielona od owijek do środka
    koszyczka i koszyczek jako zielona siateczka (osobna siatka Guma_Kieszonka) w miejscu koszyczka z ikony."""
    B = _b()
    d = B.proca_z_drewna()
    stare = {c["nazwa"]: c for c in d["czesci"]}
    kosz = stare["koszyczek"]
    P = kosz["punkty"]
    # środek koszyczka z ikony: środek linii środkowej siateczki, na osi X ramion (jak dawniej Guma_Srodek)
    cx = sum(p[0] for p in P) / len(P)
    cy = sum(p[1] for p in P) / len(P)
    # koszyczek z ikony wisi na lewo od trzonu, ale w płaszczyźnie widełek (z = 0) w spoczynku wchodził w przedramię
    # Kota (−0,06 studa); przeszukanie położeń: wyżej (y 0,7) i przed licem (z 0,35) — odstęp ≥ +0,08
    sr = SR_NADPISZ.get("bagno_proca_z_drewna") or [_r(cx), 0.70, 0.35]
    nowe = []
    for c in d["czesci"]:
        if c["nazwa"] == "koszyczek":
            continue
        if c["nazwa"] in ("gumka lewy", "gumka prawy"):
            lewa = c["nazwa"] == "gumka lewy"
            r_ow = max(stare["owijka " + ("lewy" if lewa else "prawy")]["a"])
            tip = c["punkty"][0]
            # gumka wychodzi z owijki od wewnętrznej strony: lewa z przodu, prawa z tyłu — jak na ikonie biegnie za lewym
            # ramieniem (promień ramienia ok. 0,13, więc w połowie drogi z = −0,17 mija drewno)
            tip = [_r(tip[0] + (0.5 if lewa else -0.5) * r_ow), tip[1], _r(TIP_Z["lewy" if lewa else "prawy"] * r_ow)]
            c = dict(c)
            c["punkty"] = [tip, [_r((tip[0] + sr[0]) / 2), _r((tip[1] + sr[1]) / 2), 0.05 if lewa else -0.17], sr]
        nowe.append(c)
    nowe.append(koszyczek(sr, 0.15, 0.13, 0.18, "siatka"))
    d["czesci"] = nowe
    d["paleta"] = dict(d["paleta"], zielony_ciemny=d["paleta"].get("zielony_ciemny", "3F7750"))
    return d


# =========================================================================== katalog
BRONIE = {"zwiad_proca_z_galezi": proca_z_galezi, "bagno_proca_z_drewna": proca_z_drewna}
_PROCA = {"aktor": "kot_zwiadowca", "chwyt": "proca", "klipy": ("idle", "chod", "atak_proca"),
          "atak": ("atak_proca", 16), "spoczynek": ("idle", 0), "kamera": (-0.8, 0.22, 0.75),
          "kamera_ataku": (0.45, 0.22, 0.9)}          # od strony lewej łapy kota — widać, jak naciąga gumkę
AKTORZY = {"zwiad_proca_z_galezi": dict(_PROCA), "bagno_proca_z_drewna": dict(_PROCA)}
NAZWY = {"zwiad_proca_z_galezi": "Proca z Gałęzi", "bagno_proca_z_drewna": "Proca z Wyrzuconego Drewna"}
KLUCZE = {"zwiad_proca_z_galezi": IKONA_ZWIAD}
# pochylenie w łapie: wpis Bagna (15, 40, 15, 0) zostaje; dla nowej Procy z Gałęzi wynik szukania siatki (komenda pochylenie)
POCHYLENIE = {}


def zarejestruj(bg):
    """Wpisy w katalogu bronie_gladkie (wywołuje bronie_gladkie._dolacz_krainy, po module Bagna — Proca z Wyrzuconego
    Drewna dostaje wersję z koszyczkiem-siatką)."""
    global BG
    BG = bg
    bg.BRONIE.update(BRONIE)
    bg.AKTORZY.update(AKTORZY)
    bg.NAZWY.update(NAZWY)
    bg.POCHYLENIE.update(POCHYLENIE)
    if hasattr(bg, "KLUCZE"):
        bg.KLUCZE.update(KLUCZE)


# =========================================================================== Blender (własny skrypt: wiele siatek, gumka)
def buduj(ids, tmp):
    """Jak bronie_gladkie.buduj, ale własny skrypt Blendera (siatka koszyczka w GLB, gumka i koszyczek na planszach,
    kot z gumką naciągniętą w ataku)."""
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    bg = _bg()
    os.makedirs(bg.WYNIK, exist_ok=True)
    opisy = [BRONIE[i]() for i in ids]
    for d in opisy:                                     # gumka poza siatką drewna (jak w bronie_gladkie.blender)
        d["guma"] = bg.guma_osobno(d, bg.WYNIK)
    wywolaj({"wyj": bg.WYNIK, "tmp": tmp, "bronie": opisy}, tmp)
    with open(os.path.join(tmp, "bronie_wynik.json"), encoding="utf-8") as f:
        wynik = json.load(f)
    koty = []
    for i in ids:
        w = bg.AKTORZY[i]
        p, kosc, R0, t0, _kor = bg.kot_z_bronia(i, klipy=w["klipy"])
        kosc_l, _R, t_l = p._ramka_zaczepu("LeftGripAttachment")
        pak = os.path.join(tmp, "kot_%s.json" % i)
        zapisz_json(pakiet([p]), pak)
        cc = bg.cieciwa(i)
        for poza, (klip, klatka) in (("spoczynek", w["spoczynek"]), ("atak", w["atak"])):
            koty.append({"plik_pakietu": pak, "id_modelu": p.id, "akcesorium": "bron_atrapa", "glb": wynik[i]["glb"],
                         "kosc": kosc, "R0": R0, "t0": t0, "klip": klip, "klatka": klatka,
                         "kierunek": w.get("kamera_ataku", w["kamera"]) if poza == "atak" else w["kamera"],
                         "tmp": tmp, "wyj": os.path.join(tmp, "%s_kot_%s.jpg" % (i, poza)), "rozmiar": 760,
                         "guma": cc, "naciag": poza == "atak", "lapa": {"kosc": kosc_l, "t": [float(v) for v in t_l]}})
    wywolaj({"wyj": bg.WYNIK, "tmp": tmp, "koty": koty}, tmp)
    p_tr = os.path.join(bg.WYNIK, "trojkaty.json")
    tr = {}
    if os.path.isfile(p_tr):
        with open(p_tr, encoding="utf-8") as f:
            tr = json.load(f)
    tr.update({i: wynik[i]["trojkaty"] for i in ids})
    with open(p_tr, "w", encoding="utf-8", newline="\n") as f:
        json.dump(tr, f, ensure_ascii=False, indent=1)
    return wynik


def wywolaj(opis, tmp):
    from swiat.biblioteka.podglad import blender_exe, zajmij_blender, zwolnij_blender
    sciezka = os.path.join(tmp, "opis.json")
    with open(sciezka, "w", encoding="utf-8") as f:
        json.dump(opis, f, ensure_ascii=False)
    blok = zajmij_blender()
    try:
        t0 = time.time()
        r = subprocess.run([blender_exe(), "-b", "--factory-startup", "--python-exit-code", "1", "--python", SKRYPT,
                            "--", "--opis", sciezka], capture_output=True, timeout=30 * 60,
                           creationflags=0x08000000 if os.name == "nt" else 0)
    finally:
        zwolnij_blender(blok)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    for linia in out.splitlines():
        if linia.startswith("GLADKIE |"):
            print(linia)
    if r.returncode != 0:
        print("\n".join(out.splitlines()[-40:]))
        raise SystemExit("Blender: błąd (kod %d)" % r.returncode)
    print("Blender: %.0f s" % (time.time() - t0))


def plansza(id_, tmp, kontr, trojkaty):
    """Plansza sztuki: ikona | przód | bok | 3/4 (górny rząd), kot w spoczynku | kot w ataku (naciągnięta gumka) |
    kontrola odstępu (dolny rząd). Zapis: wynik/bronie_gladkie/<id>_proce_plansza.jpg."""
    from PIL import Image, ImageDraw
    bg = _bg()
    fn, fb, fs = bg._czcionki()
    K, KH = 460, 470
    W, H = 4 * K, 74 + 2 * (KH + 40) + 64
    im = Image.new("RGB", (W, H), "#1d1729")
    dr = ImageDraw.Draw(im)
    w = bg.AKTORZY[id_]
    dr.text((18, 14), "%s — gładko z ikony UI, z gumką i koszyczkiem" % bg.NAZWY[id_], font=fb, fill="#ffffff")
    ik = bg.KLUCZE[id_]
    ikon = Image.open((ik if os.path.isabs(ik) else os.path.join(bg.FOLDER_IKON, ik)) + ".png").convert("RGBA")
    rzad1 = [("Ikona z UI", ikon),
             ("Model — przód (z gumką)", Image.open(os.path.join(tmp, id_ + "_przod.png")).convert("RGBA")),
             ("Model — bok", Image.open(os.path.join(tmp, id_ + "_bok.png")).convert("RGBA")),
             ("Model — 3/4", Image.open(os.path.join(tmp, id_ + "_trzy_czwarte.png")).convert("RGBA"))]
    rzad2 = [("Kot-Zwiadowca — spoczynek (gumka w spoczynku)", Image.open(os.path.join(tmp, id_ + "_kot_spoczynek.jpg"))),
             ("Kot — atak (atak_proca kl. %d): gumka naciągnięta" % w["atak"][1],
              Image.open(os.path.join(tmp, id_ + "_kot_atak.jpg")))]
    for r, rzad in enumerate((rzad1, rzad2)):
        y0 = 74 + r * (KH + 40)
        for c, (podpis, ob) in enumerate(rzad):
            x0 = c * K
            dr.rounded_rectangle((x0 + 8, y0, x0 + K - 8, y0 + KH + 30), radius=12, fill="#2c2540")
            dr.text((x0 + 20, y0 + 6), podpis, font=fs, fill="#ffffff")
            bg._wklej(im, ob, x0 + 16, y0 + 38, K - 32, KH - 14)
    x0 = 2 * K
    dr.rounded_rectangle((x0 + 8, 74 + KH + 40, x0 + 2 * K - 8, 74 + KH + 40 + KH + 30), radius=12, fill="#2c2540")
    dr.text((x0 + 20, 74 + KH + 46), "Kontrola chwytu i odstępu od ciała (margines ≥ +0,05)", font=fs, fill="#ffffff")
    y = 74 + KH + 90
    for k, v in kontr.items():
        dr.text((x0 + 24, y), "%-11s odstęp %+.2f studa  (%s, kl. %d)" % (k, v["odstep"], v["bryla"], v["klatka"]),
                font=fn, fill="#d8d0f0" if v["odstep"] >= 0.05 else "#ff9090")
        y += 28
        dr.text((x0 + 24, y), "              ziemia %+.2f studa" % v["ziemia"], font=fn, fill="#b8b0d0")
        y += 34
    zaczep, pos, ob = bg.korekta(id_)
    dr.text((x0 + 24, y + 6), "chwyt: środek pięści w połowie trzonu, %s" % zaczep, font=fn, fill="#cfc6e6")
    dr.text((x0 + 24, y + 34), "obrót w łapie %s" % (tuple(round(v, 1) for v in ob),), font=fn, fill="#cfc6e6")
    dr.text((x0 + 24, y + 62), "%d trójkątów drewna + koszyczek (osobna siatka)" % trojkaty, font=fn, fill="#cfc6e6")
    cel = os.path.join(bg.WYNIK, id_ + "_proce_plansza.jpg")
    im.save(cel, quality=90)
    return cel


def przedpo(cel=None):
    """Plansza zbiorcza przed / po obu proc: ikona | PRZED (kot ze starym modelem) | PO: model z gumką i koszyczkiem |
    PO: kot w spoczynku | PO: kot w ataku. „Przed” bierze z planszy sprzed zmiany (Zwiad: na_kocie_zwiad_proca_z_galezi_
    plansza.jpg, kwadrat lewy górny; Bagno: bagno_proca_z_drewna_plansza.jpg, kafel „na kocie”), „po” z nowych plansz
    <id>_proce_plansza.jpg (kafle po współrzędnych układu plansza() — K=460, KH=470). Zapis: wynik/bronie_gladkie/
    proce_przed_po_plansza.jpg."""
    from PIL import Image, ImageDraw
    bg = _bg()
    fn, fb, fs = bg._czcionki()
    stare = {"zwiad_proca_z_galezi": (os.path.join(bg.WYNIK, "..", "bronie_klas", "na_kocie_zwiad_proca_z_galezi_plansza.jpg"),
                                      (0, 0, 450, 450)),
             "bagno_proca_z_drewna": (os.path.join(bg.WYNIK, "bagno_proca_z_drewna_plansza.jpg"), (16, 636, 444, 1064))}
    kafel = {"ikona": (16, 112, 444, 570), "model": (480, 112, 904, 570), "spoczynek": (16, 636, 444, 1064),
             "atak": (476, 636, 904, 1064)}
    kol = [("Ikona z UI", None), ("PRZED — stary model", None), ("PO — model z gumką i koszyczkiem", "model"),
           ("PO — kot w spoczynku", "spoczynek"), ("PO — kot w ataku (gumka naciągnięta)", "atak")]
    K, KH = 440, 440
    W, H = 5 * K, 70 + 2 * (KH + 56) + 20
    im = Image.new("RGB", (W, H), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((18, 14), "Proce — przed i po: gumka i koszyczek, modele gładkie z ikon", font=fb, fill="#ffffff")
    for r, id_ in enumerate(("zwiad_proca_z_galezi", "bagno_proca_z_drewna")):
        y0 = 70 + r * (KH + 56)
        nowa = Image.open(os.path.join(bg.WYNIK, id_ + "_proce_plansza.jpg")).convert("RGB")
        sciezka, box = stare[id_]
        for c, (podpis, klucz) in enumerate(kol):
            x0 = c * K
            dr.rounded_rectangle((x0 + 6, y0, x0 + K - 6, y0 + KH + 46), radius=12,
                                 fill="#3a2530" if c == 1 else "#2c2540")
            if c == 0:
                tekst = bg.NAZWY[id_]
            elif c == 1:
                tekst = ("PRZED — stary klockowy model" if id_.startswith("zwiad") else
                         "PRZED — bez widocznego koszyczka")
            else:
                tekst = podpis
            dr.text((x0 + 18, y0 + 6), tekst, font=fs, fill="#ffffff")
            if c == 0:
                ob = nowa.crop(kafel["ikona"])
            elif c == 1:
                ob = Image.open(sciezka).convert("RGB").crop(box)
            else:
                ob = nowa.crop(kafel[klucz])
            bg._wklej(im, ob, x0 + 14, y0 + 40, K - 28, KH - 4)
    cel = cel or os.path.join(bg.WYNIK, "proce_przed_po_plansza.jpg")
    im.save(cel, quality=90)
    return cel


def wszystko(ids, tmp):
    bg = _bg()
    wynik = buduj(ids, tmp)
    pliki = {}
    for i in ids:
        k = bg.kontrola(i, wynik[i]["punkty"])
        with open(os.path.join(bg.WYNIK, i + "_kontrola.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(k, f, ensure_ascii=False, indent=1)
        pliki[i] = {"plansza": plansza(i, tmp, k, wynik[i]["trojkaty"]), "kontrola": k, "trojkaty": wynik[i]["trojkaty"]}
    return pliki


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    import tempfile
    _bg()
    co = argv[0] if argv else "wszystko"
    ids = argv[argv.index("--tylko") + 1].split(",") if "--tylko" in argv else list(BRONIE)
    if co == "przedpo":
        print(os.path.relpath(przedpo(), REPO))
        return 0
    if co == "pochylenie":
        B = _b()
        bg = _bg()
        for i in ids:
            with tempfile.TemporaryDirectory(prefix="proce_") as tmp:
                buduj([i], tmp)
            siatka = ([0.0, 5.0, 10.0, 15.0], [10.0, 20.0, 30.0, 40.0], [-20.0, -10.0, 0.0, 10.0, 15.0], [0.0])
            wyn = B.szukaj_pochylenia(i, siatka, punkty=B.punkty_glb(i))
            print(i, [(w, p) for w, p, _k in wyn[:5]])
        return 0
    if "--tmp" in argv:                                    # zostaw rendery do oglądania (zbliżenia kota)
        tmp = argv[argv.index("--tmp") + 1]
        os.makedirs(tmp, exist_ok=True)
        for i, p in wszystko(ids, tmp).items():
            print(i, p["trojkaty"], "trójkątów", os.path.relpath(p["plansza"], REPO))
        return 0
    with tempfile.TemporaryDirectory(prefix="proce_") as tmp:
        for i, p in wszystko(ids, tmp).items():
            print(i, p["trojkaty"], "trójkątów")
            print("  plansza:", os.path.relpath(p["plansza"], REPO))
            for k, v in p["kontrola"].items():
                print("  %-10s odstęp %+.3f (%s, kl. %d), ziemia %+.3f%s" % (k, v["odstep"], v["bryla"], v["klatka"],
                                                                           v["ziemia"], "" if v["czysto"] else "  UWAGA"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
