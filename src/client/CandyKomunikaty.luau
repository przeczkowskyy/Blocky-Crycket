--!strict
--[[
	CandyKomunikaty — jeden wygląd krótkich wiadomości w całej grze (Paweł 23.12.2026: „sprawdźmy, które ekrany, popupy,
	wiadomości nie mają UI zrobionego, i je zróbmy”). Wcześniej każdy pakiet rysował własny pasek albo dymek.

	local Kom = require(CandyKomunikaty)
	Kom.pokaz("Get closer to the monster", { rodzaj = "uwaga" })          -- pigułka z ikoną u góry ekranu
	Kom.baner("FOREST GEM!", "Put it in the portal", { rodzaj = "nagroda" }) -- duży napis z promieniami
	Kom.karta({ tytul = "SECRET FOUND!", nazwa = "Bell Collar", ikona = …, rzadkosc = "rare" }) -- znaleziony przedmiot

	- rodzaj: info (granatowa, „i”), uwaga (czerwona, „!”), klodka (niebieska), nagroda (żółta, gwiazda), ryby, diamenty,
	  pet (zielona, łapa), przedmiot (fioletowa, plecak), zapis (pomarańczowa, „!”). `ikona` = własny obrazek zamiast znaku.
	- Naraz najwyżej trzy pigułki (telefon: dwie), nowe pod spodem; ten sam `klucz` albo ten sam tekst odświeża pigułkę
	  zamiast dokładać drugą. Baner jeden naraz, następny czeka.
	- Gdy HUD jest schowany (walka, scenka), wiadomości czekają na jego powrót, najwyżej CZEKA_S.
	- Litery co najmniej 15 pt na telefonie; długi tekst łamie się na dwie linie, pigułka rośnie razem z nim.
	Pakiety z Workspace biorą moduł z PlayerScripts/Client (Kom jest wspólny dla wszystkich skryptów gracza).
	Do prób: ScreenGui „Komunikaty” ma atrybuty Ostatni i OstatniBaner; pigułka nazywa się „Komunikat” (dziecko „Tekst”).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TextService = game:GetService("TextService")
local TS = game:GetService("TweenService")

local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Icons = require(Shared:WaitForChild("SkillTreeIcons")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any

local M = {}

local SRODEK = Vector2.new(0.5, 0.5)
local CZAS_S, CZAS_BANERA_S, CZEKA_S = 3.5, 3.6, 60
local BIALY = Color3.new(1, 1, 1)
local WEJSCIE = TweenInfo.new(0.32, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
local WYJSCIE = TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
local RUCH = TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

export type Opcje = { rodzaj: string?, czas: number?, ikona: string?, klucz: string? }
type Rodzaj = { pigulka: string, barwa: Color3?, ikona: string?, znak: string?, kolko: string?, blask: string }
local RODZAJE: { [string]: Rodzaj } = {
	info = { pigulka = "Granatowa", znak = "i", kolko = "GuzikNiebieski", blask = "7CC8FF" },
	uwaga = { pigulka = "Czerwona", znak = "!", kolko = "GuzikZolty", blask = "FF7A6A" },
	zapis = { pigulka = "Pomaranczowa", znak = "!", kolko = "GuzikZolty", blask = "FFB45A" },
	klodka = { pigulka = "Niebieska", ikona = Kit.Ikona.Klodka, blask = "7CE0FF" },
	nagroda = { pigulka = "Zolta", ikona = Kit.Ikona.Gwiazda, blask = "FFE36A" },
	ryby = { pigulka = "Niebieska", ikona = Kit.Menu.Rybka, blask = "7CE0FF" },
	diamenty = { pigulka = "Niebieska", ikona = Icons.ShopIconGemsS, blask = "7CE0FF" },
	pet = { pigulka = "Zielona", ikona = Kit.Ikona.Lapa, blask = "A6F47A" },
	przedmiot = { pigulka = "Biala", barwa = Color3.fromHex("A65BF0"), ikona = Kit.Ikona.Plecak, blask = "D49BFF" },
}

------------------------------------------------------------ ekran i miary
local gui: ScreenGui? = nil
local function ekran(): ScreenGui
	local g = gui
	if g and g.Parent then
		return g
	end
	local n = Instance.new("ScreenGui")
	n.Name = "Komunikaty"
	n.ResetOnSpawn = false
	n.DisplayOrder = 45 -- nad oknami gry, pod kartą jajka (50) i walką
	n.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	n.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	gui = n
	return n
end

local function widok(): Vector2
	local k = workspace.CurrentCamera
	return if k then k.ViewportSize else Vector2.new(1280, 720)
end

-- wysokość liter i najszerszy tekst: telefon ok. 15–16 pt i 38% ekranu (z lewej kończą się przyciski HUD, z prawej
-- zakładka questów), duży ekran do 28 px i pół ekranu
local function miary(): (number, number, number)
	local v = widok()
	local px = math.floor(math.clamp(v.Y * 0.032, 15, 28) + 0.5)
	return px, math.min(v.X * (if v.Y < 500 then 0.38 else 0.5), 900), if v.Y < 500 then 2 else 3
end

local function zmierz(tekst: string, font: Font, px: number, maks: number): Vector2
	local p = Instance.new("GetTextBoundsParams")
	p.Text, p.Font, p.Size, p.Width = tekst, font, px, maks
	local ok, r = pcall(function()
		return TextService:GetTextBoundsAsync(p)
	end)
	if ok then
		return r
	end
	local szer = utf8.len(tekst) or #tekst
	local w = szer * px * 0.56
	return Vector2.new(math.min(w, maks), px * math.ceil(w / maks))
end

local function hudWidac(): boolean
	local pg = Players.LocalPlayer:FindFirstChild("PlayerGui")
	local hud = pg and pg:FindFirstChild("HUD")
	return not (hud and hud:IsA("ScreenGui")) or hud.Enabled
end

local function ikonaRodzaju(rodzic: Instance, r: Rodzaj, wlasna: string?, bok: number, z: number): GuiObject
	local obraz = if type(wlasna) == "string" and wlasna ~= "" then wlasna else r.ikona
	local o = Rama.new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Size = UDim2.fromOffset(bok, bok), Image = obraz or Kit.Male[r.kolko or "GuzikNiebieski"][1], ZIndex = z }, rodzic)
	if not obraz then
		Rama.napis(o, r.znak or "!", { AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromScale(0.7, 0.66), ZIndex = z + 1 },
			bok * 0.6, math.max(1.5, bok * 0.05))
	end
	return o
end

------------------------------------------------------------ pigułki
type Wpis = { tekst: string, rodzaj: Rodzaj, ikona: string?, klucz: string, czas: number, od: number }
type Zywa = { klucz: string, o: GuiObject, skala: UIScale, wys: number, nr: number, koniec: boolean }
local kolejka: { Wpis } = {}
local zywe: { Zywa } = {}
local pilnuje = false

local function uloz()
	local y = widok().Y * 0.1
	for _, z in ipairs(zywe) do
		local cel = UDim2.new(0.5, 0, 0, y + z.wys / 2)
		if z.nr == 0 then
			z.o.Position = cel
			z.nr = 1
		else
			TS:Create(z.o, RUCH, { Position = cel }):Play()
		end
		y += z.wys + 10
	end
end

local ruszKolejke: () -> ()

local function zdejmij(z: Zywa)
	if z.koniec then
		return
	end
	z.koniec = true
	local t = TS:Create(z.skala, WYJSCIE, { Scale = 0.01 })
	t.Completed:Connect(function()
		local i = table.find(zywe, z)
		if i then
			table.remove(zywe, i)
		end
		z.o:Destroy()
		uloz()
		ruszKolejke()
	end)
	t:Play()
end

local function pokazTeraz(w: Wpis)
	local stara: Zywa? = nil
	for _, z in ipairs(zywe) do
		if z.klucz == w.klucz and not z.koniec then
			stara = z
		end
	end
	local px, maks = miary()
	-- krótkie hasła grubą czcionką jak w HUD, zdania czytelniejszą Fredoką
	local font: Font = if #w.tekst <= 28 then Rama.LG else Rama.FREDOKA
	local roz = zmierz(w.tekst, font, px, maks)
	local wys = math.ceil(roz.Y + px * 0.95)
	local bok = math.ceil(math.min(wys, px * 2.6) * 1.12)
	local lewy, prawy = bok * 0.86, px * 1.05
	local szer = math.ceil(roz.X + 4 + lewy + prawy)

	local o = Male.pigulka(nil, w.rodzaj.pigulka, { Name = "Komunikat", AnchorPoint = SRODEK, Size = UDim2.fromOffset(szer, wys),
		ImageColor3 = w.rodzaj.barwa or BIALY, ZIndex = 3 })
	local skala = Rama.new("UIScale", { Scale = 0.6 }, o)
	Rama.new("ImageLabel", { Name = "Blask", BackgroundTransparency = 1, Image = Icons.KuzniaPoswiata, ImageColor3 = Color3.fromHex(w.rodzaj.blask),
		ImageTransparency = 0.45, AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, wys * 1.1, 1, wys * 1.1), ZIndex = 1 }, o)
	local t = Rama.new("TextLabel", { Name = "Tekst", BackgroundTransparency = 1, FontFace = font, Text = w.tekst, TextSize = px, TextWrapped = true,
		TextColor3 = BIALY, AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, lewy, 0.47, 0), Size = UDim2.new(1, -(lewy + prawy), 0, roz.Y + 6),
		ZIndex = 5 }, o)
	Rama.new("UIStroke", { Color = Rama.INK, Thickness = math.max(1.5, px * 0.09), LineJoinMode = Enum.LineJoinMode.Round }, t)
	local ik = ikonaRodzaju(o, w.rodzaj, w.ikona, bok, 6)
	ik.Position = UDim2.new(0, bok * 0.34, 0.48, 0)

	local z: Zywa = { klucz = w.klucz, o = o, skala = skala, wys = wys, nr = 0, koniec = false }
	local g = ekran()
	if stara then
		-- ta sama wiadomość: nowa pigułka na miejscu starej
		local i = table.find(zywe, stara) :: number
		stara.koniec = true
		stara.o:Destroy()
		zywe[i] = z
		skala.Scale = 0.92
	else
		table.insert(zywe, z)
	end
	uloz()
	o.Parent = g
	g:SetAttribute("Ostatni", w.tekst)
	TS:Create(skala, WEJSCIE, { Scale = 1 }):Play()
	task.delay(w.czas, zdejmij, z)
