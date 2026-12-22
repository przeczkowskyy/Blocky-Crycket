--!strict
--[[
	SklepRobuxClient — okno sklepu za Robuxy w stylu Candy Sky według przyjętej makiety 11 (D-260, Paweł 8.12):
	BUNDLES, GAME PASSES i DIAMONDS na jednym ekranie, karty z ikoną, opisem i zielonym guzikiem ceny, naklejki,
	licznik Diamentów z „+”, zakapturzony handlarz zagląda zza górnej krawędzi okna nad „PSSST... WANNA BUY?”.

	- Okno buduje ten skrypt z części wygenerowanych według makiety (Shared.CandyKit.Okna, rama: CandyRama);
	  ScreenGui „SklepRobux” z src/gui/SklepRobux.model.json jest pustą powłoką.
	- Oferta: Shared.SklepRobuxDane — prawdziwe Game Passy i Developer Products (Karol 18.12.2026: „tak aby faktycznie
	  już można było w nim kupić”). Guzik ceny prosi serwer o zakup podając tylko `id` pozycji
	  (ReplicatedStorage/SklepRobuxZdalna, src/server/SklepRobux) — okno zakupu Roblox otwiera serwer, Diamenty i karnety
	  przyznaje tylko serwer; handlarz odpowiada napisem (dziękuje po zakupie: SklepRobuxZdarzenie „przyznano”).
	  Cena na guziku z Roblox (GetProductInfoAsync — ceny regionalne), zapas: `cena` z danych. Kupiony karnet: „OWNED”.
	- Otwieranie: przycisk „Shop” w HUD (ReplicatedStorage.HUDButtonPressed). Zamykanie: X, tło, Esc, znów „Shop”.
	- Paweł 20.12 (D-312): guzik CODES na dolnej ramie okna i karta z polem na kod (serwer: src/server/Opcje, lista
	  kodów na razie pusta).
	- Karol 19.12 (zadanie: D-306): sekcja BUNDLES (STARTER PACK, 2X EXP 30 MIN), karnety VIP i 2X EXP; pozycje zdjęte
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

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("SklepRobux") :: ScreenGui
local S = Kit.Okna.Sklep
local new, napis, tresc, plytka = Rama.new, Rama.napis, Rama.tresc, Rama.plytka
local ZOLTY = Color3.fromHex("FFD24A")
local POP = TweenInfo.new(0.3, Enum.EasingStyle.Back, Enum.EasingDirection.Out)

local r = Rama.zbuduj(gui, { tytul = "SHOP" })
local panel, P = r.panel, r.P

------------------------------------------------------------ nagłówek: handlarz, „PSSST...”, licznik Diamentów
-- handlarz stoi ZA płytą okna (ZIndex 0): spod górnej krawędzi wystaje tylko kaptur ze ślepiami
local hw = 176
local handlarz = new("ImageLabel", { Name = "Handlarz", BackgroundTransparency = 1, Image = S.Handlarz[1], AnchorPoint = Vector2.new(0.5, 1),
	Position = P(292, 112), Size = UDim2.fromOffset(hw, hw * S.Handlarz[3] / S.Handlarz[2]), ZIndex = 0 }, panel)
local pssst = plytka(panel, S.Pssst, { Name = "Pssst", AnchorPoint = Vector2.new(0.5, 0.5), Position = P(297, 143),
	Size = UDim2.fromOffset(326, 52), ZIndex = 6 }, nil, 52 / S.Pssst[3])
local pssstTekst = napis(pssst, "PSSST... WANNA BUY?", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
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
	local sc = pssst:FindFirstChildOfClass("UIScale") or new("UIScale", {}, pssst)
	sc.Scale = 0.85
	TS:Create(sc, POP, { Scale = 1 }):Play()
	local hs = handlarz:FindFirstChildOfClass("UIScale") or new("UIScale", {}, handlarz)
	hs.Scale = 1.12
	TS:Create(hs, POP, { Scale = 1 }):Play()
	task.delay(2.4, function()
		if moj == napisId then
			pssstTekst.Text = "PSSST... WANNA BUY?"
		end
	end)
end

-- Karol 18.12 (zadanie: sklep Robux — prawdziwe zakupy): odpowiedzi handlarza na prośbę o zakup i po zakupie
local ODMOWY = {
	masz_juz = "YOU ALREADY HAVE IT!",
	region = "SORRY... DIAMONDS ARE NOT SOLD IN YOUR REGION",
	profil = "WAIT A MOMENT... YOUR BAG IS STILL LOADING",
	za_szybko = "EASY, EASY... ONE AT A TIME!",
}
local zakupZdalna: RemoteFunction? = nil
local function kup(pozycja: any)
	if pozycja.rodzaj == "pass" and pozycja.atrybut and player:GetAttribute(pozycja.atrybut) == true then
		powiedz(ODMOWY.masz_juz)
		return
	end
	if not zakupZdalna then
		local z = RS:FindFirstChild("SklepRobuxZdalna")
		zakupZdalna = if z and z:IsA("RemoteFunction") then z else nil
	end
	if not zakupZdalna then
		powiedz("THE SHOP IS OPENING... TRY AGAIN!")
		return
	end
	powiedz(if pozycja.rodzaj == "pass" then "GOOD CHOICE..." else "SHINY, ISN'T IT?")
	task.spawn(function()
		local ok, w = pcall((zakupZdalna :: RemoteFunction).InvokeServer, zakupZdalna :: RemoteFunction, "kup", pozycja.id)
		if not ok or type(w) ~= "table" then
			powiedz("HMM... TRY AGAIN IN A MOMENT")
		elseif w.ok ~= true then
			powiedz(ODMOWY[w.powod] or "HMM... TRY AGAIN IN A MOMENT")
		end
	end)
end

------------------------------------------------------------ HUD: plakietka boostu 2X EXP i krótkie komunikaty (D-306)
-- Karol 19.12 (zadanie: D-306 — 2X EXP 30 MIN): nad paskiem doświadczenia (HUD/XPPanel — skaluje się razem z nim,
-- na telefonie też) plakietka „2X EXP mm:ss”, póki trwa boost (atrybut gracza BoostXPDo = koniec w czasie serwera,
-- workspace:GetServerTimeNow()); nad nią przez kilka sekund komunikat (STARTER PACK, VIP, boost). Napisy ≥ 12 px
-- (UITextSizeConstraint.MinTextSize). Czas liczy serwer — plakietka tylko go pokazuje.
local ATR_BOOST: string = Dane.BOOST_ATRYBUT or "BoostXPDo"
local MIN_PX_HUD = 12
local plakietka: Frame? = nil
local plakietkaTekst: TextLabel? = nil
local komunikatHud: TextLabel? = nil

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

local function zbudujHud(): boolean
	if plakietka and plakietka.Parent and komunikatHud and komunikatHud.Parent then
		return true
	end
	local hud = player:WaitForChild("PlayerGui"):FindFirstChild("HUD")
	local xp = hud and hud:FindFirstChild("XPPanel")
	if not xp or not xp:IsA("GuiObject") then
		return false
	end
	local f = new("Frame", { Name = "BoostXP", AnchorPoint = Vector2.new(1, 1), Position = UDim2.new(0.98, 0, 0, -4),
		Size = UDim2.fromScale(0.36, 0.8), BackgroundColor3 = Color3.fromHex("8A3FD1"), BorderSizePixel = 0, Visible = false,
		ZIndex = 8 }, xp)
	new("UISizeConstraint", { MinSize = Vector2.new(96, 24) }, f)
	new("UICorner", { CornerRadius = UDim.new(0.35, 0) }, f)
	new("UIStroke", { Color = Rama.GRANAT, Thickness = 2, ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, f)
	new("UIGradient", { Color = ColorSequence.new(Color3.fromHex("B66BFF"), Color3.fromHex("7A2FC4")), Rotation = 90 }, f)
	new("ImageLabel", { Name = "Ikona", BackgroundTransparency = 1, Image = Icons.ShopIconExp30 or "", ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, -6, 0.5, 0), Size = UDim2.fromScale(1.3, 1.3), SizeConstraint = Enum.SizeConstraint.RelativeYY,
		ZIndex = 9 }, f)
	plakietkaTekst = napisHud(f, "Czas", { AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -6, 0.5, 0),
		Size = UDim2.new(0.68, 0, 0.78, 0), TextXAlignment = Enum.TextXAlignment.Right, Text = "2X EXP", ZIndex = 9 })
	komunikatHud = napisHud(xp, "KomunikatSklepu", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.new(0.5, 0, -0.85, -10),
		Size = UDim2.new(1.1, 0, 0.9, 0), TextColor3 = ZOLTY, Visible = false, ZIndex = 8, Text = "" })
	plakietka = f
	return true
end

local function odswiezPlakietke()
	if not zbudujHud() or not plakietka or not plakietkaTekst then
		return
	end
	local d = player:GetAttribute(ATR_BOOST)
	local reszta = if type(d) == "number" then d - workspace:GetServerTimeNow() else 0
	if reszta <= 0 then
		plakietka.Visible = false
		return
	end
	local s = math.ceil(reszta)
	local h, m, sek = s // 3600, (s % 3600) // 60, s % 60
	plakietkaTekst.Text = "2X EXP " .. (if h > 0 then string.format("%d:%02d:%02d", h, m, sek) else string.format("%d:%02d", m, sek))
	plakietka.Visible = true
end
task.spawn(function()
	while true do
		local ok, blad = pcall(odswiezPlakietke)
		if not ok then
			warn("[SklepRobuxClient] plakietka boostu: " .. tostring(blad))
			task.wait(5)
		end
		task.wait(0.5)
	end
end)

local komunikatId = 0
local function komunikat(s: string)
	if r.otwarte() then
		powiedz(s)
	end
	if not zbudujHud() or not komunikatHud then
		return
	end
	komunikatId += 1
	local moj = komunikatId
	local k = komunikatHud :: TextLabel
	k.Text = s
	k.Visible = true
	task.delay(5, function()
		if moj == komunikatId then
			k.Visible = false
		end
	end)
end

-- cena z Roblox (ceny regionalne) i stan kupionego karnetu na guzikach kart
local MS = game:GetService("MarketplaceService")
local cenyRoblox: { [string]: number } = {}
-- Karol 19.12 (zadanie: D-306): produkt zdjęty ze sprzedaży w Roblox (IsForSale = false) nie pokazuje się w oknie —
-- nowe produkty czekają poza sprzedażą, aż kod trafi do wydanej gry. Próby w Studio: atrybut ScreenGui
-- PokazWszystko = true pokazuje i takie.
local niedostepne: { [string]: boolean } = {}
local przebudujKarty: () -> () = function() end
local guzikiCen: { [string]: { cena: TextLabel, robux: ImageLabel, p: any } } = {}
local function odswiezGuzik(id: string)
	local g = guzikiCen[id]
	if not g or not g.cena.Parent then
		return
	end
	local p = g.p
	local ma = p.rodzaj == "pass" and p.atrybut and player:GetAttribute(p.atrybut) == true
	g.robux.Visible = not ma
	g.cena.Text = if ma then "OWNED" else Liczby.skrot(cenyRoblox[id] or p.cena)
end
task.spawn(function()
	for _, s in ipairs(Dane.Sekcje) do
		for _, p in ipairs(s.pozycje) do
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
	end
end)
for _, s in ipairs(Dane.Sekcje) do
	for _, p in ipairs(s.pozycje) do
		if p.atrybut then
			player:GetAttributeChangedSignal(p.atrybut):Connect(function()
				odswiezGuzik(p.id)
			end)
		end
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
				local czesci = {}
				if type(id) == "string" then
					table.insert(czesci, string.upper(id))
				end
				if type(ile) == "number" then
					table.insert(czesci, "+" .. Liczby.skrot(ile) .. " DIAMONDS")
				end
				if #czesci > 0 then
					komunikat("STARTER PACK: " .. table.concat(czesci, " & "))
				end
				pokazBronStartera()
				return
			elseif rodzaj == "starter_pelno" then
				komunikat("STARTER PACK: FREE A SLOT IN YOUR BAG FOR YOUR RARE WEAPON")
				return
			elseif rodzaj == "vip_dzienne" then
				if type(id) == "number" then
					komunikat("VIP: +" .. Liczby.skrot(id) .. " DIAMONDS TODAY")
				end
				return
			elseif rodzaj ~= "przyznano" then
				return
			end
			local p = Dane.pozycja(id)
			if p and type(p.boostS) == "number" then
				komunikat("THANK YOU! +" .. tostring(math.floor((tonumber(ile) or p.boostS) / 60)) .. " MIN OF 2X EXP")
			elseif p and p.rodzaj == "produkt" and type(ile) == "number" then
				powiedz("THANK YOU! +" .. Liczby.skrot(ile) .. " DIAMONDS")
			elseif p then
				powiedz("THANK YOU! " .. p.nazwa .. " IS YOURS")
			end
			if p then
				odswiezGuzik(p.id)
			end
		end)
	end
