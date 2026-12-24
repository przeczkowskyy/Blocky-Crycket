if not game:GetService("RunService"):IsStudio() then
	return {}
end
--[[
	SerwerTestow — narzędzia testowe panelu admina po stronie serwera (ModuleScript, wczytuje go SerwerPanelu TYLKO
	w Studio; Paweł 24.12.2026). Uprawnienia, limit zapytań i pcall są w SerwerPanelu — tu same akcje:

		"test_dane"            → { przeciwnicy, umiejetnosci = { klasa = {…} }, rasy, poziomMaks, sloty }
		"test_walka", wsad     → { ok } — zapamiętuje ustawienia walki gracza (LogikaTestow.konfiguracja); samą walkę
		                         bierze potem odtwarzacz z TestWalki2/Zdalne/RozpocznijWalke2 w tym kontenerze
		"test_symuluj", wsad   → { ok, ile, wygrane, tury, zycie } — ten sam silnik, bez pokazu
		"test_ustaw", { pole, wartosc } → zmiana danych gracza (zamknięta lista); pierwsza wartość każdego pola zostaje
		"test_cofnij"          → wartości sprzed zmian w tej sesji
		"test_sprzet", kraina  → komplet sprzętu krainy dla klasy gracza (Kuznia/Sygnaly/Sklep „zestaw_testera”)
		"test_teleport", kraina  → przeniesienie bez kamery (TeleportChmury/Sygnaly/SterowanieSerwera)
		"test_przelot", kraina → przelot wejścia do krainy (CutscenkaBiomu/Sygnaly/SterowanieCutscenki)

	Walka testowa NIE daje łupu, XP ani postępu questów: nikt nie wysyła sygnału WynikWalki.
	Kontener walk nazywa się TestWalki2 (folder w PanelAdmina/Testy), bo po tej nazwie odtwarzacz pozwala na tempo ×1–×4
	i nie zapisuje go graczowi; arenę krainy wybiera atrybut BiomAreny ustawiany u klienta.
]]

local RS = game:GetService("ReplicatedStorage")

local kontener = script.Parent.Parent
local T = require(script.Parent:WaitForChild("LogikaTestow"))
local P = "[PanelAdmina] "
local SYMULACJI = 200
local ARENA_PROTOTYPU = Vector3.new(0, 0, 250)

local S = {}
local konfiguracje: { [Player]: any } = {}
local przedZmiana: { [Player]: { [string]: any } } = {}
local generator = Random.new()

------------------------------------------------------------------ silniki walki krain
-- każda kraina ma w swoim kontenerze własną kopię silnika z danymi swoich potworów — walka testowa liczy się dokładnie
-- tym silnikiem, którym liczy ją gra
local KONTENERY = { las = "LasPasGra", bagno = "BagnoPasGra", dzungla = "DzunglaPasGra", pustynia = "PustyniaPasGra",
	gory = "GoryPasGra" }
local silniki: { [string]: any }? = nil
local krainaWroga: { [string]: string } = {}
local przeciwnicy: { any } = {}

local function dajSilniki(): { [string]: any }
	if silniki then
		return silniki
	end
	local w = {}
	for _, kraina in T.KRAINY do
		local k = workspace:FindFirstChild(KONTENERY[kraina])
		local m = k and k:FindFirstChild("Moduly")
		local f = m and m:FindFirstChild("Walka")
		if m and f then
			local ok, blad = pcall(function()
				w[kraina] = { Silnik = require(f:WaitForChild("Silnik", 5)), Dane = require(f:WaitForChild("Dane", 5)),
					Wzorcowe = require(m:WaitForChild("Wzorcowe", 5)) }
			end)
			if ok then
				for _, p in T.przeciwnicy(w[kraina].Dane) do
					if p.kraina == kraina then
						krainaWroga[p.id] = kraina
						table.insert(przeciwnicy, p)
					end
				end
			else
				w[kraina] = nil
				warn(P .. "silnik krainy " .. kraina .. ": " .. tostring(blad))
			end
		else
			warn(P .. "brak silnika krainy " .. kraina .. " (Workspace/" .. KONTENERY[kraina] .. ")")
		end
	end
	silniki = w
	return w
end

local function silnikWroga(id: any): any
	local s = dajSilniki()
	local kraina = if type(id) == "string" then krainaWroga[id] else nil
	return if kraina then s[kraina] else nil
end

local function rasy(): { string }
	local sh = RS:FindFirstChild("Shared")
	local m = sh and sh:FindFirstChild("RaceData")
	local w = {}
	if m and m:IsA("ModuleScript") then
		local d: any = require(m)
		for _, r in d.Races or d.races or {} do
			table.insert(w, r.id)
		end
	end
	return w
