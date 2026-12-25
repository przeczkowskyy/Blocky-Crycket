#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w trybie PLAY świątecznych wersji muzyki (Karol 25.12.2026) — ok. 2 min; sama wraca do trybu Edit.

    python -B swiat/dzwiek_gra/testy/proba_swiat.py <folder wyjściowy poza repozytorium> [--studio <id>] [--tylko G4,G6]

Warunki: Studio w trybie Edit, zbudowane Workspace/DzwiekGra i Workspace/TestWalki2, w miejscu Shared/Swieta. Nic nie
zapisuje w miejscu ani w zapisie gracza (sesja próby).

  G1 start w mieście: od razu wczytuje się tylko arkusz miasta, Lasu i walki, a arkusz dalszych krain czeka na podejście
  G2 w czasie wydarzenia każda z sześciu stref gra swoją wersję świąteczną: plik wczytany, pozycja w odcinku, głośność strefy
  G3 walka i walka ze Strażnikiem: wersja świąteczna
  G4 po wydarzeniu każda strefa wraca do zwykłej muzyki (własnej albo zastępczej), nigdy cisza
  G5 zmiana wersji jest płynna: suma głośności obu torów nie spada poniżej 60 % i nie przekracza 115 % głośności strefy
  G6 postać w nowych krainach (także poza ścieżką w Górach, gdzie dawniej była cisza): właściwa strefa i jej muzyka
  G7 prawdziwa walka z tablicy: gra świąteczna muzyka walki, a po zamknięciu wyniku wraca świąteczna muzyka strefy
  G8 konsola bez błędów [DzwiekGra]
