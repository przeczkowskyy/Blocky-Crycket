--!strict
--[[
	JajkoKoroweClient — leśne jajo w świecie (Paweł 24.11; baza u Pawła do pokazania Karolowi).
	Model: artefakt Pawła „Leśne jajo 3D” przeniesiony 1:1 (zasób 92671202213818, ustawienie:
	tools/studio/jajo_lesne_ustaw.luau) — Workspace/JajkoKorowePodglad/"Jajko korowe": Egg (całe jajo), ShellBottom,
	ShellTopLeft, ShellTopRight (kawałki skorupy, w spoczynku niewidoczne), RockBed, Crystals, Shards, Mushroom*,
	Korzen (niewidzialny PrimaryPart, przód = LookVector). Serwer: src/server/JajkoKorowe.server.luau (zakup przez
	serwer petów Karola; „wyklucie” do wszystkich).

	Karta petów nad jajkiem (układ tablicy Karola): tło z grafiki (KartaPetowJajka), w ramkach modele petów 3D
	z klocków Karola, obok szansa, nazwa i umiejętność; na dole klawisz E, cena i rybka.

	Wyklucie jak w artefakcie: jajo trzęsie się coraz mocniej, żyły świecą jaśniej; potem całe jajo zamienia się
	w kawałki skorupy — odlatuje prawa górna część, po chwili lewa, zostaje dół z rdzeniem w kolorze rzadkości,
	wyrasta słup światła, lecą iskry, nad jajem napis z petem.
	Scenka otwierania (tylko u kupującego): kamera przed jajem (całe jajo w kadrze), gracz, jego bohater i pet
	niewidoczni, HUD i karta schowane, czarne pasy. Jajo nie pęka samo — 3 kliknięcia (mysz, dotyk, spacja), każde to
	szarpnięcie i komiksowy dymek (grafika Pawła DymekKomiks + napis); ostatnie = BOOM!. Bez kliknięcia przez
	CZEKAJ_S s scenka idzie dalej sama. Inni gracze widzą wyklucie od razu w całości.

	26.11 (Paweł: „niech zrobi agent Karola, wzorując się na animacji jaja lasu”): ta sama karta i scenka dla jajek
	Bagna i Dżungli (swiat/jajka_biomow) — modele z atrybutem JajkoId w Workspace/JajkaBiomowPodglad, karta nad
	„Punkt <nazwa modelu>”. Kolory żył i blasku z atrybutów modelu KolorZyl / KolorBlasku (bez atrybutu — leśne).
	Umowa z JajkaBiomowSpoczynek (ruch tych jajek w spoczynku): na czas scenki atrybut Wyklucie = true — wtedy jajem
	i blaskiem steruje ten skrypt, poza scenką tamten (jeden „pisarz” CFrame); w chwili BOOM KolorRzadkosci i Final += 1
	(ozdoby grają finał). Leśnym jajem ten skrypt rusza zawsze, jak dotąd. Bez modelu jajko jest pomijane; ze
	StreamingEnabled modele mogą przychodzić później — co sekundę sprawdzamy, co stoi w świecie.

	29.11 (Paweł: „zajebista kreskówkowa animacja przy trafieniu legendarnego peta i trochę słabsza dla epickiego”):
	pokaz rzadkości — sekcja „pokaz rzadkości” niżej. Próba bez zakupu (Studio): u klienta
	workspace:SetAttribute("JajkoTestPokazu", "<id jajka>:<id peta>"), np. "jajko_lesne:jelonek_gaju".
	Tego samego dnia (Paweł: „dźwięki crackowania jajka… oraz dźwięki przy animacji tych najrzadszych petów… żeby
	efekty były bardziej komiksowe”): dźwięki z darmowej biblioteki Robloxa (tabela DZWIEKI — nic nie jest wgrywane)
	i komiksowe dodatki pokazu: linie skupienia, ramka kadru, wybuch z grafiki dymka za petem, napis na banderoli
	z cieniem, iskry-romby.
	29.11 wieczorem (agent Karola, zadanie Pawła „dopracować animację trafienia rzadkich petów”; Karol: „leć wszystko”,
	pytanie 128 — wariant b, zostaje z poprawkami): epicki i legendarny pet po wyłonieniu robi swój popis (klip „popis”
	z modelu, ten sam co w grze przy graczu — swiat/postacie/<id>.py), a w chwili uderzenia popisu idzie fala, dźwięk
	i dymek peta (np. jaguar „ROAR!” → „mew”; dane: efekty_rzadkosci w DanePetow). Brakujące dźwięki z arkusza efektów
	gry (ARKUSZ niżej — zasób już wgrany, ten sam co w bramie i BONK; nic nowego nie wgrywano): świst przy wyrastaniu
	słońca, czar przy epickim, brzdęk przy iskrach-rombach, pyknięcia konfetti, dżingiel przy „JACKPOT!”, ryk jaguara.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")
local RunService = game:GetService("RunService")
local UIS = game:GetService("UserInputService")
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")

local player = Players.LocalPlayer
local WyklucieCandy = require(script.Parent:WaitForChild("WyklucieCandy")) :: any -- scenka jajek Candy Sky (15.12)

local KOLOR_ZYL = Color3.fromRGB(83, 232, 154) -- leśne (jajka biomów: atrybut KolorZyl modelu)
local KOLOR_BLASKU = Color3.fromHex("E6FFF0") -- leśne (atrybut KolorBlasku)
local LESNE = { id = "jajko_lesne", kontener = "JajkoKorowePodglad", model = "Jajko korowe", punkt = "PunktJajka" }
local BIOMY = "JajkaBiomowPodglad" -- kontener jajek Bagna i Dżungli (swiat/jajka_biomow)
-- Karol 17.12 (zadanie: Pustynia — jajko Pustyni „jajko_pustyni” w scenkach jajka, napis jak na karcie jajka)
local TYTULY = { jajko_lesne = "FOREST EGG", jajko_bagienne = "SWAMP EGG", jajko_dzungli = "JUNGLE EGG", jajko_pustyni = "DESERT EGG", jajko_gor = "PEAK EGG" } -- Paweł 21.12: + jajko Gór
local RYBKA = "rbxassetid://140692028894580" -- CandyMenuRybka (Candy Sky)
local DYMEK = "rbxassetid://105383434661458" -- DymekKomiks (grafika Pawła, 855 × 650)
-- Dźwięki scenki — darmowe zasoby z biblioteki Robloxa (Pro Sound Effects, APM Music, Daily Sounds), nic własnego:
-- trzaski skorupy przy kliknięciach, pyknięcie dymka, narastanie i bicie serca (napięcie przed legendarnym),
-- huk przy pęknięciu, błysk przy wyłonieniu peta, fanfara (legendarny) i werbel (epicki).
local DZWIEKI: { [string]: number } = { trzask1 = 9113959343, trzask2 = 9113959332, trzask3 = 9113959071, trzask4 = 9113958797,
	pyk = 106984966606682, narastanie = 94077390731779, huk = 94978851787238, serce = 132163421525060, blysk = 130378474223829,
	fanfara = 9045751375, werbel = 9042819908 }
-- arkusz efektów gry (assets/audio/arkusz/sfx_arkusz_a.json, zasób 93573204965127 — wgrany 17.11, ten sam w bramie i BONK):
-- odcinek = { początek, koniec } w sekundach; dzwiek() gra go od początku i ucina na końcu
local ARKUSZ = 93573204965127
local ODCINKI: { [string]: { number } } = { swist = { 29.676, 31.2 }, czar = { 37.1278, 39.7109 }, dzingiel = { 0.25, 2.627 },
	brzdek = { 21.3673, 22.1 }, plusk = { 15.042, 15.4167 }, ryk = { 33.2437, 35.4 }, smig = { 45.1785, 45.8346 } }

type Lot = { czesc: BasePart, pos: Vector3, obrot: CFrame, v: Vector3, w: Vector3, t0: number }
type PokazPeta = { model: Model?, kotwica: BasePart, gui: BillboardGui, zywy: boolean }
type Jajko = {
	id: string, -- id jajka w danych petów Karola (jajko_lesne, jajko_bagienne, jajko_dzungli, jajko_pustyni — Karol 17.12 (zadanie: Pustynia — jajko Pustyni))
	kolorZyl: Color3,
	kolorBlasku: Color3,
	wlasnyRuch: boolean, -- leśne: ruch w spoczynku też tutaj; jajka biomów — JajkaBiomowSpoczynek
	zajete: boolean,
	candy: any, -- jajko Candy Sky (atrybut modelu Candy): scenkę gra WyklucieCandy
	pokazany: PokazPeta?,
	-- stan ruchu jaja (ustawiany przez scenkę, czytany co klatkę)
	kolysanie: number, -- amplituda spoczynkowa (radiany)
	trzesienie: number, -- dodatkowe drżenie
	szarpniecie: number, -- chwila ostatniego kliknięcia (os.clock)
	blask: number, -- siła świecenia żył (jak BASE_EM w artefakcie)
	model: Model,
	korzen: BasePart,
	jajo: BasePart,
	dom: CFrame,
	kawalki: { [string]: BasePart },
	domy: { [BasePart]: CFrame },
	blaski: { any },
	rdzen: BasePart,
	slup: BasePart,
	poswiata: BasePart,
	swiatlo: PointLight,
	loty: { Lot },
	skala: number,
}

local Z = RS:WaitForChild("JajkoKoroweZdarzenia") :: RemoteEvent
local F = RS:WaitForChild("JajkoKorowe") :: RemoteFunction
local jajka: { [Model]: Jajko } = {} -- jajka w świecie (leśne i biomów), gotowe do scenki

-- wielkie litery z polskimi znakami (string.upper zmienia tylko ASCII)
local PL = { ["ą"] = "Ą", ["ć"] = "Ć", ["ę"] = "Ę", ["ł"] = "Ł", ["ń"] = "Ń", ["ó"] = "Ó", ["ś"] = "Ś", ["ź"] = "Ź", ["ż"] = "Ż" }
local function wielkie(t: string): string
	t = string.upper(t)
	for male, duze in pairs(PL) do
		t = t:gsub(male, duze)
	end
	return t
end

------------------------------------------------------------------ dźwięki
-- zrodlo = część w świecie (dźwięk słychać z miejsca jaja — dla graczy obok) albo nil (dźwięk kupującego, bez miejsca)
local function dzwiek(nazwa: string, glosnosc: number, predkosc: number?, zrodlo: Instance?, od: number?): Sound?
	local odcinek = ODCINKI[nazwa]
	local id = if odcinek then ARKUSZ else DZWIEKI[nazwa]
	if not id then
		return nil
	end
	if odcinek then
		od = odcinek[1]
	end
	local snd = Instance.new("Sound")
	snd.Name = "JajkoDzwiek_" .. nazwa
	snd.SoundId = "rbxassetid://" .. tostring(id)
	snd.Volume = glosnosc
	snd.PlaybackSpeed = predkosc or 1
	if zrodlo then
		snd.RollOffMode = Enum.RollOffMode.Linear
		snd.RollOffMinDistance = 12
		snd.RollOffMaxDistance = 70
	end
	snd.Parent = zrodlo or SoundService
	if od then
		snd.TimePosition = od
	end
	snd:Play()
	snd.Ended:Once(function()
		snd:Destroy()
	end)
	if odcinek then -- odcinek arkusza: stop na końcu odcinka (z poprawką na tempo)
		task.delay((odcinek[2] - odcinek[1]) / (predkosc or 1), function()
			if snd.Parent then
				snd:Destroy()
			end
		end)
	end
	task.delay(9, function()
		if snd.Parent then
			snd:Destroy()
		end
	end)
	return snd
end
task.spawn(function() -- wczytanie z wyprzedzeniem, żeby pierwszy trzask nie spóźniał się o pobieranie
	local lista = {}
	for _, id in pairs(DZWIEKI) do
		local snd = Instance.new("Sound")
		snd.SoundId = "rbxassetid://" .. tostring(id)
		table.insert(lista, snd)
	end
	local arkusz = Instance.new("Sound")
	arkusz.SoundId = "rbxassetid://" .. tostring(ARKUSZ)
	table.insert(lista, arkusz)
	pcall(function()
		ContentProvider:PreloadAsync(lista)
	end)
	for _, snd in ipairs(lista) do
		snd:Destroy()
	end
end)

------------------------------------------------------------------ model
local function neon(nazwa: string, ksztalt: Enum.PartType, rodzic: Instance): Part
	local p = Instance.new("Part")
	p.Name = nazwa
	p.Shape = ksztalt
	p.Material = Enum.Material.Neon
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
	p.CastShadow = false
	p.Transparency = 1
	p.Parent = rodzic
	return p
end

local function przygotuj(m: Model, id: string, wlasnyRuch: boolean): Jajko?
	local korzen = m.PrimaryPart or m:FindFirstChild("Korzen")
	local jajo = m:FindFirstChild("Egg")
	if not (korzen and korzen:IsA("BasePart") and jajo and jajo:IsA("BasePart")) then
		return nil
	end
	local skala = m:GetScale()
	local kz, kb = m:GetAttribute("KolorZyl"), m:GetAttribute("KolorBlasku")
	local j: Jajko = { id = id, kolorZyl = if typeof(kz) == "Color3" then kz else KOLOR_ZYL,
		kolorBlasku = if typeof(kb) == "Color3" then kb else KOLOR_BLASKU, wlasnyRuch = wlasnyRuch, zajete = false, candy = nil,
		pokazany = nil, kolysanie = 0.012, trzesienie = 0.0, szarpniecie = -10.0, blask = 0.55,
		model = m, korzen = korzen, jajo = jajo, dom = jajo.CFrame, kawalki = {}, domy = {}, blaski = {},
		rdzen = neon("Rdzen", Enum.PartType.Ball, m), slup = neon("Slup swiatla", Enum.PartType.Cylinder, m),
		poswiata = neon("Poswiata slupa", Enum.PartType.Cylinder, m), swiatlo = Instance.new("PointLight"), loty = {},
		skala = skala }
	for _, n in ipairs({ "ShellBottom", "ShellTopLeft", "ShellTopRight" }) do
		local c = m:FindFirstChild(n)
		if c and c:IsA("BasePart") then
			j.kawalki[n] = c
			j.domy[c] = c.CFrame
			c.Transparency = 1
		end
	end
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("SurfaceAppearance") then
			table.insert(j.blaski, d)
		end
	end
	-- rdzeń: spłaszczona świecąca kula w dolnej połowie skorupy (w artefakcie: kula 0,7 m spłaszczona do połowy,
	-- 1,38 m nad ziemią; korzeń modelu leży 0,21 m niżej)
	local s = skala
	j.rdzen.Size = Vector3.new(1.35, 1.35, 1.35) * s
	j.rdzen.CFrame = korzen.CFrame * CFrame.new(0, 1.59 * s, 0)
	local siatka = Instance.new("SpecialMesh")
	siatka.MeshType = Enum.MeshType.Sphere
	siatka.Scale = Vector3.new(1, 0.5, 1)
	siatka.Parent = j.rdzen
	j.rdzen.Color = j.kolorBlasku
	-- słup światła: walec od rdzenia w górę (oś X walca = wysokość)
	local wys = 7 * s
	for _, c in ipairs({ j.slup, j.poswiata }) do
		c.Size = Vector3.new(wys, 1.1 * s, 1.1 * s)
		c.CFrame = korzen.CFrame * CFrame.new(0, 1.66 * s + wys / 2, 0) * CFrame.Angles(0, 0, math.rad(90))
	end
	j.swiatlo.Name = "SwiatloRdzenia"
	j.swiatlo.Color = j.kolorZyl
	j.swiatlo.Range = 14
	j.swiatlo.Brightness = 0
	j.swiatlo.Parent = j.rdzen
	if m:GetAttribute("Candy") == true then
		j.candy = WyklucieCandy.nowe(m)
		if j.candy then
			return j -- ma własny obrys w siatkach
		end
	end
	local h = Instance.new("Highlight")
	h.Name = "ObrysKomiksowy"
	h.FillTransparency = 1
	h.OutlineColor = Color3.fromRGB(15, 22, 19)
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Adornee = m
	h.Parent = m
	return j
end

------------------------------------------------------------------ pet wyłaniający się ze słupa światła
-- Paweł 24.11: „po otwarciu jajka i pojawieniu lasera wyłania się z niego trafiony pet, nad nim jego nazwa, pod nim
-- rzadkość”. Model peta z klocków budują moduły Karola (PetyProba/Moduly: RigPetow.zbuduj + Rig_<pet>, bez zmian
-- u niego; poza Studio jego moduł jest pusty — wtedy lecą same napisy). Wszystko tylko u klienta.
-- Pokazany pet jest osobny dla każdego jajka (j.pokazany): wyklucie przy innym jajku go nie chowa.
local function schowajPeta(j: Jajko)
	local p = j.pokazany
	j.pokazany = nil
	if p then
		p.zywy = false
		p.gui:Destroy()
		p.kotwica:Destroy()
		if p.model then
			p.model:Destroy()
		end
	end
end

local function modulyPeta(petId: string): (any, any)
	local k = workspace:FindFirstChild("PetyProba")
	local mod = k and k:FindFirstChild("Moduly")
	local rig = mod and mod:FindFirstChild("RigPetow")
	local dane = mod and mod:FindFirstChild("Rig_" .. petId, true)
	if not (rig and rig:IsA("ModuleScript") and dane and dane:IsA("ModuleScript")) then
		return nil, nil
	end
	local ok, R, D = pcall(function()
		return require(rig), require(dane)
	end)
	if not ok or type(R) ~= "table" or type(R.zbuduj) ~= "function" then
		return nil, nil
	end
	return R, D
end

local WZLOT_S = 0.9 -- tyle pet wznosi się z rdzenia i rośnie

-- popis rzadkiego peta (29.11, agent Karola): ustawienia z DanePetow.efekty_rzadkosci.pety[<id>] — ułamek klipu
-- „popis”, w którym jest uderzenie, i napisy dymków (tylko u peta, który je ma)
local function efektPeta(petId: string): any
	local k = workspace:FindFirstChild("PetyProba")
	local mod = k and k:FindFirstChild("Moduly")
	local dane = mod and mod:FindFirstChild("DanePetow")
	if not (dane and dane:IsA("ModuleScript")) then
		return nil
	end
	local ok, Dp = pcall(require, dane)
	if not ok or type(Dp) ~= "table" then
		return nil
	end
	local er = (Dp :: any).efekty_rzadkosci
	return if type(er) == "table" and type(er.pety) == "table" then er.pety[petId] else nil
end
-- woła ją wylonPeta w chwili uderzenia popisu; ustawiana niżej (fala, dźwięk i dymek są zdefiniowane dalej)
local naUderzeniuPopisu: (Jajko, string, Color3, any) -> () = function() end

local function wylonPeta(j: Jajko, wynik: any, kolor: Color3)
	schowajPeta(j)
	local s = j.skala
	local lv = j.korzen.CFrame.LookVector
	local przod = Vector3.new(lv.X, 0, lv.Z).Unit
	local start = j.korzen.Position + Vector3.new(0, 1.6 * s, 0)
	local cel = j.korzen.Position + Vector3.new(0, 3.2 * s, 0)
	local kotwica = Instance.new("Part")
	kotwica.Name = "PetZJajkaPunkt"
	kotwica.Size = Vector3.new(0.2, 0.2, 0.2)
	kotwica.Transparency = 1
	kotwica.Anchored, kotwica.CanCollide, kotwica.CanTouch, kotwica.CanQuery = true, false, false, false
	kotwica.Position = start
	kotwica.Parent = workspace

	local R, D = modulyPeta(tostring(wynik.pet))
	local model: Model? = nil
	local skalaPeta, srodek = 1, Vector3.zero
	if R and D then
		local ok, m = pcall(function()
			return (R.zbuduj(D, 1, "PetZJajka"))
		end)
		if ok and typeof(m) == "Instance" and m:IsA("Model") then
			local cf, roz = m:GetBoundingBox()
			skalaPeta = 1.75 * s / math.max(roz.X, roz.Y, roz.Z, 0.1)
			srodek = m:GetPivot():PointToObjectSpace(cf.Position)
			for _, d in ipairs(m:GetDescendants()) do
				if d:IsA("BasePart") then
					d.CanCollide, d.CanTouch, d.CanQuery, d.CastShadow = false, false, false, false
				end
			end
			m:ScaleTo(skalaPeta * 0.12)
			m:PivotTo(CFrame.lookAt(start, start + przod))
			m.Parent = workspace
			model = m
		end
	end

	-- napisy: nazwa nad petem, rzadkość pod nim (jedna tabliczka wyśrodkowana na pecie, środek pusty)
	local b = Instance.new("BillboardGui")
	b.Name = "PetZJajkaNapisy"
	b.Size = UDim2.fromScale(9, 3.1 * s)
	b.AlwaysOnTop = true
	b.LightInfluence = 0
	b.Adornee = kotwica
	local skalaNapisow = Instance.new("UIScale")
	skalaNapisow.Scale = 0
	skalaNapisow.Parent = b
	local function l(t: string, y: number, h: number, c: Color3)
		local x = Instance.new("TextLabel")
		x.BackgroundTransparency = 1
		x.Size = UDim2.fromScale(1, h)
		x.Position = UDim2.fromScale(0, y)
		x.Text = t
		x.TextScaled = true
		x.TextColor3 = c
		x.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
		local st = Instance.new("UIStroke")
		st.Thickness = 3
		st.Color = Color3.fromRGB(26, 20, 16)
		st.Parent = x
		x.Parent = b
	end
	l(tostring(wynik.nazwa or ""), 0, 0.18, Color3.new(1, 1, 1))
	l(wielkie(tostring(wynik.rzadkoscNazwa or "")), 0.825, 0.14, kolor)
	b.Parent = player:WaitForChild("PlayerGui")

	local p: PokazPeta = { model = model, kotwica = kotwica, gui = b, zywy = true }
	j.pokazany = p
	task.spawn(function()
		local t0 = os.clock()
		local u: any = nil
		local napisy = false
		local uderzyl = false
		local efekt = efektPeta(tostring(wynik.pet))
		while p.zywy do
			local dt = RunService.RenderStepped:Wait()
			if not p.zywy then
				break
			end
			local t = os.clock() - t0
			local a = math.clamp(t / WZLOT_S, 0, 1)
			local e = 1 - (1 - a) ^ 3
			local poz = start:Lerp(cel, e)
			local kat = (1 - e) * math.pi * 2 -- obrót przy wznoszeniu, na końcu przodem do kamery
			if a >= 1 then
				poz += Vector3.new(0, math.sin((t - WZLOT_S) * 2.4) * 0.1 * s, 0)
				kat = math.sin((t - WZLOT_S) * 1.3) * 0.3
			end
			kotwica.Position = poz
			if model then
				if a < 1 then
					model:ScaleTo(skalaPeta * (0.12 + 0.88 * e))
				elseif not u then
					model:ScaleTo(skalaPeta)
					local okU, uchwyt = pcall(function()
						local h = R.uchwyt(model, D, skalaPeta)
						-- rzadki pet (ma klip „popis”) od razu robi swój popis, reszta — radość
						if h and not (D.klipy and D.klipy.popis and R.graj(h, "popis", 1, "spoczynek"))
							and not R.graj(h, "radosc", 1, "spoczynek") then
							R.graj(h, "spoczynek")
						end
						return h
					end)
					u = if okU and uchwyt then uchwyt else false
				end
				local obrot = CFrame.lookAt(Vector3.zero, przod) * CFrame.Angles(0, kat, 0)
				model:PivotTo(CFrame.new(poz) * obrot * CFrame.new(-srodek * model:GetScale()))
				if u then
					pcall(R.krok, u, dt)
					if not uderzyl and u.klip == "popis" then
						local dl = R.dlugosc(D, "popis")
						if dl > 0 and u.t / dl >= (if efekt and efekt.uderzenie then efekt.uderzenie else 0.5) then
							uderzyl = true
							task.spawn(naUderzeniuPopisu, j, tostring(wynik.pet), kolor, efekt)
						end
					end
				end
			end
			if not napisy and a >= 0.75 then
				napisy = true
				TS:Create(skalaNapisow, TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
			end
		end
	end)
end

local function spoczynek(j: Jajko)
	schowajPeta(j)
	table.clear(j.loty)
	j.jajo.Transparency = 0
	j.jajo.CFrame = j.dom
	for c, cf in pairs(j.domy) do
		c.CFrame = cf
		c.Transparency = 1
	end
	j.rdzen.Transparency = 1
	j.slup.Transparency = 1
	j.poswiata.Transparency = 1
	j.swiatlo.Brightness = 0
	j.kolysanie, j.trzesienie, j.blask = 0.012, 0, 0.55
end

-- kawałek skorupy odlatuje: w bok od środka jaja i w górę, z obrotem; grawitacja jak w artefakcie (5,2 m/s²)
local function odlot(j: Jajko, nazwa: string, wGore: number, wBok: number)
	local c = j.kawalki[nazwa]
	if not c then
		return
	end
	local s = j.skala
	local od = c.Position - j.korzen.Position
	local kier = Vector3.new(od.X, 0, od.Z)
	kier = if kier.Magnitude > 0.01 then kier.Unit else j.korzen.CFrame.RightVector
	local strona = if kier:Dot(j.korzen.CFrame.RightVector) >= 0 then 1 else -1
	table.insert(j.loty, { czesc = c, pos = c.Position, obrot = c.CFrame.Rotation, v = kier * wBok * s + Vector3.new(0, wGore * s, 0),
		w = Vector3.new((math.random() - 0.5) * 3, (math.random() - 0.5) * 2, -strona * (2 + math.random() * 1.2)), t0 = os.clock() })
end

local function slup(j: Jajko, kolor: Color3)
	local s = j.skala
	local wys = j.slup.Size.X
	j.slup.Color = j.kolorBlasku
	j.slup.Size = Vector3.new(wys, 0.15, 0.15)
	j.slup.Transparency = 0.05
	TS:Create(j.slup, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = Vector3.new(wys, 0.8 * s, 0.8 * s) }):Play()
	j.poswiata.Color = kolor
	j.poswiata.Size = Vector3.new(wys, 0.2, 0.2)
	j.poswiata.Transparency = 0.55
	TS:Create(j.poswiata, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Size = Vector3.new(wys * 1.03, 1.9 * s, 1.9 * s) }):Play()
end

local function iskry(j: Jajko, kolor: Color3, ile: number)
	local e = Instance.new("ParticleEmitter")
	e.Color = ColorSequence.new(kolor, j.kolorZyl)
	e.LightEmission = 1
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.4), NumberSequenceKeypoint.new(1, 0) })
	e.Speed = NumberRange.new(9, 18)
	e.SpreadAngle = Vector2.new(60, 60)
	e.Lifetime = NumberRange.new(0.7, 1.3)
	e.Acceleration = Vector3.new(0, -14, 0)
	e.Rate = 0
	e.Parent = j.rdzen
	e:Emit(ile)
	task.delay(2.2, function()
		e:Destroy()
	end)
