--!strict
--[[
	SklepRobuxClient — okno sklepu za Robuxy w stylu Candy Sky według przyjętej makiety 11 (D-260, Paweł 8.12):
	BUNDLES, GAME PASSES i DIAMONDS na jednym ekranie, karty z ikoną, opisem i zielonym guzikiem ceny, naklejki,
	licznik Diamentów z „+”, zakapturzony handlarz zagląda zza górnej krawędzi okna nad zakładką CODES.

	- Okno buduje ten skrypt z części wygenerowanych według makiety (Shared.CandyKit.Okna, rama: CandyRama);
	  ScreenGui „SklepRobux” z src/gui/SklepRobux.model.json jest pustą powłoką.
	- Oferta: Shared.SklepRobuxDane — prawdziwe Game Passy i Developer Products (Karol 18.12.2026: „tak aby faktycznie
	  już można było w nim kupić”). Guzik ceny prosi serwer o zakup podając tylko `id` pozycji
	  (ReplicatedStorage/SklepRobuxZdalna, src/server/SklepRobux) — okno zakupu Roblox otwiera serwer, Diamenty i karnety
	  przyznaje tylko serwer; handlarz odpowiada napisem (dziękuje po zakupie: SklepRobuxZdarzenie „przyznano”).
	  Cena na guziku z Roblox (GetProductInfoAsync — ceny regionalne), zapas: `cena` z danych. Kupiony karnet: „OWNED”.
	- Otwieranie: przycisk „Shop” w HUD (ReplicatedStorage.HUDButtonPressed). Zamykanie: X, tło, Esc, znów „Shop”.
	- Paweł 20.12 (D-312): guzik CODES i karta z polem na kod (serwer: src/server/Opcje; od 2.01.2027 lista kodów
	  w DataStore — tools/kody_gry.py, kod wpisany w poradniku czeka na jego koniec, numer miejsca 1–100).
	  Paweł 23.12.2026: „zakładka kody zamiast napisu pssst” — CODES stoi pod handlarzem w nagłówku (dawniej na dolnej
	  ramie), a plakietka handlarza pokazuje się w tym miejscu tylko wtedy, gdy handlarz odpowiada (powiedz).
	- Paweł 24.12.2026 (makiety 48a–48h; D-332, D-333, D-334, D-336): okno jest przewijaną listą: jajko premium
	  z szansami, legendarne sety klas, rasa Demigod (rysuje je SklepPremium), niżej dotychczasowe pakiety, karnety
	  i Diamenty. Jajko widać tylko, gdy serwer odpowie `jajkoDozwolone = true` (SklepRobuxZdalna „stan”; PolicyService
	  sprawdza serwer). `produkt = 0` w danych = guzik „COMING SOON” bez prośby o zakup.
	- Paweł 26.12.2026 (D-353): sekcja POTIONS (mikstury na 15 minut: 2X EXP, Diamenty, statystyki); plakietka w HUD
	  osobna dla każdej trwającej mikstury. Mikstura Diamentów znika graczom z zakazem płatnych losowań.
	- Karol 19.12 (zadanie: D-306): sekcja BUNDLES (STARTER PACK), karnety VIP i 2X EXP; pozycje zdjęte
	  ze sprzedaży w Roblox nie pokazują się; opisy bez Diamentów, gdy serwer ustawi DiamentyZakazane; nad paskiem EXP
	  w HUD plakietka „2X EXP mm:ss” trwającego boostu i krótkie komunikaty (STARTER PACK, VIP, boost).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local TS = game:GetService("TweenService")

local Shared = RS:WaitForChild("Shared")
local Dane = require(Shared:WaitForChild("SklepRobuxDane")) :: any
local Icons = require(Shared:WaitForChild("SkillTreeIcons")) :: any
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local Rama = require(script.Parent:WaitForChild("CandyRama")) :: any
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any -- Karol 17.12 (zadanie: napisy na telefonie)
local OknoTelefon = require(script.Parent:WaitForChild("OknoTelefon")) :: any -- Karol 18.12 (zadanie: sklep Robux na telefonie)
local Premium = require(script.Parent:WaitForChild("SklepPremium")) :: any -- duże karty: jajko, sety, Demigod
local Odslona = require(script.Parent:WaitForChild("OdslonaZakupu")) :: any -- Karol 26.12: pokaz z dźwiękiem po zakupie

local player = Players.LocalPlayer
-- Okna z StarterGui trafiają do PlayerGui dopiero z pierwszą postacią gracza, a ta czeka na ekran ładowania i wybór klasy.
-- Zwykłe WaitForChild ostrzega wtedy po 5 s „Infinite yield possible”; czekanie turami z limitem — nie.
local function czekajNa(rodzic: Instance, nazwa: string): Instance
	local o = rodzic:WaitForChild(nazwa, 30)
	while not o do
		o = rodzic:WaitForChild(nazwa, 30)
	end
	return o :: Instance
end
local gui = czekajNa(czekajNa(player, "PlayerGui"), "SklepRobux") :: ScreenGui
local S = Kit.Okna.Sklep
local new, napis, plytka = Rama.new, Rama.napis, Rama.plytka
local ZOLTY = Color3.fromHex("FFD24A")
local POP = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)

local r = Rama.zbuduj(gui, { tytul = "SHOP" })
local panel, P = r.panel, r.P

------------------------------------------------------------ nagłówek: handlarz, jego odpowiedzi, licznik Diamentów
-- handlarz stoi ZA płytą okna (ZIndex 0): spod górnej krawędzi wystaje tylko kaptur ze ślepiami
local hw = 176
local handlarz = new("ImageLabel", { Name = "Handlarz", BackgroundTransparency = 1, Image = S.Handlarz[1], AnchorPoint = Vector2.new(0.5, 1),
	Position = P(292, 112), Size = UDim2.fromOffset(hw, hw * S.Handlarz[3] / S.Handlarz[2]), ZIndex = 0 }, panel)
local pssst = plytka(panel, S.Pssst, { Name = "Pssst", AnchorPoint = Vector2.new(0.5, 0.5), Position = P(297, 143),
	Size = UDim2.fromOffset(326, 52), ZIndex = 6, Visible = false }, nil, 52 / S.Pssst[3])
local codesBtn: GuiObject? = nil -- zakładka CODES (niżej): stoi tu, gdy handlarz milczy
local pssstTekst = napis(pssst, "", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
	Size = UDim2.fromScale(0.88, 0.62), TextColor3 = ZOLTY, ZIndex = 7 }, 28, 3)

local licznik = new("ImageLabel", { Name = "Gems", BackgroundTransparency = 1, Image = S.Licznik[1], AnchorPoint = Vector2.new(0.5, 0.5),
	Position = P(1530, 143), Size = UDim2.fromOffset(250, 250 * S.Licznik[3] / S.Licznik[2]), ScaleType = Enum.ScaleType.Fit, ZIndex = 6 }, panel)
local gem = new("ImageLabel", { Name = "Gem", BackgroundTransparency = 1, Image = S.Diament[1], AnchorPoint = Vector2.new(0.5, 0.5),
	Position = P(1404, 140), Size = UDim2.fromOffset(70, 70 * S.Diament[3] / S.Diament[2]), ScaleType = Enum.ScaleType.Fit, ZIndex = 7 }, panel)
local liczbaGemow = napis(licznik, "0", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.47, 0.5),
	Size = UDim2.fromScale(0.5, 0.6), ZIndex = 7 }, 32, 3)
