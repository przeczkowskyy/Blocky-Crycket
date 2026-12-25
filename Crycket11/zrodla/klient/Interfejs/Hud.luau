-- Stałe elementy ekranu: monety, siła i poziom, dziewięć slotów, plecak, wskaźnik szczęścia, przycisk strzału, zachęta „E”, napisy przyklejone do świata.
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local B = require(script.Parent:WaitForChild("Baza"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Wzory = require(Crycket:WaitForChild("Wzory"))
local Skille = require(Crycket:WaitForChild("Skille"))
local Liczby = require(Crycket:WaitForChild("Liczby"))
local UO, US, U2, V2, RGB = UDim2.fromOffset, UDim2.fromScale, UDim2.new, Vector2.new, Color3.fromRGB
local sin, cos, min, max, exp, floor, rad = math.sin, math.cos, math.min, math.max, math.exp, math.floor, math.rad
local K = Enum.KeyCode
local skrot = Liczby.skrot
local H = {}

function H.mnoznik(x) -- „×2.4”, „×12”, „×1.2K”
	return "×" .. (if x < 9.95 then string.format("%.1f", x) elseif x < 100 then string.format("%d", floor(x + 0.5)) else skrot(floor(x + 0.5)))
end

function H.nowy(gui, swiat)
	local s = setmetatable({ dotyk = false, monety = 0, sila = 0, xp = 0, licznik = 0 }, { __index = H })
	local dom = B.ramka(gui, { Name = "Hud", Size = US(1, 1), Visible = false })
	s.dom, s.gui, s.swiat = dom, gui, swiat
	s.kLobby, s.kBoisko = B.kontekst("Lobby", 2000), B.kontekst("Boisko", 2000)

	-- monety i zarobek zwierzaków
	local m = B.obraz(dom, "plyta", { Name = "Monety", Tnij = 0.46, AnchorPoint = V2(0, 0), Position = UO(12, 6), Size = UO(206, 63) })
	B.obraz(m, "moneta", { Position = U2(0, 32, 0.5, 0), Size = UO(52, 52) })
	s.monetyT = B.napis(m, { Text = "0", Position = US(0.62, 0.36), Size = US(0.62, 0.50), Obrys = 3, TextXAlignment = Enum.TextXAlignment.Left })
	s.dochodT = B.napis(m, { Text = "", Position = US(0.62, 0.74), Size = US(0.62, 0.27), Obrys = 2, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = B.ZIELEN })
	s.monetyO = m

	-- siła kopnięcia i pasek poziomu
	local w = B.ramka(dom, { Name = "Sila", AnchorPoint = V2(0, 1), Position = U2(0, 14, 1, -12), Size = UO(244, 92) })
	B.obraz(w, "kop", { Position = UO(38, 30), Size = UO(74, 74), ZIndex = 3 })
	s.silaT = B.napis(w, { Text = "0", AnchorPoint = V2(0, 0.5), Position = UO(80, 34), Size = UO(160, 42), Obrys = 4, TextXAlignment = Enum.TextXAlignment.Left })
	B.napis(w, { Text = "KICK POWER", AnchorPoint = V2(0, 0.5), Position = UO(81, 7), Size = UO(150, 14), Obrys = 2, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = RGB(255, 214, 160) })
	local p = B.obraz(w, "pasek", { Name = "Pasek", Tnij = 0.55, Position = UO(122, 76), Size = UO(240, 30) })
	local srodek = B.ramka(p, { Position = UO(7, 6), Size = U2(1, -14, 1, -13), ClipsDescendants = true })
	s.xpP = B.obraz(srodek, "pasekZ", { AnchorPoint = V2(0, 0), Tnij = 0.5, Size = US(0, 1) })
	s.poziomT = B.napis(p, { Text = "LEVEL 1", Position = US(0.5, 0.47), Size = US(0.9, 0.56), Obrys = 2.5, ZIndex = 4 })
	s.silaO, s.pasekO = w, p

	-- sloty 1–9: bramka i notatniki, obok plecak
	local ile = Katalog.PASEK
	local r = B.ramka(dom, { Name = "Sloty", AnchorPoint = V2(0.5, 1), Position = U2(0.5, 26, 1, -10), Size = UO(ile * 50 + 70, 58) })
	s.sloty, s.slotyO, s.slotySk = {}, r, B.nowy("UIScale", {}, r)
	for i = 1, ile do
		local b = B.guzik(r, "slot", { Name = "Slot" .. i, Tnij = 0.30, Position = UO(24 + 50 * (i - 1), 32), Size = UO(47, 47) })
		local ik = B.obraz(b, "bramka", { Position = US(0.5, 0.5), Size = US(0.82, 0.82), Visible = false, ZIndex = 2 })
		local n = B.napis(b, { Text = tostring(i), Position = US(0.16, 0.14), Size = UO(16, 16), Obrys = 2, ZIndex = 3 })
		s.sloty[i] = { b = b, ik = ik, n = n }
		B.akcja(s.kLobby, "Slot" .. i, { K[({ "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine" })[i]] }, b):Connect(function() s.naSlot(i) end)
	end
	B.akcja(s.kLobby, "TrenujPad", { K.ButtonY }):Connect(function() s.naSlot(1) end)
	local e = B.guzik(r, "plecak", { Name = "Plecak", Position = UO(24 + 50 * ile + 12, 28), Size = UO(64, 64) })
	s.plecakK = B.klawisz(e, "TAB", { Position = US(0.5, 0.98), Size = UO(38, 20), ZIndex = 4 })
	s.nowosc = B.obraz(e, "ptaszek", { Position = US(0.9, 0.12), Size = US(0.4, 0.4), Visible = false, ZIndex = 4 })
	s.plecak = B.akcja(s.kLobby, "Plecak", { K.Tab, K.ButtonSelect }, e)

	-- zachęta przy sklepie, bramie, notatniku
	local z = B.guzik(dom, "guzG", { Name = "Zacheta", Tnij = 0.62, Position = U2(0.5, 0, 1, -112), Size = UO(260, 58), Visible = false })
	s.zachK, s.zachKT = B.klawisz(z, "E", { Position = U2(0, 34, 0.47, 0), Size = UO(32, 30), ZIndex = 3 })
	s.zachT = B.napis(z, { Text = "", Position = US(0.56, 0.46), Size = US(0.70, 0.46), Obrys = 3, ZIndex = 3 })
	s.zacheta = z
	s.uzyj = B.akcja(s.kLobby, "Uzyj", { K.E, K.ButtonX }, z)

	-- boisko: wskaźnik szczęścia
	local f = B.obraz(dom, "fart", { Name = "Szczescie", AnchorPoint = V2(0.5, 0), Position = U2(0.5, 0, 0, 2), Size = UO(412, 96), Visible = false })
	B.obraz(f, "koniczyna", { Position = US(0.114, 0.49), Size = US(0.15, 0.60), ZIndex = 3 })
	local tor = B.ramka(f, { Position = US(0.212, 0.272), Size = US(0.732, 0.455), ClipsDescendants = true })
	s.fartP = B.obraz(tor, "fartZ", { Tnij = 0.6, AnchorPoint = V2(0, 0), Size = US(0, 1) })
	s.fartT = B.napis(f, { Text = "×1.0", Position = US(0.52, 0.49), Size = US(0.36, 0.50), Obrys = 4, ZIndex = 4 })
	s.fartM = B.napis(f, { Text = "", Position = US(0.82, 0.49), Size = US(0.22, 0.24), Obrys = 2.5, ZIndex = 4, TextColor3 = RGB(255, 236, 170) })
	s.fartS = B.napis(f, { Text = "", Position = US(0.56, 1.02), Size = US(0.8, 0.22), Obrys = 2.5, ZIndex = 4, TextColor3 = B.ZIELEN })
	s.fartO = f

	-- boisko: strzał i powrót
	local g = B.guzik(dom, "Slot3", { Name = "Strzal", AnchorPoint = V2(1, 1), Position = U2(1, -24, 1, -30), Size = UO(150, 128), Visible = false })
	s.strzalI = B.obraz(g, "IconBall", { Position = US(0.5, 0.47), Size = US(0.60, 0.70), ZIndex = 2 })
	B.napis(g, { Text = "SHOOT", Position = US(0.5, 0.93), Size = US(0.72, 0.26), Obrys = 4, ZIndex = 4 })
	s.strzalK, s.strzalKT = B.klawisz(g, "E", { Position = US(0.82, 0.18), Size = UO(32, 30), ZIndex = 4 })
	s.strzalO = g
	s.strzal = B.akcja(s.kBoisko, "Strzal", { K.E, K.Space, K.ButtonX }, g)
	local d = B.guzik(dom, "BtnHome", { Name = "Dom", Position = UO(262, 40), Size = UO(56, 56), Visible = false })
	s.domO = d
	s.domA = B.akcja(s.kBoisko, "Dom", { K.H, K.ButtonB }, d)
	s.plecak2 = B.akcja(s.kBoisko, "Plecak", { K.Tab, K.ButtonSelect })

	-- rada i krzyk
	s.radaT = B.napis(dom, { Name = "Rada", Position = U2(0.5, 0, 1, -84), Size = UO(460, 24), Text = "", Obrys = 3 })
	s.radaP = s.radaT.Position
	s.krzykT = B.napis(gui, { Name = "Krzyk", Position = US(0.5, 0.30), Size = UO(620, 66), Text = "", Obrys = 5, Visible = false, ZIndex = 8 })

	-- napisy przyklejone do świata: wymagana siła bramkarza, strzałka celu, cyferki treningu
	local br = B.obraz(swiat, "plyta", { Name = "Bramkarz", Tnij = 0.42, Size = UO(190, 56), AnchorPoint = V2(0.5, 1), Visible = false })
	B.obraz(br, "kop", { Position = U2(0, 29, 0.5, 0), Size = UO(46, 46), ZIndex = 2 })
	s.brT = B.napis(br, { Text = "25", Position = US(0.64, 0.60), Size = US(0.58, 0.60), Obrys = 3, ZIndex = 2 })
	s.brN = B.napis(br, { Text = "", Position = US(0.62, 0.17), Size = US(0.66, 0.30), Obrys = 2.5, ZIndex = 2, TextColor3 = RGB(226, 214, 255) })
	s.brSk = B.nowy("UIScale", {}, br)
	s.brO = br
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
		x.ik.Visible = id ~= nil
		if id and x.id ~= id then B.dajObraz(x.ik, id) end
		x.id = id
		x.b.Visible = not self.dotyk or (id ~= nil and i <= 6) -- na telefonie najwyżej sześć, reszta w plecaku
	end
	self:uloz()
end
function H:uloz() -- na dotyku widać tylko zajęte sloty
	local n = 0
	for _, x in self.sloty do
		if x.b.Visible then
			x.b.Position = UO(24 + 50 * n, 32)
			n += 1
		end
	end
	self.slotyO.Plecak.Position = UO(24 + 50 * n + 12, 28)
	self.slotyO.Size = UO(n * 50 + 70, 58)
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
	if not l then self.zacheta.Visible = false end
	if not b then self.brO.Visible = false end
end
function H:zachec(tekst) -- nil chowa
	if self.zachB == tekst then return end
	self.zachB = tekst
	self.zacheta.Visible = tekst ~= nil
	if tekst then
		self.zachT.Text = tekst
		B.podskok(self.zacheta, 0.7)
	end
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
function H:szczescie(x, maks, skill) -- x: teraz, maks: strefy, skill: mnożnik skilla
	self.fart = { x = x, maks = maks, skill = skill }
end

---------------------------------------------------------------- świat → ekran
local function naEkran(p)
	local kam = workspace.CurrentCamera
	local q, widac = kam:WorldToViewportPoint(p)
	return q, widac and q.Z > 0, kam
end
function H:bramkarz(p, nazwa, wymagana, ma) -- nil chowa
	local o = self.brO
	if not p then
		o.Visible = false
		return
	end
	local q, widac, kam = naEkran(p)
	o.Visible = widac
	if not widac then return end
	local sk = math.clamp(kam.ViewportSize.Y / 580 * 34 / max(20, q.Z), 0.5, 1.6)
	local f, gora = self.fartO, 0 -- nie wchodzi pod miernik szczęścia ani pod dopisek skilla
	if f.Visible then
		gora = f.AbsolutePosition.Y - o.Parent.AbsolutePosition.Y + f.AbsoluteSize.Y * (if self.fartS.Text == "" then 1 else 1.14)
	end
	o.Position = UO(q.X, max(q.Y, gora + o.Size.Y.Offset * o.AnchorPoint.Y * sk))
	self.brSk.Scale = sk
	if self.brW ~= wymagana or self.brMa ~= ma then
		self.brW, self.brMa = wymagana, ma
		self.brT.Text, self.brN.Text = skrot(wymagana), nazwa:upper()
		self.brT.TextColor3 = if ma then B.ZIELEN else B.CZERWIEN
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
	if self.fartO.Visible and f then
		local u = (f.x - 1) / max(0.01, f.maks - 1)
		self.fartP.Size, self.fartP.Visible = US(math.clamp(u, 0, 1), 1), u > 0.01
		local tx = H.mnoznik(f.x)
		if tx ~= self.fartT.Text then self.fartT.Text = tx end
		self.fartT.TextColor3 = B.BIEL:Lerp(B.ZIELEN, math.clamp(u, 0, 1))
		self.fartM.Text = if u >= 0.999 then "MAX!" else "MAX " .. H.mnoznik(f.maks):gsub("%.0$", "")
		self.fartS.Text = if f.skill > 1 then "SKILL LUCK ×" .. tostring(f.skill) else ""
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
	self.zachT.Position = US(if dotyk then 0.5 else 0.56, 0.46)
	for _, x in self.sloty do x.n.Visible = not dotyk end
	-- na dotyku lewy dolny róg należy do gałki, więc siła stoi pod monetami
	self.silaO.AnchorPoint, self.silaO.Position = V2(0, if dotyk then 0 else 1), if dotyk then UO(14, 82) else U2(0, 14, 1, -12)
	self.slotySk.Scale = if dotyk then 1.45 else 1 -- kratka ma mieć na telefonie co najmniej 42 piksele
	local wyzej = if dotyk then 28 else 0
	self.zacheta.Position, self.radaT.Position = U2(0.5, 0, 1, -112 - wyzej), self.radaP - UO(0, wyzej)
	if self.st then self:stan(self.st) end
end
return H
