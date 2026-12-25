--!nonstrict
--[[
	StrojeKotaSiatki — zbroje kota z GŁADKICH SIATEK (modele z Blendera według ikon; polecenie Karola 3.12.2026,
	pilot: Smoczy Rycerz Burzy). PROPOZYCJA. Wzory przedmiotów leżą w ReplicatedStorage.ZbrojeKota (kontener
	wygenerowany przez swiat/postacie/zbroje_gladkie_roblox.py): Model <id> z siatkami MeshPart.

	Atrybuty siatki: Kosc (kość kota), Poz (Vector3 — środek siatki względem środka kości, układ kości), Para
	(„x” — ta sama siatka także na kości Right…, „y180” — tam obrócona o 180° wokół Y), Neon (kolor świecenia).
	Atrybuty modelu: Slot, Nazwa, NazwaPL, Zestaw, UszyKolor / UszySrodek (osłony z prawdziwych uszu rasy, jak
	w StrojeKota), Ukrywa (wzorce nazw brył głowy, po przecinku), Zakrywa (kości, których bryły ciała chowa zbroja).
	Zestawy: atrybuty kontenera Zestaw_<nazwa> = „id,id,…”.

	Efekty legend i Unique gra klient efektów broni Karola (Workspace/EfektyBroni, swiat/efekty_broni/README.md) —
	bez zmian w nim: bryła z atrybutem Glowna jest dla niego „uchwytem” (tag EfektyBroni, atrybuty Efekty,
	KolorEfektu, Rzadkosc, zaczepy Efekt_*), a pozostałe siatki przedmiotu wiszą pod nią jako dzieci (Swiec_*
	pulsują, tęczowa obwódka Unique obejmuje cały przedmiot). Spawy zostają do kości — hierarchia ich nie zmienia.
	Własne słowo zbroi: „chmura” — chmurka burzowa z błyskami nad zaczepem Efekt_Chmura (ten moduł).

	Części ruchome zbroi (własny ruch tego modułu, klient efektów broni ich nie rusza): siatka z atrybutem Ruch
	zamiast WeldConstraint dostaje Weld „RuchZbroi” (Part0 = kość) i tag RuchZbroi, a pętla klienta obraca jego C0
	wokół punktu i osi w układzie kości:
		kąt(t) = RuchPredkosc·t + RuchKat·sin(2π·(t / RuchOkres + RuchFaza))        [stopnie/s, stopnie, s, 0–1]
		C0(t)  = przesunięcie(RuchUnos·sin(2π·t / RuchUnosOkres)) · obrót wokół (RuchPunkt, RuchOs) o kąt(t) · C0
	RuchPunkt / RuchUnos: Vector3 względem środka kości (studa), RuchOs: wektor jednostkowy. RuchRodzic (nazwa innej
	siatki ruchomej tego przedmiotu): ruch rodzica składa się z własnym (drugi człon szala idzie za pierwszym).
	Krążenie (planety) = stała prędkość wokół punktu poza siatką, kołysanie (szal) = RuchKat bez prędkości. Ruch
	stoi (część w miejscu z modelu) na niskiej jakości grafiki, dalej niż 120 studów od kamery i gdy kot jest schowany.
	Ruch zależny od biegu kota (Paweł 4.12.2026: „machanie zależne od ruchu”): RuchBiegKat i RuchBiegOkres = amplituda
	i okres kołysania przy pełnej prędkości, RuchOdchyl = stałe odchylenie (°) przy pełnej prędkości (szal ciągnie się
	za kotem). Udział biegu 0–1 liczy się z prędkości kości, do której część jest przyspawana (1 → 10 studów/s),
	wygładzony; faza kołysania narasta z bieżącym okresem, więc zmiana tempa nie daje skoku.

	API jak StrojeKota / StrojeKotaWojownika:
		S.ma(id) -> boolean      S.zestaw(nazwa) -> { id }?      S.zaloz(model, id, skala?) -> { BasePart }
		S.zdejmij(model)
	Używa go klient kotów ras (src/client/KotRasySwiatClient.client.luau) przed pozostałymi modułami strojów.
]]

local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local CollectionService = game:GetService("CollectionService")