end

local function sygnal(nazwaKontenera: string, nazwa: string): BindableFunction?
	local k = workspace:FindFirstChild(nazwaKontenera)
	local sy = k and k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild(nazwa)
	return if f and f:IsA("BindableFunction") then f else nil
end

local function mojBohater(gracz: Player): any
	local f = sygnal("StanGracza", "Bohater")
	local w = if f then f:Invoke(gracz) else nil
	return if type(w) == "table" then w else nil
end

-- (postać, przeciwnik) dla silnika albo nil, powód
local function strony(gracz: Player, cfg: any): (any, any)
	local sil = silnikWroga(cfg.przeciwnik)
	local moj = nil
	if cfg.bohater == "moj" then
		moj = mojBohater(gracz)
		if moj == nil then
			return nil, "brak_bohatera"
		end
		if moj.klasa ~= cfg.klasa then
			return nil, "inna_klasa"
		end
	end
	local postac = T.postac(cfg, moj, sil.Wzorcowe.postac(cfg.klasa, cfg.poziom))
	return postac, { potwor = cfg.przeciwnik, poziom = cfg.poziomPrzeciwnika, rozrzut = 0.1 }
end

------------------------------------------------------------------ walka na ekranie
local function rozpocznij(gracz: Player): any
	local cfg = konfiguracje[gracz]
	if cfg == nil then
		return { ok = false, powod = "brak_ustawien" }
	end
	local postac, wrog = strony(gracz, cfg)
	if postac == nil then
		return { ok = false, powod = wrog }
	end
	local ziarno = if cfg.ziarno > 0 then cfg.ziarno else generator:NextInteger(1, T.ZIARNO_MAKS)
	local walka = silnikWroga(cfg.przeciwnik).Silnik.symuluj(postac, wrog, ziarno)
	kontener:SetAttribute("TestOstatnieZiarno", ziarno)
	pcall(function()
		gracz:RequestStreamAroundAsync(ARENA_PROTOTYPU, 3)
	end)
	print(P .. string.format("walka testowa: %s Lv %d (%s) przeciw %s Lv %d, ziarno %d → %s w %d turach", cfg.klasa,
		postac.poziom, cfg.bohater, cfg.przeciwnik, cfg.poziomPrzeciwnika, ziarno, walka.wynik, walka.tury))
	return { ok = true, walka = walka, nastepnaOd = workspace:GetServerTimeNow(), pomijanie = true,
		umiejetnosciGracza = postac.umiejetnosci }
end

local function zbudujZdalna()
	local testy = Instance.new("Folder")
	testy.Name = "Testy"
	local k = Instance.new("Folder")
	k.Name = "TestWalki2"
	local z = Instance.new("Folder")
	z.Name = "Zdalne"
	local f = Instance.new("RemoteFunction")
	f.Name = "RozpocznijWalke2"
	f.OnServerInvoke = function(gracz: Player)
		-- ustawienia zapisuje tylko SerwerPanelu po sprawdzeniu admina; argumentów klienta nie czytamy
		local ok, w = pcall(rozpocznij, gracz)
		if ok then
			return w
		end
		warn(P .. "walka testowa: " .. tostring(w))
		return { ok = false, powod = "blad_silnika" }
	end
	f.Parent = z
	z.Parent = k
	k.Parent = testy
	testy.Parent = kontener
end

local function symuluj(gracz: Player, cfg: any): any
	local postac, wrog = strony(gracz, cfg)
	if postac == nil then
		return { ok = false, powod = wrog }
	end
	local sil = silnikWroga(cfg.przeciwnik)
	local wygrane, tury = 0, 0
	local pierwsza = nil
	for i = 1, SYMULACJI do
		local w = sil.Silnik.symuluj(postac, wrog, if cfg.ziarno > 0 then (cfg.ziarno + i) % T.ZIARNO_MAKS else generator:NextInteger(1, T.ZIARNO_MAKS))
		if pierwsza == nil then
			pierwsza = w
		end
		if w.wynik == "wygrana" then
			wygrane += 1
		end
		tury += w.tury
		if i % 20 == 0 then
			task.wait()
		end
	end
	local function opis(s: any): any
		return { poziom = s.poziom, zycie = s.zycie, cios_min = s.cios_min, cios_max = s.cios_max, krytyk = s.krytyk, unik = s.unik }
	end
	return { ok = true, ile = SYMULACJI, wygrane = wygrane, tury = tury / SYMULACJI,
		gracz = opis(pierwsza.strony.gracz), wrog = opis(pierwsza.strony.wrog) }
end

