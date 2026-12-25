-- Okna: trzy sklepy i plecak. Cztery karty na stronę, reszta w dół; co trzy przedmioty inny kolor karty.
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
local SZER, WYS, KARTA, ODST = 730, 502, 74, 6
local RZAD = { common = "Grey", uncommon = "Green", rare = "Blue", epic = "Pink", legendary = "Gold" }
local WAR = { zwykly = RGB(255, 255, 255), gold = RGB(255, 214, 80), rainbow = RGB(255, 150, 230), diamond = RGB(130, 235, 255) }
local ZAKL = { { "skille", "SKILLS" }, { "notesy", "NOTES" }, { "buty", "BOOTS" }, { "bramki", "GOALS" }, { "pety", "PETS" } }

-- f: { akcja(nazwa, ...) → ok, wynik, otwarto(), zamknieto(), trzymaj(id) }
function O.nowe(gui, f)
	local s = setmetatable({ gui = gui, f = f, otwarte = nil, zakl = "skille" }, O)
	local dom = B.ramka(gui, { Name = "okno", Size = US(1, 1), Visible = false })
	s.dom = dom
	s.k = B.kontekst("Okno", 2100)
	local tlo = B.nowy("TextButton", { Name = "Tlo", Text = "", AutoButtonColor = false, Selectable = false, AnchorPoint = V2(0.5, 0.5), Position = US(0.5, 0.5), Size = U2(2, 800, 2, 800), BackgroundColor3 = RGB(24, 10, 50), BackgroundTransparency = 0.5, BorderSizePixel = 0 }, dom)
	tlo.Activated:Connect(function() s:zamknij() end)
	-- monety widać też nad przyciemnionym tłem
	local m = B.obraz(dom, "plyta", { Name = "Monety", Tnij = 0.46, AnchorPoint = V2(0, 0), Position = UO(12, 6), Size = UO(206, 63) })
	B.obraz(m, "moneta", { Position = U2(0, 32, 0.5, 0), Size = UO(52, 52) })
	s.monetyT = B.napis(m, { Text = "0", Position = US(0.62, 0.48), Size = US(0.62, 0.58), Obrys = 3, TextXAlignment = Enum.TextXAlignment.Left })
	local rama = B.obraz(dom, "okno", { Name = "Rama", Position = US(0.5, 0.5), Size = UO(SZER, WYS) })
	B.nowy("TextButton", { Text = "", BackgroundTransparency = 1, Size = US(1, 1), AutoButtonColor = false, Selectable = false, ZIndex = 0 }, rama) -- klik w okno nie zamyka
	s.rama = rama
	s.ramaSk = B.nowy("UIScale", {}, rama)
	s.tytul = B.napis(rama, { Name = "Tytul", Text = "", Position = US(0.5, 0.092), Size = US(0.50, 0.098), Obrys = 4, ZIndex = 4 })
	s.zam = B.guzik(rama, "BtnClose", { Name = "Zamknij", Position = US(0.955, 0.135), Size = UO(58, 58), ZIndex = 6 })
	s.lista = B.nowy("ScrollingFrame", { Name = "Lista", BackgroundTransparency = 1, BorderSizePixel = 0, ScrollingDirection = Enum.ScrollingDirection.Y, ScrollBarThickness = 8, ScrollBarImageColor3 = RGB(196, 140, 255), ElasticBehavior = Enum.ElasticBehavior.WhenScrollable, Selectable = false, ZIndex = 3 }, rama)
	s.info = B.ramka(rama, { Name = "Info", Position = US(0.092, 0.735), Size = US(0.816, 0.115), ZIndex = 4, Visible = false })
	s.uwaga = B.napis(rama, { Name = "Uwaga", Text = "", Position = US(0.5, 0.925), Size = US(0.7, 0.05), Obrys = 2.5, ZIndex = 5 })
	s.zakladki = {}
	for i, z in ZAKL do
		local b = B.guzik(rama, "zakl2", { Name = "Zakl_" .. z[1], Tnij = 0.42, Position = UO(SZER * 0.5 + (i - 3) * 118, 124), Size = UO(116, 34), ZIndex = 3 })
		B.napis(b, { Text = z[2], Position = US(0.5, 0.55), Size = US(0.8, 0.62), Obrys = 2.5 })
		b.Activated:Connect(function() s:pokazZakladke(z[1]) end)
		s.zakladki[z[1]] = b
	end
	B.akcja(s.k, "Zamknij", { K.Tab, K.E, K.Q, K.ButtonB }, s.zam):Connect(function() s:zamknij() end)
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
-- k: { kolor, ikona, nazwa, opis = { { ikona, tekst } }, guzik, klik, szary }
function O:karta(nr, k)
	local x = B.obraz(self.lista, "karta" .. k.kolor, { Name = k.id, Tnij = KARTA / 190, AnchorPoint = V2(0, 0), Position = UO(2, (nr - 1) * (KARTA + ODST)), Size = UO(SZER * 0.80 - 2, KARTA) })
	B.obraz(x, k.ikona, { Position = UO(39, 36), Size = UO(66, 66), ZIndex = 2, ImageColor3 = if k.szary then B.ATRAMENT else B.BIEL })
	B.napis(x, { Text = k.nazwa, AnchorPoint = V2(0, 0.5), Position = UO(84, 21), Size = UO(300, 25), Obrys = 3, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2 })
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
			g.Activated:Connect(function()
				if self.zajete then return end
				self.zajete = true
				local ok, w = k.klik()
				self.zajete = false
				if ok == false then
					self:powiedz(w or "TRY AGAIN", B.CZERWIEN)
					B.drgnij(x)
				end
			end)
		end
		return x, g
	end
	return x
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
local function opisSkilla(k)
	return { { "koniczyna", "×" .. tostring(k.szczescie), 62 }, { "kop", "+" .. skrot(k.sila), 80 } }
