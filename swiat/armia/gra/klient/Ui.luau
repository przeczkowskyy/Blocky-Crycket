--!nonstrict
-- Kocia armia: klocki interfejsu. Gruby ciemny obrys, żywe kolory, LuckiestGuy. Wszystko w jednostkach, skala dobiera się do ekranu.
local TweenService = game:GetService("TweenService")
local Players = game:GetService("Players")
local Zas = require(script.Parent.Zasoby) :: any
local IK = require(script.Parent.DaneIkon) :: any
local lazienka = script.Parent:FindFirstChild("DaneLazienki")
if lazienka then for k, v in (require(lazienka) :: any).ikony do IK[k] = v end end
local koty2 = script.Parent:FindFirstChild("DaneKotow2")
if koty2 then for k, v in (require(koty2) :: any).ikony or {} do IK[k] = v end end
local Dz = require(script.Parent.Dzwiek)
local U = {}
local hex = Color3.fromHex
U.hex = hex
U.K = {
	obrys = hex("#2A1633"), papier = hex("#FFF3DC"), krem = hex("#FFE0B0"), zolty = hex("#FFD53D"), pom = hex("#FF9A2E"), ziel = hex("#62DB5E"), nieb = hex("#46B7FF"),
	fiol = hex("#A56BFF"), roz = hex("#FF78AE"), czer = hex("#FF5668"), szary = hex("#B8AEB6"), bialy = Color3.new(1, 1, 1), ciemny = hex("#4B2A5C"),
}
function U.ciemniej(c: Color3, u: number) return c:Lerp(hex("#2A1633"), u) end
local gui = Players.LocalPlayer:WaitForChild("PlayerGui")

function U.n(klasa: string, w, rodzic: Instance?): any
	local x = Instance.new(klasa)
	for k, v in w do (x :: any)[k] = v end
	if x:IsA("GuiObject") then
		if w.BorderSizePixel == nil then x.BorderSizePixel = 0 end
		if w.BackgroundTransparency == nil and w.BackgroundColor3 == nil then x.BackgroundTransparency = 1 end
	end
	if rodzic then x.Parent = rodzic end
	return x
end
local n = U.n

------------------------------------------------------------------ ekrany i skala
local ekrany = {}
local CS = game:GetService("CollectionService")
local MAKS = "ArmiaMaks" -- znacznik ograniczeń rozmiaru: napisy dopasowane do pola rosną razem ze skalą ekranu
U.skala = 1
local function licz()
	local v = workspace.CurrentCamera.ViewportSize
	U.skala = math.clamp(math.min(v.Y / 560, v.X / 1000), 0.5, 1.7)
	for _, e in ekrany do
		e.s.Scale = U.skala
		e.r.Size = UDim2.fromScale(1 / U.skala, 1 / U.skala)
	end
	for _, c in CS:GetTagged(MAKS) do (c :: any).MaxTextSize = math.clamp((c:GetAttribute("Roz") or 20) * U.skala, 9, 100) end
