--[[
	KlientScenekKuzni — scenki w świecie po wykuciu i zaklęciu (D-214, etap 2; swiat/kuznia). Script, RunContext =
	Client, w kontenerze Workspace/Kuznia. Niczego nie decyduje i niczego nie wysyła: słucha
	ReplicatedStorage/Kuznia/Scenka (serwer strzela tylko do graczy w pobliżu miejsca) i odgrywa scenkę lokalnie:

	• { miejsce = "kuznia", rzadkosc, slot, czas } — nad kowadłem (zaczep „Sztaba” kuźni kowala) na ok. `czas` s
	  zamglona, półprzezroczysta sylwetka przedmiotu z kilku części (kształt zależny od slotu: podłużna broń, kopułka
	  hełmu, tarcza, napierśnik, rękawice, buty, pas), iskry w rytm młota, na końcu kolor i błysk rzadkości (Epic
	  i wyżej mocniej: większy błysk, słup światła, więcej iskier). Kowal kuje klipem „kucie” w pętli od zawsze
	  (KlientKowala, swiat/kowal_proba) — scenka go nie przełącza.
	• { miejsce = "enchanter", rzadkosc, zaklecie, czas } — nad ladą maga krąg runiczny z części Neon, iskry magii,
	  błysk w kolorze rzadkości; mag gra klip D.scenka.klipMaga rigu NPC (Workspace/NpcGra, polecenie „graj”).

	• most do okien Pawła (1.12.2026): ReplicatedStorage.ScenkaLosowania("start", rodzaj, { czas }) z okna kuźni albo
	  enchantera → ta sama scenka od razu lokalnie, z neutralnym błyskiem; zdarzenie serwera dla tego gracza w ciągu
	  5 s tylko ją kończy błyskiem w kolorze rzadkości (szczegóły przy funkcji startLokalny).

	Dźwięki: odcinki arkusza efektów gry (Workspace/DzwiekGra/Moduly/KatalogDzwiekow), gdy arkusz ma identyfikator.
	Wszystko lokalne, bez kolizji, dotyku i promieni, w folderze Workspace/KuzniaScenka_<miejsce>, który znika po
	scenie; sterowania ani kamery nie dotyka. Atrybuty kontenera (tylko u tego klienta, do prób): ScenkiOdegrane,
	OstatniaScenkaKlienta, ScenkaTrwa, KlipMaga.
]]
if not game:GetService("RunService"):IsStudio() then
	return
end

local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local kontener = script.Parent
local D = require(kontener:WaitForChild("Moduly"):WaitForChild("DaneKuzni"))
local SC = D.scenka
local MAGIA = Color3.fromHex("8E6BFF")
local MGLA = Color3.fromHex("C8D4E8")
local ISKRY = Color3.fromHex("FFB347")

local odegrane = 0
local trwa = {}

local function kolorRzadkosci(r)
	local R = type(r) == "string" and D.rzadkosci[r] or nil
	return if R and type(R.kolor) == "string" then Color3.fromHex(R.kolor) else Color3.new(1, 1, 1)
end

local function mocna(r)
	return r == "epic" or r == "legendary" or r == "unique"
end

------------------------------------------------------------------ dźwięki z katalogu gry (tylko odczyt)
local katalog = nil

local function kat()
	if katalog == nil then
		katalog = false
		local dz = workspace:FindFirstChild("DzwiekGra")
		local m = dz and dz:FindFirstChild("Moduly")
		m = m and m:FindFirstChild("KatalogDzwiekow")
		if m and m:IsA("ModuleScript") then
			local ok, v = pcall(require, m)
			if ok and type(v) == "table" and type(v.arkusz) == "table" and type(v.arkusz.id) == "number"
				and v.arkusz.id > 0 and type(v.efekty) == "table" then
				katalog = v
			end
		end
	end
	return katalog or nil
end

