-- Ekran gry: rząd pięciu skilli u góry, wynik, duży okrągły przycisk skilla przy prawym kciuku, podpowiedź i przejście w scenę.
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local TweenService = game:GetService("TweenService")
local RGB, U2, UO = Color3.fromRGB, UDim2.new, UDim2.fromOffset
local I = {}
local FONT, BIEL, ATRAMENT = Enum.Font.FredokaOne, RGB(255, 250, 255), RGB(48, 24, 84)

local function nowy(klasa, wl, rodzic)
	local x = Instance.new(klasa)
	for k, v in wl do x[k] = v end
	x.Parent = rodzic
	return x
end
local function rogi(x, r) return nowy("UICorner", { CornerRadius = r }, x) end
local function obrys(x, kolor, g) return nowy("UIStroke", { Color = kolor, Thickness = g, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, x) end
local function napis(rodzic, wl)
	local n = nowy("TextLabel", { BackgroundTransparency = 1, Font = FONT, TextColor3 = BIEL, TextScaled = true }, rodzic)
	local g = wl.Obrys or 2.5
	wl.Obrys = nil
	for k, v in wl do n[k] = v end
	nowy("UIStroke", { Color = ATRAMENT, Thickness = g }, n)
	return n
end

local gui = nowy("ScreenGui", { Name = "Crycket11", ResetOnSpawn = false, ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets, DisplayOrder = 5 }, nil)
local przejscie = nowy("ScreenGui", { Name = "Przejscie", ResetOnSpawn = false, ScreenInsets = Enum.ScreenInsets.None, DisplayOrder = 50 }, nil)

---------------------------------------------------------------- sterowanie: te same akcje dla klawiatury, pada i dotyku
local kontekst = nowy("InputContext", { Name = "Mecz", Priority = 2000 }, nil)
local function akcja(nazwa, klawisze, przycisk)
	local a = nowy("InputAction", { Name = nazwa, Type = Enum.InputActionType.Bool }, kontekst)
	for _, k in klawisze do nowy("InputBinding", { KeyCode = k }, a) end
	if przycisk then nowy("InputBinding", { UIButton = przycisk }, a) end
	return a
end

---------------------------------------------------------------- rząd skilli
local rzad = nowy("Frame", { Name = "Skille", AnchorPoint = Vector2.new(0.5, 0), Position = U2(0.5, 0, 0, 6), Size = UO(5 * 66 + 4 * 10, 66), BackgroundTransparency = 1 }, gui)
nowy("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, 10), SortOrder = Enum.SortOrder.LayoutOrder, VerticalAlignment = Enum.VerticalAlignment.Center }, rzad)
local nazwa = napis(gui, { Name = "NazwaSkilla", AnchorPoint = Vector2.new(0.5, 0), Position = U2(0.5, 0, 0, 78), Size = UO(320, 24), Text = "" })
local kafle = {}
local KLAWISZE = { Enum.KeyCode.One, Enum.KeyCode.Two, Enum.KeyCode.Three, Enum.KeyCode.Four, Enum.KeyCode.Five }
function I.skille(lista, wybierz)
	for i, s in lista do
		local k = nowy("TextButton", { Name = s.id, LayoutOrder = i, Size = UO(66, 66), Text = "", AutoButtonColor = false, BackgroundColor3 = BIEL }, rzad)
		rogi(k, UDim.new(0, 18))
		nowy("UIGradient", { Color = ColorSequence.new(s.a, s.b), Rotation = 65 }, k)
		local o = obrys(k, BIEL, 3)
		local sk = nowy("UIScale", {}, k)
		napis(k, { Text = s.znak, AnchorPoint = Vector2.new(0.5, 0.5), Position = U2(0.5, 0, 0.47, 0), Size = U2(0.78, 0, 0.78, 0), Obrys = 3 })
		local nr = napis(k, { Name = "Klawisz", Text = tostring(i), AnchorPoint = Vector2.new(0.5, 0.5), Position = U2(1, -9, 1, -9), Size = UO(18, 18), Obrys = 2 })
		local a = akcja("Skill" .. i, { KLAWISZE[i] }, k)
		a.Pressed:Connect(function() wybierz(i) end)
		kafle[i] = { k = k, o = o, sk = sk, nr = nr, s = s }
	end
	akcja("Poprzedni", { Enum.KeyCode.ButtonL1 }).Pressed:Connect(function() wybierz(-1) end)
	akcja("Nastepny", { Enum.KeyCode.ButtonR1 }).Pressed:Connect(function() wybierz(0) end)
end

---------------------------------------------------------------- wynik
local function pastylka(x, kotwica, kolor, tekst)
	local f = nowy("Frame", { AnchorPoint = Vector2.new(kotwica, 0), Position = x, Size = UO(132, 40), BackgroundColor3 = kolor }, gui)
	rogi(f, UDim.new(0.5, 0))
	obrys(f, BIEL, 3)
	napis(f, { Text = tekst, Position = UO(14, 9), Size = UO(66, 22), TextXAlignment = Enum.TextXAlignment.Left, Obrys = 2 })
	return napis(f, { Text = "0", AnchorPoint = Vector2.new(1, 0), Position = U2(1, -14, 0, 5), Size = UO(40, 30), TextXAlignment = Enum.TextXAlignment.Right })
end
local gole = pastylka(U2(1, -14, 0, 8), 1, RGB(240, 88, 186), "GOALS")
local obrony = pastylka(U2(1, -14, 0, 56), 1, RGB(86, 128, 240), "SAVES")
function I.wynik(g, o)
	for _, w in { { gole, g }, { obrony, o } } do
		if w[1].Text ~= tostring(w[2]) then
			w[1].Text = tostring(w[2])
			local sk = w[1]:FindFirstChildOfClass("UIScale") or nowy("UIScale", {}, w[1])
			sk.Scale = 1.9
			TweenService:Create(sk, TweenInfo.new(0.5, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		end
	end
end

---------------------------------------------------------------- przycisk skilla: wypełnia się od dołu jak płyn
local ROZM = 128
local okrag = nowy("TextButton", { Name = "Odpal", AnchorPoint = Vector2.new(1, 1), Position = U2(1, -26, 1, -22), Size = UO(ROZM, ROZM), Text = "", AutoButtonColor = false, BackgroundColor3 = BIEL }, gui)
rogi(okrag, UDim.new(0.5, 0))
local ring = obrys(okrag, BIEL, 5)
local plyn = nowy("UIGradient", { Rotation = 90 }, okrag)
local okragSk = nowy("UIScale", {}, okrag)
local znak = napis(okrag, { Name = "Znak", AnchorPoint = Vector2.new(0.5, 0.5), Position = U2(0.5, 0, 0.41, 0), Size = U2(0.60, 0, 0.60, 0), Text = "", Obrys = 4 })
local stan = napis(okrag, { Name = "Stan", AnchorPoint = Vector2.new(0.5, 0.5), Position = U2(0.5, 0, 0.80, 0), Size = U2(0.70, 0, 0.19, 0), Text = "" })
local klaw = napis(okrag, { Name = "Klawisz", AnchorPoint = Vector2.new(0.5, 0.5), Position = U2(0.12, 0, 0.12, 0), Size = UO(34, 34), Text = "E", Obrys = 3 })
local fala = nowy("Frame", { Name = "Fala", AnchorPoint = Vector2.new(0.5, 0.5), Position = U2(0.5, 0, 0.5, 0), Size = U2(1, 0, 1, 0), BackgroundTransparency = 1 }, okrag)
rogi(fala, UDim.new(0.5, 0))
local falaO = obrys(fala, BIEL, 6)
local odpal = akcja("Odpal", { Enum.KeyCode.E, Enum.KeyCode.Space, Enum.KeyCode.ButtonX, Enum.KeyCode.ButtonR2 }, okrag)
I.odpal = odpal.Pressed

local rada = napis(gui, { Name = "Rada", AnchorPoint = Vector2.new(0.5, 1), Position = U2(0.5, 0, 1, -26), Size = UO(420, 30), Text = "" })
local wybrany
function I.wybrany(i)
	wybrany = kafle[i].s
	for q, k in kafle do
		k.o.Color = if q == i then RGB(255, 236, 120) else BIEL
		k.o.Thickness = if q == i then 5 else 3
		TweenService:Create(k.sk, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = if q == i then 1.12 else 0.9 }):Play()
	end
	nazwa.Text, nazwa.TextColor3 = wybrany.nazwa, wybrany.swiatlo
	znak.Text = wybrany.znak
end
-- ladunek 0–1, pilka: kotek ma piłkę, gotowy: scena zbudowana i naładowane
local bylaRada = ""
function I.odswiez(t, ladunek, pilka, gotowy, budowa)
	if not wybrany then return end
	local l = math.clamp(ladunek, 0, 1)
	local g = math.clamp(1 - l + 0.012 * math.sin(t * 5), 0.004, 0.97) -- poziom płynu lekko faluje
	local a, b, c = wybrany.a, wybrany.b, wybrany.ciemny
	plyn.Color = if gotowy
		then ColorSequence.new(a:Lerp(BIEL, 0.25 + 0.2 * math.sin(t * 7)), b)
		else ColorSequence.new({ ColorSequenceKeypoint.new(0, c:Lerp(b, 0.2)), ColorSequenceKeypoint.new(g, c), ColorSequenceKeypoint.new(math.min(0.98, g + 0.015), a:Lerp(BIEL, 0.35)), ColorSequenceKeypoint.new(1, b) })
	stan.Text = if gotowy then "SHOOT!" elseif l >= 1 and budowa then "READY..." else string.format("%d%%", l * 100)
	okragSk.Scale = if gotowy then 1.06 + 0.05 * math.sin(t * 7) else if pilka then 1 else 0.86
	znak.TextTransparency = if pilka or gotowy then 0 else 0.35
	ring.Color = if gotowy then RGB(255, 240, 140) else BIEL
	local f = (t * 1.1) % 1
	fala.Size = U2(1 + 0.45 * f, 0, 1 + 0.45 * f, 0)
	falaO.Color, falaO.Transparency = wybrany.swiatlo, if gotowy then f else 1
	local r = if gotowy then "" elseif not pilka then "WALK UP TO THE BALL" elseif l < 1 then "DRIBBLE TO CHARGE " .. wybrany.nazwa else ""
	if r ~= bylaRada then bylaRada, rada.Text = r, r end
end
local function klawisz()
	local p = UserInputService.PreferredInput
	klaw.Visible = p ~= Enum.PreferredInput.Touch
	klaw.Text = if p == Enum.PreferredInput.Gamepad then "X" else "E"
	for _, k in kafle do k.nr.Visible = p == Enum.PreferredInput.KeyboardAndMouse end
end
UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(klawisz)

-- mały ekran telefonu: wszystko trochę mniejsze
local skala = nowy("UIScale", {}, nil)
local function dopasuj()
	local v = workspace.CurrentCamera.ViewportSize
	skala.Scale = math.clamp(math.min(v.Y / 560, v.X / 900), 0.72, 1.5)
end

---------------------------------------------------------------- pomijanie sceny
local pomin = nowy("TextButton", { Name = "Pomin", AnchorPoint = Vector2.new(1, 0), Position = U2(1, -14, 0, 10), Size = UO(88, 38), Text = "", AutoButtonColor = false, BackgroundColor3 = RGB(40, 24, 70), BackgroundTransparency = 0.45, Visible = false }, gui)
rogi(pomin, UDim.new(0.5, 0))
obrys(pomin, BIEL, 2)
napis(pomin, { Text = "SKIP", AnchorPoint = Vector2.new(0.5, 0.5), Position = U2(0.5, 0, 0.5, 0), Size = U2(0.8, 0, 0.5, 0), Obrys = 2 })
local aPomin = akcja("Pomin", { Enum.KeyCode.Q, Enum.KeyCode.ButtonB }, pomin)
I.pomin = aPomin.Pressed
function I.tryb(scena) -- podczas sceny znika wszystko poza SKIP
	for _, x in gui:GetChildren() do
		if x:IsA("GuiObject") then x.Visible = if x == pomin then scena else not scena end
	end
end

---------------------------------------------------------------- przejście: skośne pasy w barwach skilla zakrywają ekran, a potem odjeżdżają
local pasy = {}
for i = 1, 4 do
	pasy[i] = nowy("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Size = U2(0.62, 0, 2.2, 0), Rotation = 16, BorderSizePixel = 0, Visible = false }, przejscie)
	nowy("Frame", { AnchorPoint = Vector2.new(0.5, 0), Position = U2(1, 0, 0, 0), Size = U2(0, 10, 1, 0), BorderSizePixel = 0, BackgroundColor3 = BIEL }, pasy[i])
end
function I.pas(x, s) -- x: 0 pusto, 1 ekran zakryty, 2 pusto
	for i, p in pasy do
		p.Visible = x > 0 and x < 2
		p.BackgroundColor3 = ({ s.ciemny, s.b, s.a, s.ciemny })[i]
		local cel = (i - 0.5) / 4 * 1.5 - 0.25
		local o = 0.10 * i
		local w = math.clamp((x - 0.35 * (1 - i / 4)) / 0.65, 0, 1)
		local z = math.clamp((x - 1 - 0.35 * (1 - i / 4)) / 0.65, 0, 1)
		p.Position = U2(if x <= 1 then cel - (1 - w) ^ 2 * (2.0 + o) else cel + z ^ 2 * (2.0 + o), 0, 0.5, 0)
	end
end

function I.start()
	skala.Parent = gui
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(dopasuj)
	dopasuj()
	klawisz()
	local pg = Players.LocalPlayer:WaitForChild("PlayerGui")
	kontekst.Parent = pg
	gui.Parent, przejscie.Parent = pg, pg
end
return I
