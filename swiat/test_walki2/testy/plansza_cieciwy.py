#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plansza cięciwy łuku (Blender): Kot-Zwiadowca z łukiem (GLB bez cięciwy) w klatkach atak_luk — spoczynek,
sięgnięcie, naciąg, przytrzymanie, puszczenie, drgnięcie — cięciwa jako dwa odcinki do punktu naciągu i strzała
na cięciwie (w locie po puszczeniu). Te same liczby co w grze: swiat/test_walki2/cieciwa.py (CieciwaLuku.luau).

    python -B swiat/test_walki2/testy/plansza_cieciwy.py [--luki bagno_luk_rechotka,dzungla_bananowy_luk]
        [--widoki lewo,prawo,gora] [--wyj <jpg>]

Wynik: swiat/postacie/wynik/kot_zwiadowca/cieciwa_luku/cieciwa_luku_plansza.jpg
"""
import argparse
import json
import math
import os
import sys
import tempfile

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
KATALOG = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(KATALOG))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
from swiat.test_walki2 import cieciwa as C  # noqa: E402

SKRYPT = os.path.join(TU, "plansza_cieciwy_blender.py")
WYJ = os.path.join(REPO, "swiat", "postacie", "wynik", "kot_zwiadowca", "cieciwa_luku")
KLATKI = (("spoczynek", "idle_luk", 0), ("chód", "chod_luk", 5), ("sięga po cięciwę", "atak_luk", 8), ("naciąg do policzka", "atak_luk", 12),
          ("przytrzymanie", "atak_luk", 16), ("PUSZCZENIE", "atak_luk", 18), ("drgnięcie cięciwy", "atak_luk", 20))
WIDOKI = {"lewo": ((0.8, 0.22, 0.75), "z przodu z lewej (lewa łapa kota)"),
          "prawo": ((-0.8, 0.22, 0.75), "z przodu z prawej (prawa łapa kota)"),
          "gora": ((0.12, 1.0, 0.35), "z góry"),
          "zblizenie": ((-0.55, 0.35, 0.75), "z bliska: łapa z bronią")}
# strzała jak Efekty3D Pocisk.strzala_zwykla (zwykły atak łukiem, od 3.12.2026 mniejsza — Karol: „strzała jest za
# duża”): drzewce 0,1 × 0,1 × 1,6, grot 0,32 przed środkiem o 0,93, lotki 0,3 za środkiem o 0,62
STRZALA = {"drzewce": "C99A62", "grot": "B8C2CC", "lotki": "F4F1E8", "dl": 1.6}


def _n(v):
    import numpy as np
    v = np.asarray(v, float)
    return v / max(1e-9, float(np.linalg.norm(v)))


def _osie(kier, gora=(0.0, 1.0, 0.0)):
    """(X, Y, Z) z osią Z = −kier (jak CFrame.lookAt: przód = −Z)."""
    import numpy as np
    z = -_n(kier)
    g = np.asarray(gora, float)
    y = g - z * float(np.dot(g, z))
    if np.linalg.norm(y) < 1e-6:
        y = np.array([1.0, 0.0, 0.0]) - z * z[0]
    y = _n(y)
    x = np.cross(y, z)
    return [list(map(float, x)), list(map(float, y)), list(map(float, z))]


def odcinek(a, b, r, kolor, swieci=False):
    import numpy as np
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = float(np.linalg.norm(d))
    y = _n(d)
    x = _n(np.cross(y, [0.0, 0.0, 1.0]) if abs(y[2]) < 0.9 else np.cross(y, [1.0, 0.0, 0.0]))
    z = np.cross(x, y)
    return {"typ": "walec", "c": list(map(float, (a + b) / 2)), "osie": [list(map(float, x)), list(map(float, y)),
                                                                          list(map(float, z))],
            "s": [2 * r, L, 2 * r], "kolor": kolor, "swieci": swieci}


def strzala(srodek, kier):
    """Bryły strzały (środek drzewca, kierunek lotu) jak Pocisk.strzala_zwykla."""
    import numpy as np
    X, Y, Z = (np.asarray(v) for v in _osie(kier))
    c = np.asarray(srodek, float)
    k = _n(kier)
    wyn = [{"typ": "blok", "c": list(map(float, c)), "osie": [list(X), list(Y), list(Z)], "s": [0.1, 0.1, STRZALA["dl"]],
            "kolor": STRZALA["drzewce"]}]
    o = _osie(kier)
    stozek_osie = [o[0], list(map(float, k)), list(map(float, -Y))]
    wyn.append({"typ": "stozek", "c": list(map(float, c + k * 0.93)), "osie": stozek_osie, "s": [0.24, 0.32, 0.24],
                "kolor": STRZALA["grot"]})
    for s in ((0.3, 0.03, 0.32), (0.03, 0.3, 0.32)):
        wyn.append({"typ": "blok", "c": list(map(float, c - k * 0.62)), "osie": o, "s": list(s), "kolor": STRZALA["lotki"]})
    return wyn


def dodatki(st, cc, lot=None):
    """Bryły cięciwy (dwa odcinki) i strzały dla stanu klatki (cieciwa.stan)."""
    r = max(cc["promien"], C.SZEROKOSC_MIN / 2)
    wyn = [odcinek(st["gora"], st["naciag"], r, cc["kolor"], cc.get("swieci")),
           odcinek(st["naciag"], st["dol"], r, cc["kolor"], cc.get("swieci"))]
    if st["strzala"] is not None:
        nock, kier = st["strzala"]
        wyn += strzala(nock + kier * (STRZALA["dl"] / 2), kier)
    elif lot is not None:
        wyn += strzala(*lot)
    return wyn


def zadania(id_, widoki, tmp, zblizenie=False):
    """Zadania Blendera dla łuku: kot w każdej klatce KLATKI z bryłami cięciwy i strzały."""
    import numpy as np
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie import pula_wojownika as PW
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    w = BG.AKTORZY[id_]
    p, kosc, R0, t0, _kor = BG.kot_z_bronia(id_, klipy=("idle_luk", "chod_luk", "atak_luk"))
    pak = os.path.join(tmp, "kot_%s.json" % id_)
    zapisz_json(pakiet([p]), pak)
    zaczep, pos, ob = BG.korekta(id_)
    Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)

    def rama(W):
        R, t = W[kosc]
        return R @ Rs, R @ ts + t
    cc = C.cieciwa_broni(id_)
    from swiat.postacie.bronie_klas_roblox import glb_ciezkosc
    glb = os.path.join(BG.WYNIK, id_ + ".glb")
    mn, mx, _sr = glb_ciezkosc(glb)
    c = [(mn[i] + mx[i]) / 2 for i in range(3)]               # środek skrzynki siatki = środek uchwytu w grze
    pamiec = {}
    stany = {}
    for f in range(0, 31):
        stany[("atak_luk", f)] = C.stan(p, rama, cc, "atak_luk", f, pamiec, c)
    stany[("idle_luk", 0)] = C.stan(p, rama, cc, "idle_luk", 0, {}, c)
    stany[("chod_luk", 5)] = C.stan(p, rama, cc, "chod_luk", 5, {}, c)
    lista = []
    KL = {k.nazwa: k for k in p.klipy}
    for i, (podpis, klip, f) in enumerate(KLATKI):
        st = stany[(klip, f)]
        kadr = None
        if zblizenie:                                         # kadr: lewa łapa z łukiem ±0,55 studa
            W = C.KW_fk(p, KL[klip], f)
            c0 = np.asarray(W["LeftHand"][1])
            kadr = [list(map(float, c0 + np.array([dx, dy, dz]))) for dx in (-0.55, 0.55) for dy in (-0.55, 0.55)
                    for dz in (-0.55, 0.55)]
        lot = None
        if klip == "atak_luk" and f == C.KLATKI["atak_luk"]["puszcza"]:
            # strzała w locie: start w punkcie PociskLuk (0,5 przed chwytem), do celu przed kotem (+Z modelu)
            pocisk = st["chwyt"] + st["przod"] * 0.5
            lot = (pocisk, _n(np.array([0.0, 0.0, 1.0])))
        lista.append({"plik_pakietu": pak, "id_modelu": p.id, "akcesorium": "bron_atrapa",
                      "glb": glb, "skala": st["skala"], "srodek_skali": c, "kosc": kosc, "R0": R0, "t0": t0, "klip": klip,
                      "klatka": f, "tmp": tmp, "dodatki": dodatki(st, cc, lot), "kadr": kadr,
                      "kierunki": [WIDOKI[v][0] for v in widoki],
                      "wyjscia": [os.path.join(tmp, "%s_%d_%s.jpg" % (id_, i, v)) for v in widoki], "rozmiar": 560})
    return lista, w


def dodatki_procy(st, cc, lot=None):
    """Bryły procy: dwie gumki do kieszonki (punkt naciągu), kieszonka i kamyk (do puszczenia), kamyk w locie."""
    import numpy as np
    r = max(cc["promien"], 0.03)
    wyn = [odcinek(st["gora"], st["naciag"], r, cc["kolor"]), odcinek(st["naciag"], st["dol"], r, cc["kolor"])]
    kier = _n(np.asarray(st["naciag"]) - np.asarray(st["widly"]))
    if np.linalg.norm(np.asarray(st["naciag"]) - np.asarray(st["widly"])) < 1e-3:
        kier = np.array([0.0, -1.0, 0.0])
    o = _osie(kier)
    k = cc.get("kieszonka") or {"rozmiar": [0.24, 0.16, 0.2], "kolor": "FAF8F2"}
    wyn.append({"typ": "kula", "c": list(map(float, st["naciag"])), "osie": o, "s": list(k["rozmiar"]),
                "kolor": k["kolor"]})
    km = cc.get("kamyk") or {"rozmiar": 0.15, "kolor": "8D949C"}
    if st.get("kamyk"):
        wyn.append({"typ": "kula", "c": list(map(float, st["naciag"])), "osie": o, "s": [km["rozmiar"]] * 3,
                    "kolor": km["kolor"]})
    if lot is not None:
        wyn.append({"typ": "kula", "c": list(map(float, lot[0])), "osie": o, "s": [0.55, 0.55, 0.55], "kolor": "8D949C"})
    return wyn


def zadanie_filmu(id_, widoki, tmp, klip="atak_luk", rozmiar=540, rodzaj="luk"):
    """Film klipu łuku: klatki 0…koniec klipu, w każdej cięciwa, strzała na cięciwie, a po puszczeniu strzała w locie
    (jak Efekty3D: z punktu PociskLuk, 22 st/s, do celu przed kotem); stały kadr."""
    import numpy as np
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie import pula_wojownika as PW
    from swiat.postacie.biblioteka.postac import pakiet, zapisz_json
    from swiat.postacie.bronie_klas_roblox import glb_ciezkosc
    from swiat.postacie import kot_walka as KW
    stara = BG.korekta
    if rodzaj == "proca":                                   # chwyt walki (proca jak proca startowa)
        BG.korekta = lambda i: C.CHWYT_WALKI["proca"]
    try:
        p, kosc, R0, t0, _kor = BG.kot_z_bronia(id_, klipy=(BG.AKTORZY[id_]["spoczynek"][0], klip))
    finally:
        BG.korekta = stara
    pak = os.path.join(tmp, "kot_film_%s.json" % id_)
    zapisz_json(pakiet([p]), pak)
    zaczep, pos, ob = C.korekta_walki(id_)
    Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)

    def rama(W):
        R, t = W[kosc]
        return R @ Rs, R @ ts + t
    cc = C.cieciwa_broni(id_)
    glb = os.path.join(BG.WYNIK, id_ + ".glb")
    mn, mx, _sr = glb_ciezkosc(glb)
    c = [(mn[i] + mx[i]) / 2 for i in range(3)]
    kl = {k.nazwa: k for k in p.klipy}[klip]
    pusz = C.KLATKI[klip]["puszcza"]
    pamiec, klatki, kadr, dlon = {}, [], [], []
    lot0 = None
    for f in range(0, kl.dlugosc + 1):
        st = C.stan(p, rama, cc, klip, f, pamiec, c, rodzaj)
        W = KW.KM._fk(p, KW.KM._poza_klatki(p, kl, f))
        dlon.append(np.asarray(W["LeftHand" if rodzaj == "luk" else "RightHand"][1], float))
        kadr += [list(map(float, v[1])) for v in W.values()]
        kadr += [list(map(float, st[k])) for k in ("gora", "dol", "naciag")]
        lot = None
        if f == pusz:                         # pocisk: łuk — z PociskLuk (0,5 przed chwytem), proca — ze środka widełek
            lot0 = st["chwyt"] + st["przod"] * 0.5 if rodzaj == "luk" else np.asarray(st["widly"])
        if lot0 is not None and f >= pusz:
            t = (f - pusz) / float(C.FPS)
            d = np.array([0.0, 0.0, 1.0])
            v, h = (22.0, 0.6) if rodzaj == "luk" else (19.0, 0.45)
            lot = (lot0 + d * v * t + np.array([0.0, h * 4 * min(1.0, t / 0.6) * (1 - min(1.0, t / 0.6)), 0.0]), d)
            if t > 0.25:
                lot = None
        dod = dodatki(st, cc, lot) if rodzaj == "luk" else dodatki_procy(st, cc, lot)
        if st["strzala"] is not None:
            nock, kier = st["strzala"]
            kadr += [list(map(float, nock)), list(map(float, nock + kier * 1.9))]
        klatki.append({"klip": klip, "klatka": f, "skala": st["skala"], "dodatki": dod,
                       "wyjscia": [os.path.join(tmp, "film_%s_%03d_%s.jpg" % (id_, f, v)) for v in widoki]})
    k = np.array(kadr)
    lo, hi = k.min(0), k.max(0)
    lo[1] = 0.0
    hi[1] = max(hi[1], 3.3)                                   # uszy nad głową (kości kończą się niżej)
    pudlo = [[x, y, z] for x in (lo[0] - 0.4, hi[0] + 0.4) for y in (lo[1], hi[1]) for z in (lo[2] - 0.4, hi[2] + 0.4)]
    d = np.array(dlon)
    dlo, dhi = d.min(0) - 0.55, d.max(0) + 0.55
    zbl = [[x, y, z] for x in (dlo[0], dhi[0]) for y in (dlo[1], dhi[1]) for z in (dlo[2], dhi[2])]
    return {"kadry": [zbl if v == "zblizenie" else None for v in widoki],"plik_pakietu": pak, "id_modelu": p.id, "akcesorium": "bron_atrapa", "glb": glb, "srodek_skali": c,
            "kosc": kosc, "R0": R0, "t0": t0, "tmp": tmp, "kadr": pudlo, "kierunki": [WIDOKI[v][0] for v in widoki],
            "klatki": klatki, "rozmiar": rozmiar, "probki": 16}


def zloz_film(zad, widoki, cel, podpis):
    """Klatki z Blendera → MP4: tempo gry (30 kl./s, dwa razy), potem zwolnione ×3; widoki obok siebie, napisy."""
    import shutil
    import subprocess
    from PIL import Image, ImageDraw
    from swiat.postacie.bronie_gladkie import _czcionki
    fn, fb, fs = _czcionki()
    folder = os.path.join(os.path.dirname(zad["klatki"][0]["wyjscia"][0]), "film_sklad")
    os.makedirs(folder, exist_ok=True)
    pusz = C.KLATKI[zad["klatki"][0]["klip"]]["puszcza"]

    def klatka(kl, napis):
        ims = [Image.open(x).convert("RGB") for x in kl["wyjscia"]]
        W = sum(i.width for i in ims)
        H = ims[0].height + 72
        o = Image.new("RGB", (W + W % 2, H + H % 2), "#1d1729")
        x = 0
        for i in ims:
            o.paste(i, (x, 72))
            x += i.width
        d = ImageDraw.Draw(o)
        d.text((14, 6), podpis, font=fs, fill="#ffffff")
        kol = "#ffd36b" if kl["klatka"] == pusz else "#cfc6e6"
        d.text((14, 38), "%s · klatka %d%s" % (napis, kl["klatka"], "  · PUSZCZENIE" if kl["klatka"] == pusz else ""),
               font=fs, fill=kol)
        for j, v in enumerate(widoki):
            d.text((j * ims[0].width + 12, H - 30), WIDOKI[v][1], font=fn, fill="#3a3150")
        return o
    seq = []
    for powt in range(2):
        seq += [(zad["klatki"][0], "tempo gry")] * 8 + [(kl, "tempo gry") for kl in zad["klatki"]]
    seq += [(zad["klatki"][-1], "tempo gry")] * 10
    for kl in zad["klatki"]:
        seq += [(kl, "zwolnione ×3")] * 3
    seq += [(zad["klatki"][-1], "zwolnione ×3")] * 12
    cache = {}
    for n, (kl, napis) in enumerate(seq):
        klucz = (kl["klatka"], napis)
        if klucz not in cache:
            cache[klucz] = os.path.join(folder, "k_%03d_%s.png" % (kl["klatka"], "g" if napis == "tempo gry" else "z"))
            klatka(kl, napis).save(cache[klucz])
        shutil.copyfile(cache[klucz], os.path.join(folder, "f_%04d.png" % n))
    os.makedirs(os.path.dirname(cel), exist_ok=True)
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(folder, "f_%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-movflags", "+faststart", cel],
                       capture_output=True, creationflags=0x08000000 if os.name == "nt" else 0)
    if r.returncode != 0:
        raise SystemExit("ffmpeg: " + r.stderr.decode("utf-8", "replace")[-600:])
    return cel


def blender(opis, tmp):
    import subprocess
    from swiat.biblioteka.podglad import blender_exe, zajmij_blender, zwolnij_blender
    sciezka = os.path.join(tmp, "opis_cieciwy.json")
    with open(sciezka, "w", encoding="utf-8") as f:
        json.dump(opis, f)
    blok = zajmij_blender()
    try:
        r = subprocess.run([blender_exe(), "-b", "--factory-startup", "--python-exit-code", "1", "--python", SKRYPT,
                            "--", "--opis", sciezka], capture_output=True, timeout=40 * 60,
                           creationflags=0x08000000 if os.name == "nt" else 0)
    finally:
        zwolnij_blender(blok)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    if r.returncode != 0:
        print("\n".join(out.splitlines()[-40:]))
        raise SystemExit("Blender: błąd (kod %d)" % r.returncode)
    return sum(1 for li in out.splitlines() if li.startswith(("CIECIWA | KOT", "CIECIWA | KLATKA")))


def plansza(luki, widoki, tmp, cel, nazwy):
    from PIL import Image, ImageDraw
    from swiat.postacie.bronie_gladkie import _czcionki
    fn, fb, fs = _czcionki()
    K = 330
    wiersze = [(i, v) for i in luki for v in widoki]
    W, H = 220 + len(KLATKI) * K, 120 + len(wiersze) * (K + 12) + 70
    im = Image.new("RGB", (W, H), "#1d1729")
    dr = ImageDraw.Draw(im)
    dr.text((18, 14), "Cięciwa łuku — Kot-Zwiadowca (atak_luk): cięciwa jako dwa odcinki do łapy, strzała na cięciwie",
            font=fb, fill="#ffffff")
    for c, (podpis, klip, f) in enumerate(KLATKI):
        x = 220 + c * K
        dr.text((x + 8, 70), "%s (%s kl. %d)" % (podpis, klip, f), font=fn,
                fill="#ffd36b" if f == C.KLATKI["atak_luk"]["puszcza"] and klip == "atak_luk" else "#e6e0f5")
    for r, (i, v) in enumerate(wiersze):
        y = 110 + r * (K + 12)
        dr.rounded_rectangle((8, y, W - 8, y + K + 4), radius=12, fill="#2c2540")
        dr.text((18, y + 12), nazwy.get(i, i), font=fs, fill="#ffffff")
        dr.text((18, y + 44), WIDOKI[v][1], font=fn, fill="#cfc6e6")
        for c in range(len(KLATKI)):
            p = os.path.join(tmp, "%s_%d_%s.jpg" % (i, c, v))
            if os.path.isfile(p):
                ob = Image.open(p).convert("RGB")
                ob.thumbnail((K - 8, K - 8))
                im.paste(ob, (220 + c * K + 4, y + 2))
    k = C.KLATKI["atak_luk"]
    dr.text((18, H - 56), "Cięciwa przychodzi do łapy w kl. %d–%d, w łapie kl. %d–%d (naciąg kl. %d), puszczenie kl. %d: "
            "powrót z drgnięciem (przeskok −30%% w kl. %d, wygaszenie do kl. %d); ugięcie łuku: −%.0f%% wysokości, +%.0f%% głębokości."
            % (k["siega"] - C.RAMPA, k["siega"], k["siega"], k["puszcza"] - 1, k["naciag"], k["puszcza"],
               k["puszcza"] + 2, k["puszcza"] + 8, 100 * C.SCISK, 100 * C.GLEBIA), font=fn, fill="#cfc6e6")
    dr.text((18, H - 30), "Łuk bez cięciwy w siatce (GLB); w grze dwa Beam: Cieciwa_Gora → Cieciwa_Naciag → Cieciwa_Dol "
            "(swiat/test_walki2/zrodla/CieciwaLuku.luau).", font=fn, fill="#cfc6e6")
    os.makedirs(os.path.dirname(cel), exist_ok=True)
    im.save(cel, quality=88)
    return cel


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--luki", default="bagno_luk_rechotka,dzungla_bananowy_luk")
    ap.add_argument("--widoki", default="lewo,prawo")
    ap.add_argument("--wyj", default=os.path.join(WYJ, "cieciwa_luku_plansza.jpg"))
    ap.add_argument("--rendery", default="", help="folder na pojedyncze rendery (zostają po planszy)")
    ap.add_argument("--klatki", default="", help="numery kolumn KLATKI po przecinku (domyślnie wszystkie)")
    ap.add_argument("--rozmiar", type=int, default=560)
    ap.add_argument("--zblizenie", action="store_true", help="kadr na lewą łapę z łukiem")
    ap.add_argument("--bez-renderu", action="store_true", help="--film: złóż film z klatek już w --rendery")
    ap.add_argument("--film", default="", help="ścieżka MP4: film atak_luk pierwszego łuku z --luki (zamiast planszy)")
    a = ap.parse_args()
    from swiat.postacie import bronie_gladkie as BG
    luki = [x for x in a.luki.split(",") if x]
    widoki = [x for x in a.widoki.split(",") if x]
    with tempfile.TemporaryDirectory(prefix="cieciwa_") as tmp0:
        tmp = a.rendery or tmp0
        os.makedirs(tmp, exist_ok=True)
        if a.film:
            proca = BG.AKTORZY[luki[0]]["chwyt"] == "proca"
            zad = zadanie_filmu(luki[0], widoki, tmp, klip="atak_proca" if proca else "atak_luk",
                                rozmiar=min(a.rozmiar, 540), rodzaj="proca" if proca else "luk")
            if not a.bez_renderu:
                blender({"filmy": [zad]}, tmp)
            print(zloz_film(zad, widoki, a.film, ("%s — gumka za lewą łapą, kieszonka z kamykiem (atak procą)" if proca
                                                  else "%s — cięciwa za łapą, strzała na cięciwie (atak łukiem)")
                            % BG.NAZWY.get(luki[0], luki[0])))
            return 0
        wybrane = {int(x) for x in a.klatki.split(",") if x}
        koty = []
        for i in luki:
            z, _w = zadania(i, widoki, tmp, zblizenie=a.zblizenie)
            for n, k in enumerate(z):
                k["rozmiar"] = a.rozmiar
                if not wybrane or n in wybrane:
                    koty.append(k)
        n = blender({"koty": koty}, tmp)
        print("rendery:", n)
        print(plansza(luki, widoki, tmp, a.wyj, BG.NAZWY))
    return 0


if __name__ == "__main__":
    sys.exit(main())