end

ruszKolejke = function()
	if pilnuje then
		return
	end
	pilnuje = true
	task.spawn(function()
		while #kolejka > 0 do
			local teraz = os.clock()
			if teraz - kolejka[1].od > CZEKA_S then
				table.remove(kolejka, 1)
			elseif not hudWidac() then
				task.wait(0.25)
			else
				local _, _, naraz = miary()
				local w = kolejka[1]
				local miejsce = #zywe < naraz
				for _, z in ipairs(zywe) do
					if z.klucz == w.klucz and not z.koniec then
						miejsce = true
					end
				end
				if miejsce then
					table.remove(kolejka, 1)
					local ok, blad = pcall(pokazTeraz, w)
					if not ok then
						warn("[CandyKomunikaty] " .. tostring(blad))
					end
				else
					task.wait(0.15)
				end
			end
		end
		pilnuje = false
	end)
end

function M.pokaz(tekst: string, opcje: Opcje?)
	if type(tekst) ~= "string" or tekst == "" then
		return
	end
	local o: Opcje = opcje or {}
	local w: Wpis = { tekst = tekst, rodzaj = RODZAJE[o.rodzaj or "info"] or RODZAJE.info, ikona = o.ikona, klucz = o.klucz or tekst,
		czas = o.czas or CZAS_S, od = os.clock() }
	for i, k in ipairs(kolejka) do
		if k.klucz == w.klucz then
			kolejka[i] = w
			return
		end
	end
	table.insert(kolejka, w)
	ruszKolejke()
