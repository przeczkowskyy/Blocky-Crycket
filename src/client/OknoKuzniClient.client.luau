--[[
	OknoKuzniClient — okno kuźni: strona FORGE (wykuwanie ze składników) i UPGRADE (oceny statystyk na kole, D-245).
	Wygląd Candy Sky według makiet 21–22 (9.12.2026): rama CandyRama, części Shared.CandyKit.Kuznia
	(tools/kuznia_enchanter_candy_czesci.py), zakładki FORGE / UPGRADE na płycie okna, trzy panele.

	- Lewy panel: WEAPONS / ARMOR (ARMOR otwiera menu kołowe z rodzajami zbroi) i katalog rodzaju — zdobyte w ramce
	  najlepszej wykutej rzadkości, niezdobyte jako kontur pod „?”; pod spodem „Found x / y”.
	- Środek: sylwetka tego, co się kuje, cztery gniazda na składniki (stos do 16 sztuk, razem 4–16), podgląd „LIKELY:”
	  (D-283, Karol 15.12: najlepszy składnik wskazuje przedmiot w puli krainy, więcej sztuk = szansa na następny; liczy
	  serwer), STAŁE szanse rzadkości z procentem Unique (przedmiot Unique to niespodzianka „???”), licznik, zielony FORGE
	  z ceną w Rybkach (od 14.12) i niebieski „?” z prawdziwymi szansami.
	- Prawy panel LOOT: składniki gracza (pozycja w krainie I–V w kolorze krainy, xN); kliknięcie wrzuca sztukę, kliknięcie
	  gniazda ją oddaje.
	- FORGE: okno znika, gra scenka kowala, bęben z rzadkościami, mocniejsza animacja przy Epic i wyżej, karta wyniku.
	Dane z serwera kuźni (swiat/kuznia, KuzniaSerwer), a gdy go nie ma — z atrapy. Otwieranie: HUD „Forge”, E przy
	kowalu, w Studio klawisz K. Zamykanie: X, Esc, kliknięcie tła (nie w trakcie kucia).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local TS = game:GetService("TweenService")
local RunService = game:GetService("RunService")

local L = require(script.Parent:WaitForChild("OknaLosowania"))
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local Dane = require(Shared:WaitForChild("KuzniaDane"))
-- dostawca danych: PRAWDZIWY serwer kuźni (swiat/kuznia, ReplicatedStorage/Kuznia), a gdy go nie ma — atrapa
local Atrapa = require(script.Parent:WaitForChild("KuzniaAtrapa"))
local Serwer = require(script.Parent:WaitForChild("KuzniaSerwer")) :: any
local Dostawca: any = if Serwer.dostepny() then Serwer else Atrapa
local Menu = require(script.Parent:WaitForChild("MenuKolowe"))
-- ekwipunek gracza: wykuty przedmiot trafia do plecaka (Paweł 1.12)
local okStan, Ekwipunek = pcall(function()
	return require(script.Parent:WaitForChild("EkwipunekStan", 10)) :: any
end)
if not okStan or type(Ekwipunek) ~= "table" or not Ekwipunek.zKuzni then
	Ekwipunek = nil
end
-- kolory i ikony statystyk z podpowiedzi przedmiotu (karta wyniku pokazuje statystyki tak samo)
local okPodp, Podpowiedz = pcall(function()
	return require(script.Parent:WaitForChild("PodpowiedzPrzedmiotu", 10)) :: any
end)
if not okPodp or type(Podpowiedz) ~= "table" or not Podpowiedz.wygladStatystyki then
	Podpowiedz = nil
end
local Icons, new = L.Icons, L.new
local KZ = Kit.Kuznia
local NIEB = Rama.NIEB_TXT
local ZIELONY_TXT = Color3.fromRGB(140, 240, 110)

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("OknoKuzni")

------------------------------------------------------------ stan okna
local rodzaj = "Weapon"
local zakladka = "Weapons"
local gniazda: { { id: string, ile: number }? } = {}
local stan: any = nil
local zajete = false

------------------------------------------------------------ rama i strony
local r = Rama.zbuduj(gui, { tytul = "FORGE", licznikRybek = true, czyMozna = function()
	return not zajete
end })
local panel, P = r.panel, r.P
local holder = panel.Parent :: Frame
local tytul = panel:FindFirstChild("Title") :: TextLabel
-- warstwa scenki: na czas animacji kowala okno znika, a bęben, karta wyniku, koło ocen i tabele rysują się tutaj
local scena = new("Frame", { Name = "Scena", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 10 }, gui)
local function pokazOkno(widac: boolean)
	holder.Visible = widac
	local b = gui:FindFirstChild("Backdrop")
	if b then
		(b :: GuiObject).Visible = widac
	end
end

-- dwie strony obok siebie w polu okna (przycinane); przejście przesuwa obie o szerokość pola
local X0, Y0, SW, SH = 188, 226, 1544, 716
local strony = new("Frame", { Name = "Strony", BackgroundTransparency = 1, ClipsDescendants = true, Position = P(X0, Y0),
	Size = UDim2.fromOffset(SW, SH), ZIndex = 3 }, panel)
local stronaKuzni = new("Frame", { Name = "StronaKuzni", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 3 }, strony)
local stronaUlepszania = new("Frame", { Name = "StronaUlepszania", BackgroundTransparency = 1, Position = UDim2.fromScale(1.05, 0),
	Size = UDim2.fromScale(1, 1), ZIndex = 3 }, strony)
-- punkt makiety (1920 × 1080) → położenie na stronie
local function Q(x: number, y: number): UDim2
	return UDim2.fromOffset(x - X0, y - Y0)
end
local SRODEK = Vector2.new(0.5, 0.5)
local function rozm(w: number, h: number): UDim2
	return UDim2.fromOffset(w, h)
end
local function panelKuzni(strona: GuiObject, x0: number, y0: number, x1: number, y1: number): GuiObject
	return Rama.plytka(strona, KZ.Panel, { Position = Q(x0, y0), Size = rozm(x1 - x0, y1 - y0), ZIndex = 3 }, 40, 0.7)
end
local function wyczysc(f: Instance)
	for _, c in ipairs(f:GetChildren()) do
		if c:IsA("GuiObject") then
			c:Destroy()
		end
	end
end

-- komunikat na dolnej krawędzi płyty okna
local toast = Rama.napis(panel, "", { AnchorPoint = SRODEK, Position = P(960, 988), Size = rozm(900, 40), TextColor3 = Color3.fromRGB(255, 150, 130),
	TextTransparency = 1, ZIndex = 30 }, 32, 3)
local toastStroke = toast:FindFirstChildOfClass("UIStroke") :: UIStroke
toastStroke.Transparency = 1
local toastId = 0
local function say(s: string)
	toastId += 1
	local my = toastId
	toast.Text, toast.TextTransparency, toastStroke.Transparency = s, 0, 0
	task.delay(2, function()
		if my == toastId then
			TS:Create(toast, TweenInfo.new(0.4), { TextTransparency = 1 }):Play()
			TS:Create(toastStroke, TweenInfo.new(0.4), { Transparency = 1 }):Play()
		end
	end)
end

-- zakładka (żółta = wybrana, niebieska = pozostałe) z napisem
local function zakladkaGuzik(parent: GuiObject, tekst: string, pos: UDim2, w: number, h: number, px: number): (ImageButton, TextLabel)
	local b = new("ImageButton", { BackgroundTransparency = 1, Image = Kit.Drzewko.ZakladkaNiebieska, ScaleType = Enum.ScaleType.Fit, AutoButtonColor = false,
		AnchorPoint = SRODEK, Position = pos, Size = rozm(w, h), ZIndex = 6 }, parent)
	local t = Rama.napis(b, tekst, { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.8, 0.6), ZIndex = 7 }, px, 3)
	Rama.sprezyna(b)
	return b, t
end
local function ustawZakladke(b: ImageButton, wybrana: boolean)
	b.Image = if wybrana then Kit.Drzewko.ZakladkaZolta else Kit.Drzewko.ZakladkaNiebieska
end

-- FORGE / UPGRADE na płycie okna, nad polem (makieta 21)
-- 14.12.2026: zakładki 10 px wyżej (y 143 → 133), jak u maga (#18.1: „przyklejone do ramki”)
local tabForge = zakladkaGuzik(panel, "FORGE", P(242, 133), 214, 60, 32)
local tabUpgrade = zakladkaGuzik(panel, "UPGRADE", P(474, 133), 214, 60, 32)
ustawZakladke(tabForge, true)

------------------------------------------------------------ FORGE: lewy panel — zakładki i katalog
panelKuzni(stronaKuzni, 196, 236, 646, 932)
panelKuzni(stronaKuzni, 664, 236, 1226, 932)
panelKuzni(stronaKuzni, 1244, 236, 1722, 932)
local tabs: { [string]: any } = {}
for i, t in ipairs({ { "Weapons", "WEAPONS" }, { "Armor", "ARMOR" } }) do
	local b, tl = zakladkaGuzik(stronaKuzni, t[2], Q(312 + (i - 1) * 218, 282), 196, 54, 28)
	tabs[t[1]] = { b = b, t = tl }
end
-- 15.12.2026 (Paweł): zakładki 10 px niżej; siatka 4 × 88 wyśrodkowana w panelu (równe marginesy, pasek przewijania
-- w prawym marginesie), wysokość na równe 5 rzędów (8 + 5×88 + 4×14 + 8 = 512), „Found x / y” pod listą
local katalog = new("ScrollingFrame", { Name = "Katalog", BackgroundTransparency = 1, BorderSizePixel = 0, Position = Q(207, 322),
	Size = rozm(428, 512), ClipsDescendants = true, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 6,
	ScrollBarImageColor3 = NIEB, ZIndex = 4 }, stronaKuzni)
new("UIGridLayout", { CellSize = rozm(88, 88), CellPadding = rozm(14, 14), HorizontalAlignment = Enum.HorizontalAlignment.Center,
	SortOrder = Enum.SortOrder.LayoutOrder }, katalog)
new("UIPadding", { PaddingTop = UDim.new(0, 8), PaddingBottom = UDim.new(0, 8) }, katalog)
local znalezione = Rama.tresc(stronaKuzni, "", { AnchorPoint = SRODEK, Position = Q(421, 878), Size = rozm(380, 30), TextColor3 = NIEB, ZIndex = 4 }, 24)

------------------------------------------------------------ FORGE: środek — sylwetka, gniazda, szczęście, FORGE
local sylwetka = new("ImageLabel", { Name = "Sylwetka", BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
	Position = Q(945, 340), Size = rozm(190, 190), ZIndex = 4 }, stronaKuzni)
local sylSkala = new("UIScale", {}, sylwetka)
TS:Create(sylSkala, TweenInfo.new(1.4, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Scale = 1.05 }):Play()
-- pytajnik tylko na mieczu: sylwetki zbroi (KuzniaSyl*) mają własny pytajnik w grafice (Paweł 15.12: „podwójny pytajnik”)
local znakSylwetki = Rama.napis(stronaKuzni, "?", { AnchorPoint = SRODEK, Position = Q(952, 330), Size = rozm(120, 120), ZIndex = 5 }, 110, 6)
local rodzajLbl = Rama.napis(stronaKuzni, "", { AnchorPoint = SRODEK, Position = Q(945, 458), Size = rozm(520, 38), ZIndex = 4 }, 30, 3)
local gniazdaUI = {}
for i = 1, Dane.SLOTY do
	local x = 945 + (i - (Dane.SLOTY + 1) / 2) * 110
	local b = new("ImageButton", { Name = "Gniazdo" .. i, BackgroundTransparency = 1, Image = KZ.Gniazdo[1], ScaleType = Enum.ScaleType.Fit,
		AutoButtonColor = false, AnchorPoint = SRODEK, Position = Q(x, 543), Size = rozm(92, 92), ZIndex = 4 }, stronaKuzni)
	local kafel = new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Kafel[1], ScaleType = Enum.ScaleType.Fit, Size = UDim2.fromScale(1, 1),
		Visible = false, ZIndex = 5 }, b)
	local ik = new("ImageLabel", { BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47),
		Size = UDim2.fromScale(0.7, 0.7), ZIndex = 6 }, b)
	local n = Rama.napis(b, "", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromScale(0.9, 0.8), Size = UDim2.fromScale(0.6, 0.3),
		TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 7 }, 22, 2.5)
	Rama.sprezyna(b)
	gniazdaUI[i] = { b = b, kafel = kafel, ik = ik, n = n }