-- „+” na prawym końcu licznika: pokazuje sekcję DIAMONDS (wszystko jest na jednym ekranie)
local plus = new("ImageButton", { Name = "Plus", BackgroundTransparency = 1, AutoButtonColor = false, AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.fromScale(0.865, 0.5), Size = UDim2.fromScale(0.25, 1.15), Image = "", ZIndex = 8 }, licznik)

local function odswiezGemy()
	local g = player:GetAttribute("Gems")
	liczbaGemow.Text = Liczby.skrot(if type(g) == "number" then g else 0)
end
player:GetAttributeChangedSignal("Gems"):Connect(odswiezGemy)
odswiezGemy()

local napisId = 0
local function powiedz(s: string)
	napisId += 1
	local moj = napisId
	pssstTekst.Text = s
	pssst.Visible = true
	if codesBtn then
		codesBtn.Visible = false
	end
	local sc = pssst:FindFirstChildOfClass("UIScale") or new("UIScale", {}, pssst)
	sc.Scale = 0.85
	TS:Create(sc, POP, { Scale = 1 }):Play()
	local hs = handlarz:FindFirstChildOfClass("UIScale") or new("UIScale", {}, handlarz)
	hs.Scale = 1.12
	TS:Create(hs, POP, { Scale = 1 }):Play()
	task.delay(2.4, function()
		if moj == napisId then
			pssst.Visible = false
			if codesBtn then
				codesBtn.Visible = true
			end
		end
	end)
end

-- Karol 18.12 (zadanie: sklep Robux — prawdziwe zakupy): odpowiedzi handlarza na prośbę o zakup i po zakupie
local ODMOWY = {
	masz_juz = "YOU ALREADY HAVE IT!",
	klasa = "FOR ANOTHER CLASS!",
	region = "SORRY... DIAMONDS ARE NOT SOLD IN YOUR REGION",
	profil = "WAIT A MOMENT... YOUR BAG IS STILL LOADING",
	za_szybko = "EASY, EASY... ONE AT A TIME!",
}
-- Karol 19.12 (zadanie: D-306): produkt zdjęty ze sprzedaży w Roblox (IsForSale = false) nie pokazuje się w oknie —
-- nowe produkty czekają poza sprzedażą, aż kod trafi do wydanej gry. Próby w Studio: atrybut ScreenGui
-- PokazWszystko = true pokazuje i takie. Duże karty (jajko, set, Demigod) zostają z guzikiem „COMING SOON”.
local niedostepne: { [string]: boolean } = {}
local function wSprzedazy(p: any): boolean
	if p.losowanie == true and player:GetAttribute("DiamentyZakazane") == true then
		return false -- D-353: jak paczki Diamentów; serwer i tak odmówi
	end
	return type(p.produkt) == "number" and p.produkt > 0 and (niedostepne[p.id] ~= true or gui:GetAttribute("PokazWszystko") == true)
end
local przebudujKarty: () -> () = function() end

local zakupZdalna: RemoteFunction? = nil
local function zdalnaSklepu(): RemoteFunction?
	if not zakupZdalna then
		local z = RS:FindFirstChild("SklepRobuxZdalna")
		zakupZdalna = if z and z:IsA("RemoteFunction") then z else nil
	end
	return zakupZdalna
end

-- Jajko premium to płatne losowanie: kartę i szanse widać tylko po wyraźnym `jajkoDozwolone = true` od serwera
-- (PolicyService). Brak odpowiedzi albo pola = jajka nie ma w oknie.
local jajkoDozwolone: boolean? = nil
local function przyjmijStan(w: any)
	if type(w) == "table" and type(w.jajkoDozwolone) == "boolean" and w.jajkoDozwolone ~= jajkoDozwolone then
		jajkoDozwolone = w.jajkoDozwolone
		przebudujKarty()
	end
end
local function zapytajOStan()
	local z = zdalnaSklepu()
	if z then
		local ok, w = pcall(z.InvokeServer, z, "stan")
		if ok then
			przyjmijStan(w)
		end
	end
end
task.spawn(function()
	for _, czekaj in { 1, 4, 10, 30, 60 } do -- serwer albo PolicyService mogą odpowiedzieć później
		task.wait(czekaj)
		if jajkoDozwolone ~= nil then
			return
		end
		zapytajOStan()
	end
end)

local function kup(pozycja: any)
	if pozycja.rodzaj == "pass" and pozycja.atrybut and player:GetAttribute(pozycja.atrybut) == true then
		powiedz(ODMOWY.masz_juz)
		return
	end
	if type(pozycja.klasa) == "string" and player:GetAttribute("Class") ~= pozycja.klasa then
		powiedz(ODMOWY.klasa) -- Karol 26.12: set innej klasy nic nie daje temu kotu; serwer też odmawia
		return
	end
	if not wSprzedazy(pozycja) then
		powiedz("COMING SOON... STAY TUNED!")
		return
	end
	if not zdalnaSklepu() then
		powiedz("THE SHOP IS OPENING... TRY AGAIN!")
		return
	end
	powiedz(if pozycja.rodzaj == "pass" then "GOOD CHOICE..." else "SHINY, ISN'T IT?")
	task.spawn(function()
		local ok, w = pcall((zakupZdalna :: RemoteFunction).InvokeServer, zakupZdalna :: RemoteFunction, "kup", pozycja.id)
		przyjmijStan(w)
		if not ok or type(w) ~= "table" then
			powiedz("HMM... TRY AGAIN IN A MOMENT")
		elseif w.ok ~= true then
			powiedz(if w.powod == "region" and pozycja.jajek then "SORRY... EGGS ARE NOT SOLD IN YOUR REGION"
				elseif w.powod == "region" and pozycja.losowanie then "SORRY... NOT SOLD IN YOUR REGION"
				else ODMOWY[w.powod] or "HMM... TRY AGAIN IN A MOMENT")
		end
	end)
end

------------------------------------------------------------ HUD: plakietki mikstur i krótkie komunikaty (D-306, D-353)
-- D-353: po jednej plakietce na miksturę (Dane.BOOSTY); kilka naraz stoi obok siebie, od prawej.
-- Karol 19.12 (zadanie: D-306 — 2X EXP 30 MIN): nad paskiem doświadczenia (HUD/XPPanel — skaluje się razem z nim,
-- na telefonie też) plakietka „2X EXP mm:ss”, póki trwa boost (atrybut gracza BoostXPDo = koniec w czasie serwera,
-- workspace:GetServerTimeNow()); wiadomości (STARTER PACK, VIP, boost) pokazuje CandyKomunikaty. Napisy ≥ 12 px
-- (UITextSizeConstraint.MinTextSize). Czas liczy serwer — plakietka tylko go pokazuje.
local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
local MIN_PX_HUD = 12
local plakietki: { [string]: { tlo: GuiObject, tekst: TextLabel } } = {}

local function napisHud(rodzic: Instance, nazwa: string, wlasciwosci: { [string]: any }): TextLabel
	local t = Instance.new("TextLabel")
	t.Name = nazwa
	t.BackgroundTransparency = 1
	t.Font = Enum.Font.LuckiestGuy
	t.TextColor3 = Color3.new(1, 1, 1)
	t.TextScaled = true
	for k, v in wlasciwosci do
		(t :: any)[k] = v
	end
	new("UITextSizeConstraint", { MinTextSize = MIN_PX_HUD, MaxTextSize = 40 }, t)
	new("UIStroke", { Color = Rama.GRANAT, Thickness = 2 }, t)
	t.Parent = rodzic
	return t
