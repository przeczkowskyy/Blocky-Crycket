--!strict
--[[
	OknoIndeksuClient — okno Index (kolekcja) pod przyciskiem „Index” w HUD, w stylu Candy Sky według przyjętych
	makiet 08 (ITEMS) i 09 (PETS), D-257 (Paweł 8.12). Okno buduje ten skrypt z części wygenerowanych według makiet
	(Shared.CandyKit.Okna, rama: CandyRama); ScreenGui „OknoIndeksu” z src/gui jest powłoką (stara zawartość ginie).

	Zakładka PETS (makieta 09): trzy rzędy — jajko krainy z licznikiem „4/5” i pety tej krainy jako ikony 2D
	(Shared.IkonyPetow) w ramce rzadkości, z nazwą, rzadkością i premią. Nieznaleziony pet jak dotychczas: sylwetka,
	pytajnik i „???”, bez rzadkości (D-257). Dane petów: src/server/Indeks.server.luau („pety”).
	Zakładka ITEMS (makieta 08): zakładki krain FOREST / SWAMP / JUNGLE / UNIQUE z licznikami, zestawy w dwóch
	kolumnach (nazwa, „Lv 11+”, plakietka rzadkości, „4/7”; pełny zestaw w złotej ramce), części w slotach z nazwą
	slotu. Przedmioty TYLKO dla klasy gracza (atrybut Class): zestawy Lasu z Shared.StrojeKota, zbroje gładkie
	z Shared.ZbrojeGladkieIndeks (broń i tarcza setu na początku rzędu), dla klasy bez nowych zestawów stary katalog
	(Shared.IndeksPrzedmioty) według stopni; reszta broni krainy w „MORE WEAPONS”.
	Paweł 6.12: przedmiot nieznaleziony (nie ma go u kowala i nigdy go nie wykuł) jest zakryty — slot z pytajnikiem
	i „???”, bez podpowiedzi i przymiarki. Klik w znalezioną część zbroi przymierza ją na kocie gracza (atrybut
	StrojKotaProba); drugi klik zdejmuje. Licznik u góry: „FOUND x / y”.

	Otwieranie: przycisk „Index” (ReplicatedStorage.HUDButtonPressed). Zamykanie: X, tło, Esc, znów „Index”
	albo inny przycisk HUD.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("OknoIndeksu") :: ScreenGui

local Shared = RS:WaitForChild("Shared")
local Przedmioty = require(Shared:WaitForChild("IndeksPrzedmioty")) :: any
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local IkonyPetow = require(Shared:WaitForChild("IkonyPetow")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local okIk, Ikony = pcall(function()
	return require(Shared:WaitForChild("IkonyPrzedmiotow"))
end)
if not okIk or type(Ikony) ~= "table" then
	Ikony = {}
end
local Podpowiedz = require(script.Parent:WaitForChild("PodpowiedzPrzedmiotu")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local OknoTelefon = require(script.Parent:WaitForChild("OknoTelefon")) :: any -- Karol 18.12 (zadanie: Index na telefonie)

local I = Kit.Okna.Indeks
local new, napis, tresc, plytka = Rama.new, Rama.napis, Rama.tresc, Rama.plytka
local ZLOTY = Color3.fromHex("FFC23D")
local NIEZNANY_TXT = Color3.fromHex("8FA9C8")
local NOSZONY_TXT = Color3.fromHex("B5722E")
local QUICK = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

local NAZWY_STOPNI = { start = "STARTER", las = "FOREST", bagno = "SWAMP", dzungla = "JUNGLE", pustynia = "DESERT", gory = "PEAKS" }
local SLOT_NAZWA = { Weapon = "Weapon", OffHand = "Shield", Helmet = "Helmet", Chest = "Chest", Gloves = "Gloves",
	Belt = "Belt", Boots = "Boots" }
local KOLEJNOSC_SLOTOW = { Weapon = 1, OffHand = 2, Helmet = 3, Chest = 4, Gloves = 5, Belt = 6, Boots = 7 }
local KRAINY_PASKA = {
	{ id = "las", nazwa = "FOREST", czesc = "KrainaLas" },
	{ id = "bagno", nazwa = "SWAMP", czesc = "KrainaBagno" },
	{ id = "dzungla", nazwa = "JUNGLE", czesc = "KrainaDzungla" },
	-- Karol 18.12 (zadanie: Pustynia — zakładka DESERT w Index, wzór Dżungli; piaskowa zakładka IdxKrainaPiaskowa)
	{ id = "pustynia", nazwa = "DESERT", czesc = "KrainaPustynia" },
	{ id = "gory", nazwa = "PEAKS", czesc = "KrainaGory" }, -- 23.12.2026 (Góry w grze)
	{ id = "unique", nazwa = "UNIQUE", czesc = "KrainaUnique" },
}
local KROK_KRAIN = 222 -- odstęp zakładek krain w pasku (212 px zakładka + 10, bez nakładania się wybranej o 8 %)
-- Karol 18.12 (zadanie: Index na telefonie): okno ma na Galaxy A06 skalę ok. 0,31, więc na telefonie osobny układ —
-- napisy ≥ 36 px projektu (≥ 11 px ekranu) o stałym rozmiarze, przyciski ≥ 104 px (≥ 32 px): wysokie zakładki
-- PETS / ITEMS i krain (bez podpowiedzi „Tap a found piece…”), większy pasek FOUND i X, zestawy w jednej kolumnie
-- z większymi slotami i podpisami, wyższe wiersze petów. Na komputerze bez zmian (telUklad = false, T:przywroc()).
local telUklad = false
local T = OknoTelefon.nowy()
local krokKrain = KROK_KRAIN

local zakladka = "pets"
local kraina = "las" -- wybrana zakładka krainy w ITEMS (las / bagno / dzungla / pustynia / gory / unique)
local danePetow: any = nil

------------------------------------------------------------------ rama okna i nagłówek
local rysuj: () -> ()
local r = Rama.zbuduj(gui, { tytul = "INDEX" })
local panel, P, W = r.panel, r.P, r.W
local WW, WH = W[3] - W[1], W[4] - W[2]

-- zakładki PETS / ITEMS: pigułki jak w drzewku (wybrana żółta)
local zakladki: { [string]: ImageButton } = {}
for i, z in ipairs({ { id = "pets", t = "PETS" }, { id = "items", t = "ITEMS" } }) do
	local b = new("ImageButton", { Name = if z.id == "pets" then "TabPets" else "TabItems", BackgroundTransparency = 1, AutoButtonColor = false,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = P(if i == 1 then 227 else 431, 143), Size = UDim2.fromOffset(194, 58),
		Image = Kit.Drzewko.ZakladkaNiebieska, ScaleType = Enum.ScaleType.Fit, ZIndex = 6 }, panel)
	napis(b, z.t, { Name = "Label", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.8, 0.62),
		ZIndex = 7 }, 34, 3)
	Rama.sprezyna(b)
	zakladki[z.id] = b
	b.Activated:Connect(function()
		if zakladka ~= z.id then
			zakladka = z.id
			rysuj()
		end
	end)
end

-- pasek FOUND x / y: granatowy tor, zielone wypełnienie (pigułka), napis na wierzchu
local PASEK_W, PASEK_H = 306, 46 -- Karol 18.12 (zadanie: Index na telefonie): zmienne, bo telefon ma większy pasek
local pasek = plytka(panel, I.Pasek, { Name = "Found", AnchorPoint = Vector2.new(0.5, 0.5), Position = P(1477, 143),
	Size = UDim2.fromOffset(PASEK_W, PASEK_H), ZIndex = 6 }, nil, PASEK_H / I.Pasek[3])
local wypelnienie = plytka(pasek, I.KrainaLas, { Name = "Fill", Position = UDim2.fromOffset(3, 3), Size = UDim2.fromOffset(PASEK_H - 6, PASEK_H - 6),
	ZIndex = 7 }, nil, (PASEK_H - 6) / I.KrainaLas[3])
local postep = napis(pasek, "", { Name = "Text", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromScale(0.86, 0.64), ZIndex = 8 }, 30, 3)

local function ustawPostep(mam: number?, razem: number?, tekst: string?)
	if tekst then
		postep.Text = tekst
		wypelnienie.Visible = false
		return
	end
	local a, b = mam or 0, razem or 0
	postep.Text = "FOUND " .. Liczby.ulamek(a, b)
	local f = if b > 0 then math.clamp(a / b, 0, 1) else 0
	wypelnienie.Visible = f > 0
	local h = PASEK_H - 6
	wypelnienie.Size = UDim2.fromOffset(math.max(h, (PASEK_W - 6) * f), h)
end

-- pasek zakładek krain (tylko ITEMS) i podpowiedź po prawej
local M = 12
local pasekKrain = new("Frame", { Name = "RealmTabs", BackgroundTransparency = 1, Position = UDim2.fromOffset(M, 10),
	Size = UDim2.fromOffset(WW - 2 * M, 54), ZIndex = 3 }, r.wnetrze)
local podpis = tresc(pasekKrain, "Tap a found piece to try it on your cat", { Name = "Hint", AnchorPoint = Vector2.new(1, 0.5),
	Position = UDim2.fromScale(1, 0.5), Size = UDim2.fromOffset(math.min(480, WW - 2 * M - (#KRAINY_PASKA - 1) * KROK_KRAIN - 212 - 10), 30),
	TextXAlignment = Enum.TextXAlignment.Right,
	-- 23.12.2026: przy sześciu zakładkach nie ma już na nią miejsca (musi mieć co najmniej 300 px)
	Visible = WW - 2 * M - (#KRAINY_PASKA - 1) * KROK_KRAIN - 222 >= 300, TextColor3 = Rama.NIEB_TXT, ZIndex = 4 }, 26)
local przyciskiKrain: { [string]: any } = {}
for i, k in ipairs(KRAINY_PASKA) do
	local cz = I[k.czesc]
	local b = plytka(pasekKrain, cz, { Name = "Realm_" .. k.id, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0, (i - 1) * KROK_KRAIN + 106, 0.5, 0),
		Size = UDim2.fromOffset(212, 50), ZIndex = 4 }, nil, 50 / cz[3], "ImageButton")
	local t = napis(b, k.nazwa, { Name = "Label", AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.fromScale(0.09, 0.5), Size = UDim2.fromScale(0.46, 0.56),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, 28, 2.5)
	local l = napis(b, "", { Name = "Count", AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.fromScale(0.91, 0.52), Size = UDim2.fromScale(0.3, 0.46),
		TextXAlignment = Enum.TextXAlignment.Right, ZIndex = 5 }, 22, 2)
	local sc = new("UIScale", {}, b)
	przyciskiKrain[k.id] = { b = b, t = t, l = l, sc = sc }
	b.Activated:Connect(function()
		if kraina ~= k.id then
			kraina = k.id
			rysuj()
		end
	end)
end

-- lista: przewija się tylko wtedy, gdy zestawy nie mieszczą się w polu (makieta: bez przewijania)
local lista = new("ScrollingFrame", { Name = "List", BackgroundTransparency = 1, BorderSizePixel = 0, ScrollBarThickness = 8,
	ScrollBarImageColor3 = Color3.fromHex("84B2D6"), ScrollingDirection = Enum.ScrollingDirection.Y, CanvasSize = UDim2.new(),
	ZIndex = 3 }, r.wnetrze)
local function ustawListe(zPaskiem: boolean)
	local gora = if zPaskiem then (if telUklad then 130 else 74) else 10 -- Karol 18.12 (zadanie: Index na telefonie)
	lista.Position = UDim2.fromOffset(M, gora)
	lista.Size = UDim2.fromOffset(WW - 2 * M + 10, WH - gora - 10)
	pasekKrain.Visible = zPaskiem
end

local function wyczysc()
	for _, x in ipairs(lista:GetChildren()) do
		if x:IsA("GuiObject") then
			x:Destroy()
		end
	end
end

local function komunikat(tekst: string)
	local t = tresc(lista, tekst, { Name = "Empty", Size = UDim2.new(1, -10, 0, 60), Position = UDim2.fromOffset(0, 40), TextColor3 = Rama.NIEB_TXT,
		ZIndex = 4 }, 30)
	if telUklad then -- Karol 18.12 (zadanie: Index na telefonie)
		OknoTelefon.napisStaly(t, 38, 36, { Size = UDim2.new(1, -10, 0, 80) })
	end
end

------------------------------------------------------------------ PETS (makieta 09)
local function rysujPety()
	ustawListe(false)
	wyczysc()
	lista.CanvasSize = UDim2.new()
	if not danePetow then
		ustawPostep(nil, nil, "LOADING...")
		return
	end
	if not danePetow.ok then
		ustawPostep(nil, nil, "PETS SOON")
		komunikat(danePetow.tekst or "Pets are not available yet")
		return
	end
	ustawPostep(danePetow.mam or 0, danePetow.wszystkich or 0)
	local krainy = danePetow.krainy or {}
	local n = math.max(#krainy, 1)
	local szer = WW - 2 * M
	local odst = 14
	-- Karol 18.12: przy czterech krainach (z DESERT) wiersz nie schodzi poniżej 205 px — lista się przewija
	local wysStala = math.max(205, math.floor((WH - 20 - (n - 1) * odst) / n))
	-- Karol 18.12 (zadanie: Index na telefonie): na telefonie wiersz z odkrytym petem ma 350 px (nazwa, rzadkość
	-- i premia napisami ≥ 36 px), wiersz bez odkrytych 236 px (jajko, licznik i „???”)
	local function wysWiersza(k: any): number
		if not telUklad then
			return wysStala
		end
		for _, p in ipairs(k.pety) do
			if p.mam then
				return 350
			end
		end
		return 236
	end
	local wysLacznie = 0
	for ri, k in ipairs(krainy) do
		wysLacznie += wysWiersza(k) + (if ri > 1 then odst else 0)
	end
	lista.CanvasSize = UDim2.fromOffset(0, wysLacznie)
	local yWiersza = 0
	for _, k in ipairs(krainy) do
		local wys = wysWiersza(k)
		local y = yWiersza
		yWiersza += wys + odst
		local rz = plytka(lista, I.Panel, { Name = "Egg_" .. tostring(k.id), Position = UDim2.fromOffset(0, y), Size = UDim2.fromOffset(szer, wys),
			ZIndex = 3 }, 30, 0.8)
		local mam = 0
		for _, p in ipairs(k.pety) do
			if p.mam then
				mam += 1
			end
		end
		local jw = math.min(150, wys * 0.62)
		new("ImageLabel", { Name = "Egg", BackgroundTransparency = 1, Image = I.Jajko[k.id] or k.ikona or "", ScaleType = Enum.ScaleType.Fit,
			AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(110, 8), Size = UDim2.fromOffset(jw * 0.9, jw), ZIndex = 4 }, rz)
		napis(rz, string.format("%d/%d", mam, #k.pety), { Name = "Count", AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0, 110, 1, -6),
			Size = UDim2.fromOffset(150, math.min(50, wys * 0.24)), ZIndex = 4 }, 50, 3.5)
		local x0 = 230
		local ile = math.max(#k.pety, 5)
		local kol = (szer - x0 - 10) / ile
		local kaf = math.min(124, wys * 0.52, kol * 0.62)
		for i, p in ipairs(k.pety) do
			local cx = x0 + (i - 0.5) * kol
			local ramka = if p.mam then (Kit.Ramka[p.rzadkosc] or Kit.Ramka.common) else I.Kafel[1]
			local t = new("ImageLabel", { Name = "Pet_" .. p.id, BackgroundTransparency = 1, Image = ramka, ScaleType = Enum.ScaleType.Stretch,
				AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(cx, 10), Size = UDim2.fromOffset(kaf, kaf), ZIndex = 4 }, rz)
			local ik = new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = IkonyPetow[p.id] or "", ScaleType = Enum.ScaleType.Fit,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.68, 0.68), ZIndex = 5 }, t)
			local ny = 10 + kaf + 2
			if p.mam then
				local nz = napis(rz, string.upper(p.nazwa), { Name = "Name", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(cx, ny),
					Size = UDim2.fromOffset(kol - 8, 30), ZIndex = 4 }, 28, 2.5)
				local kolor = Kit.Kolor[p.rzadkosc]
				local rzl = tresc(rz, string.upper(p.rzadkoscNazwa or p.rzadkosc or ""), { Name = "Rarity", AnchorPoint = Vector2.new(0.5, 0),
					Position = UDim2.fromOffset(cx, ny + 30), Size = UDim2.fromOffset(kol - 8, 22),
					TextColor3 = if kolor then Color3.fromHex(kolor) else Color3.fromHex(p.kolor or "808A98"), ZIndex = 4 }, 22)
				if telUklad then -- Karol 18.12 (zadanie: Index na telefonie)
					OknoTelefon.napisStaly(nz, 38, 36, { Size = UDim2.fromOffset(kol - 8, 46) })
					OknoTelefon.napisStaly(rzl, 36, 36, { Position = UDim2.fromOffset(cx, ny + 48), Size = UDim2.fromOffset(kol - 8, 42) })
				end
				if p.skill and p.skill ~= "" then
					local s = tresc(rz, p.skill, { Name = "Bonus", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(cx, ny + 53),
						Size = UDim2.fromOffset(kol - 6, math.max(18, wys - ny - 58)), TextWrapped = true,
						TextYAlignment = Enum.TextYAlignment.Top, ZIndex = 4 }, 19)
					s.TextScaled = true
					if telUklad then
						OknoTelefon.napisStaly(s, 36, 36, { Position = UDim2.fromOffset(cx, ny + 94), Size = UDim2.fromOffset(kol - 6, wys - ny - 100) })
					end
				end
			else
				-- sylwetka peta pod pytajnikiem (D-257: jak dotychczas, bez rzadkości)
				ik.ImageColor3 = Color3.fromHex("27436E")
				ik.ImageTransparency = 0.15
				napis(t, "?", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.6, 0.62),
					ZIndex = 6 }, 80, 4)
				local nz = napis(rz, "???", { Name = "Name", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(cx, ny),
					Size = UDim2.fromOffset(kol - 8, 30), ZIndex = 4 }, 28, 2.5)
				if telUklad then
					OknoTelefon.napisStaly(nz, 38, 36, { Size = UDim2.fromOffset(kol - 8, 46) }) -- Karol 18.12 (zadanie: Index na telefonie)
				end
			end
		end
	end
	if #krainy == 0 then
		komunikat("No pets yet")
	end
end

------------------------------------------------------------------ ITEMS: dane (logika bez zmian względem okna z 6.12)
local function klasaGracza(): string
	local k = player:GetAttribute("Class")
	return if type(k) == "string" and k ~= "" then k else "Warrior"
end

-- Paweł 29.11: klasa z nowymi zestawami w Shared.StrojeKota widzi TYLKO je (las) — ikona 2D z arkusza, zestaw po zestawie
local okStroje, StrojeKota = pcall(function()
	return require(Shared:WaitForChild("StrojeKota", 5))
end)
local zachowajPrzewiniecie = false -- po przymiarce lista zostaje w tym samym miejscu

-- Paweł 4.12: zbroje gładkie krain (ZbrojeGladkieIndeks) — zestawy klasy gracza według krain i rzadkości
local okGladkie, Gladkie = pcall(function()
	return require(Shared:WaitForChild("ZbrojeGladkieIndeks", 5))
end)
local slotGladkiej: { [string]: string } = {}
if okGladkie and type(Gladkie) == "table" and type((Gladkie :: any).zestawy) == "table" then
	for _, z in ipairs((Gladkie :: any).zestawy) do
		for _, p in ipairs(z.przedmioty) do
			slotGladkiej[p.id] = p.slot
		end
	end
else
	okGladkie = false
end
local maStroje = okStroje and type(StrojeKota) == "table" and type((StrojeKota :: any).przedmioty) == "table"

local function slotPrzedmiotu(id: string): string?
	local d = if maStroje then (StrojeKota :: any).przedmioty[id] else nil
	return if d then d.slot else slotGladkiej[id]
end

local function noszone(): { string }
	local a = player:GetAttribute("StrojKotaProba")
	local w: { string } = {}
	if maStroje then
		for x in string.gmatch((StrojeKota :: any).znane(a), "[^,]+") do
			table.insert(w, x)
		end
	end
	if type(a) == "string" then
		for x in string.gmatch(a, "[^,%s]+") do
			if slotGladkiej[x] and not table.find(w, x) then
				table.insert(w, x)
			end
		end
	end
	return w
end

local function przymierz(id: string)
	local slot = slotPrzedmiotu(id)
	if not slot then
		return
	end
	local l, bylo = {}, false
	for _, x in ipairs(noszone()) do
		if x == id then
			bylo = true
		elseif slotPrzedmiotu(x) ~= slot then
			table.insert(l, x)
		end
	end
	if not bylo then
		table.insert(l, id)
	end
	player:SetAttribute("StrojKotaProba", table.concat(l, ","))
end

-- znalezione: u kowala (KowalDostepne) albo choć raz wykute (stan kuźni); brak danych = niczego nie zakrywamy
local znalezione: { [string]: boolean }? = nil
-- rzadkość przedmiotu z danych kuźni (pole stopien w katalogu serwera) — te same ramki co w oknie kuźni (Paweł 15.12)
-- D-285, agent Karola 16.12, w porozumieniu: + rzadki (sety Rare z kuźni)
local RZADKOSC_STOPNIA = { zwykly = "common", rzadki = "rare", epicki = "epic", legendary = "legendary", unique = "unique" }
local rzadkoscKuzni: { [string]: string } = {}
local function pobierzZnalezione()
	local w: { [string]: boolean } = {}
	local wiem = false
	local d = player:GetAttribute("KowalDostepne")
	if type(d) == "string" then
		wiem = true
		for id in string.gmatch(d, "[^,%s]+") do
			w[id] = true
		end
	end
	local F = RS:FindFirstChild("Kuznia")
	if F and F:IsA("RemoteFunction") then
		for _ = 1, 3 do
			local ok, o = pcall(function()
				return (F :: RemoteFunction):InvokeServer("stan")
			end)
			if ok and type(o) == "table" and type(o.katalog) == "table" then
				wiem = true
				for _, p in ipairs(o.katalog) do
					if p.odkryty then
						w[p.id] = true
					end
					if type(p.id) == "string" and type(p.stopien) == "string" and RZADKOSC_STOPNIA[p.stopien] then
						rzadkoscKuzni[p.id] = RZADKOSC_STOPNIA[p.stopien]
					end
				end
				-- D-333 (24.12.2026): części setów za Robuxy, które gracz dostał (kuźnia nie ma ich w katalogu)
				for _, id in ipairs(if type(o.odkryteSklepu) == "table" then o.odkryteSklepu else {}) do
					w[id] = true
				end
				for _, e in ipairs(if type(o.egzemplarze) == "table" then o.egzemplarze else {}) do
					if type(e) == "table" and type(e.id) == "string" then
						w[e.id] = true
					end
				end
				break
			elseif ok and type(o) == "table" and o.powod == "za_szybko" then
				task.wait(0.5) -- serwer kuźni przyjmuje jedną prośbę na 0,25 s
			else
				break
			end
		end
	end
	if wiem then
		znalezione = w
	end
end

local function czyZnaleziony(id: string): boolean
	return znalezione == nil or (znalezione :: { [string]: boolean })[id] == true
end

-- D-333 (24.12.2026): set za Robuxy (sklep = true) stoi w Index dopiero, gdy gracz ma jego część — nie da się go zdobyć
-- grą, więc nie może zaniżać licznika FOUND ani wyglądać jak brakujący łup
local function maZeSklepu(z: any): boolean
	local w = znalezione
	if w == nil then
		return false
	end
	for _, p in ipairs(z.przedmioty) do
		if w[p.id] then
			return true
		end
	end
	for _, p in ipairs(Przedmioty.przedmioty) do
		if p.sklep and p.zestaw == z.id and w[p.id] then
			return true
		end
	end
	return false
end

local katalogId: { [string]: any } = {}
local bronieZestawu: { [string]: { any } } = {}
for _, p in ipairs(Przedmioty.przedmioty) do
	katalogId[p.id] = p
	if type(p.zestaw) == "string" and (p.slot == "Weapon" or p.slot == "OffHand") then
		bronieZestawu[p.zestaw] = bronieZestawu[p.zestaw] or {}
		table.insert(bronieZestawu[p.zestaw], p)
	end
end
for _, l in pairs(bronieZestawu) do
	table.sort(l, function(a, b)
		return (KOLEJNOSC_SLOTOW[a.slot] or 9) < (KOLEJNOSC_SLOTOW[b.slot] or 9)
	end)
end
local okItems, ItemsGry = pcall(function()
	return require(Shared:WaitForChild("Items", 5))
end)

local function ikonaPrzedmiotu(id: string, wlasna: string?): string?
	if type(wlasna) == "string" and wlasna ~= "" then
		return wlasna
	end
	local i = (Ikony :: any)[id]
	if type(i) == "string" and i ~= "" then
		return i
	end
	local k = katalogId[id]
	if k and type(k.ikona) == "string" and k.ikona ~= "" then
		return k.ikona
	end
	local it = if okItems and type(ItemsGry) == "table" then (ItemsGry :: any)[id] else nil
	if type(it) == "table" and type(it.icon) == "string" and it.icon ~= "" then
		return it.icon
	end
	return nil
end

type Kafel = { id: string, nazwa: string, slot: string, ikona: string?, przymiarka: boolean?, cena: number?, rzadkosc: string? }
type Grupa = { nazwa: string, lv: string?, rzadkosc: string?, kafle: { Kafel } }

local function broniePuli(klasa: string, krainaP: string): { any }
	local w = {}
	for _, p in ipairs(Przedmioty.przedmioty) do
		if p.pula and not p.gladka and p.slot == "Weapon" and p.stopien == krainaP and table.find(p.klasy, klasa) then
			table.insert(w, p)
		end
	end
	table.sort(w, function(a, b)
		return (a.poziom or 0) < (b.poziom or 0)
	end)
	return w
end

local function maNoweZestawy(klasa: string): boolean
	if not (okStroje and type(StrojeKota) == "table" and type((StrojeKota :: any).kolejnoscZestawow) == "table") then
		return false
	end
	local S = StrojeKota :: any
	for _, klucz in ipairs(S.kolejnoscZestawow) do
		local ids = S.zestawy[klucz]
		local pierwszy = ids and S.przedmioty[ids[1]]
		if pierwszy and S.klasaGry[pierwszy.klasa] == klasa then
			return true
		end
	end
	return false
end

local function maUnique(klasa: string): boolean
	if not okGladkie then
		return false
	end
	for _, z in ipairs((Gladkie :: any).zestawy) do
		if z.klasa == klasa and (z.kraina == "" or z.rzadkosc == "unique") then
			return true
		end
	end
	return false
end

-- grupy (zestawy i listy) jednej krainy dla klasy — bez rysowania; `uzyte` zbiera id, żeby broń setu nie wróciła niżej
local function grupyKrainy(klasa: string, k: string): { Grupa }
	local grupy: { Grupa } = {}
	local uzyte: { [string]: boolean } = {}
	local function dodaj(g: Grupa)
		for _, x in ipairs(g.kafle) do
			uzyte[x.id] = true
		end
		if #g.kafle > 0 then
			table.insert(grupy, g)
		end
	end
	local nowe = maNoweZestawy(klasa)
	if nowe and k == "las" then
		local S = StrojeKota :: any
		local bronie = broniePuli(klasa, "las")
		local ktory = 0
		for _, klucz in ipairs(S.kolejnoscZestawow) do
			local ids = S.zestawy[klucz]
			local pierwszy = ids and S.przedmioty[ids[1]]
			if pierwszy and S.klasaGry[pierwszy.klasa] == klasa then
				ktory += 1
				local g: Grupa = { nazwa = string.upper(S.nazwyZestawow[klucz] or klucz), lv = "Lv 1+",
					rzadkosc = if S.wyjatkowe[klucz] then "rare" else "common", kafle = {} }
				local bron = bronie[ktory]
				if bron then
					table.insert(g.kafle, { id = bron.id, nazwa = bron.nazwa, slot = bron.slot })
				end
				for _, id in ipairs(ids) do
					local d = S.przedmioty[id]
					table.insert(g.kafle, { id = id, nazwa = d.nazwa or id, slot = d.slot,
						ikona = if type(d.ikona) == "string" then d.ikona else nil, przymiarka = true })
				end
				dodaj(g)
			end
		end
	elseif not nowe then
		-- klasa bez nowych zestawów: stary katalog według stopni (przedmioty startowe w Forest)
		for _, s in ipairs(Przedmioty.stopnie) do
			local krainaS = if s.id == "start" then "las" else s.id
			if krainaS == k then
				local l = {}
				for _, p in ipairs(Przedmioty.przedmioty) do
					local wZestawie = okGladkie and type(p.zestaw) == "string" and bronieZestawu[p.zestaw] ~= nil
					local nieDoZdobycia = p.tylkoStart and not (znalezione ~= nil and (znalezione :: any)[p.id])
					if p.stopien == s.id and table.find(p.klasy, klasa) and not p.gladka and not wZestawie and not nieDoZdobycia then
						table.insert(l, p)
					end
				end
				table.sort(l, function(a, b)
					if a.slot ~= b.slot then
						return (KOLEJNOSC_SLOTOW[a.slot] or 9) < (KOLEJNOSC_SLOTOW[b.slot] or 9)
					end
					return (a.poziom or 0) < (b.poziom or 0)
				end)
				local g: Grupa = { nazwa = NAZWY_STOPNI[s.id] or string.upper(s.nazwa), lv = "Lv " .. tostring(s.poziom) .. "+", kafle = {} }
				for _, p in ipairs(l) do
					table.insert(g.kafle, { id = p.id, nazwa = p.nazwa, slot = p.slot, cena = if p.cena and p.cena > 0 then p.cena else nil })
				end
				dodaj(g)
			end
		end
	end
	-- zbroje gładkie: broń i tarcza setu na początku rzędu
	if okGladkie then
		for _, z in ipairs((Gladkie :: any).zestawy) do
			local wKrainie = if k == "unique" then (z.kraina == "" or z.rzadkosc == "unique") else (z.kraina == k and z.rzadkosc ~= "unique")
			if z.klasa == klasa and wKrainie and (not z.sklep or maZeSklepu(z)) then
				local g: Grupa = { nazwa = string.upper(z.nazwa), lv = if z.poziom then "Lv " .. tostring(z.poziom) .. "+" else nil,
					rzadkosc = z.rzadkosc, kafle = {} }
				for _, p in ipairs(bronieZestawu[z.id] or {}) do
					table.insert(g.kafle, { id = p.id, nazwa = p.nazwa, slot = p.slot, rzadkosc = z.rzadkosc })
				end
				for _, p in ipairs(z.przedmioty) do
					table.insert(g.kafle, { id = p.id, nazwa = p.nazwa, slot = p.slot, przymiarka = not z.bezModelu, rzadkosc = z.rzadkosc })
				end
				dodaj(g)
			end
		end
	end
	-- reszta broni i tarcz krainy, które nie należą do żadnego zestawu
	if k ~= "unique" then
		local l = {}
		for _, p in ipairs(Przedmioty.przedmioty) do
			local krainaP = if p.stopien == "start" then "las" else p.stopien
			if p.pula and not p.gladka and (p.slot == "Weapon" or p.slot == "OffHand") and krainaP == k
				and table.find(p.klasy, klasa) and not uzyte[p.id] and not p.tylkoStart and not p.sklep then
				table.insert(l, p)
			end
		end
		table.sort(l, function(a, b)
			if a.slot ~= b.slot then
				return (KOLEJNOSC_SLOTOW[a.slot] or 9) < (KOLEJNOSC_SLOTOW[b.slot] or 9)
			end
			return (a.poziom or 0) < (b.poziom or 0)
		end)
		local g: Grupa = { nazwa = "MORE WEAPONS", kafle = {} }
		for _, p in ipairs(l) do
			table.insert(g.kafle, { id = p.id, nazwa = p.nazwa, slot = p.slot })
		end
		dodaj(g)
	end
	return grupy
end

local function policz(grupy: { Grupa }): (number, number)
	local mam, razem = 0, 0
	for _, g in ipairs(grupy) do
		for _, x in ipairs(g.kafle) do
			razem += 1
			if czyZnaleziony(x.id) then
				mam += 1
			end
		end
	end
	return mam, razem
end

------------------------------------------------------------------ ITEMS: rysowanie (makieta 08)
local KOL = 7          -- slotów w rzędzie zestawu
local NAGL_H = 60      -- nagłówek panelu zestawu
local SLOT = 90
local SLOT_H = SLOT + 30
local ODST = 16
-- Karol 18.12 (zadanie: Index na telefonie): na telefonie wyższy nagłówek, sloty ≥ 104 px i podpisy ≥ 36 px
local function ustawSloty(tel: boolean)
	NAGL_H = if tel then 78 else 60
	SLOT = if tel then 116 else 90
	SLOT_H = if tel then SLOT + 52 else SLOT + 30
end

local function kafelekPrzedmiotu(rodzic: Instance, x: number, y: number, cw: number, o: Kafel, nosi: boolean)
	local mam = czyZnaleziony(o.id)
	local rz = rzadkoscKuzni[o.id] or o.rzadkosc
	local obraz = if not mam then I.SlotPusty[1]
		elseif rz and rz ~= "common" and Kit.Ramka[rz] then Kit.Ramka[rz]
		else I.Slot[1]
	local b = new("ImageButton", { Name = "Item_" .. o.id, BackgroundTransparency = 1, AutoButtonColor = false, Image = obraz,
		ScaleType = Enum.ScaleType.Stretch, AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromOffset(x + cw / 2, y),
		Size = UDim2.fromOffset(SLOT, SLOT), ZIndex = 5 }, rodzic)
	b:SetAttribute("Znaleziony", mam)
	local sc = new("UIScale", {}, b)
	local nazwaSlotu = SLOT_NAZWA[o.slot] or o.slot
	if mam then
		local ikona = ikonaPrzedmiotu(o.id, o.ikona)
		if ikona then
			new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = ikona, ScaleType = Enum.ScaleType.Fit,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.76, 0.76), ZIndex = 6 }, b)
		else
			local t = tresc(b, o.nazwa, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.84, 0.8),
				TextWrapped = true, ZIndex = 6 }, 18)
			t.TextScaled = true
		end
		if nosi then
			local d = if telUklad then 44 else 32 -- Karol 18.12 (zadanie: Index na telefonie)
			new("ImageLabel", { Name = "OnCat", BackgroundTransparency = 1, Image = Kit.Ikona.Ptaszek, ScaleType = Enum.ScaleType.Fit,
				AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, -6, 0, 6), Size = UDim2.fromOffset(d, d), ZIndex = 7 }, b)
		end
	end
	local podpisSlotu = tresc(rodzic, if mam then nazwaSlotu else "???", { Name = "Slot_" .. o.id, AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromOffset(x + cw / 2, y + SLOT + 4), Size = UDim2.fromOffset(cw - 2, 24),
		TextColor3 = if not mam then NIEZNANY_TXT elseif nosi then NOSZONY_TXT else Rama.GRANAT, ZIndex = 5 }, 22)
	if telUklad then
		OknoTelefon.napisStaly(podpisSlotu, 38, 36, { Size = UDim2.fromOffset(cw - 2, 44) }) -- Karol 18.12 (zadanie: Index na telefonie)
	end
	if not mam then
		return
	end
	b.MouseEnter:Connect(function()
		TS:Create(sc, QUICK, { Scale = 1.06 }):Play()
	end)
	b.MouseLeave:Connect(function()
		TS:Create(sc, QUICK, { Scale = 1 }):Play()
	end)
	local id, cena = o.id, o.cena
	Podpowiedz.podepnij(b, function()
		return id, if cena then { cena = cena } else nil
	end)
	if o.przymiarka then
		b.Activated:Connect(function()
			przymierz(id)
			zachowajPrzewiniecie = true
			rysuj()
		end)
	end
