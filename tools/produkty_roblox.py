#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Produkty sklepu Robux w Roblox (Developer Products i Game Passes) — zakładanie przez Studio (Open Cloud, bez kluczy).

    python -B tools/produkty_roblox.py plan  --studio <id>                      # co jest w Roblox, czego brakuje
    python -B tools/produkty_roblox.py zaloz --studio <id> --tylko jajko1,…     # TYLKO po zgodzie człowieka na te pozycje

Produktu ani przepustki NIE da się w Roblox usunąć, dlatego:
- pozycja musi być na liście PRODUKTY i wymieniona w --tylko;
- przed wysłaniem sprawdzamy listę w Roblox po nazwie i zapisujemy etap „wysylanie” w tools/produkty_roblox.json; gdy
  poprzednia próba skończyła się niejasno, a nazwy nie ma na liście, skrypt staje i nie wysyła drugi raz;
- numer trafia do pliku stanu; do src/shared/SklepRobuxDane.luau (pole produkt) wpisuje go komenda `wpisz`.

    python -B tools/produkty_roblox.py wpisz                                    # numery ze stanu → SklepRobuxDane.luau
    python -B tools/produkty_roblox.py ikony --studio <id> --tylko …            # obrazki z tools/ikony_produktow.py
    python -B tools/produkty_roblox.py sprzedaz-wlacz|sprzedaz-wylacz --studio <id> --tylko …
    python -B tools/produkty_roblox.py cena --studio <id> --tylko vip,jajko1,…  # cena w Roblox = `cena` z SklepRobuxDane.luau
    python -B tools/produkty_roblox.py opis --studio <id> --tylko gems15        # nazwa i opis z PRODUKTY (razem z publikacją!)

`cena` działa po numerze produktu, więc także dla starszych pozycji spoza PRODUKTY (starter, vip, gems_s…). Nowa cena
obowiązuje w żywej grze od razu, bez publikacji.

Nowa pozycja powstaje ZDJĘTA ze sprzedaży („nie sprzedajemy czegoś, co jeszcze nie działa”, 19.12.2026). Sprzedaż włącza
się osobno, za zgodą człowieka, gdy opublikowana gra ma już kod tej pozycji.

