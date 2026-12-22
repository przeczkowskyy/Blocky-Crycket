# -*- coding: utf-8 -*-
"""Sciezki klas w drzewku (Karol 22.12.2026): czy dwie sciezki kazdej klasy sa rownie mocne.

    python -B tools/walka/sciezki_sila.py [ziaren]            # zysk obu sciezek w Bagnie, Dzungli i na Pustyni
    python -B tools/walka/sciezki_sila.py [ziaren] --wezly    # do tego kazdy wezel sciezki osobno (Pustynia, 2 sloty)

Postac wzorcowa klasy (wzorcowe.postac), potwory krain jak w drzewko_sila.py. Etapy jak u gracza:
  bagno    1 slot,  wezel sciezki, umiejetnosci 1. poziomu, mistrzostwo 1/5
  dzungla  2 sloty, umiejetnosci 2/5, mistrzostwo 3/5
  pustynia 2 sloty, umiejetnosci 4/5, mistrzostwo 5/5 i moc koncowa
  pozniej  3 sloty (po Strazniku Pustyni), wszystko na maksa — na potworach Pustyni
  gory     3 sloty i czwarta umiejetnosc sciezki (D-325) — na potworach Gor (swiat/gory_potwory/do_gry/walka.py)
  super    jak gory, do tego super-umiejetnosc sciezki
  obie     heks TWO PATHS: heksy stale obu sciezek naraz i umiejetnosci z obu (wiersz OBIE)
W kazdym etapie liczy sie NAJLEPSZY zestaw slotow z pierwszej umiejetnosci klasy i umiejetnosci sciezki. Wynik = punkty
procentowe wygranych ponad te sama postac bez sciezki (pierwsza umiejetnosc na tym samym poziomie; drugi slot pusty).
Dane sciezek czyta z src/shared/SkillTreeData.luau (prawdziwy modul w luau_mini). PROBA = liczby silnika do przymiarki.
"""
import itertools
import os
import sys
from multiprocessing import Pool

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
if TU not in sys.path:
    sys.path.insert(0, TU)
import drzewko_sila as DS_  # noqa: E402
import silnik  # noqa: E402
import wzorcowe  # noqa: E402

# liczby umiejetnosci do przymiarki (None = jak w danych silnika)
PROBA = {}  # np. {"skupienie": {"w_slocie": {"cios": 0.09}}}
for _u, _z in PROBA.items():
    silnik.UMIEJETNOSCI[_u].update(_z)