Wynik: <wyj>/wyniki_swieta.json i lista na ekranie (nazwa konta zastąpiona znacznikiem <gracz>).
"""
import json
import os
import sys

TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2", "testy"))
from sesja_play import SesjaPlay, log  # noqa: E402
sys.path.insert(0, os.path.dirname(TU))
import zbuduj as ZB  # noqa: E402

STREFY = ("bazar", "las", "bagno", "dzungla", "pustynia", "gory")
LISTA, WYNIKI = [], {}


def punkt(kod, ok, opis):
    LISTA.append((kod, "?" if ok is None else ("OK" if ok else "BŁĄD"), opis))
    log("%s %s — %s" % (kod, LISTA[-1][1], opis))


def main():
    argv = sys.argv[1:]
    if not argv or argv[0].startswith("--"):
        sys.exit(__doc__)
    wyj = os.path.abspath(argv[0])
    os.makedirs(wyj, exist_ok=True)
    studio = argv[argv.index("--studio") + 1] if "--studio" in argv else None
    tylko = set(argv[argv.index("--tylko") + 1].split(",")) if "--tylko" in argv else None

    def robic(kod):
        return tylko is None or kod in tylko

    kat = ZB.katalog(ZB.wczytaj_json(ZB.USTAWIENIA), ZB.wczytaj_json(ZB.IDENTYFIKATORY))["muzyka"]
    brak = [n for n in STREFY for u in kat["strefy"][n]["utwory"] if u["id"] and not (u.get("swieta") or {}).get("id")]
    if brak:
        sys.exit("katalog bez świątecznych wersji z identyfikatorem w strefach: %s" % sorted(set(brak)))

    def adres(u):
        return "rbxassetid://%d" % u["id"]

    with SesjaPlay(studio) as s:
        H = ('local H = game:GetService("HttpService") local D = workspace:FindFirstChild("DzwiekGra") '
             'local M = D.Sygnaly.SterowanieMuzyki ')

        def js(kod, dm="Client", limit=60):
            return json.loads(s.luau(H + kod, dm, limit))

        def muz(*rozkazy):
            js("".join("M:Invoke(%s) " % r for r in rozkazy) + "return H:JSONEncode({})")

        def czekaj(warunek_luau, limit):
            """Czeka u klienta (co 0,1 s), aż warunek na stanie `st` będzie prawdą; zwraca stan i czas oczekiwania."""
            return js("local t0 = os.clock() local st repeat st = M:Invoke(\"stan\") local ok = (%s) if ok then break end "
                      "task.wait(0.1) until os.clock() - t0 > %s st.czekanie = math.round((os.clock() - t0) * 100) / 100 "
                      "return H:JSONEncode(st)" % (warunek_luau, limit))

        def zadane():
            """Pliki, które skrypt muzyki już zaczął wczytywać na zapas: adres → czy wczytany."""
            return js('local o = {} for _, x in D.MuzykaLokalna:GetChildren() do if x:IsA("Sound") and x.Name == "Wczytanie" then '
                      'o[x.SoundId] = x.IsLoaded and x.TimeLength > 0 end end return H:JSONEncode(o)')

        def przenies(x, y, z):
            s.luau('local p = game:GetService("Players"):GetPlayers()[1] p.Character:PivotTo(CFrame.new(%f, %f, %f)) return "ok"'
                   % (x, y, z), "Server")

        ark = {n: "rbxassetid://%d" % a["id"] for n, a in kat["arkusze"].items() if a["id"]}
        # --- G1: na starcie bez pliku dalszych krain
        def g1():
            przenies(990, 3.5, -697)
            a = czekaj('st.strefa == "bazar" and st.utwor ~= nil and string.sub(st.utwor, -7) == "_swieta" and st.gra and st.wczytany', 25)
            z = zadane()
            WYNIKI["G1"] = {"stan": a, "zadane": z}
            punkt("G1", a.get("swieta") is True and str(a.get("utwor")).endswith("_swieta") and a.get("gra")
                  and z.get(ark["muzyka_arkusz_d"]) is True and ark["muzyka_arkusz_e"] not in z,
                  "miasto gra %s po %.1f s; pliki w tle: %s; arkusz dalszych krain jeszcze niepobierany: %s"
                  % (a.get("utwor"), a.get("czekanie") or 0, len(z), ark["muzyka_arkusz_e"] not in z))

        # --- G2: wersja świąteczna w każdej strefie
        def g2():
            muz('"swieta", true')
            g2, zle = {}, []
            for n in STREFY:
                wersje = {u["swieta"]["nazwa"]: u["swieta"] for u in kat["strefy"][n]["utwory"] if u.get("swieta")}
                muz('"wymus", "%s"' % n)
                cel = kat["strefy"][n]["glosnosc"]
                st = czekaj('st.strefa == "%s" and st.utwor ~= nil and string.sub(st.utwor, -7) == "_swieta" and st.gra and st.wczytany '
                            'and st.glosnosc >= %s' % (n, 0.93 * cel), 14)
                g2[n] = st
                u = wersje.get(st.get("utwor"))
                ok = (u is not None and st.get("gra") and st.get("wczytany") and not st.get("zastepcze") and st.get("id") == adres(u)
                      and u["poczatek"] - 0.3 <= (st.get("pozycja") or -1) <= u["koniec"] + 0.3
                      and abs((st.get("glosnosc") or 0) - cel) <= 0.08)
                if not ok:
                    zle.append("%s: %s" % (n, {k: st.get(k) for k in ("utwor", "gra", "wczytany", "zastepcze", "pozycja", "glosnosc")}))
            WYNIKI["G2"] = g2
            punkt("G2", not zle, "strefy z wersją świąteczną: %d z %d (%s)%s" % (
                len(STREFY) - len(zle), len(STREFY), ", ".join("%s %.1f s" % (n, g2[n].get("czekanie") or 0) for n in STREFY),
                "; źle: %s" % zle if zle else ""))

        # --- G3: konteksty walki
        def g3():
            g3, zle = {}, []
            for k in ("walka", "walka_straznik"):
                u = kat["konteksty"][k]["utwory"][0]["swieta"]
                muz('"wymus_kontekst", "%s"' % k)
                st = czekaj('st.kontekst == "%s" and st.utwor == "%s" and st.gra and st.wczytany and st.glosnosc > 0.3' % (k, u["nazwa"]), 10)
                g3[k] = st
                if not (st.get("kontekst") == k and st.get("utwor") == u["nazwa"] and st.get("gra") and st.get("id") == adres(u)
                        and u["poczatek"] - 0.3 <= (st.get("pozycja") or -1) <= u["koniec"] + 0.3):
                    zle.append("%s: %s" % (k, {x: st.get(x) for x in ("kontekst", "utwor", "gra", "wczytany", "pozycja")}))
            muz('"wymus_kontekst", nil')
            WYNIKI["G3"] = g3
            punkt("G3", not zle, "walka → %s, Strażnik → %s%s" % (g3["walka"].get("utwor"), g3["walka_straznik"].get("utwor"),
                                                                  "; źle: %s" % zle if zle else ""))

        # --- G5: płynna zmiana wersji (suma głośności torów u klienta, próbka co 0,05 s)
        def g5():
            muz('"wymus", "las"')
            cel = kat["strefy"]["las"]["glosnosc"]
            czekaj('st.strefa == "las" and string.sub(st.utwor or "", -7) == "_swieta" and st.glosnosc >= %s' % (0.95 * cel), 10)
            SUMA = ('M:Invoke("swieta", %s) local o, t0 = {}, os.clock() while os.clock() - t0 < 4.2 do local v = 0 '
                    'for _, x in D.MuzykaLokalna:GetChildren() do if x:IsA("Sound") and x.Name ~= "Wczytanie" and x.IsPlaying then v += x.Volume end end '
                    'table.insert(o, math.round(v * 1000) / 1000) task.wait(0.05) end local st = M:Invoke("stan") '
                    'return H:JSONEncode({ min = math.min(table.unpack(o)), max = math.max(table.unpack(o)), n = #o, utwor = st.utwor, '
                    'wczytany = st.wczytany, gra = st.gra })')
            po = js(SUMA % "false")
            znow = js(SUMA % "true")
            WYNIKI["G5"] = {"do_zwyklej": po, "do_swiatecznej": znow, "cel": cel}
            ok5 = (all(0.6 * cel <= x["min"] and x["max"] <= 1.15 * cel and x["gra"] for x in (po, znow))
                   and not po["utwor"].endswith("_swieta") and znow["utwor"].endswith("_swieta"))
            punkt("G5", ok5, "Las (głośność %.2f): do zwykłej suma %.2f–%.2f → %s; do świątecznej suma %.2f–%.2f → %s" % (
                cel, po["min"], po["max"], po["utwor"], znow["min"], znow["max"], znow["utwor"]))

        # --- G4: po wydarzeniu zwykłe utwory w każdej strefie
        def g4():
            muz('"swieta", false')
            g4, zle = {}, []
            for n in STREFY:
                sk = kat["strefy"][n]
                wlasne = [u["nazwa"] for u in sk["utwory"] if u["id"]]
                zast = [u["nazwa"] for u in (sk.get("zastepcze") or {}).get("utwory", []) if u["id"]]
                muz('"wymus", "%s"' % n)
                st = czekaj('st.strefa == "%s" and st.utwor ~= nil and string.sub(st.utwor, -7) ~= "_swieta" and st.gra and st.wczytany '
                            'and not st.zastepcze and st.glosnosc >= 0.4' % n, 10)
                g4[n] = st
                if not (st.get("gra") and st.get("wczytany") and st.get("utwor") in (wlasne if not st.get("zastepcze") else zast)):
                    zle.append("%s: %s" % (n, {k: st.get(k) for k in ("utwor", "gra", "wczytany", "zastepcze")}))
            WYNIKI["G4"] = g4
            punkt("G4", not zle, "%s%s" % (", ".join("%s: %s%s" % (n, g4[n].get("utwor"), " (zastępczy)" if g4[n].get("zastepcze") else "")
                                                     for n in STREFY), "; źle: %s" % zle if zle else ""))

        # --- G6: postać w nowych krainach (wydarzenie wg daty, nic nie wymuszone)
        def g6():
            muz('"swieta", nil', '"wymus", nil')
            miejsca = [("bagno", 1754, -700), ("dzungla", 2174, -700), ("pustynia", 2566, -700), ("gory", 3000, -700),
                       ("gory", 2900, -770), ("gory", 3100, -630)]
            g6, zle, pominiete = [], [], 0
            for n, x, zz in miejsca:
                przenies(x, 14, zz)
                st = czekaj('st.strefa == "%s" and st.gra and st.wczytany and string.sub(st.utwor or "", -7) == "_swieta"' % n, 5)
                poz = js('local c = game:GetService("Players").LocalPlayer.Character local h = c and c:FindFirstChild("HumanoidRootPart") '
                         'return H:JSONEncode(h and { h.Position.X, h.Position.Y, h.Position.Z } or {})')
                na_miejscu = len(poz) == 3 and abs(poz[0] - x) < 60 and abs(poz[2] - zz) < 40
                g6.append({"strefa": n, "cel": [x, zz], "pozycja": poz, "na_miejscu": na_miejscu, "stan": st})
                if not na_miejscu:
                    pominiete += 1      # serwer krainy cofnął postać (zamknięta brama) — wybór utworu sprawdza wtedy G2
                elif not (st.get("strefa") == n and st.get("gra") and str(st.get("utwor")).endswith("_swieta")):
                    zle.append("%s (%d, %d): %s" % (n, x, zz, {k: st.get(k) for k in ("strefa", "utwor", "gra", "wczytany")}))
            WYNIKI["G6"] = g6
            punkt("G6", not zle and pominiete < len(miejsca), "miejsc sprawdzonych %d, cofniętych przez bramy %d%s" % (
                len(miejsca) - pominiete, pominiete, "; źle: %s" % zle if zle else ""))

        # --- G7: prawdziwa walka z tablicy
        def g7():
            s.przy_tablicy()
            s.luau('workspace.TestWalki2:SetAttribute("TestBezSesji", true) return "ok"', "Server")
            muz('"wymus", "las"')
            czekaj('st.strefa == "las" and st.gra', 5)
            s.steruj('"zamknij"')
            s.steruj('"start", { klasa = "wojownik", przeciwnik = "cierniowy_wilk", poziom = "5" }, { tempo = 2 }')
            w_walce = czekaj('st.walkaFaza == "odtwarzanie" and st.kontekst == "walka" and st.gra and st.glosnosc > 0.3', 20)
            s.czekaj(("wynik",), 40)
            s.steruj('"zamknij"')
            po = czekaj('st.kontekst == nil and not st.walka and st.gra and st.glosnosc > 0.3', 8)
            s.luau('workspace.TestWalki2:SetAttribute("TestBezSesji", nil) return "ok"', "Server")
            WYNIKI["G7"] = {"walka": w_walce, "po": po}
            punkt("G7", w_walce.get("utwor") == kat["konteksty"]["walka"]["utwory"][0]["swieta"]["nazwa"]
                  and w_walce.get("kontekst") == "walka" and po.get("kontekst") is None and str(po.get("utwor")).startswith("muzyka_05_las")
                  and str(po.get("utwor")).endswith("_swieta") and (po.get("bledy") or 0) == 0,
                  "w walce: %s (kontekst %s); po walce: %s; błędów skryptu %s" % (
                      w_walce.get("utwor"), w_walce.get("kontekst"), po.get("utwor"), po.get("bledy")))
            muz('"wymus", nil', '"swieta", nil')

        # --- G8: konsola
        def g8():
            kons = s.call("get_console_output", {}, timeout=60)["text"]
            imie = s.luau('return game:GetService("Players"):GetPlayers()[1].Name', "Server").strip()
            idy = [str(a["id"]) for a in kat["arkusze"].values() if a["id"]]
            linie = [x.strip()[:240].replace(imie, "<gracz>") for x in kons.splitlines()
                     if "DzwiekGra" in x or any(i in x for i in idy)]
            bledy = [x for x in linie if "rror" in x or "błąd" in x.lower() or "ailed" in x]
            WYNIKI["G8"] = linie[-40:]
            punkt("G8", not bledy, "wierszy o muzyce %d, błędów %d %s" % (len(linie), len(bledy), bledy[:3]))

        for kod, f in (("G1", g1), ("G2", g2), ("G3", g3), ("G5", g5), ("G4", g4), ("G6", g6), ("G7", g7), ("G8", g8)):
            if robic(kod):
                f()
    WYNIKI["lista"] = LISTA
    with open(os.path.join(wyj, "wyniki_swieta.json"), "w", encoding="utf-8") as f:
        json.dump(WYNIKI, f, ensure_ascii=False, indent=1)
    print("\nLISTA KONTROLNA:")
    for x in LISTA:
        print("  %s %-4s %s" % x)
    sys.exit(1 if any(x[1] == "BŁĄD" for x in LISTA) else 0)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
