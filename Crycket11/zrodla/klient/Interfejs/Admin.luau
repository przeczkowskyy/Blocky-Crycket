-- Panel admina: monety, siła, rzeczy i każda animacja na życzenie. Buduje się tylko temu, komu serwer przysłał `st.admin` (Siec.luau);
-- o tym, co wolno, i tak decyduje serwer (akcja "proba"). Animacje są tylko pokazem: nie dają zwierzaków ani nie zmieniają postępu.
--   Admin.nowy(gui, f) → a;  a:pokazGuzik(tak);  a:przelacz();  a:zamknij();  a.otwarte
--   f: { proba(tabela) → ok, powód; strzal({ atak, obrona, gol, pet }); kapsula(pet); notatnik(skill); stan() → stan gracza; zmiana() po otwarciu i zamknięciu }
--   strzal, kapsula i notatnik zwracają false, "powód po angielsku", gdy teraz się nie da
local Crycket = game:GetService("ReplicatedStorage"):WaitForChild("Crycket")
local B = require(script.Parent:WaitForChild("Baza"))
local Katalog = require(Crycket:WaitForChild("Katalog"))
local Skille = require(Crycket:WaitForChild("Skille"))
local Wzory = require(Crycket:WaitForChild("Wzory"))
local Liczby = require(Crycket:WaitForChild("Liczby"))
local UO, US, U2, V2, RGB = UDim2.fromOffset, UDim2.fromScale, UDim2.new, Vector2.new, Color3.fromRGB
local K = Enum.KeyCode
local A = {}
A.__index = A
local SZER, WYS = 800, 520
local TLO, POLE, WYBOR = RGB(48, 30, 92), RGB(88, 64, 150), RGB(255, 196, 64)
local BRAMKARZE = { { "zwykla", "ROOKIE" }, { "twierdza", "LUCKY FORTRESS" }, { "fala", "TIDAL CLAW" }, { "tytan", "CARDBOARD TITAN" } }

local function opis(rodzic, tekst, y)
	return B.napis(rodzic, { Text = tekst, AnchorPoint = V2(0, 0.5), Position = UO(22, y), Size = UO(120, 19), Obrys = 2, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = RGB(214, 196, 255) })
end
local function guzik(rodzic, tekst, x, y, szer, wys, barwa, f)
	local g = B.nowy("TextButton", { Name = tekst, Text = "", AutoButtonColor = true, AnchorPoint = V2(0, 0.5), Position = UO(x, y), Size = UO(szer, wys), BackgroundColor3 = barwa, BorderSizePixel = 0 }, rodzic)
	B.rogi(g, UDim.new(0, 10))
	local t = B.napis(g, { Text = tekst, Position = US(0.5, 0.5), Size = U2(1, -14, 0, math.min(20, wys * 0.56)), Obrys = 2 })
	g.Activated:Connect(f)
	return g, t
end

