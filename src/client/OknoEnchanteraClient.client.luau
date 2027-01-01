--[[
	OknoEnchanteraClient — okno enchantera: zaklinanie broni. Wygląd Candy Sky według makiet 30–35 (9.12.2026):
	rama CandyRama, części Shared.CandyKit.Kuznia (tools/kuznia_enchanter_candy_czesci.py).

	- Lewy panel YOUR WEAPONS: bronie gracza w ramkach rzadkości (ikonka zaklęcia w rogu), puste kafle do 12,
	  pod spodem „WEAPONS ONLY · N owned”. Kliknięcie kładzie broń na stół; prawy przycisk / przytrzymanie — menu kołowe.
	- Środek: fioletowa scena ze stołem i kręgiem runicznym (EncScena), broń unosi się nad kręgiem, nazwa i ENCHANT
	  (od 14.12 z ceną w Rybkach broni na stole).
	- Prawa strona: CURRENT SPELL (ikona, nazwa z tierem, rzadkość, opis, „a new spell replaces it”) i SPELL CHANCES
	  (szanse rzadkości zaklęcia), pod nimi ODDS (prawdziwe szanse, makieta 30: karty WHICH SPELL i WHICH TIER, monety
	  tierów, karta o szczęściu) i SPELLS (księga zaklęć, makieta 31: dwie kolumny kart z paskiem rzadkości i monetami).
	- ENCHANT: okno znika, gra scenka maga, bęben z zaklęciami na pigułkach ich rzadkości, rzadkie trafienie, karta.
	Zakładki ENCHANT | JEWELRY | UPGRADE — trzecia (Karol 16.12.2026 wieczór, D-292): ulepszanie ocen statystyk biżuterii
	na kole F–SSS, to samo okno co UPGRADE u kowala (UlepszanieBizuterii → OknoUlepszania). Zmiana zakładki najpierw
	wczytuje dane nowej strony, a dopiero potem podmienia widok (bez migania pustej strony).
	Dane z serwera (KuzniaSerwer.enchanter), a gdy go nie ma — z atrapy. Otwieranie: HUD „Enchanter”, E przy magu
	(OknoMiejsca „enchanter”), w Studio klawisz L. Zamykanie: X, Esc, kliknięcie tła (nie w trakcie zaklinania).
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
local Dane = require(Shared:WaitForChild("KuzniaDane"))
-- dostawca: PRAWDZIWY serwer enchantera (ReplicatedStorage/Enchanter, swiat/kuznia), a gdy go nie ma — atrapa (Paweł 2.12)
local Atrapa = require(script.Parent:WaitForChild("KuzniaAtrapa"))
local Serwer = require(script.Parent:WaitForChild("KuzniaSerwer")) :: any
local Dostawca: any = if Serwer.dostepny() then Serwer.enchanter else Atrapa
task.spawn(function()
	if Dostawca == Atrapa and Serwer.dostepny(60) then
		Dostawca = Serwer.enchanter
	end
end)
local Menu = require(script.Parent:WaitForChild("MenuKolowe"))
local Icons, new = L.Icons, L.new
local KZ = Kit.Kuznia
local SRODEK = Vector2.new(0.5, 0.5)
local NIEB = Rama.NIEB_TXT
local GRANAT = Rama.GRANAT
local function rozm(w: number, h: number): UDim2
	return UDim2.fromOffset(w, h)
end
local SKROT_RZ = { Common = "COMMON", Rare = "RARE", Epic = "EPIC", Legendary = "LEGEND", Unique = "UNIQUE" }

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("OknoEnchantera")

local wybrany: number? = nil
local zajete = false
local przedmioty: { any } = {}

------------------------------------------------------------ rama
local r = Rama.zbuduj(gui, { tytul = "ENCHANTER", licznikRybek = true, czyMozna = function()
	return not zajete
end })
local panel, P = r.panel, r.P
local holder = panel.Parent :: Frame
local scena = new("Frame", { Name = "Scena", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 10 }, gui)
local function pokazOkno(widac: boolean)
	holder.Visible = widac
	local b = gui:FindFirstChild("Backdrop")
	if b then
		(b :: GuiObject).Visible = widac
	end
end

local toast = Rama.napis(panel, "", { AnchorPoint = SRODEK, Position = P(960, 988), Size = rozm(900, 40), TextColor3 = Color3.fromRGB(255, 150, 130),
	TextTransparency = 1, ZIndex = 30 }, 32, 3)
local toastStroke = toast:FindFirstChildOfClass("UIStroke") :: UIStroke
toastStroke.Transparency = 1
local toastId = 0
-- części ramy i toast zostają na obu zakładkach; reszta dzieci panelu (zbudowana niżej) to strona ENCHANT
local wspolne: { [Instance]: boolean } = {}
for _, c in ipairs(panel:GetChildren()) do
	wspolne[c] = true
end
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

------------------------------------------------------------ lewy panel: bronie gracza
Rama.plytka(panel, KZ.Panel, { Position = P(196, 236), Size = rozm(454, 696), ZIndex = 3 }, 40, 0.7)
Rama.napis(panel, "YOUR WEAPONS", { AnchorPoint = SRODEK, Position = P(423, 272), Size = rozm(400, 46), ZIndex = 4 }, 40, 3.5)
local lista = new("ScrollingFrame", { Name = "Przedmioty", BackgroundTransparency = 1, BorderSizePixel = 0, Position = P(208, 312),
	Size = rozm(436, 548), CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollBarThickness = 6,
	ScrollBarImageColor3 = NIEB, ZIndex = 4 }, panel)
local siatkaBroni = new("UIGridLayout", { CellSize = rozm(96, 96), CellPadding = rozm(11, 11), SortOrder = Enum.SortOrder.LayoutOrder }, lista)
new("UIPadding", { PaddingLeft = UDim.new(0, 6), PaddingTop = UDim.new(0, 6), PaddingBottom = UDim.new(0, 6) }, lista)
-- miętowa pigułka podpowiedzi z arkusza (KuzInfo)
local stopka = Rama.plytka(panel, KZ.Info, { Position = P(226, 874), Size = rozm(394, 46), ZIndex = 4 }, nil, 46 / KZ.Info[3])
local stopkaLbl = Rama.tresc(stopka, "", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, -40, 0, 26),
	TextColor3 = Color3.fromRGB(40, 120, 50), ZIndex = 5 }, 22)

------------------------------------------------------------ środek: fioletowa scena ze stołem i kręgiem
-- fioletowa płyta z arkusza (EncFiolet, 9-slice), w niej obraz sceny z zaokrąglonymi rogami
local fiolet = Rama.plytka(panel, KZ.Fiolet, { Name = "Stol", Position = P(668, 236), Size = rozm(672, 696), ZIndex = 3 }, 56, 0.6)
local SC = KZ.Scena
local scenaImg = new("ImageLabel", { Name = "Scena", BackgroundTransparency = 1, Image = SC[1], ScaleType = Enum.ScaleType.Stretch, Position = UDim2.fromOffset(14, 14),
	Size = rozm(644, 644 * SC[3] / SC[2]), ZIndex = 3 }, fiolet)