end

------------------------------------------------------------------ karta petów (układ tablicy Karola)
-- jedna karta na jajko w świecie (id jajka → karta nad jego punktem E)
type Karta = { id: string, gui: BillboardGui, etykiety: { [string]: TextLabel }, ikony: { ImageLabel },
	ramki: { ImageLabel }, szanse: any, cena: number?, ile: number, opisy: any }
local karty: { [string]: Karta } = {}

--[[ Karta szans nad jajkiem w stylu Candy Sky (makieta 29_jajko_karta, playtest Pawła #2, 14.12): złożona z części
	już wgranych — rama z płyty okna (Kit.Okna.Plyta, kawałki ImageRect), tytuł na żółtej pigułce, kafle w ramkach
	rzadkości z ikonami 2D petów (Shared.IkonyPetow) zamiast modeli 3D, klawisz E i zielony HATCH z ceną.
	Układ w pikselach projektu 640 × 900; UIScale dopasowuje go do rozmiaru billboardu (skala w studach). ]]
local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local IkonyPetow = require(RS:WaitForChild("Shared"):WaitForChild("IkonyPetow")) :: any
local Liczby = require(RS:WaitForChild("Shared"):WaitForChild("Liczby")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local OpisPetaJajka = require(script.Parent:WaitForChild("OpisPetaJajka")) :: any -- opis peta po stuknięciu (2.01.2027)
local KW, KH = 640, 900 -- projekt karty
local RZ_KIT = { pospolity = "common", zwykly = "uncommon", rzadki = "rare", epicki = "epic", legendarny = "legendary" }
local RZEDY_Y = { 126, 240, 354, 468, 582 } -- góra każdego rzędu
local RZAD_H = 110
local BIEL = Color3.fromRGB(248, 254, 255)

-- jeden kawałek płyty okna (ImageRect w pikselach kafla) położony w pikselach projektu
local function kawalekPlyty(rodzic: Instance, kafel: number, x0: number, y0: number, x1: number, y1: number,
	px: number, py: number, pw: number, ph: number)
	local im = Instance.new("ImageLabel")
	im.BackgroundTransparency, im.BorderSizePixel, im.ScaleType = 1, 0, Enum.ScaleType.Stretch
	im.Image = Kit.Okna.Plyta[kafel]
	im.ImageRectOffset, im.ImageRectSize = Vector2.new(x0, y0), Vector2.new(x1 - x0, y1 - y0)
	im.Position, im.Size = UDim2.fromOffset(px, py), UDim2.fromOffset(pw + 1, ph + 1)
	im.ZIndex = 1
	im.Parent = rodzic
end

-- rama karty: rogi z czterech kafli płyty, boki rozciągnięte, środek biały (kafle 992 × 575, pod limitem 1024 px)
local function ramaKarty(rodzic: Instance, x: number, y: number, w: number, h: number)
	local s = 0.55
	local lw, rw, th, bh = 110 * s, 110 * s, 133 * s, 123 * s
	local srodek = Instance.new("Frame")
	srodek.BackgroundColor3, srodek.BorderSizePixel, srodek.ZIndex = BIEL, 0, 1
	srodek.Position, srodek.Size = UDim2.fromOffset(x + lw - 4, y + th - 4), UDim2.fromOffset(w - lw - rw + 8, h - th - bh + 8)
	srodek.Parent = rodzic
	kawalekPlyty(rodzic, 1, 0, 58, 110, 191, x, y, lw, th) -- lewy górny róg
	kawalekPlyty(rodzic, 1, 200, 58, 420, 191, x + lw, y, w - lw - rw, th) -- góra (przed banerem płyty)
	kawalekPlyty(rodzic, 2, 883, 58, 993, 191, x + w - rw, y, rw, th) -- prawy górny róg
	kawalekPlyty(rodzic, 1, 0, 300, 110, 500, x, y + th, lw, h - th - bh) -- lewy bok
	kawalekPlyty(rodzic, 2, 883, 300, 993, 500, x + w - rw, y + th, rw, h - th - bh) -- prawy bok
	kawalekPlyty(rodzic, 3, 0, 452, 110, 575, x, y + h - bh, lw, bh) -- lewy dolny róg
	kawalekPlyty(rodzic, 3, 300, 452, 520, 575, x + lw, y + h - bh, w - lw - rw, bh) -- dół
	kawalekPlyty(rodzic, 4, 883, 452, 993, 575, x + w - rw, y + h - bh, rw, bh) -- prawy dolny róg
end

local function napisKarty(k: Karta, rodzic: Instance, nazwa: string, x: number, y: number, w: number, h: number,
	kolor: Color3, px: number, gruby: boolean, obrys: number, wyrownanie: Enum.TextXAlignment?): TextLabel
	local t = Rama.napis(rodzic, "", {
		Name = nazwa,
		Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(w, h),
		TextColor3 = kolor,
		TextXAlignment = wyrownanie or Enum.TextXAlignment.Center,
		FontFace = if gruby then Rama.LG else Rama.FREDOKA,
		ZIndex = 4,
	}, px, obrys)
	k.etykiety[nazwa] = t
	return t
end

local function zbudujTablice(punkt: BasePart, id: string, tytul: string): Karta
	local b = Instance.new("BillboardGui")
	local k: Karta = { id = id, gui = b, etykiety = {}, ikony = {}, ramki = {}, ile = 1, opisy = {} }
	b.Name = "SzanseJajka"
	-- Karol 2.01.2027 (zadanie: uwagi graczy): karta większa (było 4,4 studa), dolna krawędź w tym samym miejscu
	b.Size = UDim2.fromScale(5.2, 5.2 * KH / KW)
	b.StudsOffset = Vector3.new(5, 2.06, 0)
	b.MaxDistance = 28
	b.LightInfluence = 0
	b.Adornee = punkt
	local f = Instance.new("Frame")
	f.Name = "Projekt"
	f.BackgroundTransparency = 1
	f.Size = UDim2.fromOffset(KW, KH)
	f.Parent = b
	local skala = Instance.new("UIScale")
	skala.Parent = f
	local function dopasuj()
		skala.Scale = math.max(0.01, b.AbsoluteSize.X / KW)
	end
	b:GetPropertyChangedSignal("AbsoluteSize"):Connect(dopasuj)
	dopasuj()
	ramaKarty(f, 0, 38, KW, KH - 38)
	-- tytuł na żółtej pigułce, nachodzi na górną krawędź ramy (jak w makiecie)
	local pig = Male.pigulka(f, "Zolta", { Name = "Tytul", Position = UDim2.fromOffset(KW / 2 - 205, 0),
		Size = UDim2.fromOffset(410, 88), ZIndex = 3 })
	napisKarty(k, pig, "Tytul", 30, 10, 350, 64, Color3.new(1, 1, 1), 54, true, 4).Text = tytul
	for i, y in ipairs(RZEDY_Y) do
		-- kafel w ramce rzadkości z ikoną peta
		local ramka = Instance.new("ImageLabel")
		ramka.Name = "Ramka" .. i
		ramka.BackgroundTransparency, ramka.ScaleType = 1, Enum.ScaleType.Fit
		ramka.Image = Kit.Ramka.common
		ramka.Position, ramka.Size = UDim2.fromOffset(70, y + 6), UDim2.fromOffset(100, 100)
		ramka.ZIndex = 2
		ramka.Parent = f
		k.ramki[i] = ramka
		local ik = Instance.new("ImageLabel")
		ik.Name = "Ikona"
		ik.BackgroundTransparency, ik.ScaleType = 1, Enum.ScaleType.Fit
		ik.AnchorPoint, ik.Position, ik.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromScale(0.78, 0.78)
		ik.ZIndex = 3
		ik.Parent = ramka
		k.ikony[i] = ik
		napisKarty(k, f, "Pet" .. i, 186, y + 12, 280, 44, Color3.new(1, 1, 1), 40, true, 3.5, Enum.TextXAlignment.Left)
		-- umiejętność: do dwóch linijek (długie opisy epickich i legendarnych nie kurczą się do nieczytelnych)
		local sk = napisKarty(k, f, "Skill" .. i, 188, y + 58, 290, 46, Rama.GRANAT, 22, false, 0, Enum.TextXAlignment.Left)
		sk.TextWrapped = true
		sk.TextYAlignment = Enum.TextYAlignment.Top
		napisKarty(k, f, "Szansa" .. i, 466, y + 30, 112, 52, Color3.new(1, 1, 1), 46, true, 4, Enum.TextXAlignment.Right)
		if i < #RZEDY_Y then
			local linia = Instance.new("Frame")
			linia.BackgroundColor3, linia.BorderSizePixel = Color3.fromRGB(200, 222, 240), 0
			linia.Position, linia.Size = UDim2.fromOffset(70, y + RZAD_H + 1), UDim2.fromOffset(505, 3)
			linia.ZIndex = 2
			linia.Parent = f
		end
	end
	local kom = napisKarty(k, f, "Komunikat", 70, 704, 505, 34, Color3.fromHex("C8322A"), 28, false, 0)
	kom.ZIndex = 5
	-- Karol 22.12: co teraz dają graczowi węzły jajek z drzewka (w tym samym miejscu co komunikat, gdy go nie ma)
	napisKarty(k, f, "Premie", 50, 704, 545, 34, Color3.fromHex("7A3FC8"), 27, false, 0)
	-- dół: klawisz E i zielony HATCH z ceną w Rybkach
	local kl = Instance.new("ImageLabel")
	kl.Name = "KlawiszE"
	kl.BackgroundTransparency, kl.ScaleType = 1, Enum.ScaleType.Fit
	kl.Image = Kit.Male.Klawisz[1]
	kl.Position, kl.Size = UDim2.fromOffset(72, 744), UDim2.fromOffset(84, 85)
	kl.ZIndex = 3
	kl.Parent = f
	napisKarty(k, kl, "PrzyciskE", 12, 10, 60, 60, Rama.INK, 52, true, 0).Text = "E"
	local guz = Male.pigulka(f, "Zielona", { Name = "Hatch", Position = UDim2.fromOffset(176, 744),
		Size = UDim2.fromOffset(402, 86), ZIndex = 3 })
	napisKarty(k, guz, "Hatch", 30, 18, 150, 50, Color3.new(1, 1, 1), 44, true, 4, Enum.TextXAlignment.Left).Text = "HATCH"
	napisKarty(k, guz, "Cena", 196, 18, 114, 50, Color3.new(1, 1, 1), 44, true, 4, Enum.TextXAlignment.Right)
	local ryb = Instance.new("ImageLabel")
	ryb.Name = "Rybka"
	ryb.BackgroundTransparency, ryb.ScaleType = 1, Enum.ScaleType.Fit
	ryb.Image = RYBKA
	ryb.Position, ryb.Size = UDim2.fromOffset(318, 13), UDim2.fromOffset(62, 60)
	ryb.ZIndex = 5
	ryb.Parent = guz
	-- Karol 2.01.2027 (zadanie: uwagi graczy): najechanie na peta (telefon: stuknięcie) pokazuje, co daje
	OpisPetaJajka.podepnij(b, f, RZEDY_Y, RZAD_H, k.opisy)
	b.Parent = player:WaitForChild("PlayerGui")
	karty[id] = k
	return k
end

-- cena i napis guzika: z DOUBLE HATCH jeden zakup otwiera dwa jajka (gdy gracza stać tylko na jedno — jedno)
local function odswiezCene(k: Karta)
	local cena = k.cena
	if not cena then
		k.etykiety["Cena"].Text = ""
		return
	end
	local zl = player:GetAttribute("Gold")
	local ile = if typeof(zl) == "number" and cena > 0 then math.clamp(math.floor(zl / cena), 1, k.ile) else k.ile
	k.etykiety["Cena"].Text = Liczby.skrot(cena * ile)
	k.opisy.cena = k.etykiety["Cena"].Text -- pasek na telefonie (OpisPetaJajka)
	k.etykiety["Hatch"].Text = if ile > 1 then "HATCH " .. ile else "HATCH"
end

-- „RARE OR BETTER IN 3 EGGS” / „LUCK +50%  ·  TWIN 20%” (Karol 22.12); pusty bez węzłów jajek
local function tekstPremii(p: any): string
	if type(p) ~= "table" then
		return ""
	end
	local t = {}
	if type(p.szczescie) == "number" and p.szczescie > 0 then
		table.insert(t, string.format("LUCK +%g%%", p.szczescie))
	end
	if type(p.blizniak) == "number" and p.blizniak > 0 then
		table.insert(t, string.format("TWIN %g%%", p.blizniak))
	end
	if type(p.gniazdo) == "table" and type(p.gniazdo.za) == "number" then
		table.insert(t, if p.gniazdo.za <= 1 then "THIS EGG: RARE+" else string.format("RARE+ IN %d", p.gniazdo.za))
	end
	return table.concat(t, "  ·  ")
end

local function odswiezTablice(k: Karta)
	local etykiety = k.etykiety
	local ok, w = pcall(function()
		return F:InvokeServer("info", k.id)
	end)
	if not (ok and type(w) == "table" and w.ok) then
		return
	end
	k.szanse = w.szanse
	local kolejnosc = { pospolity = 1, zwykly = 2, rzadki = 3, epicki = 4, legendarny = 5 }
	for _, sz in ipairs(w.szanse) do
		local i = kolejnosc[sz.rzadkosc]
		if i then
			local rz = RZ_KIT[sz.rzadkosc] or "common"
			etykiety["Szansa" .. i].Text = string.format("%g%%", math.floor(sz.szansa * 1000 + 0.5) / 10)
			etykiety["Pet" .. i].Text = wielkie(sz.nazwa or "")
			etykiety["Pet" .. i].TextColor3 = Color3.fromHex(Kit.Kolor[rz] or "808A98")
			etykiety["Skill" .. i].Text = sz.krotko or ""
			k.ramki[i].Image = Kit.Ramka[rz] or Kit.Ramka.common
			k.ikony[i].Image = IkonyPetow[sz.pet] or ""
			k.opisy[i] = { rz = rz, nazwa = etykiety["Pet" .. i].Text, szansa = etykiety["Szansa" .. i].Text,
				ikona = k.ikony[i].Image, skill = sz.skill or "", rybki = sz.rybki or "" }
		end
	end
	k.cena = if type(w.cena) == "number" then w.cena else nil
	k.ile = if type(w.ile) == "number" then w.ile else 1
	odswiezCene(k)
	etykiety["Premie"].Text = tekstPremii(w.premie)
end

-- Karol 22.12: węzły jajek z drzewka zmieniają szanse, cenę i liczbę jajek — karty odświeżają się same (serwer przyjmuje
-- pytanie o jedno jajko najwyżej co 0,8 s)
local odswiezanie = false
local function odswiezWszystkie()
	if odswiezanie then
		return
	end
	odswiezanie = true
	task.delay(1, function()
		odswiezanie = false
		for _, k in pairs(karty) do
			task.spawn(odswiezTablice, k)
		end
	end)
end
for _, atrybut in { "ST_EggLuck", "ST_EggNest", "ST_EggTwin", "ST_EggMulti", "ST_EggDiscount", "ST_PetBond" } do
	player:GetAttributeChangedSignal(atrybut):Connect(odswiezWszystkie)
end
player:GetAttributeChangedSignal("Gold"):Connect(function()
	for _, k in pairs(karty) do
		odswiezCene(k)
	end
end)

local function komunikat(t: string, id: string?)
	local karta = karty[id or LESNE.id]
	local k = karta and karta.etykiety["Komunikat"]
	if k then
		local premie = karta.etykiety["Premie"]
		k.Text = t
		premie.Visible = false
		task.delay(2.5, function()
			if k.Text == t then
				k.Text = ""
				premie.Visible = true
			end
		end)
	end
end

------------------------------------------------------------------ scenka otwierania
-- ile kliknięć otwiera jajo. Karol 22.12 („-1 przycisk jest bez sensu”): do 22.12 było 5, a drzewko sprzedawało -1 (FAST
-- HATCH); teraz każdy ma od razu 3, a etapy scenki rozkładają się na nie same
local KLIKI = 3
local function kliki(): number
	return KLIKI
end
local CZEKAJ_S = 7
local NAPISY = { "CLICK!", "CRACK!", "TAP!", "CRRRK!", "POP!" }
local KOLORY_NAPISOW = { "E8452C", "F08A1D", "2F9BE8", "3FAE4F" }
local MIEJSCA = { { 0.24, 0.34 }, { 0.76, 0.3 }, { 0.22, 0.62 }, { 0.78, 0.6 }, { 0.5, 0.2 } }

type Kino = { typ: Enum.CameraType, cf: CFrame, fov: number, gui: ScreenGui, hud: boolean, sterowanie: any,
	ukryte: { BasePart }, klik: BindableEvent, zachecacz: Frame?, tlo: ScreenGui, wierzch: ScreenGui }

-- komiksowy dymek: grafika Pawła (wybuch z ogonkiem) + napis w środku
local function dymek(rodzic: Instance, napisT: string, x: number, y: number, kolor: string, rozmiar: number, trwaly: boolean?): Frame
	local f = Instance.new("Frame")
	f.Name = "Dymek"
	f.BackgroundTransparency = 1
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(x, y)
	f.Size = UDim2.fromScale(rozmiar * 1.3154, rozmiar) -- proporcje grafiki 855 × 650
	f.SizeConstraint = Enum.SizeConstraint.RelativeYY
	f.Rotation = math.random(-10, 10)
	f.ZIndex = 5
	local im = Instance.new("ImageLabel")
	im.BackgroundTransparency = 1
	im.Size = UDim2.fromScale(1, 1)
	im.Image = DYMEK
	im.ScaleType = Enum.ScaleType.Stretch
	im.ZIndex = 5
	im.Parent = f
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.Position = UDim2.fromScale(0.52, 0.43) -- środek „brzucha” dymka (ogonek jest w lewym dolnym rogu)
	t.Size = UDim2.fromScale(0.5, 0.3)
	t.Text = napisT
	t.TextScaled = true
	t.TextColor3 = Color3.fromHex(kolor)
	t.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
	t.ZIndex = 6
	local s = Instance.new("UIStroke")
	s.Thickness = 3
	s.Color = Color3.fromRGB(26, 20, 16)
	s.Parent = t
	t.Parent = f
	local sc = Instance.new("UIScale")
	sc.Scale = 0.2
	sc.Parent = f
	f.Parent = rodzic
	TS:Create(sc, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	if not trwaly then
		task.delay(0.6, function()
			local zn = TS:Create(sc, TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0 })
			zn:Play()
			zn.Completed:Wait()
			f:Destroy()
		end)
	end
	return f
end

-- części, których nie ma być widać w scence: postać gracza, jego bohater z klocków (pakiet Karola) i pety w pobliżu
local function doUkrycia(j: Jajko): { BasePart }
	local lista: { BasePart } = {}
	local srodek = j.korzen.Position
	local function zbierz(korzen: Instance?)
		if not korzen then
			return
		end
		for _, d in ipairs(korzen:GetDescendants()) do
			if d:IsA("BasePart") and not d:IsDescendantOf(j.model) and (d.Position - srodek).Magnitude < 40 then
				table.insert(lista, d)
			end
		end
	end
	zbierz(player.Character)
	local bs = workspace:FindFirstChild("BohaterSwiat")
	zbierz(bs and bs:FindFirstChild("BohaterowieLokalni"))
	local pety = workspace:FindFirstChild("PetyProba")
	if pety then
		for _, d in ipairs(pety:GetDescendants()) do
			if d:IsA("Model") and d.Name:sub(1, 4) == "Pet " then
				zbierz(d)
			end
		end
	end
	return lista
end

-- ujęcie: kamera przed jajem (przód = LookVector korzenia); odległość z wysokości jaja z podstawą
local function ujecie(j: Jajko, mnoznik: number, wyzej: number, bok: number): CFrame
	local p = j.korzen.CFrame
	local wys = 3.03 * j.skala -- jajo ze skałami: 3,03 m w pliku
	local przod = Vector3.new(p.LookVector.X, 0, p.LookVector.Z).Unit
	local wBok = przod:Cross(Vector3.yAxis)
	local odl = wys * 1.9 * mnoznik -- przy polu widzenia 50° jajo zajmuje ok. połowę wysokości ekranu
	return CFrame.lookAt(p.Position + przod * odl + wBok * bok + Vector3.new(0, wys * (0.7 + wyzej), 0),
		p.Position + Vector3.new(0, wys * (0.5 + wyzej * 0.6), 0))
end

local function kamera(cf: CFrame, czas: number, styl: Enum.EasingStyle?)
	local cam = workspace.CurrentCamera
	if cam then
		TS:Create(cam, TweenInfo.new(czas, styl or Enum.EasingStyle.Quad, Enum.EasingDirection.InOut), { CFrame = cf }):Play()
	end
end

local function kinoStart(j: Jajko, bezPasow: boolean?): Kino?
	local cam = workspace.CurrentCamera
	if not cam then
		return nil
	end
	local pg = player:WaitForChild("PlayerGui")
	local hudGui = pg:FindFirstChild("HUD")
	local k: Kino = { typ = cam.CameraType, cf = cam.CFrame, fov = cam.FieldOfView, gui = Instance.new("ScreenGui"),
		hud = if hudGui and hudGui:IsA("ScreenGui") then hudGui.Enabled else false, sterowanie = nil,
		ukryte = doUkrycia(j), klik = Instance.new("BindableEvent"), zachecacz = nil,
		tlo = Instance.new("ScreenGui"), wierzch = Instance.new("ScreenGui") }
	if hudGui and hudGui:IsA("ScreenGui") then
		hudGui.Enabled = false
	end
	for _, karta in pairs(karty) do
		karta.gui.Enabled = false
	end
	for _, c in ipairs(k.ukryte) do
		c.LocalTransparencyModifier = 1
	end
	k.gui.Name = "KinoJajka"
	k.gui.IgnoreGuiInset = true
	k.gui.DisplayOrder = 50
	k.gui.ResetOnSpawn = false
	-- Karol 16.12, noc, telefon: IgnoreGuiInset daje obszar bezpieczny (DeviceSafeInsets), więc pasy i ściemnienia kończyły
	-- się przed wcięciem i paskiem gestów. Tła na cały ekran (ScreenInsets None): KinoJajkaTlo pod napisami (pasy, cień,
	-- linie skupienia, konfetti, winieta i błysk scenki Candy) i KinoJajkaWierzch nad nimi (biały błysk pęknięcia).
	-- Napisy, dymki i pole kliknięć zostają w KinoJajka, w obszarze bezpiecznym.
	local function tloEkranu(g: ScreenGui, nazwa: string, kolejnosc: number)
		g.Name = nazwa
		g.IgnoreGuiInset = true
		g.DisplayOrder = kolejnosc
		g.ResetOnSpawn = false
		pcall(function()
			g.ScreenInsets = Enum.ScreenInsets.None
		end)
		g.Parent = pg
	end
	tloEkranu(k.tlo, "KinoJajkaTlo", 49)
	tloEkranu(k.wierzch, "KinoJajkaWierzch", 51)
	k.gui.Destroying:Connect(function() -- tła znikają razem z kinem (także po błędzie scenki)
		k.tlo:Destroy()
		k.wierzch:Destroy()
	end)
	local pole = Instance.new("TextButton") -- kliknięcia na całym ekranie (mysz i dotyk)
	pole.Name = "Klik"
	pole.BackgroundTransparency = 1
	pole.Text = ""
	pole.AutoButtonColor = false
	pole.Size = UDim2.fromScale(1, 1)
	pole.ZIndex = 2
	pole.Parent = k.gui
	pole.Activated:Connect(function()
		k.klik:Fire()
	end)
	for _, gora in ipairs(if bezPasow then {} else { true, false }) do
		local f = Instance.new("Frame")
		f.BackgroundColor3 = Color3.new(0, 0, 0)
		f.BorderSizePixel = 0
		f.AnchorPoint = Vector2.new(0, if gora then 0 else 1)
		f.Position = UDim2.fromScale(0, if gora then 0 else 1)
		f.Size = UDim2.fromScale(1, 0)
		f.ZIndex = 3
		f.Parent = k.tlo -- Karol 16.12, noc, telefon: od krawędzi do krawędzi
		TS:Create(f, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = UDim2.fromScale(1, 0.09) }):Play()
	end
	k.gui.Parent = pg
	-- (w tej grze nie ma standardowego PlayerModule — ruch zatrzymujemy prędkością postaci)
	local hum = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	if hum then
		k.sterowanie = { hum = hum, predkosc = hum.WalkSpeed, skok = hum.JumpPower }
		hum.WalkSpeed = 0
		hum.JumpPower = 0
	end
	cam.CameraType = Enum.CameraType.Scriptable
	cam.FieldOfView = 50
	return k
end

local function kinoKoniec(k: Kino)
	local cam = workspace.CurrentCamera
	if cam then
		local t = TS:Create(cam, TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut), { CFrame = k.cf, FieldOfView = k.fov })
		t:Play()
		t.Completed:Wait()
		cam.CameraType = if k.typ == Enum.CameraType.Scriptable then Enum.CameraType.Custom else k.typ
	end
	for _, c in ipairs(k.ukryte) do
		if c.Parent then
			c.LocalTransparencyModifier = 0
		end
	end
	k.gui:Destroy()
	k.klik:Destroy()
	if k.sterowanie and k.sterowanie.hum.Parent then
		k.sterowanie.hum.WalkSpeed = k.sterowanie.predkosc
		k.sterowanie.hum.JumpPower = k.sterowanie.skok
	end
	local hudGui = player:WaitForChild("PlayerGui"):FindFirstChild("HUD")
	if hudGui and hudGui:IsA("ScreenGui") and k.hud then
		hudGui.Enabled = true
	end
	for _, karta in pairs(karty) do
		karta.gui.Enabled = true
	end
