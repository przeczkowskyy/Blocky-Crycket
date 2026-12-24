# -*- coding: utf-8 -*-
"""PETY V3 — budowa, rendery, kontrola i plansza (opis stylu i drogi: pety_v3_wspolne.py). Status: propozycja.

    python -B swiat/postacie/pety_v3.py buduj --kraina bagno [--tylko nenufarek] [--szybko]   # bryły → siatki → tekstury
    python -B swiat/postacie/pety_v3.py render                                 # jeden Blender: GLB i wszystkie ujęcia
    python -B swiat/postacie/pety_v3.py kontrola                               # bez Blendera: szczelność i ruch
    python -B swiat/postacie/pety_v3.py plansza                                # wynik/pety_v3/<PLANSZA krainy>

Siatki, GLB i rendery robocze: %TEMP%/pety_v3 (poza repo). W wynik/pety_v3: plansza i tekstury.
"""
import copy
import glob
import importlib
import json
import os
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding="utf-8", errors="replace")           # konsola cp1250 wywracała się na „→”
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from swiat.postacie import pety_v3_wspolne as W  # noqa: E402

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

B = W.B
# kraina = plik pety_v3_<kraina>.py ze słownikiem PETY (i NAZWY, KLATKI; opcjonalnie PLANSZA, ODL, ODL_GORA)
KRAINY = {}
for _f in sorted(glob.glob(os.path.join(W.TU, "pety_v3_*.py"))):
    _n = os.path.basename(_f)[len("pety_v3_"):-3]
    if _n not in ("wspolne", "blender"):
        KRAINY[_n] = importlib.import_module("swiat.postacie.pety_v3_" + _n)
NAZWY, KLATKI, ODL, ODL_GORA = {}, {}, {}, {}
for _m in KRAINY.values():
    NAZWY.update(_m.NAZWY)
    KLATKI.update(_m.KLATKI)
    ODL.update(getattr(_m, "ODL", {}))
    ODL_GORA.update(getattr(_m, "ODL_GORA", {}))
IKONY = os.path.join(W.REPO, "assets", "processed", "PetyIkony2D")
BL = os.path.join(W.TU, "pety_v3_blender.py")


def model(pid, pety):
    m = W.Model(pid)
    pety[pid](m)
    znane = {k[0] for k in W.przebudowa_pawla.PETY[pid]["kosci"]}
    obce = {b.kosc for b in m.br} - znane
    if obce:
        raise SystemExit("%s: bryły na nieznanych kościach %s" % (pid, obce))
    return m


def blender(co, lista):
    from swiat.biblioteka.podglad import zajmij_blender, zwolnij_blender
    plik = os.path.join(W.CACHE, co + ".json")
    with open(plik, "w", encoding="utf-8") as f:
        json.dump(lista, f)
    exe = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))[-1]
    blokada = zajmij_blender()
    try:
        t = time.time()
        r = subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "-t", "4", "--python", BL, "--", co, plik],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
    finally:
        zwolnij_blender(blokada)
    if r.returncode:
        print(r.stdout[-3500:], r.stderr[-3000:])
        raise SystemExit("Blender: błąd %d" % r.returncode)
    print("\n".join(x for x in r.stdout.splitlines() if x.startswith(("PETY_V3", "PREMIUM")) or "UWAGA" in x))
    print("Blender %.0f s" % (time.time() - t))


def buduj(ids, pety, szybko):
    M = {}
    for pid in ids:
        t = time.time()
        M[pid] = model(pid, pety)
        print(pid, "skala %.4f" % M[pid].sk)
        B.siatki_wstepne(M[pid].br, W.pliki(pid)["a"])
        print("  bryły %.0f s" % (time.time() - t), flush=True)
    blender("wsad_siatki", [{"a": W.pliki(p)["a"], "b": W.pliki(p)["b"]} for p in ids])
    os.makedirs(W.WYNIK, exist_ok=True)
    for pid in ids:
        t, pl = time.time(), W.pliki(pid)
        B.dokoncz(M[pid].br, pl["b"], pl["png"], pl["c"], 1024, 1 if szybko else 2)
        mapa_polysku(M[pid].br, pl)
        for k, n in (("png", "_kolor.png"), ("mat", "_mat.png")):
            shutil.copy(pl[k], os.path.join(W.WYNIK, pid + n))
        print("  %s tekstura %.0f s" % (pid, time.time() - t), flush=True)