end

------------------------------------------------------------ baner
type WpisBanera = { tytul: string, podpis: string?, rodzaj: Rodzaj, czas: number, od: number }
local banery: { WpisBanera } = {}
local trwaBaner = false

local function rysujBaner(w: WpisBanera)
	local v = widok()
	local k = math.clamp(v.Y / 1080, 0.46, 1)
	local px = 70 * k
	local g = ekran()
	local tytul = zmierz(w.tytul, Rama.LG, px, 4000)
	local ile = math.min(1, v.X * 0.86 / (tytul.X + px * 2.6)) -- długi tytuł zmniejsza się do szerokości ekranu
	px *= ile
	local szer, wys = tytul.X * ile + px * 2.6, px * 1.75

	local o = Rama.new("Frame", { Name = "Baner", BackgroundTransparency = 1, AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.27),
		Size = UDim2.fromOffset(szer, wys), ZIndex = 1 }, nil)
	local skala = Rama.new("UIScale", { Scale = 0.3 }, o)
	local promienie = Rama.new("ImageLabel", { Name = "Promienie", BackgroundTransparency = 1, Image = Kit.Kuznia.Promienie[1],
		ImageColor3 = Color3.fromHex(w.rodzaj.blask), ImageTransparency = 0.25, AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.fromOffset(wys * 4.2, wys * 4.2), ZIndex = 1 }, o)
	Rama.new("ImageLabel", { Name = "Blask", BackgroundTransparency = 1, Image = Icons.KuzniaPoswiata, ImageColor3 = Color3.fromHex(w.rodzaj.blask),
		ImageTransparency = 0.15, AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(szer * 1.25, wys * 2.6), ZIndex = 2 }, o)
	local p = Male.pigulka(o, w.rodzaj.pigulka, { Name = "Tablica", ImageColor3 = w.rodzaj.barwa or BIALY, Size = UDim2.fromScale(1, 1), ZIndex = 3 })
	Rama.napis(p, w.tytul, { Name = "Tytul", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.new(1, -px * 1.4, 0.8, 0), ZIndex = 5 },
		px, math.max(2, px * 0.09))
	if w.podpis and w.podpis ~= "" then
		local pp = math.max(15, 32 * k)
		local r = zmierz(w.podpis, Rama.FREDOKA, pp, v.X * 0.8)
		local d = Male.pigulka(o, "Granatowa", { Name = "Podkladka", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 1, px * 0.05),
			Size = UDim2.fromOffset(r.X + pp * 2.2, r.Y + pp * 0.8), ZIndex = 3 })
		local t = Rama.new("TextLabel", { Name = "Podpis", BackgroundTransparency = 1, FontFace = Rama.FREDOKA, Text = w.podpis, TextSize = pp,
			TextWrapped = true, TextColor3 = BIALY, AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.new(1, -pp * 1.6, 1, 0), ZIndex = 5 }, d)
		Rama.new("UIStroke", { Color = Rama.INK, Thickness = math.max(1.5, pp * 0.08), LineJoinMode = Enum.LineJoinMode.Round }, t)
	end
	o.Parent = g
	g:SetAttribute("OstatniBaner", w.tytul)
	TS:Create(skala, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	TS:Create(promienie, TweenInfo.new(w.czas + 1, Enum.EasingStyle.Linear), { Rotation = 70 }):Play()
	task.wait(w.czas)
	local t = TS:Create(skala, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.In), { Scale = 0.01 })
	t:Play()
	t.Completed:Wait()
	o:Destroy()
