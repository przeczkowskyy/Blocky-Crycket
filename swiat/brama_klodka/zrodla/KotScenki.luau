--[[
	KotScenki — kot gracza w scenkach bram (ModuleScript; używają go KrolBramy i scenki bram krain).
	Kot to model kota ras Pawła (Workspace/KotyRasSwiatLokalne/<gracz>, KotRasySwiatClient).
	Ruch łap (od 10.12.2026, blokada B4): klipy to klatki kluczowe w tym module; pozę liczy moduł i wpisuje ją prosto
	w stawy KOTA (Motor6D.Transform) po symulacji — po klipach ruchu kota i po poprawkach KotRasySwiatClient, więc
	gest przenika się z tym, co kot akurat robi (spoczynek, chód, lot). Działa tak samo w Studio i w opublikowanej
	grze. Dawna droga (sekwencje klatek rejestrowane w Studio na awatarze, kot powtarzał pozę awatara) działała
	tylko w Studio, a przy nowych stawach awatara (AnimationConstraint) Animator kasuje pozy wpisane z zewnątrz.
	Gracz bez kota (bez rasy albo klasy) gestów nie ma — widać zwykły awatar.

		Kot.kotGracza() → model kota (albo nil), prawa łapa (BasePart), głowa
		Kot.ruch(kontener) → r; r:graj(nazwa, przejscie), r:oddaj() (gest wygasa, kot wraca do swojego ruchu);
		klipy: lapie, skok, wisi, machanie; Kot.pozaKlipu(nazwa, t) → { część = CFrame } (poza klipu w chwili t)
		Kot.W_PIESCI — klucz w pięści względem części łapy (główka wzdłuż −Z, lico wzdłuż −Y)
		Kot.kino() → k; Kot.kinoKoniec(k) — tryb kinowy: dwa czarne pasy u góry i u dołu ekranu (jak przy otwieraniu
		jajka, Paweł 29.11: „taki tryb kinowy… dwa paski czarne”); nazwa GUI zaczyna się od „Brama”, więc schowajGui go nie chowa;
		pasy w k.gui (cały ekran, także pod wcięciem), napisy scenek w k.napisy (obszar bezpieczny) — 15.12.2026
		Kot.katUjecia(fov, k) → kąt kamery scenki dopasowany do proporcji ekranu (ujęcia ustawione pod 16:9)
		Kot.skalaCzastek(), Kot.ileCzastek(n), Kot.rozmiarCzastek() → mniej i mniejsze iskry na telefonie (16.12.2026)
		Kot.przelotDostepny(kraina), Kot.przelot(kraina) → przelot kamery przez krainę za bramą jako ciąg dalszy scenki
		bramy (1.12.2026, Karol 30.11: otwarcie i przelot to jedna sekwencja; przelot gra pakiet swiat/cutscenka_biomu)
]]
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local CAS = game:GetService("ContextActionService")
local TweenService = game:GetService("TweenService")

local Kot = {}
local gracz = Players.LocalPlayer
Kot.W_PIESCI = CFrame.new(0, -0.05, 0) * CFrame.Angles(-math.pi / 2, 0, 0)
Kot.PASEK = 0.09 -- wysokość jednego pasa (ułamek ekranu) — ta sama co w scence jajka (JajkoKoroweClient)

------------------------------------------------------------------ tryb kinowy: czarne pasy
-- na czas scenek kinowych bez podpowiedzi E i bez sterowania dotykiem (przegląd 30.11.2026: E przy bramie przenosiło
-- gracza do Lasu w środku scenki króla, a drążek na telefonie ruszał postać); licznik, bo scenki bywają zagnieżdżone
-- (król → brama), a stan sprzed pierwszej wraca dopiero po ostatniej
local ProximityPromptService = game:GetService("ProximityPromptService")
local GuiService = game:GetService("GuiService")
local otwarteKina = 0
local przedKinem: { podpowiedzi: boolean, dotyk: boolean }? = nil
local function zablokuj()
	otwarteKina += 1
	if otwarteKina == 1 then
		przedKinem = { podpowiedzi = ProximityPromptService.Enabled, dotyk = GuiService.TouchControlsEnabled }
		ProximityPromptService.Enabled = false
		GuiService.TouchControlsEnabled = false
	end
