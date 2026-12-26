--!strict
--[[
	PodpowiedzPrzedmiotu — wspólna karta przy najechaniu na przedmiot (Paweł 26.11) w oknie Index, ekwipunku i sklepie.
	Wygląd: karta Candy Sky z makiety 03, wersja B (wybór Pawła 7.12, D-255): błękitna rama z białym wnętrzem,
	nagłówek w kolorze rzadkości z nazwą i linią „rzadkość · kraina”, statystyki jedna pod drugą — plakietka oceny
	(gdy przedmiot ma oceny, D-247), skrót nazwy (DMG, ARM, STR…, D-252), liczba ze skrótem K/M (Shared.Liczby) i ikonka
	statystyki w stałej kolumnie; pod kreską zaklęcie w swoim kolorze z opisem. Karta bez zaklęcia jest krótsza.
	Wymaganego poziomu na karcie nie ma (D-255). Części graficzne: Shared.CandyKit.Karta (tools/karta_candy_czesci.py —
	rama rozciągana w pionie, nagłówek i plakietka barwione kolorem).

	Statystyki: katalog Karola (Shared.IndeksPrzedmioty: baza + poziom ulepszenia × krok — ten sam wzór co kowal).
	Przedmioty spoza katalogu (testowe, startowe z Shared.Items) pokazują samą nazwę.

	Porównanie (P.porownanie): pod skrótem każdej statystyki widać różnicę względem przedmiotu założonego w tym samym
	slocie — zielone +N, czerwone −N, szare 0.

	API:
		P.podepnij(gui, () -> (id?, opcje?))   -- najechanie na gui pokazuje kartę przedmiotu zwróconego przez funkcję
			opcje = { cena: number?, ulepszenie: number?, zalozony: boolean?, bezPrzypiecia: boolean?, definicja: any? }
			definicja = opis przedmiotu, którego gracz nie ma (sety w sklepie za Robuxy, 24.12.2026), w kształcie
			EkwipunekStan.definicja: { name, slot, rzadkosc, stopien?, oceny = { [stat] = "F" }, staty?, rozrzut? }; bez `staty`
			liczby bierze się z katalogu. Karta wygląda tak samo jak w ekwipunku
		P.pokaz(id, opcje?), P.schowaj()
		P.porownanie: boolean, P.ustawPorownanie(bool), P.Zmiana (BindableEvent: przełączono porównanie)
		P.staty(id, ulepszenie?) -> { [stat]: number }   -- liczby, jakie przedmiot daje w walce (sprzęt × mnożnik D-272)
		P.mnoznikSprzetu(id?) -> number, P.wWalce(stat, v, m?) -> number   -- ten sam mnożnik dla innych okien
		P.tekstObrazen(premia, mnoznikCiosu?, rozrzut?) -> string, P.tekstLiczby(v, stat) -> string   -- napisy jak na karcie
		P.podepnijUmiejetnosc(gui, () -> info?), P.pokazUmiejetnosc(info) -- umiejętności (lista umiejętności, pas slotów)
			info = { nazwa, rodzaj, mana?, opis: { string }, rich: boolean?, drzewko?, stopka? }; rich = opis ze znacznikami RichText
		P.naKarcie(pos) -> boolean             -- telefon: to dotknięcie trafiło w kartę (okna liczące sloty z pozycji je pomijają)

	Telefon (Karol 22.12.2026, zadanie: „po kliknięciu nie widać, co daje ulepszenie”): dotyk nie ma najechania — Roblox
	zgłasza MouseLeave w chwili puszczenia palca, więc karta gasła od razu. Teraz stuknięcie (palec prawie bez ruchu)
	przypina kartę obok przedmiotu; zamyka ją następne stuknięcie (także w samą kartę), zamknięcie okna albo zmiana
	przedmiotu w slocie. Przeciąganie i mysz bez zmian. bezPrzypiecia = tryb, w którym karta by przeszkadzała (MULTI SELL).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local UIS = game:GetService("UserInputService")
local RunService = game:GetService("RunService")
local TextService = game:GetService("TextService")

local Dane = require(RS:WaitForChild("Shared"):WaitForChild("IndeksPrzedmioty")) :: any
local Stan = require(script.Parent:WaitForChild("EkwipunekStan")) :: any

local P = {}
P.porownanie = false
local zmiana = Instance.new("BindableEvent")
P.Zmiana = zmiana

local Kit = require(RS:WaitForChild("Shared"):WaitForChild("CandyKit")) :: any
local Liczby = require(RS:WaitForChild("Shared"):WaitForChild("Liczby")) :: any
local K = Kit.Karta

local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local FONT_MALY = Font.new("rbxasset://fonts/families/FredokaOne.json")
-- Karol 17.12 (zadanie: czytelne opisy — „Popraw dużo bardziej czcionkę opisów: większe i lepsza, czytelniejsza czcionka
-- do opisów”): opisy na karcie (set, zaklęcie, opis umiejętności, „Stats roll…”, stopka) w BuilderSans Bold — czcionce
-- interfejsu Robloxu, czytelnej w małych rozmiarach na telefonie — o ok. 30% większe i ciemniejsze; nazwa, rzadkość
-- i statystyki bez zmian (FredokaOne / LuckiestGuy). ENUM_OPIS = ta sama czcionka do mierzenia wysokości (TextService)
local FONT_OPIS = Font.new("rbxasset://fonts/families/BuilderSans.json", Enum.FontWeight.Bold)
local ENUM_OPIS = Enum.Font.BuilderSansBold
local OPIS, OPIS_MALY = 17, 15 -- px projektu: opis i dopisek (było 13–14 i 12)
local SZARY_OPIS = Color3.fromRGB(78, 90, 116) -- dopiski na białej karcie (SZARY był za jasny)
local INK = Color3.fromRGB(16, 14, 20)
local GRANAT = Color3.fromRGB(38, 58, 100)
local SZARY = Color3.fromRGB(120, 132, 156)
local NAZWY_STOPNI = { start = "STARTER", las = "FOREST", bagno = "SWAMP", dzungla = "JUNGLE", pustynia = "DESERT", gory = "PEAKS" } -- Karol 17.12 (zadanie: kuźnia Pustyni): + DESERT
local SLOT_EQ = { Weapon = "Slot_Weapon", OffHand = "Slot_OffHand", Helmet = "Slot_Helmet", Chest = "Slot_Chest",
	Gloves = "Slot_Gloves", Belt = "Slot_Belt", Boots = "Slot_Boots" }
-- skróty nazw statystyk na kartach (D-252)
local SKROTY: { [string]: string } = { bron = "DMG", pancerz = "ARM", tarcza = "BLOCK", Strength = "STR", Constitution = "CON",
	Intelligence = "INT", Dexterity = "DEX", Luck = "LUCK" }
-- barwy i plakietki ocen: Shared.Oceny (to samo źródło co koło i strona UPGRADE)
local Oceny = require(RS:WaitForChild("Shared"):WaitForChild("Oceny")) :: any
-- karta w pikselach projektu: szerokość 300, reszta z wymiarów obrazu ramy (Kit.Karta)
local SZER = 300
local F = SZER / K.Obraz[1]
-- Paweł 10.12.2026: „u dołu strasznie te karty się takie masywne” — niebieska rama ma własną, mniejszą skalę (FR),
-- a nagłówek i treść zostają w skali karty (F); kreska pod nagłówkiem jest osobna, bo nagłówek zakrywa kreskę z obrazu
-- Karol 17.12 (zadanie 163: Paweł 10.12 drugi raz „za grube… nie takie masywne”): rama jeszcze o ok. 1/6 cieńsza
-- (0,58 → 0,48); nagłówek, treść i powiększone dziś opisy bez zmian
local FR = F * 0.48
local NAGL_X0, NAGL_Y0 = K.NaglowekRect[1] * FR, K.NaglowekRect[2] * FR
local NAGL_DOL = NAGL_Y0 + K.NaglowekRect[4] * F  -- dolna krawędź nagłówka = środek kreski pod nim
local GORA = NAGL_DOL + (K.SliceGora - K.NaglowekRect[2] - K.NaglowekRect[4]) * F -- rama, nagłówek i linia pod nim
local DOL_RAMY = K.DolWnetrza * FR     -- od końca białego wnętrza do dolnej krawędzi karty
local MIN_WYS = GORA + K.SliceDol * FR + 4
local X0, X1 = 40, SZER - 36           -- lewa krawędź treści i prawa krawędź kolumny ikon
local X_LICZBY = X1 - 28               -- do tego miejsca dosunięta jest liczba

local wgId: { [string]: any } = {}
for _, p in ipairs(Dane.przedmioty) do
	wgId[p.id] = p
end
-- rzadkości z danych kuźni (nazwa i kolor) — dla egzemplarzy wykutych w kuźni
local RZADKOSCI: { [string]: any } = {}
local KDane: any = nil
pcall(function()
	local K = require(RS:WaitForChild("Shared"):WaitForChild("KuzniaDane", 10)) :: any
	KDane = K
	for id, r in pairs(K.RzadkoscPoId or {}) do
		RZADKOSCI[id] = r
	end
end)

------------------------------------------------------------------ GUI (budowane raz)
local gui = Instance.new("ScreenGui")
gui.Name = "PodpowiedzPrzedmiotu"
gui.DisplayOrder = 90
gui.IgnoreGuiInset = true
gui.ResetOnSpawn = false
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

local ramka = Instance.new("ImageLabel")
ramka.Name = "Tooltip"
ramka.BackgroundTransparency = 1
ramka.Image = K.Rama
ramka.ScaleType = Enum.ScaleType.Slice
-- boczne pasy 64 px (rama z rogami wnętrza): przy bardzo wąskich pasach Roblox rysował środek za szeroko
ramka.SliceCenter = Rect.new(64, K.SliceGora, K.Obraz[1] - 64, K.Obraz[2] - K.SliceDol)
ramka.SliceScale = FR
ramka.Visible = false
ramka.Parent = gui
local skala = Instance.new("UIScale")
skala.Parent = ramka

-- nagłówek: biały kształt barwiony kolorem rzadkości
local naglowek = Instance.new("ImageLabel")
naglowek.Name = "Header"
naglowek.BackgroundTransparency = 1
naglowek.Image = K.Naglowek
naglowek.Position = UDim2.fromOffset(NAGL_X0, NAGL_Y0)
naglowek.Size = UDim2.fromOffset(SZER - 2 * NAGL_X0, K.NaglowekRect[4] * F)
-- nagłówek w 9-slice: wysokość w skali karty, szerszy o pocienioną ramę, rogi jak rogi wnętrza ramy
naglowek.ScaleType = Enum.ScaleType.Slice
naglowek.SliceCenter = Rect.new(28, 28, K.NaglowekRect[3] - 28, K.NaglowekRect[4] - 12)
naglowek.SliceScale = FR -- promień rogów jak w cieńszej ramie
naglowek.ZIndex = 2
naglowek.Parent = ramka
local kreskaNaglowka = Instance.new("Frame")
kreskaNaglowka.Name = "HeaderLine"
kreskaNaglowka.BorderSizePixel = 0
kreskaNaglowka.BackgroundColor3 = Color3.fromRGB(84, 136, 156)
kreskaNaglowka.Position = UDim2.fromOffset(NAGL_X0 + 3 * FR, NAGL_DOL - 3 * F)
kreskaNaglowka.Size = UDim2.new(1, -2 * (NAGL_X0 + 3 * FR), 0, math.max(2, 6 * F))
kreskaNaglowka.ZIndex = 1
kreskaNaglowka.Parent = ramka
local NAGL_Y, NAGL_H = NAGL_Y0 + (K.Fiolet[1] - K.NaglowekRect[2]) * F, (K.Fiolet[2] - K.Fiolet[1]) * F

local function etykieta(nazwa: string, font: Font, rozmiar: number, kolor: Color3, obrys: number?, rodzic: Instance?): TextLabel
	local t = Instance.new("TextLabel")
	t.Name = nazwa
	t.BackgroundTransparency = 1
	t.FontFace = font
	t.TextSize = rozmiar
	t.TextColor3 = kolor
	t.TextXAlignment = Enum.TextXAlignment.Center
	t.ZIndex = 3
	if obrys then
		local s = Instance.new("UIStroke")
		s.Thickness = obrys
		s.Color = INK
		s.LineJoinMode = Enum.LineJoinMode.Round
		s.Parent = t
	end
	t.Parent = rodzic or ramka
	return t
end

-- napis, który sam maleje, gdy nie mieści się w polu (długa nazwa, długi przedział obrażeń)
local function malejacy(t: TextLabel, maks: number, min: number)
	t.TextScaled = true
	local o = Instance.new("UITextSizeConstraint")
	o.MaxTextSize = maks
	o.MinTextSize = min
	o.Parent = t
end

local tNazwa = etykieta("ItemName", FONT, 30, Color3.new(1, 1, 1), 2.5)
tNazwa.TextWrapped = true
malejacy(tNazwa, 30, 13)
tNazwa.Position = UDim2.fromOffset(26, NAGL_Y + NAGL_H * 0.08)
tNazwa.Size = UDim2.fromOffset(SZER - 52, NAGL_H * 0.56)
local tRzadkosc = etykieta("Rarity", FONT_MALY, 14, Color3.new(1, 1, 1))
tRzadkosc.Position = UDim2.fromOffset(26, NAGL_Y + NAGL_H * 0.66)
tRzadkosc.Size = UDim2.fromOffset(SZER - 52, NAGL_H * 0.26)
malejacy(tRzadkosc, 14, 9)

-- wiersz statystyki: plakietka oceny, skrót nazwy, różnica (porównanie), liczba, ikonka
type Wiersz = { ramka: Frame, ocena: ImageLabel, litera: TextLabel, nazwa: TextLabel, roznica: TextLabel, liczba: TextLabel,
	ikona: ImageLabel, plus: TextLabel, maOcene: boolean }
local wiersze: { Wiersz } = {}
-- linie zwykłego tekstu (opis umiejętności, „No bonus stats”)
local linie: { TextLabel } = {}
local kreska = Instance.new("Frame")
kreska.Name = "Divider"
kreska.BorderSizePixel = 0
kreska.BackgroundColor3 = Color3.fromRGB(190, 218, 242)
kreska.ZIndex = 3
kreska.Visible = false
kreska.Parent = ramka
local rogKreski = Instance.new("UICorner")
rogKreski.CornerRadius = UDim.new(0.5, 0)
rogKreski.Parent = kreska
-- Paweł 2.12: zaklęty przedmiot ma pod statystykami nazwę zaklęcia z tierem (w kolorze rzadkości zaklęcia) i opis,
-- co robi — te same teksty co w oknie enchantera (KuzniaDane.opisZaklecia)
local tZaklecie = etykieta("Enchant", FONT, 18, Color3.fromRGB(126, 240, 150), 2)
malejacy(tZaklecie, 18, 10)
tZaklecie.Visible = false
local tOpisZaklecia = etykieta("EnchantText", FONT_OPIS, OPIS, Color3.fromRGB(28, 86, 58))
tOpisZaklecia.TextWrapped = true
tOpisZaklecia.TextYAlignment = Enum.TextYAlignment.Top
tOpisZaklecia.Visible = false
-- Paweł 5.12: przedmiot z setu pokazuje „Set (nazwa) 1/5” i premię za cały komplet (Shared.PremieSetow, propozycja)
local tZestaw = etykieta("Set", FONT_OPIS, OPIS, GRANAT)
tZestaw.RichText = true
tZestaw.TextWrapped = true
tZestaw.TextYAlignment = Enum.TextYAlignment.Top
tZestaw.Visible = false
local tWymog = etykieta("Req", FONT_OPIS, OPIS_MALY, SZARY_OPIS)
tWymog.TextWrapped = true
-- D-269 (Paweł 10.12.2026): przedmiot z kuźni — statystyki i oceny losują się przy każdym wykuciu
local tLosowe = etykieta("Rolled", FONT_OPIS, OPIS_MALY, SZARY_OPIS)
tLosowe.Text = "Stats roll on every forge"
tLosowe.Visible = false
local PremieSetow: any = nil
pcall(function()
	PremieSetow = require(RS:WaitForChild("Shared"):WaitForChild("PremieSetow", 10))
end)
local KOLOR_SETU = { common = "9ADD9A", epic = "C77DFF", legendary = "FFB13B", unique = "FF5A4E" }
-- te same sety na białej karcie: ciemniejsze barwy, żeby napis był czytelny
local KOLOR_SETU_KARTA = { common = "2E9E46", epic = "8A46D6", legendary = "D07E0A", unique = "D83A62" }

-- id przedmiotu bazowego (egzemplarz kuźni → przedmiot z katalogu)
local function bazowy(id: string?): string?
	if not id then
		return nil
	end
	local d = Stan.definicja(id)
	return if d and d.bazaId then d.bazaId else id
end

-- przedmiot setu za Robuxy (D-333: `sklep = true` w katalogu): na karcie „SHOP SET” zamiast krainy. Egzemplarz z kuźni ma
-- własne uid, więc katalog szukamy po id bazowym. Zwraca też rzadkość setu — Index pokazuje przedmiot z katalogu, bez
-- egzemplarza, a sam katalog rzadkości nie ma
local POCHODZENIE_SKLEPU = "SHOP SET"
local function zeSklepu(id: string): (boolean, string?)
	local b = bazowy(id)
	local k = b and wgId[b]
	if not (k and k.sklep == true) then
		return false, nil
	end
	local z = PremieSetow and PremieSetow.zestawy[PremieSetow.czesc[b] or k.zestaw or ""]
	return true, if z then z.rzadkosc else nil
end

-- tekst setu przedmiotu albo nil: nagłówek z licznikiem założonych części i premia za komplet
-- (naKarte = barwy na białe tło karty; bez niego jasne barwy na ciemne tabliczki innych okien)
function P.tekstSetu(id: string?, naKarte: boolean?): string?
	local b = bazowy(id)
	local sid = PremieSetow and b and PremieSetow.czesc[b]
	if not sid then
		return nil
	end
	local z = PremieSetow.zestawy[sid]
	local zalozone = {}
	for _, v in pairs(Stan.equip) do
		local x = bazowy(v)
		if x then
			table.insert(zalozone, x)
		end
	end
	local n = PremieSetow.ileZalozonych(sid, zalozone)
	local pelny = n >= #z.czesci
	local paleta = if naKarte then KOLOR_SETU_KARTA else KOLOR_SETU
	local hex = paleta[z.rzadkosc] or paleta.common
	local hexPremii = if naKarte then (if pelny then "1F9A3A" else "4E5A74") else (if pelny then "6BE36B" else "9AA3B5")
	return '<font color="#' .. hex .. '"><b>Set (' .. z.nazwa .. ") " .. n .. "/" .. #z.czesci .. "</b></font>\n"
		.. '<font color="#' .. hexPremii .. '">Full set bonus: ' .. z.opis
		.. (if pelny then " (ACTIVE)" else "") .. "</font>"
end
local cena = Instance.new("Frame")
cena.Name = "Price"
cena.BackgroundTransparency = 1
cena.ZIndex = 3
cena.Parent = ramka
local rybka = Instance.new("ImageLabel")
rybka.BackgroundTransparency = 1
rybka.Image = Dane.obrazy.rybka
rybka.ScaleType = Enum.ScaleType.Fit
rybka.AnchorPoint = Vector2.new(1, 0.5)
rybka.Position = UDim2.new(0.5, -4, 0.5, 0)
rybka.Size = UDim2.fromOffset(24, 24)
rybka.ZIndex = 4
rybka.Parent = cena
local tCena = etykieta("Amount", FONT, 20, Color3.fromRGB(255, 214, 80), 2, cena)
tCena.TextXAlignment = Enum.TextXAlignment.Left
tCena.Position = UDim2.new(0.5, 2, 0, 0)
tCena.Size = UDim2.new(0.5, -2, 1, 0)

local function wiersz(i: number): Wiersz
	local w = wiersze[i]
	if w then
		return w
	end
	local r = Instance.new("Frame")
	r.Name = "Stat" .. i
	r.BackgroundTransparency = 1
	r.ZIndex = 3
	r.Parent = ramka
	local ocena = Instance.new("ImageLabel")
	ocena.Name = "Grade"
	ocena.BackgroundTransparency = 1
	ocena.Image = K.Ocena
	ocena.AnchorPoint = Vector2.new(0, 0.5)
	ocena.Position = UDim2.new(0, X0, 0.5, 0)
	ocena.Size = UDim2.fromOffset(32, 28) -- szersza ramka: plakietki SS i SSS z arkusza są poziome
	ocena.ScaleType = Enum.ScaleType.Fit
	ocena.ZIndex = 3
	ocena.Visible = false
	ocena.Parent = r
	local litera = etykieta("Letter", FONT, 17, Color3.new(1, 1, 1), 1.5, ocena)
	litera.Position = UDim2.fromScale(0, 0.02)
	litera.Size = UDim2.fromScale(1, 0.82)
	litera.ZIndex = 4
	malejacy(litera, 17, 8)
	local nazwa = etykieta("Name", FONT_MALY, 16, GRANAT, nil, r)
	nazwa.TextXAlignment = Enum.TextXAlignment.Left
	nazwa.AnchorPoint = Vector2.new(0, 0.5)
	local roznica = etykieta("Delta", FONT_MALY, 12, SZARY, nil, r)
	roznica.TextXAlignment = Enum.TextXAlignment.Left
	roznica.AnchorPoint = Vector2.new(0, 0.5)
	roznica.Visible = false
	local liczbaT = etykieta("Value", FONT, 20, Color3.new(1, 1, 1), 2, r)
	liczbaT.TextXAlignment = Enum.TextXAlignment.Right
	liczbaT.AnchorPoint = Vector2.new(1, 0.5)
	malejacy(liczbaT, 20, 10)
	local ikona = Instance.new("ImageLabel")
	ikona.Name = "Icon"
	ikona.BackgroundTransparency = 1
	ikona.ScaleType = Enum.ScaleType.Fit
	ikona.AnchorPoint = Vector2.new(1, 0.5)
	ikona.Position = UDim2.new(0, X1, 0.5, 0)
	ikona.Size = UDim2.fromOffset(24, 24)
	ikona.ZIndex = 3
	ikona.Parent = r
	-- premia z łączenia biżuterii „(+1)” na zielono ZA ikonką (Paweł 13.12: „plusik za ikoną”)
	local plusT = etykieta("Plus", FONT, 17, Color3.fromRGB(98, 208, 110), 2, r)
	plusT.TextXAlignment = Enum.TextXAlignment.Left
	plusT.AnchorPoint = Vector2.new(0, 0.5)
	plusT.Visible = false
	local nowy: Wiersz = { ramka = r, ocena = ocena, litera = litera, nazwa = nazwa, roznica = roznica, liczba = liczbaT,
		ikona = ikona, plus = plusT, maOcene = false }
	wiersze[i] = nowy
	return nowy
end

local function linia(i: number): TextLabel
	local t = linie[i]
	if not t then
		t = etykieta("Line" .. i, FONT_OPIS, OPIS + 1, GRANAT)
		t.TextWrapped = true
		t.TextXAlignment = Enum.TextXAlignment.Left
		t.TextYAlignment = Enum.TextYAlignment.Top
		linie[i] = t
	end
	t.RichText = false -- karta statystyk włącza znaczniki sama (P.pokazUmiejetnosc, info.rich)
	return t
end

local function wysokoscTekstu(tekst: string, rozmiar: number, szer: number): number
	return TextService:GetTextSize(tekst, rozmiar, ENUM_OPIS, Vector2.new(szer, 1000)).Y
end

------------------------------------------------------------------ kolory i ikony statystyk
-- Paweł 30.11, trzy kroki: (1) „zamiast napisów zróbmy ikonkę i ile daje… liczba w kolorze danej statystyki”,
-- (2) po obejrzeniu ikon z panelu treningu: „słabo to widać — zróbmy dalej napis, tylko w kolorze danej statystyki”,
-- (3) „po tej cyfrze jeszcze ikonka, tylko z tego panelu [atrybutów w oknie ekwipunku], a nie z panelu drzewka”.
-- (4) „wygeneruj sobie takie ikony w Higgsfield i je tam wrzuć, bo nasze słabo wyglądają… nazwa, cyfra, odstęp i dopiero
-- ikonka”. Jest więc: napis i liczba w kolorze statystyki, a ZA nimi ikonka z własnego arkusza ikon statystyk
-- (assets/processed/StatIkonyArkusz.png, 512 × 256, osiem komórek 128 px; Higgsfield Nano Banana 2.1, wgrane 30.11
-- po „tak” Pawła — assets/manifest.json: StatIkonyArkusz): ramię — Siła, serce — Kondycja, księga — Inteligencja,
-- but ze skrzydłem — Zręczność, koniczyna — Szczęście, tarcza — Pancerz, miecz — obrażenia broni, puklerz — blok.
-- Kolory napisów: barwy statystyk (dawny panel treningu), rozjaśnione. Przełącznik ikon: P.ikonyStatystyk.
P.ikonyStatystyk = true
local OBRAZ_PANELU = "rbxassetid://129908412953196"
local WYCINEK = 128
local WYCINKI: { [string]: { number } } = {
	Strength = { 0, 0 }, Constitution = { 128, 0 }, Intelligence = { 256, 0 }, Dexterity = { 384, 0 },
	Luck = { 0, 128 }, pancerz = { 128, 128 }, bron = { 256, 128 }, tarcza = { 384, 128 },
}
-- Kolory wpisane na stałe 30.11.2026 (trening AFK wypadł z gry — sesja główna 30.11): to te same barwy stanowisk
-- dawnego panelu treningu, rozjaśnione o 25% w stronę bieli, żeby napis był czytelny na ciemnej tabliczce.
local KOLORY: { [string]: string } = {
	Strength = "F18880", Constitution = "9ADD9A", pancerz = "B0B8CA", Dexterity = "FFD083",
	Intelligence = "92BFFF", Luck = "CE9AF4", bron = "FF9A5E", tarcza = "8FD0FF",
}

local function statWiersza(id: string): { hex: string, wycinek: { number }? }?
	local hex = KOLORY[id]
	if not hex then
		return nil
	end
	return { hex = hex, wycinek = if P.ikonyStatystyk then WYCINKI[id] else nil }
end

-- ten sam wygląd statystyki dla innych okien (karta wyniku kuźni, Paweł 1.12): kolor napisu i wycinek ikony z arkusza
function P.wygladStatystyki(id: string?): any
	local sw = id and statWiersza(id)
	if not sw then
		return nil
	end
	local wy = sw.wycinek
	return { hex = sw.hex, obraz = if wy then OBRAZ_PANELU else nil, wycinek = if wy then Vector2.new(wy[1], wy[2]) else nil,
		rozmiar = Vector2.new(WYCINEK, WYCINEK) }
end

-- Ikonka statystyki stoi w stałej kolumnie po prawej stronie liczby (makieta 03: „ikonki dopasowane objętościowo do
-- pisma i w kolumnie o stałej szerokości”), więc nie trzeba już liczyć długości tekstu.
local function ikonaWiersza(w: Wiersz, wycinek: { number }?)
	if wycinek then
		w.ikona.Image = OBRAZ_PANELU
		w.ikona.ImageRectSize = Vector2.new(WYCINEK, WYCINEK)
		w.ikona.ImageRectOffset = Vector2.new(wycinek[1], wycinek[2])
	end
	w.ikona.Visible = wycinek ~= nil
end

-- wypełnia wiersz: skrót nazwy, liczba, ikonka, plakietka oceny (nil = bez plakietki), różnica przy porównaniu
local function ustawWiersz(i: number, skrot: string, wartosc: string, wycinek: { number }?, ocena: string?, roznica: string?, kolorRoznicy: Color3?,
	plus: string?)
	local w = wiersz(i)
	w.plus.Visible = plus ~= nil
	w.plus.Text = plus or ""
	w.nazwa.Text = skrot
	w.liczba.Text = wartosc
	ikonaWiersza(w, wycinek)
	w.maOcene = ocena ~= nil
	if ocena then
		-- plakietki F–SSS z arkusza kuźni (litera w obrazku); póki nie są wgrane — barwiona plakietka karty z literą
		local gotowa = Kit.Kuznia and Kit.Kuznia.Ocena and Kit.Kuznia.Ocena[ocena]
		if gotowa and gotowa[1] ~= "rbxassetid://0" then
			w.ocena.ImageColor3 = Color3.new(1, 1, 1)
			Oceny.ustaw(w.ocena, ocena)
			w.litera.Visible = false
		else
			local rys = w.ocena:FindFirstChild("Rysunek")
			if rys then
				rys:Destroy()
			end
			w.ocena.Image = K.Ocena
			w.ocena.ImageColor3 = Oceny.KOLORY[ocena] or Oceny.KOLORY.F
			w.litera.Visible = true
			w.litera.Text = ocena
		end
	end
	w.roznica.Visible = roznica ~= nil
	if roznica then
		w.roznica.Text = roznica
		w.roznica.TextColor3 = kolorRoznicy or SZARY
	end
	w.ramka.Visible = true
end

-- rozkłada n wierszy od wysokości y; zwraca wysokość pod ostatnim wierszem. Przy wielu wierszach odstęp maleje.
local function ulozWiersze(n: number, y: number): number
	local skok = if n <= 4 then 44 elseif n == 5 then 40 elseif n == 6 then 36 else 32
	local zOcenami = false
	for i = 1, n do
		zOcenami = zOcenami or wiersze[i].maOcene
	end
	local xNazwy = if zOcenami then X0 + 38 else X0
	local zPlusem = false
	for i = 1, n do
		zPlusem = zPlusem or wiersze[i].plus.Visible
	end
	local dx = if zPlusem then 42 else 0
	for i = 1, n do
		local w = wiersze[i]
		w.ikona.Position = UDim2.new(0, X1 - dx, 0.5, 0)
		w.plus.Position = UDim2.new(0, X1 - dx + 3, 0.5, 1)
		w.plus.Size = UDim2.fromOffset(dx + 14, 22)
		w.ramka.Position = UDim2.fromOffset(0, y)
		w.ramka.Size = UDim2.fromOffset(SZER, skok)
		w.ocena.Visible = w.maOcene
		local zRoznica = w.roznica.Visible
		w.nazwa.Position = UDim2.new(0, xNazwy, 0.5, if zRoznica then -7 else 0)
		w.nazwa.Size = UDim2.fromOffset(64, 20)
		w.roznica.Position = UDim2.new(0, xNazwy, 0.5, 9)
		w.roznica.Size = UDim2.fromOffset(90, 14)
		local szerNazwy = TextService:GetTextSize(w.nazwa.Text, 16, Enum.Font.FredokaOne, Vector2.new(200, 40)).X
		local lewa = xNazwy + szerNazwy + 8
		w.liczba.Position = UDim2.new(0, X_LICZBY - dx, 0.5, 1)
		w.liczba.Size = UDim2.fromOffset(X_LICZBY - dx - lewa, 26)
		y += skok
	end
	for i = n + 1, #wiersze do
		wiersze[i].ramka.Visible = false
	end
	return y
end

-- kolor nagłówka i napisu pod nazwą (rozjaśniony kolor nagłówka, jak „EPIC · JUNGLE” na makiecie)
local function kolorNaglowka(kolor: Color3)
	naglowek.ImageColor3 = kolor
	tRzadkosc.TextColor3 = kolor:Lerp(Color3.new(1, 1, 1), 0.84)
end

-- wielkość karty na ekranie: jak na makiecie (ok. 13% szerokości ekranu 1080p), na małych ekranach nie mniejsza
-- niż czytelna, a gdy karta jest wyższa od ekranu — pomniejszona tak, żeby mieściła się cała
-- Karol 17.12 (zadanie: czytelne opisy): dolna granica 0.72 → 0.9 — na telefonie i w małym oknie karta była zmniejszana
-- tak, że opis miał ok. 9 px; teraz opis 17 × 0.9 ≈ 15 px. Wysoka karta nadal maleje, żeby zmieścić się na ekranie.
local function dopasujSkale(wys: number)
	local ekranY = gui.AbsoluteSize.Y
	local sk = math.clamp(ekranY / 1296, 0.9, 1.15)
	if wys * sk > ekranY - 16 then
		sk = math.max(0.4, (ekranY - 16) / wys)
	end
	skala.Scale = sk
end

------------------------------------------------------------------ statystyki
-- D-272 (Karol 14.12.2026): stan gracza mnoży wpisy kowala i kuźni (broń, pancerz, statystyki) × D.modyfikatory.sprzet.mnoznik
-- przy złożeniu bohatera (swiat/stan_gracza LogikaStanu.sprzetZeSkala). Karta ma pokazywać to, co przedmiot daje w walce
-- (Paweł, playtest #19), więc liczby katalogu i egzemplarzy kuźni mnożymy tak samo; biżuteria (źródło „bizuteria”) bez zmian.
local MNOZNIK_SPRZETU = 2.5
local sprzetWczytany = false
local function mnoznikSprzetuStanu(): number
	if not sprzetWczytany then
		sprzetWczytany = true
		pcall(function()
			local m = workspace:FindFirstChild("StanGracza")
			m = m and m:FindFirstChild("Moduly")
			m = m and m:FindFirstChild("DaneStanu")
			if m and m:IsA("ModuleScript") then
				local D = (require :: any)(m)
				local s = type(D.modyfikatory) == "table" and D.modyfikatory.sprzet
				if type(s) == "table" and type(s.mnoznik) == "number" then
					MNOZNIK_SPRZETU = s.mnoznik
				end
			end
		end)
	end
	return MNOZNIK_SPRZETU
end

function P.mnoznikSprzetu(id: string?): number
	local d: any = id and Stan.definicja(id)
	if d and d.bizuteria then
		return 1
	end
	return mnoznikSprzetuStanu()
end

-- wartość statystyki w walce, zaokrąglona jak w LogikaStanu.sprzetZeSkala: broń i pancerz do setnych, statystyki do
-- całości, szansa bloku tarczy bez mnożnika
function P.wWalce(stat: string, v: number, m: number?): number
	local k = m or mnoznikSprzetuStanu()
	if k == 1 or type(v) ~= "number" or stat == "tarcza" then
		return v
	end
	if stat == "bron" or stat == "pancerz" then
		return math.floor(v * k * 100 + 0.5) / 100
	end
	return math.floor(v * k + 0.5)
end

local function surowe(id: string?, ulepszenie: number?, definicja: any?): { [string]: number }
	local w: { [string]: number } = {}
	-- egzemplarz z kuźni (EkwipunekStan.zKuzni): statystyki wylosowane przy wykuciu zamiast bazowych z katalogu
	local def = definicja or (id and Stan.definicja(id))
	if def and def.staty then
		return table.clone(def.staty)
	end
	local p = id and wgId[id]
	if not p then
		return w
	end
	local lvl = ulepszenie or 0
	for _, s in ipairs(Dane.statystyki) do
		local v = (p.baza[s.id] or 0) + lvl * (p.krok[s.id] or 0)
		if v ~= 0 then
			w[s.id] = v
		end
	end
	return w
end

function P.staty(id: string?, ulepszenie: number?, definicja: any?): { [string]: number }
	local w = surowe(id, ulepszenie, definicja)
	local m = P.mnoznikSprzetu(id)
	if m ~= 1 then
		for k, v in w do
			w[k] = P.wWalce(k, v, m)
		end
	end
	return w
end

local function ulepszenieZeStanu(id: string?): number
	local d = id and Stan.definicja(id)
	return if d and type(d.poziom) == "number" then d.poziom else 0
end

local function liczba(v: number, stat: string): string
	if stat == "tarcza" then
		return string.format("%d%%", math.floor(v * 100 + 0.5))
	end
	if math.abs(v) >= 1000 or v == math.floor(v) then
		return Liczby.skrot(v) -- D-252: duże liczby ze skrótem K, M, B, T
	end
	return string.format("%.1f", v)
end

-- przedział obrażeń „10.95-11.2K”: gdy obie liczby mają tę samą literę, zostaje jedna na końcu (makieta 03)
local function przedzial(od: number, do_: number): string
	local a, b = Liczby.skrot(od), Liczby.skrot(do_)
	if od == do_ then
		return a
	end
	local la, lb = string.match(a, "%a$"), string.match(b, "%a$")
	if la and la == lb then
		a = string.sub(a, 1, -2)
	end
	return a .. "-" .. b
end

------------------------------------------------------------------ obrażenia broni
-- Paweł 29.11: „przy opisach broni dodać, że zadają one określone obrażenia”. Wiersz „Hit” pokazuje, ile bije sama
-- broń na dzisiejszym poziomie gracza: (wzór poziomu stanu gracza + premia Damage przedmiotu) × rozrzut ciosu.
-- To te same liczby co w walce (swiat/stan_gracza: wzor.bron_baza / bron_na_poziom; silnik walki: rozrzut_min /
-- rozrzut_zakres), bez Siły i mnożnika klasy — dochodzą w walce. Wzór czytamy z modułu stanu gracza, gdy jest.
-- Karol 18.12 (zadanie: statystyki ×10): zapas jak DaneStanu.wzor po skali (bron_baza 80, bron_na_poziom 10)
local WZOR_BRONI = { baza = 80, na_poziom = 10, rozrzut_min = 0.9, rozrzut_maks = 1.1 }
local wzorWczytany = false
local function wzorBroni()
	if not wzorWczytany then
		wzorWczytany = true
		pcall(function()
			local m = workspace:FindFirstChild("StanGracza")
			m = m and m:FindFirstChild("Moduly")
			m = m and m:FindFirstChild("DaneStanu")
			if m and m:IsA("ModuleScript") then
				local D = (require :: any)(m)
				if type(D.wzor) == "table" and type(D.wzor.bron_baza) == "number" and type(D.wzor.bron_na_poziom) == "number" then
					WZOR_BRONI.baza, WZOR_BRONI.na_poziom = D.wzor.bron_baza, D.wzor.bron_na_poziom
				end
			end
		end)
	end
	return WZOR_BRONI
end

-- D-269: broń z kuźni — ocena obrażeń mnoży cały cios (mnoznik), a rozrzut broni zastępuje stały 0,9–1,1
-- (te same wzory co stan gracza i silnik walki: obrażenia × mnożnik, cios × (1 − rozrzut … 1 + rozrzut))
function P.obrazeniaBroni(premia: number?, mnoznik: number?, rozrzut: number?): (number, number)
	local W = wzorBroni()
	local poziom = tonumber(Players.LocalPlayer:GetAttribute("Level")) or 1
	local srodek = math.max(1, W.baza + W.na_poziom * poziom + (premia or 0))
	if mnoznik and mnoznik ~= 1 then
		srodek = math.max(1, srodek * mnoznik)
	end
	local lo, hi = W.rozrzut_min, W.rozrzut_maks
	if rozrzut then
		lo, hi = 1 - rozrzut, 1 + rozrzut
	end
	return math.floor(srodek * lo + 0.5), math.floor(srodek * hi + 0.5)
end

-- Paweł 26.12 („w upgraderze inne wartości niż ma przedmiot”): te same napisy co na karcie dla innych okien —
-- P.tekstObrazen: przedział ciosu broni z kuźni (premia prosto z egzemplarza, przed mnożnikiem sprzętu),
-- P.tekstLiczby: liczba statystyki już przeliczonej przez P.wWalce
function P.tekstObrazen(premia: number?, mnoznik: number?, rozrzut: number?): string
	return przedzial(P.obrazeniaBroni(P.wWalce("bron", premia or 0), mnoznik, rozrzut))
end
function P.tekstLiczby(v: number, stat: string): string
	return liczba(v, stat)
end

-- mnożnik ciosu i rozrzut broni egzemplarza z kuźni (nil = zwykła broń)
local function parametryBroni(id: string?, definicja: any?): (number?, number?)
	if definicja then -- przedmiot ze sklepu: ocena F nie mnoży ciosu, rozrzut stoi w danych setu (gdy jest)
		return nil, tonumber(definicja.rozrzut) or 0 -- bez pola: jedna liczba (środek), nie zgadnięty przedział
	end
	local d: any = id and Stan.definicja(id)
	local e = d and d.egz
	if type(e) ~= "table" then
		return nil, nil
	end
	return tonumber(e.mnoznikCiosu), tonumber(e.rozrzut)
end

-- obrażenia przedmiotu dla karty wyniku kuźni (Paweł 1.12: „jeśli wypada broń, pokazywać też jej obrażenia przed
-- statystykami”); nil, gdy to nie broń — tarcza z zakładki WEAPONS ma slot OffHand i obrażeń nie pokazuje, jak tutaj
function P.obrazeniaPrzedmiotu(id: string?): (number?, number?)
	local p = id and wgId[id]
	local d = id and Stan.definicja(id)
	if ((p and p.slot) or (d and d.slot)) ~= "Weapon" then
		return nil, nil
	end
	local m, r = parametryBroni(id)
	return P.obrazeniaBroni(P.staty(id).bron, m, r)
end

------------------------------------------------------------------ pokazywanie
local aktywny: GuiObject? = nil

-- dotyk (telefon) — opis w nagłówku pliku
local DRGNIECIE = 14 -- px: tyle może drgnąć palec, żeby stuknięcie nie było przeciąganiem
local obiektKarty: GuiObject? = nil -- przedmiot, przy którym stoi karta (nil, gdy okno narysowało go od nowa)
local oknoKarty: ScreenGui? = nil
local kluczKarty: string? = nil -- co karta pokazuje (id przedmiotu albo nazwa umiejętności)
local daneKarty: (() -> (string?, boolean?))? = nil
local czasWejscia, czasKontroli = 0, 0
local dotykKarty, przypieta = false, false
local palec: InputObject?, puszczony: InputObject?, puszczonyCzas = nil, nil, 0
local palecStart = Vector2.zero
local przyProstokacie: Rect? = nil -- prostokąt przedmiotu w układzie karty
local zamknietaKarta: Rect?, zamknietaCzas = nil, 0
-- niewidzialny przycisk na przypiętej karcie: stuknięcie w nią nie trafia w okno pod spodem
local oslona = Instance.new("TextButton")
oslona.Name = "TapToClose"
oslona.BackgroundTransparency = 1
oslona.Text = ""
oslona.AutoButtonColor = false
oslona.Selectable = false
oslona.Size = UDim2.fromScale(1, 1)
oslona.ZIndex = 50
oslona.Visible = false
oslona.Parent = ramka

local function prostokatObiektu(o: GuiObject): Rect
	local p = o.AbsolutePosition - gui.AbsolutePosition
	return Rect.new(p, p + o.AbsoluteSize)
end
local function wProstokacie(r: Rect, p: Vector2): boolean
	return p.X >= r.Min.X and p.X <= r.Max.X and p.Y >= r.Min.Y and p.Y <= r.Max.Y
end

local function ustawPozycje()
	if not ramka.Visible then
		return
	end
	local ekran = gui.AbsoluteSize
	local w, h = ramka.AbsoluteSize.X, ramka.AbsoluteSize.Y
	if dotykKarty then
		if obiektKarty then
			przyProstokacie = prostokatObiektu(obiektKarty)
		end
		local r = przyProstokacie
		if r then
			-- po stronie, gdzie jest więcej miejsca: przy przedmiocie z plecaka karta leży na postaci, a reszta plecaka
			-- zostaje odsłonięta do dalszego stukania; przy założonym — na odwrót
			local prawo, lewo = ekran.X - 6 - r.Max.X, r.Min.X - 6
			local x = if prawo >= lewo then math.min(r.Max.X + 8, ekran.X - 6 - w) else math.max(6, r.Min.X - 8 - w)
			local y = math.clamp((r.Min.Y + r.Max.Y) / 2 - h * 0.4, 8, math.max(8, ekran.Y - h - 8))
			ramka.Position = UDim2.fromOffset(x, y)
			return
		end
	end
	local m = UIS:GetMouseLocation()
	local x = m.X + 24
	local y = m.Y - h * 0.3
	if x + w > ekran.X - 8 then
		x = m.X - w - 24
	end
	y = math.clamp(y, 8, math.max(8, ekran.Y - h - 8))
	ramka.Position = UDim2.fromOffset(x, y)
end

local ZIELONY, CZERWONY = Color3.fromRGB(31, 154, 58), Color3.fromRGB(214, 60, 50)

local function tekstRoznicy(r: number, stat: string): (string, Color3)
	if r > 0 then
		return "+" .. liczba(r, stat), ZIELONY
	elseif r < 0 then
		return "−" .. liczba(-r, stat), CZERWONY
	end
	return "0", SZARY
end

local function schowajLinie(od: number)
	for i = od, #linie do
		linie[i].Visible = false
	end
end

function P.pokaz(id: string?, opcje: any?)
	if not id then
		P.schowaj()
		return
	end
	opcje = opcje or {}
	local p = wgId[id]
	local obca = if type(opcje.definicja) == "table" then opcje.definicja else nil -- przedmiot ze sklepu za Robuxy
	local d = obca or Stan.definicja(id)
	local ulep = opcje.ulepszenie or (if obca then 0 else ulepszenieZeStanu(id))
	tNazwa.Text = (if p then p.nazwa elseif d then d.name else id) .. (if ulep > 0 then "  +" .. ulep else "")
	local stopien = p and p.stopien or (d and d.stopien) or nil
	local sklepowy, rzadkoscSetu = zeSklepu(id)
	local pochodzenie = if sklepowy or obca then POCHODZENIE_SKLEPU else NAZWY_STOPNI[stopien or ""]
	-- rzadkość egzemplarza z kuźni (D-194): nagłówek w jej kolorze; przedmioty bez rzadkości — COMMON
	local rzadkosc = d and d.rzadkosc or rzadkoscSetu
	local rz = rzadkosc and RZADKOSCI[rzadkosc]
	tRzadkosc.Text = (if rz then string.upper(rz.nazwa) elseif rzadkosc then string.upper(rzadkosc) else "COMMON")
		.. (if pochodzenie then " · " .. pochodzenie else "")
	local klucz = if rzadkosc then string.lower(rzadkosc) else "common"
	kolorNaglowka(Color3.fromHex(Kit.Kolor[klucz] or Kit.Kolor.common))

	-- porównanie z założonym w tym samym slocie
	local porownaj: { [string]: number }? = nil
	local zalozonyId: string? = nil
	if P.porownanie and p and not opcje.zalozony then
		zalozonyId = Stan.equip[SLOT_EQ[p.slot] or ""]
		if zalozonyId and zalozonyId ~= id then
			porownaj = P.staty(zalozonyId, ulepszenieZeStanu(zalozonyId))
		end
	end
	local moje = P.staty(id, ulep, obca)
	-- oceny statystyk egzemplarza (D-247: F…SSS) — plakietka stoi tylko przy statystyce, która ma ocenę
	-- egzemplarz z kuźni ma oceny w d.egz.oceny (KuzniaSerwer → Stan.zKuzni), inne źródła mogą je dać wprost w d.oceny
	local dd: any = d
	local oceny: { [string]: string } = if dd and type(dd.oceny) == "table" then dd.oceny
		elseif dd and type(dd.egz) == "table" and type(dd.egz.oceny) == "table" then dd.egz.oceny
		else {}
	local n = 0
	if ((p and p.slot) or (d and d.slot)) == "Weapon" then
		n = 1
		local od, do_ = P.obrazeniaBroni(moje.bron, parametryBroni(id, obca))
		local sb = statWiersza("bron")
		-- Paweł 30.11: przy broni JEDEN wiersz obrażeń z przedziałem i mieczykiem; osobnego „Damage +N” nie ma
		local rt: string?, rk: Color3? = nil, nil
		if porownaj then
			local od2, do2 = P.obrazeniaBroni(porownaj.bron, parametryBroni(zalozonyId))
			rt, rk = tekstRoznicy(math.floor(((od + do_) - (od2 + do2)) / 2 + 0.5), "bron")
		end
		ustawWiersz(1, SKROTY.bron, przedzial(od, do_), sb and sb.wycinek, oceny.bron or oceny.Damage, rt, rk)
	end
	local bron = n == 1 -- wiersz obrażeń broni już stoi: premii „bron” nie powtarzamy
	for _, st in ipairs(Dane.statystyki) do
		local v = moje[st.id] or 0
		local inny = if porownaj then (porownaj[st.id] or 0) else nil
		if (v ~= 0 or (inny and inny ~= 0)) and not (bron and st.id == "bron") then
			n += 1
			local sw = statWiersza(st.id)
			local rt: string?, rk: Color3? = nil, nil
			if inny then
				rt, rk = tekstRoznicy(v - inny, st.id)
			end
			-- biżuteria (Paweł 12.12, kanon notatki biżuterii): premia z łączenia duplikatów osobno w nawiasie — „12 (+2)”
			local plusL = if dd and type(dd.plusy) == "table" then dd.plusy[st.id] else nil
			local maPlus = type(plusL) == "number" and plusL > 0
			local tekstL = if maPlus then liczba(v - plusL, st.id) else liczba(v, st.id)
			ustawWiersz(n, SKROTY[st.id] or string.upper(st.nazwa), tekstL, sw and sw.wycinek, oceny[st.id], rt, rk,
				if maPlus then "(+" .. liczba(plusL, st.id) .. ")" else nil)
		end
	end
	-- układ
	local y = ulozWiersze(n, GORA + 6)
	if n == 0 and d and d.skladnik then
		-- Karol 16.12 (D-292): składnik w plecaku — co to jest, ile sztuk i za ile się sprzeda (cały stos)
		local tier = ({ "I", "II", "III", "IV", "V" })[tonumber(d.pozycja) or 0]
		local ile = tonumber(d.ile) or 1
		local cenaSzt = tonumber(d.cenaSztuki)
		local teksty = {
			"Forge ingredient" .. (if tier then " · tier " .. tier else ""),
			"x" .. Liczby.skrot(ile) .. " in your bag" .. (if cenaSzt then " · sells for " .. Liczby.skrot(cenaSzt * ile) .. " fish" else ""),
		}
		for i, tekst in ipairs(teksty) do
			local t = linia(i)
			t.Text = tekst
			t.TextColor3 = if i == 1 then GRANAT else SZARY_OPIS
			t.TextXAlignment = Enum.TextXAlignment.Left
			-- Karol 17.12 (czytelne opisy): wysokość z tekstu — większa czcionka bywa w dwóch linijkach
			local szerT = SZER - X0 - 24
			local h = wysokoscTekstu(tekst, OPIS + 1, szerT)
			t.Position = UDim2.fromOffset(X0, y + 6)
			t.Size = UDim2.fromOffset(szerT, h + 2)
			t.Visible = true
			y += h + 4
		end
		y += 6
		schowajLinie(#teksty + 1)
	elseif n == 0 and p then
		local t = linia(1)
		t.Text = "No bonus stats"
		t.TextColor3 = SZARY_OPIS
		t.TextXAlignment = Enum.TextXAlignment.Center
		t.Position = UDim2.fromOffset(30, y + 8)
		t.Size = UDim2.fromOffset(SZER - 60, OPIS + 6)
		t.Visible = true
		y += 36
		schowajLinie(2)
	else
		schowajLinie(1)
	end
	local zakl = if d and d.egz then d.egz.zaklecie else nil
	if type(zakl) == "table" then
		local tier = (d :: any).egz.tierZaklecia or 1
		local nazwaTieru = if KDane and KDane.Tiery and KDane.Tiery[tier] then " " .. KDane.Tiery[tier].nazwa else ""
		local opis = ""
		pcall(function()
			opis = if KDane and KDane.opisZaklecia then KDane.opisZaklecia(zakl, tier) else (zakl.opis or "")
		end)
		local rzZ = RZADKOSCI[zakl.rzadkosc or ""]
		local kolor: Color3 = if rzZ and typeof(rzZ.kolor) == "Color3" then rzZ.kolor else Color3.fromRGB(126, 240, 150)
		y += 2
		kreska.Position = UDim2.fromOffset(X0 - 2, y)
		kreska.Size = UDim2.fromOffset(SZER - 2 * (X0 - 2), 2)
		kreska.Visible = true
		y += 10
		tZaklecie.Text = "ENCHANT: " .. string.upper(tostring(zakl.nazwa or zakl.id or "?")) .. nazwaTieru
		tZaklecie.TextColor3 = kolor
		tZaklecie.Position = UDim2.fromOffset(28, y)
		tZaklecie.Size = UDim2.fromOffset(SZER - 56, 24)
		tZaklecie.Visible = true
		y += 27
		if opis ~= "" then
			local wysZ = wysokoscTekstu(opis, OPIS, SZER - 64)
			tOpisZaklecia.Text = opis
			tOpisZaklecia.TextColor3 = kolor:Lerp(Color3.fromRGB(10, 30, 30), 0.68)
			tOpisZaklecia.Position = UDim2.fromOffset(32, y)
			tOpisZaklecia.Size = UDim2.fromOffset(SZER - 64, wysZ + 2)
			tOpisZaklecia.Visible = true
			y += wysZ + 6
		else
			tOpisZaklecia.Visible = false
		end
	else
		kreska.Visible = false
		tZaklecie.Visible = false
		tOpisZaklecia.Visible = false
	end
	local tekstSetu = P.tekstSetu(id, true)
	if tekstSetu then
		tZestaw.Text = tekstSetu
		local czysty = string.gsub(tekstSetu, "<[^>]+>", "")
		local wysS = wysokoscTekstu(czysty, OPIS, SZER - 64)
		y += 4
		tZestaw.Position = UDim2.fromOffset(32, y)
		tZestaw.Size = UDim2.fromOffset(SZER - 64, wysS + 2)
		tZestaw.Visible = true
		y += wysS + 6
	else
		tZestaw.Visible = false
	end
	-- D-269: przedmiot z kuźni — podpis, że statystyki losują się przy każdym wykuciu
	if d and type((d :: any).egz) == "table" and not sklepowy then -- część setu ze sklepu ma stałe statystyki
		tLosowe.Position = UDim2.fromOffset(32, y + 2)
		tLosowe.Size = UDim2.fromOffset(SZER - 64, OPIS_MALY + 4)
		tLosowe.Visible = true
		y += OPIS_MALY + 8
	else
		tLosowe.Visible = false
	end
	-- wymaganego poziomu na karcie nie ma (D-255); zostaje tylko podpis porównania
	if porownaj and zalozonyId then
		local zd = wgId[zalozonyId]
		tWymog.Text = "vs equipped: " .. (if zd then zd.nazwa else zalozonyId)
		local wysW = wysokoscTekstu(tWymog.Text, OPIS_MALY, SZER - 64)
		tWymog.Position = UDim2.fromOffset(32, y + 2)
		tWymog.Size = UDim2.fromOffset(SZER - 64, wysW + 2)
		tWymog.Visible = true
		y += wysW + 6
	else
		tWymog.Visible = false
	end
	if opcje.cena and opcje.cena > 0 then
		cena.Visible = true
		tCena.Text = Liczby.skrot(opcje.cena)
		cena.Position = UDim2.fromOffset(30, y + 2)
		cena.Size = UDim2.fromOffset(SZER - 60, 26)
		y += 30
	else
		cena.Visible = false
	end
	local wys = math.max(MIN_WYS, y + 8 + DOL_RAMY)
	ramka.Size = UDim2.fromOffset(SZER, wys)
	dopasujSkale(wys)
	ramka.Visible = true
	ustawPozycje()
end

-- Paweł 26.11: podpowiedź umiejętności z listy umiejętności i pasa slotów — co robi, ile many kosztuje, obrażenia
-- info = { nazwa, rodzaj = "ACTIVE"|"PASSIVE", mana, opis = { linie }, drzewko = "…", stopka = "…" }
function P.pokazUmiejetnosc(info: any)
	if not info then
		P.schowaj()
		return
	end
	tNazwa.Text = info.nazwa or "?"
	tLosowe.Visible = false
	kreska.Visible = false
	tZaklecie.Visible = false
	tOpisZaklecia.Visible = false
	tZestaw.Visible = false
	cena.Visible = false
	local mana = tonumber(info.mana) or 0
	tRzadkosc.Text = (info.rodzaj or "SKILL") .. (if mana > 0 then " · " .. mana .. " MANA" else "")
	kolorNaglowka(if info.rodzaj == "PASSIVE" then Color3.fromRGB(44, 132, 226) else Color3.fromRGB(232, 150, 22))
	local teksty = table.clone(info.opis or {})
	if info.drzewko and info.drzewko ~= "" then
		table.insert(teksty, info.drzewko)
	end
	ulozWiersze(0, GORA)
	local y = GORA + 10
	for i, l in ipairs(teksty) do
		local t = linia(i)
		-- 22.12.2026 (uwaga 12 Karola): info.rich = linie ze znacznikami <font …>, ważne liczby grubsze i kolorowe
		-- (do 20 px); wysokość liczona z samego tekstu w większym rozmiarze, żeby dłuższy wiersz się zmieścił
		local rich = info.rich == true
		t.RichText = rich
		t.Text = l
		t.TextColor3 = GRANAT
		t.TextXAlignment = Enum.TextXAlignment.Left
		local h = if rich and string.find(l, "size=", 1, true) then wysokoscTekstu((string.gsub(l, "<[^>]+>", "")), 20, SZER - 60) else wysokoscTekstu(if rich then (string.gsub(l, "<[^>]+>", "")) else l, OPIS + 1, SZER - 60)
		t.Position = UDim2.fromOffset(30, y)
		t.Size = UDim2.fromOffset(SZER - 60, h + 2)
		t.Visible = true
		y += h + 6
	end
	schowajLinie(#teksty + 1)
	local stopka = info.stopka or ""
	if stopka ~= "" then
		tWymog.Text = stopka
		local wysW = wysokoscTekstu(stopka, OPIS_MALY, SZER - 64)
		tWymog.Position = UDim2.fromOffset(32, y + 2)
		tWymog.Size = UDim2.fromOffset(SZER - 64, wysW + 2)
		tWymog.Visible = true
		y += wysW + 6
	else
		tWymog.Visible = false
	end
	local wys = math.max(MIN_WYS, y + 8 + DOL_RAMY)
	ramka.Size = UDim2.fromOffset(SZER, wys)
	dopasujSkale(wys)
	ramka.Visible = true
	ustawPozycje()
end

function P.schowaj()
	if przypieta then
		zamknietaKarta = Rect.new(ramka.AbsolutePosition, ramka.AbsolutePosition + ramka.AbsoluteSize)
		zamknietaCzas = os.clock()
	end
	ramka.Visible = false
	oslona.Visible = false
	aktywny = nil
	obiektKarty, oknoKarty, daneKarty, przyProstokacie = nil, nil, nil, nil
	dotykKarty, przypieta = false, false
end

-- pos jak InputObject.Position (bez paska Robloxa). Liczy się też karta zamknięta przed chwilą tym samym dotknięciem
function P.naKarcie(pos: Vector2): boolean
	if przypieta and ramka.Visible then
		return wProstokacie(Rect.new(ramka.AbsolutePosition, ramka.AbsolutePosition + ramka.AbsoluteSize), pos)
	end
	return zamknietaKarta ~= nil and os.clock() - zamknietaCzas < 0.1 and wProstokacie(zamknietaKarta, pos)
end

local function stuka(): boolean -- palec leży na ekranie i prawie się nie ruszył
	local p = palec or (if os.clock() - puszczonyCzas < 0.1 then puszczony else nil)
	return p ~= nil and (Vector2.new(p.Position.X, p.Position.Y) - palecStart).Magnitude <= DRGNIECIE
end

-- palec puszczony na przedmiocie: karta zostaje; false = nie przypinamy (przeciąganie, MULTI SELL, przedmiotu już nie ma)
local function przypnij(): boolean
	local dane = daneKarty
	if not (dane and stuka()) then
		return false
	end
	local klucz, bez = dane()
	if bez or (obiektKarty and klucz ~= kluczKarty) then
		return false
	end
	dotykKarty, przypieta = true, true
	oslona.Visible = true
	return true
end

-- wspólne podpięcie karty; dane() -> klucz, bezPrzypiecia; pokaz() rysuje kartę
local function podlacz(obiekt: GuiObject, dane: () -> (string?, boolean?), pokaz: () -> ())
	obiekt.MouseEnter:Connect(function()
		if przypieta and P.naKarcie(UIS:GetMouseLocation() + gui.AbsolutePosition) then
			return -- stuknięcie w kartę leżącą nad innym przedmiotem
		end
		local klucz = dane()
		if klucz then
			P.schowaj()
			aktywny = obiekt
			obiektKarty, daneKarty, kluczKarty = obiekt, dane, klucz
			oknoKarty = obiekt:FindFirstAncestorWhichIsA("ScreenGui")
			przyProstokacie = prostokatObiektu(obiekt)
			czasWejscia = os.clock()
			pokaz()
		end
	end)
	obiekt.MouseLeave:Connect(function()
		if aktywny == obiekt and not przypieta and not przypnij() then
			P.schowaj()
		end
	end)
	obiekt.AncestryChanged:Connect(function()
		if aktywny == obiekt and not obiekt:IsDescendantOf(game) then
			-- Index po stuknięciu rysuje listę od nowa: karta zostaje tam, gdzie był kafelek
			aktywny, obiektKarty = nil, nil
			if not przypieta and not przypnij() then
				P.schowaj()
			end
		end
	end)
end

function P.podepnijUmiejetnosc(obiekt: GuiObject, dane: () -> any)
	podlacz(obiekt, function()
		local info = dane()
		return info and tostring(info.nazwa) or nil, false
	end, function()
		P.pokazUmiejetnosc(dane())
	end)
end

function P.podepnij(obiekt: GuiObject, dane: () -> (string?, any?))
	podlacz(obiekt, function()
		local id, opcje = dane()
		return id, type(opcje) == "table" and opcje.bezPrzypiecia == true
	end, function()
		P.pokaz(dane())
	end)
end

UIS.InputBegan:Connect(function(input)
	if input.UserInputType ~= Enum.UserInputType.Touch then
		return
	end
	if palec == nil then
		palec, palecStart = input, Vector2.new(input.Position.X, input.Position.Y)
	end
	if ramka.Visible then
		if os.clock() - czasWejscia > 0.05 then
			P.schowaj() -- karta z poprzedniego stuknięcia (nową pokazuje MouseEnter, które przychodzi przed tym zdarzeniem)
		else
			dotykKarty = true
			ustawPozycje()
		end
	end
end)
UIS.InputChanged:Connect(function(input)
	if input == palec and przypieta and not stuka() then
		P.schowaj() -- palec ruszył dalej: to przeciąganie
	end
end)
UIS.InputEnded:Connect(function(input)
	if input == palec then
		palec, puszczony, puszczonyCzas = nil, input, os.clock()
	end
end)

function P.ustawPorownanie(wl: boolean)
	P.porownanie = wl
	zmiana:Fire(wl)
end

RunService.RenderStepped:Connect(function()
	if ramka.Visible then
		ustawPozycje()
		if przypieta then
			local o = oknoKarty
			if not o or not o.Enabled or not o:IsDescendantOf(game) or (obiektKarty and not obiektKarty.Visible) then
				P.schowaj()
			elseif obiektKarty and daneKarty and os.clock() - czasKontroli > 0.2 then
				czasKontroli = os.clock()
				if (daneKarty :: any)() ~= kluczKarty then
					P.schowaj() -- przedmiot założony, sprzedany albo inna strona plecaka
				end
			end
		-- okno, w którym był obiekt, zamknięte -> chowamy
		elseif aktywny then
			local sg = aktywny:FindFirstAncestorWhichIsA("ScreenGui")
			if not aktywny.Visible or (sg and not sg.Enabled) then
				P.schowaj()
			end
		end
	end
end)

gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

return P
