--!strict
--[[
	SklepPremium — duże karty na górze listy sklepu za Robuxy (makiety 48a–48g, przyjęte przez Pawła 24.12.2026;
	D-332, D-333, D-334, D-336): jajko premium z jawnymi szansami, legendarne sety klas, rasa Demigod. Listę, guziki ceny
	i zakupy prowadzi SklepRobuxClient; ten moduł tylko rysuje karty.

	- Treść (nazwy, ceny, szanse, adresy grafik, lista przedmiotów): Shared.SklepRobuxDane → Dane.Jajko / Sety / Rasy.
	- Liczby są w pikselach ekranu projektu 1920 × 1080 (jak makiety). Telefon (tel = true) ma własny układ: napisy
	  ≥ 36 px projektu (≥ 11 px ekranu), guziki ≥ 104 px (≥ 32 px ekranu).
	- Kwadracik przedmiotu setu pokazuje prawdziwą kartę z ekwipunku (PodpowiedzPrzedmiotu, opcje.definicja) z ocenami
	  przed statystykami i premią kompletu. Czego brakuje w danych, tego karta nie pokazuje: bez wpisu w katalogu
	  (Shared.IndeksPrzedmioty) zostaje ikona i nazwa.
	  Oceny: pole `oceny` setu — litera dla całego setu, { [id przedmiotu] = litera albo { [statystyka] = litera } }
	  albo { [statystyka] = litera }; bez pola „F”. Pole `staty` setu ({ [id] = { [statystyka] = liczba } }, liczby
	  egzemplarza z kuźni) zastępuje liczby z katalogu.
	  `silnyDo` = poziom, do którego set jest mocny (napis „Strong until Lv N, then forged gear wins”).

	K (od SklepRobuxClient): gracz, tel, kup(p), powiedz(tekst), wSprzedazy(p) -> boolean,
		guzikCeny(rodzic, p, x, y, w, h, px, przed?, z), naklejka(rodzic, tekst, cx, cy, w, px, z), pokazSzanse()
	M.jajko / M.set / M.demigod (rodzic, x, y, w, K) -> wysokość karty;  M.szanse(panel, P, K, przyZamknieciu) -> zamknij()
]]
local RS = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")
local TS = game:GetService("TweenService")

local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Dane = require(Shared:WaitForChild("SklepRobuxDane")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
local new, plytka = Rama.new, Rama.plytka

-- dane, bez których karta ma się i tak narysować (brak modułu = pusta tabela, bez błędu i bez „Infinite yield”)
local function opcjonalny(rodzic: Instance, nazwa: string): any
	local m = rodzic:WaitForChild(nazwa, 20)
	if not m then
		return {}
	end
	local ok, w = pcall(require, m)
	if not ok then
		warn("[SklepPremium] " .. nazwa .. ": " .. tostring(w))
	end
	return if ok and type(w) == "table" then w else {}
end
local IkonyPetow = opcjonalny(Shared, "IkonyPetow")
local IkonyPrzedmiotow = opcjonalny(Shared, "IkonyPrzedmiotow")
local Katalog = opcjonalny(Shared, "IndeksPrzedmioty")
local RaceData = opcjonalny(Shared, "RaceData")
local ClassData = opcjonalny(Shared, "ClassData")
local Podpowiedz = opcjonalny(script.Parent :: Instance, "PodpowiedzPrzedmiotu")

local M = {}

local BIALY, INK = Color3.new(1, 1, 1), Color3.fromRGB(20, 14, 28)
local ZLOTY, GRANAT, NIEB = Color3.fromRGB(255, 222, 84), Rama.GRANAT, Rama.NIEB_TXT
local ZIELONY = Color3.fromRGB(150, 240, 130)
local SR = Vector2.new(0.5, 0.5)
local ROG = 34
local LEWO, SRODEK, PRAWO = Enum.TextXAlignment.Left, Enum.TextXAlignment.Center, Enum.TextXAlignment.Right

------------------------------------------------------------------ napisy
type OpcjeNapisu = { nazwa: string?, kolor: Color3?, tresc: boolean?, obrys: number?, wyr: Enum.TextXAlignment?,
	pion: Enum.TextYAlignment?, min: number?, zawin: boolean?, z: number? }

-- napis stałego rozmiaru w polu (x, y, w, h): px albo mniej, gdy się nie mieści (najmniej o.min). Bez TextScaled — pod
-- skalą okna ścinał napisy na telefonie. tresc = krój Fredoka, inaczej Luckiest Guy.
function M.napis(rodzic: Instance, s: string, x: number, y: number, w: number, h: number, px: number, opcje: OpcjeNapisu?): TextLabel
	local o: OpcjeNapisu = opcje or {}
	local kroj = if o.tresc then Enum.Font.FredokaOne else Enum.Font.LuckiestGuy
	local obrys = o.obrys or 0
	local r, min = px, o.min or 12
	while r > min do
		local v = TextService:GetTextSize(s, r, kroj, Vector2.new(if o.zawin then w * 0.97 else 1e5, 1e5))
		if v.X <= w * 0.97 - obrys and v.Y <= h + 4 then
			break
		end
		r -= 1
	end
	local t = new("TextLabel", { Name = o.nazwa or "Napis", BackgroundTransparency = 1, FontFace = if o.tresc then Rama.FREDOKA else Rama.LG,
		Text = s, TextSize = r, TextColor3 = o.kolor or BIALY, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h),
		TextXAlignment = o.wyr or LEWO, TextYAlignment = o.pion or Enum.TextYAlignment.Center, TextWrapped = o.zawin == true,
		Active = false, ZIndex = o.z or 6 }, nil)
	if obrys > 0 then
		new("UIStroke", { Color = INK, Thickness = obrys, LineJoinMode = Enum.LineJoinMode.Round }, t)
	end
	t.Parent = rodzic
	return t