end

-- czeka na kliknięcie (pole ekranu albo spacja); false, gdy minął czas
local function czekajNaKlik(k: Kino): boolean
	local klikniete = false
	local c1 = k.klik.Event:Connect(function()
		klikniete = true
	end)
	local c2 = UIS.InputBegan:Connect(function(input)
		if input.KeyCode == Enum.KeyCode.Space or input.KeyCode == Enum.KeyCode.ButtonA then
			klikniete = true
		end
	end)
	local t0 = os.clock()
	while not klikniete and os.clock() - t0 < CZEKAJ_S do
		task.wait()
	end
	c1:Disconnect()
	c2:Disconnect()
	return klikniete
end

local function zachecaj(k: Kino)
	if k.zachecacz then
		return
	end
	local d = dymek(k.gui, "CLICK!", 0.82, 0.74, "E8452C", 0.2, true) -- z boku, nie zasłania jaja
	d.Rotation = -5
	k.zachecacz = d
	local sc = d:FindFirstChildWhichIsA("UIScale")
	task.spawn(function()
		task.wait(0.25)
		while d.Parent and sc do
			sc.Scale = 1 + 0.08 * math.sin(os.clock() * 7)
			task.wait()
		end
	end)
end

-- zakup idzie „bez pokazu” (src/server/JajkoKorowe.server.luau): pakiet petów Karola nie gra animacji inkubatora,
-- a napis „Wykluł się…” i swojego peta za graczem trzyma do sygnału ze scenki (lokalny PetyProba/Sygnaly/PokazWyklucia:
-- "odsloniety" — pet wyłonił się ze słupa; "koniec", Vector3 jaja — pet rusza za graczem od jaja)
local function sygnalPetow(co: string, skad: Vector3?)
	local k = workspace:FindFirstChild("PetyProba")
	local s = k and k:FindFirstChild("Sygnaly")
	local e = s and s:FindFirstChild("PokazWyklucia")
	if e and e:IsA("BindableEvent") then
		e:Fire(co, skad)
	end