def gory():
    """Potwory Gor Pawla (robocze liczby) dopisane do silnika tylko na czas tej tabeli."""
    import importlib.util
    if "gory" in DS_.PARY:
        return
    s = importlib.util.spec_from_file_location("gory_walka", os.path.join(DS_.REPO, "swiat", "gory_potwory", "do_gry", "walka.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    dane = m.dane_silnika()
    for i, w in m.POTWORY.items():
        w["nazwa"] = i
        silnik.PRZECIWNICY[i] = m.przeciwnik(i, dane)
    DS_.PARY["gory"] = {i: [(w["poziom"], w["poziom"])] for i, w in m.POTWORY.items()}


PIERWSZA = {"wojownik": "ciecie", "zwiadowca": "uderzenie_z_gory", "mag": "kula_ognia"}


def sciezki_z_danych():
    """{klasa: {NAZWA: skille (id silnika -> maks. poziom), start, mistrz (za poziom), moc}} z SkillTreeData.luau."""
    T = DS_.Drzewko()
    wezly = DS_.LM.z_luau(T.wezly())
    w = {}
    for kl, klasa in DS_.KLASY.items():
        for i, n in wezly.items():
            if n.get("klasa") != klasa or not n.get("path"):
                continue
            S = w.setdefault(kl, {}).setdefault(n["path"].upper(), {"skille": {}, "start": {}, "mistrz": {}, "moc": {}, "super": {}, "pozne": {}})
            if n.get("engine"):
                pozna = T.wolaj("requirement", T.wezly().get(i))[0]
                S["super" if n.get("super") else "pozne" if (pozna or {}).get("attr") == "PokonalStraznikaPustyni"
                  else "skille"][n["engine"]] = int(n["max"])
                continue
            mody = T.wolaj("fightMods", T.wolaj("sums", {i: 1}, klasa)[0])[0]
            S["start" if n.get("fork") else "moc" if n.get("full") else "mistrz"] = mody
    return w


SCIEZKI = sciezki_z_danych()
# etap: (kraina potworow, sloty, poziom pierwszej umiejetnosci, poziom umiejetnosci sciezki, mistrzostwo, moc koncowa)
ETAPY = {"bagno": ("bagno", 1, 3, 1, 1, False), "dzungla": ("dzungla", 2, 4, 2, 3, False),
         "pustynia": ("pustynia", 2, 5, 4, 5, True), "pozniej": ("pustynia", 3, 5, 5, 5, True),
         "gory": ("gory", 3, 5, 5, 5, True), "super": ("gory", 3, 5, 5, 5, True), "obie": ("gory", 3, 5, 5, 5, True)}


def pula(S, etap):
    """Umiejetnosci sciezki dostepne w etapie: {id silnika: maks. poziom}."""
    w = dict(S["skille"])
    if etap in ("gory", "super", "obie"):
        w.update(S["pozne"])
    if etap in ("super", "obie"):
        w.update(S["super"])
    return w


def nazwy(SC, etap):
    """(nazwa sciezki, jej umiejetnosci) w etapie; „obie” = jeden wiersz OBIE z obu sciezek."""
    if etap == "obie":
        return [("OBIE", [u for S in SC.values() for u in pula(S, etap)])]
    return [(n, list(pula(S, etap))) for n, S in SC.items()]


def _dodaj(p, m, ile=1):
    for k, v in m.items():
        p[k] = max(p.get(k, 0), v) if k == "leczenie_prog" else round(p.get(k, 0) + v * ile, 6)


def licz(zad):
    DS_.start()
    gory()
    kl, etap, gat, Lp, Lg, nazwa, wezly, zestaw, ziaren = zad
    _kr, _sl, lv1, lvs, mis, moc = ETAPY[etap]
    premie, poz = {}, {PIERWSZA[kl]: lv1}
    for S in ([] if not nazwa else SCIEZKI[kl].values() if nazwa == "OBIE" else [SCIEZKI[kl][nazwa]]):
        if "start" in wezly:
            _dodaj(premie, S["start"])
        if "mistrz" in wezly:
            _dodaj(premie, S["mistrz"], mis)
        if "moc" in wezly and moc:
            _dodaj(premie, S["moc"])
        for u in zestaw:
            if u in pula(S, etap):
                poz[u] = min(lvs, pula(S, etap)[u])
    g = wzorcowe.postac(kl, Lg, umiejetnosci=list(zestaw), premie=premie or None)
    g["poziomy_umiejetnosci"] = {u: n for u, n in poz.items() if u in zestaw}
    w = sum(silnik.symuluj(g, {"potwor": gat, "poziom": Lp}, z)["wynik"] == "wygrana" for z in range(1, ziaren + 1))
    return zad, 100.0 * w / ziaren


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ziaren = int(next((a for a in argv if a.isdigit()), 100))
    DS_.start()
    gory()
    etapy = [e for e in ETAPY if e in argv] or list(ETAPY)  # np. „gory super obie” = tylko te
    WSZ = ("start", "mistrz", "moc")
    zad = []
    for kl, SC in SCIEZKI.items():
        for etap in etapy:
            kr, sl = ETAPY[etap][:2]
            pary = [(g, a, b) for g, l in DS_.PARY[kr].items() for a, b in l]
            for g, a, b in pary:
                zad.append((kl, etap, g, a, b, None, (), (PIERWSZA[kl],), ziaren))
                for nazwa, pul in nazwy(SC, etap):
                    pul = [PIERWSZA[kl]] + pul
                    for z in itertools.combinations(pul, min(sl, len(pul))):
                        zad.append((kl, etap, g, a, b, nazwa, WSZ, z, ziaren))
                    if "--wezly" in argv and etap == "pustynia":
                        for w in WSZ:
                            zad.append((kl, etap, g, a, b, nazwa, (w,), (PIERWSZA[kl],), ziaren))
                        for u in pul[1:]:
                            zad.append((kl, etap, g, a, b, nazwa, (), (PIERWSZA[kl], u), ziaren))
    with Pool(3) as p:
        wyn = p.map(licz, zad, chunksize=20)
    Z = {}
    for (kl, etap, _g, _a, _b, nazwa, wez, zest, _z), w in wyn:
        Z.setdefault((kl, etap, nazwa, wez, zest), []).append(w)
    Z = {k: sum(v) / len(v) for k, v in Z.items()}
    for kl, SC in SCIEZKI.items():
        print("\n%s" % kl)
        for etap in etapy:
            baza = Z[(kl, etap, None, (), (PIERWSZA[kl],))]
            wiersz = []
            for nazwa, _p in nazwy(SC, etap):
                naj = sorted(((v, k[4]) for k, v in Z.items() if k[:4] == (kl, etap, nazwa, WSZ)), reverse=True)
                wiersz.append("%s +%.1f [%s]%s" % (nazwa, naj[0][0] - baza, " + ".join(naj[0][1]),
                                                    " / 2. %+.1f [%s]" % (naj[1][0] - baza, " + ".join(naj[1][1]))))
            print("  %-9s bez %.1f%% | %s" % (etap, baza, "  ||  ".join(wiersz)))
        if "--wezly" in argv and "pustynia" in etapy:
            baza = Z[(kl, "pustynia", None, (), (PIERWSZA[kl],))]
            for nazwa in SC:
                print("    %s:" % nazwa, ", ".join("%s %+.1f" % (k[3][0] if k[3] else k[4][1], v - baza) for k, v in Z.items()
                                                   if k[:3] == (kl, "pustynia", nazwa) and k[3] != WSZ))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
