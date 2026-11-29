"""Prototyp „balans v4” (propozycja, offline): Pancerz procentowy, trening bez ściany z malejącym efektem,
Strażnik strojony pod gracza wytrenowanego do pasma, broń z własnym rozrzutem.
Nie zmienia gry ani silnika — podmienia funkcje portu Pythona tylko w tym procesie.
Uruchom: python -B balans_v4.py <repo> [K] [mn_zycia_straznika] [mn_ciosu_straznika] [wykladnik]"""
import sys

REPO = sys.argv[1]
K = float(sys.argv[2]) if len(sys.argv) > 2 else 13.0        # Pancerz: redukcja = P / (P + K × poziom atakującego)
MN_ZYCIA = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0  # Strażnik: mnożnik życia wobec dziś
MN_CIOSU = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0  # Strażnik: mnożnik ciosu wobec dziś
WYKL = float(sys.argv[5]) if len(sys.argv) > 5 else 0.7      # trening ponad pasmo: efekt = pasmo + (nadwyżka ^ WYKL)
LIMIT = 0.6                                                    # najwyższa redukcja z Pancerza
sys.path.insert(0, REPO + "/tools/walka")
import silnik as S  # noqa: E402

ROZKLADY = {
    "wojownik": {"sila": 0.26, "kondycja": 0.3, "inteligencja": 0.12, "zrecznosc": 0.08, "szczescie": 0.1, "pancerz": 0.14},
    "zwiadowca": {"sila": 0.27, "kondycja": 0.27, "inteligencja": 0.1, "zrecznosc": 0.14, "szczescie": 0.13, "pancerz": 0.09},
    "mag": {"sila": 0.24, "kondycja": 0.22, "inteligencja": 0.24, "zrecznosc": 0.1, "szczescie": 0.1, "pancerz": 0.1},
}
UM = {"wojownik": ["ciecie", "miazdzacy_cios", "kamienna_skora"], "zwiadowca": ["uderzenie_z_gory", "zatruta_strzala", "skupienie"],
      "mag": ["kula_ognia", "lodowy_pocisk", "bariera"]}
TRYB = {"v4": False, "rozrzut": None}

stare_po_obronie = S.po_obronie
stary_potwor = S.wartosci_potwora
stary_cios = S.zwykly_cios


def po_obronie(w, surowe, rodzaj, cel):
    if not TRYB["v4"]:
        return stare_po_obronie(w, surowe, rodzaj, cel)
    if rodzaj == "fizyczne":
        obrona = S.pancerz_efektywny(w["strony"][cel], w["stan"][cel])
    else:
        obrona = w["strony"][cel]["odpornosc"]
    poziom = w["strony"][S.inna(cel)]["poziom"]
    red = min(LIMIT, obrona / (obrona + K * poziom)) if obrona > 0 else 0
    return surowe * (1 - red)


def wartosci_potwora(identyfikator, poziom):
    w = stary_potwor(identyfikator, poziom)
    if TRYB["v4"] and w["ranga"] == "straznik":
        w["zycie"] = max(1, round(w["zycie"] * MN_ZYCIA))
        w["cios"] = w["cios"] * MN_CIOSU
    return w


HPM = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0     # życie obu stron wobec dziś (krótsze walki, większe „kawałki”)
stare_bojowe = S.bojowe


def bojowe(*a, **k):
    w = stare_bojowe(*a, **k)
    if TRYB["v4"]:
        w["zycie"] = max(1, round(w["zycie"] * HPM))
    return w


S.bojowe = bojowe
S.po_obronie = po_obronie
S.wartosci_potwora = wartosci_potwora


def efekt_treningu(t, poziom):
    if not TRYB["v4"]:
        return t
    pasmo = 2 * poziom
    return t if t <= pasmo else pasmo + (t - pasmo) ** WYKL


def postac(klasa, poziom, trening):
    pula = 30 + 10 * poziom
    r = ROZKLADY[klasa]
    te = efekt_treningu(trening, poziom)
    st = {k: round(pula * r[k] + te) for k in r}
    um = UM[klasa][: (1 if poziom < 5 else 2 if poziom < 10 else 3)]
    p = {"klasa": klasa, "poziom": poziom, "statystyki": st, "bron": {"obrazenia": 8 + 4 * poziom},
         "pancerz_przedmiotow": 3 + 1.5 * poziom, "umiejetnosci": um}
    if klasa == "wojownik":
        p["tarcza"] = {"blok": 0.2828}
    return p


def proba(klasa, poziom, trening, wrog, ile=200):
    p = postac(klasa, poziom, trening)
    wygrane = tury = czas = 0
    for z in range(1, ile + 1):
        wynik = S.symuluj(p, {"potwor": wrog, "poziom": poziom}, z)
        wygrane += 1 if wynik["wynik"] == "wygrana" else 0
        tury += wynik["tury"]
        czas += wynik["czas"]
    return 100 * wygrane / ile, tury / ile, czas / ile


PROFILE = [("bez treningu", lambda L: 0), ("pasmo 2 × poziom", lambda L: 2 * L), ("ponad pasmo +40", lambda L: 2 * L + 40),
           ("jak profil Pawła (+70)", lambda L: 70)]

if __name__ == "__main__":
    print("K=%s, Strażnik: życie ×%s, cios ×%s, wykładnik %s" % (K, MN_ZYCIA, MN_CIOSU, WYKL))
    for wrog, poziomy in (("straznik_lasu", (10,)),):
        print()
        print("| Przeciwnik | Poz. | Profil | Klasa | DZIŚ: wygrane / tury / czas | V4: wygrane / tury / czas |")
        print("|---|---|---|---|---|---|")
        for poziom in poziomy:
            for nazwa, f in PROFILE:
                for klasa in ("wojownik", "zwiadowca", "mag"):
                    TRYB["v4"] = False
                    a = proba(klasa, poziom, f(poziom), wrog)
                    TRYB["v4"] = True
                    b = proba(klasa, poziom, f(poziom), wrog)
                    print("| %s | %d | %s | %s | %.0f%% / %.0f / %.0f s | %.0f%% / %.0f / %.0f s |" % (
                        wrog, poziom, nazwa, klasa, a[0], a[1], a[2], b[0], b[1], b[2]))
