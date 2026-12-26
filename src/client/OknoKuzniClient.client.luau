--[[
	OknoKuzniClient — okno kuźni: strona FORGE (wykuwanie ze składników) i UPGRADE (oceny statystyk na kole, D-245).
	Wygląd Candy Sky według makiet 21–22 (9.12.2026): rama CandyRama, części Shared.CandyKit.Kuznia
	(tools/kuznia_enchanter_candy_czesci.py), zakładki FORGE / UPGRADE na płycie okna, trzy panele.

	- Lewy panel: WEAPONS / ARMOR (ARMOR otwiera menu kołowe z rodzajami zbroi) i katalog rodzaju — zdobyte w ramce
	  najlepszej wykutej rzadkości, niezdobyte jako kontur pod „?”; pod spodem „Found x / y”.
	- Środek: sylwetka tego, co się kuje, cztery gniazda na składniki (stos do 16 sztuk, razem 4–16), jedna linijka
	  podpowiedzi (bez podglądu przedmiotu — Karol 16.12 wieczór, D-292: „Absolutnie nie pokazuj Likely itemu. Psujemy
	  i spoilerujemy output”), prawdziwe szanse rzadkości w rzędzie pięciu pigułek (Common … Unique, różowa bez
	  podpisu) — rosną z każdym składnikiem ponad 4 (Paweł 23.12.2026), pod nimi pasek „ile zostało do pewnego
	  Legendary” bez procentów, licznik, zielony FORGE z ceną w Rybkach (od 14.12) i niebieski „?” z szansami.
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
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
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
local OknoTelefon = require(script.Parent:WaitForChild("OknoTelefon")) :: any -- Karol 18.12 (zadanie: Kuźnia na telefonie)
local AutoSprzedaz = require(script.Parent:WaitForChild("AutoSprzedaz")) :: any -- D-312 (Paweł 20.12): auto-sprzedaż z okna opcji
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
local tabForge, tabForgeLbl = zakladkaGuzik(panel, "FORGE", P(242, 133), 214, 60, 32) -- Karol 18.12 (zadanie: Kuźnia na telefonie): napisy dla układu telefonu
local tabUpgrade, tabUpgradeLbl = zakladkaGuzik(panel, "UPGRADE", P(474, 133), 214, 60, 32)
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
local telUklad = false -- Karol 18.12 (zadanie: Kuźnia na telefonie): okno w układzie telefonu (ukladTelefonu niżej)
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
-- Karol 16.12 wieczór (D-292): bez podglądu „LIKELY: …” i bez nazw przedmiotów — wynik ma być niespodzianką. Zostaje
-- jedna linijka podpowiedzi (ile składników brakuje / gotowe), a szanse rzadkości stoją w JEDNYM rzędzie pięciu
-- pigułek (Common … Legendary i różowa Unique bez podpisu „UNIQUE”); pod nimi pasek do Legendary i licznik sztuk.
-- (Serwer dalej liczy podgląd — okno bierze z niego tylko szanse.)
local podgladLbl = Rama.napis(stronaKuzni, "", { Name = "PodpowiedzWsadu", AnchorPoint = SRODEK, Position = Q(945, 622),
	Size = rozm(490, 40), TextColor3 = NIEB, ZIndex = 5 }, 34, 3)
local SZANSA_PX = 34
-- Paweł 24.12 (pkt 16): rząd 484 px (5 × 92 + 4 × 6) i pasek tej samej szerokości mieszczą się w ramce środkowej karty
local SZANSA_W, SZANSA_H, SZANSA_ODST = 92, 46, 6
local szanseLbl: { [string]: TextLabel } = {}
local pigulkiSzans: { GuiObject } = {} -- Karol 18.12 (zadanie: Kuźnia na telefonie): w kolejności rzadkości
do
	local n = #Dane.RzadkosciKuzni
	for i, rz in ipairs(Dane.RzadkosciKuzni) do
		local x = 945 + (i - (n + 1) / 2) * (SZANSA_W + SZANSA_ODST)
		local p = L.pigulkaKolor(stronaKuzni, "", rz.kolor, { Name = "Szansa" .. rz.id, AnchorPoint = SRODEK, Position = Q(x, 674),
			Size = rozm(SZANSA_W, SZANSA_H), ZIndex = 4 }, SZANSA_PX)
		local napis = p:FindFirstChild("Napis") :: TextLabel
		napis.Size = UDim2.fromScale(0.88, 0.8)
		new("UIScale", { Name = "Skok" }, p) -- podskok przy wzroście szansy (rysujSzanse)
		szanseLbl[rz.id] = napis
		pigulkiSzans[i] = p
	end
end
-- Paweł 23.12.2026: litość z D-309 jako pasek „ile zostało do pewnego Legendary”, bez procentów (licznik i próg daje
-- serwer: „stan”.litosc = { ile, prog }). Każde wykucie bez Legendary dosuwa pasek, a Legendary albo Unique go zeruje.
local pasekLitosci, pasekNapis: TextLabel
local ustawPasek: (any) -> ()
do
	local PQ = Kit.Questy
	pasekLitosci = Male.pigulkaCzesc(stronaKuzni, PQ.PasekTor, { Name = "PasekLegendary", AnchorPoint = SRODEK, Position = Q(945, 727),
		Size = rozm(484, 44), ZIndex = 4, Visible = false })
	local wyp = Male.pigulkaCzesc(pasekLitosci, PQ.PasekZolty, { Name = "Fill", Size = UDim2.fromScale(0, 1), ZIndex = 5 })
	pasekNapis = Rama.napis(pasekLitosci, "", { Name = "Napis", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47),
		Size = UDim2.fromScale(0.92, 0.76), ZIndex = 7 }, 30, 3)
	ustawPasek = function(li: any)
		local jest = type(li) == "table" and type(li.ile) == "number" and type(li.prog) == "number" and li.prog > 0
		pasekLitosci.Visible = jest
		if not jest then
			return
		end
		local ile = math.clamp(li.ile, 0, li.prog)
		wyp.Visible = ile > 0
		-- nie węższe niż wysokość paska (okrągły koniec): 44 / 484
		wyp.Size = UDim2.fromScale(math.max(ile / li.prog, 44 / 484), 1)
		pasekNapis.Text = if ile + 1 >= li.prog then "LEGENDARY NEXT!"
			elseif telUklad then string.format("LEGENDARY %d/%d", ile, li.prog)
			else string.format("GUARANTEED LEGENDARY  %d / %d", ile, li.prog)
	end
end
local licznik = Rama.tresc(stronaKuzni, "", { Name = "Licznik", AnchorPoint = SRODEK, Position = Q(945, 776), Size = rozm(300, 32), TextColor3 = NIEB, ZIndex = 4 }, 28)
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
local siatkaLupu = new("UIGridLayout", { CellSize = rozm(112, 112), CellPadding = rozm(18, 24), SortOrder = Enum.SortOrder.LayoutOrder }, lup) -- Karol 18.12 (zadanie: Kuźnia na telefonie): referencja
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
	-- Karol 16.12, noc: bez zer na końcu („0.5%”, nie „0.50%”) — krótszy napis, większe litery na telefonie. Od 10% na
	-- telefonie i od 40% wszędzie liczby całe; niżej z jedną cyfrą po kropce, żeby było widać wzrost od jednej sztuki
	if p >= 40 or (telUklad and p >= 10) then
		return string.format("%.0f%%", p)
	end
	local t = string.format(if p < 1 then "%.2f" else "%.1f", p + 1e-6)
	return string.gsub(string.gsub(t, "0+$", ""), "%.$", "") .. "%"
end

-- D-283: stałe szanse (z serwera — odpowiedź „stan” i podgląd; z ochroną pierwszego wykucia i Epica po 10) i podgląd
local szanseTeraz: { [string]: number } = Dane.szanseStale()
local podgladNr = 0
-- Paweł 23.12.2026: „żeby gracz realnie widział wzrost szansy” — szansa wyższa niż bez wsadu świeci na zielono-żółto, a pigułka
-- podskakuje przy każdym wzroście. Liczby zawsze z odpowiedzi serwera, tymi samymi losuje wykucie.
local KOLOR_WZROSTU = Color3.fromRGB(214, 255, 120)
local KOLOR_SPADKU = Color3.fromRGB(255, 62, 62)
local pokazane: { [string]: number } = {}
local function rysujSzanse()
	local baza = if stan and type(stan.szanse) == "table" then stan.szanse else Dane.szanseStale()
	for i, rz in ipairs(Dane.RzadkosciKuzni) do
		local v = (szanseTeraz[rz.id] or 0) * 100
		local wzrost = i > 1 and v > (baza[rz.id] or 0) * 100 + 0.01
		szanseLbl[rz.id].Text = procent(v)
		-- Paweł 24.12 (pkt 16): szansa niższa niż bez wsadu (np. Common po dołożeniu składników) na czerwono; grubszy
		-- ciemny obrys, żeby czerwień była czytelna także na kolorowej pigułce
		local spadek = v < (baza[rz.id] or 0) * 100 - 0.01
		szanseLbl[rz.id].TextColor3 = if wzrost then KOLOR_WZROSTU elseif spadek then KOLOR_SPADKU else Color3.new(1, 1, 1)
		local obrys = szanseLbl[rz.id]:FindFirstChildOfClass("UIStroke")
		if obrys then
			obrys.Thickness = if spadek then 4 else 3
		end
		if wzrost and v > (pokazane[rz.id] or v) + 0.01 then
			local skok = pigulkiSzans[i]:FindFirstChild("Skok") :: UIScale
			skok.Scale = 1.16
			TS:Create(skok, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
		end
		pokazane[rz.id] = v
	end
end
-- jedna linijka pod gniazdami: ile składników brakuje albo „gotowe” — nigdy nazwa ani ikona przedmiotu (D-292)
-- D-323 (Paweł 22.12.2026): rzadkie składniki i składniki Strażnika podnoszą Legendary; Paweł 23.12: każda sztuka ponad
-- 4 też — linijka mówi, o ile podnosi Legendary cały wsad
local function pokazPodglad(_lista: any, sztuk: number, premia: number?)
	if sztuk <= 0 then
		podgladLbl.Text, podgladLbl.TextColor3 = "PUT INGREDIENTS IN", NIEB
	elseif sztuk < Dane.MIN then
		podgladLbl.Text, podgladLbl.TextColor3 = string.format("ADD %d MORE", Dane.MIN - sztuk), NIEB
	elseif type(premia) == "number" and premia > 0 then
		podgladLbl.Text, podgladLbl.TextColor3 = "LEGENDARY +" .. procent(premia) .. "!", Color3.fromRGB(255, 190, 70)
	else
		podgladLbl.Text, podgladLbl.TextColor3 = "READY! MORE = BETTER ODDS", ZIELONY_TXT
	end
end
-- pyta serwer o podgląd chwilę po ostatniej zmianie wsadu (limit zapytań kuźni: 1 / 0,25 s)
local function zamowPodglad(w: { [string]: number }, sztuk: number)
	podgladNr += 1
	local nr = podgladNr
	if sztuk < Dane.MIN or not Dostawca.podglad then
		-- D-323: bez pełnego wsadu szanse bez premii składników (inaczej zostałyby liczby poprzedniego wsadu)
		if stan and type(stan.szanse) == "table" and next(stan.szanse) ~= nil then
			szanseTeraz = stan.szanse
			rysujSzanse()
		end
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
				rysujSzanse()
			end
			pokazPodglad(odp.podglady or { odp.podglad }, sztuk, odp.premiaLegendary or odp.premiaSkladnikow)
		else
			pokazPodglad(nil, sztuk)
			if odp and odp.tekst and odp.powod ~= "za_szybko" and odp.powod ~= "zajety" then
				podgladLbl.TextColor3 = Color3.fromRGB(255, 150, 130)
				podgladLbl.Text = string.upper(tostring(odp.tekst))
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
	rysujSzanse()
	ustawPasek(stan and stan.litosc)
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
		local rzymska = Rama.napis(b, RZYMSKIE[s.pozycja or 0] or "", { Position = UDim2.fromScale(-0.08, -0.08), Size = UDim2.fromScale(0.5, 0.26),
			TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = if kr then kr.kolor else ZIELONY_TXT, ZIndex = 8 }, 24, 2.5)
		local ileLbl = Rama.napis(b, "x" .. Liczby.skrot(s.ile), { AnchorPoint = Vector2.new(1, 1), Position = UDim2.fromScale(1.06, 1.04), Size = UDim2.fromScale(0.6, 0.26),
			TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 8 }, 22, 2.5)
		if telUklad then
			-- Karol 18.12 (zadanie: Kuźnia na telefonie): pozycja w krainie i liczba sztuk stałym rozmiarem (≥ 11 px ekranu)
			OknoTelefon.napisStaly(rzymska, OknoTelefon.PX, OknoTelefon.PX_MIN, { Position = UDim2.fromOffset(-8, -12), Size = rozm(76, 44) })
			OknoTelefon.napisStaly(ileLbl, OknoTelefon.PX, OknoTelefon.PX_MIN, { Position = UDim2.new(1, 8, 1, 8), Size = rozm(118, 44) })
		end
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

-- ARMOR: menu kołowe wokół zakładki — pole na każdy rodzaj zbroi. Styl Candy Sky (playtest #15, Paweł 15.12):
-- błękitny pierścień i ikony zbroi z arkusza KuzniaMenuCandy; bez wgranych grafik — dawne ciemne menu z sylwetkami
-- Karol 18.12 (zadanie: menu ARMOR na telefonie): nazwana funkcja — woła ją zakładka ARMOR i OknoMiejsca „kuznia_armor”
local function menuZbroi(t: any)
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
		menuZbroi(t)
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
-- Karol 18.12 (zadanie: tabela „?” kuźni na telefonie): nazwana funkcja — woła ją „?” i OknoMiejsca „kuznia_szanse”
local function pokazSzanse()
	if not stan then
		return
	end
	local wiersze: { any } = { { tekst = "More ingredients = better odds. Rare and Guardian ones from the same land add even more LEGENDARY", opis = true },
		{ tekst = "RARITY OF THE ITEM" } } -- D-323 (dawniej „Same odds for every forge”)
	for _, rz in ipairs(Dane.RzadkosciKuzni) do
		table.insert(wiersze, { tekst = if rz.id == "Unique" then "UNIQUE — ???" else rz.nazwa, procent = szanseTeraz[rz.id] or 0, kolor = rz.kolor })
	end
	table.insert(wiersze, { tekst = "WHICH ITEM" })
	table.insert(wiersze, { tekst = "Your best ingredient picks the item: loot from farther in a land (and its guardian) gives a better one", opis = true })
	table.insert(wiersze, { tekst = "Each ingredient over 4 also adds a chance for the next, better item", opis = true })
	table.insert(wiersze, { tekst = "Never above your level — then the best item you can wear", opis = true })
	L.tabelaSzans(scena, nil, "REAL ODDS", wiersze)
end
pytajnik.Activated:Connect(pokazSzanse)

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
	-- Karol 25.12 (zadanie: wielki przegląd przed premierą): przedmiot = id, żeby model wczytał się w czasie kucia
	L.scenka("start", "kuznia", { czas = L.CZAS_BEBNA, rodzaj = rodzaj, przedmiot = w.przedmiot.id, slot = w.przedmiot.slot, gui = gui, kolory = kolory })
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
				-- Paweł 26.12: z oceną i rozrzutem broni, czyli te same liczby co karta przedmiotu i ulepszarka
				od, doo = Podpowiedz.obrazeniaBroni(Podpowiedz.wWalce("bron", w.przedmiot.staty.bron or 0),
					w.przedmiot.mnoznikCiosu, w.przedmiot.rozrzut)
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
				-- D-312 (Paweł 20.12.2026): auto-sprzedaż z okna opcji — przedmiot poniżej wybranej rzadkości (nie nowy, nie
				-- założony, bez oceny S+) idzie od razu na sprzedaż zwykłym żądaniem „sprzedaj” i nie trafia do plecaka
				local autoSprzedany, autoRybki = false, 0
				if Dostawca == Serwer then
					autoSprzedany, autoRybki = AutoSprzedaz.wykuty(w.przedmiot, w.nowy)
				end
				-- OK na karcie: przedmiot ląduje w plecaku (zakładka ITEMS); pełny plecak — napis zamiast cichej straty
				if autoSprzedany then
					task.delay(0.35, say, "AUTO-SOLD: " .. string.upper(w.przedmiot.nazwa) .. "  +" .. Liczby.skrot(autoRybki))
				elseif Ekwipunek and not Ekwipunek.zKuzni(w.przedmiot) then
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

------------------------------------------------------------ Karol 18.12 (zadanie: Kuźnia na telefonie): układ na telefon
-- Wzór: okno maga (OknoEnchanteraClient, ukladTelefonu). Okno maleje na Galaxy A06 do ok. 0,31, więc napisy mają tu
-- ≥ 36 px projektu (≥ 11 px ekranu), a przyciski ≥ 104 px (≥ 32 px). Rama: zakładki FORGE / UPGRADE jako wysokie
-- pigułki 212 × 104, X 112 px, większy licznik Rybek z większym „+”, większy komunikat. FORGE: WEAPONS / ARMOR po
-- 212 × 104 nad katalogiem (katalog niższy, przewija się), większe „Found x / y”; środek ciaśniej w pionie — mniejsza
-- sylwetka, gniazda 104 px, pigułki szans 104 × 54, pasek do Legendary 540 × 54, większy licznik, FORGE i „?” po 104 px wysokości; LOOT: pozycja
-- w krainie i liczba sztuk stałym rozmiarem, większe odstępy rzędów. Strona UPGRADE: układ telefonu OknoUlepszania (ten
-- sam co UPGRADE biżuterii u maga). Układ wybiera się przy otwarciu okna; na komputerze bez zmian (OknoTelefon
-- przywraca pierwotne wartości).
local TelRama = OknoTelefon.nowy()
local function ukladTelefonu()
	local tel = OknoTelefon.telefon()
	if tel == telUklad then
		return
	end
	telUklad = tel
	TelRama:przywroc()
	if tel then
		local PX, MIN = OknoTelefon.PX, OknoTelefon.PX_MIN
		TelRama.aktywny = true
		-- zakładka z grafiki pigułki rozciągana 9-polowo (jak u maga), napis 40 px
		local function zakladkaTel(b: ImageButton, t: TextLabel, pos: UDim2)
			TelRama:ustaw(b, { Position = pos, Size = rozm(212, 104), ScaleType = Enum.ScaleType.Slice, SliceCenter = Rect.new(59, 59, 346, 61),
				SliceScale = 104 / 120 })
			TelRama:napis(t, 40, MIN, { Position = UDim2.fromScale(0.5, 0.48), Size = rozm(196, 60) })
		end
		zakladkaTel(tabForge, tabForgeLbl, P(206, 141))
		zakladkaTel(tabUpgrade, tabUpgradeLbl, P(424, 141))
		TelRama:ustaw(r.zamknijPrzycisk, { Size = rozm(112, 112) })
		local rybki = panel:FindFirstChild("Rybki")
		if rybki then
			TelRama:ustaw(rybki, { Position = P(1512, 133), Size = rozm(330, 97) })
			TelRama:napis(rybki:FindFirstChild("Liczba"), 44, MIN, { Size = rozm(160, 62) })
			TelRama:ustaw(rybki:FindFirstChild("Plus"), { Size = rozm(104, 110) })
		end
		TelRama:napis(toast, 40, MIN, { Size = rozm(1200, 52) })
		-- FORGE, lewy panel: WEAPONS / ARMOR, katalog, „Found x / y”
		zakladkaTel(tabs.Weapons.b, tabs.Weapons.t, Q(313, 298))
		zakladkaTel(tabs.Armor.b, tabs.Armor.t, Q(529, 298))
		TelRama:ustaw(katalog, { Position = Q(207, 360), Size = rozm(428, 476), ScrollBarThickness = 14 })
		TelRama:napis(znalezione, PX, MIN, { Position = Q(421, 878), Size = rozm(410, 46) })
		-- środek: sylwetka, rodzaj, gniazda, podpowiedź, szanse, licznik, FORGE i „?”
		-- (Paweł 23.12: wszystko wyżej i sylwetka mniejsza, żeby zmieścić i szanse, i pasek do Legendary)
		TelRama:ustaw(sylwetka, { Position = Q(945, 312), Size = rozm(140, 140) })
		TelRama:ustaw(znakSylwetki, { Position = Q(951, 305), Size = rozm(92, 92) })
		TelRama:napis(rodzajLbl, 40, MIN, { Position = Q(945, 408), Size = rozm(540, 48) })
		for i, ui in ipairs(gniazdaUI) do
			TelRama:ustaw(ui.b, { Position = Q(945 + (i - (Dane.SLOTY + 1) / 2) * 120, 488), Size = rozm(104, 104) })
			TelRama:napis(ui.n, PX, MIN, { Position = UDim2.fromScale(0.97, 0.84), Size = rozm(84, 42) })
		end
		TelRama:napis(podgladLbl, PX, MIN, { Position = Q(945, 567), Size = rozm(500, 46) })
		local n = #pigulkiSzans
		for i, p in ipairs(pigulkiSzans) do
			TelRama:ustaw(p, { Position = Q(945 + (i - (n + 1) / 2) * 100, 622), Size = rozm(96, 54) })
		end
		for _, l in pairs(szanseLbl) do
			TelRama:napis(l, PX, MIN, { Size = rozm(90, 48) })
		end
		TelRama:ustaw(pasekLitosci, { Position = Q(945, 683), Size = rozm(496, 54) })
		TelRama:napis(pasekNapis, PX, MIN, { Size = rozm(456, 46) })
		TelRama:napis(licznik, PX, MIN, { Position = Q(945, 740), Size = rozm(440, 44) })
		TelRama:ustaw(forgeBtn, { Position = Q(876, 826), Size = rozm(392, 104) })
		TelRama:ustaw(pytajnik, { Position = Q(1150, 826), Size = rozm(104, 104) })
		-- LOOT: napisy kafli rysuje rysujListy (telUklad); tu pasek przewijania i odstęp rzędów na większe napisy
		TelRama:ustaw(lup, { ScrollBarThickness = 14 })
		TelRama:ustaw(siatkaLupu, { CellPadding = rozm(18, 34) })
	end
	Ulepszanie.uklad(tel)
end

------------------------------------------------------------ otwieranie i zamykanie
local function open()
	if r.otwarte() then
		return
	end
	pokazOkno(true)
	ukladTelefonu() -- Karol 18.12 (zadanie: Kuźnia na telefonie)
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
-- Karol 18.12 (zadanie: Kuźnia na telefonie): OknoMiejsca „kuznia” otwiera kuźnię na FORGE, „ulepszanie_kuzni” — wprost
-- na UPGRADE (jak „ulepszanie_bizuterii” u maga); próba okien na telefonie otwiera tak obie strony bez klikania
task.spawn(function()
	local okna = RS:WaitForChild("OknoMiejsca", 120)
	if okna and okna:IsA("BindableEvent") then
		okna.Event:Connect(function(id)
			if id == "kuznia" or id == "ulepszanie_kuzni" then
				open()
				przelacz(id == "ulepszanie_kuzni", true)
			elseif (id == "kuznia_szanse" or id == "kuznia_armor") and not zajete then
				-- Karol 18.12 (zadanie: okienka kuźni na telefonie): „?” i menu ARMOR bez klikania (próba okienek na telefonie)
				open()
				przelacz(false, true)
				if id == "kuznia_armor" then
					task.wait(0.4) -- menu liczy środek zakładki z jej położenia na ekranie (po animacji otwarcia okna)
					menuZbroi(tabs.Armor)
				else
					local t0 = os.clock()
					while not stan and os.clock() - t0 < 5 do
						task.wait(0.1)
					end
					pokazSzanse()
				end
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