end
local function zwolnij()
	otwarteKina = math.max(0, otwarteKina - 1)
	if otwarteKina == 0 and przedKinem then
		ProximityPromptService.Enabled = przedKinem.podpowiedzi
		GuiService.TouchControlsEnabled = przedKinem.dotyk
		przedKinem = nil
	end
end

-- Telefon z wcięciem (Karol 15.12.2026, zrzut z telefonu: górny pas nie sięgał lewej krawędzi, dolny wisiał nad dołem
-- ekranu): ScreenGui z IgnoreGuiInset = true dostaje DeviceSafeInsets, więc wszystko, co w nim jest, kończy się na
-- obszarze bezpiecznym (wcięcie z boku, pasek gestów na dole). Dlatego dwa ScreenGui:
--   • BramaKino — ScreenInsets None: same czarne pasy, od krawędzi do krawędzi ekranu;
--   • BramaKinoNapisy — DeviceSafeInsets: napisy scenek (podpis króla w dolnym pasie), nic nie wchodzi pod wcięcie.
-- Pas = PASEK wysokości ekranu + dolna wstawka obszaru bezpiecznego (pasek gestów), więc napis w dolnym pasie stoi nad
-- paskiem gestów, a oba pasy mają tę samą grubość.
local function nowyEkran(nazwa: string, kolejnosc: number, wstawki: Enum.ScreenInsets): ScreenGui
	local g = Instance.new("ScreenGui")
	g.Name = nazwa
	g.IgnoreGuiInset = true
	g.DisplayOrder = kolejnosc
	g.ResetOnSpawn = false
	pcall(function()
		g.ScreenInsets = wstawki
	end)
	return g
end

-- dolna wstawka obszaru bezpiecznego w pikselach: różnica dołu ekranu pełnego i bezpiecznego (te same współrzędne —
-- oba ScreenGui mają IgnoreGuiInset); 0, póki układ nie policzony
local function dolnaWstawka(pelny: ScreenGui, bezpieczny: ScreenGui): number
	local a, b = pelny.AbsoluteSize, bezpieczny.AbsoluteSize
	if a.Y < 1 or b.Y < 1 then
		return 0
	end
	local dolPelny = pelny.AbsolutePosition.Y + a.Y
	local dolBezp = bezpieczny.AbsolutePosition.Y + b.Y
	return math.clamp(math.floor(dolPelny - dolBezp + 0.5), 0, math.floor(a.Y * 0.12))
end

function Kot.kino()
	local pg = gracz and gracz:FindFirstChildOfClass("PlayerGui")
	if not pg then
		return nil
	end
	for _, nazwa in { "BramaKino", "BramaKinoNapisy" } do
		local stary = pg:FindFirstChild(nazwa)
		if stary then
			stary:Destroy()
		end
	end
	local gui = nowyEkran("BramaKino", 45, Enum.ScreenInsets.None)
	local napisy = nowyEkran("BramaKinoNapisy", 46, Enum.ScreenInsets.DeviceSafeInsets)
	local pasy = {}
	for _, gora in { true, false } do
		local f = Instance.new("Frame")
		f.Name = if gora then "Gora" else "Dol"
		f.BackgroundColor3 = Color3.new(0, 0, 0)
		f.BorderSizePixel = 0
		f.AnchorPoint = Vector2.new(0, if gora then 0 else 1)
		f.Position = UDim2.fromScale(0, if gora then 0 else 1)
		f.Size = UDim2.fromScale(1, 0)
		f.ZIndex = 3
		f.Parent = gui
		table.insert(pasy, f)
	end
	gui.Parent = pg
	napisy.Parent = pg
	local k = { gui = gui, napisy = napisy, pasy = pasy, aktywne = true, wstawka = 0, polaczenia = {} }
	local function rozmiarPasa()
		return UDim2.new(1, 0, Kot.PASEK, k.wstawka)
	end
	for _, f in pasy do
		TweenService:Create(f, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = rozmiarPasa() }):Play()
	end
	-- wstawka znana dopiero po ułożeniu; obrót telefonu albo zmiana okna liczy ją od nowa
	local function przelicz()
		local w = dolnaWstawka(gui, napisy)
		if w ~= k.wstawka then
			k.wstawka = w
			gui:SetAttribute("WstawkaDol", w)
			if k.aktywne then
				for _, f in pasy do -- nowa animacja tej samej właściwości przerywa wjazd pasów
					TweenService:Create(f, TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Size = rozmiarPasa() }):Play()
				end
			end
		end
	end
	table.insert(k.polaczenia, gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(przelicz))
	table.insert(k.polaczenia, napisy:GetPropertyChangedSignal("AbsoluteSize"):Connect(przelicz))
	task.defer(przelicz)
	zablokuj()
	gui.Destroying:Connect(function() -- zapas: pasy usunięte bez kinoKoniec (nowa scenka, błąd)
		for _, c in k.polaczenia do
			c:Disconnect()
		end
		table.clear(k.polaczenia)
		if napisy.Parent then
			napisy:Destroy()
		end
		if k.aktywne then
			k.aktywne = false
			zwolnij()
		end
	end)
	return k