def mapa_polysku(bryly, pl):
    """Mapa szorstkości w tych samych UV co kolor (druga tekstura SurfaceAppearance): te same bryły pomalowane szarością."""
    szare = []
    for br in bryly:
        k = copy.copy(br)
        v = getattr(br, "szorstkosc", W.MAT)
        k.kol = lambda P, N, v=v: np.full((len(P), 3), v)
        k.moc = 0.0
        if k.rury:
            raise SystemExit("mapa połysku: rury nieobsługiwane")
        szare.append(k)
    B.dokoncz(szare, pl["b"], pl["mat"], pl["c"] + ".mat.npz", 1024, 1)


def siatki_kosci(pid):
    s = np.load(W.pliki(pid)["c"])
    wyn = {}
    for i in range(int(s["ile"])):
        wyn.setdefault(str(s["k%d" % i]), []).append((s["V%d" % i], s["F%d" % i]))
    return wyn


def kadr(pid):
    V = np.concatenate([v for l in siatki_kosci(pid).values() for v, _f in l])
    a, b = V.min(0), V.max(0)
    return (a + b) / 2, float(np.linalg.norm(b - a) / 2)


def render(ids):
    lista = []
    for pid in ids:
        d = W.stary(pid, NAZWY.get(pid)).json()
        c, r = kadr(pid)
        os.makedirs(os.path.join(W.CACHE, pid), exist_ok=True)

        def w(nazwa, az, wzn=11, klip=None, klatka=0, odl=5.0, rozm=480, pid=pid, c=c, r=r, podnies=0.0):
            return {"az": az, "wzn": wzn, "cel": [float(c[0]), float(c[1]) + podnies, float(c[2])], "odl": r * odl, "ogn": 104,
                    "rozm": [rozm, rozm], "klip": klip, "klatka": klatka, "plik": os.path.join(W.CACHE, pid, nazwa + ".jpg")}
        kl, fr = KLATKI[pid]
        wspolne = [w("34", 32), w("klatka", 40, 14, kl, fr, ODL.get(pid, 5.6), podnies=ODL_GORA.get(pid, 0.1))]
        maly = dict(w("maly", 32), przez=True, plik=os.path.join(W.CACHE, pid, "maly.png"))
        kontrolne = []
        for k in d["klipy"]:
            if k["n"] in ("spoczynek", "chod", "psota", "popis", "radosc", "wyklucie"):
                for i in range(6):
                    f = round(k["dlugosc"] * (i + 0.5) / 6.5)
                    kontrolne.append(w("k_%s_%d" % (k["n"], i), 90 if k["n"] == "chod" else 30, 10, k["n"], f, 6.8, 260, podnies=0.35))
        lista.append({"d": d, "stary": True, "widoki": wspolne + [maly]})
        lista.append({"d": d, "siatki": W.pliki(pid)["c"], "png": W.pliki(pid)["png"], "mat": W.pliki(pid)["mat"], "glb": W.pliki(pid)["glb"],
                      "widoki": [dict(x, plik=x["plik"][:-4] + "_n" + x["plik"][-4:]) for x in wspolne + [maly]]
                      + [w("tyl", 205, 16), w("przod", 0, 6), w("mrug", 0, 6, "spoczynek", mrug(d))] + kontrolne})
    blender("wsad_sceny", lista)


def mrug(d):
    """Klatka spoczynku z zamkniętymi powiekami (największe przesunięcie kości Powieki)."""
    for k in d["klipy"]:
        if k["n"] == "spoczynek":
            for kan in k["kanaly"]:
                if kan["kosc"] == "Powieki":
                    return int(max(kan["klucze"], key=lambda x: x[3])[0])
    return 0


def czcionka(px):
    return ImageFont.truetype(r"C:\Windows\Fonts\seguisb.ttf", px)


