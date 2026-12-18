#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KONTROLA CHWYTU TARCZ W GRZE (tarcze_gra: PRZESUNIECIE i POCHYLENIE_W_LAPIE) — odstęp tarczy od ciała kota, miecza
i ziemi w każdej klatce klipów walki oraz LUKA tarczy do łapy i przedramienia (Karol 18.12.2026: „Tarcza powinna leżeć
bliżej do ciała”). Punkty tarczy leżą tak jak w grze: K·P + d względem chwytu modelu (tarcze_gra.punkty_w_grze).

    python -B swiat/postacie/tarcze_chwyt.py kontrola [--tylko kolo_ratunkowe,rycerz_tarcza] [--glb-dir <folder>] [--rasy]
                                                      [--swiat] [--wynik <plik.json>]

Tarcze: wszystkie z wynik/bronie_gladkie/tarcze_wdrozenie.json (Las, Bagno, Dżungla, Unique, Pustynia) i tarcze starych
zestawów ze stare_zestawy_wdrozenie.json (rycerz_*). GLB są poza gitem — brakujące bierze z --glb-dir (te same nazwy
plików), inaczej pomija. --rasy: także 6 ras ze świata i demon (koty_wg_rzutow, klipy Wojownika — kot_walka.na_rasie).

Wynik: wynik/bronie_gladkie/tarcze_przesuniecie.json — {klucz: {przesuniecie, pochylenie_w_lapie, klipy: {klip: {odstep,
bryla, miecz, ziemia}}, najgorszy: {klip, odstep}, ziemia_min, luka: {lapa, przedramie, przedramie_min}, rasy: {rasa:
{klip, odstep, bryla}}, czysto}}. Odstęp < 0 = wchodzi w ciało. czysto = każdy klip walki (obowiązkowe idle_miecz, chód,
atak i wspólne bronie_gladkie_tarcze.KLIPY_DODATKOWE) ma odstęp ≥ 0,05 na gołym kocie i na rasach (włosy i wąsy jak
kot_walka.MIEKKIE — liczone osobno, nie blokują; tak samo ogon w klipie, w którym sam wchodzi w lewe przedramię lub łapę —
18.12: kępki ogona goblina i kita elfa robią to we wszystkich klipach walki, −0,04…−0,17 — pole „ogon”), ziemia ≥ 0,
a tarcza nie wchodzi w swoją łapę ani przedramię głębiej
niż 0,03 (dotyk łapy od spodu tarczy to chwyt). Luka (idle_miecz, klatka 0): najmniejszy odstęp tarczy od łapy
i przedramienia oraz luka wzdłuż przedramienia (nadgarstek, środek, łokieć: odległość osi przedramienia od tarczy
minus 0,21); przed 18.12: łapa 0,33, przedramię 0,42, wzdłuż 0,49 / 0,55 / 0,61 (Koło Ratunkowe).

--swiat: tarcza w ŚWIECIE (KotRasySwiatClient.dajTarcze — spaw do części LeftLowerArm, stałe SWIAT niżej, trzymać równo
z klientem) na 7 rasach w klipach ruchu klienta (idle, chod, bieg, skok, spadanie): pole „swiat” {rasa: {klip: odstęp}},
swiat_min, swiat_luka {przedramie, lapa} (idle, klatka 0, najmniejsza i największa z ras), swiat_czysto (ciało ≥ 0).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

WZOR = "kolo_ratunkowe"          # chwyt modelu jest wspólny dla wszystkich tarcz (pos (0, 0, 0,08), POCHYLENIE_DOM)
MIEKKIE = ("Was", "Wlosy", "Warkocz", "Kosmyk", "Grzywka", "Kok", "Pasmo")     # jak kot_walka.MIEKKIE
ZAPAS_LAPY = -0.03               # tarcza może dotknąć łapy (chwyt), nie wejść w nią głębiej
# świat (KotRasySwiatClient.dajTarcze, 18.12.2026): punkt chwytu modelu na osi przedramienia y = −0,50 od środka części
# LeftLowerArm, odsunięty o 0,12 wzdłuż lica, skręt −5° wokół osi przedramienia
SWIAT = {"y": -0.50, "odsuniecie": 0.12, "skret": 5.0}
KLIPY_SWIATA = ("idle", "chod", "bieg", "skok", "spadanie")      # RUCH klienta świata
SRODEK_PRZEDRAMIENIA = -0.18     # środek części LeftLowerArm w układzie kości biblioteki