end

function Kot.kinoKoniec(k)
	if k and k.aktywne then
		k.aktywne = false
		zwolnij()
	end
	if not (k and k.gui and k.gui.Parent) then
		return
	end
	for _, f in k.pasy do
		TweenService:Create(f, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Size = UDim2.fromScale(1, 0) }):Play()
	end
	task.delay(0.32, function()
		if k.gui then
			k.gui:Destroy() -- Destroying zabiera też BramaKinoNapisy i połączenia
		end
	end)
end

-- kąt widzenia kamery scenki dopasowany do proporcji ekranu (15.12.2026): ujęcia są ustawione pod ekran 16:9; na
-- węższym (tablet 4:3, okno w pionie) pionowy kąt rośnie tak, żeby w poziomie było widać tyle samo co na 16:9 — postacie
-- z boku kadru nie wypadają. Szerszy ekran (21:9, telefon) zostaje przy kącie z danych (widać więcej po bokach).
-- Kamera rysuje pełny ekran (Camera.ViewportSize to obszar bezpieczny), więc proporcje bierzemy z ekranu pełnego, gdy
-- jest (kino), a inaczej z ViewportSize.
Kot.PROPORCJE_UJEC = 16 / 9
function Kot.proporcjeEkranu(k): number
	local r = nil
	if k and k.gui and k.gui.Parent then
		r = k.gui.AbsoluteSize
	end
	if not r or r.X < 1 or r.Y < 1 then
		r = workspace.CurrentCamera.ViewportSize
	end
	if r.X < 1 or r.Y < 1 then
		return Kot.PROPORCJE_UJEC
	end
	return r.X / r.Y
end

function Kot.katUjecia(fov: number, k): number
	local p = Kot.proporcjeEkranu(k)
	if p >= Kot.PROPORCJE_UJEC then
		return fov
	end
	local t = math.tan(math.rad(fov) / 2) * Kot.PROPORCJE_UJEC / p
	return math.min(90, math.deg(2 * math.atan(t)))
end

-- cząsteczki scenek na małym ekranie (16.12.2026, Karol: „optymalizuj telefon”): ta sama chmura iskier na telefonie
-- zasłania klucz i kota, a słaby telefon liczy każdą cząsteczkę. Mnożnik według krótszego boku ekranu: od ok. 600 pkt
-- (tablet, komputer) 1 — bez zmian; telefon w poziomie (ok. 360–390 pkt) ok. 0,6–0,65; nigdy mniej niż MIN_CZASTEK.
-- Liczbę i częstość iskier mnożymy przez niego, rozmiar przez Kot.rozmiarCzastek() (łagodniej, żeby iskry nie znikły).
Kot.EKRAN_CZASTEK = 600
Kot.MIN_CZASTEK = 0.55
function Kot.skalaCzastek(): number
	local cam = workspace.CurrentCamera
	local v = if cam then cam.ViewportSize else Vector2.new(1920, 1080)
	local krotszy = math.min(v.X, v.Y)
	if krotszy < 2 then
		return 1
	end
	return math.clamp(krotszy / Kot.EKRAN_CZASTEK, Kot.MIN_CZASTEK, 1)
