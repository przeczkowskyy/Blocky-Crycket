# -*- coding: utf-8 -*-
"""Dokładane siatki: gładki krążek (podest, zwykły kolor) i rzeczy w większej dokładności. Ta sama paleta, bez ruszania reszty.
Użycie: python -B dodatki.py            → wynik/armia/armia_dodatki.glb i wynik/armia/dodatki.json
Paleta (kolejność kolorów) trafia do wynik/armia/paleta.json, żeby następne dodatki nie musiały liczyć wszystkiego od nowa."""
import json, math, os, sys, time
import numpy as np
from eksport import Glb, KOM, SZER, WYNIK, Q, Q_RZECZY, Przegladarka, paleta, rysuj_palete

GESTE = {}                       # rzecz z kuchni → dokładność (np. {"dywan": 1.2})
t0 = time.time()
plik_p = os.path.join(WYNIK, "paleta.json")
with Przegladarka(400, 300) as s:
    if os.path.isfile(plik_p):
        P = {k: i for i, k in enumerate(json.load(open(plik_p, encoding="utf-8")))}
    else:
        L = s.evaluate("listy()"); kl = set()
        def zbierz(o):
            for c in o["cz"].values():
                for k in c["K"]: kl.add(k[2])
        for id in L["koty"]:
            for g in ("pokaz", "armia"): zbierz(s.evaluate("([i,q])=>eksportKota(i,q)", [id, Q[g]]))
        for zb in ("rzeczy", "kuchnia"):
            for id in L[zb]: zbierz(s.evaluate("([i,q])=>eksportRzeczy(i,q)", [id, Q_RZECZY.get(id, Q[zb])]))
        P = paleta(kl)
        ile = json.load(open(os.path.join(WYNIK, "spis.json")))["kolory"]
        assert len(P) == ile, "paleta ma %d kolorów, wgrana %d" % (len(P), ile)
        json.dump([k for k, _ in sorted(P.items(), key=lambda x: x[1])], open(plik_p, "w", encoding="utf-8"))
    G, spis = Glb(), {}
    for id, q in GESTE.items():
        o = s.evaluate("([i,q])=>eksportRzeczy(i,q)", [id, q])
        for cz, c in o["cz"].items():
            p, nn, I, F = np.array(c["P"], "f8").reshape(-1, 3), np.array(c["N"], "f8").reshape(-1, 3), np.array(c["I"], "u4"), np.array(c["F"], "f8"); uv = np.zeros((len(p), 2))
            for a, b, k in c["K"]: i = P[k]; uv[a:b, 0] = ((i % SZER) + .5) / SZER; uv[a:b, 1] = ((i // SZER) * KOM + 1.5 + (1 - np.clip(F[a:b], .4, 1)) / .6 * (KOM - 3)) / (SZER * KOM)
            n = "u_%s_%s" % (id, cz); G.dodaj(n, p, nn, uv, I); spis[n] = len(I) // 3
# krążek: średnica 2, wysokość 0,2, zaokrąglony górny brzeg
N, R, H, B = 96, 1.0, .2, .055
prof = [(0, H / 2, 0, 1), (R - B, H / 2, 0, 1)] + [(R - B + B * math.sin(a), H / 2 - B + B * math.cos(a), math.sin(a), math.cos(a)) for a in np.linspace(0, math.pi / 2, 7)[1:]] + [(R, -H / 2, 1, 0)]
P_, N_, I_ = [], [], []
for r, y, nr, ny in prof:
    for j in range(N + 1):
        a = 2 * math.pi * j / N; P_.append((r * math.cos(a), y, r * math.sin(a))); N_.append((nr * math.cos(a), ny, nr * math.sin(a)))
for i in range(len(prof) - 1):
    for j in range(N):
        a, b, c, d = i * (N + 1) + j, i * (N + 1) + j + 1, (i + 1) * (N + 1) + j, (i + 1) * (N + 1) + j + 1
        if i > 0: I_ += [a, b, c]
        I_ += [b, d, c]
G.dodaj("krag", np.array(P_, "f8"), np.array(N_, "f8"), np.zeros((len(P_), 2)), np.array(I_, "u4")); spis["krag"] = len(I_) // 3
roz = G.zapisz(os.path.join(WYNIK, "armia_dodatki.glb")); json.dump(spis, open(os.path.join(WYNIK, "dodatki.json"), "w"), indent=0)
print("dodatki:", spis, "%.2f MB, %.0f s, kolorów %d" % (roz / 1e6, time.time() - t0, len(P)))
