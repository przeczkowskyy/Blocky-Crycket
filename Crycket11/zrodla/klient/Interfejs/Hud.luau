-- Stałe elementy ekranu: monety, plecak i siła po lewej, sloty z paskiem poziomu na dole, wskaźnik szczęścia, przycisk strzału, zachęta „E”, napisy przyklejone do świata.
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local B = require(script.Parent:WaitForChild("Baza"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Wzory = require(Crycket:WaitForChild("Wzory"))
local Skille = require(Crycket:WaitForChild("Skille"))
local Liczby = require(Crycket:WaitForChild("Liczby"))
local UO, US, U2, V2, RGB = UDim2.fromOffset, UDim2.fromScale, UDim2.new, Vector2.new, Color3.fromRGB
local sin, min, max, exp, floor = math.sin, math.min, math.max, math.exp, math.floor
local K = Enum.KeyCode
local skrot = Liczby.skrot
local SLOT, PASEK_MIN = 50, 240 -- odstęp slotów; pasek poziomu nie robi się węższy
local H = {}

function H.mnoznik(x) -- „×2.4”, „×12”, „×1.2K”
	return "×" .. (if x < 9.95 then string.format("%.1f", x) elseif x < 100 then string.format("%d", floor(x + 0.5)) else skrot(floor(x + 0.5)))
end

function H.nowy(gui, swiat)
	local s = setmetatable({ dotyk = false, gdzie = "", monety = 0, sila = 0, xp = 0, fart = {} }, { __index = H })
	local dom = B.ramka(gui, { Name = "Hud", Size = US(1, 1), Visible = false })
	s.dom, s.gui, s.swiat = dom, gui, swiat
	s.kLobby, s.kBoisko = B.kontekst("Lobby", 2000), B.kontekst("Boisko", 2000)

	-- lewa strona: monety i zarobek zwierzaków, plecak, siła kopnięcia
	local m = B.ramka(dom, { Name = "Monety", Position = UO(12, 4), Size = UO(200, 58) })
	B.obraz(m, "moneta", { Position = UO(27, 29), Size = UO(52, 52) })
	s.monetyT = B.napis(m, { Text = "0", AnchorPoint = V2(0, 0.5), Position = UO(59, 20), Size = UO(136, 36), Obrys = 4, TextXAlignment = Enum.TextXAlignment.Left })
	s.dochodT = B.napis(m, { Text = "", AnchorPoint = V2(0, 0.5), Position = UO(60, 47), Size = UO(136, 20), Obrys = 3, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = B.ZIELEN })
	local w = B.ramka(dom, { Name = "Sila", Size = UO(200, 62) })
	B.obraz(w, "kop", { Position = UO(27, 32), Size = UO(62, 62), ZIndex = 3 })
	B.napis(w, { Text = "KICK POWER", AnchorPoint = V2(0, 0.5), Position = UO(61, 11), Size = UO(136, 16), Obrys = 2.5, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = RGB(255, 214, 160) })
	s.silaT = B.napis(w, { Text = "0", AnchorPoint = V2(0, 0.5), Position = UO(60, 39), Size = UO(136, 38), Obrys = 4, TextXAlignment = Enum.TextXAlignment.Left })
	s.silaO = w
	local e = B.guzik(dom, "plecak", { Name = "Plecak", Size = UO(76, 76) })
	s.plecakK = B.klawisz(e, "TAB", { Position = US(0.5, 0.99), Size = UO(42, 22), ZIndex = 4 })
	s.plecakO = e
	s.plecak = B.akcja(s.kLobby, "Plecak", { K.Tab, K.ButtonSelect }, e)

	-- dół: sloty (bramka i notatniki) i pasek poziomu
	local r = B.ramka(dom, { Name = "Sloty", AnchorPoint = V2(0.5, 1), Position = U2(0.5, 0, 1, -8), Size = UO(SLOT, 56) })
	s.sloty, s.slotyO, s.slotySk = {}, r, B.nowy("UIScale", {}, r)
	for i = 1, Katalog.PASEK do
		local b = B.guzik(r, "slot", { Name = "Slot" .. i, Tnij = 0.30, Position = UO(SLOT * (i - 0.5), 28), Size = UO(47, 47), Visible = false })
		local ik = B.obraz(b, "bramka", { Position = US(0.5, 0.5), Size = US(0.82, 0.82), ZIndex = 2 })
		local n = B.napis(b, { Text = tostring(i), Position = US(0.16, 0.14), Size = UO(16, 16), Obrys = 2, ZIndex = 3 })
		s.sloty[i] = { b = b, ik = ik, n = n }
		B.akcja(s.kLobby, "Slot" .. i, { K[({ "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine" })[i]] }, b):Connect(function() s.naSlot(i) end)
	end
	B.akcja(s.kLobby, "TrenujPad", { K.ButtonY }):Connect(function() s.naSlot(1) end)
	local p = B.obraz(dom, "pasek", { Name = "Pasek", Tnij = 0.5, AnchorPoint = V2(0.5, 1), Size = UO(PASEK_MIN, 28) })
	local srodek = B.ramka(p, { Position = UO(6, 5), Size = U2(1, -12, 1, -11), ClipsDescendants = true })
	s.xpP = B.obraz(srodek, "pasekZ", { AnchorPoint = V2(0, 0), Tnij = 0.46, Size = US(0, 1) })
	s.poziomT = B.napis(p, { Text = "LEVEL 1", Position = US(0.5, 0.48), Size = US(0.9, 0.64), Obrys = 2.5, ZIndex = 4 })
	s.pasekO = p

	-- zachęta przy sklepie, bramie, notatniku
	local z = B.guzik(dom, "guzG", { Name = "Zacheta", Tnij = 0.62, Size = UO(260, 58), Visible = false })
	s.zachK, s.zachKT = B.klawisz(z, "E", { Position = U2(0, 34, 0.47, 0), Size = UO(32, 30), ZIndex = 3 })
	s.zachT = B.napis(z, { Text = "", Obrys = 3, ZIndex = 3 })
	s.zachM = B.obraz(z, "moneta", { Size = UO(34, 34), ZIndex = 3, Visible = false })
	s.zachC = B.napis(z, { Text = "", AnchorPoint = V2(0, 0.5), Obrys = 3, ZIndex = 3, TextXAlignment = Enum.TextXAlignment.Left, Visible = false })
	s.zacheta = z
	s.uzyj = B.akcja(s.kLobby, "Uzyj", { K.E, K.ButtonX }, z)

	-- boisko: wskaźnik szczęścia; gniazdo koniczynki ma środek w 101, 104 i promień 59 pikseli na obrazie 880 × 208
	local f = B.obraz(dom, "fart", { Name = "Szczescie", AnchorPoint = V2(0.5, 0), Position = U2(0.5, 0, 0, 2), Size = UO(310, 73), Visible = false })
	B.obraz(f, "koniczyna", { Position = U2(0.1148, 0.8, 0.5, 0.8), Size = UO(37, 37), ZIndex = 3 })
	local tor = B.ramka(f, { Position = US(0.212, 0.262), Size = US(0.732, 0.47), ClipsDescendants = true })
	s.fartP = B.obraz(tor, "fartZ", { Tnij = 0.46, AnchorPoint = V2(0, 0), Size = US(0, 1) })
	s.fartT = B.napis(f, { Text = "×1.0", Position = US(0.50, 0.49), Size = US(0.36, 0.52), Obrys = 3.5, ZIndex = 4 })
	s.fartM = B.napis(f, { Text = "", Position = US(0.81, 0.49), Size = US(0.23, 0.28), Obrys = 2.5, ZIndex = 4, TextColor3 = RGB(255, 236, 170) })
	-- obok, nie pod nim (tam stoi siła bramkarza): mnożnik skilla i o ile szybciej ładują buty
	s.fartS = B.napis(f, { Text = "", AnchorPoint = V2(0, 0.5), Size = UO(160, 21), Obrys = 3, ZIndex = 4, TextColor3 = B.ZIELEN, TextXAlignment = Enum.TextXAlignment.Left })
	s.fartB = B.ramka(f, { Name = "Tempo", AnchorPoint = V2(0, 0.5), Size = UO(132, 24), Visible = false, ZIndex = 4 })
	B.obraz(s.fartB, "szybkosc", { Position = UO(15, 11), Size = UO(32, 32) })
	s.fartBT = B.napis(s.fartB, { Text = "", AnchorPoint = V2(0, 0.5), Position = UO(34, 12), Size = UO(98, 21), Obrys = 3, TextColor3 = B.BLEKIT, TextXAlignment = Enum.TextXAlignment.Left })
	s.fartO = f

	-- boisko: strzał i powrót
	local g = B.guzik(dom, "Slot3", { Name = "Strzal", AnchorPoint = V2(1, 1), Position = U2(1, -24, 1, -30), Size = UO(150, 128), Visible = false })
	s.strzalI = B.obraz(g, "IconBall", { Position = US(0.5, 0.47), Size = US(0.60, 0.70), ZIndex = 2 })
	B.napis(g, { Text = "SHOOT", Position = US(0.5, 0.93), Size = US(0.72, 0.26), Obrys = 4, ZIndex = 4 })
	s.strzalK, s.strzalKT = B.klawisz(g, "E", { Position = US(0.82, 0.18), Size = UO(32, 30), ZIndex = 4 })
	s.strzalO = g
	s.strzal = B.akcja(s.kBoisko, "Strzal", { K.E, K.Space, K.ButtonX }, g)
	local d = B.guzik(dom, "BtnHome", { Name = "Dom", Size = UO(56, 56), Visible = false })
	s.domO = d
	s.domA = B.akcja(s.kBoisko, "Dom", { K.H, K.ButtonB }, d)
	s.plecak2 = B.akcja(s.kBoisko, "Plecak", { K.Tab, K.ButtonSelect }, e)

	-- rada i krzyk
	s.radaT = B.napis(dom, { Name = "Rada", Size = UO(560, 24), Text = "", Obrys = 3 })
	s.krzykT = B.napis(gui, { Name = "Krzyk", Position = US(0.5, 0.30), Size = UO(620, 66), Text = "", Obrys = 5, Visible = false, ZIndex = 8 })

	-- napisy przyklejone do świata: siła bramkarzy, strzałka celu, cyferki treningu
	s.bram = {}
	for i = 1, 3 do
		local o = B.ramka(swiat, { Name = "Bramkarz" .. i, Size = UO(200, 60), AnchorPoint = V2(0.5, 1), Visible = false })
		s.bram[i] = {
			o = o, sk = B.nowy("UIScale", {}, o), kryc = 0,
			ik = B.obraz(o, "kop", { Size = UO(42, 42), ZIndex = 2 }),
			t = B.napis(o, { Text = "", AnchorPoint = V2(0, 0.5), Size = UO(140, 38), Obrys = 4, ZIndex = 2, TextXAlignment = Enum.TextXAlignment.Left }),
			n = B.napis(o, { Text = "", Position = UO(100, 9), Size = UO(200, 18), Obrys = 3, ZIndex = 2 }),
		}
	end
	s.cel = B.napis(swiat, { Name = "Cel", Text = "▼", Size = UO(54, 54), AnchorPoint = V2(0.5, 1), Obrys = 4, TextColor3 = B.ZLOTO, Visible = false })
	-- trzon: sam trójkąt po obrocie nie mówi, w którą stronę pokazuje (jest równoboczny)
	s.celT = B.nowy("Frame", { Name = "Trzon", AnchorPoint = V2(0.5, 1), Position = US(0.5, 0.36), Size = US(0.26, 0.42), BackgroundColor3 = B.ZLOTO, BorderSizePixel = 0, ZIndex = -1, Visible = false }, s.cel)
	B.nowy("UICorner", { CornerRadius = UDim.new(0.3, 0) }, s.celT)
	B.nowy("UIStroke", { Thickness = 4, Color = B.ATRAMENT }, s.celT)
	s.cyfry, s.nrCyfry = {}, 0
	for i = 1, 12 do
		s.cyfry[i] = { n = B.napis(swiat, { Name = "Plus" .. i, Text = "", Size = UO(150, 44), Obrys = 3.5, Visible = false }), od = -9 }
	end
	return s
end

---------------------------------------------------------------- stan gracza
-- st: cały stan; co nowego wskakuje, a monety i siła doliczają się płynnie w `klatka`
function H:stan(st)
	self.st = st
	self.razem = Wzory.silaRazem(st)
	self.poziomT.Text = "LEVEL " .. st.poziom
	self.dochodT.Text = if (st.dochod or 0) > 0 then "+" .. skrot(st.dochod) .. "/s" else "NO PETS YET"
	local skill = Skille.A[st.skill or "zwykly"]
	B.dajObraz(self.strzalI, skill.ikona)
	for i, x in self.sloty do
		local id = if i == 1 then st.bramka else st.notesy[i - 1]
		if id and x.id ~= id then B.dajObraz(x.ik, id) end
		x.id = id
	end
	self:uloz()
end
-- układ zależy od urządzenia i miejsca: na dole pasek nad slotami (tylko zajętymi), wyżej rada i zachęta; po lewej monety, plecak, siła
function H:uloz()
	local dotyk, lobby, n = self.dotyk, self.gdzie == "lobby", 0
	for i, x in self.sloty do
		x.b.Visible = x.id ~= nil and (not dotyk or i <= 6) -- na telefonie najwyżej sześć, reszta w plecaku
		if x.b.Visible then
			n += 1
			x.b.Position = UO(SLOT * (n - 0.5), 28)
		end
	end
	local sk = if dotyk then 1.45 else 1 -- kratka ma mieć na telefonie co najmniej 42 piksele
	self.slotyO.Size, self.slotySk.Scale = UO(SLOT * n, 56), sk
	self.pasekO.Size = UO(if lobby then max(PASEK_MIN, (SLOT * n - 3) * sk) else 300, 28)
	local y = if lobby then 8 + 56 * sk + 3 else 14
	self.pasekO.Position = U2(0.5, 0, 1, -y)
	self.radaT.Position, self.zacheta.Position = U2(0.5, 0, 1, -y - 46), U2(0.5, 0, 1, -y - 96)
	-- na dotyku lewy dolny róg należy do gałki, więc wszystko stoi w górnym pasie
	self.silaO.AnchorPoint, self.silaO.Position = V2(0, if dotyk then 0 else 1), if dotyk then UO(12, 64) else U2(0, 12, 1, -10)
	self.plecakO.Position = if dotyk then UO(240, 40) else U2(0, 52, 0.5, -10)
	self.domO.Position = if dotyk then UO(240, 112) else U2(0, 52, 0.5, 80) -- na dotyku pod plecakiem: obok, na tablecie, stykał się ze szczęściem
end
function H:zaznacz(i) -- świecący slot: trening albo notatnik w łapce
	if i == self.zazn then return end
	self.zazn = i
	for q, x in self.sloty do
		B.dajObraz(x.b, if q == i then "slotG" else "slot", 0.30)
		x.b.Size = if q == i then UO(56, 56) else UO(47, 47)
	end
end

---------------------------------------------------------------- ekrany
function H:ekran(n) -- "lobby" | "boisko" | "" (nic)
	self.gdzie = n
	self.dom.Visible = n ~= ""
	local l, b = n == "lobby", n == "boisko"
	self.kLobby.Enabled, self.kBoisko.Enabled = l, b
	self.slotyO.Visible = l
	self.fartO.Visible, self.strzalO.Visible, self.domO.Visible = b, b, b
	if not l then self:zachec(nil) end
	if n == "" then self:bramkarze(nil) end
	self:uloz()
end
function H:zachec(tekst, cena) -- nil chowa; z ceną: moneta i liczba, a gdy na to nie stać, szary przycisk
	local barwa = if cena and self.st and self.st.monety < cena then "guzS" else "guzG"
	if self.zachB == tekst and self.zachCB == cena and self.zachBarwa == barwa then return end
	local nowe = self.zachB ~= tekst
	self.zachB, self.zachCB = tekst, cena
	self.zacheta.Visible = tekst ~= nil
	if not tekst then return end
	if self.zachBarwa ~= barwa then
		self.zachBarwa = barwa
		B.dajObraz(self.zacheta, barwa, 0.62)
	end
	self.zachT.Text = tekst
	self:_ulozZachete()
	if nowe then B.podskok(self.zacheta, 0.7) end
end
function H:_ulozZachete()
	local cena = self.zachCB
	local lewy, W = if self.dotyk then 24 else 60, if cena then 330 else 260
	self.zachM.Visible, self.zachC.Visible = cena ~= nil, cena ~= nil
	local prawy = 20
	if cena then
		local t = skrot(cena)
		prawy = min(130, 62 + B.szerokosc(t, 27))
		self.zachC.Text = t
		self.zachM.Position = U2(1, 18 - prawy, 0.46, 0)
		self.zachC.Position, self.zachC.Size = U2(1, 40 - prawy, 0.46, 0), UO(prawy - 52, 27)
	end
	self.zacheta.Size = UO(W, 58)
	self.zachT.Position, self.zachT.Size = U2(0, (lewy + W - prawy) / 2, 0.46, 0), UO(W - prawy - lewy - 4, 27)
end
function H:rada(t) if self.radaB ~= t then self.radaB, self.radaT.Text = t, t or "" end end
function H:krzycz(tekst, kolor, ile)
	local n = self.krzykT
	n.Text, n.TextColor3, n.Visible = tekst, kolor or B.BIEL, true
	B.podskok(n, 0.4)
	local nr = (self.krzykNr or 0) + 1
	self.krzykNr = nr
	task.delay(ile or 1.3, function() if self.krzykNr == nr then n.Visible = false end end)
end
function H:szczescie(x, maks, skill, tempo) -- x: teraz, maks: strefy, skill: mnożnik skilla, tempo: ile razy szybciej ładuje się niż bez butów
	local f = self.fart
	f.x, f.maks, f.skill, f.tempo = x, maks, skill, tempo or 1
end

---------------------------------------------------------------- świat → ekran
local function naEkran(p)
	local kam = workspace.CurrentCamera
	local q, widac = kam:WorldToViewportPoint(p)
	return q, widac and q.Z > 0, kam
end
-- lista: { { p = punkt w świecie, nazwa, sila, ma = gracz da radę }, … }, najwyżej trzy; nil chowa.
-- Napis stoi dokładnie nad punktem: nic go nie dosuwa do brzegu ani nie odsuwa, poza kadrem znika. Zasłonięty przez bliższy napis gaśnie.
function H:bramkarze(lista)
	local teraz = os.clock()
	local dt = min(0.1, teraz - (self.bramOd or teraz))
	self.bramOd = teraz
	for i, b in self.bram do
		local w = lista and lista[i]
		b.z = nil
		if w then
			local q, widac, kam = naEkran(w.p)
			if widac then
				b.x, b.y, b.z = q.X, q.Y, q.Z
				b.s = max(0.52, kam.ViewportSize.Y / 580 * math.clamp(42 / q.Z, 0.6, 1.5)) -- na telefonie daleka nazwa ma być jeszcze czytelna
				b.sk.Scale, b.o.Position = b.s, UO(q.X, q.Y)
				if b.sila ~= w.sila or b.ma ~= w.ma or b.nazwa ~= w.nazwa then
					b.sila, b.ma, b.nazwa = w.sila, w.ma, w.nazwa
					local t = skrot(w.sila)
					local lewy = 100 - (46 + B.szerokosc(t, 36)) / 2
					b.t.Text, b.n.Text, b.t.TextColor3 = t, w.nazwa:upper(), if w.ma then B.ZIELEN else B.CZERWIEN
					b.ik.Position, b.t.Position = UO(lewy + 21, 39), UO(lewy + 46, 39)
				end
			end
		end
		b.o.Visible = b.z ~= nil
	end
	for _, b in self.bram do
		if not b.z then
			b.kryc = 0
			continue
		end
		local cel, nad = 1, 1
		for _, c in self.bram do
			if c ~= b and c.z then
				if c.z > b.z then nad += 1
				elseif math.abs(c.x - b.x) < 75 * (b.s + c.s) and b.y > c.y - 60 * c.s and c.y > b.y - 60 * b.s then cel = 0 end
			end
		end
		b.o.ZIndex = nad
		b.kryc += math.clamp(cel - b.kryc, -dt * 6, dt * 6)
		if b.przez ~= 1 - b.kryc then
			b.przez = 1 - b.kryc
			b.t.TextTransparency, b.n.TextTransparency, b.ik.ImageTransparency = b.przez, b.przez, b.przez
			b.t.UIStroke.Transparency, b.n.UIStroke.Transparency = b.przez, b.przez
		end
	end
end
function H:strzalka(p, t, skad) -- p: cel, skad: gdzie stoi kotek (świat); nil chowa
	local o = self.cel
	if not p then
		o.Visible = false
		return
	end
	local q, widac, kam = naEkran(p + Vector3.yAxis * (0.7 * sin(t * 5)))
	o.Visible, self.celT.Visible = true, not widac
	if widac then
		local r = math.clamp(1500 / max(12, q.Z), 26, 70)
		o.Size, o.Position, o.Rotation = UO(r, r), UO(q.X, q.Y), 0
		return
	end
	-- cel poza kadrem (piłka za plecami): strzałka na owalu wokół środka ekranu pokazuje, w którą stronę biec
	local e, prawo, w = kam.ViewportSize, kam.CFrame.RightVector, p - (skad or kam.CFrame.Position)
	local k = V2(w:Dot(prawo), w:Dot(prawo:Cross(Vector3.yAxis))) -- za plecami kamery = w dół ekranu
	k = if k.Magnitude > 0.01 then k.Unit else V2(0, 1)
	local r, d = e.Y / 580 * 52, 1 + 0.05 * sin(t * 8)
	o.Size, o.Position = UO(r, r), UO(e.X * (0.5 + 0.34 * d * k.X), e.Y * (0.5 + 0.24 * d * k.Y) + r / 2)
	o.Rotation = math.deg(math.atan2(k.Y, k.X)) - 90
end
function H:plus(tekst, p, kolor, t) -- cyferka wyskakuje ze świata i odlatuje
	self.nrCyfry = self.nrCyfry % #self.cyfry + 1
	local c = self.cyfry[self.nrCyfry]
	c.n.Text, c.n.TextColor3, c.p, c.od, c.bok = tekst, kolor or B.BIEL, p, t, (math.random() - 0.5) * 2.6
end

---------------------------------------------------------------- jedna klatka
function H:klatka(t, dt)
	local st = self.st
	if not st then return end
	local k = 1 - exp(-dt * 9)
	if self.dom.Visible then
		local function dolicz(ma, cel) return if math.abs(cel - ma) < max(0.6, cel * 0.0005) then cel else ma + (cel - ma) * k end
		self.monety, self.sila = dolicz(self.monety, st.monety), dolicz(self.sila, self.razem)
		local a, b = skrot(floor(self.monety + 0.5)), skrot(floor(self.sila + 0.5))
		if a ~= self.monetyT.Text then self.monetyT.Text = a end
		if b ~= self.silaT.Text then self.silaT.Text = b end
		local cel = st.xp / max(1, st.xpMax)
		if self.poz ~= st.poziom then
			if self.poz and st.poziom > self.poz then
				self.xp = 0
				B.podskok(self.pasekO, 1.25)
				if self.gdzie == "lobby" then self:krzycz("LEVEL " .. st.poziom .. "!", B.ZLOTO, 1.0) end
			end
			self.poz = st.poziom
		end
		self.xp += (cel - self.xp) * k
		self.xpP.Size = US(self.xp, 1)
		self.xpP.Visible = self.xp > 0.01
	end
	local f = self.fart
	if self.fartO.Visible and f.x then
		local u = (f.x - 1) / max(0.01, f.maks - 1)
		self.fartP.Size, self.fartP.Visible = US(math.clamp(u, 0, 1), 1), u > 0.01
		local tx = H.mnoznik(f.x)
		if tx ~= self.fartT.Text then self.fartT.Text = tx end
		self.fartT.TextColor3 = B.BIEL:Lerp(B.ZIELEN, math.clamp(u, 0, 1))
		self.fartM.Text = if u >= 0.999 then "MAX!" else "MAX " .. H.mnoznik(f.maks):gsub("%.0$", "")
		if f.skill ~= f.skillB or f.tempo ~= f.tempoB then
			f.skillB, f.tempoB = f.skill, f.tempo
			local szybki = f.tempo > 1.05
			self.fartS.Text = if f.skill > 1 then "SKILL LUCK ×" .. tostring(f.skill) else ""
			self.fartS.Position = UO(316, if szybki then 24 else 37)
			self.fartB.Visible, self.fartB.Position = szybki, UO(314, if f.skill > 1 then 50 else 37)
			if szybki then self.fartBT.Text = H.mnoznik(f.tempo) .. " FAST" end
		end
		self.fartO.Rotation = if u >= 0.999 then 0.8 * sin(t * 9) else 0
	end
	for _, c in self.cyfry do
		local e = t - c.od
		if e < 0 or e > 0.95 then
			c.n.Visible = false
			continue
		end
		local q, widac = naEkran(c.p + Vector3.new(c.bok * e, 1.0 + 3.6 * (1 - (1 - min(1, e / 0.8)) ^ 2), 0))
		c.n.Visible = widac
		if widac then
			local r = math.clamp(1300 / max(10, q.Z), 24, 62) * (1 + 0.5 * exp(-9 * e))
			c.n.Size, c.n.Position = UO(r * 4, r), UO(q.X, q.Y)
			c.n.TextTransparency = max(0, (e - 0.65) / 0.3)
			c.n.UIStroke.Transparency = c.n.TextTransparency
		end
	end
end

---------------------------------------------------------------- dotyk, klawiatura, pad
function H:sterowanie(dotyk, pad)
	self.dotyk = dotyk
	self.zachK.Visible, self.strzalK.Visible, self.plecakK.Visible = not dotyk, not dotyk, not dotyk and not pad
	self.zachKT.Text, self.strzalKT.Text = if pad then "X" else "E", if pad then "X" else "E"
	self:_ulozZachete()
	for _, x in self.sloty do x.n.Visible = not dotyk end
	self:uloz()
end
return H