local function dzwiek(rola, rodzic, glosnosc)
	local k = kat()
	local nazwa = SC.dzwieki and SC.dzwieki[rola]
	local e = k and nazwa and k.efekty[nazwa]
	if not e or not rodzic then
		return
	end
	local s = Instance.new("Sound")
	s.Name = "Dzwiek_" .. rola
	s.SoundId = "rbxassetid://" .. tostring(math.floor(k.arkusz.id))
	s.PlaybackRegionsEnabled = true
	s.PlaybackRegion = NumberRange.new(e.poczatek, e.koniec)
	s.Volume = (e.glosnosc or 1) * (k.arkusz.glosnosc or 1) * (glosnosc or 1)
	s.RollOffMaxDistance = SC.zasiegSt
	s.Parent = rodzic
	s:Play()
	task.delay(e.koniec - e.poczatek + 0.1, function()
		if s.Parent then
			s:Destroy()
		end
	end)
end

------------------------------------------------------------------ części
local function czesc(rodzic, nazwa, rozmiar, kolor, przezr, ksztalt)
	local p = Instance.new("Part")
	p.Name = nazwa
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.Neon
	p.Size = rozmiar
	p.Color = kolor
	p.Transparency = przezr
	if ksztalt then
		p.Shape = ksztalt
	end
	p.Parent = rodzic
	return p
end

-- sylwetka przedmiotu: lista { rozmiar, przesunięcie CFrame, kształt? } względem środka (kilka prostych brył)
local PIONOWO = CFrame.Angles(0, 0, math.rad(90))   -- oś walca (X) pionowo: płaski krążek

local function bryly(slot)
	if slot == "Weapon" then
		-- podłużna: klinga leży wzdłuż kowadła (oś X), jelec, rękojeść, głowica
		return {
			{ Vector3.new(2.3, 0.1, 0.24), CFrame.new(0.35, 0, 0) },
			{ Vector3.new(0.14, 0.2, 0.95), CFrame.new(-0.85, 0, 0) },
			{ Vector3.new(0.55, 0.16, 0.16), CFrame.new(-1.2, 0, 0) },
			{ Vector3.new(0.26, 0.26, 0.26), CFrame.new(-1.52, 0, 0), Enum.PartType.Ball },
		}
	elseif slot == "OffHand" then
		return {
			{ Vector3.new(0.16, 1.7, 1.7), CFrame.new(0, 0, 0) * PIONOWO, Enum.PartType.Cylinder },
			{ Vector3.new(0.42, 0.42, 0.42), CFrame.new(0, 0.12, 0), Enum.PartType.Ball },
		}
	elseif slot == "Helmet" then
		return {
			{ Vector3.new(1.3, 1.3, 1.3), CFrame.new(0, 0.1, 0), Enum.PartType.Ball },
			{ Vector3.new(0.14, 1.55, 1.55), CFrame.new(0, -0.35, 0) * PIONOWO, Enum.PartType.Cylinder },
			{ Vector3.new(0.12, 0.55, 0.1), CFrame.new(0, -0.3, -0.72) },
		}
	elseif slot == "Chest" then
		return {
			{ Vector3.new(1.25, 1.4, 0.65), CFrame.new(0, 0, 0) },
			{ Vector3.new(0.5, 0.32, 0.72), CFrame.new(-0.82, 0.55, 0) },
			{ Vector3.new(0.5, 0.32, 0.72), CFrame.new(0.82, 0.55, 0) },
			{ Vector3.new(0.6, 0.14, 0.7), CFrame.new(0, 0.74, 0) },
		}
	elseif slot == "Gloves" then
		local w = {}
		for _, x in { -0.42, 0.42 } do
			table.insert(w, { Vector3.new(0.42, 0.5, 0.24), CFrame.new(x, 0.1, 0) })
			table.insert(w, { Vector3.new(0.42, 0.26, 0.2), CFrame.new(x, 0.48, 0) })
			table.insert(w, { Vector3.new(0.52, 0.28, 0.34), CFrame.new(x, -0.3, 0) })
		end
		return w
	elseif slot == "Boots" then
		local w = {}
		for _, x in { -0.36, 0.36 } do
			table.insert(w, { Vector3.new(0.4, 0.8, 0.4), CFrame.new(x, 0.2, 0.12) })
			table.insert(w, { Vector3.new(0.4, 0.28, 0.75), CFrame.new(x, -0.32, -0.05) })
		end
		return w
	end
	-- Belt i każdy inny slot: pas z segmentów w kółko i sprzączka z przodu
	local w = {}
	for i = 0, 9 do
		local a = i * math.pi * 2 / 10
		table.insert(w, { Vector3.new(0.46, 0.22, 0.1), CFrame.Angles(0, a, 0) * CFrame.new(0, 0, -0.7) })
	end
	table.insert(w, { Vector3.new(0.34, 0.3, 0.12), CFrame.new(0, 0, -0.78) })
	return w
