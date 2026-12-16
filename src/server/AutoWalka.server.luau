--[[
	AutoWalka — seria auto-walki w krainach (D-287, Karol 16.12.2026, pytanie 209 wariant a; agent Karola).

	Zasady (decyduje tylko serwer; klient prosi o „start” i „stop” i prowadzi postać do potwora):
		• odblokowanie: węzeł drzewka AUTO FIGHT (atrybut gracza ST_AutoFight = długość serii, 20; węzeł kupuje się po
		  pierwszym Strażniku — PokonalStraznikaLasu) albo przepustka AUTO PASS (atrybut AutoPass = true) — seria bez limitu;
		• w serii nie ma pomijania walk (SerwerWalki2 odmawia „auto”), okno wyniku zamyka się samo;
		• seria staje: po przegranej, po limicie serii, na prośbę gracza; walka z gatunkiem, którego składnik ma już
		  limit kuźni (pełny plecak), jest odrzucana, a klient kończy serię, gdy nie ma już żadnego celu;
		• nigdy Strażnik (pilnuje też SerwerPotworow); pierwsze 5 wygranych z każdym gatunkiem gracz robi sam — licznik
		  wygranych w profilu (StanGracza/Sygnaly/DanePakietu, pakiet "autowalka": { w = { [gatunek] = n } }).

	Atrybuty gracza (pisze tylko ten skrypt): AutoWalka (seria trwa), AutoLicznik, AutoLimit (0 = bez limitu),
	AutoPowod (powód ostatniego końca serii), AutoDostepna (limit serii, gdy odblokowana; nil = zablokowana),
	AutoGatunki (gatunki z ≥ 5 wygranymi, po przecinku), AutoPelne (gatunki z pełnym składnikiem).

	Zdalne: ReplicatedStorage/AutoWalkaZdalna (RemoteFunction):
		"start"         → { ok = true, limit } | { ok = false, powod = "zablokowana" | "za_szybko" }
		"stop", powod?  → { ok = true }   (powód z zamkniętej listy POWODY_KLIENTA; inny = "gracz")
	Sygnał serwera: ServerStorage/AutoWalka/Sprawdz (BindableFunction) — SerwerPotworow przed walką z serii:
		Invoke(gracz, { gatunek, zrodlo }) → { ok = true } | { ok = false, powod = "wylaczona" | "koniec_serii" |
		"nowy_gatunek" | "pelny_plecak" }
	Licznik serii i stop po przegranej: sygnał Sygnaly/WynikWalki kontenerów krain (pole auto = true).

	Przepustka: SklepRobuxDane, pozycja "autopass" — produkt = 0 (jeszcze nie ma Game Passa w Roblox, D-288), więc
	atrybut AutoPass ustawia dziś tylko próba w Studio. Po założeniu Game Passa wystarczy wpisać jego numer w danych.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local MarketplaceService = game:GetService("MarketplaceService")

local WYGRANYCH_DO_AUTO = 5
local PAKIET = "autowalka"
local KRAINY = { LasPasGra = true, BagnoPasGra = true, DzunglaPasGra = true, LasPotwory = true }
local POWODY_KLIENTA = { gracz = true, brak_celu = true, nowe_gatunki = true, pelny_plecak = true }
local ODSTEP_PROSB = 0.4
local BEZ_STANU_S = 15
local BEZ_ZAPISU_S = 2
local ATR_STRAZNIK = "PokonalStraznikaLasu"
local ATR_DRZEWKO = "ST_AutoFight"
local ATR_PASS = "AutoPass"
local P = "[AutoWalka] "

------------------------------------------------------------ obiekty
local zdalna = RS:FindFirstChild("AutoWalkaZdalna")
if not zdalna then
	zdalna = Instance.new("RemoteFunction")
	zdalna.Name = "AutoWalkaZdalna"
	zdalna.Parent = RS
end
local folder = ServerStorage:FindFirstChild("AutoWalka")
if not folder then
	folder = Instance.new("Folder")
	folder.Name = "AutoWalka"
	folder.Parent = ServerStorage
end
local sprawdz = folder:FindFirstChild("Sprawdz")
if not sprawdz then
	sprawdz = Instance.new("BindableFunction")
	sprawdz.Name = "Sprawdz"
	sprawdz.Parent = folder
end

local wygrane: { [Player]: { [string]: number } } = {}
local wczytany: { [Player]: boolean } = {}
local ostatnio: { [Player]: number } = {}

------------------------------------------------------------ stan gracza Karola (jak SkillTree.server)
local function sygnalStanu(nazwa: string): BindableFunction?
	local k = workspace:FindFirstChild("StanGracza")
	if not k or k:GetAttribute("Wygenerowane") ~= true or k:GetAttribute("SerwerStanuGotowy") ~= true then
		return nil
	end
	local sy = k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild(nazwa)
	return if f and f:IsA("BindableFunction") then f else nil
end

local function wolaj(nazwa: string, ...: any): any
	local f = sygnalStanu(nazwa)
	if not f then
		return nil
	end
	local args = table.pack(...)
	local ok, w = pcall(function()
		return f:Invoke(table.unpack(args, 1, args.n))
	end)
	if not ok then
		warn(P .. "StanGracza/" .. nazwa .. ": " .. tostring(w))
		return nil
	end
	return w
end

------------------------------------------------------------ odblokowanie
-- limit serii (0 = bez limitu) albo nil, gdy auto-walka jest zablokowana
local function limitSerii(gracz: Player): number?
	if gracz:GetAttribute(ATR_PASS) == true then
		return 0
	end
	local st = gracz:GetAttribute(ATR_DRZEWKO)
	if type(st) == "number" and st >= 1 and gracz:GetAttribute(ATR_STRAZNIK) == true then
		return math.floor(st)
	end
	return nil
end

local function publikujDostepnosc(gracz: Player)
	gracz:SetAttribute("AutoDostepna", limitSerii(gracz))
end

------------------------------------------------------------ wygrane z gatunkami (5 własnych, potem AUTO)
local function publikujGatunki(gracz: Player)
	local lista = {}
	for gat, n in wygrane[gracz] or {} do
		if n >= WYGRANYCH_DO_AUTO then
			table.insert(lista, gat)
		end
	end
	table.sort(lista)
	gracz:SetAttribute("AutoGatunki", table.concat(lista, ","))
end

local function zapiszWygrane(gracz: Player)
	if not wczytany[gracz] then
		return -- profil jeszcze się wczytuje: zapis po wczytaniu (scalenie niżej)
	end
	local w = wolaj("DanePakietu", "zapisz", gracz, PAKIET, { w = table.clone(wygrane[gracz] or {}) })
	if type(w) == "table" and w.ok == false then
		warn(P .. "zapis wygranych: " .. tostring(w.powod))
	end
end

------------------------------------------------------------ pełny składnik (limit kuźni)
local daneKuzni: any = nil
local function kuznia(): any
	if daneKuzni then
		return daneKuzni
	end
	local k = workspace:FindFirstChild("Kuznia")
	local m = k and k:FindFirstChild("Moduly")
	local mod = m and m:FindFirstChild("DaneKuzni")
	if not mod or not mod:IsA("ModuleScript") then
		return nil
	end
	local ok, D = pcall(require, mod)
	if ok and type(D) == "table" and type(D.gatunki) == "table" and type(D.skladnikMaks) == "number" then
		daneKuzni = D
	end
	return daneKuzni
end

local function pelneGatunki(gracz: Player): { [string]: boolean }
	local pelne = {}
	local D = kuznia()
	if not D then
		return pelne
	end
	local pk = wolaj("DanePakietu", "czytaj", gracz, (D.stan and D.stan.pakiet) or "kuznia")
	local sk = type(pk) == "table" and pk.skladniki
	if type(sk) ~= "table" then
		return pelne
	end
	for gat, sid in D.gatunki do
		local n = sk[sid]
		if type(n) == "number" and n >= D.skladnikMaks then
			pelne[gat] = true
		end
	end
	return pelne
end

local function publikujPelne(gracz: Player): { [string]: boolean }
	local pelne = pelneGatunki(gracz)
	local lista = {}
	for gat in pelne do
		table.insert(lista, gat)
	end
	table.sort(lista)
	gracz:SetAttribute("AutoPelne", table.concat(lista, ","))
	return pelne
end

------------------------------------------------------------ seria
local function zakoncz(gracz: Player, powod: string)
	if gracz:GetAttribute("AutoWalka") == true then
		gracz:SetAttribute("AutoPowod", powod)
		gracz:SetAttribute("AutoWalka", false)
		print(string.format("%sseria skończona (%s) po %d walkach", P, powod, gracz:GetAttribute("AutoLicznik") or 0))
	end
end

local function start(gracz: Player): any
	local limit = limitSerii(gracz)
	if limit == nil then
		return { ok = false, powod = "zablokowana" }
	end
	if gracz:GetAttribute("AutoWalka") ~= true then
		gracz:SetAttribute("AutoLicznik", 0)
		gracz:SetAttribute("AutoLimit", limit)
		gracz:SetAttribute("AutoPowod", nil)
		publikujGatunki(gracz)
		publikujPelne(gracz)
		gracz:SetAttribute("AutoWalka", true)
	end
	return { ok = true, limit = gracz:GetAttribute("AutoLimit") }
end

zdalna.OnServerInvoke = function(gracz: Player, polecenie: any, powod: any)
	local teraz = os.clock()
	if ostatnio[gracz] and teraz - ostatnio[gracz] < ODSTEP_PROSB then
		return { ok = false, powod = "za_szybko" }
	end
	ostatnio[gracz] = teraz
	if polecenie == "start" then
		return start(gracz)
	elseif polecenie == "stop" then
		zakoncz(gracz, if type(powod) == "string" and POWODY_KLIENTA[powod] then powod else "gracz")
		return { ok = true }
	end
	return { ok = false, powod = "zly_wybor" }
end

sprawdz.OnInvoke = function(gracz: any, info: any)
	if typeof(gracz) ~= "Instance" or not gracz:IsA("Player") or type(info) ~= "table" or type(info.gatunek) ~= "string" then
		return { ok = false, powod = "wylaczona" }
	end
	if gracz:GetAttribute("AutoWalka") ~= true then
		return { ok = false, powod = "wylaczona" }
	end
	if limitSerii(gracz) == nil then
		zakoncz(gracz, "zablokowana")
		return { ok = false, powod = "wylaczona" }
	end
	local limit = gracz:GetAttribute("AutoLimit")
	local n = gracz:GetAttribute("AutoLicznik") or 0
	if type(limit) == "number" and limit > 0 and n >= limit then
		zakoncz(gracz, "koniec_serii")
		return { ok = false, powod = "koniec_serii" }
	end
	if ((wygrane[gracz] or {})[info.gatunek] or 0) < WYGRANYCH_DO_AUTO then
		return { ok = false, powod = "nowy_gatunek" }
	end
	if publikujPelne(gracz)[info.gatunek] then
		return { ok = false, powod = "pelny_plecak" }
	end
	return { ok = true }
end

-- po każdej przyjętej walce w krainie (sygnał WynikWalki serwera potworów)
local function poWalce(gracz: any, info: any)
	if typeof(gracz) ~= "Instance" or not gracz:IsA("Player") or type(info) ~= "table" then
		return
	end
	local gat = info.gatunek
	if info.wynik == "wygrana" and type(gat) == "string" and info.straznik ~= true then
		local w = wygrane[gracz] or {}
		wygrane[gracz] = w
		if (w[gat] or 0) < WYGRANYCH_DO_AUTO then
			w[gat] = (w[gat] or 0) + 1
			publikujGatunki(gracz)
			zapiszWygrane(gracz)
		end
	end
	if info.auto == true and gracz:GetAttribute("AutoWalka") == true then
		local n = (gracz:GetAttribute("AutoLicznik") or 0) + 1
		gracz:SetAttribute("AutoLicznik", n)
		local limit = gracz:GetAttribute("AutoLimit")
		if info.wynik ~= "wygrana" then
			zakoncz(gracz, "przegrana")
		elseif type(limit) == "number" and limit > 0 and n >= limit then
			zakoncz(gracz, "koniec_serii")
		end
		-- składnik z tej walki dopisuje kuźnia na tym samym sygnale — pełne gatunki sprawdzamy chwilę później
		task.delay(1, function()
			if gracz.Parent then
				publikujPelne(gracz)
			end
		end)
	end
end

------------------------------------------------------------ mostek: sygnały WynikWalki krain
local mostki: { [Instance]: RBXScriptConnection } = {}
local function podlacz(k: Instance)
	if not KRAINY[k.Name] then
		return
	end
	local sy = k:WaitForChild("Sygnaly", 15)
	local e = sy and sy:WaitForChild("WynikWalki", 15)
	if not e or not e:IsA("BindableEvent") or mostki[e] then
		return
	end
	mostki[e] = (e :: BindableEvent).Event:Connect(poWalce)
	e.Destroying:Connect(function()
		local c = mostki[e]
		if c then
			c:Disconnect()
		end
		mostki[e] = nil
	end)
end
for _, k in workspace:GetChildren() do
	task.spawn(podlacz, k)
end
workspace.ChildAdded:Connect(function(k)
	task.spawn(podlacz, k)
end)

------------------------------------------------------------ przepustka AUTO PASS (Game Pass, gdy będzie numer)
local function numerPrzepustki(): number
	local ok, Dane = pcall(function()
		return require(RS:WaitForChild("Shared"):WaitForChild("SklepRobuxDane"))
	end)
	if not ok or type(Dane) ~= "table" then
		return 0
	end
	-- pozycja w oknie sklepu (Dane.Sekcje) albo jeszcze poza nim (Dane.Wkrotce, do wyboru listy D-288)
	local listy = { Dane.Wkrotce or {} }
	for _, s in Dane.Sekcje or {} do
		table.insert(listy, s.pozycje or {})
	end
	for _, lista in listy do
		for _, p in lista do
			if p.id == "autopass" and type(p.produkt) == "number" then
				return p.produkt
			end
		end
	end
	return 0
end
local PRZEPUSTKA = numerPrzepustki()

local function sprawdzPrzepustke(gracz: Player)
	if PRZEPUSTKA <= 0 then
		return -- Game Passa jeszcze nie ma (D-288): AutoPass zostaje taki, jak go ustawiła próba
	end
	local ok, ma = pcall(MarketplaceService.UserOwnsGamePassAsync, MarketplaceService, gracz.UserId, PRZEPUSTKA)
	if ok and ma == true then
		gracz:SetAttribute(ATR_PASS, true)
	end
end
MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(gracz: Player, id: number, kupil: boolean)
	if kupil and PRZEPUSTKA > 0 and id == PRZEPUSTKA then
		gracz:SetAttribute(ATR_PASS, true)
	end
end)

------------------------------------------------------------ gracze
local function czekajNaProfil(gracz: Player)
	local t0 = os.clock()
	local bezAtrybutuOd: number? = nil
	while gracz.Parent do
		if not sygnalStanu("DanePakietu") then
			if os.clock() - t0 > BEZ_STANU_S then
				return
			end
		else
			local w = gracz:GetAttribute("StanGraczaWczytany")
			if w == true then
				return
			elseif w == nil then
				bezAtrybutuOd = bezAtrybutuOd or os.clock()
				if os.clock() - (bezAtrybutuOd :: number) >= BEZ_ZAPISU_S then
					return
				end
			else
				bezAtrybutuOd = nil
			end
		end
		task.wait(0.25)
	end
end

local function init(gracz: Player)
	gracz:SetAttribute("AutoWalka", false)
	for _, a in { ATR_DRZEWKO, ATR_STRAZNIK, ATR_PASS } do
		gracz:GetAttributeChangedSignal(a):Connect(function()
			publikujDostepnosc(gracz)
		end)
	end
	publikujDostepnosc(gracz)
	task.spawn(sprawdzPrzepustke, gracz)
	czekajNaProfil(gracz)
	if not gracz.Parent then
		return
	end
	local zapisane = wolaj("DanePakietu", "czytaj", gracz, PAKIET)
	local w = wygrane[gracz] or {}
	local zmiana = false
	if type(zapisane) == "table" and type(zapisane.w) == "table" then
		for gat, n in zapisane.w do
			if type(gat) == "string" and type(n) == "number" and n == n then
				local v = math.clamp(math.floor(n), 0, WYGRANYCH_DO_AUTO)
				if v > (w[gat] or 0) then
					w[gat] = v
				elseif (w[gat] or 0) > v then
					zmiana = true -- wygrane w czasie wczytywania: zapis po scaleniu
				end
			end
		end
	elseif next(w) ~= nil then
		zmiana = true
	end
	wygrane[gracz] = w
	wczytany[gracz] = true
	publikujGatunki(gracz)
	if zmiana then
		zapiszWygrane(gracz)
	end
end

Players.PlayerAdded:Connect(function(g)
	task.spawn(init, g)
end)
for _, g in Players:GetPlayers() do
	task.spawn(init, g)
end
Players.PlayerRemoving:Connect(function(g)
	wygrane[g] = nil
	wczytany[g] = nil
	ostatnio[g] = nil
end)