end
function Kot.rozmiarCzastek(): number
	return 0.4 + 0.6 * Kot.skalaCzastek()
end
-- ile cząsteczek wypuścić (co najmniej 1)
function Kot.ileCzastek(ile: number): number
	return math.max(1, math.floor(ile * Kot.skalaCzastek() + 0.5))
end

------------------------------------------------------------------ kot gracza: model kota ras (Paweł) albo awatar
function Kot.kotGracza()
	local char = gracz.Character
	local lok = workspace:FindFirstChild("KotyRasSwiatLokalne")
	local kot = lok and lok:FindFirstChild(gracz.Name)
	local lapa = kot and kot:FindFirstChild("RightHand")
	local glowa = kot and kot:FindFirstChild("Head")
	if not (lapa and lapa:IsA("BasePart")) then
		lapa = char and char:FindFirstChild("RightHand")
		glowa = char and char:FindFirstChild("Head")
	end
	return kot, lapa, glowa
end

-- klipy łap: klatki kluczowe na stawach kota (nazwy części R15), kąty w stopniach; y — przesunięcie bioder
local KOSCI = {
	"LowerTorso", "UpperTorso", "Head",
	"RightUpperArm", "RightLowerArm", "RightHand",
	"LeftUpperArm", "LeftLowerArm", "LeftHand",
	"RightUpperLeg", "RightLowerLeg", "RightFoot",
	"LeftUpperLeg", "LeftLowerLeg", "LeftFoot",
}

