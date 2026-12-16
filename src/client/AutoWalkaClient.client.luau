--[[
	AutoWalkaClient — przycisk AUTO: seria auto-walki w krainie (D-287, Karol 16.12.2026; agent Karola).

	Serwer decyduje o wszystkim (src/server/AutoWalka.server.luau): ten skrypt tylko prosi o „start” / „stop”
	(ReplicatedStorage/AutoWalkaZdalna) i pokazuje stan z atrybutów gracza: AutoWalka (seria trwa), AutoLicznik,
	AutoLimit (0 = bez limitu — przepustka AUTO PASS), AutoDostepna (nil = zablokowana), AutoPowod (koniec serii).
	Postać do potworów prowadzi klient pakietu potworów (swiat/las_potwory/zrodla/KlientPotworow), który ustawia
	lokalne atrybuty gracza AutoKraina_<kontener> = postać stoi w tej krainie, a brak celu zgłasza lokalnym atrybutem
	AutoKoniecKlienta („powód#czas”) — „stop” z tym powodem wysyła stąd przycisk.

	Przycisk widać w krainie z potworami albo gdy seria trwa — także w walce (OdtwarzaczWalki2 nie chowa ScreenGui
	„AutoWalka”). Napis: „AUTO” (wyłączona), z przepustką seria „AUTO 7/∞”. Zablokowany: kłódka, a po stuknięciu dymek,
	jak go odblokować — D-291 (Karol 16.12.2026): tylko przepustką AUTO PASS za Robuxy (węzła w drzewku już nie ma).
	Seria poza krainą dłużej niż POZA_KRAINA_S staje (gracz wrócił do miasteczka).
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")

local gracz = Players.LocalPlayer
local Shared = RS:WaitForChild("Shared")
local Icons = require(Shared:WaitForChild("SkillTreeIcons"))
local Kit = require(Shared:WaitForChild("CandyKit"))
local Liczby = require(Shared:WaitForChild("Liczby"))

local ZDALNA = "AutoWalkaZdalna"
local CO_S = 0.3
local POZA_KRAINA_S = 4
local ODSTEP_STUKNIEC = 0.6
local DYMEK_S = 3.2
local DYMEK_PRZEPUSTKI = "AUTO FIGHT needs the AUTO PASS. Coming soon to the shop!"
local FONT = Enum.Font.LuckiestGuy
local ZIELONY = Color3.fromHex("#3AA848")
local GRANAT = Color3.fromHex("#22305A")
local SZARY = Color3.fromRGB(150, 150, 160)

-- dymek po końcu serii (AutoPowod z serwera); „gracz” = sam wyłączył, bez dymka
local KONIEC = {
	koniec_serii = "AUTO series done!",
	przegrana = "AUTO stopped: you lost a fight",
	pelny_plecak = "AUTO stopped: ingredient bag is full",
	nowe_gatunki = "AUTO stopped: win 5 fights with each monster yourself first",
	brak_celu = "AUTO stopped: no monsters nearby",
	zablokowana = "AUTO is locked",
}

------------------------------------------------------------ widok
local function nowy(klasa: string, w: { [string]: any }, rodzic: Instance?): any
	local o = Instance.new(klasa)
	for k, v in w do
		(o :: any)[k] = v
	end
	o.Parent = rodzic
	return o
end

local gui = nowy("ScreenGui", { Name = "AutoWalka", ResetOnSpawn = false, IgnoreGuiInset = false, DisplayOrder = 20,
	ZIndexBehavior = Enum.ZIndexBehavior.Sibling, Enabled = false }, nil)
pcall(function()
	gui.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets
end)

-- przycisk po prawej, pod paskiem Roblox (prawa kolumna HUD-a — szuflada questów — zaczyna się niżej)
local przycisk = nowy("ImageButton", { Name = "Przycisk", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0.035, 0),
	BackgroundTransparency = 1, Image = Icons.HexAutoFight or "", ScaleType = Enum.ScaleType.Fit, AutoButtonColor = false }, gui)
local skala = nowy("UIScale", { Scale = 1 }, przycisk)
local klodka = nowy("ImageLabel", { Name = "Klodka", AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1.02, 0.86),
	Size = UDim2.fromScale(0.42, 0.42), BackgroundTransparency = 1, Image = Kit.Ikona.Klodka, ScaleType = Enum.ScaleType.Fit,
	ZIndex = 3, Visible = false }, przycisk)
local pigulka = nowy("Frame", { Name = "Napis", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0.84, 0),
	Size = UDim2.fromScale(1.25, 0.34), BackgroundColor3 = GRANAT, ZIndex = 2 }, przycisk)
nowy("UICorner", { CornerRadius = UDim.new(0.5, 0) }, pigulka)
nowy("UIStroke", { Color = Color3.new(1, 1, 1), Thickness = 2, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, pigulka)
local napis = nowy("TextLabel", { Name = "Tekst", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.52),
	Size = UDim2.fromScale(0.88, 0.78), BackgroundTransparency = 1, Font = FONT, Text = "AUTO", TextScaled = true,
	TextColor3 = Color3.new(1, 1, 1), ZIndex = 3 }, pigulka)
