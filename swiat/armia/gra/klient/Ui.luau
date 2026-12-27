--!nonstrict
-- Kocia armia: klocki interfejsu. Karton, taśma, cukierkowe guziki i karty z arkuszy (DaneUi), napisy LuckiestGuy.
-- Wszystko w jednostkach, skala dobiera się do ekranu.
local TweenService = game:GetService("TweenService")
local Players = game:GetService("Players")
local Zas = require(script.Parent.Zasoby) :: any
local IK = {} :: any
for _, q in { "DaneIkon", "DaneLazienki", "DaneKotow2", "DaneUi", "DaneKotow3", "DaneKotow4", "DaneWrogow3", "DaneSwiatow3" } do
	local m = script.Parent:FindFirstChild(q)
	if m then
		local d = require(m) :: any
		for k, v in d.ikony or (if q == "DaneIkon" then d else {}) do IK[k] = v end
	end
end
-- wycinki arkuszy: nazwa → { obraz, x, y, szer, wys }
local WYC = {} :: any
do
	local d = require(script.Parent.DaneUi) :: any
	for arkusz, l in { okno = d.okno, guziki = d.guziki, karty = d.karty } do
		for k, v in l do WYC[k] = { Zas["ui_" .. arkusz], v[1], v[2], v[3], v[4] } end
	end
