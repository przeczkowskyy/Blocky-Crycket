--!optimize 2
-- PLAC W KILKU WYGLĄDACH na próbę: jeden układ placu (LobbyDane), a każdy wygląd to osobny moduł z listy WYGLADY.
-- Widać zawsze jeden; moduł innego wczytuje się i buduje dopiero, gdy ktoś go włączy.
-- Na zewnątrz zachowuje się jak zwykłe lobby: nowe, ustaw, mojaZagroda, pokaz, tabliczka, usun, BARWY_ZAGROD.
--   s:wybierz("piksele")   -- nazwa z listy; w Studio przycisk „LOOK” i klawisz L biorą następny wygląd z listy
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local D = require(script.Parent.LobbyDane)
local Swiat = require(script.Parent.Swiat)
-- Nowy wygląd to jeden wiersz. modul: plik z tym samym API co Lobby.luau; laka: niebo i światło łąki zamiast różowych.
local WYGLADY = {
	{ nazwa = "mieszany", modul = "LobbyMieszany", napis = "MIX", laka = true },
	{ nazwa = "klocki", modul = "LobbyKlocki", napis = "BRICKS", laka = true },
	{ nazwa = "piksele", modul = "LobbyPiksele", napis = "PIXEL", laka = true },
	{ nazwa = "candy", modul = "Lobby", napis = "CANDY", laka = false },
}
local START = "mieszany" -- ten widać po wejściu do gry
local NR = {} -- nazwa → miejsce na liście
for i, w in WYGLADY do NR[w.nazwa] = i end
local P = { BARWY_ZAGROD = require(script.Parent:WaitForChild("Lobby")).BARWY_ZAGROD }
P.__index = P

---------------------------------------------------------------- pogoda
local niebo, swiatlo = Swiat.niebo, Swiat.swiatlo
local LAKA = D.Z[1] + 38 -- od tego miejsca w −Z Swiat rysuje już samo niebo łąki
local function pogoda(laka)
	if laka then
		Swiat.niebo = function(z) return niebo(math.min(z, LAKA)) end
		Swiat.swiatlo = function(z) return swiatlo(math.min(z, LAKA)) end
	else
		Swiat.niebo, Swiat.swiatlo = niebo, swiatlo
	end
	Swiat.niebo(Swiat.p.Z)
	local jasnosc, barwa = Swiat.swiatlo(Swiat.p.Z)
	Lighting.Brightness, Lighting.Ambient, Lighting.OutdoorAmbient = jasnosc, barwa, barwa
end

---------------------------------------------------------------- plac
local function napis(wyglad) return "LOOK: " .. WYGLADY[NR[wyglad]].napis .. "  [L]" end
function P.nowe(rodzic)
	local s = setmetatable({ rodzic = rodzic, place = {}, tabl = {}, nr = nil, wyglad = nil, buduje = false }, P)
	s:_wlacz(START)
	if RunService:IsStudio() then s:_przycisk() end
	return s
end
function P:_wlacz(wyglad) -- za pierwszym razem oddaje klatki, bo buduje
	local w = WYGLADY[NR[wyglad]]
	if not self.place[wyglad] then
		local nowy = require(script.Parent:WaitForChild(w.modul)).nowe(self.rodzic)
		self.place[wyglad] = nowy
		nowy:mojaZagroda(self.nr)
		for nr, tekst in self.tabl do nowy:tabliczka(nr, tekst or nil) end
	end
	self.wyglad = wyglad
	for n, plac in self.place do plac:pokaz(n == wyglad) end
	pogoda(w.laka)
end
function P:wybierz(wyglad)
	if self.buduje or wyglad == self.wyglad or not NR[wyglad] then return end
	self.buduje = true
	if self.napis then self.napis.Text = "LOADING..." end
	task.spawn(function()
		local ok, blad = xpcall(function() self:_wlacz(wyglad) end, debug.traceback)
		self.buduje = false
		if not ok then warn(blad) end
		if self.napis then self.napis.Text = napis(self.wyglad) end
	end)
end
function P:ustaw(t, dt, stan)
	self.place[self.wyglad]:ustaw(t, dt, stan)
	if self.gui then
		local tryb = workspace:GetAttribute("Tryb")
		local widac = tryb == "lobby" or tryb == "trening"
		if self.gui.Enabled ~= widac then self.gui.Enabled = widac end
	end
end
function P:pokaz(tak) self.place[self.wyglad]:pokaz(tak) end
function P:mojaZagroda(nr)
	self.nr = nr
	for _, plac in self.place do plac:mojaZagroda(nr) end
end
function P:tabliczka(nr, tekst)
	self.tabl[nr] = tekst or false
	for _, plac in self.place do plac:tabliczka(nr, tekst) end
end
function P:usun()
	for _, plac in self.place do plac:usun() end
	table.clear(self.place)
	Swiat.niebo, Swiat.swiatlo = niebo, swiatlo
	if self.gui then self.gui:Destroy() end
end

---------------------------------------------------------------- przełącznik do oceny wyglądu, tylko w Studio
function P:_przycisk()
	local gui = Instance.new("ScreenGui")
	gui.Name, gui.ResetOnSpawn, gui.DisplayOrder = "WygladPlacu", false, -1 -- pod oknami gry
	local b = Instance.new("TextButton")
	b.AnchorPoint, b.Position, b.Size = Vector2.new(1, 0), UDim2.new(1, -12, 0, 6), UDim2.fromOffset(150, 28)
	b.BackgroundColor3, b.BackgroundTransparency, b.BorderSizePixel = Color3.fromRGB(42, 20, 80), 0.25, 0
	b.Font, b.TextSize, b.TextColor3, b.Text = Enum.Font.FredokaOne, 15, Color3.fromRGB(255, 236, 170), napis(self.wyglad)
	local r = Instance.new("UICorner")
	r.CornerRadius, r.Parent = UDim.new(0, 8), b
	b.Parent = gui
	local kon = Instance.new("InputContext")
	kon.Name, kon.Priority = "WygladPlacu", 1000
	local a = Instance.new("InputAction")
	a.Name, a.Type, a.Parent = "Przelacz", Enum.InputActionType.Bool, kon
	for _, w in { { KeyCode = Enum.KeyCode.L }, { UIButton = b } } do
		local q = Instance.new("InputBinding")
		for n, v in w do q[n] = v end
		q.Parent = a
	end
	a.Pressed:Connect(function() self:wybierz(WYGLADY[NR[self.wyglad] % #WYGLADY + 1].nazwa) end)
	kon.Parent = gui
	self.gui, self.napis = gui, b
	gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
end
return P
