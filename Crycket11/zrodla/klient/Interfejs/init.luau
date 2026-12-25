-- Interfejs całej gry: warstwy, dopasowanie do ekranu, przejścia. Części: Hud (stałe elementy), Okna (sklepy i plecak), Pokaz (szczęście w locie, kapsuła), Ksiega (notatnik), Admin (panel właściciela), Baza (klocki).
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")
local B = require(script:WaitForChild("Baza"))
local Hud = require(script:WaitForChild("Hud"))
local Okna = require(script:WaitForChild("Okna"))
local Pokaz = require(script:WaitForChild("Pokaz"))
local Ksiega = require(script:WaitForChild("Ksiega"))
local Admin = require(script:WaitForChild("Admin"))
local UO, US, U2, V2, RGB = UDim2.fromOffset, UDim2.fromScale, UDim2.new, Vector2.new, Color3.fromRGB
local min = math.min
local K = Enum.KeyCode
local I = { mnoznik = Hud.mnoznik, B = B }

local function warstwa(nazwa, wciecia, kolejnosc)
	return B.nowy("ScreenGui", { Name = nazwa, ResetOnSpawn = false, ScreenInsets = wciecia, ClipToDeviceSafeArea = false, DisplayOrder = kolejnosc, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, nil)
end
local gui = warstwa("Crycket11", Enum.ScreenInsets.CoreUISafeInsets, 5)
local swiat = warstwa("Swiat", Enum.ScreenInsets.DeviceSafeInsets, 4) -- ten sam układ co WorldToViewportPoint, także na telefonie z wcięciem
local przejscie = warstwa("Przejscie", Enum.ScreenInsets.None, 50)
przejscie.Parent = Players.LocalPlayer:WaitForChild("PlayerGui") -- od razu, bo zasłania też wczytywanie

local hud, pokaz, ksiega = Hud.nowy(gui, swiat), Pokaz.nowy(gui, swiat), Ksiega.nowy(gui)
local okna, admin -- admin: tylko gdy serwer pozwala
I.hud, I.pokaz, I.ksiega = hud, pokaz, ksiega

---------------------------------------------------------------- pomijanie skilla i losowania
local scena = B.ramka(gui, { Name = "Scena", Size = US(1, 1), Visible = false })
local kScena = B.kontekst("Scena", 2000)
local pomin = B.nowy("TextButton", { Name = "Pomin", AnchorPoint = V2(1, 0), Position = U2(1, -14, 0, 10), Size = UO(88, 38), Text = "", AutoButtonColor = false, BackgroundColor3 = RGB(40, 24, 70), BackgroundTransparency = 0.45 }, scena)
B.rogi(pomin, UDim.new(0.5, 0))
B.nowy("UIStroke", { Color = B.BIEL, Thickness = 2, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, pomin)
B.napis(pomin, { Text = "SKIP", Position = US(0.5, 0.5), Size = US(0.8, 0.5), Obrys = 2 })
I.pomin = B.akcja(kScena, "Pomin", { K.Q, K.ButtonB }, pomin)

---------------------------------------------------------------- ekrany
local ekran = ""
function I.wOknie() return (okna ~= nil and okna.otwarte ~= nil) or (admin ~= nil and admin.otwarte) end
local function ustaw()
	local wOknie = I.wOknie()
	hud:ekran(if wOknie or ekran == "scena" or ekran == "notatnik" then "" else ekran)
	scena.Visible = ekran == "scena"
	kScena.Enabled = scena.Visible
	local galka = not wOknie and (ekran == "lobby" or ekran == "boisko")
	if GuiService.TouchControlsEnabled ~= galka then GuiService.TouchControlsEnabled = galka end
	if admin then admin:pokazGuzik((ekran == "lobby" or ekran == "boisko") and okna.otwarte == nil) end
end
function I.ekran(n) -- "lobby" | "boisko" | "scena" | "notatnik" | ""
	if ekran == n then return end
	ekran = n
	if okna and okna.otwarte and n ~= "lobby" and n ~= "boisko" then
		okna.zmiana = 0
		okna:zamknij()
	end
	ustaw()
end
function I.otworz(co, zakl) okna:otworz(co, zakl) end

---------------------------------------------------------------- przejście: skośne pasy zakrywają ekran, a potem odjeżdżają
local pasy = {}
for i = 1, 4 do
	pasy[i] = B.nowy("Frame", { AnchorPoint = V2(0.5, 0.5), Size = US(0.62, 2.2), Rotation = 16, BorderSizePixel = 0, Visible = false }, przejscie)
	B.nowy("Frame", { AnchorPoint = V2(0.5, 0), Position = US(1, 0), Size = U2(0, 10, 1, 0), BorderSizePixel = 0, BackgroundColor3 = B.BIEL }, pasy[i])
end
local wczyt = B.napis(przejscie, { Text = "", Position = US(0.5, 0.5), Size = US(0.6, 0.13), Obrys = 5, ZIndex = 5 })
function I.podpis(tekst) wczyt.Text = tekst or "" end -- duży napis na pasach
function I.pas(x, s) -- x: 0 pusto, 1 ekran zakryty, 2 pusto; s: { a, b, ciemny }
	wczyt.Visible = x > 0.75 and x < 1.25
	for i, p in pasy do
		p.Visible = x > 0 and x < 2
		p.BackgroundColor3 = ({ s.ciemny, s.b, s.a, s.ciemny })[i]
		local cel = (i - 0.5) / 4 * 1.5 - 0.25
		local o = 0.10 * i
		local w = math.clamp((x - 0.35 * (1 - i / 4)) / 0.65, 0, 1)
		local z = math.clamp((x - 1 - 0.35 * (1 - i / 4)) / 0.65, 0, 1)
		p.Position = US(if x <= 1 then cel - (1 - w) ^ 2 * (2.0 + o) else cel + z ^ 2 * (2.0 + o), 0.5)
	end
end

---------------------------------------------------------------- dopasowanie do ekranu i sterowania
local skala, skalaS = B.nowy("UIScale", {}, nil), 1
local function dopasuj()
	local v = workspace.CurrentCamera.ViewportSize
	skalaS = math.clamp(min(v.Y / 580, v.X / 960), 0.62, 1.6)
	skala.Scale = skalaS
	okna:dopasuj(gui.AbsoluteSize.Y / skalaS, gui.AbsoluteSize.X / skalaS)
	if admin then admin:dopasuj(gui.AbsoluteSize.Y / skalaS, gui.AbsoluteSize.X / skalaS, hud.dotyk) end
	ksiega.przes = 0
end
pokaz.skala = function() return skalaS end
ksiega.skala = pokaz.skala
local function sterowanie()
	local p = UserInputService.PreferredInput
	hud:sterowanie(p == Enum.PreferredInput.Touch, p == Enum.PreferredInput.Gamepad)
	ksiega.zalK.Visible = p ~= Enum.PreferredInput.Touch
	ksiega.zalKT.Text = if p == Enum.PreferredInput.Gamepad then "X" else "E"
	ksiega.zalT.Position = US(if p == Enum.PreferredInput.Touch then 0.5 else 0.56, 0.46)
end
-- f: { akcja(nazwa, …), trzymaj(id notatnika), slot(nr), admin = funkcje panelu admina (Admin.luau) albo nil }
function I.start(f)
	okna = Okna.nowe(gui, { akcja = f.akcja, trzymaj = f.trzymaj, otwarto = ustaw, zamknieto = ustaw })
	hud.naSlot = f.slot
	if f.admin then
		f.admin.zmiana = ustaw
		admin = Admin.nowy(gui, f.admin)
	end
	hud.plecak:Connect(function() I.otworz("plecak") end)
	hud.plecak2:Connect(function() I.otworz("plecak", "skille") end)
	skala.Parent = gui
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(dopasuj)
	gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(dopasuj)
	UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(sterowanie)
	local pg = Players.LocalPlayer:WaitForChild("PlayerGui")
	for _, x in B.konteksty do x.Parent = pg end
	gui.Parent, swiat.Parent = pg, pg
	sterowanie()
	dopasuj()
	ustaw()
end
function I.stan(st, klucze)
	hud:stan(st)
	okna:stan(st, klucze)
	if admin then admin:stan(st) end
end
function I.klatka(t, dt)
	hud:klatka(t, dt)
	pokaz:klatka(t)
	ksiega:klatka(t)
end
return I