end

------------------------------------------------------------------ efekty wspólne
local function emiter(rodzic, kolor, rozmiar, predkosc, czas, przyspieszenie)
	local a = Instance.new("Attachment")
	a.Parent = rodzic
	local e = Instance.new("ParticleEmitter")
	e.Rate = 0
	e.Color = ColorSequence.new(kolor)
	e.LightEmission = 1
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, rozmiar), NumberSequenceKeypoint.new(1, 0) })
	e.Speed = NumberRange.new(predkosc * 0.6, predkosc)
	e.SpreadAngle = Vector2.new(70, 70)
	e.Lifetime = NumberRange.new(czas * 0.6, czas)
	e.Acceleration = przyspieszenie or Vector3.new(0, -30, 0)
	e.Parent = a
	return e
end

-- poprzedni błysk gaśnie od razu (drugi błysk mostu ScenkaLosowania)
local function zgas(b)
	if b then
		b.kula.Transparency = 1
		b.swiatlo.Brightness = 0
		if b.slup then
			b.slup.Transparency = 1
		end
	end
end

-- błysk rzadkości: rosnąca kula, światło, iskry; Epic i wyżej — większy, słup światła, więcej iskier
local function blysk(folder, srodek, r, t, czasy)
	zgas(czasy.blysk)
	local kol = kolorRzadkosci(r)
	local m = mocna(r)
	local kula = czesc(folder, "Blysk", Vector3.new(0.5, 0.5, 0.5), kol, 0.2, Enum.PartType.Ball)
	kula.CFrame = CFrame.new(srodek)
	local swiatlo = Instance.new("PointLight")
	swiatlo.Color = kol
	swiatlo.Range = if m then 18 else 10
	swiatlo.Brightness = 0
	swiatlo.Parent = kula
	local slup = nil
	if m then
		local h = if r == "epic" then 9 else 14
		slup = czesc(folder, "Slup", Vector3.new(h, 0.9, 0.9), kol, 1, Enum.PartType.Cylinder)
		slup.CFrame = CFrame.new(srodek + Vector3.new(0, h / 2, 0)) * PIONOWO
	end
	local iskry = emiter(kula, kol, if m then 0.32 else 0.22, if m then 22 else 14, 0.9, Vector3.new(0, -18, 0))
	iskry:Emit(if m then 70 else 28)
	czasy.blysk = { kula = kula, swiatlo = swiatlo, slup = slup, start = t, maks = if m then 6.5 else 3.2, mocna = m }
end

local function krokBlysku(b, t)
	if not b then
		return
	end
	local x = (t - b.start) / 0.55
	if x > 1 then
		b.kula.Transparency = 1
		b.swiatlo.Brightness = 0
		if b.slup then
			b.slup.Transparency = 1
		end
		return
	end
	local s = 0.5 + (b.maks - 0.5) * math.sqrt(x)
	b.kula.Size = Vector3.new(s, s, s)
	b.kula.Transparency = 0.2 + 0.8 * x
	b.swiatlo.Brightness = (if b.mocna then 7 else 4) * (1 - x)
	if b.slup then
		b.slup.Transparency = 0.25 + 0.75 * x
	end
end