def tarcze():
    """{klucz: ścieżka GLB (względna)} — tarcze gry i tarcze starych zestawów."""
    from swiat.postacie import tarcze_gra as G
    wynik = {}
    for nazwa in (G.WDROZENIE, os.path.join(G.WYNIK, "stare_zestawy_wdrozenie.json")):
        if os.path.isfile(nazwa):
            with open(nazwa, encoding="utf-8") as f:
                for k, w in json.load(f).items():
                    if w.get("rodzaj", "tarcza") == "tarcza" and w.get("slot", "OffHand") == "OffHand":
                        wynik[k] = w["glb"]
    return wynik


def _glb(sciezka, glb_dir):
    p = os.path.join(REPO, sciezka)
    if os.path.isfile(p):
        return p
    q = os.path.join(glb_dir, os.path.basename(sciezka)) if glb_dir else ""
    return q if q and os.path.isfile(q) else None


def _postacie(rasy):
    """[(nazwa, postać z klipami walki Wojownika)] — goły kot odniesienia i (opcjonalnie) koty ras."""
    import copy
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie import bronie_gladkie_tarcze as T
    T.zarejestruj()
    klipy = tuple(dict.fromkeys(T._klipy_mieczy(WZOR) + tuple(T.KLIPY_DODATKOWE)))
    p, _k, _R0, _t0, _kor = BG.kot_z_bronia(T.idt(WZOR), klipy=klipy)
    wyn = [("golas", p)]
    if rasy:
        from swiat.postacie import kot_walka as KW
        from swiat.postacie import kot_wojownik as W
        from swiat.postacie import pula_wojownika as PW
        from swiat.postacie import pula_wojownika_stroje as PS
        odn = W.odniesienie()
        for r in PS.RASY:
            if r == "demon":
                q = copy.deepcopy(PS.cialo_rasy(r))
                q.klipy = []
                q = PW.KM.kopiuj_klipy(odn, q)
            else:
                q = KW.na_rasie(r, "wojownik", odn)
            q.zalozone = []
            q.klipy = [k for k in q.klipy if k.nazwa in klipy]
            q._bryly = None
            wyn.append((r, q))
    return wyn


