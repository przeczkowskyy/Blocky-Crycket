--[[
	AutoWalka — seria auto-walki w krainach (D-287, Karol 16.12.2026, pytanie 209 wariant a; agent Karola).

	Zasady (decyduje tylko serwer; klient prosi o „start” i „stop” i prowadzi postać do potwora):
		• odblokowanie: TYLKO przepustka AUTO PASS za Robuxy (atrybut gracza AutoPass = true) — seria bez limitu
		  (D-291, Karol 16.12.2026: węzeł AUTO FIGHT w drzewku i seria 20 walk wypadły);
		• w serii nie ma pomijania walk (SerwerWalki2 odmawia „auto”), okno wyniku zamyka się samo;
		• seria staje: po przegranej, po limicie serii, na prośbę gracza; walka z gatunkiem, którego składnik ma już
		  limit kuźni (pełny plecak), jest odrzucana, a klient kończy serię, gdy nie ma już żadnego celu;
		• nigdy Strażnik (pilnuje też SerwerPotworow); licznik własnych wygranych z gatunkiem (od D-303 próg 0, auto od pierwszej walki) — licznik
		  wygranych w profilu (StanGracza/Sygnaly/DanePakietu, pakiet "autowalka": { w = { [gatunek] = n } }).

	Atrybuty gracza (pisze tylko ten skrypt): AutoWalka (seria trwa), AutoLicznik, AutoLimit (0 = bez limitu),
	AutoPowod (powód ostatniego końca serii), AutoDostepna (limit serii, gdy odblokowana; nil = zablokowana),
	AutoGatunki (gatunki z ≥ 5 wygranymi, po przecinku), AutoPelne (gatunki z pełnym składnikiem), AutoWygrane
	(18.12: „gatunek:n” po przecinku — wygrane z każdym gatunkiem, najwyżej 5; podpowiedź przycisku AUTO).

	Zdalne: ReplicatedStorage/AutoWalkaZdalna (RemoteFunction):
		"start"         → { ok = true, limit } | { ok = false, powod = "zablokowana" | "za_szybko" }
		"stop", powod?  → { ok = true }   (powód z zamkniętej listy POWODY_KLIENTA; inny = "gracz")
		"tempo", n      → { ok = true, tempo } | { ok = false, powod = "zle_tempo" | "zablokowane" | "za_szybko" }
		                  (D-291, Karol 16.12.2026 „tak”: wybrane tempo walki 1–4 zostaje w zapisie gracza; serwer
		                  przyjmuje tylko tempo odblokowane w drzewku, 1 + ST_BattleSpeed; pakiet "autowalka" pole t)
	Atrybut TempoWalki (pisze tylko ten skrypt): tempo z zapisu po naprawie (liczba całkowita 1–4, inaczej brak).
	Klient (OdtwarzaczWalki2) gra najwyżej tempo odblokowane, więc tempo powyżej odblokowanego daje najwyższe
	odblokowane, a brak atrybutu — ×1.
	Sygnał serwera: ServerStorage/AutoWalka/Sprawdz (BindableFunction) — SerwerPotworow przed walką z serii:
		Invoke(gracz, { gatunek, zrodlo }) → { ok = true } | { ok = false, powod = "wylaczona" | "koniec_serii" |
		"nowy_gatunek" | "pelny_plecak" }
	Licznik serii i stop po przegranej: sygnał Sygnaly/WynikWalki kontenerów krain (pole auto = true).

	Przepustka: SklepRobuxDane, pozycja "autopass" — prawdziwy Game Pass od 18.12.2026 (Karol: „sklep Robux, tak aby
	faktycznie już można było w nim kupić”). Posiadanie i zakup sprawdza src/server/Przepustki (D-291: wspólny dla
	AUTO PASS i SKIP PASS) i ustawia atrybut AutoPass; okno zakupu otwiera src/server/SklepRobux.
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

-- Karol 19.12 (pytanie 252 (a), auto-akcept nocny wg D-301, D-303): z AUTO PASS auto-walka od pierwszej walki z każdym
-- gatunkiem (było 5 własnych wygranych, D-287/D-291); Strażnicy dalej tylko ręcznie. Klient czyta atrybut AutoWymagane
local WYGRANYCH_DO_AUTO = 0
local PAKIET = "autowalka"
-- Karol 18.12 (zadanie: otwarcie Pustyni, D-302): PustyniaPasGra — ten sam kod potworów co trzy krainy wyżej
local KRAINY = { LasPasGra = true, BagnoPasGra = true, DzunglaPasGra = true, PustyniaPasGra = true, GoryPasGra = true, LasPotwory = true }
local POWODY_KLIENTA = { gracz = true, brak_celu = true, nowe_gatunki = true, pelny_plecak = true }
local ODSTEP_PROSB = 0.4
local BEZ_STANU_S = 15
local BEZ_ZAPISU_S = 2
local ATR_PASS = "AutoPass"
local ATR_TEMPO = "TempoWalki"
local TEMPO_MAKS = 4
local ODSTEP_TEMPA = 0.2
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
local tempo: { [Player]: number } = {} -- D-291: wybrane tempo walki (zapis: pakiet "autowalka", pole t)
local ostatnioTempo: { [Player]: number } = {}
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
-- limit serii (0 = bez limitu) albo nil, gdy auto-walka jest zablokowana.
-- D-291, agent Karola 16.12: tylko przepustka AUTO PASS — bez limitu serii (zasady stopu D-287 zostają)
local function limitSerii(gracz: Player): number?
	if gracz:GetAttribute(ATR_PASS) == true then
		return 0
	end
	return nil
end

local function publikujDostepnosc(gracz: Player)
	gracz:SetAttribute("AutoDostepna", limitSerii(gracz))
end

------------------------------------------------------------ wygrane z gatunkami (5 własnych, potem AUTO)
local function publikujGatunki(gracz: Player)
	local lista, liczby = {}, {}
	for gat, n in wygrane[gracz] or {} do
		if n >= WYGRANYCH_DO_AUTO then
			table.insert(lista, gat)
		end
		table.insert(liczby, gat .. ":" .. tostring(math.clamp(math.floor(n), 0, WYGRANYCH_DO_AUTO)))
	end
	table.sort(lista)
	table.sort(liczby)
	gracz:SetAttribute("AutoGatunki", table.concat(lista, ","))
	gracz:SetAttribute("AutoWymagane", WYGRANYCH_DO_AUTO) -- D-303: 0 = bez warunku własnych wygranych
	-- Karol 18.12 (zadanie: auto-walka): wygrane z każdym gatunkiem (do 5) — przycisk AUTO od razu mówi, ile brakuje
	gracz:SetAttribute("AutoWygrane", table.concat(liczby, ","))
end

local function zapiszWygrane(gracz: Player)
	if not wczytany[gracz] then
		return -- profil jeszcze się wczytuje: zapis po wczytaniu (scalenie niżej)
	end
	local w = wolaj("DanePakietu", "zapisz", gracz, PAKIET, { w = table.clone(wygrane[gracz] or {}), t = tempo[gracz] })
	if type(w) == "table" and w.ok == false then
		warn(P .. "zapis wygranych: " .. tostring(w.powod))
	end
end

------------------------------------------------------------ tempo walki (D-291, zapis wyboru gracza)
-- tempo z zapisu albo od klienta → liczba całkowita 1–4 albo nil
local function naprawTempo(v: any): number?
	if type(v) ~= "number" or v ~= v or v ~= math.floor(v) or v < 1 or v > TEMPO_MAKS then
		return nil
	end
	return v
end

-- najszybsze tempo odblokowane w drzewku (1 + ST_BattleSpeed, jak OdtwarzaczWalki2 i SerwerPotworow)
local function tempoOdblokowane(gracz: Player): number
	local st = tonumber(gracz:GetAttribute("ST_BattleSpeed")) or 0
	return 1 + math.clamp(math.floor(st), 0, TEMPO_MAKS - 1)
end

local function ustawTempo(gracz: Player, n: any): any
	local t = naprawTempo(n)
	if t == nil then
		return { ok = false, powod = "zle_tempo" }
	end
	if t > tempoOdblokowane(gracz) then
		return { ok = false, powod = "zablokowane" }
	end
	local teraz = os.clock()
	if ostatnioTempo[gracz] and teraz - ostatnioTempo[gracz] < ODSTEP_TEMPA then
		return { ok = false, powod = "za_szybko" }
	end
	ostatnioTempo[gracz] = teraz
	if tempo[gracz] ~= t then
		tempo[gracz] = t
		gracz:SetAttribute(ATR_TEMPO, t)
		zapiszWygrane(gracz) -- przed wczytaniem profilu zapis czeka; init scala wybór z tej sesji
	end
	return { ok = true, tempo = t }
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
	if polecenie == "tempo" then
		return ustawTempo(gracz, powod) -- własny odstęp: szybkie przełączanie ×2 → ×3 nie blokuje „start”/„stop”
	end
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
	gracz:GetAttributeChangedSignal(ATR_PASS):Connect(function()
		publikujDostepnosc(gracz)
	end)
	publikujDostepnosc(gracz)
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
	-- D-291: tempo z zapisu (naprawione); wybór z tej sesji (przed wczytaniem) wygrywa i trafia do zapisu
	local zapisaneTempo = if type(zapisane) == "table" then naprawTempo(zapisane.t) else nil
	if tempo[gracz] ~= nil then
		if tempo[gracz] ~= zapisaneTempo then
			zmiana = true
		end
	elseif zapisaneTempo ~= nil then
		tempo[gracz] = zapisaneTempo
		gracz:SetAttribute(ATR_TEMPO, zapisaneTempo)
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
	tempo[g] = nil
	ostatnioTempo[g] = nil
end)