end
-- D-283, Karol 15.12: zamiast paska szczęścia (LUCK) — podgląd przedmiotu, który wskazuje wsad: najlepszy składnik wybiera
-- przedmiot w puli krainy, więcej sztuk daje szansę na następny (liczy serwer, KuzniaSerwer.podglad). Napisy duże na
-- telefon (okno ma skalę ok. 0,36 na telefonie: 40 px projektu ≈ 14 pt).
local podgladRamka = L.ramkaPrzedmiotu(stronaKuzni, "Common", Color3.new(), nil,
	{ Name = "Podglad", AnchorPoint = SRODEK, Position = Q(716, 638), Size = rozm(84, 84), Visible = false, ZIndex = 5 })
local podgladLbl = Rama.napis(stronaKuzni, "", { Name = "PodgladNapis", AnchorPoint = Vector2.new(0, 0.5), Position = Q(766, 622),
	Size = rozm(450, 46), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, 40, 3)
local wyzejLbl = Rama.napis(stronaKuzni, "", { Name = "WyzejNapis", AnchorPoint = Vector2.new(0, 0.5), Position = Q(766, 664),
	Size = rozm(450, 38), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = ZIELONY_TXT, ZIndex = 5 }, 36, 2.5)
-- Karol 16.12, noc: zakładka WEAPONS u Wojownika — okno losuje broń albo tarczę, więc podgląd pokazuje oba przedmioty
-- (dwa wiersze „50% <przedmiot>”, każdy z małą ramką); druga ramka tylko w tym trybie
local podgladDrugi = L.ramkaPrzedmiotu(stronaKuzni, "Common", Color3.new(), nil,
	{ Name = "PodgladDrugi", AnchorPoint = SRODEK, Position = Q(738, 664), Size = rozm(44, 44), Visible = false, ZIndex = 5 })
-- stałe szanse rzadkości: cztery pigułki z procentem w rzędzie (Common … Legendary), pod nimi różowa „UNIQUE x%” (sam
-- przedmiot Unique to niespodzianka „???”) i licznik sztuk.
-- Karol 16.12, noc: procent w pigułce ≥ 14 pt na telefonie — Galaxy A06 ma skalę okna ok. 0,31 (iPhone 14 ok. 0,36),
-- więc litery 46 px projektu w polu 0,9 × 0,86 pigułki 130 × 54 (było 34 px w 128 × 50, ok. 12 pt); UNIQUE i licznik
-- w drugim rzędzie, FORGE i „?” 6 px niżej
local SZANSA_PX = 46
local szanseLbl: { [string]: TextLabel } = {}
for i, rz in ipairs(Dane.RzadkosciKuzni) do
	local props = if rz.id == "Unique" then { Name = "SzansaUnique", AnchorPoint = SRODEK, Position = Q(860, 774), Size = rozm(330, 54), ZIndex = 4 }
		else { Name = "Szansa" .. rz.id, AnchorPoint = SRODEK, Position = Q(945 + (i - 2.5) * 138, 715), Size = rozm(130, 54), ZIndex = 4 }
	local p = L.pigulkaKolor(stronaKuzni, "", rz.kolor, props, SZANSA_PX)
	local n = p:FindFirstChild("Napis") :: TextLabel
	n.Size = UDim2.fromScale(0.9, 0.86)
	szanseLbl[rz.id] = n
end
local licznik = Rama.tresc(stronaKuzni, "", { Name = "Licznik", AnchorPoint = SRODEK, Position = Q(1124, 774), Size = rozm(190, 34), TextColor3 = NIEB, ZIndex = 4 }, 30)
-- 14.12.2026: guzik szerszy o 50 px w lewo (prawa krawędź bez zmian), żeby obok napisu zmieściła się cena
local forgeBtn = L.zielonyGuzik(stronaKuzni, "FORGE", { Name = "Forge", AnchorPoint = SRODEK, Position = Q(880, 854), Size = rozm(380, 88), ZIndex = 4 }, 52)
local forgeLbl = forgeBtn:FindFirstChild("Napis") :: TextLabel
-- Cena wykucia w Rybkach na guziku (Paweł 14.12.2026, playtest #31: „u kowala nie pokazuje rybek oraz u maga tak samo,
-- ile trzeba za wykucie, enchant”): napis FORGE w lewo, z prawej liczba (Liczby.skrot) i rybka z HUD (Kit.Menu.Rybka).
-- Cena z serwera (KuzniaSerwer.kosztWykucia — tabela koszty.wykucie z odpowiedzi „stan”, kraina wsadu jak na serwerze);
-- pusty wsad albo atrapa — sam napis FORGE. Za mało Rybek (atrybut Gold, z którego serwer pobiera opłatę) — liczba czerwona.
local forgeCena = Rama.napis(forgeBtn, "", { Name = "Cena", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromScale(0.8, 0.47),
	Size = UDim2.fromScale(0.3, 0.5), TextXAlignment = Enum.TextXAlignment.Right, Visible = false, ZIndex = 6 }, 40, 3)
local forgeRybka = new("ImageLabel", { Name = "Rybka", BackgroundTransparency = 1, Image = Kit.Menu.Rybka, ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = SRODEK, Position = UDim2.fromScale(0.88, 0.48), Size = UDim2.fromScale(0.13, 0.62), Visible = false, ZIndex = 6 }, forgeBtn)
local CZERWONY_CENY = Color3.fromRGB(255, 90, 90)
local kosztForge: number? = nil
local function ustawCeneForge(koszt: number?)
	kosztForge = koszt
	local jest = koszt ~= nil
	forgeCena.Visible, forgeRybka.Visible = jest, jest
	forgeLbl.Position = if jest then UDim2.fromScale(0.29, 0.46) else UDim2.fromScale(0.5, 0.46)
	forgeLbl.Size = if jest then UDim2.fromScale(0.42, 0.6) else UDim2.fromScale(0.8, 0.6)
	if koszt then
		forgeCena.Text = Liczby.skrot(koszt)
		local ma = tonumber(player:GetAttribute("Gold")) or 0
		forgeCena.TextColor3 = if ma < koszt then CZERWONY_CENY else Color3.new(1, 1, 1)
	end
end
player:GetAttributeChangedSignal("Gold"):Connect(function()
	ustawCeneForge(kosztForge)
end)
local pytajnik = new("ImageButton", { Name = "Pytajnik", BackgroundTransparency = 1, Image = KZ.GuzikNiebieski[1], ScaleType = Enum.ScaleType.Fit,
	AutoButtonColor = false, AnchorPoint = SRODEK, Position = Q(1138, 854), Size = rozm(78, 78), ZIndex = 4 }, stronaKuzni)
Rama.napis(pytajnik, "?", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.6, 0.6), ZIndex = 5 }, 46, 3)
Rama.sprezyna(pytajnik)

