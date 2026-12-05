# -*- coding: utf-8 -*-
"""Próba Play pilota dobić broniami Unique (src/client/DobiciaUniqueClient.client.luau, propozycja D-234).

Jedna sesja Play ze znacznikiem próby (zapis gracza wyłączony), tryb TestBohater. Punkty:
  D1 podgląd bez walki: Pokaz:Fire("unique_smok", punkt) — efekt się odgrywa, bryły powstają i same znikają
  D2 walka Wojownika z Mieczem Gromu (unique_smok) ze Slime'em: przy wygranej dobicie odgrywa się raz, w chwili ciosu
     kończącego (tau ≈ tPokonany − 0,38 s); przy przegranej wcale
  D3 walka zwykłą bronią: dobicie się nie odgrywa
  D4 konsola bez błędów skryptu

    python -B swiat/postacie/dobicia_unique_proba_play.py --studio <id>
Wynik: swiat/postacie/wynik/dobicia_unique/wynik.json. Kod 0 = wszystko OK, 1 = błąd.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2", "testy"))
from sesja_play import SesjaPlay, log  # noqa: E402
import proba_kotow_play as PK  # noqa: E402

LICZNIKI = r'''
local H = game:GetService("HttpService")
local f = workspace:FindFirstChild("DobiciaUnique")
if not f then return H:JSONEncode({ brak = true }) end
return H:JSONEncode({ odegrane = f:GetAttribute("Odegrane"), bron = f:GetAttribute("OstatniaBron"), tau = f:GetAttribute("OstatnieTau"),
	szczyt = f:GetAttribute("SzczytBryl"), bryl = #f:GetChildren() - 1 })
'''

POKAZ = r'''
local H = game:GetService("HttpService")
local f = workspace:WaitForChild("DobiciaUnique", 20)
if not f then return H:JSONEncode({ brak = true }) end
local hrp = game:GetService("Players").LocalPlayer.Character.HumanoidRootPart
local punkt = (hrp.CFrame * CFrame.new(0, -3, -14)).Position
local przed = f:GetAttribute("Odegrane")
f.Pokaz:Fire("unique_smok", punkt)
local szczyt, t0 = 0, os.clock()
while os.clock() - t0 < 1.0 do
	szczyt = math.max(szczyt, #f:GetChildren() - 1)
	task.wait()
end
task.wait(2.6)
return H:JSONEncode({ przed = przed, po = f:GetAttribute("Odegrane"), szczyt = szczyt, zostalo = #f:GetChildren() - 1 })
'''


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    a = ap.parse_args()
    wyj = os.path.join(TU, "wynik", "dobicia_unique")
    os.makedirs(wyj, exist_ok=True)
    wynik = {"czas": time.strftime("%Y-%m-%d %H:%M:%S"), "punkty": {}}

    def punkt(kod, ok, opis, dane=None):
        wynik["punkty"][kod] = {"ok": ok, "opis": opis, "dane": dane}
        with open(os.path.join(wyj, "wynik.json"), "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)
        log("%-3s %s  %s" % (kod, {True: "OK", False: "BŁĄD", None: "?"}[ok], opis))

    with SesjaPlay(a.studio, timeout=240) as sp:
        js = lambda kod, dm="Client", t=200: json.loads(sp.luau(kod, dm, timeout=t))  # noqa: E731
        sp.luau(PK.KP + 'k:SetAttribute("TestBohater", true) k:SetAttribute("TestBezSesji", true) return "ok"', "Server")
        js(PK.KP + 'local t0 = os.clock() while os.clock() - t0 < 40 and not k:GetAttribute("SerwerGotowy") do task.wait(0.5) end '
           'return H:JSONEncode({ serwer = k:GetAttribute("SerwerGotowy") })', "Server", 60)
        rasa0 = sp.luau(PK.GRACZ + 'return tostring(g:GetAttribute("Race"))', "Server").strip()
        if rasa0 in ("nil", ""):
            sp.luau(PK.GRACZ + 'g:SetAttribute("Race", "Human") return "ok"', "Server")
        sp.luau(PK.KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("bohater", "wojownik", "auto"))')
        time.sleep(3.5)

        d1 = js(POKAZ, "Client", 60)
        punkt("D1", bool(not d1.get("brak") and d1.get("po") == (d1.get("przed") or 0) + 1 and d1.get("szczyt", 0) >= 15
                         and d1.get("zostalo") == 0),
              "podgląd bez walki: odegrane %s→%s, najwięcej brył naraz %s, po 3,6 s zostało %s" % (
                  d1.get("przed"), d1.get("po"), d1.get("szczyt"), d1.get("zostalo")), d1)

        fps = js('local n = 0 local c = game:GetService("RunService").RenderStepped:Connect(function() n += 1 end) '
                 'task.wait(2) c:Disconnect() return tostring(n / 2)')
        pchaj = float(fps) < 1.0

        def walka(bron):
            """Walka ze Slime'em; zwraca (liczniki przed, po, wynik próbnika, stan walki tuż po starcie) albo None."""
            sp.luau('game:GetService("Players").LocalPlayer:SetAttribute("StrojProba_wojownik", %s) return "ok"' % (
                '"%s"' % bron if bron else "nil"), "Client")
            time.sleep(1.5)
            for _ in range(4):
                cel = js(PK.KP + PK.J + 'for _, c in k.Stan:GetChildren() do if c:GetAttribute("Gatunek") == "lesny_slime" '
                         'and c:GetAttribute("Stan") ~= "zajety" then return H:JSONEncode({ id = c.Name, p = J(c:GetAttribute("Pozycja")) }) end end '
                         'return H:JSONEncode({})', "Server")
                if not cel:
                    time.sleep(3)
                    continue
                p = cel["p"]
                sp.luau(PK.GRACZ + 'local hrp = g.Character.HumanoidRootPart local p = Vector3.new(%f, %f, %f) '
                        'hrp.Parent:PivotTo(CFrame.lookAt(p, p + Vector3.new(1, 0, 0))) hrp.AssemblyLinearVelocity = Vector3.zero '
                        'return "ok"' % (p[0] - 4, p[1] + 3.2, p[2]), "Server")
                time.sleep(0.8)
                sp.luau(PK.KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("walcz", "%s"))' % cel["id"])
                time.sleep(2.0)
                trwa = js('return game:GetService("HttpService"):JSONEncode(workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("stan"))')
                if trwa.get("faza") in ("prosba", "odtwarzanie"):
                    przed = js(LICZNIKI)
                    w = js(PK.PROBNIK.replace("__KLUCZ__", "wojownik").replace("__PCHAJ__", "true" if pchaj else "false"), "Client", 240)
                    stan = js('return game:GetService("HttpService"):JSONEncode(workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("stan"))')
                    time.sleep(1.0)
                    po = js(LICZNIKI)
                    try:
                        sp.luau('workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("zamknij") return "ok"')
                    except Exception:  # noqa: BLE001
                        pass
                    time.sleep(3)
                    return przed, po, w, stan
                time.sleep(4)
            return None

        try:
            r = walka("unique_smok")
            if not r:
                punkt("D2", False, "walka z Mieczem Gromu nie ruszyła")
            else:
                przed, po, w, stan = r
                ile = (po.get("odegrane") or 0) - (przed.get("odegrane") or 0)
                wygrana = stan.get("zwyciezca") == "gracz"
                thit = (stan.get("tPokonany") or 0) - 0.38
                if wygrana:
                    ok = ile == 1 and po.get("bron") == "unique_smok" and po.get("tau") is not None and -0.01 <= po["tau"] - thit <= 0.25
                else:
                    ok = ile == 0
                punkt("D2", bool(ok and w.get("koniecFazy")),
                      "walka z Mieczem Gromu: zwycięzca %s, dobić %s, broń %s, chwila dobicia tau %s przy ciosie kończącym %s, "
                      "koniec fazy %s, broń aktora %s" % (stan.get("zwyciezca"), ile, po.get("bron"), po.get("tau"),
                                                         round(thit, 2), w.get("koniecFazy"), [g for g in (w.get("grupy") or {}) if g.startswith("Bron_")]),
                      {"przed": przed, "po": po, "stan": {k: stan.get(k) for k in ("faza", "tau", "tPokonany", "zwyciezca", "pokonany")}})
            r = walka(None)
            if not r:
                punkt("D3", False, "walka zwykłą bronią nie ruszyła")
            else:
                przed, po, w, stan = r
                ile = (po.get("odegrane") or 0) - (przed.get("odegrane") or 0)
                punkt("D3", bool(ile == 0 and w.get("koniecFazy")), "walka zwykłą bronią: zwycięzca %s, dobić %s, koniec fazy %s" % (
                    stan.get("zwyciezca"), ile, w.get("koniecFazy")), {"przed": przed, "po": po})
        except Exception as e:  # noqa: BLE001
            punkt("D2", False, "wyjątek %s" % str(e)[:300])
        sp.luau('game:GetService("Players").LocalPlayer:SetAttribute("StrojProba_wojownik", nil) return "ok"', "Client")
        if rasa0 in ("nil", ""):
            sp.luau(PK.GRACZ + 'g:SetAttribute("Race", nil) return "ok"', "Server")
        kon = sp.konsola()
        tekst = kon if isinstance(kon, str) else json.dumps(kon, ensure_ascii=False)
        linie = [x for x in tekst.replace("\\n", "\n").split("\n") if "DobiciaUnique" in x]
        punkt("D4", not linie, "konsola: %d linii o DobiciaUnique%s" % (len(linie), (" — " + " | ".join(linie[:4])[:600]) if linie else ""), linie[:20])
    zle = [k for k, v in wynik["punkty"].items() if v["ok"] is False]
    log("KONIEC:", "wszystko OK" if not zle else "błędy: %s" % zle)
    return 0 if not zle else 1


if __name__ == "__main__":
    sys.exit(main())