local function zacznij(miejsce)
	local stary = trwa[miejsce]
	if stary then
		stary.koniec()
	end
	local folder = Instance.new("Folder")
	folder.Name = "KuzniaScenka_" .. miejsce
	folder.Parent = workspace
	local s = { folder = folder, polaczenie = nil }
	function s.koniec()
		if s.polaczenie then
			s.polaczenie:Disconnect()
			s.polaczenie = nil
		end
		if folder.Parent then
			folder:Destroy()
		end
		if trwa[miejsce] == s then
			trwa[miejsce] = nil
		end
		local jest = false
		for _ in trwa do
			jest = true
		end
		kontener:SetAttribute("ScenkaTrwa", jest)
	end
	trwa[miejsce] = s
	kontener:SetAttribute("ScenkaTrwa", true)
	return s
end

------------------------------------------------------------------ scenka kowala
local function kowadlo()
	local k = workspace:FindFirstChild(SC.kontenerKowala)
	local m = k and k:FindFirstChild(D.kowal.model)
	local z = m and m:FindFirstChild(SC.zaczepKowadla, true)
	if not (z and z:IsA("BasePart")) then
		local b = workspace:FindFirstChild("MiasteczkoBazar")
		local kz = b and b:FindFirstChild(D.kowal.model)
		z = kz and kz:FindFirstChild(SC.zaczepKowadla, true)
	end
	if z and z:IsA("BasePart") then
		return z.Position + Vector3.new(0, z.Size.Y / 2, 0)
	end
	local e = m and m:FindFirstChild(D.kowal.punktE, true)
	return if e and e:IsA("BasePart") then e.Position else nil
end

local function scenkaKuzni(info)
	local gora = kowadlo()
	if not gora then
		return false
	end
	local czas = if type(info.czas) == "number" then math.clamp(info.czas, 1, 6) else SC.czasS
	local sc = zacznij("kuznia")
	local folder = sc.folder
	local srodek = gora + Vector3.new(0, if info.slot == "Weapon" then 0.45 else 1.1, 0)
	local czesci = {}
	for _, b in bryly(info.slot) do
		local p = czesc(folder, "Sylwetka", b[1], MGLA, 1, b[3])
		table.insert(czesci, { p = p, cf = b[2] })
	end
	local mgla = emiter(czesci[1].p, MGLA, 0.9, 0.8, 1.4, Vector3.new(0, 0.6, 0))
	mgla.Rate = 14
	mgla.Transparency = NumberSequence.new(0.65, 1)
	local iskry = emiter(czesci[1].p, ISKRY, 0.16, 15, 0.5)
	iskry.Parent.Position = Vector3.new(0, -0.3, 0)
	local czasy = { blysk = nil }
	local uderzenia = { 0.45, 0.95, 1.45, 1.95 }
	local nrUderzenia = 1
	local blysnelo = false
	local t0 = os.clock()
	local koniecPo = czas + 2.4
	-- most ScenkaLosowania: rzadkość z serwera przychodzi w trakcie (albo po neutralnym błysku — wtedy drugi błysk)
	function sc.dokoncz(r)
		info.rzadkosc = r
		if blysnelo and folder.Parent then
			local t = os.clock() - t0
			blysk(folder, srodek, r, t, czasy)
			dzwiek(if mocna(r) then "koniecMocny" else "koniec", czasy.blysk.kula, 0.8)
			koniecPo = math.max(koniecPo, t + 2.4)
		end
	end
	sc.polaczenie = RunService.Heartbeat:Connect(function()
		local t = os.clock() - t0
		local kol = kolorRzadkosci(info.rzadkosc)
		local wej = math.clamp(t / 0.6, 0, 1)
		local wyj = math.clamp((t - czas) / 0.35, 0, 1)
		local barwa = math.clamp((t - (czas - 0.5)) / 0.3, 0, 1)
		local przezr = 1 - (1 - 0.62 + 0.3 * barwa) * wej * (1 - wyj)
		local obrot = if info.slot == "Weapon" then math.sin(t * 1.3) * 0.12 else t * 0.7
		local baza = CFrame.new(srodek + Vector3.new(0, math.sin(t * 3) * 0.07, 0)) * CFrame.Angles(0, obrot, 0)
		for _, c in czesci do
			c.p.CFrame = baza * c.cf
			c.p.Transparency = przezr
			c.p.Color = MGLA:Lerp(kol, barwa)
		end
		if nrUderzenia <= #uderzenia and t >= uderzenia[nrUderzenia] then
			iskry:Emit(10)
			if nrUderzenia % 2 == 1 then
				dzwiek("kucie", czesci[1].p, 0.35)
			end
			nrUderzenia += 1
		end
		if not blysnelo and t >= czas - 0.35 then
			blysnelo = true
			mgla.Rate = 0
			blysk(folder, srodek, info.rzadkosc, t, czasy)
			dzwiek(if mocna(info.rzadkosc) then "koniecMocny" else "koniec", czasy.blysk.kula, 0.8)
		end
		krokBlysku(czasy.blysk, t)
		if t > koniecPo then
			sc.koniec()
		end
	end)
	return sc