------------------------------------------------------------ FORGE: prawy panel — LOOT
Rama.napis(stronaKuzni, "LOOT", { AnchorPoint = SRODEK, Position = Q(1483, 272), Size = rozm(300, 46), ZIndex = 4 }, 40, 3.5)
local lup = new("ScrollingFrame", { Name = "Lup", BackgroundTransparency = 1, BorderSizePixel = 0, Position = Q(1268, 306),
	Size = rozm(440, 610), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 6,
	ScrollBarImageColor3 = NIEB, ZIndex = 4 }, stronaKuzni)
new("UIGridLayout", { CellSize = rozm(112, 112), CellPadding = rozm(18, 24), SortOrder = Enum.SortOrder.LayoutOrder }, lup)
-- odstęp u góry na plakietki „+n” wystające nad kafel (Paweł 15.12: ucięte plusiki w górnym rzędzie)
new("UIPadding", { PaddingLeft = UDim.new(0, 23), PaddingTop = UDim.new(0, 24), PaddingBottom = UDim.new(0, 10) }, lup)
-- ramka składnika według rangi potwora, z którego wypada
local RAMKA_RANGI = { zwykly = "common", rzadki = "rare", straznik = "legendary" }

------------------------------------------------------------ rysowanie
local function wsad(): { [string]: number }
	local w = {}
	for i = 1, Dane.SLOTY do
		local g = gniazda[i]
		if g then
			w[g.id] = (w[g.id] or 0) + g.ile
		end
	end
	return w