end
local napis = M.napis

------------------------------------------------------------------ karta z tłem
local function karta(rodzic: Instance, nazwa: string, x: number, y: number, w: number, h: number): Frame
	return new("Frame", { Name = nazwa, BackgroundTransparency = 1, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), ZIndex = 3 }, rodzic)
end

-- Tło = całość karty (1024 px szerokości) i ta sama grafika w dwa razy ostrzejszej połowie z kotem, położona dokładnie na
-- swojej połowie. `prop` = proporcje całości (szer. / wys. karty z makiety); wyższa karta telefonu bierze wycinek na pełną
-- wysokość, kotwica 0 = zostaje lewy brzeg, 1 = prawy.
local OBRAZ = 1024
local function tlo(k: Instance, calosc: string, polowa: string?, prawa: boolean, w: number, h: number, prop: number, kotwica: number)
	local f = math.min(1, (w / h) / prop)
	local u0 = (1 - f) * kotwica
	local wys = math.floor(OBRAZ / prop)
	local a = new("ImageLabel", { Name = "Tlo", BackgroundColor3 = INK, BorderSizePixel = 0, Image = calosc, ScaleType = Enum.ScaleType.Stretch,
		Position = UDim2.fromOffset(2, 2), Size = UDim2.new(1, -4, 1, -4), ZIndex = 3 }, k)
	new("UICorner", { CornerRadius = UDim.new(0, ROG - 2) }, a)
	if f < 1 then
		a.ImageRectOffset, a.ImageRectSize = Vector2.new(u0 * OBRAZ, 0), Vector2.new(f * OBRAZ, wys)
	end
	if polowa and polowa ~= "" then
		local p0, p1 = if prawa then 0.5 else 0, if prawa then 1 else 0.5
		local ua, ub = math.max(p0, u0), math.min(p1, u0 + f)
		if ub > ua then
			local b = new("ImageLabel", { Name = "TloOstre", BackgroundTransparency = 1, Image = polowa, ScaleType = Enum.ScaleType.Stretch,
				Position = UDim2.fromScale((ua - u0) / f, 0), Size = UDim2.fromScale((ub - ua) / f, 1), ZIndex = 4 }, a)
			new("UICorner", { CornerRadius = UDim.new(0, ROG - 2) }, b)
			if f < 1 then
				b.ImageRectOffset = Vector2.new((ua - p0) * 2 * OBRAZ, 0)
				b.ImageRectSize = Vector2.new((ub - ua) * 2 * OBRAZ, math.floor(OBRAZ * 2 / prop))
			end
		end
	end
end

-- gruby ciemny obrys i jasna linia w środku (na wierzchu tła, pod treścią)
local function rama(k: Instance)
	for _, d in ipairs({ { 6, 6, INK }, { 10, 4, BIALY } } :: { { any } }) do
		local f = new("Frame", { Name = "Obrys", BackgroundTransparency = 1, Position = UDim2.fromOffset(d[1], d[1]),
			Size = UDim2.new(1, -2 * d[1], 1, -2 * d[1]), Active = false, ZIndex = 5 }, k)
		new("UICorner", { CornerRadius = UDim.new(0, ROG - d[1]) }, f)
		new("UIStroke", { Color = d[3], Thickness = d[2], ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f)
	end
end

local function pigulka(rodzic: Instance, kolor: string, x: number, y: number, w: number, h: number, z: number, klasa: string?): any
	return Male.pigulka(rodzic, kolor, { Name = "Pigulka", Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), ZIndex = z }, klasa)
end

local function guzik(rodzic: Instance, kolor: string, tekst: string, x: number, y: number, w: number, h: number, px: number,
	barwa: Color3?): any
	local g = pigulka(rodzic, kolor, x, y, w, h, 6, "ImageButton")
	napis(g, tekst, 14, 0, w - 28, h * 0.94, px, { nazwa = "Label", kolor = barwa, wyr = SRODEK, obrys = px * 0.085, z = 8 })
	Rama.sprezyna(g)
	return g
end