def kontroluj(klucz, glb, postacie, n_max=2500, krok=2):
    """Kontrola jednej tarczy (punkty GLB → jak w grze) na postaciach `postacie`."""
    import numpy as np
    from scipy.spatial import cKDTree
    from swiat.postacie import bronie_gladkie as BG
    from swiat.postacie import bronie_gladkie_tarcze as T
    from swiat.postacie import pula_wojownika as PW
    from swiat.postacie import tarcze_gra as G
    KM = PW.KM
    zaczep, pos, ob = BG.korekta(T.idt(WZOR))
    P = T.powierzchnia_glb(glb)
    P = P[P[:, 2] >= T.ZB - T.Z_MOCOWANIA]            # sama tarcza (pasy na przedramieniu to chwyt) — przed obrotem
    if len(P) > n_max:
        P = P[np.linspace(0, len(P) - 1, n_max).astype(int)]
    Pg = G.punkty_w_grze(P, klucz)
    mid = T.MIECZE.get(klucz) if klucz in T.IKONY else None
    mg = os.path.join(T.WYNIK, mid + ".glb") if mid else ""
    wynik = {"przesuniecie": list(G.PRZESUNIECIE.get(klucz, G.PRZESUNIECIE_DOM)),
             "pochylenie_w_lapie": list(G.POCHYLENIE_W_LAPIE.get(klucz, G.POCHYLENIE_W_LAPIE_DOM)), "rasy": {}}
    for nazwa, p in postacie:
        Rs, ts = PW._rama_korekty(p, zaczep, pos, ob)
        S0 = Pg @ Rs.T + ts
        Pm = None
        if nazwa == "golas" and mg and os.path.isfile(mg):
            _pm, kosc_m, _a, _b, (zm, posm, obm) = BG.kot_z_bronia(mid, klipy=tuple(k.nazwa for k in p.klipy))
            Rm, tm = PW._rama_korekty(p, zm, posm, obm)
            Pm = T.powierzchnia_glb(mg)
            if len(Pm) > n_max:
                Pm = Pm[np.linspace(0, len(Pm) - 1, n_max).astype(int)]
            Pm = Pm @ Rm.T + tm
        br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] in T.CIALO + (
            "RightUpperArm", "RightLowerArm", "RightHand")]
        lewa = {k: [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] == k] for k in ("LeftLowerArm", "LeftHand")}
        klipy, luka, lewa_min = {}, None, 9.0
        ogon_br = [b for b in br if b["kosc"].startswith("Tail")]
        lewe_br = lewa["LeftLowerArm"] + lewa["LeftHand"]
        for kl in p.klipy:
            naj, ziemia, miecz, miekkie, ogon = (9.0, "", -1), 9.0, 9.0, 9.0, 9.0
            klatki = list(range(0, kl.dlugosc + 1, krok if kl.dlugosc > 30 else 1))
            pozy = {f: KM._fk(p, KM._poza_klatki(p, kl, f)) for f in klatki}

            def ogon_w_lapie(W):
                """Najmniejszy odstęp ogona od lewego przedramienia/łapy w tej pozie (< 0 = ogon sam wchodzi w łapę)."""
                m = 9.0
                for b in ogon_br:
                    Rk, tk = [np.asarray(v) for v in W[b["kosc"]]]
                    Sb = np.asarray(b["pkt"], float) @ Rk.T + tk
                    for a in lewe_br:
                        Ra, ta = [np.asarray(v) for v in W[a["kosc"]]]
                        m = min(m, float(PW._odleglosc(a, (Sb - ta) @ Ra).min()))
                return m
            ogon_miekki = bool(ogon_br) and min(ogon_w_lapie(pozy[f]) for f in klatki) < 0.0
            for f in klatki:
                W = pozy[f]
                Rw, tw = [np.asarray(v) for v in W["LeftHand"]]
                S = S0 @ Rw.T + tw
                ziemia = min(ziemia, float(S[:, 1].min()))

                def od(b):
                    Rk, tk = [np.asarray(v) for v in W[b["kosc"]]]
                    return float(PW._odleglosc(b, (S - tk) @ Rk).min())
                for b in br:
                    d = od(b)
                    if b["n"].startswith(MIEKKIE):
                        miekkie = min(miekkie, d)
                    elif ogon_miekki and b["kosc"].startswith("Tail"):
                        ogon = min(ogon, d)
                    elif d < naj[0]:
                        naj = (d, "%s (%s)" % (b["n"], b["kosc"]), f)
                lw = {k: min([9.0] + [od(b) for b in v]) for k, v in lewa.items()}
                lewa_min = min(lewa_min, lw["LeftLowerArm"], lw["LeftHand"])
                if nazwa == "golas" and kl.nazwa == "idle_miecz" and f == 0:
                    Rl, tl = [np.asarray(v) for v in W["LeftLowerArm"]]      # oś przedramienia: nadgarstek, środek, łokieć
                    osp = np.array([[0.0, -0.33, 0.0], [0.0, -0.18, 0.0], [0.0, -0.03, 0.0]]) @ Rl.T + tl
                    luka = {"lapa": round(lw["LeftHand"], 3), "przedramie": round(lw["LeftLowerArm"], 3),
                            "wzdluz_przedramienia": [round(float(np.linalg.norm(S - o, axis=1).min()) - 0.21, 3) for o in osp]}
                if Pm is not None:
                    Rq, tq = [np.asarray(v) for v in W[kosc_m]]
                    miecz = min(miecz, float(cKDTree(Pm @ Rq.T + tq).query(S)[0].min()))
            klipy[kl.nazwa] = {"odstep": round(naj[0], 3), "bryla": naj[1], "klatka": naj[2], "ziemia": round(ziemia, 3),
                               "miecz": round(miecz, 3) if Pm is not None else None,
                               "miekkie": round(miekkie, 3) if miekkie < 9 else None,
                               "ogon": round(ogon, 3) if ogon < 9 else None}
        n, v = min(klipy.items(), key=lambda kv: kv[1]["odstep"])
        if nazwa == "golas":
            wynik["klipy"] = klipy
            wynik["najgorszy"] = {"klip": n, "odstep": v["odstep"], "bryla": v["bryla"]}
            wynik["ziemia_min"] = min(x["ziemia"] for x in klipy.values())
            wynik["luka"] = dict(luka or {}, lewa_min=round(lewa_min, 3))
            wynik["miecz_min"] = min([x["miecz"] for x in klipy.values() if x["miecz"] is not None] or [None]) \
                if any(x["miecz"] is not None for x in klipy.values()) else None
        else:
            og = [x["ogon"] for x in klipy.values() if x["ogon"] is not None]
            wynik["rasy"][nazwa] = {"klip": n, "odstep": v["odstep"], "bryla": v["bryla"], "ogon": min(og) if og else None,
                                    "ziemia": min(x["ziemia"] for x in klipy.values()), "lewa_min": round(lewa_min, 3)}
    zap = 0.05
    wynik["czysto"] = bool(wynik["najgorszy"]["odstep"] >= zap and wynik["ziemia_min"] >= 0.0
                           and wynik["luka"]["lewa_min"] >= ZAPAS_LAPY
                           and (wynik["miecz_min"] is None or wynik["miecz_min"] >= zap)
                           and all(r["odstep"] >= zap and r["ziemia"] >= 0.0 and r["lewa_min"] >= ZAPAS_LAPY
                                   for r in wynik["rasy"].values()))
    return wynik