end
function U.ekran(nazwa: string, warstwa: number, calosc: boolean?)
	local g = n("ScreenGui", { Name = nazwa, ResetOnSpawn = false, DisplayOrder = warstwa, IgnoreGuiInset = calosc or false, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, gui)
	if calosc then g.ScreenInsets = Enum.ScreenInsets.None else g.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets end
	local r = n("Frame", { Name = "korzen", Size = UDim2.fromScale(1, 1) }, g)
	local s = n("UIScale", {}, r)
	table.insert(ekrany, { s = s, r = r })
	licz()
	return r, g
end
workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(licz)
-- gałka ruchu i skok na telefonie: chowamy je w scenach i pod oknami, bo tam nic nie robią
local GS = game:GetService("GuiService")
function U.sterowanie(tak: boolean) if GS.TouchControlsEnabled ~= tak then GS.TouchControlsEnabled = tak end end
function U.dotyk(): boolean return game:GetService("UserInputService").PreferredInput == Enum.PreferredInput.Touch end

------------------------------------------------------------------ drobne
function U.rog(x, r: number) return n("UICorner", { CornerRadius = UDim.new(0, r) }, x) end
function U.obrys(x, g: number, k: Color3?) return n("UIStroke", { Thickness = g, Color = k or U.K.obrys, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, x) end
function U.przejscie(x, a: Color3, b: Color3, kat: number?) return n("UIGradient", { Color = ColorSequence.new(a, b), Rotation = kat or 90 }, x) end
function U.ruch(x, t: number, w, styl: Enum.EasingStyle?, kier: Enum.EasingDirection?)
	local a = TweenService:Create(x, TweenInfo.new(t, styl or Enum.EasingStyle.Quad, kier or Enum.EasingDirection.Out), w)
	a:Play()
	return a
end
-- o: kolor, obrys (grubość, 0 = bez), x (wyrównanie), pismo ("drugie"), zawijaj, z
function U.tekst(rodzic, txt: string, roz: number, o)
	o = o or {}
	local t = n("TextLabel", {
		Text = txt, TextSize = roz, FontFace = if o.pismo then Zas.pismo else Zas.czcionka, TextColor3 = o.kolor or U.K.bialy, Size = o.size or UDim2.fromScale(1, 1), Position = o.pos or UDim2.new(),
		AnchorPoint = o.kotw or Vector2.zero, TextXAlignment = o.x or Enum.TextXAlignment.Center, TextYAlignment = o.y or Enum.TextYAlignment.Center, TextWrapped = o.zawijaj or false, RichText = o.rich or false, ZIndex = o.z or 2, BackgroundTransparency = 1,
	}, rodzic)
	local g = if o.obrys == nil then math.max(1.5, roz / 13) else o.obrys
	if g > 0 then n("UIStroke", { Thickness = g, Color = o.kolorObrysu or U.K.obrys, LineJoinMode = Enum.LineJoinMode.Round }, t) end
	if o.maks then
		local naTablicy = rodzic:IsA("SurfaceGui")
		local c = n("UITextSizeConstraint", { MaxTextSize = if naTablicy then math.min(100, roz) else math.clamp(roz * U.skala, 9, 100), MinTextSize = 5 }, t)
		if not naTablicy then c:SetAttribute("Roz", roz); CS:AddTag(c, MAKS) end
		t.TextScaled = true
	end
	return t
end
function U.ikona(rodzic, nazwa: string, o)
	o = o or {}
	local i = n("ImageLabel", { Size = o.size or UDim2.fromScale(1, 1), Position = o.pos or UDim2.new(), AnchorPoint = o.kotw or Vector2.zero, ZIndex = o.z or 2, ScaleType = Enum.ScaleType.Fit, BackgroundTransparency = 1, Rotation = o.obrot or 0 }, rodzic)
	U.zmienIkone(i, nazwa)
	if o.kwadrat ~= false then n("UIAspectRatioConstraint", {}, i) end
	return i
end
function U.zmienIkone(i, nazwa: string)
	local q = IK[nazwa]
	if q then
		i.Image, i.ImageRectOffset, i.ImageRectSize = Zas.ikony[q[1]] or "", Vector2.new(q[2], q[3]), Vector2.new(256, 256)
	else
		i.Image = ""
	end
end
-- pudełko z obrysem i lekkim przejściem koloru
function U.pudlo(rodzic, o)
	local f = n(if o.przycisk then "TextButton" else "Frame", { Size = o.size, Position = o.pos or UDim2.new(), AnchorPoint = o.kotw or Vector2.zero, BackgroundColor3 = o.kolor or U.K.papier, ZIndex = o.z or 1, BackgroundTransparency = o.przezr or 0, ClipsDescendants = o.tnij or false }, rodzic)
	if o.przycisk then f.Text, f.AutoButtonColor = "", false end
	U.rog(f, o.rog or 16)
	if o.obrys ~= 0 then U.obrys(f, o.obrys or 4, o.kolorObrysu) end
	if o.do_ then U.przejscie(f, Color3.new(1, 1, 1), o.do_) end
	return f
end
function U.klik(x, fn, bez)
	local s = x:FindFirstChildOfClass("UIScale") or n("UIScale", {}, x)
	x.MouseEnter:Connect(function() if not U.dotyk() then U.ruch(s, 0.1, { Scale = 1.05 }) end end)
	x.MouseLeave:Connect(function() U.ruch(s, 0.12, { Scale = 1 }) end)
	x.MouseButton1Down:Connect(function() U.ruch(s, 0.05, { Scale = 0.95 }) end)
	x.MouseButton1Up:Connect(function() U.ruch(s, 0.22, { Scale = 1 }, Enum.EasingStyle.Back) end)
	x.Activated:Connect(function()
		if not bez then Dz.graj("klik") end
		U.ruch(s, 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
		fn()
	end)
	return s
end
-- przycisk z dolną krawędzią. o: size, pos, kotw, kolor, tekst, roz, ikona, fn, rog, pod (mały napis pod spodem)
function U.przycisk(rodzic, o)
	local k = o.kolor or U.K.ziel
	local b = n("TextButton", { Size = o.size, Position = o.pos or UDim2.new(), AnchorPoint = o.kotw or Vector2.zero, Text = "", AutoButtonColor = false, BackgroundColor3 = U.ciemniej(k, 0.38), ZIndex = o.z or 2 }, rodzic)
	local r = o.rog or 18
	U.rog(b, r)
	U.obrys(b, o.obrys or 4)
	local f = n("Frame", { Size = UDim2.new(1, 0, 1, -(o.warga or 7)), BackgroundColor3 = k, ZIndex = 1 }, b)
	U.rog(f, r)
	local bl = n("Frame", { Size = UDim2.new(1, -14, 0.34, 0), Position = UDim2.fromOffset(7, 5), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.72, ZIndex = 1 }, f)
	U.rog(bl, r)
	local w = { b = b, f = f }
	local roz = o.roz or 26
	local tw = o.ikona and (o.ikonaRoz or 0.72) or 0
	if o.ikona then
		w.ikona = U.ikona(f, o.ikona, { size = UDim2.fromScale(tw, tw), kotw = Vector2.new(if o.tekst then 0 else 0.5, 0.5), pos = if o.tekst then UDim2.new(0, 10, 0.5, 0) else UDim2.fromScale(0.5, 0.5), z = 3 })
		w.ikona.UIAspectRatioConstraint.DominantAxis = Enum.DominantAxis.Height
	end
	if o.tekst then
		w.t = U.tekst(f, o.tekst, roz, { z = 4, pos = UDim2.new(0, if o.ikona then o.wciecie or 54 else 8, 0, if o.pod then -9 else 1), size = UDim2.new(1, -((if o.ikona then o.wciecie or 54 else 8) + 8), 1, 0), maks = true })
	end
	if o.pod then w.pod = U.tekst(f, o.pod, o.podRoz or 15, { z = 4, pos = UDim2.new(0, if o.ikona then o.wciecie or 54 else 8, 1, -28), size = UDim2.new(1, -((if o.ikona then o.wciecie or 54 else 8) + 8), 0, 20), maks = true }) end
	w.s = U.klik(b, function() if o.fn and not w.wyl then o.fn(w) end end)
	function w.kolor(c)
		if w.kk == c then return end
		w.kk = c
		b.BackgroundColor3, f.BackgroundColor3 = U.ciemniej(c, 0.38), c
	end
	return w
end
-- czerwona kropka „!” na rogu
function U.znaczek(rodzic, o)
	local z = n("Frame", { Size = UDim2.fromOffset(28, 28), AnchorPoint = Vector2.new(0.5, 0.5), Position = o and o.pos or UDim2.new(1, -6, 0, 6), BackgroundColor3 = U.K.czer, ZIndex = 9, Visible = false }, rodzic)
	U.rog(z, 14)
	U.obrys(z, 3)
	local t = U.tekst(z, "!", 20, { z = 10, obrys = 0 })
	return z, t
end
function U.przewijaj(rodzic, o)
	local s = n("ScrollingFrame", { Size = o.size or UDim2.fromScale(1, 1), Position = o.pos or UDim2.new(), CanvasSize = UDim2.new(), AutomaticCanvasSize = if o.poziomo then Enum.AutomaticSize.X else Enum.AutomaticSize.Y, ScrollingDirection = if o.poziomo then Enum.ScrollingDirection.X else Enum.ScrollingDirection.Y, ScrollBarThickness = 8, ScrollBarImageColor3 = U.K.ciemny, BackgroundTransparency = 1, ZIndex = o.z or 2 }, rodzic)
	n("UIPadding", { PaddingLeft = UDim.new(0, 6), PaddingRight = UDim.new(0, 12), PaddingTop = UDim.new(0, 6), PaddingBottom = UDim.new(0, 8) }, s)
	return s
end

------------------------------------------------------------------ okna
local okna = {}
U.otwarte = nil
local warstwa, przyc
function U.budujOkna()
	warstwa = U.ekran("ArmiaOkna", 10, true)
	przyc = n("TextButton", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("#1B0B24"), BackgroundTransparency = 1, Text = "", AutoButtonColor = false, Visible = false, ZIndex = 1 }, warstwa)
	przyc.Activated:Connect(function() U.zamknij() end)
end
-- o: tytul, kolor, ikona, w, h, naOtwarcie, naZamkniecie
function U.okno(nazwa: string, o)
	local w = { nazwa = nazwa, o = o }
	-- tło okna jest przyciskiem: zwykła ramka przepuszcza dotyk do przyciemnienia i puste miejsce zamykałoby okno
	local f = n("TextButton", { Name = nazwa, Text = "", AutoButtonColor = false, Selectable = false, Size = UDim2.fromOffset(o.w, o.h), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0.5, 14), BackgroundColor3 = o.kolor, Visible = false, ZIndex = 5 }, warstwa)
	U.rog(f, 26)
	U.obrys(f, 6)
	local pasy = n("Frame", { Size = UDim2.new(1, 0, 0, 74), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.78, ZIndex = 1 }, f)
	U.rog(pasy, 26)
	n("UIGradient", { Rotation = 90, Transparency = NumberSequence.new(0, 1) }, pasy)
	local t = n("Frame", { Size = UDim2.new(1, -28, 1, -76), Position = UDim2.fromOffset(14, 62), BackgroundColor3 = U.K.papier, ZIndex = 2 }, f)
	U.rog(t, 18)
	U.obrys(t, 4)
	w.f, w.t = f, t
	if o.ikona then U.ikona(f, o.ikona, { size = UDim2.fromOffset(92, 92), pos = UDim2.fromOffset(-16, -26), z = 8, obrot = -8 }) end
	w.tytul = U.tekst(f, o.tytul, 40, { size = UDim2.new(1, -200, 0, 58), pos = UDim2.fromOffset(100, 2), z = 6 })
	U.przycisk(f, { size = UDim2.fromOffset(58, 58), pos = UDim2.new(1, 8, 0, -8), kotw = Vector2.new(1, 0), kolor = U.K.czer, tekst = "X", roz = 30, rog = 18, z = 9, fn = function() U.zamknij() end })
	w.s = n("UIScale", { Scale = 1 }, f)
	okna[nazwa] = w
	return w
end
function U.otworz(nazwa: string, dane)
	local w = okna[nazwa]
	if not w then return end
	if U.otwarte and U.otwarte ~= w then U.zamknij(true) end
	U.otwarte = w
	if w.o.naOtwarcie then w.o.naOtwarcie(dane) end
	przyc.Visible, w.f.Visible = true, true
	U.ruch(przyc, 0.15, { BackgroundTransparency = 0.45 })
	w.s.Scale = 0.7
	U.ruch(w.s, 0.24, { Scale = 1 }, Enum.EasingStyle.Back)
	Dz.graj("okno")
	if U.naOkno then U.naOkno(true) end
end
function U.zamknij(cicho: boolean?)
	local w = U.otwarte
	if not w then return end
	U.otwarte = nil
	if w.o.naZamkniecie then w.o.naZamkniecie() end
	w.f.Visible = false
	przyc.Visible, przyc.BackgroundTransparency = false, 1
	if not cicho then Dz.graj("okno", { tempo = 1.3, glosnosc = 0.6 }) end
	if U.naOkno then U.naOkno(false) end
end

------------------------------------------------------------------ karta kota: tło w kolorze rzadkości, ikona, gwiazdki
local D = require(game:GetService("ReplicatedStorage"):WaitForChild("Armia"):WaitForChild("Dane"))
U.D = D
-- o: size, pos, war, gw, cien (nieznany), przycisk, podpis, podpisKolor, nazwa (false = bez)
function U.kartaKota(rodzic, id: string, o)
	local k = D.koty[id]
	local r = D.rzadkosci[k.rzadkosc]
	local war = o.war or 1
	local tlo = if o.cien then hex("#7D6B87") elseif war == 2 then hex("#FFD23F") elseif war == 3 then Color3.new(1, 1, 1) else hex(r.kolor)
	if k.rzadkosc == "secret" and not o.cien and war == 1 then tlo = hex("#4A2A5E") end
	local f = U.pudlo(rodzic, { size = o.size, pos = o.pos, kotw = o.kotw, kolor = tlo, przycisk = o.przycisk, rog = o.rog or 14, obrys = o.obrys or 4, z = o.z })
	if war == 3 and not o.cien then
		n("UIGradient", { Rotation = 35, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, hex("#FF7B9C")), ColorSequenceKeypoint.new(0.25, hex("#FFD36B")), ColorSequenceKeypoint.new(0.5, hex("#7DF59B")), ColorSequenceKeypoint.new(0.75, hex("#6BC9FF")), ColorSequenceKeypoint.new(1, hex("#D08BFF")) }) }, f)
	else
		n("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), hex("#C9BBD0")) }, f)
	end
	local i = U.ikona(f, "kot_" .. id, { size = UDim2.new(1, -8, if o.nazwa == false then 0.86 else 0.74, 0), pos = UDim2.new(0.5, 0, 0, 2), kotw = Vector2.new(0.5, 0) })
	if o.cien then i.ImageColor3 = hex("#2A1633") elseif war == 2 then i.ImageColor3 = hex("#FFE27A") end
	if o.nazwa ~= false then U.tekst(f, if o.cien then "???" else k.nazwa, o.nazwaRoz or 15, { size = UDim2.new(1, -6, 0, 22), pos = UDim2.new(0, 3, 1, if o.podpis then -42 else -25), maks = true, z = 4 }) end
	if o.podpis then U.tekst(f, o.podpis, o.podpisRoz or 15, { size = UDim2.new(1, -6, 0, 20), pos = UDim2.new(0, 3, 1, -23), maks = true, z = 4, kolor = o.podpisKolor or U.K.zolty }) end
	if (o.gw or 0) > 0 then
		local g = n("Frame", { Size = UDim2.new(1, -8, 0, 18), Position = UDim2.fromOffset(5, 4), ZIndex = 5 }, f)
		n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, Padding = UDim.new(0, -3) }, g)
		for _ = 1, o.gw do U.ikona(g, "i_gwiazda", { size = UDim2.fromOffset(19, 19), z = 6 }) end
	end
	return f, i