end)

------------------------------------------------------------ sekcje i karty (piksele makiety, pole okna Kit.Okna.Wnetrze)
-- Karol 17.12 (zadanie: napisy w oknach na telefonie co najmniej ok. 11 px — pytanie 246, wariant a): okno jest
-- w pikselach ekranu 1920 × 1080 i na telefonie maleje w całości (Samsung A06 705 × 338: skala 0,31), więc opisy kart
-- miały 6–8 px. Na małym ekranie (CandyOkno.telefon()) karty idą po DWIE w rzędzie na przewijanej liście,
-- z większymi napisami (opis 38 px projektu ≈ 12 px na A06, cena ≈ 13 px, naklejka ≈ 10 px). Komputer i tablet bez zmian.
-- Układ wybiera się przy otwarciu okna (ekran może się zmienić po starcie, np. symulator w Studio).
local W = r.W
local X0, X1 = W[1] + 14, W[3] - 14
local SZER_ETYKIETY = { Bundles = 178, Passes = 226, Gems = 196 }
local KARTA_H, ODST = 172, 16
local KARTA = S.Karta
local kartyDiamentow: { GuiObject } = {}
-- rozmiary układu telefonu (piksele projektu; × ok. 0,33 = punkty na A06)
-- Karol 18.12 (zadanie: sklep Robux na telefonie): guzik ceny 104 px wysokości (≥ 32 px ekranu, wcześniej 74 → 24 px),
-- karta wyższa (opis w trzech liniach nad guzikiem), napisy stałym rozmiarem ≥ 36 px projektu (≥ 11 px ekranu) zamiast
-- TextScaled, który pod skalą okna ścinał je poniżej 11 px; pigułki sekcji, naklejki i nagłówek tak samo
-- Karol 19.12 (zadanie: D-306 — okno na telefonie, pomiar --min-napis 12): opis i naklejka 40 px projektu (≈ 12,6 px
-- na A06, było 36 ≈ 11 px), opis do czterech linii (opisH 168), karta wyższa (360), żeby opis nie wchodził pod guzik
local TEL = { kartaH = 360, kolumn = 2, odst = 20, ikona = 212, nazwa = 48, nazwaH = 56, opis = 40, opisY = 74, opisH = 168,
	guzikW = 240, guzikH = 104, naklejkaW = 250, naklejkaPx = 40, sekcjaH = 64, sekcjaPx = 40, sekcjaMnoz = 1.5 }