new("UICorner", { CornerRadius = UDim.new(0, 24) }, scenaImg)
-- krąg runiczny „oddycha” pod bronią: miękka poświata pulsuje
local krag = new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.KuzniaPoswiata or "", ImageColor3 = Color3.fromRGB(120, 240, 255),
	ImageTransparency = 0.55, AnchorPoint = SRODEK, Position = P(1004, 400), Size = rozm(300, 300), ZIndex = 4 }, panel)
TS:Create(krag, TweenInfo.new(1.4, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { ImageTransparency = 0.2, Size = rozm(340, 340) }):Play()
-- broń unosi się nad stołem (lekkie kołysanie w górę i w dół)
local uniesienie = new("Frame", { BackgroundTransparency = 1, AnchorPoint = SRODEK, Position = P(1004, 400), Size = rozm(170, 170), ZIndex = 5 }, panel)
TS:Create(uniesienie, TweenInfo.new(1.6, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Position = P(1004, 388) }):Play()
local slot = new("TextButton", { Name = "Slot", Text = "", AutoButtonColor = false, BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 5 }, uniesienie)
local slotHint = Rama.napis(panel, "PUT A WEAPON HERE", { AnchorPoint = SRODEK, Position = P(1004, 400), Size = rozm(420, 40), TextColor3 = Color3.fromRGB(190, 245, 255),
	ZIndex = 6 }, 34, 3)
local nazwaLbl = Rama.napis(panel, "", { AnchorPoint = SRODEK, Position = P(1004, 688), Size = rozm(620, 58), TextColor3 = Color3.fromRGB(120, 190, 255), ZIndex = 5 }, 50, 4)
local EG = KZ.Guzik
local guzik = new("ImageButton", { Name = "Enchant", BackgroundTransparency = 1, Image = EG[1], ScaleType = Enum.ScaleType.Fit, AutoButtonColor = false,
	AnchorPoint = SRODEK, Position = P(1004, 812), Size = rozm(460, 460 * EG[3] / EG[2]), ZIndex = 5 }, panel)
local guzikLbl = Rama.napis(guzik, "ENCHANT", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.fromScale(0.62, 0.6), ZIndex = 6 }, 56, 4.5)
Rama.sprezyna(guzik)
-- Cena zaklęcia w Rybkach na guziku (Paweł 14.12.2026, playtest #31: „u kowala nie pokazuje rybek oraz u maga tak samo,
-- ile trzeba za wykucie, enchant”): napis ENCHANT w lewo, z prawej liczba (Liczby.skrot) i rybka z HUD (Kit.Menu.Rybka).
-- Cena to `koszt` broni z odpowiedzi „stan” serwera enchantera (L.planZaklecia — ta sama stawka koszty.zaklecie, którą
-- serwer pobiera); bez broni na stole albo w atrapie — sam napis. Za mało Rybek (atrybut Gold) — liczba czerwona.
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local guzikCena = Rama.napis(guzik, "", { Name = "Cena", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromScale(0.83, 0.47),
	Size = UDim2.fromScale(0.2, 0.52), TextXAlignment = Enum.TextXAlignment.Right, Visible = false, ZIndex = 6 }, 40, 3)
local guzikRybka = new("ImageLabel", { Name = "Rybka", BackgroundTransparency = 1, Image = Kit.Menu.Rybka, ScaleType = Enum.ScaleType.Fit,
	AnchorPoint = SRODEK, Position = UDim2.fromScale(0.89, 0.47), Size = UDim2.fromScale(0.11, 0.62), Visible = false, ZIndex = 6 }, guzik)
local kosztZaklecia: number? = nil
local function ustawCeneZaklecia(koszt: number?)
	kosztZaklecia = koszt
	local jest = koszt ~= nil
	guzikCena.Visible, guzikRybka.Visible = jest, jest
	guzikLbl.Position = if jest then UDim2.fromScale(0.38, 0.46) else UDim2.fromScale(0.5, 0.46)
	guzikLbl.Size = if jest then UDim2.fromScale(0.5, 0.6) else UDim2.fromScale(0.62, 0.6)
	if koszt then
		guzikCena.Text = Liczby.skrot(koszt)
		local ma = tonumber(player:GetAttribute("Gold")) or 0
		guzikCena.TextColor3 = if ma < koszt then Color3.fromRGB(255, 90, 90) else Color3.new(1, 1, 1)
	end
end
player:GetAttributeChangedSignal("Gold"):Connect(function()
	ustawCeneZaklecia(kosztZaklecia)
end)

------------------------------------------------------------ prawa strona: obecne zaklęcie, szanse, ODDS, SPELLS
local function karta(y0: number, y1: number, naglowek: string): (GuiObject, GuiObject)
	local k = L.bialaKarta(panel, { Position = P(1364, y0), Size = rozm(350, y1 - y0), ZIndex = 4 })
	local n = L.pigulkaNaglowka(panel, naglowek, { AnchorPoint = SRODEK, Position = P(1539, y0 - 6), Size = rozm(250, 46), ZIndex = 6 }, 24)
	return k, n
end
-- treść kart ciaśniej niż na makiecie: ostatnia linia nie może wchodzić na ramkę karty (glitch z podglądu 9.12)
local kartaZaklecia, naglowekZaklecia = karta(262, 588, "CURRENT SPELL") -- Karol 18.12 (zadanie: Enchanter na telefonie): referencje
local kartaSzans, naglowekSzans = karta(630, 800, "SPELL CHANCES")
local zakIkona = new("Frame", { BackgroundTransparency = 1, AnchorPoint = SRODEK, Position = P(1539, 350), Size = rozm(108, 108), ZIndex = 5 }, panel)
local zakNazwa = Rama.napis(panel, "", { AnchorPoint = SRODEK, Position = P(1539, 436), Size = rozm(300, 44), ZIndex = 5 }, 40, 3.5)
local zakRzadkosc = L.pigulkaKolor(panel, "", Color3.new(1, 1, 1), { AnchorPoint = SRODEK, Position = P(1539, 476), Size = rozm(220, 30), ZIndex = 5 }, 18)
local zakOpis = Rama.tresc(panel, "", { AnchorPoint = SRODEK, Position = P(1539, 510), Size = rozm(296, 26), TextColor3 = GRANAT, ZIndex = 5 }, 22)
local zakPodpis = Rama.tresc(panel, "A new spell replaces it", { AnchorPoint = SRODEK, Position = P(1539, 540), Size = rozm(280, 20), TextColor3 = NIEB,
	ZIndex = 5 }, 18)
