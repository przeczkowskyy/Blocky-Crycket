-- Klocki interfejsu: obrazy (całe pliki z Grafiki albo części wspólnych obrazów z Atlas), napisy z obrysem, przyciski, sterowanie.
local TweenService = game:GetService("TweenService")
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local OBR = require(Crycket:WaitForChild("Grafiki"))
local ATLAS = require(Crycket:WaitForChild("Atlas"))
local RGB, UO, US, V2 = Color3.fromRGB, UDim2.fromOffset, UDim2.fromScale, Vector2.new
local B = {}
B.FONT, B.BIEL, B.ATRAMENT, B.SZARY = Enum.Font.FredokaOne, RGB(255, 250, 255), RGB(42, 20, 80), RGB(118, 108, 150)
B.ZLOTO, B.ZIELEN, B.CZERWIEN, B.BLEKIT = RGB(255, 222, 96), RGB(150, 240, 110), RGB(255, 128, 120), RGB(150, 220, 255)

function B.nowy(klasa, wl, rodzic)
	local x = Instance.new(klasa)
	for k, v in wl do x[k] = v end
	x.Parent = rodzic
	return x
end
local nowy = B.nowy
function B.rogi(x, r) return nowy("UICorner", { CornerRadius = r }, x) end
function B.ramka(rodzic, wl)
	local n = nowy("Frame", { BackgroundTransparency = 1, BorderSizePixel = 0 }, rodzic)
	for k, v in wl do n[k] = v end
	return n
end
-- Obrys: grubość ciemnej linii wokół liter
function B.napis(rodzic, wl)
	local n = nowy("TextLabel", { BackgroundTransparency = 1, Font = B.FONT, TextColor3 = B.BIEL, TextScaled = true, AnchorPoint = V2(0.5, 0.5) }, rodzic)
	local g = wl.Obrys or 2.5
	wl.Obrys = nil
	for k, v in wl do n[k] = v end
	if g > 0 then nowy("UIStroke", { Color = B.ATRAMENT, Thickness = g }, n) end
	return n
end
-- podmienia obraz; tnij: skala rogów, gdy część ma się rozciągać bez psucia brzegów
function B.dajObraz(n, nazwa, tnij)
	local a = ATLAS[nazwa]
	if not a then
		n.Image, n.ImageRectOffset, n.ImageRectSize = OBR[nazwa] or "", V2(0, 0), V2(0, 0)
		return
	end
	n.Image, n.ImageRectOffset, n.ImageRectSize = OBR[a[1]], V2(a[2], a[3]), V2(a[4], a[5])
	if tnij and a[6] then
		n.ScaleType, n.SliceScale = Enum.ScaleType.Slice, tnij
		n.SliceCenter = Rect.new(a[6][1], a[6][2], a[4] - a[6][3], a[5] - a[6][4])
	end
end
function B.obraz(rodzic, nazwa, wl)
	local n = nowy("ImageLabel", { BackgroundTransparency = 1, AnchorPoint = V2(0.5, 0.5), ScaleType = Enum.ScaleType.Fit }, rodzic)
	local tnij = wl.Tnij
	wl.Tnij = nil
	B.dajObraz(n, nazwa, tnij)
	for k, v in wl do n[k] = v end
	return n
end
-- przycisk z grafiki; lekko się wciska
function B.guzik(rodzic, nazwa, wl)
	local n = nowy("ImageButton", { BackgroundTransparency = 1, AnchorPoint = V2(0.5, 0.5), ScaleType = Enum.ScaleType.Fit, AutoButtonColor = false }, rodzic)
	local tnij = wl.Tnij
	wl.Tnij = nil
	B.dajObraz(n, nazwa, tnij)
	for k, v in wl do n[k] = v end
	local sk = nowy("UIScale", {}, n)
	local function do_(x) TweenService:Create(sk, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = x }):Play() end
	n.MouseEnter:Connect(function() do_(1.05) end)
	n.MouseLeave:Connect(function() do_(1) end)
	n.InputBegan:Connect(function(w) if w.UserInputType == Enum.UserInputType.MouseButton1 or w.UserInputType == Enum.UserInputType.Touch then do_(0.92) end end)
	n.InputEnded:Connect(function() do_(1) end)
	n.SelectionGained:Connect(function() do_(1.07) end)
	n.SelectionLost:Connect(function() do_(1) end)
	return n
end
function B.podskok(x, od)
	local sk = x:FindFirstChildOfClass("UIScale") or nowy("UIScale", {}, x)
	sk.Scale = od
	TweenService:Create(sk, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
end
function B.drgnij(x)
	local p = x.Position
	task.spawn(function()
		for q = 1, 10 do
			x.Position = p + UO(8 * math.sin(q * 1.9) * (1 - q / 10), 0)
			task.wait()
		end
		x.Position = p
	end)
end
-- mniej więcej tak szeroki jest napis tej wysokości (czcionka gry); wystarcza, żeby ustawić ikonę obok liczby bez czekania na silnik
local WASKIE = { ["."] = 0.24, [","] = 0.24, [" "] = 0.24, ["1"] = 0.40, ["I"] = 0.28, ["/"] = 0.40, ["M"] = 0.72, ["W"] = 0.78 }
function B.szerokosc(tekst, wys)
	local s = 0
	for _, c in utf8.codes(tekst) do s += WASKIE[utf8.char(c)] or 0.52 end
	return s * wys
end
-- klawisz: biały kwadracik z literą
function B.klawisz(rodzic, tekst, wl)
	local k = B.ramka(rodzic, { AnchorPoint = V2(0.5, 0.5), BackgroundTransparency = 0, BackgroundColor3 = B.BIEL, Size = UO(26, 24) })
	for n, v in wl do k[n] = v end
	B.rogi(k, UDim.new(0, 7))
	nowy("UIStroke", { Color = B.ATRAMENT, Thickness = 2.5 }, k)
	local t = B.napis(k, { Text = tekst, Position = US(0.5, 0.5), Size = US(0.84, 0.86), Obrys = 0, TextColor3 = B.ATRAMENT, ZIndex = k.ZIndex + 1 })
	return k, t
end

---------------------------------------------------------------- sterowanie: te same akcje z klawiatury, pada i dotyku
B.konteksty = {}
function B.kontekst(nazwa, waga)
	local k = nowy("InputContext", { Name = nazwa, Priority = waga, Enabled = false }, nil)
	B.konteksty[nazwa] = k
	return k
end
function B.akcja(kon, nazwa, klawisze, przycisk)
	local a = nowy("InputAction", { Name = nazwa, Type = Enum.InputActionType.Bool }, kon)
	for _, k in klawisze do nowy("InputBinding", { KeyCode = k }, a) end
	if przycisk then nowy("InputBinding", { UIButton = przycisk }, a) end
	return a.Pressed
end
return B
