#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Próba Play kuźni Gór (23.12.2026, otwarcie Gór; przebieg jak proba_play_pustynia.py): jedna sesja, znacznik próby
(SesjaPlay → tools/zapis_prob.py: prawdziwy zapis gracza nietknięty).

    python -B swiat/kuznia/testy/proba_play_gory.py [--studio <id>] [--bez-zrzutow]

  P01 start: serwer kuźni gotowy, zgodność logiki, podłączone walki (z GoryPasGra)
  P02 łup Gór: WynikWalki GoryPasGra (Bellhorn Ram, Stone Shepherd) → Cracked Bell, Bell Shard
  P03 okno: "stan" ma 5 składników Gór (pozycje 1–5, ikony), "szanse" z Bell Shard → kraina gory, przedmiot
      zapasu (Common nie trafia w legendę ani Unique)
  P04 wykucie z okna (remote "wykuj", Góra, hełm): egzemplarz krainy gory, Rybki i składniki zabrane
  P05 legenda: ziarno wybrane symulacją L.wykonaj na stanie gracza → haczyk wykuj_ziarno → legenda Gór
  P06 założenie legendy: "zaloz" → na kocie siatki wzoru z ReplicatedStorage/ZbrojeKota
  P07 EQ: okno ekwipunku otwarte, ikona legendy (Shared.IkonyPrzedmiotow) w oknie; zrzuty
  P05b epik (Karol 18.12, zadanie: epiki Gór): ziarno z epikiem Gór (rzadkość epic, id gory_epik_*) →
      wykuj_ziarno; P06b: jego założenie → siatki wzoru na kocie, zrzut 03_epik_na_kocie
  P05c rzadki (Karol 18.12, zadanie: rzadkie Gór): ziarno z rzadkim Lv 45 Gór (rzadkość rare, id gory_rzadki_*) →
      wykuj_ziarno; P06c: jego założenie → siatki wzoru na kocie, zrzut 04_rzadki_na_kocie
  P05d zwykły (Karol 18.12, zadanie: zwykłe Gór): ziarno ze zwykłym Lv 41/43 Gór (rzadkość common, id gory_zwykly_*) →
      wykuj_ziarno; P06d: jego założenie → siatki wzoru na kocie, zrzut 05_zwykly_na_kocie (cały strój, nie sam hełm)
  P08 konsola bez błędów kuźni, stanu, strojów
