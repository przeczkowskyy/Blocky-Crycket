--[[
	ScenkaKrainy — bramy na końcu krain (las → Bagno, Bagno → Dżungla, Dżungla → Pustynia): kłódka i łańcuch krainy
	i sekwencja otwarcia (ModuleScript; używa go tylko KlientBramKrain). Propozycja 29.11.2026, przebieg z 1.12.2026.
	Mapy i pakiety gry krain (swiat/*_pas, swiat/*_pas_gra) zostają bez zmian: oryginalne części bramy chowamy u klienta
	(LocalTransparencyModifier — tak samo robi z nimi KlientPasa), a skrzydła, kłódkę i łańcuch rysujemy jako lokalne kopie.
	Położenia: brama z mapy w Workspace (DanePasa.mapa: nazwa, grupaWrot), przedbramie, zapora i wejście z DanePasa.

	Klucza nie ma (Karol, sesja główna 30.11.2026: „klucz nie trafia do gracza” — ani do łap, ani do ekwipunku): po
	wygranej ze strażnikiem brama otwiera się sama, a zaraz potem leci przelot kamery przez krainę za bramą — jedna
	sekwencja (SK.otwarcie): cięcie na bramę (bez względu na to, gdzie stoi gracz), kłódka drży i pęka z akcentem krainy,
	łańcuch spada, skrzydła otwierają się na zawiasach, kamera najeżdża w przejście, przelot (KotScenki.przelot, pakiet
	swiat/cutscenka_biomu zapisuje „widział”), kamera wraca za gracza. Tryb kinowy (czarne pasy, bez E i drążka).

		SK.brama(cfg) → opis bramy albo nil (mapa jeszcze się nie wczytała)
		SK.nakladka(b, Dk) → kłódka i łańcuch krainy u klienta (oryginalne chowa); SK.zdejmij(o)
		SK.skrzydla(b, o, stan) → kopie skrzydeł: "zamkniete" (z zaporą) albo "otwarte"
		SK.otwarcie(b, Dk, o, kontener) → sekwencja otwarcia z przelotem krainy; kamera i sterowanie wracają
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Moduly = script.Parent
local S = require(Moduly:WaitForChild("ScenkaBramy"))
local Kot = require(Moduly:WaitForChild("KotScenki"))

local SK = {}
local gracz = Players.LocalPlayer
local UP = Vector3.yAxis
local ISKRY = "rbxasset://textures/particles/sparkles_main.dds"

local function poziomo(v)
	local w = Vector3.new(v.X, 0, v.Z)
	return if w.Magnitude > 1e-3 then w.Unit else Vector3.new(-1, 0, 0)
end

local function v3(t)
	return Vector3.new(t[1], t[2], t[3])
end

local function czekaj(czas, krok)
	local t0 = os.clock()
	while true do
		local u = math.min(1, (os.clock() - t0) / czas)
		if krok then
			krok(u)
		end
		if u >= 1 then
			break
		end
		RunService.Heartbeat:Wait()
	end
end

local function iskry(rodzic, ile, kolor, rozmiar, predkosc)
	local e = Instance.new("ParticleEmitter")
	e.Texture = ISKRY
	e.Rate = 0
	e.Lifetime = NumberRange.new(0.4, 1.0)
	e.Speed = NumberRange.new(predkosc * 0.5, predkosc)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, rozmiar), NumberSequenceKeypoint.new(1, 0) })
	e.Color = ColorSequence.new(kolor)
	e.LightEmission = 1
	e.Drag = 3
	e.Parent = rodzic
	e:Emit(ile)
	task.delay(1.3, function()
		e:Destroy()
	end)
end

local function kotwica(folder, poz)
	local p = Instance.new("Part")
	p.Name = "BramaKrainyKotwica"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch = true, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(0.4, 0.4, 0.4)
	p.CFrame = CFrame.new(poz)
	p.Parent = folder
	return p
end

local function promien(wyklucz)
	local par = RaycastParams.new()
	par.FilterType = Enum.RaycastFilterType.Exclude
	par.FilterDescendantsInstances = wyklucz or {}
	par.RespectCanCollide = true
	return par
end


-- z kilku pozycji kamery na `cel` wybiera pierwszą, której nie zasłania bryła (filary areny, drzewa); gdy wszystkie są
-- zasłonięte — tę z najdłuższym wolnym widokiem
local function bezZaslony(cel, pozycje, wyklucz)
	local par = promien(wyklucz)
	local naj, najOdl = pozycje[1], -1
	for _, p in pozycje do
		local r = workspace:Raycast(cel, p - cel, par)
		if not r then
			return p
		end
		local o = (r.Position - cel).Magnitude
		if o > najOdl then
			naj, najOdl = p, o
		end
	end
	return naj
end


------------------------------------------------------------------ brama z mapy
function SK.brama(cfg)
	local gra = workspace:FindFirstChild(cfg.gra)
	local modul = gra and gra:FindFirstChild("DanePasa", true)
	if not (modul and modul:IsA("ModuleScript")) then
		return nil
	end
	local ok, DP = pcall(require, modul)
	if not ok or type(DP) ~= "table" or not DP.mapa then
		return nil
	end
	local mapa = workspace:FindFirstChild(DP.mapa.nazwa)
	local wrota = mapa
	for _, n in string.split(DP.mapa.grupaWrot, "/") do
		wrota = wrota and wrota:FindFirstChild(n)
	end
	if not wrota then
		return nil
	end
	local klodka, kablak, dziurka, deski, lancuch = nil, nil, nil, {}, {}
	local wszystkie = {}
	for _, d in wrota:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(wszystkie, d)
			if d.Name == "Kłódka" then
				klodka = d
			elseif d.Name == "Kłódka kabłąk" then
				kablak = d
			elseif d.Name == "Kłódka dziurka" then
				dziurka = d
			elseif d.Name == "Łańcuch" then
				table.insert(lancuch, d)
			elseif d.Size.Y > 6 and math.max(d.Size.X, d.Size.Z) > 3 then -- deski skrzydeł (nie szczelina 0,1 × 8,6 × 0,25)
				table.insert(deski, d)
			end
		end
	end
	if not klodka or #deski < 2 then
		return nil
	end
	local srodek = klodka.Position
	local przed = v3(DP.przedBrama.punkt)
	local przod = poziomo(przed - srodek)
	local las = -przod
	local bok = UP:Cross(przod)
	local ziemia = przed.Y
	local strony = { [-1] = {}, [1] = {} }
	local zawiasy = {}
	for _, d in deski do
		local s = if (d.Position - srodek):Dot(bok) < 0 then -1 else 1
		local szer = math.max(d.Size.X, d.Size.Z)
		zawiasy[s] = d.Position + bok * (s * szer / 2)
		ziemia = math.min(ziemia, d.Position.Y - d.Size.Y / 2)
	end
	local inne = {}
	for _, d in wszystkie do
		if d ~= klodka and d ~= kablak and d ~= dziurka and not table.find(lancuch, d) then
			local s = if (d.Position - srodek):Dot(bok) < 0 then -1 else 1
			table.insert(strony[s], d)
		else
			table.insert(inne, d)
		end
	end
	if not (zawiasy[-1] and zawiasy[1]) then
		return nil
	end
	local function znak(s)
		local u = poziomo(srodek - zawiasy[s])
		local test = CFrame.Angles(0, math.rad(40), 0) * u
		return if test:Dot(las) > 0 then 1 else -1
	end
	local dz = if dziurka then dziurka.Position else klodka.Position + przod * (klodka.Size.X / 2)
	return {
		cfg = cfg, DP = DP, wrota = wrota, klodka = klodka, kablak = kablak, dziurka = dziurka, lancuch = lancuch,
		strony = strony, zawiasy = zawiasy, znaki = { [-1] = znak(-1), [1] = znak(1) }, inne = inne,
		srodek = srodek, przod = przod, las = las, bok = bok, ziemia = ziemia, dziurkaPoz = dz + przod * 0.05,
		straznik = if DP.straznik and DP.straznik.poz then v3(DP.straznik.poz) else nil, przed = przed,
	}
end

------------------------------------------------------------------ nakładka: kłódka i łańcuch krainy (oryginały schowane)
local function schowaj(o, p)
	if not o.schowane[p] then
		o.schowane[p] = p.LocalTransparencyModifier
	end
	p.LocalTransparencyModifier = 1
end

local function kopia(o, p)
	local c = p:Clone()
	for _, d in c:GetChildren() do
		if not (d:IsA("Decal") or d:IsA("Texture") or d:IsA("SurfaceAppearance") or d:IsA("SpecialMesh")) then
			d:Destroy()
		end
	end
	c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
	c.LocalTransparencyModifier = 0
	c.Parent = o.folder
	return c
end

function SK.nakladka(b, Dk)
	local o = { folder = Instance.new("Folder"), schowane = {}, korpus = {}, ogniwa = {}, skrzydla = {} }
	o.folder.Name = "BramaKrainy_" .. b.cfg.id
	-- kłódka: model krainy (punkt = dziurka, lico ku graczowi) albo kopie oryginalnych klocków
	local m, siatka, punkt = S.model(Dk, "klodka", Dk.modele.skala_klodki)
	if m then
		siatka.Name = "Kłódka"
		siatka.CFrame = CFrame.lookAt(b.dziurkaPoz, b.dziurkaPoz + b.przod) * punkt.CFrame:Inverse()
		siatka.Parent = o.folder
		m:Destroy()
		table.insert(o.korpus, siatka)
		for _, p in { b.klodka, b.kablak, b.dziurka } do
			if p then
				schowaj(o, p)
			end
		end
	else
		for _, p in { b.klodka, b.kablak, b.dziurka } do
			if p then
				table.insert(o.korpus, kopia(o, p))
				schowaj(o, p)
			end
		end
	end
	-- łańcuch: ogniwa krainy w miejscu oryginalnych (oś długa oryginału = oś Y ogniwa), skala z długości oryginału
	local wzor, sO, pO = S.model(Dk, "ogniwo", 1)
	for _, p in b.lancuch do
		local c
		if sO then
			local dl = math.max(p.Size.X, p.Size.Y, p.Size.Z)
			local mm, ss, pp = S.model(Dk, "ogniwo", dl / 0.95)
			if mm then
				local os_ = if p.Size.Z >= p.Size.X and p.Size.Z >= p.Size.Y then CFrame.Angles(math.pi / 2, 0, 0)
					elseif p.Size.X >= p.Size.Y then CFrame.Angles(0, 0, math.pi / 2) else CFrame.identity
				ss.Name = "Ogniwo"
				ss.CFrame = p.CFrame * os_ * pp.CFrame:Inverse()
				ss.Parent = o.folder
				mm:Destroy()
				c = ss
			end
		end
		if not c then
			c = kopia(o, p)
		end
		schowaj(o, p)
		table.insert(o.ogniwa, c)
	end
	if wzor then
		wzor:Destroy()
	end
	o.folder.Parent = workspace
	return o
end

function SK.zdejmij(o)
	if not o then
		return
	end
	for p, ltm in o.schowane do
		if p.Parent then
			p.LocalTransparencyModifier = ltm
		end
	end
	o.schowane = {}
	if o.folder then
		o.folder:Destroy()
	end
	if o.zapora then
		o.zapora:Destroy()
	end
end

------------------------------------------------------------------ kopie skrzydeł (oryginały chowa KlientPasa po wygranej)
local function ustawKat(b, o, alfa)
	for s, lista in o.skrzydla do
		local z = b.zawiasy[s]
		local R = CFrame.new(z) * CFrame.Angles(0, b.znaki[s] * math.rad(b.cfg.kat or 86) * alfa, 0) * CFrame.new(-z)
		for _, e in lista do
			e.kopia.CFrame = R * e.cf0
		end
	end
end
SK.ustawKat = ustawKat

function SK.skrzydla(b, o, stan)
	if not next(o.skrzydla) then
		for s, lista in b.strony do
			o.skrzydla[s] = {}
			for _, p in lista do
				table.insert(o.skrzydla[s], { kopia = kopia(o, p), cf0 = p.CFrame })
			end
		end
	end
	ustawKat(b, o, if stan == "otwarte" then 1 else 0)
	if stan == "zamkniete" and not o.zapora and b.DP.zapora then
		local z = Instance.new("Part")
		z.Name = "ZaporaBramyKrainy"
		z.Anchored, z.CanCollide, z.CanQuery, z.CanTouch = true, true, false, false
		z.Transparency = 1
		z.Size = v3(b.DP.zapora.rozmiar)
		z.CFrame = CFrame.new(v3(b.DP.zapora.srodek))
		z.Parent = workspace
		o.zapora = z
	elseif stan == "otwarte" and o.zapora then
		o.zapora:Destroy()
		o.zapora = nil
	end
end

------------------------------------------------------------------ kamera i sterowanie
local function sterowanie(wlacz)
	Kot.sterowanie(wlacz)
end

-- kamera scenki: płynny dojazd do ujęcia (tempo) albo cięcie (ciecie = true: od razu w kadrze, odrobinę dalej, powolny dojazd)
local function kamera()
	local kam = workspace.CurrentCamera
	local k = { kam = kam, cel = kam.CFrame, tempo = 4, fov = 55, fov0 = kam.FieldOfView, wl = true }
	kam.CameraType = Enum.CameraType.Scriptable
	k.c = RunService.Heartbeat:Connect(function(dt)
		if k.wl then
			local a = math.min(1, dt * k.tempo)
			kam.CFrame = kam.CFrame:Lerp(k.cel, a)
			kam.FieldOfView += (k.fov - kam.FieldOfView) * a
		end
	end)
	function k.ujecie(cf, tempo, fov, ciecie)
		k.cel, k.tempo, k.fov = cf, tempo or k.tempo, fov or k.fov
		if ciecie then
			kam.CFrame = cf * CFrame.new(0, 0, 1.1)
			kam.FieldOfView = k.fov
			k.tempo = tempo or 0.7
		end
	end
	function k.koniec(hrp)
		k.c:Disconnect()
		if hrp and hrp.Parent then
			local h = hrp.CFrame
			local za = CFrame.lookAt(h.Position - h.LookVector * 11 + UP * 5, h.Position + UP * 1.5)
			local z0, f0 = kam.CFrame, kam.FieldOfView
			czekaj(0.7, function(a)
				local e = S.wolno(a)
				kam.CFrame = z0:Lerp(za, e)
				kam.FieldOfView = f0 + (k.fov0 - f0) * e
			end)
		end
		kam.CameraType = Enum.CameraType.Custom
		kam.FieldOfView = k.fov0
	end
	-- przekazanie kamery przelotowi krainy: kamera stoi na ostatnim ujęciu (bez dojazdu), aż przejmie ją klient cutscenki
	function k.zatrzymaj()
		k.c:Disconnect()
	end
	-- po przelocie kamera jest już za graczem (oddał ją klient cutscenki) — wraca tylko kąt widzenia
	function k.oddaj()
		k.c:Disconnect()
		if kam.CameraType == Enum.CameraType.Scriptable then
			kam.CameraType = Enum.CameraType.Custom
		end
		kam.FieldOfView = k.fov0
	end
	return k
end

------------------------------------------------------------------ sekwencja otwarcia (bez klucza) z przelotem krainy
-- Karol, sesja główna 30.11.2026: po wygranej ze strażnikiem krainy N brama do krainy N+1 otwiera się sama, a zaraz
-- potem leci przelot przez krainę N+1 — jedna sekwencja. Kamera przecina na bramę bez względu na odległość gracza;
-- postać stoi (sterowanie zablokowane), E i drążek wyłączone (KotScenki.kino), po wszystkim kamera wraca za gracza.
function SK.otwarcie(b, Dk, o, kontener)
	local char = gracz.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	if not (hrp and hrp:IsA("BasePart")) then
		return false
	end
	local SC = Dk.scena
	local cfg = b.cfg
	local function etap(n)
		kontener:SetAttribute("BramaKrainyEtap", cfg.id .. ":" .. n)
	end
	etap("start")
	sterowanie(false)
	local gui = Kot.schowajGui()
	local kino = Kot.kino()
	local k = kamera()
	local ok, blad = pcall(function()
		-- 1. cięcie na bramę z przedbramia, z boku — pierwsze ujęcie bez zasłony (drzewa, filary areny)
		etap("brama")
		local cel = b.srodek + UP * 0.5
		local poz = bezZaslony(cel, {
			b.srodek + b.przod * 17 - b.bok * 8 + UP * 5.5,
			b.srodek + b.przod * 17 + b.bok * 8 + UP * 5.5,
			b.srodek + b.przod * 14 + UP * 4.5,
		}, { o.folder, b.wrota, char })
		k.ujecie(CFrame.lookAt(poz, cel), nil, 55, true)
		task.wait(SC.ujecie_s)
		-- 2. kłódka drży i dzwoni (dymek OPEN!), kamera powoli bliżej, z tej samej strony
		etap("drzy")
		local wBok = b.bok * ((poz - b.srodek):Dot(b.bok) * 0.4)
		k.ujecie(CFrame.lookAt(b.dziurkaPoz + b.przod * 9 + wBok + UP * 1.8, b.dziurkaPoz), 1.4, 52)
		S.dzwiek(Dk, "metal")
		local kotw = kotwica(o.folder, b.srodek + b.przod * 1.5 + UP * 3.2)
		S.dymek(Dk, kotw, Dk.teksty.otwarte, Color3.fromHex(Dk.dymek.kolor), 0, 1.4, 4.4)
		local cf0 = {}
		for _, p in o.korpus do
			cf0[p] = p.CFrame
		end
		czekaj(SC.drzenie_s, function(a)
			local s = 0.08 + 0.14 * a
			for p, c in cf0 do
				p.CFrame = c * CFrame.new(math.sin(a * 70) * s, 0, 0) * CFrame.Angles(0, 0, math.sin(a * 53) * s)
			end
		end)
		for p, c in cf0 do
			p.CFrame = c
		end
		-- 3. kłódka pęka z akcentem krainy (żaba rechocze, wąż syczy…), łańcuch opada
		etap("pekniecie")
		S.dzwiek(Dk, "pekniecie")
		S.dzwiek(Dk, "akcent_" .. cfg.id)
		local kA = kotwica(o.folder, b.dziurkaPoz + b.przod * 0.4)
		iskry(kA, 34, Color3.fromHex(cfg.czastki), 1.1, 11)
		S.dymek(Dk, kA, cfg.akcent, Color3.fromHex(cfg.kolor_akcentu), 2.6, 1.3, 4.2)
		local spadaja = {}
		for _, p in o.korpus do
			table.insert(spadaja, { p = p, cf0 = p.CFrame, v = b.przod * 3 + UP * 7, w = Vector3.new(1.2, 2, -2) })
		end
		for i, p in o.ogniwa do
			table.insert(spadaja, { p = p, cf0 = p.CFrame, v = b.przod * (1 + i * 0.3) + UP * 2, w = Vector3.new(3, i, 2) })
		end
		S.dzwiek(Dk, "lancuchy")
		local ziemia = b.ziemia + 0.3
		czekaj(1.1, function(a)
			local t = a * 1.1
			for _, s in spadaja do
				local p = s.cf0.Position + s.v * t - UP * (24 * t * t)
				if p.Y < ziemia then
					p = Vector3.new(p.X, ziemia, p.Z)
				end
				s.p.CFrame = CFrame.new(p) * s.cf0.Rotation * CFrame.Angles(s.w.X * t, s.w.Y * t, s.w.Z * t)
			end
		end)
		-- 4. skrzydła otwierają się na zawiasach, kamera najeżdża w przejście (w stronę krainy za bramą)
		etap("wrota")
		S.dzwiek(Dk, "wrota")
		S.dzwiek(Dk, "fanfara")
		k.ujecie(CFrame.lookAt(b.srodek + b.przod * 9.5 + UP * 3.2, b.srodek + b.las * 6 + UP * 1.5), 1.6, 58)
		czekaj(SC.otwarcie_s, function(a)
			ustawKat(b, o, S.wolno(a))
		end)
		task.wait(0.7)
	end)
	if not ok then
		warn("[BramyKrain] otwarcie: " .. tostring(blad))
	end
	ustawKat(b, o, 1)
	if o.zapora then
		o.zapora:Destroy()
		o.zapora = nil
	end
	task.delay(2.5, function()
		for _, p in o.korpus do
			p:Destroy()
		end
		for _, p in o.ogniwa do
			p:Destroy()
		end
		o.korpus, o.ogniwa = {}, {}
	end)
	-- 5. przelot przez krainę za bramą — ciąg dalszy tej samej sekwencji (kamera zostaje na ujęciu przejścia, aż przejmie
	-- ją klient cutscenki); bez przelotu (już obejrzany, kraina bez mapy, brak pakietu) kamera wraca za gracza od razu
	local przelot = false
	if ok and cfg.przelot then
		etap("przelot")
		k.zatrzymaj()
		przelot = Kot.przelot(cfg.przelot)
	end
	Kot.kinoKoniec(kino)
	if przelot then
		k.oddaj()
	else
		k.koniec(hrp)
	end
	Kot.pokazGui(gui)
	sterowanie(true)
	etap("koniec")
	return ok
end

return SK
