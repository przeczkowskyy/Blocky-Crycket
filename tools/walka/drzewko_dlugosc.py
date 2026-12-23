# -*- coding: utf-8 -*-
"""Na ile starcza drzewko umiejetnosci przy 6 krainach (Karol 22.12.2026: „czy na dlugosc naszej gry tyle skilli to
nie za malo”).

    python -B tools/walka/drzewko_dlugosc.py   # doplyw Diamentow, koszt drzewka, co sie otwiera i kupuje w ktorej krainie

Wezly, ceny i warunki czyta z src/shared/SkillTreeData.luau (prawdziwy modul w luau_mini). Czas i liczba walk krain 1-4:
model z 19.12.2026 (B&C/Gra/Tempo gry po x10), typowy gracz; krainy 5-6 (Gory, Lodowiec) sa przyjete jak Pustynia.
Diamenty za walke: przeciwnicy.py krain (10% szansy, rzadki potwor zawsze), od 23.12 takze Gory 10 / 20; Lodowiec
12 / 24 to zalozenie.
Dwa sposoby kupowania. „Od najtanszego”: najpierw kazda nowa rzecz (umiejetnosc, slot, sciezka, tempo), potem najtanszy
poziom z calosci. „Do celu”: nowe rzeczy, potem droga do super-umiejetnosci (mistrzostwo i moc koncowa sciezki), potem to
samo na drugiej sciezce i TWO PATHS, a dopiero na koncu najtanszy poziom z reszty.
"""
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import drzewko_sila as DS_  # noqa: E402

LM = DS_.LM
# kraina: nazwa, godziny, poziom na koniec, awanse, wygrane zwykle, wygrane z rzadkim, Diamenty zwykly / rzadki, questy
KRAINY = [("Las", 1.4, 10, 9, 85, 4, 2, 5, 90), ("Bagno", 2.5, 22, 12, 150, 9, 4, 8, 70),
          ("Dzungla", 3.1, 42, 20, 300, 12, 6, 12, 40), ("Pustynia", 2.8, 62, 20, 295, 10, 8, 16, 25),
          ("Gory", 2.8, 82, 20, 295, 10, 10, 20, 30), ("Lodowiec", 2.8, 102, 20, 295, 10, 12, 24, 30)]
STALE = 28  # questy dzienne (ok. 8 dziennie) i mistrz gier, na kraine
STRAZNICY = ["PokonalStraznikaLasu", "PokonalStraznikaBagna", "PokonalStraznikaDzungli", "PokonalStraznikaPustyni",
             "PokonalStraznikaGor", "PokonalStraznikaLodowca"]


def doplyw(k):
    _n, _h, _lv, aw, zw, rz, dz, dr, q = k
    return aw * 10 + 100 + round(0.1 * zw * dz) + rz * dr + q + STALE


class Drzewko:
    def __init__(s):
        s.T = DS_.Drzewko()
        s.w = {i: n for i, n in LM.z_luau(s.T.wezly()).items() if not n.get("hidden") and not n.get("soon")}
        s.obiekty = s.T.wezly()
        s.cena = {}
        s.warunek = {}
        for i, n in s.w.items():
            o = s.obiekt(i)
            s.cena[i] = [int(s.T.wolaj("cost", o, p)[0]) for p in range(1, int(n["max"]) + 1)]
            r = s.T.wolaj("requirement", o)
            r = LM.z_luau(r[0]) if r and r[0] is not None else None
            s.warunek[i] = r

    def obiekt(s, i):
        return s.obiekty.get(i)

    def kraina_od(s, i):
        """numer krainy (0..), w ktorej trakcie wezel sie otwiera; 0 = od startu, 6 = po Lodowcu"""
        r = s.warunek[i]
        if not r:
            return 0
        if r.get("min"):
            for nr, k in enumerate(KRAINY):
                if k[2] >= r["min"]:
                    return nr
            return len(KRAINY)
        return STRAZNICY.index(r["attr"]) + 1

    def dla(s, klasa):
        return [i for i, n in s.w.items() if n.get("klasa") in (None, klasa)]