end

local RZYMSKIE = { "I", "II", "III", "IV", "V", "VI" }
local function procent(p: number): string
	if p <= 0 then
		return "0%" -- D-283: Common przy ochronie pierwszego wykucia (zamiast „0.00%”)
	end
	if p < 1 then -- Karol 16.12, noc: „UNIQUE 0.5%” zamiast „0.50%” (krótszy napis — większe litery na telefonie)
		local t = string.gsub(string.gsub(string.format("%.2f", p), "0+$", ""), "%.$", "")
		return t .. "%"
	end
	return string.format(p >= 10 and "%.0f%%" or "%.1f%%", p)
end

-- D-283: stałe szanse (z serwera — odpowiedź „stan” i podgląd; z ochroną pierwszego wykucia i Epica po 10) i podgląd
local szanseTeraz: { [string]: number } = Dane.szanseStale()
local podgladNr = 0
local function pokazSzanse()
	for _, rz in ipairs(Dane.RzadkosciKuzni) do
		local t = procent((szanseTeraz[rz.id] or 0) * 100)
		szanseLbl[rz.id].Text = if rz.id == "Unique" then "UNIQUE " .. t else t
	end
end
-- ramka podglądu: ikona przedmiotu, położenie i wielkość (tryb jednego przedmiotu albo dwóch wierszy)
local function ustawRamke(ramka: GuiObject, ikona: string?, x: number, y: number, bok: number)
	ramka.Visible = true
	ramka.Position, ramka.Size = Q(x, y), rozm(bok, bok)
	local ik = ramka:FindFirstChild("Ikona") :: ImageLabel?
	if ik then
		ik.Image = ikona or ""
		ik.ImageColor3, ik.ImageTransparency = Color3.new(1, 1, 1), 0
	end
end
local function nazwaPodgladu(pg: any): string
	return if (tonumber(pg.ile) or 1) > 1 then string.format("1 OF %d LV %s ITEMS", pg.ile, tostring(pg.poziom or "?"))
		else string.upper(tostring(pg.nazwa or "?"))
end
-- lista = podglady z serwera (KuzniaSerwer.podglad): jeden przedmiot — „LIKELY: …” i szansa na lepszy; dwa (broń albo
-- tarcza w zakładce WEAPONS, Karol 16.12, noc) — dwa wiersze „50% <przedmiot>” z ramkami, bez wiersza „BETTER”
-- (zasadę „więcej sztuk = lepszy przedmiot” tłumaczy „?”)
local function pokazPodglad(lista: any, sztuk: number)
	local pg = type(lista) == "table" and lista[1] or nil
	podgladDrugi.Visible = false
	if sztuk < Dane.MIN or type(pg) ~= "table" then
		podgladRamka.Visible = false
		podgladLbl.Text = if sztuk > 0 then string.format("ADD %d+ INGREDIENTS", Dane.MIN) else "PUT INGREDIENTS IN"
		podgladLbl.TextColor3 = NIEB
		wyzejLbl.Text = if sztuk > 0 then "" else "FARTHER LOOT = BETTER ITEM"
		return
	end
	local drugi = lista[2]
	if type(drugi) == "table" then
		ustawRamke(podgladRamka, pg.ikona, 738, 620, 44)
		ustawRamke(podgladDrugi, drugi.ikona, 738, 664, 44)
		podgladLbl.TextColor3, wyzejLbl.TextColor3 = Color3.new(1, 1, 1), Color3.new(1, 1, 1)
		podgladLbl.Text = procent(tonumber(pg.szansaSlotu) or 50) .. " " .. nazwaPodgladu(pg)
		wyzejLbl.Text = procent(tonumber(drugi.szansaSlotu) or 50) .. " " .. nazwaPodgladu(drugi)
		return
	end
	ustawRamke(podgladRamka, pg.ikona, 716, 638, 84)
	podgladLbl.TextColor3 = Color3.new(1, 1, 1)
	podgladLbl.Text = "LIKELY: " .. nazwaPodgladu(pg)
	wyzejLbl.TextColor3 = ZIELONY_TXT
	if pg.nastepny and (tonumber(pg.szansaWyzej) or 0) > 0 then
		wyzejLbl.Text = string.format("+%s BETTER: %s", procent(tonumber(pg.szansaWyzej) or 0), string.upper(tostring(pg.nazwaNastepnego or "?")))
	elseif pg.nastepny then
		wyzejLbl.Text = "MORE INGREDIENTS = BETTER ITEM"
	elseif (tonumber(pg.szczebel) or 0) >= (tonumber(pg.szczebli) or 0) then
		wyzejLbl.TextColor3 = Dane.RzadkoscPoId.Legendary.kolor
		wyzejLbl.Text = "BEST ITEM OF THIS LAND"
	else
		wyzejLbl.Text = "LEVEL UP FOR BETTER ITEMS"
	end