local PX_MIN = OknoTelefon.PX_MIN
local TelNaglowek = OknoTelefon.nowy() -- nagłówek okna na telefonie (przywracany na komputerze)

local function karta(p: any, rodzic: Instance, pozycja: UDim2, w: number, waska: boolean, sekcjaId: string, tel: boolean,
	khKomputer: number?)
	-- Karol 18.12 (zadanie: sklep Robux — prawdziwe zakupy): mniej sekcji = wyższe karty na komputerze (khKomputer)
	local kh = if tel then TEL.kartaH else (khKomputer or KARTA_H)
	local k = plytka(rodzic, KARTA, { Name = "Karta_" .. p.id, Position = pozycja, Size = UDim2.fromOffset(w, kh), ZIndex = 3 }, 34, 0.8)
	if sekcjaId == "Gems" then
		table.insert(kartyDiamentow, k)
	end
	-- Paweł 22.12 (błędy UI): na wąskiej karcie (GAME PASSES) opis miał ok. 60 px wysokości i TextScaled ścinał go do
	-- 8 px ekranu; guzik ceny stoi teraz pod mniejszą ikoną, a opis ma całą prawą stronę karty
	local bok = if tel then TEL.ikona elseif waska then kh - 16 - 52 else KARTA_H - 16
	local KOL_WASKA = 138
	local ramka = new("ImageLabel", { Name = "IconBox", BackgroundTransparency = 1, Image = S.RamkaIkony[1], ScaleType = Enum.ScaleType.Stretch,
		Position = UDim2.fromOffset(if tel then 14 elseif waska then 8 + (KOL_WASKA - bok) / 2 else 8, if tel then (kh - bok) / 2 else 8), Size = UDim2.fromOffset(bok, bok), ZIndex = 4 }, k)
	new("ImageLabel", { Name = "Icon", BackgroundTransparency = 1, Image = Icons[p.ikona] or "", ScaleType = Enum.ScaleType.Fit,
		AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.84, 0.84), ZIndex = 5 }, ramka)
	if p.naklejka then
		local nw = if tel then TEL.naklejkaW else 122
		local n = new("ImageLabel", { Name = "Sticker", BackgroundTransparency = 1, Image = S.Naklejka[1], ScaleType = Enum.ScaleType.Fit,
			Position = UDim2.fromOffset(if tel then -16 else -8, if tel then -22 else -12), Size = UDim2.fromOffset(nw, nw * S.Naklejka[3] / S.Naklejka[2]),
			ZIndex = 6 }, k)
		local nl = napis(n, p.naklejka, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.47), Size = UDim2.fromScale(if tel then 0.86 else 0.8, 0.46),
			Rotation = -9, ZIndex = 7 }, if tel then TEL.naklejkaPx else 20, 2)
		if tel then
			nl.TextScaled, nl.TextSize = false, TEL.naklejkaPx -- Karol 18.12 (zadanie: sklep Robux na telefonie)
		end
	end
	local tx = if waska and not tel then KOL_WASKA + 20 else bok + (if tel then 38 else 26)
	napis(k, p.nazwa, { Name = "Name", Position = UDim2.fromOffset(tx, if tel then 14 else 12),
		Size = UDim2.new(1, -tx - 12, 0, if tel then TEL.nazwaH elseif waska then 36 else 44),
		TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 5 }, if tel then TEL.nazwa elseif waska then 34 else 42, 3)
	-- Karol 19.12 (zadanie: D-306): bez Diamentów w regionie gracza (atrybut DiamentyZakazane od serwera) — opis bez nich
	local tekstOpisu = if player:GetAttribute("DiamentyZakazane") == true and type(p.opisBezDiamentow) == "string"
		then p.opisBezDiamentow else p.opis
	local opis = tresc(k, tekstOpisu, { Name = "Desc", Position = UDim2.fromOffset(tx, if tel then TEL.opisY elseif waska then 50 else 60),
		Size = UDim2.new(1, -tx - 14, 0, if tel then TEL.opisH elseif waska then kh - 50 - 10 else math.max(46, kh - 60 - 60 - 24)),
		TextXAlignment = Enum.TextXAlignment.Left,
		TextYAlignment = Enum.TextYAlignment.Top, TextWrapped = true, ZIndex = 5 }, if tel then TEL.opis elseif waska then 21 else 25)
	opis.TextScaled = true
	if tel then
		-- Karol 18.12 (zadanie: sklep Robux na telefonie): stały rozmiar nazwy i opisu (zmniejszany najwyżej do PX_MIN)
		local nazwaL = k:FindFirstChild("Name") :: TextLabel
		local szerTekstu = w - tx - 14
		for _, l in ipairs({ { nazwaL, TEL.nazwa, TEL.nazwaH }, { opis, TEL.opis, TEL.opisH } }) do
			local t: TextLabel, px: number, h: number = l[1], l[2], l[3]
			t.TextScaled = false
			local f = if t == opis then Enum.Font.FredokaOne else Enum.Font.LuckiestGuy
			local r = px
			while r > PX_MIN do
				local v = game:GetService("TextService"):GetTextSize(t.Text, r, f, Vector2.new(if t.TextWrapped then szerTekstu * 0.95 else 1e5, 1e5))
				if v.X <= szerTekstu * 0.95 and v.Y <= h + 2 then
					break
				end
				r -= 1
			end
			t.TextSize = r
		end
	else
		-- stały rozmiar zamiast TextScaled (pod skalą okna każdy opis malał inaczej)
		opis.TextScaled = false
		local px = if waska or sekcjaId == "Gems" then 20 else 22
		while px > 15 do
			local v = game:GetService("TextService"):GetTextSize(opis.Text, px, Enum.Font.FredokaOne, Vector2.new((w - tx - 14) * 0.96, 1e5))
			if v.Y <= opis.Size.Y.Offset then
				break
			end
			px -= 1
		end
		opis.TextSize = px
	end
	local podIkona = waska and not tel
	local gw, gh = if tel then TEL.guzikW elseif waska then KOL_WASKA else 210, if tel then TEL.guzikH elseif waska then 46 else 60
	local guzik = plytka(k, S.Kup, { Name = "Buy", AnchorPoint = if podIkona then Vector2.new(0, 1) else Vector2.new(1, 1),
		Position = if podIkona then UDim2.new(0, 8, 1, -8) else UDim2.new(1, -12, 1, -12),
		Size = UDim2.fromOffset(gw, gh), ZIndex = 6 }, nil, gh / S.Kup[3], "ImageButton")
	local cena = Instance.new("Frame")
	cena.BackgroundTransparency = 1
	cena.AnchorPoint = Vector2.new(0.5, 0.5)
	cena.Position = UDim2.fromScale(0.5, 0.47)
	cena.Size = UDim2.fromScale(0.9, 0.66)
	cena.ZIndex = 7
	new("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center,
		VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 6), SortOrder = Enum.SortOrder.LayoutOrder }, cena)
	local robux = new("ImageLabel", { Name = "Robux", BackgroundTransparency = 1, Image = S.Robux[1], ScaleType = Enum.ScaleType.Fit,
		LayoutOrder = 1, Size = UDim2.fromOffset(gh * 0.5, gh * 0.5), ZIndex = 7 }, cena)
	local t = napis(cena, tostring(p.cena), { Name = "Price", LayoutOrder = 2, Size = UDim2.fromOffset(gw * 0.5, gh * 0.62),
		TextXAlignment = Enum.TextXAlignment.Left, AutomaticSize = Enum.AutomaticSize.X, ZIndex = 7 }, gh * 0.6, 3)
	t.TextScaled = false
	t.TextSize = math.floor(gh * 0.56)
	t.Size = UDim2.fromOffset(0, gh * 0.62)
	cena.Parent = guzik
	guzikiCen[p.id] = { cena = t, robux = robux, p = p }
	odswiezGuzik(p.id)
	Rama.sprezyna(guzik)
	guzik.Activated:Connect(function()
		kup(p)
	end)
	return k