end
function O:_sprzet(typ, tylkoMoje) -- buty albo bramki
	local st, i = self.st, 0
	local zal = if typ == "buty" then st.but else st.bramka
	for nr, b in Katalog[typ:upper()] do
		local mam = st[typ][b.id] or b.cena == 0
		if tylkoMoje and not mam then continue end
		i += 1
		local g, klik
		if zal == b.id then
			g = { tekst = "EQUIPPED", barwa = "guzS" }
		elseif mam then
			g = { tekst = "EQUIP", barwa = "guzO" }
			klik = function() return self.f.akcja("zaloz", typ, b.id) end
		else
			g = { tekst = skrot(b.cena), barwa = if st.monety >= b.cena then "guzG" else "guzS", moneta = true }
			klik = function()
				if self.st.monety < b.cena then return false, "You need " .. skrot(ceil(b.cena - self.st.monety)) .. " more paws" end
				local ok, w = self.f.akcja("kup", typ, b.id)
				if ok then self:powiedz(b.nazwa .. " bought!", B.ZIELEN) end
				return ok, w
			end
		end
		self:karta(i, { id = b.id, kolor = kolorNr(nr), ikona = b.id, nazwa = b.nazwa, opis = if typ == "buty" then opisButa(b) else opisBramki(b), guzik = g, klik = klik })
	end
	if i == 0 then self:pusto("NO " .. (if typ == "buty" then "BOOTS" else "GOALS") .. " YET. VISIT THE SHOP!") end
	return i
