"""Diagnoza balansu 29.11: ten sam gracz (Wojownik) w trzech profilach treningu kontra Strażnik Gaju.
Uruchom: python -B balans_profil.py <repo>"""
import sys

REPO = sys.argv[1]
sys.path.insert(0, REPO + "/tools/walka")
import silnik as S  # noqa: E402

ROZKLAD = {"sila": 0.26, "kondycja": 0.3, "inteligencja": 0.12, "zrecznosc": 0.08, "szczescie": 0.1, "pancerz": 0.14}
STAT = list(ROZKLAD)


def postac(poziom, trening, bron_plus=0, pancerz_przedm=0):
    pula = 30 + 10 * poziom
    st = {k: round(pula * ROZKLAD[k]) + trening for k in STAT}
    return {
        "klasa": "wojownik", "poziom": poziom, "statystyki": st,
        "bron": {"obrazenia": 8 + 4 * poziom + bron_plus},
        "pancerz_przedmiotow": 3 + 1.5 * poziom + pancerz_przedm,
        "tarcza": {"blok": 0.2828},
        "umiejetnosci": ["ciecie"] if poziom < 5 else (["ciecie", "miazdzacy_cios"] if poziom < 10 else ["ciecie", "miazdzacy_cios", "kamienna_skora"]),
    }


def wiersz(nazwa, poziom, trening, wrog="straznik_lasu", poziom_wroga=None, ile=300, **kw):
    p = postac(poziom, trening, **kw)
    pw = poziom_wroga or poziom
    g = S.wartosci_postaci(p)
    w = S.wartosci_potwora(wrog, pw)
    lim = S.STALE["limit_redukcji"]
    cios_g = g["cios"] * g.get("cios_zwykly", 1)
    cios_w = w["cios"] * w.get("cios_zwykly", 1)
    do_w = max(cios_g * (1 - lim), cios_g - w["pancerz"])
    do_g = max(cios_w * (1 - lim), cios_w - g["pancerz"])
    wygrane, tury = 0, 0
    for z in range(1, ile + 1):
        wynik = S.symuluj(p, {"potwor": wrog, "poziom": pw}, z)
        wygrane += 1 if wynik["wynik"] in ("wygrana", "gracz", True) else 0
        tury += wynik["tury"]
    print("| %s | %d | +%d | %d | %d | %d | %d → %d (%.0f%%) | %d → %d (%.0f%%) | %.0f | %.0f | %d%% |" % (
        nazwa, poziom, trening, g["zycie"], round(g["pancerz"]), w["zycie"],
        round(cios_g), round(do_w), 100 * do_w / w["zycie"],
        round(cios_w), round(do_g), 100 * do_g / g["zycie"],
        w["zycie"] / do_w, g["zycie"] / do_g, round(100 * wygrane / ile)))


if __name__ == "__main__":
    g = S.wartosci_postaci(postac(10, 0))
    print("pola bojowe:", sorted(g.keys()))
    wynik = S.symuluj(postac(10, 0), {"potwor": "straznik_lasu", "poziom": 10}, 1)
    print("wynik:", wynik["wynik"], wynik["tury"], wynik["czas"])
    print()
    print("| Profil | Poz. | Trening/stat | Życie gracza | Pancerz gracza | Życie Strażnika | Cios gracza: surowy → po Pancerzu (% życia Strażnika) | Cios Strażnika: surowy → po Pancerzu (% życia gracza) | Ciosów gracza do wygranej | Ciosów Strażnika do wygranej | Wygrane |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for poziom in (6, 10):
        wiersz("bez treningu", poziom, 0)
        wiersz("limit 2 × poziom", poziom, 2 * poziom)
        wiersz("ponad limit (2 h AFK)", poziom, 2 * poziom + 40)
        wiersz("profil Pawła (~98 Siły)", poziom, 70)
