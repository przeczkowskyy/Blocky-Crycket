--[[
	CandyWalki — części Candy Sky dla ekranu walki (InterfejsWalki2) i tabliczek nad potworami (KlientPotworow
	w lasach, Bagnie i Dżungli). Makiety Pawła: assets/makiety/candy-sky/36_walka.jpg, 37_walka_komponenty.jpg,
	28_plakietki_wrogow.jpg (kod makiet: assets/makiety/candy-sky/kod/walka_candy_makieta.py). Karol 10.12.2026:
	„ogarnij sobie komponenty w tym stylu co Paweł zrobił do ekranu walk i do plakietek nad mobami”.

	Zasoby bierzemy z gotowego zestawu Pawła: ReplicatedStorage.Shared.CandyKit (pigułki, płyty, promienie, gwiazdka),
	ikony zaklęć enchantera i arkusz ikon statystyk (już wgrane, numery z assets/manifest.json). Brak modułu CandyKit
	(np. miejsce bez Rojo) = wygląd zapasowy z natywnych ramek (UICorner, UIStroke, UIGradient) zamiast błędu.

	Pigułki i płyty składane z kawałków ImageRect — KOPIA logiki src/client/CandyMale.luau (Paweł, 10.12.2026:
	ScaleType.Slice ucinał dół niskich pigułek). Moduł Pawła leży w StarterPlayerScripts, a pakiety walki działają z
	kontenerów Workspace (inny porządek wczytywania), więc logika jest skopiowana tutaj; pliku Pawła nie zmieniamy.

	local C = require(Moduly.CandyWalki)
	C.pigulka(rodzic, "Zolta", { Size = ..., Position = ... }, "ImageButton")  -- kolory: Kit.Male.Pigulka + C.ODCIENIE
	C.ustawKolor(o, "Niebieska")
	C.plyta(rodzic, "Okienko", { ... }, klasa, function() return skala end)       -- 9 kawałków, róg w skali
	C.ikona(rodzic, klucz, { ... })                                                 -- ikona efektu / umiejętności
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local RS = game:GetService("ReplicatedStorage")

local C = {}

local function modulShared(nazwa: string): any
	-- u klienta Shared może jeszcze dochodzić (replikacja) — krótkie czekanie, potem wygląd zapasowy
	local shared = RS:FindFirstChild("Shared") or RS:WaitForChild("Shared", 3)
	local m = shared and (shared:FindFirstChild(nazwa) or shared:WaitForChild(nazwa, 2))
	if m and m:IsA("ModuleScript") then
		local ok, t = pcall(require, m)
		if ok and type(t) == "table" then
			return t
		end
	end
	return nil
end

local Kit: any = modulShared("CandyKit")
local Liczby: any = modulShared("Liczby")
C.Kit = Kit
C.jest = Kit ~= nil and type(Kit.Male) == "table" and type(Kit.Male.Pigulka) == "table"

C.INK = Color3.fromRGB(20, 14, 18)
C.GRANAT = Color3.fromHex("1A2C58")
C.NAVY = Color3.fromRGB(34, 52, 104)
C.NIEB_TXT = Color3.fromHex("4E7AAC")
C.LG = Enum.Font.LuckiestGuy
C.FREDOKA = Enum.Font.FredokaOne

-- duże liczby ze skrótem (D-252, Shared.Liczby); bez modułu — pełna liczba
function C.skrot(n: number?): string
	if Liczby and Liczby.skrot then
		local ok, s = pcall(Liczby.skrot, n)
		if ok and type(s) == "string" then
			return s
		end
	end
	return tostring(math.floor((n or 0) + 0.5))
end
function C.ulamek(a: number?, b: number?): string
	return C.skrot(a) .. " / " .. C.skrot(b)
end

------------------------------------------------------------------ kolory pigułek
-- pigułki zestawu (Kit.Male.Pigulka) i odcienie z białej pigułki barwionej ImageColor3 (biel × barwa = barwa,
-- obrys zostaje ciemny) — fioletu i łupkowego niebieskiego w zestawie nie ma
C.ODCIENIE = {
	Fioletowa = Color3.fromHex("A46BEA"),
	Lupkowa = Color3.fromHex("8C9CC4"),
}
-- kolory zapasowe (bez CandyKit) i barwa tła, gdy trzeba (np. tor paska)
local ZAPAS = {
	Zolta = Color3.fromHex("FFD43A"), Niebieska = Color3.fromHex("5BB4F2"), Zielona = Color3.fromHex("5DCB4A"),
	Czerwona = Color3.fromHex("F2433E"), Pomaranczowa = Color3.fromHex("F29A2E"), Szara = Color3.fromHex("C3C8D2"),
	Granatowa = Color3.fromHex("27325E"), Biala = Color3.fromHex("FFFFFF"), Fioletowa = Color3.fromHex("A46BEA"),
	Lupkowa = Color3.fromHex("8C9CC4"),
}
C.ZAPAS = ZAPAS

local function czescPigulki(kolor: string): ({ any }?, Color3?)
	if not C.jest then
		return nil, nil
	end
	local odcien = C.ODCIENIE[kolor]
	if odcien then
		return Kit.Male.Pigulka.Biala, odcien
	end
	return Kit.Male.Pigulka[kolor] or Kit.Male.Pigulka.Biala, nil
end

-- części płyt { obraz, szer, wys, róg } (róg = wcięcie 9 kawałków w pikselach obrazu)
local function czesc(nazwa: string): { any }?
	if not C.jest then
		return nil
	end
	local K = Kit
	if nazwa == "Okienko" and K.Kuznia and K.Kuznia.Okienko then
		local c = K.Kuznia.Okienko
		return { c[1], c[2], c[3], 64 }
	elseif nazwa == "Karta" and K.Kuznia and K.Kuznia.Karta then
		local c = K.Kuznia.Karta
		return { c[1], c[2], c[3], 46 }
	elseif nazwa == "Kafel" and type(K.Pusty) == "string" then
		return { K.Pusty, 182, 185, 36 }
	elseif nazwa == "Tor" and K.Okna and K.Okna.Indeks and K.Okna.Indeks.Pasek then
		local c = K.Okna.Indeks.Pasek
		return { c[1], c[2], c[3], math.floor(c[3] / 2) - 1 }
	elseif nazwa == "Dymek" and K.Male and K.Male.Dymek then
		local c = K.Male.Dymek
		return { c[1], c[2], c[3], 34 }
	end
	return nil
end

------------------------------------------------------------------ kawałki ImageRect (kopia CandyMale)
-- stan płyty/pigułki: { o, tlo, cz, l, t, p, b, kawalki, skala?, kolor? } (bez aliasu typu — parser prób go nie zna)
local plastry: { [Instance]: any } = setmetatable({}, { __mode = "k" }) :: any

local function kolorKawalka(s: any): Color3
	local o: any = s.o
	local c = o.ImageColor3
	if s.kolor then
		c = Color3.new(c.R * s.kolor.R, c.G * s.kolor.G, c.B * s.kolor.B)
	end
	return c
end

local function uloz(s: any)
	local W, H = s.o.AbsoluteSize.X, s.o.AbsoluteSize.Y
	if W <= 0 or H <= 0 then
		return
	end
	local w, h = s.cz[2], s.cz[3]
	-- pigułka: końce idą za wysokością (k = H / h); płyta: róg w skali z funkcji (najwyżej pół boku)
	local k = if s.skala then s.skala() else H / h
	local fl, fp = math.min(s.l * k / W, 0.5), math.min(s.p * k / W, 0.5)
	local ft, fb
	if s.skala then
		ft, fb = math.min(s.t * k / H, 0.5), math.min(s.b * k / H, 0.5)
	else
		ft, fb = s.t / h, s.b / h
	end
	-- agent Pawła, 14.12 (playtest #4: pionowy pasek przez środek ×1 / ×2 / ×4): przy krótkiej pigułce cały środek
	-- obrazka (ok. 400 px z połyskiem) był ściskany do kilku pikseli i rysował pas. Gdy na środek jest mniej miejsca
	-- niż w obrazku, bierzemy z niego tylko wąski kawałek ze środka w tej samej skali co końce (bez ściskania).
	local s0, s1 = s.l, w - s.p
	local miejsce = W * (1 - fl - fp) / k
	if miejsce < s1 - s0 then
		local sr = (s0 + s1) / 2
		local pol = math.max(1, miejsce) / 2
		s0, s1 = math.floor(sr - pol), math.ceil(sr + pol)
	end
	local kol = { { 0, s.l, 0, fl }, { s0, s1, fl, 1 - fp }, { w - s.p, w, 1 - fp, 1 } }
	local wie = { { 0, s.t, 0, ft }, { s.t, h - s.b, ft, 1 - fb }, { h - s.b, h, 1 - fb, 1 } }
	local barwa = kolorKawalka(s)
	local o: any = s.o
	local i = 0
	for rz, r in ipairs(wie) do
		for kz, c in ipairs(kol) do
			if r[2] > r[1] and c[2] > c[1] then
				i += 1
				local im = s.kawalki[i]
				if not im then
					im = Instance.new("ImageLabel")
					im.Name = "Kawalek"
					im.BackgroundTransparency, im.BorderSizePixel, im.ScaleType = 1, 0, Enum.ScaleType.Stretch
					im.Active = false
					im.Parent = s.tlo
					s.kawalki[i] = im
				end
				im.Image = s.cz[1]
				im.ImageRectOffset = Vector2.new(c[1], r[1])
				im.ImageRectSize = Vector2.new(c[2] - c[1], r[2] - r[1])
				im.ImageColor3, im.ImageTransparency, im.ZIndex = barwa, o.ImageTransparency, o.ZIndex
				local zx = if kz < 3 and c[4] < 1 then 1 else 0
				local zy = if rz < 3 and r[4] < 1 then 1 else 0
				im.Position = UDim2.fromScale(c[3], r[3])
				im.Size = UDim2.new(c[4] - c[3], zx, r[4] - r[3], zy)
				im.Visible = true
			end
		end
	end
	for j = i + 1, #s.kawalki do
		s.kawalki[j].Visible = false
	end
end

local function pokroj(o: any, cz: any, l: number, t: number, p: number, b: number, skala: (() -> number)?, kolor: Color3?)
	o.Image = ""
	local tlo = Instance.new("Frame")
	tlo.Name = "Tlo"
	tlo.BackgroundTransparency, tlo.BorderSizePixel, tlo.Size, tlo.ZIndex = 1, 0, UDim2.fromScale(1, 1), o.ZIndex
	tlo.Active = false
	tlo.Parent = o
	local s: any = { o = o, tlo = tlo, cz = cz, l = l, t = t, p = p, b = b, kawalki = {}, skala = skala, kolor = kolor }
	plastry[o] = s
	-- Karol 25.12.2026 (zadanie: wielki przegląd, pamięć): stan trzyma swój własny klucz (s.o), więc słaby klucz tabeli
	-- nigdy sam nie zwalniał wpisu i zniszczone elementy zostawały w pamięci gracza do końca gry
	o.Destroying:Connect(function()
		plastry[o] = nil
	end)
	o:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		uloz(s)
	end)
	for _, wl in ipairs({ "ImageColor3", "ImageTransparency", "ZIndex" }) do
		o:GetPropertyChangedSignal(wl):Connect(function()
			tlo.ZIndex = o.ZIndex
			local barwa = kolorKawalka(s)
			for _, im in ipairs(s.kawalki) do
				im.ImageColor3, im.ImageTransparency, im.ZIndex = barwa, o.ImageTransparency, o.ZIndex
			end
		end)
	end
	uloz(s)
end

-- przelicz kawałki (np. po zmianie skali kadru, gdy rozmiar elementu się nie zmienił)
function C.odswiez(o: Instance)
	local s = plastry[o]
	if s then
		uloz(s)
	end
end

local function nowy(klasa: string, props: { [string]: any }, rodzic: Instance?): any
	local o = Instance.new(klasa)
	for k, v in pairs(props) do
		(o :: any)[k] = v
	end
	if rodzic then
		o.Parent = rodzic
	end
	return o
end
C.nowy = nowy

-- natywny zapas: zaokrąglona ramka z obrysem tuszu i połyskiem
local function zapasowa(klasa: string?, p: { [string]: any }, kolor: Color3, rog: UDim, obrysPx: number): any
	local o = nowy(klasa or "ImageLabel", p, nil)
	o.Image = ""
	o.BackgroundTransparency = 0
	o.BackgroundColor3 = kolor
	nowy("UICorner", { CornerRadius = rog }, o)
	nowy("UIStroke", { Color = C.INK, Thickness = obrysPx, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, o)
	nowy("UIGradient", { Rotation = 90, Color = ColorSequence.new(Color3.new(1, 1, 1), Color3.fromRGB(205, 205, 215)) }, o)
	o:SetAttribute("Zapas", true)
	return o
end

------------------------------------------------------------------ pigułki
function C.pigulka(rodzic: Instance?, kolor: string, props: { [string]: any }, klasa: string?): any
	local p: { [string]: any } = { BackgroundTransparency = 1 }
	if klasa == "ImageButton" then
		p.AutoButtonColor = false
	end
	for k, v in pairs(props) do
		p[k] = v
	end
	local cz, odcien = czescPigulki(kolor)
	local o
	if cz then
		o = nowy(klasa or "ImageLabel", p, nil)
		local r = math.floor(cz[3] / 2) - 1
		pokroj(o, cz, r, 0, r, 0, nil, odcien)
	else
		o = zapasowa(klasa, p, ZAPAS[kolor] or ZAPAS.Biala, UDim.new(0.5, 0), 2)
	end
	o:SetAttribute("Kolor", kolor)
	if rodzic then
		o.Parent = rodzic
	end
	return o
end

function C.ustawKolor(o: GuiObject, kolor: string)
	if o:GetAttribute("Kolor") == kolor then
		return
	end
	o:SetAttribute("Kolor", kolor)
	local s = plastry[o]
	if s then
		local cz, odcien = czescPigulki(kolor)
		if cz then
			s.cz = cz
			s.kolor = odcien
			local r = math.floor(cz[3] / 2) - 1
			s.l, s.t, s.p, s.b = r, 0, r, 0
			uloz(s)
		end
	elseif o:GetAttribute("Zapas") then
		(o :: any).BackgroundColor3 = ZAPAS[kolor] or ZAPAS.Biala
	end
end

------------------------------------------------------------------ płyty (karty, kafle, tor paska)
-- skala: funkcja → ile pikseli ekranu na piksel obrazu w rogu (np. 0,4 × skala kadru); bez niej — jak pigułka
function C.plyta(rodzic: Instance?, nazwa: string, props: { [string]: any }, klasa: string?, skala: (() -> number)?, kolor: Color3?): any
	local p: { [string]: any } = { BackgroundTransparency = 1 }
	if klasa == "ImageButton" then
		p.AutoButtonColor = false
	end
	for k, v in pairs(props) do
		p[k] = v
	end
	local cz = czesc(nazwa)
	local o
	if cz then
		o = nowy(klasa or "ImageLabel", p, nil)
		local r = cz[4]
		pokroj(o, cz, r, if skala or nazwa ~= "Tor" then r else 0, r, if skala or nazwa ~= "Tor" then r else 0, skala, kolor)
	else
		local barwa = kolor or (if nazwa == "Tor" then C.NAVY elseif nazwa == "Okienko" then Color3.fromHex("A6D4F2")
			else Color3.fromHex("F4F8FC"))
		o = zapasowa(klasa, p, barwa, if nazwa == "Tor" then UDim.new(0.5, 0) else UDim.new(0.16, 0), 2)
	end
	o:SetAttribute("Plyta", nazwa)
	if rodzic then
		o.Parent = rodzic
	end
	return o
end

-- barwa płyty (np. szary kafel pustej nagrody); kawałki mnożą przez nią
function C.ustawBarwe(o: GuiObject, kolor: Color3?)
	local s = plastry[o]
	if s then
		s.kolor = kolor
		uloz(s)
	elseif o:GetAttribute("Zapas") and kolor then
		(o :: any).BackgroundColor3 = kolor
	end
end

------------------------------------------------------------------ ikony (już wgrane obrazy; numery z assets/manifest.json)
local ARKUSZ_STATYSTYK = "rbxassetid://129908412953196" -- StatIkonyArkusz 512 × 256, komórki 128 px (D-256)
C.OBRAZY = {
	-- zaklęcia enchantera (Kuznia/EnchanterZak*.png) — te same ikony co w makiecie walki Pawła
	trucizna = { "rbxassetid://135090117634255" },
	ogien = { "rbxassetid://121191279522348" },
	krew = { "rbxassetid://78209170540484" },
	lod = { "rbxassetid://116756027821474" },
	przebicie = { "rbxassetid://134693599158502" },
	krytyk = { "rbxassetid://81223467871235" },
	mana = { "rbxassetid://100114121572284" },
	cien = { "rbxassetid://86021331422687" },
	piorun = { "rbxassetid://139305159068465" },
	swiatlo = { "rbxassetid://132067316923464" },
	miecz = { "rbxassetid://129527734234804" },
	kly = { "rbxassetid://135754459776267" },
	-- statystyki z arkusza: tarcza (pancerz) i puklerz (blok)
	pancerz = { ARKUSZ_STATYSTYK, { 128, 128, 128, 128 } },
	puklerz = { ARKUSZ_STATYSTYK, { 384, 128, 128, 128 } },
	kula_ognia = { "rbxassetid://116668721728263" }, -- SkilleUI/SkillFireball (kafelek z własną ramką)
	gwiazda = { "rbxassetid://117512348114029" }, -- CandyKit.Ikona.Gwiazda (żółta gwiazdka)
	miecze = { "rbxassetid://79673949567640" }, -- EnemyFightSwords (6.12)
	-- korona z dawnej pastylki BOSS (EnemyRankPillBoss 526 × 188, 6.12): okrągła odznaka przycinana UICorner
	-- Karol 22.12 (zadanie: 13 nowych heksów, D-325): heksy z drzewka
	HexWildClaws = { "rbxassetid://115898804263853" },
	HexShieldBash = { "rbxassetid://98213308233155" },
	HexShadowStep = { "rbxassetid://78505195042207" },
	HexSnareTrap = { "rbxassetid://85360275914181" },
	HexDarkCurse = { "rbxassetid://92526118739133" },
	HexChainLightning = { "rbxassetid://128225598740810" },
	HexSkyBlade = { "rbxassetid://110732407759206" },
	HexSunHammer = { "rbxassetid://119468724486057" },
	HexShadowDance = { "rbxassetid://90787901392799" },
	HexArrowStorm = { "rbxassetid://127287026423803" },
	HexBlackHole = { "rbxassetid://85409288374737" },
	HexFallingStar = { "rbxassetid://140248704873900" },
	korona = { "rbxassetid://123143265738240", { 10, 20, 150, 150 }, true },
	promienie = { "rbxassetid://133887688365140" }, -- CandyKit.Kuznia.Promienie
	dzwiek = { "rbxassetid://89470242269013", { 7, 7, 294, 294 } }, -- WalkaBtnDzwiek (niebieski guzik z głośnikiem)
}
if C.jest then
	if Kit.Ikona and Kit.Ikona.Gwiazda then
		C.OBRAZY.gwiazda = { Kit.Ikona.Gwiazda }
	end
	if Kit.Kuznia and Kit.Kuznia.Promienie then
		C.OBRAZY.promienie = { Kit.Kuznia.Promienie[1] }
	end
end

-- ikona efektu (klucz ikony z Choreografie.EFEKTY) → obraz
C.IKONY_EFEKTOW = {
	trucizna = "trucizna", ogien = "ogien", kropla = "krew", sniezynka = "lod", pancerz = "przebicie", kamien = "pancerz",
	banka = "puklerz", oko = "krytyk", mana = "mana", bron = "miecz", feniks = "swiatlo", gwiazda = "gwiazda",
	gwiazdki = "gwiazdki", -- trzy gwiazdki (ogłuszenie) składane z gwiazdki zestawu
}
-- barwa kafelka efektu (makieta 37): id efektu z dziennika → kolor
C.BARWY_EFEKTOW = {
	trucizna = Color3.fromRGB(88, 190, 70), podpalenie = Color3.fromRGB(255, 128, 40), krwawienie = Color3.fromRGB(226, 56, 74),
	spowolnienie = Color3.fromRGB(90, 190, 250), ogluszenie = Color3.fromRGB(150, 120, 240), bariera = Color3.fromRGB(80, 150, 240),
	kamienna_skora = Color3.fromRGB(150, 160, 176), skupienie = Color3.fromRGB(255, 196, 46),
	zdarcie_pancerza = Color3.fromRGB(196, 110, 70),
}
-- ikona umiejętności na wstędze (nazwa z danych silnika); brak = miecz. Własną ikonę ma tylko Kula ognia (SkilleUI),
-- reszta to najbliższa ikona zaklęcia enchantera
C.IKONY_UMIEJETNOSCI = {
	["Kula ognia"] = "kula_ognia", ["Zaklęcie ognia"] = "ogien", ["Lodowy pocisk"] = "lod",
	["Zatruta strzała"] = "trucizna", ["Zaklęcie trucizny"] = "trucizna", ["Kwaśny plusk"] = "trucizna",
	["Plunięcie jadem"] = "trucizna", ["Chmura zarodników"] = "trucizna", ["Magiczny pocisk"] = "mana",
	["Rozszarpanie"] = "kly", ["Ukąszenie"] = "kly", ["Ogłuszające uderzenie"] = "piorun", ["Usypiający pyłek"] = "gwiazdki",
	["Kamienna skóra"] = "pancerz", ["Mur tarczy"] = "puklerz", ["Bariera"] = "puklerz", ["Skupienie"] = "krytyk",
	["Kamuflaż"] = "cien", ["Wskrzeszenie"] = "swiatlo",
	["Dzikie pazury"] = "HexWildClaws",
	["Cios tarczą"] = "HexShieldBash",
	["Krok cienia"] = "HexShadowStep",
	["Sidła"] = "HexSnareTrap",
	["Klątwa"] = "HexDarkCurse",
	["Łańcuch błyskawic"] = "HexChainLightning",
	["Ostrze niebios"] = "HexSkyBlade",
	["Młot światła"] = "HexSunHammer",
	["Taniec cieni"] = "HexShadowDance",
	["Ulewa strzał"] = "HexArrowStorm",
	["Czarna dziura"] = "HexBlackHole",
	["Spadająca gwiazda"] = "HexFallingStar",
	-- własne umiejętności potworów (22.12.2026)
	["Cierniowe szarpanie"] = "kly", ["Smagnięcie językiem"] = "kly", ["Kłap kłodą"] = "kly", ["Cios pniem"] = "piorun",
	["Fala błota"] = "piorun", ["Wielka bańka"] = "puklerz", ["Błędne ogniki"] = "trucizna", ["Dym z komina"] = "trucizna",
	["Pradawna skorupa"] = "pancerz", ["Beetle Shell"] = "pancerz", ["Sands of Time"] = "pancerz",
}

-- obraz z C.OBRAZY w ImageLabel (Fit); nil, gdy klucza nie ma
function C.ikona(rodzic: Instance?, klucz: string, props: { [string]: any }): ImageLabel?
	if klucz == "gwiazdki" then
		-- trzy gwiazdki (ogłuszenie, jak w makiecie): jedna duża u góry, dwie mniejsze niżej
		local pole = nowy("Frame", { Name = "Ikona", BackgroundTransparency = 1 }, nil)
		for k, v in pairs(props) do
			(pole :: any)[k] = v
		end
		local zi = (props.ZIndex or 1)
		for _, g in { { 0.5, 0.36, 0.56 }, { 0.24, 0.7, 0.38 }, { 0.76, 0.7, 0.38 } } do
			nowy("ImageLabel", { Name = "Gwiazdka", BackgroundTransparency = 1, Image = C.OBRAZY.gwiazda[1],
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(g[1], g[2]), Size = UDim2.fromScale(g[3], g[3]),
				ScaleType = Enum.ScaleType.Fit, ZIndex = zi }, pole)
		end
		if rodzic then
			pole.Parent = rodzic
		end
		return pole :: any
	end
	local d = C.OBRAZY[klucz]
	if not d then
		return nil
	end
	local p: { [string]: any } = { Name = "Ikona", BackgroundTransparency = 1, Image = d[1], ScaleType = Enum.ScaleType.Fit }
	if d[2] then
		p.ImageRectOffset = Vector2.new(d[2][1], d[2][2])
		p.ImageRectSize = Vector2.new(d[2][3], d[2][4])
	end
	for k, v in pairs(props) do
		p[k] = v
	end
	local o = nowy("ImageLabel", p, nil)
	if d[3] then
		nowy("UICorner", { CornerRadius = UDim.new(0.5, 0) }, o)
	end
	if rodzic then
		o.Parent = rodzic
	end
	return o
end

-- napis Luckiest Guy z obrysem tuszu (Contextual) — px obrysu przy wysokości odniesienia; skalę ustawia właściciel
function C.napis(rodzic: Instance?, tekst: string, props: { [string]: any }, obrys: number?): TextLabel
	local t = nowy("TextLabel", { BackgroundTransparency = 1, Font = C.LG, Text = tekst, TextColor3 = Color3.new(1, 1, 1),
		TextScaled = true, Active = false }, nil)
	for k, v in pairs(props) do
		(t :: any)[k] = v
	end
	if (obrys or 0) > 0 then
		nowy("UIStroke", { Color = C.INK, Thickness = obrys, LineJoinMode = Enum.LineJoinMode.Round,
			ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual }, t)
	end
	if rodzic then
		t.Parent = rodzic
	end
	return t
end

return C