end

-- panel zestawu: nazwa, „Lv 11+”, plakietka rzadkości, „4/7”; pełny zestaw w złotej ramce
local function panelGrupy(g: Grupa, x: number, y: number, w: number, nosi: { [string]: boolean }): number
	local rzedy = math.max(1, math.ceil(#g.kafle / KOL))
	local h = NAGL_H + rzedy * SLOT_H + (rzedy - 1) * 8 + 14
	local mam, razem = policz({ g })
	local pelny = razem > 0 and mam == razem
	local p = plytka(lista, if pelny then I.PanelZloty else I.Panel, { Name = "Set_" .. g.nazwa, Position = UDim2.fromOffset(x, y),
		Size = UDim2.fromOffset(w, h), ZIndex = 3 }, 30, 0.8)
	local tytul = napis(p, g.nazwa, { Name = "Title", Position = UDim2.fromOffset(20, 12), Size = UDim2.fromOffset(w * 0.5, 40),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 4 }, 36, 3)
	local prawo = new("Frame", { Name = "Info", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, -18, 0, 12),
		Size = UDim2.fromOffset(w * 0.48, 40), ZIndex = 4 }, p)
	if telUklad then -- Karol 18.12 (zadanie: Index na telefonie)
		OknoTelefon.napisStaly(tytul, 42, 36, { Size = UDim2.fromOffset(w * 0.5, 54) })
		prawo.Size = UDim2.fromOffset(w * 0.48, 56)
	end
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Right,
		VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 12), SortOrder = Enum.SortOrder.LayoutOrder }, prawo)
	if g.lv then
		local l = tresc(prawo, g.lv, { Name = "Level", LayoutOrder = 1, Size = UDim2.fromOffset(0, 30), AutomaticSize = Enum.AutomaticSize.X,
			TextColor3 = Rama.NIEB_TXT, ZIndex = 5 }, 26)
		l.TextScaled = false
		l.TextSize = if telUklad then 38 else 26 -- Karol 18.12 (zadanie: Index na telefonie)
		if telUklad then
			l.Size = UDim2.fromOffset(0, 46)
			local ogr = l:FindFirstChildOfClass("UITextSizeConstraint")
			if ogr then
				ogr.MaxTextSize = 100
			end
		end
	end
	if g.rzadkosc then
		local plW, plH = if telUklad then 236 else 130, if telUklad then 56 else 34 -- Karol 18.12 (zadanie: Index na telefonie)
		local pl = plytka(prawo, I.Plakietka, { Name = "Rarity", LayoutOrder = 2, Size = UDim2.fromOffset(plW, plH),
			ImageColor3 = Color3.fromHex(Kit.Kolor[g.rzadkosc] or "808A98"), ZIndex = 5 }, nil, plH / I.Plakietka[3])
		local plL = napis(pl, string.upper(g.rzadkosc), { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.fromScale(0.84, 0.64), ZIndex = 6 }, 22, 2)
		if telUklad then
			OknoTelefon.napisStaly(plL, 38, 36, { Size = UDim2.fromScale(0.9, 0.78) })
		end
	end
	local c = napis(prawo, string.format("%d/%d", mam, razem), { Name = "Count", LayoutOrder = 3, Size = UDim2.fromOffset(0, 38),
		AutomaticSize = Enum.AutomaticSize.X, TextColor3 = if pelny then ZLOTY else Color3.new(1, 1, 1), ZIndex = 5 }, 36, 3)
	c.TextScaled = false
	c.TextSize = if telUklad then 42 else 36 -- Karol 18.12 (zadanie: Index na telefonie)
	if telUklad then
		c.Size = UDim2.fromOffset(0, 50)
		local ogr = c:FindFirstChildOfClass("UITextSizeConstraint")
		if ogr then
			ogr.MaxTextSize = 100
		end
	end
	local cw = (w - 28) / KOL
	for i, o in ipairs(g.kafle) do
		local rz, k = (i - 1) // KOL, (i - 1) % KOL
		kafelekPrzedmiotu(p, 14 + k * cw, NAGL_H + rz * (SLOT_H + 8), cw, o, nosi[o.id] == true)
	end
	return h
