#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bronie Maga i Zwiadowcy (swiat/postacie/bronie_klas.py), miecze Wojownika z puli (pula_wojownika.bronie_do_gry,
od 2.12.2026) i bronie setów Bagna i Dżungli (bronie_setow.bronie_do_gry, od 3.12.2026) → Roblox: zasoby Model z GLB i kontener
ReplicatedStorage/BronieKlas z gotowymi akcesoriami (Accessory: Handle + zaczep dłoni). Status: propozycja.

    python -B swiat/postacie/bronie_klas_roblox.py --sucho     # bez Studio: pliki, stan wgrań, plan
    python -B swiat/postacie/bronie_klas_roblox.py wgraj       # GLB → zasoby Model (Open Cloud przez Studio), prawo Use
    python -B swiat/postacie/bronie_klas_roblox.py wstaw       # insert_asset + akcesoria w ReplicatedStorage/BronieKlas
    python -B swiat/postacie/bronie_klas_roblox.py sprawdz     # tylko odczyt: co jest w kontenerze
    (--studio <studio_id>, gdy otwartych jest kilka okien Studio; --tylko id1,id2 — wybrane bronie)

Tarcze Wojownika (3.12.2026, tarcze_gra.py): akcesoria slotu OffHand z zaczepem LeftGripAttachment (Chwyt = „tarcza”), legendy
i Unique z częściami Swiec_* i efektami; korekta chwytu kota w atrybutach KotZaczep, KotPos, KotRot (świat: KotRasySwiatClient).
Ikony 2D legend, Unique i tarcz: rejestr bronie_efekty_ikony.json (atrybut Ikona).

Pliki: swiat/postacie/wynik/bronie_klas/przedmioty/<id>.glb (przebuduj.py bronie_klas) — folder wyników postaci
jest zatwierdzony w Studio do wgrywania; gdy Studio odrzuci plik, skrypt przerywa (nie szuka innego folderu).
Wgrywanie: konto osoby zalogowanej w Studio (MCP open_cloud_invoke), zgoda Karola z 14.11.2026 — modele i materiały
do gry B&C bez pytania, póki gra jest w testach; gra należy do innego konta, więc każdy zasób dostaje dla gry prawo
„Use”. Ochrona przed podwójnym wgraniem: stan w bronie_klas_zasoby.json zapisywany PRZED wysłaniem i zaraz po numerze
operacji; zasób już wgrany (albo wysyłka o nieznanym wyniku) nie jest wysyłany drugi raz. W pliku stanu nie ma
numeru konta.

Akcesorium w kontenerze (jedno na broń, nazwa = id modelu): Handle = MeshPart z importu (bez kolizji, Massless),
Attachment o nazwie zaczepu dłoni (RightGripAttachment, łuki LeftGripAttachment) w punkcie chwytu modelu
z Blendera — Humanoid:AddAccessory człowieka spawa broń od razu tak jak w bibliotece (ostrze do przodu przy
zwisającej ręce). Kot: korekta chwytu według rodzaju (zaczep kota, pos, rot) jest w wynik/bronie_klas/ekwipunek.json
(jak w puli wojownika) — spawanie do łapy kota to osobny krok z Pawłem. Atrybuty: Wygenerowane, Zrodlo, IdPrzedmiotu,
Nazwa, Klasa, Chwyt, Lapa, Zestaw, Ikona, ZasobModelu. Przedmiot zestawu: słabe PointLight „Poswiata”.
Orientację siatki po imporcie mierzy skrypt (EditableMesh: środek ciężkości wierzchołków względem skrzynki,
porównany z GLB), zamiast zakładać, jak importer obraca glTF.

