--!strict
--[[
	OknoPetowClient — okno petów w stylu Candy Sky (D-249, D-259; makieta assets/makiety/candy-sky/10_okno_petow.jpg).
	GUI: src/gui/OknoPetow.model.json (tools/okno_petow_candy_build_gui.py). Poprzednia wersja (25–26.11): historia gita.

	Otwieranie: przycisk „Pets” w HUD (ReplicatedStorage.HUDButtonPressed). Zamykanie: X, tło, Esc albo znów „Pets”.
	Góra: pojemność plecaka petów z „+” (więcej miejsc daje Pet Bag w drzewku, D-203) i licznik założonych.
	Pas EQUIPPED: 4 sloty (otwarte według serwera, reszta z kłódką) i premia drużyny. Plecak 6 × 3: jeden kafelek na
	gatunek (ikona 2D, licznik kopii, znaczek założenia, Rybki na sekundę w zagrodzie). Klik w kafelek WYBIERA peta —
	karta po prawej pokazuje szczegóły i ma guziki EQUIP / UNEQUIP oraz SELL (jedna kopia, drugi klik potwierdza).
	Dół: EQUIP BEST, UNEQUIP ALL, SELL PETS — tryb sprzedaży wielu naraz (klik zaznacza nadmiar kopii; pet założony
	i pet w zagrodzie zostawiają jedną kopię), wtedy guziki to „SELL N FOR X” (pierwszy klik pyta), CLEAR, CANCEL.

	Karol 16.12 wieczór (D-292, agent Karola na zlecenie Karola): „Pety zamiast przycisku EQUIP mają się dać
	przeciągać tak samo jak bronie” — peta zakłada się przeciągnięciem z plecaka na miejsce EQUIPPED (albo dwuklikiem /
	dwoma szybkimi dotknięciami, jak w ekwipunku), zdejmuje przeciągnięciem z miejsca poza pas (albo dwuklikiem na
	miejscu); klik nadal wybiera peta na kartę. Zwolniony guzik pod kartą to MERGE z ceną w Rybkach (moduł
	GwiazdkiPetow). Pet ze slotu 2 daje już swoją premię (serwer), więc premia drużyny pokazuje obu.

	Dane i polecenia: ReplicatedStorage.OknoPetow (src/server/OknoPetow.server.luau; serwer petów Karola).
	Ikony: Shared.IkonyPetow, ramki i kolory rzadkości: Shared.CandyKit, liczby: Shared.Liczby (D-252).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TS = game:GetService("TweenService")
local UIS = game:GetService("UserInputService")
local GuiService = game:GetService("GuiService")

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("OknoPetow") :: ScreenGui
local panel = gui:WaitForChild("Panel") :: Frame
local F = RS:WaitForChild("OknoPetow") :: RemoteFunction
local Shared = RS:WaitForChild("Shared")
local Kit = require(Shared:WaitForChild("CandyKit")) :: any
local IkonyPetow = require(Shared:WaitForChild("IkonyPetow")) :: any
local Liczby = require(Shared:WaitForChild("Liczby")) :: any
local CandyOkno = require(Shared:WaitForChild("CandyOkno")) :: any
-- D-286 (agent Karola 16.12.2026, w porozumieniu): gwiazdki łączenia i przycisk MERGE — osobny moduł obok tego pliku
-- (pcall: błąd modułu gwiazdek nie może zatrzymać okna — wtedy okno działa jak dotąd, bez MERGE)
local okG, Gwiazdki = pcall(require, script.Parent:WaitForChild("GwiazdkiPetow"))
if not okG or type(Gwiazdki) ~= "table" then
	warn("[OknoPetow] GwiazdkiPetow: " .. tostring(Gwiazdki))
	Gwiazdki = { kafel = function() end, karta = function() end, prosba = function() end, kliknij = function() end,
		gotowy = function() end }
end

CandyOkno.dopasuj(panel, true) -- okno w pikselach projektu, zmniejszane do ekranu razem z obrysami i ramkami
-- Karol 17.12 (zadanie: napisy w oknie petów na telefonie, pytanie 246 a): drugi argument — na telefonie panel wypełnia
-- ekran własnym rozmiarem (1740 × 1000); na komputerze bez zmian. Większe napisy na telefonie: ukladTelefonu() niżej.
-- Karol 18.12 (zadanie: Pety na telefonie): osobny układ telefonu (OknoTelefon, wzór: okno maga i kuźnia) — opis przy
-- ukladTelefonu(); telUklad mówi rysowaniu kafelków i karty, że okno jest w układzie telefonu (nil = jeszcze nie ustawiony)
local OknoTelefon = require(script.Parent:WaitForChild("OknoTelefon")) :: any
local TelP = OknoTelefon.nowy()
local telUklad: boolean? = nil

local RZADKOSC = { pospolity = "common", zwykly = "uncommon", rzadki = "rare", epicki = "epic", legendarny = "legendary", unikat = "unique" }
local SLOTOW_PLECAKA = 18 -- tyle komórek ma model okna (6 × 3); następne rzędy dokłada komorkiDla
local CZERWONY, ZOLTY = Color3.fromRGB(232, 78, 70), Color3.fromRGB(255, 214, 64)
local ZIELONY_TXT, SZARY_TXT = Color3.fromRGB(46, 138, 62), Color3.fromRGB(120, 140, 166)

local stan: any = nil
local otwarte = false
local wybrany: string? = nil -- pet pokazany na karcie

local pas = panel:WaitForChild("EquippedStrip") :: Frame
local plecak = panel:WaitForChild("Backpack") :: Frame
local karta = panel:WaitForChild("Card") :: Frame

local function napis(rodzic: Instance, nazwa: string): TextLabel
	return rodzic:WaitForChild(nazwa) :: TextLabel
end

local function obraz(rodzic: Instance, nazwa: string): ImageLabel
	return rodzic:WaitForChild(nazwa) :: ImageLabel
end

local function klucz(p: any): string
	return RZADKOSC[p.rzadkosc] or "common"
end

local function kolor(p: any): Color3
	return Color3.fromHex(Kit.Kolor[klucz(p)])
end

-- waluta gry to Rybki (D-146) — opisy z danych Karola mówią jeszcze „Złoto”
local function waluta(t: string): string
	return (string.gsub(string.gsub(t, "Złota", "Rybek"), "Złoto", "Rybki"))
end

-- kafelek: ramka w kolorze rzadkości i ikona 2D peta; bez peta pusty slot
local function ustawKafel(kafel: Instance, p: any?)
	obraz(kafel, "Frame").Image = if p then Kit.Ramka[klucz(p)] else Kit.Pusty
	obraz(kafel, "Icon").Image = if p then (IkonyPetow[p.pet] or "") else ""
end

local function wiersz(petId: string?): any
	if not (stan and stan.ok and petId) then
		return nil
	end
	for _, p in ipairs(stan.pety) do
		if p.pet == petId then
			return p
		end
	end
	return nil
end

-- Karol 22.12 (zadanie: THIRD PET z drzewka): pet z miejsca i drużyny (trzecie otwiera węzeł THIRD PET)
local function petMiejsca(i: number?): string?
	if not (stan and stan.ok) then
		return nil
	end
	return if i == 1 then stan.pierwszy elseif i == 2 then stan.drugi elseif i == 3 then stan.trzeci else nil
end

local function zalozonyW(petId: string): number?
	for i = 1, 3 do
		if petMiejsca(i) == petId then
			return i
		end
	end
	return nil
end

-- co powiedzieć przy zamkniętym miejscu: trzecie otwiera drzewko, czwartego jeszcze nie ma
local function czemuZamkniete(i: number?): string
	local maks = if stan and stan.ok and type(stan.slotyMaks) == "number" then stan.slotyMaks else 2
	return if i == nil or i <= maks then "Unlock THIRD PET in Skills to use this slot" else "This slot unlocks later in the game"
end

------------------------------------------------------------------ komunikat nad dołem plecaka
local komunikat = plecak:WaitForChild("Message") :: Frame
local numerKomunikatu = 0
local function powiedz(tekst: string?, czas: number?)
	numerKomunikatu += 1
	local moj = numerKomunikatu
	komunikat.Visible = tekst ~= nil and tekst ~= ""
	napis(komunikat, "Text").Text = tekst or ""
	if komunikat.Visible then
		task.delay(czas or 3.5, function()
			if numerKomunikatu == moj then
				komunikat.Visible = false
			end
		end)
	end
end

------------------------------------------------------------------ sprzedaż
local trybSprzedazy = false
local zaznaczone: { [string]: number } = {} -- pet → ile kopii sprzedać (tryb sprzedaży)
local potwierdzenie = 0 -- do kiedy (os.clock) drugi klik w „SELL N FOR X” sprzedaje
local potwierdzenieKarty = 0 -- to samo dla SELL na karcie

-- ile kopii peta można sprzedać: założony i stojący w zagrodzie zostawiają sobie jedną kopię
local function doSprzedazy(p: any): (number, string?)
	local chroniony = zalozonyW(p.pet) ~= nil or p.wZagrodzie == true
	local n = (p.kopie or 0) - (if chroniony then 1 else 0)
	if n > 0 then
		return n, nil
	end
	return 0, if zalozonyW(p.pet) then "EQUIPPED" else "IN PEN"
end

-- sprzedaż hurtowa (tryb SELL PETS) rusza tylko nadwyżkę: ostatnia kopia zawsze zostaje, sprzedaje się ją z karty peta
local function doHurtu(p: any): (number, string?)
	local n = (p.kopie or 0) - 1
	if n > 0 then
		return n, nil
	end
	return 0, if zalozonyW(p.pet) then "EQUIPPED" elseif p.wZagrodzie then "IN PEN" else "LAST COPY"
end

local function zaznaczoneRazem(): (number, number)
	local sztuk, suma = 0, 0
	for _, p in ipairs(if stan and stan.ok then stan.pety else {}) do
		local n = zaznaczone[p.pet]
		if n then
			sztuk += n
			suma += n * (p.sprzedaz or 0)
		end
	end
	return sztuk, suma
end

------------------------------------------------------------------ rysowanie
local slotyGory: { ImageButton } = {}
local komorki: { ImageButton } = {}
for i = 1, 4 do
	slotyGory[i] = pas:WaitForChild("Slot" .. i) :: ImageButton
end
for i = 1, SLOTOW_PLECAKA do
	komorki[i] = plecak:WaitForChild(string.format("Pet%02d", i)) :: ImageButton
end

-- Paweł 1.01.2027 (lista poprawek: „scrollowanie listy petów”): okno miało 18 stałych komórek, a gatunków petów jest
-- ponad 30 — pety od 19. nie były widoczne. Komórki leżą teraz w przewijanej liście dokładnie na plecaku; kolejne rzędy
-- powstają z kopii pierwszych sześciu komórek. Kółko myszy i pasek przewijają na komputerze, palec na telefonie
-- (ruch pionowy przewija, ruch w bok albo przytrzymanie bierze peta — niżej, przy przeciąganiu).
local KOLUMN = 6
local KOM_X0, KOM_W = komorki[1].Position.X.Scale, komorki[1].Size.X.Scale
local KOM_Y0, KOM_H = komorki[1].Position.Y.Scale, komorki[1].Size.Y.Scale
local WIDOCZNE_RZEDY = SLOTOW_PLECAKA // KOLUMN
local lista = Instance.new("ScrollingFrame")
lista.Name = "List"
lista.BackgroundTransparency = 1
lista.BorderSizePixel = 0
lista.Size = UDim2.fromScale(1, 1)
lista.CanvasSize = UDim2.new()
lista.ScrollingDirection = Enum.ScrollingDirection.Y
lista.ElasticBehavior = Enum.ElasticBehavior.WhenScrollable
lista.ScrollBarThickness = 12
lista.ScrollBarImageColor3 = Color3.fromRGB(38, 62, 120)
lista.ScrollBarImageTransparency = 0.1
lista.VerticalScrollBarInset = Enum.ScrollBarInset.None
lista.ClipsDescendants = true
lista.ZIndex = 3
lista.Parent = plecak
local nowaKomorka: (kom: ImageButton, nr: number) -> ()
local ukladKomorki: (kom: ImageButton) -> ()
local rzedow = 0

-- miejsca komórek w pikselach projektu (płótno listy rośnie, więc ułamki plecaka przestają pasować)
local function ulozKomorki()
	local w, h = OknoTelefon.bok(plecak, "X"), OknoTelefon.bok(plecak, "Y")
	if w <= 0 or h <= 0 then
		return
	end
	for i, kom in ipairs(komorki) do
		local kol, rzad = (i - 1) % KOLUMN, (i - 1) // KOLUMN
		kom.Size = UDim2.fromOffset(KOM_W * w, KOM_H * h)
		kom.Position = UDim2.fromOffset((KOM_X0 + kol * KOM_W) * w, (KOM_Y0 + rzad * KOM_H) * h)
	end
	local wysokosc = if rzedow > WIDOCZNE_RZEDY then (2 * KOM_Y0 + rzedow * KOM_H) * h else 0
	lista.CanvasSize = UDim2.fromOffset(0, wysokosc)
	lista.ScrollingEnabled = wysokosc > 0
end

local function komorkiDla(ile: number)
	local potrzeba = math.max(WIDOCZNE_RZEDY, math.ceil(ile / KOLUMN))
	while #komorki < potrzeba * KOLUMN do
		local nr = #komorki + 1
		local kom = komorki[(nr - 1) % KOLUMN + 1]:Clone()
		kom.Name = string.format("Pet%02d", nr)
		for _, n in ipairs({ "PenTag" }) do
			local zbedny = kom:FindFirstChild(n)
			if zbedny then
				zbedny:Destroy()
			end
		end
		komorki[nr] = kom
		kom.Parent = lista
		nowaKomorka(kom, nr)
	end
	for i, kom in ipairs(komorki) do
		kom.Visible = i <= potrzeba * KOLUMN
	end
	if potrzeba ~= rzedow then
		rzedow = potrzeba
		ulozKomorki()
	end
end
-- zapas na wszystkie gatunki od razu (kopie czystych komórek, zanim telefon zmieni układ)
for nr = SLOTOW_PLECAKA + 1, 36 do
	local kom = komorki[(nr - 1) % KOLUMN + 1]:Clone()
	kom.Name = string.format("Pet%02d", nr)
	kom.Visible = false
	komorki[nr] = kom
end
for _, kom in ipairs(komorki) do
	kom.Parent = lista
end

local guzikNajlepsze = panel:WaitForChild("EquipBestButton") :: ImageButton
local guzikZdejmij = panel:WaitForChild("UnequipButton") :: ImageButton
local guzikTryb = panel:WaitForChild("SellModeButton") :: ImageButton
local guzikSprzedaj = karta:WaitForChild("SellButton") :: ImageButton
local guzikZaloz = karta:WaitForChild("EquipButton") :: ImageButton

local function rysujStopke()
	local sztuk, suma = zaznaczoneRazem()
	napis(guzikTryb, "Label").Text = if trybSprzedazy then "CANCEL" else "SELL PETS"
	napis(guzikZdejmij, "Label").Text = if trybSprzedazy then "CLEAR" else "UNEQUIP ALL"
	napis(guzikNajlepsze, "Label").Text = if not trybSprzedazy then "EQUIP BEST"
		elseif sztuk == 0 then "TAP PETS"
		elseif os.clock() < potwierdzenie then "TAP TO CONFIRM"
		else string.format("SELL %d FOR %s", sztuk, Liczby.skrot(suma))
	-- ikony guzików idą za trybem: żółty guzik sprzedaje (metka zamiast gwiazdy), CANCEL bez metki
	local ikonaNaj = guzikNajlepsze:FindFirstChild("Icon")
	if ikonaNaj and ikonaNaj:IsA("ImageLabel") then
		ikonaNaj.Image = if trybSprzedazy then Kit.Ikona.Metka else Kit.Ikona.Gwiazda
	end
	local ikonaTryb = guzikTryb:FindFirstChild("Icon")
	if ikonaTryb and ikonaTryb:IsA("GuiObject") then
		ikonaTryb.Visible = not trybSprzedazy and not telUklad -- Karol 18.12 (zadanie: Pety na telefonie): na telefonie sam napis
	end
end

local function rysujGore()
	local s = stan
	local ok = s ~= nil and s.ok
	local otwartych: number = if ok and type(s.sloty) == "number" then s.sloty else 2
	local ile = 0
	for i = 1, 4 do
		local slot = slotyGory[i]
		local p = if i <= otwartych then wiersz(petMiejsca(i)) else nil
		ustawKafel(slot, p)
		obraz(slot, "Lock").Visible = i > otwartych
		napis(slot, "LockText").Text = if i > otwartych then "LOCKED" else ""
		if p then
			ile += 1
		end
	end
	-- Karol 18.12 (zadanie: opisy petów, „Ukryj na razie ten Bonus »Fire«”): wiersze tylko dla założonych petów
	-- z liczbową premią (serwer: krotko = liczby, bez żywiołów), od góry, z imieniem peta (komputer); żaden — jeden wiersz
	-- z informacją, że premii brak
	local zPremia = {}
	for i = 1, 3 do
		local p = wiersz(petMiejsca(i))
		if p and p.krotko and p.krotko ~= "" then
			table.insert(zPremia, p)
		end
	end
	for i = 1, 2 do
		local ramka = pas:WaitForChild("Bonus" .. i) :: Frame
		local p = zPremia[i]
		ramka.Visible = p ~= nil or (i == 1 and ile > 0)
		local obrys = ramka:FindFirstChildOfClass("UIStroke")
		if p then
			-- D-292 (16.12 wieczór): pet ze slotu 2 daje już swoją premię (serwer: modyfikator "pety2") — było „bonus coming soon”
			-- na telefonie bez imienia (jedna linijka ≥ 11 px), kolor obwódki wiersza = kolor peta
			-- Karol 22.12: trzeci pet dzieli drugi wiersz z drugim (same premie, bez imion)
			local trzeci = if i == 2 then zPremia[3] else nil
			napis(ramka, "Text").Text = if trzeci then waluta(p.krotko) .. ", " .. waluta(trzeci.krotko)
				elseif CandyOkno.telefon() then waluta(p.krotko) else p.nazwa .. ": " .. waluta(p.krotko)
			if obrys then
				obrys.Color = kolor(p)
			end
		elseif i == 1 and ile > 0 then
			napis(ramka, "Text").Text = "No fight bonus yet"
		end
	end
	-- Karol 17.12 (pytanie 246 a): na telefonie samo „0/2” przy łapce (pełny napis miał 7 px), napis EQUIPPED jest na pasie niżej
	napis(panel:WaitForChild("Equipped"), "Text").Text = string.format(if CandyOkno.telefon() then "%d/%d" else "EQUIPPED %d/%d", ile, otwartych)
	napis(panel:WaitForChild("Capacity"), "Text").Text = if not ok then "0" elseif s.limit then string.format("%d / %d", s.razem, s.limit)
		else tostring(s.razem)
end

-- Karol 17.12 (zadanie 73: „wyraźnie pokazać, którego peta wkładam do zagrody, a którego do ekwipunku”): pet, który
-- stoi teraz w zagrodzie i zarabia Rybki, ma na kafelku zieloną naklejkę PEN w rogu, w którym założony pet ma znaczek
-- założenia (pet za graczem nie stoi w zagrodzie, więc nigdy nie ma obu). Karta peta mówi to samo w wierszu OWNED.
local ZIELONY_PEN = Color3.fromRGB(86, 190, 92)
local function znaczekZagrody(kom: Instance): Frame
	local z = kom:FindFirstChild("PenTag")
	if z and z:IsA("Frame") then
		return z
	end
	local f = Instance.new("Frame")
	f.Name = "PenTag"
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	-- Karol 18.12 (zgłoszenie z testu: „Przez napis PEN nie widać ilości gwiazdek”): znaczek w lewym DOLNYM rogu kafelka
	-- (gwiazdki są u góry na środku, licznik xN u góry z prawej); było (49, 14) — róg znaczka założenia
	f.Position = UDim2.fromOffset(49, 86)
	f.Size = UDim2.fromOffset(80, 34)
	f.BackgroundColor3 = ZIELONY_PEN
	f.ZIndex = 8
	f.Visible = false
	local r = Instance.new("UICorner")
	r.CornerRadius = UDim.new(0.5, 0)
	r.Parent = f
	local o = Instance.new("UIStroke")
	o.Color = Color3.fromRGB(20, 14, 18)
	o.Thickness = 2.5
	o.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	o.Parent = f
	local l = Instance.new("TextLabel")
	l.Name = "Text"
	l.BackgroundTransparency = 1
	l.Size = UDim2.fromScale(1, 1)
	l.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
	l.Text = "PEN"
	l.TextColor3 = Color3.new(1, 1, 1)
	l.TextScaled = true
	l.ZIndex = 9
	local c = Instance.new("UITextSizeConstraint")
	c.MaxTextSize = 22
	c.MinTextSize = 6
	c.Parent = l
	local lo = Instance.new("UIStroke")
	lo.Color = Color3.fromRGB(20, 14, 18)
	lo.Thickness = 2
	lo.Parent = l
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0.14, 0)
	pad.PaddingBottom = UDim.new(0.1, 0)
	pad.Parent = l
	l.Parent = f
	f.Parent = kom
	return f
end

local function rysujPlecak()
	local s = stan
	local ok = s ~= nil and s.ok
	komorkiDla(if ok then #s.pety else 0)
	for i, kom in ipairs(komorki) do
		local p = if ok then s.pety[i] else nil
		ustawKafel(kom:WaitForChild("Tile"), p)
		Gwiazdki.kafel(kom:WaitForChild("Tile"), if p then p.gwiazdki else 0) -- D-286
		-- D-292: zielony „!” — tego peta można teraz połączyć (kopie i Rybki)
		Gwiazdki.gotowy(kom:WaitForChild("Tile"), p ~= nil and not trybSprzedazy and p.polacz ~= nil and p.polacz.moze == true
			and p.polacz.stac ~= false)
		napis(kom, "PetName").Text = if p then string.upper(p.nazwa) else ""
		local licznik = kom:WaitForChild("Count") :: Frame
		licznik.Visible = p ~= nil and p.kopie > 1
		napis(licznik, "Text").Text = if p then "x" .. p.kopie else ""
		obraz(kom, "Mark").Visible = p ~= nil and zalozonyW(p.pet) ~= nil
		znaczekZagrody(kom).Visible = p ~= nil and p.wZagrodzie == true and zalozonyW(p.pet) == nil -- Karol 17.12 (zadanie 73)
		local dochod = napis(kom, "Income")
		local ikona = obraz(kom, "IncomeIcon")
		local poswiata = kom:WaitForChild("Glow") :: Frame
		if not p then
			dochod.Text = ""
			ikona.Visible = false
			poswiata.Visible = false
			continue
		end
		local n, powod = doHurtu(p)
		local juz = zaznaczone[p.pet]
		zaznaczone[p.pet] = if juz and n > 0 then math.min(juz, n) else nil -- po sprzedaży nie więcej, niż wolno
		if trybSprzedazy and powod then
			-- w trybie sprzedaży: dlaczego tego peta nie da się zaznaczyć
			dochod.Text = powod
			dochod.TextColor3 = SZARY_TXT
			dochod.TextXAlignment = Enum.TextXAlignment.Center
			dochod.Position = UDim2.fromScale(0.05, dochod.Position.Y.Scale)
			dochod.Size = UDim2.fromScale(0.9, dochod.Size.Y.Scale)
			ikona.Visible = false
		else
			dochod.Text = p.rybki or ""
			dochod.TextColor3 = if p.wZagrodzie then ZIELONY_TXT else SZARY_TXT -- zielony: pet stoi teraz w zagrodzie
			dochod.TextXAlignment = Enum.TextXAlignment.Left
			dochod.Position = UDim2.fromScale(ikona.Position.X.Scale + ikona.Size.X.Scale + 0.03, dochod.Position.Y.Scale)
			dochod.Size = UDim2.fromScale(0.46, dochod.Size.Y.Scale)
			ikona.Visible = dochod.Text ~= ""
		end
		if telUklad then
			-- Karol 18.12 (zadanie: Pety na telefonie): Rybki/s albo powód na całą szerokość kafelka (bez ikony rybki), stałym
			-- rozmiarem ≥ 11 px ekranu; znaczek PEN i zielone „!” łączenia większe
			dochod.TextXAlignment = Enum.TextXAlignment.Center
			dochod.Position, dochod.Size = UDim2.fromOffset(-4, 106), UDim2.fromOffset(185, 42)
			ikona.Visible = false
			local tag = znaczekZagrody(kom)
			-- Karol 18.12: dół kafelka, nie na gwiazdkach. Karol 22.12 (zadanie: przegląd gry na telefonie): dalej w lewo i węższy —
			-- wchodzi na kafel samym rogiem, pet jest widoczny (było (52, 80), 88 × 46: zakrywał ponad pół ikony)
			TelP:ustaw(tag, { Position = UDim2.fromOffset(28, 86), Size = UDim2.fromOffset(74, 42) })
			local tagL = tag:FindFirstChild("Text")
			TelP:ustaw(tagL and tagL:FindFirstChildOfClass("UIPadding"), { PaddingTop = UDim.new(0, 0), PaddingBottom = UDim.new(0, 0) })
			TelP:napis(tagL, OknoTelefon.PX, OknoTelefon.PX_MIN)
			local gotowy = kom:WaitForChild("Tile"):FindFirstChild("GotowyMerge")
			if gotowy then
				TelP:ustaw(gotowy, { Size = UDim2.fromScale(0.46, 0.46) })
				TelP:napis(gotowy:FindFirstChildOfClass("TextLabel"), OknoTelefon.PX, OknoTelefon.PX_MIN)
			end
		end
		poswiata.Visible = if trybSprzedazy then zaznaczone[p.pet] ~= nil else p.pet == wybrany
		poswiata.BackgroundColor3 = if trybSprzedazy then CZERWONY else ZOLTY
	end
end

-- EquipButton (od D-292 guzik MERGE) pokazuje i chowa moduł GwiazdkiPetow
local TRESC_KARTY = { "Header", "PetName", "Tile", "Rarity", "Bonus", "Pen", "Owned", "SellHint", "SellButton" }
local POZ_SELL = (karta:WaitForChild("SellButton") :: GuiObject).Position -- SELL po lewej, gdy obok jest MERGE
local function rysujKarte()
	local p = wiersz(wybrany)
	for _, n in ipairs(TRESC_KARTY) do
		(karta:WaitForChild(n) :: GuiObject).Visible = p ~= nil
	end
	local licznik = karta:WaitForChild("Count") :: Frame
	licznik.Visible = p ~= nil and p.kopie > 1
	napis(karta, "Empty").Visible = p == nil
	if not p then
		napis(karta, "Empty").Text = if stan and stan.ok and #stan.pety == 0 then "No pets yet - hatch an egg!" else "Tap a pet to see its details"
		guzikZaloz.Visible = false
		return
	end
	local k = kolor(p)
	local obrys = karta:FindFirstChildOfClass("UIStroke")
	if obrys then
		obrys.Color = k
	end
	(karta:WaitForChild("Header") :: Frame).BackgroundColor3 = k
	napis(karta, "PetName").Text = string.upper(p.nazwa)
	ustawKafel(karta:WaitForChild("Tile"), p)
	Gwiazdki.kafel(karta:WaitForChild("Tile"), p.gwiazdki) -- D-286
	napis(licznik, "Text").Text = "x" .. p.kopie
	local rz = napis(karta, "Rarity")
	rz.Text = string.upper(p.rzadkoscNazwa or "")
	rz.TextColor3 = k
	-- Karol 18.12 (zadanie: opisy petów): BONUS = liczby premii z serwera; pet bez premii liczbowej (dziś sam żywioł,
	-- np. Fire) — wiersz mówi wprost, że premii jeszcze nie ma (Rybki z zagrody są w wierszu niżej)
	napis(karta:WaitForChild("Bonus"), "Text").Text = if p.skill and p.skill ~= "" then waluta(p.skill) else "None yet"
	local dochod = (string.gsub(p.rybki or "", "/s", " fish / s"))
	napis(karta:WaitForChild("Pen"), "Text").Text = if p.wZagrodzie then dochod .. "  (in the pen now)" else dochod
	local w = zalozonyW(p.pet)
	-- Karol 17.12 (zadanie 73): gdzie jest pet — za graczem, w zagrodzie (zarabia) czy odpoczywa (zagroda pełna)
	napis(karta:WaitForChild("Owned"), "Text").Text = string.format("%d %s, %s", p.kopie, if p.kopie == 1 then "copy" else "copies",
		if w then "equipped - follows you" elseif p.wZagrodzie then "in your pen - earns fish" else "resting - pen is full")
	-- D-286 / D-292: MERGE z ceną na dużym guziku pod kartą (dawny EQUIP) i Rybki/s po połączeniu w wierszu IN PET PEN
	Gwiazdki.karta(karta:WaitForChild("Owned") :: Frame, p, guzikZaloz, karta:WaitForChild("Pen") :: Frame)
	local sell = karta:WaitForChild("SellButton") :: GuiObject
	sell.Position = if guzikZaloz.Visible then POZ_SELL else UDim2.new(0.5, 0, POZ_SELL.Y.Scale, POZ_SELL.Y.Offset)
	if telUklad then -- Karol 18.12 (zadanie: Pety na telefonie): SELL obok MERGE albo sam pośrodku, w dolnym pasie karty
		sell.Position = UDim2.fromOffset(if guzikZaloz.Visible then 84 else 226, 690) -- 690: Karol 22.12 (zadanie: przegląd gry na telefonie)
	end
	local n, powod = doSprzedazy(p)
	napis(karta, "SellHint").Text = if n > 0 then "Sell one copy: " .. Liczby.skrot(p.sprzedaz or 0)
		elseif telUklad then "Keeps its last copy" -- Karol 18.12 (zadanie: Pety na telefonie): krócej (wiersz OWNED mówi, gdzie jest)
		elseif powod == "EQUIPPED" then "Equipped pet keeps its last copy"
		else "Pet in the pen keeps its last copy"
	napis(guzikSprzedaj, "Label").Text = if os.clock() < potwierdzenieKarty then "SURE?" else "SELL"
end

local function rysuj()
	local s = stan
	local ok = s ~= nil and s.ok
	-- wybrany pet musi nadal być w plecaku; bez wyboru bierzemy pierwszego z listy
	if not wiersz(wybrany) then
		wybrany = if ok and s.pety[1] then s.pety[1].pet else nil
	end
	rysujGore()
	rysujPlecak()
	rysujKarte()
	rysujStopke()
end

local wToku = false
local function wyslij(polecenie: string, a: any?)
	if wToku then
		return
	end
	wToku = true
	local ok, w = pcall(function()
		return F:InvokeServer(polecenie, a)
	end)
	wToku = false
	if ok and type(w) == "table" then
		stan = w
		rysuj()
		if type(w.tekst) == "string" then
			powiedz(w.tekst)
		end
	end
end

-- D-286 (agent Karola 16.12): MERGE z karty — serwer odpowiada stanem z tekstem („Firefly is now ★”)
Gwiazdki.prosba(function(pet: string)
	wyslij("polacz", pet)
end, function(tekst: string)
	powiedz(tekst)
end)

------------------------------------------------------------------ guziki: lekkie wciśnięcie
local function nacisk(b: GuiButton)
	local skala = b:FindFirstChildWhichIsA("UIScale")
	if skala then
		skala.Scale = 0.93
		TS:Create(skala, TweenInfo.new(0.16, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 }):Play()
	end
end

local function podlacz(b: GuiButton, akcja: () -> ())
	b.Activated:Connect(function()
		nacisk(b)
		akcja()
	end)
end

------------------------------------------------------------------ przeciąganie i dwuklik (D-292, Karol 16.12 wieczór)
-- Jak w oknie ekwipunku (EquipmentPanelClient): po 6 px ruchu kliknięcie staje się przeciąganiem, nad oknem leci „duch”
-- kafelka (kopia ramki i ikony, uniesiony ×1,12), po puszczeniu dolatuje do miejsca albo wraca. Dwuklik (albo dwa
-- szybkie dotknięcia na telefonie) w peta w plecaku zakłada go na pierwsze wolne miejsce, dwuklik na miejscu zdejmuje.
local DRAG_START = 6
local PRZYTRZYMANIE = 0.25 -- s: tyle palec ma stać na pecie, żeby ruch w pionie go podniósł, a nie przewinął listę
local DWUKLIK = 0.4
local ODLOT = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local drag: any = nil -- { pet, zSlotu (1|2|3|nil), kafel, start, ghost?, skala? }
local poPrzeciagnieciu = 0 -- do kiedy (os.clock) ignorować Activated po puszczeniu ducha
local ostatnieKlikniecie: any = nil -- { pet, czas }

local function otwartychSlotow(): number
	return if stan and stan.ok and type(stan.sloty) == "number" then stan.sloty else 2
end

local function nad(g: GuiObject, pos: Vector2): boolean
	local a, z = g.AbsolutePosition, g.AbsoluteSize
	return pos.X >= a.X and pos.X <= a.X + z.X and pos.Y >= a.Y and pos.Y <= a.Y + z.Y
end

local function slotPod(pos: Vector2): number?
	for i = 1, otwartychSlotow() do
		if slotyGory[i] and nad(slotyGory[i], pos) then
			return i
		end
	end
	return nil
end

local function dwuklik(pet: string): boolean
	local teraz, o = os.clock(), ostatnieKlikniecie
	if o and o.pet == pet and teraz - o.czas <= DWUKLIK then
		ostatnieKlikniecie = nil
		return true
	end
	ostatnieKlikniecie = { pet = pet, czas = teraz }
	return false
end

-- Paweł 22.12.2026: trzymany pet podświetla miejsca, w które można go odłożyć (moduł CelPrzeciagania): z plecaka —
-- otwarte miejsca EQUIPPED, z miejsca — drugie miejsce (zamiana) i plecak (zdjęcie)
local Cel = require(script.Parent:WaitForChild("CelPrzeciagania")) :: any
local function celePeta(zSlotu: number?): { GuiObject }
	local w: { GuiObject } = {}
	for i = 1, otwartychSlotow() do
		if slotyGory[i] and i ~= zSlotu then
			table.insert(w, slotyGory[i])
		end
	end
	if zSlotu then
		table.insert(w, plecak)
	end
	return w
end
local function trzyma(d: any)
	drag = d
	Cel.nad(d.start)
	Cel.przytrzymanie(gui, function()
		return celePeta(d.zSlotu)
	end)
end

local function odlot(d: any, cel: GuiObject?)
	local g, skala = d.ghost, d.skala
	if cel then
		local inset = GuiService:GetGuiInset()
		local p = cel.AbsolutePosition + cel.AbsoluteSize / 2
		TS:Create(g, ODLOT, { Position = UDim2.fromOffset(p.X + inset.X, p.Y + inset.Y) }):Play()
		TS:Create(skala, ODLOT, { Scale = 1 }):Play()
	else
		TS:Create(skala, ODLOT, { Scale = 0.5 }):Play()
	end
	task.delay(ODLOT.Time, function()
		g:Destroy()
	end)
end

local function przygas(kafel: Instance, przezroczystosc: number)
	for _, n in { "Frame", "Icon" } do
		local c = kafel:FindFirstChild(n)
		if c and c:IsA("ImageLabel") then
			c.ImageTransparency = przezroczystosc
		end
	end
end

UIS.InputBegan:Connect(function(wejscie)
	local t = wejscie.UserInputType
	if not otwarte or drag or trybSprzedazy or wToku
		or (t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch) then
		return
	end
	local pos = Vector2.new(wejscie.Position.X, wejscie.Position.Y)
	if not (stan and stan.ok) then
		return
	end
	-- tylko komórki widoczne w oknie listy i nie pod paskiem przewijania
	local naPasku = lista.ScrollingEnabled and pos.X > lista.AbsolutePosition.X + lista.AbsoluteSize.X * (KOM_X0 + KOLUMN * KOM_W)
	if nad(plecak, pos) and not naPasku then
		for i, kom in ipairs(komorki) do
			local p = stan.pety[i]
			if p and kom.Visible and nad(kom, pos) then
				trzyma({ pet = p.pet, kafel = kom:WaitForChild("Tile"), start = pos, czas = os.clock(),
					lista = lista.ScrollingEnabled and t == Enum.UserInputType.Touch })
				return
			end
		end
	end
	local i = slotPod(pos)
	local id = petMiejsca(i)
	if i and id then
		trzyma({ pet = id, zSlotu = i, kafel = slotyGory[i], start = pos })
	end
end)

UIS.InputChanged:Connect(function(wejscie)
	if not drag then
		return
	end
	local t = wejscie.UserInputType
	if t ~= Enum.UserInputType.MouseMovement and t ~= Enum.UserInputType.Touch then
		return
	end
	local pos = Vector2.new(wejscie.Position.X, wejscie.Position.Y)
	if not drag.ghost and drag.lista and (pos - drag.start).Magnitude >= DRAG_START then
		-- palec na liście: szybki ruch w górę albo w dół przewija listę, ruch w bok lub po przytrzymaniu bierze peta
		local r = pos - drag.start
		if math.abs(r.Y) > math.abs(r.X) and os.clock() - drag.czas < PRZYTRZYMANIE then
			drag = nil
			Cel.schowaj()
			return
		end
	end
	if not drag.ghost and (pos - drag.start).Magnitude >= DRAG_START then
		if drag.lista then
			lista.ScrollingEnabled = false -- lista stoi, gdy pet wisi na palcu
		end
		local k = drag.kafel :: GuiObject
		local g = Instance.new("Frame")
		g.Name = "PetGhost"
		g.BackgroundTransparency = 1
		g.AnchorPoint = Vector2.new(0.5, 0.5)
		g.Size = UDim2.fromOffset(k.AbsoluteSize.X, k.AbsoluteSize.Y)
		g.ZIndex = 50
		for _, n in { "Frame", "Icon" } do
			local c = k:FindFirstChild(n)
			if c and c:IsA("ImageLabel") then
				local kopia = c:Clone()
				kopia.ZIndex = if n == "Icon" then 52 else 51
				if kopia.ScaleType == Enum.ScaleType.Slice then
					kopia.SliceScale *= CandyOkno.skala()
				end
				kopia.Parent = g
			end
		end
		local skala = Instance.new("UIScale")
		skala.Parent = g
		g.Parent = gui
		TS:Create(skala, TweenInfo.new(0.12, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1.12 }):Play()
		drag.ghost, drag.skala = g, skala
		Cel.pokaz(gui, celePeta(drag.zSlotu))
		przygas(k, 0.6)
		ostatnieKlikniecie = nil
	end
	Cel.nad(pos)
	if drag.ghost then
		local inset = GuiService:GetGuiInset()
		drag.ghost.Position = UDim2.fromOffset(pos.X + inset.X, pos.Y + inset.Y)
	end
end)

UIS.InputEnded:Connect(function(wejscie)
	local t = wejscie.UserInputType
	if not drag or (t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch) then
		return
	end
	local d = drag
	drag = nil
	if d.lista then
		lista.ScrollingEnabled = true
	end
	Cel.schowaj()
	if not d.ghost then
		return -- zwykłe kliknięcie: Activated kafelka (wybór, dwuklik)
	end
	poPrzeciagnieciu = os.clock() + 0.15
	przygas(d.kafel, 0)
	local pos = Vector2.new(wejscie.Position.X, wejscie.Position.Y)
	local cel = slotPod(pos)
	if cel and cel ~= d.zSlotu then
		odlot(d, slotyGory[cel])
		wybrany = d.pet
		task.spawn(wyslij, "zaloz_slot", { pet = d.pet, slot = cel })
	elseif d.zSlotu and not cel and not nad(pas, pos) then
		odlot(d, nil) -- miejsce → poza pas: zdjęcie
		task.spawn(wyslij, "zdejmij", d.zSlotu)
	else
		odlot(d, d.kafel) -- puszczony obok: wraca na miejsce
		if not cel and not d.zSlotu and nad(pas, pos) then
			local nadKtorym: number? = nil
			for i = 1, 4 do
				if slotyGory[i] and nad(slotyGory[i], pos) then
					nadKtorym = i
				end
			end
			powiedz(czemuZamkniete(nadKtorym))
		end
	end
end)

------------------------------------------------------------------ kliknięcia
for i, slot in ipairs(slotyGory) do
	slot.Activated:Connect(function()
		if os.clock() < poPrzeciagnieciu then
			return
		end
		local otwartych: number = if stan and stan.ok and type(stan.sloty) == "number" then stan.sloty else 2
		if i > otwartych then
			powiedz(czemuZamkniete(i))
			return
		end
		local id = petMiejsca(i)
		if id and not trybSprzedazy and dwuklik(id) then
			wyslij("zdejmij", i) -- D-292: dwuklik na miejscu zdejmuje peta
		elseif id and not trybSprzedazy then
			wybrany = id
			potwierdzenieKarty = 0
			rysuj()
		elseif not id then
			powiedz("Drag a pet here (or double-tap it)")
		end
	end)
end

nowaKomorka = function(kom: ImageButton, i: number)
	if telUklad then
		ukladKomorki(kom)
	end
	kom.Activated:Connect(function()
		if os.clock() < poPrzeciagnieciu then
			return
		end
		local p = if stan and stan.ok then stan.pety[i] else nil
		if not p then
			return
		end
		if not trybSprzedazy and dwuklik(p.pet) then
			-- D-292: dwuklik w plecaku zakłada peta na pierwsze wolne miejsce (założonego zdejmuje), jak w ekwipunku
			wybrany = p.pet
			local w = zalozonyW(p.pet)
			if w then
				wyslij("zdejmij", w)
			else
				wyslij("zaloz", p.pet)
			end
			return
		end
		if trybSprzedazy then
			local n, powod = doHurtu(p)
			potwierdzenie = 0
			if zaznaczone[p.pet] then
				zaznaczone[p.pet] = nil
			elseif n > 0 then
				zaznaczone[p.pet] = n
			else
				powiedz(if powod == "EQUIPPED" then "Equipped pets stay - only extra copies can be sold"
					elseif powod == "IN PEN" then "This pet earns fish in your pen - only extra copies can be sold"
					else "Last copy - sell it from the pet card")
			end
		else
			wybrany = p.pet
			potwierdzenieKarty = 0
		end
		rysuj()
	end)
end
for i, kom in ipairs(komorki) do
	nowaKomorka(kom, i)
end

-- D-292: dawny EQUIP to MERGE (GwiazdkiPetow) — zakładanie idzie przeciąganiem i dwuklikiem (niżej)
podlacz(guzikZaloz, function()
	Gwiazdki.kliknij()
end)

podlacz(guzikSprzedaj, function()
	local p = wiersz(wybrany)
	if not p then
		return
	end
	local n = doSprzedazy(p)
	if n <= 0 then
		rysujKarte()
		return
	end
	if os.clock() > potwierdzenieKarty then
		potwierdzenieKarty = os.clock() + 4
		rysujKarte()
		task.delay(4.1, function()
			if otwarte and os.clock() > potwierdzenieKarty then
				rysujKarte()
			end
		end)
		return
	end
	potwierdzenieKarty = 0
	wyslij("sprzedaj", { { pet = p.pet, ile = 1 } }) -- serwer odpowiada stanem z tekstem „Sold …”
end)

local function wyjdzZTrybu()
	trybSprzedazy = false
	table.clear(zaznaczone)
	potwierdzenie = 0
end

podlacz(guzikTryb, function()
	if trybSprzedazy then
		wyjdzZTrybu()
		powiedz(nil)
	else
		trybSprzedazy = true
		table.clear(zaznaczone)
		potwierdzenie = 0
		powiedz("Tap pets to sell their extra copies", 5)
	end
	rysuj()
end)

podlacz(guzikZdejmij, function()
	if trybSprzedazy then
		table.clear(zaznaczone)
		potwierdzenie = 0
		rysuj()
	else
		wyslij("zdejmij_wszystkie")
	end
end)

podlacz(guzikNajlepsze, function()
	if not trybSprzedazy then
		wyslij("najlepsze")
		return
	end
	local sztuk, suma = zaznaczoneRazem()
	if sztuk == 0 then
		powiedz("Tap pets to sell their extra copies")
		return
	end
	if os.clock() > potwierdzenie then
		potwierdzenie = os.clock() + 5
		rysujStopke()
		powiedz(string.format("Sell %d %s for %s fish? Tap again to confirm", sztuk, if sztuk == 1 then "pet" else "pets", Liczby.skrot(suma)), 5)
		task.delay(5.1, function()
			if otwarte and os.clock() > potwierdzenie then
				rysujStopke()
			end
		end)
		return
	end
	potwierdzenie = 0
	local lista = {}
	for _, p in ipairs(if stan and stan.ok then stan.pety else {}) do
		if zaznaczone[p.pet] then
			table.insert(lista, { pet = p.pet, ile = zaznaczone[p.pet] })
		end
	end
	wyjdzZTrybu()
	wyslij("sprzedaj", lista)
end)

podlacz(panel:WaitForChild("PlusButton") :: ImageButton, function()
	powiedz("Upgrade Pet Bag in SKILLS to carry more pets", 4)
end)

------------------------------------------------------------------ otwieranie i zamykanie
local function zamknij()
	if not otwarte then
		return
	end
	otwarte = false
	gui.Enabled = false
	if drag then -- D-292: przeciąganie przerwane zamknięciem okna
		if drag.ghost then
			drag.ghost:Destroy()
		end
		przygas(drag.kafel, 0)
		drag = nil
		lista.ScrollingEnabled = lista.CanvasSize.Y.Offset > 0
	end
	wyjdzZTrybu() -- okno zawsze otwiera się w zwykłym trybie
	potwierdzenieKarty = 0
	powiedz(nil)
end

-- Karol 17.12 (zadanie: napisy w oknie petów na telefonie, pytanie 246 a): okno ma gęsty układ z makiety, więc na
-- telefonie (CandyOkno.telefon()) każdy napis może urosnąć o 40% w granicach swojej ramki (TextScaled pilnuje, żeby się
-- zmieścił), opis pustej karty łamie się na dwa wiersze, a napis LOCKED pod kłódką (5 px na Galaxy A06, nieczytelny)
-- chowa się — kłódka mówi to samo. Na komputerze wszystko wraca do wartości z modelu. Ustawiane przy każdym otwarciu.
local POWIEKSZ_TEL = 1.4

-- Karol 18.12 (zadanie: Pety na telefonie): pigułka z trzech kawałków (ArtL / ArtM / ArtR w skali guzika) na nowy rozmiar
-- w pikselach projektu — końce zachowują proporcje grafiki (szerokość końca rośnie z wysokością guzika)
local function pigulkaTel(b: GuiObject, w: number, h: number, poz: UDim2?)
	local L, M, R = b:FindFirstChild("ArtL"), b:FindFirstChild("ArtM"), b:FindFirstChild("ArtR")
	if not (L and M and R and L:IsA("GuiObject") and M:IsA("GuiObject") and R:IsA("GuiObject")) then
		return
	end
	local w0, h0 = OknoTelefon.bok(b, "X"), OknoTelefon.bok(b, "Y")
	local k = h / math.max(1, h0) * w0 / w -- przelicznik ułamka szerokości końca
	local koniec = L.Size.X.Scale * k
	local zakladka = math.max(0, L.Size.X.Scale - M.Position.X.Scale) * k
	TelP:ustaw(b, { Size = UDim2.fromOffset(w, h), Position = poz or b.Position })
	TelP:ustaw(L, { Position = UDim2.fromScale(0, 0), Size = UDim2.fromScale(koniec, 1) })
	TelP:ustaw(M, { Position = UDim2.fromScale(koniec - zakladka, 0), Size = UDim2.fromScale(1 - 2 * (koniec - zakladka), 1) })
	TelP:ustaw(R, { Position = UDim2.fromScale(1 - koniec, 0), Size = UDim2.fromScale(koniec, 1) })
end

-- Karol 18.12 (zadanie: Pety na telefonie): układ telefonu — okno maleje na Galaxy A06 do ok. 0,32, więc napisy mają
-- ≥ 36 px projektu (≥ 11 px ekranu, stały rozmiar zamiast TextScaled), a przyciski ≥ 104 px (≥ 32 px). Góra: X 112 px,
-- „+” plecaka 104 px. Pas EQUIPPED: wyższe napisy EQUIPPED / TEAM BONUS i wiersze premii. Plecak 6 × 3 bez zmian
-- (przeciąganie petów zostaje), ale kafelek to większa ikona i pod nią Rybki/s (albo powód w trybie sprzedaży) na całą
-- szerokość — bez nazwy peta (nazwa jest na karcie). Dół: EQUIP BEST / UNEQUIP ALL / SELL PETS po 104 px, same napisy.
-- Karta: mniejszy kafel, wiersze BONUS / IN PET PEN / OWNED z napisem ≥ 11 px (dwa ostatnie w dwóch liniach), krótszy
-- dopisek sprzedaży, SELL i MERGE po 104 px. Na komputerze bez zmian (OknoTelefon przywraca pierwotne wartości).
local function ukladTelefonuNowy(tel: boolean)
	TelP.aktywny = true
	local PX, MIN = OknoTelefon.PX, OknoTelefon.PX_MIN
	local function o(x: number, y: number): UDim2
		return UDim2.fromOffset(x, y)
	end
	-- góra
	TelP:ustaw(panel:FindFirstChild("CloseButton"), { Size = o(112, 112), Position = UDim2.new(0.97184, -10, 0.076, 0) }) -- -10: Karol 22.12 (X wchodził 2 px pod wycięcie telefonu)
	TelP:ustaw(panel:FindFirstChild("PlusButton"), { Position = o(374, 105), Size = o(104, 104) }) -- obok licznika, nie na nim
	-- pas EQUIPPED (1088 × 174)
	TelP:napis(pas:FindFirstChild("Label"), PX, MIN, { Position = o(24, 4), Size = o(230, 44) })
	TelP:napis(pas:FindFirstChild("BonusLabel"), PX, MIN, { Position = o(526, 4), Size = o(320, 44) })
	for i = 1, 2 do
		local b = pas:FindFirstChild("Bonus" .. i)
		TelP:ustaw(b, { Position = o(526, 52 + (i - 1) * 60), Size = o(542, 54) })
		TelP:napis(b and b:FindFirstChild("Text"), PX, MIN, { Position = UDim2.fromScale(0.026, 0.08), Size = UDim2.fromScale(0.95, 0.84) })
	end
	-- plecak: komórki 177 × 154 (6 × 3), kafel 105 px u góry, pod nim Rybki/s (położenie ustawia rysujPlecak)
	TelP:ustaw(plecak, { Position = o(85, 358), Size = o(1088, 462) })
	ukladKomorki = function(kom: ImageButton)
		TelP:ustaw(kom:FindFirstChild("Tile"), { Position = o(36, 2), Size = o(105, 105) })
		TelP:ustaw(kom:FindFirstChild("Glow"), { Position = o(29, -5), Size = o(119, 119) })
		local licznik = kom:FindFirstChild("Count")
		TelP:ustaw(licznik, { Position = o(108, -8), Size = o(68, 48) })
		TelP:napis(licznik and licznik:FindFirstChild("Text"), PX, MIN)
		TelP:ustaw(kom:FindFirstChild("Mark"), { Position = o(20, -10), Size = o(46, 46) })
		TelP:ustaw(kom:FindFirstChild("PetName"), { Visible = false })
		TelP:napis(kom:FindFirstChild("Income"), PX, MIN, { Position = o(-4, 106), Size = o(185, 42),
			TextXAlignment = Enum.TextXAlignment.Center })
	end
	for _, kom in ipairs(komorki) do
		ukladKomorki(kom)
	end
	TelP:ustaw(komunikat, { Position = o(109, 392), Size = o(870, 58) })
	TelP:napis(komunikat:FindFirstChild("Text"), PX, MIN, { Position = UDim2.fromScale(0.04, 0.1), Size = UDim2.fromScale(0.92, 0.8) })
	-- dół: trzy guziki 353 × 104, same napisy (ikony gwiazdy i metki tylko na komputerze)
	for i, b in ipairs({ guzikNajlepsze, guzikZdejmij, guzikTryb }) do
		pigulkaTel(b, 353, 104, o(262 + (i - 1) * 367, 876))
		TelP:napis(b:FindFirstChild("Label"), 40, MIN, { Position = UDim2.fromScale(0.07, 0.2), Size = UDim2.fromScale(0.86, 0.6) })
		TelP:ustaw(b:FindFirstChild("Icon"), { Visible = false })
	end
	-- karta (452 × 752): nagłówek, kafel, rzadkość, BONUS, IN PET PEN, OWNED, dopisek, SELL / MERGE
	TelP:ustaw(karta, { Position = o(1189, 176), Size = o(452, 752) })
	TelP:ustaw(karta:FindFirstChild("Header"), { Position = o(10, 10), Size = o(432, 62) })
	TelP:napis(karta:FindFirstChild("PetName"), 40, MIN, { Position = o(30, 18), Size = o(392, 46) })
	-- Karol 22.12 (zadanie: przegląd gry na telefonie): kafel z lewej, rzadkość obok niego — wiersze zaczynają się wyżej (204, było
	-- 246), więc dopisek o sprzedaży (cena) mieści się nad guzikami; dotąd SELL i MERGE go zasłaniały
	TelP:ustaw(karta:FindFirstChild("Tile"), { Position = o(40, 78), Size = o(120, 120) })
	local licznikK = karta:FindFirstChild("Count")
	TelP:ustaw(licznikK, { Position = o(136, 76), Size = o(68, 48) })
	TelP:napis(licznikK and licznikK:FindFirstChild("Text"), PX, MIN)
	TelP:napis(karta:FindFirstChild("Rarity"), PX, MIN, { Position = o(206, 124), Size = o(226, 46) })
	local y = 204
	for _, n in ipairs({ "Bonus", "Pen", "Owned" }) do
		local f = karta:FindFirstChild(n)
		local h = 122 -- Karol 18.12 (opisy petów): BONUS też w dwóch liniach (było 86 i jedna); dół karty 666 < 686 (MERGE)
		TelP:ustaw(f, { Position = o(20, y), Size = o(412, h) })
		TelP:napis(f and f:FindFirstChild("Label"), PX, MIN, { Position = o(14, 2), Size = o(330, 40) })
		TelP:napis(f and f:FindFirstChild("Text"), PX, MIN, { Position = o(14, 40), Size = o(384, h - 44), TextWrapped = true })
		y += h + 4
	end
	TelP:napis(karta:FindFirstChild("SellHint"), PX, MIN, { Position = o(20, y), Size = o(412, 42) })
	pigulkaTel(guzikSprzedaj, 148, 104)
	TelP:napis(guzikSprzedaj:FindFirstChild("Label"), 40, MIN, { Position = UDim2.fromScale(0.07, 0.2), Size = UDim2.fromScale(0.86, 0.6) })
	pigulkaTel(guzikZaloz, 284, 104, o(300, 690))
	TelP:napis(guzikZaloz:FindFirstChild("Label"), 40, MIN, { Size = UDim2.fromScale(0.86, 0.6) })
	TelP:napis(karta:FindFirstChild("Empty"), PX, MIN, { Position = o(30, 300), Size = o(392, 130), TextWrapped = true })
end

local function ukladTelefonu()
	local tel = CandyOkno.telefon()
	-- Karol 18.12 (zadanie: Pety na telefonie): układ ustawia się tylko przy zmianie ekranu (telefon ↔ komputer)
	if tel == telUklad then
		return
	end
	telUklad = tel
	TelP:przywroc()
	for _, d in ipairs(panel:GetDescendants()) do
		if d:IsA("UITextSizeConstraint") then
			local model = d:GetAttribute("MaxModelu")
			if type(model) ~= "number" then
				model = d.MaxTextSize
				d:SetAttribute("MaxModelu", model)
			end
			d.MaxTextSize = if tel then math.round(model * POWIEKSZ_TEL) else model
		end
	end
	for i = 1, 4 do
		local slot = pas:FindFirstChild("Slot" .. i)
		local l = slot and slot:FindFirstChild("LockText")
		if l and l:IsA("GuiObject") then
			l.Visible = not tel
		end
	end
	local pusta = karta:FindFirstChild("Empty")
	if pusta and pusta:IsA("TextLabel") then
		pusta.TextWrapped = tel
		-- Paweł 21.12 (przegląd okien): na komputerze napis pustej karty miał 6 px (TextScaled pod UIScale okna
		-- ścina napisy, opis w OknoTelefon) — stały rozmiar 26 px projektu z zawijaniem
		if not tel then
			pusta.TextScaled = false
			pusta.TextSize = 26
			pusta.TextWrapped = true
		end
	end
	if tel then
		ukladTelefonuNowy(tel) -- Karol 18.12 (zadanie: Pety na telefonie)
	end
	ulozKomorki() -- plecak ma w tym układzie inny rozmiar
end

local function otworz()
	if otwarte then
		return
	end
	otwarte = true
	ukladTelefonu() -- Karol 17.12 (zadanie: napisy w oknie petów na telefonie, pytanie 246 a)
	gui.Enabled = true
	rysuj()
	task.spawn(wyslij, "stan")
end

podlacz(panel:WaitForChild("CloseButton") :: ImageButton, zamknij);
(gui:WaitForChild("Backdrop") :: TextButton).Activated:Connect(zamknij)
UIS.InputBegan:Connect(function(wejscie, przetworzone)
	if otwarte and not przetworzone and wejscie.KeyCode == Enum.KeyCode.Escape then
		zamknij()
	end
end)

local hud = RS:WaitForChild("HUDButtonPressed", 120)
if hud and hud:IsA("BindableEvent") then
	hud.Event:Connect(function(nazwa)
		if nazwa == "Pets" then
			if otwarte then
				zamknij()
			else
				otworz()
			end
		elseif otwarte then
			zamknij() -- inny przycisk HUD otwiera swoje okno
		end
	end)
end
