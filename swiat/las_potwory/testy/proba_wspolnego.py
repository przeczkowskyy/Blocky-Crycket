#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba Play: kilku graczy przy tych samych potworach (Stale.WSPOLNY_POTWOR i WLASNE_POTWORY, 25.12.2026). Bez zrzutów.

    python -B swiat/las_potwory/testy/proba_wspolnego.py [--studio <id>]

Studio ma jednego gracza, więc drugiego udają haczyk serwera „obca_walka” (id, wynik, sekundy) i atrybut kontenera
TestInnyObok (ktoś stoi obok). Prawdziwych dwóch graczy sprawdza proba_dwoch_graczy.py. Świeży gracz w pamięci (znacznik
próby, prawdziwy zapis nietknięty):
  a) wszystkie potwory strefy bije ktoś inny: podpowiedź „Fight” jest, E zaczyna walkę, serwer liczy dwie walki naraz;
  b) moja wygrana, gdy nikogo innego w pobliżu nie ma, zabiera potwora z mapy; nowy się odradza;
  c) wygrana drugiego gracza nie zabiera mi potwora: moja walka idzie dalej do karty wyniku, kamera i łup zostają;
  d) ten sam gracz po wygranej nie zaczyna drugi raz walki z tym samym potworem (serwer: zly_wybor);
  e) Strażnik zajęty przez kogoś innego: można go zaatakować, a po mojej przegranej od razu jest rewanż;
  f) wolny potwór ma pierwszeństwo przed zajętym;
  g) ktoś stoi obok, gdy wygrywam: potwór zostaje na mapie dla niego, u mnie znika, serwer nie daje mi go od razu drugi
     raz, a po chwili (WLASNE_UKRYCIE_S) wraca do mnie i mogę go znowu zaatakować.