------------------------------------------------------------------ dane gracza
local function ustaw(gracz: Player, wsad: any): any
	if type(wsad) ~= "table" then
		return { ok = false, powod = "zle_dane" }
	end
	local atrybut, wartosc = T.zmiana(wsad.pole, wsad.wartosc, rasy())
	if atrybut == nil then
		return { ok = false, powod = wartosc }
	end
	local przed = przedZmiana[gracz]
	if przed == nil then
		przed = {}
		przedZmiana[gracz] = przed
	end
	-- awans sam dopisuje Diamenty (StanGracza), więc przy poziomie pamiętamy też je
	local pamietane = if atrybut == "Level" then { "Level", "Gems" } else { atrybut }
	for _, a in pamietane do
		if przed[a] == nil then
			przed[a] = { v = gracz:GetAttribute(a) }
		end
	end
	gracz:SetAttribute(atrybut, wartosc)
	return { ok = true, atrybut = atrybut, wartosc = wartosc }
end

local function cofnij(gracz: Player): any
	local przed = przedZmiana[gracz]
	if przed == nil then
		return { ok = false, powod = "nic_do_cofniecia" }
	end
	przedZmiana[gracz] = nil
	-- poziom przed resztą: jego zmiana dopisuje Diamenty i XPMax
	if przed.Level then
		gracz:SetAttribute("Level", przed.Level.v)
	end
	local ile = 0
	for a, x in przed do
		gracz:SetAttribute(a, x.v)
		ile += 1
	end
	return { ok = true, ile = ile }
end

------------------------------------------------------------------ akcje
S.AKCJE = { test_dane = true, test_walka = true, test_symuluj = true, test_ustaw = true, test_cofnij = true,
	test_sprzet = true, test_teleport = true, test_przelot = true }

function S.obsluz(gracz: Player, akcja: string, arg: any): any
	if akcja == "test_dane" then
		local _, sil = next(dajSilniki())
		if sil == nil then
			return { ok = false, powod = "brak_silnika" }
		end
		local um = {}
		for _, k in T.KLASY do
			um[k] = T.umiejetnosci(sil.Dane, k)
		end
		return { ok = true, przeciwnicy = przeciwnicy, umiejetnosci = um, rasy = rasy(),
			poziomMaks = sil.Dane.stale.poziom_maks, sloty = sil.Dane.stale.maks_slotow }
	elseif akcja == "test_walka" or akcja == "test_symuluj" then
		local sil = silnikWroga(if type(arg) == "table" then arg.przeciwnik else nil)
		if sil == nil then
			return { ok = false, powod = "zly_przeciwnik" }
		end
		local cfg, powod = T.konfiguracja(sil.Dane, arg)
		if cfg == nil then
			return { ok = false, powod = powod }
		end
		if akcja == "test_symuluj" then
			return symuluj(gracz, cfg)
		end
		local postac, dlaczego = strony(gracz, cfg)
		if postac == nil then
			return { ok = false, powod = dlaczego }
		end
		konfiguracje[gracz] = cfg
		return { ok = true }
	elseif akcja == "test_ustaw" then
		return ustaw(gracz, arg)
	elseif akcja == "test_cofnij" then
		return cofnij(gracz)
	end
	-- reszta: jedna kraina z listy
	if type(arg) ~= "string" or not (table.find(T.KRAINY, arg) or (arg == "miasteczko" and akcja == "test_teleport")) then
		return { ok = false, powod = "zla_kraina" }
	end
	if akcja == "test_sprzet" then
		local f = sygnal("Kuznia", "Sklep")
		local w = if f then f:Invoke("zestaw_testera", gracz, arg) else nil
		return if type(w) == "table" then { ok = w.ok == true, powod = w.powod, ile = w.ile } else { ok = false, powod = "brak_kuzni" }
	elseif akcja == "test_teleport" then
		local f = sygnal("TeleportChmury", "SterowanieSerwera")
		local w = if f then f:Invoke("przenies", arg, gracz) else nil
		return if type(w) == "table" then { ok = w.ok == true, powod = w.powod } else { ok = false, powod = "brak_teleportu" }
	elseif akcja == "test_przelot" then
		local f = sygnal("CutscenkaBiomu", "SterowanieCutscenki")
		local w = if f then f:Invoke("odtworz", gracz, arg) else nil
		return { ok = w == true, powod = if f == nil then "brak_cutscenki" elseif w ~= true then "zajete" else nil }
	end
	return { ok = false, powod = "nieznana_akcja" }
end

function S.wyszedl(gracz: Player)
	konfiguracje[gracz] = nil
	przedZmiana[gracz] = nil
end

zbudujZdalna()
return S