local i = 0
local pigulkiSzans: { GuiObject } = {} -- Karol 18.12 (zadanie: Enchanter na telefonie)
for _, rz in ipairs(Dane.Rzadkosci) do
	local udzial = Dane.SzanseRzadkosciZaklec[rz.id]
	if udzial then
		local x, y = 1458 + (i % 2) * 162, 684 + (i // 2) * 58
		table.insert(pigulkiSzans, L.pigulkaKolor(panel, string.format("%s %d%%", SKROT_RZ[rz.id] or string.upper(rz.id), math.floor(udzial * 100 + 0.5)), rz.kolor,
			{ AnchorPoint = SRODEK, Position = P(x, y), Size = rozm(148, 42), ZIndex = 5 }, 20))
		i += 1
	end
end
local podpisyGuzikow: { [ImageButton]: TextLabel } = {} -- Karol 18.12 (zadanie: Enchanter na telefonie)
local function okraglyGuzik(x: number, czesc: any, podpis: string): ImageButton
	local b = new("ImageButton", { BackgroundTransparency = 1, Image = czesc[1], ScaleType = Enum.ScaleType.Fit, AutoButtonColor = false, AnchorPoint = SRODEK,
		Position = P(x, 852), Size = rozm(88, 88), ZIndex = 5 }, panel)
	podpisyGuzikow[b] = Rama.napis(panel, podpis, { AnchorPoint = SRODEK, Position = P(x, 914), Size = rozm(140, 28), ZIndex = 5 }, 24, 2.5)
	Rama.sprezyna(b)
	return b
end
local pytajnik = okraglyGuzik(1462, KZ.GuzikNiebieski, "ODDS")
Rama.napis(pytajnik, "?", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.6, 0.6), ZIndex = 6 }, 50, 3.5)
local ksiega = okraglyGuzik(1616, KZ.GuzikFioletowy, "SPELLS")
new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.EnchanterKsiega or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
	Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.64, 0.64), ZIndex = 6 }, ksiega)

------------------------------------------------------------ zakładki ENCHANT | JEWELRY (biżuteria z sakiew, D-271)
local stronaEnchant: { GuiObject } = {}
for _, c in ipairs(panel:GetChildren()) do
	if not wspolne[c] and c:IsA("GuiObject") then
		table.insert(stronaEnchant, c)
	end
end
local Bizu = require(script.Parent:WaitForChild("StronaBizuterii")) :: any
local bizu = Bizu.zbuduj({ panel = panel, P = P, scena = scena, pokazOkno = pokazOkno, say = say,
	zajete = function()
		return zajete
	end,
	ustawZajete = function(v: boolean)
		zajete = v
	end })
-- D-292: strona UPGRADE biżuterii (ten sam moduł co UPGRADE u kowala)
local naStronie = "enchant" -- "enchant" | "bizuteria" | "ulepszanie"
local ulepszanieBiz = require(script.Parent:WaitForChild("UlepszanieBizuterii")).zbuduj({
	panel = panel, P = P, scena = scena, L = L, Dane = Dane, say = say,
	zajete = function(v: boolean?): boolean
		if v ~= nil then
			zajete = v
		end
		return zajete
	end,
	widoczna = function(): boolean
		return r.otwarte() and naStronie == "ulepszanie"
	end,
})
-- trzy zakładki obok siebie na płycie okna, przed banerem tytułu (baner zaczyna się na x ≈ 623 makiety): węższe niż
-- dwie dawne (214 → 160), napis 28 px
local function zakladkaGuzik(tekst: string, pos: UDim2): ImageButton
	local b = new("ImageButton", { BackgroundTransparency = 1, Image = Kit.Drzewko.ZakladkaNiebieska, ScaleType = Enum.ScaleType.Fit, AutoButtonColor = false,
		AnchorPoint = SRODEK, Position = pos, Size = rozm(160, 52), ZIndex = 6, Visible = false }, panel)
	Rama.napis(b, tekst, { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.82, 0.6), ZIndex = 7 }, 28, 3)
	Rama.sprezyna(b)
	return b