end
-- pyta serwer o podgląd chwilę po ostatniej zmianie wsadu (limit zapytań kuźni: 1 / 0,25 s)
local function zamowPodglad(w: { [string]: number }, sztuk: number)
	podgladNr += 1
	local nr = podgladNr
	if sztuk < Dane.MIN or not Dostawca.podglad then
		pokazPodglad(nil, sztuk)
		return
	end
	task.delay(0.35, function()
		if nr ~= podgladNr or zajete then
			return
		end
		local odp = Dostawca.podglad(rodzaj, w)
		if nr ~= podgladNr then
			return
		end
		if odp and odp.ok then
			if type(odp.szanse) == "table" then
				szanseTeraz = odp.szanse
				pokazSzanse()
			end
			pokazPodglad(odp.podglady or { odp.podglad }, sztuk)
		else
			pokazPodglad(nil, sztuk)
			if odp and odp.tekst and odp.powod ~= "za_szybko" and odp.powod ~= "zajety" then
				wyzejLbl.TextColor3 = Color3.fromRGB(255, 150, 130)
				wyzejLbl.Text = string.upper(tostring(odp.tekst))
			end
		end
	end)
end

local function rysujSrodek()
	local w = wsad()
	local sztuk = Dane.sztukWsadu(w)
	for i = 1, Dane.SLOTY do
		local g, ui = gniazda[i], gniazdaUI[i]
		local s = g and Dane.SkladnikPoId[g.id]
		ui.ik.Image = s and (Icons[s.ikona] or "") or ""
		ui.kafel.Visible = g ~= nil
		ui.n.Text = g and ("x" .. g.ile) or ""
	end
	pokazSzanse()
	zamowPodglad(w, sztuk)
	licznik.Text = string.format("%d / %d  (min %d)", sztuk, Dane.MAX, Dane.MIN)
	local gotowe = sztuk >= Dane.MIN
	forgeBtn.ImageColor3 = if gotowe then Color3.new(1, 1, 1) else Color3.fromRGB(175, 185, 195)
	forgeLbl.TextColor3 = if gotowe then Color3.new(1, 1, 1) else Color3.fromRGB(225, 228, 232)
	-- cena wykucia (playtest #31): kraina wsadu wybiera stawkę, więc cena pojawia się od pierwszej sztuki w gniazdach
	ustawCeneForge(if sztuk > 0 and Dostawca.kosztWykucia then (Dostawca.kosztWykucia(w)) else nil)
	local rd = Dane.RodzajPoId[rodzaj]
	-- miecz-sylwetka z grafiki Candy dla broni; dla zbroi — sylwetka rodzaju, rozjaśniona do błękitu
	if rodzaj == "Weapon" then
		sylwetka.Image, sylwetka.ImageColor3, sylwetka.ImageTransparency = KZ.Sylwetka[1], Color3.new(1, 1, 1), 0
		znakSylwetki.Visible = true
	else
		znakSylwetki.Visible = false
		sylwetka.Image, sylwetka.ImageColor3, sylwetka.ImageTransparency = Icons[rd.sylwetka] or "", Color3.fromRGB(150, 190, 235), 0.25
	end
	rodzajLbl.Text = "FORGING: " .. rd.nazwa -- D-283, Karol 15.12: przedmiot wskazuje składnik, losowa zostaje rzadkość
end

-- D-285, agent Karola 16.12, w porozumieniu: stopień „rzadki” (sety Rare, po jednym na klasę w krainie) — ramka Rare
local RAMKA_STOPNIA = { zwykly = "Common", rzadki = "Rare", epicki = "Epic", legendary = "Legendary", unique = "Unique" }
local KOLEJ_STOPNIA = { zwykly = 1, rzadki = 2, epicki = 3, legendary = 4, unique = 5 }
local KOLEJ_RZ = { common = 1, rare = 2, epic = 3, legendary = 4, unique = 5 }
local function rysujListy()
	stan = Dostawca.stan()
	if type(stan.szanse) == "table" and next(stan.szanse) ~= nil then
		szanseTeraz = stan.szanse -- D-283: stałe szanse z serwera (z ochroną i premią drzewka)
	end
	wyczysc(katalog)
	wyczysc(lup)
	-- katalog rodzaju ułożony rzadkością przedmiotu od Common do Unique, w każdej rzadkości krainami (Las → Bagno → Dżungla);
	-- ramka zawsze w kolorze rzadkości przedmiotu z danych kuźni (pole stopien, Paweł 15.12: „ułożone rzadkościami od
	-- common do unique i każde ma obramowanie koloru rzadkości”). Niezdobyty: ciemny kontur pod pytajnikiem.
	local ile, zdobyte = 0, 0
	for i, p in ipairs(stan.katalog) do
		if p.rodzaj == rodzaj then
			ile += 1
			local kolej = (KOLEJ_STOPNIA[p.stopien or ""] or 1) * 1000000 + (Dane.NrKrainy[p.kraina] or 9) * 10000 + i
			-- wykuty: wyższa z rzadkości przedmiotu i najlepszego wykutego egzemplarza (Rare jest tylko rzadkością egzemplarza)
			local rz = RAMKA_STOPNIA[p.stopien or ""] or "Common"
			if p.odkryty and type(p.rzadkosc) == "string" and (KOLEJ_RZ[string.lower(p.rzadkosc)] or 0) > (KOLEJ_RZ[string.lower(rz)] or 0) then
				rz = p.rzadkosc
			end
			local t = L.ramkaPrzedmiotu(katalog, rz, Color3.new(), p.ikona,
				{ Name = p.id, LayoutOrder = kolej, ZIndex = 5 })
			if p.odkryty then
				zdobyte += 1
			else
				local ik = t:FindFirstChild("Ikona") :: ImageLabel?
				if ik then
					ik.ImageColor3, ik.ImageTransparency = Color3.fromHex("27436E"), 0.35
				end
				Rama.napis(t, "?", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.55, 0.55), ZIndex = 7 }, 50, 4)
			end
		end
	end
	znalezione.Text = string.format("Found %d / %d", zdobyte, ile)
	for i, s in ipairs(stan.skladniki) do
		local jest = s.ile > 0
		local b = new("TextButton", { Name = s.id, Text = "", AutoButtonColor = false, BackgroundTransparency = 1, LayoutOrder = i, ZIndex = 5 }, lup)
		local ramka = new("ImageLabel", { BackgroundTransparency = 1, Image = Kit.Ramka[RAMKA_RANGI[s.ranga] or "common"] or Kit.Ramka.common,
			ScaleType = Enum.ScaleType.Fit, Size = UDim2.fromScale(1, 1), ImageTransparency = if jest then 0 else 0.45, ZIndex = 5 }, b)
		new("ImageLabel", { BackgroundTransparency = 1, Image = Icons[s.ikona] or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
			Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.66, 0.66), ImageTransparency = if jest then 0 else 0.55, ZIndex = 6 }, ramka)
		-- D-283: zamiast „+szczęście” pozycja składnika w krainie (I zwykły z początku krainy … V Strażnik) w kolorze krainy
		local kr = Dane.KrainaPoId[s.kraina or ""]
		Rama.napis(b, RZYMSKIE[s.pozycja or 0] or "", { Position = UDim2.fromScale(-0.08, -0.08), Size = UDim2.fromScale(0.5, 0.26),
			TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = if kr then kr.kolor else ZIELONY_TXT, ZIndex = 8 }, 24, 2.5)
		Rama.napis(b, "x" .. Liczby.skrot(s.ile), { AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1.06, 1.04), Size = UDim2.fromScale(0.6, 0.26),
			TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 8 }, 22, 2.5)
		Rama.sprezyna(b)
		b.Activated:Connect(function()
			if zajete then
				return
			end
			-- ile sztuk tego składnika leży już w gniazdach
			local w = wsad()
			local sztuk = Dane.sztukWsadu(w)
			if s.ile - (w[s.id] or 0) <= 0 then
				return say("No more " .. s.nazwa)
			end
			if sztuk >= Dane.MAX then
				return say("Max " .. Dane.MAX .. " ingredients")
			end
			local cel: number? = nil
			for k = 1, Dane.SLOTY do
				local g = gniazda[k]
				if g and g.id == s.id and g.ile < Dane.NA_SLOT then
					cel = k
					break
				end
			end
			if not cel then
				for k = 1, Dane.SLOTY do
					if not gniazda[k] then
						cel = k
						break
					end
				end
			end
			if not cel then
				return say("All four slots are taken")
			end
			local g = gniazda[cel]
			if g then
				g.ile += 1
			else
				gniazda[cel] = { id = s.id, ile = 1 }
			end
			L.sound("tick", 0.3, 1.1 + sztuk * 0.03)
			local sc = gniazdaUI[cel].b:FindFirstChildOfClass("UIScale")
			if sc then
				sc.Scale = 1.2
				TS:Create(sc, L.POP, { Scale = 1 }):Play()
			end
			rysujSrodek()
		end)
	end
	tabs.Armor.t.Text = zakladka == "Armor" and Dane.RodzajPoId[rodzaj].skrot or "ARMOR"
	for id, t in pairs(tabs) do
		ustawZakladke(t.b, id == zakladka)
	end
	rysujSrodek()