end

function M.baner(tytul: string, podpis: string?, opcje: Opcje?)
	if type(tytul) ~= "string" or tytul == "" then
		return
	end
	local o: Opcje = opcje or {}
	table.insert(banery, { tytul = tytul, podpis = podpis, rodzaj = RODZAJE[o.rodzaj or "nagroda"] or RODZAJE.nagroda, czas = o.czas or CZAS_BANERA_S,
		od = os.clock() })
	if trwaBaner then
		return
	end
	trwaBaner = true
	task.spawn(function()
		while #banery > 0 do
			if os.clock() - banery[1].od > CZEKA_S then
				table.remove(banery, 1)
			elseif not hudWidac() then
				task.wait(0.25)
			else
				local w = table.remove(banery, 1) :: WpisBanera
				local ok, blad = pcall(rysujBaner, w)
				if not ok then
					warn("[CandyKomunikaty] baner: " .. tostring(blad))
				end
				task.wait(0.15)
			end
		end
		trwaBaner = false
	end)
end

------------------------------------------------------------ karta znaleziska (np. sekret z mapy)
-- { tytul, nazwa, ikona, rzadkosc = "rare", podpis } — ramka przedmiotu w kolorze rzadkości na promieniach; dotknięcie zamyka
export type Karta = { tytul: string, nazwa: string, ikona: string?, rzadkosc: string?, podpis: string?, czas: number? }
local karta: GuiObject? = nil
function M.zamknijKarte()
	if karta then
		karta:Destroy()
		karta = nil
	end