end

-- skala z UIScale nad plakietką: AbsoluteSize jest w pikselach ekranu, a przesunięcie w pikselach HUD
local function skalaHud(o: Instance): number
	local s = 1
	local r2: Instance? = o
	while r2 and not r2:IsA("LayerCollector") do
		local u = r2:FindFirstChildOfClass("UIScale")
		if u then
			s *= u.Scale
		end
		r2 = r2.Parent
	end
	return s
end

local function plakietkaBoostu(rodzaj: string): { tlo: GuiObject, tekst: TextLabel }?
	local jest = plakietki[rodzaj]
	if jest and jest.tlo.Parent then
		return jest
	end
	local hud = player:WaitForChild("PlayerGui"):FindFirstChild("HUD")
	local xp = hud and hud:FindFirstChild("XPPanel")
	if not xp or not xp:IsA("GuiObject") then
		return nil
	end
	local f = Male.pigulka(xp, "Biala", { Name = "Boost_" .. rodzaj, AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(0.98, 0, 0, -4),
		Size = UDim2.fromScale(0.36, 0.9), ImageColor3 = Color3.fromHex(Dane.BOOSTY[rodzaj].kolor), Visible = false, ZIndex = 8 })
	new("UISizeConstraint", { MinSize = Vector2.new(96, 26) }, f)
	new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, Image = Icons[Dane.BOOSTY[rodzaj].ikona] or "", ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, -6, 0.5, 0), Size = UDim2.fromScale(1.3, 1.3), SizeConstraint = Enum.SizeConstraint.RelativeYY,
		ZIndex = 9 }, f)
	local tekst = napisHud(f, "Czas", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -6, 0.5, 0),
		Size = UDim2.new(0.68, 0, 0.78, 0), TextXAlignment = Enum.TextXAlignment.Right, Text = Dane.BOOSTY[rodzaj].napis, ZIndex = 9 })
	local nowa = { tlo = f :: GuiObject, tekst = tekst }
	plakietki[rodzaj] = nowa
	return nowa
end

local function odswiezPlakietki()
	local miejsce = 0
	for _, rodzaj in Dane.BOOSTY_KOLEJNOSC do
		local p = plakietkaBoostu(rodzaj)
		if p then
			local d = player:GetAttribute(Dane.BOOSTY[rodzaj].atrybut)
			local reszta = if type(d) == "number" then d - workspace:GetServerTimeNow() else 0
			p.tlo.Visible = reszta > 0
			if reszta > 0 then
				local s = math.ceil(reszta)
				local h, m, sek = s // 3600, (s % 3600) // 60, s % 60
				-- Karol 26.12.2026 (zadanie: zakupy): na telefonie sam czas — z nazwą się nie mieścił i było widać tylko nazwę
				p.tekst.Text = (if CandyOkno.telefon() then "" else Dane.BOOSTY[rodzaj].napis .. " ")
					.. (if h > 0 then string.format("%d:%02d:%02d", h, m, sek) else string.format("%d:%02d", m, sek))
				-- kolejna w lewo od poprzedniej, o jej prawdziwą szerokość (na telefonie rządzi MinSize)
				p.tlo.Position = UDim2.new(0.98, -miejsce, 0, -4)
				miejsce += p.tlo.AbsoluteSize.X / math.max(0.01, skalaHud(p.tlo)) + 10
			end
		end
	end
end
task.spawn(function()
	while true do
		local ok, blad = pcall(odswiezPlakietki)
		if not ok then
			warn("[SklepRobuxClient] plakietka boostu: " .. tostring(blad))
			task.wait(5)
		end
		task.wait(0.5)
	end
end)

-- Paweł 23.12.2026: podziękowania i wiadomości sklepu wspólną pigułką Candy (CandyKomunikaty), także gdy okno sklepu jest
-- zamknięte; w otwartym oknie odpowiada też handlarz
local Kom = require(script.Parent:WaitForChild("CandyKomunikaty")) :: any
local function komunikat(s: string, rodzaj: string?)
	if r.otwarte() then
		powiedz(s)
		return
	end
	Kom.pokaz(s, { rodzaj = rodzaj or "nagroda", czas = 5, klucz = "sklep" })
end

-- cena z Roblox (ceny regionalne) i stan kupionego karnetu na guzikach kart
local MS = game:GetService("MarketplaceService")
local cenyRoblox: { [string]: number } = {}
-- guziki cen: tło (zielone / szare), „BUY” albo „5 EGGS” z przodu, znak Robuxów i cena; stan liczy odswiezGuzik
type GuzikCeny = { guzik: ImageButton, przed: TextLabel?, robux: ImageLabel, cena: TextLabel, p: any, px: number, w: number, h: number }
local guzikiCen: { [string]: GuzikCeny } = {}
local SZARA = Kit.Male.Pigulka.Szara

local function szerNapisu(t: string, px: number): number
	return game:GetService("TextService"):GetTextSize(t, px, Enum.Font.LuckiestGuy, Vector2.new(1e5, 1e5)).X
end

local function odswiezGuzik(id: string)
	local g = guzikiCen[id]
	if not g or not g.guzik.Parent then
		return
	end
	local p = g.p
	local ma = p.rodzaj == "pass" and p.atrybut and player:GetAttribute(p.atrybut) == true
	local wkrotce = not ma and not wSprzedazy(p)
	local czesc = if ma or wkrotce then SZARA else S.Kup
	local r = math.floor(czesc[3] / 2) - 2
	g.guzik.Image = czesc[1]
	g.guzik.SliceCenter = Rect.new(r, r, czesc[2] - r, czesc[3] - r)
	g.guzik.SliceScale = g.h / czesc[3]
	g.robux.Visible = not ma and not wkrotce
	local przed = if g.przed then g.przed.Text else ""
	if g.przed then
		g.przed.Visible = not ma and not wkrotce
	end
	-- „COMING SOON” na guziku paczki jajek stoi pod jej nazwą, żeby było widać, co to za paczka
	local dwie = wkrotce and p.jajek ~= nil
	local cena = if ma then "OWNED" elseif dwie then przed .. "\nCOMING SOON" elseif wkrotce then "COMING SOON"
		else Liczby.skrot(cenyRoblox[id] or p.cena)
	g.cena.Text = cena
	g.cena.TextXAlignment = if dwie then Enum.TextXAlignment.Center else Enum.TextXAlignment.Left
	-- rozmiar: wszystko w jednym rzędzie ma się zmieścić na guziku
	local px = if dwie then math.floor(g.h * 0.36) else g.px
	while px > 14 do
		local szer = szerNapisu(cena, px)
		if g.robux.Visible then
			szer += px + 7 + (if g.przed then szerNapisu(przed, px) + px * 0.35 + 7 else 0)
		end
		if szer <= g.w * 0.88 then
			break
		end
		px -= 1
	end
	g.cena.TextSize = px
	g.robux.Size = UDim2.fromOffset(px, px)
	if g.przed then
		g.przed.TextSize = px
	end
end