end
-- 14.12.2026 (#18.1: „zakładki ENCHANT / JEWELRY przyklejone do ramki”): 10 px wyżej (y 143 → 133), jak w kuźni
local tabEnchant = zakladkaGuzik("ENCHANT", P(200, 133))
local tabJewelry = zakladkaGuzik("JEWELRY", P(372, 133))
local tabUpgrade = zakladkaGuzik("UPGRADE", P(544, 133))
local naBizuterii = false -- strona JEWELRY albo UPGRADE (elementy enchantu schowane)
local ukladTel = false -- Karol 18.12 (zadanie: Biżuteria na telefonie): okno w układzie telefonu (ukladTelefonu niżej)
-- Paweł 22.12 (uwaga Karola: na szansach biżuterii leżało „COMMON - TIER I” i „A new spell replaces it”): elementy strony
-- ENCHANT zależne od broni widać tylko na tej stronie — jedno miejsce dla zmiany zakładki i dla rysuj()
local maBron, maZaklecie = false, false
local function widocznoscZaklecia()
	slotHint.Visible = not naBizuterii and not maBron
	zakRzadkosc.Visible = not naBizuterii and maZaklecie
	zakPodpis.Visible = not naBizuterii and maZaklecie and not ukladTel -- Karol 18.12: na telefonie bez dopisku
end
local tytulLbl = panel:FindFirstChild("Title") :: TextLabel?
local TYTUL = { enchant = "ENCHANTER", bizuteria = "JEWELRY", ulepszanie = "UPGRADE" }
local zmiana = 0
-- strona: "enchant" | "bizuteria" | "ulepszanie" (dawne wywołania: true = JEWELRY, false = ENCHANT)
local function ustawStrone(strona: any)
	if strona == true then
		strona = "bizuteria"
	elseif strona == false or strona == nil then
		strona = "enchant"
	end
	if strona ~= "enchant" and not Bizu.dostepna() then
		strona = "enchant"
	end
	zmiana += 1
	local moja = zmiana
	naStronie = strona
	naBizuterii = strona ~= "enchant"
	tabEnchant.Image = if strona == "enchant" then Kit.Drzewko.ZakladkaZolta else Kit.Drzewko.ZakladkaNiebieska
	tabJewelry.Image = if strona == "bizuteria" then Kit.Drzewko.ZakladkaZolta else Kit.Drzewko.ZakladkaNiebieska
	tabUpgrade.Image = if strona == "ulepszanie" then Kit.Drzewko.ZakladkaZolta else Kit.Drzewko.ZakladkaNiebieska
	if tytulLbl then
		tytulLbl.Text = TYTUL[strona]
	end
	-- najpierw wczytanie nowej strony (dane z serwera), potem jedna podmiana widoku w tej samej klatce
	if strona == "bizuteria" then
		bizu.pokaz()
	elseif strona == "ulepszanie" then
		ulepszanieBiz.pokaz()
	end
	if moja ~= zmiana then
		return -- w trakcie wczytywania gracz wybrał inną zakładkę
	end
	if strona ~= "bizuteria" then
		bizu.ukryj()
	end
	if strona ~= "ulepszanie" then
		ulepszanieBiz.ukryj()
	end
	for _, c in ipairs(stronaEnchant) do
		c.Visible = strona == "enchant"
	end
	widocznoscZaklecia()
end
local function naZakladke(strona: string)
	if not zajete and naStronie ~= strona then
		L.sound("tick", 0.3, 1.1)
		ustawStrone(strona)
	end
end
tabEnchant.Activated:Connect(function()
	naZakladke("enchant")
end)
tabJewelry.Activated:Connect(function()
	naZakladke("bizuteria")
end)
tabUpgrade.Activated:Connect(function()
	naZakladke("ulepszanie")
end)

-- Karol 18.12 (zadanie: Biżuteria na telefonie): rama okna na telefonie (wzór: pilot SKILLS) — zakładki ENCHANT /
-- JEWELRY / UPGRADE jako wysokie pigułki 176 × 106 px projektu (napis ok. 12 px ekranu), X 112 px, większy licznik
-- Rybek z większym polem „+”, większy toast; strony JEWELRY i UPGRADE mają własny układ (uklad(telefon)).
-- Układ wybiera się przy otwarciu okna; na komputerze bez zmian (OknoTelefon przywraca pierwotne wartości).
local OknoTelefon = require(script.Parent:WaitForChild("OknoTelefon")) :: any
local TelRama = OknoTelefon.nowy()
local function ukladTelefonu()
	local tel = OknoTelefon.telefon()
	if tel == ukladTel then
		return
	end
	ukladTel = tel
	TelRama:przywroc()
	if tel then
		TelRama.aktywny = true
		for i, b in ipairs({ tabEnchant, tabJewelry, tabUpgrade }) do
			TelRama:ustaw(b, { Position = P(188 + (i - 1) * 178, 141), Size = rozm(176, 106), ScaleType = Enum.ScaleType.Slice,
				SliceCenter = Rect.new(59, 59, 346, 61), SliceScale = 106 / 120 })
			TelRama:napis(b:FindFirstChildOfClass("TextLabel"), 38, OknoTelefon.PX_MIN, { Position = UDim2.fromScale(0.5, 0.48),
				Size = rozm(170, 58) })
		end
		TelRama:ustaw(r.zamknijPrzycisk, { Size = rozm(112, 112) })
		local rybki = panel:FindFirstChild("Rybki")
		if rybki then
			TelRama:ustaw(rybki, { Position = P(1512, 133), Size = rozm(330, 97) })
			TelRama:napis(rybki:FindFirstChild("Liczba"), 44, OknoTelefon.PX_MIN, { Size = rozm(160, 62) })
			TelRama:ustaw(rybki:FindFirstChild("Plus"), { Size = rozm(104, 110) })
		end
		TelRama:napis(toast, 40, OknoTelefon.PX_MIN, { Size = rozm(1200, 52) })
		-- Karol 18.12 (zadanie: Enchanter na telefonie): strona ENCHANT — kafle broni 124 px po trzy, wyższy ENCHANT
		-- (≥ 32 px ekranu), karta CURRENT SPELL z ikoną, nazwą, rzadkością i opisem w dwóch liniach (bez dopisku „A new
		-- spell replaces it” — mówi to księga SPELLS), szanse rzadkości w jednej kolumnie, ODDS i SPELLS po 104 px
		local PX, MIN = OknoTelefon.PX, OknoTelefon.PX_MIN
		TelRama:ustaw(lista, { ScrollBarThickness = 14 })
		TelRama:ustaw(siatkaBroni, { CellSize = rozm(124, 124), CellPadding = rozm(10, 10) })
		TelRama:ustaw(stopka, { Position = P(208, 872), Size = rozm(430, 52), SliceScale = 52 / KZ.Info[3] })
		TelRama:napis(stopkaLbl, PX, MIN, { Size = rozm(404, 46) })
		TelRama:napis(slotHint, 40, MIN, { Size = rozm(560, 52) })
		TelRama:napis(nazwaLbl, 48, MIN, { Size = rozm(630, 60) })
		TelRama:ustaw(guzik, { Size = rozm(580, 104) })
		TelRama:napis(guzikLbl, 54, 40)
		TelRama:napis(guzikCena, 44, MIN)
		TelRama:ustaw(kartaZaklecia, { Size = rozm(350, 286) })
		TelRama:ustaw(kartaSzans, { Position = P(1364, 584), Size = rozm(350, 214) })
		TelRama:ustaw(naglowekSzans, { Position = P(1539, 578) })
		for _, n in ipairs({ naglowekZaklecia, naglowekSzans }) do
			TelRama:ustaw(n, { Size = rozm(334, 58) })
			TelRama:napis(n:FindFirstChildOfClass("TextLabel"), PX, MIN, { Size = rozm(312, 50) })
		end
		TelRama:ustaw(zakIkona, { Position = P(1539, 318), Size = rozm(84, 84) })
		TelRama:napis(zakNazwa, 40, MIN, { Position = P(1539, 382), Size = rozm(330, 46) })
		TelRama:ustaw(zakRzadkosc, { Position = P(1539, 428), Size = rozm(300, 44) })
		TelRama:napis(zakRzadkosc:FindFirstChild("Napis"), 36, MIN, { Size = rozm(280, 42) })
		TelRama:napis(zakOpis, PX, MIN, { Position = P(1539, 497), Size = rozm(330, 86), TextWrapped = true })
		for k, p in ipairs(pigulkiSzans) do
			TelRama:ustaw(p, { Position = P(1539, 632 + (k - 1) * 46), Size = rozm(300, 44) })
			TelRama:napis(p:FindFirstChild("Napis"), 36, MIN, { Size = rozm(280, 42) })
		end
		for k, b in ipairs({ pytajnik, ksiega }) do
			local x = 1452 + (k - 1) * 174
			TelRama:ustaw(b, { Position = P(x, 852), Size = rozm(104, 104) })
			TelRama:napis(podpisyGuzikow[b], PX, MIN, { Position = P(x, 922), Size = rozm(170, 40) })
		end
	end
	bizu.uklad(tel)
	ulepszanieBiz.uklad(tel)
end
-- zakładki widać tylko, gdy serwer biżuterii działa (ReplicatedStorage/Bizuteria)
task.spawn(function()
	if RS:WaitForChild("Bizuteria", 60) then
		tabEnchant.Visible, tabJewelry.Visible, tabUpgrade.Visible = true, true, true
		ustawStrone(naStronie)
	end
end)

------------------------------------------------------------ rysowanie
local podpisSlotu = ""
local function rysuj()
	przedmioty = Dostawca.stan().przedmioty or {}
	for _, c in ipairs(lista:GetChildren()) do
		if c:IsA("GuiObject") then
			c:Destroy()
		end
	end
	local bronie = 0
	for idx, p in ipairs(przedmioty) do
		if p.rodzaj ~= "Weapon" then
			continue -- zaklina się tylko broń (dane Karola: enchanter.tylkoBron)
		end
		bronie += 1
		local b = new("TextButton", { Text = "", AutoButtonColor = false, BackgroundTransparency = 1, LayoutOrder = idx, ZIndex = 5 }, lista)
		L.ramkaPrzedmiotu(b, p.rzadkosc, Color3.new(), p.ikona, { Size = UDim2.fromScale(1, 1), ZIndex = 5 })
		if idx == wybrany then
			-- złota ramka wyboru z arkusza (KuzZaznaczenie)
			new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Zaznaczenie[1], ScaleType = Enum.ScaleType.Stretch, AnchorPoint = SRODEK,
				Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, 12, 1, 12), ZIndex = 8 }, b)
		end
		if p.zaklecie then
			new("ImageLabel", { BackgroundTransparency = 1, Image = Icons[p.zaklecie.ikona] or "", ScaleType = Enum.ScaleType.Fit, Position = UDim2.fromScale(0.6, 0.6),
				Size = UDim2.fromScale(0.42, 0.42), ZIndex = 9 }, b)
		end
		Rama.sprezyna(b)
		b.Activated:Connect(function()
			if not zajete then
				wybrany = idx
				L.sound("tick", 0.3, 1.2)
				rysuj()
			end
		end)
		-- menu kołowe przedmiotu: prawy przycisk myszy albo dłuższe przytrzymanie palcem
		local function menu()
			if zajete then
				return
			end
			Menu.otworz({ przy = b, pierscien = Icons.MenuPierscienPrzedmiot, srodek = p.ikona, skala = 0.8, pola = {
				{ ikona = Menu.Candy and Menu.Candy.Rybka or Icons.MenuIkonaSprzedaj, napis = "SELL", podpis = (function()
					local cena = Dostawca.cenaSprzedazy(p)
					return if cena then "+" .. cena .. " FISH" else "SOON"
				end)(), kat = 150, onClick = function(gdzie)
					local w = Dostawca.sprzedaj(idx)
					if w.ok then
						Menu.napis(gdzie, "+" .. w.rybki .. " FISH")
						wybrany = nil
						rysuj()
					end
				end },
				{ ikona = Icons.MenuIkonaEnchant, napis = "ENCHANT", kat = 30, skalaIkony = 1.25, onClick = function()
					wybrany = idx
					rysuj()
				end },
				{ ikona = Menu.Candy and Menu.Candy.Anuluj or Icons.KuzniaX, napis = "CANCEL", kat = 270 },
			} })
		end
		b.MouseButton2Click:Connect(menu)
		local wcisniety: number? = nil
		b.MouseButton1Down:Connect(function()
			local t = os.clock()
			wcisniety = t
			task.delay(0.5, function()
				if wcisniety == t then
					wcisniety = nil
					menu()
				end
			end)
		end)
		b.MouseButton1Up:Connect(function()
			wcisniety = nil
		end)
		b.MouseLeave:Connect(function()
			wcisniety = nil
		end)
	end
	-- puste kafle do pełnych trzech rzędów
	for k = bronie + 1, math.max(12, bronie) do
		new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Kafel[1], ScaleType = Enum.ScaleType.Fit, LayoutOrder = 100000 + k, ZIndex = 5 }, lista)
	end
	stopkaLbl.Text = if bronie == 0 then "Forge a weapon first"
		elseif ukladTel then string.format("WEAPONS: %d", bronie) -- Karol 18.12 (zadanie: Enchanter na telefonie): krócej
		else string.format("WEAPONS ONLY  -  %d owned", bronie)

	local p = wybrany and przedmioty[wybrany]
	-- D-292 (bez migania): nowy kafel tylko po zmianie broni, rzadkości albo ikony; POP tylko przy innej broni
	local podpis = if p then string.format("%s|%s|%s", tostring(p.uid or p.nazwa), tostring(p.rzadkosc), tostring(p.ikona)) else ""
	if podpis ~= podpisSlotu then
		local inna = (string.split(podpis, "|")[1] or "") ~= (string.split(podpisSlotu, "|")[1] or "")
		podpisSlotu = podpis
		for _, c in ipairs(slot:GetChildren()) do
			c:Destroy()
		end
		if p then
			local f = L.ramkaPrzedmiotu(slot, p.rzadkosc, Color3.new(), p.ikona, { Size = UDim2.fromScale(1, 1), ZIndex = 6 })
			if inna then
				local sc = new("UIScale", { Scale = 0.6 }, f)
				TS:Create(sc, L.POP, { Scale = 1 }):Play()
			end
		end
	end
	nazwaLbl.Text = p and string.upper(p.nazwa) or ""
	local rzp = p and Dane.RzadkoscPoId[p.rzadkosc]
	nazwaLbl.TextColor3 = if rzp then rzp.kolor:Lerp(Color3.new(1, 1, 1), 0.2) else Color3.new(1, 1, 1)
	guzik.ImageColor3 = if p then Color3.new(1, 1, 1) else Color3.fromRGB(175, 185, 195)
	guzikLbl.TextColor3 = if p then Color3.new(1, 1, 1) else Color3.fromRGB(225, 228, 232)
	ustawCeneZaklecia(if p and type(p.koszt) == "number" then p.koszt else nil) -- cena zaklęcia tej broni (playtest #31)

	-- CURRENT SPELL
	for _, c in ipairs(zakIkona:GetChildren()) do
		c:Destroy()
	end
	local z = p and p.zaklecie
	maBron, maZaklecie = p ~= nil, z ~= nil
	widocznoscZaklecia()
	if z then
		local rz = Dane.RzadkoscPoId[z.rzadkosc] or Dane.RzadkoscPoId.Common
		local tier = Dane.Tiery[p.tierZaklecia or 1] or Dane.Tiery[1]
		L.ramkaPrzedmiotu(zakIkona, rz.id, Color3.new(), Icons[z.ikona], { Size = UDim2.fromScale(1, 1), ZIndex = 5 })
		zakNazwa.Text = z.nazwa .. " " .. tier.nazwa
		zakRzadkosc.ImageColor3 = rz.kolor;
		-- Karol 18.12 (zadanie: Enchanter na telefonie): na telefonie sama rzadkość (tier jest w nazwie nad pigułką)
		(zakRzadkosc:FindFirstChild("Napis") :: TextLabel).Text = if ukladTel then rz.nazwa else rz.nazwa .. "  -  TIER " .. tier.nazwa
		zakOpis.Text = Dane.opisZaklecia(z, p.tierZaklecia or 1)
	else
		new("ImageLabel", { BackgroundTransparency = 1, Image = KZ.Kafel[1], ScaleType = Enum.ScaleType.Fit, Size = UDim2.fromScale(1, 1), ZIndex = 5 }, zakIkona)
		Rama.napis(zakIkona, "?", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.55, 0.55), ZIndex = 6 }, 60, 4)
		zakNazwa.Text = if p then "NO SPELL YET" else "PICK A WEAPON"
		zakOpis.Text = if p then "Enchant to get one" else "Weapons only"
	end