nowy("UIStroke", { Color = Color3.new(0, 0, 0), Thickness = 1.5 }, napis)

local dymek = nowy("TextLabel", { Name = "Dymek", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0.035, 0),
	Size = UDim2.fromOffset(300, 64), BackgroundColor3 = Color3.new(1, 1, 1), Font = FONT, TextScaled = true,
	TextColor3 = GRANAT, TextWrapped = true, Visible = false, ZIndex = 5, Text = "" }, gui)
nowy("UICorner", { CornerRadius = UDim.new(0, 14) }, dymek)
nowy("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 12), PaddingTop = UDim.new(0, 6),
	PaddingBottom = UDim.new(0, 6) }, dymek)
nowy("UIStroke", { Color = GRANAT, Thickness = 3, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, dymek)

-- rozmiar z wysokości ekranu: telefon ≥ 64 px (palec), duży ekran najwyżej 112 px.
-- Miejsce: poza walką u góry po prawej (pod paskiem Roblox). W walce — D-292 (Karol 16.12.2026: „przycisk AUTO walki
-- przy UI profilu gracza”): przycisk przechodzi do ramki MiejsceAuto okna walki (InterfejsWalki2 układa ją pod
-- portretem gracza, pod zakładką statystyk) i ma jej rozmiar; dymek staje na środku ekranu nad oknem walki
-- (DisplayOrder 104). Okno walki przed zniszczeniem wyjmuje przycisk z ramki (rodzic nil) — wtedy wraca tutaj.
local wWalce = false
local function ulozRozmiar()
	local kamera = workspace.CurrentCamera
	local h = if kamera then kamera.ViewportSize.Y else 720
	local bok = math.clamp(math.floor(h * 0.12), 64, 112)
	local wRamce = przycisk.Parent ~= gui
	if not wRamce then
		przycisk.Size = UDim2.fromOffset(bok, bok)
	end
	local szer = math.clamp(math.floor(h * 0.42), 220, 380)
	dymek.Size = UDim2.fromOffset(szer, math.floor(bok * 0.62))
	if wWalce then
		gui.DisplayOrder = 104
		if not wRamce then
			przycisk.AnchorPoint = Vector2.new(1, 0.5)
			przycisk.Position = UDim2.new(1, -14, 0.45, 0)
		end
		dymek.AnchorPoint = Vector2.new(0.5, 0.5)
		dymek.Position = UDim2.fromScale(0.5, 0.42)
	else
		gui.DisplayOrder = 20
		przycisk.AnchorPoint = Vector2.new(1, 0)
		przycisk.Position = UDim2.new(1, -14, 0.035, 0)
		dymek.AnchorPoint = Vector2.new(1, 0)
		dymek.Position = UDim2.new(1, -14 - bok - 12, 0.035, math.floor(bok * 0.2))
	end
end
ulozRozmiar()
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function()
	ulozRozmiar()
	if workspace.CurrentCamera then
		workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(ulozRozmiar)
	end
end)
if workspace.CurrentCamera then
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(ulozRozmiar)
end

local dymekId = 0
local function pokazDymek(tekst: string)
	dymekId += 1
	local moj = dymekId
	dymek.Text = tekst
	dymek.Visible = true
	task.delay(DYMEK_S, function()
		if moj == dymekId then
			dymek.Visible = false
		end
	end)
end

------------------------------------------------------------ stan
local function wKrainie(): boolean
	for nazwa, v in gracz:GetAttributes() do
		if v == true and string.sub(nazwa, 1, 11) == "AutoKraina_" then
			return true
		end
	end
	return false
end

local puls: Tween? = nil
local function odswiez()
	local trwa = gracz:GetAttribute("AutoWalka") == true
	local dostepna = gracz:GetAttribute("AutoDostepna")
	local otwarta = type(dostepna) == "number"
	klodka.Visible = not otwarta and not trwa
	przycisk.ImageColor3 = if otwarta or trwa then Color3.new(1, 1, 1) else SZARY
	if trwa then
		local n = gracz:GetAttribute("AutoLicznik")
		local limit = gracz:GetAttribute("AutoLimit")
		local ile = Liczby.skrot(if type(n) == "number" then n else 0)
		napis.Text = "AUTO " .. ile .. "/" .. (if type(limit) == "number" and limit > 0 then Liczby.skrot(limit) else "∞")
		pigulka.BackgroundColor3 = ZIELONY
		if not puls then
			skala.Scale = 1
			puls = TS:Create(skala, TweenInfo.new(0.7, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.07 })
			;(puls :: Tween):Play()
		end
	else
		napis.Text = "AUTO"
		pigulka.BackgroundColor3 = GRANAT
		if puls then
			puls:Cancel()
			puls = nil
			skala.Scale = 1
		end
	end
end

for _, a in { "AutoWalka", "AutoLicznik", "AutoLimit", "AutoDostepna" } do
	gracz:GetAttributeChangedSignal(a):Connect(odswiez)
