#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: efekty broni legend i Unique (swiat/efekty_broni) — jedna sesja, znacznik próby (prawdziwy zapis
gracza nietknięty, jak proba_broni_play.py z swiat/test_walki2/testy, z którego bierzemy próbnik walki).

    python -B swiat/efekty_broni/testy/proba_play.py [--bron unique_arcykot] [--klasa mag] [--studio <id>]

E1  akcesorium w ReplicatedStorage/BronieKlas: tag EfektyBroni, atrybuty, części Swiec_ (Neon), części ruchu ze spawem
    RuchEfektu, zaczepy Efekt_*
E2  świat: gracz z bronią od kowala (atrybut StrojProba_<klasa>, broń wyjęta) — kot w świecie trzyma broń, klient
    efektów ją widzi (własna), planety i galaktyka się obracają (kąt rośnie, część zmienia położenie), obwódka włączona,
    po schowaniu broni efekty gasną
E3  walka w Lesie (Leśny Slime): ta sama broń w łapie aktora gracza (grupa Bron_<id>), klient efektów widzi drugą
    broń (własną — WlascicielId), smuga zamachu włączyła się co najmniej raz, walka doszła do końca
E4  zrzut ekranu z broni w świecie (do raportu) — <wyj>/swiat.png
E5  konsola bez błędów klienta efektów i pakietów walki
Wynik: <wyj>/wynik.json (domyślnie swiat/efekty_broni/testy/wynik_play). Kod 0 = OK, 1 = błąd, 2 = brak warunków.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TU)))
TESTY_WALKI = os.path.join(REPO, "swiat", "test_walki2", "testy")
sys.path.insert(0, TESTY_WALKI)
from sesja_play import SesjaPlay, log, StudioMCP, wybierz_studio  # noqa: E402
import proba_kotow_play as PK  # noqa: E402
import proba_broni_play as PB  # noqa: E402  (tylko próbnik walki — PB.PROBNIK)

KLASY = {"mag": "Mage", "wojownik": "Warrior", "zwiadowca": "Scout"}
EF = 'local E = workspace:FindFirstChild("EfektyBroni") local H = game:GetService("HttpService") '

AKCESORIUM = r'''
local H = game:GetService("HttpService")
local a = game:GetService("ReplicatedStorage"):FindFirstChild("BronieKlas")
a = a and a:FindFirstChild("__ID__")
local h = a and a:FindFirstChild("Handle")
if not h then return H:JSONEncode({ brak = true }) end
local w = { tag = h:HasTag("EfektyBroni"), rzadkosc = h:GetAttribute("Rzadkosc"), efekty = h:GetAttribute("Efekty"),
	kolor = typeof(h:GetAttribute("KolorEfektu")) == "Color3", swiec = {}, ruch = {}, zaczepy = {} }
for _, c in h:GetChildren() do
	if c:IsA("BasePart") then
		if string.sub(c.Name, 1, 6) == "Swiec_" then
			table.insert(w.swiec, c.Name .. ":" .. c.Material.Name)
		end
		local r = c:FindFirstChild("RuchEfektu")
		if r and r:IsA("Weld") and r.Part0 == h then
			table.insert(w.ruch, c.Name)
		end
	elseif c:IsA("Attachment") and string.sub(c.Name, 1, 6) == "Efekt_" then
		table.insert(w.zaczepy, c.Name)
	end
end
return H:JSONEncode(w)
'''

