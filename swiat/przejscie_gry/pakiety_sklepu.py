# -*- coding: utf-8 -*-
"""Ile realnie daje każdy produkt sklepu za Robuxy (pytanie 236, Karol 16.12.2026: „Ile realnie dają te pakiety
użytkownikowi”). Narzędzie analizy — nie kod gry. Agent Karola, 16.12.2026.

    python -B swiat/przejscie_gry/pakiety_sklepu.py [graczy_na_klasę=6] [pakiet ...]   # czas przejścia z pakietem
    python -B swiat/przejscie_gry/pakiety_sklepu.py --drzewko-zagroda                   # Diamenty → drzewko, zagroda

Czas liczy model przejścia na plikach gry (dlugosc_z_plikow.py → balans_v5.py, silnik walki), typowy gracz.
Punkt odniesienia „bez” = stan po D-291: darmowy gracz nie pomija walk. Opis wyników:
B&C/Gra/Sklep za Robuxy — lista i ceny (propozycja).md, sekcja „Ile realnie daje każdy produkt (16.12)”.
Czego model nie zna: kuźni D-283 (liczy starą kuźnię ze szczęściem), gwiazdek petów D-286, przyspieszenia z drzewka
D-291, limitu 2X EXP przy Strażniku — wyniki to szacunek; różnice poniżej ok. 10 min mieszczą się w szumie modelu.
"""
import copy, json, os, random, re, sys
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, TU)
sys.stdout.reconfigure(encoding="utf-8")