end

for id, t in pairs(tabs) do
	t.b.Activated:Connect(function()
		if zajete then
			return
		end
		if id == "Weapons" then
			zakladka, rodzaj = "Weapons", "Weapon"
			rysujListy()
			return
		end
		-- ARMOR: menu kołowe wokół zakładki — pole na każdy rodzaj zbroi. Styl Candy Sky (playtest #15, Paweł 15.12):
		-- błękitny pierścień i ikony zbroi z arkusza KuzniaMenuCandy; bez wgranych grafik — dawne ciemne menu z sylwetkami
		local IKONA_CANDY = { Helmet = "KuzMenuHelm", Chest = "KuzMenuNapiersnik", Gloves = "KuzMenuRekawice", Boots = "KuzMenuButy", Belt = "KuzMenuPas" }
		local candy = Icons.KuzMenuPierscien ~= nil
		local pola = {}
		for _, rd in ipairs(Dane.Rodzaje) do
			if rd.zakladka == "Armor" then
				local ik = if candy then Icons[IKONA_CANDY[rd.id] or ""] else nil
				-- hełm z arkusza ma środek masy w prawo od środka obrazka (pióropusz) — ikona lekko w lewo, nad środek napisu
				table.insert(pola, { ikona = ik or Icons[rd.sylwetka], napis = rd.skrot, dx = if ik and rd.id == "Helmet" then -0.035 else nil, onClick = function()
					zakladka, rodzaj = "Armor", rd.id
					rysujListy()
				end })
			end
		end
		if candy then
			Menu.otworz({ przy = t.b, styl = "candy", pierscien = Icons.KuzMenuPierscien, rOtworu = 0.25, pola = pola })
		else
			Menu.otworz({ przy = t.b, pierscien = Icons.MenuPierscienKuznia, pola = pola })
		end
	end)
end
for i, ui in ipairs(gniazdaUI) do
	ui.b.Activated:Connect(function()
		local g = gniazda[i]
		if g and not zajete then
			g.ile -= 1
			if g.ile <= 0 then
				gniazda[i] = nil
			end
			L.sound("tick", 0.25, 0.9)
			rysujSrodek()
		end
	end)
end

------------------------------------------------------------ „?”: prawdziwe szanse (D-283: stałe) i jak składnik wybiera przedmiot
pytajnik.Activated:Connect(function()
	if not stan then
		return
	end
	local wiersze: { any } = { { tekst = "Same odds for every forge", opis = true }, { tekst = "RARITY OF THE ITEM" } }
	for _, rz in ipairs(Dane.RzadkosciKuzni) do
		table.insert(wiersze, { tekst = if rz.id == "Unique" then "UNIQUE — ???" else rz.nazwa, procent = szanseTeraz[rz.id] or 0, kolor = rz.kolor })
	end
	table.insert(wiersze, { tekst = "WHICH ITEM" })
	table.insert(wiersze, { tekst = "Your best ingredient picks the item: loot from farther in a land (and its guardian) gives a better one", opis = true })
	table.insert(wiersze, { tekst = "Each ingredient over 4 adds a chance for the next, better item", opis = true })
	table.insert(wiersze, { tekst = "Never above your level — then the best item you can wear", opis = true })
	L.tabelaSzans(scena, nil, "REAL ODDS", wiersze)
end)

------------------------------------------------------------ FORGE
forgeBtn.Activated:Connect(function()
	if zajete then
		return
	end
	local sztuk = Dane.sztukWsadu(wsad())
	if sztuk < Dane.MIN then
		return say("Add at least " .. Dane.MIN .. " ingredients")
	end
	local w = Dostawca.wykuj(rodzaj, wsad())
	if not w.ok then
		return say(w.tekst or "Cannot forge")
	end
	zajete = true
	gniazda = {}
	rysujSrodek()
	-- SCENKA: okno znika, w świecie gra animacja kowala (sygnał ScenkaLosowania, KinoLosowania), bęben kręci się z boku
	pokazOkno(false)
	local kolory = {}
	for i, rz in ipairs(Dane.RzadkosciKuzni) do
		if i > 1 then
			table.insert(kolory, rz.kolor)
		end
	end
	L.scenka("start", "kuznia", { czas = L.CZAS_BEBNA, rodzaj = rodzaj, slot = w.przedmiot.slot, gui = gui, kolory = kolory })
	local pula = {}
	for _, rz in ipairs(Dane.RzadkosciKuzni) do -- D-283: z Unique (bęben może na nim stanąć)
		table.insert(pula, { id = rz.id, tekst = rz.nazwa, kolor = rz.kolor, ikona = KZ.Rzadkosc and KZ.Rzadkosc[string.lower(rz.id)] or nil })
	end
	local pola, wynik = L.polaBebna(pula, w.szanse, w.przedmiot.rzadkosc, 26)
	L.beben(scena, nil, pola, wynik, function()
		local rz = Dane.RzadkoscPoId[w.przedmiot.rzadkosc]
		local stopien = Dane.StopienRzadkosci[rz.id]
		-- kamera kinowa: chmurka pęka, na kowadle pojawia się wykuty przedmiot (KinoLosowania)
		L.scenka("wynik", "kuznia", { przedmiot = w.przedmiot.id, slot = w.przedmiot.slot, ikona = w.przedmiot.ikona,
			kolor = rz.kolor, mocna = stopien >= 3 })
		L.rzadkieTrafienie(scena, rz.kolor, rz.nazwa .. "!", stopien, true)
		-- karta wyniku chwilę później, żeby było widać przedmiot wyłaniający się z chmurki na kowadle (Paweł 5.12)
		task.delay(stopien >= 3 and 2.3 or 1.5, function()
			-- statystyki jak na karcie przedmiotu (D-252), wiersz jak w biżuterii (playtest #14c): plakietka oceny, skrót,
			-- liczba, ikonka — wyśrodkowane w wierszu karty
			local oceny = w.przedmiot.oceny or {}
			local function wiersz(ocena: string?, skrot: string, liczba: string, wy: any): any
				return { zbuduj = function(row: Frame, h: number)
					local px = math.floor(h * 0.8)
					local z = row.ZIndex + 1
					new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
						VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, math.floor(px * 0.22)), SortOrder = Enum.SortOrder.LayoutOrder }, row)
					local pl = KZ.Ocena and KZ.Ocena[ocena or ""]
					if pl then
						local hp = px * 1.15
						new("ImageLabel", { BackgroundTransparency = 1, Image = pl[1], ScaleType = Enum.ScaleType.Fit, LayoutOrder = 1,
							Size = UDim2.fromOffset(math.floor(hp * pl[2] / pl[3]), math.floor(hp)), ZIndex = z }, row)
					end
					local function tekst(t: string, kolor: Color3, font: Font, obrys: number, nr: number)
						Rama.napis(row, t, { FontFace = font, TextScaled = false, TextSize = px, AutomaticSize = Enum.AutomaticSize.X,
							Size = UDim2.fromOffset(0, px * 1.2), TextColor3 = kolor, LayoutOrder = nr, ZIndex = z }, px, obrys)
					end
					tekst(skrot, Rama.GRANAT, Rama.FREDOKA, 0, 2)
					tekst(liczba, Color3.new(1, 1, 1), Rama.LG, math.max(1.5, px * 0.08), 3)
					if wy and wy.obraz then
						new("ImageLabel", { BackgroundTransparency = 1, Image = wy.obraz, ImageRectOffset = wy.wycinek, ImageRectSize = wy.rozmiar,
							ScaleType = Enum.ScaleType.Fit, LayoutOrder = 4, Size = UDim2.fromOffset(math.floor(px * 1.1), math.floor(px * 1.1)), ZIndex = z }, row)
					end
				end }
			end
			local linie = {}
			local od, doo = nil, nil
			if Podpowiedz and w.przedmiot.staty and w.przedmiot.slot == "Weapon" then
				-- D-272: broń z kuźni bije w walce premią × mnożnik sprzętu (karta pokazuje to samo co walka, Paweł #19)
				od, doo = Podpowiedz.obrazeniaBroni(Podpowiedz.wWalce("bron", w.przedmiot.staty.bron or 0))
			elseif Podpowiedz and Podpowiedz.obrazeniaPrzedmiotu then
				od, doo = Podpowiedz.obrazeniaPrzedmiotu(w.przedmiot.id)
			end
			if od then
				table.insert(linie, wiersz(oceny.bron, "DMG", Liczby.skrot(od) .. "-" .. Liczby.skrot(doo), Podpowiedz.wygladStatystyki("bron")))
			end
			local SKROT = { bron = "DMG", pancerz = "ARM", tarcza = "BLOCK", Strength = "STR", Constitution = "CON", Intelligence = "INT",
				Dexterity = "DEX", Luck = "LUCK" }
			for _, s in ipairs(w.przedmiot.statystyki) do
				if od and s.id == "bron" then
					continue -- premia do obrażeń jest już w wierszu DMG
				end
				local wy = Podpowiedz and Podpowiedz.wygladStatystyki(s.id or s.nazwa)
				local v = if type(s.wartosc) == "number" and Podpowiedz then Liczby.skrot(if s.id == "tarcza" then s.wartosc else math.floor(Podpowiedz.wWalce(s.id or "", s.wartosc) + 0.5))
					elseif type(s.wartosc) == "number" then Liczby.skrot(s.wartosc) else tostring(s.wartosc)
				table.insert(linie, wiersz(oceny[s.id], SKROT[s.id] or string.upper(tostring(s.nazwa)), v, wy))
			end
			L.karta(scena, nil, { ikona = w.przedmiot.ikona, nazwa = string.upper(w.przedmiot.nazwa), podtytul = rz.nazwa, kolor = rz.kolor, rzadkosc = rz.id,
				linie = linie, nowy = w.nowy }, function()
				-- OK na karcie: przedmiot ląduje w plecaku (zakładka ITEMS); pełny plecak — napis zamiast cichej straty
				if Ekwipunek and not Ekwipunek.zKuzni(w.przedmiot) then
					local ekran = workspace.CurrentCamera.ViewportSize
					Menu.napis(Vector2.new(ekran.X / 2, ekran.Y * 0.4), "BACKPACK FULL!", Color3.fromRGB(255, 110, 90))
				elseif Ekwipunek and w.przedmiot.zalozony and Dostawca.wczytajDoEkwipunku then
					-- D-280 (15.12.2026, agent Karola w porozumieniu z Pawłem): pierwszą broń serwer zakłada sam — EQ
					-- przenosi ją z plecaka do slotu (bez tego synchronizacja widziałaby ją w plecaku)
					task.spawn(Dostawca.wczytajDoEkwipunku, Ekwipunek)
				end
				L.scenka("koniec", "kuznia")
				zajete = false
				pokazOkno(true)
				rysujListy()
			end)
		end)
	end, { scenka = true })
end)