end

local function rysujPrzedmioty()
	ustawListe(true)
	local przewiniecie = if zachowajPrzewiniecie then lista.CanvasPosition else Vector2.zero
	zachowajPrzewiniecie = false
	wyczysc()
	local klasa = klasaGracza()
	local unique = maUnique(klasa)
	if kraina == "unique" and not unique then
		kraina = "las"
	end
	-- liczniki wszystkich krain (zakładki krain i FOUND)
	local mamR, razemR = 0, 0
	local grupyTu: { Grupa } = {}
	for i, k in ipairs(KRAINY_PASKA) do
		local pk = przyciskiKrain[k.id]
		local widoczna = k.id ~= "unique" or unique
		pk.b.Visible = widoczna
		-- Karol 18.12 (zadanie: Index na telefonie): krok zależny od ekranu; punkt zaczepienia w środku zakładki (2.01.2027)
		pk.b.Position = UDim2.new(0, (i - 1) * krokKrain + pk.b.Size.X.Offset / 2, 0.5, 0)
		if widoczna then
			local g = grupyKrainy(klasa, k.id)
			local a, b = policz(g)
			mamR += a
			razemR += b
			pk.l.Text = string.format("%d/%d", a, b)
			if k.id == kraina then
				grupyTu = g
			end
		end
		local aktywna = k.id == kraina
		-- Karol 2.01.2027 (zadanie: uwagi z gry, „Kolory zakładek”): kolory krain zostają, ale wybrana ma pełny kolor,
		-- a reszta jest wyraźnie przygaszona (żółta Pustynia wyglądała na wybraną); wybrana nie wchodzi już na sąsiadkę
		pk.sc.Scale = if aktywna then 1.05 else 1
		pk.b.ImageColor3 = if aktywna then Color3.new(1, 1, 1) else Color3.fromRGB(160, 160, 160)
	end
	if znalezione ~= nil then
		ustawPostep(mamR, razemR)
	else
		ustawPostep(nil, nil, string.upper(klasa) .. " ITEMS")
	end
	-- dwie kolumny: każdy panel trafia do niższej kolumny (jak na makiecie: lewa, prawa, lewa…)
	local nosi: { [string]: boolean } = {}
	for _, x in ipairs(noszone()) do
		nosi[x] = true
	end
	local szer = WW - 2 * M
	-- Karol 18.12 (zadanie: Index na telefonie): na telefonie jedna kolumna (sloty ≥ 104 px mieszczą się po 7 w rzędzie)
	local kolumny = if telUklad then 1 else 2
	local kw = (szer - (kolumny - 1) * ODST) / kolumny
	local wysK = { 0, 0 }
	for _, g in ipairs(grupyTu) do
		local k = if kolumny == 1 or wysK[1] <= wysK[2] then 1 else 2
		local h = panelGrupy(g, (k - 1) * (kw + ODST), wysK[k], kw, nosi)
		wysK[k] += h + 14
	end
	if #grupyTu == 0 then
		komunikat("No items for your class in this land yet")
	end
	lista.CanvasSize = UDim2.fromOffset(0, math.max(wysK[1], wysK[2]))
	lista.CanvasPosition = przewiniecie