end
gracz:GetAttributeChangedSignal("AutoWalka"):Connect(function()
	if gracz:GetAttribute("AutoWalka") == false then
		local powod = gracz:GetAttribute("AutoPowod")
		local t = type(powod) == "string" and KONIEC[powod]
		if t then
			pokazDymek(t)
		end
	end
end)
odswiez()
gui.Parent = gracz:WaitForChild("PlayerGui")

------------------------------------------------------------ przycisk
local zdalna: RemoteFunction? = nil
local function prosba(polecenie: string, powod: string?): any
	if not zdalna then
		local r = RS:FindFirstChild(ZDALNA)
		zdalna = if r and r:IsA("RemoteFunction") then r else nil
	end
	if not zdalna then
		return nil
	end
	local ok, w = pcall((zdalna :: RemoteFunction).InvokeServer, zdalna :: RemoteFunction, polecenie, powod)
	return if ok then w else nil
end

-- koniec serii zgłoszony przez klienta potworów (brak celu w krainie): lokalny atrybut gracza „powód#czas”
-- (KlientPotworow sam nic nie wysyła do serwera — kontrakt pakietu potworów)
gracz:GetAttributeChangedSignal("AutoKoniecKlienta"):Connect(function()
	local v = gracz:GetAttribute("AutoKoniecKlienta")
	if type(v) ~= "string" or gracz:GetAttribute("AutoWalka") ~= true then
		return
	end
	local powod = string.match(v, "^([%w_]+)#")
	if powod then
		task.spawn(prosba, "stop", powod)
	end
end)

local ostatnieStukniecie = -math.huge
przycisk.Activated:Connect(function()
	local teraz = os.clock()
	if teraz - ostatnieStukniecie < ODSTEP_STUKNIEC then
		return
	end
	ostatnieStukniecie = teraz
	local sc = skala
	if not puls then
		sc.Scale = 0.9
		TS:Create(sc, TweenInfo.new(0.18, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	end
	if gracz:GetAttribute("AutoWalka") == true then
		task.spawn(prosba, "stop", "gracz")
		return
	end
	-- D-291: auto-walka tylko z przepustką AUTO PASS (sklep Robux; dziś pozycja „wkrótce”, D-288)
	if type(gracz:GetAttribute("AutoDostepna")) ~= "number" then
		pokazDymek(DYMEK_PRZEPUSTKI)
		return
	end
	task.spawn(function()
		local w = prosba("start")
		if type(w) == "table" and w.ok ~= true and w.powod == "zablokowana" then
			pokazDymek(DYMEK_PRZEPUSTKI)
		end
	end)
end)

------------------------------------------------------------ widoczność (kraina z potworami albo trwająca seria)
local pozaOd: number? = nil
local playerGui = gracz:WaitForChild("PlayerGui")

-- D-292: przycisk w ramce MiejsceAuto okna walki (gdy jest i przycisk ma być widać), inaczej w swoim ScreenGui
local function umiescPrzycisk(ramka: Instance?)
	if ramka and ramka:IsA("GuiObject") and ramka:IsDescendantOf(playerGui) then
		if przycisk.Parent ~= ramka then
			przycisk.AnchorPoint = Vector2.new(0.5, 0)
			przycisk.Position = UDim2.fromScale(0.5, 0)
			przycisk.Size = UDim2.fromScale(1, 1)
			przycisk.Parent = ramka
		end
	elseif przycisk.Parent ~= gui then
		pcall(function()
			przycisk.Parent = gui
		end)
		ulozRozmiar()
	end
end
-- ramka i wszyscy jej przodkowie do ScreenGui widoczni
local function widocznaWOknie(g: Instance): boolean
	local x: Instance? = g
	while x and not x:IsA("ScreenGui") do
		if x:IsA("GuiObject") and not x.Visible then
			return false
		end
		x = x.Parent
	end
	return x ~= nil
end
przycisk.AncestryChanged:Connect(function()
	if przycisk.Parent == nil then
		task.defer(umiescPrzycisk, nil)
	end
end)

while true do
	local trwa = gracz:GetAttribute("AutoWalka") == true
	local tu = wKrainie()
	gui.Enabled = tu or trwa
	local scena = playerGui:FindFirstChild("TestWalki2Cutscenka") -- okno walki (InterfejsWalki2)
	local walka = scena ~= nil and scena:IsA("ScreenGui") and scena.Enabled
	local ramka = if walka and (tu or trwa) then scena:FindFirstChild("MiejsceAuto", true) else nil
	-- D-292: na karcie wyniku ramka MiejsceAuto jest schowana — gdy seria trwa, przycisk („AUTO n/…”, stuknięcie
	-- = stop) staje wtedy na swoim miejscu z boku ekranu, żeby serię dało się zatrzymać od razu, nie w następnej walce
	if ramka and trwa and not widocznaWOknie(ramka) then
		ramka = nil
	end
	umiescPrzycisk(ramka)
	if walka ~= wWalce then
		wWalce = walka
		ulozRozmiar()
	end
	if trwa and not tu then
		pozaOd = pozaOd or os.clock()
		if os.clock() - (pozaOd :: number) >= POZA_KRAINA_S then
			pozaOd = nil
			task.spawn(prosba, "stop", "gracz")
		end
	else
		pozaOd = nil
	end
	task.wait(CO_S)
end