Wynik: testy/wynik_play_gory.json (bez nazwy konta), zrzuty: testy/klatki_gory/*.jpg.
"""
import argparse
import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True
TESTY = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(TESTY)))
sys.path.insert(0, os.path.join(REPO, "swiat", "test_walki2", "testy"))
sys.path.insert(0, TESTY)
from sesja_play import SesjaPlay  # noqa: E402
import proba_play as PP  # noqa: E402

KLATKI = os.path.join(TESTY, "klatki_gory")
SRV, KL = PP.SRV, PP.KL
KODY = {
    "lup": SRV + '''
local P = workspace:FindFirstChild("GoryPasGra")
if not P then return js({ brak = true }) end
local function ile() local d = SK:Invoke("stan", g).dane.skladniki return { s = d.pekniety_dzwonek or 0, p = d.odlamek_dzwonu or 0 } end
local przed = ile()
P.Sygnaly.WynikWalki:Fire(g, { id = "proba-gor", strefa = "proba", gatunek = "baran_dzwonnik", straznik = false, wynik = "wygrana", poziom = 65, koniec = 0 })
P.Sygnaly.WynikWalki:Fire(g, { id = "proba-gor2", strefa = "proba", gatunek = "kamienny_pasterz", straznik = true, wynik = "wygrana", poziom = 85, koniec = 0 })
task.wait(0.8)
return js({ przed = przed, po = ile(), walki = workspace.Kuznia:GetAttribute("PodlaczoneWalki") })''',
    "przygotuj": SRV + '''
SG.SterowanieSerwera:Invoke("przyznaj", g, { zloto = 30000, doswiadczenie = 1000000 })
g:SetAttribute("Level", 70) -- w Góry wchodzi się od poziomu 65; epiki Gór są od 48, legendy od 50
local a = SK:Invoke("daj_skladniki", g, { odlamek_dzwonu = 60, pekniety_dzwonek = 20 })
local E = workspace.KowalProba.Kuznia.E
g.Character:PivotTo(CFrame.new(E.Position + Vector3.new(0, 3, 5)))
task.wait(0.5)
return js({ poziom = g:GetAttribute("Level"), rybki = g:GetAttribute("Gold"), skladniki = a.skladniki })''',
    "okno": KL + '''
local s = w("stan")
local RS = game:GetService("ReplicatedStorage")
local KD, IK = require(RS.Shared.KuzniaDane), require(RS.Shared.SkillTreeIcons)
local pus = {}
for _, k in s.skladniki or {} do
	if k.kraina == "gory" then
		local d = KD.SkladnikPoId[k.id]
		table.insert(pus, { id = k.id, pozycja = k.pozycja, ikona = d and IK[d.ikona] or nil, ile = k.ile, nazwa = k.nazwa })
	end
end
local a = w("szanse", nil, { odlamek_dzwonu = 4 }, "Helmet")
return js({ gory = pus, podglad = a.podglad, kraina = a.kraina, ok = a.ok, klasa = s.klasa })''',
    "wykuj": KL + '''
local przed = w("stan")
local r = w("wykuj", "gory", "Helmet", { odlamek_dzwonu = 4 })
local po = w("stan")
local function sk(s) for _, k in s.skladniki or {} do if k.id == "odlamek_dzwonu" then return k.ile end end return 0 end
return js({ ok = r.ok, powod = r.powod, przedmiot = r.przedmiot and { id = r.przedmiot.id, kraina = r.przedmiot.kraina,
	rzadkosc = r.przedmiot.rzadkosc, poziom = r.przedmiot.poziom }, rybki = { przed.rybki, po.rybki }, piasek = { sk(przed), sk(po) } })''',
    "legenda": SRV + '''
local M = workspace.Kuznia.Moduly
local L, D = require(M.LogikaKuzni), require(M.DaneKuzni)
local st = SK:Invoke("stan", g)
local wsad = { odlamek_dzwonu = 4 }
local klasa = st.klasa or g:GetAttribute("Class")
klasa = (D.klasyGracza and D.klasyGracza[klasa]) or klasa
local ok, pl = L.plan(D, st.dane, klasa, "gory", "Helmet", wsad, {}, g:GetAttribute("Level") or 1)
if not ok then return js({ plan = pl, klasa = klasa }) end
local ziarno
for s = 1, 5000 do
	local r = Random.new(s)
	local losy = {}
	for i = 1, 6 + 2 * #D.statystyki do losy[i] = r:NextNumber() end
	local _n, e = L.wykonaj(D, st.dane, pl, wsad, losy, 0)
	if e and e.rzadkosc == "legendary" and string.find(e.id, "^gory_legenda") then ziarno = s break end
end
if not ziarno then return js({ ziarno = false, klasa = klasa }) end
local w = SK:Invoke("wykuj_ziarno", g, ziarno, "gory", "Helmet", wsad)
return js({ ziarno = ziarno, klasa = klasa, ok = w.ok, powod = w.powod, przedmiot = w.przedmiot and { id = w.przedmiot.id, uid = w.przedmiot.uid,
	kraina = w.przedmiot.kraina, rzadkosc = w.przedmiot.rzadkosc } })''',
    "zaloz": KL + '''
local s = w("stan")
local uid
for _, e in s.egzemplarze or {} do if string.find(e.id or "", "^gory_legenda") then uid = e.uid end end
local r = w("zaloz", uid)
-- StrojeKotaSiatki.zaloz: folder StrojKota w modelu kota (świat albo postać), w nim Model <id> z siatkami MeshPart
local siatki, wzory = {}, {}
for _ = 1, 16 do
	task.wait(0.5)
	for _, d in workspace:GetDescendants() do
		if d:IsA("Model") and d.Parent and d.Parent.Name == "StrojKota" and string.find(d.Name, "^gory_legenda") then
			table.insert(wzory, d.Parent.Parent.Name .. "/" .. d.Name)
			for _, c in d:GetDescendants() do if c:IsA("BasePart") then table.insert(siatki, c.Name) end end
		end
	end
	if #wzory > 0 then break end
end
-- zdjęcie dopiero po pobraniu siatek (pierwszy raz w sesji trwa to dłużej niż założenie)
local czesci, wczytane = {}, {}
for _, d in workspace:GetDescendants() do
	if d:IsA("MeshPart") and d:FindFirstAncestor("StrojKota") and d:FindFirstAncestorWhichIsA("Model") and string.find(d.Parent.Name, "^gory_") then table.insert(czesci, d) end
end
pcall(function() game:GetService("ContentProvider"):PreloadAsync(czesci, function(id, stan) table.insert(wczytane, string.sub(tostring(id), -14) .. "=" .. stan.Name) end) end)
task.wait(1.5)
return js({ uid = uid, ok = r.ok, powod = r.powod, siatki = siatki, wzory = wzory, wczytane = wczytane })''',
    "eq": '''
local HS = game:GetService("HttpService")
local RS = game:GetService("ReplicatedStorage")
local Ik = require(RS.Shared.IkonyPrzedmiotow)
RS.HUDButtonPressed:Fire("Equipment")
task.wait(1.5)
-- OTHERS: składniki z serwera kuźni (KuzniaSerwer.stan) — przedmioty wykute haczykiem trafiają do EQ dopiero po ponownym
-- wejściu (okno kuźni dodaje je samo), więc legendę sprawdza P06 (na kocie), a EQ — ikony składników Gór
RS.EquipmentPanelAction:Fire("Tab", "TabOthers")
task.wait(2)
local KD, SI = require(RS.Shared.KuzniaDane), require(RS.Shared.SkillTreeIcons)
local gui = game:GetService("Players").LocalPlayer.PlayerGui
local szukane = {}
for k, v in Ik do if string.find(k, "^gory_legenda") or k == "gory_brak_wyjatku" then szukane[string.match(v, "%d+") or v] = k end end
for _, s in KD.Skladniki do if s.kraina == "gory" and SI[s.ikona] then szukane[string.match(SI[s.ikona], "%d+")] = s.id end end
local ikony, probka = {}, {}
for _, d in gui:GetDescendants() do
	if (d:IsA("ImageLabel") or d:IsA("ImageButton")) and d.Image ~= "" then
		local n = string.match(d.Image, "%d+")
		if n and szukane[n] then table.insert(ikony, szukane[n] .. ":" .. d:GetFullName():sub(-70)) end
		if string.find(d:GetFullName(), "Slot_Helmet") then table.insert(probka, d.Name .. "=" .. d.Image) end
	end
end
return HS:JSONEncode({ otwarte = gui:FindFirstChild("EquipmentPanel") and gui.EquipmentPanel.Enabled, ikony = ikony, slotHelm = probka,
	ikonaLegendy = Ik.gory_legenda_pasterz_helm })''',
    "kamera": '''
local ch = game:GetService("Players").LocalPlayer.Character
local h = ch.Head.Position
local cf = ch.HumanoidRootPart.CFrame
local k = h + cf.LookVector * 5.5 + cf.RightVector * 1.5 + Vector3.new(0, 0.6, 0)
return string.format("%f,%f,%f,%f,%f,%f", k.X, k.Y, k.Z, h.X, h.Y - 0.6, h.Z)''',
}

# Karol 18.12 (zadanie: epiki Gór): epik Lv 48 z tej samej drabiny co legenda (rzut rzadkości epic w puli Gór)
KODY["epik"] = KODY["legenda"].replace('e.rzadkosc == "legendary" and string.find(e.id, "^gory_legenda")',
                                       'e.rzadkosc == "epic" and string.find(e.id, "^gory_epik")')
KODY["zaloz_epik"] = KODY["zaloz"].replace("^gory_legenda", "^gory_epik")
# Karol 18.12 (zadanie: rzadkie Gór): rzadki Lv 45 — rzut rzadkości rare w puli Gór (własne rzadkie, nie z Dżungli)
KODY["rzadki"] = KODY["legenda"].replace('e.rzadkosc == "legendary" and string.find(e.id, "^gory_legenda")',
                                         'e.rzadkosc == "rare" and string.find(e.id, "^gory_rzadki")')
KODY["zaloz_rzadki"] = KODY["zaloz"].replace("^gory_legenda", "^gory_rzadki")
# Karol 18.12 (zadanie: zwykłe Gór): zwykły Lv 41/43 — rzut rzadkości common w puli Gór (własne zwykłe, bez zapasu z Dżungli)
KODY["zwykly"] = KODY["legenda"].replace('e.rzadkosc == "legendary" and string.find(e.id, "^gory_legenda")',
                                         'e.rzadkosc == "common" and string.find(e.id, "^gory_zwykly")')
KODY["zaloz_zwykly"] = KODY["zaloz"].replace("^gory_legenda", "^gory_zwykly")
# kamera na cały strój kota (od uszu do łap), dalej niż "kamera"; kandydaci ustawień sprawdzani promieniem, żeby kamera
# nie wchodziła w teren ani ściany (na Gór 8 studów za graczem bywa wydma)
KODY["kamera_cala"] = """
local ch = game:GetService("Players").LocalPlayer.Character
local hrp = ch.HumanoidRootPart
local op = OverlapParams.new()
op.FilterType = Enum.RaycastFilterType.Exclude
op.FilterDescendantsInstances = { ch }
local rp = RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Exclude
rp.FilterDescendantsInstances = { ch }
-- tylko do zrzutu (kopia klienta próby): ze stroju kota znikają modele spoza zwykłego zestawu Gór — konto próby może
-- mieć założone inne siatki (np. zestaw Unique ze stanu gracza), które zasłaniają zwykłe
for _, d in ch:GetDescendants() do
	if d:IsA("Model") and d.Parent and d.Parent.Name == "StrojKota" and not string.find(d.Name, "^gory_zwykly_narciarz_") then
		d:Destroy()
	end
end
local o = hrp.Position
local wybrane
for _, r in { 24, 34, 46, 60 } do
	for a = 0, 330, 30 do
		local x, z = o.X + r * math.cos(math.rad(a)), o.Z + r * math.sin(math.rad(a))
		local h = workspace:Raycast(Vector3.new(x, o.Y + 80, z), Vector3.new(0, -160, 0), rp)
		if h and h.Instance.CanCollide and h.Normal.Y > 0.9 then
			local p = h.Position + Vector3.new(0, 3, 0)
			local f = Vector3.new(math.cos(math.rad(a + 90)), 0, math.sin(math.rad(a + 90)))
			local k = p + f * 8.5 + Vector3.new(0, 1.6, 0)
			local srodek = p + Vector3.new(0, 0.7, 0)
			if #workspace:GetPartBoundsInRadius(p + Vector3.new(0, 2.6, 0), 4, op) == 0
				and #workspace:GetPartBoundsInRadius(k, 2, op) == 0
				and not workspace:Raycast(srodek, k - srodek, rp) then
				wybrane = { p = p, f = f, k = k }
				break
			end
		end
	end
	if wybrane then break end
end
if wybrane then
	ch:PivotTo(CFrame.lookAt(wybrane.p, wybrane.p + wybrane.f))
	task.wait(1.5)
end
local c = hrp.Position + Vector3.new(0, 0.7, 0)
local k = wybrane and wybrane.k or (c + hrp.CFrame.LookVector * 5.5 + Vector3.new(0, 1, 0))
return string.format("%f,%f,%f,%f,%f,%f", k.X, k.Y, k.Z, c.X, c.Y + 0.2, c.Z)
"""
# reszta zwykłego zestawu (klata, rękawice, pas, buty) bez kosztów — do zrzutu całego stroju
KODY["zwykly_reszta"] = SRV + """
local uids = {}
for _, sl in { "klata", "rekawice", "pas", "buty" } do
	local r = SK:Invoke("daj_przedmiot", g, "gory_zwykly_narciarz_" .. sl, "common", "gory")
	table.insert(uids, r.ok and r.przedmiot.uid or ("BLAD:" .. tostring(r.powod)))
end
return js({ uids = uids })
"""
KODY["zaloz_reszta"] = KL + """
local uids = __UIDS__
local wynik = {}
for _, u in uids do
	local r = w("zaloz", u)
	table.insert(wynik, r.ok and "ok" or tostring(r.powod))
	task.wait(0.4)
end
task.wait(2.5)
local modele = {}
for _, d in workspace:GetDescendants() do
	if d:IsA("Model") and d.Parent and d.Parent.Name == "StrojKota" and string.find(d.Name, "^gory_zwykly_narciarz_") then
		table.insert(modele, d.Name)
	end
end
local wszystkie = {}
for _, d in workspace:GetDescendants() do
	if d:IsA("Model") and d.Parent and d.Parent.Name == "StrojKota" then table.insert(wszystkie, d.Name) end
end
return js({ zalozone = wynik, modele = modele, wszystkie = wszystkie })
"""


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--studio", default=None)
    ap.add_argument("--bez-zrzutow", action="store_true")
    a = ap.parse_args()
    wyniki, oceny = {}, []
    os.makedirs(KLATKI, exist_ok=True)

    def ocen(nazwa, warunek, opis=""):
        oceny.append((nazwa, bool(warunek), opis))
        print("  %s %s %s" % ("TAK" if warunek else "NIE", nazwa, str(opis)[:400]))

    with SesjaPlay(a.studio) as S:
        def luau(nazwa, dm):
            t = S.luau(KODY.get(nazwa) or PP.KODY[nazwa], dm, timeout=240).strip()
            try:
                v = json.loads(t[t.index("{"):]) if "{" in t else t
            except ValueError:
                v = {"blad": t[:1500]}
            wyniki[nazwa] = v
            return v
        try:
            c = luau("czekaj", "Server")
            ocen("P01 start", c.get("ok") and str(c.get("zgodnosc", "")).startswith("ok"), json.dumps(
                {k: c.get(k) for k in ("zgodnosc", "walki", "klasa", "poziom")}, ensure_ascii=False))
            lp = luau("lup", "Server")
            pr, po = lp.get("przed") or {}, lp.get("po") or {}
            ocen("P02 łup Gór", (po.get("s", 0) > pr.get("s", 0)) and (po.get("p", 0) > pr.get("p", 0)),
                 json.dumps(lp, ensure_ascii=False))
            luau("przygotuj", "Server")
            ok_ = luau("okno", "Client")
            pg = ok_.get("podglad") or {}
            # "stan" pokazuje tylko składniki, które gracz ma (tu: Cracked Bell i Bell Shard); podgląd przy Common
            # z Bell Shard celuje w szczebel zwykły Gór (własny przedmiot — zapas z Dżungli usunięty 18.12), nie w legendę ani Unique
            ps = {x.get("id"): x for x in ok_.get("gory") or []}
            ocen("P03 okno", len(ps) >= 2 and all(x.get("ikona") for x in ps.values())
                 and (ps.get("odlamek_dzwonu") or {}).get("pozycja") == 5
                 and (ps.get("pekniety_dzwonek") or {}).get("pozycja") == 1 and pg.get("id")
                 and not str(pg.get("id", "")).startswith(("gory_legenda", "unique")),
                 json.dumps({"gory": ok_.get("gory"), "podglad": pg}, ensure_ascii=False))
            wk = luau("wykuj", "Client")
            ocen("P04 wykucie z okna", wk.get("ok") and (wk.get("przedmiot") or {}).get("kraina") == "gory"
                 and (wk.get("piasek") or [0, 0])[1] == (wk.get("piasek") or [0, 0])[0] - 4, json.dumps(wk, ensure_ascii=False))
            lg = luau("legenda", "Server")
            ocen("P05 legenda Gór", lg.get("ok") and str((lg.get("przedmiot") or {}).get("id", "")).startswith("gory_legenda")
                 and (lg.get("przedmiot") or {}).get("rzadkosc") == "legendary", json.dumps(lg, ensure_ascii=False))
            zl = luau("zaloz", "Client")
            ocen("P06 legenda na kocie", zl.get("ok") and (zl.get("siatki") or zl.get("wzory")), json.dumps(zl, ensure_ascii=False))
            if not a.bez_zrzutow:
                k = [float(x) for x in S.luau(KODY["kamera"], "Client").strip().split(",")]
                try:
                    S.zrzut(k[:3], k[3:]).save(os.path.join(KLATKI, "01_legenda_na_kocie.jpg"), quality=88)
                except Exception as e:  # noqa: BLE001
                    print("  zrzut 1:", e)
            ep = luau("epik", "Server")
            ocen("P05b epik Gór", ep.get("ok") and str((ep.get("przedmiot") or {}).get("id", "")).startswith("gory_epik")
                 and (ep.get("przedmiot") or {}).get("rzadkosc") == "epic", json.dumps(ep, ensure_ascii=False))
            ze = luau("zaloz_epik", "Client")
            ocen("P06b epik na kocie", ze.get("ok") and (ze.get("siatki") or ze.get("wzory")), json.dumps(ze, ensure_ascii=False))
            if not a.bez_zrzutow:
                k = [float(x) for x in S.luau(KODY["kamera"], "Client").strip().split(",")]
                try:
                    S.zrzut(k[:3], k[3:]).save(os.path.join(KLATKI, "03_epik_na_kocie.jpg"), quality=88)
                except Exception as e:  # noqa: BLE001
                    print("  zrzut 3:", e)
            rz = luau("rzadki", "Server")
            ocen("P05c rzadki Gór", rz.get("ok") and str((rz.get("przedmiot") or {}).get("id", "")).startswith("gory_rzadki")
                 and (rz.get("przedmiot") or {}).get("rzadkosc") == "rare", json.dumps(rz, ensure_ascii=False))
            zr = luau("zaloz_rzadki", "Client")
            ocen("P06c rzadki na kocie", zr.get("ok") and (zr.get("siatki") or zr.get("wzory")), json.dumps(zr, ensure_ascii=False))
            if not a.bez_zrzutow:
                k = [float(x) for x in S.luau(KODY["kamera"], "Client").strip().split(",")]
                try:
                    S.zrzut(k[:3], k[3:]).save(os.path.join(KLATKI, "04_rzadki_na_kocie.jpg"), quality=88)
                except Exception as e:  # noqa: BLE001
                    print("  zrzut 4:", e)
            zw = luau("zwykly", "Server")
            ocen("P05d zwykły Gór", zw.get("ok") and str((zw.get("przedmiot") or {}).get("id", "")).startswith("gory_zwykly")
                 and (zw.get("przedmiot") or {}).get("rzadkosc") == "common", json.dumps(zw, ensure_ascii=False))
            zz = luau("zaloz_zwykly", "Client")
            ocen("P06d zwykły na kocie", zz.get("ok") and (zz.get("siatki") or zz.get("wzory")), json.dumps(zz, ensure_ascii=False))
            rs = luau("zwykly_reszta", "Server")
            uids = rs.get("uids") or []
            KODY["zaloz_reszta_" ] = KODY["zaloz_reszta"].replace("__UIDS__", "{ " + ", ".join('"%s"' % u for u in uids) + " }")
            zr5 = luau("zaloz_reszta_", "Client")
            ocen("P06e zwykły — cały zestaw na kocie", len(uids) == 4 and all(not str(u).startswith("BLAD") for u in uids)
                 and len(zr5.get("modele") or []) >= 4, json.dumps({"uids": uids, "wynik": zr5}, ensure_ascii=False))
            if not a.bez_zrzutow:
                k = [float(x) for x in S.luau(KODY["kamera_cala"], "Client").strip().split(",")]
                try:
                    S.zrzut(k[:3], k[3:]).save(os.path.join(KLATKI, "05_zwykly_na_kocie.jpg"), quality=88)
                except Exception as e:  # noqa: BLE001
                    print("  zrzut 5:", e)
            eq = luau("eq", "Client")
            ocen("P07 EQ i ikony", eq.get("otwarte") and any(str(x).startswith(("odlamek_dzwonu", "pekniety_dzwonek"))
                                                             for x in eq.get("ikony") or []) and eq.get("ikonaLegendy"),
                 json.dumps(eq, ensure_ascii=False))
            if not a.bez_zrzutow:
                time.sleep(1)
                try:
                    S.zrzut().save(os.path.join(KLATKI, "02_eq_skladniki_gor.jpg"), quality=88)
                except Exception as e:  # noqa: BLE001
                    print("  zrzut 2:", e)
        finally:
            kon = S.konsola()
        zle = [l for l in kon.splitlines() if re.search(r"(Kuznia|StanGracza|Stroje|Ekwipunek|Equipment|Gor)", l)
               and re.search(r"(?i)(error|stack|attempt to|błąd|odrzuc)", l)]
        ocen("P08 konsola", not zle, "\n    ".join(zle[:12]))
        wyniki["konsola_bledy"] = [l for l in kon.splitlines() if re.search(r"(?i)(error|attempt to)", l)][-30:]
    wyniki["oceny"] = oceny
    tekst = json.dumps(wyniki, ensure_ascii=False, indent=1)
    nazwa = (wyniki.get("czekaj") or {}).get("gracz") if isinstance(wyniki.get("czekaj"), dict) else None
    if nazwa:  # bez nazw kont w repozytorium
        tekst = tekst.replace(nazwa, "gracz")
    tekst = re.sub(r"Players\.[A-Za-z0-9_]+", "Players.<gracz>", tekst)
    tekst = re.sub(r'"[A-Za-z0-9_]+/gory_', '"gracz/gory_', tekst)               # model kota nazywa się jak konto
    tekst = re.sub(r":[A-Za-z0-9_]+\.PlayerGui", ":gracz.PlayerGui", tekst)
    with open(os.path.join(TESTY, "wynik_play_gory.json"), "w", encoding="utf-8") as f:
        f.write(tekst)
    ok = all(o[1] for o in oceny)
    print("WYNIK: %s (%d/%d)" % ("OK" if ok else "BŁĘDY", sum(o[1] for o in oceny), len(oceny)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
