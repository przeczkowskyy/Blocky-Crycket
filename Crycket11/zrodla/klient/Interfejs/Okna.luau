-- Okna: trzy sklepy (lista kart, co trzy przedmioty inny kolor) i plecak (kafelki, a pod nimi opis klikniętego i przyciski).
local GuiService = game:GetService("GuiService")
local UserInputService = game:GetService("UserInputService")
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local B = require(script.Parent:WaitForChild("Baza"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Wzory = require(Crycket:WaitForChild("Wzory"))
local Skille = require(Crycket:WaitForChild("Skille"))
local Liczby = require(Crycket:WaitForChild("Liczby"))
local UO, US, U2, V2, RGB = UDim2.fromOffset, UDim2.fromScale, UDim2.new, Vector2.new, Color3.fromRGB
local min, max, floor, ceil = math.min, math.max, math.floor, math.ceil
local skrot = Liczby.skrot
local K = Enum.KeyCode
local O = {}
O.__index = O
local SZER, WYS, KARTA, ODST = 870, 502, 74, 6
local LISTA = 742 -- szerokość ciemnego środka okna
local W_RZEDZIE, KAF_X, KAF_Y, RZEDOW = 7, 105, 97, 5 -- kafelki: ile obok siebie, odstępy, ile rzędów naraz istnieje
local SERIA = { Green = RGB(132, 220, 92), Blue = RGB(100, 186, 255), Pink = RGB(255, 128, 200), Gold = RGB(255, 200, 70) }
local KLASY = {} -- [klasa 1–5] = barwa
for _, r in Katalog.RZADKOSCI do KLASY[r.nr] = r.kolor end
local WAR = { zwykly = RGB(255, 255, 255), gold = RGB(255, 214, 80), rainbow = RGB(255, 150, 230), diamond = RGB(130, 235, 255) }
local ZAKL = { { "skille", "SKILLS" }, { "notesy", "NOTES" }, { "buty", "BOOTS" }, { "bramki", "GOALS" }, { "pety", "PETS" } }

-- f: { akcja(nazwa, ...) → ok, wynik, otwarto(), zamknieto(), trzymaj(id) }
function O.nowe(gui, f)
	local s = setmetatable({ gui = gui, f = f, otwarte = nil, zakl = "skille", wyb = {}, rzeczy = {}, kafle = {} }, O)
	local dom = B.ramka(gui, { Name = "okno", Size = US(1, 1), Visible = false })
	s.dom = dom
	s.k = B.kontekst("Okno", 2100)
	local tlo = B.nowy("TextButton", { Name = "Tlo", Text = "", AutoButtonColor = false, Selectable = false, AnchorPoint = V2(0.5, 0.5), Position = US(0.5, 0.5), Size = U2(2, 800, 2, 800), BackgroundColor3 = RGB(24, 10, 50), BackgroundTransparency = 0.5, BorderSizePixel = 0 }, dom)
	tlo.Activated:Connect(function() s:zamknij() end)
	-- rama rozciąga się w środku, wstążka i rogi zostają nieruszone
	local rama = B.obraz(dom, "okno", { Name = "Rama", Tnij = WYS / 704, Position = US(0.5, 0.5), Size = UO(SZER, WYS), Selectable = false, SelectionGroup = true })
	for _, k in { "Up", "Down", "Left", "Right" } do rama["SelectionBehavior" .. k] = Enum.SelectionBehavior.Stop end
	B.nowy("TextButton", { Text = "", BackgroundTransparency = 1, Size = US(1, 1), AutoButtonColor = false, Selectable = false, ZIndex = 0 }, rama) -- klik w okno nie zamyka
	s.rama = rama
	s.ramaSk = B.nowy("UIScale", {}, rama)
	s.tytul = B.napis(rama, { Name = "Tytul", Text = "", Position = U2(0.5, 0, 0, 37), Size = UO(420, 42), Obrys = 4, ZIndex = 4 }) -- środek wstążki
	s.zam = B.guzik(rama, "BtnClose", { Name = "Zamknij", Position = U2(1, -34, 0, 66), Size = UO(60, 60), ZIndex = 6 })
	s.monetaI = B.obraz(rama, "moneta", { Name = "Moneta", Size = UO(32, 32), ZIndex = 4 })
	s.monetyT = B.napis(rama, { Name = "Monety", Text = "", AnchorPoint = V2(0, 0.5), Size = UO(150, 27), Obrys = 3, ZIndex = 4, TextXAlignment = Enum.TextXAlignment.Left })
	s.lista = B.nowy("ScrollingFrame", { Name = "Lista", BackgroundTransparency = 1, BorderSizePixel = 0, ScrollingDirection = Enum.ScrollingDirection.Y, ScrollBarThickness = 8, ScrollBarImageColor3 = RGB(196, 140, 255), ElasticBehavior = Enum.ElasticBehavior.WhenScrollable, Selectable = false, ZIndex = 3 }, rama)
	s.lista:GetPropertyChangedSignal("CanvasPosition"):Connect(function() s:_przewin() end)
	s.zazn = B.obraz(s.lista, "kafelO", { Name = "Zaznaczenie", Tnij = 0.30, Size = UO(KAF_X + 2, KAF_Y + 3), ZIndex = 0, Visible = false }) -- pod kafelkiem, wystaje dookoła
	s.info = B.nowy("Frame", { Name = "Info", Position = UO(66, 346), Size = UO(738, 82), BackgroundColor3 = RGB(80, 56, 138), BorderSizePixel = 0, ZIndex = 4, Visible = false }, rama)
	B.rogi(s.info, UDim.new(0, 14))
	s.uwaga = B.napis(rama, { Name = "Uwaga", Text = "", Position = US(0.5, 0.925), Size = US(0.7, 0.05), Obrys = 2.5, ZIndex = 5 })
	s.zakladki = {}
	for i, z in ZAKL do
		local b = B.guzik(rama, "zakl2", { Name = "Zakl_" .. z[1], Tnij = 0.42, Position = UO(SZER * 0.5 + (i - 3) * 146, 127), Size = UO(144, 36), ZIndex = 3 })
		B.napis(b, { Text = z[2], Position = US(0.5, 0.55), Size = US(0.8, 0.64), Obrys = 2.5 })
		b.Activated:Connect(function() s:pokazZakladke(z[1]) end)
		local palec = B.nowy("TextButton", { Name = "Palec", Text = "", BackgroundTransparency = 1, Selectable = false, AnchorPoint = V2(0.5, 1), Position = U2(0.5, 0, 1, 4), Size = U2(1, 2, 0, 72) }, b) -- na telefonie zakładka jest niska, więc dotyk łapie też miejsce nad nią
		palec.Activated:Connect(function() s:pokazZakladke(z[1]) end)
		s.zakladki[z[1]] = b
	end
	B.akcja(s.k, "Zamknij", { K.Tab, K.E, K.Q, K.ButtonB }, s.zam):Connect(function() s:zamknij() end)
	for nazwa, w in { ZaklLewo = { K.ButtonL1, -1 }, ZaklPrawo = { K.ButtonR1, 1 } } do -- zakładki z pada
		B.akcja(s.k, nazwa, { w[1] }):Connect(function()
			if s.otwarte ~= "plecak" then return end
			for i, z in ZAKL do if z[1] == s.zakl then return s:pokazZakladke(ZAKL[(i - 1 + w[2]) % #ZAKL + 1][1]) end end
		end)
	end
	return s
end
function O:dopasuj(wysokosc, szerokosc) -- na niskim ekranie całe okno maleje, żeby nic się nie ucięło
	self.ramaSk.Scale = min(1.08, wysokosc / (WYS + 14), szerokosc / (SZER + 40))
end

---------------------------------------------------------------- karty
local function guzikKarty(karta, w) -- w: { tekst, barwa = "guzG"|"guzO"|"guzS", moneta = bool }
	local g = B.guzik(karta, w.barwa, { Name = "Guzik", Tnij = 0.5, AnchorPoint = V2(0.5, 0.5), Position = U2(1, -76, 0.48, 0), Size = UO(132, 48), ZIndex = 3 })
	if w.moneta then B.obraz(g, "moneta", { Position = U2(0, 24, 0.47, 0), Size = UO(32, 32), ZIndex = 4 }) end
	B.napis(g, { Text = w.tekst, Position = US(if w.moneta then 0.60 else 0.5, 0.46), Size = US(if w.moneta then 0.58 else 0.84, 0.52), Obrys = 3, ZIndex = 4 })
	return g
end
-- k: { kolor, ikona, nazwa, opis = { { ikona, tekst } }, guzik, klik }
function O:karta(nr, k)
	local x = B.obraz(self.lista, "karta" .. k.kolor, { Name = k.id, Tnij = KARTA / 190, AnchorPoint = V2(0, 0), Position = UO(2, (nr - 1) * (KARTA + ODST)), Size = UO(LISTA - 14, KARTA) })
	x:SetAttribute("Karta", true)
	B.obraz(x, k.ikona, { Position = UO(39, 36), Size = UO(66, 66), ZIndex = 2 })
	B.napis(x, { Text = k.nazwa, AnchorPoint = V2(0, 0.5), Position = UO(84, 21), Size = UO(440, 25), Obrys = 3, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2 })
	local px = 82
	for _, o in k.opis do
		if o[1] then
			B.obraz(x, o[1], { AnchorPoint = V2(0, 0.5), Position = UO(px, 51), Size = UO(32, 32), ZIndex = 2 })
			px += 33
		end
		local n = B.napis(x, { Text = o[2], AnchorPoint = V2(0, 0.5), Position = UO(px, 51), Size = UO(o[3] or 62, 21), Obrys = 2.5, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2, TextColor3 = o[4] or B.BIEL })
		px += (o[3] or 62) + 4
		n.TextTruncate = Enum.TextTruncate.None
	end
	if k.guzik then
		local g = guzikKarty(x, k.guzik)
		if k.klik then
			g.Activated:Connect(function() if self:_zrob(k.klik) == false then B.drgnij(x) end end)
		end
		return x, g
	end
	return x
end
function O:_zrob(f) -- akcja z przycisku: jedna naraz, odmowa serwera jako czerwony napis
	if self.zajete then return nil end
	self.zajete = true
	local ok, w = f()
	self.zajete = false
	if ok == false then self:powiedz(w or "TRY AGAIN", B.CZERWIEN) end
	return ok
end
function O:powiedz(tekst, kolor)
	self.uwaga.Text, self.uwaga.TextColor3 = tostring(tekst):upper(), kolor or B.BIEL
	B.podskok(self.uwaga, 1.2)
	local nr = (self.uwNr or 0) + 1
	self.uwNr = nr
	task.delay(2.2, function() if self.uwNr == nr then self.uwaga.Text = "" end end)
end

---------------------------------------------------------------- co jest na kartach
local function kolorNr(i) return Katalog.KOLORY[(ceil(i / 3) - 1) % #Katalog.KOLORY + 1] end
local function opisButa(b)
	local o = { { "szybkosc", "+" .. b.szybkosc .. "%", 66 } }
	if b.sila > 1 then table.insert(o, { "kop", "×" .. tostring(b.sila), 66 }) end
	return o
end
local function opisBramki(b) return { { "kop", "+" .. skrot(b.kop) .. " PER KICK", 190 } } end
function O:brakuje(cena) return "You need " .. skrot(ceil(cena - self.st.monety)) .. " more paws" end
function O:_sklep(typ) -- buty albo bramki
	local st = self.st
	local zal = if typ == "buty" then st.but else st.bramka
	for nr, b in Katalog[typ:upper()] do
		local g, klik
		if zal == b.id then
			g = { tekst = "EQUIPPED", barwa = "guzS" }
		elseif st[typ][b.id] or b.cena == 0 then
			g = { tekst = "EQUIP", barwa = "guzO" }
			klik = function() return self.f.akcja("zaloz", typ, b.id) end
		else
			g = { tekst = skrot(b.cena), barwa = if st.monety >= b.cena then "guzG" else "guzS", moneta = true }
			klik = function()
				if self.st.monety < b.cena then return false, self:brakuje(b.cena) end
				local ok, w = self.f.akcja("kup", typ, b.id)
				if ok then self:powiedz(b.nazwa .. " bought!", B.ZIELEN) end
				return ok, w
			end
		end
		self:karta(nr, { id = b.id, kolor = kolorNr(nr), ikona = b.id, nazwa = b.nazwa, opis = if typ == "buty" then opisButa(b) else opisBramki(b), guzik = g, klik = klik })
	end
	return #Katalog[typ:upper()]
end
-- jawne szanse na każdy skill
local function szanse(rodzic, n, px, y, krok)
	for _, k in Katalog.SKILLE do
		local w = n.szanse[k.id]
		if w and w > 0 then
			B.obraz(rodzic, Skille.A[k.id].ikona, { AnchorPoint = V2(0, 0.5), Position = UO(px, y), Size = UO(32, 32), ZIndex = 2 })
			B.napis(rodzic, { Text = tostring(floor(w * 100 + 0.5) / 100) .. "%", AnchorPoint = V2(0, 0.5), Position = UO(px + 34, y), Size = UO(krok - 38, 18), Obrys = 2.5, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2, TextColor3 = Katalog.RZADKOSCI[k.rzadkosc].kolor:Lerp(B.BIEL, 0.45) })
			px += krok
		end
	end
end
function O:_sklepNotesow()
	local st = self.st
	for i, n in Katalog.NOTATNIKI do
		local x = self:karta(i, {
			id = n.id, kolor = Katalog.KOLORY[(i - 1) % 4 + 1], ikona = n.id, nazwa = n.nazwa, opis = {},
			guzik = { tekst = skrot(n.cena), barwa = if st.monety >= n.cena then "guzG" else "guzS", moneta = true },
			klik = function()
				if self.st.monety < n.cena then return false, self:brakuje(n.cena) end
				local ok, w = self.f.akcja("kup", "notatniki", n.id)
				if ok then self:powiedz("Added! Hold it and press E to open", B.ZIELEN) end
				return ok, w
			end,
		})
		szanse(x, n, 84, 52, 98)
	end
	return #Katalog.NOTATNIKI
end
function O:pusto(t) B.napis(self.lista, { Name = "Pusto", Text = t, Position = UO(LISTA / 2, 96), Size = UO(600, 28), Obrys = 3, TextColor3 = RGB(206, 190, 255) }) end
local function nazwaPeta(p)
	local w, r = Katalog.wg.WARIANTY[p.wariant], Katalog.wg.ROZMIARY[p.rozmiar]
	return (if r.nazwa ~= "" then r.nazwa .. " " else "") .. (if w.nazwa ~= "" then w.nazwa .. " " else "") .. Katalog.wg.PETY[p.id].nazwa:upper()
end
O.nazwaPeta = nazwaPeta
O.WAR, O.KLASY = WAR, KLASY

---------------------------------------------------------------- plecak: co leży w zakładce
-- rzecz: { id, ikona, barwa, stat, statI (ikona obok), rog (napis u góry), rogB, zal, brak (kłódka), odcien (barwa obrazka) } i to, czego potrzebuje opis: k, n, b, p, ile, z
local RZ = {}
function RZ.skille(st) -- najmocniejsze pierwsze
	local w = {}
	for nr = #Katalog.SKILLE, 1, -1 do
		local k = Katalog.SKILLE[nr]
		local rz = Katalog.RZADKOSCI[k.rzadkosc]
		local brak = not k.zawsze and (st.skille[k.id] or 0) == 0
		table.insert(w, { id = k.id, k = k, ikona = Skille.A[k.id].ikona, barwa = rz.kolor, brak = brak, zal = (st.skill or "zwykly") == k.id, stat = "×" .. tostring(k.szczescie), statI = "koniczyna" })
	end
	return w
end
function RZ.notesy(st)
	local w = {}
	for _, n in Katalog.NOTATNIKI do
		local ile = 0
		for _, id in st.notesy do if id == n.id then ile += 1 end end
		if ile > 0 then table.insert(w, { id = n.id, n = n, ile = ile, ikona = n.id, barwa = SERIA[Katalog.KOLORY[(n.nr - 1) % 4 + 1]], stat = "×" .. ile }) end
	end
	return w
end
local function sprzet(typ, zal, st)
	local w = {}
	for nr, b in Katalog[typ:upper()] do
		if st[typ][b.id] or b.cena == 0 then
			table.insert(w, { id = b.id, b = b, ikona = b.id, barwa = SERIA[kolorNr(nr)], zal = zal == b.id, stat = if typ == "buty" then "+" .. b.szybkosc .. "%" else "+" .. skrot(b.kop), statI = if typ == "buty" then "szybkosc" else "kop" })
		end
	end
	return w
end
function RZ.buty(st) return sprzet("buty", st.but, st) end
function RZ.bramki(st) return sprzet("bramki", st.bramka, st) end
function RZ.pety(st) -- od najlepszego; ptaszek = w zagrodzie
	local w = {}
	local function dodaj(p, z)
		local r, wa = Katalog.wg.ROZMIARY[p.rozmiar], Katalog.wg.WARIANTY[p.wariant]
		local rog = if r.nr > 2 then r.nazwa else wa.nazwa
		table.insert(w, { id = p.uid, p = p, z = z, ikona = p.id, barwa = KLASY[Wzory.klasa(p.id, p.wariant, p.rozmiar)], zal = z, stat = "+" .. skrot(p.dochod) .. "/s", statB = B.ZIELEN, rog = rog, rogB = if wa.nr > 1 then WAR[p.wariant] else B.ZLOTO, odcien = WAR[p.wariant]:Lerp(B.BIEL, 0.35) })
	end
	for _, p in st.zagroda do dodaj(p, true) end
	for _, p in st.plecak do dodaj(p, false) end
	table.sort(w, function(a, b)
		if a.p.dochod ~= b.p.dochod then return a.p.dochod > b.p.dochod end
		return tostring(a.id) < tostring(b.id)
	end)
	return w
end
local PUSTO = { notesy = "NO NOTEBOOKS. BUY ONE IN THE SHOP!", buty = "NO BOOTS YET. VISIT THE SHOP!", bramki = "NO GOALS YET. VISIT THE SHOP!", pety = "SCORE A GOAL TO WIN YOUR FIRST PET!" }

---------------------------------------------------------------- kafelki: istnieje tylko kilka rzędów, przy przewijaniu dostają inne rzeczy
function O:_nowyKafel(nr)
	local x = { b = B.guzik(self.lista, "kafel", { Name = "Kafel" .. nr, Tnij = 0.30, Size = UO(KAF_X - 6, KAF_Y - 5), Visible = false }) }
	x.ik = B.obraz(x.b, "moneta", { Position = UO(49, 38), Size = UO(66, 58), ZIndex = 2 })
	x.st = B.napis(x.b, { Text = "", Size = UO(88, 21), Obrys = 3, ZIndex = 4 })
	x.sti = B.obraz(x.b, "moneta", { Size = UO(25, 25), ZIndex = 4 })
	x.rog = B.napis(x.b, { Text = "", AnchorPoint = V2(0, 0), Position = UO(7, 4), Size = UO(70, 17), Obrys = 2.5, ZIndex = 4, TextXAlignment = Enum.TextXAlignment.Left })
	x.pt = B.obraz(x.b, "ptaszek", { Position = UO(84, 14), Size = UO(32, 32), ZIndex = 5 })
	x.kl = B.obraz(x.b, "klodka", { Position = UO(49, 37), Size = UO(40, 40), ZIndex = 5 })
	x.b.Activated:Connect(function() if x.w then self:wybierz(x.w.id) end end)
	return x
end
function O:_przewin() -- i-ta rzecz ma zawsze ten sam kafelek, więc zaznaczenie z pada nie ucieka
	if self.otwarte ~= "plecak" then return end
	local n = #self.rzeczy
	local sk = self.lista.AbsoluteSize.X / max(1, self.lista.Size.X.Offset)
	local r0 = max(0, floor(self.lista.CanvasPosition.Y / max(0.01, sk) / KAF_Y) - 1)
	for r = r0, r0 + RZEDOW - 1 do
		for q = 1, W_RZEDZIE do
			local i = r * W_RZEDZIE + q
			local nr = (r % RZEDOW) * W_RZEDZIE + q
			local x, w = self.kafle[nr], self.rzeczy[i]
			if not w then
				if x then x.w, x.b.Visible = nil, false end
				continue
			end
			if not x then
				x = self:_nowyKafel(nr)
				self.kafle[nr] = x
			end
			if x.w == w then continue end
			x.w = w
			x.b.Position, x.b.Visible = UO(3 + KAF_X * (q - 0.5), KAF_Y * r + KAF_Y / 2 + 1), true
			x.b.ImageColor3 = if w.brak then Color3.new(w.barwa.R * 0.58, w.barwa.G * 0.56, w.barwa.B * 0.62) else w.barwa
			B.dajObraz(x.ik, w.ikona)
			x.ik.ImageColor3 = if w.brak then RGB(96, 84, 140) else w.odcien or B.BIEL
			local lewy = if w.statI then 27 else 0
			local szer = min(88 - lewy, B.szerokosc(w.stat, 21))
			x.st.Text, x.st.TextColor3 = w.stat, w.statB or B.BIEL
			x.st.Size, x.st.Position = UO(min(90 - lewy, szer + 12), 21), UO(49.5 + lewy / 2, 75)
			x.sti.Visible = w.statI ~= nil
			if w.statI then
				B.dajObraz(x.sti, w.statI)
				x.sti.Position = UO(49.5 - szer / 2 - 1, 74)
			end
			x.rog.Text, x.rog.TextColor3, x.rog.Size = w.rog or "", w.rogB or B.BIEL, UO(if w.zal then 60 else 84, 17)
			x.pt.Visible, x.kl.Visible = w.zal == true, w.brak == true
		end
	end
end
function O:_zaznaczony() -- → wybrana rzecz, jej numer; bez wyboru: założona albo pierwsza (zwierzaka trzeba wskazać)
	local id = self.wyb[self.zakl]
	for i, w in self.rzeczy do if w.id == id then return w, i end end
	if self.zakl == "pety" then return nil end
	for i, w in self.rzeczy do if w.zal then return w, i end end
	return self.rzeczy[1], 1
end
function O:wybierz(id)
	self.wyb[self.zakl] = id
	self:_opis()
	if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		local g = self.info:FindFirstChild("Guzik")
		if g then GuiService.SelectedObject = g end -- z pada od razu na przycisk; w górę wraca się do kafelków
	end
end

---------------------------------------------------------------- plecak: opis pod kafelkami i przyciski
function O:_guzik(nazwa, tekst, barwa, x, y, szer, wys, f, cena)
	local b = B.guzik(self.info, barwa, { Name = nazwa, Tnij = 0.46, Position = UO(x + szer / 2, y), Size = UO(szer, wys), ZIndex = 2 })
	if cena then
		local t = skrot(cena)
		local c = B.szerokosc(t, 20)
		B.napis(b, { Text = tekst, Position = U2(0.5, -(c + 30) / 2, 0.46, 0), Size = UO(szer - c - 56, 20), Obrys = 2.5, ZIndex = 2 })
		B.obraz(b, "moneta", { Position = U2(1, -c - 29, 0.46, 0), Size = UO(26, 26), ZIndex = 2 })
		B.napis(b, { Text = t, AnchorPoint = V2(1, 0.5), Position = U2(1, -13, 0.46, 0), Size = UO(c + 2, 20), Obrys = 2.5, ZIndex = 2 })
	else
		B.napis(b, { Text = tekst, Position = US(0.5, 0.46), Size = U2(1, -24, 0, min(24, wys * 0.48)), Obrys = 2.5, ZIndex = 2 })
	end
	if f then b.Activated:Connect(function() self:_zrob(f) end) end
	return b
end
function O:_wiersz(x, y, opis) -- { { ikona, tekst, szerokość, barwa } }
	for _, o in opis do
		if o[1] then
			B.obraz(self.info, o[1], { AnchorPoint = V2(0, 0.5), Position = UO(x, y), Size = UO(30, 30), ZIndex = 2 })
			x += 33
		end
		B.napis(self.info, { Text = o[2], AnchorPoint = V2(0, 0.5), Position = UO(x, y), Size = UO(o[3], 21), Obrys = 2.5, ZIndex = 2, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = o[4] or B.BIEL })
		x += o[3] + 10
	end
end
local OPIS = {}
function OPIS.skille(s, w)
	local k, rz = w.k, Katalog.RZADKOSCI[w.k.rzadkosc]
	local barwa = rz.kolor:Lerp(B.BIEL, 0.35)
	if k.zawsze then
		s:_wiersz(18, 56, { { nil, "NO SKILL, JUST A GOOD OLD KICK", 420 } })
	else
		s:_wiersz(16, 56, { { "koniczyna", "×" .. tostring(k.szczescie) .. " LUCK", 104 }, { "kop", "+" .. skrot(k.sila) .. " POWER", 140 }, { nil, rz.nazwa, 130, barwa } })
	end
	if w.brak then -- najlepszy notatnik na ten skill
		local n, p = nil, math.huge
		for _, x in Katalog.NOTATNIKI do
			if (x.szanse[k.id] or 0) > 0 and Wzory.szansaSkilla(x, k.id) < p then n, p = x, Wzory.szansaSkilla(x, k.id) end
		end
		B.napis(s.info, { Text = n.nazwa:upper(), Position = UO(630, 25), Size = UO(190, 19), Obrys = 2.5, ZIndex = 2, TextColor3 = B.BLEKIT })
		B.napis(s.info, { Text = Wzory.napisSzansy(p):upper(), Position = UO(630, 55), Size = UO(190, 25), Obrys = 3, ZIndex = 2, TextColor3 = B.ZLOTO })
		return "??? " .. rz.nazwa .. " SKILL", barwa
	end
	return k.nazwa:upper(), barwa, "skille"
end
function OPIS.notesy(s, w)
	szanse(s.info, w.n, 16, 56, 104)
	s:_guzik("Guzik", "HOLD", "guzG", 572, 41, 150, 54, function()
		s:zamknij()
		s.f.trzymaj(w.id)
		return true
	end)
	return w.n.nazwa:upper() .. (if w.ile > 1 then " ×" .. w.ile else "")
end
function OPIS.buty(s, w)
	local op = { { "szybkosc", "+" .. w.b.szybkosc .. "% SPEED", 136 } }
	if w.b.sila > 1 then table.insert(op, { "kop", "×" .. tostring(w.b.sila) .. " POWER", 136 }) end
	table.insert(op, { "koniczyna", "FASTER LUCK", 130 })
	s:_wiersz(16, 56, op)
	return w.b.nazwa:upper(), nil, "buty"
end
function OPIS.bramki(s, w)
	s:_wiersz(16, 56, { { "kop", "+" .. skrot(w.b.kop) .. " POWER PER KICK", 300 } })
	return w.b.nazwa:upper(), nil, "bramki"
end
function OPIS.pety(s, w)
	local p = w.p
	s:_wiersz(18, 47, { { nil, "+" .. skrot(p.dochod) .. "/s", 108, B.ZIELEN } })
	s:_wiersz(18, 67, { { nil, Wzory.napisSzansy(Wzory.szansa(p.id, p.wariant, p.rozmiar)):upper(), 108, B.ZLOTO } })
	s:_guzik("Guzik", if w.z then "TAKE OUT" else "TO PEN", if w.z then "guzS" else "guzG", 132, 56, 122, 44, function() return s.f.akcja("zagroda", if w.z then "zdejmij" else "wstaw", p.uid) end)
	s:_guzik("Sprzedaj", "SELL", "guzO", 258, 56, 156, 44, function() return s.f.akcja("zagroda", "sprzedaj", p.uid) end, Wzory.cenaSprzedazy(p))
	return nazwaPeta(p), WAR[p.wariant]:Lerp(B.BIEL, 0.25)
end
function O:_opis()
	for _, x in self.info:GetChildren() do if not x:IsA("UICorner") then x:Destroy() end end
	local w, i = self:_zaznaczony()
	self.zazn.Visible = w ~= nil
	if w then self.zazn.Position = UO(3 + KAF_X * ((i - 1) % W_RZEDZIE + 0.5), KAF_Y * floor((i - 1) / W_RZEDZIE) + KAF_Y / 2 + 1) end
	local pety = self.zakl == "pety"
	self.info.Visible = w ~= nil or pety
	if w then
		local nazwa, barwa, typ = OPIS[self.zakl](self, w)
		B.napis(self.info, { Name = "Nazwa", Text = nazwa, AnchorPoint = V2(0, 0.5), Position = UO(18, 20), Size = UO(if pety then 396 else 520, 25), Obrys = 3, ZIndex = 2, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = barwa or B.BIEL })
		if typ then
			self:_guzik("Guzik", if w.zal then "EQUIPPED" else "EQUIP", if w.zal then "guzS" else "guzG", 572, 41, 150, 54, if w.zal then nil else function() return self.f.akcja("zaloz", typ, w.id) end)
		end
	elseif pety and #self.rzeczy > 0 then
		B.napis(self.info, { Text = "PICK A PET", AnchorPoint = V2(0, 0.5), Position = UO(18, 41), Size = UO(400, 25), Obrys = 3, ZIndex = 2, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = RGB(206, 190, 255) })
	end
	if pety then -- zagroda: zawsze po prawej
		local st = self.st
		local cena = Wzory.cenaMiejsca(st.miejsca)
		B.nowy("Frame", { BackgroundColor3 = RGB(54, 34, 100), BorderSizePixel = 0, Position = UO(423, 10), Size = UO(3, 62), ZIndex = 2 }, self.info)
		B.obraz(self.info, "plotek", { Position = UO(452, 19), Size = UO(34, 34), ZIndex = 2 })
		B.napis(self.info, { Name = "Zagroda", Text = "IN PEN " .. #st.zagroda .. "/" .. st.miejsca, AnchorPoint = V2(0, 0.5), Position = UO(474, 20), Size = UO(250, 23), Obrys = 3, ZIndex = 2, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = if #st.zagroda < st.miejsca then B.BIEL else B.ZLOTO })
		self:_guzik("Najlepsze", "BEST PETS", "guzG", 434, 56, 118, 44, function() return self.f.akcja("zagroda", "najlepsze") end)
		if cena then
			self:_guzik("Powieksz", "+1 SLOT", if st.monety >= cena then "guzG" else "guzS", 556, 56, 174, 44, function()
				if self.st.monety < cena then return false, self:brakuje(cena) end
				local ok, x = self.f.akcja("zagroda", "powieksz")
				if ok then self:powiedz("Your pen is bigger!", B.ZIELEN) end
				return ok, x
			end, cena)
		else
			self:_guzik("Powieksz", "MAX", "guzS", 556, 56, 174, 44, nil)
		end
	end
end

---------------------------------------------------------------- otwieranie i odświeżanie
function O:odswiez()
	if not self.otwarte or not self.st then return end
	local wyb = GuiService.SelectedObject
	local bylo = wyb and (wyb:IsDescendantOf(self.lista) or wyb:IsDescendantOf(self.info)) and wyb.Name
	local wKarcie = bylo and wyb.Parent.Name
	local poz = self.lista.CanvasPosition
	local plecak = self.otwarte == "plecak"
	for _, x in self.lista:GetChildren() do if plecak and x.Name == "Pusto" or not plecak and x:GetAttribute("Karta") then x:Destroy() end end
	self:_monety()
	if plecak then
		self.rzeczy = RZ[self.zakl](self.st)
		if #self.rzeczy == 0 then self:pusto(PUSTO[self.zakl]) end
		self.lista.CanvasSize = UO(0, ceil(#self.rzeczy / W_RZEDZIE) * KAF_Y + 2)
		self:_przewin()
		self:_opis()
	else
		local ile = if self.otwarte == "notatniki" then self:_sklepNotesow() else self:_sklep(self.otwarte)
		self.lista.CanvasSize = UO(0, ile * (KARTA + ODST) + 2)
	end
	self.lista.CanvasPosition = poz
	if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then self:_skup(bylo, wKarcie) end
end
function O:_skup(bylo, wKarcie) -- zaznaczenie z pada: to samo miejsce co przed odświeżeniem, a na początku zaznaczony kafelek albo pierwsza karta
	local cel
	if self.otwarte == "plecak" then
		cel = bylo and (self.info:FindFirstChild(bylo) or self.lista:FindFirstChild(bylo))
		if not cel or not cel.Visible then
			local w = self:_zaznaczony() or self.rzeczy[1]
			cel = nil
			for _, x in self.kafle do if w and x.w == w then cel = x.b end end
			cel = cel or self.zakladki[self.zakl]
		end
	else
		local karta = wKarcie and self.lista:FindFirstChild(wKarcie)
		if not karta then
			for _, x in self.lista:GetChildren() do if x:GetAttribute("Karta") and (not karta or x.Position.Y.Offset < karta.Position.Y.Offset) then karta = x end end
		end
		cel = karta and karta:FindFirstChild("Guzik")
	end
	GuiService.SelectedObject = cel or self.zam
end
function O:_monety()
	local t = skrot(floor(self.st.monety))
	if t == self.monetyT.Text then return end
	self.monetyT.Text = t
	local lewy = SZER / 2 - (38 + B.szerokosc(t, 27)) / 2
	self.monetaI.Position, self.monetyT.Position = UO(lewy + 16, 90), UO(lewy + 38, 90)
end
function O:pokazZakladke(z)
	self.zakl = z
	self.wyb[z] = nil
	for id, b in self.zakladki do
		B.dajObraz(b, if id == z then "zakl" else "zakl2", 0.42)
		b.Size = UO(144, if id == z then 40 else 34)
	end
	self.lista.CanvasPosition = V2(0, 0)
	GuiService.SelectedObject = nil
	self:odswiez()
end
local TYTULY = { buty = "BOOT SHOP", bramki = "GOAL SHOP", notatniki = "NOTEBOOKS", plecak = "MY BAG" }
function O:otworz(co, zakl) -- "buty" | "bramki" | "notatniki" | "plecak"
	if self.otwarte == co or os.clock() - (self.zmiana or 0) < 0.2 then return end -- jedno naciśnięcie nie może zamknąć i od razu otworzyć
	self.zmiana, self.otwarte = os.clock(), co
	self.tytul.Text, self.uwaga.Text = TYTULY[co], ""
	local pl = co == "plecak"
	for _, b in self.zakladki do b.Visible = pl end
	self.lista.Position, self.lista.Size = UO(64, if pl then 148 else 114), UO(LISTA, if pl then 195 else 314)
	self.zazn.Visible, self.info.Visible = false, false
	for _, x in self.kafle do x.w, x.b.Visible = nil, false end
	for _, x in self.lista:GetChildren() do if x:GetAttribute("Karta") or x.Name == "Pusto" then x:Destroy() end end
	self.lista.CanvasPosition = V2(0, 0)
	self.dom.Visible, self.k.Enabled = true, true
	if pl then self:pokazZakladke(zakl or self.zakl) else self:odswiez() end
	B.podskok(self.tytul, 0.7)
	self.f.otwarto()
end
function O:zamknij()
	if not self.otwarte or os.clock() - (self.zmiana or 0) < 0.2 then return end
	self.zmiana, self.otwarte = os.clock(), nil
	self.dom.Visible, self.k.Enabled = false, false
	GuiService.SelectedObject = nil
	self.f.zamknieto()
end
-- st: cały stan, klucze: co się zmieniło (same monety nie przebudowują listy, chyba że właśnie wystarcza na coś nowego)
local PRZEBUDOWA = { buty = true, but = true, bramki = true, bramka = true, notesy = true, skille = true, skill = true, zagroda = true, plecak = true, miejsca = true }
function O:stan(st, klucze)
	local stare = self.monety or 0
	self.st, self.monety = st, st.monety
	if not self.otwarte then return end
	for k in klucze do if PRZEBUDOWA[k] then return self:odswiez() end end
	self:_monety()
	for _, g in { "BUTY", "BRAMKI", "NOTATNIKI" } do
		for _, x in Katalog[g] do if (x.cena > stare) ~= (x.cena > st.monety) then return self:odswiez() end end
	end
	local miejsce = Wzory.cenaMiejsca(st.miejsca)
	if miejsce and (miejsce > stare) ~= (miejsce > st.monety) then self:odswiez() end
end
return O