Uprawnienia w Studio: developer-product:write i game-pass:write (skill rbx-permissions). Gry nie publikuje.
"""
import argparse
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TU)
STAN = os.path.join(TU, "produkty_roblox.json")
DANE = os.path.join(REPO, "src", "shared", "SklepRobuxDane.luau")
IKONY = os.path.join(REPO, "assets", "makiety", "miniatura", "produkty")     # folder dopuszczony do wgrywania w Studio
UNIWERSUM = 10776202722
JAJKO = ("Each egg holds one random pet that only comes from this egg. The chance for every pet is shown in the shop "
         "before you buy. Not available in every region.")
SET = ("Legendary set of %s pieces for your %s: %s. Yours forever, and every piece can be upgraded. "
       "Full set bonus: %s.")
# id z SklepRobuxDane → (rodzaj, nazwa w Roblox, cena, opis)
PRODUKTY = {
    "jajko1": ("produkt", "1 STARCANDY EGG", 89, "One STARCANDY EGG. " + JAJKO),
    "jajko5": ("produkt", "5 STARCANDY EGGS", 399, "Five STARCANDY EGGS. " + JAJKO),
    "jajko10": ("produkt", "10 STARCANDY EGGS", 719, "Ten STARCANDY EGGS. " + JAJKO),
    "demigod": ("pass", "DEMIGOD", 359, "Unlocks the Demigod race for your cat, forever: +6% to all six stats. "
                                        "You can switch to it even if you already picked a race."),
    # sety klas (D-333, D-336); premie z PremieSetow, liczby części z sety_premium_sklep.py
    "set_lionheart": ("pass", "LIONHEART SET", 449, SET % ("7", "Warrior", "sword, shield, helmet, armor, gloves, belt and boots",
                                                           "+15% Strength and +10% Constitution")),
    "set_kitsune": ("pass", "KITSUNE SET", 449, SET % ("6", "Scout", "bow, hood, cloak, gloves, sash and boots",
                                                       "+15% Dexterity and +10% Luck")),
    "set_prism": ("pass", "PRISM ARCHMAGE SET", 449, SET % ("6", "Mage", "staff, hat, robe, gloves, belt and boots",
                                                            "+15% Intelligence and +10% Constitution")),
    # mikstury na 15 minut gry (D-353)
    "exp15": ("produkt", "2X EXP 15 MIN", 45, "Double EXP from fights for 15 minutes of play time. Buy again to add more time."),
    "gems15": ("produkt", "2X DIAMONDS 15 MIN", 35, "Double Diamonds from fights and level-ups for 15 minutes of play time. "
                                                    "Buy again to add more time. Not available in every region."),
    "stats15": ("produkt", "POWER UP 15 MIN", 27, "+10% to all six stats for 15 minutes of play time. Buy again to add more time."),
}
KONCOWKI = {
    "produkt": ("/developer-products/v2/universes/%d/developer-products" % UNIWERSUM, "developerProducts", "productId",
                "developer-product"),
    "pass": ("/game-passes/v1/universes/%d/game-passes" % UNIWERSUM, "gamePasses", "gamePassId", "game-pass"),
}


def stan():
    if not os.path.isfile(STAN):
        return {}
    with open(STAN, encoding="utf-8") as f:
        return json.load(f)


def zapisz(st):
    with open(STAN, "w", encoding="utf-8", newline="\n") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
        f.write("\n")


def wpisz():
    with open(DANE, encoding="utf-8", newline="") as f:
        t = f.read()
    for i, z in stan().items():
        if not z.get("numer"):
            continue
        wzor = re.compile(r'(\{ id = "%s",[^\n]*?produkt = )(\d+)' % re.escape(i))
        m = wzor.search(t)
        if not m or int(m.group(2)) not in (0, z["numer"]):
            sys.exit("%s: w SklepRobuxDane.luau nie ma pozycji z produkt = 0 (jest %s)" % (i, m and m.group(2)))
        t = wzor.sub(lambda x, n=z["numer"]: x.group(1) + str(n), t, count=1)
        print("  %-8s produkt = %d" % (i, z["numer"]))
    with open(DANE, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def ceny_sklepu():
    """id → (rodzaj, numer w Roblox, cena) ze wszystkich pozycji SklepRobuxDane.luau"""
    with open(DANE, encoding="utf-8") as f:
        t = f.read().split("\nDane.WYCOFANE")
    t = t[0] + t[1].split("}\n", 1)[1]
    return {m.group(1): (m.group(2), int(m.group(3)), int(m.group(4))) for m in re.finditer(
        r'\{ id = "(\w+)",[^\n]*?rodzaj = "(\w+)", produkt = (\d+), cena = (\d+)', t) if int(m.group(3))}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["plan", "zaloz", "wpisz", "ikony", "sprzedaz-wlacz", "sprzedaz-wylacz", "cena", "opis"])
    ap.add_argument("--studio")
    ap.add_argument("--tylko", default="")
    a = ap.parse_args()
    if a.co == "wpisz":
        return wpisz()
    if not a.studio:
        sys.exit("podaj --studio <id okna gry>")
    chce = [x for x in a.tylko.split(",") if x]
    sklep = ceny_sklepu()
    if [x for x in chce if x not in (sklep if a.co == "cena" else PRODUKTY)] or (a.co != "plan" and not chce):
        sys.exit("--tylko: podaj id z listy %s" % ", ".join(PRODUKTY))
    sys.path[:0] = [TU, os.path.join(REPO, "swiat", "postacie")]
    from roblox_import import rozbierz_odpowiedz
    from studio_mcp import StudioMCP
    with StudioMCP(timeout=120) as s:
        def chmura(metoda, adres, zakres, cialo=None, plik=None):
            arg = {"method": metoda, "endpoint": adres, "scopes": [zakres], "studio_id": a.studio}
            if cialo is not None:
                arg["body"], arg["bodyEncoding"] = json.dumps(cialo), "multipart"
            if plik:
                arg["files"] = [{"name": "imageFile", "path": plik.replace("\\", "/"), "contentType": "image/png"}]
            r = s.call("open_cloud_invoke", arg, timeout=120)
            kod, dane = rozbierz_odpowiedz(r["text"] or "")
            return kod, dane, (r["text"] or "")[:600]

        def lista(rodzaj):
            adres, pole, nr, zakres = KONCOWKI[rodzaj]
            w, znak = {}, ""
            while True:
                kod, dane, tekst = chmura("GET", adres + "/creator?pageSize=50" + ("&pageToken=" + znak if znak else ""),
                                          zakres + ":read")
                if kod != 200 or not isinstance(dane, dict) or pole not in dane:
                    sys.exit("lista (%s) nie działa: %s" % (rodzaj, tekst))
                for p in dane[pole]:
                    w[p["name"]] = (p[nr], p["isForSale"], (p.get("priceInformation") or {}).get("defaultPriceInRobux"),
                                    p.get("iconImageAssetId") or p.get("iconAssetId"))
                znak = dane.get("nextPageToken") or ""
                if not znak:
                    return w
        jest = {r: lista(r) for r in KONCOWKI}
        if a.co.startswith("sprzedaz"):
            cel = a.co == "sprzedaz-wlacz"
            for i in chce:
                rodzaj, nazwa, _cena, _opis = PRODUKTY[i]
                w = jest[rodzaj].get(nazwa) or sys.exit("%s: nie ma w Roblox" % i)
                if w[1] != cel:
                    kod, _d, tekst = chmura("PATCH", "%s/%d" % (KONCOWKI[rodzaj][0], w[0]), KONCOWKI[rodzaj][3] + ":write",
                                            {"isForSale": "true" if cel else "false"})
                    if kod not in (200, 204):
                        sys.exit("%s: %s" % (i, tekst))
            jest = {r: lista(r) for r in KONCOWKI}
        if a.co == "ikony":
            for i in chce:
                rodzaj, nazwa, _cena, _opis = PRODUKTY[i]
                w = jest[rodzaj].get(nazwa) or sys.exit("%s: nie ma w Roblox" % i)
                kod, _d, tekst = chmura("PATCH", "%s/%d" % (KONCOWKI[rodzaj][0], w[0]), KONCOWKI[rodzaj][3] + ":write",
                                        {"name": nazwa}, os.path.join(IKONY, i + ".png"))
                if kod not in (200, 204):
                    sys.exit("%s: ikona odrzucona: %s" % (i, tekst))
            jest = {r: lista(r) for r in KONCOWKI}
        if a.co in ("cena", "opis"):
            for i in chce:
                rodzaj, numer, cena = sklep[i]
                w = [(n, x) for n, x in jest[rodzaj].items() if x[0] == numer] or sys.exit("%s: nie ma w Roblox" % i)
                if a.co == "cena" and w[0][1][2] == cena:
                    continue
                kod, _d, tekst = chmura("PATCH", "%s/%d" % (KONCOWKI[rodzaj][0], numer), KONCOWKI[rodzaj][3] + ":write",
                                        {"price": str(cena)} if a.co == "cena" else
                                        {"name": PRODUKTY[i][1], "description": PRODUKTY[i][3]})
                if kod not in (200, 204):
                    sys.exit("%s: odrzucone: %s" % (i, tekst))
            jest = {r: lista(r) for r in KONCOWKI}
            zle = []
            for i in chce:
                rodzaj, numer, cena = sklep[i]
                n, x = [(n, x) for n, x in jest[rodzaj].items() if x[0] == numer][0]
                print("  %-13s %-22s %s R$, sprzedaż %s" % (i, n, x[2], x[1]))
                if a.co == "cena" and x[2] != cena:
                    zle.append(i)
            if zle:
                sys.exit("cena inna niż w sklepie: " + ", ".join(zle))
        st = stan()
        # po numerze ze stanu, gdy nazwa w Roblox jest jeszcze stara (zmienia ją `opis`)
        for i, (rodzaj, nazwa, _c, _o) in PRODUKTY.items():
            nr = (st.get(i) or {}).get("numer")
            for x in list(jest[rodzaj].values()):
                if nr and x[0] == nr:
                    jest[rodzaj][nazwa] = x
        for i, (rodzaj, nazwa, cena, opis) in PRODUKTY.items():
            w = jest[rodzaj].get(nazwa)
            if w:
                st[i] = dict(st.get(i) or {}, etap="jest", numer=w[0], cena=w[2], sprzedaz=w[1], nazwa=nazwa, rodzaj=rodzaj,
                             ikona=w[3])
                zapisz(st)
            elif a.co == "zaloz" and i in chce:
                if st.get(i):
                    sys.exit("%s: poprzednia próba (%s) nie ma wyniku na liście Roblox — sprawdź Creator Hub, nie wysyłam "
                             "drugi raz" % (i, st[i].get("etap")))
                st[i] = {"etap": "wysylanie", "nazwa": nazwa, "rodzaj": rodzaj, "czas": time.strftime("%Y-%m-%d %H:%M")}
                zapisz(st)
                adres, _pole, nr, zakres = KONCOWKI[rodzaj]
                kod, dane, tekst = chmura("POST", adres, zakres + ":write", {
                    "name": nazwa, "description": opis, "isForSale": "false", "price": str(cena),
                    "isManagedPricingEnabled": "false"})
                if kod is not None and 400 <= kod < 500:
                    del st[i]                      # Roblox odrzucił żądanie, nic nie powstało
                    zapisz(st)
                    sys.exit("%s: odrzucone: %s" % (i, tekst))
                if kod != 200 or not isinstance(dane, dict) or not dane.get(nr):
                    sys.exit("%s: niejasny wynik: %s" % (i, tekst))
                st[i].update(etap="jest", numer=dane[nr], sprzedaz=dane.get("isForSale"),
                             cena=(dane.get("priceInformation") or {}).get("defaultPriceInRobux"))
                zapisz(st)
            z = st.get(i) or {}
            print("  %-13s %-18s %4d R$  %s" % (i, nazwa, cena, "numer %s, cena %s, sprzedaż %s, ikona %s" % (
                z.get("numer"), z.get("cena"), z.get("sprzedaz"), z.get("ikona")) if z.get("numer") else "BRAK w Roblox"))


if __name__ == "__main__":
    main()