end
-- karta przedmiotu. o: size, pos, kotw, lvl (0 = jeszcze nie znaleziony), przycisk, wys (wysokość ikony), podpis, podpisKolor, podpisRoz, nazwaRoz, z
function U.rzeczP(id: string): any
	for _, x in D.przedmioty do if x.id == id then return x end end
	return D.przedmioty[1]
end
function U.ikonaRzeczy(id: string): string return if id == "laser" then "laserek" else id end
function U.kartaRzeczy(rodzic, id: string, o)
	local x = U.rzeczP(id)
	local r = D.rzadkosci[x.rzadkosc]
	local znam = (o.lvl or 0) > 0
	local f = U.pudlo(rodzic, { size = o.size, pos = o.pos, kotw = o.kotw, kolor = if not znam then hex("#7D6B87") elseif x.rzadkosc == "secret" then hex("#4A2A5E") else hex(r.kolor), przycisk = o.przycisk, rog = 14, obrys = o.obrys or 4, z = o.z })
	n("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), hex("#C9BBD0")) }, f)
	local i = U.ikona(f, U.ikonaRzeczy(id), { size = if o.wys then UDim2.new(1, -10, 0, o.wys) else UDim2.new(1, -8, 0.72, 0), pos = UDim2.new(0.5, 0, 0, 4), kotw = Vector2.new(0.5, 0), obrot = if id == "duck" or id == "dot" then 0 else 14 })
	if not znam then i.ImageColor3 = hex("#2A1633") end
	if o.nazwa ~= false then U.tekst(f, x.nazwa, o.nazwaRoz or 15, { size = UDim2.new(1, -6, 0, 22), pos = UDim2.new(0, 3, 1, if o.podpis then -42 else -25), maks = true, z = 4 }) end
	if o.podpis then U.tekst(f, o.podpis, o.podpisRoz or 15, { size = UDim2.new(1, -6, 0, 20), pos = UDim2.new(0, 3, 1, -23), maks = true, z = 4, kolor = o.podpisKolor or U.K.zolty }) end
	return f, i
end
function U.szansa(x: number): string
	return "1 in " .. require(game:GetService("ReplicatedStorage").Armia.Rachunki).przecinki(x)
end
return U