local S = {}
local KONTENER = "ZbrojeKota"
local FOLDER = "StrojKota"
local SKALA_OSLONY = 1.16
local TAG_EFEKTOW = "EfektyBroni"
local TAG_RUCHU = "RuchZbroi"
local ZASIEG_RUCHU = 120 -- studa od kamery; dalej części ruchome stoją (jak w kliencie efektów broni)
local PROG_BIEGU, PELNY_BIEG = 1, 10 -- studa/s kości: poniżej progu kot „stoi”, od pełnego biegu udział = 1

-- chmurki burzowe: [emiter chmury] = { bryla, blysk, nastepny }; gasną razem ze schowanym kotem (walka, stół)
local chmury: { [ParticleEmitter]: any } = {}
local petlaChmur: RBXScriptConnection? = nil

local function pilnujChmur()
	if petlaChmur then
		return
	end
	local czas = 0
	petlaChmur = RunService.Heartbeat:Connect(function(dt)
		czas += dt
		if czas < 0.2 then
			return
		end
		czas = 0
		local teraz, zostalo = os.clock(), false
		for e, c in pairs(chmury) do
			if e.Parent == nil or not e:IsDescendantOf(game) then
				chmury[e] = nil
			else
				zostalo = true
				local widac = c.bryla.Transparency < 0.99 and c.bryla.LocalTransparencyModifier < 0.99
				e.Enabled = widac
				if widac and teraz >= c.nastepny then
					c.blysk:Emit(2)
					c.nastepny = teraz + 1.4 + math.random() * 2.2
				end
			end
		end
		if not zostalo and petlaChmur then
			petlaChmur:Disconnect()
			petlaChmur = nil
		end
	end)
end

local function chmura(bryla: BasePart, zaczep: Attachment, kolor: Color3, sk: number)
	local e = Instance.new("ParticleEmitter")
	e.Name = "EfektChmura"
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Color = ColorSequence.new(Color3.fromRGB(58, 66, 92), Color3.fromRGB(104, 116, 150))
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55 * sk), NumberSequenceKeypoint.new(0.4, 0.95 * sk),
		NumberSequenceKeypoint.new(1, 0.7 * sk) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.25, 0.35),
		NumberSequenceKeypoint.new(0.75, 0.45), NumberSequenceKeypoint.new(1, 1) })
	e.Lifetime = NumberRange.new(1.6, 2.3)
	e.Rate = 3
	e.Speed = NumberRange.new(0.1, 0.25)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-18, 18)
	e.LightEmission, e.LightInfluence = 0.15, 0.4
	e.LockedToPart = true
	e.Parent = zaczep
	local b = Instance.new("ParticleEmitter")
	b.Name = "EfektBlysk"
	b.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	b.Color = ColorSequence.new(Color3.new(1, 1, 1), kolor)
	b.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5 * sk), NumberSequenceKeypoint.new(1, 0.08 * sk) })
	b.Transparency = NumberSequence.new(0, 1)
	b.Lifetime = NumberRange.new(0.14, 0.28)
	b.Rate = 0
	b.Speed = NumberRange.new(1.6 * sk, 3 * sk)
	b.EmissionDirection = Enum.NormalId.Bottom
	b.SpreadAngle = Vector2.new(35, 35)
	b.LightEmission, b.LightInfluence = 1, 0
	b.LockedToPart = true
	b.Parent = zaczep
	chmury[e] = { bryla = bryla, blysk = b, nastepny = os.clock() + 1 }
	pilnujChmur()
end

-- ---------------------------------------------------------------------------- części ruchome (tag RuchZbroi)
local ruchome: { [BasePart]: any } = {}
local ileRuchomych = 0
local petlaRuchu: RBXScriptConnection? = nil
local niskaJakosc = false

local function jakosc(): number
	local ok, poziom = pcall(function()
		return UserSettings():GetService("UserGameSettings").SavedQualityLevel.Value
	end)
	if not ok or poziom == 0 then
		return 5 -- automatyczna: jak średnia (tak samo liczy klient efektów broni)
	end
	return poziom
end

local function macierzRuchu(r: any, t: number): CFrame
	local kat = r.predkosc * t
	local amp = r.kat + (r.biegKat - r.kat) * r.bieg
	if amp ~= 0 then
		kat += amp * math.sin(2 * math.pi * ((if r.biegowy then r.fi else t / r.okres) + r.faza))
	end
	kat += r.odchyl * r.bieg
	local m = CFrame.new(r.punkt) * CFrame.fromAxisAngle(r.os, kat) * CFrame.new(-r.punkt)
	if r.unos then
		m = CFrame.new(r.unos * math.sin(2 * math.pi * t / r.unosOkres)) * m
	end
	return m