end

-- elementy listy (karty i pigułki sekcji) — przy zmianie układu niszczone i budowane od nowa
local elementyListy: { Instance } = {}
local ukladTelefonu: boolean? = nil
local lista: ScrollingFrame? = nil
local yDiamentow = 0 -- telefon: gdzie na liście zaczyna się sekcja DIAMONDS („+” przewija do niej)

local function zbudujKarty(wymus: boolean?)
	local tel = CandyOkno.telefon() -- skala okna < 0,45: iPhone 14 0,36, Galaxy A06 0,31; iPad 0,53+ bez zmian
	if tel == ukladTelefonu and not wymus then
		return
	end
	ukladTelefonu = tel
	for _, e in ipairs(elementyListy) do
		e:Destroy()
	end
	table.clear(elementyListy)
	table.clear(kartyDiamentow)
	lista = nil
	local rodzic: Instance = panel
	local x0, x1 = X0, X1
	local function poz(x: number, y: number): UDim2
		return P(x, y)
	end
	local y = W[2] + 10
	-- Karol 19.12 (zadanie: D-306): tylko pozycje w sprzedaży w Roblox (próby w Studio: PokazWszystko), bez pustych sekcji
	local wszystko = gui:GetAttribute("PokazWszystko") == true
	local sekcje = {}
	for _, s in ipairs(Dane.Sekcje) do
		local pozycje = {}
		for _, p in ipairs(s.pozycje) do
			if wszystko or not niedostepne[p.id] then
				table.insert(pozycje, p)
			end
		end
		if #pozycje > 0 then
			table.insert(sekcje, { id = s.id, tytul = s.tytul, kolor = s.kolor, pozycje = pozycje })
		end
	end
	-- Karol 18.12 (zadanie: sklep Robux — prawdziwe zakupy): na komputerze karty wypełniają okno (dziś 2 sekcje po
	-- jednym rzędzie), cała oferta wyśrodkowana w pionie
	local nSek = #sekcje
	local khKomputer = math.clamp(math.floor((W[4] - W[2] - 20 - nSek * 58 + 12) / math.max(nSek, 1)), KARTA_H, 250)
	if not tel then
		local razem = nSek * (46 + khKomputer + 12) - 12
		y = W[2] + math.max(10, math.floor((W[4] - W[2] - razem) / 2))
	end
	if tel then
		local l = new("ScrollingFrame", { Name = "Lista", Position = P(W[1], W[2]), Size = UDim2.fromOffset(W[3] - W[1], W[4] - W[2]),
			BackgroundTransparency = 1, BorderSizePixel = 0, ScrollingDirection = Enum.ScrollingDirection.Y, ScrollBarThickness = 22,
			ScrollBarImageColor3 = Rama.GRANAT, CanvasSize = UDim2.fromOffset(0, 0), ZIndex = 3, ElasticBehavior = Enum.ElasticBehavior.Always }, panel)
		table.insert(elementyListy, l)
		lista = l
		rodzic = l
		x0, x1 = 22, (W[3] - W[1]) - 34 -- miejsce na pasek przewijania
		poz = function(x: number, yy: number): UDim2
			return UDim2.fromOffset(x, yy)
		end
		y = 18
	end
	for _, sekcja in ipairs(sekcje) do
		local sw = (SZER_ETYKIETY[sekcja.id] or 200) * (if tel then TEL.sekcjaMnoz else 1)
		local sh = if tel then TEL.sekcjaH else 40
		local pig = S["Sekcja" .. sekcja.kolor] or S.SekcjaNiebieska
		local e = plytka(rodzic, pig, { Name = "Sekcja_" .. sekcja.id, Position = poz(x0, y), Size = UDim2.fromOffset(sw, sh), ZIndex = 4 },
			nil, sh / pig[3])
		table.insert(elementyListy, e)
		local st = napis(e, sekcja.tytul, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.84, 0.66),
			ZIndex = 5 }, if tel then TEL.sekcjaPx else 26, 2.5)
		if tel then
			-- Karol 18.12 (zadanie: sklep Robux na telefonie): stały rozmiar (TextScaled ścinał „BUNDLES” do ok. 10 px)
			st.TextScaled, st.TextSize, st.Size = false, TEL.sekcjaPx, UDim2.new(0.9, 0, 0, sh - 8)
		end
		if sekcja.id == "Gems" then
			yDiamentow = y
		end
		y += sh + 6
		local n = #sekcja.pozycje
		local kol = if tel then TEL.kolumn else n
		local odst = if tel then TEL.odst else ODST
		local kh = if tel then TEL.kartaH else khKomputer
		local w = (x1 - x0 - (kol - 1) * odst) / kol
		for i, p in ipairs(sekcja.pozycje) do
			local c, rz = (i - 1) % kol, (i - 1) // kol
			local k = karta(p, rodzic, poz(x0 + c * (w + odst), y + rz * (kh + odst)), w, not tel and n >= 4, sekcja.id, tel,
				khKomputer)
			if not tel then
				table.insert(elementyListy, k) -- na telefonie karty giną razem z listą
			end
		end
		y += math.ceil(n / kol) * (kh + odst) - odst + (if tel then 22 else 12)
	end
	if lista then
		(lista :: ScrollingFrame).CanvasSize = UDim2.fromOffset(0, y + 10)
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

