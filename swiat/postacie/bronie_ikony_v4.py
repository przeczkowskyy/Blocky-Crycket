# -*- coding: utf-8 -*-
"""BRONIE V4 — bronie budowane OD NOWA według ikon, przerysowane i czytelne w walce (D-342, Paweł 24.12.2026: od nowa
tylko bronie startowe, legendy i Unique). Status: propozycja (pilot trzech sztuk), nic w grze.

Czym różni się od v3: nie rozciąga dzisiejszych siatek. Najpierw liczy MAPĘ WOLNEGO MIEJSCA wokół chwytu (gdzie broń
może rosnąć, żeby w klipach walki człowieka, orka i elfa nie weszła w głowę, tułów, zbroję ani ziemię), potem kształt
z ikony jest rysowany tak, żeby to miejsce wykorzystać. Siatkę składa numpy (bez Blendera, ok. 1 s na sztukę), Blender
robi tylko rendery. Chwyt gry (zaczep, przesunięcie, obrót) i plik _efekty.json zostają bez zmian.

    python -B swiat/postacie/bronie_ikony_v4.py mapa [id …]       # przekroje wolnego miejsca (PNG w katalogu TMP)
    python -B swiat/postacie/bronie_ikony_v4.py buduj [id …]      # GLB do wynik/bronie_v4/
    python -B swiat/postacie/bronie_ikony_v4.py szybko [id …]     # przybliżone piksele bez Blendera (kilka sekund)
    python -B swiat/postacie/bronie_ikony_v4.py pomiar [id …]     # piksele (Blender) + bramki → pomiar.json
    python -B swiat/postacie/bronie_ikony_v4.py plansza [id …]    # wynik/bronie_v4/pilot.jpg

NOWA BROŃ: funkcja z dekoratorem @bron("<id>") zwracająca Model; części zamknięte (`loft`, `rura`, `obrot`,
`bryla`); chwyt = (0, 0, 0), oś broni +Y, lico +Z, ciało kota po stronie +X. Kolejność pracy: mapa → kształt →
szybko → pomiar → plansza. Katalog tymczasowy: zmienna BRONIE_V4_TMP.
"""
import copy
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

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from swiat.postacie import bronie_v3 as V3  # noqa: E402

WYNIK = os.path.join(TU, "wynik", "bronie_v4")
GLADKIE = os.path.join(TU, "wynik", "bronie_gladkie")
TMP = os.environ.get("BRONIE_V4_TMP") or os.path.join(tempfile.gettempdir(), "bronie_v4")
RASY = ("czlowiek", "ork", "mroczny_elf")
FAZY = (("sp", 0.0), ("at", 0.3), ("at", 0.5), ("at", 0.7))
BRONIE = {}                                                               # id → funkcja budowy

# Broń startowa nie jest w katalogu sklepu; chwyt jak w kot_walka (ZACZEP_BRONI, POS_BRONI, OBROT_BRONI)
WPISY = {"kij_z_kamieniem": {"id": "kij_z_kamieniem", "nazwa": "Kij z kamieniem", "klasa": "wojownik", "rodzaj": "mlot",
                             "slot": "Weapon", "ikona": "assets/processed/WeaponClub.png",
                             "kot": {"zaczep": "KosturAttachment", "pos": [-0.08, 0, 0], "rot": [-90, 0, 0]}}}


def wpis(id_):
    from swiat.postacie import przymiarka_v3 as P
    return WPISY.get(id_) or P.katalog()[id_]


def dzis_glb(id_):
    """Dzisiejszy model tak, jak trzyma go kot (kij: wersja kocia z bronie_startowe.kocia = skala 1,1 × 0,62 × 1,1)."""
    if id_ != "kij_z_kamieniem":
        return os.path.join(GLADKIE, id_ + ".glb")
    from swiat.postacie import bronie_startowe as BS
    p = os.path.join(TMP, "dzis", id_ + ".glb")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    g, dane = V3.czytaj_glb(os.path.join(TU, "wynik", "bronie_startowe", "przedmioty", id_ + ".glb"))
    s = np.array([BS.KOT_GRUBOSC, BS.KOT_DLUGOSC, BS.KOT_GRUBOSC], "f4")
    for m in g["meshes"]:
        for q in m["primitives"]:
            V, N = V3._tablica(g, dane, q["attributes"]["POSITION"], 3), V3._tablica(g, dane, q["attributes"]["NORMAL"], 3)
            V *= s
            N /= s
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
            a = g["accessors"][q["attributes"]["POSITION"]]
            a["min"], a["max"] = V.min(0).tolist(), V.max(0).tolist()
    V3.zapisz_glb(p, g, dane)
    return p


def nowa_glb(id_):
    return os.path.join(WYNIK, id_ + ".glb")


# =========================================================================== ruch broni w klipach (wspólny dla mapy i pikseli)
def _scena(rasa, w):
    """(S, p, bryły, W0, kość, R, t broni w spoczynku, aktor, klipy) — jak bronie_v3_kontrola._ciezkie."""
    from swiat.postacie import koty_ras_v3 as B, koty_ras_v3_rasy as R, przymiarka_v3 as P
    from swiat.postacie import bron_w_zbroi as BZ, bronie_gladkie as BG
    from swiat.postacie.biblioteka.postac import macierz_obrotu
    R.zaladuj(rasa)
    P.gra()
    S, p, bryly, W0 = B.stary(rasa)
    kl = w["klasa"]
    nazwy = BZ.klipy_walki(kl, w["rodzaj"])
    kot = w["kot"]
    kosc, Rk, t = p._ramka_zaczepu(kot["zaczep"])
    Rk, t = np.array(Rk, float), np.array(t, float)
    Rb = Rk @ np.array(macierz_obrotu(*kot["rot"]), float)
    return S, p, bryly, W0, kosc, Rb, Rk @ np.array(kot["pos"], float) + t, BG.aktor("kot_" + kl), nazwy


def _glebokosci(arg):
    """Dla punktów Q (układ broni): największa głębokość każdego punktu w głowie, tułowiu i zbroi oraz najniższy y."""
    rasa, w, Q, zbroja = arg
    from swiat.postacie import koty_ras_v3 as B, zbroje_gladkie as Z, bronie_v3_kontrola as K
    S, p, bryly, W0, kosc, Rb, tb, aktor, nazwy = _scena(rasa, w)
    X0 = Q @ Rb.T + tb
    strona = "Left" if kosc.startswith("Left") else "Right"
    trzyma = (strona + "Hand", strona + "LowerArm", kosc)
    sr = {k: np.array(v, float) for k, v in Z.srodki().items()}
    glowa = [(s["kosc"], Z.Powloka("x", s["kosc"], s["V"] - sr.get(s["kosc"], sr["Head"]), s["F"]), s["V"].min(0) - 0.02, s["V"].max(0) + 0.02)
             for s in B.siatki(rasa).values() if s["kosc"] not in trzyma and s["nazwa"].startswith(("Glowa", "Ucho L", "Ucho P", "Kok", "Grzywka", "Pasmo", "Kucyk"))]
    tulow = [b for b in bryly if b["kosc"] in K.GRUPY_CIALA["tulow"]]
    pancerz = [O for q in Z.opis_zestawu(zbroja)["przedmioty"] if q["rzecz"] != "rekawice"
               for O in Z.powloki(Z._uzupelnij(q)) if O.kosc not in trzyma]
    for O in pancerz:
        O.lo, O.hi = np.min([b[3] for b in O.bryly], axis=0), np.max([b[4] for b in O.bryly], axis=0)
    wyn = {"glowa": np.zeros(len(Q)), "tulow": np.zeros(len(Q)), "zbroja": np.zeros(len(Q)), "ziemia": np.full(len(Q), 9.0)}
    m4 = lambda W, k: (np.array(W[k][0], float), np.array(W[k][1], float))                                        # noqa: E731
    for k in aktor.klipy:
        if k.nazwa not in nazwy:
            continue
        for f in range(0, k.dlugosc + 1, 3):
            W = S.KM._fk(p, S.KM._poza_klatki(p, k, f))
            (R0, t0), (R1, t1) = m4(W0, kosc), m4(W, kosc)
            X = (X0 - t0) @ R0 @ R1.T + t1
            np.minimum(wyn["ziemia"], X[:, 1], out=wyn["ziemia"])
            for b in tulow:
                (Ra, ta), (Rc, tc) = m4(W0, b["kosc"]), m4(W, b["kosc"])
                Y = (X - tc) @ Rc @ Ra.T + ta
                np.maximum(wyn["tulow"], S._glebokosc(b, S._lokalnie(W0, b["kosc"], Y)), out=wyn["tulow"])
            for b, O, lo, hi in glowa:
                (Ra, ta), (Rc, tc) = m4(W0, b), m4(W, b)
                Y = (X - tc) @ Rc @ Ra.T + ta
                m = np.nonzero(np.all((Y >= lo) & (Y <= hi), axis=1))[0]
                if len(m):
                    wyn["glowa"][m] = np.maximum(wyn["glowa"][m], O.glebokosc(Y[m] - sr.get(b, sr["Head"])))
            for O in pancerz:
                Rc, tc = m4(W, O.kosc)
                Y = (X - tc) @ Rc - (sr[O.kosc] - np.asarray(W0[O.kosc][1], float))
                m = np.nonzero(np.all((Y >= O.lo) & (Y <= O.hi), axis=1))[0]
                if len(m):
                    wyn["zbroja"][m] = np.maximum(wyn["zbroja"][m], O.glebokosc(Y[m], potwierdz=True))
    return wyn


