#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: koty klas w walce (D-207, etap 2, 1.12.2026) — Wojownik i Zwiadowca walczą jako koty w Lesie.

    python -B swiat/test_walki2/testy/proba_kotow_play.py [--studio <id>] [--wyj <folder>] [--bez-walk]

Studio w trybie Edit (gdy Play uruchomił ktoś inny — skrypt czeka co 2 min, najwyżej 12 min, i nie zatrzymuje cudzego
Play). Play włącza i zatrzymuje SesjaPlay przez tools/studio_mcp.py (znacznik próby: prawdziwy zapis gracza nietknięty).
Okno Studio może być zminimalizowane i nie rysować — wszystko sprawdzamy DANYMI z gry, nie obrazem:
  K1 klient walki gotowy, widok rysuje (klatki RenderStepped w 2 s; 0 = scena walki pchana haczykiem „przewin”)
  K2–K5 walka w Lesie (LasPasGra, haczyki SterowanieKlienta "bohater" / "walcz", tryb TestBohater) z Leśnym Slime'em:
       Wojownik/Human, Zwiadowca/Human, Wojownik/Elf, Zwiadowca/DarkElf — aktor gracza jest KOTEM (kości Tail, uszy,
       StaffPivot; atrybut Rasa i bryły rasy), broń w łapie (grupa broni przyspawana do StaffPivot, blisko RightHand),
       klipy grają (dziennik ZagraneKlipy aktora: nazwy, długości; staw prawego ramienia się rusza), walka kończy się
       wynikiem (faza „wynik”, OstatniWynik klienta = wynik serwera), bez niezgodności many i pasków, bez błędów obsługi
  K6 wszystkie klipy obu kotów zagrane ręcznie (Aktorzy.nowy, opcja reczny): długość z tabeli aktorów, kości się ruszają
  K7 konsola bez błędów naszych pakietów
