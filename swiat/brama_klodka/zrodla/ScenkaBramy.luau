--[[
	ScenkaBramy — scenka pierwszego otwarcia Bramy Leśnej (ModuleScript; używa jej klient: KlientBramy i KrolBramy).
	Wszystko dzieje się po stronie klienta, więc każdy gracz widzi swój stan bramy: łańcuchy z kłódką to części tworzone
	lokalnie (folder BramaKlodkaZamek w Workspace — nie replikuje się), a skrzydła wrót to modele WrotaLewe / WrotaPrawa
	z mapy (swiat/miasteczko_bazar/budynki/brama_lesna.py), które klient obraca u siebie na zawiasach.

	Klucz, kłódka i ogniwa: modele z Blendera (swiat/postacie/klucze_bram.py → ReplicatedStorage/KluczeBram, D.modele),
	gdy ich nie ma — klocki jak 28.11 (żółta kłódka, szare ogniwa, złoty klucz).

	Interfejs:
		S.brama(D)                   → opis bramy z modelu w Workspace (ramka, skrzydła, zawiasy) albo nil
		S.ustawOtwarta(b, otwarta)   → skrzydła od razu w pozycji otwartej / zamkniętej
		S.zbudujZamek(D, b)          → łańcuchy, kłódka i kotwica podpowiedzi (lokalne części)
		S.usunZamek(zamek)
		S.klucz(D, rodzic)           → klucz: { ustaw(cf w układzie scenki), ustawPunkt(cf punktu modelu), usun() }
		S.pozaKlucza(b, zamek, odsuniecie, obrot) → CFrame klucza przy dziurce (układ scenki: −Z w głąb zamka)
		S.dzwiek(D, nazwa)           → dźwięk z D.dzwieki (biblioteka Robloxa / arkusz efektów gry; nic nie jest wgrywane)
		S.dymek(D, adornee, tekst, kolor, wysokosc, czas)   → komiksowy dymek (grafika Pawła DymekKomiks)
		S.odtworz(D, b, zamek, opcje) → cała scenka (czeka do końca): kamera kinowa, dymek OPEN!, klucz, pęknięcie kłódki,
		                               łańcuchy, wrota, powrót kamery. opcje: kontener (atrybut próby ScenaPauza),
		                               przed(), po() — np. wyłączenie i włączenie sterowania postacią;
		                               dalszy ciąg scenki króla (D.scena.kontynuacja): klucz (obiekt z S.klucz, już
		                               w kłódce), start (sekunda), bezPowrotu (kamera zostaje — pożegnanie króla),
		                               naObrot(a), naPekniecie() — haczyki dla kota wiszącego na kluczu.
	Jedna oś czasu (sekundy od początku, czasy w D.scena); wszystko liczone z jednego zegara, który haczyk próby
	(atrybut ScenaPauza na kontenerze) potrafi zatrzymać w podanej sekundzie — zrzuty z próby są wtedy powtarzalne.
	Tryb kinowy (Paweł 29.11, przez Telegram: „kamera… trochę ją oddali… tryb kinowy… dwa paski czarne”): czarne pasy
	(KotScenki.kino) i kadr odsunięty mnożnikami KINO od wartości w D.scena.kamera (dane.py — do przeniesienia tam przy
	następnej zmianie danych; w tej sesji generator danych nie mógł być uruchomiony).
]]
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local Kot = require(script.Parent:WaitForChild("KotScenki"))

local S = {}

-- kadr kinowy: kamera dalej od bramy niż w D.scena.kamera (odleglosc × 1.3, w bok × 1.15, wyżej o 0.8 st, cel niżej o 0.4 st)
local KINO = { odleglosc = 1.3, w_bok = 1.15, wysokosc = 0.8, cel_y = -0.4 }

local TUSZ = Color3.fromHex("2E2022")
local ZLOTO = Color3.fromHex("F2B030")
local METAL = Color3.fromRGB(96, 100, 116)
local METAL_J = Color3.fromRGB(150, 154, 170)
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")

-- część skrzydła → CFrame zamknięty (taki, jaki daje serwer; pierwszy odczyt). Zwykła tabela, NIE słaba: wpis zniknąłby, gdy
-- silnik zwolni owijkę Instancji, a ponowny odczyt wziąłby już obróconą część za zamkniętą (skrzydła dryfowałyby co jakiś czas)
local oryg = {}

------------------------------------------------------------------ pomocnicze
local function wolno(a)
	return -(math.cos(math.pi * a) - 1) / 2
end

local function wyjscie(a, p)
	return 1 - (1 - a) ^ (p or 3)
end

local function wejscie(a, p)
	return a ^ (p or 2)
end

local function powrot(a)
	local x = a - 1
	return 1 + 2.70158 * x * x * x + 1.70158 * x * x
end

local function pozioma(v)
	return Vector3.new(v.X, 0, v.Z).Unit
end

local function obrotWokol(punkt, kat)
	return CFrame.new(punkt) * CFrame.Angles(0, kat, 0) * CFrame.new(-punkt)
end

S.wolno, S.wyjscie, S.powrot = wolno, wyjscie, powrot