end

------------------------------------------------------------------ pokaz rzadkości (Paweł 29.11)
-- Trafienie epickiego albo legendarnego peta dostaje własny kreskówkowy pokaz; legendarny jest wyraźnie mocniejszy.
--   legendarny: po pierwszym kawałku skorupy ekran ciemnieje i kamera najeżdża na jajo (chwila napięcia), potem biały
--     błysk, mocny wstrząs kamery, za jajem wyrasta wirujące komiksowe słońce z promieni, po ziemi idą trzy fale,
--     sypią się gwiazdki; gdy pet się wyłoni — napis LEGENDARY! spada litera po literze i faluje, wyskakują dymki
--     i przez kilka sekund leci konfetti;
--   epicki: błysk w kolorze rzadkości, krótki wstrząs, mniejsze i wolniejsze słońce, jedna fala, napis EPIC!.
-- Słońce, fale i gwiazdki są w świecie (widzi je każdy przy jaju); błysk, napis, dymki i konfetti tylko u kupującego.
local POZIOMY: { [string]: number } = { epicki = 1, legendarny = 2 }
type Pokaz = { poziom: number, model: Model, polaczenie: RBXScriptConnection?, gasnie: number?, iskry: ParticleEmitter?,
	wybuch: Part? }

-- wstrząs kamery: co klatkę przesunięcie względem tego, co ustawiła scenka (tween albo ostatnie ujęcie), gasnące do zera
local function wstrzas(sila: number, czas: number)
	local cam = workspace.CurrentCamera
	if not cam then
		return
	end
	local t0 = os.clock()
	local baza = cam.CFrame
	local ostatnia: CFrame? = nil
	local nazwa = "WstrzasJajka" .. tostring(t0)
	RunService:BindToRenderStep(nazwa, Enum.RenderPriority.Camera.Value + 2, function()
		local c = cam.CFrame
		if ostatnia and c == ostatnia then
			c = baza -- nikt inny nie ruszył kamery od naszej klatki: wracamy do miejsca sprzed przesunięcia
		end
		baza = c
		local u = (os.clock() - t0) / czas
		if u >= 1 then
			cam.CFrame = baza
			RunService:UnbindFromRenderStep(nazwa)
			return
		end
		local a = sila * (1 - u) ^ 2
		local nowa = c * CFrame.new((math.random() - 0.5) * a, (math.random() - 0.5) * a, 0) * CFrame.Angles(0, 0, (math.random() - 0.5) * a * 0.05)
		ostatnia = nowa
		cam.CFrame = nowa
	end)
