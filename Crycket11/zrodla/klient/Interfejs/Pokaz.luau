-- Wielkie chwile: literki z notatnika, szczęście rosnące w locie piłki, szansa „1 in N” nad kapsułą. Wszystko jest funkcją czasu.
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local B = require(script.Parent:WaitForChild("Baza"))
local Hud = require(script.Parent:WaitForChild("Hud"))
local Okna = require(script.Parent:WaitForChild("Okna"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Wzory = require(Crycket:WaitForChild("Wzory"))
local Skille = require(Crycket:WaitForChild("Skille"))
local Liczby = require(Crycket:WaitForChild("Liczby"))
local UO, US, U2, V2, RGB = UDim2.fromOffset, UDim2.fromScale, UDim2.new, Vector2.new, Color3.fromRGB
local sin, cos, min, max, exp, floor, pi = math.sin, math.cos, math.min, math.max, math.exp, math.floor, math.pi
local K = Enum.KeyCode
local P = {}
P.__index = P
local LITER, ULOTNE = 5, 14

local function gladko(a, b, x)
	local u = math.clamp((x - a) / (b - a), 0, 1)
	return u * u * (3 - 2 * u)
end
local function sprezyna(e) return if e <= 0 then 0 else 1 - exp(-7 * e) * cos(13 * e) end
local znaki = {}
for _, s in Skille.ATAKI do for _, c in utf8.codes(s.jp) do table.insert(znaki, utf8.char(c)) end end

function P.nowy(gui, swiat)
	local s = setmetatable({}, P)
	-- notatnik
	s.k = B.kontekst("Notatnik", 2050)
	local d = B.ramka(gui, { Name = "Literki", Size = US(1, 1), Visible = false, ZIndex = 5 })
	s.dom = d
	s.luna = B.ramka(d, { AnchorPoint = V2(0.5, 0), Position = U2(0.5, 0, 0, -120), Size = U2(1.4, 0, 0.72, 120), BackgroundColor3 = RGB(24, 10, 50), BackgroundTransparency = 1 })
	B.nowy("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.6, 0.05), NumberSequenceKeypoint.new(0.82, 0.55), NumberSequenceKeypoint.new(1, 1) }) }, s.luna) -- ciemne niebo, które ku kotkowi znika
	s.lit, s.ulot = {}, {}
	for i = 1, LITER do
		local n = B.napis(d, { Name = "Litera" .. i, Text = "", Size = UO(150, 150), Obrys = 5, ZIndex = 4 })
		s.lit[i] = { n = n, sk = B.nowy("UIScale", {}, n) }
	end
	for i = 1, ULOTNE do s.ulot[i] = B.napis(d, { Text = "", Size = UO(56, 56), Obrys = 2.5, ZIndex = 3, Visible = false }) end
	s.rzT = B.napis(d, { Position = U2(0.5, 0, 0.31, -96), Size = UO(340, 34), Text = "", Obrys = 3, ZIndex = 4 })
	s.enT = B.napis(d, { Position = U2(0.5, 0, 0.31, 82), Size = UO(600, 46), Text = "", Obrys = 4, ZIndex = 4 })
	s.szT = B.napis(d, { Position = U2(0.5, 0, 0.31, 122), Size = UO(300, 28), Text = "", Obrys = 3, ZIndex = 4, TextColor3 = B.ZLOTO })
	s.nowT = B.napis(d, { Position = U2(0.5, 290, 0.31, -76), Size = UO(110, 40), Text = "NEW!", Rotation = 12, Obrys = 4, ZIndex = 6, TextColor3 = B.ZIELEN })
	s.zal = B.guzik(d, "guzG", { Name = "Zaloz", Tnij = 0.62, Position = U2(0.5, -92, 0.31, 182), Size = UO(170, 58), ZIndex = 5 })
	s.zalT = B.napis(s.zal, { Text = "EQUIP", Position = US(0.56, 0.46), Size = US(0.62, 0.48), Obrys = 3 })
	s.zalK, s.zalKT = B.klawisz(s.zal, "E", { Position = U2(0, 30, 0.47, 0), Size = UO(28, 26) })
	s.ok = B.guzik(d, "guzS", { Name = "Ok", Tnij = 0.62, Position = U2(0.5, 92, 0.31, 182), Size = UO(150, 58), ZIndex = 5 })
	B.napis(s.ok, { Text = "OK", Position = US(0.5, 0.46), Size = US(0.62, 0.48), Obrys = 3 })
	B.akcja(s.k, "Zaloz", { K.E, K.ButtonX }, s.zal):Connect(function() if s.gotowe then s:koniecNotatnika(true) end end)
	B.akcja(s.k, "Ok", { K.Q, K.Space, K.ButtonB }, s.ok):Connect(function() if s.gotowe then s:koniecNotatnika(false) end end)
	-- szczęście w locie i szansa nad kapsułą
	s.lotO = B.ramka(gui, { Name = "Lot", AnchorPoint = V2(0.5, 0), Position = U2(0.5, 0, 0, 14), Size = UO(420, 110), Visible = false, ZIndex = 6 })
	B.obraz(s.lotO, "koniczyna", { Name = "Listek", Position = US(0.17, 0.5), Size = US(0.24, 0.92) })
	s.lotT = B.napis(s.lotO, { Text = "", Position = US(0.62, 0.50), Size = US(0.66, 0.82), Obrys = 6 })
	s.lotSk = B.nowy("UIScale", {}, s.lotO)
	s.kapO = B.ramka(gui, { Name = "Szansa", AnchorPoint = V2(0.5, 0), Position = U2(0.5, 0, 0, 12), Size = UO(640, 190), Visible = false, ZIndex = 6 })
	s.kapT = B.napis(s.kapO, { Text = "", Position = US(0.5, 0.22), Size = US(1, 0.40), Obrys = 6 })
	s.kapN = B.napis(s.kapO, { Text = "", Position = US(0.5, 0.55), Size = US(1, 0.23), Obrys = 4 })
	s.kapD = B.napis(s.kapO, { Text = "", Position = US(0.5, 0.79), Size = US(1, 0.17), Obrys = 3, TextColor3 = B.ZIELEN })
	s.kapW = B.napis(s.kapO, { Text = "NEW!", Position = US(0.90, 0.40), Size = UO(110, 42), Obrys = 4, Rotation = 12, TextColor3 = B.ZIELEN, Visible = false })
	s.kapSk = B.nowy("UIScale", {}, s.kapT)
	return s
end

---------------------------------------------------------------- notatnik
-- w: { skill, rzadkosc, szansa, nowy }; skad: funkcja → punkt w świecie (otwarty notatnik); koniec(zalozyc)
function P:notatnik(t, w, skad, koniec)
	local k = Katalog.wg.SKILLE[w.skill]
	local rz = Katalog.RZADKOSCI[w.rzadkosc]
	self.nt = { od = t, w = w, skad = skad, koniec = koniec, kolor = rz.kolor, lit = {} }
	for _, c in utf8.codes(Skille.A[w.skill].jp) do table.insert(self.nt.lit, utf8.char(c)) end
	for i, l in self.lit do
		l.n.Text, l.n.TextColor3, l.n.Visible = self.nt.lit[i] or "", rz.kolor, false
	end
	for _, u in self.ulot do u.Visible = false end
	self.rzT.Text, self.rzT.TextColor3 = rz.nazwa, rz.kolor
	self.enT.Text, self.szT.Text = k.nazwa:upper(), "1 IN " .. Wzory.napisSzansy(w.szansa):sub(6)
	self.gotowe = false
	self.dom.Visible = true
end
function P:koniecNotatnika(zaloz)
	local n = self.nt
	if not n then return end
	self.nt, self.dom.Visible, self.k.Enabled = nil, false, false
	n.koniec(zaloz)
end
local ZBIERA, CO_ILE, LOT = 1.0, 0.24, 0.62
function P:_klatkaNotatnika(t)
	local n = self.nt
	local e = t - n.od
	local kam = workspace.CurrentCamera
	local q = kam:WorldToViewportPoint(n.skad())
	local sk = self.skala()
	local ab, poz = self.dom.AbsoluteSize, self.dom.AbsolutePosition
	local sx, sy = (q.X - poz.X) / sk, (q.Y - poz.Y + self.przes) / sk
	local W, H = ab.X / sk, ab.Y / sk
	-- luźne literki lecą ze stron, zanim ułoży się nazwa
	for i, u in self.ulot do
		local zy = 0.75
		local x = (e - 0.05 - i * 0.07) / zy
		u.Visible = x > 0 and x < 1
		if u.Visible then
			if u.Text == "" then u.Text = znaki[math.random(#znaki)] end
			local kat = (i * 2.4) % (2 * pi)
			local r = 60 + 190 * (1 - (1 - x) ^ 2)
			u.Position = UO(sx + cos(kat) * r * 1.3, sy - 60 - math.abs(sin(kat)) * r - 80 * x)
			u.Rotation = 40 * sin(i + x * 4)
			u.TextColor3 = B.BIEL:Lerp(n.kolor, x)
			u.TextTransparency = gladko(0.6, 1, x)
			u.UIStroke.Transparency = u.TextTransparency
		else
			u.Text = ""
		end
	end
	local ile = #n.lit
	for i = 1, ile do
		local l = self.lit[i]
		local x = (e - ZBIERA - (i - 1) * CO_ILE) / LOT
		l.n.Visible = x > 0
		if x > 0 then
			local u = 1 - (1 - min(1, x)) ^ 3
			local cx, cy = W / 2 + (i - (ile + 1) / 2) * 106, H * 0.31 + 4 * sin(t * 3 + i)
			l.n.Position = UO(sx + (cx - sx) * u, sy + (cy - sy) * u - 90 * sin(pi * u) * (1 - u))
			l.n.Rotation = (1 - u) * (if i % 2 == 0 then 260 else -260)
			if x > 1 and (self.nt.byly or 0) < i then -- litera wskoczyła na miejsce
				self.nt.byly = i
				if self.naLitere then self.naLitere(i) end
			end
			l.sk.Scale = 0.35 + 0.65 * u + (if x > 1 then 0.35 * exp(-8 * (x - 1) * LOT) else 0)
		end
	end
	local k = e - ZBIERA - (ile - 1) * CO_ILE - LOT -- od ostatniej litery
	self.luna.BackgroundTransparency = 1 - 0.72 * gladko(0.2, 1.2, e)
	for i, x in { { self.rzT, 0.05 }, { self.enT, 0.18 }, { self.szT, 0.42 }, { self.nowT, 0.6 }, { self.zal, 0.7 }, { self.ok, 0.7 } } do
		local o = x[1]
		o.Visible = k > x[2] and (o ~= self.nowT or n.w.nowy)
		if o.Visible then
			local z = o:FindFirstChildOfClass("UIScale") or B.nowy("UIScale", {}, o)
			if k - x[2] < 0.6 then z.Scale = sprezyna(k - x[2]) end
		end
	end
	if k > 0.7 and not self.gotowe then self.gotowe, self.k.Enabled = true, true end
end

---------------------------------------------------------------- szczęście w locie piłki
function P:lot(x, u, kolor) -- x: mnożnik (nil chowa), u 0–1: jak blisko bramki
	self.lotO.Visible = x ~= nil
	if not x then
		self.lotB = nil
		return
	end
	local tx = Hud.mnoznik(x)
	if tx ~= self.lotB then
		self.lotB, self.lotT.Text = tx, tx
		self.lotPuls = os.clock()
	end
	self.lotT.TextColor3 = B.BIEL:Lerp(kolor, u)
	self.lotSk.Scale = 0.72 + 0.55 * u + 0.05 * exp(-16 * (os.clock() - (self.lotPuls or 0)))
	self.lotO.Rotation = 1.6 * u * sin(os.clock() * 26) * (if u < 1 then 1 else 0)
end

---------------------------------------------------------------- kapsuła
local function barwaSzansy(n)
	if n >= 5000 then return RGB(130, 235, 255) end
	if n >= 500 then return B.ZLOTO end
	if n >= 80 then return RGB(255, 130, 225) end
	if n >= 12 then return RGB(110, 190, 255) end
	return if n >= 4 then B.ZIELEN else B.BIEL
end
P.barwaSzansy = barwaSzansy
function P:kapsula(co, dane) -- wywołuje Otwieranie: "tasma" { szansa, nazwa }, "wynik" pet, "koniec"
	if co == "koniec" then
		self.kapO.Visible = false
		return
	end
	self.kapO.Visible = true
	local n = dane.szansa or 1
	self.kapT.Text, self.kapT.TextColor3 = Wzory.napisSzansy(n):upper(), barwaSzansy(n)
	if co == "tasma" then
		self.kapN.Text, self.kapN.TextColor3, self.kapD.Text, self.kapW.Visible = dane.nazwa or "???", B.BIEL, "", false
		self.kapSk.Scale = 1.10
		self.kapPuls = os.clock()
	else
		self.kapN.Text, self.kapN.TextColor3 = Okna.nazwaPeta(dane), Okna.WAR[dane.wariant]:Lerp(B.BIEL, 0.2)
		self.kapD.Text = "+" .. Liczby.skrot(dane.dochod) .. " PAWS / SEC"
		self.kapW.Visible = dane.nowy == true
		self.kapPuls = nil
		B.podskok(self.kapT, 1.7)
		B.podskok(self.kapN, 0.4)
	end
end

function P:klatka(t)
	if self.nt then self:_klatkaNotatnika(t) end
	if self.kapPuls then self.kapSk.Scale = 1 + 0.10 * exp(-12 * (os.clock() - self.kapPuls)) end
end
return P