end

local function krokRuchu(dt: number)
	local kamera = workspace.CurrentCamera
	local oko = if kamera then kamera.CFrame.Position else Vector3.zero
	local t = os.clock()
	-- najpierw stan każdej części zależnej od biegu (prędkość kości → udział 0–1, faza), potem złożenie łańcuchów
	for _, r in pairs(ruchome) do
		if r.biegowy then
			local kosc, cel = r.weld.Part0, 0
			if kosc then
				local poz = kosc.Position
				if r.poz and dt > 0 then
					cel = math.clamp(((poz - r.poz).Magnitude / dt - PROG_BIEGU) / (PELNY_BIEG - PROG_BIEGU), 0, 1)
				end
				r.poz = poz
			end
			r.bieg += (cel - r.bieg) * math.min(1, dt * 6)
			r.fi = (r.fi + dt / (r.okres + (r.biegOkres - r.okres) * r.bieg)) % 1
		end
	end
	for p, r in pairs(ruchome) do
		local gra = not niskaJakosc and p.Transparency < 0.99 and p.LocalTransparencyModifier < 0.99
			and (p.Position - oko).Magnitude <= ZASIEG_RUCHU
		if gra then
			local m = macierzRuchu(r, t)
			local nazwa, x, ile = r.rodzic, p, 0
			while nazwa and ile < 4 do -- łańcuch: ruch rodzica przed własnym
				local rodzic = x.Parent and x.Parent:FindFirstChild(nazwa)
				local rr = rodzic and ruchome[rodzic]
				if not rr then
					break
				end
				m = macierzRuchu(rr, t) * m
				nazwa, x, ile = rr.rodzic, rodzic, ile + 1
			end
			r.weld.C0 = m * r.baza
			r.gra = true
		elseif r.gra then
			r.weld.C0 = r.baza
			r.gra = false
		end
	end
end

local function dodajRuchomy(p: Instance)
	if not p:IsA("BasePart") or ruchome[p] then
		return
	end
	local w = p:FindFirstChild("RuchZbroi")
	local baza = p:GetAttribute("RuchBaza")
	if not (w and w:IsA("Weld")) or typeof(baza) ~= "CFrame" then
		return
	end
	local os_ = p:GetAttribute("RuchOs")
	local punkt, unos = p:GetAttribute("RuchPunktSk"), p:GetAttribute("RuchUnosSk")
	ruchome[p] = {
		weld = w, baza = baza, gra = false,
		punkt = if typeof(punkt) == "Vector3" then punkt else Vector3.zero,
		os = if typeof(os_) == "Vector3" and os_.Magnitude > 0.01 then os_.Unit else Vector3.yAxis,
		predkosc = math.rad(p:GetAttribute("RuchPredkosc") or 0),
		kat = math.rad(p:GetAttribute("RuchKat") or 0),
		okres = math.max(0.1, p:GetAttribute("RuchOkres") or 2.5),
		faza = p:GetAttribute("RuchFaza") or 0,
		unos = if typeof(unos) == "Vector3" then unos else nil,
		unosOkres = math.max(0.1, p:GetAttribute("RuchUnosOkres") or 2.5),
		rodzic = p:GetAttribute("RuchRodzic"),
		bieg = 0, fi = 0, poz = nil,
	}
	local r = ruchome[p]
	local bk, bo, od = p:GetAttribute("RuchBiegKat"), p:GetAttribute("RuchBiegOkres"), p:GetAttribute("RuchOdchyl")
	r.biegKat = if type(bk) == "number" then math.rad(bk) else r.kat
	r.biegOkres = if type(bo) == "number" then math.max(0.1, bo) else r.okres
	r.odchyl = if type(od) == "number" then math.rad(od) else 0
	r.biegowy = type(bk) == "number" or type(bo) == "number" or type(od) == "number"
	ileRuchomych += 1
	if not petlaRuchu then
		niskaJakosc = jakosc() <= 3
		petlaRuchu = RunService.Heartbeat:Connect(krokRuchu)
	end
end