end

------------------------------------------------------------------ scenka maga
local function lada()
	local M = D.enchanter.mag
	local k = workspace:FindFirstChild(M.kontener)
	local g = k and k:FindFirstChild(M.grupa)
	local l = g and g:FindFirstChild(M.lada)
	if l and l:IsA("BasePart") then
		return l.Position + Vector3.new(0, l.Size.Y / 2 + 0.12, 0)
	end
	local i = g and g:FindFirstChild("_Interakcja")
	local c = i and i:FindFirstChild(M.czesc)
	if c and c:IsA("BasePart") then
		return c.Position
	end
	return Vector3.new(M.zapas[1], M.zapas[2], M.zapas[3])
end

local function gestMaga()
	local n = workspace:FindFirstChild(SC.kontenerNpc)
	local sy = n and n:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild("Polecenie")
	if not (f and f:IsA("BindableFunction")) then
		return false
	end
	local ok, w = pcall(function()
		return f:Invoke("graj", SC.npcMaga, SC.klipMaga)
	end)
	return ok and w or false
end

local function scenkaMaga(info)
	local srodek = lada()
	local czas = if type(info.czas) == "number" then math.clamp(info.czas, 1, 6) else SC.czasS
	local sc = zacznij("enchanter")
	local folder = sc.folder
	task.spawn(function()
		kontener:SetAttribute("KlipMaga", tostring(gestMaga()))
	end)
	local runy = {}
	for i = 0, 15 do
		local a = i * math.pi * 2 / 16
		table.insert(runy, { p = czesc(folder, "Krag", Vector3.new(0.55, 0.06, 0.1), MAGIA, 1), a = a, r = 1.5, kier = 1 })
	end
	for i = 0, 7 do
		local a = i * math.pi * 2 / 8
		table.insert(runy, { p = czesc(folder, "Krag", Vector3.new(0.6, 0.06, 0.08), MAGIA, 1), a = a, r = 0.9, kier = -1 })
	end
	for i = 0, 3 do
		local a = i * math.pi / 2 + math.pi / 4
		table.insert(runy, { p = czesc(folder, "Runa", Vector3.new(0.24, 0.06, 0.24), MAGIA, 1), a = a, r = 1.2, kier = 1,
			runa = true })
	end
	local rdzen = czesc(folder, "Rdzen", Vector3.new(0.3, 0.3, 0.3), MAGIA, 1, Enum.PartType.Ball)
	rdzen.CFrame = CFrame.new(srodek + Vector3.new(0, 0.5, 0))
	local magia = emiter(rdzen, MAGIA, 0.18, 2.5, 1.2, Vector3.new(0, 3, 0))
	magia.SpreadAngle = Vector2.new(180, 180)
	magia.Rate = 26
	dzwiek("czar", rdzen, 0.6)
	local czasy = { blysk = nil }
	local blysnelo = false
	local t0 = os.clock()
	local koniecPo = czas + 2.4
	function sc.dokoncz(r)
		info.rzadkosc = r
		if blysnelo and folder.Parent then
			local t = os.clock() - t0
			blysk(folder, srodek + Vector3.new(0, 0.5, 0), r, t, czasy)
			dzwiek(if mocna(r) then "koniecMocny" else "koniec", czasy.blysk.kula, 0.8)
			koniecPo = math.max(koniecPo, t + 2.4)
		end
	end
	sc.polaczenie = RunService.Heartbeat:Connect(function()
		local t = os.clock() - t0
		local kol = kolorRzadkosci(info.rzadkosc)
		local wej = math.clamp(t / 0.5, 0, 1)
		local wyj = math.clamp((t - czas) / 0.35, 0, 1)
		local barwa = math.clamp((t - (czas - 0.5)) / 0.3, 0, 1)
		local przezr = 1 - (0.75 + 0.2 * barwa) * wej * (1 - wyj)
		local kolor = MAGIA:Lerp(kol, barwa)
		local h = srodek.Y + 0.08 + 0.25 * wej
		for _, r in runy do
			local a = r.a + t * 1.6 * r.kier
			local pos = Vector3.new(srodek.X + math.cos(a) * r.r, h, srodek.Z + math.sin(a) * r.r)
			r.p.CFrame = if r.runa then CFrame.new(pos) * CFrame.Angles(0, -a + math.pi / 4, 0)
				else CFrame.new(pos) * CFrame.Angles(0, -a, 0) * CFrame.Angles(0, math.pi / 2, 0)
			r.p.Transparency = przezr
			r.p.Color = kolor
		end
		rdzen.Transparency = przezr
		rdzen.Color = kolor
		magia.Color = ColorSequence.new(kolor)
		if not blysnelo and t >= czas - 0.35 then
			blysnelo = true
			magia.Rate = 0
			blysk(folder, srodek + Vector3.new(0, 0.5, 0), info.rzadkosc, t, czasy)
			dzwiek(if mocna(info.rzadkosc) then "koniecMocny" else "koniec", czasy.blysk.kula, 0.8)
		end
		krokBlysku(czasy.blysk, t)
		if t > koniecPo then
			sc.koniec()
		end
	end)
	return sc