end
local Dz = require(script.Parent.Dzwiek)
local U = {}
local hex = Color3.fromHex
U.hex = hex
U.K = {
	obrys = hex("#2A1633"), papier = hex("#FFF3DC"), krem = hex("#FFE0B0"), zolty = hex("#FFD53D"), pom = hex("#FF9A2E"), ziel = hex("#62DB5E"), nieb = hex("#46B7FF"),
	fiol = hex("#A56BFF"), roz = hex("#FF78AE"), czer = hex("#FF5668"), szary = hex("#B8AEB6"), morski = hex("#1FB5A3"), bialy = Color3.new(1, 1, 1), ciemny = hex("#4B2A5C"), plyta = hex("#2B1838"),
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

-- górny pasek siada na wysokości przycisków Robloksa, w wolnym miejscu na prawo od nich, więc nie zabiera ekranu grze.
-- r = korzeń ekranu, g = pasek (kotwica: środek u góry), z = zegar po jego prawej stronie, maks = pełna szerokość paska
-- fn(y) dostaje pierwszą wolną wysokość pod paskiem
function U.uGory(r, g, z, maks: number, fn)
	local function uloz()
		local t, k = GS.TopbarInset, U.skala
		local szer, wys = r.AbsoluteSize.X / k, t.Height / k
		if szer < 100 then return end
		-- telefon: cały pasek mieści się w wolnym pasie; komputer: pas jest niski, więc pasek wystaje z niego w dół
		local y = if wys >= 58 then -(wys + 54) / 2 else 2 - wys
		local lewo, prawo = (t.Min.X - r.AbsolutePosition.X) / k + 54, szer - 152
		local w = math.clamp(prawo - lewo, 340, maks)
		local x = math.max(lewo + w / 2, math.min(szer / 2, prawo - w / 2))
		g.Size, g.Position = UDim2.fromOffset(w, 54), UDim2.fromOffset(x, y)
		z.Position = UDim2.fromOffset(x + w / 2 + 8, y)
		if fn then fn(math.max(2, y + 60)) end
	end
	uloz()
	r:GetPropertyChangedSignal("AbsoluteSize"):Connect(uloz)
	GS:GetPropertyChangedSignal("TopbarInset"):Connect(uloz)
end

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
function U.jestIkona(nazwa: string): boolean return IK[nazwa] ~= nil end

------------------------------------------------------------------ obrazy z arkuszy
-- wycinki rozciągane: środek i strona, do której dobiera się grubość brzegu
local GUZIK = { Rect.new(46, 46, 274, 118), 168, "wys" }
local KARTA = { Rect.new(30, 30, 206, 205), 236, "szer" }
local PLASTRY = { okno = { Rect.new(115, 115, 905, 763), 1, "stala" }, pasek = { Rect.new(52, 40, 398, 62), 102, "wys" }, tasma = { Rect.new(60, 20, 490, 112), 132, "wys" } } :: any
-- o: size, pos, kotw, z, przycisk, kolor, przezr, brzeg (skala brzegu dla „okno”)
function U.obraz(rodzic, nazwa: string, o)
	o = o or {}
	local q = WYC[nazwa]
	local i = n(if o.przycisk then "ImageButton" else "ImageLabel", { Size = o.size or UDim2.fromScale(1, 1), Position = o.pos or UDim2.new(), AnchorPoint = o.kotw or Vector2.zero, ZIndex = o.z or 2, BackgroundTransparency = 1, ImageColor3 = o.kolor or Color3.new(1, 1, 1), ImageTransparency = o.przezr or 0, Rotation = o.obrot or 0 }, rodzic)
	if o.przycisk then i.AutoButtonColor = false end
	i.Image, i.ImageRectOffset, i.ImageRectSize = q[1], Vector2.new(q[2], q[3]), Vector2.new(q[4], q[5])
	local p = PLASTRY[nazwa] or (if string.sub(nazwa, 1, 2) == "g_" then GUZIK elseif string.sub(nazwa, 1, 2) == "k_" then KARTA else nil)
	if p then
		i.ScaleType, i.SliceCenter = Enum.ScaleType.Slice, p[1]
		if p[3] == "stala" then i.SliceScale = o.brzeg or 0.36
		else
			-- brzeg rośnie razem z elementem, więc mały guzik wygląda jak pomniejszony duży
			local function brzeg()
				local s = i.AbsoluteSize / U.skala
				local w = if p[3] == "wys" then s.Y else s.X
				if w > 1 then i.SliceScale = w / p[2] end
			end
			local wym = if p[3] == "wys" then i.Size.Y else i.Size.X
			if wym.Scale == 0 and wym.Offset > 0 then i.SliceScale = wym.Offset / p[2] else
				brzeg()
				i:GetPropertyChangedSignal("AbsoluteSize"):Connect(brzeg)
			end
		end
	end
	return i
end
function U.zmienObraz(i, nazwa: string)
	local q = WYC[nazwa]
	i.Image, i.ImageRectOffset, i.ImageRectSize = q[1], Vector2.new(q[2], q[3]), Vector2.new(q[4], q[5])
end
-- najbliższy kolor guzika z arkusza
local GUZIKI = { ziel = U.K.ziel, nieb = U.K.nieb, pom = U.K.pom, czer = U.K.czer, fiol = U.K.fiol, zolty = U.K.zolty, roz = U.K.roz, szary = U.K.szary, morski = U.K.morski, krem = U.K.papier }
local OKRAGLE = { pom = U.K.pom, zolty = U.K.zolty, szary = U.K.szary, nieb = U.K.nieb, czer = U.K.czer }
local function najblizszy(l, c: Color3): string
	local naj, o = "szary", math.huge
	for k, v in l do
		local d = (v.R - c.R) ^ 2 + (v.G - c.G) ^ 2 + (v.B - c.B) ^ 2
		if d < o then naj, o = k, d end
	end
	return naj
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
-- ciemna, cicha płytka pod liczby: bez obrysu, żeby nie krzyczała
function U.plytka(rodzic, o)
	return U.pudlo(rodzic, { size = o.size, pos = o.pos, kotw = o.kotw, kolor = o.kolor or U.K.plyta, rog = o.rog or 20, obrys = o.obrys or 0, przezr = o.przezr or 0.28, z = o.z, przycisk = o.przycisk })
end
-- kafel nagrody: duży obrazek i liczba. Zwraca ramę, napis i skalę (startuje od zera, żeby mógł wyskoczyć)
function U.nagroda(rodzic, nr: number, ikona: string, txt: string)
	local k = U.plytka(rodzic, { size = UDim2.fromOffset(142, 108), rog = 20, przezr = 0.86, kolor = hex("#8A5A2B"), z = 4 })
	k.LayoutOrder = nr
	U.ikona(k, ikona, { size = UDim2.new(1, -14, 0.8, 0), pos = UDim2.new(0.5, 0, 0, -6), kotw = Vector2.new(0.5, 0), z = 5 })
	local t = U.tekst(k, txt, 27, { size = UDim2.new(1, -10, 0, 32), pos = UDim2.new(0, 5, 1, -34), z = 6, maks = true })
	return k, t, n("UIScale", { Scale = 0 }, k)
end
-- pasek postępu z arkusza; zwraca { r = rama, w = wypełnienie, ustaw(u) }
function U.pasek(rodzic, o)
	local r = U.obraz(rodzic, "pasek", { size = o.size, pos = o.pos, kotw = o.kotw, z = o.z or 3 })
	local h = o.size.Y.Offset
	local m = h * 0.235
	local tor = n("Frame", { Size = UDim2.new(1, -2 * m, 1, -2 * m), Position = UDim2.fromOffset(m, m), ZIndex = 1 }, r)
	local function pas(kolor, z)
		local f = n("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = kolor, ZIndex = z }, tor)
		U.rog(f, h * 0.27)
		return f
	end
	local w = { r = r, tor = tor }
	if o.biel then w.b = pas(hex("#FFF3DC"), 1) end
	w.w = pas(o.kolor or U.K.ziel, 2)
	U.przejscie(w.w, Color3.new(1, 1, 1), hex("#C4B4CC"))
	local bl = n("Frame", { Size = UDim2.new(1, -h * 0.3, 0.26, 0), Position = UDim2.new(0, h * 0.15, 0.14, 0), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.6, ZIndex = 3 }, w.w)
	U.rog(bl, h * 0.1)
	function w.ustaw(u: number, f) (f or w.w).Size = UDim2.fromScale(math.clamp(u, 0.0001, 1), 1); (f or w.w).Visible = u > 0.002 end
	return w
end
function U.klik(x, fn, bez)
	local s = x:FindFirstChildOfClass("UIScale") or n("UIScale", {}, x)
	x.MouseEnter:Connect(function() if not U.dotyk() then U.ruch(s, 0.1, { Scale = 1.05 }) end end)
	x.MouseLeave:Connect(function() U.ruch(s, 0.12, { Scale = 1 }) end)
	x.MouseButton1Down:Connect(function() U.ruch(s, 0.05, { Scale = 0.93 }) end)
	x.MouseButton1Up:Connect(function() U.ruch(s, 0.22, { Scale = 1 }, Enum.EasingStyle.Back) end)
	x.Activated:Connect(function()
		if not bez then Dz.graj("klik") end
		U.ruch(s, 0.22, { Scale = 1 }, Enum.EasingStyle.Back)
		fn()
	end)
	return s
end
-- cukierkowy przycisk. o: size, pos, kotw, kolor, tekst, roz, ikona, ikonaRoz, fn, pod (mały napis pod spodem), wciecie, z
function U.przycisk(rodzic, o)
	local nazwa = najblizszy(GUZIKI, o.kolor or U.K.ziel)
	local b = U.obraz(rodzic, "g_" .. nazwa, { size = o.size, pos = o.pos, kotw = o.kotw, z = o.z or 2, przycisk = true })
	-- twarz guzika: bez dolnej krawędzi
	local f = n("Frame", { Size = UDim2.fromScale(1, 0.86), Position = UDim2.fromScale(0, 0.02), ZIndex = 1 }, b)
	local w = { b = b, f = f, kk = nazwa }
	local roz = o.roz or 26
	local tw = o.ikona and (o.ikonaRoz or 0.72) or 0
	if o.ikona then
		w.ikona = U.ikona(f, o.ikona, { size = UDim2.fromScale(tw, tw), kotw = Vector2.new(if o.tekst then 0 else 0.5, 0.5), pos = if o.tekst then UDim2.new(0, 12, 0.5, 0) else UDim2.fromScale(0.5, 0.5), z = 3 })
		w.ikona.UIAspectRatioConstraint.DominantAxis = Enum.DominantAxis.Height
	end
	local lewo = if o.ikona then o.wciecie or 54 else 10
	if o.tekst then
		w.t = U.tekst(f, o.tekst, roz, { z = 4, pos = UDim2.new(0, lewo, 0, if o.pod then -9 else 1), size = UDim2.new(1, -(lewo + 10), 1, 0), maks = true })
	end
	if o.pod then w.pod = U.tekst(f, o.pod, o.podRoz or 16, { z = 4, pos = UDim2.new(0, lewo, 1, -(o.podRoz or 16) - 10), size = UDim2.new(1, -(lewo + 10), 0, (o.podRoz or 16) + 5), maks = true }) end
	w.s = U.klik(b, function() if o.fn and not w.wyl then o.fn(w) end end)
	function w.kolor(c)
		local k = najblizszy(GUZIKI, c)
		if w.kk == k then return end
		w.kk = k
		U.zmienObraz(b, "g_" .. k)
	end
	function w.przygas(tak: boolean) b.ImageColor3 = if tak then hex("#A99FB0") else Color3.new(1, 1, 1); if w.t then w.t.TextTransparency = if tak then 0.25 else 0 end end
	return w
end
-- okrągły guzik z kocimi uszami. o: roz (szerokość), pos, kotw, kolor, ikona, ikonaRoz, podpis, podpisRoz, fn, z
function U.uszaty(rodzic, o)
	local r = o.roz or 78
	local nazwa = najblizszy(OKRAGLE, o.kolor or U.K.nieb)
	local b = U.obraz(rodzic, "o_" .. nazwa, { size = UDim2.fromOffset(r, r * 213 / 198), pos = o.pos, kotw = o.kotw, z = o.z or 2, przycisk = true })
	local w = { b = b, kk = nazwa }
	if o.ikona then w.ikona = U.ikona(b, o.ikona, { size = UDim2.fromScale(o.ikonaRoz or 0.62, o.ikonaRoz or 0.62), kotw = Vector2.new(0.5, 0.5), pos = UDim2.fromScale(0.5, 0.54), z = 3 }) end
	if o.podpis then w.t = U.tekst(b, o.podpis, o.podpisRoz or 18, { size = UDim2.new(1, 30, 0, 24), pos = UDim2.new(0.5, 0, 1, -8), kotw = Vector2.new(0.5, 0), z = 8 }) end
	w.s = U.klik(b, function() if o.fn and not w.wyl then o.fn(w) end end, o.cicho)
	function w.kolor(c)
		local k = najblizszy(OKRAGLE, c)
		if w.kk == k then return end
		w.kk = k
		U.zmienObraz(b, "o_" .. k)
	end
	return w
end
-- czerwona kropka „!” na rogu
function U.znaczek(rodzic, o)
	local z = n("Frame", { Size = UDim2.fromOffset(28, 28), AnchorPoint = Vector2.new(0.5, 0.5), Position = o and o.pos or UDim2.new(1, -6, 0, 8), BackgroundColor3 = U.K.czer, ZIndex = 9, Visible = false }, rodzic)
	U.rog(z, 14)
	U.obrys(z, 3)
	local t = U.tekst(z, "!", 20, { z = 10, obrys = 0 })
	return z, t
end
function U.przewijaj(rodzic, o)
	local s = n("ScrollingFrame", { Size = o.size or UDim2.fromScale(1, 1), Position = o.pos or UDim2.new(), CanvasSize = UDim2.new(), AutomaticCanvasSize = if o.poziomo then Enum.AutomaticSize.X else Enum.AutomaticSize.Y, ScrollingDirection = if o.poziomo then Enum.ScrollingDirection.X else Enum.ScrollingDirection.Y, ScrollBarThickness = 8, ScrollBarImageColor3 = hex("#B98A5A"), BackgroundTransparency = 1, ZIndex = o.z or 2 }, rodzic)
	n("UIPadding", { PaddingLeft = UDim.new(0, 6), PaddingRight = UDim.new(0, 12), PaddingTop = UDim.new(0, 6), PaddingBottom = UDim.new(0, 8) }, s)
	return s
end
-- kawałek kolorowej taśmy z napisem. o: size, pos, kotw, kolor, roz, z, obrot
function U.tasma(rodzic, txt: string, o)
	local t = U.obraz(rodzic, "tasma", { size = o.size, pos = o.pos, kotw = o.kotw, kolor = o.kolor or U.K.pom, z = o.z or 6, obrot = o.obrot or -1.5 })
	local m = o.size.Y.Offset * 0.3 -- postrzępione końce taśmy
	return t, U.tekst(t, txt, o.roz or 34, { size = UDim2.new(1, -2 * m, 1, 0), pos = UDim2.fromOffset(m, -1), z = 2, maks = true })
end
-- ikona klasy na ciemnym krążku
function U.klasa(rodzic, kl: string, o)
	local k = U.D.klasy[kl]
	local i = U.ikona(rodzic, k.ikona, { size = o.size, pos = o.pos, kotw = o.kotw, z = o.z or 5 })
	return i
end

------------------------------------------------------------------ okna: karton z uszami, taśma z tytułem, czerwony krzyżyk
local okna = {}
U.otwarte = nil
local warstwa, przyc
function U.budujOkna()
	warstwa = U.ekran("ArmiaOkna", 10, true)
	przyc = n("TextButton", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("#1B0B24"), BackgroundTransparency = 1, Text = "", AutoButtonColor = false, Visible = false, ZIndex = 1 }, warstwa)
	przyc.Activated:Connect(function() U.zamknij() end)
end
-- pudło z kartonu; zwraca ramę i papier w środku. o: size (z ramą), pos, kotw, tytul, kolor, z, uszy (false = bez), ikona
function U.karton(rodzic, o)
	local f = n("TextButton", { Text = "", AutoButtonColor = false, Selectable = false, Size = o.size, Position = o.pos, AnchorPoint = o.kotw or Vector2.new(0.5, 0.5), Visible = o.widac ~= false, ZIndex = o.z or 5, BackgroundTransparency = 1 }, rodzic)
	if o.uszy ~= false then
		U.obraz(f, "uchoL", { size = UDim2.fromOffset(92, 56), pos = UDim2.new(0, 46, 0, 12), kotw = Vector2.new(0, 1), z = 1 })
		U.obraz(f, "uchoP", { size = UDim2.fromOffset(92, 56), pos = UDim2.new(1, -46, 0, 12), kotw = Vector2.new(1, 1), z = 1 })
	end
	local k = U.obraz(f, "okno", { z = 2 })
	local t = n("Frame", { Name = "papier", Size = UDim2.new(1, -72, 1, -84), Position = UDim2.fromOffset(36, 47), ZIndex = 3 }, f)
	local tas, tyt
	if o.tytul then
		local sz = o.tasma or math.max(300, 120 + #o.tytul * 24)
		-- w szerokich oknach długi tytuł odsuwa się w prawo, żeby pasek Robloksa nie zasłaniał jego obrazka
		tas, tyt = U.tasma(f, o.tytul, { size = UDim2.fromOffset(sz, 64), pos = UDim2.new(0.5, if o.size.X.Offset >= 900 then math.max(0, sz / 2 - 143) else 0, 0, 14), kotw = Vector2.new(0.5, 0.5), kolor = o.kolor, roz = 38, z = 6 })
		if o.ikona then U.ikona(tas, o.ikona, { size = UDim2.fromOffset(86, 86), pos = UDim2.new(0, -14, 0.5, -2), kotw = Vector2.new(0.5, 0.5), z = 8, obrot = -8 }) end
	end
	return f, t, tyt, k, tas
end
-- o: tytul, kolor, ikona, w, h, naOtwarcie, naZamkniecie; w.t ma rozmiar o.w-28 × o.h-76
function U.okno(nazwa: string, o)
	local w = { nazwa = nazwa, o = o }
	-- tło okna jest przyciskiem: zwykła ramka przepuszcza dotyk do przyciemnienia i puste miejsce zamykałoby okno
	local f, t, tyt = U.karton(warstwa, { size = UDim2.fromOffset(o.w + 44, o.h + 8), pos = UDim2.new(0.5, 0, 0.5, 20), tytul = o.tytul, kolor = o.kolor, ikona = o.ikona, widac = false })
	f.Name = nazwa
	w.f, w.t, w.tytul = f, t, tyt
	local x = U.obraz(f, "krzyzyk", { size = UDim2.fromOffset(66, 66), pos = UDim2.new(1, 14, 0, -16), kotw = Vector2.new(1, 0), z = 9, przycisk = true })
	U.klik(x, function() U.zamknij() end)
	w.s = n("UIScale", { Scale = 1 }, f)
	okna[nazwa] = w
	return w
end
function U.otworz(nazwa: string, dane, wiecej)
	local w = okna[nazwa]
	if not w then return end
	if U.otwarte and U.otwarte ~= w then U.zamknij(true) end
	U.otwarte = w
	if w.o.naOtwarcie then w.o.naOtwarcie(dane, wiecej) end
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

------------------------------------------------------------------ karty: rama w kolorze rzadkości, obrazek, ikona klasy, napis na dole
local D = require(game:GetService("ReplicatedStorage"):WaitForChild("Armia"):WaitForChild("Dane"))
U.D = D
-- imię bez dopisku „Cat”: krótsze, więc większymi literami
function U.imie(id: string): string return (string.gsub(string.upper(D.koty[id].nazwa), " CAT$", "")) end
local function ramaKarty(rodzic, nazwa: string, o)
	local f = U.obraz(rodzic, nazwa, { size = o.size, pos = o.pos, kotw = o.kotw, z = o.z or 1, przycisk = o.przycisk })
	-- wysokość dolnego pola zależy od szerokości karty (tak jest w arkuszu), więc dzieci liczymy z proporcji
	return f
end
-- pola karty w ułamkach szerokości: obrazek od góry, napis od dołu
local POLE = { bok = 0.1, gora = 0.1, dol = 0.48, napisDol = 0.115, napisWys = 0.31 }
local function szer(o): number? return if o.size and o.size.X.Scale == 0 and o.size.X.Offset > 0 then o.size.X.Offset else nil end
-- układ, który zna szerokość karty (także gdy rozmiar daje siatka)
local function uklad(f, o, fn)
	local w = szer(o)
	if w then fn(w) return end
	local ost = 0
	local function licz2()
		local s = f.AbsoluteSize.X / U.skala
		if s > 1 and math.abs(s - ost) > ost * 0.12 then ost = s; fn(s) end
	end
	licz2()
	f:GetPropertyChangedSignal("AbsoluteSize"):Connect(licz2)
	if ost == 0 then fn(94) end
end
-- o: size, pos, kotw, war, gw, cien (nieznany), przycisk, podpis (dolne pole), podpisKolor, podpisRoz, nazwa (false = bez; inaczej nad dolnym polem albo w nim), nazwaRoz, klasa (false = bez ikony), z
function U.kartaKota(rodzic, id: string, o)
	local k = D.koty[id]
	local war = o.war or 1
	local f = ramaKarty(rodzic, if o.cien then "k_cien" elseif war == 2 then "k_zloty" elseif war == 3 then "k_teczowy" else "k_" .. k.rzadkosc, o)
	local i = U.ikona(f, "kot_" .. id, { kotw = Vector2.new(0.5, 0), z = 2, kwadrat = false })
	if o.cien then i.ImageColor3 = hex("#2A1633"); i.ImageTransparency = 0.15 elseif war == 2 then i.ImageColor3 = hex("#FFE27A") end
	local nazwa = if o.cien then "???" else U.imie(id)
	local dol = o.podpis or (if o.nazwa ~= false then nazwa else nil)
	local td = if dol then U.tekst(f, dol, o.podpisRoz or (if o.podpis then 18 else o.nazwaRoz or 15), { maks = true, z = 4, kolor = if o.podpis then o.podpisKolor or U.K.zolty else nil }) else nil
	local tn = if o.podpis and o.nazwa ~= false then U.tekst(f, nazwa, o.nazwaRoz or 14, { maks = true, z = 4 }) else nil
	local kl = if o.klasa ~= false and not o.cien and k.klasa then U.ikona(f, D.klasy[k.klasa].ikona, { z = 6 }) else nil
	local g = if (o.gw or 0) > 0 then n("Frame", { ZIndex = 7, AnchorPoint = Vector2.new(0.5, 0.5) }, f) else nil
	if g then
		n("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(-0.03, 0) }, g)
		for _ = 1, o.gw do U.ikona(g, "i_gwiazda", { size = UDim2.fromScale(0.21, 1), z = 7 }) end
	end
	uklad(f, o, function(w)
		i.Size = UDim2.new(1, -w * 0.1, 1, -w * (POLE.dol + 0.02))
		i.Position = UDim2.new(0.5, 0, 0, w * 0.06)
		if td then td.Size, td.Position = UDim2.new(1, -w * 0.24, 0, w * 0.27), UDim2.new(0, w * 0.12, 1, -w * (POLE.napisDol + 0.29)) end
		if tn then tn.Size, tn.Position = UDim2.new(1, -w * 0.12, 0, math.max(14, w * 0.17)), UDim2.new(0, w * 0.06, 1, -w * 0.48 - math.max(14, w * 0.17) + 3) end
		if kl then kl.Size, kl.Position = UDim2.fromOffset(w * 0.36, w * 0.36), UDim2.fromOffset(-w * 0.05, -w * 0.05) end
		if g then g.Size, g.Position = UDim2.new(1, 0, 0, w * 0.21), UDim2.new(0.5, 0, 1, -w * 0.05) end
	end)
	return f, i, td, kl
end
-- karta przedmiotu. o: size, pos, kotw, lvl (0 = jeszcze nie znaleziony), przycisk, podpis, podpisKolor, podpisRoz, nazwaRoz, z
function U.rzeczP(id: string): any
	for _, x in D.przedmioty do if x.id == id then return x end end
	return D.przedmioty[1]
end
function U.ikonaRzeczy(id: string): string return if id == "laser" then "laserek" else id end
function U.kartaRzeczy(rodzic, id: string, o)
	local x = U.rzeczP(id)
	local znam = (o.lvl or 0) > 0
	local f = ramaKarty(rodzic, if znam then "k_" .. x.rzadkosc else "k_cien", o)
	local i = U.ikona(f, U.ikonaRzeczy(id), { kotw = Vector2.new(0.5, 0), z = 2, kwadrat = false, obrot = if id == "duck" or id == "dot" then 0 else 14 })
	if not znam then i.ImageColor3 = hex("#2A1633") end
	local dol = o.podpis or (if o.nazwa ~= false then string.upper(x.nazwa) else nil)
	local td = if dol then U.tekst(f, dol, o.podpisRoz or (if o.podpis then 18 else o.nazwaRoz or 15), { maks = true, z = 4, kolor = if o.podpis then o.podpisKolor or U.K.zolty else nil }) else nil
	local tn = if o.podpis and o.nazwa ~= false then U.tekst(f, string.upper(x.nazwa), o.nazwaRoz or 14, { maks = true, z = 4 }) else nil
	uklad(f, o, function(w)
		i.Size = UDim2.new(1, -w * 0.2, 1, -w * 0.58)
		i.Position = UDim2.new(0.5, 0, 0, w * 0.1)
		if td then td.Size, td.Position = UDim2.new(1, -w * 0.24, 0, w * 0.27), UDim2.new(0, w * 0.12, 1, -w * (POLE.napisDol + 0.29)) end
		if tn then tn.Size, tn.Position = UDim2.new(1, -w * 0.12, 0, math.max(14, w * 0.17)), UDim2.new(0, w * 0.06, 1, -w * 0.48 - math.max(14, w * 0.17) + 3) end
	end)
	return f, i
end
function U.szansa(x: number): string
	return "1 in " .. require(game:GetService("ReplicatedStorage").Armia.Rachunki).przecinki(x)
end
-- na wąskich kartach miliony skrócone („1 in 5.81M”), pełna liczba czeka na odsłonę kota; przy częstych jedno miejsce po przecinku
function U.szansaK(x: number): string
	if x < 9.95 then return "1 in " .. (string.gsub(string.format("%.1f", math.max(1, x)), "%.0$", "")) end
	return if x < 1e6 then U.szansa(x) else "1 in " .. require(game:GetService("ReplicatedStorage").Armia.Rachunki).skrot(x)
end
return U