local function ramka(rodzic: Instance, rzadkosc: string, obraz: string, x: number, y: number, bok: number, wypelnienie: number,
	klasa: string?): any
	local r = new(klasa or "ImageLabel", { Name = "Ramka", BackgroundTransparency = 1, Image = Kit.Ramka[rzadkosc] or Kit.Ramka.common,
		ScaleType = Enum.ScaleType.Stretch, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(bok, bok * 1.02), ZIndex = 6 }, rodzic)
	if klasa == "ImageButton" then
		r.AutoButtonColor = false
	end
	if obraz ~= "" then
		new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, Image = obraz, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SR,
			Position = UDim2.fromScale(0.5, 0.485), Size = UDim2.fromScale(wypelnienie, wypelnienie), Active = false, ZIndex = 7 }, r)
	end
	return r
end

local STAT_KARTY = { Armor = "pancerz" } -- nazwa statystyki peta -> nazwa w arkuszu ikon kart (PodpowiedzPrzedmiotu)
local function ikonaStatystyki(rodzic: Instance, stat: string?, cx: number, cy: number, bok: number, z: number): boolean
	local wyglad = if stat and Podpowiedz.wygladStatystyki then Podpowiedz.wygladStatystyki(STAT_KARTY[stat] or stat) else nil
	if not wyglad or not wyglad.obraz then
		return false
	end
	new("ImageLabel", { Name = "Stat", BackgroundTransparency = 1, Image = wyglad.obraz, ImageRectOffset = wyglad.wycinek,
		ImageRectSize = wyglad.rozmiar, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SR, Position = UDim2.fromOffset(cx, cy),
		Size = UDim2.fromOffset(bok, bok), ZIndex = z }, rodzic)
	return true
end

------------------------------------------------------------------ jajko premium
local BOKI = { 136, 144, 154, 166, 186, 222 } -- kafle petów rosną z rzadkością
local BOKI_TEL = { 176, 180, 188, 200, 216, 244 }
local KOLUMNY_TEL = { 210, 214, 210, 210, 214, 288 } -- telefon: premia pełnym napisem, więc kolumna szersza od kafla

