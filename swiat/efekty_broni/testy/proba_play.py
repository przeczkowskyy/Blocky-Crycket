#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba w Play: efekty broni legend i Unique (swiat/efekty_broni) — jedna sesja, znacznik próby (prawdziwy zapis
gracza nietknięty, jak proba_broni_play.py z swiat/test_walki2/testy, z którego bierzemy próbnik walki).

    python -B swiat/efekty_broni/testy/proba_play.py [--bron unique_arcykot] [--klasa mag] [--studio <id>]

E1.n akcesorium w ReplicatedStorage/BronieKlas: tag EfektyBroni, atrybuty, części Swiec_ (Neon), części ruchu ze spawem
    RuchEfektu, zaczepy Efekt_*
E2.n świat (każda broń z --bronie): gracz z bronią od kowala (atrybut StrojProba_<klasa>, broń wyjęta) — kot w świecie trzyma broń, klient
    efektów ją widzi (własna), planety i galaktyka się obracają (kąt rośnie, część zmienia położenie), bez
    tęczowej obwódki (D-344), po schowaniu broni efekty gasną
E3.n walka w Lesie (każda z --walki) (Leśny Slime): ta sama broń w łapie aktora gracza (grupa Bron_<id>), klient efektów widzi drugą
    broń (własną — WlascicielId), smuga zamachu włączyła się co najmniej raz, walka doszła do końca
E4  broń schowana — efekty gasną
E5  konsola bez błędów klienta efektów i pakietów walki
E6  wszystkie modele Unique naraz (bronie, tarcze, zbroje; kopie tylko u klienta): klient je widzi, żaden nie ma Highlight
    (D-344), a poświata i iskry są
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
local wzor = game:GetService("ReplicatedStorage").BronieKlas:FindFirstChild("__ID__")
local mesh = wzor and wzor.Handle.MeshId
local uchwyt
while os.clock() - t0 < 15 and not uchwyt do
	for _, d in workspace:GetDescendants() do
		if d:IsA("MeshPart") and d:HasTag("EfektyBroni") and d.MeshId == mesh and not d:FindFirstAncestor("TestWalki2") then
			uchwyt = d
			break
		end
	end
	if not uchwyt then task.wait(0.5) end
end
if not uchwyt then return H:JSONEncode({ brak = "nie ma broni z tagiem w Workspace" }) end
-- od D-244 (7.12.2026) broń w świecie jest schowana (Transparency 1), a wtedy klient gasi obwódkę i ruch planet —
-- na czas pomiaru pokazujemy uchwyt lokalnie, na końcu wraca poprzednia wartość
local bylo = uchwyt.Transparency
uchwyt.Transparency = 0
task.wait(1.2)
local planeta = uchwyt:FindFirstChild("Orbita_1")
local p1 = planeta and uchwyt.CFrame:PointToObjectSpace(planeta.Position)
local s1 = E.Sygnaly.SterowanieKlienta:Invoke("stan")
task.wait(1.5)
local p2 = planeta and uchwyt.CFrame:PointToObjectSpace(planeta.Position)
local s2 = E.Sygnaly.SterowanieKlienta:Invoke("stan")
local widoczna = uchwyt.Transparency
uchwyt.Transparency = bylo
local em, sm, bm, obw = 0, 0, 0, 0
for _, d in uchwyt:GetDescendants() do
	if d:IsA("ParticleEmitter") then em += 1 end
	if d:IsA("Trail") then sm += 1 end
	if d:IsA("Highlight") then obw += 1 end
	if d:IsA("Beam") and string.sub(d.Name, 1, 7) == "Cieciwa" then bm += 1 end
end
local kot, wl = uchwyt.Parent, nil
while kot and kot ~= workspace do
	wl = kot:GetAttribute("WlascicielId")
	if wl ~= nil then break end
	kot = kot.Parent
end
return H:JSONEncode({ sciezka = uchwyt:GetFullName(), kot = kot and kot.Name, wlasciciel = wl,
	ja = gracz.UserId, ruchPlanety = (p1 and p2) and (p2 - p1).Magnitude or -1, emitery = em, smugi = sm, cieciwa = bm, obwodki = obw,
	stan1 = s1, stan2 = s2, przezroczystosc = widoczna })
