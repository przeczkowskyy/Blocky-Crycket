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

	Dane i polecenia: ReplicatedStorage.OknoPetow (src/server/OknoPetow.server.luau; serwer petów Karola).
	Ikony: Shared.IkonyPetow, ramki i kolory rzadkości: Shared.CandyKit, liczby: Shared.Liczby (D-252).
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TS = game:GetService("TweenService")
local UIS = game:GetService("UserInputService")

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
	Gwiazdki = { kafel = function() end, karta = function() end, prosba = function() end }
end

CandyOkno.dopasuj(panel) -- okno w pikselach projektu, zmniejszane do ekranu razem z obrysami i ramkami

local RZADKOSC = { pospolity = "common", zwykly = "uncommon", rzadki = "rare", epicki = "epic", legendarny = "legendary" }
local SLOTOW_PLECAKA = 18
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

local function zalozonyW(petId: string): number?
	if stan and stan.ok then
		if stan.pierwszy == petId then
			return 1
		elseif stan.drugi == petId then
			return 2
		end
	end
	return nil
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
		ikonaTryb.Visible = not trybSprzedazy
	end
end

local function rysujGore()
	local s = stan
	local ok = s ~= nil and s.ok
	local otwartych: number = if ok and type(s.sloty) == "number" then s.sloty else 2
	local zal = { if ok then s.pierwszy else nil, if ok then s.drugi else nil }
	local ile = 0
	for i = 1, 4 do
		local slot = slotyGory[i]
		local p = if i <= otwartych then wiersz(zal[i]) else nil
		ustawKafel(slot, p)
		obraz(slot, "Lock").Visible = i > otwartych
		napis(slot, "LockText").Text = if i > otwartych then "LOCKED" else ""
		if p then
			ile += 1
		end
	end
	for i = 1, 2 do
		local ramka = pas:WaitForChild("Bonus" .. i) :: Frame
		local p = wiersz(zal[i])
		ramka.Visible = p ~= nil
		if p then
			-- pet ze slotu 2 na razie tylko chodzi za graczem, premii nie daje (serwer petów, 29.11)
			napis(ramka, "Text").Text = if i == 1 then waluta(if p.krotko and p.krotko ~= "" then p.krotko else (p.skill or ""))
				else p.nazwa .. ": bonus coming soon"
			local obrys = ramka:FindFirstChildOfClass("UIStroke")
			if obrys then
				obrys.Color = kolor(p)
			end
		end
	end
	napis(panel:WaitForChild("Equipped"), "Text").Text = string.format("EQUIPPED %d/%d", ile, otwartych)
	napis(panel:WaitForChild("Capacity"), "Text").Text = if not ok then "0" elseif s.limit then string.format("%d / %d", s.razem, s.limit)
		else tostring(s.razem)
end

local function rysujPlecak()
	local s = stan
	local ok = s ~= nil and s.ok
	for i = 1, SLOTOW_PLECAKA do
		local kom = komorki[i]
		local p = if ok then s.pety[i] else nil
		ustawKafel(kom:WaitForChild("Tile"), p)
		Gwiazdki.kafel(kom:WaitForChild("Tile"), if p then p.gwiazdki else 0) -- D-286
		napis(kom, "PetName").Text = if p then string.upper(p.nazwa) else ""
		local licznik = kom:WaitForChild("Count") :: Frame
		licznik.Visible = p ~= nil and p.kopie > 1
		napis(licznik, "Text").Text = if p then "x" .. p.kopie else ""
		obraz(kom, "Mark").Visible = p ~= nil and zalozonyW(p.pet) ~= nil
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
		poswiata.Visible = if trybSprzedazy then zaznaczone[p.pet] ~= nil else p.pet == wybrany
		poswiata.BackgroundColor3 = if trybSprzedazy then CZERWONY else ZOLTY
	end
end

local TRESC_KARTY = { "Header", "PetName", "Tile", "Rarity", "Bonus", "Pen", "Owned", "SellHint", "SellButton", "EquipButton" }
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
	napis(karta:WaitForChild("Bonus"), "Text").Text = waluta(if p.krotko and p.krotko ~= "" then p.krotko else (p.skill or ""))
	local dochod = (string.gsub(p.rybki or "", "/s", " fish / s"))
	napis(karta:WaitForChild("Pen"), "Text").Text = if p.wZagrodzie then dochod .. "  (in the pen now)" else dochod
	local w = zalozonyW(p.pet)
	napis(karta:WaitForChild("Owned"), "Text").Text = string.format("%d %s, %s", p.kopie, if p.kopie == 1 then "copy" else "copies",
		if w then "equipped" else "none equipped")
	Gwiazdki.karta(karta:WaitForChild("Owned") :: Frame, p) -- D-286: MERGE (3 kopie → gwiazdka)
	local n, powod = doSprzedazy(p)
	napis(karta, "SellHint").Text = if n > 0 then "Sell one copy: " .. Liczby.skrot(p.sprzedaz or 0)
		elseif powod == "EQUIPPED" then "Equipped pet keeps its last copy"
		else "Pet in the pen keeps its last copy"
	napis(guzikSprzedaj, "Label").Text = if os.clock() < potwierdzenieKarty then "SURE?" else "SELL"
	napis(guzikZaloz, "Label").Text = if w then "UNEQUIP" else "EQUIP"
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

------------------------------------------------------------------ kliknięcia
for i, slot in ipairs(slotyGory) do
	slot.Activated:Connect(function()
		local otwartych: number = if stan and stan.ok and type(stan.sloty) == "number" then stan.sloty else 2
		if i > otwartych then
			powiedz("This slot unlocks later in the game")
			return
		end
		local id = if stan and stan.ok then (if i == 1 then stan.pierwszy else stan.drugi) else nil
		if id and not trybSprzedazy then
			wybrany = id
			potwierdzenieKarty = 0
			rysuj()
		elseif not id then
			powiedz("Pick a pet below and press EQUIP")
		end
	end)
end

for i, kom in ipairs(komorki) do
	kom.Activated:Connect(function()
		local p = if stan and stan.ok then stan.pety[i] else nil
		if not p then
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

podlacz(guzikZaloz, function()
	local p = wiersz(wybrany)
	if not p then
		return
	end
	local w = zalozonyW(p.pet)
	if w then
		wyslij("zdejmij", w)
	else
		wyslij("zaloz", p.pet)
	end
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
	wyjdzZTrybu() -- okno zawsze otwiera się w zwykłym trybie
	potwierdzenieKarty = 0
	powiedz(nil)
end

local function otworz()
	if otwarte then
		return
	end
	otwarte = true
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