SIATKA = {"x": np.arange(-1.0, 1.001, 0.08), "z": np.arange(-1.0, 1.001, 0.08)}


def _ys(w):
    return np.arange(-1.5, 1.501, 0.1) if w["rodzaj"] == "luk" else np.arange(-0.9, 2.61, 0.1)


def mapa(ids, ex):
    """Wolne miejsce: na punkt siatki (układ broni) najgorsza głębokość z trzech ras. Zapis: TMP/mapa_<id>.npz + PNG."""
    from swiat.postacie import bronie_v3_kontrola as K, bronie_ikony_v4 as Ja
    from PIL import ImageDraw
    for i in ids:
        w = wpis(i)
        X, Z_ = SIATKA["x"], SIATKA["z"]
        Y = _ys(w)
        Q = np.stack(np.meshgrid(X, Y, Z_, indexing="ij"), -1).reshape(-1, 3)
        kawalki = np.array_split(np.arange(len(Q)), 2)
        zad = [(r, w, Q[c], K.ZBROJA) for r in RASY for c in kawalki]
        r = list(ex.map(Ja._glebokosci, zad))
        pol = {}
        for g in ("glowa", "tulow", "zbroja", "ziemia"):
            po = [np.concatenate([r[n * 2 + j][g] for j in range(2)]) for n in range(len(RASY))]
            pol[g] = (np.min if g == "ziemia" else np.max)(po, axis=0).reshape(len(X), len(Y), len(Z_))
        np.savez_compressed(os.path.join(TMP, "mapa_%s.npz" % i), X=X, Y=Y, Z=Z_, **pol)
        # przekroje XZ co 0,2 studa: czerwony = głowa, niebieski = tułów, zielony = zbroja (dopuszczalne 0,03 już odjęte)
        kom, ile = 9, len(Y)
        kol = 8
        im = Image.new("RGB", (kol * (len(X) * kom + 14), ((ile + kol - 1) // kol) * (len(Z_) * kom + 26)), "white")
        d = ImageDraw.Draw(im)
        for n in range(ile):
            ox, oy = (n % kol) * (len(X) * kom + 14), (n // kol) * (len(Z_) * kom + 26) + 16
            d.text((ox + 2, oy - 14), "%s y=%.1f (x→, z↑)" % (i[:12], Y[n]), fill="black")
            for a in range(len(X)):
                for b in range(len(Z_)):
                    q = [pol[g][a, n, b] for g in ("glowa", "tulow", "zbroja")]
                    c = tuple(int(255 * (1 - min(1, max(0, v) / 0.2) * 0.9)) for v in q)
                    c = (min(c[1], c[2]), min(c[0], c[1]) if q[2] <= 0.03 else 200, min(c[0], c[2])) if max(q) > 0.0 else (255, 255, 255)
                    if pol["ziemia"][a, n, b] < 0:
                        c = (150, 110, 60)
                    if max(q) > 0:
                        c = (255 if q[0] > 0.02 else 90, 200 if q[2] > 0.03 else 60, 255 if q[1] > 0.02 else 60)
                        c = tuple(int(255 - (255 - v) * min(1, 0.25 + max(q) / 0.2)) for v in c)
                    y0 = oy + (len(Z_) - 1 - b) * kom
                    d.rectangle((ox + a * kom, y0, ox + a * kom + kom - 1, y0 + kom - 1), fill=c)
            cx, cy = ox + kom * (len(X) // 2), oy + kom * (len(Z_) // 2)
            d.line((cx, cy, cx + kom, cy + kom), fill="black", width=2)
        im.save(os.path.join(TMP, "mapa_%s.png" % i))
        print("mapa", i, os.path.join(TMP, "mapa_%s.png" % i), flush=True)


# =========================================================================== przybliżone piksele bez Blendera
def _kamera(kierunek, margines, rozmiar):
    """Ta sama kamera co blender_postac.kamera (układ danych gry: +Y góra); zwraca funkcję punkt → (px, py, głębia)."""
    pts = np.array([(x, y, z) for x in (-1.45, 1.45) for y in (0.0, 4.45) for z in (-1.1, 0.8)])
    d = np.array(kierunek, float)
    d /= np.linalg.norm(d)
    prawo = np.cross(-d, (0.0, 1.0, 0.0))
    prawo /= np.linalg.norm(prawo)
    gora = np.cross(prawo, -d)
    a, b, c = pts @ prawo, pts @ gora, pts @ d
    sr = prawo * (a.min() + a.max()) / 2 + gora * (b.min() + b.max()) / 2 + d * (c.min() + c.max()) / 2
    tg = 18.0 / 70.0
    q = pts - sr
    odl = (q @ d + np.maximum(np.abs(q @ prawo), np.abs(q @ gora)) * margines / tg).max()
    oko = sr + d * odl

    def rzut(P):
        q = P - oko
        g = -(q @ d)
        return (0.5 + q @ prawo / g / tg / 2) * rozmiar, (0.5 - q @ gora / g / tg / 2) * rozmiar, g
    return rzut


def _probki(V, F, krok):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    pole = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    ile = np.maximum(1, np.ceil(pole / krok ** 2 * 2.5).astype(int))
    nr = np.repeat(np.arange(len(F)), ile)
    rng = np.random.default_rng(5)
    u, v = rng.random(len(nr)), rng.random(len(nr))
    z = u + v > 1
    u[z], v[z] = 1 - u[z], 1 - v[z]
    return a[nr] + (b - a)[nr] * u[:, None] + (c - a)[nr] * v[:, None]


def _szybkie(arg):
    """[piksele widocznej broni w 4 pozach, % twarzy zasłonięte w spoczynku] dla listy GLB (z-bufor z gęstych punktów, kadr 210 px)."""
    rasa, w, glby = arg
    from swiat.postacie import koty_ras_v3 as B, bronie_v3_plansza as PL, bronie_gladkie_tarcze as TT
    S, p, _b, W0, kosc, Rb, tb, aktor, nazwy = _scena(rasa, w)
    N = 210
    tw = _probki(*[(s["V"], np.asarray(s["F"], int)) for s in B.siatki(rasa).values() if s["nazwa"] == "Twarz"][0], 0.022)
    cialo = [(s["kosc"], _probki(s["V"], np.asarray(s["F"], int), 0.022)) for s in B.siatki(rasa).values()]
    kl = {k.nazwa: k for k in aktor.klipy}
    naz = [n for n in nazwy if n in kl]
    wyn = [[] for _ in glby]
    pkt = [_probki(*TT.trojkaty_glb(g), 0.018) @ Rb.T + tb for g in glby]
    for poza, cz in FAZY:
        k = kl[next(n for n in naz if n.startswith("idle" if poza == "sp" else "atak"))]
        W = S.KM._fk(p, S.KM._poza_klatki(p, k, int(k.dlugosc * cz)))
        ruch = lambda X, b: (X - np.array(W0[b][1], float)) @ np.array(W0[b][0], float) @ np.array(W[b][0], float).T + np.array(W[b][1], float)   # noqa: E731
        rzut = _kamera(PL._kadr(B.KADRY, poza, kosc.startswith("Left")), 1.1 if poza == "sp" else 1.45, N)

        def bufor(P):
            x, y, g = rzut(P)
            i = np.clip(y.astype(int), 0, N - 1) * N + np.clip(x.astype(int), 0, N - 1)
            z = np.full(N * N, 1e9)
            np.minimum.at(z, i, g)
            return z
        zc = bufor(np.concatenate([ruch(P, b) for b, P in cialo]))
        zt = bufor(ruch(tw, "Head"))
        twarz = (zt < 1e8) & (zt < zc + 0.01)
        for n, X in enumerate(pkt):
            zb = bufor(ruch(X, kosc))
            wyn[n].append(int(((zb < 1e8) & (zb < zc + 0.01)).sum() * 4))
            if poza == "sp":
                oslona = 100.0 * (twarz & (zb < zt)).sum() / max(1, twarz.sum())
                wyn[n].append(round(float(oslona), 1))
    return [[x[0]] + x[2:] + [x[1]] for x in wyn]


def szybko(ids, ex, dodatkowe=()):
    """Tabela przybliżonych pikseli: dziś i nowa (skala jak w kadrze 420 px)."""
    from swiat.postacie import bronie_ikony_v4 as Ja
    for i in ids:
        glby = [dzis_glb(i), nowa_glb(i)] + list(dodatkowe)
        r = list(ex.map(Ja._szybkie, [(ra, wpis(i), glby) for ra in RASY]))
        for ra, x in zip(RASY, r):
            for nz, q in zip(["dziś", "nowa"] + [os.path.basename(os.path.dirname(g)) for g in dodatkowe], x):
                d = x[0]
                print("%-22s %-12s %-6s spoczynek %5d (%+4.0f%%)  atak %s śr. %5.0f (%+4.0f%%)  twarz zasłonięta %.1f%%" % (
                    i, ra, nz, q[0], 100 * (q[0] / d[0] - 1), q[1:4], np.mean(q[1:4]), 100 * (np.mean(q[1:4]) / np.mean(d[1:4]) - 1), q[4]), flush=True)


# =========================================================================== siatka: części zamknięte, kolor na ścianę
def _norm(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


def obrot_y(kat):
    a = np.radians(kat)
    return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])


class Model:
    """Części broni pogrupowane w siatki GLB. dodaj(V, F, kolory): zamknięta bryła, kolor RRGGBB na trójkąt."""

    def __init__(self, id_):
        self.id, self.cz, self.neon, self.puste = id_, {}, {}, {}

    def dodaj(self, czesc, siatka=None, kat=38.0, M=None, t=None):
        V, F, kol = czesc
        V, F = np.array(V, float), np.array(F, int)
        if M is not None:
            V = V @ np.asarray(M, float).T
        if t is not None:
            V = V + np.asarray(t, float)
        q = np.round(V, 4)
        zdeg = np.array([len({tuple(q[a]), tuple(q[b]), tuple(q[c])}) < 3 for a, b, c in F])
        F, kol = F[~zdeg], [k for k, z in zip(kol, zdeg) if not z]
        obj = np.einsum("ij,ij->i", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum()
        if obj < 0:
            F = F[:, ::-1]
        self.cz.setdefault(siatka or self.id, []).append((V, F, kol, kat))

    def zlozone(self, siatka):
        """(V, N, F, kolory, nr koloru na wierzchołek): normalne ważone polem, wygładzone poniżej kąta części."""
        Vs, Ns, Ks, Fs, off = [], [], [], [], 0
        kolory = sorted({k for c in self.cz[siatka] for k in c[2]})
        for V, F, kol, kat in self.cz[siatka]:
            _u, inv = np.unique(np.round(V, 4), axis=0, return_inverse=True)
            inv = inv.ravel()
            G = inv[F]
            n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
            pole = np.maximum(np.linalg.norm(n, axis=1), 1e-12)
            e = n / pole[:, None]
            sasiad = [[] for _ in range(inv.max() + 1)]
            for f, tr in enumerate(G):
                for v in tr:
                    sasiad[v].append(f)
            prog, klucze = np.cos(np.radians(kat)), {}
            Fn = np.zeros_like(F)
            for f in range(len(F)):
                nr = kolory.index(kol[f])
                for j in range(3):
                    s = np.array(sasiad[G[f, j]])
                    s = s[e[s] @ e[f] > prog - 1e-9]
                    m = _norm((e[s] * pole[s, None]).sum(0))
                    k = (G[f, j], nr, tuple(np.round(m, 3)))
                    if k not in klucze:
                        klucze[k] = len(Vs)
                        Vs.append(V[F[f, j]])
                        Ns.append(m)
                        Ks.append(nr)
                    Fn[f, j] = klucze[k]
            Fs.append(Fn)
        return np.array(Vs), np.array(Ns), np.concatenate(Fs), kolory, np.array(Ks)

    def zapisz(self, sciezka):
        """GLB jak dzisiejsze bronie: siatka główna z paletą, Swiec_*/Orbita_*/Cieciwa osobno, puste węzły zaczepów."""
        g = {"asset": {"version": "2.0", "generator": "bronie_ikony_v4.py"}, "scene": 0, "scenes": [{"name": "Scene", "nodes": []}], "nodes": [],
             "meshes": [], "materials": [], "textures": [], "images": [], "accessors": [], "bufferViews": [], "buffers": [{"byteLength": 0}],
             "samplers": [{"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}], "extensionsUsed": ["KHR_materials_specular"]}
        dane, liczba = bytearray(), {}

        def widok(b, cel=None):
            dane.extend(b"\0" * (-len(dane) % 4))
            g["bufferViews"].append(dict({"buffer": 0, "byteOffset": len(dane), "byteLength": len(b)}, **({"target": cel} if cel else {})))
            dane.extend(b)
            return len(g["bufferViews"]) - 1

        def akc(tab, typ, ct=5126, cel=34962):
            a = {"bufferView": widok(tab.tobytes(), cel), "componentType": ct, "count": len(tab), "type": typ}
            if typ == "VEC3":
                a["min"], a["max"] = tab.min(0).tolist(), tab.max(0).tolist()
            g["accessors"].append(a)
            return len(g["accessors"]) - 1
        wspolna = [n for n in sorted(self.cz) if n not in self.neon]
        paleta = sorted({k for n in wspolna for c in self.cz[n] for k in c[2]})
        im = Image.new("RGB", (4 * len(paleta), 4))
        for j, k in enumerate(paleta):
            im.paste(tuple(int(k[q:q + 2], 16) for q in (0, 2, 4)), (4 * j, 0, 4 * j + 4, 4))
        kat = os.path.join(os.path.dirname(sciezka), self.id + "_tekstury")
        os.makedirs(kat, exist_ok=True)
        im.save(os.path.join(kat, self.id + "_kolor.png"))
        with open(os.path.join(kat, self.id + "_kolor.png"), "rb") as f:
            g["images"].append({"bufferView": widok(f.read()), "mimeType": "image/png", "name": self.id + "_kolor"})
        g["textures"].append({"sampler": 0, "source": 0})
        g["materials"].append({"name": self.id + "_Mat", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": 0.72},
                               "extensions": {"KHR_materials_specular": {"specularFactor": 0.6}}})
        for n in sorted(self.cz):
            V, N, F, kolory, nr = self.zlozone(n)
            if n in self.neon:
                lin = [round((int(self.neon[n][q:q + 2], 16) / 255.0) ** 2.2, 4) for q in (0, 2, 4)]
                g["materials"].append({"name": n + "_Neon", "pbrMetallicRoughness": {"baseColorFactor": lin + [1], "metallicFactor": 0, "roughnessFactor": 0.4},
                                       "emissiveFactor": [round(v * 0.8, 4) for v in lin]})
                mat, u = len(g["materials"]) - 1, np.full(len(V), 0.5)
            else:
                mat, u = 0, (np.array([paleta.index(k) for k in kolory])[nr] + 0.5) / len(paleta)
            uv = np.stack([u, np.full(len(V), 0.5)], 1)
            g["meshes"].append({"name": n, "primitives": [{"attributes": {"POSITION": akc(V.astype("<f4"), "VEC3"), "NORMAL": akc(N.astype("<f4"), "VEC3"),
                                "TEXCOORD_0": akc(uv.astype("<f4"), "VEC2")}, "indices": akc(F.astype("<u4").reshape(-1), "SCALAR", 5125, 34963), "material": mat}]})
            g["nodes"].append({"mesh": len(g["meshes"]) - 1, "name": n})
            liczba[n] = len(F)
        for n, poz in self.puste.items():
            g["nodes"].append({"name": n, "translation": list(poz)})
        g["scenes"][0]["nodes"] = list(range(len(g["nodes"])))
        V3.zapisz_glb(sciezka, g, dane)
        return liczba


def loft(ringi, kolor):
    """Pierścienie (n × 3) połączone ścianami, denka z wachlarza. kolor: RRGGBB albo funkcja (odcinek, bok) → RRGGBB;
    denka mają odcinek −1 i len(ringi) − 1."""
    R = [np.asarray(r, float) for r in ringi]
    n, m = len(R[0]), len(R)
    barwa = kolor if callable(kolor) else (lambda i, j: kolor)
    V, F, K_ = list(np.concatenate(R)), [], []
    for i in range(m - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            F += [[a, b, b + n], [a, b + n, a + n]]
            K_ += [barwa(i, j)] * 2
    for i, nr in ((0, -1), (m - 1, m - 1)):
        V.append(R[i].mean(0))
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            F.append([b, a, len(V) - 1] if i == 0 else [a, b, len(V) - 1])
            K_.append(barwa(nr, j))
    return np.array(V), F, K_


def rura(punkty, promienie, kolor, boki=6, plaska=1.0, os=None, faza=0.0):
    """Rurka wzdłuż łamanej; plaska < 1 spłaszcza przekrój w kierunku prostopadłym do `os`."""
    P = np.asarray(punkty, float)
    r = np.broadcast_to(np.asarray(promienie, float), (len(P),))
    ringi, u = [], None
    for i in range(len(P)):
        t = _norm(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
        if os is not None:
            u = np.asarray(os, float)
        elif u is None:
            u = np.cross(t, [0.31, 0.2, 0.93])
        u = _norm(u - t * (u @ t))
        w = np.cross(t, u)
        k = np.linspace(0, 2 * np.pi, boki, endpoint=False) + faza
        ringi.append(P[i] + (np.outer(np.cos(k), u) + np.outer(np.sin(k), w) * plaska) * r[i])
    return loft(ringi, kolor)


def petla(punkty, r, kolory, boki=5, srodek=(0, 0, 0)):
    """Zamknięta pętla (sznur, pierścień): przekrój prowadzony od środka; kolory: lista powtarzana co odcinek."""
    P = np.asarray(punkty, float)
    n = len(P)
    V, F, K_ = [], [], []
    k = np.linspace(0, 2 * np.pi, boki, endpoint=False)
    for i in range(n):
        t = _norm(P[(i + 1) % n] - P[i - 1])
        u = P[i] - np.asarray(srodek, float)
        u = _norm(u - t * (u @ t))
        w = np.cross(t, u)
        V += list(P[i] + (np.outer(np.cos(k), u) + np.outer(np.sin(k), w)) * (r[i % len(r)] if np.ndim(r) else r))
    for i in range(n):
        for j in range(boki):
            a, b = i * boki + j, i * boki + (j + 1) % boki
            c, d = (a + boki) % (n * boki), (b + boki) % (n * boki)
            F += [[a, b, d], [a, d, c]]
            K_ += [kolory[i % len(kolory)]] * 2
    return np.array(V), F, K_


def obrot(profil, kolor, segm=12, sx=1.0, sz=1.0):
    """Bryła obrotowa wokół Y: profil [(r, y)]; kolor jak w loft (odcinek profilu, bok)."""
    k = np.linspace(0, 2 * np.pi, segm, endpoint=False)
    return loft([np.stack([r * sx * np.cos(k), np.full(segm, y), r * sz * np.sin(k)], 1) for r, y in profil], kolor)


def bryla(punkty, faza, kolor, krawedz):
    """Wypukła, ciosana bryła z fazowanymi krawędziami. kolor(normalna) → RRGGBB ściany; krawedz(normalna) → fazy.
    Zwraca (część, równania ścian) — równania służą do owijania sznurem (`na_bryle`)."""
    from scipy.spatial import ConvexHull
    P = np.asarray(punkty, float)
    H = ConvexHull(P)
    grupy = {}
    for s, e in zip(H.simplices, H.equations):
        grupy.setdefault(tuple(np.round(e, 3)), []).append(s)
    Q, normalne = [], []
    for e, s in grupy.items():
        v = P[np.unique(np.concatenate(s))]
        c = v.mean(0)
        d = v - c
        Q.append(c + d * np.maximum(0.25, 1 - faza / np.maximum(np.linalg.norm(d, axis=1), 1e-9))[:, None])
        normalne.append(_norm(e[:3]))
    Q, normalne = np.concatenate(Q), np.array(normalne)
    H2 = ConvexHull(Q)
    F, K_ = [], []
    for s, e in zip(H2.simplices, H2.equations):
        a, b, c = Q[s]
        F.append(list(s) if np.cross(b - a, c - a) @ e[:3] > 0 else list(s[::-1]))
        sciana = (normalne @ e[:3]).max() > 0.9996
        K_.append((kolor if sciana else krawedz)(e[:3]))
    return (Q, F, K_), H2.equations


def na_bryle(rownania, srodek, kierunki, nad):
    """Punkty na powierzchni wypukłej bryły w podanych kierunkach od środka, odsunięte o `nad`."""
    wyn = []
    for d in kierunki:
        d = _norm(d)
        a = rownania[:, :3] @ d
        t = (-(rownania[:, 3] + rownania[:, :3] @ srodek)[a > 1e-6] / a[a > 1e-6]).min()
        wyn.append(np.asarray(srodek) + d * (t + nad))
    return np.array(wyn)


def soczewka(obrys, h, kolor, z0=0.0, h2=None):
    """Płaski kształt XY (gwiazda, romb) z wypukłym środkiem po obu stronach: gwiazda-kryształ, liść, klejnot."""
    O = np.asarray(obrys, float)
    n = len(O)
    c = O.mean(0)
    V = [[*q, z0] for q in O] + [[*c, z0 + h], [*c, z0 - (h if h2 is None else h2)]]
    F = [[i, (i + 1) % n, n] for i in range(n)] + [[(i + 1) % n, i, n + 1] for i in range(n)]
    barwa = kolor if callable(kolor) else (lambda j: kolor)
    return np.array(V), F, [barwa(i) for i in range(n)] * 2


def lisc(dl, szer, kolory, grub=0.05):
    """Liść wzdłuż +Y od (0, 0, 0): dwie jasności po bokach nerwu, wygięty czubek."""
    ringi = []
    for t, w in ((0.0, 0.12), (0.18, 0.62), (0.42, 1.0), (0.7, 0.72), (0.9, 0.3), (1.0, 0.02)):
        z = 0.10 * dl * t * t
        x = szer / 2 * w
        g = grub * (0.35 + 0.65 * w)
        ringi.append([[-x, t * dl, z], [0, t * dl, z + g], [x, t * dl, z], [0, t * dl, z - g]])
    return loft(ringi, lambda i, j: kolory[0] if j in (0, 3) else kolory[1])


def ustaw(kierunek, lico=(0, 0, 1)):
    """Macierz obracająca +Y części na `kierunek`, a jej +Z możliwie na `lico`."""
    y = _norm(kierunek)
    z = np.asarray(lico, float)
    z = _norm(z - y * (z @ y))
    return np.stack([np.cross(y, z), y, z], 1)


def bron(id_):
    def wrap(f):
        BRONIE[id_] = f
        return f
    return wrap


# =========================================================================== KIJ Z KAMIENIEM (Shared.Items: StarterClub)
KAMIEN = ((-0.24, 1.55, -0.15), (0.67, 0.54, 0.55))                     # środek i połowy wymiarów


@bron("kij_z_kamieniem")
def kij_z_kamieniem():
    """Ikona: gruby krzywy kij z sękiem, wielki ciosany kamień obwiązany sznurem na krzyż, trzy zwoje sznura pod
    kamieniem, ścięty koniec kija nad kamieniem."""
    m = Model("kij_z_kamieniem")
    D, DJ, DC, CIECIE = "8F5730", "B57B45", "6A3E22", "D9A768"
    drewno = lambda i, j: CIECIE if i == -1 else (DJ if j in (2, 3) else DC if j in (6, 7) else D)                     # noqa: E731
    m.dodaj(rura([(0.03, -0.54, 0), (0.02, -0.40, 0), (0, -0.15, 0), (0, 0.15, 0), (-0.05, 0.42, 0), (-0.06, 0.70, -0.02), (-0.06, 1.05, -0.06)],
                 (0.15, 0.17, 0.155, 0.155, 0.19, 0.21, 0.24), drewno, boki=8, os=(1, 0, 0)))
    m.dodaj(rura([(-0.08, 0.34, 0.03), (-0.26, 0.45, 0.07), (-0.41, 0.58, 0.10)], (0.15, 0.13, 0.115), lambda i, j: CIECIE if i == 2 else (DJ if j in (1, 2) else D), boki=7))
    # kamień: duży ciosany blok ze ściętymi narożami, dalej od głowy i tułowia (ku końcowi broni)
    c, H = np.array(KAMIEN[0]), np.array(KAMIEN[1])
    pk = []
    for n, z in enumerate((zx, zy, zz) for zx in (-1, 1) for zy in (-1, 1) for zz in (-1, 1)):
        z = np.array(z, float)
        for o in range(3):
            v = z.copy()
            v[o] *= 1 - (0.62, 0.86, 0.48, 0.74, 0.90, 0.52, 0.70, 0.60)[n] * (1.0, 0.9, 1.1)[o]
            v *= H
            pk.append(c + (v[0] * (1 - 0.16 * v[1]) + 0.10 * v[1], v[1] + 0.09 * v[0], v[2]))
    sw = _norm((-0.45, 0.62, 0.62))
    ton = lambda n: "B3B4C2" if n @ sw > 0.50 else "9293A5" if n @ sw > -0.52 else "6B6888"                            # noqa: E731
    kamien, row = bryla(pk, 0.055, ton, lambda n: "CFD0DB" if n @ sw > 0.25 else "8583A0")
    m.dodaj(kamien, kat=12)
    SZ = ("D2A566", "B08245")
    k = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    for u, w in (((0.12, 1.0, 0.0), (0.22, 0, 1.0)), ((0, 1.0, 0.08), (1.0, 0, -0.18)), ((1.0, 0.16, 0.0), (0, 0.05, 1.0))):   # sznur jak na paczce
        u, w = _norm(u), _norm(w)
        m.dodaj(petla(na_bryle(row, c, [u * np.cos(q) + w * np.sin(q) for q in k], 0.018), 0.056, SZ, 5, c), kat=50)
    k = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    for y, r in ((0.68, 0.245), (0.80, 0.275), (0.92, 0.305)):
        m.dodaj(petla([(-0.06 + r * np.cos(q), y + 0.03 * np.cos(q), -0.04 + r * np.sin(q)) for q in k], 0.075, SZ, 5, (-0.06, y, -0.04)), kat=50)
    m.dodaj(rura([(-0.10, 1.95, -0.10), (-0.12, 2.18, -0.10), (-0.12, 2.34, -0.10)], (0.27, 0.29, 0.25), lambda i, j: CIECIE if i == 2 else (DJ if j in (2, 3) else DC if j in (6, 7) else D), boki=8, os=(1, 0, 0)))
    return m


# =========================================================================== OSTRZE SERCA GAJU (legenda Lasu)
OBROT_SERCA = -15.0


@bron("las_legenda_straznik")
def ostrze_serca_gaju():
    """Ikona: szeroka jasna klinga z ciemniejszym środkiem i spiczastym sztychem, jelec z gałęzi ze szmaragdem w
    romb, zielone pnącze z liśćmi wokół klingi, szmaragd w głowicy. Przekrój: gruby romb, czytelny także od krawędzi."""
    m = Model("las_legenda_straznik")
    m.neon["Swiec_Szmaragd"] = "5CFFA8"
    R = obrot_y(OBROT_SERCA)
    K, KJ, KC = "8A5A34", "B98149", "5F3B22"
    kora = lambda i, j: KJ if j in (0, 1) else KC if j == 3 else K                                                    # noqa: E731
    # klinga
    ST = [(0.46, 0.27, 0.15), (0.57, 0.40, 0.17), (0.69, 0.31, 0.19), (0.95, 0.345, 0.205), (1.12, 0.355, 0.21), (1.30, 0.365, 0.215), (1.46, 0.37, 0.215), (1.84, 0.375, 0.20), (2.50, 0.012, 0.015)]
    ys, ws, ts = (np.array(q) for q in zip(*ST))

    def przekroj(y, w, t, skos):
        a, e = max(w - 0.115, w * 0.5), 0.035 * min(1, w / 0.2)
        pol = [(w, e), (a, 0.52 * t), (0.0, t), (-a, 0.52 * t), (-w, e)]
        return [(x, y + skos * x, z) for x, z in pol + [(x, -z) for x, z in pol[::-1]]]
    skos = (0, 0, 0, 0.45, 0.45, 0.45, 0.45, 0, 0)

    def stal(i, j):
        if j in (0, 3, 4, 5, 8, 9):                                  # jasne krawędzie
            return "F7FCFF"
        jasna = j in (2, 6)                                          # lewa połowa jasna, prawa w cieniu (jak na ikonie)
        return ("E3EFF6" if i in (3, 5) else "BDD1DE") if jasna else ("A3BACB" if i in (3, 5) else "6F8CA6")
    m.dodaj(loft([przekroj(y, w, t, s) for y, w, t, s in zip(ys, ws, ts, skos)], stal), kat=14, M=R)
    # pnącze: spirala po elipsie wokół klingi, cztery duże liście
    fi = np.linspace(-0.5, 2 * np.pi * 1.2, 38)
    y = np.linspace(0.70, 1.80, len(fi))
    ew, et = np.interp(y, ys, ws) + 0.035, np.interp(y, ys, ts) + 0.05
    P = np.stack([ew * np.cos(fi), y, et * np.sin(fi)], 1)
    m.dodaj(rura(P, np.interp(np.arange(len(fi)), [0, 3, 33, 37], [0.02, 0.052, 0.050, 0.015]), lambda i, j: "86D14E" if j in (0, 1, 5) else "4F9A33", boki=6), kat=50, M=R)
    for n, (kier, dl) in {14: ((-0.8, 0.6, 0.45), 0.36), 23: ((-0.3, 0.8, -0.75), 0.30), 31: ((0.85, 0.6, 0.3), 0.36)}.items():
        m.dodaj(lisc(dl, 0.25, ("9BE65C", "5DB53C")), kat=20, M=R @ ustaw(kier, (0.2, 0.2, 1)), t=R @ P[n])
    # jelec z gałęzi i oprawa klejnotu
    G = [([(0.12, 0.36, 0), (0.32, 0.33, 0.0), (0.45, 0.43, -0.08), (0.51, 0.67, -0.14)], (0.12, 0.105, 0.08, 0.02)),
         ([(0.24, 0.32, 0), (0.40, 0.23, 0.0), (0.52, 0.25, -0.03)], (0.08, 0.065, 0.018)),
         ([(0.22, 0.36, 0.05), (0.31, 0.46, 0.12), (0.33, 0.68, 0.15)], (0.085, 0.062, 0.015)),
         ([(-0.12, 0.36, 0), (-0.32, 0.33, 0.0), (-0.47, 0.45, 0.04), (-0.53, 0.72, 0.08)], (0.12, 0.105, 0.08, 0.02)),
         ([(-0.24, 0.32, 0), (-0.38, 0.23, 0.03), (-0.49, 0.26, 0.08)], (0.08, 0.065, 0.018)),
         ([(-0.22, 0.36, -0.05), (-0.31, 0.46, -0.13), (-0.34, 0.66, -0.14)], (0.085, 0.062, 0.015))]
    for pk, r in G:
        m.dodaj(rura(pk, r, kora, boki=5), kat=50, M=R)
    romb = [(0.27, 0), (0, 0.22), (-0.27, 0), (0, -0.17)]
    oprawa, _ = bryla([(x * s, 0.36 + y_ * s, z) for x, y_ in romb for s, z in ((1.0, 0.12), (1.0, -0.12), (0.74, 0.205), (0.74, -0.205))], 0.03,
                      lambda n: KJ if abs(n[2]) > 0.5 else K, lambda n: "D49C5E")
    m.dodaj(oprawa, kat=12, M=R)
    for z in (1, -1):
        m.dodaj(soczewka([(0.155, 0.3594), (0, 0.3594 + 0.135), (-0.155, 0.3594), (0, 0.3594 - 0.115)], 0.075, "5CFFA8", z0=z * 0.195, h2=0.03), "Swiec_Szmaragd", kat=10, M=R)
    # rękojeść z owijką i głowica z klejnotem
    H = [(0.075, -0.24)] + [(r, y_) for q in np.arange(-0.20, 0.17, 0.09) for r, y_ in ((0.092, q), (0.078, q + 0.045))] + [(0.10, 0.24)]
    m.dodaj(obrot(H, lambda i, j: KJ if i % 2 else K, segm=8), kat=25)
    m.dodaj(obrot([(0.07, -0.20), (0.135, -0.24), (0.145, -0.30), (0.12, -0.35)], K, segm=8), kat=25)
    m.dodaj(obrot([(0.02, -0.455), (0.085, -0.43), (0.12, -0.375), (0.115, -0.32), (0.06, -0.28)], "5CFFA8", segm=8), "Swiec_Szmaragd", kat=40)
    return m


# =========================================================================== ŁUK PÓŁKSIĘŻYCA (Unique Zwiadowcy)
@bron("unique_kosmokot")
def luk_polksiezyca():
    """Ikona: łuk-sierp: miętowy, pulchny brzeg księżyca od lica i granatowa płyta ku cięciwie, gwiazda na każdym
    ramieniu, koralowe pierścienie, miętowa owijka. Ciało kota jest po stronie +X, więc grubość rośnie ku −X."""
    m = Model("unique_kosmokot")
    m.neon.update({"Swiec_Gwiazdy": "8CFFD2", "Swiec_Blask": "E9FFF7"})
    MI, MJ, MC, GR, GJ, GC = "8BE8BE", "C4F7DF", "5DB39A", "3D4180", "6C7BC4", "2B2D5C"
    # stacje ramienia: y, z lica, z krawędzi od cięciwy, połowa grubości
    ST = [(0.27, 0.15, -0.12, 0.10), (0.40, 0.17, -0.26, 0.15), (0.55, 0.13, -0.36, 0.175), (0.70, 0.05, -0.41, 0.175),
          (0.84, -0.07, -0.44, 0.155), (0.94, -0.19, -0.465, 0.125), (1.005, -0.30, -0.485, 0.09), (1.05, -0.41, -0.505, 0.05), (1.075, -0.505, -0.515, 0.015)]

    def przekroj(y, zl, zc, t):
        s = zc - zl
        x0 = -0.045 * min(1, t / 0.12)
        nach = 0.30 * max(0.0, y - 0.45)                              # ku czubkowi przekrój skręca prostopadle do łuku
        P = [(0.0, 0.50 * t), (0.08, 0.92 * t), (0.17, t), (0.27, 0.97 * t), (0.30, 0.82 * t), (0.84, 0.52 * t), (1.0, 0.14 * t)]
        pk = [(x0 + g * 0.82, y - nach * u * -s, zl + u * s) for u, g in P]
        return pk + [(x0 - g * 1.35, q[1], q[2]) for q, (_u, g) in list(zip(pk, P))[::-1]]

    def ton(i, j):
        if i < 0:
            return MC
        if j == 13:
            return MJ
        if j == 6:
            return GJ
        j = j if j < 6 else 12 - j
        return (MJ, MI, MI, MC, GR, GJ)[j]
    for zn in (1, -1):
        L = np.diag([1.0, zn, 1.0])
        m.dodaj(loft([przekroj(*q) for q in ST], ton), kat=32, M=L)
        # biały błysk na miętowym brzegu i gwiazda po obu stronach
        for bok in (1, -1):
            zew = lambda y, dz: (-0.045 + (0.82 if bok > 0 else -1.35) * np.interp(y, [q[0] for q in ST], [q[3] for q in ST]) - bok * 0.006, y,    # noqa: E731,B023
                                 np.interp(y, [q[0] for q in ST], [q[1] for q in ST]) + dz)
            m.dodaj(rura([zew(0.62, -0.06), zew(0.72, -0.065), zew(0.80, -0.065), zew(0.87, -0.06)], (0.010, 0.030, 0.027, 0.008), "E9FFF7", boki=4, os=(0, 0, 1), plaska=0.5), "Swiec_Blask", kat=30, M=L)
            kat0 = 0.35
            gw = [((0.135 if k % 2 == 0 else 0.062) * np.cos(kat0 + np.pi * k / 5), (0.135 if k % 2 == 0 else 0.062) * np.sin(kat0 + np.pi * k / 5)) for k in range(10)]
            x = -0.045 + (0.82 if bok > 0 else -1.35) * 0.68 * 0.175
            m.dodaj(soczewka([(-0.17 + a, 0.575 + b_) for a, b_ in gw], 0.05, "8CFFD2", h2=0.05), "Swiec_Gwiazdy", kat=8,
                    M=L @ np.array([[0, 0, 1.0], [0, 1.0, 0], [1.0, 0, 0]]), t=(x, 0, 0))
        m.dodaj(obrot([(0.07, 0.20), (0.15, 0.205), (0.195, 0.245), (0.20, 0.285), (0.165, 0.325), (0.07, 0.33)],
                      lambda i, j: "FFB6A0" if i in (2, 3) and j in (6, 7, 8) else "D95F58" if i in (0, 4) else "FF8571", segm=12), kat=40, M=L, t=(-0.01, 0, 0.01))
    m.dodaj(obrot([(0.088 if n % 2 else 0.098, y_) for n, y_ in enumerate(np.linspace(-0.23, 0.23, 9))], lambda i, j: (MI, MJ)[(i // 2) % 2] if i >= 0 else MI, segm=10), kat=30)
    # planety: ten sam środek i promień orbity co dziś (_efekty.json: promień 0,21, kąty 35° i 215°)
    kula = lambda r, segm: [(r * np.sin(a), -r * np.cos(a)) for a in np.linspace(0.12, np.pi - 0.12, segm)]             # noqa: E731
    p1, p2 = (0.172, -0.1205, 0.31), (-0.172, 0.1205, 0.31)
    m.dodaj(obrot(kula(0.058, 7), lambda i, j: ("BC4C54", "FF8571", "FF8571", "FFB6A0")[min(3, max(0, i) // 2)], segm=10), "Orbita_1", kat=60, t=p1)
    k = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    m.dodaj(petla([(0.09 * np.cos(q), 0.03 * np.cos(q), 0.09 * np.sin(q)) for q in k], 0.016, ("FFF0D2",), 4), "Orbita_1", kat=50, t=p1)
    m.dodaj(obrot(kula(0.042, 6), MI, segm=8), "Orbita_2", kat=60, t=p2)
    g, d = (0.0, 0.9797, -0.3999), (0.0, -0.9797, -0.3999)
    m.dodaj(rura([d, (0, 0, -0.3999), g], 0.015, "B9FFE6", boki=6), "Cieciwa", kat=60)
    m.puste = {"Cieciwa_Dol": d, "Cieciwa_Gora": g, "Cieciwa_Srodek": (0.0, 0.0, -0.3999)}
    return m


def buduj(ids, wyj=WYNIK):
    """GLB + kopia dzisiejszego _efekty.json (zaczepy, części świecące i krążące, cięciwa bez zmian)."""
    for i in ids:
        n = BRONIE[i]().zapisz(os.path.join(wyj, i + ".glb"))
        for kon in ("_efekty.json", "_cieciwa.json"):
            if os.path.isfile(os.path.join(GLADKIE, i + kon)):
                shutil.copyfile(os.path.join(GLADKIE, i + kon), os.path.join(wyj, i + kon))
        print("%-24s %d trójkątów %s" % (i, sum(n.values()), n), flush=True)


# =========================================================================== Blender: maski, rendery, pomiar, plansza
def maska_glb(zrodlo, wyj):
    """Kopia GLB, w której cała broń (z częściami świecącymi, krążącymi i cięciwą) świeci czystą magentą."""
    g, dane = V3.czytaj_glb(zrodlo)
    g["materials"] = [{"name": "maska", "pbrMetallicRoughness": {"baseColorFactor": [1, 0, 1, 1], "metallicFactor": 0, "roughnessFactor": 1}, "emissiveFactor": [1, 0, 1]}]
    for m in g["meshes"]:
        for q in m["primitives"]:
            q["material"] = 0
            q["attributes"] = {k: v for k, v in q["attributes"].items() if k in ("POSITION", "NORMAL")}
    os.makedirs(os.path.dirname(wyj), exist_ok=True)
    V3.zapisz_glb(wyj, g, dane)
    return wyj


def renderuj(rasa, zad, rozmiar=420, probki=8, zbroja=None):
    """zad: [(klucz, id, glb, poza, część klipu)] → {klucz: png}. Kadr i światło jak bronie_v3_plansza.renderuj."""
    from swiat.postacie import przymiarka_v3 as P, koty_ras_v3 as B, koty_ras_v3_rasy as R, bronie_v3_plansza as PL
    from swiat.postacie import bron_w_zbroi as BZ, bronie_gladkie as BG
    from swiat.postacie.biblioteka.postac import macierz_obrotu, mnoz, pakiet, razy_wektor, zapisz_json
    R.zaladuj(rasa)
    P.gra()
    os.makedirs(B.CACHE, exist_ok=True)
    kat = os.path.join(TMP, "render")
    os.makedirs(kat, exist_ok=True)
    tmp, png, cialo = B._dane_ciala(rasa)
    p, _ = B._pakiet(rasa, tmp, nowy=True)
    for kl in ("zwiadowca", "wojownik", "mag"):
        for k in BG.aktor("kot_" + kl).klipy:
            k = copy.deepcopy(k)
            k.nazwa = kl + ":" + k.nazwa
            p.klipy.append(k)
    pak = os.path.join(kat, "pakiet_%s.json" % rasa)
    zapisz_json(pakiet([p]), pak)
    dl = {k.nazwa: k.dlugosc for k in p.klipy}
    koty, wyn = [], {}
    for klucz, i, glb, poza, cz in zad:
        w = wpis(i)
        naz = [n for n in BZ.klipy_walki(w["klasa"], w["rodzaj"]) if w["klasa"] + ":" + n in dl]
        klip = w["klasa"] + ":" + next(n for n in naz if n.startswith("idle" if poza == "sp" else "atak"))
        k = w["kot"]
        kosc, Rk, t = p._ramka_zaczepu(k["zaczep"])
        v = razy_wektor(Rk, k["pos"])
        wyj = os.path.join(kat, "%s_%s.png" % (rasa, klucz))
        koty.append({"nowy": True, "tmp": tmp, "klip": klip, "klatka": int(dl[klip] * cz), "kierunek": PL._kadr(B.KADRY, poza, kosc.startswith("Left")),
                     "rozmiar": rozmiar, "probki": probki, "wyj": wyj, "blisko": False, "plik_pakietu": pak, "id_modelu": p.id, "margines": 1.1 if poza == "sp" else 1.45,
                     "przedmioty": [{"glb": glb, "kosc": kosc, "t0": [t[j] + v[j] for j in range(3)], "R0": [list(r) for r in mnoz(Rk, macierz_obrotu(*k["rot"]))]}], "zbroje": []})
        wyn[klucz] = wyj
    B._blender({"wyj": kat, "tmp": tmp, "cialo": cialo, "tekstura": png, "koty": koty, "glb": os.path.join(tmp, "x.glb")}, tmp)
    return wyn


def _magenta(f):
    a = np.array(Image.open(f).convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return int(((r > 90) & (b > 90) & (g < 0.5 * np.minimum(r, b))).sum())


def kontrola(ids, ex):
    """Bramki z bronie_v3_kontrola (cała powierzchnia, wszystkie klipy walki) dla dzisiejszej i nowej; wynik na rasę."""
    from swiat.postacie import bronie_v3_kontrola as K
    x = K.mierz([(wpis(i), g) for i in ids for g in (dzis_glb(i), nowa_glb(i))], ex)
    wyn = {}
    for n, i in enumerate(ids):
        d, q = x[2 * n], x[2 * n + 1]
        zle = []
        for r in RASY:
            a, b = d["rasy"][r], q["rasy"][r]
            zle += ["%s/%s %.3f→%.3f" % (p, r, a[p], b[p]) for p in ("glowa", "tulow", "zbroja") if b[p] > a[p] + 0.03 + 1e-9]
            if b["ziemia"] < min(0.0, a["ziemia"]) - 0.03:
                zle.append("ziemia/%s %.3f→%.3f" % (r, a["ziemia"], b["ziemia"]))
            if b["luz"] > max(K.LUZ_ZERO, a["luz"]):
                zle.append("luz/%s %.3f" % (r, b["luz"]))
        if q["trojkaty"] > 4500:
            zle.append("trojkaty %d" % q["trojkaty"])
        if q["otwarte"]:
            zle.append("otwarte krawędzie %d" % q["otwarte"])
        wyn[i] = {"dzis": d, "nowa": q, "niezdane": zle}
        print("%-22s %s  trójkąty %d→%d  otwarte %d→%d  reszta ciała %.2f→%.2f  odkryty uchwyt %s | %s" % (
            i, "  ".join("%s %.3f→%.3f" % (p, d[p], q[p]) for p in K.POLA), d["trojkaty"], q["trojkaty"], d["otwarte"], q["otwarte"],
            max(d["rasy"][r]["reszta"] for r in RASY), max(q["rasy"][r]["reszta"] for r in RASY),
            [q["rasy"][r]["odkryte"] for r in RASY], "; ".join(zle) or "OK"), flush=True)
    return wyn


def gdzie(ids, ex):
    """Który punkt nowej broni (układ broni) wchodzi najgłębiej: do poprawiania kształtu bez zgadywania."""
    from swiat.postacie import bronie_v3_kontrola as K, bronie_ikony_v4 as Ja
    Q = {i: K._punkty(nowa_glb(i), 9000) for i in ids}
    for i, r in zip(ids, ex.map(Ja._glebokosci, [("mroczny_elf", wpis(i), Q[i], K.ZBROJA) for i in ids])):
        for g, w in r.items():
            n = np.argsort(w if g == "ziemia" else -w)[:400:80]
            print("%-22s %-7s" % (i, g), "  ".join("%.2f @ (%.2f %.2f %.2f)" % (w[q], *Q[i][q]) for q in n), flush=True)


def _z_kamery(i):
    """Obroty: broń widziana z kamery spoczynku i kamery ataku (50%) — tak ją widzi gracz."""
    from swiat.postacie import koty_ras_v3 as B, bronie_v3_plansza as PL
    S, p, _b, W0, kosc, Rb, _t, aktor, nazwy = _scena("czlowiek", wpis(i))
    kl, wyn = {k.nazwa: k for k in aktor.klipy}, []
    for poza, cz in (("sp", 0.0), ("at", 0.5)):
        k = kl[next(n for n in nazwy if n in kl and n.startswith("idle" if poza == "sp" else "atak"))]
        W = S.KM._fk(p, S.KM._poza_klatki(p, k, int(k.dlugosc * cz)))
        d = _norm(PL._kadr(B.KADRY, poza, kosc.startswith("Left")))
        prawo = _norm(np.cross(-d, (0, 1.0, 0)))
        wyn.append(np.stack([prawo, np.cross(prawo, -d), d]) @ np.array(W[kosc][0], float) @ np.array(W0[kosc][0], float).T @ Rb)
    return wyn


def podglad(ids, bok=430):
    """Szybki podgląd samej broni bez Blendera: przód | bok | z kamery spoczynku | z kamery ataku → TMP/podglad.png."""
    im = Image.new("RGB", (bok * 4, bok * len(ids)), "white")
    sw = _norm((-0.4, 0.7, 0.7))
    for wiersz, i in enumerate(ids):
        ujecia = [np.eye(3), obrot_y(-90)] + _z_kamery(i)
        m = BRONIE[i]()
        czesci = [(m.neon.get(n), *m.zlozone(n)) for n in sorted(m.cz)]
        V = np.concatenate([c[1] for c in czesci])
        sk, sr = bok * 0.94 / max(np.ptp(V[:, 1]), 1.3), (V.min(0) + V.max(0)) / 2
        for kol, R in enumerate(ujecia):
            a = np.full((bok, bok, 3), 238.0)
            zb = np.full((bok, bok), -1e9)
            for neon, V, N, F, kolory, nr in czesci:
                P, M = (V - sr) @ R.T * sk + (bok / 2, bok / 2, 0), N @ R.T
                pal = np.array([[int(k[q:q + 2], 16) for q in (0, 2, 4)] for k in kolory], float)
                for f in F:
                    A, B_, C = P[f]
                    pole = (B_[0] - A[0]) * (C[1] - A[1]) - (B_[1] - A[1]) * (C[0] - A[0])
                    if pole <= 1e-6:
                        continue
                    x0, x1 = int(max(0, P[f, 0].min())), int(min(bok - 1, P[f, 0].max() + 1))
                    y0, y1 = int(max(0, P[f, 1].min())), int(min(bok - 1, P[f, 1].max() + 1))
                    X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
                    u = ((X - A[0]) * (C[1] - A[1]) - (Y - A[1]) * (C[0] - A[0])) / pole
                    v = ((B_[0] - A[0]) * (Y - A[1]) - (B_[1] - A[1]) * (X - A[0])) / pole
                    z = A[2] + u * (B_[2] - A[2]) + v * (C[2] - A[2])
                    ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (z > zb[y0:y1 + 1, x0:x1 + 1])
                    n = M[f[0]] + u[..., None] * (M[f[1]] - M[f[0]]) + v[..., None] * (M[f[2]] - M[f[0]])
                    s_ = 1.0 if neon else np.clip(0.62 + 0.42 * (n @ sw), 0.45, 1.05)[..., None]
                    zb[y0:y1 + 1, x0:x1 + 1][ok] = z[ok]
                    a[y0:y1 + 1, x0:x1 + 1][ok] = (np.ones(X.shape + (1,)) * s_ * pal[nr[f[0]]])[ok]
            im.paste(Image.fromarray(np.clip(a[::-1], 0, 255).astype(np.uint8)), (kol * bok, wiersz * bok))
    im.save(os.path.join(TMP, "podglad.png"))
    print(os.path.join(TMP, "podglad.png"))


def pomiar(ids, ex):
    """Piksele z masek Blendera (człowiek, ork, elf; spoczynek i atak 30/50/70%) + bramki + twarz → pomiar.json."""
    from swiat.postacie import bronie_ikony_v4 as Ja
    p = os.path.join(WYNIK, "pomiar.json")
    c = json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {}
    k = kontrola(ids, ex)
    twarz = {i: [x[4] for x in list(ex.map(Ja._szybkie, [(r, wpis(i), [dzis_glb(i), nowa_glb(i)]) for r in RASY[:1]]))[0]] for i in ids}
    maski = {(i, w): maska_glb(g, os.path.join(TMP, "maski", w, i + ".glb")) for i in ids for w, g in (("dzis", dzis_glb(i)), ("nowa", nowa_glb(i)))}
    px = {}
    for r in RASY:
        pl = renderuj(r, [("m_%s_%s_%d" % (i, w, n), i, maski[i, w], *f) for i, w in maski for n, f in enumerate(FAZY)])
        for i, w in maski:
            px[r, i, w] = [_magenta(pl["m_%s_%s_%d" % (i, w, n)]) for n in range(4)]
    for i in ids:
        sr = {w: (np.mean([px[r, i, w][0] for r in RASY]), np.mean([px[r, i, w][1:] for r in RASY])) for w in ("dzis", "nowa")}
        zle = list(k[i]["niezdane"])
        for r in RASY:
            d, n = px[r, i, "dzis"], px[r, i, "nowa"]
            if n[0] < d[0]:
                zle.append("spoczynek/%s %d→%d" % (r, d[0], n[0]))
            if np.mean(n[1:]) < 1.35 * np.mean(d[1:]):
                zle.append("atak/%s %+.0f%%" % (r, 100 * (np.mean(n[1:]) / np.mean(d[1:]) - 1)))
        c[i] = {"piksele": {r: {w: px[r, i, w] for w in ("dzis", "nowa")} for r in RASY},
                "spoczynek": [round(sr["dzis"][0]), round(sr["nowa"][0])], "atak": [round(sr["dzis"][1]), round(sr["nowa"][1])],
                "twarz_zaslonieta_proc": twarz[i], "kontrola": {w: {q: v for q, v in k[i][w].items() if q != "rasy"} for w in ("dzis", "nowa")}, "niezdane": zle}
        print("%-22s spoczynek %d→%d (%+.0f%%)  atak %d→%d (%+.0f%%)  twarz %s%% | %s" % (
            i, *c[i]["spoczynek"], 100 * (sr["nowa"][0] / sr["dzis"][0] - 1), *c[i]["atak"], 100 * (sr["nowa"][1] / sr["dzis"][1] - 1), twarz[i], "; ".join(zle) or "WARUNEK SPEŁNIONY"), flush=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)
    return c


def plansza(ids, nazwa="pilot.jpg", rasa="czlowiek", S=380):
    """ikona | dziś spoczynek | nowa spoczynek | dziś atak z boku | nowa atak z boku | telefon (kot 90 px) dziś i nowa."""
    from PIL import ImageDraw
    from swiat.postacie import bronie_v3_plansza as PL
    r = renderuj(rasa, [("%s_%s_%s" % (w, i, q), i, g, q, 0.0 if q == "sp" else 0.5) for i in ids for w, g in (("d", dzis_glb(i)), ("n", nowa_glb(i))) for q in ("sp", "at")], 760, 32)
    p = os.path.join(WYNIK, "pomiar.json")
    c = json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {}
    TEL = {"sp": 124, "at": 163}                                   # bok kadru, przy którym kot z uszami ma 90 px
    SZ = 5 * S + 2 * 175
    im = Image.new("RGB", (SZ, 34 + (S + 30) * len(ids)), "white")
    d = ImageDraw.Draw(im)
    for x, n in enumerate(("ikona", "dziś: spoczynek", "NOWA: spoczynek", "dziś: atak z boku", "NOWA: atak z boku")):
        d.text((x * S + 8, 4), n, font=PL.czcionka(21), fill=(40, 20, 90))
    d.text((5 * S + 6, 4), "telefon: dziś", font=PL.czcionka(21), fill=(40, 20, 90))
    d.text((5 * S + 181, 4), "telefon: NOWA", font=PL.czcionka(21), fill=(40, 20, 90))
    for y, i in enumerate(ids):
        g = 34 + y * (S + 30)
        m = c.get(i)
        op = "%s (%s)" % (wpis(i)["nazwa"], i)
        if m:
            op += "   piksele: spoczynek %d → %d, atak %d → %d (%+.0f%%)   %s" % (*m["spoczynek"], *m["atak"], 100 * (m["atak"][1] / m["atak"][0] - 1),
                                                                                "warunek spełniony" if not m["niezdane"] else "NIE: " + "; ".join(m["niezdane"])[:120])
        d.text((6, g), op, font=PL.czcionka(17), fill=(60, 30, 100))
        o = Image.open(os.path.join(REPO, wpis(i)["ikona"])).convert("RGBA")
        o.thumbnail((S - 16, S - 16), Image.LANCZOS)
        im.paste(o, ((S - o.width) // 2, g + 28 + (S - o.height) // 2), o)
        for x, (w, q) in enumerate((("d", "sp"), ("n", "sp"), ("d", "at"), ("n", "at"))):
            o = Image.open(r["%s_%s_%s" % (w, i, q)]).convert("RGB")
            im.paste(o.resize((S - 4, S - 4), Image.LANCZOS), ((x + 1) * S, g + 28))
        for x, w in enumerate("dn"):
            yy = g + 34
            for q in ("sp", "at"):
                o = Image.open(r["%s_%s_%s" % (w, i, q)]).convert("RGB").resize((TEL[q], TEL[q]), Image.LANCZOS)
                im.paste(o, (5 * S + 6 + 175 * x, yy))
                yy += TEL[q] + 8
    im.save(os.path.join(WYNIK, nazwa), quality=90)
    print(os.path.join(WYNIK, nazwa), flush=True)


def main(argv):
    from swiat.postacie import koty_ras_v3_rasy as R
    co = argv[0] if argv else "buduj"
    ids = [a for a in argv[1:] if not a.startswith("--")] or ["kij_z_kamieniem", "las_legenda_straznik", "unique_kosmokot"]
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(WYNIK, exist_ok=True)
    if co == "buduj":
        buduj(ids)
    elif co in ("plansza", "podglad"):
        {"plansza": plansza, "podglad": podglad}[co](ids)
    else:
        with R.Kolejka(), R._Pula() as ex:
            {"mapa": mapa, "szybko": szybko, "kontrola": kontrola, "gdzie": gdzie, "pomiar": pomiar}[co](ids, ex)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