'''


UNIQUE = r'''
local H = game:GetService("HttpService")
local RS = game:GetService("ReplicatedStorage")
local CS = game:GetService("CollectionService")
local E = workspace.EfektyBroni
local kam = workspace.CurrentCamera
local teczka = Instance.new("Folder")
teczka.Name = "ProbaUnique"
teczka.Parent = workspace
local w = { modele = 0, uchwyty = 0, widziane = 0, obwodki = 0, emitery = 0, bezEfektu = {} }
local uchwyty = {}
for _, m in RS:GetDescendants() do
	-- bronie mają znacznik w modelu, zbrojom i tarczom dodaje go StrojeKotaSiatki przy zakładaniu — tu tak samo
	if m:IsA("MeshPart") and m:GetAttribute("Efekty") and m:GetAttribute("Rzadkosc") == "unique" then
		local k = m:Clone()
		CS:AddTag(k, "EfektyBroni")
		k.Anchored = true
		k.CanCollide = false
		local n = #uchwyty
		k.CFrame = kam.CFrame * CFrame.new((n % 10 - 4.5) * 3, (n // 10 - 1.5) * 3, -30)
		k:SetAttribute("SkadProba", m:GetFullName())
		k.Parent = teczka
		table.insert(uchwyty, k)
	end
end
task.wait(3)
for _, u in uchwyty do
	w.uchwyty += 1
	local em = 0
	for _, d in u:GetDescendants() do
		if d:IsA("Highlight") then w.obwodki += 1 end
		if d:IsA("ParticleEmitter") then em += 1 end
	end
	w.emitery += em
	if em == 0 then table.insert(w.bezEfektu, u:GetAttribute("SkadProba")) end
end
for _, d in workspace:GetDescendants() do
	if d:IsA("Highlight") and d.Name == "EfektPryzmat" then w.modele += 1 end
end
w.widziane = #E.Sygnaly.SterowanieKlienta:Invoke("stan").bronie
teczka:Destroy()
return H:JSONEncode(w)
'''


def dane_broni(ids):
    """{id: (klasa, efekty-słownik)} z bronie_gladkie_unique.bronie_do_gry() (Unique i legendy w grze)."""
    if REPO not in sys.path:
        sys.path.insert(0, REPO)
    from swiat.postacie import bronie_gladkie_unique as BGU
    w = {}
    for e in BGU.bronie_do_gry(set(ids)):
        w[e["id"]] = (e["dane"]["gra"]["klasa"], e["dane"])
    # legendy Gór (D-319): są w Studio, ale nie w grze (kraina zamknięta), więc nie mają sekcji „gra” — klasa z katalogu Gór
    brak = [i for i in ids if i not in w]
    if brak:
        with open(os.path.join(REPO, "swiat", "postacie", "bronie_gory_sklep.json"), encoding="utf-8") as f:
            kat = {p["id"]: p for p in json.load(f)["przedmioty"]}
        for i in brak:
            sc = os.path.join(BGU.WYNIK, i + "_efekty.json")
            if i in kat and os.path.isfile(sc):
                with open(sc, encoding="utf-8") as f:
                    w[i] = (kat[i]["klasa"], json.load(f))
    return w


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--bronie", default="unique_arcykot", help="id broni po przecinku — każda w świecie (E2.n)")
    ap.add_argument("--walki", default="", help="id broni do walki po przecinku (domyślnie pierwsza z --bronie)")
    ap.add_argument("--wyj", default=os.path.join(TU, "wynik_play"))
    a = ap.parse_args()
    ids = [x for x in a.bronie.split(",") if x]
    walki = [x for x in a.walki.split(",") if x] or ids[:1]
    D = dane_broni(ids + walki)
    braki = [i for i in ids + walki if i not in D]
    if braki:
        print("BŁĄD: bronie spoza gry (w_grze / GLB): %s" % braki)
        return 2
    os.makedirs(a.wyj, exist_ok=True)
    wynik = {"czas": time.strftime("%Y-%m-%d %H:%M:%S"), "bronie": ids, "walki": walki, "punkty": {}}
    sciezka = os.path.join(a.wyj, "wynik.json")

    def zapisz():
        with open(sciezka, "w", encoding="utf-8") as f:
            json.dump(wynik, f, ensure_ascii=False, indent=1)

    def punkt(kod, ok, opis, dane=None):
        wynik["punkty"][kod] = {"ok": ok, "opis": opis, "dane": dane}
        zapisz()
        log("%-5s %s  %s" % (kod, {True: "OK", False: "BŁĄD", None: "?"}[ok], opis))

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
        for n, bid in enumerate(ids, 1):
            acc = json.loads(s.call("execute_luau", {"code": AKCESORIUM.replace("__ID__", bid), "datamodel_type": "Edit",
                                                     "studio_id": sid})["text"])
            ok = (not acc.get("brak") and acc["tag"] and acc["rzadkosc"] in ("unique", "legendary") and acc["kolor"]
                  and all(x.endswith(":Neon") for x in acc["swiec"])
                  and set(acc["zaczepy"]) >= {"Efekt_Iskry", "Efekt_Orbita", "Efekt_Smuga0", "Efekt_Smuga1"})
            punkt("E1.%d" % n, bool(ok), "akcesorium %s: tag %s, rzadkość %s, Swiec_ %s, ruch %s, zaczepy %s" % (
                bid, acc.get("tag"), acc.get("rzadkosc"), acc.get("swiec"), acc.get("ruch"),
                sorted(acc.get("zaczepy", []))), acc)

    KP, J, GRACZ = PK.KP, PK.J, PK.GRACZ
    with SesjaPlay(a.studio, timeout=240) as sp:
        js = lambda kod, dm="Client", t=200: json.loads(sp.luau(kod, dm, timeout=t))  # noqa: E731
        fps = js('local n = 0 local c = game:GetService("RunService").RenderStepped:Connect(function() n += 1 end) '
                 'task.wait(2) c:Disconnect() return tostring(n / 2)')
        pchaj = float(fps) < 1.0
        wynik["fps"] = fps
        stare = js(GRACZ + 'return game:GetService("HttpService"):JSONEncode({ w = g:GetAttribute("StrojProba_wojownik"), '
                   'z = g:GetAttribute("StrojProba_zwiadowca"), m = g:GetAttribute("StrojProba_mag"), '
                   'c = g:GetAttribute("Class"), r = g:GetAttribute("Race"), b = g:GetAttribute("BronWyjeta") })', "Server")
        wynik["atrybuty_przed"] = stare
        # ---- E2 świat: każda broń na kocie gracza
        for n, bid in enumerate(ids, 1):
            klasa, ef = D[bid]
            atr = "StrojProba_" + klasa
            try:
                # kowal po zmianie klasy zdejmuje ze stroju przedmioty, których gracz nie ma — broń zakładamy po nim,
                # atrybutem u KLIENTA (podgląd: świat i walka czytają go u klienta, serwer kowala go nie widzi)
                sp.luau(GRACZ + 'g:SetAttribute("Class", "%s") if g:GetAttribute("Race") == nil then g:SetAttribute("Race", "Human") end '
                        'g:SetAttribute("BronWyjeta", true) return "ok"' % KLASY[klasa], "Server")
                time.sleep(2.5)
                sp.luau('game:GetService("Players").LocalPlayer:SetAttribute("%s", "%s") return "ok"' % (atr, bid), "Client")
                time.sleep(2.5)
                w = js(SWIAT.replace("__ID__", bid), "Client", 60)
                if w.get("brak"):
                    punkt("E2.%d" % n, False, "%s w świecie: %s" % (bid, w["brak"]), w)
                    continue
                moja = [x for x in w["stan2"]["bronie"] if x.get("wlasna")]
                tok = set(ef["efekty"].split(","))
                orbita = any(v.get("orbita") for v in ef["czesci"].values())
                luk = (ef.get("gra") or {}).get("chwyt") == "luk" or bool(ef.get("cieciwa"))
                ok = (bool(moja) and w.get("wlasciciel") == w["ja"]
                      and (not orbita or w["ruchPlanety"] > 0.02)
                      and (w["smugi"] == 1 or "smuga" not in tok)
                      and (w["emitery"] >= 1 or not (tok & {"aura", "wciaganie", "pyl", "krytyk"}))
                      and w["obwodki"] == 0 and (not luk or w["cieciwa"] == 2))
                punkt("E2.%d" % n, bool(ok), "%s w świecie: własna %s; orbita %s (%.3f studa w 1,5 s); emiterów %d, smug %d, "
                      "cięciwa Beam %d, obwódek %d" % (
                          bid, bool(moja) and w.get("wlasciciel") == w["ja"], orbita, w["ruchPlanety"], w["emitery"],
                          w["smugi"], w["cieciwa"], w["obwodki"]), w)
                if n == 1:
                    sp.luau(GRACZ + 'g:SetAttribute("BronWyjeta", false) return "ok"', "Server")
                    time.sleep(1.5)
                    sch = js(EF + 'return H:JSONEncode(E.Sygnaly.SterowanieKlienta:Invoke("stan"))', "Client", 30)
                    ukr = [x for x in sch["bronie"] if x.get("wlasna")]
                    punkt("E4", bool(ukr and ukr[0].get("ukryta")), "broń schowana (BronWyjeta = false): efekty zgasły %s" % (
                        bool(ukr and ukr[0].get("ukryta"))), sch)
                    sp.luau(GRACZ + 'g:SetAttribute("BronWyjeta", true) return "ok"', "Server")
                sp.luau('game:GetService("Players").LocalPlayer:SetAttribute("%s", nil) return "ok"' % atr, "Client")
            except Exception as e:  # noqa: BLE001
                punkt("E2.%d" % n, False, "%s w świecie: wyjątek %s" % (bid, str(e)[:300]))
        # ---- E3 walka: wybrane bronie, każda w osobnej walce ze Slime'em
        try:
            sp.luau(KP + 'k:SetAttribute("TestBohater", true) k:SetAttribute("TestBezSesji", true) return "ok"', "Server")
            js(KP + 'local t0 = os.clock() while os.clock() - t0 < 40 and not k:GetAttribute("SerwerGotowy") do task.wait(0.5) end '
               'return H:JSONEncode({ serwer = k:GetAttribute("SerwerGotowy") })', "Server", 60)
            sp.luau(GRACZ + 'g:SetAttribute("Race", "Human") return "ok"', "Server")
        except Exception as e:  # noqa: BLE001
            punkt("E3", False, "walka: przygotowanie lasu — wyjątek %s" % str(e)[:300])
        for n, bid in enumerate(walki, 1):
            klasa, ef = D[bid]
            atr = "StrojProba_" + klasa
            kod = "E3.%d" % n
            try:
                sp.luau(KP + 'return tostring(k.Sygnaly.SterowanieKlienta:Invoke("bohater", "%s", "auto"))' % klasa)
                time.sleep(3.5)
                sp.luau('game:GetService("Players").LocalPlayer:SetAttribute("%s", "%s") return "ok"' % (atr, bid), "Client")
                time.sleep(1.5)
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
                    punkt(kod, False, "%s: walka nie ruszyła: %s" % (bid, proby), proby)
                    continue
                przed = js(EF + 'return H:JSONEncode(E.Sygnaly.SterowanieKlienta:Invoke("stan"))', "Client", 30)
                z0 = przed["licz"]["zamachy"]
                w = js(PB.PROBNIK.replace("__KLUCZ__", klasa).replace("__PCHAJ__", "true" if pchaj else "false"),
                       "Client", 240)
                po = js(EF + 'return H:JSONEncode(E.Sygnaly.SterowanieKlienta:Invoke("stan"))', "Client", 30)
                grupy = w.get("grupy") or {}
                bronie = [g for g in grupy if g.startswith("Bron_")]
                w_walce = [x for x in przed["bronie"] if x.get("model", "").endswith("_lokalny")]
                ok = (bronie == ["Bron_" + bid] and w_walce and w_walce[0].get("wlasna")
                      and (po["licz"]["zamachy"] - z0 >= 1 or "smuga" not in ef["efekty"]) and w.get("koniecFazy"))
                punkt(kod, bool(ok), "%s w walce (%s): grupy broni %s; broń w scenie własna %s; zamachów ze smugą %d, "
                      "krytyków razem %d; koniec fazy %s" % (
                          bid, klasa, bronie, bool(w_walce and w_walce[0].get("wlasna")), po["licz"]["zamachy"] - z0,
                          po["licz"]["krytyki"], w.get("koniecFazy")),
                      {"przed": przed, "po": po, "probnik": {k: v for k, v in w.items() if k not in ("katy", "odBroni")},
                       "proby": proby})
            except Exception as e:  # noqa: BLE001
                punkt(kod, False, "%s w walce: wyjątek %s" % (bid, str(e)[:300]))
            try:
                sp.luau('workspace.TestWalki2.Sygnaly.Sterowanie:Invoke("zamknij") return "ok"')
            except Exception:  # noqa: BLE001
                pass
            time.sleep(3)

        try:
            u = js(UNIQUE, "Client", 60)
            punkt("E6", u["uchwyty"] >= 30 and u["obwodki"] == 0 and u["modele"] == 0 and u["emitery"] > 0
                  and u["widziane"] >= u["uchwyty"],
                  "wszystkie Unique naraz: modeli %d, klient widzi %d, obwódek %d, emiterów %d, bez iskier %d" % (
                      u["uchwyty"], u["widziane"], u["obwodki"], u["emitery"], len(u["bezEfektu"])), u)
        except Exception as e:  # noqa: BLE001
            punkt("E6", False, "wszystkie Unique naraz: wyjątek %s" % str(e)[:300])

        def lua(v):
            return '"%s"' % v if isinstance(v, str) else ("true" if v is True else ("false" if v is False else "nil"))
        sp.luau(GRACZ + 'g:SetAttribute("StrojProba_wojownik", %s) g:SetAttribute("StrojProba_zwiadowca", %s) '
                'g:SetAttribute("StrojProba_mag", %s) g:SetAttribute("Class", %s) g:SetAttribute("Race", %s) '
                'g:SetAttribute("BronWyjeta", %s) return "ok"' % (
                    lua(stare.get("w")), lua(stare.get("z")), lua(stare.get("m")), lua(stare.get("c")),
                    lua(stare.get("r")), lua(stare.get("b"))), "Server")
        sp.luau(KP + 'k:SetAttribute("TestBezSesji", nil) return "ok"', "Server")
        kons = sp.konsola()
        nasze = [x for x in kons.splitlines() if any(t in x for t in ("EfektyBroni", "KlientEfektowBroni", "TestWalki2",
                                                                       "Aktorzy", "Odtwarzacz", "StrojeProba",
                                                                       "KotRasySwiat", "Cieciwa"))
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
