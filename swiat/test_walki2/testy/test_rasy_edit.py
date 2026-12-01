#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Wygląd rasy bohatera w walce (29.11.2026) — sprawdzenie w trybie EDIT, tylko odczyt (modele powstają bez rodzica
i są niszczone; w miejscu nic się nie zmienia).

Karol 29.11: w świecie gra kotem swojej rasy (wzory ReplicatedStorage.KotyRasSwiat.Race_<Id>, klient Pawła
src/client/KotRasySwiatClient), a w walce był rudy Kot-Mag. Moduł Aktorzy przenosi bryły wzoru rasy na szkielet
aktora walki (Aktorzy.model z opcją rasa). Test pilnuje dla KAŻDEJ rasy z folderu:
  1. Mag: atrybut Rasa, przeniesione wszystkie widoczne bryły wzoru (RasaBryly), każda w tym samym miejscu względem
     swojej kości co we wzorze, bez kapelusza, szaty i kryształowego kostura Kota-Maga, z bronią startową klasy ze
     świata (WyborKlasyModele.Weapon_Mage_Kot, grupa BronStartowa_*) na kości StaffPivot, od dołu do góry jak kostur
     szablonu; szkielet (kości, stawy C0/C1, punkty Punkt_*) taki jak w szablonie, bez Animatora i klipów wzoru;
     kości niewidoczne;
  2. (od 1.12.2026, D-207) Wojownik i Zwiadowca to też koty: to samo co u Maga — bez stroju klasy i broni szablonu
     (kij / proca), z bronią startową ze świata (Weapon_Warrior_Kot / Weapon_Scout_Kot) na StaffPivot, od dołu do góry
     jak broń szablonu; szkielet kota (kość Tail);
  3. rasa = false i brak rasy: wygląd jak szablon;
  4. strój bez broni (pusty strój próby D-071) + rasa: broń startowa w łapie; strój z bronią kowala (Bron_*): ta broń
     zostaje, bez broni startowej i kostura szablonu (gdy w Studio jest kontener StrojeProba) — u Maga i u Zwiadowcy
     (u kota Zwiadowcy broń kowala kładzie Aktorzy.bronKowalaKota, bo dane strojów tej klasy mają ludzkie ciało).

    python -B swiat/test_walki2/testy/test_rasy_edit.py            # moduł wdrożony w Studio (jego Source)
    python -B swiat/test_walki2/testy/test_rasy_edit.py --zrodlo   # źródło z repo (zrodla/Aktorzy.luau), przed
                                                                   # wdrożeniem
Moduł wczytuje loadstring z tekstu, bo require w trybie Edit pamięta pierwszą wczytaną wersję modułu.
Wynik: 0 = wszystko dobrze, 1 = błąd, 2 = brak warunków (Play, brak kontenera albo wzorów ras).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
KATALOG = os.path.dirname(TU)
REPO = os.path.dirname(os.path.dirname(KATALOG))
for _s in (os.path.join(REPO, "tools"), os.path.join(REPO, "swiat", "test_walki_roblox")):
    if _s not in sys.path:
        sys.path.insert(0, _s)
from studio_mcp import StudioMCP  # noqa: E402
from cel_studio import MIEJSCE, wybierz_studio  # noqa: E402