-- R15 (przód −Z): rx > 0 unosi rękę albo nogę do przodu, rz > 0 odchyla prawą rękę na zewnątrz (lewą: rz < 0);
-- tułów: rx > 0 odchyla w tył; głowa: rx > 0 w górę
local KLIPY_KOTA = {
	lapie = { -- łapanie oburącz, przyciągnięcie, „mam go!” z kluczem w górze
		{ 0, {} },
		{ 0.22, { RightUpperArm = { 125, 0, 22 }, LeftUpperArm = { 125, 0, -22 }, RightLowerArm = { 15, 0, 0 },
			LeftLowerArm = { 15, 0, 0 }, UpperTorso = { 8, 0, 0 }, Head = { 14, 0, 0 } } },
		{ 0.5, { RightUpperArm = { 92, 0, -18 }, LeftUpperArm = { 92, 0, 18 }, RightLowerArm = { 62, 0, 0 },
			LeftLowerArm = { 62, 0, 0 }, UpperTorso = { -6, 0, 0 }, Head = { -4, 0, 0 }, LowerTorso = { 0, 0, 0, -0.14 },
			RightUpperLeg = { 24, 0, 0 }, LeftUpperLeg = { 24, 0, 0 }, RightLowerLeg = { -38, 0, 0 }, LeftLowerLeg = { -38, 0, 0 },
			RightFoot = { 14, 0, 0 }, LeftFoot = { 14, 0, 0 } } },
		{ 0.78, { RightUpperArm = { 168, 0, 12 }, RightLowerArm = { 8, 0, 0 }, LeftUpperArm = { 24, 0, -28 },
			LeftLowerArm = { 80, 0, 0 }, UpperTorso = { 4, -12, 0 }, Head = { 10, -12, 0 }, LowerTorso = { 0, 0, 0, 0.06 } } },
		{ 1.2, { RightUpperArm = { 160, 0, 8 }, RightLowerArm = { 14, 0, 0 }, LeftUpperArm = { 20, 0, -26 },
			LeftLowerArm = { 84, 0, 0 }, UpperTorso = { 2, -8, 0 }, Head = { 6, -8, 0 } } },
		{ 1.45, { RightUpperArm = { 62, 0, 0 }, RightLowerArm = { 48, 0, 0 } } },
	},
	skok = { -- przysiad, wyskok z łapami w górze, wbicie klucza
		{ 0, { RightUpperArm = { 62, 0, 0 }, RightLowerArm = { 48, 0, 0 } } },
		{ 0.2, { LowerTorso = { 0, 0, 0, -0.22 }, UpperTorso = { -16, 0, 0 }, RightUpperLeg = { 42, 0, 0 },
			LeftUpperLeg = { 42, 0, 0 }, RightLowerLeg = { -64, 0, 0 }, LeftLowerLeg = { -64, 0, 0 }, RightFoot = { 22, 0, 0 },
			LeftFoot = { 22, 0, 0 }, RightUpperArm = { -28, 0, 8 }, LeftUpperArm = { -28, 0, -8 }, RightLowerArm = { 20, 0, 0 } } },
		{ 0.36, { RightUpperArm = { 172, 0, 0 }, LeftUpperArm = { 160, 0, -10 }, UpperTorso = { 6, 0, 0 },
			RightUpperLeg = { -12, 0, 0 }, LeftUpperLeg = { -12, 0, 0 }, RightFoot = { -20, 0, 0 }, LeftFoot = { -20, 0, 0 } } },
		{ 0.6, { RightUpperArm = { 165, 0, 0 }, LeftUpperArm = { 165, 0, 0 }, RightUpperLeg = { 58, 0, 6 },
			LeftUpperLeg = { 58, 0, -6 }, RightLowerLeg = { -84, 0, 0 }, LeftLowerLeg = { -84, 0, 0 }, Head = { 12, 0, 0 } } },
	},
	wisi = { -- wisi na kluczu: łapy w górze, nogi dyndają i kopią na zmianę
		{ 0, { RightUpperArm = { 174, 0, 2 }, LeftUpperArm = { 174, 0, -2 }, Head = { 16, 0, 0 }, UpperTorso = { 4, 0, 0 },
			RightUpperLeg = { 24, 0, 6 }, LeftUpperLeg = { -14, 0, -6 }, RightLowerLeg = { -30, 0, 0 }, LeftLowerLeg = { -10, 0, 0 } } },
		{ 0.22, { RightUpperArm = { 174, 0, 2 }, LeftUpperArm = { 174, 0, -2 }, Head = { 16, 8, 0 }, UpperTorso = { 4, 10, 0 },
			RightUpperLeg = { -14, 0, 6 }, LeftUpperLeg = { 26, 0, -6 }, RightLowerLeg = { -10, 0, 0 }, LeftLowerLeg = { -34, 0, 0 } } },
		{ 0.44, { RightUpperArm = { 174, 0, 2 }, LeftUpperArm = { 174, 0, -2 }, Head = { 16, 0, 0 }, UpperTorso = { 4, 0, 0 },
			RightUpperLeg = { 24, 0, 6 }, LeftUpperLeg = { -14, 0, -6 }, RightLowerLeg = { -30, 0, 0 }, LeftLowerLeg = { -10, 0, 0 } } },
	},
	machanie = { -- kot macha królowi na pożegnanie
		{ 0, {} },
		{ 0.2, { RightUpperArm = { 20, 0, 150 }, RightLowerArm = { 0, 0, 10 }, Head = { 6, 0, 0 } } },
		{ 0.4, { RightUpperArm = { 20, 0, 150 }, RightLowerArm = { 0, 0, -25 } } },
		{ 0.6, { RightUpperArm = { 20, 0, 150 }, RightLowerArm = { 0, 0, 20 } } },
		{ 0.8, { RightUpperArm = { 20, 0, 150 }, RightLowerArm = { 0, 0, -25 } } },
		{ 1.1, {} },
	},
}

-- przejście między klatkami kluczowymi: sześcienne, łagodne na obu końcach (Cubic InOut — jak w dawnych klipach)
local function plynnie(u: number): number
	return if u < 0.5 then 4 * u * u * u else 1 - (-2 * u + 2) ^ 3 / 2
end