def nowosc(n):
    return bool(n.get("engine")) or n.get("stat") in ("SkillSlots", "BattleSpeed", "PetSlots") or n.get("fork") or n.get("full")


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    D = Drzewko()
    print("DOPLYW DIAMENTOW (typowy gracz bez placenia)")
    razem, h = 0, 0
    skumul = []
    for k in KRAINY:
        razem += doplyw(k)
        h += k[1]
        skumul.append(razem)
        print("  %-9s %4.1f h (razem %4.1f h)  +%4d  razem %5d" % (k[0], k[1], h, doplyw(k), razem))
    for klasa in ("Warrior", "Scout", "Mage"):
        ids = D.dla(klasa)
        grupy = {}
        for i in ids:
            n = D.w[i]
            g = "sciezka " + n["path"] if n.get("path") else {"Class": "klasa wspolne", "Player": "HERO", "Pets": "PETS"}[n["tab"]]
            grupy[g] = grupy.get(g, 0) + sum(D.cena[i])
        print("\n%s: heksow %d, poziomow %d, calosc %d Diamentow (gracz zbiera %d = %d%%)" % (
            klasa, len(ids), sum(len(D.cena[i]) for i in ids), sum(grupy.values()), razem, 100 * razem / sum(grupy.values())))
        print("  " + ", ".join("%s %d" % g for g in sorted(grupy.items())))
        print("  umiejetnosci do slotow: %d (w tym po sciezkach: %s)" % (
            sum(1 for i in ids if D.w[i].get("engine")),
            ", ".join("%s %d" % (p, sum(1 for i in ids if D.w[i].get("engine") and D.w[i].get("path") == p))
                      for p in sorted({D.w[i].get("path") for i in ids if D.w[i].get("path")}))))
        ot = [[] for _ in range(len(KRAINY) + 1)]
        for i in ids:
            if D.warunek[i]:
                ot[D.kraina_od(i)].append(D.w[i]["name"])
        for nr, l in enumerate(ot):
            gdzie = "od startu" if nr == 0 else "w krainie %d (%s)" % (nr + 1, KRAINY[nr][0]) if nr < len(KRAINY) else "po ostatniej"
            print("    otwiera sie %-24s %s" % (gdzie, ", ".join(l) or "— NIC"))
        for cel in (False, True):
            zakupy(D, klasa, ids, cel)
    return 0


def zakupy(D, klasa, ids, cel):
    sc = sorted({D.w[i].get("path") for i in ids if D.w[i].get("path")})
    pierwsza = [n["id"] for n in LM.z_luau(D.T.modul_pole("PATHS"))[klasa]][0] if hasattr(D.T, "modul_pole") else sc[0]
    moje, kasa = {}, 0
    print("  zakupy %s (sciezka %s, potem druga):" % ("do celu" if cel else "od najtanszego", pierwsza))

    def do_celu(i):
        """kolejnosc wezlow na drodze do celu: 0 sciezka pierwsza, 1 druga, 2 TWO PATHS; None = poza droga"""
        n = D.w[i]
        if n.get("both"):
            return 2
        if n.get("path") and (n.get("branch") == "Path" or n.get("super")):
            return 0 if n["path"] == pierwsza else 1
        return None

    def wolno(i, nr, tylko):
        n = D.w[i]
        lv = moje.get(i, 0)
        if lv >= len(D.cena[i]) or D.kraina_od(i) > nr:
            return False
        if n.get("path") and n["path"] != pierwsza and tylko:
            return False
        p = n.get("parent")
        if p and p in D.w and D.w[p]["depth"] > 0 and moje.get(p, 0) < (len(D.cena[p]) if n.get("full") and lv == 0 else 1):
            return False
        return not n.get("need") or sum(1 for j in ids if D.w[j].get("branch") == "Stats" and j != i
                                        and moje.get(j, 0) >= len(D.cena[j])) >= n["need"]["ile"]
    for nr, k in enumerate(KRAINY):
        dop = doplyw(k)
        nowe, poziomow = [], 0
        for krok in range(20):  # dochod splywa rowno przez kraine
            kasa += dop / 20.0
            while True:
                kand = [i for i in ids if wolno(i, nr, True)]
                czekam = sorted((D.cena[i][0], i) for i in kand if moje.get(i, 0) == 0 and nowosc(D.w[i]) and D.cena[i][0] > 0)
                droga = sorted((do_celu(i), D.cena[i][moje.get(i, 0)], i) for i in ids if do_celu(i) is not None
                               and wolno(i, nr, False) and D.cena[i][moje.get(i, 0)] > 0) if cel else []
                if droga and not czekam:
                    _, c, i = droga[0]
                elif czekam:
                    c, i = czekam[0]
                else:
                    inne = sorted((D.cena[i][moje.get(i, 0)], i) for i in kand if D.cena[i][moje.get(i, 0)] > 0)
                    if not inne:
                        kand = [i for i in ids if wolno(i, nr, False)]
                        inne = sorted((D.cena[i][moje.get(i, 0)], i) for i in kand if D.cena[i][moje.get(i, 0)] > 0)
                    if not inne:
                        break
                    c, i = inne[0]
                if c > kasa:
                    break
                kasa -= c
                if moje.get(i, 0) == 0 and nowosc(D.w[i]):
                    nowe.append("%s (%d%% krainy)" % (D.w[i]["name"], 5 * (krok + 1)))
                moje[i] = moje.get(i, 0) + 1
                poziomow += 1
        wydane = sum(sum(D.cena[i][:n]) for i, n in moje.items())
        print("    %-9s poziomow %3d, wydane razem %5d, zostaje %4d | NOWE: %s" % (k[0], poziomow, wydane, kasa, ", ".join(nowe) or "— nic nowego"))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