def plansza(ids, nazwa_pliku):
    R, L, G = 480, 190, 52
    T = 300
    S = Image.new("RGB", (L + R * 5 + T, G + R * len(ids)), "#f4f1fa")
    dr = ImageDraw.Draw(S)
    for x, n in enumerate(("Ikona (widzi gracz)", "Dziś w grze", "Nowy 3/4", "Nowy tył", "Nowy w ruchu")):
        dr.text((L + x * R + R / 2, 8), n, font=czcionka(28), fill="#35255e", anchor="ma")
    for y, pid in enumerate(ids):
        Y = G + y * R
        nz = NAZWY.get(pid, pid)
        px = min(28, int(28 * (L - 12) / dr.textlength(nz, font=czcionka(28))))     # długa nazwa mieści się w kolumnie
        dr.text((L / 2, Y + R / 2 - 26), nz, font=czcionka(px), fill="#35255e", anchor="ma")
        dr.text((L / 2, Y + R / 2 + 14), "%s %d" % KLATKI[pid], font=czcionka(18), fill="#7a6ca0", anchor="ma")
        im = Image.open(os.path.join(IKONY, pid + ".png")).convert("RGBA")
        im.thumbnail((R - 30, R - 30), Image.LANCZOS)
        S.paste(im, (L + (R - im.width) // 2, Y + (R - im.height) // 2), im)
        for x, n in enumerate(("34", "34_n", "tyl", "klatka_n"), 1):
            S.paste(Image.open(os.path.join(W.CACHE, pid, n + ".jpg")), (L + x * R, Y))
    dr.text((L + 5 * R + T / 2, 8), "Telefon: dziś | nowy", font=czcionka(24), fill="#35255e", anchor="ma")
    for y, pid in enumerate(ids):                            # ta sama skala dla obu: dzisiejszy ma 105 px wysokości
        obr = [Image.open(os.path.join(W.CACHE, pid, n)).convert("RGBA") for n in ("maly.png", "maly_n.png")]
        obr = [o.crop(o.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()) for o in obr]
        k = 105 / obr[0].height
        x = L + 5 * R
        dr.rectangle([x + 6, G + y * R + 150, x + T - 6, G + y * R + 310], fill="#8fc870")
        for i, o in enumerate(obr):
            o = o.resize((max(1, round(o.width * k)), max(1, round(o.height * k))), Image.LANCZOS)
            S.paste(o, (x + 80 + i * 140 - o.width // 2, G + y * R + 292 - o.height), o)
    cel = os.path.join(W.WYNIK, nazwa_pliku)
    S.save(cel, quality=90)
    print(cel, S.size)
    # arkusz roboczy: twarz, mrugnięcie, stara klatka i klipy (do własnej oceny, poza repo)
    for pid in ids:
        kat = os.path.join(W.CACHE, pid)
        T = Image.new("RGB", (260 * 6, 480 + 260 * 3), "#ffffff")
        for x, n in enumerate(("przod", "mrug", "klatka")):
            T.paste(Image.open(os.path.join(kat, n + ".jpg")), (x * 480, 0))
        for y, klip in enumerate(("spoczynek", "chod", "psota" if os.path.exists(os.path.join(kat, "k_psota_0.jpg")) else "popis")):
            for i in range(6):
                T.paste(Image.open(os.path.join(kat, "k_%s_%d.jpg" % (klip, i))), (i * 260, 480 + y * 260))
        T.save(os.path.join(W.CACHE, pid + "_arkusz.jpg"), quality=85)
        T = Image.new("RGB", (260 * 6, 260 * 2), "#ffffff")
        for y, klip in enumerate(("radosc", "wyklucie")):
            for i in range(6):
                T.paste(Image.open(os.path.join(kat, "k_%s_%d.jpg" % (klip, i))), (i * 260, y * 260))
        T.save(os.path.join(W.CACHE, pid + "_skoki.jpg"), quality=85)


# =========================================================================== kontrola bez Blendera
def pola_starego(pid, sk):
    """Dzisiejsze bryły jako pola i punkty na ich powierzchni, per kość — ta sama miara co dla nowych."""
    from swiat.postacie.biblioteka.postac import macierz_obrotu
    pola, pkt = {}, {}
    n = 120
    i = np.arange(n) + 0.5
    z = 1 - 2 * i / n
    sf = np.stack([np.sqrt(1 - z * z) * np.cos(i * 2.399963), z, np.sqrt(1 - z * z) * np.sin(i * 2.399963)], 1)
    for c in W.czesci_starego(pid):
        R = np.array(macierz_obrotu(*c["r"]), float)
        p, s = np.array(c["p"], float) * sk, np.maximum(np.array(c["s"], float) * sk, 0.021)
        if c["k"] == "kula":
            f, V = B.elipsoida(p, s / 2, R), sf * s / 2
        elif c["k"] == "walec":
            f, V = B.walec(p, s[0] / 2, s[1], 0.005, R), sf / np.maximum(np.hypot(sf[:, 0], sf[:, 2]), np.abs(sf[:, 1]))[:, None] * s / 2
        else:
            f, V = B.blok(p, s, 0.005, R), sf / np.abs(sf).max(1)[:, None] * s / 2
        pola.setdefault(c["kosc"], []).append(f)
        pkt.setdefault(c["kosc"], []).append(V @ R.T + p)
    return pola, {k: np.concatenate(v) for k, v in pkt.items()}


def ruch(kosci, klipy, V, pola):
    """Na klip: {para: o ile głębiej niż w spoczynku kość a wchodzi w bryłę kości b}, najniższy punkt, rozłączenia."""
    from scipy.spatial import cKDTree
    st = {k: np.array(j, float) for k, _r, j in kosci}
    rodz = {k: r for k, r, _j in kosci}
    V = {k: v - st[k] for k, v in V.items()}
    drzewa = {k: cKDTree(v) for k, v in V.items()}

    def glebokosc(T, a, b):
        Q = (V[a] @ T[a][0].T + T[a][1] - T[b][1]) @ T[b][0] + st[b]
        m = 0.0
        for g in pola[b]:
            q = Q[np.all((Q > g.lo) & (Q < g.hi), axis=1)]
            if len(q):
                m = max(m, float(-g(q).min()))
        return m

    def odstep(T, k):
        r = rodz[k]
        while r != "Root" and r not in V:
            r = rodz[r]
        if r == "Root":
            return None
        return float(drzewa[r].query((V[k] @ T[k][0].T + T[k][1] - T[r][1]) @ T[r][0])[0].min())
    pary = [(a, b) for a in V for b in pola if a != b and b in V and "Powieki" not in (a, b)]
    T0 = W.swiat_kosci(kosci, None, 0)
    g0, o0 = {q: glebokosc(T0, *q) for q in pary}, {k: odstep(T0, k) for k in V if k != "Powieki"}
    wyn = {}
    for kl in klipy:
        gl, o, y = {}, {}, 9.0
        for fr in range(0, kl.dlugosc + 1, 3):
            T = W.swiat_kosci(kosci, kl, fr)
            y = min(y, min(float((V[k] @ T[k][0].T + T[k][1])[:, 1].min()) for k in V))
            for q in pary:
                gl[q] = max(gl.get(q, 0.0), glebokosc(T, *q) - g0[q])
            for k, x in o0.items():
                if x is not None:
                    o[k] = max(o.get(k, 0.0), odstep(T, k) - x)
        wyn[kl.nazwa] = (gl, o, y)
    return wyn


def szczelnosc(V, F):
    """(liczba krawędzi nie należących do dokładnie dwóch ścian, objętość ze znakiem) po zespawaniu wierzchołków."""
    _u, nr = np.unique(np.round(V, 5), axis=0, return_inverse=True)
    G = np.ravel(nr)[F]
    G = G[(G[:, 0] != G[:, 1]) & (G[:, 1] != G[:, 2]) & (G[:, 0] != G[:, 2])]
    E = np.sort(np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]), 1)
    _e, ile = np.unique(E, axis=0, return_counts=True)
    obj = float(np.einsum("ij,ij->", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])) / 6)
    return int((ile != 2).sum()), obj