end

------------------------------------------------------------------ układ na telefon
-- Karol 18.12 (zadanie: Index na telefonie): elementy stałe zmienia T (z zapamiętaniem wartości z komputera),
-- kafle i panele rysowane na nowo czytają telUklad
local function ukladTelefonu()
	local tel = OknoTelefon.telefon()
	if tel == telUklad then
		return
	end
	telUklad = tel
	T:przywroc()
	ustawSloty(tel)
	-- 23.12.2026: sześć krain (z Górami) — na telefonie zakładka 246 px z licznikiem pod nazwą (było 294 px, obok siebie)
	krokKrain = if tel then 254 else KROK_KRAIN
	PASEK_W, PASEK_H = if tel then 380 else 306, if tel then 70 else 46
	if not tel then
		return
	end
	T.aktywny = true
	-- PETS / ITEMS: pigułki rozciągane 9-polowo jak w kuźni, napis 40 px
	for id, b in pairs(zakladki) do
		T:ustaw(b, { Position = P(if id == "pets" then 206 else 424, 141), Size = UDim2.fromOffset(212, 104), ScaleType = Enum.ScaleType.Slice,
			SliceCenter = Rect.new(59, 59, 346, 61), SliceScale = 104 / 120 })
		T:napis(b:FindFirstChild("Label"), 40, 36, { Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromOffset(196, 60) })
	end
	T:ustaw(r.zamknijPrzycisk, { Size = UDim2.fromOffset(112, 112) })
	-- FOUND x / y: większy pasek między banerem a X
	T:ustaw(pasek, { Position = P(1510, 143), Size = UDim2.fromOffset(PASEK_W, PASEK_H), SliceScale = PASEK_H / I.Pasek[3] })
	T:ustaw(wypelnienie, { SliceScale = (PASEK_H - 6) / I.KrainaLas[3] })
	T:napis(postep, 38, 36, { Size = UDim2.fromScale(0.9, 0.72) })
	-- zakładki krain: 246 × 104, nazwa nad licznikiem, oba ≥ 36 px; podpowiedź schowana (brak miejsca w pasku)
	T:ustaw(pasekKrain, { Size = UDim2.fromOffset(WW - 2 * M, 112) })
	T:ustaw(podpis, { Visible = false })
	for _, k in ipairs(KRAINY_PASKA) do
		local pk = przyciskiKrain[k.id]
		T:ustaw(pk.b, { Size = UDim2.fromOffset(246, 104), SliceScale = 104 / I[k.czesc][3] })
		T:napis(pk.t, 38, 36, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.3), Size = UDim2.fromScale(0.86, 0.42), TextXAlignment = Enum.TextXAlignment.Center })
		T:napis(pk.l, 36, 36, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.7), Size = UDim2.fromScale(0.86, 0.4), TextXAlignment = Enum.TextXAlignment.Center })
	end
	T:ustaw(lista, { ScrollBarThickness = 14 })