def kontroluj_swiat(glb, n_max=1500, krok=2):
    """Tarcza w świecie (wzór KotRasySwiatClient.dajTarcze) na 7 rasach w klipach ruchu: {rasa: {klip: (odstęp, bryła)},
    luka: {rasa: (przedramię, łapa)} w idle (klatka 0)}. Pasy (z < ZB − Z_MOCOWANIA) pominięte jak w walce."""
    import math
    import numpy as np
    from swiat.postacie import bronie_gladkie_tarcze as T
    from swiat.postacie import pula_wojownika as PW
    from swiat.postacie import pula_wojownika_stroje as PS
    KM = PW.KM
    P = T.powierzchnia_glb(glb)
    P = P[P[:, 2] >= T.ZB - T.Z_MOCOWANIA]
    if len(P) > n_max:
        P = P[np.linspace(0, len(P) - 1, n_max).astype(int)]
    c, s = math.cos(math.radians(SWIAT["skret"])), math.sin(math.radians(SWIAT["skret"]))
    h = np.stack([-P[:, 0], P[:, 1], -P[:, 2] - SWIAT["odsuniecie"]], 1)       # układ uchwytu względem punktu chwytu
    o = np.stack([h[:, 2], h[:, 1], -h[:, 0]], 1)                              # osie (lico na zewnątrz przedramienia)
    r = np.stack([o[:, 0] * c - o[:, 2] * s, o[:, 1], o[:, 0] * s + o[:, 2] * c], 1) + np.array([0.0, SWIAT["y"], 0.0])
    Q = np.stack([-r[:, 0], r[:, 1] + SRODEK_PRZEDRAMIENIA, -r[:, 2]], 1)      # część Roblox → kość biblioteki
    wyn, luka = {}, {}
    for rasa in PS.RASY:
        p = PS.cialo_rasy(rasa)
        p._bryly = None
        lewe = ("LeftUpperArm", "LeftLowerArm", "LeftHand")
        br = [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] not in lewe and not b["n"].startswith(MIEKKIE)]
        bl = {k: [b for b in KM._bryly(p) if b["zrodlo"] == "cialo" and b["kosc"] == k] for k in ("LeftLowerArm", "LeftHand")}
        wyn[rasa] = {}
        for kl in p.klipy:
            if kl.nazwa not in KLIPY_SWIATA:
                continue
            naj = (9.0, "")
            for f in range(0, kl.dlugosc + 1, krok if kl.dlugosc > 30 else 1):
                W = KM._fk(p, KM._poza_klatki(p, kl, f))
                Rw, tw = [np.asarray(v) for v in W["LeftLowerArm"]]
                S = Q @ Rw.T + tw

                def od(b):
                    Rk, tk = [np.asarray(v) for v in W[b["kosc"]]]
                    return float(PW._odleglosc(b, (S - tk) @ Rk).min())
                for b in br:
                    d = od(b)
                    if d < naj[0]:
                        naj = (d, "%s (%s)" % (b["n"], b["kosc"]))
                if kl.nazwa == "idle" and f == 0:
                    luka[rasa] = tuple(round(min([9.0] + [od(b) for b in bl[k]]), 3) for k in ("LeftLowerArm", "LeftHand"))
            wyn[rasa][kl.nazwa] = (round(naj[0], 3), naj[1])
    return wyn, luka