def kontrola(ids, pety):
    for pid in ids:
        m = model(pid, pety)
        s = np.load(W.pliki(pid)["c"])
        tri, zle, ujemne = 0, {}, []
        for i in range(int(s["ile"])):
            V, F, nazwa = s["V%d" % i], s["F%d" % i], str(s["n%d" % i])
            tri += len(F)
            otw, obj = szczelnosc(V, F)
            if otw:
                zle[nazwa] = otw
            if obj <= 0:
                ujemne.append(nazwa)
        siatki = siatki_kosci(pid)
        print("\n== %s: %d trójkątów, %d siatek (kości %d)" % (pid, tri, len(siatki), len(W.przebudowa_pawla.PETY[pid]["kosci"])))
        print("   krawędzie niezamknięte:", zle or "brak", "| ściany do środka (objętość ≤ 0):", ujemne or "brak")
        p = W.stary(pid)
        kosci = [(k, r or "", st) for k, r, st in ((n, o["rodzic"], o["staw"]) for n, o in p.kosci.items()) if k != "Root"]
        nowe_pola, nowe_V = {}, {k: np.concatenate([v for v, _f in l]) for k, l in siatki.items()}
        for b in m.br:
            f = B.Pole(b.pole, *b.zakres())
            nowe_pola.setdefault(b.kosc, []).append(f)
        stare_pola, stare_V = pola_starego(pid, m.sk)
        rodzina = {(k, r) for k, r, _j in kosci}
        nowy, st = ruch(kosci, p.klipy, nowe_V, nowe_pola), ruch(kosci, p.klipy, stare_V, stare_pola)
        for klip in nowy:
            def naj(w):
                obce = {q: v for q, v in w[0].items() if q not in rodzina and (q[1], q[0]) not in rodzina}
                q = max(obce, key=obce.get) if obce else None
                return (obce.get(q, 0.0), "%s→%s" % q if q else "-")
            n, s_ = naj(nowy[klip]), naj(st[klip])
            odr = {k: round(v - st[klip][1].get(k, 0), 2) for k, v in nowy[klip][1].items() if v - st[klip][1].get(k, 0) > 0.08}
            print("   %-9s wnikanie (kości niezwiązane): nowe %.2f %-28s dziś %.2f %-28s | ziemia nowe %+.2f dziś %+.2f%s"
                  % (klip, n[0], n[1], s_[0], s_[1], nowy[klip][2], st[klip][2], " | odrywa się bardziej: %s" % odr if odr else ""))
        if "Powieki" in siatki:                             # w spoczynku powieki muszą siedzieć w środku głowy
            V = np.concatenate([v for v, _f in siatki["Powieki"]])
            dom = next(r for k, r, _j in kosci if k == "Powieki")
            d = np.min([f(V) for f in nowe_pola[dom]], axis=0)
            print("   powieki schowane: %.0f%% wierzchołków w bryle, najdalej wystaje %.3f studa" % (100 * (d < 0).mean(), max(0.0, d.max())))


def main(argv):
    ids = None
    if "--tylko" in argv:
        ids = argv[argv.index("--tylko") + 1].split(",")
    kraina = argv[argv.index("--kraina") + 1] if "--kraina" in argv else "las"
    if ids and "--kraina" not in argv:
        kraina = next(n for n, m in KRAINY.items() if ids[0] in m.PETY)
    mod = KRAINY[kraina]
    pety = mod.PETY
    ids = ids or list(pety)
    co = [a for a in argv if a in ("buduj", "render", "kontrola", "plansza")] or ["buduj", "render", "plansza", "kontrola"]
    if "buduj" in co:
        buduj(ids, pety, "--szybko" in argv)
    if "render" in co:
        render(ids)
    if "plansza" in co:
        plansza(list(pety), getattr(mod, "PLANSZA", kraina + "_makieta.jpg"))
    if "kontrola" in co:
        kontrola(ids, pety)


if __name__ == "__main__":
    main(sys.argv[1:])