end
function M.karta(d: Karta)
	M.zamknijKarte()
	local v = widok()
	local k = math.clamp(v.Y / 1080, 0.42, 1)
	local rz = string.lower(d.rzadkosc or "common")
	local barwa = Color3.fromHex(Kit.Kolor[rz] or "2C84E2")
	local o = Rama.new("TextButton", { Name = "Karta", Text = "", AutoButtonColor = false, BackgroundTransparency = 1, AnchorPoint = SRODEK,
		Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromOffset(620 * k, 620 * k), ZIndex = 10 }, nil)
	local skala = Rama.new("UIScale", { Scale = 0.4 }, o)
	local promienie = Rama.new("ImageLabel", { Name = "Promienie", BackgroundTransparency = 1, Image = Kit.Kuznia.Promienie[1], ImageColor3 = barwa:Lerp(BIALY, 0.35),
		ImageTransparency = 0.1, AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromScale(1.35, 1.35), ZIndex = 10 }, o)
	Rama.new("ImageLabel", { Name = "Blask", BackgroundTransparency = 1, Image = Icons.KuzniaPoswiata, ImageColor3 = barwa:Lerp(BIALY, 0.5),
		AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromScale(1.05, 1.05), ZIndex = 11 }, o)
	local ramka = Rama.new("ImageLabel", { Name = "Ramka", BackgroundTransparency = 1, Image = Kit.Ramka[rz] or Kit.Ramka.common, ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.48), Size = UDim2.fromScale(0.44, 0.44), ZIndex = 12 }, o)
	Rama.new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, Image = d.ikona or "", ScaleType = Enum.ScaleType.Fit, AnchorPoint = SRODEK,
		Position = UDim2.fromScale(0.5, 0.49), Size = UDim2.fromScale(0.74, 0.74), ZIndex = 13 }, ramka)
	local function pas(tekst: string, kolor: string, y: number, px: number, nazwa: string, barwaPasa: Color3?)
		local r = zmierz(tekst, Rama.LG, px, 4000)
		local p = Male.pigulka(o, kolor, { Name = nazwa, AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, y), ImageColor3 = barwaPasa or BIALY,
			Size = UDim2.fromOffset(math.min(r.X + px * 2.2, v.X * 0.9), px * 1.7), ZIndex = 14 })
		Rama.napis(p, tekst, { Name = "Tekst", AnchorPoint = SRODEK, Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.new(1, -px, 0.8, 0), ZIndex = 16 },
			px, math.max(1.5, px * 0.09))
	end
	pas(d.tytul, "Zolta", 0.13, 60 * k, "Tytul")
	pas(d.nazwa, "Biala", 0.8, math.max(16, 40 * k), "Nazwa", barwa)
	if d.podpis and d.podpis ~= "" then
		pas(d.podpis, "Granatowa", 0.94, math.max(15, 28 * k), "Podpis")
	end
	local g = ekran()
	o.Parent = g
	g:SetAttribute("OstatniaKarta", d.nazwa)
	karta = o
	o.Activated:Connect(function()
		if karta == o then
			M.zamknijKarte()
		end
	end)
	TS:Create(skala, TweenInfo.new(0.45, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	TS:Create(promienie, TweenInfo.new(12, Enum.EasingStyle.Linear), { Rotation = 180 }):Play()
	task.delay(d.czas or 6, function()
		if karta == o then
			M.zamknijKarte()
		end
	end)
end

return M