# świat: broń w kocie gracza (lokalny model kota), stan klienta efektów, ruch planety w czasie
SWIAT = EF + r'''
local gracz = game:GetService("Players").LocalPlayer
local t0 = os.clock()
local uchwyt
while os.clock() - t0 < 15 and not uchwyt do
	for _, d in workspace:GetDescendants() do
		if d:IsA("BasePart") and d:HasTag("EfektyBroni") and not d:FindFirstAncestor("TestWalki2") then
			uchwyt = d
			break
		end
	end
	if not uchwyt then task.wait(0.5) end
end
if not uchwyt then return H:JSONEncode({ brak = "nie ma broni z tagiem w Workspace" }) end
task.wait(1)
local planeta = uchwyt:FindFirstChild("Orbita_1")
local p1 = planeta and uchwyt.CFrame:PointToObjectSpace(planeta.Position)
local s1 = E.Sygnaly.SterowanieKlienta:Invoke("stan")
task.wait(1.5)
local p2 = planeta and uchwyt.CFrame:PointToObjectSpace(planeta.Position)
local s2 = E.Sygnaly.SterowanieKlienta:Invoke("stan")
local em, sm = 0, 0
for _, d in uchwyt:GetDescendants() do
	if d:IsA("ParticleEmitter") then em += 1 end
	if d:IsA("Trail") then sm += 1 end
end
local kot, wl = uchwyt.Parent, nil
while kot and kot ~= workspace do
	wl = kot:GetAttribute("WlascicielId")
	if wl ~= nil then break end
	kot = kot.Parent
end
return H:JSONEncode({ sciezka = uchwyt:GetFullName(), kot = kot and kot.Name, wlasciciel = wl,
	ja = gracz.UserId, ruchPlanety = (p1 and p2) and (p2 - p1).Magnitude or -1, emitery = em, smugi = sm,
	stan1 = s1, stan2 = s2, przezroczystosc = uchwyt.Transparency })
'''


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--bron", default="unique_arcykot")
    ap.add_argument("--klasa", default="mag", choices=sorted(KLASY))
    ap.add_argument("--wyj", default=os.path.join(TU, "wynik_play"))
    a = ap.parse_args()
    os.makedirs(a.wyj, exist_ok=True)
    wynik = {"czas": time.strftime("%Y-%m-%d %H:%M:%S"), "bron": a.bron, "klasa": a.klasa, "punkty": {}}
    sciezka = os.path.join(a.wyj, "wynik.json")

    def zapisz():
        with open(sciezka, "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)

    def punkt(kod, ok, opis, dane=None):
        wynik["punkty"][kod] = {"ok": ok, "opis": opis, "dane": dane}
        zapisz()
        log("%-3s %s  %s" % (kod, {True: "OK", False: "BŁĄD", None: "?"}[ok], opis))

    with StudioMCP(timeout=60) as s:
        sid = wybierz_studio(s, a.studio)
        for i in range(7):
            st = s.call("get_studio_state", {"studio_id": sid})["text"]
            if "Current Studio Mode: Edit" in st:
                break
            log("Studio nie w Edit (ktoś gra?) — czekam 2 min (%d/6)" % (i + 1))
            if i == 6:
                wynik["przerwane"] = "Studio nie wróciło do Edit w 12 min"
                zapisz()
                return 2
            time.sleep(120)
        acc = json.loads(s.call("execute_luau", {"code": AKCESORIUM.replace("__ID__", a.bron), "datamodel_type": "Edit",
                                                 "studio_id": sid})["text"])
    ok = (not acc.get("brak") and acc["tag"] and acc["rzadkosc"] in ("unique", "legendary") and acc["kolor"]
          and acc["swiec"] and all(x.endswith(":Neon") for x in acc["swiec"])
          and set(acc["zaczepy"]) >= {"Efekt_Iskry", "Efekt_Orbita", "Efekt_Smuga0", "Efekt_Smuga1"})
    punkt("E1", bool(ok), "akcesorium %s: tag %s, rzadkość %s, Swiec_ %s, ruch %s, zaczepy %s" % (
        a.bron, acc.get("tag"), acc.get("rzadkosc"), acc.get("swiec"), acc.get("ruch"), sorted(acc.get("zaczepy", []))), acc)

    KP, J, GRACZ = PK.KP, PK.J, PK.GRACZ
    atr = "StrojProba_" + a.klasa
    with SesjaPlay(a.studio, timeout=240) as sp:
        js = lambda kod, dm="Client", t=200: json.loads(sp.luau(kod, dm, timeout=t))  # noqa: E731
        fps = js('local n = 0 local c = game:GetService("RunService").RenderStepped:Connect(function() n += 1 end) '
                 'task.wait(2) c:Disconnect() return tostring(n / 2)')
        pchaj = float(fps) < 1.0
        wynik["fps"] = fps
        stare = js(GRACZ + 'return game:GetService("HttpService"):JSONEncode({ s = g:GetAttribute("%s"), '
                   'c = g:GetAttribute("Class"), r = g:GetAttribute("Race"), b = g:GetAttribute("BronWyjeta") })' % atr,
                   "Server")
        wynik["atrybuty_przed"] = stare
        # ---- E2 świat
        try:
            # kowal po zmianie klasy publikuje stan i zdejmuje ze stroju przedmioty, których gracz nie ma w swoim
            # katalogu (Unique tam nie ma) — dlatego broń zakładamy dopiero po tym, jak kowal skończy
            sp.luau(GRACZ + 'g:SetAttribute("Class", "%s") if g:GetAttribute("Race") == nil then g:SetAttribute("Race", "Human") end '
                    'return "ok"' % KLASY[a.klasa], "Server")
            time.sleep(3)
            # Unique nie ma w katalogu kowala (pula wspólna, kuźnia wyłączona) — serwer kowala zdjąłby ją ze stroju;
            # podgląd: atrybut stroju ustawiony u KLIENTA (nie idzie do serwera, świat i walka czytają go u klienta)
            sp.luau(GRACZ + 'g:SetAttribute("BronWyjeta", true) return "ok"', "Server")
            sp.luau('game:GetService("Players").LocalPlayer:SetAttribute("%s", "%s") return "ok"' % (atr, a.bron), "Client")
            time.sleep(3)
            wynik["atrybut_swiat"] = sp.luau('return tostring(game:GetService("Players").LocalPlayer:GetAttribute("%s"))'
                                            % atr, "Client")
            w = js(SWIAT, "Client", 60)
            if w.get("brak"):
                punkt("E2", False, "świat: %s" % w["brak"], w)
            else:
                b1 = [x for x in (w["stan1"] or {}).get("bronie", []) if not x.get("model", "").startswith("gracz")]
                moja = [x for x in w["stan2"]["bronie"] if x.get("wlasna")]
                ok = (w["ruchPlanety"] > 0.02 and w["emitery"] >= 3 and w["smugi"] == 1 and moja
                      and moja[0]["ruch"] >= 1 and moja[0]["swiec"] >= 1 and moja[0]["pryzmat"]
                      and w.get("wlasciciel") == w["ja"])
                punkt("E2", bool(ok), "świat: broń w %s (kot %s, WlascicielId = gracz: %s); planeta przesunęła się o %.3f "
                      "studa w 1,5 s; emiterów %d, smug %d; własna broń: %s" % (
                          w["sciezka"], w.get("kot"), w.get("wlasciciel") == w["ja"], w["ruchPlanety"], w["emitery"],
                          w["smugi"], moja[0] if moja else None), w)
                try:
                    img = sp.zrzut()
                    img.save(os.path.join(a.wyj, "swiat.png"))
                    punkt("E4", True, "zrzut świata: %s" % os.path.relpath(os.path.join(a.wyj, "swiat.png"), REPO))
                except Exception as e:  # noqa: BLE001
                    punkt("E4", None, "zrzut nieudany: %s" % str(e)[:200])
                # broń schowana → efekty gasną
                sp.luau(GRACZ + 'g:SetAttribute("BronWyjeta", false) return "ok"', "Server")
                time.sleep(1.5)
                sch = js(EF + 'return H:JSONEncode(E.Sygnaly.SterowanieKlienta:Invoke("stan"))', "Client", 30)
                ukr = [x for x in sch["bronie"] if x.get("wlasna")]
                wynik["schowana"] = sch
                if not (ukr and ukr[0].get("ukryta")):
                    punkt("E2", False, wynik["punkty"]["E2"]["opis"] + "; po schowaniu efekty NIE zgasły", sch)
                sp.luau(GRACZ + 'g:SetAttribute("BronWyjeta", true) return "ok"', "Server")
        except Exception as e:  # noqa: BLE001
            punkt("E2", False, "świat: wyjątek %s" % str(e)[:300])
        # ---- E3 walka
        try:
            sp.luau(KP + 'k:SetAttribute("TestBohater", true) k:SetAttribute("TestBezSesji", true) return "ok"', "Server")
            js(KP + 'local t0 = os.clock() while os.clock() - t0 < 40 and not k:GetAttribute("SerwerGotowy") do task.wait(0.5) end '
               'return H:JSONEncode({ serwer = k:GetAttribute("SerwerGotowy") })', "Server", 60)
            sp.luau(GRACZ + 'g:SetAttribute("Race", "Human") return "ok"', "Server")
            sp.luau(KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("bohater", "%s", "auto"))' % a.klasa)
            time.sleep(3.5)
            sp.luau('game:GetService("Players").LocalPlayer:SetAttribute("%s", "%s") return "ok"' % (atr, a.bron), "Client")
            time.sleep(1.5)
            wynik["atrybut_walka"] = sp.luau('return tostring(game:GetService("Players").LocalPlayer:GetAttribute("%s"))'
                                            % atr, "Client")
            start, proby = False, []
            for _ in range(4):
                cel = js(KP + J + 'for _, c in k.Stan:GetChildren() do if c:GetAttribute("Gatunek") == "lesny_slime" '
                         'and c:GetAttribute("Stan") ~= "zajety" then return H:JSONEncode({ id = c.Name, p = J(c:GetAttribute("Pozycja")) }) end end '
                         'return H:JSONEncode({})', "Server")
                if not cel:
                    proby.append("brak slime'a")
                    time.sleep(3)
                    continue
                p = cel["p"]
                sp.luau(GRACZ + 'local hrp = g.Character.HumanoidRootPart local p = Vector3.new(%f, %f, %f) '
                        'hrp.Parent:PivotTo(CFrame.lookAt(p, p + Vector3.new(1, 0, 0))) hrp.AssemblyLinearVelocity = Vector3.zero '
                        'return "ok"' % (p[0] - 4, p[1] + 3.2, p[2]), "Server")
                time.sleep(0.8)
                r = sp.luau(KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("walcz", "%s"))' % cel["id"])
                time.sleep(2.0)
                trwa = js('return game:GetService("HttpService"):JSONEncode(workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("stan"))')
                proby.append({"id": cel["id"], "walcz": r, "faza": trwa.get("faza")})
                if trwa.get("faza") in ("prosba", "odtwarzanie"):
                    start = True
                    break
                time.sleep(4)
            if not start:
                punkt("E3", False, "walka nie ruszyła: %s" % proby, proby)
            else:
                przed = js(EF + 'return H:JSONEncode(E.Sygnaly.SterowanieKlienta:Invoke("stan"))', "Client", 30)
                w = js(PB.PROBNIK.replace("__KLUCZ__", a.klasa).replace("__PCHAJ__", "true" if pchaj else "false"),
                       "Client", 240)
                po = js(EF + 'return H:JSONEncode(E.Sygnaly.SterowanieKlienta:Invoke("stan"))', "Client", 30)
                grupy = w.get("grupy") or {}
                bronie = [n for n in grupy if n.startswith("Bron_")]
                walki = [x for x in przed["bronie"] if x.get("model", "").startswith(a.klasa)] or \
                    [x for x in przed["bronie"] if x.get("wlasna") and x not in [y for y in przed["bronie"] if y.get("model") == ""]]
                zdjete = po["licz"].get("zdjete") or []
                ok = (bronie == ["Bron_" + a.bron] and po["licz"]["broniMax"] >= 2 and po["licz"]["zamachy"] >= 1
                      and w.get("koniecFazy"))
                punkt("E3", bool(ok), "walka: grupy broni %s; klient efektów: najwięcej broni naraz %d, zamachów ze smugą %d, "
                      "krytyków %d; bronie w walce przed startem %s; zdjęte po walce %s; koniec fazy %s" % (
                          bronie, po["licz"]["broniMax"], po["licz"]["zamachy"], po["licz"]["krytyki"],
                          [(x.get("model"), x.get("wlasna")) for x in przed["bronie"]], zdjete, w.get("koniecFazy")),
                      {"przed": przed, "po": po, "probnik": {k: v for k, v in w.items() if k not in ("katy", "odBroni")},
                       "proby": proby, "walki": walki})
        except Exception as e:  # noqa: BLE001
            punkt("E3", False, "walka: wyjątek %s" % str(e)[:300])
        try:
            sp.luau('workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("zamknij") return "ok"')
        except Exception:  # noqa: BLE001
            pass

        def lua(v):
            return '"%s"' % v if isinstance(v, str) else ("true" if v is True else ("false" if v is False else "nil"))
        sp.luau(GRACZ + 'g:SetAttribute("%s", %s) g:SetAttribute("Class", %s) g:SetAttribute("Race", %s) '
                'g:SetAttribute("BronWyjeta", %s) return "ok"' % (atr, lua(stare.get("s")), lua(stare.get("c")),
                                                                   lua(stare.get("r")), lua(stare.get("b"))), "Server")
        sp.luau(KP + 'k:SetAttribute("TestBezSesji", nil) return "ok"', "Server")
        kons = sp.konsola()
        nasze = [x for x in kons.splitlines() if any(t in x for t in ("EfektyBroni", "KlientEfektowBroni", "TestWalki2",
                                                                       "Aktorzy", "Odtwarzacz", "StrojeProba",
                                                                       "KotRasySwiat"))
                 and any(t in x.lower() for t in ("error", "błąd", "blad", "warn", "stack", "nil"))]
        wynik["konsola_ogon"] = kons.splitlines()[-60:]
        punkt("E5", not nasze, "konsola: %d wierszy z naszych pakietów z błędem/ostrzeżeniem%s" % (
            len(nasze), (": %s" % nasze[:6]) if nasze else ""), nasze[:30])
    wynik["edit_po"] = getattr(sp, "edit_po", None)
    zapisz()
    zle = [k for k, v in wynik["punkty"].items() if v["ok"] is False]
    log("WYNIK:", "OK" if not zle else "błędy w %s" % zle, "| Studio w Edit po próbie:", wynik["edit_po"])
    return 0 if not zle else 1


if __name__ == "__main__":
    sys.exit(main())