KOD = r'''
if game.PlaceId ~= __MIEJSCE__ then return "STOP: inne miejsce" end
if game:GetService("RunService"):IsRunning() then return "STOP: tryb Play" end
local HS = game:GetService("HttpService")
local k = workspace:FindFirstChild("TestWalki2")
if not k or k:GetAttribute("Wygenerowane") ~= true then return "STOP: brak kontenera" end
local folder = game:GetService("ReplicatedStorage"):FindFirstChild("KotyRasSwiat")
if not folder then return "STOP: brak ReplicatedStorage.KotyRasSwiat" end
-- moduł świeżo z tekstu (loadstring): require w trybie Edit pamięta pierwszą wczytaną wersję modułu
local zrodlo = __ZRODLO__ or k.Moduly.Aktorzy.Source
local f, e = loadstring(zrodlo)
if not f then return "BLAD skladni: " .. tostring(e) end
setfenv(f, setmetatable({ script = k.Moduly.Aktorzy }, { __index = getfenv() }))
local A = f()
local szablony = k.Aktorzy
local w = { rasy = {}, bledy = {} }
local function blad(s) table.insert(w.bledy, s) end

local function widoczne(m)
	local t = {}
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 and d.Name ~= "HumanoidRootPart" then table.insert(t, d) end
	end
	return t
end
local function kosci(m)
	local t = {}
	for _, c in m:GetChildren() do
		if c:IsA("BasePart") and c:FindFirstChildOfClass("Motor6D") then t[c.Name] = c end
	end
	return t
end
local function punkty(m)
	local n = 0
	for _, d in m:GetDescendants() do if d:IsA("Attachment") and d.Name:sub(1, 6) == "Punkt_" then n += 1 end end
	return n
end
local function grupy(m)
	local t = {}
	for _, g in m:GetChildren() do if g:IsA("Model") then t[g.Name] = #widoczne(g) end end
	return t
end
-- kość bryły we wzorze rasy: spaw z kością albo rodzic
local function koscWzoru(p, kw)
	for _, x in p:GetChildren() do
		if x:IsA("WeldConstraint") or (x:IsA("JointInstance") and not x:IsA("Motor6D")) then
			local inny = if x.Part0 == p then x.Part1 else x.Part0
			if inny and kw[inny.Name] == inny then return inny end
		end
	end
	return if p.Parent and kw[p.Parent.Name] == p.Parent then p.Parent else nil
end

-- grupa broni szablonu każdej klasy (kot): kostur Kota-Maga, kij z kamieniem, proca
local BRON_SZABLONU = { mag = "kot_mag_kostur", wojownik = "kij_z_kamieniem_kot", zwiadowca = "proca_kot" }
for _, klucz in { "mag", "wojownik", "zwiadowca" } do
	local sz = szablony:FindFirstChild(klucz)
	if sz and not sz:FindFirstChild("Tail") then blad(klucz .. ": szablon walki nie jest kotem (brak kości Tail)") end
	if not sz then blad("brak szablonu " .. klucz) continue end
	local nSz = #widoczne(sz)
	-- bez rasy (false) i rasa nieistniejąca: jak szablon
	for _, r in { false, "NieMaTakiej" } do
		local m = A.model(klucz, { stroj = false, rasa = r })
		if m:GetAttribute("Rasa") ~= nil or #widoczne(m) ~= nSz then
			blad(klucz .. " rasa=" .. tostring(r) .. ": wygląd inny niż szablon (" .. #widoczne(m) .. " vs " .. nSz .. ")")
		end
		m:Destroy()
	end
	for _, wz in folder:GetChildren() do
		if not wz:IsA("Model") or wz.Name:sub(1, 5) ~= "Race_" then continue end
		local rasa = wz.Name:sub(6)
		local m = A.model(klucz, { stroj = false, rasa = rasa })
		local wiersz = { klucz = klucz, rasa = rasa, atrybut = m:GetAttribute("Rasa"), bryly = #widoczne(m),
			przeniesione = m:GetAttribute("RasaBryly"), grupy = grupy(m) }
		do
			local kw = kosci(wz)
			local wzorBryly = {}
			for _, d in wz:GetDescendants() do
				if d:IsA("BasePart") and d.Transparency < 1 and not kw[d.Name] and d.Name ~= "HumanoidRootPart" then
					table.insert(wzorBryly, d)
				end
			end
			local kr = klucz .. "/" .. rasa
			if m:GetAttribute("Rasa") ~= rasa then blad(kr .. ": brak atrybutu Rasa") end
			if m:GetAttribute("RasaBryly") ~= #wzorBryly then
				blad(("%s: przeniesiono %s z %d brył wzoru"):format(kr, tostring(m:GetAttribute("RasaBryly")), #wzorBryly))
			end
			local g = grupy(m)
			if g.kot_mag_kapelusz then blad(kr .. ": został kapelusz Maga") end
			if g[BRON_SZABLONU[klucz]] then blad(kr .. ": została broń szablonu " .. BRON_SZABLONU[klucz]) end
			local start
			for n in g do if n:sub(1, 13) == "BronStartowa_" then start = m[n] end end
			if not start then
				blad(kr .. ": brak broni startowej")
			else
				-- spawy do StaffPivot aktora; zasięg w pionie jak kostur szablonu (z dokładnością 0,05)
				local sp, zle = m:FindFirstChild("StaffPivot"), 0
				for _, d in widoczne(start) do
					local s = d:FindFirstChild("SpawBroni")
					if not (s and s.Part0 == sp) then zle += 1 end
				end
				if zle > 0 then blad(("%s: %d brył broni startowej bez spawu do StaffPivot"):format(kr, zle)) end
				local function pion(czesci, o)
					local od, doo = math.huge, -math.huge
					for _, c in czesci do
						local cf, r = c.CFrame, c.Size
						local pol = math.abs(cf.XVector.Y) * r.X / 2 + math.abs(cf.YVector.Y) * r.Y / 2 + math.abs(cf.ZVector.Y) * r.Z / 2
						od, doo = math.min(od, c.Position.Y - o - pol), math.max(doo, c.Position.Y - o + pol)
					end
					return od, doo
				end
				local a1, a2 = pion(widoczne(start), m.HumanoidRootPart.Position.Y)
				local b1, b2 = pion(widoczne(sz[BRON_SZABLONU[klucz]]), sz.HumanoidRootPart.Position.Y)
				wiersz.bron = { a1, a2, b1, b2 }
				if math.abs(a1 - b1) > 0.05 or math.abs(a2 - b2) > 0.05 then
					blad(("%s: broń startowa %.2f..%.2f, broń szablonu %.2f..%.2f"):format(kr, a1, a2, b1, b2))
				end
			end
			-- szkielet jak w szablonie
			local ks, km = kosci(sz), kosci(m)
			for n, c in ks do
				local a, b = c:FindFirstChildOfClass("Motor6D"), km[n] and km[n]:FindFirstChildOfClass("Motor6D")
				if not b or a.Name ~= b.Name or a.C0 ~= b.C0 or a.C1 ~= b.C1 then blad(kr .. ": staw " .. n) end
				if km[n] and km[n].Transparency < 1 then blad(kr .. ": widoczna kość " .. n) end
			end
			if punkty(m) ~= punkty(sz) then blad(kr .. ": punkty Punkt_* " .. punkty(m) .. " vs " .. punkty(sz)) end
			for _, d in m:GetDescendants() do
				if d:IsA("Animator") or d:IsA("AnimationController") or d:IsA("KeyframeSequence") then
					blad(kr .. ": w modelu jest " .. d.ClassName)
					break
				end
			end
			-- każda bryła ciała: spaw SpawRasy do kości aktora; reszta tylko w grupach broni
			local obce, spawy = 0, 0
			for _, d in widoczne(m) do
				local sp = d:FindFirstChild("SpawRasy")
				if sp then
					spawy += 1
					if not (sp:IsA("Weld") and km[sp.Part0.Name] == sp.Part0) then blad(kr .. ": spaw poza kością") break end
				elseif not (d:FindFirstAncestorWhichIsA("Model") and d:FindFirstAncestorWhichIsA("Model").Name:sub(1, 13) == "BronStartowa_") then
					obce += 1
				end
			end
			if obce > 0 then blad(("%s: %d brył spoza wzoru rasy i broni startowej"):format(kr, obce)) end
			-- położenie względem kości: z wzoru i z modelu (po nazwie bryły i kości, porównanie zbiorów)
			local mapa = {}
			for _, d in wzorBryly do
				local kz = koscWzoru(d, kw)
				if kz then
					local cf = kz.CFrame:ToObjectSpace(d.CFrame)
					local klu = kz.Name .. "/" .. d.Name
					mapa[klu] = mapa[klu] or {}
					table.insert(mapa[klu], cf)
				end
			end
			local maks = 0
			for _, d in widoczne(m) do
				local sp = d:FindFirstChild("SpawRasy")
				if sp then
					local cf = sp.Part0.CFrame:ToObjectSpace(d.CFrame)
					local najl = math.huge
					for _, c in mapa[sp.Part0.Name .. "/" .. d.Name] or {} do
						najl = math.min(najl, (c.Position - cf.Position).Magnitude + (1 - c.LookVector:Dot(cf.LookVector)))
					end
					maks = math.max(maks, najl)
				end
			end
			wiersz.odchylenie = maks
			if maks > 0.001 then blad(("%s: bryły przesunięte względem kości (do %.4f)"):format(kr, maks)) end
		end
		table.insert(w.rasy, wiersz)
		m:Destroy()
	end
end
-- strój próby (D-071): pusty (bez broni) + rasa → kostur szablonu; broń kowala → zostaje ta broń
local sp = workspace:FindFirstChild("StrojeProba")
local U = sp and sp:FindFirstChild("Moduly") and sp.Moduly:FindFirstChild("Ubieranie")
if U then
	local Um = require(U)
	local m = A.model("mag", { stroj = {}, rasa = "DarkElf" })
	local g = grupy(m)
	w.golas = { rasa = m:GetAttribute("Rasa"), grupy = g }
	local start = false
	for n in g do if n:sub(1, 13) == "BronStartowa_" then start = true end end
	if m:GetAttribute("Rasa") ~= "DarkElf" or not start or g.kot_mag_kostur then blad("strój pusty + rasa: " .. HS:JSONEncode(g)) end
	m:Destroy()
	local bronie = game:GetService("ReplicatedStorage"):FindFirstChild("BronieKlas")
	w.kowal = {}
	for _, klasa in { "mag", "zwiadowca" } do
		local idBroni
		for id, p in Um.D.przedmioty do
			if p.akcesorium and bronie and bronie:FindFirstChild(p.akcesorium.nazwa) and table.find(p.klasy or {}, klasa) then
				idBroni = id
				break
			end
		end
		if idBroni then
			local ok, m2 = pcall(A.model, klasa, { stroj = { idBroni }, rasa = "DarkElf" })
			if ok then
				local g2 = grupy(m2)
				w.kowal[klasa] = { id = idBroni, rasa = m2:GetAttribute("Rasa"), grupy = g2 }
				local maBron, start = false, false
				for n in g2 do
					if n:sub(1, 5) == "Bron_" then maBron = true end
					if n:sub(1, 13) == "BronStartowa_" then start = true end
				end
				if not maBron or start or g2[BRON_SZABLONU[klasa]] or m2:GetAttribute("Rasa") ~= "DarkElf" then
					blad(klasa .. ": broń kowala + rasa: " .. HS:JSONEncode(g2))
				end
				m2:Destroy()
			else
				w.kowal[klasa] = { id = idBroni, blad = tostring(m2) }
				blad(klasa .. ": broń kowala: " .. tostring(m2))
			end
		end
	end
end
return HS:JSONEncode(w)
'''


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    zrodlo = "nil"
    if "--zrodlo" in sys.argv:
        t = open(os.path.join(KATALOG, "zrodla", "Aktorzy.luau"), encoding="utf-8").read()
        poziom = 6
        while ("]" + "=" * poziom + "]") in t:
            poziom += 1
        zrodlo = "[" + "=" * poziom + "[" + t + "]" + "=" * poziom + "]"
    kod = KOD.replace("__MIEJSCE__", str(MIEJSCE)).replace("__ZRODLO__", zrodlo)
    with StudioMCP(timeout=180) as s:
        sid = wybierz_studio(s, None if "--studio" not in sys.argv else sys.argv[sys.argv.index("--studio") + 1])
        r = s.call("execute_luau", {"code": kod, "datamodel_type": "Edit", "studio_id": sid}, timeout=180)
    tekst = (r.get("text") or "").strip()
    if r.get("is_error") or tekst.startswith("STOP") or tekst.startswith("BLAD"):
        print(tekst[:1500])
        return 2 if tekst.startswith("STOP") else 1
    w = json.loads(tekst)
    for x in w["rasy"]:
        print("  %-9s %-8s rasa=%-8s brył %3d  przeniesione %-4s  odchylenie %s  grupy %s" % (
            x["klucz"], x["rasa"], x.get("atrybut") or "-", x["bryly"], x.get("przeniesione") or "-",
            ("%.5f" % x["odchylenie"]) if "odchylenie" in x else "-", ",".join(sorted(x["grupy"]))))
        if "bron" in x:
            print("            broń startowa w pionie %.2f..%.2f (kostur szablonu %.2f..%.2f)" % tuple(x["bron"]))
    if "golas" in w:
        print("  strój pusty + DarkElf:", w["golas"])
    if "kowal" in w:
        print("  broń kowala + DarkElf:", w["kowal"])
    for b in w["bledy"]:
        print("BŁĄD:", b)
    print("WYNIK:", "OK" if not w["bledy"] else "%d błędów" % len(w["bledy"]))
    return 0 if not w["bledy"] else 1


if __name__ == "__main__":
    sys.exit(main())