local function usunRuchomy(p: Instance)
	if ruchome[p :: any] then
		ruchome[p :: any] = nil
		ileRuchomych -= 1
		if ileRuchomych <= 0 and petlaRuchu then
			petlaRuchu:Disconnect()
			petlaRuchu = nil
		end
	end
end

if RunService:IsClient() then
	CollectionService:GetInstanceAddedSignal(TAG_RUCHU):Connect(dodajRuchomy)
	CollectionService:GetInstanceRemovedSignal(TAG_RUCHU):Connect(usunRuchomy)
	for _, p in ipairs(CollectionService:GetTagged(TAG_RUCHU)) do
		dodajRuchomy(p)
	end
	pcall(function()
		UserSettings():GetService("UserGameSettings"):GetPropertyChangedSignal("SavedQualityLevel"):Connect(function()
			niskaJakosc = jakosc() <= 3
		end)
	end)
end

local function kontener(): Instance?
	local k = RS:FindFirstChild(KONTENER)
	return if k and k:GetAttribute("Wygenerowane") == true then k else nil
end

local function wzor(id: string): Model?
	local k = kontener()
	local m = k and k:FindFirstChild(id)
	return if m and m:IsA("Model") then m else nil
end

function S.ma(id: string): boolean
	return wzor(id) ~= nil
end

function S.zestaw(nazwa: string): { string }?
	local k = kontener()
	local napis = k and k:GetAttribute("Zestaw_" .. nazwa)
	if type(napis) ~= "string" then
		return nil
	end
	local ids = {}
	for id in string.gmatch(napis, "[^,%s]+") do
		table.insert(ids, id)
	end
	return ids
end

-- broń albo tarcza w łapie aktora walki (grupy Bron_<id>, BronStartowa_…, Tarcza_<id> z test_walki2/zrodla/Aktorzy,
-- spaw „SpawStroju”). 25.12.2026: aktor dostaje broń przed zbroją, więc rękawica (Zakrywa = LeftHand, RightHand) chowała
-- razem z łapą łuk Zwiadowcy i tarczę Wojownika — w walce były niewidzialne.
local function wLapie(spaw: Instance, bryla: BasePart): boolean
	local g = bryla.Parent
	return spaw.Name == "SpawStroju" and g ~= nil and g:IsA("Model")
		and (string.sub(g.Name, 1, 4) == "Bron" or string.sub(g.Name, 1, 7) == "Tarcza_")
end

-- widoczne bryły ciała przypięte do kości (bez brył stroju i bez broni trzymanej w łapie)
local function przypiete(model: Instance, kosc: BasePart): { BasePart }
	local w = {}
	local stroj = model:FindFirstChild(FOLDER)
	for _, d in ipairs(model:GetDescendants()) do
		if d:IsA("WeldConstraint") or d:IsA("Weld") then
			local inny = (d.Part0 == kosc and d.Part1) or (d.Part1 == kosc and d.Part0) or nil
			if inny and inny:IsA("BasePart") and inny.Transparency < 0.9 and not (stroj and inny:IsDescendantOf(stroj))
				and not wLapie(d, inny) then
				table.insert(w, inny)
			end
		end
	end
	return w
end