function M.jajko(rodzic: Instance, x: number, y: number, w: number, K: any): number
	local J, tel = Dane.Jajko, K.tel
	local h = if tel then 712 else 604
	local k = karta(rodzic, "Karta_" .. J.id, x, y, w, h)
	tlo(k, J.tlo, J.tloPrawa, true, w, h, 1500 / 604, 0)
	rama(k)
	local jx, jy, jb = 214, 340, 400
	if tel then
		jx, jy, jb = 140, 128, 244
	end
	new("ImageLabel", { Name = "Jajko", BackgroundTransparency = 1, Image = J.ikona, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SR,
		Position = UDim2.fromOffset(jx, jy), Size = UDim2.fromOffset(jb, jb), ZIndex = 6 }, k)
	if tel then
		napis(k, J.nazwa, 276, 30, w - 276 - 300, 88, 84, { nazwa = "Tytul", kolor = ZLOTY, obrys = 6, min = 48 })
		napis(k, J.opis, 280, 124, w - 276 - 300, 56, 42, { nazwa = "Opis", tresc = true, obrys = 3, min = 36 })
	else
		napis(k, J.nazwa, 38, 22, 900, 80, 70, { nazwa = "Tytul", kolor = ZLOTY, obrys = 5 })
		napis(k, J.opis, 40, 98, 900, 36, 30, { nazwa = "Opis", tresc = true, obrys = 2.5 })
	end
	local odds = if tel then guzik(k, "Granatowa", "ODDS", w - 278, 28, 244, 108, 54) else guzik(k, "Granatowa", "ODDS", w - 226, 28, 196, 74, 38)
	odds.Name = "Odds"
	odds.Activated:Connect(K.pokazSzanse)

	-- pety: wspólna linia dołu, szansa nad kaflem, premia pod kaflem
	local boki, kolumny = if tel then BOKI_TEL else BOKI, if tel then KOLUMNY_TEL else BOKI
	local odst, dol = if tel then 16 else 13, if tel then 496 else 428
	local szer = -odst
	for i in J.pety do
		szer += (kolumny[i] or 200) + odst
	end
	local x0 = if tel then (w - szer) / 2 else w - 34 - szer
	local px = x0
	for i, p in ipairs(J.pety) do
		local bok, kol = boki[i] or 170, kolumny[i] or 200
		local cx, szczyt = px + kol / 2, dol - bok * 1.02
		local unikat = p.rzadkosc == "unique"
		if unikat or p.rzadkosc == "legendary" then
			new("ImageLabel", { Name = "Promienie", BackgroundTransparency = 1, Image = Kit.Kuznia.Promienie[1], ScaleType = Enum.ScaleType.Fit,
				ImageColor3 = if unikat then Color3.fromRGB(255, 244, 170) else Color3.fromRGB(255, 206, 96),
				ImageTransparency = if unikat then 0.25 else 0.55, AnchorPoint = SR, Position = UDim2.fromOffset(cx, dol - bok / 2),
				Size = UDim2.fromOffset(bok * 1.6, bok * 1.6), ZIndex = 5 }, k)
		end
		ramka(k, p.rzadkosc, IkonyPetow[p.pet] or "", cx - bok / 2, szczyt, bok, 0.76).Name = "Pet_" .. p.pet
		local hs = if tel then 62 elseif unikat then 60 else 46
		napis(k, tostring(p.szansa) .. "%", px, szczyt - hs, kol, hs, if tel then (if unikat then 62 else 54) elseif unikat then 54 else 40,
			{ nazwa = "Szansa", kolor = if unikat then ZLOTY else nil, wyr = SRODEK, obrys = 3.5 })
		-- premia: na komputerze ikona statystyki i procent, na telefonie i u Unique cały napis z danych
		local pw, ph = if tel then kol else bok - 2, if tel then 66 else 48
		local pig = pigulka(k, "Granatowa", cx - pw / 2, dol - 12, pw, ph, 8)
		local krotka = string.match(p.premia, "^%+?%d+%%")
		local iko = 36
		local pxP = if tel then 42 else 31
		if not tel and not unikat and krotka then
			local sw = TextService:GetTextSize(krotka, pxP, Enum.Font.LuckiestGuy, Vector2.new(1e5, 1e5)).X
			local lewo = (pw - iko - 5 - sw) / 2
			if ikonaStatystyki(pig, p.stat, lewo + iko / 2, ph * 0.46, iko, 10) then
				napis(pig, krotka, lewo + iko + 5, 0, sw * 1.06 + 4, ph * 0.94, pxP, { nazwa = "Premia", obrys = 2.5, z = 10 })
			else
				napis(pig, p.premia, 10, 0, pw - 20, ph * 0.94, pxP, { nazwa = "Premia", wyr = SRODEK, obrys = 2.5, z = 10 })
			end
		else
			napis(pig, p.premia, 12, 0, pw - 24, ph * 0.94, pxP, { nazwa = "Premia", kolor = if unikat then ZLOTY else nil, wyr = SRODEK,
				obrys = if tel then 3 else 2.5, min = if tel then 34 else 20, z = 10 })
		end
		px += kol + odst
	end

	local ile = #J.zakupy
	local gx, gkon = if tel then 26 else x0, if tel then w - 26 else w - 34
	local gy, gh = if tel then 582 else 490, if tel then 106 else 88
	local gw = (gkon - gx - (ile - 1) * 18) / math.max(1, ile)
	for i, p in ipairs(J.zakupy) do
		local g = K.guzikCeny(k, p, gx + (i - 1) * (gw + 18), gy, gw, gh, if tel then 54 else 42, p.nazwa, 9)
		if p.naklejka and K.wSprzedazy(p) then -- zniżka ma sens dopiero przy cenie
			K.naklejka(g, p.naklejka, gw - (if tel then 44 else 40), if tel then -4 else -6, if tel then 128 else 96, if tel then 37 else 23, 12)
		end
	end
	return h
end