-- klip policzony raz: { dl, petla, czasy = { t… }, pozy = { [nr klatki] = { [część] = CFrame } } }
local policzone = {}
local function klip(nazwa: string)
	local k = policzone[nazwa]
	if k == nil then
		local klatki = KLIPY_KOTA[nazwa]
		if not klatki then
			return nil
		end
		k = { dl = klatki[#klatki][1], petla = nazwa == "wisi", czasy = {}, pozy = {} }
		for i, kl in klatki do
			k.czasy[i] = kl[1]
			local poza = {}
			for _, czesc in KOSCI do
				local w = kl[2][czesc]
				poza[czesc] = if w
					then CFrame.new(0, w[4] or 0, 0) * CFrame.Angles(math.rad(w[1]), math.rad(w[2]), math.rad(w[3]))
					else CFrame.identity
			end
			k.pozy[i] = poza
		end
		policzone[nazwa] = k
	end
	return k
end

-- poza klipu w chwili t (klip w pętli zawija czas, zwykły zatrzymuje się na ostatniej klatce)
function Kot.pozaKlipu(nazwa: string, t: number): { [string]: CFrame }?
	local k = klip(nazwa)
	if not k then
		return nil
	end
	if k.petla and k.dl > 0 then
		t = t % k.dl
	end
	t = math.clamp(t, 0, k.dl)
	local i = 1
	while i < #k.czasy - 1 and t >= k.czasy[i + 1] do
		i += 1
	end
	local t0, t1 = k.czasy[i], k.czasy[i + 1]
	local e = if t1 > t0 then plynnie(math.clamp((t - t0) / (t1 - t0), 0, 1)) else 1
	local a, b = k.pozy[i], k.pozy[i + 1]
	local w = {}
	for czesc, cf in a do
		w[czesc] = cf:Lerp(b[czesc], e)
	end
	return w
end

-- czasy klatek kluczowych klipu i to, czy gra w pętli (próby porównują pozy z prawdziwym Animatorem w Studio)
function Kot.czasyKlipu(nazwa: string): ({ number }?, boolean?)
	local k = klip(nazwa)
	if not k then
		return nil, nil
	end
	return table.clone(k.czasy), k.petla
end

local Ruch = {}
Ruch.__index = Ruch

function Kot.ruch(kontener)
	return setmetatable({ kontener = kontener, grane = {} }, Ruch)
end

-- stawy kota: Motor6D w części o nazwie z KOSCI. Kot bywa budowany od nowa (zmiana stroju albo broni) — wtedy
-- szukamy jeszcze raz.
function Ruch:stawyKota()
	local kot = self.kot
	if not (kot and kot.Parent) then
		kot = Kot.kotGracza()
		self.kot, self.stawy = kot, nil
		if kot then
			local stawy = {}
			for _, czesc in KOSCI do
				local cz = kot:FindFirstChild(czesc)
				local staw = cz and cz:FindFirstChildOfClass("Motor6D")
				if staw then
					stawy[czesc] = staw
				end
			end
			self.stawy = stawy
		end
	end
	return self.stawy
end

local function wygas(g, czas: number)
	if g.cel ~= 0 then
		g.cel, g.tempo = 0, if czas > 0 then 1 / czas else math.huge
	end
end

-- co klatkę po symulacji: czas i wagi granych klipów, potem poza w stawy kota. Waga 1 zastępuje pozę kota w 15
-- częściach R15 (ogon i uszy zostają przy klipie ruchu); waga pośrednia miesza gest z bieżącą pozą kota.
function Ruch:krok(dt: number)
	local grane = self.grane
	for i = #grane, 1, -1 do
		local g = grane[i]
		g.t += dt
		if g.waga ~= g.cel then
			local d = g.tempo * dt
			g.waga = if g.cel > g.waga then math.min(g.cel, g.waga + d) else math.max(g.cel, g.waga - d)
		end
		if not g.klip.petla and g.t >= g.klip.dl then
			wygas(g, 0.1) -- klip bez pętli doszedł do końca: wygasa sam, jak ślad animacji
		end
		if g.cel == 0 and g.waga <= 0 then
			table.remove(grane, i)
		end
	end
	if #grane == 0 then
		if self.pol then
			self.pol:Disconnect()
			self.pol = nil
		end
		return
	end
	local stawy = self:stawyKota()
	if not stawy then
		return
	end
	local suma, srednia = 0, nil
	for _, g in grane do
		if g.waga > 0 then
			local poza = Kot.pozaKlipu(g.nazwa, g.t)
			if poza then
				suma += g.waga
				if not srednia then
					srednia = poza
				else
					local a = g.waga / suma
					for czesc, cf in poza do
						srednia[czesc] = srednia[czesc]:Lerp(cf, a)
					end
				end
			end
		end
	end
	if not srednia then
		return
	end
	local w = math.min(1, suma)
	for czesc, staw in stawy do
		staw.Transform = if w >= 1 then srednia[czesc] else staw.Transform:Lerp(srednia[czesc], w)
	end
end

function Ruch:graj(nazwa, przejscie)
	local k = klip(nazwa)
	local p = przejscie or 0.12
	for _, g in self.grane do
		wygas(g, p)
	end
	if not k then
		return nil
	end
	local g = { nazwa = nazwa, klip = k, t = 0, waga = if p > 0 then 0 else 1, cel = 1, tempo = if p > 0 then 1 / p else math.huge }
	table.insert(self.grane, g)
	if not self.pol then
		self.pol = RunService.PostSimulation:Connect(function(dt)
			self:krok(dt)
		end)
	end
	if self.kontener then
		self.kontener:SetAttribute("KrolKotKlip", nazwa)
	end
	return g
end

function Ruch:oddaj()
	for _, g in self.grane do
		wygas(g, 0.2)
	end
end

-- sterowanie postacią na czas scenki: PlayerModule (gdy jest — w tej grze w PlayerScripts go nie ma: próba 29.11,
-- WaitForChild czekał 3 s na nic) albo pochłanianie klawiszy ruchu i skoku (ContextActionService, wysoki priorytet)
local KLAWISZE = { Enum.KeyCode.W, Enum.KeyCode.A, Enum.KeyCode.S, Enum.KeyCode.D, Enum.KeyCode.Up, Enum.KeyCode.Down,
	Enum.KeyCode.Left, Enum.KeyCode.Right, Enum.KeyCode.Space, Enum.KeyCode.Thumbstick1, Enum.KeyCode.ButtonA,
	Enum.PlayerActions.CharacterForward, Enum.PlayerActions.CharacterBackward, Enum.PlayerActions.CharacterLeft,
	Enum.PlayerActions.CharacterRight, Enum.PlayerActions.CharacterJump }
function Kot.sterowanie(wlacz)
	local ps = gracz and gracz:FindFirstChild("PlayerScripts")
	local pm = ps and ps:FindFirstChild("PlayerModule", true)
	if pm and pm:IsA("ModuleScript") then
		pcall(function()
			local c = require(pm):GetControls()
			if wlacz then
				c:Enable()
			else
				c:Disable()
			end
		end)
	end
	pcall(function()
		if wlacz then
			CAS:UnbindAction("BramaScenkaBlokada")
		else
			CAS:BindActionAtPriority("BramaScenkaBlokada", function()
				return Enum.ContextActionResult.Sink
			end, false, Enum.ContextActionPriority.High.Value + 100, table.unpack(KLAWISZE))
		end
	end)
end

-- GUI gracza na czas scenki: włączone ScreenGui (poza dymkami scenek) wyłączone, potem przywrócone tak, jak były
function Kot.schowajGui()
	local pg = gracz and gracz:FindFirstChildOfClass("PlayerGui")
	local lista = {}
	if not pg then
		return lista
	end
	for _, g in pg:GetChildren() do
		if g:IsA("ScreenGui") and g.Enabled and not string.find(g.Name, "Brama", 1, true) then
			g.Enabled = false
			table.insert(lista, g)
		end
	end
	return lista
end

function Kot.pokazGui(lista)
	for _, g in lista or {} do
		if g.Parent then
			g.Enabled = true
		end
	end
end

------------------------------------------------------------------ przelot przez krainę zaraz po otwarciu bramy
-- Karol, sesja główna 30.11.2026: otwarcie bramy i przelot kamery przez krainę za nią (D-077, pakiet
-- swiat/cutscenka_biomu, Workspace/CutscenkaBiomu) to JEDNA sekwencja. Scenka bramy nie oddaje kamery graczowi:
-- zostawia ją na ostatnim ujęciu (atrybut kamery PrzelotPoBramie = id krainy — klient cutscenki przyjmuje wtedy kamerę
-- Scriptable zamiast odmówić) i prosi serwer cutscenki o przelot („zamow”). Serwer sprawdza prawo wejścia i „widział”,
-- zapisuje „widział” (przy wejściu do krainy przelot się nie powtórzy) i gra przelot jak przy pierwszym wejściu; po nim
-- kamerę za plecy gracza oddaje klient cutscenki. Pasy kinowe, E i drążek zostają wyłączone przez całą sekwencję
-- (zwalnia je scenka bramy po powrocie). Pomijanie bez zmian: decyduje przełącznik pakietu cutscenki.
Kot.PRZEKAZANIE = "PrzelotPoBramie"

local function cutscenka()
	local c = workspace:FindFirstChild("CutscenkaBiomu")
	local z = c and c:FindFirstChild("Zdalne")
	z = z and z:FindFirstChild("ZdarzeniaCutscenki")
	if c and z and z:IsA("RemoteEvent") then
		return c, z
	end
	return nil, nil
end

-- czy przelot tej krainy może zagrać od razu (pakiet stoi, przejął krainę, klient gotowy, nic innego nie trwa)
function Kot.przelotDostepny(kraina): boolean
	local c = cutscenka()
	return type(kraina) == "string" and c ~= nil and c:GetAttribute("Przejmuje_" .. kraina) == true
		and c:GetAttribute("KlientGotowy") == true and c:GetAttribute("KlientTrwa") ~= true
end

-- przelot krainy jako ciąg dalszy scenki bramy (kamera Scriptable na ostatnim ujęciu, Heartbeat scenki odłączony).
-- true = przelot zagrał i kamera jest już za graczem (Custom); false = przelotu nie ma (brak pakietu, już obejrzany,
-- odmowa serwera albo klienta) — wtedy kamerę oddaje scenka bramy jak dotąd.
function Kot.przelot(kraina): boolean
	if not Kot.przelotDostepny(kraina) then
		return false
	end
	local c, z = cutscenka()
	local kam = workspace.CurrentCamera
	local odp: boolean? = nil
	local pol = z.OnClientEvent:Connect(function(polecenie, a, b)
		if polecenie == "zamowienie" and a == kraina then
			odp = b == true
		end
	end)
	kam:SetAttribute(Kot.PRZEKAZANIE, kraina)
	local ok, zagral = pcall(function()
		z:FireServer("zamow", kraina)
		local t0 = os.clock()
		while odp == nil and os.clock() - t0 < 3 do
			task.wait()
		end
		if odp ~= true then
			return false
		end
		-- klient cutscenki przejmuje kamerę (zasłona) po uspokojeniu serwera (0,5 s) i pytaniu
		t0 = os.clock()
		while c.Parent and c:GetAttribute("KlientTrwa") ~= true and os.clock() - t0 < 6 do
			task.wait()
		end
		if c:GetAttribute("KlientTrwa") ~= true then
			return false
		end
		t0 = os.clock()
		while c.Parent and c:GetAttribute("KlientTrwa") == true and os.clock() - t0 < 90 do
			task.wait(0.1)
		end
		return true
	end)
	pol:Disconnect()
	kam:SetAttribute(Kot.PRZEKAZANIE, nil)
	if not ok then
		warn("[KotScenki] przelot " .. tostring(kraina) .. ": " .. tostring(zagral))
	end
	-- kamera już u gracza tylko wtedy, gdy klient cutscenki ją oddał (Custom) — inaczej oddaje scenka bramy
	return ok and zagral == true and workspace.CurrentCamera.CameraType == Enum.CameraType.Custom
end

return Kot