def main(argv):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    from swiat.postacie import bronie_gladkie_tarcze_las  # noqa: F401 — tarcze Lasu dopisują się do katalogów
    from swiat.postacie import tarcze_gra as G
    tylko = argv[argv.index("--tylko") + 1].split(",") if "--tylko" in argv else []
    glb_dir = argv[argv.index("--glb-dir") + 1] if "--glb-dir" in argv else ""
    postacie = _postacie("--rasy" in argv)
    sciezka = argv[argv.index("--wynik") + 1] if "--wynik" in argv else os.path.join(G.WYNIK, "tarcze_przesuniecie.json")
    wynik = {}
    if os.path.isfile(sciezka):
        with open(sciezka, encoding="utf-8") as f:
            wynik = json.load(f)
    for klucz, rel in tarcze().items():
        if tylko and klucz not in tylko:
            continue
        glb = _glb(rel, glb_dir)
        if not glb:
            print("%-22s brak GLB (%s) — pominięta" % (klucz, rel), flush=True)
            continue
        wynik[klucz] = w = kontroluj(klucz, glb, postacie)
        rasy = " ".join("%s %+.2f" % (r[:4], v["odstep"]) for r, v in w["rasy"].items())
        print("%-22s luka łapa %+.3f przedramię %+.3f (nadgarstek/środek/łokieć %s) | najgorszy %s %+.3f %s | ziemia %+.3f | łapa/przedr. min %+.3f%s"
              " | czysto: %s" % (klucz, w["luka"]["lapa"], w["luka"]["przedramie"],
                                 "/".join("%.2f" % x for x in w["luka"]["wzdluz_przedramienia"]), w["najgorszy"]["klip"],
                                 w["najgorszy"]["odstep"], w["najgorszy"]["bryla"], w["ziemia_min"], w["luka"]["lewa_min"],
                                 (" | rasy " + rasy) if rasy else "", w["czysto"]), flush=True)
        if "--swiat" in argv:
            sw, sl = kontroluj_swiat(glb)
            w["swiat"] = {r: {k: v[0] for k, v in kl.items()} for r, kl in sw.items()}
            mn = min(((v[0], r, k, v[1]) for r, kl in sw.items() for k, v in kl.items()), key=lambda x: x[0])
            w["swiat_min"] = {"odstep": mn[0], "rasa": mn[1], "klip": mn[2], "bryla": mn[3]}
            w["swiat_luka"] = {"przedramie": [min(v[0] for v in sl.values()), max(v[0] for v in sl.values())],
                               "lapa": [min(v[1] for v in sl.values()), max(v[1] for v in sl.values())]}
            w["swiat_czysto"] = bool(mn[0] >= 0.0)
            print("%-22s świat: luka przedramię %.3f–%.3f łapa %.3f–%.3f | najmniejszy %+.3f %s %s %s | czysto: %s" % (
                klucz, *w["swiat_luka"]["przedramie"], *w["swiat_luka"]["lapa"], mn[0], mn[1], mn[2], mn[3],
                w["swiat_czysto"]), flush=True)
        with open(sciezka, "w", encoding="utf-8", newline="\n") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[2:] if len(sys.argv) > 1 and sys.argv[1] == "kontrola" else sys.argv[1:])