def drzewko_zagroda():
    src = open(os.path.join(REPO, "src/shared/SkillTreeData.luau"), encoding="utf-8").read()
    # węzły: { "Id", q, r, "parent", "icon", "NAME", "stat", per, max, ... klasa }
    nodes = []
    pets_od = src.index('id = "Pets"')
    for m in re.finditer(r'\{ "(\w+)", (-?\d+), (-?\d+), "(\w*)", "(\w+)", "([^"]+)", "(\w+)", ([\d.]+), (\d+)([^}]*)\}', src):
        tab = "Pets" if m.start() > pets_od else "Player"
        klasa = re.search(r'"(Warrior|Scout|Mage)"', m.group(10))
        q, r = int(m.group(2)), int(m.group(3))
        nodes.append(dict(tab=tab, id=m.group(1), q=q, r=r, depth=max(abs(q), abs(r), abs(q + r)), stat=m.group(7),
                          per=float(m.group(8)), max=int(m.group(9)), klasa=klasa.group(1) if klasa else None))
    HIDDEN = {"Pets_Lucky", "Pets_Auto", "Pets_Slot", "Pets_House"}
    D291_USUN = {"Player_AutoFight"}
    def koszt(n, lvl): return (10 + 5 * n["depth"]) * lvl
    for klasa in ("Warrior",):
        wid = [n for n in nodes if (n["klasa"] in (None, klasa)) and (n["tab"] + "_" + n["id"]) not in HIDDEN | D291_USUN]
        total = 2 * 10 + sum(koszt(n, l) for n in wid for l in range(1, n["max"] + 1))
        print("drzewko (%s, bez schowanych i AUTO FIGHT): węzłów %d, poziomów %d, koszt całości %d Diamentów" % (
            klasa, len(wid), sum(n["max"] for n in wid), total))
        # najtańsze poziomy po kolei (zakup od najtańszego)
        levels = sorted([(koszt(n, l), n["tab"] + "_" + n["id"], l) for n in wid for l in range(1, n["max"] + 1)])
        for budzet in (150, 700, 3000):
            b, k, kupione = budzet, 0, []
            for c, nid, l in levels:
                if c <= b: b -= c; k += 1; kupione.append(nid)
            print("  %d Diamentów: %d najtańszych poziomów węzłów (z %d) = %.0f%% kosztu drzewka" % (budzet, k, len(levels), 100.0 * budzet / total))
        stat = [n for n in wid if n["stat"] in ("Strength", "Constitution", "Armor", "Dexterity", "Luck", "Intelligence", "AllStats")]
        print("  statystyki: węzłów %d, koszt %d" % (len(stat), sum(koszt(n, l) for n in stat for l in range(1, n["max"] + 1))))
    # --- zagroda
    import symulacja_przejscia as SP
    G = SP.gra(None); Dp = G["Dp"]; z = Dp["zagroda"]
    stawki, mn = z["stawki_s"], z["mnozniki_jajek"]
    off = z["offline"]; print("offline:", {k: v for k, v in off.items() if not k.startswith("_")})
    rz = {p["id"]: p["rzadkosc"] for p in Dp["pety"]}
    jaj = {j["id"]: j for j in Dp["jajka"]}
    def stawka(pid, jid): return stawki[rz[pid]] * mn[jid]
    def losuj(jid, r):
        x = 0
        for w in jaj[jid]["szanse"] if "szanse" in jaj[jid] else jaj[jid]["pety"]:
            x += w["szansa"]
            if r < x: return w["pet"]
        return w["pet"]
    kolej = ["jajko_lesne", "jajko_bagienne", "jajko_dzungli"]
    print("zagroda: Rybki na godzinę w grze (mediana 2000 graczy) przy N jajkach na krainę; miejsca 5 / 6 (VIP) / 7 (+2)")
    for N in (4, 10):
        for kon in range(3):
            wyn = {5: [], 6: [], 7: []}
            for s in range(2000):
                los = random.Random(s * 7 + N)
                pety = []
                for jid in kolej[:kon + 1]:
                    for _ in range(N):
                        pid = losuj(jid, los.random()); pety.append(stawka(pid, jid))
                pety.sort(reverse=True)
                for m in wyn: wyn[m].append(sum(pety[:m]) * 3600)
            med = {m: sorted(v)[len(v) // 2] for m, v in wyn.items()}
            print("  N=%2d po %-8s: 5 miejsc %6.0f/h | 6 miejsc +%5.0f/h | 7 miejsc +%5.0f/h | noc poza grą (połowa, 4 h): 5 miejsc %6.0f, +2 miejsca +%5.0f" % (
                N, ["Lesie", "Bagnie", "Dżungli"][kon], med[5], med[6] - med[5], med[7] - med[5], med[5] * 0.5 * 4, (med[7] - med[5]) * 0.5 * 4))


def czasy():

    sys.path.insert(0, TU)
    sys.stdout.reconfigure(encoding="utf-8")
    import balans_v5 as B
    import dlugosc_z_plikow as DL
    liczbowe = [x for x in sys.argv[1:] if x.isdigit()]
    N = int(liczbowe[0]) if liczbowe else 6
    B.CZAS["limit_min"] = 25 * 60.0
    B.STYL["ocena_maks"] = "S"
    base = DL.liczby(False, "S", False)
    VIP = {"zloto_plus": 0.10, "xp_x": 1.10, "gemy": 40}
    AUTO = {"tempo": 0.5}
    PAK = {
        "bez_skip05": ({"pomija": 0.5}, 5),       # dziś: darmowe pomijanie połowy znanych walk
        "bez": ({"pomija": 0.0}, 5),              # po D-291: darmowy gracz nie pomija
        "skip_pass": ({"pomija": 1.0}, 5),
        "starter": ({"pomija": 0.0, "gemy": 150, "bron": {"K": 5, "rz": "rare", "oc": "B"}}, 5),
        "starter_k1": ({"pomija": 0.0, "gemy": 150, "bron": {"K": 1, "rz": "rare", "oc": "B"}}, 5),
        "vip": (dict(VIP, pomija=0.0), 6),
        "xp2x": ({"pomija": 0.0, "xp_x": 2.0}, 5),
        "auto": (dict(AUTO, pomija=0.0), 5),
        "fish2x": ({"pomija": 0.0, "zloto_x": 2.0}, 5),
        "pen2": ({"pomija": 0.0}, 7),
        "ultimate": (dict(VIP, xp_x=2.2, tempo=0.5, pomija=0.0), 6),
        "g150": ({"pomija": 0.0, "gemy": 150}, 5),
        "g700": ({"pomija": 0.0, "gemy": 700}, 5),
        "g3000": ({"pomija": 0.0, "gemy": 3000}, 5),
    }
    wybrane = [x for x in sys.argv[1:] if not x.startswith("--") and not x.isdigit()] or list(PAK)
    wynik = {}
    for pid in wybrane:
        X, miejsc = PAK[pid]
        B.PAKIETY[pid] = X
        p = copy.deepcopy(base)
        p["zagroda"]["poziomy"] = [{"miejsc": miejsc, "cena": 0}]
        S = B.podsumuj(B.policz(p, ["wojownik", "zwiadowca", "mag"], N, pakiet=pid))
        wynik[pid] = S
        print(B.wiersz(pid, S), flush=True)


if __name__ == "__main__":
    if "--drzewko-zagroda" in sys.argv:
        drzewko_zagroda()
    else:
        czasy()