-- osłony uszu w kształcie uszu rasy (jak StrojeKota): kopie brył ucha powiększone wokół środka ucha
local function oslonyUszu(model: Instance, kolor: string, srodekKolor: string, rodzic: Instance, nowe: { BasePart })
	for _, nazwa in ipairs({ "RightEar", "LeftEar" }) do
		local kosc = model:FindFirstChild(nazwa, true)
		if kosc and kosc:IsA("BasePart") then
			local czesci = przypiete(model, kosc)
			local lo, hi = Vector3.one * math.huge, Vector3.one * -math.huge
			for _, p in ipairs(czesci) do
				local rel, pol = kosc.CFrame:ToObjectSpace(p.CFrame), p.Size / 2
				for _, sx in ipairs({ -1, 1 }) do
					for _, sy in ipairs({ -1, 1 }) do
						for _, sz in ipairs({ -1, 1 }) do
							local r = rel:PointToWorldSpace(Vector3.new(pol.X * sx, pol.Y * sy, pol.Z * sz))
							lo, hi = lo:Min(r), hi:Max(r)
						end
					end
				end
			end
			local srodek = (lo + hi) / 2
			for i, p in ipairs(czesci) do
				if not string.find(p.Name, "kepka") then
					local k = p:Clone()
					for _, dz in ipairs(k:GetChildren()) do
						if not dz:IsA("DataModelMesh") then
							dz:Destroy()
						end
					end
					local rel = kosc.CFrame:ToObjectSpace(p.CFrame)
					if k:IsA("MeshPart") then
						k.TextureID = "" -- koty v3 mają uszy z teksturą futra: osłona bierze kolor hełmu
					end
					k.Name = string.format("oslona_%s_%02d", nazwa, i)
					k.Size = p.Size * SKALA_OSLONY
					k.CFrame = kosc.CFrame * (CFrame.new(srodek + (rel.Position - srodek) * SKALA_OSLONY) * rel.Rotation)
					k.Color = Color3.fromHex(if string.find(p.Name, "srodek") then srodekKolor else kolor)
					k.Material = Enum.Material.SmoothPlastic
					k.Transparency = 0
					k.Anchored, k.CanCollide, k.CanQuery, k.CanTouch, k.Massless = false, false, false, false, true
					local w = Instance.new("WeldConstraint")
					w.Part0, w.Part1 = kosc, k
					w.Parent = k
					k.Parent = rodzic
					table.insert(nowe, k)
				end
			end
			for _, p in ipairs(czesci) do
				p.Transparency = 1 -- prawdziwe ucho siedzi pod osłoną
			end
		end
	end
end

local function schowajNaGlowie(model: Instance, wzorce: { string })
	local glowa = model:FindFirstChild("Head", true)
	if not (glowa and glowa:IsA("BasePart")) then
		return
	end
	for _, p in ipairs(przypiete(model, glowa)) do
		for _, w in ipairs(wzorce) do
			if string.find(p.Name, w) then
				p.Transparency = 1
				break
			end
		end
	end
end

local function lista(napis: any): { string }
	local w = {}
	if type(napis) == "string" then
		for x in string.gmatch(napis, "[^,%s]+") do
			table.insert(w, x)
		end
	end
	return w
end