local function guzikCeny(rodzic: Instance, p: any, x: number, y: number, w: number, h: number, px: number, przed: string?, z: number): ImageButton
	local guzik = plytka(rodzic, S.Kup, { Name = "Buy", Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, h), ZIndex = z },
		nil, h / S.Kup[3], "ImageButton")
	local srodek = new("Frame", { Name = "Cena", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47),
		Size = UDim2.fromScale(0.94, 0.8), Active = false, ZIndex = z + 1 }, nil)
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 7), SortOrder = Enum.SortOrder.LayoutOrder }, srodek)
	local function etykieta(nazwa: string, t: string, kolejnosc: number): TextLabel
		local l = napis(srodek, t, { Name = nazwa, LayoutOrder = kolejnosc, Size = UDim2.fromScale(0, 1), AutomaticSize = Enum.AutomaticSize.X,
			ZIndex = z + 1 }, px, math.max(2.5, px * 0.085))
		l.TextScaled = false
		l.TextWrapped = false -- Karol 26.12: z zawijaniem „5 EGGS” w polu o szerokości 0 pokazywało samo „5”
		return l
	end
	local lPrzed: TextLabel? = nil
	if przed then
		local l = etykieta("Before", przed, 1)
		new("UIPadding", { PaddingRight = UDim.new(0, px * 0.35) }, l)
		lPrzed = l
	end
	local robux = new("ImageLabel", { Name = "Robux", BackgroundTransparency = 1, Image = S.Robux[1], ScaleType = Enum.ScaleType.Fit,
		LayoutOrder = 2, Size = UDim2.fromOffset(px, px), ZIndex = z + 1 }, srodek)
	local cena = etykieta("Price", "", 3)
	srodek.Parent = guzik
	guzikiCen[p.id] = { guzik = guzik, przed = lPrzed, robux = robux, cena = cena, p = p, px = px, w = w, h = h }
	odswiezGuzik(p.id)
	Rama.sprezyna(guzik)
	guzik.Activated:Connect(function()
		kup(p)
	end)
	return guzik
end

-- cała oferta: sekcje, paczki jajek, sety i rasy
local oferta: { any } = {}
for _, s in ipairs(Dane.Sekcje) do
	table.move(s.pozycje, 1, #s.pozycje, #oferta + 1, oferta)
end
for _, l in ipairs({ Dane.Jajko.zakupy, Dane.Sety, Dane.Rasy }) do
	table.move(l, 1, #l, #oferta + 1, oferta)
end
task.spawn(function()
	for _, p in ipairs(oferta) do
		if type(p.produkt) == "number" and p.produkt > 0 then
			local typ = if p.rodzaj == "pass" then Enum.InfoType.GamePass else Enum.InfoType.Product
			local ok, info = pcall(function()
				return (MS :: any):GetProductInfoAsync(p.produkt, typ)
			end)
			if not ok then
				ok, info = pcall(MS.GetProductInfo, MS, p.produkt, typ)
			end
			if ok and type(info) == "table" and type(info.PriceInRobux) == "number" and info.PriceInRobux > 0 then
				cenyRoblox[p.id] = info.PriceInRobux
				odswiezGuzik(p.id)
			end
			local zdjety = ok and type(info) == "table" and info.IsForSale == false
			if zdjety ~= (niedostepne[p.id] == true) then
				niedostepne[p.id] = if zdjety then true else nil
				przebudujKarty()
			end
		end
	end
end)
for _, p in ipairs(oferta) do
	if p.atrybut then
		player:GetAttributeChangedSignal(p.atrybut):Connect(function()
			odswiezGuzik(p.id)
		end)
	end
end
-- Karol 22.12 (zadanie: karta przedmiotu na telefonie — znalezione w próbie): broń ze STARTER PACK dopisuje serwer kuźni,
-- a ekwipunek czyta przedmioty kuźni tylko przy wejściu do gry, więc kupiona broń była niewidoczna do ponownego wejścia
local function pokazBronStartera()
	task.spawn(function()
		local klient = script.Parent
		local ok, blad = pcall(function()
			local Kuznia = require(klient:WaitForChild("KuzniaSerwer", 30)) :: any
			local Ekwipunek = require(klient:WaitForChild("EkwipunekStan", 30)) :: any
			local t0 = os.clock()
			while not Kuznia.ekwipunekGotowy and os.clock() - t0 < 60 do
				task.wait(0.5) -- pierwsze wczytanie ekwipunku ma się skończyć przed naszym
			end
			Kuznia.wczytajDoEkwipunku(Ekwipunek)
		end)
		if not ok then
			warn("[SklepRobux] broń ze STARTER PACK w ekwipunku:", blad)
		end
	end)
end
task.spawn(function()
	local e = RS:WaitForChild("SklepRobuxZdarzenie", 60)
	if e and e:IsA("RemoteEvent") then
		e.OnClientEvent:Connect(function(rodzaj: any, id: any, ile: any)
			-- Karol 19.12 (zadanie: D-306): podziękowania za boost 2X EXP, STARTER PACK i dzienne Diamenty VIP
			if rodzaj == "starter" then
				Odslona.starter(id, ile, r.zamknij) -- wczytuje też broń do ekwipunku
				return
			elseif rodzaj == "starter_pelno" then
				komunikat("STARTER PACK: FREE A SLOT IN YOUR BAG FOR YOUR RARE WEAPON")
				return
			elseif rodzaj == "set_pelno" then -- D-333: plecak pełny, reszta setu przyjdzie po zwolnieniu miejsca
				local s = Dane.pozycja(id)
				if s and type(ile) == "number" then
					komunikat(s.nazwa .. " SET: FREE " .. ile .. (if ile == 1 then " SLOT" else " SLOTS") .. " IN YOUR BAG FOR THE REST")
				end
				pokazBronStartera() -- część setu mogła się już zmieścić
				return
			elseif rodzaj == "vip_dzienne" then
				local czesci = {}
				if type(id) == "number" then
					table.insert(czesci, "+" .. Liczby.skrot(id) .. " DIAMONDS")
				end
				if type(ile) == "number" then -- D-353: codzienna mikstura
					table.insert(czesci, "+" .. tostring(math.floor(ile / 60)) .. " MIN OF 2X EXP")
				end
				if #czesci > 0 then
					komunikat("VIP TODAY: " .. table.concat(czesci, " & "))
				end
				return
			elseif rodzaj ~= "przyznano" then
				return
			end
			local p = Dane.pozycja(id)
			if p and p.jajek then
				komunikat("THANK YOU! " .. p.nazwa .. (if p.jajek == 1 then " IS YOURS" else " ARE YOURS"))
			elseif p and p.id == "starter" then
				powiedz("GOOD CHOICE! OPEN IT!") -- zawartość przychodzi osobno: zdarzenie „starter”
			elseif p then -- Karol 26.12: pokaz na cały ekran z dźwiękiem (OdslonaZakupu); handlarz dziękuje w otwartym oknie
				if p.przedmioty then
					pokazBronStartera() -- części setu dopisuje serwer kuźni, jak broń ze STARTER PACK
				end
				powiedz("THANK YOU!")
				Odslona.zakup(p, ile, r.zamknij)
			end
			if p then
				odswiezGuzik(p.id)
			end
		end)
	end
end)

------------------------------------------------------------ lista: karty i sekcje (piksele makiety, pole okna Kit.Okna.Wnetrze)
-- Paweł 24.12.2026 (makiety 48a–48h): jedna przewijana lista na komputerze i telefonie. Okno jest w pikselach ekranu
-- 1920 × 1080 i na telefonie maleje w całości (Samsung A06 705 × 338: skala 0,31), więc telefon (CandyOkno.telefon())
-- ma własny układ: napisy ≥ 36 px projektu (≈ 11 px ekranu), guziki ≥ 104 px (≈ 32 px), karty wyższe.
-- Układ wybiera się przy otwarciu okna (ekran może się zmienić po starcie, np. symulator w Studio).
local W = r.W
local WYS_LISTY = W[4] - W[2] - 10 -- lista kończy się nad obrysem pola okna
Rama.obrysPola(r, 4) -- nad listą, pod oknem szans
local KARTA = S.Karta
local kartyDiamentow: { GuiObject } = {}
type Uklad = { kolumn: number, kolumnGemow: number, kartaH: number, gemH: number, odst: number, ikona: number, nazwa: number,
	nazwaH: number, opis: number, opisMin: number, guzikW: number, guzikH: number, cenaPx: number, naklejkaW: number, naklejkaPx: number,
	sekcjaH: number, sekcjaPx: number, x0: number, szer: number, start: number, przerwa: number }
local KOMPUTER: Uklad = { kolumn = 2, kolumnGemow = 3, kartaH = 240, gemH = 206, odst = 18, ikona = 0, nazwa = 46, nazwaH = 52, opis = 28, opisMin = 20,
	guzikW = 220, guzikH = 66, cenaPx = 38, naklejkaW = 136, naklejkaPx = 30, sekcjaH = 48, sekcjaPx = 30, x0 = 6, szer = 1500, start = 10, przerwa = 18 }
-- telefon: karty produktów jak dotąd (Karol 18–19.12: guzik ceny ≥ 32 px ekranu, opis w czterech liniach nad guzikiem)
local TELEFON: Uklad = { kolumn = 2, kolumnGemow = 2, kartaH = 360, gemH = 360, odst = 20, ikona = 212, nazwa = 48, nazwaH = 56, opis = 40, opisMin = 36,
	guzikW = 240, guzikH = 104, cenaPx = 58, naklejkaW = 234, naklejkaPx = 40, sekcjaH = 64, sekcjaPx = 42, x0 = 8, szer = 1488, start = 4, przerwa = 20 }
local PX_MIN = OknoTelefon.PX_MIN
local TelNaglowek = OknoTelefon.nowy() -- nagłówek okna na telefonie (przywracany na komputerze)

-- czerwona naklejka (ONE TIME, -9%); środek w (cx, cy)
local function naklejka(rodzic: Instance, tekst: string, cx: number, cy: number, w: number, px: number, z: number)
	local n = new("ImageLabel", { Name = "Sticker", BackgroundTransparency = 1, Image = S.Naklejka[1], ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(cx, cy), Size = UDim2.fromOffset(w, w * S.Naklejka[3] / S.Naklejka[2]),
		ZIndex = z }, rodzic)
	local px2 = px
	while px2 > 10 and szerNapisu(tekst, px2) > w * 0.8 do
		px2 -= 1
	end
	local t = napis(n, tekst, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(0.9, 0.6),
		Rotation = -9, ZIndex = z + 1 }, px2, 2.5)
	t.TextScaled, t.TextSize = false, px2
end

-- karta pakietu, karnetu albo paczki Diamentów
local function karta(p: any, rodzic: Instance, x: number, y: number, w: number, kh: number, U: Uklad, gemy: boolean)
	local k = plytka(rodzic, KARTA, { Name = "Karta_" .. p.id, Position = UDim2.fromOffset(x, y), Size = UDim2.fromOffset(w, kh), ZIndex = 3 }, 34, 0.9)
	if gemy then
		table.insert(kartyDiamentow, k)
	end
	local bok = if U.ikona > 0 then U.ikona else kh - 24
	local ramka = new("ImageLabel", { Name = "IconBox", BackgroundTransparency = 1, Image = S.RamkaIkony[1], ScaleType = Enum.ScaleType.Stretch,
		Position = UDim2.fromOffset(12, (kh - bok) / 2), Size = UDim2.fromOffset(bok, bok), ZIndex = 4 }, k)
	new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = Icons[p.ikona] or "", ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.84, 0.84), ZIndex = 5 }, ramka)
	if p.naklejka then
		naklejka(k, p.naklejka, U.naklejkaW / 2 - 2, 14 + (kh - bok) / 4, U.naklejkaW, U.naklejkaPx, 7)
	end
	local tx = bok + 34
	local szer = w - tx - 18
	Premium.napis(k, p.nazwa, tx, 12, szer, U.nazwaH, U.nazwa, { nazwa = "Name", obrys = 3.5, min = U.opisMin, z = 5 })
	-- Karol 19.12 (zadanie: D-306): bez Diamentów w regionie gracza (atrybut DiamentyZakazane od serwera) — opis bez nich
	local opis = if player:GetAttribute("DiamentyZakazane") == true and type(p.opisBezDiamentow) == "string" then p.opisBezDiamentow else p.opis
	local oy = 12 + U.nazwaH + 2
	Premium.napis(k, opis, tx, oy, szer, kh - oy - U.guzikH - 18, U.opis, { nazwa = "Desc", tresc = true, kolor = Rama.GRANAT, zawin = true,
		pion = Enum.TextYAlignment.Top, min = U.opisMin, z = 5 })
	guzikCeny(k, p, w - U.guzikW - 14, kh - U.guzikH - 12, U.guzikW, U.guzikH, U.cenaPx, nil, 6)
	return k