-- karta ze wszystkimi szansami (jawne szanse przed zakupem — wymóg Roblox przy płatnym losowaniu)
function M.szanse(panel: Instance, P: (number, number) -> UDim2, K: any, przyZamknieciu: (() -> ())?): () -> ()
	local J, tel, W = Dane.Jajko, K.tel, Kit.Okna.Wnetrze
	local z = 30
	local zaslona = new("TextButton", { Name = "SzanseTlo", Position = P(W[1] - 26, W[2] - 26), Size = UDim2.fromOffset(W[3] - W[1] + 52, W[4] - W[2] + 52),
		BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.45, Text = "", AutoButtonColor = false, BorderSizePixel = 0, ZIndex = z }, panel)
	zaslona:SetAttribute("BezDzwieku", true)
	new("UICorner", { CornerRadius = UDim.new(0, 44) }, zaslona)
	local n = #J.pety
	local pw, nagl, wh, odst, stopka = 1040, 88, 84, 6, 78
	if tel then
		pw, nagl, wh, odst, stopka = 1500, 118, 92, 6, 108
	end
	local ph = nagl + n * (wh + odst) + stopka
	local k = plytka(panel, Kit.Okna.Indeks.Panel, { Name = "Szanse", AnchorPoint = SR, Position = P((W[1] + W[3]) / 2, if tel then 588 else (W[2] + W[4]) / 2),
		Size = UDim2.fromOffset(pw, ph), Active = true, ZIndex = z + 1 }, 40)
	napis(k, J.nazwa .. " ODDS", 34, 14, pw - 200, nagl - 18, if tel then 64 else 48, { nazwa = "Tytul", obrys = 4, z = z + 2 })
	for i, p in ipairs(J.pety) do
		local wy = nagl + (i - 1) * (wh + odst)
		local unikat = p.rzadkosc == "unique"
		local wiersz = new("Frame", { Name = "Szansa_" .. p.pet, BackgroundColor3 = if unikat then Color3.fromRGB(255, 244, 200) else Color3.fromRGB(222, 238, 253),
			Position = UDim2.fromOffset(26, wy), Size = UDim2.fromOffset(pw - 52, wh), BorderSizePixel = 0, ZIndex = z + 2 }, k)
		new("UICorner", { CornerRadius = UDim.new(0, 24) }, wiersz)
		new("UIStroke", { Color = if unikat then Color3.fromRGB(248, 178, 44) else Color3.fromRGB(150, 192, 232), Thickness = if unikat then 4 else 2.5 }, wiersz)
		local kafel = ramka(wiersz, p.rzadkosc, IkonyPetow[p.pet] or "", 10, 5, wh - 12, 0.78)
		kafel.ZIndex = z + 3
		local iko = kafel:FindFirstChild("Ikona") :: GuiObject?
		if iko then
			iko.ZIndex = z + 4
		end
		local tx = wh + 14
		local x2 = if tel then 800 else 548
		napis(wiersz, p.nazwa, tx, 4, x2 - tx - 10, wh * 0.52, if tel then 46 else 35, { nazwa = "Nazwa", obrys = 3, min = if tel then 36 else 20, z = z + 3 })
		napis(wiersz, string.upper(p.rzadkosc), tx + 2, wh * 0.5, x2 - tx - 10, wh * 0.46, if tel then 38 else 25,
			{ nazwa = "Rzadkosc", tresc = true, kolor = Color3.fromHex(Kit.Kolor[p.rzadkosc] or Kit.Kolor.common), z = z + 3 })
		local bok = if tel then 60 else 44
		local jest = ikonaStatystyki(wiersz, p.stat, x2 + bok / 2, wh / 2, bok, z + 3)
		napis(wiersz, p.premia, if jest then x2 + bok + 8 else x2, 0, pw - 52 - x2 - bok - (if tel then 170 else 120), wh, if tel then 46 else 32,
			{ nazwa = "Premia", obrys = 3, min = if tel then 36 else 18, z = z + 3 })
		napis(wiersz, tostring(p.szansa) .. "%", pw - 52 - 200, 0, 178, wh, if tel then 62 else 46,
			{ nazwa = "Szansa", kolor = if unikat then ZLOTY else nil, wyr = PRAWO, obrys = 4, z = z + 3 })
	end
	local sy = nagl + n * (wh + odst)
	napis(k, "Every egg is rolled on its own. x5 and x10 have the same odds.", 30, sy + 4, pw - 60, stopka * 0.42, if tel then 40 else 27,
		{ nazwa = "Uwaga1", tresc = true, kolor = GRANAT, wyr = SRODEK, z = z + 2 })
	napis(k, "The bonus works while the pet is by your side.", 30, sy + 4 + stopka * 0.42, pw - 60, stopka * 0.4, if tel then 38 else 24,
		{ nazwa = "Uwaga2", tresc = true, kolor = NIEB, wyr = SRODEK, z = z + 2 })
	local bx = if tel then 106 else 68
	local iks = new("ImageButton", { Name = "Zamknij", BackgroundTransparency = 1, AutoButtonColor = false, Image = Kit.X, ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = SR, Position = UDim2.fromOffset(pw - (if tel then 68 else 52), if tel then 60 else 46), Size = UDim2.fromOffset(bx, bx), ZIndex = z + 5 }, k)
	Rama.sprezyna(iks)
	local skala = new("UIScale", { Scale = 0.9 }, k)
	TS:Create(skala, TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()

	local zamkniete = false
	local function zamknij()
		if zamkniete then
			return
		end
		zamkniete = true
		zaslona:Destroy()
		k:Destroy()
		if przyZamknieciu then
			przyZamknieciu()
		end
	end
	zaslona.Activated:Connect(zamknij)
	iks.Activated:Connect(zamknij)
	return zamknij
end

------------------------------------------------------------------ set klasy
local katalog: { [string]: any } = {}
for _, p in ipairs(Katalog.przedmioty or {}) do
	katalog[p.id] = p
end
-- końcówka id przedmiotu setu -> slot (gdy katalog jeszcze go nie zna)
local SLOT_KONCOWKI = { bron = "Weapon", tarcza = "OffHand", helm = "Helmet", zbroja = "Chest", rekawice = "Gloves", pas = "Belt", buty = "Boots" }
local NAPIS_SLOTU = { Weapon = "WEAPON", OffHand = "SHIELD", Helmet = "HELMET", Chest = "CHEST", Gloves = "GLOVES", Belt = "BELT", Boots = "BOOTS" }
local STATYSTYKI = { "bron", "pancerz", "tarcza", "Strength", "Constitution", "Intelligence", "Dexterity", "Luck" }

local function slotPrzedmiotu(id: string): string
	local p = katalog[id]
	return if p and type(p.slot) == "string" then p.slot else SLOT_KONCOWKI[string.match(id, "([^_]+)$") or ""] or "Weapon"
end

-- napis pod kaflem części („HELMET”); używa go też pokaz po zakupie (OdslonaZakupu)
function M.napisSlotu(id: string): string
	local slot = slotPrzedmiotu(id)
	return NAPIS_SLOTU[slot] or string.upper(slot)
end

-- opis przedmiotu setu dla karty z ekwipunku (ten sam kształt co EkwipunekStan.definicja)
function M.definicjaCzesci(zestaw: any, id: string): any
	local p, slot = katalog[id], slotPrzedmiotu(id)
	local o = zestaw.oceny
	if type(o) == "table" and o[id] ~= nil then
		o = o[id]
	end
	local oceny: { [string]: string } = {}
	for _, s in STATYSTYKI do
		local v = if type(o) == "table" then o[s] else o
		oceny[s] = if type(v) == "string" then v else "F"
	end
	local staty = if type(zestaw.staty) == "table" then zestaw.staty[id] else nil
	-- bez liczb (ani w katalogu, ani w secie) karta pokazuje samą nazwę: slot broni dopisałby wiersz obrażeń z poziomu gracza
	return { name = if p then p.nazwa else zestaw.nazwa .. " " .. NAPIS_SLOTU[slot],
		slot = if p or type(staty) == "table" then slot else nil, rzadkosc = "Legendary",
		stopien = if p then p.stopien else nil, icon = IkonyPrzedmiotow[id] or "", bazaId = id, oceny = oceny,
		staty = if type(staty) == "table" then staty else nil,
		rozrzut = if type(zestaw.rozrzut) == "number" then zestaw.rozrzut else nil } -- rozrzut ciosu broni, np. 0.19
end

local function nazwaKlasy(id: string): string
	local c = if ClassData.byId then ClassData.byId(id) else nil
	return if c and type(c.name) == "string" then c.name else string.upper(id)
end

local wybranaKlasa: string? = nil -- zakładka wybrana przez gracza; nil = klasa gracza

function M.set(rodzic: Instance, x: number, y: number, w: number, K: any): number
	local tel = K.tel
	local klasaGracza = K.gracz:GetAttribute("Class")
	-- zakładki: najpierw klasa gracza, reszta w kolejności danych
	local sety = {}
	for _, s in ipairs(Dane.Sety) do
		table.insert(sety, if s.klasa == klasaGracza then 1 else #sety + 1, s)
	end
	if #sety == 0 then
		return 0
	end
	local hb = if tel then 526 else 452
	local bok, podpis = if tel then 194 else 174, if tel then 48 else 40
	local h = hb + 16 + bok * 1.02 + 6 + podpis + (if tel then 10 else 6)
	local k = karta(rodzic, "Karta_set", x, y, w, h)
	plytka(k, Kit.Okna.Sklep.Karta, { Name = "Plyta", Size = UDim2.fromScale(1, 1), ZIndex = 2 }, 34, 0.9)
	-- ten sam gruby obrys, co na banerze i karcie jajka, dookoła całej karty z przedmiotami
	local brzeg = new("Frame", { Name = "Obrys", BackgroundTransparency = 1, Position = UDim2.fromOffset(6, 6), Size = UDim2.new(1, -12, 1, -12),
		Active = false, ZIndex = 3 }, k)
	new("UICorner", { CornerRadius = UDim.new(0, ROG - 6) }, brzeg)
	new("UIStroke", { Color = INK, Thickness = 6, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, brzeg)

	-- banery wszystkich klas leżą pod kartą jako punkty 1 px: są już w pamięci, więc pierwsze kliknięcie zakładki nie
	-- pokazuje przez chwilę czarnego tła
	for _, s in ipairs(sety) do
		for _, o in { s.baner, s.banerPrawa } do
			new("ImageLabel", { Name = "ZapasBanera", BackgroundTransparency = 1, Image = o, ImageTransparency = 0.99, Position = UDim2.fromOffset(40, 40),
				Size = UDim2.fromOffset(1, 1), Active = false, ZIndex = 1 }, k)
		end
	end

	-- Karol 26.12.2026: setu innej klasy nie da się kupić (nic by nie dał) — zamiast ceny szary guzik „MAGE ONLY”
	local function guzikSetu(b: Instance, s: any, obca: boolean, gx: number, gy: number, gw: number, gh: number, pxCeny: number, pxKlasy: number)
		if not obca or K.gracz:GetAttribute(s.atrybut) == true then
			K.guzikCeny(b, s, gx, gy, gw, gh, pxCeny, "BUY", 7)
			return
		end
		local g = guzik(b, "Szara", nazwaKlasy(s.klasa) .. " ONLY", gx, gy, gw, gh, pxKlasy)
		g.Name = "InnaKlasa"
		g.Activated:Connect(function()
			K.powiedz(nazwaKlasy(s.klasa) .. "S ONLY!") -- krótko: dymek handlarza na telefonie mieści ok. 16 liter
		end)
	end

	local function rysuj()
		local stara = k:FindFirstChild("Tresc")
		if stara then
			stara:Destroy()
		end
		local s = sety[1]
		for _, inny in sety do
			if inny.klasa == wybranaKlasa then
				s = inny
			end
		end
		local t = new("Frame", { Name = "Tresc", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 3 }, nil)
		local b = karta(t, "Baner", 0, 0, w, hb)
		tlo(b, s.baner, s.banerPrawa, true, w, hb, 1500 / 452, 1)
		-- przyciemnienie od lewej pod napisy
		local cien = new("Frame", { Name = "Cien", BackgroundColor3 = Color3.fromRGB(24, 8, 44), BorderSizePixel = 0, Position = UDim2.fromOffset(2, 2),
			Size = UDim2.new(0.6, 0, 1, -4), ZIndex = 4 }, b)
		new("UICorner", { CornerRadius = UDim.new(0, ROG - 2) }, cien)
		new("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(0.55, 0.62),
			NumberSequenceKeypoint.new(1, 1) }) }, cien)
		rama(b)
		local zx, zw, zh = 34, if tel then 252 else 196, if tel then 104 else 64
		for i, inny in ipairs(sety) do
			local akt = inny == s
			local g = guzik(b, if akt then "Zolta" else "Granatowa", nazwaKlasy(inny.klasa), zx + (i - 1) * (zw + 12), if tel then 22 else 30, zw, zh,
				if tel then 46 else 32)
			g.Name = "Klasa_" .. inny.klasa
			g.Activated:Connect(function()
				if not akt then
					wybranaKlasa = inny.klasa
					rysuj()
				end
			end)
		end
		-- uwaga, gdy set jest dla innej klasy niż klasa gracza (kupiony nie da się założyć tym kotem)
		local obca = type(klasaGracza) == "string" and klasaGracza ~= s.klasa
		local uwaga = if obca then "Only a " .. nazwaKlasy(s.klasa) .. " can wear it"
			elseif type(s.silnyDo) == "number" then "Strong until Lv " .. s.silnyDo .. ", then forged gear wins" -- 2.01.2027: z potworów nie wypadają przedmioty
			else "Strong early, then forged gear wins" -- bez pola `silnyDo` w Dane.Sety (poziom z balansu setu) nie podajemy liczby
		local kolorUwagi = if obca then ZLOTY else nil
		if tel then
			napis(b, "LEGENDARY SET", 38, 140, 700, 48, 46, { nazwa = "Nad", kolor = ZLOTY, obrys = 3.5 })
			napis(b, s.nazwa, 36, 186, 650, 98, 96, { nazwa = "Nazwa", obrys = 6, min = 60 })
			napis(b, s.opis, 40, 288, 760, 50, 42, { nazwa = "Opis", tresc = true, obrys = 3, min = 36 })
			napis(b, uwaga, 40, 338, 800, 50, 42, { nazwa = "Uwaga", tresc = true, kolor = kolorUwagi, obrys = 3, min = 36 })
			guzikSetu(b, s, obca, 36, 398, 420, 108, 60, 46)
		else
			napis(b, "LEGENDARY SET", 38, 124, 700, 44, 36, { nazwa = "Nad", kolor = ZLOTY, obrys = 3 })
			napis(b, s.nazwa, 36, 160, 720, 96, 92, { nazwa = "Nazwa", obrys = 6 })
			napis(b, s.opis, 40, 256, 760, 38, 31, { nazwa = "Opis", tresc = true, obrys = 2.5 })
			napis(b, uwaga, 40, 294, 760, 38, 31, { nazwa = "Uwaga", tresc = true, kolor = kolorUwagi, obrys = 2.5 })
			guzikSetu(b, s, obca, 36, 342, 356, 88, 47, 40)
		end

		local n = #s.przedmioty
		local odst = math.min(30, (w - (if tel then 24 else 60) - n * bok) / math.max(1, n - 1))
		local px = (w - n * bok - (n - 1) * odst) / 2
		for _, id in ipairs(s.przedmioty) do
			local slot = slotPrzedmiotu(id)
			local kafel = ramka(t, "legendary", IkonyPrzedmiotow[id] or "", px, hb + 16, bok, 0.62, "ImageButton") -- 0.62: ikona mieści się w jasnym środku ramki (Paweł 24.12)
			kafel.Name = "Przedmiot_" .. id
			Rama.sprezyna(kafel)
			napis(t, NAPIS_SLOTU[slot] or string.upper(slot), px - odst / 2, hb + 16 + bok * 1.02 + 2, bok + odst, podpis, if tel then 40 else 28,
				{ nazwa = "Slot", wyr = SRODEK, obrys = 3, min = if tel then 34 else 18 })
			if Podpowiedz.podepnij then
				Podpowiedz.podepnij(kafel, function()
					return id, { definicja = M.definicjaCzesci(s, id) }
				end)
			end
			px += bok + odst
		end
		t.Parent = k
	end
	rysuj()
	return h
