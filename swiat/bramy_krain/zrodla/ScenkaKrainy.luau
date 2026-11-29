--[[
	ScenkaKrainy — bramy na końcu krain (las → Bagno, Bagno → Dżungla, Dżungla → Pustynia): kłódka i łańcuch krainy,
	klucz od strażnika i scenka otwarcia w duchu Bramy Leśnej (ModuleScript; używa go tylko KlientBramKrain).
	Mapy i pakiety gry krain (swiat/*_pas, swiat/*_pas_gra) zostają bez zmian: oryginalne części bramy chowamy u klienta
	(LocalTransparencyModifier — tak samo robi z nimi KlientPasa), a skrzydła, kłódkę i łańcuch rysujemy jako lokalne kopie.
	Położenia: brama z mapy w Workspace (DanePasa.mapa: nazwa, grupaWrot), przedbramie, zapora i strażnik z DanePasa.

	Klucz (Paweł 29.11, Telegram: „po pokonaniu strażnika dropi on klucz tej krainy… nasza postać zbierze sobie ten klucz
	i wsadza go do dziury, dokładnie taka sama animacja jak przy otwieraniu bramy [Leśnej]”): strażnik „wyrzuca” klucz,
	klucz spada na ziemię przed kotem i tam leży (wiruje, iskrzy, snop światła, wykrzyknik); kot podnosi go, gdy gracz
	podejdzie (klip „lapie” — przysiad i „mam go!”), potem niesie w łapie do bramy; pod bramą ta sama scenka co przy
	Bramie Leśnej (skok, wbicie, przekręcenie, pęknięcie kłódki, łańcuch, wrota). Gracz, który przyjdzie pod bramę bez
	klucza (zostawił go na ziemi), dostaje go w locie tuż przed scenką. Wszystkie scenki w trybie kinowym (czarne pasy,
	KotScenki.kino), kamera dalej niż w pierwszej wersji z 29.11, cięcia zamiast przelotów między odległymi ujęciami.

		SK.brama(cfg) → opis bramy albo nil (mapa jeszcze się nie wczytała)
		SK.nakladka(b, Dk) → kłódka i łańcuch krainy u klienta (oryginalne chowa); SK.zdejmij(o)
		SK.skrzydla(b, o, stan) → kopie skrzydeł: "zamkniete" (z zaporą) albo "otwarte"
		SK.wyrzutKlucza(b, Dk, o, kontener) → klucz wypada ze strażnika na ziemię przed kotem (o.lezyPoz); sterowanie wraca
		SK.podnies(b, Dk, o, kontener) → kot podnosi leżący klucz i niesie go w łapie
		SK.scenka(b, Dk, o, kontener) → kot wbiega pod kłódkę, skacze, wbija klucz, przekręca; kłódka pęka z akcentem
		                                krainy, łańcuch spada, skrzydła otwierają się; kamera wraca, sterowanie wraca
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Moduly = script.Parent
local S = require(Moduly:WaitForChild("ScenkaBramy"))
local Kot = require(Moduly:WaitForChild("KotScenki"))

local SK = {}
local gracz = Players.LocalPlayer
local UP = Vector3.yAxis
local NIEBIESKI = Color3.fromRGB(47, 155, 232)
local TUSZ = Color3.fromRGB(46, 32, 34)
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local ISKRY = "rbxasset://textures/particles/sparkles_main.dds"
-- (do przeniesienia do dane.py → scena, gdy generator danych będzie uruchamiany; w tej sesji nie mógł)
local PODNIESIENIE = 3.6 -- gracz tyle studów od leżącego klucza: kot go podnosi
local UPADEK_PRZED = 6.0 -- klucz ląduje najwyżej tyle studów przed kotem (w stronę strażnika)
SK.PODNIESIENIE = PODNIESIENIE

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

-- miejsce upadku klucza: na ziemi, na wysokości łap kota i bez przeszkody między kotem a kluczem. Pierwsza wersja
-- (29.11 wieczorem) liczyła grunt promieniem z wysoka — na arenie Strażnika Gaju klucz wylądował na szczycie kamiennego
-- filaru (13 studów nad ziemią; próba 29.11 23:40). Kandydaci: coraz bliżej kota, na wprost i lekko w bok.
local function miejsceUpadku(P, przod, bok, najdalej, wyklucz)
	local par = promien(wyklucz)
	local r0 = workspace:Raycast(P, -UP * 12, par)
	local y0 = if r0 then r0.Position.Y else P.Y - 3
	for _, d in { najdalej, 4.5, 3.2, 2.2 } do
		if d <= najdalej then
			for _, s in { 0, 1.8, -1.8 } do
				local c = P + przod * d + bok * s
				local r = workspace:Raycast(Vector3.new(c.X, y0 + 3.5, c.Z), -UP * 8, par)
				local oko = Vector3.new(P.X, y0 + 1.2, P.Z)
				local cel = Vector3.new(c.X, y0 + 1.2, c.Z)
				if r and math.abs(r.Position.Y - y0) <= 1.5 and not workspace:Raycast(oko, cel - oko, par) then
					return Vector3.new(c.X, r.Position.Y, c.Z)
				end
			end
		end
	end
	return Vector3.new(P.X, y0, P.Z) + przod * 1.8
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

-- snop światła, iskry i wykrzyknik nad leżącym kluczem — żeby gracz go zobaczył z daleka
local function znakKlucza(folder, poz, kolor)
	local s = Instance.new("Part")
	s.Name = "SnopKlucza"
	s.Shape = Enum.PartType.Cylinder
	s.Anchored, s.CanCollide, s.CanQuery, s.CanTouch, s.CastShadow = true, false, false, false, false
	s.Material = Enum.Material.Neon
	s.Color = kolor
	s.Transparency = 0.62
	s.Size = Vector3.new(16, 0.9, 0.9)
	s.CFrame = CFrame.new(poz + UP * 8.4) * CFrame.Angles(0, 0, math.pi / 2)
	s.Parent = folder
	local k = kotwica(folder, poz + UP * 0.8)
	local e = Instance.new("ParticleEmitter")
	e.Texture = ISKRY
	e.Rate = 7
	e.Lifetime = NumberRange.new(0.6, 1.1)
	e.Speed = NumberRange.new(1.5, 3)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(1, 0) })
	e.Color = ColorSequence.new(kolor)
	e.LightEmission = 1
	e.Parent = k
	local bb = Instance.new("BillboardGui")
	bb.Name = "Wykrzyknik"
	bb.Size = UDim2.fromScale(2.2, 3.0)
	bb.StudsOffsetWorldSpace = Vector3.new(0, 3.4, 0)
	bb.AlwaysOnTop, bb.LightInfluence, bb.MaxDistance = false, 0, 140
	bb.Adornee = k
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency, l.Size, l.TextScaled = 1, UDim2.fromScale(1, 1), true
	l.FontFace, l.Text, l.TextColor3 = FONT, "!", Color3.fromRGB(255, 214, 60)
	local st = Instance.new("UIStroke")
	st.Thickness, st.Color = 4, TUSZ
	st.Parent = l
	local sk = Instance.new("UIScale")
	sk.Parent = l
	l.Parent = bb
	bb.Parent = k
	TweenService:Create(sk, TweenInfo.new(0.5, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.25 }):Play()
	return { s, k }
end

local function zgasZnak(o)
	for _, p in o.swieci or {} do
		p:Destroy()
	end
	o.swieci = nil
	if o.lezy then
		o.lezy:Disconnect()
		o.lezy = nil
	end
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
	zgasZnak(o)
	if o.niesie then
		o.niesie:Disconnect()
		o.niesie = nil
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
	return k
end

-- kot niesie klucz w łapie (do bramy)
local function niesKlucz(o)
	if o.niesie then
		o.niesie:Disconnect()
	end
	o.niesie = RunService.Heartbeat:Connect(function()
		if o.wLapie and o.klucz then
			local _, lapa = Kot.kotGracza()
			if lapa then
				o.klucz.ustawPunkt(lapa.CFrame * Kot.W_PIESCI)
			end
		end
	end)
end

-- klucz z miejsca `p0` leci do łapy kota (lot `czas` s, z łukiem)
local function lotDoLapy(o, klucz, p0, czas, luk)
	czekaj(czas, function(a)
		local _, lapa = Kot.kotGracza()
		local cel = if lapa then lapa.CFrame * Kot.W_PIESCI else CFrame.new(p0.Position + UP * 2)
		local e = S.wyjscie(a, 2)
		klucz.ustawPunkt(CFrame.new(p0.Position:Lerp(cel.Position, e) + UP * (luk * math.sin(math.pi * a)))
			* p0.Rotation:Lerp(cel.Rotation, e))
	end)
	o.wLapie = true
end

------------------------------------------------------------------ strażnik „wyrzuca” klucz: klucz wypada i leży na ziemi
function SK.wyrzutKlucza(b, Dk, o, kontener)
	local char = gracz.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	if not hrp then
		return false
	end
	local SC = Dk.scena
	kontener:SetAttribute("BramaKrainyEtap", b.cfg.id .. ":klucz")
	sterowanie(false)
	local gui = Kot.schowajGui()
	local kino = Kot.kino()
	local k = kamera()
	local klucz = S.klucz(Dk, o.folder)
	o.klucz = klucz
	o.wLapie = false
	local kolor = Color3.fromHex(b.cfg.czastki)
	local ok, blad = pcall(function()
		local P = hrp.Position
		local skad = b.straznik or (P + b.las * 20)
		if (skad - P).Magnitude > 40 then
			skad = P + poziomo(skad - P) * 30
		end
		skad = Vector3.new(skad.X, P.Y - 1.5, skad.Z)
		local doKlucza = poziomo(skad - P)
		local bok = doKlucza:Cross(UP)
		hrp.CFrame = CFrame.lookAt(P, P + doKlucza)
		-- miejsce upadku: kilka studów przed kotem (w stronę strażnika), na gruncie
		local odl = (Vector3.new(skad.X, 0, skad.Z) - Vector3.new(P.X, 0, P.Z)).Magnitude
		local wyklucz = { char, o.folder }
		local lad = miejsceUpadku(P, doKlucza, bok, math.min(UPADEK_PRZED, math.max(2.5, odl * 0.45)), wyklucz)
		-- klucz leży płasko licem do góry, główką ku kotowi
		local lezy = CFrame.fromMatrix(lad, bok, -doKlucza, -UP)
		o.lezyPoz, o.lezyRot = lad, lezy.Rotation
		-- ujęcie z boku i z góry, dalej: kot, miejsce strażnika i miejsce upadku w jednym kadrze — z tej strony kota,
		-- której nie zasłania filar ani drzewo
		local srodekKadru = (P + skad) / 2 + UP * 2.2
		local kamL, kamP = P - doKlucza * 6 + bok * 11 + UP * 8, P - doKlucza * 6 - bok * 11 + UP * 8
		if bezZaslony(srodekKadru, { kamL, kamP }, wyklucz) == kamP then
			bok = -bok
		end
		k.ujecie(CFrame.lookAt(P - doKlucza * 6 + bok * 11 + UP * 8, srodekKadru), 3.2, 58)
		task.wait(0.5)
		-- błysk w miejscu strażnika, klucz wyskakuje w górę
		local kot0 = kotwica(o.folder, skad)
		iskry(kot0, 30, kolor, 1.2, 10)
		S.dzwiek(Dk, "zlapanie")
		local gora = skad + UP * 6
		czekaj(0.4, function(a)
			local e = S.wyjscie(a, 2)
			klucz.ustawPunkt(CFrame.new(skad:Lerp(gora, e)) * CFrame.Angles(0, a * math.pi * 3, 0))
		end)
		-- lot łukiem na ziemię przed kotem
		S.dzwiek(Dk, "rzut")
		local p0 = klucz.cf.Position
		local lot = SC.lot_klucza_s
		czekaj(lot, function(a)
			local poz = p0:Lerp(lad + UP * 0.6, a) + UP * (SC.wysokosc_lotu * 0.6 * math.sin(math.pi * a))
			klucz.ustawPunkt(CFrame.new(poz) * CFrame.Angles((1 - a) * math.pi * 4, 0, 0) * lezy.Rotation)
			k.ujecie(CFrame.lookAt(P - doKlucza * 6 + bok * 9.5 + UP * 6.5, poz:Lerp(P + UP * 1.5, 0.35)), 4, 56)
		end)
		-- dwa podskoki na ziemi, potem klucz zostaje
		S.dzwiek(Dk, "brzdek")
		iskry(kotwica(o.folder, lad + UP * 0.5), 14, kolor, 0.8, 6)
		czekaj(0.55, function(a)
			local h = math.abs(math.sin(a * math.pi * 2)) * (1 - a) * 1.4
			klucz.ustawPunkt(CFrame.new(lad + UP * (0.6 + h)) * CFrame.Angles(0, a * 2.5, 0) * lezy.Rotation)
		end)
		o.swieci = znakKlucza(o.folder, lad, kolor)
		local _, _, glowa = Kot.kotGracza()
		if glowa then
			S.dymek(Dk, glowa, "A KEY!", NIEBIESKI, 2.0, 1.2, 2.6)
		end
		task.wait(1.1)
	end)
	if not ok then
		warn("[BramyKrain] klucz: " .. tostring(blad))
	end
	if ok and o.lezyPoz then
		-- klucz leży: unosi się i wiruje, aż kot go podniesie (SK.podnies) albo poleci do łapy pod bramą (SK.scenka)
		local t = 0
		o.lezy = RunService.Heartbeat:Connect(function(dt)
			t += dt
			if o.klucz and o.lezyPoz then
				o.klucz.ustawPunkt(CFrame.new(o.lezyPoz + UP * (0.6 + 0.15 * math.sin(2 * t))) * CFrame.Angles(0, t * 1.2, 0) * o.lezyRot)
			end
		end)
	else
		o.wLapie = true -- (awaria scenki upadku: klucz od razu w łapie, żeby brama nie została zamknięta na stałe)
		niesKlucz(o)
	end
	k.koniec(hrp)
	Kot.kinoKoniec(kino)
	Kot.pokazGui(gui)
	sterowanie(true)
	kontener:SetAttribute("BramaKrainyEtap", b.cfg.id .. (if o.lezy then ":lezy" else ":niesie"))
	return ok
end

------------------------------------------------------------------ kot podnosi leżący klucz
function SK.podnies(b, Dk, o, kontener)
	local char = gracz.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (hrp and hum and o.klucz and o.lezyPoz) then
		return false
	end
	kontener:SetAttribute("BramaKrainyEtap", b.cfg.id .. ":podnosi")
	sterowanie(false)
	hum:MoveTo(hrp.Position)
	local gui = Kot.schowajGui()
	local kino = Kot.kino()
	local k = kamera()
	local ruch = Kot.ruch(kontener)
	local klucz = o.klucz
	local ok, blad = pcall(function()
		local P = hrp.Position
		local doKlucza = poziomo(o.lezyPoz - P)
		local bok = doKlucza:Cross(UP)
		hrp.CFrame = CFrame.lookAt(P, P + doKlucza)
		-- cięcie: trzy czwarte z boku, kot i klucz w kadrze — z boku bez filaru, a gdy oba zasłonięte, zza pleców kota
		local cel = P + doKlucza * 1.5 + UP * 1.0
		local poz = bezZaslony(cel, { P - doKlucza * 4 + bok * 7.5 + UP * 3.8, P - doKlucza * 4 - bok * 7.5 + UP * 3.8,
			P - doKlucza * 7 + UP * 4.5 }, { char, o.folder })
		k.ujecie(CFrame.lookAt(poz, cel), nil, 52, true)
		ruch:graj("lapie", 0.1)
		task.wait(0.3) -- w klipie „lapie” przysiad i chwyt wypadają ok. 0,5 s
		if o.lezy then
			o.lezy:Disconnect()
			o.lezy = nil
		end
		lotDoLapy(o, klucz, klucz.cf, 0.25, 1.0)
		zgasZnak(o)
		S.dzwiek(Dk, "zlapanie")
		S.dzwiek(Dk, "brzdek")
		local _, lapa, glowa = Kot.kotGracza()
		if lapa then
			iskry(lapa, 16, Color3.fromRGB(255, 230, 130), 0.9, 7)
		end
		if glowa then
			S.dymek(Dk, glowa, b.cfg.klucz_tekst, NIEBIESKI, 2.0, 1.4, 2.8)
		end
		task.wait(1.3)
	end)
	if not ok then
		warn("[BramyKrain] podniesienie: " .. tostring(blad))
	end
	ruch:oddaj()
	zgasZnak(o)
	o.wLapie = true
	niesKlucz(o)
	k.koniec(hrp)
	Kot.kinoKoniec(kino)
	Kot.pokazGui(gui)
	sterowanie(true)
	kontener:SetAttribute("BramaKrainyEtap", b.cfg.id .. ":niesie")
	return ok
end

------------------------------------------------------------------ scenka otwarcia
function SK.scenka(b, Dk, o, kontener)
	local char = gracz.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (hrp and hum) then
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
	local ruch = Kot.ruch(kontener)
	if o.niesie then
		o.niesie:Disconnect()
		o.niesie = nil
	end
	local klucz = o.klucz or S.klucz(Dk, o.folder)
	o.klucz = klucz
	local niesie = RunService.Heartbeat:Connect(function()
		if o.wLapie then
			local _, lapa = Kot.kotGracza()
			if lapa then
				klucz.ustawPunkt(lapa.CFrame * Kot.W_PIESCI)
			end
		end
	end)
	local ok, blad = pcall(function()
		-- 0. gracz przyszedł pod bramę bez klucza (został na ziemi): klucz sam leci do łapy
		if o.lezy or (not o.wLapie and o.lezyPoz) then
			etap("klucz_leci")
			local P = hrp.Position
			local doKlucza = poziomo(o.lezyPoz - P)
			k.ujecie(CFrame.lookAt(P - doKlucza * 5 + doKlucza:Cross(UP) * 8 + UP * 5, o.lezyPoz:Lerp(P + UP * 1.5, 0.5)), 3, 56)
			if o.lezy then
				o.lezy:Disconnect()
				o.lezy = nil
			end
			zgasZnak(o)
			S.dzwiek(Dk, "rzut")
			ruch:graj("lapie", 0.1)
			task.wait(0.25)
			lotDoLapy(o, klucz, klucz.cf, 0.6, 3.0)
			S.dzwiek(Dk, "brzdek")
			local _, lapa, glowa = Kot.kotGracza()
			if lapa then
				iskry(lapa, 16, Color3.fromRGB(255, 230, 130), 0.9, 7)
			end
			if glowa then
				S.dymek(Dk, glowa, cfg.klucz_tekst, NIEBIESKI, 2.0, 1.2, 2.8)
			end
			task.wait(0.9)
		end
		o.wLapie = true
		-- 1. bieg pod kłódkę (kamera z boku przedbramia, dalej)
		etap("bieg")
		local stoi = b.dziurkaPoz + b.przod * SC.przed_klodka
		local cel = Vector3.new(stoi.X, hrp.Position.Y, stoi.Z)
		k.ujecie(CFrame.lookAt(b.srodek + b.przod * 16 - b.bok * 9.5 + UP * 5, b.srodek + UP * 1.0), 3, 56)
		hum:MoveTo(cel)
		local t0 = os.clock()
		while os.clock() - t0 < 4 do
			local h = hrp.Position
			local reszta = (Vector3.new(h.X, 0, h.Z) - Vector3.new(cel.X, 0, cel.Z)).Magnitude
			local v = hrp.AssemblyLinearVelocity
			if reszta < 1.5 or (os.clock() - t0 > 0.6 and Vector3.new(v.X, 0, v.Z).Magnitude < 1 and reszta < 4) then
				break
			end
			RunService.Heartbeat:Wait()
		end
		hum:MoveTo(hrp.Position)
		hrp.CFrame = CFrame.lookAt(Vector3.new(cel.X, hrp.Position.Y, cel.Z), Vector3.new(cel.X, hrp.Position.Y, cel.Z) + b.las)
		-- 2. skok i wbicie klucza (cięcie: z boku na kłódkę, dalej)
		etap("skok")
		k.ujecie(CFrame.lookAt(b.dziurkaPoz + b.przod * 11.5 - b.bok * 6 + UP * 2.6, b.dziurkaPoz - UP * 0.4), nil, 55, true)
		ruch:graj("skok", 0.08)
		task.wait(0.2)
		S.dzwiek(Dk, "skok")
		hrp.Anchored = true
		local cz = klucz.czubek or -0.86
		local wbity = CFrame.fromMatrix(b.dziurkaPoz + b.las * 0.25 - b.przod * cz, UP, b.przod)
		local chwyt = wbity * Vector3.new(0, 0.55 * (Dk.modele.skala_klucza or 1), 0)
		local wisi = CFrame.lookAt(chwyt - UP * 1.9 + b.przod * 0.35, chwyt - UP * 1.9 + b.przod * 0.35 + b.las)
		local z0, kZ = hrp.CFrame, klucz.cf
		czekaj(0.38, function(a)
			local poz = z0.Position:Lerp(wisi.Position, S.wyjscie(a, 2)) + UP * (0.8 * math.sin(math.pi * a))
			hrp.CFrame = CFrame.lookAt(poz, poz + b.las)
			if a > 0.55 then
				o.wLapie = false
				klucz.ustawPunkt(kZ:Lerp(wbity, S.wyjscie((a - 0.55) / 0.45, 2)))
			else
				kZ = klucz.cf
			end
		end)
		o.wLapie = false
		klucz.ustawPunkt(wbity)
		S.dzwiek(Dk, "wbicie")
		iskry(kotwica(o.folder, b.dziurkaPoz), 12, Color3.fromRGB(255, 240, 170), 0.8, 6)
		ruch:graj("wisi", 0.15)
		etap("wisi")
		local doLapy = Vector3.zero
		czekaj(0.3, function()
			local _, l = Kot.kotGracza()
			if l then
				doLapy += (chwyt - l.Position) * 0.25
				local poz = wisi.Position + doLapy
				hrp.CFrame = CFrame.lookAt(poz, poz + b.las)
			end
		end)
		local wzgl = CFrame.new(chwyt):ToObjectSpace(hrp.CFrame)
		-- 3. przekręcenie (kot przechyla się z kluczem), dymek OPEN!
		etap("obrot")
		S.dzwiek(Dk, "przekrecenie")
		local kotw = kotwica(o.folder, b.srodek + b.przod * 1.5 + UP * 3.2)
		S.dymek(Dk, kotw, Dk.teksty.otwarte, Color3.fromHex(Dk.dymek.kolor), 0, 1.4, 4.4)
		czekaj(SC.obrot_s, function(a)
			local e = S.wolno(a)
			klucz.ustawPunkt(wbity * CFrame.Angles(0, -math.rad(90) * e, 0))
			hrp.CFrame = CFrame.new(chwyt) * CFrame.fromAxisAngle(b.przod, -e * math.rad(25)) * wzgl
		end)
		task.wait(0.15)
		-- 4. kłódka pęka z akcentem krainy (żaba rechocze, wąż syczy…), kot spada, łańcuch opada
		etap("pekniecie")
		S.dzwiek(Dk, "pekniecie")
		S.dzwiek(Dk, "akcent_" .. cfg.id)
		local kA = kotwica(o.folder, b.dziurkaPoz + b.przod * 0.4)
		iskry(kA, 34, Color3.fromHex(cfg.czastki), 1.1, 11)
		S.dymek(Dk, kA, cfg.akcent, Color3.fromHex(cfg.kolor_akcentu), 2.6, 1.3, 4.2)
		ruch:oddaj()
		hrp.Anchored = false
		hrp.AssemblyLinearVelocity = b.przod * 9 + UP * 12
		local spadaja = {}
		for _, p in o.korpus do
			table.insert(spadaja, { p = p, cf0 = p.CFrame, v = b.przod * 3 + UP * 7, w = Vector3.new(1.2, 2, -2) })
		end
		table.insert(spadaja, { p = nil, klucz = true, cf0 = klucz.cf, v = b.przod * 3 + UP * 7, w = Vector3.new(1.2, 2, -2) })
		for i, p in o.ogniwa do
			table.insert(spadaja, { p = p, cf0 = p.CFrame, v = b.przod * (1 + i * 0.3) + UP * 2, w = Vector3.new(3, i, 2) })
		end
		S.dzwiek(Dk, "lancuchy")
		local ziemia = b.ziemia + 0.3
		czekaj(1.1, function(a)
			local t = a * 1.1
			for _, s in spadaja do
				local poz = s.cf0.Position + s.v * t - UP * (24 * t * t)
				if poz.Y < ziemia then
					poz = Vector3.new(poz.X, ziemia, poz.Z)
				end
				local cf = CFrame.new(poz) * s.cf0.Rotation * CFrame.Angles(s.w.X * t, s.w.Y * t, s.w.Z * t)
				if s.klucz then
					klucz.ustawPunkt(cf)
				else
					s.p.CFrame = cf
				end
			end
		end)
		-- 5. skrzydła otwierają się na zawiasach, kamera najeżdża w przejście
		etap("wrota")
		S.dzwiek(Dk, "wrota")
		S.dzwiek(Dk, "fanfara")
		local kNajazd = CFrame.lookAt(b.srodek + b.przod * 9.5 + UP * 3.2, b.srodek + b.las * 6 + UP * 1.5)
		k.ujecie(kNajazd, 1.6, 58)
		czekaj(SC.otwarcie_s, function(a)
			ustawKat(b, o, S.wolno(a))
		end)
		task.wait(0.7)
	end)
	if not ok then
		warn("[BramyKrain] scenka: " .. tostring(blad))
	end
	niesie:Disconnect()
	zgasZnak(o)
	pcall(function()
		ruch:oddaj()
		hrp.Anchored = false
	end)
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
		if o.klucz then
			o.klucz.usun()
			o.klucz = nil
		end
	end)
	Kot.kinoKoniec(kino)
	k.koniec(hrp)
	Kot.pokazGui(gui)
	sterowanie(true)
	etap("koniec")
	return ok
end

return SK