end

-- karta z szansami jajka (ODDS) nad listą
local zamknijSzanse: (() -> ())? = nil
local function schowajSzanse()
	if zamknijSzanse then
		zamknijSzanse()
	end
end

local lista: ScrollingFrame? = nil
local pasek: Frame? = nil
local ukladTelefonu: boolean? = nil
local yDiamentow = 0 -- gdzie na liście zaczyna się sekcja DIAMONDS („+” przewija do niej)

-- pasek przewijania z makiety: jasny tor i niebieski uchwyt z obrysem. Rysuje go okno, a przeciąga niewidoczny pasek
-- ScrollingFrame leżący dokładnie nad nim (działa mysz, kółko, palec).
local function zbudujPasek(l: ScrollingFrame, grubosc: number)
	local wys = WYS_LISTY
	local tor = new("Frame", { Name = "PasekListy", BackgroundColor3 = Color3.fromRGB(196, 220, 242), BorderSizePixel = 0, AnchorPoint = Vector2.new(1, 0),
		Position = P(W[3] - 6, W[2] + 10), Size = UDim2.fromOffset(grubosc, wys - 20), Active = false, ZIndex = 3 }, panel)
	new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, tor)
	local uchwyt = new("Frame", { Name = "Uchwyt", BackgroundColor3 = Color3.fromRGB(58, 142, 222), BorderSizePixel = 0, Active = false, ZIndex = 4 }, tor)
	new("UICorner", { CornerRadius = UDim.new(0.5, 0) }, uchwyt)
	new("UIStroke", { Color = Color3.fromRGB(20, 14, 28), Thickness = 3 }, uchwyt)
	local function uloz()
		local czesc = math.min(1, wys / math.max(1, l.CanvasSize.Y.Offset)) -- widoczna część listy
		local skok = l.AbsoluteCanvasSize.Y - l.AbsoluteWindowSize.Y -- najdalsze przewinięcie, w pikselach ekranu
		uchwyt.Size = UDim2.fromScale(1, czesc)
		uchwyt.Position = UDim2.fromScale(0, (1 - czesc) * (if skok > 0 then math.clamp(l.CanvasPosition.Y / skok, 0, 1) else 0))
		tor.Visible = czesc < 1
	end
	for _, w in { "CanvasPosition", "CanvasSize", "AbsoluteCanvasSize", "AbsoluteWindowSize" } do
		l:GetPropertyChangedSignal(w):Connect(uloz)
	end
	uloz()
	pasek = tor