end

------------------------------------------------------------------ rasa premium (Demigod)
-- Rasę zmienia serwer: ReplicatedStorage/ChooseRace (src/server/ClassSelect) przyjmuje rasę premium tylko od gracza
-- z atrybutem karnetu, także gdy gracz ma już inną rasę. Okno czeka na atrybut Race, zamiast zgadywać wynik.
local function rasaKarnetu(idKarnetu: string): any
	for _, r in ipairs(RaceData.Races or {}) do
		if r.przepustka == idKarnetu then
			return r
		end
	end
	return nil
end

function M.demigod(rodzic: Instance, x: number, y: number, w: number, K: any): number
	local p = Dane.Rasy[1]
	if not p then
		return 0
	end
	local tel, gracz = K.tel, K.gracz :: Player
	local rasa = rasaKarnetu(p.id)
	local h = if tel then 540 else 440
	local k = karta(rodzic, "Karta_" .. p.id, x, y, w, h)
	tlo(k, p.baner, p.banerLewa, false, w, h, 1500 / 440, 0)
	rama(k)
	local tx = if tel then 776 else 760
	local tw = w - tx - 30
	local wToku = false

	local function rysuj()
		local stara = k:FindFirstChild("Tresc")
		if stara then
			stara:Destroy()
		end
		local t = new("Frame", { Name = "Tresc", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 6 }, nil)
		local ma = gracz:GetAttribute(p.atrybut) == true
		local gra = rasa ~= nil and gracz:GetAttribute("Race") == rasa.id
		local premia = if rasa and rasa.bonus and RaceData.opis then RaceData.opis(rasa) else ""
		local druga = if not ma then "Already have a race? Switch after you buy." elseif gra then "Your cat is a " .. p.nazwa .. " now."
			else "Tap USE to switch your race to " .. p.nazwa .. "."
		local y0 = if tel then 26 else 38
		napis(t, "PREMIUM RACE", tx + 2, y0, tw, 48, if tel then 46 else 36, { nazwa = "Nad", kolor = ZLOTY, obrys = 3 })
		napis(t, p.nazwa, tx, y0 + (if tel then 46 else 38), tw, 108, 104, { nazwa = "Nazwa", obrys = 6 })
		napis(t, premia, tx + 4, y0 + (if tel then 154 else 146), tw, 58, if tel then 56 else 48, { nazwa = "Premia", kolor = ZLOTY, obrys = 4 })
		local gy, gh, gw = if tel then 412 else 332, if tel then 106 else 88, if tel then 380 else 356
		if tel then
			napis(t, "Yours forever, on this account.\n" .. druga, tx + 4, 240, tw, 164, 42, { nazwa = "Opis", tresc = true, obrys = 3, zawin = true, min = 36 })
		else
			napis(t, "Yours forever, on this account.", tx + 4, 249, tw, 38, 31, { nazwa = "Opis", tresc = true, obrys = 2.5 })
			napis(t, druga, tx + 4, 287, tw, 38, 31, { nazwa = "Opis2", tresc = true, obrys = 2.5 })
		end
		if not ma then
			K.guzikCeny(t, p, tx, gy, gw, gh, if tel then 60 else 47, "BUY", 7)
		else
			if not gra then
				local uzyj = guzik(t, "Zolta", "USE", tx, gy, gw, gh, if tel then 64 else 52)
				uzyj.Name = "Use"
				uzyj.Activated:Connect(function()
					local zdalna = RS:FindFirstChild("ChooseRace")
					if wToku or not rasa or not (zdalna and zdalna:IsA("RemoteEvent")) then
						return
					end
					wToku = true
					zdalna:FireServer(rasa.id)
					task.delay(4, function()
						if wToku then -- serwer nie przyjął zmiany (atrybut Race się nie zmienił)
							wToku = false
							K.powiedz("HMM... TRY AGAIN IN A MOMENT")
						end
					end)
				end)
			end
			local ph = if tel then 80 else 66
			local ox = if gra then tx else tx + gw + 20
			local o = pigulka(t, "Granatowa", ox, gy + (gh - ph) / 2 - 2, if tel then 260 else 220, ph, 6)
			o.Name = "Owned"
			napis(o, if gra then "IN USE" else "OWNED", 12, 0, (if tel then 260 else 220) - 24, ph * 0.94, if tel then 46 else 34,
				{ nazwa = "Label", kolor = ZIELONY, wyr = SRODEK, obrys = 3, z = 8 })
		end
		t.Parent = k
	end
	rysuj()
	local polaczenia = {
		gracz:GetAttributeChangedSignal(p.atrybut):Connect(rysuj),
		gracz:GetAttributeChangedSignal("Race"):Connect(function()
			if wToku and rasa and gracz:GetAttribute("Race") == rasa.id then
				wToku = false
				K.powiedz("BEHOLD... A " .. p.nazwa .. "!")
			end
			rysuj()
		end),
	}
	k.Destroying:Connect(function()
		for _, c in polaczenia do
			c:Disconnect()
		end
	end)
	return h
end

return M
