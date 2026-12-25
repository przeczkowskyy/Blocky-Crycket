-- Notatnik na ekranie: literki wzlatują ze stron, skośny baner skilla wjeżdża, gdy znaki są w drodze, a one siadają po kolei w jego górnej części;
-- pod nimi angielska nazwa, na końcu rzadkość i „1 IN N”. Im rzadszy skill, tym mocniejszy moment. Wszystko jest funkcją czasu.
-- Książkę, kotka i kamerę prowadzi klient/Notatnik.luau.
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local B = require(script.Parent:WaitForChild("Baza"))
local OBR = require(Crycket:WaitForChild("Grafiki"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Wzory = require(Crycket:WaitForChild("Wzory"))
local Skille = require(Crycket:WaitForChild("Skille"))
local UO, US, U2, V2, RGB = UDim2.fromOffset, UDim2.fromScale, UDim2.new, Vector2.new, Color3.fromRGB
local sin, cos, min, max, exp, floor, pi, rad = math.sin, math.cos, math.min, math.max, math.exp, math.floor, math.pi, math.rad
local NK, NS, CS = NumberSequenceKeypoint.new, NumberSequence.new, ColorSequence.new
local K = Enum.KeyCode
local P = {}
P.__index = P

---------------------------------------------------------------- oś czasu od pierwszej literki (sekundy); ostatni znak siada w ZNAK4 z Notatnik.luau
local LITER, ULOTNE, SKRAWKI = 4, 16, 26
local WJAZD = 0.42 -- baner rusza, w połowie drogi jest już pierwszy znak
local ZNAK_OD, ZNAK_CO, LOT = 0.30, 0.20, 0.60 -- znaki siadają w 0,90 · 1,10 · 1,30 · 1,50
local SIADA = ZNAK_OD + 3 * ZNAK_CO + LOT
local NAZWA, SZANSA, ILE_LICZY = SIADA + 0.12, SIADA + 0.40, 0.34
local PELNA = SZANSA + ILE_LICZY -- liczba stoi: ostatni akcent
local NOWY, GUZIKI = PELNA + 0.10, PELNA + 0.18
---------------------------------------------------------------- wymiary banera (jednostki interfejsu: ekran ma 580 wysokości)
local BW, BH = 804, 186
local IW = BH * 1024 / 289 -- obraz skilla: cała wysokość, dosunięty do prawej
local SKOS = 14.2 -- kąt cięcia, prawie jak plansze w pojedynku (15,4 nie mieści się w gradiencie: 2·XC·cos ≤ BH/sin)
local XC = 374 -- cięcie w połowie wysokości: tyle od środka
local OBROT = -2.4
local ZNAKI_X, ZNAKI_CO, ZNAKI_Y = -304, 86, -43
local ZNAK = 1.2 -- wielkość znaku nazwy
local LEWA = -346 -- lewy brzeg napisów

local function gladko(a, b, x)
	local u = math.clamp((x - a) / (b - a), 0, 1)
	return u * u * (3 - 2 * u)
end
local function sprezyna(e) return if e <= 0 then 0 else 1 - exp(-7 * e) * cos(13 * e) end
local function los(i, k)
	local x = sin(i * 127.1 + k * 311.7) * 43758.5453
	return x - floor(x)
end
local znaki = {}
for _, s in Skille.ATAKI do for _, c in utf8.codes(s.jp) do table.insert(znaki, utf8.char(c)) end end

-- skośne cięcie: gradient przezroczystości, który po obu stronach ucina element pod kątem SKOS; x0, x1: cięcia liczone od środka elementu
-- Roblox prowadzi obrócony gradient przez środek, od krawędzi do krawędzi elementu (zmierzone w Studio 25.12): długość to min(w/cos, h/sin)
local function miejsce(w, h, x) return x * cos(rad(SKOS)) / min(w / cos(rad(SKOS)), h / sin(rad(SKOS))) + 0.5 end
local function ciecie(w, h, x0, x1, a0, rozmyj) -- a0: przezroczystość w środku; rozmyj: ile jednostek zanika lewa strona
	local a, b = miejsce(w, h, x0), miejsce(w, h, x1)
	local d = 1.4 / w
	local lewy = if rozmyj then miejsce(w, h, x0 + rozmyj) else a + d
	return NS({ NK(0, 1), NK(max(0.001, a), 1), NK(lewy, a0 or 0), NK(min(b, 0.998) - d, a0 or 0), NK(min(b, 0.998), 1), NK(1, 1) })
end
local function kolo(x) return x:FindFirstChildOfClass("UIGradient") end
local function plat(rodzic, nazwa, w, h, xc, zi, kolor) -- skośna płyta
	local f = B.ramka(rodzic, { Name = nazwa, AnchorPoint = V2(0.5, 0.5), Position = US(0.5, 0.5), Size = UO(w, h), ZIndex = zi, BackgroundTransparency = 0, BackgroundColor3 = kolor or B.BIEL })
	B.nowy("UIGradient", { Rotation = SKOS, Transparency = ciecie(w, h, -xc, xc) }, f)
	return f
end
-- miękka plama światła; bez kolistych gradientów w tej wersji Robloxa zostaje niewidoczna
local function plama(rodzic, nazwa, w, h, zi)
	local f = B.ramka(rodzic, { Name = nazwa, AnchorPoint = V2(0.5, 0.5), Position = US(0.5, 0.5), Size = UO(w, h), ZIndex = zi, Visible = false })
	local g = B.nowy("UIGradient", { Transparency = NS({ NK(0, 0), NK(0.25, 0.22), NK(0.5, 0.60), NK(0.78, 0.92), NK(1, 1) }) }, f)
	local ok = pcall(function() g.Type = Enum.GradientType.Elliptical end)
	return f, ok
end

function P.nowy(gui)
	local s = setmetatable({}, P)
	s.k = B.kontekst("Notatnik", 2050)
	local d = B.ramka(gui, { Name = "Literki", Size = US(1, 1), Visible = false, ZIndex = 5 })
	s.dom = d
	-- przyciemnienie góry ekranu, żeby baner odcinał się od jasnego placu
	s.luna = B.ramka(d, { Name = "Cien", AnchorPoint = V2(0.5, 0), Position = U2(0.5, 0, 0, -120), Size = U2(1.4, 0, 0.75, 120), BackgroundColor3 = RGB(24, 10, 50), ZIndex = 1 })
	B.nowy("UIGradient", { Rotation = 90, Transparency = NS({ NK(0, 0), NK(0.45, 0.12), NK(0.75, 0.62), NK(1, 1) }) }, s.luna)
	s.blysk = B.ramka(d, { Name = "Blysk", AnchorPoint = V2(0.5, 0.5), Position = US(0.5, 0.5), Size = U2(1.4, 0, 1, 260), BackgroundColor3 = B.BIEL, ZIndex = 9, Visible = false })

	-- poświata i fale za banerem
	s.poswO = B.ramka(d, { Name = "Poswiata", AnchorPoint = V2(0.5, 0.5), Size = UO(10, 10), ZIndex = 2 })
	s.posw, s.poswOk = plama(s.poswO, "Swiatlo", 1240, 520, 1)
	s.fale = {}
	for i = 1, 2 do
		local f = B.ramka(d, { Name = "Fala" .. i, AnchorPoint = V2(0.5, 0.5), Size = UO(10, 10), ZIndex = 2, Visible = false })
		B.rogi(f, UDim.new(0.5, 0))
		s.fale[i] = { f = f, o = B.nowy("UIStroke", { Thickness = 10, Color = B.BIEL }, f) }
	end
	s.skrawki = {}
	for i = 1, SKRAWKI do
		local f = B.ramka(d, { Name = "Skrawek" .. i, AnchorPoint = V2(0.5, 0.5), Size = UO(9 + 5 * los(i, 1), 13 + 8 * los(i, 2)), BackgroundTransparency = 0, ZIndex = if i % 3 == 0 then 8 else 2, Visible = false })
		B.rogi(f, UDim.new(0, 4))
		s.skrawki[i] = f
	end

	-- baner: ciemna obwódka, rama w barwie rzadkości, tło skilla, obraz, cień pod napisy, smugi, połysk
	local b = B.ramka(d, { Name = "Baner", AnchorPoint = V2(0.5, 0.5), Size = UO(BW, BH), Rotation = OBROT, ZIndex = 3 })
	s.ban, s.banSk = b, B.nowy("UIScale", {}, b)
	s.cien = plat(b, "CienBanera", BW + 36, BH + 24, XC + 8, 1, RGB(24, 8, 48))
	s.cien.Position = U2(0.5, 0, 0.5, 10)
	s.cien.BackgroundTransparency = 0.45
	plat(b, "Obwodka", BW + 34, BH + 22, XC + 11, 2, B.ATRAMENT)
	s.rama = plat(b, "Rama", BW + 24, BH + 12, XC + 6, 3)
	s.tlo = plat(b, "Tlo", BW, BH, XC, 4)
	local xi = (BW - IW) / 2
	s.obr = B.obraz(b, "IconBall", { Name = "Obraz", Position = U2(0.5, xi, 0.5, 0), Size = UO(IW, BH), ScaleType = Enum.ScaleType.Stretch, ZIndex = 5 })
	B.nowy("UIGradient", { Rotation = SKOS, Transparency = ciecie(IW, BH, -IW / 2 + 28, XC - xi, 0, 110) }, s.obr)
	-- zastępczy obraz z ikony skilla, dopóki nie ma właściwego
	s.iko = B.obraz(b, "IconBall", { Name = "Ikona", Position = U2(0.5, 214, 0.5, 0), Size = UO(BH - 14, BH - 14), ZIndex = 6, Visible = false })
	s.ikoP = plama(b, "IkonaSwiatlo", 420, BH, 5)
	s.podN = B.ramka(b, { Name = "PodNapisy", AnchorPoint = V2(0.5, 0.5), Position = US(0.5, 0.5), Size = UO(BW, BH), ZIndex = 6, BackgroundTransparency = 0.12 })
	local x0, x1 = miejsce(BW, BH, -XC), miejsce(BW, BH, 10)
	B.nowy("UIGradient", { Rotation = SKOS, Transparency = NS({ NK(0, 1), NK(x0, 1), NK(x0 + 0.002, 0), NK(x0 + (x1 - x0) * 0.55, 0.22), NK(x0 + (x1 - x0) * 0.82, 0.68), NK(x1, 1), NK(1, 1) }) }, s.podN)
	s.smugi = {}
	for i = 1, 6 do
		local f = B.ramka(b, { Name = "Smuga" .. i, AnchorPoint = V2(0.5, 0.5), Size = UO(90 + 90 * los(i, 5), 2 + 2 * los(i, 6)), BackgroundTransparency = 0, ZIndex = 7, Visible = false })
		B.nowy("UIGradient", { Transparency = NS({ NK(0, 1), NK(0.7, 0.35), NK(1, 1) }) }, f)
		s.smugi[i] = f
	end
	s.polysk = B.ramka(b, { Name = "Polysk", AnchorPoint = V2(0.5, 0.5), Position = US(0.5, 0.5), Size = UO(2 * XC - 52, BH), ZIndex = 11, BackgroundTransparency = 0.45, BackgroundColor3 = B.BIEL, Visible = false })
	s.polyskG = B.nowy("UIGradient", { Rotation = SKOS, Transparency = NS({ NK(0, 1), NK(0.42, 1), NK(0.5, 0), NK(0.58, 1), NK(1, 1) }) }, s.polysk)

	-- napisy na banerze
	s.enT = B.napis(b, { Name = "Nazwa", AnchorPoint = V2(0, 0.5), Position = U2(0.5, LEWA, 0.5, 21), Size = UO(400, 37), Text = "", Obrys = 4, ZIndex = 9, TextXAlignment = Enum.TextXAlignment.Left })
	s.rzO = plat(b, "Rzadkosc", 168, 34, 68, 9)
	s.rzO.Position = U2(0.5, LEWA + 66, 0.5, 63)
	s.rzT = B.napis(s.rzO, { Text = "", Position = US(0.5, 0.5), Size = US(0.72, 0.66), Obrys = 0, TextColor3 = B.ATRAMENT, ZIndex = 2 })
	s.szT = B.napis(b, { Name = "Szansa", AnchorPoint = V2(0, 0.5), Position = U2(0.5, LEWA + 148, 0.5, 62), Size = UO(300, 50), Text = "", Obrys = 5, ZIndex = 10, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = B.ZLOTO })
	s.nowT = B.napis(b, { Name = "Nowy", Position = U2(0.5, XC - 10, 0.5, -BH / 2 + 4), Size = UO(124, 46), Text = "NEW!", Rotation = 13, Obrys = 5, ZIndex = 12, TextColor3 = B.ZIELEN })

	-- znaki nazwy i luźne literki lecą nad wszystkim
	s.lit, s.ulot = {}, {}
	for i = 1, LITER do
		-- TextScaled kończy się na rozmiarze 100 pikseli, więc na dużym ekranie znaki byłyby za małe; stały rozmiar rośnie razem z UIScale
		local n = B.napis(d, { Name = "Znak" .. i, Text = "", Size = UO(90, 90), TextScaled = false, TextSize = 100, Obrys = 5, ZIndex = 6 })
		s.lit[i] = { n = n, sk = B.nowy("UIScale", {}, n), g = B.nowy("UIGradient", { Rotation = 90 }, n) }
	end
	for i = 1, ULOTNE do s.ulot[i] = B.napis(d, { Name = "Literka" .. i, Text = "", Size = UO(56, 56), Obrys = 2.5, ZIndex = 5, Visible = false }) end

	-- przyciski po obu stronach kotka
	s.zal = B.guzik(d, "guzG", { Name = "Zaloz", Tnij = 0.62, Position = U2(0.5, 288, 1, -52), Size = UO(184, 62), ZIndex = 7 })
	s.zalT = B.napis(s.zal, { Text = "EQUIP", Position = US(0.56, 0.46), Size = US(0.62, 0.48), Obrys = 3 })
	s.zalK, s.zalKT = B.klawisz(s.zal, "E", { Position = U2(0, 32, 0.47, 0), Size = UO(28, 26) })
	s.ok = B.guzik(d, "guzS", { Name = "Ok", Tnij = 0.62, Position = U2(0.5, -288, 1, -52), Size = UO(150, 58), ZIndex = 7 })
	B.napis(s.ok, { Text = "OK", Position = US(0.5, 0.46), Size = US(0.62, 0.48), Obrys = 3 })
	B.akcja(s.k, "Zaloz", { K.E, K.ButtonX }, s.zal):Connect(function() if s.gotowe then s:koniecNotatnika(true) end end)
	B.akcja(s.k, "Ok", { K.Q, K.Space, K.ButtonB }, s.ok):Connect(function() if s.gotowe then s:koniecNotatnika(false) end end)
	return s
end

---------------------------------------------------------------- początek i koniec
-- t: kiedy ze stron ruszają literki; w: { skill, rzadkosc, szansa, nowy }; skad: funkcja → punkt w świecie (otwarte strony); koniec(zalozyc)
function P:notatnik(t, w, skad, koniec)
	local k = Katalog.wg.SKILLE[w.skill]
	local rz = Katalog.RZADKOSCI[w.rzadkosc]
	local st = Skille.A[w.skill]
	local n = { od = t, w = w, skad = skad, koniec = koniec, kolor = rz.kolor, nr = rz.nr, lit = {}, byly = 0 }
	self.nt, self.wyj = n, nil
	for _, c in utf8.codes(st.jp) do table.insert(n.lit, utf8.char(c)) end
	local jasny = B.BIEL:Lerp(rz.kolor, 0.12)
	for i, l in self.lit do
		l.n.Text, l.n.TextColor3, l.n.Visible = n.lit[i] or "", B.BIEL, false
		l.g.Color = CS({ ColorSequenceKeypoint.new(0, jasny), ColorSequenceKeypoint.new(0.42, jasny), ColorSequenceKeypoint.new(1, rz.kolor) })
	end
	for i, u in self.ulot do
		u.Visible, u.Text = false, znaki[math.random(#znaki)]
	end
	kolo(self.rama).Color = CS({ ColorSequenceKeypoint.new(0, B.BIEL:Lerp(rz.kolor, 0.45)), ColorSequenceKeypoint.new(0.35, rz.kolor), ColorSequenceKeypoint.new(1, rz.kolor:Lerp(B.ATRAMENT, 0.25)) })
	kolo(self.tlo).Color = CS({ ColorSequenceKeypoint.new(0, st.ciemny), ColorSequenceKeypoint.new(0.45, st.ciemny), ColorSequenceKeypoint.new(1, st.b) })
	self.podN.BackgroundColor3 = st.ciemny:Lerp(RGB(0, 0, 0), 0.35)
	local obraz = "baner_" .. w.skill
	local jest = OBR[obraz] ~= nil
	self.obr.Visible, self.iko.Visible, self.ikoP.Visible = jest, not jest, not jest
	if jest then
		B.dajObraz(self.obr, obraz)
	else
		B.dajObraz(self.iko, st.ikona)
		self.ikoP.Position, self.ikoP.BackgroundColor3, self.ikoP.BackgroundTransparency = U2(0.5, 214, 0.5, 0), st.a, 0.35
	end
	for i, f in self.smugi do f.BackgroundColor3 = if i % 2 == 0 then st.a else B.BIEL end
	for i, f in self.skrawki do f.BackgroundColor3 = if i % 3 == 0 then B.BIEL elseif i % 3 == 1 then rz.kolor else st.a end
	for _, f in self.fale do f.o.Color = rz.kolor end
	self.posw.BackgroundColor3 = rz.kolor
	self.blysk.BackgroundColor3 = B.BIEL:Lerp(rz.kolor, 0.45)
	self.rzO.BackgroundColor3, self.rzT.Text = rz.kolor, rz.nazwa
	self.enT.Text = k.nazwa:upper()
	n.napis = Wzory.napisSzansy(w.szansa):upper()
	self.szT.Text = n.napis
	self.ban.Visible, self.polysk.Visible = false, false
	for _, x in { self.zal, self.ok, self.nowT, self.enT, self.rzO, self.szT } do x.Visible = false end
	self.gotowe = false
	self.dom.Visible = true
end
function P:koniecNotatnika(zaloz)
	local n = self.nt
	if not n then return end
	self.nt, self.k.Enabled, self.gotowe = nil, false, false
	n.wyj = self.tl or n.od -- baner jeszcze odjeżdża, sterowanie już wolne
	self.wyj = n
	for _, u in self.ulot do u.Visible = false end
	for _, f in self.skrawki do f.Visible = false end
	for _, f in self.fale do f.f.Visible = false end
	self.zal.Visible, self.ok.Visible, self.blysk.Visible = false, false, false
	n.koniec(zaloz)
end

---------------------------------------------------------------- jedna klatka
local function wskocz(o, e, sila) -- pojawienie się napisu ze sprężyną
	local widac = e > 0
	if o.Visible ~= widac then o.Visible = widac end
	if not widac then return end
	local z = o:FindFirstChildOfClass("UIScale") or B.nowy("UIScale", {}, o)
	if e < 0.75 then z.Scale = 1 + (sprezyna(e) - 1) * (sila or 1) elseif e < 0.9 then z.Scale = 1 end
end
function P:_klatkaNotatnika(n, t)
	local e = t - n.od
	if e < 0 then return end
	local moc = n.nr
	local sk = self.skala()
	local ab, poz = self.dom.AbsoluteSize, self.dom.AbsolutePosition
	local W = ab.X / sk
	local odj = if n.wyj then gladko(0, 0.26, t - n.wyj) else 0
	if odj >= 1 then
		self.wyj, self.dom.Visible = nil, false
		return
	end
	self.luna.BackgroundTransparency = 1 - 0.62 * gladko(0.1, 0.9, e) * (1 - odj)

	-- baner: wjeżdża z lewej z rozmachem, uderza lekko przy każdym znaku, najmocniej przy ostatnim
	local b = e - WJAZD
	local kop = 0
	for i = 1, #n.lit do
		local q = e - ZNAK_OD - (i - 1) * ZNAK_CO - LOT
		if q > 0 then kop += (if i == #n.lit then 1 + 0.55 * moc else 0.7) * exp(-13 * q) * cos(17 * q) end
	end
	local q5 = e - PELNA
	if q5 > 0 then kop += (0.6 + 0.35 * moc) * exp(-13 * q5) * cos(17 * q5) end
	local bx, by = W / 2 - 6, 22 + BH / 2 + 17
	local obr, bsk, wjazd = OBROT, 1, 0
	self.ban.Visible = b > 0
	if b > 0 then
		local r = exp(-11 * b) * (1 + 11 * b)
		local za = max(0, b - 0.34)
		wjazd = -(W * 0.62 + BW / 2) * r
		bx += wjazd + (5 + 4 * moc) * exp(-9 * za) * sin(24 * za) * (if za > 0 then 1 else 0)
		by += 2.2 * sin(t * 1.7) + 3.2 * kop - (by + BH) * odj ^ 2
		obr += -7 * r + 0.28 * sin(t * 1.15) + 0.35 * kop
		bsk = 1 + 0.012 * kop
		self.ban.Position, self.ban.Rotation, self.banSk.Scale = UO(bx, by), obr, bsk
		for i, f in self.smugi do -- smugi pędu płyną przez spokojną lewą stronę
			local x = (t * (0.35 + 0.35 * los(i, 7)) + los(i, 8)) % 1
			f.Visible = x > 0.02
			f.Position = U2(0.5, -XC + 70 + 440 * x, 0.5, -BH / 2 + 14 + (BH - 28) * los(i, 9))
			f.BackgroundTransparency = 1 - 0.42 * sin(pi * x)
		end
		local po = (e - SIADA - 0.05) / 0.62 -- połysk przebiega po ostatnim znaku, a potem co kilka sekund
		if po > 1 then po = ((e - SIADA - 0.05) % 3.4) / 0.62 end
		self.polysk.Visible = moc >= 2 and po > 0 and po < 1
		if self.polysk.Visible then self.polyskG.Offset = V2(-0.62 + 1.24 * po, 0) end
	end
	local c, z = cos(rad(obr)), sin(rad(obr))
	local function naBanerze(x, y) return bx + (x * c - y * z) * bsk, by + (x * z + y * c) * bsk end

	-- skąd lecą literki: środek stron na ekranie (WorldToScreenPoint liczy już pasek u góry)
	local q = workspace.CurrentCamera:WorldToScreenPoint(n.skad())
	local sx, sy = (q.X - poz.X) / sk, (q.Y - poz.Y + (self.przes or 0)) / sk
	if not n.wyj then
		for i, u in self.ulot do -- odrywają się od kartek, wirują i gasną w drodze do banera
			local x = (e - 0.055 * i) / (0.72 + 0.25 * los(i, 3))
			u.Visible = x > 0 and x < 1
			if u.Visible then
				local w = 1 - (1 - x) ^ 2
				local px = (los(i, 1) - 0.5) * 210
				u.Position = UO(sx + px * (1 + 0.9 * w) + 22 * sin(x * 7 + i * 2), sy + (los(i, 2) - 0.5) * 90 - (110 + 110 * los(i, 4)) * w)
				u.Rotation = (los(i, 5) - 0.5) * 60 + 70 * (los(i, 6) - 0.5) * x
				u.TextColor3 = B.BIEL:Lerp(n.kolor, gladko(0.05, 0.5, x))
				local pr = max(1 - x * 7, gladko(0.55, 1, x))
				u.TextTransparency = pr
				u.UIStroke.Transparency = pr
			end
		end
	end
	local ile = #n.lit
	for i = 1, ile do
		local l = self.lit[i]
		local x = (e - ZNAK_OD - (i - 1) * ZNAK_CO) / LOT
		l.n.Visible = x > 0
		if x > 0 then
			local y = min(1, x)
			local u = y * y * (3 - 2 * y)
			u = u + (1 - (1 - y) ^ 3 - u) * 0.35 -- rusza żwawo, siada miękko
			local cx, cy = naBanerze(ZNAKI_X + (i - 1) * ZNAKI_CO, ZNAKI_Y)
			cx -= wjazd * (1 - u ^ 5) -- leci tam, gdzie baner stanie, nie za nim poza ekran
			local ox, oy = sx + (i - 2.5) * 34, sy
			local luk = sin(pi * y)
			l.n.Position = UO(ox + (cx - ox) * u + (if i % 2 == 0 then 70 else -46) * luk, oy + (cy - oy) * u - 26 * luk)
			l.n.Rotation = obr + (1 - u) * (if i % 2 == 0 then 200 else -200)
			local po = (x - 1) * LOT
			if po > 0 and n.byly < i then -- znak siadł na banerze
				n.byly = i
				if self.naLitere then self.naLitere(i) end
				if i == ile and self.naBaner then self.naBaner(moc) end
			end
			l.sk.Scale = ZNAK * (0.24 + 0.98 * u ^ 0.8 + 0.42 * luk * u) * (if po > 0 then 1 / 1.22 + 0.22 * exp(-11 * po) * cos(15 * po) + (1 - 1 / 1.22) * exp(-30 * po) else 1)
		end
	end
	if odj > 0 then return end

	-- angielska nazwa, potem rzadkość i szansa: liczba szybko rośnie i staje
	local na = e - NAZWA
	self.enT.Visible = na > 0
	if na > 0 then
		local w = 1 - (1 - min(1, na / 0.30)) ^ 3
		self.enT.Position = U2(0.5, LEWA - 46 * (1 - w), 0.5, 21)
		self.enT.TextTransparency, self.enT.UIStroke.Transparency = 1 - w, 1 - w
	end
	wskocz(self.rzO, e - SZANSA + 0.10)
	local li = e - SZANSA
	self.szT.Visible = li > 0
	if li > 0 then
		local N = n.w.szansa
		local tx = if li >= ILE_LICZY or N < 10 then n.napis else Wzory.napisSzansy(max(1, floor(N ^ (0.25 + 0.75 * li / ILE_LICZY)))):upper()
		if tx ~= self.szT.Text then self.szT.Text = tx end
		local zs = self.szT:FindFirstChildOfClass("UIScale") or B.nowy("UIScale", {}, self.szT)
		zs.Scale = if q5 > 0 then 1 + (0.10 + 0.045 * moc) * exp(-9 * q5) * cos(12 * q5) + 0.012 * sin(t * 4) else 0.72 + 0.16 * li / ILE_LICZY
		self.szT.TextColor3 = if q5 > 0 then B.ZLOTO:Lerp(B.BIEL, exp(-6 * q5)) else B.BIEL
		if q5 > 0 and not n.pelna then
			n.pelna = true
			if self.naSzanse then self.naSzanse(moc) end
		end
	end
	wskocz(self.nowT, if n.w.nowy then e - NOWY else -1)
	if n.w.nowy and e > NOWY + 0.9 then self.nowT.Rotation = 13 + 3 * sin(t * 3.2) end
	wskocz(self.zal, e - GUZIKI)
	wskocz(self.ok, e - GUZIKI - 0.06)
	if e > GUZIKI + 0.05 and not self.gotowe then self.gotowe, self.k.Enabled = true, true end

	-- moment: poświata od rzadkich, fala i rój od epickich, legenda ma dwie fale, błysk i deszcz skrawków
	local s4 = e - SIADA
	self.posw.Visible = self.poswOk and moc >= 3 and b > 0
	if self.posw.Visible then
		local sila = ({ 0, 0, 0.26, 0.46, 0.72 })[moc]
		local a = sila * (0.45 * gladko(0.1, 0.6, b) + 0.55 * gladko(-0.05, 0.12, s4)) + 0.25 * sila * (if s4 > 0 then exp(-3.5 * s4) else 0)
		self.poswO.Position = UO(bx, by)
		self.posw.BackgroundTransparency = 1 - min(1, a * (0.90 + 0.10 * sin(t * 3)))
		self.posw.Rotation = obr
	end
	for i, f in self.fale do
		local x = (s4 - 0.12 * (i - 1)) / 0.62
		f.f.Visible = moc >= 3 + i and x > 0 and x < 1
		if f.f.Visible then
			local r = 1 - (1 - x) ^ 4
			f.f.Position, f.f.Size = UO(bx, by), UO(240 + 900 * r, 130 + 560 * r)
			f.o.Thickness, f.o.Transparency = 2 + 16 * (1 - x), 0.15 + 0.85 * x ^ 1.6
		end
	end
	local ileS = if moc >= 5 then SKRAWKI elseif moc == 4 then 14 else 0
	for i, f in self.skrawki do
		local z2 = 1.15 + 0.7 * los(i, 3)
		local x = (s4 - 0.05 * los(i, 4)) / z2
		f.Visible = i <= ileS and x > 0 and x < 1
		if f.Visible then
			local bok = if i % 2 == 0 then 1 else -1
			local tt = x * z2
			local v = 380 + 460 * los(i, 5)
			f.Position = UO(bx + bok * (150 + 230 * los(i, 6)) + bok * v * (1 - exp(-2.6 * tt)) / 2.6 + 14 * sin(tt * 9 + i), by - (150 + 330 * los(i, 7)) * (1 - exp(-3 * tt)) / 3 * 1.6 + 170 * tt * tt)
			f.Rotation = i * 47 + 260 * bok * tt
			f.BackgroundTransparency = x ^ 3
		end
	end
	local bl = if moc >= 4 and s4 > 0 then (if moc == 5 then 0.42 else 0.20) * exp(-9 * s4) else 0
	self.blysk.Visible = bl > 0.01
	if bl > 0.01 then self.blysk.BackgroundTransparency = 1 - bl end
end

function P:klatka(t)
	self.tl = t
	local n = self.nt or self.wyj
	if n then self:_klatkaNotatnika(n, t) end
end
return P