end

slot.Activated:Connect(function()
	if not zajete and wybrany then
		wybrany = nil
		rysuj()
	end
end)

------------------------------------------------------------ wspólne dla ODDS i SPELLS (makiety 30 i 31)
-- zaklęcia w kolejności rzadkości (Common → Legendary), jak na makietach
local function zakleciaWgRzadkosci(): { any }
	local lista = table.clone(Dane.Zaklecia)
	local poz: { [any]: number } = {}
	for i, z in ipairs(Dane.Zaklecia) do
		poz[z] = i
	end
	table.sort(lista, function(a, b)
		local ra, rb = Dane.StopienRzadkosci[a.rzadkosc] or 0, Dane.StopienRzadkosci[b.rzadkosc] or 0
		if ra ~= rb then
			return ra < rb
		end
		return poz[a] < poz[b]
	end)
	return lista
end
local function procentTekst(u: number): string
	local p = u * 100
	return string.format(if p >= 10 then "%.1f%%" elseif p >= 0.1 then "%.2f%%" else "%.3f%%", p)
end
-- nazwa zaklęcia w barwie rzadkości (zwykłe — białe z obrysem, jak na makietach)
local function kolorNazwy(rz: any): Color3
	if not rz or rz.id == "Common" then
		return Color3.new(1, 1, 1)
	end
	return rz.kolor
end
local function moneta(parent: Instance, i: number, props: { [string]: any }): ImageLabel
	local T = KZ.Tier and KZ.Tier[i] or { "", 1, 1 }
	local p: { [string]: any } = { BackgroundTransparency = 1, Image = T[1], ScaleType = Enum.ScaleType.Fit }
	for k, v in pairs(props) do
		p[k] = v
	end
	return new("ImageLabel", p, parent)