function S.zaloz(model: Instance, id: string, skala: number?): { BasePart }
	local nowe: { BasePart } = {}
	local def = wzor(id)
	if not def then
		return nowe
	end
	local sk = skala or 1
	local f = model:FindFirstChild(FOLDER)
	if not f then
		f = Instance.new("Folder")
		f.Name = FOLDER
		f.Parent = model
	end
	local stary = f:FindFirstChild(id)
	if stary then
		stary:Destroy()
	end
	local m = Instance.new("Model")
	m.Name = id
	m:SetAttribute("Slot", def:GetAttribute("Slot"))
	-- zbroja chowa bryły ciała rasy na kościach, które w całości zastępuje (tułów pod kirysem, dłoń w rękawicy)
	for _, nazwa in ipairs(lista(def:GetAttribute("Zakrywa"))) do
		local kosc = model:FindFirstChild(nazwa, true)
		if kosc and kosc:IsA("BasePart") then
			for _, p in ipairs(przypiete(model, kosc)) do
				p.Transparency = 1
			end
		end
	end
	local glowny: BasePart? = nil
	local reszta: { BasePart } = {}
	for _, cz in ipairs(def:GetChildren()) do
		if cz:IsA("MeshPart") then
			local nazwaKosci = cz:GetAttribute("Kosc")
			local poz = cz:GetAttribute("Poz")
			local para = cz:GetAttribute("Para")
			if type(nazwaKosci) == "string" and typeof(poz) == "Vector3" then
				local strony = { { nazwaKosci, poz, CFrame.identity } }
				if para == "x" or para == "y180" then
					local druga = string.gsub(nazwaKosci, "^Left", "Right")
					if para == "x" then
						table.insert(strony, { druga, Vector3.new(-poz.X, poz.Y, poz.Z), CFrame.identity })
					else
						table.insert(strony, { druga, Vector3.new(-poz.X, poz.Y, -poz.Z), CFrame.Angles(0, math.pi, 0) })
					end
				end
				for i, strona in ipairs(strony) do
					local kosc = model:FindFirstChild(strona[1], true)
					if kosc and kosc:IsA("BasePart") then
						local p = cz:Clone()
						p.Name = cz.Name .. (if i == 2 then "_P" else "")
						p.Size = cz.Size * sk
						p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = false, false, false, false, true
						p.CastShadow = false
						p.CFrame = kosc.CFrame * CFrame.new(strona[2] * sk) * strona[3]
						local ruchoma = cz:GetAttribute("Ruch") == true and i == 1 and cz:GetAttribute("Glowna") ~= true
						if ruchoma then
							-- część ruchoma: Weld do kości, C0 obraca pętla klienta (tag RuchZbroi)
							local w = Instance.new("Weld")
							w.Name = "RuchZbroi"
							w.Part0, w.Part1 = kosc, p
							w.C0 = kosc.CFrame:ToObjectSpace(p.CFrame)
							w.Parent = p
							p:SetAttribute("RuchBaza", w.C0)
							local punkt, unos = cz:GetAttribute("RuchPunkt"), cz:GetAttribute("RuchUnos")
							p:SetAttribute("RuchPunktSk", if typeof(punkt) == "Vector3" then punkt * sk else Vector3.zero)
							if typeof(unos) == "Vector3" then
								p:SetAttribute("RuchUnosSk", unos * sk)
							end
							p:AddTag(TAG_RUCHU)
						else
							local w = Instance.new("WeldConstraint")
							w.Part0, w.Part1 = kosc, p
							w.Parent = p
						end
						if cz:GetAttribute("Glowna") == true and i == 1 then
							glowny = p
							for _, a in ipairs(p:GetChildren()) do
								if a:IsA("Attachment") then
									a.Position *= sk
								end
							end
						else
							for _, a in ipairs(p:GetChildren()) do
								if a:IsA("Attachment") then
									a:Destroy() -- kopia pary bryły głównej: zaczepy efektów tylko po lewej stronie
								end
							end
							table.insert(reszta, p)
						end
						table.insert(nowe, p)
					end
				end
			end
		end
	end
	-- pozostałe siatki pod bryłą główną: klient efektów widzi Swiec_* jako dzieci „uchwytu”, obwódka obejmuje całość
	local rodzic: Instance = glowny or m
	if glowny then
		glowny.Parent = m
	end
	for _, p in ipairs(reszta) do
		p.Parent = rodzic
	end
	local uszyKolor, uszySrodek = def:GetAttribute("UszyKolor"), def:GetAttribute("UszySrodek")
	if type(uszyKolor) == "string" then
		oslonyUszu(model, uszyKolor, if type(uszySrodek) == "string" then uszySrodek else uszyKolor, rodzic, nowe)
	end
	local ukrywa = lista(def:GetAttribute("Ukrywa"))
	if #ukrywa > 0 then
		schowajNaGlowie(model, ukrywa)
	end
	m.Parent = f
	local efekty = glowny and glowny:GetAttribute("Efekty")
	if glowny and type(efekty) == "string" and string.find(efekty, "pryzmat", 1, true) then
		-- Paweł 5.12.2026: zbroja bez tęczowej obwódki Unique (słowo „pryzmat” klienta efektów broni); pozostałe
		-- efekty zostają. Zmiana tylko na kopii założonej na kota — wzór w ZbrojeKota i bronie bez zmian.
		local bez = {}
		for nazwa in string.gmatch(efekty, "[^,%s]+") do
			if nazwa ~= "pryzmat" then
				table.insert(bez, nazwa)
			end
		end
		efekty = table.concat(bez, ",")
		glowny:SetAttribute("Efekty", efekty)
	end
	if glowny and type(efekty) == "string" and efekty ~= "" then
		local zaczep = glowny:FindFirstChild("Efekt_Chmura")
		if zaczep and zaczep:IsA("Attachment") and string.find("," .. efekty .. ",", ",chmura,", 1, true) then
			local kolor = glowny:GetAttribute("KolorEfektu")
			chmura(glowny, zaczep, if typeof(kolor) == "Color3" then kolor else Color3.fromRGB(79, 195, 255), sk)
		end
		glowny:AddTag(TAG_EFEKTOW) -- po złożeniu: klient efektów czyta dzieci bryły w chwili dodania
	end
	return nowe
end

function S.zdejmij(model: Instance)
	local f = model:FindFirstChild(FOLDER)
	if f then
		for _, d in ipairs(f:GetChildren()) do
			if wzor(d.Name) then
				d:Destroy()
			end
		end
	end
end

return S