end
function O:_sklepNotesow()
	local st = self.st
	for i, n in Katalog.NOTATNIKI do
		local x = self:karta(i, {
			id = n.id, kolor = Katalog.KOLORY[(i - 1) % 4 + 1], ikona = n.id, nazwa = n.nazwa, opis = {},
			guzik = { tekst = skrot(n.cena), barwa = if st.monety >= n.cena then "guzG" else "guzS", moneta = true },
			klik = function()
				if self.st.monety < n.cena then return false, "You need " .. skrot(ceil(n.cena - self.st.monety)) .. " more paws" end
				local ok, w = self.f.akcja("kup", "notatniki", n.id)
				if ok then self:powiedz("Added! Hold it and press E to open", B.ZIELEN) end
				return ok, w
			end,
		})
		-- jawne szanse na każdy skill
		local px = 84
		for _, k in Katalog.SKILLE do
			local w = n.szanse[k.id]
			if w and w > 0 then
				B.obraz(x, Skille.A[k.id].ikona, { AnchorPoint = V2(0, 0.5), Position = UO(px, 52), Size = UO(30, 30), ZIndex = 2 })
				B.napis(x, { Text = tostring(floor(w * 100 + 0.5) / 100) .. "%", AnchorPoint = V2(0, 0.5), Position = UO(px + 31, 52), Size = UO(40, 15), Obrys = 2, TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 2, TextColor3 = Katalog.RZADKOSCI[k.rzadkosc].kolor:Lerp(B.BIEL, 0.45) })
				px += 71
			end
		end
	end
	return #Katalog.NOTATNIKI
end
function O:_skille()
	local st, i = self.st, 0
	for nr = #Katalog.SKILLE, 1, -1 do -- najmocniejsze na górze
		local k = Katalog.SKILLE[nr]
		local mam = k.zawsze or (st.skille[k.id] or 0) > 0
		i += 1
		local rz = Katalog.RZADKOSCI[k.rzadkosc]
		if mam then
			local zal = (st.skill or "zwykly") == k.id
			local op = if k.zawsze then { { nil, "NO SKILL, JUST A KICK", 220 } } else opisSkilla(k)
			if not k.zawsze then table.insert(op, { nil, rz.nazwa, 100, rz.kolor:Lerp(B.BIEL, 0.4) }) end
			self:karta(i, {
				id = k.id, kolor = RZAD[k.rzadkosc], ikona = Skille.A[k.id].ikona, nazwa = k.nazwa, opis = op,
				guzik = if zal then { tekst = "EQUIPPED", barwa = "guzS" } else { tekst = "EQUIP", barwa = "guzO" },
				klik = if zal then nil else function() return self.f.akcja("zaloz", "skille", k.id) end,
			})
		else
			local op = opisSkilla(k)
			table.insert(op, { nil, "FROM NOTEBOOKS", 150, B.BLEKIT })
			self:karta(i, { id = k.id, kolor = "Grey", ikona = "klodka", nazwa = "??? " .. rz.nazwa, opis = op })
		end
	end
	return i
end
function O:_notesy()
	local st, i = self.st, 0
	for _, n in Katalog.NOTATNIKI do
		local ile = 0
		for _, id in st.notesy do if id == n.id then ile += 1 end end
		if ile > 0 then
			i += 1
			self:karta(i, {
				id = n.id, kolor = Katalog.KOLORY[(n.nr - 1) % 4 + 1], ikona = n.id, nazwa = n.nazwa, opis = { { nil, "YOU HAVE " .. ile, 160 } },
				guzik = { tekst = "HOLD", barwa = "guzG" },
				klik = function()
					self:zamknij()
					self.f.trzymaj(n.id)
					return true
				end,
			})
		end
	end
	if i == 0 then self:pusto("NO NOTEBOOKS. BUY ONE IN THE SHOP!") end
	return i
end
function O:pusto(t) B.napis(self.lista, { Text = t, Position = UO(SZER * 0.4, 90), Size = UO(480, 26), Obrys = 3, TextColor3 = RGB(206, 190, 255) }) end

-- zwierzaki: kratki od najlepszego; ptaszek = w zagrodzie
local function nazwaPeta(p)
	local w, r = Katalog.wg.WARIANTY[p.wariant], Katalog.wg.ROZMIARY[p.rozmiar]
	return (if r.nazwa ~= "" then r.nazwa .. " " else "") .. (if w.nazwa ~= "" then w.nazwa .. " " else "") .. Katalog.wg.PETY[p.id].nazwa:upper()
