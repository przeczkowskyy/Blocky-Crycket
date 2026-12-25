-- Wielkie chwile: szczęście rosnące w locie piłki i szansa „1 in N” nad kapsułą. Notatnik ma własny plik: Ksiega.luau.
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local B = require(script.Parent:WaitForChild("Baza"))
local Hud = require(script.Parent:WaitForChild("Hud"))
local Okna = require(script.Parent:WaitForChild("Okna"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Wzory = require(Crycket:WaitForChild("Wzory"))
local Liczby = require(Crycket:WaitForChild("Liczby"))
local UO, US, U2, V2, RGB = UDim2.fromOffset, UDim2.fromScale, UDim2.new, Vector2.new, Color3.fromRGB
local sin, min, max, exp, floor = math.sin, math.min, math.max, math.exp, math.floor
local P = {}
P.__index = P
local MALYCH, LECI = 16, 0.30 -- najwięcej małych koniczynek; jaką część lotu piłki leci jedna

function P.nowy(gui, swiat)
	local s = setmetatable({}, P)
	-- szczęście w locie i szansa nad kapsułą
	s.swiat = swiat
	s.lotO = B.ramka(gui, { Name = "Lot", AnchorPoint = V2(0.5, 0), Position = U2(0.5, 0, 0, 10), Size = UO(300, 84), Visible = false, ZIndex = 6 })
	s.lotF = B.obraz(s.lotO, "koniczyna", { Name = "Fala", Position = UO(62, 42), Size = UO(78, 78), Visible = false }) -- rozchodzi się po ostatnim trafieniu
	s.lotK = B.obraz(s.lotO, "koniczyna", { Name = "Listek", Position = UO(62, 42), Size = UO(78, 78), ZIndex = 2 })
	s.lotKS = B.nowy("UIScale", {}, s.lotK)
	s.lotT = B.napis(s.lotO, { Text = "", AnchorPoint = V2(0, 0.5), Position = UO(110, 42), Size = UO(190, 60), Obrys = 5, ZIndex = 2, TextXAlignment = Enum.TextXAlignment.Left })
	s.lotTS = B.nowy("UIScale", {}, s.lotT)
	s.male = {}
	for i = 1, MALYCH do s.male[i] = { n = B.obraz(swiat, "koniczyna", { Name = "Listek" .. i, Visible = false }) } end
	s.kapO = B.ramka(gui, { Name = "Szansa", AnchorPoint = V2(0.5, 0), Position = U2(0.5, 0, 0, 12), Size = UO(640, 190), Visible = false, ZIndex = 6 })
	s.kapT = B.napis(s.kapO, { Text = "", Position = US(0.5, 0.22), Size = US(1, 0.40), Obrys = 6 })
	s.kapN = B.napis(s.kapO, { Text = "", Position = US(0.5, 0.55), Size = US(1, 0.23), Obrys = 4 })
	s.kapD = B.napis(s.kapO, { Text = "", Position = US(0.5, 0.79), Size = US(1, 0.17), Obrys = 3, TextColor3 = B.ZIELEN })
	s.kapW = B.napis(s.kapO, { Text = "NEW!", Position = US(0.90, 0.40), Size = UO(110, 42), Obrys = 4, Rotation = 12, TextColor3 = B.ZIELEN, Visible = false })
	s.kapSk = B.nowy("UIScale", {}, s.kapT)
	return s
end

---------------------------------------------------------------- szczęście w locie piłki
-- Z piłki wylatują małe koniczynki, łukiem wpadają w dużą i przy każdym trafieniu liczba skacze. Wszystko zależy od u, więc działa przy każdej długości lotu.
-- x: szczęście na koniec (nil chowa), u 0–1: jak blisko bramki, skad: miejsce piłki w świecie, baza: szczęście nabite bieganiem (od niej liczba rusza)
function P:lot(x, u, kolor, skad, baza)
	local l = self.lotS
	if not x then
		if l then
			self.lotS, self.lotO.Visible = nil, false
			for _, m in self.male do m.n.Visible = false end
		end
		return
	end
	local teraz = os.clock()
	if not l then
		baza = baza or x
		local razy = x / max(0.01, baza)
		l = { ile = if razy < 1.01 then 4 else math.clamp(floor(8 + 3.5 * math.log(razy, 2) + 0.5), 9, MALYCH), trafione = 0, od = -9, baza = baza }
		self.lotS, self.lotO.Visible, self.lotF.Visible = l, true, false
		self.lotT.Text, self.lotT.TextColor3 = Hud.mnoznik(baza), B.BIEL
		for _, m in self.male do m.p, m.n.Visible = nil, false end
		local lewy = max(0, 150 - (86 + B.szerokosc(Hud.mnoznik(x), 60)) / 2) -- koniczynka z końcową liczbą stoi na środku ekranu
		self.lotK.Position, self.lotF.Position, self.lotT.Position = UO(lewy + 39, 42), UO(lewy + 39, 42), UO(lewy + 86, 42)
	end
	-- trafienia: i-ta koniczynka dolatuje przy u = LECI + (1 − LECI) · (i − 1) / (ile − 1), ostatnia dokładnie przy 1
	local n = l.ile
	local traf = if u >= 1 then n else max(0, floor((u - LECI) / (1 - LECI) * (n - 1) + 1e-6) + (if u >= LECI then 1 else 0))
	if traf > l.trafione then
		l.trafione, l.od = traf, teraz
		local q = traf / n
		self.lotT.Text = Hud.mnoznik(if traf == n then x else l.baza + (x - l.baza) * q ^ 1.4)
		self.lotT.TextColor3 = B.BIEL:Lerp(kolor or B.ZLOTO, q)
		self.lotF.Visible = traf == n
		if self.naTraf then self.naTraf(traf, n) end
	end
	-- duża koniczynka podskakuje przy trafieniu, a z każdym jest trochę większa
	local e, q = teraz - l.od, l.trafione / n
	local ostatni = l.trafione == n
	self.lotKS.Scale = 0.82 + 0.18 * q + (if ostatni then 0.42 else 0.24) * exp(-11 * e)
	self.lotK.Rotation = (if ostatni then 16 else 9) * exp(-7 * e) * sin(26 * e)
	self.lotTS.Scale = 0.84 + 0.16 * q + (if ostatni then 0.32 else 0.13) * exp(-12 * e)
	if self.lotF.Visible then
		local f = min(1, e / 0.45)
		local r = 78 * (1 + 1.1 * (1 - (1 - f) ^ 2))
		self.lotF.Size, self.lotF.ImageTransparency = UO(r, r), 0.35 + 0.65 * f
	end
	-- małe: tor zapamiętuje punkt startu na ekranie, więc przeskok kamery go nie zrywa
	local kam = workspace.CurrentCamera
	local v, sk = kam.ViewportSize, self.skala()
	local rog = self.swiat.AbsolutePosition
	local cel = self.lotK.AbsolutePosition + self.lotK.AbsoluteSize / 2 - rog
	for i = 1, n do
		local m = self.male[i]
		local w = (u - (1 - LECI) * (i - 1) / (n - 1)) / LECI
		m.n.Visible = w > 0 and w < 1
		if not m.n.Visible then continue end
		if not m.p then
			local p = V2(v.X * 0.5, v.Y * 0.72)
			if skad then
				local e3 = kam:WorldToViewportPoint(skad)
				if e3.Z > 0 then p = V2(math.clamp(e3.X, v.X * 0.04, v.X * 0.96), math.clamp(e3.Y, v.Y * 0.2, v.Y * 0.96)) end
			end
			local bok = (if i % 2 == 0 then 1 else -1) * (70 + 45 * (i * 0.618 % 1)) * sk
			m.p, m.lukX = p, bok * 2
			m.lukY = 30 * sk * (i * 0.382 % 1)
		end
		local a = w ^ 1.7 -- rusza wolno, potem przyspiesza jak do magnesu
		local s1, s2, s3 = (1 - a) ^ 2, 2 * a * (1 - a), a * a
		m.n.Position = UO(m.p.X * s1 + ((m.p.X + cel.X) / 2 + m.lukX) * s2 + cel.X * s3, m.p.Y * s1 + (m.p.Y * 0.6 + cel.Y * 0.4 + m.lukY) * s2 + cel.Y * s3)
		local r = sk * 40 * min(1, w / 0.18) * (1 - 0.35 * a)
		m.n.Size = UO(r, r)
		m.n.Rotation = (if i % 2 == 0 then 220 else -220) * a
	end
end

---------------------------------------------------------------- kapsuła
-- ta sama barwa co orb: klasa liczby N w strefie, z której jest zwierzak
local function barwaSzansy(strefa, n) return Okna.KLASY[Wzory.klasaSzansy(strefa, n)] end
P.barwaSzansy = barwaSzansy
-- wywołuje Otwieranie: "tasma" { szansa, nazwa }, "wynik" pet, "koniec"; strefa zwierzaka jest potrzebna przy taśmie, wynik ma ją w swoim id
function P:kapsula(co, dane, strefa)
	if co == "koniec" then
		self.kapO.Visible = false
		return
	end
	self.kapO.Visible = true
	local n = dane.szansa or 1
	strefa = if co == "wynik" then Katalog.wg.PETY[dane.id].strefa else strefa
	self.kapT.Text, self.kapT.TextColor3 = Wzory.napisSzansy(n):upper(), if strefa then barwaSzansy(strefa, n) else B.BIEL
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
	if self.kapPuls then self.kapSk.Scale = 1 + 0.10 * exp(-12 * (os.clock() - self.kapPuls)) end
end
return P