end
local function zamknijKlikiem(dim: TextButton, plyta: GuiObject, W: number, H: number, odDolu: number?)
	-- Karol 18.12 (zadanie: ODDS i SPELLS na telefonie): na telefonie napis niżej i większy (ok. 14 px ekranu)
	local tel = L.telefon()
	Rama.tresc(plyta, "TAP ANYWHERE TO CLOSE", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(W / 2, H - (odDolu or (if tel then 34 else 58))),
		Size = if tel then rozm(560, 38) else rozm(420, 26), TextColor3 = NIEB, ZIndex = 52 }, if tel then 30 else 22)
	dim.Activated:Connect(function()
		dim:Destroy()
	end)
end

------------------------------------------------------------ ODDS: prawdziwe szanse zaklęć (makieta 30)
-- Lewa karta WHICH SPELL: zaklęcia z ikoną, nazwą w barwie rzadkości, pigułką rzadkości i szansą, grupy rzadkości
-- przedzielone linią. Prawa karta WHICH TIER: złote monety I/II/III z szansą; pod nią karta „Luck does not change
-- these odds (yet).” z gwiazdką i ikona celownika (Precision).
-- Karol 18.12 (zadanie: ODDS i SPELLS na telefonie): nazwane funkcje — wołają je guziki i OknoMiejsca „enchanter_odds” /
-- „enchanter_spells” (próba okienek na telefonie bez klikania)
local function pokazOdds()
	local W, H = 1230, 900
	-- Karol 18.12 (zadanie: ODDS na telefonie): na telefonie okienko szerokie 1400 × 640 (skala ok. 0,46 na Galaxy A06
	-- zamiast 0,31): lewa karta 820 × 504 z ciaśniejszymi wierszami, większe pigułki rzadkości i nagłówki, karty tieru
	-- i informacji obok; napisy ≥ 11 px ekranu. Komputer bez zmian.
	local tel = L.telefon()
	if tel then
		W, H = 1400, 640
	end
	local LW = if tel then 820 else 694 -- szerokość lewej karty
	local RX = if tel then 880 else 758 -- lewa krawędź prawych kart
	local RW = if tel then 486 else 440
	local RC = RX + RW / 2
	local dim, plyta = L.okienko(scena, W, H, { tytul = "REAL ODDS", przezroczysta = true })
	local szanse = Dane.szanseZaklec()
	-- lewa karta
	L.bialaKarta(plyta, { Position = UDim2.fromOffset(34, 80), Size = rozm(LW, if tel then 504 else 744), ZIndex = 52 })
	L.pigulkaNaglowka(plyta, "WHICH SPELL", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(34 + LW / 2, 78),
		Size = if tel then rozm(320, 54) else rozm(280, 46), ZIndex = 54 }, if tel then 30 else 24)
	local lista = zakleciaWgRzadkosci()
	local krok = math.min(63, (if tel then 470 else 660) / math.max(1, #lista))
	local y0 = (if tel then 112 else 120) + krok / 2
	local LN = KZ.Linia or { "", 1, 1 }
	local poprz: string? = nil
	for i, z in ipairs(lista) do
		local rz = Dane.RzadkoscPoId[z.rzadkosc]
		local y = y0 + (i - 1) * krok
		if poprz and poprz ~= z.rzadkosc then
			-- linia między grupami rzadkości (grafika EncLinia)
			Rama.plytka(plyta, LN, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(60, y - krok / 2), Size = rozm(LW - 50, 6), ZIndex = 53 },
				nil, 6 / LN[3])
		end
		poprz = z.rzadkosc
		L.ramkaPrzedmiotu(plyta, z.rzadkosc, Color3.new(), Icons[z.ikona], { AnchorPoint = SRODEK, Position = UDim2.fromOffset(92, y),
			Size = rozm(krok - 8, krok - 8), ZIndex = 54 })
		Rama.napis(plyta, z.nazwa, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(134, y), Size = rozm(if tel then 330 else 250, krok * 0.62),
			TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = kolorNazwy(rz), ZIndex = 54 }, 34, 3)
		local pigRz = L.pigulkaKolor(plyta, string.upper(rz and rz.nazwa or z.rzadkosc), rz and rz.kolor or Color3.new(1, 1, 1),
			{ AnchorPoint = SRODEK, Position = UDim2.fromOffset(if tel then 580 else 480, y), Size = if tel then rozm(180, math.min(42, krok - 2)) else rozm(150, 32),
				ZIndex = 54 }, if tel then 28 else 16)
		pigRz.Visible = false -- 1.01.2027: rodzaj zaklęcia nie ma rzadkości (losuje się osobno, karta WHICH TIER)
		if tel then
			(pigRz:FindFirstChild("Napis") :: TextLabel).Size = UDim2.fromScale(0.86, 0.8) -- napis wyższy w niskiej pigułce (≥ 11 px ekranu)
		end
		Rama.napis(plyta, procentTekst(szanse[z.id] or 0), { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromOffset(LW + 6, y),
			Size = rozm(if tel then 150 else 130, krok * 0.6), TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 54 }, 34, 3)
	end
	-- prawa karta: tier
	L.bialaKarta(plyta, { Position = UDim2.fromOffset(RX, 80), Size = rozm(RW, if tel then 270 else 326), ZIndex = 52 })
	L.pigulkaNaglowka(plyta, "WHICH TIER", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(RC, 78), Size = if tel then rozm(320, 54) else rozm(310, 46),
		ZIndex = 54 }, if tel then 30 else 24)
	for i, t in ipairs(Dane.Tiery) do
		local y = (if tel then 150 else 160) + (i - 1) * (if tel then 70 else 84)
		moneta(plyta, i, { AnchorPoint = SRODEK, Position = UDim2.fromOffset(RX + 64, y), Size = rozm(64, 64), ZIndex = 54 })
		Rama.napis(plyta, "TIER " .. t.nazwa, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(RX + 110, y), Size = rozm(160, 38),
			TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 54 }, 34, 3)
		Rama.napis(plyta, procentTekst(t.szansa), { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromOffset(RX + RW - 28, y), Size = rozm(130, 38),
			TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 54 }, 34, 3)
	end
	-- karta informacji z gwiazdką
	local IK = KZ.InfoKarta or { "", 1, 1 }
	local IY = if tel then 372 else 432 -- górna krawędź karty informacji
	Rama.plytka(plyta, IK, { Position = UDim2.fromOffset(RX, IY), Size = rozm(RW, if tel then 150 else 186), ZIndex = 52 }, 40, 0.7)
	local G = KZ.Gwiazdka or { "", 1, 1 }
	new("ImageLabel", { BackgroundTransparency = 1, Image = G[1], ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = UDim2.fromOffset(RC, IY + (if tel then 40 else 52)), Size = rozm(if tel then 52 else 62, if tel then 52 else 62), ZIndex = 53 }, plyta)
	Rama.tresc(plyta, "Luck does not change\nthese odds (yet).", { AnchorPoint = SRODEK, Position = UDim2.fromOffset(RC, IY + (if tel then 104 else 130)),
		Size = rozm(if tel then 440 else 380, if tel then 70 else 66), TextColor3 = GRANAT, ZIndex = 53 }, if tel then 30 else 26)
	-- ikona celownika (Precision) — ozdoba jak na makiecie, lekko się kołysze
	local cel = nil
	for _, z in ipairs(Dane.Zaklecia) do
		if z.id == "szansa_kryt" then
			cel = Icons[z.ikona]
		end
	end
	if cel then
		local oko = new("ImageLabel", { BackgroundTransparency = 1, Image = cel, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
			Position = UDim2.fromOffset(RC, if tel then 566 else 740), Size = if tel then rozm(76, 76) else rozm(140, 140), ZIndex = 53 }, plyta)
		TS:Create(oko, TweenInfo.new(1.4, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Rotation = 6 }):Play()
	end
	zamknijKlikiem(dim, plyta, W, H)