Zasady (wspólne miejsce Team Create): każdy kod sprawdza game.PlaceId i tryb Edit; ruszany jest tylko własny kontener
(obiekt o tej nazwie bez atrybutu Wygenerowane → STOP); punkty historii przed i po; nic nie jest zapisywane ani
publikowane, Lighting nietknięty; nic nie trafia do Workspace, walki, sklepu ani kotów Pawła.
"""
import argparse
import hashlib
import json
import os
import sys
import time

sys.dont_write_bytecode = True
TU = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TU))
if REPO not in sys.path:
    sys.path.insert(0, REPO)
MIEJSCE = 129485428021967
KONTENER = "BronieKlas"
STAN = os.path.join(TU, "bronie_klas_zasoby.json")
WYNIK = os.path.join(TU, "wynik", "bronie_klas")
ZRODLO = ("swiat/postacie/bronie_klas.py (Karol 27.11.2026): bronie Maga i Zwiadowcy, pula Lv 1-10 — modele według "
          "ikon z Higgsfield, propozycja; integracja z ekwipunkiem osobno")
OPERACJA_MAX, MODERACJA_MAX = 180, 300

NAGLOWEK = ('if game.PlaceId ~= %d then return "STOP: inne miejsce (PlaceId " .. tostring(game.PlaceId) .. ")" end\n'
            'if game:GetService("RunService"):IsRunning() then return "STOP: Studio jest w trybie Play — tylko Edit" end\n'
            % MIEJSCE)

KONTENER_KOD = r'''
local RS = game:GetService("ReplicatedStorage")
local k = RS:FindFirstChild("__K__")
if k and k:GetAttribute("Wygenerowane") ~= true then
	return "STOP: w ReplicatedStorage jest obiekt '__K__' bez atrybutu Wygenerowane — nie ruszam cudzej pracy"
end
game:GetService("ChangeHistoryService"):SetWaypoint("__K__: przed (__CO__)")
if not k then
	k = Instance.new("Folder")
	k.Name = "__K__"
	k.Parent = RS
end
k:SetAttribute("Wygenerowane", true)
k:SetAttribute("Zrodlo", "__ZRODLO__")
return "OK"
'''

PRZED_WSTAWIENIEM = r'''
local k = game:GetService("ReplicatedStorage"):FindFirstChild("__K__")
if not k or k:GetAttribute("Wygenerowane") ~= true then return "STOP: brak kontenera" end
local stary = k:FindFirstChild("__IMPORT__")
if stary then stary:Destroy() end -- pozostałość nieudanego ustawienia (tylko we własnym kontenerze)
return "OK"
'''

# pomiar siatki z importu (tylko odczyt): rozmiar, skrzynka i środek ciężkości unikalnych wierzchołków
POMIAR = r'''
local HS = game:GetService("HttpService")
local AS = game:GetService("AssetService")
local k = game:GetService("ReplicatedStorage"):FindFirstChild("__K__")
local imp = k and k:FindFirstChild("__IMPORT__")
if not imp then return HS:JSONEncode({ blad = "brak __IMPORT__ w __K__" }) end
local siatki, nazwy = {}, {}
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") then table.insert(siatki, d) table.insert(nazwy, d.Name) end
end
-- broń z efektami (3.12.2026): kilka siatek, bryła główna po nazwie (__GLOWNA__); zwykła broń: dokładnie jedna
local mp = nil
if "__GLOWNA__" ~= "" then
	for _, d in siatki do
		if d.Name == "__GLOWNA__" then mp = d end
	end
	if not mp then return HS:JSONEncode({ blad = "import bez siatki __GLOWNA__ (są: " .. table.concat(nazwy, ", ") .. ")" }) end
elseif #siatki ~= 1 then
	return HS:JSONEncode({ blad = "import ma " .. #siatki .. " siatek (oczekiwana 1)" })
else
	mp = siatki[1]
end
local w = { siatka = mp.Name, siatki = nazwy, klasa = imp.ClassName, size = { mp.Size.X, mp.Size.Y, mp.Size.Z },
	meshsize = { mp.MeshSize.X, mp.MeshSize.Y, mp.MeshSize.Z },
	sa = mp:FindFirstChildWhichIsA("SurfaceAppearance") ~= nil, tekstura = mp.TextureID ~= "" }
local ok, em = pcall(function()
	return AS:CreateEditableMeshAsync(Content.fromUri(mp.MeshId))
end)
if not ok or not em then
	w.blad_mesh = tostring(em)
	return HS:JSONEncode(w)
end
local mn, mx = Vector3.new(math.huge, math.huge, math.huge), Vector3.new(-math.huge, -math.huge, -math.huge)
local suma, n, byly = Vector3.zero, 0, {}
for _, v in em:GetVertices() do
	local p = em:GetPosition(v)
	mn, mx = mn:Min(p), mx:Max(p)
	local klucz = string.format("%.3f,%.3f,%.3f", p.X, p.Y, p.Z)
	if not byly[klucz] then
		byly[klucz] = true
		suma += p
		n += 1
	end
end
pcall(function() em:Destroy() end)
local c = (mn + mx) / 2
local sr = suma / math.max(n, 1)
w.unikalnych = n
w.skrzynka = { mx.X - mn.X, mx.Y - mn.Y, mx.Z - mn.Z }
w.srodek = { c.X, c.Y, c.Z }
w.ciezkosc = { sr.X - c.X, sr.Y - c.Y, sr.Z - c.Z }
return HS:JSONEncode(w)
'''

# akcesorium z importu: Handle + zaczep dłoni (CFrame z Pythona), atrybuty, poświata zestawu; import usunięty
USTAW = r'''
local HS = game:GetService("HttpService")
local P = HS:JSONDecode(__JSON__)
local k = game:GetService("ReplicatedStorage"):FindFirstChild("__K__")
local imp = k and k:FindFirstChild(P.import)
if not imp then return "STOP: brak " .. P.import end
local mp = nil
for _, d in imp:GetDescendants() do
	if d:IsA("MeshPart") and (P.glowna == nil or d.Name == P.glowna) then mp = d break end
end
if not mp then return "STOP: import bez MeshPart" end
-- broń z efektami (swiat/efekty_broni/README.md): pozostałe siatki importu — położenie względem bryły głównej
-- zmierzone PRZED ustawieniem uchwytu w zerze
local dzieci = {}
if P.efekty then
	for _, d in imp:GetDescendants() do
		if d:IsA("MeshPart") and d ~= mp then
			table.insert(dzieci, { czesc = d, wzgl = mp.CFrame:ToObjectSpace(d.CFrame) })
		end
	end
end
local stary = k:FindFirstChild(P.id)
if stary then stary:Destroy() end
local acc = Instance.new("Accessory")
acc.Name = P.id
for nazwa, wartosc in P.atrybuty do
	acc:SetAttribute(nazwa, wartosc)
end
mp.Name = "Handle"
mp.Anchored = false
mp.CanCollide = false
mp.CanTouch = false
mp.CanQuery = false
mp.Massless = true
if P.size then
	mp.Size = Vector3.new(P.size[1], P.size[2], P.size[3])
end
local skala = 1
if P.size then
	skala = P.size[1] / math.max(mp.Size.X, 1e-4)
end
mp.CFrame = CFrame.new()
for _, d in mp:GetChildren() do
	if d:IsA("Attachment") or d:IsA("Weld") or d:IsA("WeldConstraint") or d:IsA("Motor6D") then d:Destroy() end
end
if P.efekty then
	local E = P.efekty
	for _, c in dzieci do
		local d, wzgl = c.czesc, c.wzgl
		if skala ~= 1 then
			d.Size *= skala
			wzgl = CFrame.new(wzgl.Position * skala) * wzgl.Rotation
		end
		for _, x in d:GetChildren() do
			if x:IsA("Attachment") or x:IsA("JointInstance") or x:IsA("WeldConstraint") then x:Destroy() end
		end
		d.Anchored = false
		d.CanCollide, d.CanTouch, d.CanQuery, d.Massless = false, false, false, true
		d.CastShadow = false
		local opis = E.czesci[d.Name] or {}
		if opis.neon then
			d.Material = Enum.Material.Neon
			d.Color = Color3.fromHex(opis.neon)
			d.TextureID = ""
			for _, x in d:GetChildren() do
				if x:IsA("SurfaceAppearance") then x:Destroy() end
			end
		end
		for _, a in { "Puls", "Migotanie", "Orbita", "Wir" } do
			if opis[a] ~= nil then d:SetAttribute(a, opis[a]) end
		end
		d.CFrame = wzgl
		d.Parent = mp
		local w = Instance.new("Weld")
		w.Name = "RuchEfektu" -- w samej części: Aktorzy walki usuwa spawy będące dziećmi uchwytu
		w.Part0, w.Part1, w.C0 = mp, d, wzgl
		w.Parent = d
	end
	for nazwa, z in E.zaczepy do
		local a = Instance.new("Attachment")
		a.Name = nazwa
		a.CFrame = CFrame.new(z.pos[1], z.pos[2], z.pos[3]) * CFrame.fromOrientation(math.rad(z.rot[1]), math.rad(z.rot[2]), math.rad(z.rot[3]))
		a.Parent = mp
	end
	mp:SetAttribute("Rzadkosc", E.rzadkosc)
	mp:SetAttribute("KolorEfektu", Color3.fromHex(E.kolor))
	mp:SetAttribute("KolorEfektu2", Color3.fromHex(E.kolor2))
	mp:SetAttribute("Efekty", E.efekty)
	mp:SetAttribute("OrbitaPredkosc", E.orbita)
	mp:SetAttribute("PromienEfektu", E.promien)
	mp:AddTag(E.tag)
end
-- cięciwa łuku (3.12.2026): nie ma jej w siatce — zaczepy Cieciwa_Gora, Cieciwa_Dol, Cieciwa_Srodek, ruchomy
-- Cieciwa_Naciag (w spoczynku = Srodek) i dwa Beam (Gora → Naciag → Dol) w samym uchwycie, więc każdy klon uchwytu
-- (przymierzalnia, świat, walka) ma prostą cięciwę; w walce naciąga ją łapa (swiat/test_walki2/zrodla/CieciwaLuku.luau).
-- Łuki z efektami mają zaczepy z <id>_efekty.json, a ich sztywna siatka „Cieciwa” znika.
local cieciwa = ""
if P.cieciwa then
	local Cc = P.cieciwa
	local pre = Cc.prefiks or "Cieciwa" -- łuk: Cieciwa_*, proca: Guma_* (Gora/Dol = końce ramion widełek)
	local stara = mp:FindFirstChild("Cieciwa")
	if stara and stara:IsA("BasePart") then stara:Destroy() end
	local function zaczepCieciwy(nazwa, pos)
		local a = mp:FindFirstChild(nazwa)
		if pos then
			if not (a and a:IsA("Attachment")) then
				a = Instance.new("Attachment")
				a.Name = nazwa
				a.Parent = mp
			end
			a.CFrame = CFrame.new(pos[1], pos[2], pos[3])
		end
		return if a and a:IsA("Attachment") then a else nil
	end
	local g, d = zaczepCieciwy(pre .. "_Gora", Cc.gora), zaczepCieciwy(pre .. "_Dol", Cc.dol)
	local s = zaczepCieciwy(pre .. "_Srodek", Cc.srodek)
	if g and d then
		if not s then
			s = zaczepCieciwy(pre .. "_Srodek", { (g.Position.X + d.Position.X) / 2, (g.Position.Y + d.Position.Y) / 2,
				(g.Position.Z + d.Position.Z) / 2 })
		end
		local n = zaczepCieciwy(pre .. "_Naciag", { s.Position.X, s.Position.Y, s.Position.Z })
		for _, para in { { pre .. "_Gorna", g, n }, { pre .. "_Dolna", n, d } } do
			local b = Instance.new("Beam")
			b.Name = para[1]
			b.Attachment0, b.Attachment1 = para[2], para[3]
			b.Color = ColorSequence.new(Color3.fromHex(Cc.kolor))
			b.Transparency = NumberSequence.new(0)
			b.Width0, b.Width1 = Cc.szerokosc, Cc.szerokosc
			b.FaceCamera = true
			b.Segments = 1
			b.Texture = ""
			b.LightInfluence = if Cc.swieci then 0 else 1
			b.LightEmission = if Cc.swieci then 0.6 else 0
			b.Parent = mp
		end
		-- proca: kieszonka i kamyk — części uchwytu ze spawem RuchEfektu w sobie (Aktorzy walki usuwa spawy będące
		-- dziećmi uchwytu, świat nie dokłada drugiego spawu do łapy); w walce przesuwa je CieciwaLuku
		local function ruchoma(nazwa, opis, ksztalt)
			-- koszyczek jako osobna siatka w GLB (opis.siatka, 5.12.2026): MeshPart z importu zamiast kulki; jego środek =
			-- Guma_Srodek (siatka zbudowana wokół tego punktu), więc spaw o tym samym C0 co kulka — CieciwaLuku bez zmian
			local c = nil
			if opis.siatka then
				for _, x in imp:GetDescendants() do
					if x:IsA("MeshPart") and x.Name == opis.siatka and x ~= mp then
						c = x
						break
					end
				end
			end
			if c then
				for _, x in c:GetChildren() do
					if x:IsA("Attachment") or x:IsA("JointInstance") or x:IsA("WeldConstraint") then x:Destroy() end
				end
				if skala ~= 1 then c.Size *= skala end
				c.Name = nazwa
				c.Anchored = false
				c.CanCollide, c.CanTouch, c.CanQuery, c.Massless, c.CastShadow = false, false, false, true, false
			else
				c = Instance.new("Part")
				c.Name = nazwa
				c.Size = Vector3.new(opis.rozmiar[1], opis.rozmiar[2], opis.rozmiar[3])
				c.Color = Color3.fromHex(opis.kolor)
				c.Material = if ksztalt == "kamyk" then Enum.Material.Slate else Enum.Material.SmoothPlastic
				c.Anchored = false
				c.CanCollide, c.CanTouch, c.CanQuery, c.Massless, c.CastShadow = false, false, false, true, false
				local sm = Instance.new("SpecialMesh")
				sm.MeshType = Enum.MeshType.Sphere
				sm.Parent = c
			end
			c.CFrame = CFrame.new(s.Position)
			local w = Instance.new("Weld")
			w.Name = "RuchEfektu"
			w.Part0, w.Part1, w.C0 = mp, c, CFrame.new(s.Position)
			w.Parent = c
			c.Parent = mp
		end
		if Cc.kieszonka then
			ruchoma(pre .. "_Kieszonka", Cc.kieszonka, "kieszonka")
		end
		if Cc.kamyk then
			ruchoma(pre .. "_Kamyk", Cc.kamyk, "kamyk")
		end
		mp:SetAttribute(pre, true)
		cieciwa = string.format("; %s %.2f st (Beam ×2%s)", pre, (g.Position - d.Position).Magnitude,
			if Cc.kieszonka then ", kieszonka" else "")
	else
		cieciwa = "; UWAGA: cięciwa bez zaczepów Cieciwa_Gora / Cieciwa_Dol"
	end
end
local att = Instance.new("Attachment")
att.Name = P.zaczep
att.CFrame = CFrame.new(P.pos[1], P.pos[2], P.pos[3]) * CFrame.fromOrientation(math.rad(P.rot[1]), math.rad(P.rot[2]), math.rad(P.rot[3]))
att.Parent = mp
if P.poswiata then
	local l = Instance.new("PointLight")
	l.Name = "Poswiata"
	l.Color = Color3.fromHex(P.poswiata)
	l.Brightness = 0.6
	l.Range = 5
	l.Shadows = false
	l.Parent = mp
end
mp.Parent = acc
acc.Parent = k
imp:Destroy()
local sa = mp:FindFirstChildWhichIsA("SurfaceAppearance")
-- 6.12.2026 (Paweł: „broń szara, bez tekstury”): materiał modeli z teksturą przychodzi z zasobu z maską świecenia
-- rbxassetid://5 (taki zasób nie istnieje) — Roblox odrzuca wtedy cały materiał i broń jest szara; maskę czyścimy
if sa then
	pcall(function()
		if sa.EmissiveMaskContent.Uri == "rbxassetid://5" then
			sa.EmissiveMaskContent = Content.none
		end
	end)
end
return string.format("OK %s: Handle %.2f×%.2f×%.2f, %s, %s %s%s%s", acc.Name, mp.Size.X, mp.Size.Y, mp.Size.Z,
	sa and "SurfaceAppearance" or (mp.TextureID ~= "" and "TextureID" or "BEZ TEKSTURY"), att.Name,
	tostring(att.Position), if P.efekty then string.format("; efekty: %d części, tag %s", #dzieci, P.efekty.tag) else "",
	cieciwa)
'''

SPRAWDZ = r'''
local HS = game:GetService("HttpService")
local k = game:GetService("ReplicatedStorage"):FindFirstChild("__K__")
if not k then return HS:JSONEncode({ kontener = false }) end
local w = { kontener = true, wygenerowane = k:GetAttribute("Wygenerowane") == true, zrodlo = k:GetAttribute("Zrodlo"),
	elementy = {} }
for _, c in k:GetChildren() do
	local h = c:FindFirstChild("Handle")
	local att = h and h:FindFirstChildWhichIsA("Attachment")
	local sa = h and h:FindFirstChildWhichIsA("SurfaceAppearance")
	table.insert(w.elementy, { n = c.Name, k = c.ClassName, handle = h and h.ClassName or nil,
		size = h and { h.Size.X, h.Size.Y, h.Size.Z } or nil, zaczep = att and att.Name or nil,
		pos = att and { att.Position.X, att.Position.Y, att.Position.Z } or nil,
		rot = att and { att.Orientation.X, att.Orientation.Y, att.Orientation.Z } or nil,
		sa = sa ~= nil, chwyt = c:GetAttribute("Chwyt"), ikona = c:GetAttribute("Ikona"),
		zasob = c:GetAttribute("ZasobModelu"), swiatlo = h and h:FindFirstChildWhichIsA("PointLight") ~= nil })
end
return HS:JSONEncode(w)
'''

KONIEC_KOD = r'''
game:GetService("ChangeHistoryService"):SetWaypoint("__K__: po (__CO__)")
local k = game:GetService("ReplicatedStorage"):FindFirstChild("__K__")
local opis = {}
for _, c in k and k:GetChildren() or {} do
	table.insert(opis, c.Name)
end
return "OK: " .. table.concat(opis, ", ")
'''


def kod(szablon, **zm):
    for k, v in dict(K=KONTENER, ZRODLO=ZRODLO, **zm).items():
        szablon = szablon.replace("__%s__" % k, v)
    return szablon


def sha256(sciezka):
    h = hashlib.sha256()
    with open(sciezka, "rb") as f:
        for kawalek in iter(lambda: f.read(1 << 20), b""):
            h.update(kawalek)
    return h.hexdigest()


def stan():
    if os.path.isfile(STAN):
        with open(STAN, encoding="utf-8") as f:
            return json.load(f)
    return {}


def zapisz_stan(s):
    s = dict(s)
    s["opis"] = ("Zasoby Model broni Maga i Zwiadowcy (GLB z wynik/bronie_klas/przedmioty), mieczy Wojownika (GLB z "
                 "wynik/pula_wojownika_<zestaw>/przedmioty) i broni setów (wynik/bronie_<kraina>/przedmioty) wgrane "
                 "do Roblox przez Studio. "
                 "Pisze swiat/postacie/bronie_klas_roblox.py — nie edytować ręcznie.")
    s["zgoda"] = "Karol 2026-11-14: modele i materiały do gry B&C bez pytania, póki gra jest w testach"
    tmp = STAN + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(s, ensure_ascii=False, indent=2) + "\n")
    for proba in range(20):                                   # edytor albo antywirus bywa, że trzyma plik przez chwilę
        try:
            os.replace(tmp, STAN)
            return
        except PermissionError:
            if proba == 19:
                raise
            time.sleep(0.5)


def bronie(tylko=None):
    from swiat.postacie import bronie_klas as BK
    wynik = []
    from swiat.postacie import bronie_gladkie as BGL
    for id_, nazwa, klasa, chwyt, klucz, zestaw in BK.BRONIE:
        if tylko and id_ not in tylko:
            continue
        glb_gl = os.path.join(BGL.WYNIK, id_ + ".glb")        # 5.12.2026: model gładki z ikony (bronie_gladkie_proce.py)
        wynik.append({"id": id_, "nazwa": nazwa, "klasa": klasa, "chwyt": chwyt, "klucz": klucz, "zestaw": zestaw,
                      "glb": glb_gl if (id_ in BGL.BRONIE and os.path.isfile(glb_gl)) else
                      os.path.join(WYNIK, "przedmioty", id_ + ".glb"),
                      "lapa": "lewa" if chwyt == "luk" else "prawa",
                      "zaczep": "LeftGripAttachment" if chwyt == "luk" else "RightGripAttachment",
                      "zrodlo": "swiat/postacie/bronie_klas.py"})
    # miecze Wojownika z puli Lv 1–10 (D-207 etap 3, 2.12.2026): modele z pula_wojownika.py, ten sam kontener
    from swiat.postacie import pula_wojownika as PW
    for id_, nazwa, klasa, chwyt, glb, _ekw, zestaw in PW.bronie_do_gry():
        if tylko and id_ not in tylko:
            continue
        glb_gl = os.path.join(BGL.WYNIK, id_ + ".glb")        # 6.12.2026 (D-243): model gładki z ikony pod tym samym id
        gladki = id_ in BGL.BRONIE and os.path.isfile(glb_gl)
        wynik.append({"id": id_, "nazwa": nazwa, "klasa": klasa, "chwyt": chwyt, "klucz": None, "zestaw": zestaw,
                      "glb": glb_gl if gladki else glb, "lapa": "prawa", "zaczep": "RightGripAttachment",
                      "zrodlo": "swiat/postacie/bronie_gladkie_las_reszta.py" if gladki else
                      "swiat/postacie/pula_wojownika.py"})
    # bronie setów Bagna i Dżungli (3.12.2026): modele z bronie_<kraina>.py, ikona z UI, ten sam kontener
    from swiat.postacie import bronie_setow as BS
    ikony = BS.ikony_roblox()
    ikony_efektow = ikony                                 # (rejestr ikon legend, Unique i tarcz scala ikony_roblox)
    for s in BS.bronie_do_gry():
        if tylko and s["id"] not in tylko:
            continue
        lewa = s["chwyt"] == "luk"
        wynik.append({"id": s["id"], "nazwa": s["nazwa"], "klasa": s["klasa"], "chwyt": s["chwyt"],
                      "klucz": s["ikona_klucz"], "zestaw": False, "glb": s["glb"],
                      "lapa": "lewa" if lewa else "prawa", "zaczep": "LeftGripAttachment" if lewa else
                      "RightGripAttachment", "zrodlo": "swiat/postacie/%s.py" % BS.KRAINY[s["kraina"]]["modul"],
                      "ikona": (ikony.get(s["ikona_klucz"]) or {}).get("obraz", ""),
                      "dodatki": {"Rodzaj": s["rodzaj"], "Rzadkosc": s["rzadkosc"], "Kraina": s["kraina"],
                                  "Set": s["set"]}})
    # bronie z efektami — Unique i legendy (3.12.2026, swiat/efekty_broni/README.md): GLB z kilkoma siatkami
    # (bryła główna = id, Swiec_*, Orbita_*), dane gry i efekty z wynik/bronie_gladkie/<id>_efekty.json
    from swiat.postacie import bronie_gladkie_unique as BGU
    for e in BGU.bronie_do_gry():
        if tylko and e["id"] not in tylko:
            continue
        d, g = e["dane"], e["dane"]["gra"]
        lewa = g["chwyt"] == "luk"
        wynik.append({"id": e["id"], "nazwa": d["nazwa"], "klasa": g["klasa"], "chwyt": g["chwyt"], "klucz": None,
                      "zestaw": False, "glb": e["glb"], "lapa": "lewa" if lewa else "prawa",
                      "zaczep": "LeftGripAttachment" if lewa else "RightGripAttachment",
                      "zrodlo": "swiat/postacie/bronie_gladkie_unique.py (wzór efektów: swiat/efekty_broni)",
                      "ikona": g.get("ikona_roblox") or "", "glowna": g.get("glowna") or e["id"], "efekty": d,
                      "dodatki": {"Rodzaj": g["rodzaj"], "Rzadkosc": d["rzadkosc"], "Kraina": g.get("kraina") or "",
                                  "Set": d.get("set") or ""}})
    # broń startowa Wojownika (6.12.2026, D-240): Kamień na Kijku — model gładki z ikony, jedna siatka, prawa łapa
    from swiat.postacie import bronie_gladkie_startowe as BGS
    for g in BGS.bronie_do_gry():
        if tylko and g["id"] not in tylko:
            continue
        wynik.append({"id": g["id"], "nazwa": g["nazwa"], "klasa": g["klasa"], "chwyt": g["chwyt"], "klucz": None,
                      "zestaw": False, "glb": g["glb"], "lapa": "prawa", "zaczep": "RightGripAttachment",
                      "zrodlo": "swiat/postacie/bronie_gladkie_startowe.py", "ikona": g["ikona_roblox"] or "",
                      "dodatki": {"Rodzaj": g["rodzaj"], "Rzadkosc": "zwykly", "Kraina": "", "Set": ""}})
    # tarcze Wojownika (3.12.2026, tarcze_gra.py): lewa łapa kota (LeftGripAttachment), jedna siatka albo siatka główna +
    # Swiec_* z efektami (legendy i Unique); korekta chwytu kota w atrybutach (świat: KotRasySwiatClient kładzie tarczę
    # bez danych strojów — te same liczby co w katalogu: zaczep, pos, rot w układzie biblioteki postaci)
    from swiat.postacie import tarcze_gra as TG
    for t in TG.tarcze_do_gry():
        if tylko and t["id"] not in tylko:
            continue
        k = t["kot"]
        w = {"id": t["id"], "nazwa": t["nazwa"], "klasa": t["klasa"], "chwyt": "tarcza", "klucz": None, "zestaw": False,
             "glb": t["glb"], "lapa": "lewa", "zaczep": "LeftGripAttachment",
             "zrodlo": "swiat/postacie/tarcze_gra.py (modele: bronie_gladkie_tarcze.py)",
             "ikona": (ikony_efektow.get(t["id"]) or {}).get("obraz", ""),
             "dodatki": {"Rodzaj": "tarcza", "Rzadkosc": t["rzadkosc"], "Kraina": t["kraina"] or "", "Set": t["zestaw"],
                         "Slot": "OffHand", "KotZaczep": k["zaczep"],
                         "KotPos": ",".join(repr(float(x)) for x in k["pos"]),
                         "KotRot": ",".join(repr(float(x)) for x in k["rot"])}}
        if t["efekty"]:
            w["glowna"], w["efekty"] = t["id"], t["efekty"]
        wynik.append(w)
    for b in wynik:                                       # cięciwa łuku poza siatką (3.12.2026)
        b["cieciwa"] = cieciwa_broni(b)
        # koszyczek procy jako osobna siatka w GLB (5.12.2026): bryła główna po nazwie, koszyczek idzie do uchwytu
        if ((b["cieciwa"] or {}).get("kieszonka") or {}).get("siatka") and not b.get("glowna"):
            b["glowna"] = b["id"]
    return wynik


def glb_ciezkosc(sciezka, siatka=None):
    """(skrzynka min, max, środek ciężkości unikalnych wierzchołków względem środka skrzynki) z GLB — wszystkich
    siatek albo tylko siatki o nazwie `siatka` (broń z efektami: bryła główna)."""
    import struct
    with open(sciezka, "rb") as f:
        b = f.read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    binz = b[20 + n + 8:]
    pkt = set()
    for m in j["meshes"]:
        if siatka and m.get("name") != siatka:
            continue
        for pr in m["primitives"]:
            acc = j["accessors"][pr["attributes"]["POSITION"]]
            bv = j["bufferViews"][acc["bufferView"]]
            off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
            krok = bv.get("byteStride", 12)
            for i in range(acc["count"]):
                x, y, z = struct.unpack_from("<3f", binz, off + i * krok)
                pkt.add((round(x, 3), round(y, 3), round(z, 3)))
    mn = [min(p[i] for p in pkt) for i in range(3)]
    mx = [max(p[i] for p in pkt) for i in range(3)]
    c = [(mn[i] + mx[i]) / 2 for i in range(3)]
    sr = [sum(p[i] for p in pkt) / len(pkt) - c[i] for i in range(3)]
    return mn, mx, sr


# obroty, którymi importer mógł przenieść układ GLB do układu siatki w Roblox (wszystkie zachowują osie)
KANDYDACI = {"bez_obrotu": (1, 1, 1), "Y180": (-1, 1, -1), "X180": (1, -1, -1), "Z180": (-1, -1, 1)}


def ocen_obrot(oczek, zmierz, rozm_oczek=None, rozm_zmierz=None):
    """Błąd dopasowania środka ciężkości (względem skrzynki) dla każdego kandydata: {nazwa: błąd}. Pomiar
    przeliczony na skalę GLB (gdyby importer zmienił jednostki), oś po osi."""
    k = [1.0, 1.0, 1.0]
    if rozm_oczek and rozm_zmierz:
        k = [rozm_oczek[i] / rozm_zmierz[i] if rozm_zmierz[i] > 1e-4 else 1.0 for i in range(3)]
    zm = [zmierz[i] * k[i] for i in range(3)]
    return {n: sum((zm[i] - z[i] * oczek[i]) ** 2 for i in range(3)) ** 0.5 for n, z in KANDYDACI.items()}


def uchwyt(oczek_mn, oczek_mx, obrot):
    """Zaczep dłoni w układzie Handle: pozycja = punkt chwytu modelu (0, 0, 0 z Blendera) w układzie siatki
    (środek skrzynki = 0), obrót = M · Ry(180) (biblioteka: przód +Z, lewa +X; zaczep R15 obrócony o −90° w X)."""
    z = KANDYDACI[obrot]
    c = [(oczek_mn[i] + oczek_mx[i]) / 2 for i in range(3)]
    pos = [round(-c[i] * z[i], 4) + 0.0 for i in range(3)]
    rot = {"bez_obrotu": (0, 180, 0), "Y180": (0, 0, 0), "X180": (0, 0, 180), "Z180": (180, 0, 0)}[obrot]
    return pos, list(rot)


# obrót importera → zamiana kątów zaczepu (Ry·Rx·Rz) przy sprzężeniu obrotem o 180°: oś obrotu zmienia znak tam,
# gdzie obrót odwraca oś (Y180: X i Z, X180: Y i Z, Z180: X i Y)
ZNAKI_KATOW = {"bez_obrotu": (1, 1, 1), "Y180": (-1, 1, -1), "X180": (1, -1, -1), "Z180": (-1, -1, 1)}


def efekty_uchwytu(ef, oczek_mn, oczek_mx, obrot):
    """Dane efektów dla USTAW: zaczepy Efekt_* w układzie uchwytu (jak zaczep chwytu: punkt minus środek skrzynki
    bryły głównej, obrót importera), części (neon, puls, orbita z mnożnikiem Keplera, wir), atrybuty uchwytu."""
    z = KANDYDACI[obrot]
    k = ZNAKI_KATOW[obrot]
    c = [(oczek_mn[i] + oczek_mx[i]) / 2 for i in range(3)]
    zaczepy = {}
    for n, v in ef["zaczepy"].items():
        zaczepy[n] = {"pos": [round((v["pos"][i] - c[i]) * z[i], 4) for i in range(3)],
                      "rot": [round(v["rot"][i] * k[i], 3) + 0.0 for i in range(3)]}
    orb = {n: v for n, v in ef["czesci"].items() if v.get("orbita")}
    r_min = min((v.get("promien") or 1.0) for v in orb.values()) if orb else 1.0
    czesci = {}
    for n, v in ef["czesci"].items():
        o = {}
        if v.get("neon"):
            o["neon"] = v["neon"]
            o["Puls"] = float(v.get("puls", 0.3))
            if v.get("migotanie"):
                o["Migotanie"] = True
        if v.get("orbita"):
            kep = (r_min / v["promien"]) ** 1.5 if (ef.get("orbita") or {}).get("kepler") and v.get("promien") else 1.0
            o["Orbita"] = round(float(v["orbita"]) * kep, 3)
        if v.get("wir"):
            o["Wir"] = float(v["wir"])
        czesci[n] = o
    return {"zaczepy": zaczepy, "czesci": czesci, "rzadkosc": ef["rzadkosc"], "kolor": ef["kolor_efektu"],
            "kolor2": ef.get("kolor_efektu2") or ef["kolor_efektu"], "efekty": ef["efekty"],
            "orbita": float((ef.get("orbita") or {}).get("predkosc", 55)), "promien": float(ef.get("promien_efektu", 0.7)),
            "tag": "EfektyBroni"}


SZEROKOSC_CIECIWY = 0.035      # najcieńsza cięciwa (Beam, studa) — cieńsza migocze z daleka


def cieciwa_broni(b):
    """Cięciwa łuku z modelu (3.12.2026, nie ma jej w siatce GLB) → {gora, dol, srodek (układ broni albo None — wtedy
    zaczepy z efektów), promien, kolor, swieci} albo None: łuk puli (bronie_klas.cieciwa), łuk gładki
    (bronie_gladkie.cieciwa: wynik/bronie_gladkie/<id>_cieciwa.json), łuk z efektami (blok „cieciwa” w efektach)."""
    if b.get("chwyt") not in ("luk", "proca"):
        return None
    if b.get("efekty"):
        c = (b["efekty"] or {}).get("cieciwa")
        if not c:
            return None
        return {"gora": None, "dol": None, "srodek": None, "promien": c.get("promien") or 0.012,
                "kolor": c.get("kolor") or "2A2420", "swieci": bool(c.get("swieci"))}
    from swiat.postacie import bronie_klas as BK
    from swiat.postacie import bronie_gladkie as BG
    if b["id"] in BK.BUDOWNICZE and not (b["id"] in BG.BRONIE and BG.cieciwa(b["id"])):
        return BK.cieciwa(b["id"])
    return BG.cieciwa(b["id"])                            # (proca z modelem gładkim: gumka i koszyczek z jego opisu)


def cieciwa_uchwytu(cc, oczek_mn, oczek_mx, obrot):
    """Cięciwa dla USTAW: zaczepy w układzie uchwytu (jak zaczepy efektów: punkt minus środek skrzynki siatki, obrót
    importera), szerokość Beam = średnica cięciwy (co najmniej SZEROKOSC_CIECIWY)."""
    z = KANDYDACI[obrot]
    c = [(oczek_mn[i] + oczek_mx[i]) / 2 for i in range(3)]

    def uch(v):
        return None if v is None else [round((v[i] - c[i]) * z[i], 4) + 0.0 for i in range(3)]
    proca = cc.get("rodzaj") == "proca"
    wyn = {"prefiks": "Guma" if proca else "Cieciwa", "gora": uch(cc.get("gora")), "dol": uch(cc.get("dol")),
           "srodek": uch(cc.get("srodek")), "kolor": cc.get("kolor") or "E8E0CC", "swieci": bool(cc.get("swieci")),
           "szerokosc": round(max(SZEROKOSC_CIECIWY, 2.0 * float(cc.get("promien") or 0.0)), 4)}
    if proca:                                         # kieszonka i kamyk (rozmiary w studach, osie uchwytu)
        k = cc.get("kieszonka") or {"rozmiar": [0.24, 0.16, 0.2], "kolor": "FAF8F2"}
        km = cc.get("kamyk") or {"rozmiar": 0.15, "kolor": "8D949C"}
        wyn["kieszonka"] = {"rozmiar": list(k["rozmiar"]), "kolor": k["kolor"],
                            **({"siatka": k["siatka"]} if k.get("siatka") else {})}
        wyn["kamyk"] = {"rozmiar": [km["rozmiar"]] * 3, "kolor": km["kolor"]}
        wyn["szerokosc"] = round(max(0.05, wyn["szerokosc"]), 4)
    return wyn


def main():
    for strumien in (sys.stdout, sys.stderr):
        if hasattr(strumien, "reconfigure"):
            strumien.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Bronie Maga i Zwiadowcy → Roblox (ReplicatedStorage/BronieKlas)")
    ap.add_argument("co", nargs="?", default="plan", choices=["plan", "wgraj", "wstaw", "sprawdz"])
    ap.add_argument("--sucho", action="store_true", help="bez Studio: sprawdź pliki i pokaż plan")
    ap.add_argument("--studio", default=None)
    ap.add_argument("--tylko", default="", help="id broni po przecinku")
    ap.add_argument("--nowa-wersja", action="store_true",
                    help="wgraj: broń, której GLB zmienił się od wgrania (np. model gładki z bronie_gladkie.py), "
                         "dostaje NOWY zasób — stary wpis idzie do historii „poprzednie” (świadomie, z --tylko)")
    a = ap.parse_args()
    tylko = set(x for x in a.tylko.split(",") if x)
    lista = bronie(tylko)
    from swiat.postacie import cien_wierzcholkow as CW
    for b in lista:        # Karol 21.12 (zadanie: Góry): cień zagłębień, tylko przedmioty z listy modułu
        b["glb"] = CW.dla_gry(b["id"], b["glb"])
    st = stan()
    bledy = []
    print("Kontener: ReplicatedStorage/%s · placeId %d" % (KONTENER, MIEJSCE))
    for b in lista:
        z = st.get(b["id"]) or {}
        if not os.path.isfile(b["glb"]):
            bledy.append("brak " + os.path.relpath(b["glb"], REPO))
            continue
        zmieniony = z.get("sha256") and z["sha256"] != sha256(b["glb"])
        print("  %-26s %-8s %-19s zasób: %s%s" % (b["id"], b["chwyt"], b["zaczep"], z.get("asset") or
                                                 ("etap " + z["etap"] if z.get("etap") else "brak"),
                                                 "  (GLB zmienił się od wgrania)" if zmieniony else ""))
    if bledy:
        sys.exit("BŁĘDY: " + "; ".join(bledy) + " — najpierw: python -B swiat/postacie/przebuduj.py bronie_klas")
    if a.sucho or a.co == "plan":
        print("sucho: OK (Studio nieużywane)")
        return

    sys.path.insert(0, os.path.join(REPO, "tools"))
    sys.path.insert(0, TU)
    import roblox_import as RI
    from studio_mcp import StudioError, StudioMCP, first_studio_id

    with StudioMCP(timeout=300) as s:
        sid = a.studio or first_studio_id(s)
        if "Current Studio Mode: Edit" not in s.call("get_studio_state", {"studio_id": sid})["text"]:
            sys.exit("Studio nie jest w trybie Edit — zatrzymaj Play i spróbuj ponownie.")

        def luau(k):
            r = s.call("execute_luau", {"code": NAGLOWEK + k, "datamodel_type": "Edit", "studio_id": sid}, timeout=240)
            if r["is_error"]:
                raise StudioError(r["text"][:2000])
            w = (r["text"] or "").strip().strip('"')
            if w.startswith("STOP"):
                sys.exit(w)
            return w

        def chmura(metoda, endpoint, body=None, files=None, scopes=("asset:read",)):
            arg = {"method": metoda, "endpoint": endpoint, "scopes": list(scopes), "studio_id": sid}
            if body is not None:
                arg["body"] = json.dumps(body)
            if files:
                arg["files"] = files
            r = s.call("open_cloud_invoke", arg, timeout=300)
            kod_http, dane = RI.rozbierz_odpowiedz(r["text"] or "")
            return kod_http, dane, r["text"] or "", bool(r["is_error"])

        if a.co == "wgraj":
            if a.nowa_wersja:
                if not tylko:
                    sys.exit("--nowa-wersja tylko z --tylko <id,…> (świadomie, broń po broni)")
                for b in lista:
                    z = st.get(b["id"]) or {}
                    if z.get("asset") and z.get("sha256") != sha256(b["glb"]):
                        stare = {k: v for k, v in z.items() if k != "poprzednie"}
                        st[b["id"]] = {"poprzednie": (z.get("poprzednie") or []) + [stare]}
                        print("  %s: poprzedni zasób %s do historii — wgrywam nową wersję" % (b["id"], z["asset"]))
                zapisz_stan(st)
            wgraj(lista, st, luau, chmura, RI, StudioError)
        elif a.co == "wstaw":
            wstaw(lista, st, s, sid, luau)
        else:
            print(json.dumps(json.loads(luau(kod(SPRAWDZ))), ensure_ascii=False, indent=1))


def wgraj(lista, st, luau, chmura, RI, StudioError):
    uzytkownik = luau('return tostring(game:GetService("StudioService"):GetUserId())')
    universe = luau("return tostring(game.GameId)")
    if not uzytkownik.isdigit() or uzytkownik == "0":
        sys.exit("Studio nie podało konta zalogowanej osoby — nic nie wysłano.")
    for b in lista:
        z = st.get(b["id"]) or {}
        plik = b["glb"]
        if z.get("asset"):
            print("  %s: zasób %s już jest (%s) — nie wgrywam ponownie%s" % (
                b["id"], z["asset"], z.get("moderacja") or "?",
                "" if z.get("sha256") == sha256(plik) else " (UWAGA: GLB zmienił się od wgrania — nowy zasób tylko "
                                                           "świadomie, po usunięciu wpisu ze stanu)"))
            continue
        if z.get("etap") in ("wysylanie", "nieznane") and not z.get("operacja"):
            sys.exit("%s: poprzednia wysyłka ma nieznany wynik (%s). NIE wgrywam drugi raz — sprawdź Creator Hub "
                     "(Models „BC %s”) i wpisz numer do %s." % (b["id"], z.get("etap"), b["id"],
                                                                os.path.relpath(STAN, REPO)))
        if not z.get("operacja"):
            z = {"etap": "wysylanie", "plik": os.path.relpath(plik, REPO).replace(os.sep, "/"), "sha256": sha256(plik),
                 "czas": time.strftime("%Y-%m-%d %H:%M"), **({"nieudane": z["nieudane"]} if z.get("nieudane") else {}),
                 **({"poprzednie": z["poprzednie"]} if z.get("poprzednie") else {})}
            st[b["id"]] = z
            zapisz_stan(st)                                   # BEZ tego zapisu nie wysyłamy
            try:
                kod_http, dane, tekst, blad = chmura("POST", "/assets/v1/assets", {"request": {
                    "assetType": "Model", "displayName": ("BC " + b["id"])[:50],
                    "description": "Blocky&Crycket: broń %s (%s), model z Blendera — swiat/postacie/bronie_klas"
                                   % (b["nazwa"], b["klasa"]),
                    "creationContext": {"creator": {"userId": uzytkownik}}}},
                    files=[{"name": "fileContent", "path": plik}], scopes=("asset:read", "asset:write"))
                etap, op, opis = RI.ocen_wyslanie(kod_http, dane, tekst, None, blad)
            except StudioError as e:
                etap, op, opis = RI.ocen_wyslanie(0, None, "", e, True)
                tekst = str(e)
            if etap == "nie_wyslano":
                del st[b["id"]]
                zapisz_stan(st)
                sys.exit("STUDIO ODRZUCIŁO PLIK (nic nie wysłano): folder %s nie jest zatwierdzony do wgrywania — "
                         "przerywam." % os.path.relpath(os.path.dirname(plik), REPO))
            if etap == "odrzucone_zadanie":
                del st[b["id"]]
                zapisz_stan(st)
                sys.exit("%s: Open Cloud odrzucił żądanie (%s), zasób nie powstał: %s" % (b["id"], opis, tekst[:300]))
            if etap != "operacja":
                z.update(etap="nieznane", odpowiedz=tekst[:600])
                zapisz_stan(st)
                sys.exit("%s: NIE WIADOMO, czy zasób powstał (%s) — NIE powtarzaj na ślepo, sprawdź Creator Hub."
                         % (b["id"], opis))
            z.update(etap="operacja", operacja=op)
            zapisz_stan(st)                                   # numer operacji zapisany, zanim zaczniemy czekać
        koniec = time.time() + OPERACJA_MAX
        wo = {"gotowe": False, "asset": ""}
        while time.time() < koniec:
            _k, dane, tekst, _b = chmura("GET", "/assets/v1/operations/%s" % z["operacja"])
            wo = RI.wynik_operacji(dane)
            if wo["gotowe"] or wo["blad"]:
                break
            time.sleep(4)
        if not wo.get("asset") and wo.get("gotowe") and wo.get("blad"):
            # operacja ZAKOŃCZONA błędem (done + error, bez odpowiedzi) — zasób nie powstał; zapis do historii,
            # następne „wgraj” wyśle plik jeszcze raz (to nie jest drugi zasób)
            z.setdefault("nieudane", []).append({"operacja": z.pop("operacja"), "blad": wo["blad"],
                                                 "czas": time.strftime("%Y-%m-%d %H:%M")})
            z["etap"] = "operacja_blad"
            zapisz_stan(st)
            print("  %s: operacja zakończona błędem %s — zasób nie powstał; ponów: wgraj" % (b["id"], wo["blad"]))
            continue
        if not wo.get("asset"):
            sys.exit("%s: operacja %s bez numeru zasobu (%s) — uruchom wgraj ponownie później (wznowi czekanie)"
                     % (b["id"], z["operacja"], wo.get("blad")))
        z.update(etap="zasob", asset=wo["asset"], moderacja=wo.get("moderacja") or "")
        zapisz_stan(st)
        print("  %s: zasób Model %s (moderacja: %s)" % (b["id"], wo["asset"], wo.get("moderacja") or "?"))
    # moderacja i prawo Use dla gry (także dla zasobów z wcześniejszych uruchomień)
    for b in lista:
        z = st.get(b["id"]) or {}
        if not z.get("asset"):
            continue
        koniec = time.time() + MODERACJA_MAX
        while RI.klasa_moderacji(z.get("moderacja")) in ("oczekuje", "nieznany") and time.time() < koniec:
            time.sleep(10)
            _k, dane, _t, _b = chmura("GET", "/assets/v1/assets/%s?readMask=moderationResult" % z["asset"])
            z["moderacja"] = RI.moderacja_z_zasobu(dane) or z.get("moderacja")
        zapisz_stan(st)
        print("  %-26s zasób %-16s moderacja: %s" % (b["id"], z["asset"], z.get("moderacja")))
    ids = [int(st[b["id"]]["asset"]) for b in lista if (st.get(b["id"]) or {}).get("asset")
           and not st[b["id"]].get("use")]
    if ids:
        _k, dane, tekst, _b = chmura("PATCH", "/asset-permissions-api/v1/assets/permissions", {
            "subjectType": "Universe", "subjectId": str(universe), "action": "Use",
            "requests": [{"assetId": i} for i in ids]}, scopes=("asset-permissions:write",))
        ok = [str(i) for i in (dane or {}).get("successAssetIds") or []]
        print("  prawo Use dla gry: %d z %d%s" % (len(ok), len(ids), "" if len(ok) == len(ids) else " — " + tekst[:300]))
        for b in lista:
            z = st.get(b["id"]) or {}
            if z.get("asset") in ok:
                z["use"] = True
        zapisz_stan(st)


def wstaw(lista, st, s, sid, luau):
    from swiat.postacie import bronie_klas as BK
    ikony = BK.ikony_roblox()
    print("kontener:", luau(kod(KONTENER_KOD, CO="wstawienie broni")))
    gotowe = [b for b in lista if (st.get(b["id"]) or {}).get("asset")]
    for b in lista:
        if b not in gotowe:
            print("  %s: brak zasobu (najpierw: wgraj) — pomijam" % b["id"])
    # 1. import każdego zasobu i pomiar siatki (tylko odczyt)
    pomiary = {}
    for b in gotowe:
        imp = b["id"] + "_import"
        luau(kod(PRZED_WSTAWIENIEM, IMPORT=imp))
        r = s.call("insert_asset", {"assetId": str(st[b["id"]]["asset"]), "assetName": imp, "assetType": "Model",
                                    "parentPath": "game.ReplicatedStorage.%s" % KONTENER, "studio_id": sid}, timeout=300)
        if r["is_error"]:
            sys.exit("%s: insert_asset nie wstawił zasobu %s: %s" % (b["id"], st[b["id"]]["asset"],
                                                                     (r["text"] or "")[:400]))
        w = json.loads(luau(kod(POMIAR, IMPORT=imp, GLOWNA=b.get("glowna") or "")))
        if w.get("blad"):
            sys.exit("%s: %s" % (b["id"], w["blad"]))
        mn, mx, sr = glb_ciezkosc(b["glb"], b.get("glowna"))
        w["oczek_mn"], w["oczek_mx"], w["oczek_ciezkosc"] = mn, mx, sr
        w["bledy_obrotu"] = ocen_obrot(sr, w["ciezkosc"], [mx[i] - mn[i] for i in range(3)],
                                       w.get("skrzynka")) if "ciezkosc" in w else {}
        pomiary[b["id"]] = w
        print("  %-26s siatka %s; Size %s; GLB %s; ciężkość GLB %s / Roblox %s; %s" % (
            b["id"], w["siatka"], [round(v, 3) for v in w["size"]], [round(mx[i] - mn[i], 3) for i in range(3)],
            [round(v, 3) for v in sr], [round(v, 3) for v in w.get("ciezkosc", [])] or w.get("blad_mesh"),
            "SurfaceAppearance" if w["sa"] else ("TextureID" if w["tekstura"] else "BEZ TEKSTURY")))
    # 2. obrót importera: jeden dla wszystkich (importer działa tak samo) — z broni o wyraźnej asymetrii
    glosy = {}
    for bid, w in pomiary.items():
        bo = w.get("bledy_obrotu") or {}
        if not bo:
            continue
        kol = sorted(bo.items(), key=lambda kv: kv[1])
        if kol[1][1] - kol[0][1] > 0.02:                  # rozstrzyga tylko broń, w której kandydaci się różnią
            glosy[kol[0][0]] = glosy.get(kol[0][0], 0) + 1
    if not glosy and (st.get("_import") or {}).get("obrot") in KANDYDACI:
        # wybrane bronie są prawie symetryczne (np. sama broń z efektami): obrót importera z poprzedniego pomiaru
        # na wielu broniach (importer działa zawsze tak samo), z najlepszym dopasowaniem w tym pomiarze, gdy jest
        poprz = st["_import"]["obrot"]
        najl = {}
        for w in pomiary.values():
            for n, e in (w.get("bledy_obrotu") or {}).items():
                najl[n] = najl.get(n, 0.0) + e
        if najl and min(najl, key=najl.get) != poprz:
            sys.exit("Obrót importera: poprzedni pomiar %s, dopasowanie tych broni %s — sprawdź w Studio" % (
                poprz, min(najl, key=najl.get)))
        glosy = {poprz: 0}
        print("obrót importera z poprzedniego pomiaru (%s, %s); dopasowanie tych broni zgodne" % (
            poprz, st["_import"].get("sprawdzono")))
    if not glosy:
        sys.exit("Nie da się ustalić obrotu importera (brak pomiaru EditableMesh albo wszystkie bronie symetryczne) "
                 "— akcesoriów nie składam; importy zostają w kontenerze do obejrzenia.")
    obrot = max(glosy.items(), key=lambda kv: kv[1])[0]
    print("obrót importera GLB → siatka Roblox: %s (głosy: %s)" % (obrot, glosy))
    if len(glosy) > 1:
        print("UWAGA: bronie nie zgadzają się co do obrotu — biorę większość, sprawdź w Studio")
    # 3. akcesoria
    for b in gotowe:
        w = pomiary[b["id"]]
        pos, rot = uchwyt(w["oczek_mn"], w["oczek_mx"], obrot)
        rozm = [w["oczek_mx"][i] - w["oczek_mn"][i] for i in range(3)]
        size = None
        if any(abs(w["size"][i] - rozm[i]) > 0.01 for i in range(3)):
            size = [round(v, 4) for v in rozm]               # 1 jednostka Blendera = 1 stud (biblioteka)
        ik = ikony.get(b["id"]) or {}
        P = {"import": b["id"] + "_import", "id": b["id"], "zaczep": b["zaczep"], "pos": pos, "rot": rot, "size": size,
             "poswiata": "7FD3FF" if b["zestaw"] else None,
             "atrybuty": {"Wygenerowane": True, "Zrodlo": b["zrodlo"], "IdPrzedmiotu": b["id"],
                          "Nazwa": b["nazwa"], "Klasa": b["klasa"], "Chwyt": b["chwyt"], "Lapa": b["lapa"],
                          "Zestaw": bool(b["zestaw"]), "Ikona": b.get("ikona") or ik.get("obraz", ""),
                          "ZasobModelu": str(st[b["id"]]["asset"]), "ObrotImportu": obrot, **(b.get("dodatki") or {})}}
        if b.get("glowna"):
            P["glowna"] = b["glowna"]
        if b.get("efekty"):
            P["efekty"] = efekty_uchwytu(b["efekty"], w["oczek_mn"], w["oczek_mx"], obrot)
        if b.get("cieciwa"):
            P["cieciwa"] = cieciwa_uchwytu(b["cieciwa"], w["oczek_mn"], w["oczek_mx"], obrot)
        print("  " + luau(kod(USTAW, JSON=json.dumps(json.dumps(P, ensure_ascii=False), ensure_ascii=False))))
        st[b["id"]]["kontener"] = "ReplicatedStorage/%s/%s" % (KONTENER, b["id"])
        st[b["id"]]["zaczep"] = {"nazwa": b["zaczep"], "pos": pos, "rot": rot}
    if sum(glosy.values()) > 0:
        st["_import"] = {"obrot": obrot, "glosy": glosy, "sprawdzono": time.strftime("%Y-%m-%d %H:%M")}
    zapisz_stan(st)
    print("gotowe:", luau(kod(KONIEC_KOD, CO="wstawienie broni")))


if __name__ == "__main__":
    main()