function A.nowy(gui, f)
	local s = setmetatable({ f = f, otwarte = false, atak = "dzwiek", obrona = "twierdza", gol = true, pet = 1, wariant = 1, rozmiar = 2 }, A)
	s.maly = B.nowy("TextButton", { Name = "AdminGuzik", Text = "", Position = UO(14, 68), Size = UO(104, 28), BackgroundColor3 = TLO, BackgroundTransparency = 0.15, BorderSizePixel = 0, Visible = false }, gui)
	B.rogi(s.maly, UDim.new(0, 9))
	B.napis(s.maly, { Text = "ADMIN  [P]", Position = US(0.5, 0.5), Size = US(0.86, 0.6), Obrys = 2, TextColor3 = B.ZLOTO })
	s.k = B.kontekst("Admin", 2200)
	B.akcja(s.k, "Panel", { K.P }, s.maly):Connect(function() s:przelacz() end)
	B.akcja(s.k, "Powtorz", { K.R }):Connect(function() if not s.otwarte and s.ostatnie then s:_graj(s.ostatnie) end end)

	local o = B.nowy("Frame", { Name = "Admin", AnchorPoint = V2(0.5, 0.5), Position = US(0.5, 0.5), Size = UO(SZER, WYS), BackgroundColor3 = TLO, BorderSizePixel = 0, Visible = false, Active = true, ZIndex = 20 }, gui)
	B.rogi(o, UDim.new(0, 22))
	B.nowy("UIStroke", { Color = WYBOR, Thickness = 4, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, o)
	s.okno, s.skala = o, B.nowy("UIScale", {}, o)
	B.napis(o, { Text = "ADMIN PANEL", Position = UO(SZER / 2, 26), Size = UO(300, 32), Obrys = 3 })
	guzik(o, "X", SZER - 52, 26, 36, 34, RGB(236, 84, 100), function() s:zamknij() end)
	s.uwaga = B.napis(o, { Text = "", Position = UO(SZER / 2, WYS - 16), Size = UO(SZER - 60, 18), Obrys = 2 })

	-- liczby i rzeczy
	local function liczba(y, tekst, pole, kwoty)
		local n = opis(o, tekst, y)
		n.Size = UO(120, 17)
		s[pole .. "T"] = B.napis(o, { Text = "0", AnchorPoint = V2(0, 0.5), Position = UO(146, y), Size = UO(110, 24), Obrys = 2.5, TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = B.ZLOTO })
		for i, ile in kwoty do
			guzik(o, if ile == 0 then "ZERO" else "+" .. Liczby.skrot(ile):gsub("^(%d)000$", "%1K"), 262 + 88 * (i - 1), y, 82, 34, if ile == 0 then RGB(150, 70, 110) else RGB(66, 158, 90), function()
				s:_proba({ [pole] = if ile == 0 then 0 else f.stan()[pole] + ile })
			end)
		end
	end
	liczba(68, "PAW COINS", "monety", { 1000, 1e6, 1e9, 1e12, 0 })
	liczba(108, "KICK POWER", "sila", { 100, 10000, 1e6, 1e9, 0 })
	opis(o, "GET", 148)
	for i, w in {
		{ "ALL SKILLS", { wszystko = "skille" } }, { "ALL BOOTS", { wszystko = "buty" } }, { "ALL GOALS", { wszystko = "bramki" } },
		{ "PEN 20 SLOTS", { miejsca = Katalog.MIEJSCA_MAKS } }, { "RESET ALL", { reset = true } },
	} do
		guzik(o, w[1], 146 + 128 * (i - 1), 148, 122, 34, if w[2].reset then RGB(190, 60, 70) else RGB(70, 130, 214), function() s:_proba(w[2]) end)
	end
	B.nowy("Frame", { Position = UO(20, 174), Size = UO(SZER - 40, 3), BackgroundColor3 = POLE, BorderSizePixel = 0 }, o)

	-- animacje
	opis(o, "SKILL", 222)
	s.skille = {}
	for i, x in Katalog.SKILLE do
		local g = B.nowy("TextButton", { Name = x.id, Text = "", AnchorPoint = V2(0, 0.5), Position = UO(146 + 106 * (i - 1), 222), Size = UO(100, 82), BackgroundColor3 = POLE, BorderSizePixel = 0 }, o)
		B.rogi(g, UDim.new(0, 12))
		B.obraz(g, Skille.A[x.id].ikona, { Position = US(0.5, 0.40), Size = UO(52, 52) })
		B.napis(g, { Text = x.nazwa:upper(), Position = US(0.5, 0.86), Size = US(0.94, 0.19), Obrys = 1.5 })
		g.Activated:Connect(function() s:_wybierz("atak", x.id) end)
		s.skille[x.id] = g
	end
	opis(o, "KEEPER", 288)
	s.bramkarze = {}
	for i, x in BRAMKARZE do
		s.bramkarze[x[1]] = guzik(o, x[2], 146 + 160 * (i - 1), 288, 154, 34, POLE, function() s:_wybierz("obrona", x[1]) end)
	end
	opis(o, "RESULT", 328)
	s.wyniki = {}
	for i, x in { { true, "GOAL + CAPSULE" }, { false, "SAVED" } } do
		s.wyniki[x[1]] = guzik(o, x[2], 146 + 160 * (i - 1), 328, 154, 34, POLE, function() s:_wybierz("gol", x[1]) end)
	end
	opis(o, "PET", 370)
	s.petT = {}
	for i, x in { { "pet", "PETY", 230 }, { "rozmiar", "ROZMIARY", 186 }, { "wariant", "WARIANTY", 186 } } do
		local lewy = ({ 146, 384, 578 })[i]
		local pole = B.nowy("Frame", { AnchorPoint = V2(0, 0.5), Position = UO(lewy, 370), Size = UO(x[3], 34), BackgroundColor3 = POLE, BorderSizePixel = 0 }, o)
		B.rogi(pole, UDim.new(0, 10))
		s.petT[x[1]] = B.napis(pole, { Text = "", Position = US(0.5, 0.5), Size = U2(1, -76, 0, 18), Obrys = 2 })
		for _, w in { { "<", 3, -1 }, { ">", x[3] - 35, 1 } } do
			guzik(pole, w[1], w[2], 17, 32, 28, TLO, function()
				local n = #Katalog[x[2]]
				s:_wybierz(x[1], (s[x[1]] - 1 + w[3]) % n + 1)
			end)
		end
	end
	s.szansaT = B.napis(o, { Text = "", AnchorPoint = V2(0, 0.5), Position = UO(146, 402), Size = UO(620, 18), Obrys = 2, TextXAlignment = Enum.TextXAlignment.Left })
	for i, w in {
		{ "PLAY SHOT", RGB(240, 140, 40), function() s:_graj({ "strzal", { atak = s.atak, obrona = s.obrona, gol = s.gol, pet = if s.gol then s:_pet() else nil } }) end },
		{ "PLAY CAPSULE", RGB(240, 140, 40), function() s:_graj({ "kapsula", s:_pet() }) end },
		{ "READ NOTEBOOK", RGB(240, 140, 40), function() s:_graj({ "notatnik", s.atak }) end },
		{ "GIVE SKILL", RGB(70, 130, 214), function() if s.atak == "zwykly" then s:_powiedz("PLAIN KICK IS ALWAYS YOURS") else s:_proba({ skill = s.atak }) end end },
		{ "GIVE PET", RGB(70, 130, 214), function() s:_proba({ pet = s:_pet() }) end },
	} do
		guzik(o, w[1], 22 + 153 * (i - 1), 448, 145, 48, w[2], w[3])
	end
	s:_odswiez()
	return s
end

function A:_pet()
	return { id = Katalog.PETY[self.pet].id, wariant = Katalog.WARIANTY[self.wariant].id, rozmiar = Katalog.ROZMIARY[self.rozmiar].id }
end
function A:_powiedz(tekst, kolor)
	self.uwaga.Text, self.uwaga.TextColor3 = tekst, kolor or B.CZERWIEN
end
function A:_wybierz(pole, x)
	self[pole] = x
	self:_odswiez()
end
function A:_odswiez()
	for id, g in self.skille do g.BackgroundColor3 = if id == self.atak then WYBOR else POLE end
	for id, g in self.bramkarze do g.BackgroundColor3 = if id == self.obrona then WYBOR else POLE end
	for w, g in self.wyniki do g.BackgroundColor3 = if w == self.gol then WYBOR else POLE end
	local p, r, w = Katalog.PETY[self.pet], Katalog.ROZMIARY[self.rozmiar], Katalog.WARIANTY[self.wariant]
	self.petT.pet.Text = p.nazwa:upper()
	self.petT.rozmiar.Text = if r.nazwa == "" then "NORMAL" else r.nazwa
	self.petT.wariant.Text = if w.nazwa == "" then "NO VARIANT" else w.nazwa
	local klasa = Wzory.klasa(p.id, w.id, r.id)
	for _, x in Katalog.RZADKOSCI do
		if x.nr == klasa then self.szansaT.Text, self.szansaT.TextColor3 = Wzory.napisSzansy(Wzory.szansa(p.id, w.id, r.id)) .. "  ·  " .. x.nazwa .. " CAPSULE", x.kolor end
	end
end
function A:_proba(x)
	if self.zajete then return end
	self.zajete = true
	task.spawn(function()
		local ok, powod = self.f.proba(x)
		self.zajete = false
		if ok then self:_powiedz("DONE", B.ZIELEN) else self:_powiedz(tostring(powod):upper()) end
	end)
end
function A:_graj(co) -- { "strzal" | "kapsula" | "notatnik", dane }; R powtarza ostatnie
	self.ostatnie = co
	self:zamknij()
	local ok, powod = self.f[co[1]](co[2])
	if ok == false then
		self:przelacz()
		self:_powiedz(powod or "NOT NOW")
	end
end

function A:stan(st)
	self.monetyT.Text, self.silaT.Text = Liczby.skrot(st.monety), Liczby.skrot(st.sila)
end
function A:pokazGuzik(tak) -- tylko na placu i na boisku, nie w czasie scen
	self.k.Enabled = tak
	self.maly.Visible = tak and not self.otwarte
	if not tak and self.otwarte then self:zamknij() end
end
function A:dopasuj(wysokosc, szerokosc, dotyk)
	self.skala.Scale = math.min(1, wysokosc / (WYS + 16), szerokosc / (SZER + 30))
	self.maly.Position = UO(14, if dotyk then 132 else 68) -- na dotyku pod siłą, która stoi tam wtedy u góry
end
function A:przelacz()
	if self.otwarte then return self:zamknij() end
	self.otwarte = true
	self:_powiedz("P: CLOSE   ·   R: PLAY LAST AGAIN   ·   ANIMATIONS HERE GIVE NO REWARDS", RGB(214, 196, 255))
	self:stan(self.f.stan())
	self.okno.Visible, self.maly.Visible = true, false
	self.f.zmiana()
end
function A:zamknij()
	if not self.otwarte then return end
	self.otwarte = false
	self.okno.Visible, self.maly.Visible = false, self.k.Enabled
	self.f.zmiana()
end
return A
