#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sklep Kociej armii za Robuxy: zakładanie przepustek i produktów w „Cat Army [TEST]” przez Studio (Open Cloud, bez kluczy).

    python -B narzedzia/produkty.py plan  <id okna Studio>          # co jest w Roblox, czego brakuje
    python -B narzedzia/produkty.py zaloz <id okna Studio>          # zakłada brakujące (zgoda Karola, 27.12.2026)
    python -B narzedzia/produkty.py wpisz                           # numery → gra/wspolne/Dane.luau
    python -B narzedzia/produkty.py ikony <id okna Studio>          # obrazki z grafika/sklep (folder musi być dopuszczony)

Pozycji nie da się w Roblox usunąć, dlatego najpierw czytamy listę po nazwie, a etap „wysylanie” zapisujemy przed wysłaniem:
po niejasnej odpowiedzi skrypt staje i nie zakłada drugiej takiej samej. Ceny i identyfikatory bierze z Dane.luau.
"""
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
PAKIET = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(PAKIET))
STAN = os.path.join(TU, "produkty.json")
DANE = os.path.join(PAKIET, "gra", "wspolne", "Dane.luau")
IKONY = os.path.join(PAKIET, "grafika", "sklep")
UNIWERSUM = 10795334861
PUDLA = "Opens %d of your best boxes with 5x luck. The exact odds of every cat are shown in the game before you buy. Not available in every region."
KOT = "Today's %s cat in its Golden version. No luck needed: you get exactly the cat you see in the shop."
# id z Dane.luau → (nazwa w Roblox, opis)
OPISY = {
    "rybki2": ("2x Fish", "Twice as much fish from every fight, forever."),
    "vip": ("VIP Cat", "A crown for your cat, +25% fish, +25% luck and a VIP box every day, forever."),
    "luck2": ("2x Luck", "Twice the odds for rare cats from every box, forever. Not available in every region."),
    "auto": ("Auto Open", "Boxes open by themselves, one after another, forever."),
    "wiecej": ("Bigger Army", "+6 cats on the field at the same time, forever."),
    "zestaw": ("Starter Pack", "One time only: a Bucket Cat, 5 of your best boxes and a pile of fish. The exact odds are shown in the game before you buy."),
    "pudla3": ("3 Lucky Boxes", PUDLA % 3),
    "pudla10": ("10 Lucky Boxes", PUDLA % 10),
    "rybkiM": ("Big Fish Bag", "As much fish as 25 wins at your best base."),
    "rybkiD": ("Fish Truck", "As much fish as 120 wins at your best base."),
    "serwer": ("Server Luck", "2x luck for everyone on your server, for 15 minutes."),
    "kot_rare": ("Cat of the Day: Rare", KOT % "Rare"),
    "kot_epic": ("Cat of the Day: Epic", KOT % "Epic"),
    "kot_legendary": ("Cat of the Day: Legendary", KOT % "Legendary"),
    "kot_mythic": ("Cat of the Day: Mythic", KOT % "Mythic"),
}
KONCOWKI = {
    "produkt": ("/developer-products/v2/universes/%d/developer-products" % UNIWERSUM, "developerProducts", "productId", "developer-product"),
    "pass": ("/game-passes/v1/universes/%d/game-passes" % UNIWERSUM, "gamePasses", "gamePassId", "game-pass"),
}


def pozycje():
    with open(DANE, encoding="utf-8") as f:
        t = f.read()
    w = {}
    for rodzaj, nazwa in (("pass", "karnety"), ("produkt", "produkty")):
        blok = re.search(r"^D\.%s = \{\n(.*?)^\}" % nazwa, t, re.S | re.M).group(1)
        for m in re.finditer(r'\{ id = "(\w+)", nazwa = "[^"]+", cena = (\d+), nr = (\d+)', blok):
            w[m.group(1)] = (rodzaj, int(m.group(2)), int(m.group(3)))
    if set(w) != set(OPISY):
        sys.exit("Dane.luau i OPISY się różnią: %s" % sorted(set(w) ^ set(OPISY)))
    return w


def stan():
    return json.load(open(STAN, encoding="utf-8")) if os.path.isfile(STAN) else {}


def zapisz(st):
    with open(STAN, "w", encoding="utf-8", newline="\n") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
        f.write("\n")


def wpisz():
    with open(DANE, encoding="utf-8", newline="") as f:
        t = f.read()
    for i, z in stan().items():
        if z.get("numer"):
            t, ile = re.subn(r'(\{ id = "%s", nazwa = "[^"]+", cena = \d+, nr = )\d+' % i, r"\g<1>%d" % z["numer"], t)
            if ile != 1:
                sys.exit("%s: nie znalazłem pozycji w Dane.luau" % i)
    with open(DANE, "w", encoding="utf-8", newline="") as f:
        f.write(t)
    print("wpisane:", sum(1 for z in stan().values() if z.get("numer")))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    co = sys.argv[1] if len(sys.argv) > 1 else ""
    if co == "wpisz":
        return wpisz()
    if co not in ("plan", "zaloz", "ikony") or len(sys.argv) < 3:
        sys.exit(__doc__)
    sys.path[:0] = [os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "postacie")]
    from roblox_import import rozbierz_odpowiedz
    from studio_mcp import StudioMCP
    poz = pozycje()
    with StudioMCP(timeout=120) as s:
        def chmura(metoda, adres, zakres, cialo=None, plik=None):
            arg = {"method": metoda, "endpoint": adres, "scopes": [zakres], "studio_id": sys.argv[2]}
            if cialo is not None:
                arg["body"], arg["bodyEncoding"] = json.dumps(cialo), "multipart"
            if plik:
                arg["files"] = [{"name": "imageFile", "path": plik.replace("\\", "/"), "contentType": "image/png"}]
            r = s.call("open_cloud_invoke", arg, timeout=120)
            kod, dane = rozbierz_odpowiedz(r["text"] or "")
            time.sleep(0.4)
            return kod, dane, (r["text"] or "")[:500]

        def lista(rodzaj):
            adres, pole, nr, zakres = KONCOWKI[rodzaj]
            w, znak = {}, ""
            while True:
                kod, dane, tekst = chmura("GET", adres + "/creator?pageSize=50" + ("&pageToken=" + znak if znak else ""), zakres + ":read")
                if kod != 200 or not isinstance(dane, dict) or pole not in dane:
                    sys.exit("lista (%s) nie działa: %s" % (rodzaj, tekst))
                for p in dane[pole]:
                    w[p["name"]] = dict(numer=p[nr], sprzedaz=p["isForSale"], cena=(p.get("priceInformation") or {}).get("defaultPriceInRobux"), ikona=p.get("iconImageAssetId") or p.get("iconAssetId"))
                znak = dane.get("nextPageToken") or ""
                if not znak:
                    return w
        jest = {r: lista(r) for r in KONCOWKI}
        st = stan()
        for i, (rodzaj, cena, _nr) in poz.items():
            nazwa, opis = OPISY[i]
            adres, _pole, nr, zakres = KONCOWKI[rodzaj]
            w = jest[rodzaj].get(nazwa)
            if w is None and co == "zaloz":
                if st.get(i):
                    sys.exit("%s: poprzednia próba (%s) nie ma wyniku na liście Roblox; sprawdź Creator Hub" % (i, st[i].get("etap")))
                st[i] = {"etap": "wysylanie", "nazwa": nazwa, "rodzaj": rodzaj}
                zapisz(st)
                kod, dane, tekst = chmura("POST", adres, zakres + ":write", {"name": nazwa, "description": opis, "isForSale": "true", "price": str(cena), "isManagedPricingEnabled": "false"})
                if 400 <= kod < 500:
                    del st[i]                      # odrzucone, nic nie powstało
                    zapisz(st)
                    sys.exit("%s: odrzucone: %s" % (i, tekst))
                if kod != 200 or not isinstance(dane, dict) or not dane.get(nr):
                    sys.exit("%s: niejasny wynik: %s" % (i, tekst))
                w = dict(numer=dane[nr], sprzedaz=dane.get("isForSale"), cena=(dane.get("priceInformation") or {}).get("defaultPriceInRobux"), ikona=None)
            elif w and co == "ikony" and not w["ikona"]:
                kod, _d, tekst = chmura("PATCH", "%s/%d" % (adres, w["numer"]), zakres + ":write", {"name": nazwa}, os.path.join(IKONY, i + ".png"))
                if kod not in (200, 204):
                    sys.exit("%s: ikona odrzucona: %s" % (i, tekst))
            if w:
                st[i] = dict(etap="jest", nazwa=nazwa, rodzaj=rodzaj, **w)
                zapisz(st)
            print("  %-14s %-26s %4d R$  %s" % (i, nazwa, cena, "numer %(numer)s, cena %(cena)s, sprzedaż %(sprzedaz)s, ikona %(ikona)s" % w if w else "BRAK"))


if __name__ == "__main__":
    main()