------------------------------------------------------------------ wczytanie zasobów przed scenką (15.12.2026, telefon)
-- Dźwięki, grafika dymka i modele kluczy ładowały się dopiero przy pierwszym użyciu w scence — na telefonie z wolniejszym
-- łączem dymek „OPEN!” albo „TAKE THIS KEY!” pojawiał się pusty, a pierwszy dźwięk spóźniał. S.wczytaj(D) raz na
-- zestaw danych w tle (ContentProvider:PreloadAsync) — wołane, gdy król albo kłódka stają przy bramie, czyli zanim
-- gracz do nich dojdzie. Atrybut kontenera WczytaneZasoby = liczba zasobów, WczytaneZasobyS = czas (do prób).
local ContentProvider = game:GetService("ContentProvider")
local wczytaneDane = setmetatable({}, { __mode = "k" })
function S.wczytaj(D, kontener: Instance?)
	if type(D) ~= "table" or wczytaneDane[D] then
		return
	end
	wczytaneDane[D] = true
	task.spawn(function()
		local lista, byly = {}, {}
		local function dodaj(id)
			if id and not byly[id] then
				byly[id] = true
				table.insert(lista, id)
			end
		end
		for _, w in D.dzwieki or {} do
			if type(w) == "table" and w.id then
				dodaj("rbxassetid://" .. string.format("%d", w.id))
			end
		end
		dodaj(D.dymek and D.dymek.obraz)
		local modele = ReplicatedStorage:FindFirstChild("KluczeBram")
		if modele then
			dodaj(modele)
		end
		local t0 = os.clock()
		pcall(function()
			ContentProvider:PreloadAsync(lista)
		end)
		if kontener then
			kontener:SetAttribute("WczytaneZasoby", #lista)
			kontener:SetAttribute("WczytaneZasobyS", math.floor((os.clock() - t0) * 100) / 100)
		end
	end)
end

------------------------------------------------------------------ dźwięki (D.dzwieki: id, odcinek arkusza, głośność, tempo)
function S.dzwiek(D, nazwa)
	local w = D.dzwieki and D.dzwieki[nazwa]
	if not w then
		return nil
	end
	local s = Instance.new("Sound")
	s.Name = "BramaDzwiek_" .. nazwa
	s.SoundId = "rbxassetid://" .. string.format("%d", w.id)
	s.Volume = w.glosnosc or 0.6
	s.PlaybackSpeed = w.tempo or 1
	local dl = 4
	if w.poczatek and w.koniec then
		s.PlaybackRegionsEnabled = true
		s.PlaybackRegion = NumberRange.new(w.poczatek, w.koniec)
		dl = (w.koniec - w.poczatek) / (w.tempo or 1) + 0.3
	end
	s.Parent = SoundService
	s:Play()
	task.delay(dl, function()
		s:Destroy()
	end)
	return s
end

------------------------------------------------------------------ komiksowy dymek nad postacią (wzór: dymek() z JajkoKoroweClient)
function S.dymek(D, adornee, tekst, kolor, wysokosc, czas, rozmiar)
	local gracz = Players.LocalPlayer
	local bb = Instance.new("BillboardGui")
	bb.Name = "BramaDymek"
	local h = rozmiar or 4.6
	bb.Size = UDim2.fromScale(h * D.dymek.proporcje, h)
	bb.StudsOffsetWorldSpace = Vector3.new(0, wysokosc, 0)
	bb.AlwaysOnTop = false -- narzędzie zrzutów pomija AlwaysOnTop; dymek stoi nad głową, nic go nie zasłania
	bb.LightInfluence = 0
	bb.ResetOnSpawn = false
	bb.Adornee = adornee
	local f = Instance.new("Frame")
	f.BackgroundTransparency = 1
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.5, 0.5)
	f.Size = UDim2.fromScale(1, 1)
	f.Rotation = -6
	f.Parent = bb
	local im = Instance.new("ImageLabel")
	im.BackgroundTransparency = 1
	im.Size = UDim2.fromScale(1, 1)
	im.Image = D.dymek.obraz
	im.ScaleType = Enum.ScaleType.Stretch
	im.Parent = f
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.Position = UDim2.fromScale(0.52, 0.43)
	t.Size = UDim2.fromScale(0.62, 0.32)
	t.Text = tekst
	t.TextScaled = true
	t.TextColor3 = kolor
	t.FontFace = FONT
	t.Parent = f
	local obrys = Instance.new("UIStroke")
	obrys.Thickness = 3
	obrys.Color = Color3.fromRGB(26, 20, 16)
	obrys.Parent = t
	local sk = Instance.new("UIScale")
	sk.Scale = 0.2
	sk.Parent = f
	bb.Parent = gracz and gracz:FindFirstChildOfClass("PlayerGui") or workspace
	S.dzwiek(D, "dymek")
	TweenService:Create(sk, TweenInfo.new(0.24, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	task.delay(czas, function()
		local tw = TweenService:Create(sk, TweenInfo.new(0.16, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Scale = 0 })
		tw:Play()
		tw.Completed:Wait()
		bb:Destroy()
	end)
	return bb
end

------------------------------------------------------------------ modele z Blendera (ReplicatedStorage/KluczeBram)
-- → kopia modelu w skali, jego siatka i Attachment „Punkt” (LookVector = lico, UpVector = góra) albo nil
function S.model(D, rodzaj, skala)
	local M = D.modele
	local k = M and ReplicatedStorage:FindFirstChild(M.kontener)
	local wzor = k and k:FindFirstChild(M[rodzaj])
	if not (wzor and wzor:IsA("Model")) then
		return nil
	end
	local m = wzor:Clone()
	if skala and math.abs(skala - 1) > 1e-3 then
		m:ScaleTo(skala)
	end
	local siatka = m:FindFirstChild("Siatka")
	local punkt = siatka and siatka:FindFirstChild("Punkt")
	if not (siatka and siatka:IsA("BasePart") and punkt and punkt:IsA("Attachment")) then
		m:Destroy()
		return nil
	end
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch = true, false, false, false
		end
	end
	return m, siatka, punkt
end

------------------------------------------------------------------ brama z modelu
-- części skrzydła z zapamiętanym CFrame zamkniętym (część, która pojawi się później — np. po wczytaniu okolicy — jest
-- u klienta w pozycji z serwera, czyli zamkniętej, więc pierwszy odczyt zawsze daje pozycję zamkniętą)
local function czesciSkrzydla(model)
	local lista = {}
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			if not oryg[d] then
				oryg[d] = d.CFrame
			end
			table.insert(lista, d)
		end
	end
	return lista
end

function S.brama(D)
	local M = D.model
	local mapa = workspace:FindFirstChild(M.mapa)
	local m = mapa and mapa:FindFirstChild(M.brama)
	local lewe = m and m:FindFirstChild(M.lewe)
	local prawe = m and m:FindFirstChild(M.prawe)
	local gl = lewe and lewe:FindFirstChild(M.skrzydlo)
	local gp = prawe and prawe:FindFirstChild(M.skrzydlo)
	if not (lewe and prawe and gl and gp and lewe:IsA("Model") and prawe:IsA("Model")) then
		return nil
	end
	czesciSkrzydla(lewe)
	czesciSkrzydla(prawe)
	local cl, cp = oryg[gl], oryg[gp] -- pozycje zamknięte, także gdy skrzydła są akurat otwarte
	-- „przód” bramy to strona miasteczka: przeciwna do kierunku patrzenia części skrzydła (−Z części = ku Lasowi)
	local las = pozioma(cl.LookVector)
	local przod = -las
	local gora = Vector3.new(0, 1, 0)
	local bok = gora:Cross(przod) -- prawa strona bramy patrząc od strony miasteczka
	local srodek = (cl.Position + cp.Position) / 2
	local ziemia = cl.Position.Y - gl.Size.Y / 2
	local ramka = CFrame.fromMatrix(Vector3.new(srodek.X, ziemia, srodek.Z), bok, gora, przod)
	-- zawias skrzydła: zewnętrzny brzeg jego głównej części (ku filarowi)
	local function zawias(c, g)
		local s = if (c.Position - srodek):Dot(bok) < 0 then -1 else 1
		return c.Position + bok * (s * g.Size.X / 2), s
	end
	local zl, sl = zawias(cl, gl)
	local zp, sp = zawias(cp, gp)
	-- kierunek obrotu: wolny koniec skrzydła ma pójść ku Lasowi
	local function znak(z, c)
		local u = pozioma(c.Position - z)
		local test = CFrame.Angles(0, math.rad(40), 0) * u
		return if test:Dot(las) > 0 then 1 else -1
	end
	return {
		model = m, lewe = lewe, prawe = prawe, ramka = ramka, las = las, przod = przod, bok = bok, srodek = srodek,
		ziemia = ziemia, zawiasL = zl, zawiasP = zp, znakL = znak(zl, cl), znakP = znak(zp, cp),
		stronaL = sl, stronaP = sp, kat = math.rad(D.scena.kat_otwarcia),
	}
end

local function obroc(model, zawias, kat)
	local R = obrotWokol(zawias, kat)
	for _, p in czesciSkrzydla(model) do
		local cel = R * oryg[p]
		if (p.Position - cel.Position).Magnitude > 0.01 or (p.CFrame.LookVector - cel.LookVector).Magnitude > 0.01 then
			p.CFrame = cel
		end
	end
end

-- alfa 0 = zamknięta, 1 = w pełni otwarta (skrzydła obrócone na zawiasach ku Lasowi); części obracane osobno
function S.ustawKat(b, alfa)
	obroc(b.lewe, b.zawiasL, b.znakL * b.kat * alfa)
	obroc(b.prawe, b.zawiasP, b.znakP * b.kat * alfa)
end

function S.ustawOtwarta(b, otwarta)
	S.ustawKat(b, if otwarta then 1 else 0)
end

------------------------------------------------------------------ łańcuchy i kłódka (części lokalne)
local function czesc(rodzic, nazwa, rozmiar, cf, kolor, material, ksztalt)
	local p = Instance.new("Part")
	p.Name = nazwa
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = true
	p.Size = rozmiar
	p.CFrame = cf
	p.Color = kolor
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if ksztalt then
		p.Shape = ksztalt
	end
	p.Parent = rodzic
	return p
end

function S.zbudujZamek(D, b)
	local R = b.ramka
	local M = D.modele or {}
	local folder = Instance.new("Folder")
	folder.Name = "BramaKlodkaZamek"
	local z = { folder = folder, ogniwa = {}, korpus = {}, kablak = {}, ramka = R }
	local K0 = R * CFrame.new(0, 6.2, 1.35)
	z.k0 = K0
	local kot = czesc(folder, "Kotwica", Vector3.new(1, 1, 1), K0, TUSZ)
	kot.Transparency = 1
	z.kotwica = kot
	z.dziurka = K0 * CFrame.new(0, -0.55, 0.58)
	-- ogniwo z Blendera (siatka i punkt — kopiowane na każde ogniwo) albo klocek
	local wzorO, siatkaO, punktO = S.model(D, "ogniwo", M.skala_ogniwa)
	-- dwa łańcuchy na krzyż przez oba skrzydła, krzyżują się w kłódce
	local nr = 0
	for _, w in { { -7.0, 1.4, 7.0, 11.2, 1.05 }, { -7.0, 11.2, 7.0, 1.4, 1.3 } } do
		local dx, dy = w[3] - w[1], w[4] - w[2]
		local n = math.floor(math.sqrt(dx * dx + dy * dy) / 1.1)
		local kat = math.atan2(-dx, dy)
		for i = 1, n do
			local f = (i - 0.5) / n
			nr += 1
			local py = w[2] + dy * f
			local cf = R * CFrame.new(w[1] + dx * f, py, w[5]) * CFrame.Angles(0, 0, kat)
			if nr % 2 == 0 then
				cf = cf * CFrame.Angles(0, math.pi / 2, 0)
			end
			local p
			if siatkaO then
				p = siatkaO:Clone()
				p.Name = "Ogniwo"
				for _, d in p:GetChildren() do
					if d:IsA("Attachment") then
						d:Destroy()
					end
				end
				p.CFrame = cf * punktO.CFrame:Inverse()
				p.Parent = folder
			else
				p = czesc(folder, "Ogniwo", Vector3.new(0.6, 1.05, 0.32), cf, METAL, Enum.Material.Metal)
			end
			table.insert(z.ogniwa, { part = p, cf0 = p.CFrame, y = py })
		end
	end
	if wzorO then
		wzorO:Destroy()
	end
	-- kłódka: model z Blendera (punkt = dziurka na przedniej ściance, lico ku miasteczku) albo klocki z kabłąkiem
	local mK, siatkaK, punktK = S.model(D, "klodka", M.skala_klodki)
	if mK then
		local p0 = z.dziurka.Position
		local cfP = CFrame.lookAt(p0, p0 + b.przod)
		siatkaK.Name = "Kłódka"
		siatkaK.CFrame = cfP * punktK.CFrame:Inverse()
		siatkaK.Parent = folder
		table.insert(z.korpus, { part = siatkaK, rel = K0:ToObjectSpace(siatkaK.CFrame) })
		mK:Destroy()
		z.zModelu = true
	else
		local function doKorpusu(nazwa, rozmiar, rel, kolor, material)
			local p = czesc(folder, nazwa, rozmiar, K0 * rel, kolor, material)
			table.insert(z.korpus, { part = p, rel = rel })
		end
		doKorpusu("Kłódka kontur", Vector3.new(2.7, 2.3, 0.8), CFrame.new(0, -0.6, -0.05), TUSZ)
		doKorpusu("Kłódka", Vector3.new(2.4, 2.0, 1.0), CFrame.new(0, -0.6, 0), ZLOTO)
		doKorpusu("Kłódka dziurka", Vector3.new(0.5, 0.5, 0.12), CFrame.new(0, -0.5, 0.52), TUSZ)
		doKorpusu("Kłódka dziurka", Vector3.new(0.2, 0.8, 0.12), CFrame.new(0, -0.85, 0.52), TUSZ)
		local function doKabaka(rozmiar, rel)
			local p = czesc(folder, "Kłódka kabłąk", rozmiar, K0 * rel, METAL_J, Enum.Material.Metal)
			table.insert(z.kablak, { part = p, rel = rel })
		end
		doKabaka(Vector3.new(0.45, 1.5, 0.45), CFrame.new(-0.8, 0.75, 0))
		doKabaka(Vector3.new(0.45, 1.0, 0.45), CFrame.new(0.8, 0.5, 0))
		doKabaka(Vector3.new(2.05, 0.45, 0.45), CFrame.new(0, 1.45, 0))
	end
	folder.Parent = workspace
	return z
end

function S.usunZamek(z)
	if z and z.folder then
		z.folder:Destroy()
	end
end

------------------------------------------------------------------ dymek OPEN! (wzór: dymek() z JajkoKoroweClient — ta sama grafika Pawła)
local function zrobDymek(D, b)
	local kotwica = Instance.new("Part")
	kotwica.Name = "BramaDymekKotwica"
	kotwica.Anchored = true
	kotwica.CanCollide = false
	kotwica.CanQuery = false
	kotwica.CanTouch = false
	kotwica.Transparency = 1
	kotwica.Size = Vector3.new(0.5, 0.5, 0.5)
	kotwica.CFrame = b.ramka * CFrame.new(2.6, 10.3, 3.0)
	kotwica.Parent = workspace
	local bg = Instance.new("BillboardGui")
	bg.Name = "Dymek"
	bg.Adornee = kotwica
	bg.AlwaysOnTop = false -- dymek stoi przed wrotami (z = 3), nic go nie zasłania; narzędzie zrzutów pomija AlwaysOnTop
	bg.LightInfluence = 0
	bg.ResetOnSpawn = false
	bg.Size = UDim2.fromScale(6.4 * D.dymek.proporcje, 6.4)
	bg.Parent = kotwica
	local f = Instance.new("Frame")
	f.Name = "Dymek"
	f.BackgroundTransparency = 1
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.5, 0.5)
	f.Size = UDim2.fromScale(1, 1)
	f.Rotation = -7
	f.Parent = bg
	local im = Instance.new("ImageLabel")
	im.BackgroundTransparency = 1
	im.Size = UDim2.fromScale(1, 1)
	im.Image = D.dymek.obraz
	im.ScaleType = Enum.ScaleType.Stretch
	im.Parent = f
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.AnchorPoint = Vector2.new(0.5, 0.5)
	t.Position = UDim2.fromScale(0.52, 0.43) -- środek „brzucha” dymka (ogonek jest w lewym dolnym rogu)
	t.Size = UDim2.fromScale(0.5, 0.3)
	t.Text = D.teksty.dymek
	t.TextScaled = true
	t.TextColor3 = Color3.fromHex(D.dymek.kolor)
	t.FontFace = FONT
	t.Parent = f
	local obrys = Instance.new("UIStroke")
	obrys.Thickness = 3
	obrys.Color = Color3.fromRGB(26, 20, 16)
	obrys.Parent = t
	local sk = Instance.new("UIScale")
	sk.Scale = 0
	sk.Parent = f
	return kotwica, sk
end

------------------------------------------------------------------ klucz
local function zrobKlucz(folder)
	local czesci = {}
	local function dodaj(nazwa, rozmiar, rel, kolor, ksztalt)
		local p = czesc(folder, nazwa, rozmiar, CFrame.new(), kolor, Enum.Material.SmoothPlastic, ksztalt)
		table.insert(czesci, { part = p, rel = rel })
	end
	-- trzon wzdłuż −Z (to w tę stronę klucz wchodzi w zamek), uszko z tyłu
	dodaj("Klucz uszko", Vector3.new(0.3, 1.3, 1.3), CFrame.new(0, 0, 1.45), ZLOTO, Enum.PartType.Cylinder)
	dodaj("Klucz uszko dziura", Vector3.new(0.34, 0.6, 0.6), CFrame.new(0, 0, 1.45), TUSZ, Enum.PartType.Cylinder)
	dodaj("Klucz trzon", Vector3.new(0.28, 0.28, 2.6), CFrame.new(0, 0, -0.4), ZLOTO)
	dodaj("Klucz ząb", Vector3.new(0.28, 0.5, 0.3), CFrame.new(0, -0.34, -1.3), ZLOTO)
	dodaj("Klucz ząb", Vector3.new(0.28, 0.5, 0.3), CFrame.new(0, -0.34, -0.8), ZLOTO)
	return czesci
end

local function ustawGrupe(czesci, cf)
	for _, c in czesci do
		c.part.CFrame = cf * c.rel
	end
end

local OSTRZE = 1.7 -- układ scenki: odległość czubka klucza od początku jego układu (−Z = w głąb zamka)

-- klucz: model z Blendera (punkt = środek chwytu, góra = główka, czubek CzubekKlucza w dół) albo klocki z 28.11.
-- ustaw(cf) — układ scenki (−Z w głąb zamka, góra = ku górze zębów… jak klocki), ustawPunkt(cf) — punkt modelu.
function S.klucz(D, rodzic)
	local M = D.modele or {}
	local k = { czesci = {} }
	local m, siatka, punkt = S.model(D, "klucz", M.skala_klucza)
	local cz = -0.9
	if m then
		k.model, k.siatka, k.punkt = m, siatka, punkt
		cz = (m:GetAttribute("CzubekKlucza") or -1.05) * (M.skala_klucza or 1)
		m.Name = "BramaKlucz"
		m.Parent = rodzic
	else
		k.czesci = zrobKlucz(rodzic)
	end
	-- punkt modelu w układzie scenki: główka na zewnątrz (+Z), czubek w głąb (−Z) na OSTRZE, zęby w dół (−Y)
	k.rel = CFrame.fromMatrix(Vector3.new(0, 0, -OSTRZE - cz), Vector3.yAxis, Vector3.zAxis)
	k.czubek = cz
	function k.ustawPunkt(cf)
		k.cf = cf
		if k.model then
			k.siatka.CFrame = cf * k.punkt.CFrame:Inverse()
		else
			ustawGrupe(k.czesci, cf * k.rel:Inverse())
		end
	end
	function k.ustaw(cfScenki)
		k.ustawPunkt(cfScenki * k.rel)
	end
	function k.usun()
		if k.model then
			k.model:Destroy()
		end
		for _, c in k.czesci do
			c.part:Destroy()
		end
		k.czesci = {}
	end
	return k
end

-- klucz przy dziurce w układzie scenki: odsuniecie > 0 — przed kłódką, < 0 — wsunięty; obrot w radianach
function S.pozaKlucza(b, zamek, odsuniecie, obrot)
	local p = zamek.dziurka.Position + b.przod * (OSTRZE + odsuniecie)
	return CFrame.lookAt(p, p + b.las) * CFrame.Angles(0, 0, obrot or 0)
end

------------------------------------------------------------------ fizyka „na niby” (kłódka, kabłąk, iskry)
local function balistyka(poz, v, w)
	return { poz = poz, v = v, w = w, rot = CFrame.new(), odbicia = 0 }
end

local function krokBalistyki(bl, dt, ziemia, polowa)
	if dt <= 0 then
		return
	end
	bl.v = bl.v - Vector3.new(0, 48 * dt, 0)
	bl.poz = bl.poz + bl.v * dt
	if bl.poz.Y <= ziemia + polowa and bl.v.Y < 0 then
		bl.poz = Vector3.new(bl.poz.X, ziemia + polowa, bl.poz.Z)
		if bl.odbicia < 2 and bl.v.Y < -7 then
			bl.v = Vector3.new(bl.v.X * 0.5, -bl.v.Y * 0.3, bl.v.Z * 0.5)
			bl.w = bl.w * 0.5
		else
			bl.v = Vector3.new(0, 0, 0)
			bl.w = Vector3.new(0, 0, 0)
		end
		bl.odbicia += 1
	end
	bl.rot = bl.rot * CFrame.Angles(bl.w.X * dt, bl.w.Y * dt, bl.w.Z * dt)
end

local function cfBalistyki(bl)
	return CFrame.new(bl.poz) * bl.rot
end

------------------------------------------------------------------ scenka
function S.odtworz(D, b, zamek, opcje)
	opcje = opcje or {}
	local SC = D.scena
	local KT = SC.kontynuacja
	local R = b.ramka
	local kam = workspace.CurrentCamera
	local kont = opcje.kontener
	local folder = zamek.folder
	local ziemia = b.ziemia
	local stare = { typ = kam.CameraType, cf = kam.CFrame, fov = kam.FieldOfView }
	local start = opcje.start or 0
	local dalej = start > 0 -- dalszy ciąg scenki króla: klucz już w kłódce
	-- przelot przez krainę za bramą zaraz po otwarciu (1.12.2026, Karol 30.11: jedna sekwencja): scenka kończy się bez
	-- powrotu kamery, a kamerę za gracza oddaje przelot (KotScenki.przelot); bez przelotu — powrót jak dotąd
	local zPrzelotem = opcje.przelot ~= nil and not opcje.bezPowrotu and Kot.przelotDostepny(opcje.przelot)
	local koniec = if type(opcje.koniec) == "number" then opcje.koniec -- krótka scenka w poradniku (2.01.2027)
		elseif opcje.bezPowrotu or zPrzelotem then KT.koniec else SC.koniec

	if opcje.przed then
		opcje.przed()
	end
	kam.CameraType = Enum.CameraType.Scriptable
	-- czarne pasy: w samodzielnej scence (podpowiedź „Unlock”) tutaj; w dalszym ciągu scenki króla pasy ma już KrolBramy
	local kino = if (not dalej and opcje.kino ~= false) then Kot.kino() else nil
	-- kąt ujęć dopasowany do proporcji ekranu (15.12.2026): na węższym niż 16:9 szerszy, brama i kłódka zostają w kadrze
	local fovUjecia = Kot.katUjecia(SC.kamera.fov, kino)

	-- ujęcia: K1 przed bramą z boku (z dala od kuźni po prawej), K2 — najazd na otwierające się wrota; kadr kinowy (KINO)
	local KM = SC.kamera
	local odl, wBok, wys = KM.odleglosc * KINO.odleglosc, KM.w_bok * KINO.w_bok, KM.wysokosc + KINO.wysokosc
	local cel1 = R * Vector3.new(0, KM.cel_y + KINO.cel_y, 0.6) -- dymek OPEN! (do y ≈ 14) mieści się w kadrze nad górnym pasem
	local k1poz = R * Vector3.new(-wBok, 6.2 + wys, odl)
	local K1 = CFrame.lookAt(k1poz, cel1)
	local k2poz = R * Vector3.new(-wBok * 0.45, 6.4 + wys * 0.6, odl * 0.62)
	local K2 = CFrame.lookAt(k2poz, R * Vector3.new(0, 5.2, -3.5))

	-- ruchome elementy
	local dymekKotwica, dymekSkala = nil, nil
	local klucz = opcje.klucz or S.klucz(D, folder)
	local kluczCf = if dalej then S.pozaKlucza(b, zamek, -0.3, 0) else nil
	local kluczPrzy = nil -- gdy klucz tkwi w kłódce: pozycja względem korpusu
	local kablak, korpus = nil, nil
	local iskry = {}
	local tracki = {}

	local function track(t0, t1, fn)
		table.insert(tracki, { t0 = t0, t1 = t1, fn = fn, zrobione = dalej and t1 < start, ost = nil })
	end
	local function raz(t0, fn) -- jednorazowe zdarzenie (dźwięk) w danej sekundzie
		track(t0, t0, function()
			fn()
		end)
	end

	local rnd = Random.new(7)
	local pS = nil

	-- 1. najazd kamery z widoku gracza na bramę (w dalszym ciągu: krótki dojazd z ujęcia skoku)
	if dalej then
		track(start, start + KT.kamera_s, function(a)
			local e = wolno(a)
			kam.CFrame = stare.cf:Lerp(K1, e)
			kam.FieldOfView = stare.fov + (fovUjecia - stare.fov) * e
		end)
	else
		track(SC.dojazd[1], SC.dojazd[2], function(a)
			local e = wolno(a)
			kam.CFrame = stare.cf:Lerp(K1, e)
			kam.FieldOfView = stare.fov + (fovUjecia - stare.fov) * e
		end)
	end

	-- 2. dymek OPEN! nad kłódką
	local okno = if dalej then KT.dymek else SC.dymek
	track(okno[1], okno[2], function(a)
		if not dymekKotwica then
			dymekKotwica, dymekSkala = zrobDymek(D, b)
			S.dzwiek(D, "dymek")
		end
		local s = 1
		if a < 0.14 then
			s = powrot(a / 0.14)
		elseif a > 0.86 then
			s = 1 - (a - 0.86) / 0.14
		end
		dymekSkala.Scale = math.max(s, 0)
		dymekKotwica.CFrame = R * CFrame.new(2.6, 10.3 + math.sin(a * 6) * 0.12, 3.0)
	end)

	-- 3. klucz leci w dziurkę (z lewego dolnego rogu kadru), wsuwa się i obraca
	if not dalej then
		raz(SC.klucz_lot[1], function()
			S.dzwiek(D, "rzut")
		end)
		track(SC.klucz_lot[1], SC.klucz_lot[2], function(a)
		if not pS then
			pS = kam.CFrame * Vector3.new(-3.4, -2.6, -5)
		end
		local e = wolno(a)
		local cel = S.pozaKlucza(b, zamek, 0.6, 0)
		local p0 = pS
		local p2 = cel.Position
		local ster = (p0 + p2) / 2 + Vector3.new(0, 4.5, 0)
		local x = (1 - e)
		local poz = p0 * (x * x) + ster * (2 * x * e) + p2 * (e * e)
		local rot = CFrame.Angles(x * 2.2, x * -1.4, x * math.pi * 5)
		kluczCf = CFrame.new(poz) * (cel - cel.Position) * rot
		klucz.ustaw(kluczCf)
		end)
		track(SC.klucz_wsunieciu[1], SC.klucz_wsunieciu[2], function(a)
			kluczCf = S.pozaKlucza(b, zamek, 0.6 - 0.9 * wolno(a), 0)
			klucz.ustaw(kluczCf)
			if a >= 1 then
				S.dzwiek(D, "wbicie")
			end
		end)
	end
	raz(SC.klucz_obrot[1], function()
		S.dzwiek(D, "przekrecenie")
	end)
	track(SC.klucz_obrot[1], SC.klucz_obrot[2], function(a)
		kluczCf = S.pozaKlucza(b, zamek, -0.3, math.rad(90) * wolno(a))
		klucz.ustaw(kluczCf)
		if opcje.naObrot then
			opcje.naObrot(wolno(a), klucz)
		end
	end)

	-- 4. kłódka pęka: kabłąk wystrzeliwuje w górę, korpus z kluczem spada i odbija się od ziemi, iskry
	local function pekniecie()
		S.dzwiek(D, "pekniecie")
		S.dzwiek(D, "metal")
		kluczPrzy = zamek.k0:ToObjectSpace(kluczCf or S.pozaKlucza(b, zamek, -0.3, math.rad(90)))
		kablak = { bl = balistyka(zamek.k0.Position + Vector3.new(0, 1.0, 0.0), b.przod * 4 + b.bok * 2.5 + Vector3.new(0, 15, 0), Vector3.new(7, 3, 9)) }
		kablak.bl.rot = zamek.k0 - zamek.k0.Position
		korpus = { bl = balistyka(zamek.k0.Position, b.przod * 3.2 - b.bok * 1.2 + Vector3.new(0, 6, 0), Vector3.new(1.5, 1, -3.2)) }
		korpus.bl.rot = zamek.k0 - zamek.k0.Position
		-- 16.12.2026 (telefon): na małym ekranie mniej iskier (Kot.ileCzastek); losowania jak dotąd, żeby reszta scenki
		-- (zrzuty prób) wyglądała tak samo
		local ileIskier = if Kot.ileCzastek then Kot.ileCzastek(22) else 22
		for i = 1, 22 do
			local kier = (b.przod * rnd:NextNumber(0.2, 1.2) + b.bok * rnd:NextNumber(-1, 1) + Vector3.new(0, rnd:NextNumber(0.2, 1.4), 0)).Unit
			local v = kier * rnd:NextNumber(7, 14)
			if i <= ileIskier then
				local p = czesc(folder, "Iskra", Vector3.new(0.3, 0.3, 0.3), CFrame.new(zamek.dziurka.Position),
					if i % 2 == 0 then Color3.fromRGB(255, 244, 190) else ZLOTO, Enum.Material.Neon)
				table.insert(iskry, { part = p, bl = balistyka(zamek.dziurka.Position, v, Vector3.new(0, 0, 0)) })
			end
		end
		if opcje.naPekniecie then
			task.spawn(opcje.naPekniecie)
		end
	end
	track(SC.pekniecie, SC.pekniecie + 2.2, function(a, dt)
		if not korpus then
			pekniecie()
		end
		krokBalistyki(kablak.bl, dt, ziemia, 0.3)
		krokBalistyki(korpus.bl, dt, ziemia, 1.15)
		local cfk = cfBalistyki(korpus.bl)
		for _, c in zamek.kablak do
			c.part.CFrame = cfBalistyki(kablak.bl) * c.rel
		end
		for _, c in zamek.korpus do
			c.part.CFrame = cfk * c.rel
		end
		klucz.ustaw(cfk * kluczPrzy)
		for _, i in iskry do
			krokBalistyki(i.bl, dt, ziemia, 0.15)
			i.part.CFrame = CFrame.new(i.bl.poz)
			local s = math.max(1 - a * 1.6, 0.02)
			i.part.Size = Vector3.new(0.3, 0.3, 0.3) * s
		end
		if a >= 1 then
			for _, i in iskry do
				i.part:Destroy()
			end
			iskry = {}
		end
	end)

	-- 5. łańcuchy zsuwają się z wrót i opadają na ziemię (górne pierwsze), z odbiciem
	local cele = {}
	for i, o in zamek.ogniwa do
		local rnd2 = Random.new(100 + i)
		local cel = R * CFrame.new(rnd2:NextNumber(-6.2, 6.2), 0.3, rnd2:NextNumber(1.6, 5.2)) * CFrame.Angles(0, rnd2:NextNumber(0, math.pi), 0)
			* CFrame.Angles(math.pi / 2 + rnd2:NextNumber(-0.25, 0.25), rnd2:NextNumber(-0.4, 0.4), 0)
		cele[i] = { cel = cel, start = (1 - (o.y - 1.4) / 9.8) * 0.9, czas = rnd2:NextNumber(0.55, 0.8) }
	end
	raz(SC.lancuchy[1], function()
		S.dzwiek(D, "lancuchy")
	end)
	track(SC.lancuchy[1], SC.lancuchy[2] + 1.2, function(a, dt, t)
		for i, o in zamek.ogniwa do
			local c = cele[i]
			local p = (t - SC.lancuchy[1] - c.start) / c.czas
			if p > 0 then
				local pe = math.min(p, 1)
				local zjazd = wejscie(pe, 2.3)
				local cf = o.cf0:Lerp(c.cel, wyjscie(pe, 1.6))
				local poz = cf.Position
				-- spadek: wysokość z liniowej na kwadratową (przyspiesza), lekki poślizg po wrotach na początku
				local y = o.cf0.Position.Y + (c.cel.Position.Y - o.cf0.Position.Y) * zjazd
				local odbicie = 0
				if p > 1 then
					local q = math.min((p - 1) / 0.35, 1)
					odbicie = math.sin(math.pi * q) * 0.4 * (1 - q)
				end
				o.part.CFrame = (cf - poz) + Vector3.new(poz.X, y + odbicie, poz.Z)
			end
		end
	end)

	-- 5b. Karol 16.12 (D-292): „Animacja kłódki do poprawy. Powinna znikać” — łańcuchy, kłódka i klucz nie leżą
	-- na ziemi do końca przelotu: chwilę po upadku zapadają się w ziemię, maleją i rozpływają w obłoczkach kurzu
	-- (przedtem znikały naraz 4 s po przelocie, a w kadrze pożegnania króla leżały na trawie)
	local ZN = SC.znikanie or { 7.6, 8.5 }
	local znikajace, obloczki = nil, {}
	track(ZN[1], ZN[2], function(a)
		if not znikajace then
			znikajace = {}
			local function dodajCzesc(p)
				if p:IsA("BasePart") and p.Transparency < 1 then
					table.insert(znikajace, { part = p, cf = p.CFrame, size = p.Size, t0 = p.Transparency })
				end
			end
			for _, p in zamek.folder:GetDescendants() do
				dodajCzesc(p)
			end
			if klucz.model then
				for _, p in klucz.model:GetDescendants() do
					dodajCzesc(p)
				end
			end
			for _, c in klucz.czesci do
				dodajCzesc(c.part)
			end
			-- obłoczki kurzu nad miejscami, gdzie leżą łańcuchy (co kilka ogniw, na telefonie mniej)
			local ile = if Kot.ileCzastek then Kot.ileCzastek(8) else 8
			local krok = math.max(1, math.floor(#zamek.ogniwa / math.max(1, ile)))
			for i = 1, #zamek.ogniwa, krok do
				local poz = zamek.ogniwa[i].part.Position
				local p = czesc(folder, "Kurz", Vector3.new(0.8, 0.8, 0.8), CFrame.new(poz + Vector3.new(0, 0.3, 0)),
					Color3.fromRGB(244, 236, 214), Enum.Material.SmoothPlastic, Enum.PartType.Ball)
				p.CastShadow = false
				p.Transparency = 0.35
				table.insert(obloczki, { part = p, poz = poz, opoz = (i % 3) * 0.08 })
			end
		end
		local e = a * a * (3 - 2 * a)
		for _, z in znikajace do
			if z.part.Parent then
				z.part.Transparency = z.t0 + (1 - z.t0) * e
				z.part.Size = z.size * (1 - 0.65 * e)
				z.part.CFrame = z.cf - Vector3.new(0, 0.45 * e, 0)
			end
		end
		for _, o in obloczki do
			local q = math.clamp((a - o.opoz) / (1 - o.opoz), 0, 1)
			local s = 0.8 + 2.6 * (1 - (1 - q) * (1 - q))
			o.part.Size = Vector3.new(s, s * 0.7, s)
			o.part.CFrame = CFrame.new(o.poz + Vector3.new(0, 0.3 + 0.9 * q, 0))
			o.part.Transparency = 0.35 + 0.65 * q
		end
		if a >= 1 then
			for _, z in znikajace do
				z.part.Transparency = 1
			end
			for _, o in obloczki do
				o.part:Destroy()
			end
			obloczki = {}
		end
	end)

	-- 6. wrota otwierają się do środka; kamera zbliża się do przejścia
	raz(SC.wrota[1], function()
		S.dzwiek(D, "wrota")
		S.dzwiek(D, "fanfara")
	end)
	track(SC.wrota[1], SC.wrota[2], function(a)
		S.ustawKat(b, wolno(a))
	end)
	track(SC.najazd[1], SC.najazd[2], function(a)
		kam.CFrame = K1:Lerp(K2, wolno(a))
	end)

	-- 7. kamera wraca do gracza (bez powrotu: kamera zostaje — dalej gra pożegnanie króla); pasy znikają z powrotem kamery
	if not opcje.bezPowrotu and not zPrzelotem then
		raz(SC.powrot[1], function()
			Kot.kinoKoniec(kino)
			kino = nil
		end)
		track(SC.powrot[1], SC.powrot[2], function(a)
			local e = wolno(a)
			kam.CFrame = K2:Lerp(stare.cf, e)
			kam.FieldOfView = fovUjecia + (stare.fov - fovUjecia) * e
		end)
	end

	-- zegar sceny
	local ok, blad = pcall(function()
		local t = start
		local atr = D.scena_test.atrybut_pauzy
		while t < koniec do
			-- 15.12.2026: SKIP scenki króla w czasie otwierania wrót — koniec od razu (sprzątanie niżej otwiera wrota)
			if opcje.przerwij and opcje.przerwij() then
				break
			end
			local dt = RunService.Heartbeat:Wait()
			local nt = t + dt
			local pauza = if kont then kont:GetAttribute(atr) else nil
			if type(pauza) == "number" then
				if t >= pauza then
					nt = t
				elseif nt > pauza then
					nt = pauza
				end
			end
			for _, tr in tracki do
				if not tr.zrobione and nt >= tr.t0 then
					local a = 1
					if tr.t1 > tr.t0 then
						a = math.clamp((nt - tr.t0) / (tr.t1 - tr.t0), 0, 1)
					end
					tr.fn(a, if tr.ost then nt - tr.ost else 0, nt)
					tr.ost = nt
					if nt >= tr.t1 then
						tr.zrobione = true
					end
				end
			end
			t = nt
			if kont then
				kont:SetAttribute("ScenaCzas", math.floor(t * 100) / 100)
			end
		end
	end)
	if not ok then
		warn("[BramaKlodka] scenka przerwana: " .. tostring(blad))
	end

	-- sprzątanie: wrota otwarte na stałe, kamera i sterowanie wracają, klucz i dymek znikają, szczątki zostają chwilę
	S.ustawKat(b, 1)
	b.alfa = 1
	local poPrzelocie = zPrzelotem and ok and Kot.przelot(opcje.przelot)
	Kot.kinoKoniec(kino) -- (gdy scenka urwała się przed powrotem kamery)
	if not opcje.bezPowrotu then
		if not poPrzelocie then
			kam.CFrame = stare.cf
		end
		kam.FieldOfView = stare.fov
		-- gdy scenka ruszyła w czasie innej (np. scena króla trzymała Scriptable), nie zostawiamy zamrożonej kamery
		-- (przegląd 30.11.2026): Scriptable wraca jako Custom, jak w innych pakietach
		kam.CameraType = if stare.typ == Enum.CameraType.Scriptable then Enum.CameraType.Custom else stare.typ
	end
	if dymekKotwica then
		dymekKotwica:Destroy()
	end
	klucz.usun()
	for _, i in iskry do
		i.part:Destroy()
	end
	if kont then
		kont:SetAttribute("ScenaCzas", nil)
	end
	if opcje.po then
		opcje.po()
	end
	task.delay(SC.sprzatanie_po_s, function()
		S.usunZamek(zamek)
	end)
	return ok
end

return S
