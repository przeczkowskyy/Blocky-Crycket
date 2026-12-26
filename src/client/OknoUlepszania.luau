--[[
	OknoUlepszania — strona UPGRADE w oknie kuźni: ulepszanie OCEN statystyk wykutych egzemplarzy na kole (D-245,
	Paweł 7.12.2026). Wygląd Candy Sky według makiety 22 (9.12.2026), koło według makiety 23 i 23b (moduł KoloOcen).

	Układ: lewy panel YOUR ITEMS — egzemplarze gracza w ramkach rzadkości (wybrany w złotej obwódce); prawy panel —
	przedmiot na podeście, nazwa, „1. Pick a stat” (wiersze: plakietka oceny, ikona, skrót, wartość; wybrany na złotym
	wierszu z „teraz > po”), „2. Pick your goal” (oś ocen F–SSS z łączną szansą pod każdą oceną, NOW i GOAL nad osią),
	karta podsumowania (statystyka, ocena teraz → cel, liczba rolek i szansa), zielony UPGRADE z ceną w Rybkach i pasek
	z zasadą: każda rolka startuje od oceny startowej i kosztuje Rybki, pudło kończy próbę, przedmiot nigdy nie przepada.

	Wynik losuje SERWER kuźni (swiat/kuznia: „ulepszenie” → plany, „ulepsz” → przebieg rolek); okno tylko go odgrywa
	na kole (KoloOcen.pokaz) w warstwie scenki.

	AUTO (playtest #16a, Paweł 13.12.2026): niebieska pigułka obok UPGRADE powtarza próby do wybranego celu. Serwer
	przyjmuje „ulepsz” na JEDNĄ próbę (pudło kończy próbę bez zmian w przedmiocie), więc serię prowadzi klient. Okienko
	koła otwiera się raz na całą serię (Paweł 14.12: „koło nie znika, póki nie rolnie tego, co gracz chce”): po pudle
	koło woła auto.nastepna → kolejne „ulepsz” → żeton wraca na start i koło kręci dalej, w tempie AUTO_TEMPO. Limit
	serwera pilnuje KuzniaSerwer (odstęp 0,27 s między zapytaniami). Na okienku koła stoi czerwony STOP. Koniec: cel
	osiągnięty, za mało Rybek na pełną próbę (atrybut Gold < kosztMaks), odmowa serwera, STOP (bieżące kręcenie
	dokręca się do końca) albo zamknięte okno / strona FORGE. Materiałów ulepszenie dziś nie pobiera — gdy serwer
	zacznie je pobierać, ich brak zatrzyma AUTO jako odmowa serwera.

	M.zbuduj(ctx) → { odswiez = fn }
	ctx = { strona, Q = fn(x, y) → UDim2 (punkt makiety na stronie), scena, L, Dane, dostawca = fn, ekwipunek, podpowiedz,
	        say = fn, zajete = fn(bool?), widoczna = fn() → bool (okno otwarte i na stronie UPGRADE; opcjonalne),
	        bezMnoznika = bool (liczby bez mnożnika sprzętu z walki — biżuteria u maga, D-292; opcjonalne),
	        pusto = tekst pustej listy (opcjonalne, domyślnie „Forge items first”) }

	Karol 16.12 wieczór (D-292, „UI czasami się buguje — po przejściu z zakładki na zakładkę miga”): odświeżenie strony
	przebudowuje listę, wiersze statystyk i przedmiot na podeście TYLKO, gdy coś się zmieniło (podpis danych), a przedmiot
	„wyskakuje” (animacja POP) tylko przy wyborze innego przedmiotu — wcześniej każde wejście na UPGRADE kasowało
	i rysowało wszystko od nowa chwilę po przesunięciu strony.
]]
local TS = game:GetService("TweenService")
local RS = game:GetService("ReplicatedStorage")

local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
local KoloOcen = require(script.Parent:WaitForChild("KoloOcen")) :: any
local OknoTelefon = require(script.Parent:WaitForChild("OknoTelefon")) :: any -- Karol 18.12 (zadanie: Biżuteria na telefonie)

local M = {}

local SKROT = { bron = "DMG", pancerz = "ARM", tarcza = "BLOCK", Strength = "STR", Constitution = "CON", Intelligence = "INT",
	Dexterity = "DEX", Luck = "LUCK" }
local SRODEK = Vector2.new(0.5, 0.5)
local ZIELONY = Color3.fromRGB(98, 208, 110)
local NIEB = Rama.NIEB_TXT
local GRANAT = Rama.GRANAT
local CZERWONY_CENY = Color3.fromRGB(255, 90, 90)
local SZARY_GUZIK = Color3.fromRGB(175, 185, 195)
local AUTO_TEMPO = 1.6 -- koło w AUTO kręci się szybciej niż przy ręcznym UPGRADE

local Players = game:GetService("Players")
local function zloto(): number
	return tonumber(Players.LocalPlayer:GetAttribute("Gold")) or 0
end

local function rozm(w: number, h: number): UDim2
	return UDim2.fromOffset(w, h)
end

-- D-272: egzemplarz z kuźni daje w walce statystyki × mnożnik sprzętu — okno pokazuje te same liczby co karta
-- przedmiotu i walka (PodpowiedzPrzedmiotu.wWalce; Paweł, playtest #19)
local okPodp, Podpowiedz = pcall(function()
	return require(script.Parent:WaitForChild("PodpowiedzPrzedmiotu", 10)) :: any
end)

-- wartość statystyki do pokazania: blok w procentach, reszta skrótem liczby (D-252); bezMnoznika — biżuteria (D-292:
-- jej statystyki idą do walki bez mnożnika sprzętu)
local function wartosc(stat: string, v: any, bezMnoznika: boolean?): string
	if type(v) ~= "number" then
		return tostring(v or "")
	end
	if stat == "tarcza" then
		return tostring(math.floor(v * 100 + 0.5)) .. "%"
	end
	if not bezMnoznika and okPodp and Podpowiedz and Podpowiedz.wWalce then
		v = Podpowiedz.wWalce(stat, v)
	end
	if okPodp and Podpowiedz and Podpowiedz.tekstLiczby then
		return Podpowiedz.tekstLiczby(v, stat) -- Paweł 26.12: zaokrąglenie dokładnie jak na karcie przedmiotu
	end
	return Liczby.skrot(math.floor(v + 0.5))
end

local function procent(s: number): string
	local p = s * 100
	return string.format(if p >= 10 then "%.0f%%" elseif p >= 1 then "%.1f%%" else "%.2f%%", p)
end

function M.zbuduj(ctx: any): any
	local L, Dane, Q = ctx.L, ctx.Dane, ctx.Q
	local new = L.new
	local BEZ_MN = ctx.bezMnoznika == true
	local function wart(stat: string, v: any): string
		return wartosc(stat, v, BEZ_MN)
	end
	-- Karol 16.12 (D-292, zrzut „DMG 20 > 20”): ocena obrażeń broni nie zmienia liczby DMG, tylko mnoży cały cios
	-- (D-269, oceny.mnoznikCiosu) — okno pokazuje więc premię ciosu w procentach, żeby ulepszenie było widać
	-- mnożniki z planu serwera (plan.mnoznikCiosu), a do czasu, gdy serwer je poda — kopia oceny.mnoznikCiosu
	-- z swiat/kuznia/ustawienia.json (DaneKuzni); przy zmianie tam zmienić też tutaj
	local MC_KOPIA = { F = 1, D = 1.05, C = 1.1, B = 1.16, A = 1.23, S = 1.31, SS = 1.4, SSS = 1.5 }
	local planMnoznikow: () -> any
	local function premiaCiosu(stat: string, ocena: string?): number?
		if BEZ_MN or stat ~= "bron" or ocena == nil then
			return nil
		end
		local MC = (planMnoznikow and planMnoznikow()) or MC_KOPIA
		if MC[ocena] == nil then
			return nil
		end
		return MC[ocena] - 1
	end
	local function procentCiosu(p: number): string
		return "+" .. tostring(math.floor(p * 100 + 0.5)) .. "%"
	end
	-- Paweł 26.12 („broń ma 8k DMG, a w upgraderze 163”): wiersz DMG broni pokazuje pełny cios jak karta przedmiotu
	-- (poziom gracza + premia broni, × ocena, z rozrzutem broni), a nie samą premię; nil = nie broń albo biżuteria
	local function ciosBroni(stat: string, premia: any, ocena: string?, egz: any): string?
		local p = premiaCiosu(stat, ocena)
		if p == nil or type(premia) ~= "number" or type(egz) ~= "table" or egz.slot ~= "Weapon"
			or not (okPodp and Podpowiedz and Podpowiedz.tekstObrazen) then
			return nil
		end
		return Podpowiedz.tekstObrazen(premia, 1 + p, tonumber(egz.rozrzut))
	end
	local strona: GuiObject = ctx.strona
	local KZ = Kit.Kuznia
	-- Karol 18.12 (zadanie: Biżuteria na telefonie): układ telefonu włącza tylko strona, która woła uklad(true)
	-- (UPGRADE biżuterii u maga; od zadania „Kuźnia na telefonie” także UPGRADE kuźni — OknoKuzniClient.ukladTelefonu)
	local telUklad = false
	local Y_OS = 621 -- wysokość osi ocen (na telefonie niżej, pod wierszami statystyk)

	local function panelKuzni(x0: number, y0: number, x1: number, y1: number): GuiObject
		return Rama.plytka(strona, KZ.Panel, { Position = Q(x0, y0), Size = rozm(x1 - x0, y1 - y0), ZIndex = 3 }, 40, 0.7)
	end
	panelKuzni(196, 236, 696, 932)
	panelKuzni(716, 236, 1722, 932)

	------------------------------------------------------------ lewy panel: przedmioty gracza
	Rama.napis(strona, "YOUR ITEMS", { AnchorPoint = SRODEK, Position = Q(446, 272), Size = rozm(400, 46), ZIndex = 4 }, 40, 3.5)
	local lista = new("ScrollingFrame", { Name = "Lista", Position = Q(212, 310), Size = rozm(470, 606), BackgroundTransparency = 1, BorderSizePixel = 0,
		CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 6, ScrollBarImageColor3 = NIEB, ZIndex = 4 }, strona)
	local siatkaListy = new("UIGridLayout", { CellSize = rozm(102, 102), CellPadding = rozm(14, 14), SortOrder = Enum.SortOrder.LayoutOrder }, lista) -- Karol 18.12 (zadanie: Kuźnia na telefonie): referencja
	new("UIPadding", { PaddingLeft = UDim.new(0, 7), PaddingTop = UDim.new(0, 9), PaddingBottom = UDim.new(0, 9) }, lista)
	local pusto = Rama.tresc(strona, ctx.pusto or "Forge items first", { AnchorPoint = SRODEK, Position = Q(446, 560), Size = rozm(400, 34), TextColor3 = NIEB,
		Visible = false, ZIndex = 4 }, 28)

	------------------------------------------------------------ prawy panel: podest, nazwa, statystyki
	local poswiata = new("ImageLabel", { BackgroundTransparency = 1, Image = L.Icons.KuzniaPoswiata or "", ImageColor3 = Color3.fromRGB(150, 205, 255),
		ImageTransparency = 0.4, AnchorPoint = SRODEK, Position = Q(896, 350), Size = rozm(300, 300), ZIndex = 4 }, strona)
	TS:Create(poswiata, TweenInfo.new(1.6, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { ImageTransparency = 0.15 }):Play()
	-- podest mniejszy niż na makiecie, żeby nie wchodził na napis „2. Pick your goal” (glitch z podglądu 9.12)
	new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Podest[1], ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK, Position = Q(896, 436),
		Size = rozm(264, 138), ZIndex = 4 }, strona)
	local slot = new("Frame", { Name = "Slot", BackgroundTransparency = 1, AnchorPoint = SRODEK, Position = Q(896, 340), Size = rozm(150, 150), ZIndex = 5 }, strona)
	local slotHint = Rama.tresc(strona, "Pick an item", { AnchorPoint = SRODEK, Position = Q(896, 340), Size = rozm(260, 34), TextColor3 = NIEB, ZIndex = 6 }, 28)
	local nazwaLbl = Rama.napis(strona, "", { AnchorPoint = Vector2.new(0, 0.5), Position = Q(1090, 297), Size = rozm(410, 46),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 4 }, 46, 4)
	local krok1 = Rama.tresc(strona, "1. Pick a stat", { AnchorPoint = Vector2.new(1, 0.5), Position = Q(1686, 297), Size = rozm(180, 30),
		TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = NIEB, ZIndex = 4 }, 24)
	local statyBox = new("Frame", { Name = "Staty", BackgroundTransparency = 1, Position = Q(1088, 328), Size = rozm(598, 184), ZIndex = 4 }, strona)

	------------------------------------------------------------ cel: oś ocen F–SSS
	local krok2 = Rama.tresc(strona, "2. Pick your goal", { AnchorPoint = Vector2.new(0, 0.5), Position = Q(752, 529), Size = rozm(300, 30),
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = NIEB, ZIndex = 4 }, 24)
	local skad = Rama.tresc(strona, "", { AnchorPoint = Vector2.new(1, 0.5), Position = Q(1686, 529), Size = rozm(400, 28),
		TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = NIEB, ZIndex = 4 }, 22)
	local OCENY = KoloOcen.KOLEJNOSC
	local function xOceny(i: number): number
		-- oś węższa niż na makiecie: szeroka plakietka SSS nie dotyka prawej ramki panelu (Paweł 9.12)
		return 800 + (i - 1) * (836 / math.max(1, #OCENY - 1))
	end
	-- oś z grafik: pusty pasek, na nim złoty odsłaniany ramką przycinającą do wybranego celu
	local DL_OSI = xOceny(#OCENY) - xOceny(1)
	local pasekOsi = KoloOcen.pasek(strona, false, { AnchorPoint = Vector2.new(0, 0.5), Position = Q(xOceny(1), 621), Size = rozm(DL_OSI, 26), ZIndex = 4 })
	local osZlota = new("Frame", { BackgroundTransparency = 1, ClipsDescendants = true, AnchorPoint = Vector2.new(0, 0.5), Position = Q(xOceny(1), 621),
		Size = rozm(0, 26), ZIndex = 4 }, strona)
	KoloOcen.pasek(osZlota, true, { Size = rozm(DL_OSI, 26), ZIndex = 4 })
	-- niebieski pierścień z arkusza wokół wybranego celu, lekko pulsuje (Paweł 24.12: dawniej złoty)
	local ZP = KZ.Pierscien
	local wyroznienie = new("ImageLabel", { BackgroundTransparency = 1, Image = ZP[1], ImageColor3 = KoloOcen.NIEBIESKI, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = Q(xOceny(1), 621), Size = rozm(104, 104), Visible = false, ZIndex = 5 }, strona)
	TS:Create(new("UIScale", {}, wyroznienie), TweenInfo.new(0.8, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.08 }):Play()
	local stopnie: { any } = {}
	for i, o in ipairs(OCENY) do
		local b = new("TextButton", { Name = "Ocena" .. o, Text = "", AutoButtonColor = false, BackgroundTransparency = 1, AnchorPoint = SRODEK,
			Position = Q(xOceny(i), 621), Size = rozm(80, 80), ZIndex = 6 }, strona)
		local p = KoloOcen.plakietka(b, o, { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.82, 0.82), ZIndex = 6 })
		local pod = Rama.napis(strona, "", { AnchorPoint = SRODEK, Position = Q(xOceny(i), 686), Size = rozm(110, 28), ZIndex = 4 }, 24, 2.5)
		Rama.sprezyna(b)
		stopnie[i] = { b = b, p = p, pod = pod, o = o }
	end
	local function znacznik(tekst: string, kolor: Color3): GuiObject
		local z = L.pigulkaKolor(strona, tekst, kolor, { AnchorPoint = SRODEK, Position = Q(xOceny(1), 562), Size = rozm(74, 30), Visible = false, ZIndex = 6 }, 18)
		return z
	end
	local tagNow = znacznik("NOW", Color3.fromHex("2C84E2"))
	local tagGoal = znacznik("GOAL", Color3.fromHex("E89616"))

	------------------------------------------------------------ podsumowanie, UPGRADE, zasada
	-- karta wyższa niż na makiecie (108 zamiast 92): opis nie wchodzi na dolną krawędź ramki (glitch z podglądu 9.12)
	local karta = L.bialaKarta(strona, { Position = Q(752, 730), Size = rozm(468, 108), ZIndex = 4 })
	local RY = 36 -- wiersz statystyki w karcie
	local sumIkona = new("ImageLabel", { BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK, Position = UDim2.fromOffset(48, RY),
		Size = rozm(42, 42), ZIndex = 5 }, karta)
	local sumNazwa = Rama.napis(karta, "", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(76, RY), Size = rozm(92, 32),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, 30, 3)
	local sumTeraz = KoloOcen.plakietka(karta, "F", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(186, RY), Size = rozm(38, 38), ZIndex = 5 })
	local sumWart = Rama.napis(karta, "", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(214, RY), Size = rozm(92, 30),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, 28, 3)
	local sumCel = KoloOcen.plakietka(karta, "F", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(332, RY), Size = rozm(38, 38), ZIndex = 5 })
	local sumPotem = Rama.napis(karta, "", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(360, RY), Size = rozm(90, 32),
		TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = ZIELONY, ZIndex = 5 }, 30, 3)
	local sumOpis = Rama.tresc(karta, "", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(234, 76), Size = rozm(420, 24), ZIndex = 5 }, 21)
	local sumElem = { sumIkona, sumNazwa, sumTeraz, sumWart, sumCel, sumPotem }

	-- UPGRADE węższy niż na makiecie (304 zamiast 436), żeby obok zmieścił się AUTO (playtest #16a)
	local upBtn = L.zielonyGuzik(strona, "", { Name = "Upgrade", AnchorPoint = SRODEK, Position = Q(1382, 778), Size = rozm(304, 96), ZIndex = 4 }, 50)
	local upLbl = Rama.napis(upBtn, "UPGRADE", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(26, 46), Size = rozm(142, 50),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 6 }, 42, 4)
	-- bez wybranego przedmiotu nie ma ceny: sam napis na środku guzika, bez rybki
	local upSam = Rama.napis(upBtn, "UPGRADE", { Name = "BezCeny", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromScale(0.62, 0.52),
		Visible = false, ZIndex = 6 }, 42, 4)
	local cenaLbl = Rama.napis(upBtn, "", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromOffset(244, 48), Size = rozm(70, 40),
		TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 6 }, 36, 3)
	local upRybka = new("ImageLabel", { BackgroundTransparency = 1, Image = Kit.Menu.Rybka, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = UDim2.fromOffset(272, 48), Size = rozm(44, 44), ZIndex = 6 }, upBtn)
	-- AUTO: pigułka małych elementów Candy (CandyMale, Kit.Male.Pigulka) — niebieska AUTO, w trakcie czerwona STOP
	local autoBtn = Male.pigulka(strona, "Niebieska", { Name = "Auto", AnchorPoint = SRODEK, Position = Q(1613, 778), Size = rozm(142, 84), ZIndex = 4 },
		"ImageButton")
	local autoLbl = Rama.napis(autoBtn, "AUTO", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.fromScale(0.74, 0.56),
		ZIndex = 6 }, 38, 3.5)
	Rama.sprezyna(autoBtn)

	-- miętowa pigułka podpowiedzi z arkusza (KuzInfo)
	local zasada = Rama.plytka(strona, KZ.Info, { Position = Q(752, 846), Size = rozm(934, 48), ZIndex = 4 }, nil, 48 / KZ.Info[3])
	local zasadaLbl = Rama.tresc(zasada, "", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -48, 0, 26),
		TextColor3 = Color3.fromRGB(40, 120, 50), ZIndex = 5 }, 22)

	------------------------------------------------------------ stan strony
	local przedmioty: { any } = {}
	local wybrany: any = nil
	local plan: any = nil -- odpowiedź serwera „ulepszenie” dla wybranego przedmiotu
	planMnoznikow = function()
		return plan and type(plan.mnoznikCiosu) == "table" and plan.mnoznikCiosu or nil
	end
	local stat: string? = nil
	local cel: string? = nil
	-- trwające AUTO: { uid, stat, cel, prob = liczba prób, wydane = Rybki, stop = bool } albo nil
	local auto: any = nil
	-- podpisy tego, co dziś stoi na ekranie (D-292: bez migania — przebudowa tylko po zmianie)
	local podpisListy, podpisStatow, podpisSlotu = "", "", ""
	local function podpisPlanu(): string
		-- przedmiot i poziom gracza też zmieniają wiersz DMG (ciosBroni), więc należą do podpisu
		local t = { tostring(stat), tostring(cel), tostring(wybrany and wybrany.uid), tostring(game:GetService("Players").LocalPlayer:GetAttribute("Level")) }
		for _, x in ipairs(plan and plan.statystyki or {}) do
			local cele = {}
			for _, c in ipairs(x.cele or {}) do
				table.insert(cele, tostring(c.ocena) .. "=" .. tostring(c.potem))
			end
			table.insert(t, string.format("%s:%s:%s:%s", tostring(x.id), tostring(x.ocena), tostring(x.wartosc), table.concat(cele, ",")))
		end
		return table.concat(t, "|")
	end

	-- okno otwarte i na stronie UPGRADE (bez ctx.widoczna: ScreenGui włączony i strona na swoim miejscu)
	local function widoczna(): boolean
		if ctx.widoczna then
			return ctx.widoczna() == true
		end
		local sg = strona:FindFirstAncestorOfClass("ScreenGui")
		if sg and not sg.Enabled then
			return false
		end
		return math.abs(strona.Position.X.Scale) < 0.01
	end
	-- zmiana przedmiotu, statystyki albo celu w trakcie AUTO zatrzymuje je (bieżące koło dokręca się do końca)
	local function zatrzymajAuto()
		if auto then
			auto.stop = true
		end
	end

	local function planStatystyki(id: string?): any
		for _, s in ipairs(plan and plan.statystyki or {}) do
			if s.id == id then
				return s
			end
		end
		return nil
	end
	local function celPlanu(s: any, o: string?): any
		for _, c in ipairs(s and s.cele or {}) do
			if c.ocena == o then
				return c
			end
		end
		return nil
	end
	local function indeks(o: string?): number
		return table.find(OCENY, o or "") or 1
	end
	local function wyglad(id: string): any
		return ctx.podpowiedz and ctx.podpowiedz.wygladStatystyki(id)
	end
	local function ustawIkone(img: ImageLabel, id: string)
		local wy = wyglad(id)
		img.Image = wy and wy.obraz or ""
		img.ImageRectOffset = wy and wy.wycinek or Vector2.zero
		img.ImageRectSize = wy and wy.rozmiar or Vector2.zero
	end

	local rysujWybrany: () -> ()

	local function rysujStaty()
		local podpis = podpisPlanu()
		if podpis == podpisStatow then
			return
		end
		podpisStatow = podpis
		for _, c in ipairs(statyBox:GetChildren()) do
			if c:IsA("GuiObject") then
				c:Destroy()
			end
		end
		local lst = plan and plan.statystyki or {}
		local n = #lst
		local krok = math.min(62, 184 / math.max(1, n))
		local h = krok - 8
		-- Karol 18.12 (zadanie: Biżuteria na telefonie): na telefonie wiersze 104 px projektu (≥ 32 px ekranu), napisy 40 px
		local szer, xPl, xIk, xSk = 598, 36, 92, 124 -- Paweł 21.12: 616 → 598, wiersz nie dotyka prawej ramki panelu
		if telUklad then
			krok, h, szer, xPl, xIk, xSk = 106, 102, 628, 50, 130, 170
			-- Karol 18.12 (zadanie: Kuźnia na telefonie): więcej niż trzy statystyki — wiersze niższe, wszystkie w polu 330 px
			if n > 3 then
				krok = math.floor(318 / n)
				h = krok - 6
			end
		end
		-- Karol 18.12 (zadanie: Kuźnia na telefonie): napis zmniejsza się do 36 px, gdy się nie mieści (długie wartości
		-- broni „20  +5% > +10%”)
		local function naTel(l: TextLabel, w: number)
			if telUklad then
				OknoTelefon.napisStaly(l, 40, OknoTelefon.PX_MIN, { Size = rozm(w, 56) })
			end
		end
		for i, s in ipairs(lst) do
			local wyb = s.id == stat
			-- wybrany wiersz: niebieska ramka (pigułka paska zabarwiona), w środku biały wiersz (Paweł 24.12)
			local czesc = if wyb then KZ.PasekPusty else KZ.Wiersz
			local row = Rama.plytka(statyBox, czesc, { Name = s.id, AnchorPoint = SRODEK, Position = UDim2.fromOffset(szer / 2, (i - 1) * krok + h / 2), Size = rozm(szer, h), ZIndex = 4 },
				nil, h / czesc[3], "ImageButton")
			if wyb then
				row.ImageColor3 = KoloOcen.NIEBIESKI
				local brzeg = math.max(10, math.floor(h * 0.16))
				Rama.plytka(row, KZ.Wiersz, { Name = "Srodek", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = rozm(szer - 2 * brzeg, h - 2 * brzeg),
					ZIndex = 4 }, nil, (h - 2 * brzeg) / KZ.Wiersz[3])
			end
			-- na telefonie plakietka i ikona trochę mniejsze: między nimi zostaje odstęp (Paweł 24.12)
			local bokPl, bokIk = h * (if telUklad then 0.72 else 0.78), h * (if telUklad then 0.62 else 0.68)
			KoloOcen.plakietka(row, s.ocena, { AnchorPoint = SRODEK, Position = UDim2.fromOffset(xPl, h / 2), Size = rozm(bokPl, bokPl), ZIndex = 5 }, 2.5)
			local ik = new("ImageLabel", { BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK, Position = UDim2.fromOffset(xIk, h / 2),
				Size = rozm(bokIk, bokIk), ZIndex = 5 }, row)
			ustawIkone(ik, s.id)
			naTel(Rama.napis(row, SKROT[s.id] or string.upper(s.id), { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(xSk, h / 2), Size = rozm(200, h * 0.62),
				TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, 34, 3), 150)
			local c = if wyb then celPlanu(s, cel) else nil
			local tekst = wart(s.id, s.wartosc)
			local pTeraz = premiaCiosu(s.id, s.ocena)
			local ciosTeraz = ciosBroni(s.id, s.wartosc, s.ocena, wybrany)
			-- telefon: dwa przedziały obok siebie są za drobne — zostaje obecny, zysk w procentach stoi w podsumowaniu niżej
			local ciosPotem = if ciosTeraz and c and not telUklad then ciosBroni(s.id, c.potem, c.ocena, wybrany) else nil
			if ciosTeraz then
				tekst = ciosTeraz
			elseif pTeraz ~= nil then
				tekst ..= "  " .. procentCiosu(pTeraz)
			end
			local pPotem = c and premiaCiosu(s.id, c.ocena)
			if ciosPotem then
				tekst ..= "   >   " .. ciosPotem
			elseif ciosTeraz then
				if #(s.cele or {}) == 0 then
					tekst ..= "  MAX"
				end
			elseif c and pPotem ~= nil then
				tekst ..= " > " .. procentCiosu(pPotem)
			elseif c then
				tekst ..= " > " .. wart(s.id, c.potem)
			elseif #(s.cele or {}) == 0 then
				tekst ..= "  MAX"
			end
			naTel(Rama.napis(row, tekst, { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromOffset(szer - 24, h / 2), Size = rozm(if ciosTeraz then 366 else 260, h * 0.64),
				TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = if c and not (ciosTeraz and telUklad) then ZIELONY else Color3.new(1, 1, 1), ZIndex = 5 }, 36, if ciosPotem then 2 else 3), 340) -- Karol 18.12 (zadanie: Kuźnia na telefonie): 330 → 370
			Rama.sprezyna(row, 0.012) -- Paweł 25.12: wiersz rośnie od środka i lekko; przy 5% w prawo wychodził za ramkę panelu
			row.Activated:Connect(function()
				if ctx.zajete() then
					return
				end
				if #(s.cele or {}) == 0 then
					return ctx.say("This stat is at the top grade")
				end
				zatrzymajAuto()
				stat = s.id
				local pierwszy = s.cele[1]
				cel = pierwszy and pierwszy.ocena or nil
				L.sound("tick", 0.3, 1.1)
				rysujWybrany()
			end)
		end
	end

	local function rysujOs()
		local s = planStatystyki(stat)
		local iOb = indeks(s and s.ocena)
		local iCel = if cel then indeks(cel) else nil
		local iStart = if plan and plan.start and plan.start ~= "obecna" then indeks(plan.start) else iOb
		for i, st in ipairs(stopnie) do
			local c = celPlanu(s, st.o)
			local swiec = s ~= nil and (i <= (iCel or iOb))
			KoloOcen.przygas(st.p, not swiec)
			local zObrysem = true
			if s and i == iStart and iStart < iOb then
				st.pod.Text, st.pod.TextColor3, st.pod.FontFace = "start", NIEB, Rama.FREDOKA
				zObrysem = false
			elseif c then
				st.pod.Text, st.pod.TextColor3, st.pod.FontFace = procent(c.szansa), Color3.new(1, 1, 1), Rama.LG
			elseif telUklad and s and i == iOb then
				-- Karol 18.12 (zadanie: Biżuteria na telefonie): na telefonie bez pigułek NOW / GOAL nad osią — obecna ocena
				-- ma podpis NOW pod sobą, cel pokazuje złoty pierścień
				st.pod.Text, st.pod.TextColor3, st.pod.FontFace = "NOW", Color3.fromHex("8CC8FF"), Rama.LG
			else
				st.pod.Text = ""
			end
			local obrys = st.pod:FindFirstChildOfClass("UIStroke")
			if obrys then
				obrys.Enabled = zObrysem
			end
		end
		osZlota.Size = rozm(if s then xOceny(iCel or iOb) - xOceny(1) + 10 else 0, 26)
		tagNow.Visible = s ~= nil and not telUklad
		tagNow.Position = Q(xOceny(iOb), 562)
		tagGoal.Visible = iCel ~= nil and not telUklad
		wyroznienie.Visible = iCel ~= nil
		if iCel then
			tagGoal.Position = Q(xOceny(iCel), 562)
			wyroznienie.Position = Q(xOceny(iCel), Y_OS)
		end
		skad.Text = if s and plan then (if plan.start == "obecna" then "total chance from your grade" else "total chance from " .. tostring(plan.start or "F")) else ""
	end

	local function rysujPodsumowanie()
		local s = planStatystyki(stat)
		local c = celPlanu(s, cel)
		for _, e in ipairs(sumElem) do
			e.Visible = c ~= nil
		end
		krok1.Visible = plan ~= nil and not telUklad -- Karol 18.12: na telefonie bez kroków „1.” i „2.” (brak miejsca)
		krok2.Visible = plan ~= nil and not telUklad
		local koszt = plan and plan.kosztRolki or 0
		if c and s then
			ustawIkone(sumIkona, s.id)
			sumNazwa.Text = SKROT[s.id] or string.upper(s.id)
			KoloOcen.ustaw(sumTeraz, s.ocena)
			local pT, pP = premiaCiosu(s.id, s.ocena), premiaCiosu(s.id, c.ocena)
			sumWart.Text = (if pT ~= nil then procentCiosu(pT) else wart(s.id, s.wartosc)) .. "  >"
			KoloOcen.ustaw(sumCel, c.ocena)
			sumPotem.Text = if pP ~= nil then procentCiosu(pP) else wart(s.id, c.potem)
			sumOpis.Text = string.format(if telUklad then "%d roll%s  -  %s to reach %s" else "%d roll%s in a row  -  %s to reach %s", c.rolek,
				if c.rolek == 1 then "" else "s", procent(c.szansa), c.ocena)
			sumOpis.TextColor3 = GRANAT
			cenaLbl.Text = Liczby.skrot(c.kosztMaks)
			-- za mało Rybek na wszystkie rolki — cena czerwona, jak na FORGE i ENCHANT (playtest #31, Paweł 14.12.2026)
			cenaLbl.TextColor3 = if zloto() < c.kosztMaks then CZERWONY_CENY else Color3.new(1, 1, 1)
		else
			sumOpis.Text = if wybrany then (if plan then "Pick a stat and a goal" else "The forge server is needed") else "Pick an item on the left"
			sumOpis.TextColor3 = NIEB
			cenaLbl.Text = ""
		end
		local maCene = cenaLbl.Text ~= ""
		upSam.Visible, upLbl.Visible, upRybka.Visible = not maCene, maCene, maCene
		if auto then
			-- między próbami AUTO karta mówi, która to próba i ile Rybek już poszło
			sumOpis.Text = if telUklad then string.format("AUTO to %s  -  try %d", tostring(auto.cel), auto.prob) -- Karol 18.12: krócej na telefonie
				else string.format("AUTO to %s  -  try %d  -  %s fish spent", tostring(auto.cel), auto.prob, Liczby.skrot(auto.wydane))
			sumOpis.TextColor3 = GRANAT
		end
		local gotowe = c ~= nil
		upBtn.ImageColor3 = if gotowe and not auto then Color3.new(1, 1, 1) else SZARY_GUZIK
		upLbl.TextColor3 = if gotowe and not auto then Color3.new(1, 1, 1) else Color3.fromRGB(225, 228, 232)
		-- AUTO / STOP (po wciśnięciu STOP szary, aż bieżąca próba się skończy)
		Male.ustawKolor(autoBtn, if auto then "Czerwona" else "Niebieska")
		autoLbl.Text = if auto then "STOP" else "AUTO"
		autoBtn.ImageColor3 = if (auto and not auto.stop) or (not auto and gotowe) then Color3.new(1, 1, 1) else SZARY_GUZIK
		autoLbl.TextColor3 = if (auto and not auto.stop) or (not auto and gotowe) then Color3.new(1, 1, 1) else Color3.fromRGB(225, 228, 232)
		local start = if plan and plan.start and plan.start ~= "obecna" then tostring(plan.start) else "your grade"
		zasadaLbl.Text = if telUklad then "A miss ends the try  -  your item is never lost" -- Karol 18.12: krócej na telefonie (cena jest na guziku)
			elseif plan and koszt > 0
			then string.format("Each roll starts at %s and costs %s fish  -  a miss ends the try  -  your item is never lost", start,
				Liczby.skrot(koszt))
			else "Each roll costs fish  -  a miss ends the try  -  your item is never lost"
	end

	rysujWybrany = function()
		-- przedmiot na podeście: nowy kafel tylko przy innym przedmiocie (rzadkość albo ikona mogła się zmienić),
		-- POP tylko przy wyborze innego uid (D-292)
		local podpis = if wybrany then string.format("%s|%s|%s", tostring(wybrany.uid), tostring(wybrany.rzadkosc), tostring(wybrany.ikona)) else ""
		if podpis ~= podpisSlotu then
			local innyUid = (wybrany and wybrany.uid or "") ~= (string.split(podpisSlotu, "|")[1] or "")
			podpisSlotu = podpis
			for _, c in ipairs(slot:GetChildren()) do
				if c:IsA("GuiObject") then
					c:Destroy()
				end
			end
			if wybrany then
				local f = L.ramkaPrzedmiotu(slot, wybrany.rzadkosc, Color3.new(), wybrany.ikona, { Size = UDim2.fromScale(1, 1), ZIndex = 6 })
				if innyUid then
					local sc = new("UIScale", { Scale = 0.6 }, f)
					TS:Create(sc, L.POP, { Scale = 1 }):Play()
				end
			end
		end
		slotHint.Visible = wybrany == nil
		nazwaLbl.Text = if wybrany then string.upper(wybrany.nazwa or "?") else ""
		local rz = wybrany and Dane.RzadkoscPoId[wybrany.rzadkosc]
		nazwaLbl.TextColor3 = if rz then rz.kolor:Lerp(Color3.new(1, 1, 1), 0.15) else Color3.new(1, 1, 1)
		rysujStaty()
		rysujOs()
		rysujPodsumowanie()
	end

	local function wczytajPlan()
		plan = nil
		local D = ctx.dostawca()
		if not wybrany or not D.ulepszenie then
			return
		end
		local w = D.ulepszenie(wybrany.uid)
		if not w.ok then
			ctx.say(w.tekst or "Cannot load upgrade")
			return
		end
		plan = w
		if w.przedmiot then
			wybrany = w.przedmiot
		end
		-- statystyka i cel zostają, jeśli dalej są możliwe; inaczej pierwsza statystyka z celem i najbliższy cel
		local s = planStatystyki(stat)
		if not s or #(s.cele or {}) == 0 then
			stat, s = nil, nil
			for _, x in ipairs(w.statystyki or {}) do
				if #(x.cele or {}) > 0 then
					stat, s = x.id, x
					break
				end
			end
		end
		if not celPlanu(s, cel) then
			cel = s and s.cele[1] and s.cele[1].ocena or nil
		end
	end

	local function rysujListe()
		local czesci = { if wybrany then tostring(wybrany.uid) else "" }
		for _, p in ipairs(przedmioty) do
			table.insert(czesci, string.format("%s:%s:%s", tostring(p.uid), tostring(p.rzadkosc), tostring(p.ikona)))
		end
		local podpis = table.concat(czesci, "|")
		if podpis == podpisListy then
			return
		end
		podpisListy = podpis
		for _, c in ipairs(lista:GetChildren()) do
			if c:IsA("GuiObject") then
				c:Destroy()
			end
		end
		pusto.Visible = #przedmioty == 0
		for i, p in ipairs(przedmioty) do
			local b = new("TextButton", { Text = "", AutoButtonColor = false, BackgroundTransparency = 1, LayoutOrder = i, ZIndex = 5 }, lista)
			L.ramkaPrzedmiotu(b, p.rzadkosc, Color3.new(), p.ikona, { Size = UDim2.fromScale(1, 1), ZIndex = 5 })
			if wybrany and p.uid == wybrany.uid then
				-- złota ramka wyboru z arkusza (KuzZaznaczenie), trochę większa od kafla
				new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Zaznaczenie[1], ScaleType = Enum.ScaleType.Stretch, AnchorPoint = SRODEK,
					Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, 12, 1, 12), ZIndex = 8 }, b)
			end
			Rama.sprezyna(b)
			b.Activated:Connect(function()
				if ctx.zajete() then
					return
				end
				zatrzymajAuto()
				wybrany = p
				L.sound("tick", 0.3, 1.2)
				wczytajPlan()
				rysujListe()
				rysujWybrany()
			end)
		end
	end

	local function odswiez()
		local D = ctx.dostawca()
		local st = D.stan()
		przedmioty = st.przedmioty or {}
		-- wybrany mógł się zmienić (ulepszony) — szukamy go po uid
		if wybrany then
			local nowy = nil
			for _, p in ipairs(przedmioty) do
				if p.uid == wybrany.uid then
					nowy = p
				end
			end
			wybrany = nowy
		end
		wczytajPlan()
		rysujListe()
		rysujWybrany()
	end

	for _, st in ipairs(stopnie) do
		st.b.Activated:Connect(function()
			if ctx.zajete() then
				return
			end
			local s = planStatystyki(stat)
			if not s then
				return
			end
			if not celPlanu(s, st.o) then
				return ctx.say(if indeks(st.o) <= indeks(s.ocena) then "Pick a grade above the current one" else "Not available")
			end
			zatrzymajAuto()
			cel = st.o
			L.sound("tick", 0.3, 0.9 + indeks(st.o) * 0.06)
			rysujWybrany()
		end)
	end

	------------------------------------------------------------ UPGRADE → serwer losuje, koło odgrywa
	-- liczba statystyki tak, jak liczy ją walka (D-272: × mnożnik sprzętu; blok tarczy bez zmian) — koło pokazuje
	-- te same liczby co karta i lista statystyk
	local function wWalce(id: string, v: any): any
		if BEZ_MN or type(v) ~= "number" or id == "tarcza" or not (okPodp and Podpowiedz and Podpowiedz.wWalce) then
			return v
		end
		return Podpowiedz.wWalce(id, v)
	end
	-- dane dla KoloOcen.pokaz z odpowiedzi serwera „ulepsz” (w) dla statystyki s i celu c
	local function daneKola(s: any, c: any, w: any, autoDane: any?): any
		-- wartość statystyki przy każdej ocenie, do której koło dojdzie (z planów celów)
		local wartosci = {}
		-- broń: koło pokazuje premię ciosu w procentach (D-292, jak wiersz statystyki)
		local cios = premiaCiosu(s.id, c.ocena) ~= nil
		for _, x in ipairs(s.cele or {}) do
			wartosci[x.ocena] = if cios then premiaCiosu(s.id, x.ocena) else wWalce(s.id, x.potem)
		end
		local wy = wyglad(s.id)
		return {
			przebieg = w.przebieg or {},
			cel = c.ocena,
			obecna = w.obecna or s.ocena,
			sukces = w.sukces == true,
			nazwa = SKROT[s.id] or s.id,
			skrot = SKROT[s.id] or s.id,
			kolor = if wy then Color3.fromHex(wy.hex) else nil,
			ikonaStat = wy,
			teraz = if cios then premiaCiosu(s.id, w.obecna or s.ocena) else wWalce(s.id, w.teraz or s.wartosc),
			potem = if cios then premiaCiosu(s.id, c.ocena) else wWalce(s.id, w.potem or c.potem),
			wartosci = wartosci,
			procent = s.id == "tarcza" or cios,
			kosztRolki = w.kosztRolki or (plan and plan.kosztRolki),
			ikony = { KuzniaPoswiata = L.Icons.KuzniaPoswiata, KuzniaRozblysk = L.Icons.KuzniaRozblysk, Rybka = Kit.Menu.Rybka },
			tempo = if autoDane then AUTO_TEMPO else nil,
			auto = autoDane,
		}
	end

	-- Ręczne UPGRADE: „ulepsz” na serwerze, koło odgrywa przebieg, okno się odświeża.
	-- Wstrzymuje wątek do końca animacji i odświeżenia. → odpowiedź serwera albo nil i tekst odmowy.
	local function proba(uid: string, s: any, c: any): (any?, string?)
		local D = ctx.dostawca()
		if not D.ulepsz then
			return nil, "Upgrading needs the forge server"
		end
		ctx.zajete(true)
		local w = D.ulepsz(uid, s.id, c.ocena)
		if not w.ok then
			ctx.zajete(false)
			return nil, w.tekst or "Cannot upgrade"
		end
		local ok, blad = pcall(KoloOcen.pokaz, ctx.scena, daneKola(s, c, w, nil))
		if not ok then
			warn("[OknoUlepszania] " .. tostring(blad))
		end
		-- serwer już zapisał wynik — egzemplarz trafia do EQ także wtedy, gdy animacja się wywróciła
		if w.sukces and w.przedmiot and ctx.ekwipunek then
			ctx.ekwipunek.zKuzni(w.przedmiot)
		end
		ctx.zajete(false)
		odswiez()
		return w, nil
	end

	upBtn.Activated:Connect(function()
		if ctx.zajete() or not wybrany or auto then
			return
		end
		local s = planStatystyki(stat)
		local c = celPlanu(s, cel)
		if not s or not c then
			return
		end
		local uid = wybrany.uid
		task.spawn(function()
			local _, tekst = proba(uid, s, c)
			if tekst then
				ctx.say(tekst)
			end
		end)
	end)

	------------------------------------------------------------ AUTO: próby do wybranego celu (playtest #16a)
	-- Paweł 14.12.2026: „koło nie znika, póki nie rolnie tego, co gracz chce, ewentualnie przycisk STOP”. Okienko koła
	-- otwiera się raz na całą serię: po pudle koło samo prosi o następną próbę (auto.nastepna), żeton wraca na start
	-- i kręci dalej. Koniec: cel osiągnięty, STOP (bieżące kręcenie dokręca się do końca), za mało Rybek na pełną próbę,
	-- odmowa serwera albo zamknięte okno.
	local function autoPetla(a: any)
		local koniec: string? = nil
		local s = planStatystyki(a.stat)
		local c = celPlanu(s, a.cel)
		local D = ctx.dostawca()
		local function ile(n: number): string
			return string.format("%d tr%s  -  %s fish", n, if n == 1 then "y" else "ies", Liczby.skrot(a.wydane))
		end
		-- jedna próba na serwerze; nil, gdy seria ma się skończyć (powód w `koniec`)
		local function zapytaj(): any?
			if a.stop then
				koniec = "AUTO stopped after " .. ile(a.prob)
				return nil
			end
			if not widoczna() then
				return nil -- okno zamknięte albo strona FORGE: bez komunikatu
			end
			if zloto() < c.kosztMaks then
				koniec = string.format("AUTO stopped: not enough fish (a try needs %s)", Liczby.skrot(c.kosztMaks))
				return nil
			end
			local w = D.ulepsz(a.uid, s.id, c.ocena)
			if not w.ok then
				koniec = w.tekst or "AUTO stopped"
				return nil
			end
			a.prob += 1
			a.wydane += tonumber(w.koszt) or 0
			if w.sukces then
				-- serwer już zapisał wynik — egzemplarz trafia do EQ od razu
				if w.przedmiot and ctx.ekwipunek then
					ctx.ekwipunek.zKuzni(w.przedmiot)
				end
				koniec = string.format("Grade %s after %s", tostring(a.cel), ile(a.prob))
			end
			return w
		end
		ctx.zajete(true)
		if s and c and D.ulepsz then
			local w = zapytaj()
			if w then
				local ok, blad = pcall(KoloOcen.pokaz, ctx.scena, daneKola(s, c, w, {
					proba = a.prob,
					stop = function()
						a.stop = true
					end,
					nastepna = function(): any?
						local w2 = zapytaj()
						return if w2 then { przebieg = w2.przebieg or {}, proba = a.prob } else nil
					end,
				}))
				if not ok then
					warn("[OknoUlepszania] " .. tostring(blad))
				end
			end
		else
			koniec = "AUTO stopped"
		end
		ctx.zajete(false)
		auto = nil
		odswiez()
		rysujPodsumowanie()
		if koniec then
			ctx.say(koniec)
		end
	end

	autoBtn.Activated:Connect(function()
		if auto then
			-- STOP między próbami (w trakcie próby okno zasłania koło — tam jest jego własny STOP)
			if not auto.stop then
				auto.stop = true
				L.sound("tick", 0.3, 0.8)
				rysujPodsumowanie()
			end
			return
		end
		if ctx.zajete() or not wybrany then
			return
		end
		local s = planStatystyki(stat)
		local c = celPlanu(s, cel)
		if not s or not c then
			return
		end
		if not ctx.dostawca().ulepsz then
			return ctx.say("Upgrading needs the forge server")
		end
		if zloto() < c.kosztMaks then
			return ctx.say(string.format("Not enough fish (a try needs %s)", Liczby.skrot(c.kosztMaks)))
		end
		local a = { uid = wybrany.uid, stat = s.id, cel = c.ocena, prob = 0, wydane = 0, stop = false }
		auto = a
		L.sound("tick", 0.3, 1.3)
		rysujPodsumowanie()
		task.spawn(autoPetla, a)
	end)

	------------------------------------------------------------ Karol 18.12 (zadanie: Biżuteria na telefonie): układ na telefon
	-- Tylko na żądanie strony (uklad(true) woła UPGRADE biżuterii u maga). Okno maleje na telefonie ok. 0,32, więc
	-- napisy ≥ 36 px projektu (≥ 11 px ekranu), przyciski ≥ 104 px (≥ 32 px). Nazwa na całą szerokość prawej części,
	-- wiersze statystyk po 104 px (bez napisu „1. Pick a stat”), oś ocen niżej z guzikami ocen 104 px i NOW pod obecną
	-- oceną (bez pigułek NOW / GOAL i „2. Pick your goal”), karta podsumowania, UPGRADE i AUTO w jednym rzędzie po 104 px,
	-- krótsza zasada w jednej linii. Na komputerze i w kuźni bez zmian (OknoTelefon przywraca pierwotne wartości).
	local T = OknoTelefon.nowy()
	local PX, MIN = OknoTelefon.PX, OknoTelefon.PX_MIN
	local function uklad(tel: boolean)
		if tel == telUklad then
			return
		end
		telUklad = tel
		T:przywroc()
		Y_OS = if tel then 676 else 621
		if tel then
			T.aktywny = true
			T:ustaw(lista, { ScrollBarThickness = 14 })
			-- Karol 18.12 (zadanie: Kuźnia na telefonie): kafle przedmiotów 108 px (102 px dawało 31,9 px ekranu)
			T:ustaw(siatkaListy, { CellSize = rozm(108, 108), CellPadding = rozm(9, 12) })
			T:napis(pusto, PX, MIN, { Size = rozm(440, 90), TextWrapped = true })
			T:napis(slotHint, 40, MIN, { Size = rozm(280, 50) })
			T:napis(nazwaLbl, 44, MIN, { Position = Q(1060, 283), Size = rozm(626, 46) })
			T:ustaw(skad, { Visible = false })
			T:ustaw(statyBox, { Position = Q(1058, 308), Size = rozm(628, 318) })
			T:ustaw(pasekOsi, { Position = Q(xOceny(1), Y_OS) })
			T:ustaw(osZlota, { Position = Q(xOceny(1), Y_OS) })
			T:ustaw(wyroznienie, { Size = rozm(106, 106) })
			for i, st in ipairs(stopnie) do
				T:ustaw(st.b, { Position = Q(xOceny(i), Y_OS), Size = rozm(104, 104) })
				T:napis(st.pod, PX, MIN, { Position = Q(xOceny(i), 747), Size = rozm(116, 38) })
			end
			-- karta podsumowania: jeden wiersz statystyki i opis pod nim
			T:ustaw(karta, { Position = Q(752, 767), Size = rozm(464, 100) })
			T:ustaw(sumIkona, { Position = UDim2.fromOffset(40, 32), Size = rozm(40, 40) })
			T:napis(sumNazwa, 36, MIN, { Position = UDim2.fromOffset(66, 32), Size = rozm(88, 46) })
			T:ustaw(sumTeraz, { Position = UDim2.fromOffset(176, 32), Size = rozm(42, 42) })
			T:napis(sumWart, 36, MIN, { Position = UDim2.fromOffset(202, 32), Size = rozm(106, 46) })
			T:ustaw(sumCel, { Position = UDim2.fromOffset(326, 32), Size = rozm(42, 42) })
			T:napis(sumPotem, 36, MIN, { Position = UDim2.fromOffset(352, 32), Size = rozm(104, 46) })
			T:napis(sumOpis, PX, MIN, { Position = UDim2.fromOffset(232, 74), Size = rozm(440, 40) })
			-- UPGRADE z ceną i AUTO
			T:ustaw(upBtn, { Position = Q(1376, 816), Size = rozm(300, 105) })
			T:napis(upLbl, 38, MIN, { Position = UDim2.fromOffset(18, 52), Size = rozm(160, 58) })
			T:napis(cenaLbl, PX, MIN, { Position = UDim2.fromOffset(252, 52), Size = rozm(82, 50) })
			T:ustaw(upRybka, { Position = UDim2.fromOffset(276, 52), Size = rozm(40, 40) })
			T:ustaw(autoBtn, { Position = Q(1610, 816), Size = rozm(152, 105) })
			T:napis(autoLbl, 40, MIN, { Size = rozm(130, 58) })
			T:ustaw(zasada, { Position = Q(752, 869), Size = rozm(934, 40), SliceScale = 40 / KZ.Info[3] })
			T:napis(zasadaLbl, PX, MIN, { Size = rozm(894, 40) })
		end
		podpisStatow = "" -- wiersze statystyk w rozmiarze układu
		rysujWybrany()
	end

	return { odswiez = odswiez, uklad = uklad }
end

return M