------------------------------------------------------------ strona UPGRADE (OknoUlepszania) i przełączanie stron
local naUlepszaniu = false
local Ulepszanie = require(script.Parent:WaitForChild("OknoUlepszania")).zbuduj({
	strona = stronaUlepszania, Q = Q, scena = scena, L = L, Dane = Dane,
	dostawca = function()
		return Dostawca
	end,
	ekwipunek = Ekwipunek, podpowiedz = Podpowiedz, say = say,
	zajete = function(v: boolean?)
		if v ~= nil then
			zajete = v
		end
		return zajete
	end,
	-- AUTO na stronie UPGRADE kończy się, gdy okno się zamknie albo gracz wróci na FORGE (playtest #16a)
	widoczna = function(): boolean
		return r.otwarte() and naUlepszaniu
	end,
})
local PRZEJSCIE = TweenInfo.new(0.42, Enum.EasingStyle.Quart, Enum.EasingDirection.InOut)
local function przelacz(ulepszanie: boolean, natychmiast: boolean?)
	if zajete or naUlepszaniu == ulepszanie then
		return
	end
	naUlepszaniu = ulepszanie
	local cel1 = UDim2.fromScale(if ulepszanie then -1.05 else 0, 0)
	local cel2 = UDim2.fromScale(if ulepszanie then 0 else 1.05, 0)
	if natychmiast then
		stronaKuzni.Position, stronaUlepszania.Position = cel1, cel2
	else
		TS:Create(stronaKuzni, PRZEJSCIE, { Position = cel1 }):Play()
		TS:Create(stronaUlepszania, PRZEJSCIE, { Position = cel2 }):Play()
		L.sound("tick", 0.35, 0.8)
	end
	tytul.Text = if ulepszanie then "UPGRADE" else "FORGE"
	ustawZakladke(tabForge, not ulepszanie)
	ustawZakladke(tabUpgrade, ulepszanie)
	if ulepszanie then
		task.spawn(Ulepszanie.odswiez)
	else
		rysujListy()
	end
end
tabUpgrade.Activated:Connect(function()
	przelacz(true)
end)
tabForge.Activated:Connect(function()
	przelacz(false)
end)

------------------------------------------------------------ otwieranie i zamykanie
local function open()
	if r.otwarte() then
		return
	end
	pokazOkno(true)
	r.otworz()
	if naUlepszaniu then
		task.spawn(Ulepszanie.odswiez)
	else
		rysujListy()
	end
end
local function przelaczOkno()
	if r.otwarte() then
		r.zamknij()
	else
		open()
	end
end
task.spawn(function()
	local e = RS:WaitForChild("HUDButtonPressed", 120)
	if e and e:IsA("BindableEvent") then
		e.Event:Connect(function(name)
			if name == "Forge" then
				przelaczOkno()
			end
		end)
	end
end)
if RunService:IsStudio() then
	UIS.InputBegan:Connect(function(input, processed)
		if not processed and input.KeyCode == Enum.KeyCode.K then
			przelaczOkno()
		end
	end)
end

-- E przy kowalu (Workspace/KowalProba/Kuznia/E/Podpowiedz — podpowiedź włącza serwer Karola w Play) otwiera to okno.
-- Tymczasowe okno Karola „KUŹNIA · PRÓBA” otwiera się na to samo E — zamykamy je jego haczykiem, bez zmian w jego plikach.
task.spawn(function()
	local k = workspace:WaitForChild("KowalProba", 60)
	local e = k and k:WaitForChild("Kuznia", 30)
	e = e and e:WaitForChild("E", 30)
	local pp = e and e:WaitForChild("Podpowiedz", 30)
	if pp and pp:IsA("ProximityPrompt") then
		pp.Triggered:Connect(function()
			open()
			task.spawn(function()
				for _ = 1, 3 do
					task.wait(0.05)
					local s = k:FindFirstChild("Sygnaly")
					local f = s and s:FindFirstChild("SterowanieKlienta")
					if f and f:IsA("BindableFunction") then
						pcall(function()
							f:Invoke("zamknij")
						end)
					end
				end
			end)
		end)
	end
end)

-- Serwer kuźni: może powstać chwilę po starcie klienta — wtedy przełączamy dostawcę i wczytujemy egzemplarze z zapisu
-- gracza do EQ; od tej chwili założenie / zdjęcie egzemplarza w EQ idzie do serwera (statystyki i zaklęcie w walce)
task.spawn(function()
	if Dostawca ~= Serwer and not Serwer.dostepny(60) then
		return
	end
	Dostawca = Serwer
	if Ekwipunek then
		Serwer.synchronizujEkwipunek(Ekwipunek, function(tekst)
			local ekran = workspace.CurrentCamera.ViewportSize
			Menu.napis(Vector2.new(ekran.X / 2, ekran.Y * 0.4), string.upper(tekst), Color3.fromRGB(255, 110, 90))
		end)
		-- profil gracza wczytuje się chwilę po wejściu: kilka prób, aż serwer odpowie
		for _ = 1, 10 do
			if Serwer.wczytajDoEkwipunku(Ekwipunek) then
				break
			end
			if Serwer.ostatniStan then
				break
			end
			task.wait(3)
		end
		if not Serwer.ekwipunekGotowy then -- serwer nie odpowiedział: EQ i tak przejmuje synchronizację przedmiotów kowala
			Serwer.ekwipunekGotowy = true
			Ekwipunek.zmieniono()
		end
	end
	if r.otwarte() and not naUlepszaniu then
		rysujListy()
	end
end)