end

local function zbudujKarty(wymus: boolean?)
	local tel = CandyOkno.telefon() -- skala okna < 0,45: iPhone 14 0,36, Galaxy A06 0,31; iPad 0,53+ jak komputer
	if tel == ukladTelefonu and not wymus then
		return
	end
	-- przebudowa otwartego okna (cena, region, klasa) zostawia listę tam, gdzie gracz ją przewinął
	local przewiniete = if lista and tel == ukladTelefonu then lista.CanvasPosition else Vector2.zero
	ukladTelefonu = tel
	schowajSzanse()
	if lista then
		lista:Destroy()
	end
	if pasek then
		pasek:Destroy()
	end
	table.clear(kartyDiamentow)
	table.clear(guzikiCen)
	local U = if tel then TELEFON else KOMPUTER
	local l = new("ScrollingFrame", { Name = "Lista", Position = P(W[1], W[2]), Size = UDim2.fromOffset(W[3] - W[1], WYS_LISTY),
		BackgroundTransparency = 1, BorderSizePixel = 0, ScrollingDirection = Enum.ScrollingDirection.Y, ScrollBarThickness = if tel then 24 else 22,
		ScrollBarImageTransparency = 1, CanvasSize = UDim2.fromOffset(0, 0), ZIndex = 3, ElasticBehavior = Enum.ElasticBehavior.WhenScrollable }, panel) :: ScrollingFrame
	lista = l

	local K = { gracz = player, tel = tel, kup = kup, powiedz = powiedz, wSprzedazy = wSprzedazy, guzikCeny = guzikCeny, naklejka = naklejka,
		pokazSzanse = function() end }
	K.pokazSzanse = function()
		schowajSzanse()
		l.ScrollingEnabled = false
		zamknijSzanse = Premium.szanse(panel, P, K, function()
			zamknijSzanse = nil
			l.ScrollingEnabled = true
		end)
	end

	local y = U.start
	-- duże karty; błąd w jednej z nich nie może zabrać graczowi całego sklepu
	for _, nazwa in { "jajko", "set", "demigod" } do
		if nazwa ~= "jajko" or jajkoDozwolone == true then
			local przedtem = #l:GetChildren()
			local ok, h = pcall(Premium[nazwa], l, U.x0, y, U.szer, K)
			if not ok then
				warn("[SklepRobuxClient] karta " .. nazwa .. ": " .. tostring(h))
				for i, c in l:GetChildren() do
					if i > przedtem then
						c:Destroy() -- niedokończona karta
					end
				end
			elseif h > 0 then
				y += h + U.przerwa
			end
		end
	end

	-- Karol 19.12 (zadanie: D-306): tylko pozycje w sprzedaży w Roblox (próby w Studio: PokazWszystko), bez pustych sekcji
	for _, sekcja in ipairs(Dane.Sekcje) do
		local pozycje = {}
		for _, p in ipairs(sekcja.pozycje) do
			if wSprzedazy(p) then
				table.insert(pozycje, p)
			end
		end
		if #pozycje > 0 then
			local gemy = sekcja.id == "Gems"
			local trojki = gemy or sekcja.id == "Potions" -- trzy małe karty w rzędzie (telefon: dwie)
			local sw = szerNapisu(sekcja.tytul, U.sekcjaPx) + U.sekcjaH * 1.4
			local miejsce: { [string]: any } = { Name = "Sekcja_" .. sekcja.id, Position = UDim2.fromOffset(U.x0, y), Size = UDim2.fromOffset(sw, U.sekcjaH), ZIndex = 4 }
			local e: GuiObject
			if sekcja.kolor == "Rozowa" then -- POTIONS: biała pigułka w różu zakładki CODES (bez nowej grafiki)
				miejsce.ImageColor3 = Color3.fromHex("F0569E")
				e = Male.pigulka(l, "Biala", miejsce)
			else
				local pig = S["Sekcja" .. sekcja.kolor] or S.SekcjaNiebieska
				e = plytka(l, pig, miejsce, nil, U.sekcjaH / pig[3])
			end
			Premium.napis(e, sekcja.tytul, 0, 0, sw, U.sekcjaH * 0.94, U.sekcjaPx, { wyr = Enum.TextXAlignment.Center, obrys = 3, z = 5 })
			if gemy then
				yDiamentow = y
			end
			y += U.sekcjaH + 12
			local kol, kh = if trojki then U.kolumnGemow else U.kolumn, if trojki then U.gemH else U.kartaH
			if #pozycje == 1 then
				kol = 1 -- samotna karta (STARTER PACK) na całą szerokość zamiast pustego miejsca obok
			end
			local w = (U.szer - (kol - 1) * U.odst) / kol
			for i, p in ipairs(pozycje) do
				karta(p, l, U.x0 + ((i - 1) % kol) * (w + U.odst), y + ((i - 1) // kol) * (kh + U.odst), w, kh, U, gemy)
			end
			y += math.ceil(#pozycje / kol) * (kh + U.odst) - U.odst + U.przerwa
		end
	end
	l.CanvasSize = UDim2.fromOffset(0, y)
	zbudujPasek(l, if tel then 24 else 16)
	if przewiniete.Y > 0 then
		task.defer(function() -- nowa lista ma swój rozmiar dopiero po ułożeniu
			l.CanvasPosition = przewiniete
		end)
	end

	-- nagłówek: napis handlarza i licznik Diamentów większe na telefonie
	TelNaglowek:przywroc() -- Karol 18.12 (zadanie: sklep Robux na telefonie): najpierw pierwotne wartości, potem układ
	pssst.Size = if tel then UDim2.fromOffset(500, 78) else UDim2.fromOffset(326, 52)
	pssst.SliceScale = (if tel then 78 else 52) / S.Pssst[3]
	local c1 = pssstTekst:FindFirstChildOfClass("UITextSizeConstraint")
	if c1 then
		c1.MaxTextSize = if tel then 44 else 28
	end
	local c2 = liczbaGemow:FindFirstChildOfClass("UITextSizeConstraint")
	if c2 then
		c2.MaxTextSize = if tel then 40 else 32
	end
	-- Karol 18.12 (zadanie: sklep Robux na telefonie): napis handlarza w dwóch liniach (dłuższe odpowiedzi), stałe
	-- napisy, licznik Diamentów i jego „+” oraz X ≥ 32 px ekranu; na komputerze pierwotne wartości wracają
	if tel then
		TelNaglowek.aktywny = true
		TelNaglowek:ustaw(pssst, { Position = P(366, 143), Size = UDim2.fromOffset(510, 92), SliceScale = 92 / S.Pssst[3] })
		TelNaglowek:napis(pssstTekst, 40, PX_MIN, { Size = UDim2.fromOffset(470, 86), TextWrapped = true })
		TelNaglowek:ustaw(licznik, { Position = P(1512, 143), Size = UDim2.fromOffset(330, 97) })
		TelNaglowek:ustaw(gem, { Position = P(1350, 140), Size = UDim2.fromOffset(92, 92 * S.Diament[3] / S.Diament[2]) })
		TelNaglowek:napis(liczbaGemow, 44, PX_MIN, { Size = UDim2.fromOffset(160, 62) })
		TelNaglowek:ustaw(plus, { Size = UDim2.fromOffset(104, 110) })
		TelNaglowek:ustaw(r.zamknijPrzycisk, { Size = UDim2.fromOffset(112, 112) })
	end
end
zbudujKarty()
-- Karol 19.12 (zadanie: D-306): zmiana oferty (produkt zdjęty / wrócił do sprzedaży) albo regionu (opisy bez Diamentów)
-- — otwarte okno przebudowuje się od razu, zamknięte przy następnym otwarciu
przebudujKarty = function()
	if r.otwarte() then
		zbudujKarty(true)
	else
		ukladTelefonu = nil
	end
end
player:GetAttributeChangedSignal("DiamentyZakazane"):Connect(przebudujKarty)
gui:GetAttributeChangedSignal("PokazWszystko"):Connect(przebudujKarty)
player:GetAttributeChangedSignal("Class"):Connect(przebudujKarty) -- zakładka setu klasy gracza idzie pierwsza

plus.Activated:Connect(function()
	for _, k in ipairs(kartyDiamentow) do
		local sc = k:FindFirstChildOfClass("UIScale") or new("UIScale", {}, k)
		sc.Scale = 1.06
		TS:Create(sc, POP, { Scale = 1 }):Play()
	end
	if lista then
		local skala = lista.AbsoluteCanvasSize.Y / math.max(1, lista.CanvasSize.Y.Offset) -- piksele projektu -> piksele ekranu
		TS:Create(lista, TweenInfo.new(0.35, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CanvasPosition = Vector2.new(0, math.max(0, yDiamentow - 10) * skala) }):Play()
	end
	powiedz("DIAMONDS? RIGHT HERE!")
end)

------------------------------------------------------------ CODES (D-312, Paweł 20.12.2026)
-- Miejsce na kody (np. z Discorda) według makiety 47: różowa zakładka CODES pod handlarzem (Paweł 23.12.2026) otwiera kartę z polem
-- na kod i guzikiem REDEEM. Kod sprawdza i nagradza tylko serwer (ReplicatedStorage/Opcje „kod”, src/server/Opcje);
-- odpowiedź w w.tekst. Jedna droga wysyłki (guzik i Enter), bez drugiego żądania, dopóki pierwsze trwa.
do
	local OpcjeDane = require(Shared:WaitForChild("OpcjeDane")) :: any
	local ROZ = Color3.fromHex("F0569E")
	local SR = Vector2.new(0.5, 0.5)
	local function ikonaOpcji(rodzic: Instance, nazwa: string, props: { [string]: any }): ImageLabel
		local c = OpcjeDane.Ikony[nazwa]
		local pr: { [string]: any } = { BackgroundTransparency = 1, Image = OpcjeDane.Arkusz, ImageRectOffset = Vector2.new(c[1], c[2]),
			ImageRectSize = Vector2.new(c[3], c[4]), ScaleType = Enum.ScaleType.Fit }
		for k, v in pairs(props) do
			pr[k] = v
		end
		return new("ImageLabel", pr, rodzic)
	end
	local function staly(t: TextLabel, px: number): TextLabel
		t.TextScaled, t.TextSize = false, px -- pod UIScale okna TextScaled ścinał napisy na telefonie
		return t
	end

	local guzik = Male.pigulka(panel, "Biala", { Name = "CodesButton", AnchorPoint = SR, Position = P(297, 143), Size = UDim2.fromOffset(300, 70),
		ImageColor3 = ROZ, ZIndex = 9 }, "ImageButton")
	local guzikIkona = ikonaOpcji(guzik, "Bilet", { Name = "Icon", AnchorPoint = SR, Position = UDim2.new(0, 52, 0.5, -2), Size = UDim2.fromOffset(64, 64), ZIndex = 11 })
	local guzikNapis = staly(napis(guzik, "CODES", { Name = "Label", AnchorPoint = SR, Position = UDim2.new(0.5, 30, 0.46, 0), Size = UDim2.new(1, -110, 1, -10), ZIndex = 11 }, 40, 3), 40)
	Rama.sprezyna(guzik)
	codesBtn = guzik

	local zaslona = new("TextButton", { Name = "CodesBackdrop", Position = P(W[1] - 26, W[2] - 26), Size = UDim2.fromOffset(W[3] - W[1] + 52, W[4] - W[2] + 52),
		BackgroundColor3 = Color3.new(0, 0, 0), BackgroundTransparency = 0.5, Text = "", AutoButtonColor = false, BorderSizePixel = 0, ZIndex = 20, Visible = false }, panel)
	zaslona:SetAttribute("BezDzwieku", true)
	new("UICorner", { CornerRadius = UDim.new(0, 44) }, zaslona)
	-- karta leży w górnej połowie okna: na telefonie dół ekranu zasłania klawiatura
	local KW, KH = 1040, 340
	local karta = plytka(panel, Kit.Okna.Indeks.Panel, { Name = "CodesCard", AnchorPoint = Vector2.new(0.5, 0), Position = P(960, 300), Size = UDim2.fromOffset(KW, KH),
		Active = true, ZIndex = 21, Visible = false }, 40)
	local etykieta = Male.pigulka(karta, "Biala", { Name = "Label", Position = UDim2.fromOffset(26, -34), Size = UDim2.fromOffset(250, 70), ImageColor3 = ROZ, ZIndex = 23 })
	staly(napis(etykieta, "CODES", { AnchorPoint = SR, Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.new(1, -30, 1, -10), ZIndex = 25 }, 42, 3), 42)
	ikonaOpcji(karta, "Bilet", { Name = "Ticket", AnchorPoint = SR, Position = UDim2.fromOffset(100, 135), Size = UDim2.fromOffset(124, 124), ZIndex = 23 })
	local tloPola = Male.pigulka(karta, "Biala", { Name = "InputBack", Position = UDim2.fromOffset(180, 78), Size = UDim2.fromOffset(500, 114), ZIndex = 22 })
	local pole = new("TextBox", { Name = "Input", Position = UDim2.fromOffset(40, 10), Size = UDim2.new(1, -80, 1, -24), BackgroundTransparency = 1,
		FontFace = Rama.FREDOKA, TextSize = 46, TextColor3 = Rama.GRANAT, PlaceholderText = "Enter code...", PlaceholderColor3 = Color3.fromHex("9BB3CE"),
		Text = "", ClearTextOnFocus = false, TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd, ZIndex = 24 }, tloPola)
	local wykup = plytka(karta, S.Kup, { Name = "Redeem", Position = UDim2.fromOffset(700, 78), Size = UDim2.fromOffset(310, 114), ZIndex = 22 },
		nil, 114 / S.Kup[3], "ImageButton")
	local wykupNapis = staly(napis(wykup, "REDEEM", { AnchorPoint = SR, Position = UDim2.fromScale(0.5, 0.46), Size = UDim2.new(1, -30, 1, -20), ZIndex = 24 }, 46, 4), 46)
	Rama.sprezyna(wykup)
	local wynik = staly(napis(karta, "", { Name = "Result", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 222), Size = UDim2.new(1, -60, 0, 70), ZIndex = 23 }, 44, 4), 44)

	local function pokazKody(widac: boolean)
		zaslona.Visible, karta.Visible = widac, widac
		if widac then
			wynik.Text = ""
			local sc = karta:FindFirstChildOfClass("UIScale") or new("UIScale", {}, karta)
			sc.Scale = 0.9
			TS:Create(sc, POP, { Scale = 1 }):Play()
		else
			pole:ReleaseFocus()
		end
	end
	local function przelaczKody()
		pokazKody(not karta.Visible)
	end
	guzik.Activated:Connect(przelaczKody)
	-- telefon: sama pigułka mieści się w niebieskim pasku okna, a pole dotyku (≥ 32 px ekranu) jest większe i niewidoczne
	local dotyk = new("TextButton", { Name = "Dotyk", AnchorPoint = SR, Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(1, 12, 0, 106),
		BackgroundTransparency = 1, Text = "", AutoButtonColor = false, ZIndex = 12, Visible = false }, guzik)
	dotyk.Activated:Connect(przelaczKody)
	zaslona.Activated:Connect(function()
		pokazKody(false)
	end)
	pole:GetPropertyChangedSignal("Text"):Connect(function()
		local t = string.upper(string.sub((string.gsub(pole.Text, "[%s%c]+", "")), 1, OpcjeDane.KodMaks))
		if t ~= pole.Text then
			pole.Text = t
		end
	end)

	local wTrakcie = false
	local function wyslijKod()
		local t = pole.Text
		if wTrakcie or t == "" then
			return
		end
		wTrakcie = true
		wykupNapis.Text = "..."
		local w: any = nil
		local rf = RS:WaitForChild("Opcje", 5)
		if rf and rf:IsA("RemoteFunction") then
			local ok, odp = pcall(function()
				return (rf :: RemoteFunction):InvokeServer("kod", t)
			end)
			w = if ok and type(odp) == "table" then odp else nil
		end
		wTrakcie = false
		wykupNapis.Text = "REDEEM"
		local dobrze = w ~= nil and w.ok == true
		wynik.Text = if w and type(w.tekst) == "string" then w.tekst else OpcjeDane.Teksty.kod_blad
		-- Karol 2.01.2027 (zadanie: kody z filmów): „Saved! Your reward comes after…” w 44 px wychodziło poza kartę
		wynik.TextSize = math.min(44, math.floor(44 * (KW - 90) / math.max(1, szerNapisu(wynik.Text, 44))))
		wynik.TextColor3 = if dobrze then Color3.fromRGB(92, 214, 84) else Color3.fromRGB(255, 110, 90)
		if dobrze then
			pole.Text = ""
			powiedz("A CODE! NICE ONE!")
		end
	end
	wykup.Activated:Connect(wyslijKod)
	pole.FocusLost:Connect(function(enter)
		if enter then
			wyslijKod()
		end
	end)

	-- Karol 2.01.2027 (zadanie: kody z filmów): nagroda za kod wpisany w poradniku przychodzi sama po jego końcu (także przy
	-- następnym wejściu), a numer miejsca chwilę po kodzie. Pigułka czeka na HUD: wybór klasy i scenki ją by zjadły
	task.spawn(function()
		local e = RS:WaitForChild("OpcjeZdarzenie", 120)
		if not (e and e:IsA("RemoteEvent")) then
			return
		end
		e.OnClientEvent:Connect(function(rodzaj: any, v: any)
			local hud = czekajNa(czekajNa(player, "PlayerGui"), "HUD") :: ScreenGui
			while not hud.Enabled do
				task.wait(0.5)
			end
			if rodzaj == "nagroda" and type(v) == "table" then
				if type(v.rybki) == "number" and v.rybki > 0 then
					Kom.pokaz("CODE REWARD! +" .. Liczby.skrot(v.rybki) .. " FISH", { rodzaj = "ryby", czas = 6, klucz = "kod_ryby" })
				end
				if type(v.diamenty) == "number" and v.diamenty > 0 then
					Kom.pokaz("CODE REWARD! +" .. Liczby.skrot(v.diamenty) .. " DIAMONDS", { rodzaj = "diamenty", czas = 6, klucz = "kod_diamenty" })
				end
			elseif rodzaj == "miejsce" and type(v) == "number" then
				Kom.pokaz("YOU ARE #" .. v .. " OF THE FIRST 100!", { rodzaj = "nagroda", czas = 6, klucz = "kod_miejsce" })
			end
		end)
	end)

	-- telefon: większe napisy; układ wybierany przy otwarciu sklepu (Paweł 24.12: 104 px wysokości wchodziło na ramę okna)
	gui:GetPropertyChangedSignal("Enabled"):Connect(function()
		if not gui.Enabled then
			pokazKody(false)
			schowajSzanse()
			return
		end
		local tel = CandyOkno.telefon()
		guzik.Size = if tel then UDim2.fromOffset(350, 78) else UDim2.fromOffset(300, 70)
		guzik.Position = if tel then P(322, 143) else P(297, 143)
		dotyk.Visible = tel
		guzikIkona.Size = if tel then UDim2.fromOffset(74, 74) else UDim2.fromOffset(64, 64)
		guzikIkona.Position = UDim2.new(0, if tel then 60 else 52, 0.5, -2)
		guzikNapis.TextSize = if tel then 52 else 40
	end)
end

------------------------------------------------------------ otwieranie (przycisk Shop w HUD)
-- Paweł 1.12: „przy wchodzeniu do enchantera nie ma się otwierać sklep za Robuxy”. Pakiet bazaru Karola przy E
-- w budynku woła najpierw ReplicatedStorage.OknoMiejsca(id), a zaraz potem HUDButtonPressed(„Shop”), bo w jego danych
-- mag i zbrojmistrz mają hud = "Shop". Te miejsca mają własne okna, więc „Shop” tuż po nich ignorujemy.
local MIEJSCA_Z_WLASNYM_OKNEM = { sklep_magiczny = true, enchanter = true, zbrojownia = true }
local ostatnieMiejsce = -math.huge
task.spawn(function()
	local okna = RS:WaitForChild("OknoMiejsca", 120)
	if okna and okna:IsA("BindableEvent") then
		okna.Event:Connect(function(id)
			if MIEJSCA_Z_WLASNYM_OKNEM[id] then
				ostatnieMiejsce = os.clock()
			end
		end)
	end
end)

task.spawn(function()
	local e = RS:WaitForChild("HUDButtonPressed", 120)
	if e and e:IsA("BindableEvent") then
		e.Event:Connect(function(name)
			if name == "Shop" and os.clock() - ostatnieMiejsce < 0.5 then
				return
			end
			if name == "Shop" then
				if r.otwarte() then
					r.zamknij()
				else
					odswiezGemy()
					if jajkoDozwolone == nil then
						task.spawn(zapytajOStan)
					end
					zbudujKarty() -- Karol 17.12 (zadanie: napisy na telefonie): układ telefonu / komputera według ekranu przy otwarciu
					r.otworz()
				end
			elseif r.otwarte() then
				r.zamknij() -- inny przycisk HUD otwiera swoje okno
			end
		end)
	end
end)

-- wczytanie grafik okna z góry, żeby nie pojawiało się kawałkami; drugi raz, gdy serwer pozwoli na kartę jajka
local function wczytajGrafiki()
	local obrazy = {}
	for _, d in ipairs(panel:GetDescendants()) do
		if d:IsA("ImageLabel") or d:IsA("ImageButton") then
			table.insert(obrazy, d)
		end
	end
	pcall(function()
		game:GetService("ContentProvider"):PreloadAsync(obrazy)
	end)
end
task.spawn(wczytajGrafiki)
task.spawn(function()
	local t0 = os.clock()
	while jajkoDozwolone == nil and os.clock() - t0 < 120 do
		task.wait(1)
	end
	if jajkoDozwolone and not r.otwarte() then
		zbudujKarty()
		wczytajGrafiki()
	end
end)