Wynik: <wyj>/wynik.json (zapisywany po każdym punkcie). Kod 0 = wszystko OK, 1 = błąd, 2 = brak warunków.
"""
import argparse
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TU)
from sesja_play import SesjaPlay, log, StudioMCP, wybierz_studio  # noqa: E402

KP = 'local k = workspace:FindFirstChild("LasPasGra") local H = game:GetService("HttpService") '
J = ('local function J(v) local t = typeof(v) if t == "Vector3" then return { v.X, v.Y, v.Z } '
     'elseif t == "table" then local o = {} if #v > 0 then for i, b in ipairs(v) do o[i] = J(b) end '
     'else for a, b in v do o[tostring(a)] = J(b) end end return o '
     'elseif t == "number" and (v ~= v or v == math.huge or v == -math.huge) then return tostring(v) '
     'elseif t == "Instance" then return v:GetFullName() end return v end ')
GRACZ = 'local g = game:GetService("Players"):GetPlayers()[1] '
WALKI = (("wojownik", "Human"), ("zwiadowca", "Human"), ("wojownik", "Elf"), ("zwiadowca", "DarkElf"))
BRON = {"wojownik": "Weapon_Warrior_Kot", "zwiadowca": "Weapon_Scout_Kot"}

# Próbnik walki u klienta: czeka na aktora gracza, opisuje go i śledzi walkę do wyniku. Gdy widok nie rysuje
# (__PCHAJ__ = true), czas sceny pcha haczyk „przewin” (te same kroki sceny co w klatce: klipy, ciosy, wynik).
PROBNIK = r'''
local H = game:GetService("HttpService")
local RS = game:GetService("RunService")
local klucz, pchaj = "__KLUCZ__", __PCHAJ__
local ster = workspace.TestWalki2.Sygnaly.Sterowanie
local t0 = os.clock()
local model
while os.clock() - t0 < 30 and not model do
	for _, d in workspace:GetDescendants() do
		if d:IsA("Model") and d.Name == klucz .. "_lokalny" and d:GetAttribute("Lokalny") then model = d break end
	end
	if not model then
		if pchaj then pcall(function() ster:Invoke("przewin", 0.2) end) end
		task.wait(0.2)
	end
end
local w = { szukanie = os.clock() - t0 }
if not model then w.brak = true w.stan = ster:Invoke("stan") return H:JSONEncode(w) end
w.model = model:GetFullName()
w.rasa = model:GetAttribute("Rasa")
w.rasaBryly = model:GetAttribute("RasaBryly")
w.bronKowala = model:GetAttribute("BronKowala")
w.kosci, w.grupy = {}, {}
for _, c in model:GetChildren() do
	if c:IsA("BasePart") and c:FindFirstChildOfClass("Motor6D") then table.insert(w.kosci, c.Name) end
	if c:IsA("Model") then
		local n, doKosci = 0, {}
		for _, p in c:GetDescendants() do
			if p:IsA("BasePart") then
				n += 1
				for _, s in p:GetChildren() do
					if s:IsA("JointInstance") and not s:IsA("Motor6D") and s.Part0 and s.Part0 ~= p then doKosci[s.Part0.Name] = true end
				end
			end
		end
		local kk = {}
		for x in doKosci do table.insert(kk, x) end
		w.grupy[c.Name] = { bryly = n, spaw = kk }
	end
end
local widoczne = 0
for _, d in model:GetDescendants() do if d:IsA("BasePart") and d.Transparency < 1 then widoczne += 1 end end
w.widoczne = widoczne
local bron
for n, _ in w.grupy do if n:sub(1, 13) == "BronStartowa_" or n:sub(1, 5) == "Bron_" then bron = model:FindFirstChild(n) end end
local ramie = model:FindFirstChild("RightUpperArm") and model.RightUpperArm:FindFirstChildOfClass("Motor6D")
local dlon = model:FindFirstChild("RightHand")
local katy, odBroni, fazy, umiejetnosci, n = {}, {}, {}, {}, 0
local ostatnia, stan = nil, nil
local zagrane = ""
local wynikFaza = false
while os.clock() - t0 < 170 do
	if pchaj then pcall(function() ster:Invoke("przewin", 0.25) end) end
	stan = ster:Invoke("stan")
	if stan.faza ~= ostatnia then table.insert(fazy, stan.faza) ostatnia = stan.faza end
	if stan.umiejetnosc and stan.umiejetnosc ~= "" and stan.kto == "gracz" then umiejetnosci[stan.umiejetnosc] = true end
	if model.Parent then
		zagrane = model:GetAttribute("ZagraneKlipy") or zagrane
		if ramie then
			local _, kat = ramie.Transform:ToAxisAngle()
			table.insert(katy, math.floor(math.deg(kat) * 10) / 10)
		end
		if bron and dlon then
			local najbl = math.huge
			for _, p in bron:GetDescendants() do
				if p:IsA("BasePart") then
					-- do najbliższego miejsca pudełka części (broń z jednej siatki ma środek daleko od chwytu)
					local q, h = p.CFrame:PointToObjectSpace(dlon.Position), p.Size / 2
					local naj = Vector3.new(math.clamp(q.X, -h.X, h.X), math.clamp(q.Y, -h.Y, h.Y), math.clamp(q.Z, -h.Z, h.Z))
					najbl = math.min(najbl, (q - naj).Magnitude)
				end
			end
			table.insert(odBroni, math.floor(najbl * 100) / 100)
		end
	end
	n += 1
	if stan.faza == "wynik" or stan.faza == "koniec" or stan.faza == "brak" then wynikFaza = true break end
	if not pchaj then task.wait(0.25) end
end
w.fazy, w.probek, w.czas = fazy, n, os.clock() - t0
w.zagrane = zagrane
w.katy = katy
w.odBroni = odBroni
local u = {}
for x in umiejetnosci do table.insert(u, x) end
w.umiejetnosciGracza = u
w.koniecFazy = wynikFaza
w.stan = { faza = stan.faza, zwyciezca = stan.zwyciezca, pokonany = stan.pokonany, zdarzen = stan.zdarzen }
local kp = workspace:FindFirstChild("LasPasGra")
w.klient = { wynik = kp and kp:GetAttribute("OstatniWynik"), many = kp and kp:GetAttribute("OstatniaNiezgodnoscMany"),
	paski = kp and kp:GetAttribute("OstatniaNiezgodnoscPaskow"), bledy = kp and kp:GetAttribute("OstatnieBledyObslugi") }
return H:JSONEncode(w)
'''

# Wszystkie klipy kota zagrane ręcznie (bez rysowania): moduł Aktorzy z kontenera, aktor z opcją reczny, każdy klip
# krokami 1/30 s; mierzymy największy kąt stawów ramienia, łokcia i bioder oraz długość z tabeli.
KLIPY_RECZNIE = r'''
local H = game:GetService("HttpService")
local A = require(workspace.TestWalki2.Moduly.Aktorzy)
local f = Instance.new("Folder") f.Name = "ProbaKotowKlipy" f.Parent = workspace
local wynik = {}
for _, klucz in { "wojownik", "zwiadowca" } do
	local a = A.nowy(klucz, CFrame.new(0, 500, 0), { rodzic = f, reczny = true, obrys = "brak", bezSpoczynku = true, rasa = "Human", stroj = false })
	local wpis = A.wpis(klucz)
	local akcje = {}
	for akcja, nazwa in wpis.klipy do if nazwa then akcje[akcja] = nazwa end end
	for akcja, nazwa in wpis.umiejetnosci do if nazwa then akcje[akcja] = nazwa end end
	local stawy = {}
	for _, n in { "RightUpperArm", "RightLowerArm", "LeftUpperArm", "LowerTorso", "StaffPivot" } do
		local b = a.model:FindFirstChild(n)
		stawy[n] = b and b:FindFirstChildOfClass("Motor6D")
	end
	local w = { kot = a.model:FindFirstChild("Tail") ~= nil, klipy = {} }
	for akcja, nazwa in akcje do
		local tor = a:graj(akcja, { przejscie = 0, petla = false })
		local dl = tor and tor.dlugosc or 0
		local maks = {}
		local kroki = math.max(1, math.floor(dl * 30 + 0.5))
		for i = 1, kroki do
			a.klipy:krok(1 / 30)
			a.klipy:zastosuj()
			for n, m in stawy do
				if m then
					local _, kat = m.Transform:ToAxisAngle()
					local p = m.Transform.Position.Magnitude
					maks[n] = math.max(maks[n] or 0, math.deg(kat) + p * 100)
				end
			end
		end
		local mm = {}
		for n, v in maks do mm[n] = math.floor(v) end
		-- rodzaj broni w łapie podmienia klip (D-222: proca gra „atak_proca”), więc porównujemy klip naprawdę zagrany
		local zagrany = tor and tor.nazwa or nazwa
		w.klipy[akcja] = { klip = zagrany, dlugosc = math.floor(dl * 1000) / 1000, tabela = wpis.dlugosci[zagrany], ruch = mm }
	end
	w.zagrane = a.model:GetAttribute("ZagraneKlipy")
	a:zniszcz()
	wynik[klucz] = w
end
f:Destroy()
return H:JSONEncode(wynik)
'''


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--wyj", default=os.path.join(TU, "..", "klatki", "proba_kotow"))
    ap.add_argument("--bez-walk", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.wyj, exist_ok=True)
    wynik = {"czas": time.strftime("%Y-%m-%d %H:%M:%S"), "punkty": {}}
    sciezka = os.path.join(a.wyj, "wynik.json")

    def zapisz():
        with open(sciezka, "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)

    def punkt(kod, ok, opis, dane=None):
        wynik["punkty"][kod] = {"ok": ok, "opis": opis, "dane": dane}
        zapisz()
        log("%-4s %s  %s" % (kod, {True: "OK", False: "BŁĄD", None: "?"}[ok], opis))

    # --- cudzy Play: czekamy (co 2 min, najwyżej 12 min), nie zatrzymujemy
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

    with SesjaPlay(a.studio, timeout=240) as sp:
        js = lambda kod, dm="Client", t=200: json.loads(sp.luau(kod, dm, timeout=t))  # noqa: E731
        fps = js('local n = 0 local c = game:GetService("RunService").RenderStepped:Connect(function() n += 1 end) '
                 'task.wait(2) c:Disconnect() return tostring(n / 2)')
        k1 = js(KP + 'return H:JSONEncode({ las = k ~= nil, gotowy = k and k:GetAttribute("KlientGotowy"), '
                'walka2 = workspace:FindFirstChild("TestWalki2") ~= nil and workspace.TestWalki2:GetAttribute("KlientGotowy") })')
        pchaj = float(fps) < 1.0
        punkt("K1", bool(k1.get("las") and k1.get("walka2")), "klienci: %s, widok rysuje %s kl./s%s" % (
            k1, fps, " — scena walki pchana haczykiem „przewin”" if pchaj else ""), {"fps": fps, "klient": k1})
        if not a.bez_walk:
            sp.luau(KP + 'k:SetAttribute("TestBohater", true) k:SetAttribute("TestBezSesji", true) return "ok"', "Server")
            gotowy = js(KP + 'local t0 = os.clock() while os.clock() - t0 < 40 and not k:GetAttribute("SerwerGotowy") do task.wait(0.5) end '
                        'return H:JSONEncode({ serwer = k:GetAttribute("SerwerGotowy"), potworow = #k.Stan:GetChildren() })', "Server", 60)
            log("las:", gotowy)
            for nr, (klasa, rasa) in enumerate(WALKI):
                kod = "K%d" % (nr + 2)
                try:
                    sp.luau(GRACZ + 'g:SetAttribute("Race", "%s") return "ok"' % rasa, "Server")
                    bo = sp.luau(KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("bohater", "%s", "auto"))' % klasa)
                    time.sleep(1.0)
                    proby = []
                    start = False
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
                        r = sp.luau(KP + 'k:SetAttribute("OstatniaOdmowa", nil) return tostring(k.Sygnaly.SterowanieKlienta:Invoke("walcz", "%s"))' % cel["id"])
                        time.sleep(2.0)
                        trwa = js('return game:GetService("HttpService"):JSONEncode(workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("stan"))')
                        odm = sp.luau(KP + 'return tostring(k:GetAttribute("OstatniaOdmowa"))')
                        proby.append({"id": cel["id"], "walcz": r, "faza": trwa.get("faza"), "odmowa": odm})
                        if trwa.get("faza") in ("prosba", "odtwarzanie"):
                            start = True
                            break
                        time.sleep(4)
                    if not start:
                        punkt(kod, False, "%s/%s: walka nie ruszyła: %s" % (klasa, rasa, proby), {"bohater": bo, "proby": proby})
                        continue
                    w = js(PROBNIK.replace("__KLUCZ__", klasa).replace("__PCHAJ__", "true" if pchaj else "false"), "Client", 240)
                    serwer = js(KP + J + 'return H:JSONEncode(J({ ostatnia = k:GetAttribute("SerwerOstatniaWalka"), '
                                'licznik = k:GetAttribute("SerwerLicznikWalk") }))', "Server")
                    zagrane = [x.split("@")[0] for x in (w.get("zagrane") or "").split(",") if x]
                    nazwy = sorted({x.split(":")[0] for x in zagrane})
                    kosci = w.get("kosci") or []
                    bron = [n for n in (w.get("grupy") or {}) if n.startswith("BronStartowa_") or n.startswith("Bron_")]
                    spaw = (w.get("grupy") or {}).get(bron[0], {}).get("spaw") if bron else None
                    od = w.get("odBroni") or []
                    katy = w.get("katy") or []
                    kl = w.get("klient") or {}
                    ok = (not w.get("brak") and "Tail" in kosci and "LeftEar" in kosci and "StaffPivot" in kosci
                          and w.get("rasa") == rasa and (w.get("rasaBryly") or 0) > 0
                          and len(bron) == 1 and spaw and "StaffPivot" in spaw and set(spaw) <= {"StaffPivot", "Siatka"} and od and sorted(od)[len(od) // 2] < 0.6
                          and len(set(katy)) > 5 and "idle" in nazwy and w.get("koniecFazy")
                          and kl.get("wynik") not in (None, "") and not kl.get("many") and not kl.get("paski")
                          and not kl.get("bledy"))
                    punkt(kod, bool(ok), "%s/%s: kot %s (kości %d, Tail/uszy/StaffPivot), rasa %s (%s brył), broń %s → %s, "
                          "mediana broń–łapa %.2f st; klipy %s; staw ramienia: %d różnych kątów; fazy %s; wynik klienta %s, "
                          "serwer %s; umiejętności gracza %s; niezgodności many/pasków %s/%s, błędy obsługi %s" % (
                              klasa, rasa, "TAK" if "Tail" in kosci else "NIE", len(kosci), w.get("rasa"), w.get("rasaBryly"),
                              bron, spaw, sorted(od)[len(od) // 2] if od else -1, nazwy, len(set(katy)), w.get("fazy"),
                              kl.get("wynik"), serwer.get("ostatnia"), w.get("umiejetnosciGracza"), kl.get("many"),
                              kl.get("paski"), kl.get("bledy")),
                          {"probnik": {k: v for k, v in w.items() if k not in ("katy", "odBroni")}, "serwer": serwer,
                           "proby": proby, "zagrane": zagrane})
                except Exception as e:  # noqa: BLE001
                    punkt(kod, False, "%s/%s: wyjątek %s" % (klasa, rasa, str(e)[:300]))
                try:
                    sp.luau('workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("zamknij") return "ok"')
                except Exception:  # noqa: BLE001
                    pass
                time.sleep(3)
            sp.luau(KP + 'k:SetAttribute("TestBezSesji", nil) return "ok"', "Server")
        # --- K6 wszystkie klipy ręcznie
        try:
            r = js(KLIPY_RECZNIE, "Client", 200)
            zle = []
            for klucz, w in r.items():
                if not w["kot"]:
                    zle.append("%s: nie kot" % klucz)
                for akcja, x in w["klipy"].items():
                    if x["tabela"] is None or abs(x["dlugosc"] - x["tabela"]) > 0.02 or max(x["ruch"].values() or [0]) < 3:
                        zle.append("%s/%s: %s" % (klucz, akcja, x))
            opis = "; ".join("%s: %s" % (k, ", ".join("%s=%s %.2fs" % (ak, x["klip"], x["dlugosc"]) for ak, x in sorted(w["klipy"].items())))
                             for k, w in r.items())
            punkt("K6", not zle, ("klipy zagrane: " + opis) + (" | BŁĘDY: %s" % zle if zle else ""), r)
        except Exception as e:  # noqa: BLE001
            punkt("K6", False, "wyjątek %s" % str(e)[:300])
        # --- K7 konsola
        kons = sp.konsola()
        nasze = [x for x in kons.splitlines() if any(t in x for t in ("TestWalki2", "Aktorzy", "Klipy", "Odtwarzacz", "LasPasGra",
                                                                       "StrojeProba", "KlientPotworow"))
                 and any(t in x.lower() for t in ("error", "błąd", "blad", "warn", "stack", "nil"))]
        wynik["konsola_ogon"] = kons.splitlines()[-80:]
        punkt("K7", not nasze, "konsola: %d wierszy z naszych pakietów z błędem/ostrzeżeniem%s" % (
            len(nasze), (": %s" % nasze[:6]) if nasze else ""), nasze[:30])
    wynik["edit_po"] = getattr(sp, "edit_po", None)
    zapisz()
    zle = [k for k, v in wynik["punkty"].items() if v["ok"] is False]
    log("WYNIK:", "OK" if not zle else "błędy w %s" % zle, "| Studio w Edit po próbie:", wynik["edit_po"])
    return 0 if not zle else 1


if __name__ == "__main__":
    sys.exit(main())