end

------------------------------------------------------------------ zakładki, otwieranie i zamykanie
function rysuj()
	for id, b in pairs(zakladki) do
		b.Image = if id == zakladka then Kit.Drzewko.ZakladkaZolta else Kit.Drzewko.ZakladkaNiebieska
	end
	if zakladka == "pets" then
		rysujPety()
	else
		rysujPrzedmioty()
	end
end

local function pobierzPety()
	local F = RS:FindFirstChild("OknoIndeksu") :: RemoteFunction?
	if not F then
		danePetow = { ok = false, tekst = "Pets are not available yet" }
		return
	end
	local ok, w = pcall(function()
		return (F :: RemoteFunction):InvokeServer("pety")
	end)
	if ok and type(w) == "table" and (w.ok or not danePetow) then
		danePetow = w
	end
end

local function otworz()
	if r.otwarte() then
		return
	end
	r.otworz()
	ukladTelefonu() -- Karol 18.12 (zadanie: Index na telefonie)
	rysuj()
	task.spawn(function()
		pobierzPety()
		if r.otwarte() and zakladka == "pets" then
			rysuj()
		end
	end)
	-- znalezione przedmioty: przy każdym otwarciu (po wykuciu albo łupie lista się zmienia)
	task.spawn(function()
		pobierzZnalezione()
		if r.otwarte() and zakladka == "items" then
			zachowajPrzewiniecie = true
			rysuj()
		end
	end)
end

player:GetAttributeChangedSignal("Class"):Connect(function()
	if r.otwarte() and zakladka == "items" then
		rysuj()
	end
end)

local hud = RS:WaitForChild("HUDButtonPressed", 120)
if hud and hud:IsA("BindableEvent") then
	hud.Event:Connect(function(nazwa)
		if nazwa == "Index" then
			if r.otwarte() then
				r.zamknij()
			else
				otworz()
			end
		elseif nazwa == "IndexItems" then
			-- Karol 18.12 (zadanie: Index na telefonie): Index wprost na zakładce ITEMS (próba okien na telefonie otwiera
			-- tak obie zakładki bez klikania)
			zakladka = "items"
			if r.otwarte() then
				rysuj()
			else
				otworz()
			end
		elseif r.otwarte() then
			r.zamknij() -- inny przycisk HUD otwiera swoje okno
		end
	end)
end