end

-- sam błysk rzadkości w miejscu scenki (most: lokalna scenka już się skończyła, a wynik z serwera dopiero przyszedł)
local function samBlysk(info)
	local srodek = if info.miejsce == "kuznia" then kowadlo() else lada()
	if not srodek then
		return false
	end
	srodek += Vector3.new(0, if info.miejsce == "kuznia" then 1.1 else 0.5, 0)
	local sc = zacznij(info.miejsce)
	local czasy = { blysk = nil }
	local t0 = os.clock()
	blysk(sc.folder, srodek, info.rzadkosc, 0, czasy)
	dzwiek(if mocna(info.rzadkosc) then "koniecMocny" else "koniec", czasy.blysk.kula, 0.8)
	sc.polaczenie = RunService.Heartbeat:Connect(function()
		local t = os.clock() - t0
		krokBlysku(czasy.blysk, t)
		if t > 2.4 then
			sc.koniec()
		end
	end)
	return true
end

------------------------------------------------------------------ most do okien Pawła (1.12.2026)
-- Okna kuźni i enchantera (src/client, Paweł) przy FORGE / ENCHANT strzelają u klienta ReplicatedStorage.ScenkaLosowania
-- (BindableEvent, tworzy go OknaLosowania): Fire("start", "kuznia" | "enchanter", { czas, … }) i Fire("koniec", rodzaj).
-- Na „start” scenka gra od razu lokalnie (rzadkość jeszcze nieznana → neutralny, biały błysk). Zdarzenie serwera dla
-- TEGO gracza (info.kto = jego UserId) w ciągu MOST_S s od lokalnego startu nie gra drugiej scenki — tylko ją kończy
-- kolorem rzadkości (przed błyskiem: błysk od razu w kolorze; po neutralnym błysku: drugi błysk w kolorze; scenka już
-- zniknęła: sam błysk). Atrybuty kontenera (u klienta, do prób): ScenkiLokalne, ScenkiDokonczone, OstatniSygnalOkna.
local MOST_S = 5
local lokalne = {} -- miejsce → { t, sc }
local nLokalnych, nDokonczonych = 0, 0
local gracz = game:GetService("Players").LocalPlayer