end
pytajnik.Activated:Connect(pokazOdds)

------------------------------------------------------------ SPELLS: księga zaklęć (makieta 31)
-- Dwie kolumny białych kart (grafika wiersza): kolorowy pasek rzadkości z lewej, ikona w ramce rzadkości, nazwa,
-- pigułka rzadkości, szansa, monety I/II/III i wartości dla tierów; w wolnym miejscu karta „One spell per weapon.”
local function pokazKsiege()
	local W, H = 1620, 930
	-- Paweł 24.12 (pkt 20): tytuł i obie kolumny w całości wewnątrz białej linii płyty (równy margines z boków)
	-- Karol 18.12 (zadanie: SPELLS na telefonie): na telefonie okienko 1440 × 640 (od 24.12: 1440 × 700) (skala ok. 0,46 na Galaxy A06 zamiast
	-- 0,31): dwie kolumny kart po 680 px, karty niższe, większe pigułki rzadkości, szansa, opis tierów i karta
	-- informacji; napisy ≥ 11 px ekranu. Komputer bez zmian.
	local tel = L.telefon()
	if tel then
		W, H = 1440, 700
	end
	local MARG, ODST = if tel then 50 else 58, if tel then 16 else 24
	local KW = math.floor((W - 2 * MARG - ODST) / 2) -- szerokość karty zaklęcia
	local TY = if tel then 86 else 88 -- środek tytułu
	local GORA = TY + 46 -- od tej wysokości karty
	local dim, plyta = L.okienko(scena, W, H, { tytul = "SPELLS", przezroczysta = true, tytulY = TY })
	new("ImageLabel", { BackgroundTransparency = 1, Image = Icons.EnchanterKsiega or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = UDim2.fromOffset(W / 2 - 118, TY - 2), Size = rozm(62, 62), ZIndex = 55 }, plyta)
	local szanse = Dane.szanseZaklec()
	local lista = zakleciaWgRzadkosci()
	local wierszy = math.ceil((#lista + 1) / 2)
	local krok = math.min(136, (if tel then 498 else 726) / math.max(1, wierszy))
	local h = krok - (if tel then 10 else 12)
	local WR = KZ.Wiersz
	local PS = KZ.Pasek or { "", 1, 1 }
	local function polozenie(n: number): (number, number)
		local kol = if n <= wierszy then 0 else 1
		local wiersz = if kol == 0 then n - 1 else n - 1 - wierszy
		return MARG + kol * (KW + ODST), GORA + wiersz * krok
	end
	for n, z in ipairs(lista) do
		local rz = Dane.RzadkoscPoId[z.rzadkosc]
		local kolor = rz and rz.kolor or Color3.new(1, 1, 1)
		local x, y = polozenie(n)
		local k = Rama.plytka(plyta, WR, { Position = UDim2.fromOffset(x, y), Size = rozm(KW, h), ZIndex = 52 }, 44, 0.55)
		Rama.plytka(k, PS, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 14, 0.5, 0), Size = rozm(10, h - 30), ImageColor3 = kolor, ZIndex = 53 },
			PS[2] // 2 - 1, 10 / PS[2])
		L.ramkaPrzedmiotu(k, z.rzadkosc, Color3.new(), Icons[z.ikona], { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 34, 0.5, 0),
			Size = rozm(h - 24, h - 24), ZIndex = 53 })
		local tx = 34 + h - 24 + 16
		-- Paweł 24.12: na telefonie wiersz nazwy (nazwa, plakietka, procent) i wiersz tierów mają osobne pasy karty,
		-- plakietka nie zachodzi na opis ani na nazwę
		local yGora = if tel then 20 else h * 0.3
		local yDol = if tel then 54 else h * 0.72
		Rama.napis(k, z.nazwa, { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(tx, yGora), Size = rozm(if tel then 228 else 300, h * 0.34),
			TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = kolorNazwy(rz), ZIndex = 53 }, 36, 3)
		local plakietka = L.pigulkaKolor(k, string.upper(rz and rz.nazwa or z.rzadkosc), kolor, { AnchorPoint = SRODEK,
			Position = UDim2.fromOffset(if tel then 420 else 512, yGora), Size = if tel then rozm(170, 34) else rozm(150, 32), ZIndex = 53 }, if tel then 28 else 16)
		plakietka.Visible = false -- jak w ODDS
		if tel then
			(plakietka:FindFirstChild("Napis") :: TextLabel).Size = UDim2.fromScale(0.86, 0.84)
		end
		Rama.napis(k, procentTekst(szanse[z.id] or 0), { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromOffset(KW - 18, yGora),
			Size = rozm(130, if tel then 32 else h * 0.3), TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 53 }, 34, 3)
		for t = 1, 3 do
			moneta(k, t, { AnchorPoint = SRODEK, Position = UDim2.fromOffset(tx + 18 + (t - 1) * 44, yDol), Size = rozm(38, 38), ZIndex = 53 })
		end
		Rama.tresc(k, Dane.opisTierow(z), { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromOffset(tx + 142, yDol),
			Size = rozm(KW - tx - 160, if tel then 30 else 28), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = GRANAT, ZIndex = 53 }, if tel then 28 else 24)
	end
	-- karta informacji w wolnym miejscu (po ostatnim zaklęciu)
	local x, y = polozenie(#lista + 1)
	local IK = KZ.InfoKarta or { "", 1, 1 }
	local info = Rama.plytka(plyta, IK, { Position = UDim2.fromOffset(x, y), Size = rozm(KW, h), ZIndex = 52 }, 40, 0.7)
	Rama.tresc(info, "One spell per weapon.", { AnchorPoint = SRODEK, Position = UDim2.new(0.5, 0, if tel then 0.3 else 0.36, 0),
		Size = rozm(600, if tel then 34 else 32), TextColor3 = GRANAT, ZIndex = 53 }, if tel then 30 else 28)
	Rama.tresc(info, "A new spell replaces the old one.", { AnchorPoint = SRODEK, Position = UDim2.new(0.5, 0, if tel then 0.72 else 0.68, 0),
		Size = rozm(600, if tel then 32 else 30), TextColor3 = Color3.fromHex("2C84E2"), ZIndex = 53 }, if tel then 28 else 24)
	zamknijKlikiem(dim, plyta, W, H, if tel then 58 else nil)
end
ksiega.Activated:Connect(pokazKsiege)

------------------------------------------------------------ ENCHANT
guzik.Activated:Connect(function()
	if zajete then
		return
	end
	if not wybrany then
		return say("Put a weapon on the table first")
	end
	local naLadzie = przedmioty[wybrany] -- model tego przedmiotu leży w kręgu maga w scence (D-238)
	local w = Dostawca.zaklnij(wybrany)
	if not w.ok then
		return say(w.tekst or "Cannot enchant")
	end
	-- EQ rysuje ikonkę zaklęcia z tego samego egzemplarza — niech przerysuje sloty (Paweł 1.12)
	local okE, Ekw = pcall(function()
		return require(script.Parent:WaitForChild("EkwipunekStan", 5)) :: any
	end)
	if okE and type(Ekw) == "table" and Ekw.zmieniono then
		Ekw.zmieniono()
	end
	zajete = true
	-- SCENKA: okno znika, w świecie gra animacja maga (sygnał ScenkaLosowania, KinoLosowania), bęben u dołu ekranu
	pokazOkno(false)
	local koloryKul = {}
	for _, rz in { "Rare", "Epic", "Legendary" } do
		local rr = Dane.RzadkoscPoId[rz]
		if rr and typeof(rr.kolor) == "Color3" then
			table.insert(koloryKul, rr.kolor)
		end
	end
	L.scenka("start", "enchanter", { czas = L.CZAS_BEBNA, gui = gui, przedmiot = naLadzie and naLadzie.id,
		slot = naLadzie and naLadzie.slot, kolory = koloryKul })
	L.sound("charge", 0.3, 1.2)
	-- pola bębna: para zaklęcie + rzadkość na pigułce TEJ rzadkości (serwer losuje rzadkość osobno od rodzaju, Paweł 6.12);
	-- wagi taśmy = prawdziwe szanse, wygrane pole ma rzadkość z wyniku
	local zakPoId = {}
	for _, z in ipairs(Dane.Zaklecia) do
		zakPoId[z.id] = z
	end
	local function poleBebna(z: any, rz: string): any
		local rr = Dane.RzadkoscPoId[rz]
		return { id = z.id .. "|" .. rz, tekst = z.nazwa, kolor = rr.kolor, ikona = Icons[z.ikona] }
	end
	local pula, wagi = {}, {}
	for id, szansa in pairs(w.szanse or {}) do
		local z = zakPoId[id]
		if z then
			for rz, udzial in pairs(Dane.SzanseRzadkosciZaklec) do
				if Dane.RzadkoscPoId[rz] then
					local pb = poleBebna(z, rz)
					table.insert(pula, pb)
					wagi[pb.id] = szansa * udzial
				end
			end
		end
	end
	local wygrane = poleBebna(zakPoId[w.zaklecie.id] or w.zaklecie, w.zaklecie.rzadkosc)
	if wagi[wygrane.id] == nil then
		table.insert(pula, wygrane)
		wagi[wygrane.id] = 0
	end
	table.sort(pula, function(a, b)
		return a.id < b.id
	end)
	local pola, wynik = L.polaBebna(pula, wagi, wygrane.id, 26)
	local skrot = L.skrot(scena, "enchanter") -- Karol 30.12 (zadanie: skracanie animacji)
	L.beben(scena, nil, pola, wynik, function()
		local rr = Dane.RzadkoscPoId[w.zaklecie.rzadkosc]
		local stopien = Dane.StopienRzadkosci[rr.id]
		L.scenka("wynik", "enchanter", { kolor = rr.kolor, mocna = stopien >= 3, skrocone = skrot.wcisniety })
		L.rzadkieTrafienie(scena, rr.kolor, rr.nazwa .. " SPELL!", stopien, true)
		-- karta po odsłonięciu przedmiotu w scenie maga (aura i obrót muszą być widoczne, D-238)
		task.spawn(function()
			skrot.czekaj(if stopien >= 3 then 1.8 else 1.1, if stopien >= 3 then 1 else 0.5)
			skrot.koniec()
			L.karta(scena, nil, { ikona = Icons[w.zaklecie.ikona], nazwa = w.zaklecie.nazwa .. " " .. Dane.Tiery[w.tier].nazwa,
				podtytul = rr.nazwa .. "  -  TIER " .. Dane.Tiery[w.tier].nazwa, kolor = rr.kolor, rzadkosc = rr.id,
				linie = { Dane.opisZaklecia(w.zaklecie, w.tier) }, nowy = true }, function()
				L.scenka("koniec", "enchanter")
				zajete = false
				pokazOkno(true)
				rysuj()
			end)
		end)
	end, { scenka = true, skrot = skrot })
end)

------------------------------------------------------------ otwieranie i zamykanie
local function open()
	if r.otwarte() then
		return
	end
	pokazOkno(true)
	ukladTelefonu() -- Karol 18.12 (zadanie: Biżuteria na telefonie)
	r.otworz()
	rysuj()
	if naStronie == "bizuteria" then
		bizu.pokaz()
	elseif naStronie == "ulepszanie" then
		ulepszanieBiz.pokaz()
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
			if name == "Enchanter" then
				przelaczOkno()
			end
		end)
	end
