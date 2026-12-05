--!strict
--[[
	PodpowiedzPrzedmiotu — wspólna podpowiedź przy najechaniu na przedmiot (Paweł 26.11) w oknie Index, ekwipunku
	i sklepie. Tło: ta sama tabliczka co podpowiedź peta (PodpowiedzPeta), rozciągana w pionie (Slice).
	Pokazuje: nazwę, rzadkość i krainę (stopień), statystyki przedmiotu, wymagany poziom, a w sklepie cenę z rybką.

	Statystyki: katalog Karola (Shared.IndeksPrzedmioty: baza + poziom ulepszenia × krok — ten sam wzór co kowal).
	Przedmioty spoza katalogu (testowe, startowe z Shared.Items) pokazują samą nazwę.

	Porównanie (przycisk COMPARE w sklepie i ekwipunku): gdy włączone, przy każdej statystyce widać różnicę względem
	przedmiotu założonego w tym samym slocie — zielone +N, czerwone −N, szare 0.

	API:
		P.podepnij(gui, () -> (id?, opcje?))   -- najechanie na gui pokazuje podpowiedź przedmiotu zwróconego przez funkcję
			opcje = { cena: number?, ulepszenie: number?, zalozony: boolean? }
		P.pokaz(id, opcje?), P.schowaj()
		P.porownanie: boolean, P.ustawPorownanie(bool), P.Zmiana (BindableEvent: przełączono porównanie)
		P.staty(id, ulepszenie?) -> { [stat]: number }
		P.podepnijUmiejetnosc(gui, () -> info?), P.pokazUmiejetnosc(info) -- umiejętności (zakładka SKILLS, pas slotów)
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

local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local FONT_MALY = Font.new("rbxasset://fonts/families/GothamSSm.json", Enum.FontWeight.Bold)
local KREMOWY = Color3.fromHex("FCE3B0")
local NAZWY_STOPNI = { start = "STARTER", las = "FOREST", bagno = "SWAMP", dzungla = "JUNGLE" }
local SLOT_EQ = { Weapon = "Slot_Weapon", OffHand = "Slot_OffHand", Helmet = "Slot_Helmet", Chest = "Slot_Chest",
	Gloves = "Slot_Gloves", Belt = "Slot_Belt", Boots = "Slot_Boots" }
local SZER, LINIA = 300, 22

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
ramka.Image = Dane.obrazy.podpowiedz
ramka.ScaleType = Enum.ScaleType.Slice
ramka.SliceCenter = Rect.new(70, 70, 442, 234)
ramka.SliceScale = 0.55
ramka.Visible = false
ramka.Parent = gui
local skala = Instance.new("UIScale")
skala.Parent = ramka

local function etykieta(nazwa: string, font: Font, rozmiar: number, kolor: Color3, obrys: number?): TextLabel
	local t = Instance.new("TextLabel")
	t.Name = nazwa
	t.BackgroundTransparency = 1
	t.FontFace = font
	t.TextSize = rozmiar
	t.TextColor3 = kolor
	t.TextXAlignment = Enum.TextXAlignment.Left
	t.ZIndex = 2
	if obrys then
		local s = Instance.new("UIStroke")
		s.Thickness = obrys
		s.Color = Color3.fromHex("1A1008")
		s.Parent = t
	end
	t.Parent = ramka
	return t
end

local tNazwa = etykieta("ItemName", FONT, 24, Color3.new(1, 1, 1), 2)
tNazwa.TextWrapped = true
local tRzadkosc = etykieta("Rarity", FONT, 16, Color3.new(1, 1, 1), 1.5)
local wiersze: { TextLabel } = {}
local tWymog = etykieta("Req", FONT_MALY, 14, KREMOWY)
-- Paweł 2.12: zaklęty przedmiot ma pod statystykami nazwę zaklęcia z tierem (w kolorze rzadkości zaklęcia) i opis,
-- co robi — te same teksty co w oknie enchantera (KuzniaDane.opisZaklecia)
local tZaklecie = etykieta("Enchant", FONT_MALY, 15, Color3.fromHex("BFF4FF"))
tZaklecie.RichText = true
tZaklecie.TextWrapped = true
tZaklecie.TextYAlignment = Enum.TextYAlignment.Top
tZaklecie.Visible = false
-- Paweł 5.12: przedmiot z setu pokazuje „Set (nazwa) 1/5” i premię za cały komplet (Shared.PremieSetow, propozycja)
local tZestaw = etykieta("Set", FONT_MALY, 15, Color3.fromHex("9ADD9A"))
tZestaw.RichText = true
tZestaw.TextWrapped = true
tZestaw.TextYAlignment = Enum.TextYAlignment.Top
tZestaw.Visible = false
local PremieSetow: any = nil
pcall(function()
	PremieSetow = require(RS:WaitForChild("Shared"):WaitForChild("PremieSetow", 10))
end)
local KOLOR_SETU = { common = "9ADD9A", epic = "C77DFF", legendary = "FFB13B", unique = "FF5A4E" }

-- id przedmiotu bazowego (egzemplarz kuźni → przedmiot z katalogu)
local function bazowy(id: string?): string?
	if not id then
		return nil
	end
	local d = Stan.definicja(id)
	return if d and d.bazaId then d.bazaId else id
end

-- tekst setu przedmiotu albo nil: nagłówek z licznikiem założonych części i premia za komplet
function P.tekstSetu(id: string?): string?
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
	local hex = KOLOR_SETU[z.rzadkosc] or "9ADD9A"
	return '<font color="#' .. hex .. '"><b>Set (' .. z.nazwa .. ") " .. n .. "/" .. #z.czesci .. "</b></font>\n"
		.. '<font color="#' .. (if pelny then "6BE36B" else "9AA3B5") .. '">Full set bonus: ' .. z.opis
		.. (if pelny then " (ACTIVE)" else "") .. "</font>"
end
local cena = Instance.new("Frame")
cena.Name = "Price"
cena.BackgroundTransparency = 1
cena.ZIndex = 2
cena.Parent = ramka
local rybka = Instance.new("ImageLabel")
rybka.BackgroundTransparency = 1
rybka.Image = Dane.obrazy.rybka
rybka.ScaleType = Enum.ScaleType.Fit
rybka.Size = UDim2.fromOffset(28, 28)
rybka.ZIndex = 3
rybka.Parent = cena
local tCena = etykieta("Amount", FONT, 22, Color3.fromHex("FFD65A"), 2)
tCena.Parent = cena
tCena.Position = UDim2.fromOffset(34, 0)
tCena.Size = UDim2.fromOffset(200, 28)

local function wiersz(i: number): TextLabel
	local w = wiersze[i]
	if not w then
		w = etykieta("Stat" .. i, FONT_MALY, 16, KREMOWY)
		w.RichText = true
		wiersze[i] = w
	end
	return w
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

-- ikonka ZA tekstem wiersza (nil = wiersz bez ikony). Roblox nie umie wstawić obrazka w środek tekstu, więc ikonka
-- jest osobnym obrazkiem przyklejonym do końca napisu (Paweł 30.11: „wyliczyć długość tekstu i wrzucić kilka pikseli
-- dalej od końca, na tej samej wysokości”). UWAGA: okienko jest skalowane (UIScale), a TextBounds to piksele ekranu
-- JUŻ po skalowaniu — pozycję dziecka podaje się przed skalowaniem, więc szerokość trzeba podzielić przez skalę
-- (bez tego ikonka wchodziła na napis).
local ODSTEP_IKONY = 8
local function zaTekstem(t: TextLabel): number
	local skala = if t.Size.X.Offset > 0 and t.AbsoluteSize.X > 0 then t.AbsoluteSize.X / t.Size.X.Offset else 1
	local szer = t.TextBounds.X / skala
	if szer <= 0 then
		szer = TextService:GetTextSize(t.ContentText, t.TextSize, Enum.Font.GothamBold, Vector2.new(1000, 100)).X
	end
	return math.ceil(szer) + ODSTEP_IKONY
end

local function ikonaWiersza(t: TextLabel, wycinek: { number }?)
	local ik = t:FindFirstChild("Ikona") :: ImageLabel?
	if not ik then
		if not wycinek then
			return
		end
		local nowa = Instance.new("ImageLabel")
		nowa.Name = "Ikona"
		nowa.BackgroundTransparency = 1
		nowa.ScaleType = Enum.ScaleType.Fit
		nowa.Image = OBRAZ_PANELU
		nowa.ImageRectSize = Vector2.new(WYCINEK, WYCINEK)
		nowa.Size = UDim2.fromOffset(LINIA, LINIA)
		nowa.AnchorPoint = Vector2.new(0, 0.5)
		nowa.ZIndex = t.ZIndex + 1
		nowa.Visible = false
		nowa.Parent = t
		ik = nowa
		local obrazek = nowa
		local function ustaw()
			obrazek.Position = UDim2.new(0, zaTekstem(t), 0.5, 0)
		end
		t:GetPropertyChangedSignal("TextBounds"):Connect(ustaw)
		t:GetPropertyChangedSignal("AbsoluteSize"):Connect(ustaw)
	end
	local obraz = ik :: ImageLabel
	if wycinek then
		obraz.ImageRectOffset = Vector2.new(wycinek[1], wycinek[2])
		obraz.Position = UDim2.new(0, zaTekstem(t), 0.5, 0)
	end
	obraz.Visible = wycinek ~= nil
end

------------------------------------------------------------------ statystyki
function P.staty(id: string?, ulepszenie: number?): { [string]: number }
	local w: { [string]: number } = {}
	-- egzemplarz z kuźni (EkwipunekStan.zKuzni): statystyki wylosowane przy wykuciu zamiast bazowych z katalogu
	local def = id and Stan.definicja(id)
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

local function ulepszenieZeStanu(id: string?): number
	local d = id and Stan.definicja(id)
	return if d and type(d.poziom) == "number" then d.poziom else 0
end

local function liczba(v: number, stat: string): string
	if stat == "tarcza" then
		return string.format("%d%%", math.floor(v * 100 + 0.5))
	end
	return if v == math.floor(v) then tostring(v) else string.format("%.1f", v)
end

------------------------------------------------------------------ obrażenia broni
-- Paweł 29.11: „przy opisach broni dodać, że zadają one określone obrażenia”. Wiersz „Hit” pokazuje, ile bije sama
-- broń na dzisiejszym poziomie gracza: (wzór poziomu stanu gracza + premia Damage przedmiotu) × rozrzut ciosu.
-- To te same liczby co w walce (swiat/stan_gracza: wzor.bron_baza / bron_na_poziom; silnik walki: rozrzut_min /
-- rozrzut_zakres), bez Siły i mnożnika klasy — dochodzą w walce. Wzór czytamy z modułu stanu gracza, gdy jest.
local WZOR_BRONI = { baza = 8, na_poziom = 4, rozrzut_min = 0.9, rozrzut_maks = 1.1 }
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

function P.obrazeniaBroni(premia: number?): (number, number)
	local W = wzorBroni()
	local poziom = tonumber(Players.LocalPlayer:GetAttribute("Level")) or 1
	local srodek = math.max(1, W.baza + W.na_poziom * poziom + (premia or 0))
	return math.floor(srodek * W.rozrzut_min + 0.5), math.floor(srodek * W.rozrzut_maks + 0.5)
end

-- obrażenia przedmiotu dla karty wyniku kuźni (Paweł 1.12: „jeśli wypada broń, pokazywać też jej obrażenia przed
-- statystykami”); nil, gdy to nie broń — tarcza z zakładki WEAPONS ma slot OffHand i obrażeń nie pokazuje, jak tutaj
function P.obrazeniaPrzedmiotu(id: string?): (number?, number?)
	local p = id and wgId[id]
	local d = id and Stan.definicja(id)
	if ((p and p.slot) or (d and d.slot)) ~= "Weapon" then
		return nil, nil
	end
	return P.obrazeniaBroni(P.staty(id).bron)
end

------------------------------------------------------------------ pokazywanie
local aktywny: GuiObject? = nil

local function ustawPozycje()
	if not ramka.Visible then
		return
	end
	local m = UIS:GetMouseLocation()
	local ekran = gui.AbsoluteSize
	local w, h = ramka.AbsoluteSize.X, ramka.AbsoluteSize.Y
	local x = m.X + 24
	local y = m.Y - h * 0.3
	if x + w > ekran.X - 8 then
		x = m.X - w - 24
	end
	y = math.clamp(y, 8, math.max(8, ekran.Y - h - 8))
	ramka.Position = UDim2.fromOffset(x, y)
end

function P.pokaz(id: string?, opcje: any?)
	if not id then
		P.schowaj()
		return
	end
	opcje = opcje or {}
	local p = wgId[id]
	local d = Stan.definicja(id)
	local ulep = opcje.ulepszenie or ulepszenieZeStanu(id)
	tNazwa.Text = (if p then p.nazwa elseif d then d.name else id) .. (if ulep > 0 then "  +" .. ulep else "")
	local stopien = p and p.stopien or (d and d.stopien) or nil
	-- rzadkość egzemplarza z kuźni (D-194) w jej kolorze; przedmioty bez rzadkości — jak dotąd COMMON w kolorze krainy
	local rz = d and d.rzadkosc and RZADKOSCI[d.rzadkosc]
	tRzadkosc.Text = (if rz then string.upper(rz.nazwa) else "COMMON")
		.. (if stopien and NAZWY_STOPNI[stopien] then " · " .. NAZWY_STOPNI[stopien] else "")
	tRzadkosc.TextColor3 = (if rz then rz.kolor else nil) or (stopien and Stan.KOLORY_STOPNI[stopien]) or Color3.fromHex("B8C2CC")

	-- porównanie z założonym w tym samym slocie
	local porownaj: { [string]: number }? = nil
	local zalozonyId: string? = nil
	if P.porownanie and p and not opcje.zalozony then
		zalozonyId = Stan.equip[SLOT_EQ[p.slot] or ""]
		if zalozonyId and zalozonyId ~= id then
			porownaj = P.staty(zalozonyId, ulepszenieZeStanu(zalozonyId))
		end
	end
	local moje = P.staty(id, ulep)
	local n = 0
	if ((p and p.slot) or (d and d.slot)) == "Weapon" then
		n = 1
		local od, do_ = P.obrazeniaBroni(moje.bron)
		local sb = statWiersza("bron")
		-- Paweł 30.11: przy broni JEDEN wiersz — „Damage” z rozstrzałem i mieczykiem; osobnego „Damage +N” już nie ma
		local tekst = "Damage  <b>" .. od .. "–" .. do_ .. "</b>"
		if sb then
			tekst = '<font color="#' .. sb.hex .. '">' .. tekst .. "</font>"
		end
		if porownaj then
			local od2, do2 = P.obrazeniaBroni(porownaj.bron)
			local r = math.floor(((od + do_) - (od2 + do2)) / 2 + 0.5)
			if r > 0 then
				tekst ..= '  <font color="#6BE36B">(+' .. r .. ")</font>"
			elseif r < 0 then
				tekst ..= '  <font color="#FF6B5A">(−' .. -r .. ")</font>"
			else
				tekst ..= '  <font color="#9AA3B5">(0)</font>'
			end
		end
		local t = wiersz(1)
		t.Text = tekst
		t.Visible = true
		ikonaWiersza(t, sb and sb.wycinek)
	end
	local bron = n == 1 -- wiersz „Damage” broni już stoi: premii „bron” nie powtarzamy
	for _, s in ipairs(Dane.statystyki) do
		local v = moje[s.id] or 0
		local inny = if porownaj then (porownaj[s.id] or 0) else nil
		if (v ~= 0 or (inny and inny ~= 0)) and not (bron and s.id == "bron") then
			n += 1
			local t = wiersz(n)
			local sw = statWiersza(s.id)
			local tekst = s.nazwa .. "  <b>" .. liczba(v, s.id) .. "</b>"
			if sw then
				tekst = '<font color="#' .. sw.hex .. '">' .. tekst .. "</font>"
			end
			if inny then
				local r = v - inny
				if r > 0 then
					tekst ..= '  <font color="#6BE36B">(+' .. liczba(r, s.id) .. ")</font>"
				elseif r < 0 then
					tekst ..= '  <font color="#FF6B5A">(−' .. liczba(-r, s.id) .. ")</font>"
				else
					tekst ..= '  <font color="#9AA3B5">(0)</font>'
				end
			end
			t.Text = tekst
			t.Visible = true
			ikonaWiersza(t, sw and sw.wycinek)
		end
	end
	if n == 0 and p then
		n = 1
		local t = wiersz(1)
		t.Text = "No bonus stats"
		t.Visible = true
		ikonaWiersza(t, nil)
	end
	for i = n + 1, #wiersze do
		wiersze[i].Visible = false
	end
	-- układ
	local y = 26
	-- długa nazwa łamie się na dwie (albo więcej) linie zamiast ucinać się
	local wys = TextService:GetTextSize(tNazwa.Text, tNazwa.TextSize, Enum.Font.LuckiestGuy, Vector2.new(SZER - 52, 1000)).Y
	wys = math.max(28, wys + 2)
	tNazwa.Position = UDim2.fromOffset(26, y)
	tNazwa.Size = UDim2.fromOffset(SZER - 52, wys)
	y += wys + 2
	tRzadkosc.Position = UDim2.fromOffset(26, y)
	tRzadkosc.Size = UDim2.fromOffset(SZER - 52, 18)
	y += 26
	for i = 1, n do
		wiersze[i].Position = UDim2.fromOffset(30, y)
		wiersze[i].Size = UDim2.fromOffset(SZER - 56, LINIA)
		y += LINIA
	end
	local zakl = if d and d.egz then d.egz.zaklecie else nil
	if type(zakl) == "table" then
		local tier = (d :: any).egz.tierZaklecia or 1
		local nazwaTieru = if KDane and KDane.Tiery and KDane.Tiery[tier] then " " .. KDane.Tiery[tier].nazwa else ""
		local opis = ""
		pcall(function()
			opis = if KDane and KDane.opisZaklecia then KDane.opisZaklecia(zakl, tier) else (zakl.opis or "")
		end)
		local rz = RZADKOSCI[zakl.rzadkosc or ""]
		local hex = if rz and typeof(rz.kolor) == "Color3" then rz.kolor:ToHex() else "BFF4FF"
		local naglowek = "ENCHANT: " .. string.upper(tostring(zakl.nazwa or zakl.id or "?")) .. nazwaTieru
		tZaklecie.Text = '<font color="#' .. hex .. '"><b>' .. naglowek .. "</b></font>\n" .. opis
		local wysZ = TextService:GetTextSize(naglowek .. "\n" .. opis, 15, Enum.Font.GothamBold, Vector2.new(SZER - 56, 1000)).Y
		y += 6
		tZaklecie.Position = UDim2.fromOffset(30, y)
		tZaklecie.Size = UDim2.fromOffset(SZER - 56, wysZ + 4)
		tZaklecie.Visible = true
		y += wysZ + 4
	else
		tZaklecie.Visible = false
	end
	local tekstSetu = P.tekstSetu(id)
	if tekstSetu then
		tZestaw.Text = tekstSetu
		local czysty = string.gsub(tekstSetu, "<[^>]+>", "")
		local wysS = TextService:GetTextSize(czysty, 15, Enum.Font.GothamBold, Vector2.new(SZER - 56, 1000)).Y
		y += 6
		tZestaw.Position = UDim2.fromOffset(30, y)
		tZestaw.Size = UDim2.fromOffset(SZER - 56, wysS + 4)
		tZestaw.Visible = true
		y += wysS + 4
	else
		tZestaw.Visible = false
	end
	if porownaj and zalozonyId then
		local zd = wgId[zalozonyId]
		tWymog.Text = "vs equipped: " .. (if zd then zd.nazwa else zalozonyId)
	elseif p then
		tWymog.Text = "Requires level " .. tostring(p.poziom)
	else
		tWymog.Text = ""
	end
	y += 6
	tWymog.Position = UDim2.fromOffset(26, y)
	tWymog.Size = UDim2.fromOffset(SZER - 52, 18)
	y += 20
	if opcje.cena and opcje.cena > 0 then
		cena.Visible = true
		tCena.Text = tostring(opcje.cena)
		cena.Position = UDim2.fromOffset(26, y + 2)
		cena.Size = UDim2.fromOffset(SZER - 52, 28)
		y += 34
	else
		cena.Visible = false
	end
	ramka.Size = UDim2.fromOffset(SZER, y + 22)
	skala.Scale = math.clamp(gui.AbsoluteSize.Y / 900, 0.7, 1.25)
	ramka.Visible = true
	ustawPozycje()
end

-- Paweł 26.11: podpowiedź umiejętności z zakładki SKILLS i pasa slotów — co robi, ile many kosztuje, obrażenia
-- info = { nazwa, rodzaj = "ACTIVE"|"PASSIVE", mana, opis = { linie }, drzewko = "…", stopka = "…" }
function P.pokazUmiejetnosc(info: any)
	if not info then
		P.schowaj()
		return
	end
	tNazwa.Text = info.nazwa or "?"
	tZaklecie.Visible = false
	local mana = tonumber(info.mana) or 0
	tRzadkosc.Text = (info.rodzaj or "SKILL") .. (if mana > 0 then " · " .. mana .. " MANA" else "")
	tRzadkosc.TextColor3 = if info.rodzaj == "PASSIVE" then Color3.fromHex("9FD7FF") else Color3.fromHex("FFB347")
	local linie = table.clone(info.opis or {})
	if info.drzewko and info.drzewko ~= "" then
		table.insert(linie, info.drzewko)
	end
	for i, l in ipairs(linie) do
		local t = wiersz(i)
		t.Text = l
		t.Visible = true
		ikonaWiersza(t, nil)
	end
	for i = #linie + 1, #wiersze do
		wiersze[i].Visible = false
	end
	local y = 26
	local wys = TextService:GetTextSize(tNazwa.Text, tNazwa.TextSize, Enum.Font.LuckiestGuy, Vector2.new(SZER - 52, 1000)).Y
	wys = math.max(28, wys + 2)
	tNazwa.Position = UDim2.fromOffset(26, y)
	tNazwa.Size = UDim2.fromOffset(SZER - 52, wys)
	y += wys + 2
	tRzadkosc.Position = UDim2.fromOffset(26, y)
	tRzadkosc.Size = UDim2.fromOffset(SZER - 52, 18)
	y += 26
	for i = 1, #linie do
		local t = wiersze[i]
		local h = TextService:GetTextSize(t.Text, t.TextSize, Enum.Font.GothamBold, Vector2.new(SZER - 56, 1000)).Y
		t.TextWrapped = true
		t.Position = UDim2.fromOffset(30, y)
		t.Size = UDim2.fromOffset(SZER - 56, math.max(LINIA, h + 4))
		y += math.max(LINIA, h + 4)
	end
	tWymog.Text = info.stopka or ""
	y += 6
	tWymog.Position = UDim2.fromOffset(26, y)
	tWymog.Size = UDim2.fromOffset(SZER - 52, 18)
	y += 20
	cena.Visible = false
	ramka.Size = UDim2.fromOffset(SZER, y + 22)
	skala.Scale = math.clamp(gui.AbsoluteSize.Y / 900, 0.7, 1.25)
	ramka.Visible = true
	ustawPozycje()
end

function P.podepnijUmiejetnosc(obiekt: GuiObject, dane: () -> any)
	obiekt.MouseEnter:Connect(function()
		local info = dane()
		if info then
			aktywny = obiekt
			P.pokazUmiejetnosc(info)
		end
	end)
	obiekt.MouseLeave:Connect(function()
		if aktywny == obiekt then
			P.schowaj()
		end
	end)
end

function P.schowaj()
	ramka.Visible = false
	aktywny = nil
end

function P.podepnij(obiekt: GuiObject, dane: () -> (string?, any?))
	obiekt.MouseEnter:Connect(function()
		local id, opcje = dane()
		if id then
			aktywny = obiekt
			P.pokaz(id, opcje)
		end
	end)
	obiekt.MouseLeave:Connect(function()
		if aktywny == obiekt then
			P.schowaj()
		end
	end)
	obiekt.AncestryChanged:Connect(function()
		if aktywny == obiekt and not obiekt:IsDescendantOf(game) then
			P.schowaj()
		end
	end)
end

function P.ustawPorownanie(wl: boolean)
	P.porownanie = wl
	zmiana:Fire(wl)
end

RunService.RenderStepped:Connect(function()
	if ramka.Visible then
		ustawPozycje()
		-- okno, w którym był obiekt, zamknięte -> chowamy
		if aktywny then
			local sg = aktywny:FindFirstAncestorWhichIsA("ScreenGui")
			if not aktywny.Visible or (sg and not sg.Enabled) then
				P.schowaj()
			end
		end
	end
end)

gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

return P