local function startLokalny(rodzaj, dane)
	if rodzaj ~= "kuznia" and rodzaj ~= "enchanter" then
		return
	end
	local d = if type(dane) == "table" then dane else {}
	local info = { miejsce = rodzaj, rzadkosc = nil, czas = if type(d.czas) == "number" then d.czas else nil,
		slot = if type(d.slot) == "string" then d.slot else nil }
	local ok, sc = pcall(if rodzaj == "kuznia" then scenkaKuzni else scenkaMaga, info)
	if not ok then
		warn(D.prefiks .. "scenka z okna: " .. tostring(sc))
		return
	end
	if sc then
		lokalne[rodzaj] = { t = os.clock(), sc = sc }
		nLokalnych += 1
		kontener:SetAttribute("ScenkiLokalne", nLokalnych)
	end
end

-- zdarzenie serwera po lokalnym starcie tego gracza → true (obsłużone: bez drugiej scenki)
local function dokonczLokalna(info)
	local l = lokalne[info.miejsce]
	if not l or info.kto ~= gracz.UserId or os.clock() - l.t > MOST_S then
		return false
	end
	lokalne[info.miejsce] = nil
	local ok, blad = pcall(function()
		if trwa[info.miejsce] == l.sc and type(l.sc.dokoncz) == "function" then
			l.sc.dokoncz(info.rzadkosc)
		else
			samBlysk(info)
		end
	end)
	if not ok then
		warn(D.prefiks .. "dokończenie scenki: " .. tostring(blad))
	end
	nDokonczonych += 1
	kontener:SetAttribute("ScenkiDokonczone", nDokonczonych)
	kontener:SetAttribute("OstatniaScenkaKlienta", string.format("%s:%s:%s", info.miejsce, tostring(info.rzadkosc),
		tostring(info.slot or info.zaklecie)))
	return true
end

local function podepnijOkna(e)
	if not e:IsA("BindableEvent") then
		return false
	end
	e.Event:Connect(function(co, rodzaj, dane)
		kontener:SetAttribute("OstatniSygnalOkna", tostring(co) .. ":" .. tostring(rodzaj))
		if co == "start" then
			startLokalny(rodzaj, dane)
		elseif co == "wynik" and type(dane) == "table" and dane.skrocone == true and trwa[rodzaj] then
			trwa[rodzaj].koniec() -- Karol 30.12 (zadanie: skracanie animacji): gracz skrócił scenkę — bez spóźnionych iskier i dźwięku
		end
	end)
	return true
end

do
	local e = RS:FindFirstChild("ScenkaLosowania")
	if not (e and podepnijOkna(e)) then
		-- sygnał tworzy skrypt okna Pawła — czekamy na niego bez ostrzeżeń WaitForChild
		local c
		c = RS.ChildAdded:Connect(function(d)
			if d.Name == "ScenkaLosowania" and podepnijOkna(d) then
				c:Disconnect()
			end
		end)
	end
end

------------------------------------------------------------------ zdarzenie od serwera
local rf = RS:WaitForChild(D.zdalne.kuznia, 120)
local ev = rf and rf:WaitForChild(D.zdalne.scenka, 30)
if not (ev and ev:IsA("RemoteEvent")) then
	warn(D.prefiks .. "brak ReplicatedStorage/" .. D.zdalne.kuznia .. "/" .. D.zdalne.scenka .. " — scenki wyłączone")
	return
end

ev.OnClientEvent:Connect(function(info)
	if type(info) ~= "table" or (info.miejsce ~= "kuznia" and info.miejsce ~= "enchanter") then
		return
	end
	if dokonczLokalna(info) then
		return
	end
	local ok, w = pcall(if info.miejsce == "kuznia" then scenkaKuzni else scenkaMaga, info)
	if not ok then
		warn(D.prefiks .. "scenka: " .. tostring(w))
		return
	end
	if w then
		odegrane += 1
		kontener:SetAttribute("ScenkiOdegrane", odegrane)
		kontener:SetAttribute("OstatniaScenkaKlienta", string.format("%s:%s:%s", info.miejsce, tostring(info.rzadkosc),
			tostring(info.slot or info.zaklecie)))
	end
end)