end

-- komiksowe słońce: promienie-trójkąty (po dwa kliny na promień) na płaszczyźnie za jajem, zwróconej do kamery scenki
local function slonce(j: Jajko, kolor: Color3, poziom: number): (Model, (number, number) -> ())
	local s = j.skala
	local lv = j.korzen.CFrame.LookVector
	local przod = Vector3.new(lv.X, 0, lv.Z).Unit
	local bok = przod:Cross(Vector3.yAxis)
	local srodek = j.korzen.Position + Vector3.new(0, 2.7 * s, 0) - przod * 2.4 * s
	local ile = if poziom >= 2 then 14 else 9
	local R = (if poziom >= 2 then 11 else 5.6) * s
	local m = Instance.new("Model")
	m.Name = "SlonceRzadkosci"
	local promienie: { { w: WedgePart, i: number, strona: number } } = {}
	for i = 1, ile do
		for _, strona in ipairs({ -1, 1 }) do
			local w = Instance.new("WedgePart")
			w.Anchored, w.CanCollide, w.CanTouch, w.CanQuery, w.CastShadow = true, false, false, false, false
			w.Material = Enum.Material.Neon
			w.Color = if i % 2 == 0 then kolor else kolor:Lerp(Color3.new(1, 1, 1), 0.5)
			w.Transparency = if poziom >= 2 then 0.45 else 0.6
			w.Size = Vector3.new(0.05, 0.05, 0.05)
			w.CFrame = CFrame.new(srodek)
			w.Parent = m
			table.insert(promienie, { w = w, i = i, strona = strona })
		end
	end
	m.Parent = workspace
	local function ustaw(kat: number, skala: number)
		for _, pr in ipairs(promienie) do
			local a = kat + pr.i * 2 * math.pi / ile
			local d = bok * math.cos(a) + Vector3.yAxis * math.sin(a)
			local n = (bok * -math.sin(a) + Vector3.yAxis * math.cos(a)) * pr.strona
			local dl = math.max(R * skala * (if pr.i % 2 == 0 then 1 else 0.76), 0.05)
			local szer = math.max(dl * math.tan(math.pi / ile * 0.5), 0.05)
			-- klin: ostry koniec w środku słońca, kąt prosty na obwodzie (oś Z klina = kierunek promienia)
			pr.w.Size = Vector3.new(0.08 * s, szer, dl)
			pr.w.CFrame = CFrame.fromMatrix(srodek + d * (dl / 2) + n * (szer / 2), n:Cross(d), n, d)
		end
	end
	return m, ustaw
end

-- fala po ziemi: płaski krąg rozchodzący się od jaja
local function falaSwiatla(j: Jajko, kolor: Color3, zasieg: number, czas: number)
	local f = neon("FalaRzadkosci", Enum.PartType.Cylinder, workspace)
	f.Color = kolor:Lerp(Color3.new(1, 1, 1), 0.3)
	f.Size = Vector3.new(0.12 * j.skala, 1, 1)
	f.CFrame = j.korzen.CFrame * CFrame.new(0, 0.25 * j.skala, 0) * CFrame.Angles(0, 0, math.rad(90))
	f.Transparency = 0.25
	local t = TS:Create(f, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Size = Vector3.new(0.12 * j.skala, zasieg * 2, zasieg * 2), Transparency = 1 })
	t:Play()
	t.Completed:Once(function()
		f:Destroy()
	end)
end

local function gwiazdki(j: Jajko, kolor: Color3, ile: number, stale: number): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	e.Color = ColorSequence.new(Color3.new(1, 1, 1), kolor)
	e.LightEmission = 0.9
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(0.25, 0.9 * j.skala), NumberSequenceKeypoint.new(1, 0) })
	e.Speed = NumberRange.new(6 * j.skala, 16 * j.skala)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Lifetime = NumberRange.new(0.9, 1.8)
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-180, 180)
	e.Drag = 2.5
	e.Rate = stale
	e.Parent = j.rdzen
	e:Emit(ile)
	return e
end

local function przyciemnij(k: Kino): Frame
	local f = Instance.new("Frame")
	f.Name = "Cien"
	f.BackgroundColor3 = Color3.new(0, 0, 0)
	f.BackgroundTransparency = 1
	f.BorderSizePixel = 0
	f.Size = UDim2.fromScale(1, 1)
	f.ZIndex = 1
	f.Parent = k.tlo -- Karol 16.12, noc, telefon: cały ekran
	TS:Create(f, TweenInfo.new(0.5), { BackgroundTransparency = 0.45 }):Play()
	return f
end

