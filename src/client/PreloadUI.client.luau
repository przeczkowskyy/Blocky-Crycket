--!strict
--[[
	PreloadUI — wczytuje z wyprzedzeniem wszystkie grafiki interfejsu (Paweł 24.11: przyciski i ramki okien mają się
	pokazywać natychmiast, bez „migania”).

	Dlaczego: ekran ładowania (ReplicatedFirst) wczytuje tylko zawartość ReplicatedStorage. Okna z PlayerGui są
	wyłączone (Enabled = false), więc Roblox ściąga ich obrazki dopiero przy pierwszym otwarciu — okno stało przez
	chwilę puste i grafiki „wskakiwały”. To samo z ikonami ustawianymi z kodu (moduły ID: AssetIds, RaceIcons,
	RacePortraits, ikony przedmiotów…).

	Pomiar 24.11: po samym PreloadAsync obrazki w wyłączonych oknach nadal mają IsLoaded = false — Roblox ściąga plik,
	ale teksturę przygotowuje dopiero przy pierwszym narysowaniu. Dlatego po wczytaniu każdy obrazek jest RAZ rysowany
	jako prawie przezroczysty piksel w rogu ekranu (ScreenGui „PodgrzewanieGrafik”), a potem usuwany.

	agent Karola, 11.12.2026 (Karol: „UI się baguje, jak się ją włącza — nie pojawiają się wszystkie elementy od razu”).
	Pomiar w Play: przy pierwszym otwarciu okna spóźniało się 20 z 26 obrazków ekwipunku, 26 z 29 kuźni, 4 z 4 kowala
	(tła, zakładki, przycisk zamknięcia, sylwetki slotów) — o 0,4–0,5 s w Studio, na telefonie dłużej. Z obrazków
	widocznych w oknach podgrzana była najwyżej co piąta. Trzy przyczyny i co się zmieniło:
	1. Skrypt startuje, zanim okna ze StarterGui trafią do PlayerGui, a nasłuch nowych obiektów ruszał dopiero po
	   zebraniu listy — okna wpadały w tę lukę. Teraz nasłuch rusza PIERWSZY, a lista bierze też wzory okien wprost ze
	   StarterGui (są u gracza od razu).
	2. Części Candy Sky (Shared.CandyKit, Shared.CandyWybor) okna ustawiają z kodu, już po dodaniu obiektu — tego nie
	   widział ani przegląd, ani nasłuch. Teraz oba moduły są na liście, a każdy obrazek GUI zgłasza zmianę swojego
	   Image (także ikony wpisywane później).
	3. Kolejność: najpierw okna, HUD i części Candy (to widać od razu po otwarciu), dopiero potem tabele ikon
	   (przedmioty, pety, umiejętności — kilkaset sztuk). Rysowanie idzie partiami po PARTIA sztuk zamiast wszystkiego
	   naraz, a obrazek, który się nie wczytuje, nie blokuje reszty (zostaje na ekranie podgrzewania jeszcze chwilę).
	Sprawdzone tego samego dnia:
	- raz narysowana tekstura zostaje w pamięci (ponowne narysowanie po 2, 10, 25 i 50 s bez użycia — zawsze w 1–2
	  klatki; wystarczy, że etykieta doczeka IsLoaded), więc etykiet nie trzeba trzymać na stałe;
	- PreloadAsync z samymi adresami („rbxassetid://…”) zgłasza w Studio Failure dla każdego obrazka, choć ten sam
	  obrazek narysowany w etykiecie wczytuje się normalnie — dlatego o gotowości decyduje wyłącznie IsLoaded etykiety,
	  a PreloadAsync dostaje same etykiety i służy tylko do przyspieszenia kolejki (jego wyniku nie czytamy).
	Karol 25.12.2026 (wielki przegląd przed premierą): telefon z zapełnioną pamięcią (Shared.ZasobyGracza.brakMiejsca) nie
	rozgrzewa ikon na zapas ani drugiej rundy okien — wczytają się przy otwarciu okna. Okna i HUD z pierwszej rundy zawsze.
	Stan dla prób: atrybuty tego skryptu Podgrzane, Maruderzy, Partie, Kolejka, Pracuje, Pominiete (ile ikon pominięto).
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local CP = game:GetService("ContentProvider")
local StarterGui = game:GetService("StarterGui")

local player = Players.LocalPlayer
local pg = player:WaitForChild("PlayerGui")
local Zasoby = require(RS:WaitForChild("Shared"):WaitForChild("ZasobyGracza"))

local PARTIA = 120 -- ile obrazków naraz rysujemy (czas partii prawie nie zależy od liczby sztuk — pomiar 11.12)
local BEZ_POSTEPU = 1.5 -- s bez żadnego nowo wczytanego obrazka: partia ustępuje następnej
local LIMIT_PARTII = 20 -- s: najdłuższe czekanie na jedną partię (wolna sieć — dopóki coś przybywa)
local MARUDER = 10 -- s: tyle jeszcze zostaje na ekranie obrazek, który nie zdążył z partią
local CZEKAJ_NA_EKRAN = 40 -- s: ikony czekają na koniec ekranu ładowania najwyżej tyle
local PIERWSZY_WIDOK = { "ClassSelect", "HUD" } -- ekrany ze StarterGui, które gracz widzi zaraz po ładowaniu
local MODULY_OKIEN = { "CandyKit", "CandyWybor" } -- części okien ustawiane z kodu: razem z oknami, przed ikonami
local MODULY_IKON = { "Ikon", "Icon", "Asset", "Portrait", "Race", "Item" } -- tabele z ID (jak dotąd)

local widziane: { [string]: boolean } = {}
local pilne: { string } = {} -- okna, HUD, części Candy
local reszta: { string } = {} -- tabele ikon

-- Karol 17.12 (zadanie: UI na telefonie, miganie przy otwieraniu sklepu): pomiar na telefonie w Studio — po
-- rozgrzaniu ok. 1000 obrazków tła kart sklepu, guziki cen i handlarz (rozgrzane NA POCZĄTKU, z oknami) znów nie
-- były gotowe przy pierwszym otwarciu; ikony rozgrzewane po nich wypchnęły je z pamięci. Dlatego po ikonach obrazki
-- okien, HUD i części Candy rozgrzewają się jeszcze raz (atrybut Powtorka = true, gdy ta druga runda się odbyła).
local oknaWszystkie: { string } = {} -- kopia kolejki „pilne” do drugiej rundy
local ikonyByly, powtorzone = false, false

local function dodaj(lista: { string }, id: any): boolean
	if typeof(id) == "string" and id ~= "" and id ~= "rbxassetid://0" and not widziane[id] then
		widziane[id] = true
		table.insert(lista, id)
		if lista == pilne then
			table.insert(oknaWszystkie, id)
		end
		return true
	end
	return false
end

local function zObiektu(lista: { string }, o: Instance): boolean
	local nowe = false
	if o:IsA("ImageLabel") or o:IsA("ImageButton") then
		nowe = dodaj(lista, (o :: any).Image)
		if o:IsA("ImageButton") then
			nowe = dodaj(lista, (o :: ImageButton).HoverImage) or nowe
			nowe = dodaj(lista, (o :: ImageButton).PressedImage) or nowe
		end
	elseif o:IsA("Decal") or o:IsA("Texture") then
		nowe = dodaj(lista, (o :: any).Texture)
	end
	return nowe
end

local function zTabeli(lista: { string }, t: any, glebokosc: number)
	if glebokosc > 4 or typeof(t) ~= "table" then
		return
	end
	for _, v in pairs(t) do
		if typeof(v) == "string" then
			if v:sub(1, 13) == "rbxassetid://" then
				dodaj(lista, v)
			end
		elseif typeof(v) == "table" then
			zTabeli(lista, v, glebokosc + 1)
		end
	end
end

------------------------------------------------------------ kolejka: partiami, okna przed ikonami
local pominiete = 0
local function nastepnaPartia(): { string }?
	if #pilne == 0 and (#reszta > 0 or (ikonyByly and not powtorzone)) and Zasoby.brakMiejsca() then
		-- telefon ma już pełno: bez ikon na zapas i bez drugiej rundy okien
		pominiete += #reszta
		script:SetAttribute("Pominiete", pominiete)
		table.clear(reszta)
		powtorzone = true
	end
	local zrodlo = if #pilne > 0 then pilne elseif #reszta > 0 then reszta else nil
	if not zrodlo and ikonyByly and not powtorzone then
		-- druga runda okien po ikonach (Karol 17.12, opis przy dodaj)
		powtorzone = true
		script:SetAttribute("Powtorka", true)
		table.move(oknaWszystkie, 1, #oknaWszystkie, 1, pilne)
		zrodlo = if #pilne > 0 then pilne else nil
	end
	if not zrodlo then
		return nil
	end
	if zrodlo == reszta and not ikonyByly then
		-- Karol 25.12 (wielki przegląd przed premierą): kilkaset ikon rusza dopiero po ekranie ładowania — do tego czasu
		-- łącze jest dla pierwszego widoku gracza (sala wyboru albo miasto i HUD)
		local od = os.clock()
		while not player:GetAttribute("LoadingDone") and os.clock() - od < CZEKAJ_NA_EKRAN do
			task.wait(0.2)
		end
		if #pilne > 0 then
			zrodlo = pilne -- w tym czasie doszły obrazki okien: one pierwsze
		end
	end
	if zrodlo == reszta then
		ikonyByly = true
	end
	local ile = #zrodlo
	local n = math.min(PARTIA, ile)
	local czesc = table.move(zrodlo, 1, n, 1, {})
	table.move(zrodlo, n + 1, ile, 1)
	for i = ile, ile - n + 1, -1 do
		zrodlo[i] = nil
	end
	return czesc
end

local ekran: ScreenGui? = nil
local function ekranPodgrzewania(): ScreenGui
	local stary = ekran
	if stary and stary:IsDescendantOf(pg) then
		return stary
	end
	-- Karol 25.12 (wielki przegląd przed premierą): ekran leży w folderze, nie wprost w PlayerGui. Sala wyboru kota i
	-- scenki losowania wyłączają wszystkie ScreenGui gracza (pętla po dzieciach PlayerGui), a obrazek na wyłączonym
	-- ekranie nigdy nie jest gotowy — po szybszym ładowaniu 1466 z 1890 obrazków przepadało właśnie w sali wyboru
	-- (na wolnym telefonie działo się to już wcześniej).
	local folder = Instance.new("Folder")
	folder.Name = "PodgrzewanieGrafik"
	local g = Instance.new("ScreenGui")
	g.Name = "PodgrzewanieGrafik"
	g.ResetOnSpawn = false
	g.DisplayOrder = -1000
	g.IgnoreGuiInset = true
	g.Parent = folder
	folder.Parent = pg
	ekran = g
	return g
end

local podgrzane, maruderzy, partie = 0, 0, 0
local function stan(praca: boolean)
	script:SetAttribute("Podgrzane", podgrzane)
	script:SetAttribute("Maruderzy", maruderzy)
	script:SetAttribute("Partie", partie)
	script:SetAttribute("Kolejka", #pilne + #reszta)
	script:SetAttribute("Pracuje", praca)
end

local function wczytaj(czesc: { string })
	-- każdy obrazek narysowany raz (1 × 1 px, prawie przezroczysty) — tekstura gotowa przed otwarciem okna
	local g = ekranPodgrzewania()
	local etykiety: { ImageLabel } = {}
	for _, id in ipairs(czesc) do
		local l = Instance.new("ImageLabel")
		l.BackgroundTransparency = 1
		l.Size = UDim2.fromOffset(1, 1)
		l.Position = UDim2.fromOffset(0, 0)
		l.ImageTransparency = 0.99
		l.Image = id
		l.Parent = g
		table.insert(etykiety, l)
	end
	-- pierwszeństwo w kolejce zasobów; w osobnym wątku, bo o gotowości decyduje IsLoaded (opis w nagłówku)
	task.spawn(function()
		pcall(function()
			CP:PreloadAsync(etykiety)
		end)
	end)
	local start = os.clock()
	local ostatniPostep, gotowych = start, -1
	while true do
		local n = 0
		for _, l in ipairs(etykiety) do
			if l.IsLoaded then
				n += 1
			end
		end
		local teraz = os.clock()
		if n > gotowych then
			gotowych, ostatniPostep = n, teraz
		end
		if n == #etykiety or teraz - ostatniPostep > BEZ_POSTEPU or teraz - start > LIMIT_PARTII then
			break
		end
		task.wait(0.05)
	end
	for _, l in ipairs(etykiety) do
		if l.IsLoaded then
			l:Destroy()
		else
			-- nie zdążył (wolna sieć) albo nie wczyta się wcale (zły zasób): nie wstrzymuje następnych partii
			maruderzy += 1
			task.delay(MARUDER, function()
				if l.IsLoaded then
					maruderzy -= 1
					podgrzane += 1
				end
				l:Destroy()
				script:SetAttribute("Podgrzane", podgrzane)
				script:SetAttribute("Maruderzy", maruderzy)
			end)
		end
	end
	podgrzane += math.max(gotowych, 0)
	partie += 1
end

local pracuje, zaplanowane = false, false
local function pracuj()
	zaplanowane = false
	if pracuje then
		return
	end
	pracuje = true
	while true do
		local czesc = nastepnaPartia()
		if not czesc then
			break
		end
		stan(true)
		wczytaj(czesc)
	end
	pracuje = false
	stan(false)
end
-- nowe obrazki zwykle przychodzą seriami (okno buduje listę) — jedna partia zamiast osobnej na każdy
local function zaplanuj()
	if not zaplanowane and not pracuje then
		zaplanowane = true
		task.delay(0.1, pracuj)
	end
end

local function sledz(o: Instance)
	if o:IsA("ImageLabel") or o:IsA("ImageButton") then
		(o :: any):GetPropertyChangedSignal("Image"):Connect(function()
			if dodaj(pilne, (o :: any).Image) then
				zaplanuj()
			end
		end)
	end
end

-- 1) nasłuch przed zbieraniem listy: okna dodane w trakcie i później (także po wdrożeniu) niczego nie omijają
pg.DescendantAdded:Connect(function(o)
	if ekran and o.Parent == ekran then
		return -- nasze własne etykiety podgrzewania
	end
	sledz(o)
	if zObiektu(pilne, o) then
		zaplanuj()
	end
end)

-- 2) okna i HUD: wzory ze StarterGui i to, co już jest w PlayerGui (także okna wyłączone)
for _, nazwa in ipairs(PIERWSZY_WIDOK) do -- (Karol 25.12) pierwsza partia = to, co gracz zobaczy najpierw
	local g = StarterGui:FindFirstChild(nazwa)
	if g then
		for _, o in ipairs(g:GetDescendants()) do
			zObiektu(pilne, o)
		end
	end
end
for _, o in ipairs(StarterGui:GetDescendants()) do
	zObiektu(pilne, o)
end
for _, o in ipairs(pg:GetDescendants()) do
	sledz(o)
	zObiektu(pilne, o)
end
zaplanuj() -- okna ruszają od razu; moduły niżej dopisują się do kolejki w trakcie

-- 3) ID z modułów w Shared (tylko te, które wyglądają na tabele z ID — inne moduły pomijamy, żeby nic nie odpalać)
local function pasuje(nazwa: string, wzorce: { string }): boolean
	for _, w in ipairs(wzorce) do
		if nazwa:find(w, 1, true) then
			return true
		end
	end
	return false
end
local shared = RS:FindFirstChild("Shared")
if shared then
	-- Paweł 22.12 (uwaga Karola: „jakość pikseli na drzewkach za późno się ładuje”): ikony heksów były tylko wśród ikon
	-- („reszta”), więc następne partie wypychały je z pamięci i druga runda ich nie wracała — przy pierwszym otwarciu
	-- drzewka ładowały się od nowa (ok. 0,4 s w Studio). Teraz idą z oknami: na początku i jeszcze raz po ikonach.
	local drzewko = shared:FindFirstChild("SkillTreeIcons")
	local okD, ikonyD = pcall(function()
		return require(drzewko :: ModuleScript) :: any
	end)
	if okD and type(ikonyD) == "table" then
		for nazwa, id in pairs(ikonyD) do
			if type(nazwa) == "string" and (nazwa:sub(1, 3) == "Hex" or nazwa == "Gem") then
				dodaj(pilne, id)
			end
		end
	end
	for _, m in ipairs(shared:GetDescendants()) do
		if m:IsA("ModuleScript") then
			local ok, nazwa = pcall(function()
				return m.Name
			end)
			local lista = if not ok then nil
				elseif pasuje(nazwa, MODULY_OKIEN) then pilne
				elseif pasuje(nazwa, MODULY_IKON) then reszta
				else nil
			if lista then
				local ok2, t = pcall(require, m)
				if ok2 then
					zTabeli(lista, t, 0)
				end
			end
		end
	end
end
-- 4) Karol 19.12 (zadanie: uwagi z gry na telefonie, „grafiki, banery, dymki wolno się wczytują — przez parę sekund są
-- rozpikselowane”): obrazy wpisane w skrypty klienta i moduły pakietów świata (walka, poradnik, potwory, pety), które
-- leżą w Workspace albo w samych skryptach — lista generowana przez tools/grafiki_do_wczytania.py
if shared then
	local m = shared:FindFirstChild("GrafikiDoWczytania")
	if m and m:IsA("ModuleScript") then
		local ok, t = pcall(require, m)
		if ok and typeof(t) == "table" then
			zTabeli(pilne, (t :: any).pilne, 0)
			zTabeli(reszta, (t :: any).reszta, 0)
		end
	end
end
zaplanuj()