plus.Activated:Connect(function()
	for _, k in ipairs(kartyDiamentow) do
		local sc = k:FindFirstChildOfClass("UIScale") or new("UIScale", {}, k)
		sc.Scale = 1.06
		TS:Create(sc, POP, { Scale = 1 }):Play()
	end
	if lista then
		(lista :: ScrollingFrame).CanvasPosition = Vector2.new(0, math.max(0, yDiamentow - 10)) -- telefon: przewiń do DIAMONDS
	end
	powiedz("DIAMONDS? RIGHT HERE!")
end)

------------------------------------------------------------ CODES (D-312, Paweł 20.12.2026)
-- Miejsce na kody (np. z Discorda) według makiety 47: różowy guzik CODES na dolnej ramie okna otwiera kartę z polem
-- na kod i guzikiem REDEEM. Kod sprawdza i nagradza tylko serwer (ReplicatedStorage/Opcje „kod”, src/server/Opcje);
-- lista kodów jest dziś pusta, więc każdy kod kończy się napisem „Invalid code”. Jedna droga wysyłki (guzik i Enter),
-- bez drugiego żądania, dopóki pierwsze trwa.
do
	local OpcjeDane = require(Shared:WaitForChild("OpcjeDane")) :: any
	local Male = require(script.Parent:WaitForChild("CandyMale")) :: any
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

	local guzik = Male.pigulka(panel, "Biala", { Name = "CodesButton", AnchorPoint = SR, Position = P(1500, 987), Size = UDim2.fromOffset(300, 70),
		ImageColor3 = ROZ, ZIndex = 9 }, "ImageButton")
	local guzikIkona = ikonaOpcji(guzik, "Bilet", { Name = "Icon", AnchorPoint = SR, Position = UDim2.new(0, 52, 0.5, -2), Size = UDim2.fromOffset(64, 64), ZIndex = 11 })
	local guzikNapis = staly(napis(guzik, "CODES", { Name = "Label", AnchorPoint = SR, Position = UDim2.new(0.5, 30, 0.46, 0), Size = UDim2.new(1, -110, 1, -10), ZIndex = 11 }, 40, 3), 40)
	Rama.sprezyna(guzik)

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
	guzik.Activated:Connect(function()
		pokazKody(not karta.Visible)
	end)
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

	-- telefon: guzik co najmniej ok. 32 px ekranu wysokości; układ wybierany przy otwarciu sklepu
	gui:GetPropertyChangedSignal("Enabled"):Connect(function()
		if not gui.Enabled then
			pokazKody(false)
			return
		end
		local tel = CandyOkno.telefon()
		guzik.Size = if tel then UDim2.fromOffset(400, 104) else UDim2.fromOffset(300, 70)
		guzik.Position = if tel then P(1440, 975) else P(1500, 987)
		guzikIkona.Size = if tel then UDim2.fromOffset(92, 92) else UDim2.fromOffset(64, 64)
		guzikIkona.Position = UDim2.new(0, if tel then 70 else 52, 0.5, -2)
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
					zbudujKarty() -- Karol 17.12 (zadanie: napisy na telefonie): układ telefonu / komputera według ekranu przy otwarciu
					r.otworz()
				end
			elseif r.otwarte() then
				r.zamknij() -- inny przycisk HUD otwiera swoje okno
			end
		end)
	end
end)

-- wczytanie grafik okna z góry, żeby nie pojawiało się kawałkami
task.spawn(function()
	local lista = {}
	for _, d in ipairs(panel:GetDescendants()) do
		if d:IsA("ImageLabel") or d:IsA("ImageButton") then
			table.insert(lista, d)
		end
	end
	pcall(function()
		game:GetService("ContentProvider"):PreloadAsync(lista)
	end)
end)
