--!optimize 2
-- PLAC W DWÓCH WYGLĄDACH: klocki (na próbę, LobbyKlocki.luau) i cukierkowy (Lobby.luau). Widać zawsze jeden; drugi buduje się dopiero, gdy ktoś go włączy.
-- Na zewnątrz zachowuje się jak zwykłe lobby: nowe, ustaw, mojaZagroda, pokaz, tabliczka, usun, BARWY_ZAGROD.
--   s:wybierz("klocki" | "candy")   -- w Studio robi to też przycisk „LOOK” i klawisz L
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local Cukierkowy = require(script.Parent:WaitForChild("Lobby"))
local Klockowy = require(script.Parent:WaitForChild("LobbyKlocki"))
local D = require(script.Parent.LobbyDane)
local Swiat = require(script.Parent.Swiat)
local WYGLAD = { klocki = { modul = Klockowy, napis = "BRICKS", drugi = "candy" }, candy = { modul = Cukierkowy, napis = "CANDY", drugi = "klocki" } }
local P = { BARWY_ZAGROD = Cukierkowy.BARWY_ZAGROD }
P.__index = P

---------------------------------------------------------------- pogoda: klockowy plac ma niebo i światło łąki, cukierkowy swoje różowe
local niebo, swiatlo = Swiat.niebo, Swiat.swiatlo
local LAKA = D.Z[1] + 38 -- od tego miejsca w −Z Swiat rysuje już samo niebo łąki
local function pogoda(wyglad)
	if wyglad == "klocki" then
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
function P.nowe(rodzic)
	local s = setmetatable({ rodzic = rodzic, place = {}, tabl = {}, nr = nil, wyglad = nil, buduje = false }, P)
	s:_wlacz("klocki")
	if RunService:IsStudio() then s:_przycisk() end
	return s
end
function P:_wlacz(wyglad) -- za pierwszym razem oddaje klatki, bo buduje
	if not self.place[wyglad] then
		local nowy = WYGLAD[wyglad].modul.nowe(self.rodzic)
		self.place[wyglad] = nowy
		nowy:mojaZagroda(self.nr)
		for nr, tekst in self.tabl do nowy:tabliczka(nr, tekst or nil) end
	end
	self.wyglad = wyglad
	for n, plac in self.place do plac:pokaz(n == wyglad) end
	pogoda(wyglad)
end
function P:wybierz(wyglad)
	if self.buduje or wyglad == self.wyglad then return end
	self.buduje = true
	if self.napis then self.napis.Text = "LOADING..." end
	task.spawn(function()
		local ok, blad = xpcall(function() self:_wlacz(wyglad) end, debug.traceback)
		self.buduje = false
		if not ok then warn(blad) end
		if self.napis then self.napis.Text = "LOOK: " .. WYGLAD[self.wyglad].napis .. "  [L]" end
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
	b.Font, b.TextSize, b.TextColor3, b.Text = Enum.Font.FredokaOne, 15, Color3.fromRGB(255, 236, 170), "LOOK: BRICKS  [L]"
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
	a.Pressed:Connect(function() self:wybierz(WYGLAD[self.wyglad].drugi) end)
	kon.Parent = gui
	self.gui, self.napis = gui, b
	gui.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
end
return P
