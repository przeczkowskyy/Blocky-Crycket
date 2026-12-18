--[[
	ScenkaKrainy — bramy na końcu krain (las → Bagno, Bagno → Dżungla, Dżungla → Pustynia): kłódka i łańcuch krainy
	i scenka otwarcia z kluczem od strażnika (ModuleScript; używa go tylko KlientBramKrain). Propozycja 29.11.2026,
	przebieg z 3.12.2026. Mapy i pakiety gry krain (swiat/*_pas, swiat/*_pas_gra) zostają bez zmian: oryginalne części
	bramy chowamy u klienta (LocalTransparencyModifier — tak samo robi z nimi KlientPasa), a skrzydła, kłódkę i łańcuch
	rysujemy jako lokalne kopie. Położenia: brama z mapy w Workspace (DanePasa.mapa: nazwa, grupaWrot), przedbramie,
	zapora, strażnik i wejście z DanePasa.

	Scenka (rozmowa Karola i Pawła z przewodnikiem 2.12.2026, „Do poprawy w grze” p. 4: po pokonaniu strażnika jedna
	płynna scenka na wzór sceny z królem) — SK.otwarcie, jeden ciąg w trybie kinowym (czarne pasy, bez E i drążka,
	postacią prowadzi scenka); etapy w atrybucie kontenera BramaKrainyEtap, ich czasy w BramaKrainyCzasy:
		klucz     — kamera płynnie odjeżdża nad kota i miejsce walki; pokonany strażnik pada i leży do końca ujęcia z kotem
		            (ZwlokStraznika, klip „upadek”); z leżącego strażnika błysk, klucz krainy wyskakuje, leci łukiem
		            i ląduje kilka studów przed kotem (odbicie, iskry, „A KEY!”);
		podnosi   — kot podchodzi do klucza i go podnosi (klip „lapie”, dymek „SWAMP KEY!” itd.);
		marsz     — kot idzie szybkim krokiem do bramy, kamera za nim; gdy marsz trwa dłużej niż D.scena.marsz_max_s
		            (gracz daleko od bramy) — cięcie z boku na kłódkę, kot już pod nią (jak w scenie króla);
		skok, wisi, obrot — skok, wbicie klucza w kłódkę, przekręcenie (dymek OPEN!);
		pekniecie — kłódka pęka z akcentem krainy, kot spada, łańcuch i klucz opadają;
		wrota     — skrzydła otwierają się na zawiasach, kamera najeżdża w przejście;
		przelot   — przelot przez krainę za bramą (KotScenki.przelot; pakiet swiat/cutscenka_biomu zapisuje „widział”);
		koniec    — kamera za graczem (po przelocie oddaje ją klient cutscenki), sterowanie i GUI wracają.
	Klucz jest tylko w scenie (sesja 30.11: „klucz nie trafia do gracza”): lokalny model, serwer o nim nie wie, do
	ekwipunku nic nie przybywa; po scenie znika razem z kłódką. Kod klucza (wyrzut, odbicie, podniesienie, lot do łapy,
	wbicie, przekręcenie) odzyskany z wersji z 29.11 (git: dc00ed67^, SK.wyrzutKlucza / SK.podnies / SK.scenka).

		SK.brama(cfg) → opis bramy albo nil (mapa jeszcze się nie wczytała)
		SK.nakladka(b, Dk) → kłódka i łańcuch krainy u klienta (oryginalne chowa, razem z czarnymi pasami „Szczelina”
		                     na skrzydłach); SK.zdejmij(o, zostawSchowane?)
		SK.skrzydla(b, o, stan) → kopie skrzydeł: "zamkniete" (z zaporą) albo "otwarte"
		SK.otwarcie(b, Dk, o, kontener) → scenka z kluczem i przelotem krainy; kamera i sterowanie wracają
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local Moduly = script.Parent
local S = require(Moduly:WaitForChild("ScenkaBramy"))
local Kot = require(Moduly:WaitForChild("KotScenki"))
local Zwlok = require(Moduly:WaitForChild("ZwlokStraznika"))

local SK = {}
local gracz = Players.LocalPlayer
local UP = Vector3.yAxis
local ISKRY = "rbxasset://textures/particles/sparkles_main.dds"
local NIEBIESKI = Color3.fromRGB(47, 155, 232)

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

-- 16.12.2026 (telefon): na małym ekranie mniej i mniejsze iskry (Kot.skalaCzastek z KotScenki; komputer i tablet
-- bez zmian). Zapas na starszy KotScenki bez tych funkcji: mnożnik 1.
local function skalaCzastek(): number
	return if Kot.skalaCzastek then Kot.skalaCzastek() else 1
end
local function rozmiarCzastek(): number
	return if Kot.rozmiarCzastek then Kot.rozmiarCzastek() else 1
end

local function iskry(rodzic, ile, kolor, rozmiar, predkosc)
	ile = math.max(1, math.floor(ile * skalaCzastek() + 0.5))
	rozmiar *= rozmiarCzastek()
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

-- miejsce upadku klucza: na ziemi, na wysokości łap kota i bez przeszkody między kotem a kluczem (próba 29.11 23:40:
-- grunt liczony promieniem z wysoka położył klucz na szczycie filaru areny). Kandydaci: coraz bliżej kota, na wprost
-- i lekko w bok.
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

-- klucz z miejsca `p0` leci do łapy kota (lot `czas` s, z łukiem `luk`)
local function lotDoLapy(klucz, p0, czas, luk)
	czekaj(czas, function(a)
		local _, lapa = Kot.kotGracza()
		local cel = if lapa then lapa.CFrame * Kot.W_PIESCI else CFrame.new(p0.Position + UP * 2)
		local e = S.wyjscie(a, 2)
		klucz.ustawPunkt(CFrame.new(p0.Position:Lerp(cel.Position, e) + UP * (luk * math.sin(math.pi * a)))
			* p0.Rotation:Lerp(cel.Rotation, e))
	end)
end

-- czy kot przejdzie prosto z `od` do `cel` (dwa poziome promienie: na wysokości łap i tułowia) — na drodze bywa
-- strażnik albo filar areny (próba 3.12.2026: kot utknął w nogach strażnika)
local function drogaWolna(od, cel, wyklucz)
	local par = promien(wyklucz)
	for _, dy in { -1.6, 0.6 } do
		local a = od + UP * dy
		local b = Vector3.new(cel.X, a.Y, cel.Z)
		if workspace:Raycast(a, b - a, par) then
			return false
		end
	end
	return true
end

-- kamera przed przeszkodą między kotem a ujęciem (filary areny zasłaniały kota w marszu — próba 3.12.2026)
local function przedPrzeszkoda(oko, cf, par)
	local r = workspace:Raycast(oko, cf.Position - oko, par)
	if not r then
		return cf
	end
	local p = r.Position + (oko - cf.Position).Unit * 0.8
	return CFrame.lookAt(p, p + cf.LookVector)
end

-- iskry i światło przy kluczu (żeby był widoczny w locie i w łapie), zwraca funkcję gaszącą
local function blaskKlucza(klucz, kolor)
	local cz = klucz.siatka or (klucz.czesci[1] and klucz.czesci[1].part)
	if not cz then
		return function() end
	end
	local e = Instance.new("ParticleEmitter")
	e.Texture = ISKRY
	e.Rate = 22 * skalaCzastek() -- 16.12.2026 (telefon): rzadziej i mniejsze na małym ekranie
	e.Lifetime = NumberRange.new(0.35, 0.7)
	e.Speed = NumberRange.new(0.5, 1.5)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55 * rozmiarCzastek()), NumberSequenceKeypoint.new(1, 0) })
	e.Color = ColorSequence.new(kolor)
	e.LightEmission = 1
	e.Parent = cz
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness = kolor, 7, 2
	l.Parent = cz
	local zgaszony = false
	return function()
		if zgaszony then
			return
		end
		zgaszony = true
		e.Enabled = false
		l:Destroy()
		task.delay(0.8, function()
			e:Destroy()
		end)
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
	-- „Szczelina” (0,1 × 8,6 × 0,25, kolor tusz) to czarny pas pośrodku każdego skrzydła; w zbliżeniu sceny widać go jako
	-- czarne paski ucięte listwami (uwaga Karola 3.12.2026: „brama zbugowana — czarne paski”) — nie kopiujemy ich do
	-- skrzydeł sceny, a oryginały chowa nakładka (mapa pasa zostaje bez zmian)
	local inne, szczeliny = {}, {}
	for _, d in wszystkie do
		if d.Name == "Szczelina" then
			table.insert(szczeliny, d)
		elseif d ~= klodka and d ~= kablak and d ~= dziurka and not table.find(lancuch, d) then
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
		strony = strony, zawiasy = zawiasy, znaki = { [-1] = znak(-1), [1] = znak(1) }, inne = inne, szczeliny = szczeliny,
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
	S.wczytaj(Dk) -- dźwięki i dymek scenki otwarcia w tle, zanim gracz pokona strażnika (15.12.2026)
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
	for _, p in b.szczeliny do
		schowaj(o, p)
	end
	o.folder.Parent = workspace
	return o
end

-- zostawSchowane = true: brama jest już otwarta (strażnik pokonany) — oryginalne części zostają schowane, wrota chowa
-- KlientPasa (przywrócenie ich tu zostawiłoby w otwartej bramie wiszące pasy, kłódkę i łańcuch)
function SK.zdejmij(o, zostawSchowane)
	if not o then
		return
	end
	if not zostawSchowane then
		for p, ltm in o.schowane do
			if p.Parent then
				p.LocalTransparencyModifier = ltm
			end
		end
	end
	o.schowane = {}
	if o.zwlok then
		o.zwlok:usun()
		o.zwlok = nil
	end
	if o.zywy then
		o.zywy()
		o.zywy = nil
	end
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
-- kino: pasy scenki (KotScenki.kino) — z nich proporcje pełnego ekranu dla kąta ujęć (Kot.katUjecia, 15.12.2026)
local function kamera(kino)
	local kam = workspace.CurrentCamera
	local k = { kam = kam, cel = kam.CFrame, tempo = 4, fov = 55, fov0 = kam.FieldOfView, wl = true }
	kam.CameraType = Enum.CameraType.Scriptable
	k.c = RunService.Heartbeat:Connect(function(dt)
		if k.wl then
			local a = math.min(1, dt * k.tempo)
			kam.CFrame = kam.CFrame:Lerp(k.cel, a)
			kam.FieldOfView += (Kot.katUjecia(k.fov, kino) - kam.FieldOfView) * a
		end
	end)
	function k.ujecie(cf, tempo, fov, ciecie)
		k.cel, k.tempo, k.fov = cf, tempo or k.tempo, fov or k.fov
		if ciecie then
			kam.CFrame = cf * CFrame.new(0, 0, 1.1)
			kam.FieldOfView = Kot.katUjecia(k.fov, kino)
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

------------------------------------------------------------------ scenka: klucz od strażnika → kot otwiera bramę → przelot
-- Jeden ciąg (rozmowa z przewodnikiem 2.12.2026): klucz wypada z pokonanego strażnika, kot go podnosi, idzie do bramy,
-- wbija klucz i przekręca, kłódka pęka, wrota się otwierają i od razu leci przelot przez krainę za bramą. Bez cięć na
-- czarno: ujęcia przechodzą płynnie, cięcia (jak w scenie króla) tylko na skok pod kłódką. Postać prowadzi scenka
-- (sterowanie zablokowane, E i drążek wyłączone — KotScenki.kino), po wszystkim kamera wraca za gracza.
function SK.otwarcie(b, Dk, o, kontener)
	local char = gracz.Character
	local hrp = char and char:FindFirstChild("HumanoidRootPart")
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not (hrp and hrp:IsA("BasePart") and hum) then
		return false
	end
	local SC = Dk.scena
	local cfg = b.cfg
	local t0 = os.clock()
	local czasy = {}
	local function etap(n)
		kontener:SetAttribute("BramaKrainyEtap", cfg.id .. ":" .. n)
		table.insert(czasy, string.format("%s %.2f", n, os.clock() - t0))
		kontener:SetAttribute("BramaKrainyCzasy", cfg.id .. ": " .. table.concat(czasy, ", "))
	end
	etap("start")
	sterowanie(false)
	hum:MoveTo(hrp.Position)
	local gui = Kot.schowajGui()
	local kino = Kot.kino()
	local k = kamera(kino)
	local ruch = Kot.ruch(kontener)
	local klucz = S.klucz(Dk, o.folder)
	klucz.ustawPunkt(CFrame.new(0, -500, 0))
	o.klucz = klucz
	local kolor = Color3.fromHex(cfg.czastki)
	local zgasBlask = blaskKlucza(klucz, kolor)
	local predkosc = hum.WalkSpeed
	local szybciej = false
	-- klucz między ujęciami: "lezy" (unosi się i wiruje nad ziemią), "lapa" (w łapie kota), nil (prowadzi go scenka)
	local kl = { tryb = nil, poz = nil, rot = CFrame.identity, t = 0 }
	local petla = RunService.Heartbeat:Connect(function(dt)
		if kl.tryb == "lapa" then
			local _, lapa = Kot.kotGracza()
			if lapa then
				klucz.ustawPunkt(lapa.CFrame * Kot.W_PIESCI)
			end
		elseif kl.tryb == "lezy" and kl.poz then
			kl.t += dt
			klucz.ustawPunkt(CFrame.new(kl.poz + UP * (0.6 + 0.15 * math.sin(2 * kl.t))) * CFrame.Angles(0, 2.5 + kl.t * 1.2, 0)
				* kl.rot)
		end
	end)
	local wyklucz = { o.folder, char }
	if o.zapora then
		table.insert(wyklucz, o.zapora)
	end
	local koty = workspace:FindFirstChild("KotyRasSwiatLokalne")
	if koty then
		table.insert(wyklucz, koty)
	end
	-- pokonany strażnik w scence (Karol 3.12.2026: „boss został pokonany, więc powinien leżeć w animacji”): klon strażnika
	-- pada na miejscu walki i leży do końca ujęcia z kotem; w próbie żywy widok strażnika jest na ten czas schowany (po
	-- prawdziwej walce widoku już nie ma). Po scence stan świata jak dotąd: zwłoki znikają, nic się nie zmienia w grze.
	local function sprzatnijZwloki()
		if o.zwlok then
			o.zwlok:usun()
			o.zwlok = nil
		end
		if o.zywy then
			o.zywy()
			o.zywy = nil
		end
	end
	local ok, blad = pcall(function()
		-- 1. klucz wypada z pokonanego strażnika: kamera płynnie odjeżdża nad kota i miejsce walki
		etap("klucz")
		local P = hrp.Position
		local skad = b.straznik or (P + b.las * 20)
		local odl = Vector3.new(skad.X - P.X, 0, skad.Z - P.Z).Magnitude
		if odl > SC.klucz_max then
			skad = P + poziomo(skad - P) * SC.klucz_max
		elseif odl < 4 then
			skad = P + b.las * 8 -- (kot stoi na miejscu strażnika: klucz wyskakuje kawałek dalej, w stronę bramy)
		end
		skad = Vector3.new(skad.X, P.Y - 1.5, skad.Z)
		odl = Vector3.new(skad.X - P.X, 0, skad.Z - P.Z).Magnitude
		local doKlucza = poziomo(skad - P)
		local bok = doKlucza:Cross(UP)
		hrp.CFrame = CFrame.lookAt(P, P + doKlucza)
		local lad = miejsceUpadku(P, doKlucza, bok, math.min(SC.upadek_przed, math.max(2.5, odl * 0.5)), wyklucz)
		local lezy = CFrame.fromMatrix(lad, bok, -doKlucza, -UP) -- płasko, licem do góry, główką ku kotowi
		kl.rot = lezy.Rotation
		-- strażnik pada przodem do kota (leży tyłem do niego), na gruncie pod miejscem walki
		o.zywy = Zwlok.schowajZywego(b)
		local parZ = promien(wyklucz)
		local rP = workspace:Raycast(P, -UP * 12, parZ)
		local y0 = if rP then rP.Position.Y else P.Y - 3
		local rS = workspace:Raycast(Vector3.new(skad.X, y0 + 8, skad.Z), -UP * 24, parZ)
		local ziemiaS = Vector3.new(skad.X, if rS and math.abs(rS.Position.Y - y0) <= 6 then rS.Position.Y else y0, skad.Z)
		local zwlok = Zwlok.nowy(b, o.folder, ziemiaS, -doKlucza)
		o.zwlok = zwlok
		kontener:SetAttribute("BramaKrainyZwlok", if zwlok then "gotowy" else "brak szablonu strażnika")
		-- ujęcie z boku i z góry: kot, miejsce strażnika i miejsce upadku w jednym kadrze, z niezasłoniętej strony
		-- (środek kadru bliżej kota — w próbie 3.12 kot wypadał przy dolnej krawędzi)
		local srodekKadru = P:Lerp(skad, 0.4) + UP * 1.4
		local kamL, kamP = P - doKlucza * 8 + bok * 11 + UP * 7, P - doKlucza * 8 - bok * 11 + UP * 7
		if bezZaslony(srodekKadru, { kamL, kamP }, wyklucz) == kamP then
			bok = -bok
		end
		k.ujecie(CFrame.lookAt(P - doKlucza * 8 + bok * 11 + UP * 7, srodekKadru), 3.2, 58)
		local zrodloKlucza = skad + UP * 1.5
		if zwlok then
			-- pokonany strażnik pada (klip „upadek”) i zostaje na ziemi; kamera w tym czasie dojeżdża do ujęcia
			zwlok:pad(SC.upadek_straznika_s)
			czekaj(SC.upadek_straznika_s, function(a)
				zwlok:krok(a)
			end)
			-- uderzenie: obłok kurzu; klucz wyskakuje ze środka leżącego ciała
			iskry(kotwica(o.folder, ziemiaS + UP * 0.8), 28, Color3.fromRGB(196, 180, 146), 1.6, 12)
			zrodloKlucza = zwlok:srodek()
			kontener:SetAttribute("BramaKrainyZwlok", zwlok:opis())
			task.wait(0.2)
		else
			task.wait(0.6)
		end
		-- błysk w miejscu strażnika (leżącego), klucz wyskakuje w górę i wiruje
		iskry(kotwica(o.folder, zrodloKlucza), 30, kolor, 1.2, 10)
		-- Karol 18.12 (zadanie: rozpad ciała Strażnika): z wyskokiem klucza ciało rozsypuje się na klocki w obłoku kurzu
		-- i gaśnie, zanim kot ruszy po klucz — kot nie przechodzi przez zwłoki
		if zwlok then
			iskry(kotwica(o.folder, zrodloKlucza), 40, Color3.fromRGB(214, 200, 168), 2.2, 15)
			task.spawn(function()
				zwlok:rozpad(SC.rozpad_straznika_s or 1.1)
				kontener:SetAttribute("BramaKrainyZwlok", zwlok:opis())
			end)
		end
		S.dzwiek(Dk, "zlapanie")
		local gora = zrodloKlucza + UP * 5
		czekaj(0.4, function(a)
			klucz.ustawPunkt(CFrame.new(zrodloKlucza:Lerp(gora, S.wyjscie(a, 2))) * CFrame.Angles(0, a * math.pi * 3, 0))
		end)
		-- lot łukiem na ziemię przed kotem, kamera prowadzi klucz
		S.dzwiek(Dk, "rzut")
		local p0 = klucz.cf.Position
		czekaj(SC.lot_klucza_s, function(a)
			local poz = p0:Lerp(lad + UP * 0.6, a) + UP * (SC.wysokosc_lotu * 0.6 * math.sin(math.pi * a))
			klucz.ustawPunkt(CFrame.new(poz) * CFrame.Angles((1 - a) * math.pi * 4, 0, 0) * lezy.Rotation)
			k.ujecie(CFrame.lookAt(P - doKlucza * 6 + bok * 9.5 + UP * 6.5, poz:Lerp(P + UP * 1.5, 0.35)), 4, 56)
		end)
		-- odbicie od ziemi i błysk; klucz zostaje nad ziemią i wiruje, kot go zauważa
		S.dzwiek(Dk, "brzdek")
		iskry(kotwica(o.folder, lad + UP * 0.5), 14, kolor, 0.8, 6)
		czekaj(0.55, function(a)
			local h = math.abs(math.sin(a * math.pi * 2)) * (1 - a) * 1.4
			klucz.ustawPunkt(CFrame.new(lad + UP * (0.6 + h)) * CFrame.Angles(0, a * 2.5, 0) * lezy.Rotation)
		end)
		kl.poz, kl.t, kl.tryb = lad, 0, "lezy"
		local _, _, glowa = Kot.kotGracza()
		if glowa then
			S.dymek(Dk, glowa, Dk.teksty.klucz, NIEBIESKI, 2.0, 1.1, 2.6)
		end
		task.wait(0.45)

		-- 2. kot podchodzi do klucza i go podnosi (kamera płynnie na trzy czwarte z boku: kot i klucz w kadrze)
		etap("podnosi")
		local cel = P:Lerp(lad, 0.6) + UP * 1.0
		local poz = bezZaslony(cel, { P - doKlucza * 3 + bok * 8.5 + UP * 4.2, P - doKlucza * 3 - bok * 8.5 + UP * 4.2,
			P - doKlucza * 7 + UP * 5 }, wyklucz)
		k.ujecie(CFrame.lookAt(poz, cel), 2.4, 52)
		local stoj = lad - doKlucza * 1.5
		hum:MoveTo(Vector3.new(stoj.X, P.Y, stoj.Z))
		local tw = os.clock()
		while os.clock() - tw < 2.2 do
			local h = hrp.Position
			if Vector3.new(h.X - stoj.X, 0, h.Z - stoj.Z).Magnitude < 1.2 then
				break
			end
			RunService.Heartbeat:Wait()
		end
		hum:MoveTo(hrp.Position)
		local h0 = hrp.Position
		hrp.CFrame = CFrame.lookAt(h0, h0 + poziomo(lad - h0))
		ruch:graj("lapie", 0.1)
		task.wait(0.3) -- w klipie „lapie” przysiad i chwyt wypadają ok. 0,5 s
		kl.tryb = nil
		lotDoLapy(klucz, klucz.cf, 0.25, 1.0)
		kl.tryb = "lapa"
		S.dzwiek(Dk, "zlapanie")
		S.dzwiek(Dk, "brzdek")
		local _, lapa, glowaKota = Kot.kotGracza()
		if lapa then
			iskry(lapa, 16, Color3.fromRGB(255, 230, 130), 0.9, 7)
		end
		if glowaKota then
			S.dymek(Dk, glowaKota, cfg.klucz_tekst or Dk.teksty.klucz, NIEBIESKI, 2.0, 1.3, 2.8)
		end
		task.wait(1.1)

		-- 3. kot idzie z kluczem do bramy szybkim krokiem, kamera za nim; gdy marsz trwa za długo (gracz daleko od
		-- bramy) — w następnym kroku cięcie na kłódkę, kot już pod nią (jak w scenie króla)
		etap("marsz")
		ruch:oddaj()
		local stoi = b.dziurkaPoz + b.przod * SC.przed_klodka
		local doBramy = Vector3.new(stoi.X, hrp.Position.Y, stoi.Z)
		szybciej = true
		hum.WalkSpeed = math.max(predkosc, SC.marsz_predkosc)
		hum:MoveTo(doBramy)
		local tm = os.clock()
		local zaKotem = poziomo(doBramy - hrp.Position)
		local reszta = math.huge
		-- droga zastawiona (strażnik, filar) — kot tylko rusza w stronę bramy, zaraz cięcie pod kłódkę
		local wolna = drogaWolna(hrp.Position, doBramy, wyklucz)
		local limit = if wolna then SC.marsz_max_s else SC.marsz_zaslony_s
		local parKam = promien(wyklucz)
		-- przy zastawionej drodze kamera zostaje na ujęciu podniesienia (bez zasłony — wybrane wyżej), kot rusza w stronę
		-- bramy i zaraz cięcie pod kłódkę (próba 3.12: kamera za kotem i z boku wpadała w strażnika i filary)
		while os.clock() - tm < limit do
			local h = hrp.Position
			reszta = Vector3.new(h.X - doBramy.X, 0, h.Z - doBramy.Z).Magnitude
			if reszta > 2 then
				zaKotem = poziomo(doBramy - h) -- tuż przy celu kierunek by się kręcił — zostaje ostatni
			end
			if wolna then
				local ujecie = CFrame.lookAt(h - zaKotem * 9 + zaKotem:Cross(UP) * 3.5 + UP * 6, h + zaKotem * 6 + UP * 2.2)
				k.ujecie(przedPrzeszkoda(h + UP * 1.5, ujecie, parKam), 4, 55)
			end
			local v = hrp.AssemblyLinearVelocity
			if reszta < 1.5 or (os.clock() - tm > 0.6 and Vector3.new(v.X, 0, v.Z).Magnitude < 1 and reszta < 4) then
				break
			end
			RunService.Heartbeat:Wait()
		end
		kontener:SetAttribute("BramaKrainyMarsz", string.format("%s %.1f s, do bramy %.1f st",
			if limit < SC.marsz_max_s then "droga zastawiona" else "droga wolna", os.clock() - tm, reszta))
		hum.WalkSpeed = predkosc
		szybciej = false
		hum:MoveTo(hrp.Position)

		-- 4. skok i wbicie klucza w kłódkę (cięcie: z boku przedbramia na kłódkę)
		etap("skok")
		-- Karol 18.12 (zadanie: skok do kłódki): „podczas skoku do kłódki postać lekko się zapada pod ziemię” — b.ziemia
		-- to spód desek bramy (wkopanych w grunt), a wiszący kot był 1,9 studa pod dziurką bez względu na grunt. Grunt
		-- bierzemy promieniem pod kotem przed kłódką; środek kota nigdy niżej niż stoi na tym gruncie.
		local rG = workspace:Raycast(Vector3.new(stoi.X, b.dziurkaPoz.Y + 2, stoi.Z), -UP * 30, promien(wyklucz))
		local grunt = if rG and rG.Position.Y < b.dziurkaPoz.Y - 0.5 then rG.Position.Y else b.ziemia
		local yMin = grunt + hum.HipHeight + hrp.Size.Y / 2 + 0.05
		local function nadGruntem(p: Vector3): Vector3
			return if p.Y < yMin then Vector3.new(p.X, yMin, p.Z) else p
		end
		kontener:SetAttribute("BramaKrainyGrunt", string.format("grunt %.2f, spód desek %.2f, dziurka %.2f", grunt,
			b.ziemia, b.dziurkaPoz.Y))
		local y = math.max(yMin, if reszta > 4 then grunt + hum.HipHeight + hrp.Size.Y / 2 else hrp.Position.Y)
		local start = Vector3.new(stoi.X, y, stoi.Z)
		sprzatnijZwloki() -- kamera odchodzi od strażnika (cięcie pod kłódkę w tej samej klatce): leżącego już nie potrzeba
		hrp.CFrame = CFrame.lookAt(start, start + b.las)
		k.ujecie(CFrame.lookAt(b.dziurkaPoz + b.przod * 11.5 - b.bok * 6 + UP * 2.6, b.dziurkaPoz - UP * 0.4), nil, 55, true)
		ruch:graj("skok", 0.08)
		task.wait(0.2)
		S.dzwiek(Dk, "skok")
		hrp.Anchored = true
		local cz = klucz.czubek or -0.86
		local wbity = CFrame.fromMatrix(b.dziurkaPoz + b.las * 0.25 - b.przod * cz, UP, b.przod)
		local chwyt = wbity * Vector3.new(0, 0.55 * (Dk.modele.skala_klucza or 1), 0)
		local wPoz = nadGruntem(chwyt - UP * 1.9 + b.przod * 0.35) -- Karol 18.12: niska kłódka — kot nie wisi pod ziemią
		local wisi = CFrame.lookAt(wPoz, wPoz + b.las)
		local z0, kZ = hrp.CFrame, klucz.cf
		czekaj(0.38, function(a)
			local p = nadGruntem(z0.Position:Lerp(wisi.Position, S.wyjscie(a, 2)) + UP * (0.8 * math.sin(math.pi * a)))
			hrp.CFrame = CFrame.lookAt(p, p + b.las)
			if a > 0.55 then
				kl.tryb = nil
				klucz.ustawPunkt(kZ:Lerp(wbity, S.wyjscie((a - 0.55) / 0.45, 2)))
			else
				kZ = klucz.cf
			end
		end)
		kl.tryb = nil
		klucz.ustawPunkt(wbity)
		S.dzwiek(Dk, "wbicie")
		iskry(kotwica(o.folder, b.dziurkaPoz), 12, Color3.fromRGB(255, 240, 170), 0.8, 6)
		ruch:graj("wisi", 0.15)
		etap("wisi")
		-- kot dociąga łapę do główki klucza (pozy awatara i kota różnią się długością rąk)
		local doLapy = Vector3.zero
		czekaj(0.3, function()
			local _, l = Kot.kotGracza()
			if l then
				doLapy += (chwyt - l.Position) * 0.25
				local p = nadGruntem(wisi.Position + doLapy)
				hrp.CFrame = CFrame.lookAt(p, p + b.las)
			end
		end)
		local wzgl = CFrame.new(chwyt):ToObjectSpace(hrp.CFrame)

		-- 5. przekręcenie (kot przechyla się z kluczem), dymek OPEN!, kamera powoli bliżej
		etap("obrot")
		S.dzwiek(Dk, "przekrecenie")
		S.dzwiek(Dk, "metal")
		local kotw = kotwica(o.folder, b.srodek + b.przod * 1.5 + UP * 3.2)
		S.dymek(Dk, kotw, Dk.teksty.otwarte, Color3.fromHex(Dk.dymek.kolor), 0, 1.4, 4.4)
		k.ujecie(CFrame.lookAt(b.dziurkaPoz + b.przod * 9.5 - b.bok * 5 + UP * 2.2, b.dziurkaPoz - UP * 0.5), 1.0, 53)
		czekaj(SC.obrot_s, function(a)
			local e = S.wolno(a)
			klucz.ustawPunkt(wbity * CFrame.Angles(0, -math.rad(90) * e, 0))
			local cfO = CFrame.new(chwyt) * CFrame.fromAxisAngle(b.przod, -e * math.rad(25)) * wzgl
			hrp.CFrame = cfO + (nadGruntem(cfO.Position) - cfO.Position)
		end)
		task.wait(0.15)

		-- 6. kłódka pęka z akcentem krainy (żaba rechocze, wąż syczy…), kot spada, łańcuch i klucz opadają
		etap("pekniecie")
		zgasBlask()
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
		table.insert(spadaja, { klucz = true, cf0 = klucz.cf, v = b.przod * 3.5 + UP * 7.5, w = Vector3.new(1.4, 2.4, -1.6) })
		for i, p in o.ogniwa do
			table.insert(spadaja, { p = p, cf0 = p.CFrame, v = b.przod * (1 + i * 0.3) + UP * 2, w = Vector3.new(3, i, 2) })
		end
		S.dzwiek(Dk, "lancuchy")
		local ziemia = grunt + 0.3 -- Karol 18.12: kłódka, łańcuch i klucz spadają na grunt, nie na spód desek
		czekaj(1.1, function(a)
			local t = a * 1.1
			for _, s in spadaja do
				local p = s.cf0.Position + s.v * t - UP * (24 * t * t)
				if p.Y < ziemia then
					p = Vector3.new(p.X, ziemia, p.Z)
				end
				local cf = CFrame.new(p) * s.cf0.Rotation * CFrame.Angles(s.w.X * t, s.w.Y * t, s.w.Z * t)
				if s.klucz then
					klucz.ustawPunkt(cf)
				else
					s.p.CFrame = cf
				end
			end
		end)

		-- 7. skrzydła otwierają się na zawiasach, kamera najeżdża w przejście (w stronę krainy za bramą)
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
		warn("[BramyKrain] scenka: " .. tostring(blad))
	end
	petla:Disconnect()
	zgasBlask()
	sprzatnijZwloki() -- zapas: scenka przerwana błędem przed cięciem pod kłódkę
	pcall(function()
		ruch:oddaj()
		hrp.Anchored = false
		if szybciej then
			hum.WalkSpeed = predkosc
		end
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
		o.korpus, o.ogniwa = {}, {}
		klucz.usun()
		if o.klucz == klucz then
			o.klucz = nil
		end
	end)
	-- 8. przelot przez krainę za bramą — ciąg dalszy tej samej scenki (kamera zostaje na ujęciu przejścia, aż przejmie ją
	-- klient cutscenki); bez przelotu (już obejrzany, kraina bez mapy, brak pakietu) kamera wraca za gracza od razu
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