end)
if RunService:IsStudio() then
	UIS.InputBegan:Connect(function(input, processed)
		if not processed and input.KeyCode == Enum.KeyCode.L then
			przelaczOkno()
		end
	end)
end

-- E przy magu: pakiet bazaru woła ReplicatedStorage.OknoMiejsca („sklep_magiczny” — ShopClient przekazuje to jako
-- „enchanter”; docelowo pakiet Karola wyśle „enchanter” wprost) — otwieramy okno enchantera.
task.spawn(function()
	local okna = RS:WaitForChild("OknoMiejsca", 120)
	if okna and okna:IsA("BindableEvent") then
		okna.Event:Connect(function(id)
			if id == "enchanter" then
				open()
			elseif id == "bizuteria" then
				open()
				ustawStrone("bizuteria")
			elseif id == "ulepszanie_bizuterii" then -- D-292: wprost na UPGRADE biżuterii (np. z rozmowy z magiem)
				open()
				ustawStrone("ulepszanie")
			elseif (id == "enchanter_odds" or id == "enchanter_spells") and not zajete then
				-- Karol 18.12 (zadanie: ODDS i SPELLS na telefonie): okienka bez klikania (próba okienek na telefonie)
				open()
				ustawStrone("enchant")
				if id == "enchanter_odds" then
					pokazOdds()
				else
					pokazKsiege()
				end
			elseif id == "bizuteria_karta" or string.match(tostring(id), "^bizuteria_otworz_%d+$") then
				-- Karol 18.12 (zadanie: biżuteria na telefonie): karta klejnotu i otwarcie sakwy bez klikania (próba okienek)
				open()
				ustawStrone("bizuteria")
				task.wait(0.6)
				if id == "bizuteria_karta" then
					Bizu._probaKarty()
				else
					Bizu._otworz(tonumber(string.match(id, "%d+$")) or 1, false)
				end
			elseif id == "proba_odblokuj" and zajete then
				-- Karol 18.12 (zadanie: biżuteria na telefonie): próba okienek zamyka kartę wyniku bez OK — okno wraca
				-- jak po OK (koniec scenki sakwy, okno widoczne, stan z serwera)
				L.scenka("koniec", "bizuteria")
				zajete = false
				pokazOkno(true)
				Bizu.odswiez()
			end
		end)
	end
end)
