--!strict
--[[
	OdslonaZakupu — nagroda na cały ekran po zakupie w sklepie za Robuxy (Karol 26.12.2026: „Powinny być zrobione animacje …
	i dźwięki po zakupie bundli”). Dotąd po zakupie był tylko napis handlarza, bez dźwięku.

	  • set klasy: ikona setu drży w promieniach → OPEN! (kliknięcie gracza, bo na wierzchu bywa jeszcze okno zakupu Roblox;
	    bez kliknięcia otwiera się samo) → części wyskakują po kolei z coraz wyższym dźwiękiem → fanfara i konfetti →
	    „WEAR IT ALL!” zakłada komplet albo „LATER”;
	  • karnet, rasa, STARTER PACK, mikstura, Diamenty: duża ikona w promieniach, dźwięk, konfetti i jeden przycisk.

	Nic nie przyznaje: zakup jest już zapisany na serwerze (src/server/SklepRobux, Przepustki), tu jest tylko pokaz.
	Kolejne zakupy czekają w kolejce; pokaz rusza dopiero, gdy ekran jest wolny (nie w walce, scence ani ładowaniu).

		O.pokaz({ nad, tytul, opis, ikona, tlo, kafle = { { ikona, napis, rzadkosc } }, otworz = "OPEN!", guzik, akcja, pozniej, czas })
		O.dzwiek(nazwa, glosnosc?, tempo?)
	Dźwięki: darmowe zasoby z biblioteki Robloxa i arkusz efektów gry — te same, co przy jajkach (JajkoKoroweClient).
	Próby w Studio: ScreenGui „OdslonaZakupu” ma atrybuty Pokazane (licznik), Tytul i Etap („zamkniete” / „otwarte”).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local SoundService = game:GetService("SoundService")
local TS = game:GetService("TweenService")

local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Icons = require(Shared:WaitForChild("SkillTreeIcons")) :: any
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any

local O = {}

export type Kafel = { ikona: string, napis: string, rzadkosc: string? }
export type Odslona = { tytul: string, nad: string?, opis: string?, ikona: string?, barwa: Color3?, kafle: { Kafel }?, otworz: string?,
	guzik: string?, akcja: (() -> ())?, pozniej: string?, czas: number? }

local new, napis = Rama.new, Rama.napis
local SR = Vector2.new(0.5, 0.5)
local BIEL = Color3.new(1, 1, 1)
local ZLOTY = Color3.fromHex("FFD24A")
local OTWORZ_SAMO_S = 14 -- bez kliknięcia set otwiera się sam
local KONFETTI = { "FF7FC4", "FFD257", "7EDBFF", "9BE86B", "B78CFF", "FF8A5C" }

------------------------------------------------------------------ dźwięki
local DZWIEKI: { [string]: number } = { pyk = 106984966606682, narastanie = 94077390731779, huk = 94978851787238,
	blysk = 130378474223829, fanfara = 9045751375, swist = 0 }
local ARKUSZ = 93573204965127
local ODCINKI: { [string]: { number } } = { dzingiel = { 0.25, 2.627 }, brzdek = { 21.3673, 22.1 }, czar = { 37.1278, 39.7109 },
	swist = { 29.676, 31.2 } }

function O.dzwiek(nazwa: string, glosnosc: number?, tempo: number?)
	local odc = ODCINKI[nazwa]
	local id = if odc then ARKUSZ else DZWIEKI[nazwa]
	if not id or id == 0 then
		return
	end
	local s = Instance.new("Sound")
	s.Name = "Zakup_" .. nazwa
	s.SoundId = "rbxassetid://" .. tostring(id)
	s.Volume = glosnosc or 0.6
	s.PlaybackSpeed = tempo or 1
	s.Parent = SoundService
	if odc then
		s.TimePosition = odc[1]
	end
	s:Play()
	task.delay(if odc then (odc[2] - odc[1]) / (tempo or 1) else 9, function()
		s:Destroy()
	end)
end

local wczytane = false
function O.przygotuj() -- przy otwarciu sklepu: dźwięki pobrane wcześniej, żeby nie spóźniały się o pobieranie
	if wczytane then
		return
	end
	wczytane = true
	task.spawn(function()
		local lista: { Instance } = {}
		local ids = { ARKUSZ }
		for _, id in DZWIEKI do
			if id > 0 then
				table.insert(ids, id)
			end
		end
		for _, id in ids do
			local s = Instance.new("Sound")
			s.SoundId = "rbxassetid://" .. tostring(id)
			table.insert(lista, s)
		end
		for _, set in (require(Shared:WaitForChild("SklepRobuxDane")) :: any).Sety do -- kot w secie nad przyciskiem OPEN!
			local l = Instance.new("ImageLabel")
			l.Image = set.ikona
			table.insert(lista, l)
		end
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync(lista)
		end)
		for _, s in lista do
			s:Destroy()
		end
	end)
end

------------------------------------------------------------------ rysowanie (piksele projektu 1920 × 1080)
local function ruch(o: Instance, czas: number, cel: { [string]: any }, styl: Enum.EasingStyle?, kier: Enum.EasingDirection?): Tween
	local t = TS:Create(o, TweenInfo.new(czas, styl or Enum.EasingStyle.Quad, kier or Enum.EasingDirection.Out), cel)
	t:Play()
	return t
end

local function wyskok(o: Instance, czas: number, od: number?): UIScale
	local sc = o:FindFirstChildOfClass("UIScale") or new("UIScale", {}, o)
	sc.Scale = od or 0
	ruch(sc, czas, { Scale = 1 }, Enum.EasingStyle.Back)
	return sc
end

local function konfetti(scena: Frame, ile: number)
	local los = Random.new()
	for i = 1, ile do
		local bok = los:NextInteger(14, 26)
		local x = 960 + los:NextNumber(-260, 260)
		local p = new("Frame", { Name = "Konfetti", BorderSizePixel = 0, AnchorPoint = SR, Position = UDim2.fromOffset(x, 520), Active = false,
			Size = UDim2.fromOffset(bok, bok * los:NextNumber(0.45, 1)), BackgroundColor3 = Color3.fromHex(KONFETTI[i % #KONFETTI + 1]),
			Rotation = los:NextNumber(0, 360), ZIndex = 9 }, scena)
		if i % 3 == 0 then
			new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, p)
		end
		local celX, gora = x + los:NextNumber(-820, 820), los:NextNumber(20, 330)
		local wzlot, spadek = los:NextNumber(0.35, 0.6), los:NextNumber(1.1, 1.9)
		task.spawn(function()
			ruch(p, wzlot, { Position = UDim2.fromOffset(x + (celX - x) * 0.6, gora), Rotation = p.Rotation + 180 }, Enum.EasingStyle.Quad)
			task.wait(wzlot)
			if p.Parent then
				ruch(p, spadek, { Position = UDim2.fromOffset(celX, 1140), Rotation = p.Rotation + los:NextNumber(-420, 420) }, Enum.EasingStyle.Quad,
					Enum.EasingDirection.In)
				task.wait(spadek)
				p:Destroy()
			end
		end)
	end
end

local function przycisk(scena: Frame, nazwa: string, tekst: string, x: number, w: number, zielony: boolean): GuiButton
	local h = 118
	local g: any
	if zielony then
		g = Rama.plytka(scena, Kit.Okna.Sklep.Kup, { Name = nazwa, AnchorPoint = SR, Position = UDim2.fromOffset(x, 948), Size = UDim2.fromOffset(w, h),
			ZIndex = 12 }, nil, h / Kit.Okna.Sklep.Kup[3], "ImageButton")
	else
		g = Male.pigulka(scena, "Granatowa", { Name = nazwa, AnchorPoint = SR, Position = UDim2.fromOffset(x, 948), Size = UDim2.fromOffset(w, h),
			ZIndex = 12 }, "ImageButton")
	end
	napis(g, tekst, { Name = "Tekst", AnchorPoint = SR, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.new(1, -56, 0.62, 0), ZIndex = 14 }, 60, 5)
	Rama.sprezyna(g)
	return g
end

local gui: ScreenGui? = nil
local function ekran(): ScreenGui
	local g = gui
	if g and g.Parent then
		return g
	end
	local n = new("ScreenGui", { Name = "OdslonaZakupu", ResetOnSpawn = false, IgnoreGuiInset = true, Enabled = false,
		ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = 48 }, nil) :: ScreenGui -- nad sklepem (26), komunikatami (45), petami (46)
	pcall(function()
		(n :: any).ScreenInsets = Enum.ScreenInsets.None
	end)
	n.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	gui = n
	return n
end

-- AUTO potrafi wejść w walkę przy otwartym pokazie: chowamy go na czas walki; zwraca, ile sekund czekał
local function przeczekajWalke(g: ScreenGui): number
	local gracz = Players.LocalPlayer
	if gracz:GetAttribute("BlokadaWalki") ~= true then
		return 0
	end
	local t0 = os.clock()
	g.Enabled = false
	while gracz:GetAttribute("BlokadaWalki") == true and g.Parent do
		task.wait(0.2)
	end
	g.Enabled = true
	return os.clock() - t0
end

-- cały pokaz; wraca po zamknięciu
-- obrazki pokazu wczytane przed jego początkiem (najwyżej 2,5 s czekania), żeby ikona nie pojawiała się po napisach
local function wczytajObrazki(d: Odslona)
	local lista: { Instance } = {}
	local function dodaj(obraz: any)
		if type(obraz) == "string" and obraz ~= "" then
			local l = Instance.new("ImageLabel")
			l.Image = obraz
			table.insert(lista, l)
		end
	end
	dodaj(d.ikona)
	for _, k in d.kafle or {} do
		dodaj(k.ikona)
	end
	local gotowe = false
	task.spawn(function()
		pcall(function()
			game:GetService("ContentProvider"):PreloadAsync(lista)
		end)
		gotowe = true
	end)
	local t0 = os.clock()
	while not gotowe and os.clock() - t0 < 2.5 do
		task.wait()
	end
	for _, l in lista do
		l:Destroy()
	end
end

local function graj(d: Odslona)
	wczytajObrazki(d)
	local g = ekran()
	g:ClearAllChildren()
	g:SetAttribute("Tytul", d.tytul)
	local barwa = d.barwa or ZLOTY
	local zaslona = new("TextButton", { Name = "Zaslona", Text = "", AutoButtonColor = false, BorderSizePixel = 0, Size = UDim2.fromScale(1, 1),
		BackgroundColor3 = Color3.fromRGB(16, 10, 40), BackgroundTransparency = 1, Modal = true, ZIndex = 1 }, g) :: TextButton
	zaslona:SetAttribute("BezDzwieku", true)
	local scena = new("Frame", { Name = "Scena", BackgroundTransparency = 1, AnchorPoint = SR, Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(1920, 1080), Active = false, ZIndex = 2 }, g) :: Frame
	local skala = new("UIScale", { Scale = CandyOkno.skala() }, scena) :: UIScale
	local kamera = workspace.CurrentCamera
	local zmianaEkranu = if kamera then kamera:GetPropertyChangedSignal("ViewportSize"):Connect(function()
		skala.Scale = CandyOkno.skala()
	end) else nil

	local promienie = new("ImageLabel", { Name = "Promienie", BackgroundTransparency = 1, Image = Kit.Kuznia.Promienie[1], ImageColor3 = barwa:Lerp(BIEL, 0.3),
		ImageTransparency = 0.25, AnchorPoint = SR, Position = UDim2.fromOffset(960, 550), Size = UDim2.fromOffset(1300, 1300), ZIndex = 2 }, scena)
	local blask = new("ImageLabel", { Name = "Blask", BackgroundTransparency = 1, Image = Icons.KuzniaPoswiata, ImageColor3 = barwa:Lerp(BIEL, 0.45),
		AnchorPoint = SR, Position = UDim2.fromOffset(960, 550), Size = UDim2.fromOffset(1000, 1000), ZIndex = 3 }, scena)
	local obrot = TS:Create(promienie, TweenInfo.new(16, Enum.EasingStyle.Linear, Enum.EasingDirection.Out, -1), { Rotation = 360 })
	obrot:Play()

	local nad = d.nad or "THANK YOU!"
	local pas = Male.pigulka(scena, "Zolta", { Name = "Nad", AnchorPoint = SR, Position = UDim2.fromOffset(960, 118), Size = UDim2.fromOffset(#nad * 34 + 120, 92),
		ZIndex = 10 })
	napis(pas, nad, { Name = "Tekst", AnchorPoint = SR, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.new(1, -60, 0.68, 0), ZIndex = 12 }, 54, 4)
	local tytul = napis(scena, d.tytul, { Name = "Tytul", AnchorPoint = SR, Position = UDim2.fromOffset(960, 240), Size = UDim2.fromOffset(1760, 128),
		TextColor3 = ZLOTY, ZIndex = 10 }, 116, 8)
	local opis = napis(scena, d.opis or "", { Name = "Opis", AnchorPoint = SR, Position = UDim2.fromOffset(960, 824), Size = UDim2.fromOffset(1500, 104),
		FontFace = Rama.FREDOKA, TextWrapped = true, ZIndex = 10 }, 46, 3.5)

	g.Enabled = true
	ruch(zaslona, 0.25, { BackgroundTransparency = 0.1 })
	wyskok(promienie, 0.5, 0.3)
	wyskok(blask, 0.4, 0.3)
	wyskok(pas, 0.35, 0.3)
	wyskok(tytul, 0.45, 0.3)

	local koniec = false
	local wybrane: (() -> ())? = nil
	local kafle = d.kafle
	local ikona: ImageLabel? = nil
	if type(d.ikona) == "string" and d.ikona ~= "" then
		ikona = new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, Image = d.ikona, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SR,
			Position = UDim2.fromOffset(960, 548), Size = UDim2.fromOffset(430, 430), ZIndex = 8 }, scena) :: ImageLabel
		wyskok(ikona, 0.5, 0.2)
	end

	local function zakoncz(akcja: (() -> ())?)
		if koniec then
			return
		end
		koniec = true
		wybrane = akcja
	end

	if kafle and #kafle > 0 and d.otworz then
		-- 1) zamknięte: ikona drży, przycisk pulsuje
		g:SetAttribute("Etap", "zamkniete")
		O.dzwiek("czar", 0.55)
		local otworz = przycisk(scena, "Otworz", d.otworz, 960, 460, true)
		wyskok(otworz, 0.4, 0.3)
		local otwarte = false
		local function otwieraj()
			otwarte = true
		end
		otworz.Activated:Connect(otwieraj)
		zaslona.Activated:Connect(otwieraj)
		local t0 = os.clock()
		while not otwarte and os.clock() - t0 < OTWORZ_SAMO_S do
			t0 += przeczekajWalke(g)
			local t = os.clock() - t0
			if ikona then
				ikona.Rotation = math.sin(t * 9) * 3.2 * math.max(0, math.sin(t * 2.2))
			end
			task.wait()
		end
		otworz.Visible = false
		O.dzwiek("narastanie", 0.6, 1.5)
		local t1 = os.clock()
		while os.clock() - t1 < 0.55 do
			local u = (os.clock() - t1) / 0.55
			if ikona then
				ikona.Rotation = math.sin(os.clock() * 46) * 7 * u
				local sc = ikona:FindFirstChildOfClass("UIScale")
				if sc then
					sc.Scale = 1 + 0.22 * u
				end
			end
			task.wait()
		end
		otworz:Destroy()
	end
	g:SetAttribute("Etap", "otwarte")

	-- 2) błysk
	local blysk = new("Frame", { Name = "Blysk", BorderSizePixel = 0, BackgroundColor3 = BIEL, BackgroundTransparency = if kafle then 0.1 else 0.45, AnchorPoint = SR,
		Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1, 1), Active = false, ZIndex = 30 }, g)
	ruch(blysk, 0.45, { BackgroundTransparency = 1 })
	task.delay(0.5, function()
		blysk:Destroy()
	end)
	if kafle and #kafle > 0 then
		O.dzwiek("huk", 0.5, 1.1)
		if ikona then
			ikona:Destroy()
			ikona = nil
		end
		local n = #kafle
		local odst = 26
		local bok = math.min(226, (1770 - (n - 1) * odst) / n)
		local x0 = 960 - (n * bok + (n - 1) * odst) / 2 + bok / 2
		task.wait(0.18)
		for i, k in kafle do
			local kaf = new("Frame", { Name = "Kafel" .. i, BackgroundTransparency = 1, AnchorPoint = SR, Position = UDim2.fromOffset(x0 + (i - 1) * (bok + odst), 548),
				Size = UDim2.fromOffset(bok, bok), Active = false, ZIndex = 8 }, scena)
			local ramka = new("ImageLabel", { Name = "Ramka", BackgroundTransparency = 1, Image = Kit.Ramka[k.rzadkosc or "legendary"] or Kit.Ramka.legendary,
				ScaleType = Enum.ScaleType.Fit, Size = UDim2.fromScale(1, 1), ZIndex = 8 }, kaf)
			new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, Image = k.ikona, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SR,
				Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.66, 0.66), ZIndex = 9 }, ramka)
			napis(kaf, k.napis, { Name = "Napis", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 1, 8), Size = UDim2.new(1, odst - 4, 0, 48),
				ZIndex = 9 }, 42, 4)
			wyskok(kaf, 0.36, 0)
			O.dzwiek("pyk", 0.75, 0.9 + 0.09 * i)
			O.dzwiek("brzdek", 0.3, 0.9 + 0.06 * i)
			task.wait(0.17)
		end
		task.wait(0.12)
		O.dzwiek("fanfara", 0.6)
		O.dzwiek("blysk", 0.5)
		konfetti(scena, 70)
	else
		O.dzwiek("blysk", 0.55)
		O.dzwiek("dzingiel", 0.7)
		konfetti(scena, 44)
	end

	-- 3) przyciski; kliknięcie obok też zamyka, ale nie w pierwszej sekundzie (ostatnie kliknięcie OPEN!)
	if d.pozniej then
		przycisk(scena, "Pozniej", d.pozniej, 660, 380, false).Activated:Connect(function()
			zakoncz(nil)
		end)
	end
	local glowny = przycisk(scena, "Glowny", d.guzik or "NICE!", if d.pozniej then 1160 else 960, if d.pozniej then 560 else 460, true)
	wyskok(glowny, 0.4, 0.3)
	glowny.Activated:Connect(function()
		zakoncz(d.akcja)
	end)
	local tOtw = os.clock()
	zaslona.Activated:Connect(function()
		if os.clock() - tOtw > 1.2 then
			zakoncz(nil)
		end
	end)
	local znowu = os.clock() + 3.5 -- konfetti jeszcze dwa razy: na początku ekran zasłania czasem okno zakupu Roblox
	local ileRazy = 2
	while not koniec and os.clock() - tOtw < (d.czas or 45) and g.Parent do
		tOtw += przeczekajWalke(g)
		if ileRazy > 0 and os.clock() > znowu then
			ileRazy -= 1
			znowu = os.clock() + 3.5
			konfetti(scena, 26)
		end
		if ikona then
			local t = os.clock() - tOtw
			ikona.Position = UDim2.fromOffset(960, 548 + math.sin(t * 2.2) * 10)
		end
		task.wait()
	end

	-- 4) zamknięcie
	koniec = true
	obrot:Cancel()
	if zmianaEkranu then
		zmianaEkranu:Disconnect()
	end
	ruch(zaslona, 0.18, { BackgroundTransparency = 1 })
	ruch(skala, 0.18, { Scale = skala.Scale * 0.82 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	task.wait(0.18)
	g.Enabled = false
	g:ClearAllChildren()
	g:SetAttribute("Pokazane", (tonumber(g:GetAttribute("Pokazane")) or 0) + 1)
	if wybrane then
		task.spawn(wybrane)
	end
	-- opis jest używany tylko w pokazie; niszczy go ClearAllChildren
	local _ = opis
end

------------------------------------------------------------------ kolejka
local KAMERA_S = 8 -- tyle najwyżej czekamy na samą kamerę: zapłacony zakup musi się pokazać
local function wolnyEkran(bezKamery: boolean): boolean
	local gracz = Players.LocalPlayer
	local pg = gracz:FindFirstChildOfClass("PlayerGui")
	local hud = pg and pg:FindFirstChild("HUD")
	local kamera = workspace.CurrentCamera
	local listaPetow = pg and pg:FindFirstChild("WynikiJajkaPremium") -- otwarta lista petów z paczki jajek
	if listaPetow and listaPetow:IsA("ScreenGui") and listaPetow.Enabled then
		return false
	end
	if gracz:GetAttribute("LoadingDone") ~= true or gracz:GetAttribute("BlokadaWalki") == true then
		return false
	end
	local sklep = pg and pg:FindFirstChild("SklepRobux")
	if sklep and sklep:IsA("ScreenGui") and sklep.Enabled then
		return true -- gracz kupił w otwartym sklepie: pokaz od razu, cokolwiek robi kamera pod oknem
	end
	return hud ~= nil and hud:IsA("ScreenGui") and hud.Enabled and (bezKamery or kamera ~= nil and kamera.CameraType == Enum.CameraType.Custom)
end

local kolejka: { Odslona } = {}
local pilnuje = false
function O.pokaz(d: Odslona)
	table.insert(kolejka, d)
	if pilnuje then
		return
	end
	pilnuje = true
	task.spawn(function()
		local tKamery = os.clock()
		while #kolejka > 0 do
			if not wolnyEkran(true) then
				tKamery = os.clock()
			end
			if wolnyEkran(false) or os.clock() - tKamery > KAMERA_S then
				local teraz = table.remove(kolejka, 1) :: Odslona
				local ok, blad = pcall(graj, teraz)
				if not ok then
					warn("[OdslonaZakupu] " .. tostring(blad))
					local g = gui
					if g then
						g.Enabled = false
						g:ClearAllChildren()
					end
				end
				tKamery = os.clock()
			end
			task.wait(0.2)
		end
		pilnuje = false
	end)
end

------------------------------------------------------------------ zakupy sklepu: co pokazać i co robi guzik
local Dane = require(Shared:WaitForChild("SklepRobuxDane")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local RaceData = require(Shared:WaitForChild("RaceData")) :: any

-- przedmioty kuźni prosto z serwera do ekwipunku (bez tego nowe części widać dopiero po ponownym wejściu do gry)
local function wczytajEkwipunek(): any
	local klient = script.Parent
	local Kuznia = require(klient:WaitForChild("KuzniaSerwer")) :: any
	local Ekwipunek = require(klient:WaitForChild("EkwipunekStan")) :: any
	local t0 = os.clock()
	while not Kuznia.ekwipunekGotowy and os.clock() - t0 < 60 do
		task.wait(0.5) -- pierwsze wczytanie ekwipunku ma się skończyć przed naszym
	end
	Kuznia.wczytajDoEkwipunku(Ekwipunek)
	return Ekwipunek
end

-- „WEAR IT ALL!”: wybrane przedmioty z plecaka do swoich slotów, dotychczasowe wracają do plecaka. Serwer kuźni i przymierzalnia
-- dostają zmianę same (KuzniaSerwer.synchronizujEkwipunek); odmowę (np. inna klasa) cofają do plecaka.
local function zalozWszystko(pasuje: (uid: string, d: any) -> boolean): number
	local E = wczytajEkwipunek()
	local lista: { { uid: string, slot: string } } = {}
	for _, strona in E.bag do
		for _, uid in strona do
			local d = E.definicja(uid)
			if d and type(d.slot) == "string" and pasuje(uid, d) then
				table.insert(lista, { uid = uid, slot = "Slot_" .. d.slot })
			end
		end
	end
	for _, w in lista do
		local tam = E.equip[w.slot]
		E.wyjmij(w.uid)
		E.equip[w.slot] = w.uid
		if tam then
			E.doPlecaka(tam) -- miejsce zwolnił nowy przedmiot z tej samej zakładki
		end
	end
	if #lista > 0 then
		E.zmieniono()
		O.dzwiek("czar", 0.6)
	end
	return #lista
end

local function klasaNapis(id: string): string
	return string.upper(id)
end

--[[ pokaz po zdarzeniu serwera „przyznano” (karnet, set, mikstura, Diamenty, rasa); jajka mają własną scenkę. true = pokazuję.
	zamknijSklep: woła guzik „WEAR IT ALL!”, żeby gracz zobaczył kota w nowym stroju ]]
-- krótkie opisy pokazu (na karcie sklepu są pełne): jedna linia czytelna na telefonie
local KROTKO: { [string]: string } = { vip = "50 Diamonds and 2X EXP every day!", exp2x = "Double EXP from every fight, forever!",
	autopass = "Tap AUTO: your cat fights by itself!", skippass = "Tap SKIP: see the fight result at once!" }
local MIKSTURY: { [string]: string } = { xp = "Double EXP", gemy = "Double Diamonds from fights and level-ups", staty = "+10% to all stats" }
function O.zakup(p: any, ile: any, zamknijSklep: (() -> ())?): boolean
	local gracz = Players.LocalPlayer
	if type(p) ~= "table" or p.jajek or p.id == "starter" then
		return false
	end
	if p.przedmioty then
		local ikony = require(Shared:WaitForChild("IkonyPrzedmiotow")) :: any
		local Premium = require(script.Parent:WaitForChild("SklepPremium")) :: any
		local kafle: { Kafel } = {}
		local chce: { [string]: boolean } = {}
		for _, id in p.przedmioty do
			chce[id] = true
			table.insert(kafle, { ikona = ikony[id] or "", napis = Premium.napisSlotu(id), rzadkosc = "legendary" })
		end
		local moja = gracz:GetAttribute("Class") == p.klasa
		local brak = #p.przedmioty - (tonumber(ile) or #p.przedmioty)
		O.pokaz({ tytul = p.nazwa .. " SET", ikona = p.ikona, kafle = kafle, otworz = "OPEN!",
			opis = if not moja then "Only a " .. klasaNapis(p.klasa) .. " can wear it. All pieces are in your bag."
				elseif brak > 0 then "Free " .. brak .. (if brak == 1 then " slot" else " slots") .. " in your bag for the rest!"
				else "All " .. #kafle .. " legendary pieces are yours!",
			guzik = if moja then "WEAR IT ALL!" else "NICE!", pozniej = if moja then "LATER" else nil,
			akcja = if moja then function()
				if zamknijSklep then
					zamknijSklep()
				end
				zalozWszystko(function(_uid: string, d: any): boolean
					return chce[d.bazaId] == true
				end)
			end else nil })
		return true
	end
	local rasa: any = nil
	for _, r in RaceData.Races or {} do
		if r.przepustka == p.id then
			rasa = r
		end
	end
	if rasa then
		local zmien = gracz:GetAttribute("Race") ~= rasa.id
		O.pokaz({ tytul = p.nazwa, ikona = (require(Shared:WaitForChild("RaceIcons")) :: any)[rasa.icon] or "", opis = RaceData.opis(rasa) .. ". Yours forever!",
			guzik = if zmien then "USE IT NOW!" else "NICE!", pozniej = if zmien then "LATER" else nil,
			akcja = if zmien then function()
				local z = RS:FindFirstChild("ChooseRace")
				if z and z:IsA("RemoteEvent") then
					z:FireServer(rasa.id)
					O.dzwiek("czar", 0.6)
				end
			end else nil })
		return true
	end
	local opis = if gracz:GetAttribute("DiamentyZakazane") == true and type(p.opisBezDiamentow) == "string" then p.opisBezDiamentow else KROTKO[p.id] or p.opis
	local tytul, barwa = p.nazwa, nil :: Color3?
	if type(p.boostS) == "number" then
		local b = Dane.BOOSTY[p.boost]
		opis = MIKSTURY[p.boost] .. " for " .. tostring(math.floor((tonumber(ile) or p.boostS) / 60)) .. " min of play!"
		barwa = Color3.fromHex(b.kolor)
	elseif type(p.gemy) == "number" then
		tytul = "+" .. Liczby.skrot(tonumber(ile) or p.gemy) .. " DIAMONDS"
		opis = "Spend them in your skill tree!"
		barwa = Color3.fromHex("F0569E")
	end
	O.pokaz({ tytul = tytul, ikona = Icons[p.ikona] or "", opis = opis, barwa = barwa, guzik = "NICE!" })
	return true
end

-- STARTER PACK: broń (nazwa od serwera) i Diamenty; każda część może przyjść osobno
function O.starter(bron: any, gemy: any, zamknijSklep: (() -> ())?)
	task.spawn(function()
		local kafle: { Kafel } = {}
		if type(bron) == "string" then
			local ok, E = pcall(wczytajEkwipunek)
			local d = if ok then E.definicja("STARTER") else nil -- uid broni pakietu w kuźni (SerwerKuzni UID_STARTERA)
			table.insert(kafle, { ikona = if d and d.icon ~= "" then d.icon else Icons.ShopIconStarter, napis = "WEAPON", rzadkosc = "rare" })
		end
		if type(gemy) == "number" then
			table.insert(kafle, { ikona = Icons.ShopIconGemsS, napis = "+" .. Liczby.skrot(gemy), rzadkosc = "epic" })
		end
		if #kafle == 0 then
			return
		end
		local maBron = type(bron) == "string"
		O.pokaz({ tytul = "STARTER PACK", ikona = Icons.ShopIconStarter, kafle = kafle, otworz = "OPEN!",
			opis = (if maBron then bron else "") .. (if maBron and type(gemy) == "number" then " and " else "")
				.. (if type(gemy) == "number" then Liczby.skrot(gemy) .. " Diamonds" else ""),
			guzik = if maBron then "WEAR IT!" else "NICE!", pozniej = if maBron then "LATER" else nil,
			akcja = if maBron then function()
				if zamknijSklep then
					zamknijSklep()
				end
				zalozWszystko(function(uid: string, _d: any): boolean
					return uid == "STARTER"
				end)
			end else nil })
	end)
end

-- czy pokaz trwa albo czeka (jajko i inne scenki mogą poczekać)
function O.trwa(): boolean
	return pilnuje
end

return O