end
O.nazwaPeta = nazwaPeta
O.WAR = WAR
function O:_pety()
	local st = self.st
	local w = {}
	for _, p in st.zagroda do table.insert(w, { p = p, z = true }) end
	for _, p in st.plecak do table.insert(w, { p = p, z = false }) end
	table.sort(w, function(a, b)
		if a.p.dochod ~= b.p.dochod then return a.p.dochod > b.p.dochod end
		return tostring(a.p.uid) < tostring(b.p.uid)
	end)
	if #w == 0 then
		self:pusto("SCORE A GOAL TO WIN YOUR FIRST PET!")
		return 0
	end
	local jest
	for i = 1, min(#w, 80) do
		local q = w[i]
		local p = q.p
		local b = B.guzik(self.lista, if self.wybrany == p.uid then "slotG" else "slot", { Name = "Pet" .. i, Tnij = 0.36, Position = UO(36 + 71 * ((i - 1) % 8), 36 + 74 * floor((i - 1) / 8)), Size = UO(66, 66), ImageColor3 = WAR[p.wariant] })
		B.obraz(b, p.id, { Position = US(0.5, 0.45), Size = US(0.86, 0.86), ZIndex = 2 })
		B.napis(b, { Text = "+" .. skrot(p.dochod), Position = US(0.5, 0.86), Size = US(0.94, 0.27), Obrys = 2.5, ZIndex = 3, TextColor3 = B.ZIELEN })
		local r = Katalog.wg.ROZMIARY[p.rozmiar]
		if r.nazwa ~= "" and r.id ~= "small" then B.napis(b, { Text = r.nazwa, Position = US(0.42, 0.12), Size = US(0.8, 0.22), Obrys = 2, ZIndex = 3, TextColor3 = B.ZLOTO }) end
		if q.z then B.obraz(b, "ptaszek", { Position = US(0.87, 0.16), Size = US(0.36, 0.36), ZIndex = 4 }) end
		if self.wybrany == p.uid then jest = q end
		b.Activated:Connect(function()
			self.wybrany = p.uid
			self:odswiez()
		end)
	end
	self:_infoPeta(jest, #st.zagroda)
	return ceil(min(#w, 80) / 8), 74
end
function O:_infoPeta(q, wZagrodzie)
	self.info:ClearAllChildren()
	self.info.Visible = true
	local function g(tekst, barwa, x, f)
		local b = B.guzik(self.info, barwa, { Name = tekst, Tnij = 0.46, AnchorPoint = V2(1, 0.5), Position = U2(1, x, 0.55, 0), Size = UO(118, 44) })
		B.napis(b, { Text = tekst, Position = US(0.5, 0.46), Size = US(0.84, 0.46), Obrys = 2.5, ZIndex = 2 })
		b.Activated:Connect(function()
			if self.zajete then return end
			self.zajete = true
			local ok, w = f()
			self.zajete = false
			if ok == false then self:powiedz(w or "TRY AGAIN", B.CZERWIEN) end
		end)
	end
	if q then
		local p = q.p
		B.napis(self.info, { Text = nazwaPeta(p), AnchorPoint = V2(0, 0.5), Position = U2(0, 4, 0.34, 0), Size = UO(330, 22), Obrys = 2.5, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = WAR[p.wariant]:Lerp(B.BIEL, 0.25) })
		B.napis(self.info, { Text = "+" .. skrot(p.dochod) .. "/s", AnchorPoint = V2(0, 0.5), Position = U2(0, 4, 0.78, 0), Size = UO(200, 20), Obrys = 2.5, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = B.ZIELEN })
		g(if q.z then "TAKE OUT" else "TO PEN", if q.z then "guzS" else "guzG", -122, function() return self.f.akcja("zagroda", if q.z then "zdejmij" else "wstaw", p.uid) end)
		g("SELL " .. skrot(Wzory.cenaSprzedazy(p)), "guzO", 0, function() return self.f.akcja("zagroda", "sprzedaj", p.uid) end)
	else
		B.napis(self.info, { Text = "IN PEN " .. wZagrodzie .. "/" .. (self.st.miejsca or Katalog.MIEJSCA), AnchorPoint = V2(0, 0.5), Position = U2(0, 4, 0.55, 0), Size = UO(300, 26), Obrys = 3, TextXAlignment = Enum.TextXAlignment.Left })
		g("BEST PETS", "guzG", 0, function() return self.f.akcja("zagroda", "najlepsze") end)
	end
end

---------------------------------------------------------------- otwieranie i odświeżanie
function O:odswiez()
	if not self.otwarte or not self.st then return end
	local poz = self.lista.CanvasPosition
	local wyb = GuiService.SelectedObject
	local wybN = wyb and wyb:IsDescendantOf(self.lista) and wyb.Parent.Name
	for _, x in self.lista:GetChildren() do x:Destroy() end
	self.info.Visible = false
	local ile, wys
	local co = self.otwarte
	if co == "plecak" then
		local z = self.zakl
		if z == "skille" then ile = self:_skille() elseif z == "notesy" then ile = self:_notesy() elseif z == "pety" then ile, wys = self:_pety() else ile = self:_sprzet(z, true) end
	elseif co == "notatniki" then
		ile = self:_sklepNotesow()
	else
		ile = self:_sprzet(co, false)
	end
	self.lista.CanvasSize = UO(0, max(0, ile * (wys or KARTA + ODST) + 2))
	self.lista.CanvasPosition = poz
	self:_monety()
	if UserInputService.PreferredInput == Enum.PreferredInput.Gamepad then
		local cel = wybN and self.lista:FindFirstChild(wybN)
		cel = cel or self.lista:FindFirstChildWhichIsA("GuiObject")
		GuiService.SelectedObject = cel and (cel:FindFirstChild("Guzik") or (cel:IsA("ImageButton") and cel)) or self.zam
	end
end
function O:_monety()
	local t = skrot(floor(self.st.monety))
	if t ~= self.monetyT.Text then self.monetyT.Text = t end
end
function O:pokazZakladke(z)
	self.zakl, self.wybrany = z, nil
	for id, b in self.zakladki do
		B.dajObraz(b, if id == z then "zakl" else "zakl2", 0.42)
		b.Size = UO(116, if id == z then 40 else 34)
	end
	self.lista.CanvasPosition = V2(0, 0)
	self.lista.Size = US(0.82, if z == "pety" then 0.44 else 0.565)
	self:odswiez()
end
local TYTULY = { buty = "BOOT SHOP", bramki = "GOAL SHOP", notatniki = "NOTEBOOKS", plecak = "MY BAG" }
function O:otworz(co, zakl) -- "buty" | "bramki" | "notatniki" | "plecak"
	if self.otwarte == co or os.clock() - (self.zmiana or 0) < 0.2 then return end -- jedno naciśnięcie nie może zamknąć i od razu otworzyć
	self.zmiana, self.otwarte = os.clock(), co
	self.tytul.Text, self.uwaga.Text = TYTULY[co], ""
	local pl = co == "plecak"
	for _, b in self.zakladki do b.Visible = pl end
	self.lista.Position = US(0.10, if pl then 0.292 else 0.232)
	self.lista.Size = US(0.82, 0.625)
	self.lista.CanvasPosition = V2(0, 0)
	self.dom.Visible, self.k.Enabled = true, true
	if pl then self:pokazZakladke(zakl or self.zakl) else self:odswiez() end
	B.podskok(self.rama:FindFirstChild("Tytul"), 0.7)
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
local PRZEBUDOWA = { buty = true, but = true, bramki = true, bramka = true, notesy = true, skille = true, skill = true, zagroda = true, plecak = true }
function O:stan(st, klucze)
	local stare = self.monety or 0
	self.st, self.monety = st, st.monety
	if not self.otwarte then return end
	for k in klucze do if PRZEBUDOWA[k] then return self:odswiez() end end
	self:_monety()
	for _, g in { "BUTY", "BRAMKI", "NOTATNIKI" } do
		for _, x in Katalog[g] do if (x.cena > stare) ~= (x.cena > st.monety) then return self:odswiez() end end
	end
end
return O