Kod 0 = wszystko dobrze.
"""
import argparse
import os
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "tools", "studio"))
import film_walk_krain as F  # noqa: E402

K = "LasPasGra"
KP = 'local k = workspace.LasPasGra local H = game:GetService("HttpService") '
SER = 'local S = k.Sygnaly.SterowanieSerwera '
STAN = KP + 'local s = k.Sygnaly.SterowanieKlienta:Invoke("stan") return H:JSONEncode({ walka = s.walka, cel = s.najblizszy, podp = s.podpowiedz, ukryte = s.ukryte, bledy = s.bledy })'
STREFA = KP + SER + ('local w = {} for _, c in k.Stan:GetChildren() do if c:GetAttribute("Strefa") == "%s" then local p = c:GetAttribute("Pozycja") '
                     'table.insert(w, { id = c.Name, stan = c:GetAttribute("Stan"), x = p.X, y = p.Y, z = p.Z, lv = c:GetAttribute("Poziom") }) end end return H:JSONEncode(w)')
OBCA = KP + SER + 'return tostring(S:Invoke("obca_walka", "%s", "%s", %s))'
POTWOR = KP + SER + 'local p = S:Invoke("potwor", "%s") if not p then return H:JSONEncode({ brak = true }) end return H:JSONEncode({ walk = p.walk, przez = p.zajetyPrzez, wynik = p.wynik, stan = p.stanAtrybutu })'
ZAJMIJ = KP + SER + 'local n = 0 for _, c in k.Stan:GetChildren() do if c:GetAttribute("Strefa") == "%s" and S:Invoke("obca_walka", c.Name, "przegrana", %s) then n += 1 end end return tostring(n)'
OSTATNIA = KP + 'return tostring(k:GetAttribute("SerwerOstatniaWalka")) .. "|" .. tostring(k:GetAttribute("SerwerLicznikWalk"))'
WPROST = KP + ('local st = k.Sygnaly.SterowanieKlienta:Invoke("stan") local o = k.Zdalne.RozpocznijWalke2:InvokeServer({ klasa = st.bohater.klasa, '
               'przeciwnik = "%s", poziom = st.bohater.poziom }) return H:JSONEncode({ ok = type(o) == "table" and o.ok ~= false, '
               'powod = type(o) == "table" and o.powod or nil, wynik = type(o) == "table" and o.walka and o.walka.wynik or nil })')
ATR = 'local g = game:GetService("Players"):GetPlayers()[1] return tostring(g:GetAttribute("%s"))'
WIDOK = KP + ('local s = k.Sygnaly.SterowanieKlienta:Invoke("stan") return H:JSONEncode({ ukryte = s.ukryte, cel = s.najblizszy, bledy = s.bledy, '
              'widok = k.Widoki:FindFirstChild("%s") ~= nil })')
PRZEZROCZYSTE = KP + ('local m = k.Widoki:FindFirstChild("%s") local n, w = 0, 0 for _, d in (if m then m:GetDescendants() else {}) do if d:IsA("BasePart") then '
                      'w += 1 if d.LocalTransparencyModifier > 0.01 then n += 1 end end end return n .. "/" .. w')
POTWOR_POZ = KP + 'local c = k.Stan["%s"] local p = c:GetAttribute("Pozycja") return H:JSONEncode({ id = c.Name, x = p.X, y = p.Y, z = p.Z })'
WYNIKI = []


def punkt(nazwa, dobrze, opis):
    WYNIKI.append(bool(dobrze))
    F.log("%s %s: %s" % ("OK  " if dobrze else "ŹLE ", nazwa, opis))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    with F.Film(os.path.join(os.environ.get("TEMP", "."), "proba_wspolnego"), "wspolny", a.studio, wierzch=False) as f:
        ser = lambda kod: f.js(kod, "Server")  # noqa: E731
        faza = lambda: f.odtw('"stan"').get("faza")  # noqa: E731

        def stan_obok(p, odl=6.0):
            for _ in range(2):
                f.luau(F.KOD["przestaw"] % (p["x"] - odl, p["y"] + 3.5, p["z"], 1.0), "Server")
                time.sleep(1.2)

        def ruszyla():
            return f.czekaj(lambda: faza() == "odtwarzanie", 15, 0.2)

        def do_konca():
            """Pokaz do karty wyniku i jej zamknięcie → (faza na końcu, kamera, stan klienta)"""
            f.czekaj(lambda: faza() not in ("odtwarzanie", "wejscie"), 90, 0.3)
            koniec = faza()
            time.sleep(1.0)
            f.odtw('"zamknij"')
            f.czekaj(lambda: not f.js(STAN).get("walka"), 20, 0.3)
            time.sleep(0.8)
            return koniec, f.luau("return workspace.CurrentCamera.CameraType.Name"), f.js(STAN)

        f.bez_poradnika()
        f.luau(F.KOD["cutscenki_oznacz"], "Server")
        f.czekaj(lambda: ser(F.KOD["kont_atr"] % (K, '"SerwerPasaGotowy"')).get("SerwerPasaGotowy"), 60, 1.0)
        lv = int(float(f.luau(F.POZIOM % 7, "Server")))

        # f) wolny potwór przed zajętym: zajęty stoi bliżej, wolny dalej, ale obaj w zasięgu — sprawdzamy sam wybór klienta
        s1 = ser(STREFA % "s1")
        # e) Strażnik zajęty przez kogoś innego
        str_ = ser(STREFA % "straznik")[0]
        f.luau(OBCA % (str_["id"], "przegrana", 240), "Server")
        stan_obok(str_, 8.0)
        w = f.czekaj(lambda: (lambda x: x if x.get("podp") and x.get("cel") == str_["id"] else None)(f.js(STAN)), 8, 0.3) or f.js(STAN)
        punkt("e1 podpowiedź przy zajętym Strażniku", w.get("podp") and w.get("cel") == str_["id"], {"cel": w.get("cel"), "poziom": lv})
        f.klawisz("E")
        if not f.czekaj(lambda: f.js(STAN).get("walka"), 3, 0.25):
            f.luau((F.KOD["walcz"] % str_["id"]).replace("PustyniaPasGra", K))
        ok = ruszyla()
        p = ser(POTWOR % str_["id"])
        ost = f.maska(f.luau(OSTATNIA, "Server"))
        punkt("e2 walka z zajętym Strażnikiem", ok and p.get("walk") == 2, {"potwor": p, "serwer": ost})
        f.odtw('"tempo", 4')
        koniec, kam, st = do_konca()
        punkt("e3 koniec pokazu i kamera", kam == "Custom" and not st.get("bledy"), {"faza": koniec, "kamera": kam, "stan": st})
        if "przegrana" in ost:
            # serwer liczy pokaz ×1, więc czekamy, aż moja walka się skończy; Strażnik zostaje (bije go dalej drugi gracz)
            p = f.czekaj(lambda: (lambda x: x if x.get("walk") == 1 else None)(ser(POTWOR % str_["id"])), 60, 0.5) or ser(POTWOR % str_["id"])
            punkt("e4 po mojej przegranej Strażnik stoi dalej", p.get("walk") == 1 and p.get("stan") == "zajety", p)
            f.czekaj(lambda: f.js(STAN).get("cel") == str_["id"], 10, 0.3)
            f.luau((F.KOD["walcz"] % str_["id"]).replace("PustyniaPasGra", K))
            ok = ruszyla()
            punkt("e5 rewanż od razu", ok and ser(POTWOR % str_["id"]).get("walk") == 2, ser(POTWOR % str_["id"]))
            f.odtw('"tempo", 4')
            do_konca()
        else:
            F.log("     (Strażnik padł za pierwszym razem — rewanżu nie sprawdzam)")

        # a) + b) cała strefa zajęta przez innych
        f.luau(F.POZIOM % 14, "Server")
        f.czekaj(lambda: ser(POTWOR % str_["id"]).get("walk", 0) <= 1, 60, 0.5)
        n = f.luau(ZAJMIJ % ("s1", 240), "Server")
        s1 = ser(STREFA % "s1")
        cel = s1[0]
        stan_obok(cel)
        w = f.czekaj(lambda: (lambda x: x if x.get("podp") else None)(f.js(STAN)), 8, 0.3) or f.js(STAN)
        zaj = {x["id"]: x["stan"] for x in ser(STREFA % "s1")}
        punkt("a1 podpowiedź, gdy wszystkie zajęte", w.get("podp") and zaj.get(w.get("cel")) == "zajety", {"cel": w.get("cel"), "zajętych": n, "stan": zaj.get(w.get("cel"))})
        ident = w.get("cel") or cel["id"]
        f.klawisz("E")
        if not f.czekaj(lambda: f.js(STAN).get("walka"), 3, 0.25):
            f.luau((F.KOD["walcz"] % ident).replace("PustyniaPasGra", K))
        ok = ruszyla()
        p = ser(POTWOR % ident)
        ost = f.maska(f.luau(OSTATNIA, "Server"))
        punkt("a2 dwie walki z jednym potworem", ok and p.get("walk") == 2, {"potwor": p, "serwer": ost})
        f.odtw('"tempo", 4')
        koniec, kam, st = do_konca()
        znikl = f.czekaj(lambda: ser(POTWOR % ident).get("brak"), 60, 0.5)
        punkt("b1 moja wygrana zabiera potwora", "wygrana" in ost and znikl, {"serwer": ost, "kamera": kam, "stan": st})
        wrocil = f.czekaj(lambda: any(x["stan"] != "zajety" for x in ser(STREFA % "s1")), 20, 0.5)
        punkt("b2 nowy potwór po odrodzeniu", wrocil, "w strefie: %d" % len(ser(STREFA % "s1")))

        # f) wolny ma pierwszeństwo: stoję między zajętym (bliżej) a wolnym (dalej, w zasięgu) — jeśli układ na to pozwala
        s1 = ser(STREFA % "s1")
        wolne = [x for x in s1 if x["stan"] != "zajety"]
        if wolne:
            w0 = wolne[0]
            stan_obok(w0, 5.0)
            w = f.js(STAN)
            teraz = {x["id"]: x["stan"] for x in ser(STREFA % "s1")}
            punkt("f wolny przed zajętym", w.get("cel") is None or teraz.get(w["cel"]) != "zajety" or all(v == "zajety" for v in teraz.values()),
                  {"cel": w.get("cel"), "stan celu": teraz.get(w.get("cel"))})

        # c) drugi gracz zabija potwora w trakcie mojej walki (niższy poziom = dłuższa walka: serwer kończy ją po walka.czas)
        f.luau(F.POZIOM % 5, "Server")
        # tylko potwór bez walk: na pozostałych trwają jeszcze 240-sekundowe udawane walki z punktu a
        cel = f.czekaj(lambda: next((x for x in ser(STREFA % "s1") if x["stan"] != "zajety"), None), 30, 0.5) or ser(STREFA % "s1")[0]
        stan_obok(cel)
        zloto0 = f.luau(ATR % "Gold", "Server")
        f.luau((F.KOD["walcz"] % cel["id"]).replace("PustyniaPasGra", K))
        ok = ruszyla()
        f.luau(OBCA % (cel["id"], "wygrana", 0.4), "Server")
        # walka drugiego gracza kończy się po 0,4 s: potwór ma zostać (jedna walka — moja), a pokaz iść dalej
        sam = f.czekaj(lambda: (lambda x: x if x.get("brak") or x.get("walk") == 1 else None)(ser(POTWOR % cel["id"])), 8, 0.25) or {}
        gra = faza()
        punkt("c1 wygrana innego gracza nie zabiera mi potwora", ok and sam.get("walk") == 1 and gra == "odtwarzanie", {"potwor": sam, "faza": gra})
        ost = f.maska(f.luau(OSTATNIA, "Server"))
        f.odtw('"tempo", 4')
        koniec, kam, st = do_konca()
        punkt("c2 karta wyniku i kamera", kam == "Custom" and not st.get("walka") and not st.get("bledy") and st.get("ukryte") == 0,
              {"faza": koniec, "kamera": kam, "stan": st, "serwer": ost})
        punkt("c3 nagroda została", "wygrana" not in ost or float(f.luau(ATR % "Gold", "Server")) > float(zloto0), "Rybki %s → %s" % (zloto0, f.luau(ATR % "Gold", "Server")))

        f.luau(F.POZIOM % 14, "Server")
        # d) ta sama osoba po wygranej: drugi raz z tym samym potworem nie wolno (prośba wprost do serwera, bez blokady sesji)
        f.luau(KP + 'k:SetAttribute("TestBezSesji", true) return "ok"', "Server")
        time.sleep(1.2)
        odp = {}
        for _ in range(4):
            cel = ser(STREFA % "s1")[0]
            stan_obok(cel)
            odp = f.js(WPROST % cel["id"])
            if odp.get("wynik") == "wygrana":
                break
            time.sleep(1.2)
        time.sleep(1.2)
        drugi = f.js(WPROST % cel["id"])
        punkt("d po wygranej drugi raz nie wolno", odp.get("wynik") == "wygrana" and drugi.get("powod") == "zly_wybor", {"pierwsza": odp, "druga": drugi})
        f.luau(KP + 'k:SetAttribute("TestBezSesji", nil) return "ok"', "Server")

        # g) własne potwory: ktoś stoi obok, gdy wygrywam
        f.luau(KP + 'k:SetAttribute("TestInnyObok", true) return "ok"', "Server")
        time.sleep(3.0)
        ost, ident = "", ""
        for _ in range(4):                                     # poziom 14 na strefę s1 wygrywa prawie zawsze; przegrana → jeszcze raz
            cel = [x for x in ser(STREFA % "s1") if x["stan"] != "zajety"][0]
            ident = cel["id"]
            stan_obok(cel)
            f.luau((F.KOD["walcz"] % ident).replace("PustyniaPasGra", K))
            ok = ruszyla()
            ost = f.maska(f.luau(OSTATNIA, "Server"))
            f.odtw('"tempo", 4')
            koniec, kam, st = do_konca()
            if ok and "wygrana" in ost:
                break
        t0 = time.time()
        f.czekaj(lambda: ser(POTWOR % ident).get("walk") == 0 or ser(POTWOR % ident).get("brak"), 60, 0.15)
        p = ser(POTWOR % ident)
        punkt("g1 potwór zostaje innym", "wygrana" in ost and not p.get("brak"), {"serwer": ost, "potwor": p})
        wid = f.js(WIDOK % ident)
        punkt("g3 u mnie zniknął", wid.get("ukryte") == 1 and not wid.get("widok") and wid.get("cel") != ident, wid)
        wid = f.czekaj(lambda: (lambda x: x if x.get("ukryte") == 0 and x.get("widok") else None)(f.js(WIDOK % ident)), 40, 0.5) or f.js(WIDOK % ident)
        punkt("g4 po chwili wraca do mnie", wid.get("ukryte") == 0 and wid.get("widok") and not wid.get("bledy"), dict(wid, sekund=round(time.time() - t0, 1)))
        time.sleep(1.5)
        prz = f.luau(PRZEZROCZYSTE % ident)
        punkt("g5 widać go w całości", prz.startswith("0/") and prz != "0/0", "części jeszcze przezroczystych: %s" % prz)
        stan_obok(ser(POTWOR_POZ % ident))
        f.luau((F.KOD["walcz"] % ident).replace("PustyniaPasGra", K))
        ok = ruszyla()
        punkt("g6 druga walka z tym samym potworem", ok and ident in f.luau(OSTATNIA, "Server"), f.maska(f.luau(OSTATNIA, "Server")))
        f.odtw('"tempo", 4')
        do_konca()
        # g2) zaraz po końcu wygranej (serwer) ten sam potwór: odmowa, a po czasie odrodzenia strefy znowu wolno — prośby
        # wprost do serwera, bez pokazu i bez blokady sesji
        f.luau(KP + 'k:SetAttribute("TestBezSesji", true) return "ok"', "Server")
        time.sleep(3.0)
        cel = [x for x in ser(STREFA % "s1") if x["stan"] != "zajety"][0]
        stan_obok(cel)
        for _ in range(4):
            odp = f.js(WPROST % cel["id"])
            f.czekaj(lambda: ser(POTWOR % cel["id"]).get("walk") == 0, 30, 0.1)
            if odp.get("wynik") == "wygrana":
                break
        odm = f.js(WPROST % cel["id"])
        time.sleep(3.0)
        po = f.js(WPROST % cel["id"])
        punkt("g2 serwer: od razu nie, po odrodzeniu tak", odp.get("wynik") == "wygrana" and odm.get("powod") == "zly_wybor" and po.get("ok"),
              {"pierwsza": odp, "od razu": odm, "po 3 s": po})
        f.luau(KP + 'k:SetAttribute("TestBezSesji", nil) k:SetAttribute("TestInnyObok", nil) return "ok"', "Server")
    F.log("%d/%d" % (sum(WYNIKI), len(WYNIKI)))
    return 0 if WYNIKI and all(WYNIKI) else 1


if __name__ == "__main__":
    sys.exit(main())