local function blysk(k: Kino, kolor: Color3, start: number, czas: number)
	local f = Instance.new("Frame")
	f.Name = "Blysk"
	f.BackgroundColor3 = kolor
	f.BackgroundTransparency = start
	f.BorderSizePixel = 0
	f.Size = UDim2.fromScale(1, 1)
	f.ZIndex = 9
	f.Parent = k.wierzch -- Karol 16.12, noc, telefon: cały ekran, nad napisami jak dotąd
	local t = TS:Create(f, TweenInfo.new(czas, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { BackgroundTransparency = 1 })
	t:Play()
	t.Completed:Once(function()
		f:Destroy()
	end)
end

-- linie skupienia (jak w komiksie): cienkie kreski od brzegów kadru ku środkowi, co chwilę innej długości
local function linieSkupienia(k: Kino, kolor: Color3, ile: number, czas: number)
	local pole = Instance.new("Frame")
	pole.Name = "LinieSkupienia"
	pole.BackgroundTransparency = 1
	pole.AnchorPoint = Vector2.new(0.5, 0.5)
	pole.Position = UDim2.fromScale(0.5, 0.5)
	pole.Size = UDim2.fromScale(1.25, 1.35)
	pole.ZIndex = 4
	pole.Parent = k.tlo -- Karol 16.12, noc, telefon: kreski od krawędzi całego ekranu
	local ab = k.tlo.AbsoluteSize
	local polX, polY = ab.X * 1.25 / 2, ab.Y * 1.35 / 2
	local linie: { { f: Frame, a: number, promien: number } } = {}
	for i = 1, ile do
		local a = (i + math.random() * 0.6) * 2 * math.pi / ile
		local dx, dy = math.cos(a) * polX, math.sin(a) * polY
		local l = Instance.new("Frame")
		l.BorderSizePixel = 0
		l.BackgroundColor3 = if i % 4 == 0 then kolor else Color3.fromRGB(20, 16, 14)
		l.AnchorPoint = Vector2.new(0.5, 0.5)
		l.Rotation = math.deg(math.atan2(dy, dx)) + 90
		l.ZIndex = 4
		l.Parent = pole
		table.insert(linie, { f = l, a = a, promien = math.sqrt(dx * dx + dy * dy) })
	end
	local t0 = os.clock()
	task.spawn(function()
		while pole.Parent and os.clock() - t0 < czas do
			local zanik = math.clamp((czas - (os.clock() - t0)) / 0.3, 0, 1)
			for _, q in ipairs(linie) do
				local dl = 0.2 + math.random() * 0.22 -- długość jako ułamek wysokości pola
				local u = 1 - (dl * polY) / q.promien -- środek kreski: zewnętrzny koniec zostaje na brzegu pola
				q.f.Size = UDim2.fromScale(0.003 + math.random() * 0.006, dl)
				q.f.Position = UDim2.fromScale(0.5 + math.cos(q.a) * 0.5 * u, 0.5 + math.sin(q.a) * 0.5 * u)
				q.f.BackgroundTransparency = 1 - zanik * (0.55 + math.random() * 0.4)
			end
			task.wait(0.06)
		end
		pole:Destroy()
	end)
end

-- ramka kadru komiksu: gruby ciemny obrys z cienką kreską w kolorze rzadkości (znika razem z kinem)
local function ramkaKomiksu(k: Kino, kolor: Color3)
	local f = Instance.new("Frame")
	f.Name = "RamkaKomiksu"
	f.BackgroundTransparency = 1
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.5, 0.5)
	f.Size = UDim2.new(1, -28, 0.82, -22)
	f.ZIndex = 4
	local st = Instance.new("UIStroke")
	st.Thickness = 9
	st.Color = Color3.fromRGB(26, 20, 16)
	st.Parent = f
	local srodek = Instance.new("Frame")
	srodek.BackgroundTransparency = 1
	srodek.AnchorPoint = Vector2.new(0.5, 0.5)
	srodek.Position = UDim2.fromScale(0.5, 0.5)
	srodek.Size = UDim2.new(1, -22, 1, -22)
	srodek.ZIndex = 4
	local st2 = Instance.new("UIStroke")
	st2.Thickness = 4
	st2.Color = kolor
	st2.Parent = srodek
	srodek.Parent = f
	local sc = Instance.new("UIScale")
	sc.Scale = 1.2
	sc.Parent = f
	f.Parent = k.gui
	TS:Create(sc, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end

-- iskra-romb z ciemnym obrysem: wyskakuje, obraca się i znika
local function iskraKomiksu(k: Kino, x: number, y: number, rozmiar: number, kolor: Color3, opoznienie: number)
	task.delay(opoznienie, function()
		if not k.gui.Parent then
			return
		end
		local f = Instance.new("Frame")
		f.Name = "IskraKomiksu"
		f.BackgroundColor3 = kolor
		f.BorderSizePixel = 0
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.Position = UDim2.fromScale(x, y)
		f.Size = UDim2.fromScale(rozmiar, rozmiar)
		f.SizeConstraint = Enum.SizeConstraint.RelativeYY
		f.Rotation = 45
		f.ZIndex = 5
		local st = Instance.new("UIStroke")
		st.Thickness = 3
		st.Color = Color3.fromRGB(26, 20, 16)
		st.Parent = f
		local srodek = Instance.new("Frame")
		srodek.BackgroundColor3 = Color3.new(1, 1, 1)
		srodek.BorderSizePixel = 0
		srodek.AnchorPoint = Vector2.new(0.5, 0.5)
		srodek.Position = UDim2.fromScale(0.5, 0.5)
		srodek.Size = UDim2.fromScale(0.45, 0.45)
		srodek.ZIndex = 5
		srodek.Parent = f
		local sc = Instance.new("UIScale")
		sc.Scale = 0
		sc.Parent = f
		f.Parent = k.gui
		TS:Create(sc, TweenInfo.new(0.18, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		TS:Create(f, TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Rotation = 225 }):Play()
		dzwiek("brzdek", 0.22, 1.3 + math.random() * 0.5) -- iskra „brzdęk”
		task.wait(0.5)
		local zn = TS:Create(sc, TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0 })
		zn:Play()
		zn.Completed:Wait()
		f:Destroy()
	end)
end

-- komiksowy wybuch w świecie: grafika dymka (biała plama z czarnym obrysem) zabarwiona kolorem rzadkości, między
-- słońcem a petem — pet wyłania się na jej tle
local function wybuchKomiksowy(j: Jajko, kolor: Color3, poziom: number): (Part, UIScale, ImageLabel)
	local s = j.skala
	local lv = j.korzen.CFrame.LookVector
	local przod = Vector3.new(lv.X, 0, lv.Z).Unit
	local srodek = j.korzen.Position + Vector3.new(0, 3.3 * s, 0) - przod * 1.3 * s
	local bok = (if poziom >= 2 then 7.2 else 5.2) * s
	local cz = Instance.new("Part")
	cz.Name = "WybuchKomiksowy"
	cz.Anchored, cz.CanCollide, cz.CanTouch, cz.CanQuery, cz.CastShadow = true, false, false, false, false
	cz.Transparency = 1
	cz.Size = Vector3.new(bok * 1.3154, bok, 0.05)
	cz.CFrame = CFrame.lookAt(srodek, srodek + przod)
	local sg = Instance.new("SurfaceGui")
	sg.Face = Enum.NormalId.Front
	sg.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	sg.PixelsPerStud = 24
	sg.LightInfluence = 0
	local im = Instance.new("ImageLabel")
	im.BackgroundTransparency = 1
	im.AnchorPoint = Vector2.new(0.5, 0.5)
	im.Position = UDim2.fromScale(0.5, 0.5)
	im.Size = UDim2.fromScale(1, 1)
	im.Image = DYMEK
	im.ImageColor3 = kolor:Lerp(Color3.new(1, 1, 1), 0.3)
	local sc = Instance.new("UIScale")
	sc.Scale = 0
	sc.Parent = im
	im.Parent = sg
	sg.Parent = cz
	cz.Parent = workspace
	return cz, sc, im
end

-- napis rzadkości u dołu kadru na komiksowej banderoli: legendarny — litery spadają po kolei z dużej skali i potem
-- falują; epicki — jedno „pyk”. Każda litera ma ciemny cień przesunięty w dół i w prawo.
local function tytulRzadkosci(k: Kino, tekst: string, kolor: Color3, poziom: number)
	local litery: { string } = {}
	for _, kod in utf8.codes(tekst) do
		table.insert(litery, utf8.char(kod))
	end
	local n = #litery
	local f = Instance.new("Frame")
	f.Name = "TytulRzadkosci"
	f.BackgroundTransparency = 1
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.5, 0.79)
	f.Size = UDim2.fromScale(0.9, if poziom >= 2 then 0.17 else 0.125)
	f.ZIndex = 6
	local ar = Instance.new("UIAspectRatioConstraint")
	ar.AspectRatio = n * 0.66
	ar.Parent = f
	f.Parent = k.gui
	-- banderola: ukośny pas z grubym obrysem i rastrem z kropek
	local pas = Instance.new("Frame")
	pas.Name = "Banderola"
	pas.BackgroundColor3 = if poziom >= 2 then Color3.fromHex("E8452C") else kolor:Lerp(Color3.fromRGB(40, 20, 80), 0.55)
	pas.BorderSizePixel = 0
	pas.AnchorPoint = Vector2.new(0.5, 0.5)
	pas.Position = UDim2.fromScale(0.5, 0.52)
	pas.Size = UDim2.fromScale(1.1, 1.05)
	pas.Rotation = -2.5
	pas.ZIndex = 5
	local rog = Instance.new("UICorner")
	rog.CornerRadius = UDim.new(0.14, 0)
	rog.Parent = pas
	local obr = Instance.new("UIStroke")
	obr.Thickness = if poziom >= 2 then 6 else 5
	obr.Color = Color3.fromRGB(26, 20, 16)
	obr.Parent = pas
	for i = 1, 9 do -- raster: kropki malejące ku środkowi, po obu końcach pasa
		for _, strona in ipairs({ 0, 1 }) do
			for rzad = 0, 1 do
				local d = Instance.new("Frame")
				d.BackgroundColor3 = Color3.new(1, 1, 1)
				d.BackgroundTransparency = 0.55
				d.BorderSizePixel = 0
				d.AnchorPoint = Vector2.new(0.5, 0.5)
				local x = 0.02 + i * 0.022 + rzad * 0.011
				d.Position = UDim2.fromScale(if strona == 0 then x else 1 - x, 0.3 + rzad * 0.4)
				local sr = 0.3 * (1 - i / 11)
				d.Size = UDim2.fromScale(sr, sr)
				d.SizeConstraint = Enum.SizeConstraint.RelativeYY
				d.ZIndex = 5
				local kolo = Instance.new("UICorner")
				kolo.CornerRadius = UDim.new(1, 0)
				kolo.Parent = d
				d.Parent = pas
			end
		end
	end
	local skalaPasa = Instance.new("UIScale")
	skalaPasa.Scale = 0
	skalaPasa.Parent = pas
	pas.Parent = f
	TS:Create(skalaPasa, TweenInfo.new(0.24, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	local ramki: { Frame } = {}
	local zwloka = 0.16
	for i, znak in ipairs(litery) do
		local ramka = Instance.new("Frame")
		ramka.BackgroundTransparency = 1
		ramka.AnchorPoint = Vector2.new(0.5, 0.5)
		ramka.Position = UDim2.fromScale((i - 0.5) / n, 0.5)
		ramka.Size = UDim2.fromScale(1.3 / n, 1)
		ramka.Rotation = math.random(-7, 7)
		ramka.Visible = false
		ramka.ZIndex = 6
		local function napis(cien: boolean): TextLabel
			local l = Instance.new("TextLabel")
			l.BackgroundTransparency = 1
			l.Size = UDim2.fromScale(1, 1)
			l.Position = if cien then UDim2.fromScale(0.07, 0.09) else UDim2.fromScale(0, 0)
			l.Text = znak
			l.TextScaled = true
			l.TextColor3 = if cien then Color3.fromRGB(26, 20, 16) else Color3.new(1, 1, 1)
			l.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
			l.ZIndex = if cien then 6 else 7
			local st = Instance.new("UIStroke")
			st.Thickness = if poziom >= 2 then 5 else 4
			st.Color = Color3.fromRGB(26, 20, 16)
			st.Parent = l
			l.Parent = ramka
			return l
		end
		napis(true)
		local g = Instance.new("UIGradient")
		g.Rotation = 90
		g.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, Color3.new(1, 1, 1)),
			ColorSequenceKeypoint.new(0.45, kolor:Lerp(Color3.new(1, 1, 1), 0.35)),
			ColorSequenceKeypoint.new(1, kolor),
		})
		g.Parent = napis(false)
		local sc = Instance.new("UIScale")
		sc.Scale = if poziom >= 2 then 4 else 1.9
		sc.Parent = ramka
		ramka.Parent = f
		table.insert(ramki, ramka)
		task.delay(zwloka + (if poziom >= 2 then (i - 1) * 0.07 else (i - 1) * 0.02), function()
			if not ramka.Parent then
				return
			end
			ramka.Visible = true
			TS:Create(sc, TweenInfo.new(if poziom >= 2 then 0.28 else 0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
			if poziom >= 2 then
				wstrzas(0.12, 0.12) -- każda litera „uderza” w ekran
				dzwiek("pyk", 0.45, 0.75 + i * 0.06)
			end
		end)
	end
	task.spawn(function()
		local t0 = os.clock()
		while f.Parent do
			local t = os.clock() - t0
			for i, ramka in ipairs(ramki) do
				if poziom >= 2 then
					ramka.Position = UDim2.fromScale((i - 0.5) / n, 0.5 + 0.07 * math.sin(t * 5 - i * 0.6))
				else
					ramka.Position = UDim2.fromScale((i - 0.5) / n, 0.5 + 0.03 * math.sin(t * 3 - i * 0.5))
				end
			end
			pas.Rotation = -2.5 + 0.8 * math.sin(t * 2.2)
			RunService.RenderStepped:Wait()
		end
	end)
end

-- barwy (Paweł 22.12): konfetti w barwach krainy jajka, lista zapisów hex z WyklucieSceny; bez niej dawne sześć kolorów
local function konfetti(k: Kino, kolor: Color3, ile: number, czas: number, barwy: { string }?)
	local kolory = { kolor, Color3.new(1, 1, 1), Color3.fromRGB(64, 224, 208), Color3.fromRGB(255, 111, 176), Color3.fromRGB(255, 214, 74),
		Color3.fromRGB(120, 220, 110) }
	if barwy then
		kolory = { kolor, Color3.new(1, 1, 1) }
		for _, b in barwy do
			table.insert(kolory, Color3.fromHex(b))
		end
	end
	local kawalki: { { f: Frame, x: number, y: number, vy: number, faza: number, obr: number } } = {}
	for i = 1, ile do
		local f = Instance.new("Frame")
		f.Name = "Konfetti"
		f.BorderSizePixel = 0
		f.BackgroundColor3 = kolory[i % #kolory + 1]
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.Size = UDim2.fromScale(0.014 + math.random() * 0.012, 0.022 + math.random() * 0.02)
		f.SizeConstraint = Enum.SizeConstraint.RelativeYY
		f.Position = UDim2.fromScale(0.5, -0.2)
		f.ZIndex = 4
		local st = Instance.new("UIStroke")
		st.Thickness = 1.5
		st.Color = Color3.fromRGB(26, 20, 16)
		st.Parent = f
		f.Parent = k.tlo -- Karol 16.12, noc, telefon: konfetti spada przez cały ekran
		table.insert(kawalki, { f = f, x = math.random(), y = -0.05 - math.random() * 0.9, vy = 0.35 + math.random() * 0.4,
			faza = math.random() * 6.28, obr = (math.random() - 0.5) * 720 })
	end
	local t0 = os.clock()
	local c: RBXScriptConnection
	c = RunService.RenderStepped:Connect(function(dt)
		local t = os.clock() - t0
		if t > czas or not k.gui.Parent then
			c:Disconnect()
			for _, q in ipairs(kawalki) do
				q.f:Destroy()
			end
			return
		end
		for _, q in ipairs(kawalki) do
			q.y += q.vy * dt
			q.f.Position = UDim2.fromScale(q.x + 0.03 * math.sin(t * 3 + q.faza), q.y)
			q.f.Rotation = q.obr * t
			if t > czas - 0.5 then
				q.f.BackgroundTransparency = 1 - (czas - t) / 0.5
			end
		end
	end)
end

-- chwila pęknięcia: słońce, fale, gwiazdki (świat) + błysk i wstrząs (kupujący)
local function pokazStart(j: Jajko, kolor: Color3, poziom: number, kino: Kino?): Pokaz
	local model, ustaw = slonce(j, kolor, poziom)
	local wybuch, skalaWybuchu, obrazWybuchu = wybuchKomiksowy(j, kolor, poziom)
	local p: Pokaz = { poziom = poziom, model = model, polaczenie = nil, gasnie = nil, iskry = nil, wybuch = wybuch }
	local t0 = os.clock()
	local predkosc = if poziom >= 2 then 0.55 else 0.25
	p.polaczenie = RunService.RenderStepped:Connect(function()
		local t = os.clock() - t0
		local u = math.clamp(t / 0.45, 0, 1) - 1
		local skala = (1 + 2.7 * u ^ 3 + 1.7 * u ^ 2) * (1 + 0.04 * math.sin(t * 7)) -- wyskok z odbiciem, potem lekkie tętno
		if p.gasnie then
			skala *= math.clamp(1 - (os.clock() - p.gasnie) / 0.4, 0, 1)
		end
		ustaw(t * predkosc, skala)
		skalaWybuchu.Scale = skala * (1 + 0.05 * math.sin(t * 9))
		obrazWybuchu.Rotation = 4 * math.sin(t * 2.3)
	end)
	local s = j.skala
	-- świst wyrastającego słońca (u kupującego bez miejsca, u innych z miejsca jaja)
	dzwiek("swist", if poziom >= 2 then 0.8 else 0.55, if poziom >= 2 then 0.9 else 1.15, if kino then nil else j.rdzen)
	if poziom >= 2 then
		for i = 0, 2 do
			task.delay(i * 0.18, falaSwiatla, j, kolor, (9 + i * 3) * s, 0.8)
		end
		p.iskry = gwiazdki(j, kolor, 90, 22)
		if kino then
			local kn = kino
			blysk(kn, Color3.new(1, 1, 1), 0, 0.7)
			task.delay(0.1, function() -- drugi, kolorowy błysk tuż po białym (stroboskop jak w kreskówce)
				if kn.gui.Parent then
					blysk(kn, kolor, 0.35, 0.45)
				end
			end)
			wstrzas(0.45 * s, 0.9)
			linieSkupienia(kn, kolor, 36, 1.7)
			ramkaKomiksu(kn, kolor)
			for i = 1, 7 do
				iskraKomiksu(kn, 0.1 + math.random() * 0.8, 0.16 + math.random() * 0.5, 0.05 + math.random() * 0.05,
					if i % 2 == 0 then kolor else Color3.fromRGB(255, 240, 170), 0.15 + i * 0.16)
			end
		end
	else
		falaSwiatla(j, kolor, 6.5 * s, 0.6)
		p.iskry = gwiazdki(j, kolor, 35, 0)
		dzwiek("czar", 0.6, 1.1, if kino then nil else j.rdzen) -- epicki: magiczny błysk
		if kino then
			blysk(kino, kolor, 0.45, 0.4)
			wstrzas(0.18 * s, 0.35)
			linieSkupienia(kino, kolor, 20, 0.7)
			for i = 1, 3 do
				iskraKomiksu(kino, 0.15 + math.random() * 0.7, 0.18 + math.random() * 0.4, 0.045 + math.random() * 0.03, kolor, 0.1 + i * 0.18)
			end
		end
	end
	return p
end

-- pet już widoczny: napis rzadkości, a przy legendarnym dodatkowe dymki i konfetti
local function pokazTytul(p: Pokaz, kino: Kino, wynik: any, kolor: Color3)
	tytulRzadkosci(kino, wielkie(tostring(wynik.rzadkoscNazwa or "")) .. "!", kolor, p.poziom)
	if p.poziom >= 2 then
		dzwiek("fanfara", 0.75)
		linieSkupienia(kino, kolor, 30, 1.0)
		konfetti(kino, kolor, 70, 4.6)
		dzwiek("plusk", 0.55, 1.4)
		task.delay(0.12, dzwiek, "plusk", 0.45, 1.75)
		task.delay(0.5, function()
			if kino.gui.Parent then
				dymek(kino.gui, "WOW!", 0.2, 0.3, "E8452C", 0.3, true)
				dzwiek("pyk", 0.6, 0.9)
			end
		end)
		task.delay(1.0, function()
			if kino.gui.Parent then
				dymek(kino.gui, "JACKPOT!", 0.19, 0.58, "3FAE4F", 0.3, true)
				dzwiek("pyk", 0.6, 1.15)
				dzwiek("dzingiel", 0.55, 1.05)
			end
		end)
	else
		dzwiek("werbel", 0.7)
	end
end

local function pokazKoniec(p: Pokaz)
	p.gasnie = os.clock()
	if p.iskry then
		p.iskry.Rate = 0
	end
	task.delay(0.45, function()
		if p.polaczenie then
			p.polaczenie:Disconnect()
		end
		p.model:Destroy()
		if p.wybuch then
			p.wybuch:Destroy()
		end
	end)
	task.delay(2.2, function()
		if p.iskry then
			p.iskry:Destroy()
		end
	end)
end

-- uderzenie popisu rzadkiego peta w scence (29.11, agent Karola): fala światła od jaja, dźwięk (ryk jaguara, u innych
-- czar albo dżingiel) i — u kupującego — dymek peta z danych (np. „ROAR!”, po chwili „mew”)
local kinaJajek: { [Jajko]: Kino } = {}
naUderzeniuPopisu = function(j: Jajko, petId: string, kolor: Color3, efekt: any)
	local s = j.skala
	local kino = kinaJajek[j]
	falaSwiatla(j, kolor, 5.5 * s, 0.7)
	local mowi = type(efekt) == "table" and type(efekt.dymek) == "string"
	if petId == "jaguarek" then
		dzwiek("ryk", if kino then 0.8 else 0.6, 1.55, if kino then nil else j.rdzen) -- mały kot, wysoki ryk
	else
		dzwiek(if mowi then "smig" else "czar", 0.55, 1.2, if kino then nil else j.rdzen)
	end
	if kino then
		wstrzas(0.16 * s, 0.35)
		if mowi then
			dymek(kino.gui, efekt.dymek, 0.71, 0.42, tostring(efekt.dymek_kolor or "E8452C"), 0.3)
			if type(efekt.dymek2) == "string" then
				task.delay(1.1, function()
					if kino.gui.Parent then
						dymek(kino.gui, efekt.dymek2, 0.66, 0.56, tostring(efekt.dymek2_kolor or "2F9BE8"), 0.17)
						dzwiek("pyk", 0.4, 1.6)
					end
				end)
			end
		end
	end
end

-- finał jak w artefakcie: całe jajo -> kawałki; prawa górna część odlatuje, po chwili lewa; rdzeń, słup, iskry
-- (epicki i legendarny pet: dodatkowo pokaz rzadkości — wyżej)
local function finalWyklucia(j: Jajko, wynik: any, kolor: Color3, kino: Kino?)
	j.trzesienie, j.blask = 0.05, 1.65
	dzwiek("trzask4", if kino then 1 else 0.8, 0.85, if kino then nil else j.rdzen)
	j.jajo.Transparency = 1
	for c in pairs(j.domy) do
		c.Transparency = 0
	end
	-- ozdoby jajek biomów grają finał (JajkaBiomowSpoczynek: błysk w kolorze rzadkości)
	j.model:SetAttribute("KolorRzadkosci", kolor)
	j.model:SetAttribute("Final", (tonumber(j.model:GetAttribute("Final")) or 0) + 1)
	j.rdzen.Color = kolor:Lerp(j.kolorBlasku, 0.35)
	j.rdzen.Transparency = 0
	j.swiatlo.Color = kolor
	j.swiatlo.Brightness = 3
	local poziom = POZIOMY[tostring(wynik.rzadkosc)] or 0
	odlot(j, "ShellTopRight", 3.4, 2.3)
	iskry(j, kolor, 18)
	local cien: Frame? = nil
	if poziom >= 2 then
		-- legendarny: chwila napięcia — jajo trzęsie się mocniej, ekran ciemnieje, kamera najeżdża
		j.trzesienie = 0.09
		if kino then
			local kn = kino
			cien = przyciemnij(kn)
			kamera(ujecie(j, 0.82, 0, 0), 1.5, Enum.EasingStyle.Sine)
			dzwiek("narastanie", 0.8, 1, nil, 1.35) -- końcówka narastania trafia w chwilę pęknięcia
			dzwiek("serce", 0.9, 1.25)
			task.delay(0.35, function()
				if kn.gui.Parent then
					dymek(kn.gui, "?!", 0.26, 0.34, "F08A1D", 0.26)
				end
			end)
			task.delay(0.75, function()
				if kn.gui.Parent then
					dymek(kn.gui, "!!!", 0.75, 0.32, "E8452C", 0.28)
				end
			end)
		end
		task.wait(1.7)
	else
		task.wait(0.95)
	end
	odlot(j, "ShellTopLeft", 3.2, 2.7)
	dzwiek("huk", if poziom >= 2 then 1 elseif poziom == 1 then 0.7 else 0.35, if poziom >= 2 then 0.9 else 1.1, if kino then nil else j.rdzen)
	slup(j, kolor)
	iskry(j, kolor, 45)
	j.swiatlo.Brightness = 6
	local pokaz: Pokaz? = if poziom > 0 then pokazStart(j, kolor, poziom, kino) else nil
	if cien then
		TS:Create(cien, TweenInfo.new(0.5), { BackgroundTransparency = 1 }):Play()
	end
	if kino then
		-- odjazd i wyżej: nad jajem musi się zmieścić pet z nazwą
		kamera(ujecie(j, 1.5, 0.45, 0), 0.7, Enum.EasingStyle.Back)
	end
	task.delay(0.4, function()
		j.trzesienie = 0
	end)
	-- ze słupa światła wyłania się trafiony pet (nazwa nad nim, rzadkość pod nim); słup przygasa, żeby go nie zasłaniał
	task.wait(0.45)
	wylonPeta(j, wynik, kolor)
	if kino then
		dzwiek("blysk", 0.6, if poziom >= 2 then 0.8 else 1)
	end
	-- Paweł 28.11: smuga światła zasłaniała peta przez całą scenkę (słup przygasał tylko do 0,6) — pet ma być widoczny
	-- w 100%. Słup i jego poświata gasną całkiem, zanim pet skończy się wznosić, a światło rdzenia słabnie, żeby
	-- nie prześwietlało modelu.
	TS:Create(j.slup, TweenInfo.new(WZLOT_S * 0.7), { Transparency = 1 }):Play()
	TS:Create(j.poswiata, TweenInfo.new(WZLOT_S * 0.7), { Transparency = 1 }):Play()
	TS:Create(j.swiatlo, TweenInfo.new(WZLOT_S), { Brightness = 1.5 }):Play()
	task.wait(WZLOT_S * 0.75)
	if kino then
		dymek(kino.gui, if wynik.nowy then "NEW PET!" else "AGAIN!", 0.79, 0.3, if wynik.nowy then "F08A1D" else "2F9BE8", 0.3, true)
		dzwiek("pyk", 0.6)
		sygnalPetow("odsloniety") -- napis pakietu petów „Wykluł się: … — premia” dopiero teraz, razem z „NEW PET!”
		if pokaz then
			pokazTytul(pokaz, kino, wynik, kolor)
		end
	end
	task.wait(3.1 + (if poziom >= 2 then 2.2 elseif poziom == 1 then 0.7 else 0))
	if pokaz then
		pokazKoniec(pokaz)
	end
	-- wygaszenie słupa
	TS:Create(j.slup, TweenInfo.new(0.5), { Transparency = 1 }):Play()
	TS:Create(j.poswiata, TweenInfo.new(0.5), { Transparency = 1 }):Play()
	task.wait(0.55)
end

-- narzędzia dla scenki Candy Sky (src/client/WyklucieCandy.luau): kino, kliknięcia, dźwięki i karta szans są wspólne
local NARZEDZIA = {
	dzwiek = dzwiek, wstrzas = wstrzas, konfetti = konfetti, kliki = kliki, sygnal = sygnalPetow,
	-- scenka Candy zajmuje cały ekran: wszystkie okna i paski gry (nie tylko HUD) znikają i wracają po niej
	kinoStart = function(c: any): Kino?
		local k = kinoStart(c, true)
		if k then
			local schowane = {}
			for _, g in ipairs(player:WaitForChild("PlayerGui"):GetChildren()) do
				if g:IsA("ScreenGui") and g ~= k.gui and g ~= k.tlo and g ~= k.wierzch and g.Enabled then
					g.Enabled = false
					table.insert(schowane, g)
				end
			end
			(k :: any).schowane = schowane
		end
		return k
	end,
	kinoKoniec = function(k: Kino)
		kinoKoniec(k)
		for _, g in ipairs((k :: any).schowane or {}) do
			if g.Parent then
				g.Enabled = true
			end
		end
	end,
	naKlik = function(k: Kino, f: () -> ()): () -> ()
		local c1 = k.klik.Event:Connect(f)
		local c2 = UIS.InputBegan:Connect(function(input)
			if input.KeyCode == Enum.KeyCode.Space or input.KeyCode == Enum.KeyCode.ButtonA then
				f()
			end
		end)
		return function()
			c1:Disconnect()
			c2:Disconnect()
		end
	end,
	-- prawdziwa szansa i opis premii z danych jajka (te same, które pokazuje karta nad jajkiem)
	szansa = function(idJajka: string, pet: string): any
		local k = karty[idJajka or LESNE.id]
		for _, sz in ipairs(k and k.szanse or {}) do
			if sz.pet == pet then
				return { szansa = sz.szansa, skill = (string.gsub(string.gsub(sz.skill or "", "Złota", "Rybek"), "Złoto", "Rybki")) }
			end
		end
		return nil
	end,
	-- dokąd leci pet na końcu scenki
	cel = function(moje: boolean): Vector3?
		local hrp = moje and player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		return if hrp and hrp:IsA("BasePart") then hrp.Position + Vector3.new(0, 1.5, 0) else nil
	end,
}

-- jajko Candy: wszystkie pety z jednego zakupu w jednej scence (×2 i ×3 obok siebie)
local function wyklucieCandy(j: Jajko, wyniki: { any }, moje: boolean)
	if j.zajete then
		return
	end
	j.zajete = true
	j.model:SetAttribute("Wyklucie", true)
	local ok, blad = pcall(WyklucieCandy.graj, j.candy, wyniki, NARZEDZIA, moje)
	if not ok then
		warn("[JajkoKorowe] scenka Candy: " .. tostring(blad))
	end
	j.model:SetAttribute("Wyklucie", nil)
	if moje then
		local hrp = player.Character and player.Character:FindFirstChild("HumanoidRootPart")
		sygnalPetow("koniec", if hrp and hrp:IsA("BasePart") then hrp.Position + hrp.CFrame.RightVector * 3 else j.korzen.Position)
		pcall(function()
			Z:FireServer("koniec")
		end)
	end
	j.zajete = false
end

-- jajko premium ze sklepu (D-332, 24.12.2026): ta sama scenka na własnej wyspie; woła WynikiJajkaPremiumClient przy zakupie x1
do
	local haczyk = Instance.new("BindableFunction")
	haczyk.Name = "WyklucieJajkaPremium"
	haczyk.OnInvoke = function(wynik: any, szanse: any, ile: number?): boolean -- Karol 26.12: także paczka jajek (lista wyników)
		return (require(script.Parent:WaitForChild("ScenaJajkaPremium")) :: any).graj(wynik, NARZEDZIA, WyklucieCandy, szanse, ile)
	end
	haczyk.Parent = script.Parent
end

local function wyklucie(j: Jajko, wynik: any, zKinem: boolean?)
	if j.candy then
		wyklucieCandy(j, { wynik }, zKinem == true)
		return
	end
	if j.zajete then
		return
	end
	j.zajete = true
	j.model:SetAttribute("Wyklucie", true) -- na czas scenki jajem steruje ten skrypt (nie JajkaBiomowSpoczynek)
	local kolor = Color3.fromHex(wynik.kolor or "FFFFFF")
	local kino: Kino? = nil
	if zKinem then
		local okK, wynikK = pcall(kinoStart, j)
		kino = if okK then wynikK else nil
	end
	kinaJajek[j] = kino
	if not kino then
		-- inni gracze: całość od razu (trzęsienie narasta przez 1,5 s jak w artefakcie)
		local t0 = os.clock()
		while os.clock() - t0 < 1.5 do
			local u = (os.clock() - t0) / 1.5
			j.trzesienie = 0.012 + 0.06 * u * u
			j.blask = 0.55 + 1.1 * u
			task.wait()
		end
		finalWyklucia(j, wynik, kolor, nil)
		spoczynek(j)
		kinaJajek[j] = nil
		j.model:SetAttribute("Wyklucie", nil)
		if zKinem then
			sygnalPetow("koniec", j.korzen.Position) -- kupujący bez kina (nie udało się go włączyć)
		end
		j.zajete = false
		return
	end
	local k = kino :: Kino
	local okS, blad = pcall(function()
		kamera(ujecie(j, 1.05, 0, 0.9), 0.5)
		task.wait(0.5)
		for i = 1, kliki() - 1 do
			zachecaj(k)
			czekajNaKlik(k)
			-- szarpnięcie jaja, jaśniejsze żyły, stałe drżenie rośnie z każdym kliknięciem
			j.szarpniecie = os.clock()
			dzwiek("trzask" .. tostring((i - 1) % 3 + 1), 0.7, 0.95 + 0.07 * i)
			dzwiek("pyk", 0.5, 1 + 0.08 * i)
			j.trzesienie = 0.008 * i
			j.blask = 0.55 + 0.28 * i
			iskry(j, j.kolorZyl, 4 + 2 * i)
			local m = MIEJSCA[(i - 1) % #MIEJSCA + 1]
			dymek(k.gui, NAPISY[(i - 1) % #NAPISY + 1], m[1], m[2], KOLORY_NAPISOW[(i - 1) % #KOLORY_NAPISOW + 1], 0.26 + 0.02 * i)
			-- kamera: krótkie „uderzenie” (bliżej i z powrotem), z każdym kliknięciem ciut bliżej
			local cam = workspace.CurrentCamera
			if cam then
				cam.CFrame = ujecie(j, 1.0 - 0.03 * i, 0, 0.9 - 0.1 * i)
				kamera(ujecie(j, 1.05 - 0.03 * i, 0, 0.9 - 0.1 * i), 0.18, Enum.EasingStyle.Back)
			end
			task.wait(0.28)
		end
		zachecaj(k)
		czekajNaKlik(k)
		if k.zachecacz then
			k.zachecacz:Destroy()
			k.zachecacz = nil
		end
		j.szarpniecie = os.clock()
		dzwiek("pyk", 0.7, 0.7)
		dymek(k.gui, "BOOM!", 0.5, 0.26, "E8452C", 0.4)
		finalWyklucia(j, wynik, kolor, k)
	end)
	if not okS then
		warn("[JajkoKorowe] scenka: " .. tostring(blad))
	end
	spoczynek(j)
	j.model:SetAttribute("Wyklucie", nil)
	kinaJajek[j] = nil
	pcall(kinoKoniec, k)
	sygnalPetow("koniec", j.korzen.Position)
	pcall(function()
		Z:FireServer("koniec")
	end)
	j.zajete = false
end

------------------------------------------------------------------ start
-- co sekundę: co stoi w świecie (leśne jajo i jajka biomów; ze StreamingEnabled modele i punkty E przychodzą
-- i znikają) — nowy egzemplarz modelu dostaje przygotowanie, karta wisi nad aktualnym punktem E
local wToku: { [Model]: boolean } = {}

local function podepnij(id: string, m: Model, punkt: BasePart?, wlasnyRuch: boolean, tytul: string)
	if punkt then
		local k = karty[id]
		if not k or not k.gui.Parent then
			if k then
				k.gui:Destroy()
			end
			task.spawn(odswiezTablice, zbudujTablice(punkt, id, tytul))
		elseif k.gui.Adornee ~= punkt then
			k.gui.Adornee = punkt
		end
	end
	if jajka[m] or wToku[m] then
		return
	end
	wToku[m] = true
	task.spawn(function()
		m:WaitForChild("Egg", 30)
		m:WaitForChild("ShellTopRight", 10)
		local j = if m.Parent then przygotuj(m, id, wlasnyRuch) else nil
		if j then
			jajka[m] = j
			spoczynek(j)
		end
		wToku[m] = nil
	end)
end

local function jajkoPoId(id: string): Jajko?
	for m, j in pairs(jajka) do
		if j.id == id and m.Parent then
			return j
		end
	end
	return nil
end

task.spawn(function()
	while true do
		local k = workspace:FindFirstChild(LESNE.kontener)
		local m = k and k:FindFirstChild(LESNE.model)
		if k and m and m:IsA("Model") then
			local p = k:FindFirstChild(LESNE.punkt)
			podepnij(LESNE.id, m, if p and p:IsA("BasePart") then p else nil, true, TYTULY[LESNE.id])
		end
		local b = workspace:FindFirstChild(BIOMY)
		if b then
			for _, x in ipairs(b:GetChildren()) do
				local id = x:GetAttribute("JajkoId")
				if x:IsA("Model") and type(id) == "string" and id ~= LESNE.id then
					local p = b:FindFirstChild("Punkt " .. x.Name)
					podepnij(id, x, if p and p:IsA("BasePart") then p else nil, false, TYTULY[id] or wielkie(x.Name))
				end
			end
		end
		for mm in pairs(jajka) do
			if not mm.Parent then
				jajka[mm] = nil -- model zniknął (streaming) — nowy egzemplarz podepnie się sam
			end
		end
		task.wait(1)
	end
end)

local grupy: { [string]: { any } } = {} -- wyniki jednego zakupu zbierane do wspólnej scenki (serwer dopisuje nr i ile)

Z.OnClientEvent:Connect(function(rodzaj, a, b)
	if rodzaj == "wyklucie" and type(b) == "table" then
		local id = if type(b.jajko) == "string" then b.jajko else LESNE.id
		local j = jajkoPoId(id)
		if j and j.candy then
			local moje = a == player.UserId
			local klucz = tostring(a) .. id
			local g = if (tonumber(b.nr) or 1) <= 1 then {} else (grupy[klucz] or {})
			table.insert(g, b)
			grupy[klucz] = g
			if #g >= (tonumber(b.ile) or 1) then
				grupy[klucz] = nil
				task.spawn(function()
					local t0 = os.clock()
					while j.zajete and os.clock() - t0 < 60 do
						if moje then
							WyklucieCandy.przerwij(j.candy) -- cudza scenka nie każe mi czekać na moje jajko
						end
						task.wait()
					end
					wyklucieCandy(j, g, moje)
				end)
			end
		elseif j then
			-- kilka jajek jednym zakupem (Double / Triple Hatch): kolejne scenki czekają, aż jajo skończy poprzednią
			task.spawn(function()
				local t0 = os.clock()
				while j.zajete and os.clock() - t0 < 90 do
					task.wait(0.1)
				end
				wyklucie(j, b, a == player.UserId)
			end)
		elseif a == player.UserId then
			pcall(function()
				Z:FireServer("koniec") -- bez modelu tego jajka u nas nie ma scenki: od razu zdejmij blokadę
			end)
			sygnalPetow("koniec") -- i napis „Wykluł się…” od razu
		end
		if a == player.UserId then
			task.delay(4, function() -- cena następnego jajka
				local k = karty[id]
				if k then
					odswiezTablice(k)
				end
			end)
		end
	elseif rodzaj == "odmowa" then
		komunikat(tostring(a), if type(b) == "string" then b else nil)
	end
end)

-- próba pokazu bez zakupu (cały skrypt działa tylko w Studio): atrybut Workspace.JajkoTestPokazu = "<id jajka>:<id peta>"
-- ustawiony u klienta odgrywa scenkę wyklucia tego peta; gracz nic nie dostaje i nic nie płaci
workspace:GetAttributeChangedSignal("JajkoTestPokazu"):Connect(function()
	local v = workspace:GetAttribute("JajkoTestPokazu")
	if type(v) ~= "string" or v == "" then
		return
	end
	local idJ, idP = string.match(v, "^([%w_]+):([%w_,]+)$") -- kilka petów po przecinku = ×2 albo ×3 (tylko jajka Candy)
	local j = if idJ then jajkoPoId(idJ) else nil
	if not (j and idJ and idP) then
		warn("[JajkoKorowe] próba pokazu: nie ma takiego jajka w świecie — " .. v)
		return
	end
	local ok, w = pcall(function()
		return F:InvokeServer("info", idJ)
	end)
	if not (ok and type(w) == "table" and w.ok) then
		return
	end
	if j.candy then
		local lista = {}
		for pet in string.gmatch(idP, "[^,]+") do
			for _, sz in ipairs(w.szanse) do
				if sz.pet == pet then
					table.insert(lista, { pet = sz.pet, nazwa = sz.nazwa, rzadkosc = sz.rzadkosc, rzadkoscNazwa = sz.rzadkoscNazwa,
						kolor = sz.kolor, nowy = #lista ~= 1, kopie = if #lista == 1 then 4 else 1, jajko = idJ })
				end
			end
		end
		if #lista > 0 then
			task.spawn(wyklucieCandy, j, lista, workspace:GetAttribute("JajkoTestObcy") ~= true)
		end
		return
	end
	for _, sz in ipairs(w.szanse) do
		if sz.pet == idP then
			task.spawn(wyklucie, j, { pet = sz.pet, nazwa = sz.nazwa, rzadkosc = sz.rzadkosc, rzadkoscNazwa = sz.rzadkoscNazwa,
				kolor = sz.kolor, nowy = true, kopie = 1, jajko = idJ }, true)
		end
	end
end)

-- ruch co klatkę: kołysanie i drżenie całego jaja wokół podstawy, szarpnięcie po kliknięciu, lot kawałków skorupy,
-- pulsowanie żył (EmissiveStrength) i rdzenia. Jajka biomów tylko w scence (Wyklucie = true) — w spoczynku rusza nimi
-- JajkaBiomowSpoczynek (jeden „pisarz” CFrame i blasku).
RunService.RenderStepped:Connect(function(dt)
	local t = os.clock()
	for m, j in pairs(jajka) do
		if not m.Parent or (not j.wlasnyRuch and m:GetAttribute("Wyklucie") ~= true) or (j.candy and j.zajete) then
			continue
		end
		-- żyły
		local puls = j.blask * (0.85 + 0.15 * math.sin(t * (2 + j.blask * 6)))
		for _, sa in ipairs(j.blaski) do
			sa.EmissiveStrength = puls
		end
		-- jajo
		if j.jajo.Transparency < 1 then
			local sz = math.clamp(1 - (t - j.szarpniecie) / 0.35, 0, 1) -- szarpnięcie gaśnie w 0,35 s
			local a = j.kolysanie + j.trzesienie + 0.07 * sz
			local szybko = j.trzesienie > 0.001 or sz > 0
			local rz = if szybko then math.sin(t * 46) * a else math.sin(t * 1.6) * a
			local rx = if szybko then math.sin(t * 37 + 1) * a * 0.5 else math.sin(t * 1.1 + 1) * a * 0.6
			local podstawa = j.korzen.CFrame
			j.jajo.CFrame = podstawa * CFrame.Angles(rx, 0, rz) * podstawa:ToObjectSpace(j.dom)
		end
		-- kawałki w locie
		local g = 5.2 * j.skala
		for i = #j.loty, 1, -1 do
			local l = j.loty[i]
			local wiek = t - l.t0
			l.v -= Vector3.new(0, g * dt, 0)
			l.pos += l.v * dt
			l.obrot = l.obrot * CFrame.Angles(l.w.X * dt, l.w.Y * dt, l.w.Z * dt)
			l.czesc.CFrame = CFrame.new(l.pos) * l.obrot
			if wiek > 1.5 then
				l.czesc.Transparency = math.clamp((wiek - 1.5) / 0.35, 0, 1)
				if wiek > 1.9 then
					table.remove(j.loty, i)
				end
			end
		end
		-- rdzeń lekko pulsuje, gdy jest odsłonięty
		if j.rdzen.Transparency < 1 then
			local s = j.skala
			local p = 1 + 0.04 * math.sin(t * 14)
			j.rdzen.Size = Vector3.new(1.35 * p, 1.35, 1.35 * p) * s
		end
	end
end)
