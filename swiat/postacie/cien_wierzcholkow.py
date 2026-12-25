#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MIĘKKI CIEŃ W KOLORACH WIERZCHOŁKÓW (COLOR_0) dla modeli przedmiotów GLB — bez Blendera, sam numpy.

Po co: modele mają czyste plamy koloru z palety i w grze wyglądają płasko. Roblox mnoży teksturę siatki przez kolory
wierzchołków, więc przyciemnienie zagłębień (między płytami, pod śnieżną czapą, za klamrą, we wnętrzu kaptura) daje głębię
bez ani jednego dodatkowego trójkąta, tekstury i światła — za darmo także na telefonie.

    python -B swiat/postacie/cien_wierzcholkow.py <wejscie.glb> <wyjscie.glb> [--moc 0.55] [--zasieg 0.45] [--dol 0.10]
Jako moduł: `dodaj(wejscie, wyjscie, …)` → słownik z pomiarami; `dla_gry(id, glb)` → plik do wgrania (dla przedmiotów z
listy Z_CIENIEM: kopia `<id>_cien.glb`, dla pozostałych ten sam GLB) — wołają to zbroje_gladkie_roblox.py i
bronie_klas_roblox.py. Próba 21.12.2026 w Studio: Roblox zachowuje COLOR_0 (EditableMesh) i mnoży przez nie TextureID. Siatki świecące (nazwa Swiec_*) zostają białe.
Pliki wejściowego nie zmienia, chyba że wejście = wyjście.
"""
import argparse
import json
import os
import struct
import sys

import numpy as np

# przedmioty wgrywane z cieniem (początki id); dawne modele zostają bez zmian, dopóki ktoś nie zleci ponownego wgrania
Z_CIENIEM = ("gory_", "unique_kapitan", "unique_kosmokot", "unique_szef", "tarcza_sanki_talerz", "tarcza_krazek_sera",
             "tarcza_lopata_lawinowa", "tarcza_zwiniety_rog", "tarcza_mur_kopczykow", "tarcza_ster_okretu",
             "lionheart_", "kitsune_", "prism_")   # Paweł 24.12: sety za Robuxy (D-333)

# Roblox czyta kolory wierzchołków jak sRGB, więc 0,5 przyciemnia tam prawie pięciokrotnie (pomiar 22.12.2026: granatowa
# chmura Burzy wyszła czarna, złota korona oliwkowa). Potęga 0,6 oddaje zamierzony, łagodny cień.
WYKLADNIK = 0.6

TYPY = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
ILE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def wczytaj(sciezka):
    with open(sciezka, "rb") as f:
        b = f.read()
    if b[:4] != b"glTF":
        raise ValueError("to nie jest GLB: " + sciezka)
    n, _t = struct.unpack("<II", b[12:20])
    opis = json.loads(b[20:20 + n])
    m, _t = struct.unpack("<II", b[20 + n:28 + n])
    return opis, bytearray(b[28 + n:28 + n + m])


def zapisz(sciezka, opis, dane):
    dane = bytes(dane) + b"\0" * (-len(dane) % 4)
    opis["buffers"][0]["byteLength"] = len(dane)
    j = json.dumps(opis, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    j += b" " * (-len(j) % 4)
    with open(sciezka, "wb") as f:
        f.write(b"glTF" + struct.pack("<II", 2, 28 + len(j) + len(dane)))
        f.write(struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(dane), 0x004E4942) + dane)


def tablica(opis, dane, nr):
    a = opis["accessors"][nr]
    w = opis["bufferViews"][a["bufferView"]]
    typ, ile = TYPY[a["componentType"]], ILE[a["type"]]
    od = w.get("byteOffset", 0) + a.get("byteOffset", 0)
    krok = w.get("byteStride") or typ().nbytes * ile
    if krok == typ().nbytes * ile:
        t = np.frombuffer(dane, typ, a["count"] * ile, od)
    else:
        t = np.stack([np.frombuffer(dane, typ, ile, od + i * krok) for i in range(a["count"])])
    return t.reshape(a["count"], ile).copy()


def macierz(wezel):
    if "matrix" in wezel:
        return np.array(wezel["matrix"], float).reshape(4, 4).T
    m = np.eye(4)
    x, y, z, w = wezel.get("rotation", (0, 0, 0, 1))
    r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    m[:3, :3] = r * np.array(wezel.get("scale", (1, 1, 1)), float)
    m[:3, 3] = wezel.get("translation", (0, 0, 0))
    return m


def kierunki(n):
    """n kierunków półkuli wokół +Z, gęściej przy osi (rozkład cosinusowy)."""
    i = np.arange(n) + 0.5
    r, f = np.sqrt(i / n), np.pi * (1 + 5 ** 0.5) * i
    return np.stack([r * np.cos(f), r * np.sin(f), np.sqrt(1 - r * r)], 1)


def zasloniecie(p, n, tri, zasieg, promieni=40, paczka=24):
    """Ułamek 0–1 zasłonięcia punktów p (normalne n) trójkątami tri (T×3×3) w promieniu `zasieg`; bliższe liczą się mocniej."""
    from scipy.spatial import cKDTree
    a, e1, e2 = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    sr = tri.mean(1)
    rmax = np.linalg.norm(tri - sr[:, None], axis=2).max(1)
    # duże trójkąty osobno (KDTree szuka po środkach), żeby promień szukania nie rósł od jednej wielkiej ściany
    duze = np.nonzero(rmax > zasieg)[0]
    male = np.nonzero(rmax <= zasieg)[0]
    drzewo = cKDTree(sr[male]) if len(male) else None
    kier = kierunki(promieni)
    wynik = np.zeros(len(p))
    pom = np.where(np.abs(n[:, 2:3]) < 0.9, [[0.0, 0, 1]], [[1.0, 0, 0]])
    tx = np.cross(pom, n)
    tx /= np.linalg.norm(tx, axis=1, keepdims=True) + 1e-12
    ty = np.cross(n, tx)
    for od in range(0, len(p), paczka):
        for i in range(od, min(od + paczka, len(p))):
            kan = duze
            if drzewo is not None:
                kan = np.concatenate([duze, male[drzewo.query_ball_point(p[i], 2 * zasieg)]]).astype(int)
            if not len(kan):
                continue
            o = p[i] + n[i] * 0.004
            d = kier[:, :1] * tx[i] + kier[:, 1:2] * ty[i] + kier[:, 2:] * n[i]          # R×3
            E1, E2, T = e1[kan], e2[kan], o - a[kan]
            P = np.cross(d[:, None], E2[None])                                           # R×K×3
            det = (P * E1).sum(2)
            od_ = np.where(np.abs(det) < 1e-12, np.inf, det)
            u = (P * T).sum(2) / od_
            Q = np.cross(T, E1)
            v = (d @ Q.T) / od_
            t = (E2 * Q).sum(1) / od_
            traf = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4) & (t < zasieg)
            blisko = np.where(traf, 1 - t / zasieg, 0).max(1)
            wynik[i] = np.sqrt(blisko).mean()
    return wynik


def dodaj(wejscie, wyjscie, moc=0.55, zasieg=0.45, dol=0.10, najciemniej=0.50):
    """Zapisuje GLB z COLOR_0. moc — siła przyciemnienia zagłębień; dol — łagodne przyciemnienie dołu przedmiotu."""
    opis, dane = wczytaj(wejscie)
    siatki, tri = [], []
    for w in opis["nodes"]:
        if "mesh" not in w:
            continue
        m = macierz(w)
        nazwa = w.get("name", "")
        for pr in opis["meshes"][w["mesh"]]["primitives"]:
            v = tablica(opis, dane, pr["attributes"]["POSITION"]).astype(float) @ m[:3, :3].T + m[:3, 3]
            n = tablica(opis, dane, pr["attributes"]["NORMAL"]).astype(float) @ np.linalg.inv(m[:3, :3])
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            ix = tablica(opis, dane, pr["indices"]).reshape(-1, 3).astype(int)
            siatki.append((nazwa, pr, v, n, ix))
            if not nazwa.startswith("Swiec_"):
                tri.append(v[ix])
    if not tri:
        tri = [np.zeros((0, 3, 3))]
    tri = np.concatenate(tri)
    y0, y1 = tri[..., 1].min(), tri[..., 1].max()
    pomiar = {}
    for nazwa, pr, v, n, ix in siatki:
        kol = np.ones(len(v))
        if not nazwa.startswith("Swiec_"):
            klucz, wstecz = np.unique(np.round(np.c_[v, n * 0.2], 3), axis=0, return_inverse=True)
            wstecz = wstecz.reshape(-1)
            pierwszy = np.full(len(klucz), -1)
            pierwszy[wstecz[::-1]] = np.arange(len(v))[::-1]
            z = zasloniecie(v[pierwszy], n[pierwszy], tri, zasieg)
            # wygładzenie po krawędziach — bez pojedynczych ciemnych trójkątów
            kr = np.concatenate([ix[:, [0, 1]], ix[:, [1, 2]], ix[:, [2, 0]]])
            kr = wstecz[kr]
            for _ in range(2):
                suma, ile = np.zeros(len(z)), np.zeros(len(z))
                np.add.at(suma, kr[:, 0], z[kr[:, 1]])
                np.add.at(suma, kr[:, 1], z[kr[:, 0]])
                np.add.at(ile, kr[:, 0], 1)
                np.add.at(ile, kr[:, 1], 1)
                z = np.where(ile > 0, 0.5 * z + 0.5 * suma / np.maximum(ile, 1), z)
            # próg: lekkie zasłonięcie płaskich powierzchni nie brudzi koloru
            z = np.clip((z - 0.08) / 0.72, 0, 1)
            h = (v[:, 1] - y0) / max(1e-6, y1 - y0)
            kol = np.clip((1 - moc * z[wstecz]) * (1 - dol * (1 - np.clip(h, 0, 1)) ** 1.5), najciemniej, 1)
            kol = kol ** WYKLADNIK
        c = np.repeat((kol[:, None] * 255 + 0.5).astype(np.uint8), 4, 1)
        c[:, 3] = 255
        dane += b"\0" * (-len(dane) % 4)
        opis["bufferViews"].append({"buffer": 0, "byteOffset": len(dane), "byteLength": c.size, "target": 34962})
        dane += c.tobytes()
        opis["accessors"].append({"bufferView": len(opis["bufferViews"]) - 1, "componentType": 5121, "normalized": True,
                                  "count": len(v), "type": "VEC4"})
        pr["attributes"]["COLOR_0"] = len(opis["accessors"]) - 1
        pomiar[nazwa] = {"wierzcholki": len(v), "srednio": round(float(kol.mean()), 3), "min": round(float(kol.min()), 3)}
    zapisz(wyjscie, opis, dane)
    return pomiar


def dla_gry(idp, glb):
    if not idp.startswith(Z_CIENIEM) or not os.path.isfile(glb):
        return glb
    cel = glb[:-4] + "_cien.glb"
    if not os.path.isfile(cel) or os.path.getmtime(cel) < max(os.path.getmtime(glb), os.path.getmtime(__file__)):
        dodaj(glb, cel)
    return cel


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("wejscie")
    a.add_argument("wyjscie")
    a.add_argument("--moc", type=float, default=0.55)
    a.add_argument("--zasieg", type=float, default=0.45)
    a.add_argument("--dol", type=float, default=0.10)
    p = a.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(dodaj(p.wejscie, p.wyjscie, p.moc, p.zasieg, p.dol), ensure_ascii=False))
