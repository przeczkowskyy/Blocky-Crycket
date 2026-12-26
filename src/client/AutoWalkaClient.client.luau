--[[
	AutoWalkaClient — przycisk AUTO: seria auto-walki w krainie (D-287, Karol 16.12.2026; agent Karola).

	Serwer decyduje o wszystkim (src/server/AutoWalka.server.luau): ten skrypt tylko prosi o „start” / „stop”
	(ReplicatedStorage/AutoWalkaZdalna) i pokazuje stan z atrybutów gracza: AutoWalka (seria trwa), AutoLicznik,
	AutoLimit (0 = bez limitu — przepustka AUTO PASS), AutoDostepna (nil = zablokowana), AutoPowod (koniec serii).
	Postać do potworów prowadzi klient pakietu potworów (swiat/las_potwory/zrodla/KlientPotworow), który ustawia
	lokalne atrybuty gracza AutoKraina_<kontener> = postać stoi w tej krainie, a brak celu zgłasza lokalnym atrybutem
	AutoKoniecKlienta („powód#czas”) — „stop” z tym powodem wysyła stąd przycisk.

	Przycisk widać w krainie z potworami albo gdy seria trwa — także w walce (OdtwarzaczWalki2 nie chowa ScreenGui
	„AutoWalka”). Napis: „AUTO” (wyłączona), z przepustką seria „AUTO 7/∞”. Zablokowany: kłódka, a po stuknięciu dymek
	i od razu okno zakupu AUTO PASS (D-291: tylko przepustką za Robuxy; Karol 18.12: zakup prawdziwy, po nim seria
	rusza sama). Po starcie serii dymek mówi od razu, gdy w zasięgu są tylko gatunki bez 5 własnych wygranych (n/5).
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
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any

local ZDALNA = "AutoWalkaZdalna"
local CO_S = 0.3
local POZA_KRAINA_S = 4
local ODSTEP_STUKNIEC = 0.6
local DYMEK_S = 3.2
-- Karol 18.12 (zadanie: sklep Robux — prawdziwe zakupy): AUTO PASS jest w sklepie — stuknięcie zablokowanego AUTO
-- otwiera od razu okno zakupu Roblox (src/server/SklepRobux, pozycja "autopass"); po zakupie seria rusza sama
local DYMEK_PRZEPUSTKI = "AUTO FIGHT needs the AUTO PASS!"
local DYMEK_KUPIONA = "AUTO PASS unlocked! AUTO is on."
local SKLEP_ZDALNA = "SklepRobuxZdalna"
local CZEKAJ_NA_ZAKUP_S = 300 -- tyle po stuknięciu zakup AUTO PASS sam włącza serię
local FONT = Enum.Font.LuckiestGuy
local ZIELONY = Color3.fromHex("#3AA848")
local GRANAT = Color3.fromHex("#22305A")
local SZARY = Color3.fromRGB(150, 150, 160)

-- dymek po końcu serii (AutoPowod z serwera); „gracz” = sam wyłączył, bez dymka
local KONIEC = {
	koniec_serii = "AUTO series done!",
	przegrana = "AUTO stopped: you lost a fight",
	pelny_plecak = "AUTO stopped: ingredient bag is full",
	nowe_gatunki = "AUTO stopped: beat each monster 5 times yourself first",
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

-- Paweł 23.12.2026: dymek w stylu Candy (granatowa pigułka, tekst w dziecku „Tekst”) zamiast białego prostokąta
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
local dymek = Male.pigulka(gui, "Granatowa", { Name = "Dymek", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -14, 0.035, 0),
	Size = UDim2.fromOffset(330, 60), Visible = false, ZIndex = 5 })
local dymekTekst = nowy("TextLabel", { Name = "Tekst", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47),
	Size = UDim2.new(1, -40, 0.74, 0), FontFace = Male.LG, TextScaled = true, TextWrapped = true, TextColor3 = Color3.new(1, 1, 1), Text = "", ZIndex = 7 }, dymek)
nowy("UITextSizeConstraint", { MaxTextSize = 24, MinTextSize = 12 }, dymekTekst)
nowy("UIStroke", { Color = Male.INK, Thickness = 2, LineJoinMode = Enum.LineJoinMode.Round }, dymekTekst)

-- rozmiar z wysokości ekranu: telefon ≥ 64 px (palec), duży ekran najwyżej 112 px.
-- Miejsce: poza walką u góry po prawej (pod paskiem Roblox). W walce — D-292 (Karol 16.12.2026: „przycisk AUTO walki
-- przy UI profilu gracza”): przycisk przechodzi do ramki MiejsceAuto okna walki (InterfejsWalki2 układa ją pod
-- portretem gracza, pod zakładką statystyk) i ma jej rozmiar; dymek staje na środku ekranu nad oknem walki
-- (DisplayOrder 104). Okno walki przed zniszczeniem wyjmuje przycisk z ramki (rodzic nil) — wtedy wraca tutaj.
local wWalce = false
-- Karol 22.12 (zadanie: przegląd gry na telefonie): zębatka opcji (HUD/OptionsButton, z 20.12) stoi w tym samym rogu —
-- w krainie AUTO zakrywało ją całą i gracz nie mógł otworzyć opcji (u adminów nie, bo zębatka odsuwa się od ADM).
-- Teraz AUTO staje na lewo od zębatki, a gdy na telefonie otwarta jest szuflada questów (sięga pod ten rząd) — na lewo
-- od szuflady. Odległość liczona od prawej krawędzi HUD (ten sam obszar bezpieczny co tutaj).
local function odPrawej(): number
	local pg = gracz:FindFirstChild("PlayerGui")
	local hud = pg and pg:FindFirstChild("HUD")
	if not (hud and hud:IsA("ScreenGui") and hud.Enabled) then
		return 14
	end
	local prawa = hud.AbsolutePosition.X + hud.AbsoluteSize.X
	local x = 14
	for _, nazwa in { "OptionsButton", "DailyButton" } do -- DailyButton: nagrody dzienne, na lewo od zębatki (D-354)
		local b = hud:FindFirstChild(nazwa)
		if b and b:IsA("GuiObject") and b.Visible and b.AbsoluteSize.X > 2 then
			x = math.max(x, prawa - b.AbsolutePosition.X + 12)
		end
	end
	local szuflada = hud:FindFirstChild("QuestDrawer")
	if CandyOkno.telefon() and szuflada and szuflada:IsA("GuiObject") and szuflada:GetAttribute("Otwarta") == true then
		x = math.max(x, szuflada.AbsoluteSize.X + 12)
	end
	return math.floor(x + 0.5)
end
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
		local x = odPrawej()
		local y = if CandyOkno.telefon() then 0 else 0.035
		przycisk.Position = UDim2.new(1, -x, y, 0)
		dymek.AnchorPoint = Vector2.new(1, 0)
		dymek.Position = UDim2.new(1, -x - bok - 12, y, math.floor(bok * 0.2))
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
	dymekTekst.Text = tekst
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

------------------------------------------------------------ podpowiedź: 5 własnych wygranych z gatunkiem (D-287)
-- Karol 18.12 (zadanie: auto-walka): po starcie serii gracz od razu widzi, czemu postać stoi — gdy w zasięgu serii
-- (90 studs, jak KlientPotworow) są tylko potwory gatunków bez 5 własnych wygranych, dymek mówi, ile brakuje
local ZASIEG_SERII = 90
-- wszystkie krainy, w których klient potworów widzi postać (AutoKraina_<kontener> = true bywa naraz w kilku kontenerach)
local function konteneryKrainy(): { Instance }
	local w = {}
	for nazwa, v in gracz:GetAttributes() do
		if v == true and string.sub(nazwa, 1, 11) == "AutoKraina_" then
			local k = workspace:FindFirstChild(string.sub(nazwa, 12))
			if k then
				table.insert(w, k)
			end
		end
	end
	return w
end
local function zbior(a: any): { [string]: boolean }
	local z = {}
	if type(a) == "string" then
		for x in string.gmatch(a, "[^,]+") do
			z[x] = true
		end
	end
	return z
end
-- nil = jest cel dla serii (albo brak potworów); tekst = czemu seria nie ma celu
local function czemuBezCelu(): string?
	-- Karol 19.12 (D-303): bez warunku własnych wygranych (AutoWymagane = 0) nie ma podpowiedzi „Beat this monster…”
	local wym = gracz:GetAttribute("AutoWymagane")
	if type(wym) == "number" and wym <= 0 then
		return nil
	end
	local postac = gracz.Character
	local hrp = postac and postac:FindFirstChild("HumanoidRootPart")
	if not hrp or not hrp:IsA("BasePart") then
		return nil
	end
	local gotowe = zbior(gracz:GetAttribute("AutoGatunki"))
	local wygrane = {}
	local w = gracz:GetAttribute("AutoWygrane")
	if type(w) == "string" then
		for gat, n in string.gmatch(w, "([^,:]+):(%d+)") do
			wygrane[gat] = tonumber(n)
		end
	end
	local najblizszy, d0 = nil, math.huge
	for _, k in konteneryKrainy() do
		local stan = k:FindFirstChild("Stan")
		for _, cfg in (if stan then stan:GetChildren() else {}) do
			local gat = cfg:GetAttribute("Gatunek")
			local pc = cfg:GetAttribute("Pozycja")
			if cfg:IsA("Configuration") and type(gat) == "string" and typeof(pc) == "Vector3" and cfg:GetAttribute("Straznik") ~= true
				and gat ~= "straznik_lasu" then
				local d = Vector2.new(pc.X - hrp.Position.X, pc.Z - hrp.Position.Z).Magnitude
				if d <= ZASIEG_SERII then
					if gotowe[gat] then
						return nil -- jest potwór, z którym seria walczy
					end
					if d < d0 then
						najblizszy, d0 = gat, d
					end
				end
			end
		end
	end
	if not najblizszy then
		return nil
	end
	local n = math.clamp(wygrane[najblizszy] or 0, 0, 5)
	return string.format("Beat this monster 5 times yourself first: %d/5", n)
end
local function podpowiedzPoStarcie(po: number?)
	task.delay(po or 0.8, function()
		if gracz:GetAttribute("AutoWalka") == true then
			local t = czemuBezCelu()
			if t then
				pokazDymek(t)
			end
		end
	end)
end

-- okno zakupu AUTO PASS (serwer sklepu otwiera je sam; klient podaje tylko id pozycji)
local czekaNaZakup = -math.huge
local function kupPrzepustke()
	local r = RS:FindFirstChild(SKLEP_ZDALNA)
	if not r or not r:IsA("RemoteFunction") then
		return
	end
	czekaNaZakup = os.clock()
	task.spawn(function()
		pcall((r :: RemoteFunction).InvokeServer, r :: RemoteFunction, "kup", "autopass")
	end)
end
-- zakup przyszedł (serwer ustawił AutoPass → AutoDostepna): dymek znika, seria rusza w krainie
gracz:GetAttributeChangedSignal("AutoDostepna"):Connect(function()
	if type(gracz:GetAttribute("AutoDostepna")) == "number" and os.clock() - czekaNaZakup < CZEKAJ_NA_ZAKUP_S then
		czekaNaZakup = -math.huge
		pokazDymek(DYMEK_KUPIONA)
		if wKrainie() and gracz:GetAttribute("AutoWalka") ~= true then
			task.spawn(function()
				local w = prosba("start")
				if type(w) == "table" and w.ok == true then
					podpowiedzPoStarcie(2.4) -- najpierw „AUTO PASS unlocked!”, potem ewentualna podpowiedź
				end
			end)
		end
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
	-- D-291: auto-walka tylko z przepustką AUTO PASS — Karol 18.12: stuknięcie otwiera od razu okno zakupu Roblox
	if type(gracz:GetAttribute("AutoDostepna")) ~= "number" then
		pokazDymek(DYMEK_PRZEPUSTKI)
		kupPrzepustke()
		return
	end
	task.spawn(function()
		local w = prosba("start")
		if type(w) == "table" and w.ok ~= true and w.powod == "zablokowana" then
			pokazDymek(DYMEK_PRZEPUSTKI)
			kupPrzepustke()
		elseif type(w) == "table" and w.ok == true then
			podpowiedzPoStarcie()
		else
			pokazDymek("AUTO is not ready. Try again!") -- każda inna odmowa albo brak odpowiedzi serwera (dawniej cisza)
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

local ostatnieX = 14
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
	-- Karol 22.12: także po zmianie miejsca zębatki albo otwarciu szuflady questów (sprawdzane co CO_S)
	local x = if walka then ostatnieX else odPrawej()
	if walka ~= wWalce or x ~= ostatnieX then
		wWalce = walka
		ostatnieX = x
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
