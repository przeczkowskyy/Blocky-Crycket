--!strict
--[[
	NagrodyDzienne — nagroda za wejście do gry każdego dnia (Paweł 26.12.2026, D-354). Liczby i zasady:
	src/shared/NagrodyDzienneDane.luau, okno: src/client/NagrodyDzienneClient.client.luau.

	Zapis: StanGracza/Sygnaly/DanePakietu, pakiet „nagrody_dzienne” { d = doba UTC ostatniego odbioru, n = ile nagród
	odebranych od początku }. Następna nagroda = n % 7 + 1. Zegar gracza nie ma znaczenia — dobę liczy serwer.
	Kolejność odbioru: zapis w pakiecie → wypłata; nieudana wypłata cofa zapis. Rybki i Diamenty idą przez
	SterowanieSerwera("nagroda") (bez premii, jak questy), mikstura przez ServerStorage.SklepBoosty (SklepRobux).
	W poradniku odbioru nie ma: jego koniec zeruje Rybki i Diamenty (D-330).

	Zdalna ReplicatedStorage.NagrodyDzienne:
	    "stan"    → { ok, dzien = 1..7, gotowa, zaS } — dzien: która nagroda teraz (albo następna), zaS: sekundy do północy
	                UTC; { ok = false, powod = "wczytywanie" }, dopóki profil się wczytuje
	    "odbierz" → stan jak wyżej + odebrano = { dzien, rybki, diamenty, boostS, pety, przedmiot };
	                { ok = false, powod } ("pelno" = pełny plecak, nagroda czeka)
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local Dane = require(RS:WaitForChild("Shared"):WaitForChild("NagrodyDzienneDane")) :: any
local Wspolne = require(script.Parent:WaitForChild("NagrodyWspolne") :: any) :: any

local P = "[NagrodyDzienne] "
local LIMIT = 0.4 -- s między zapytaniami gracza
local ILE = #Dane.NAGRODY

local Telemetria: any = nil
pcall(function()
	Telemetria = require(script.Parent:WaitForChild("Telemetria", 5) :: any)
end)

local ostatnie: { [Player]: number } = {}
local zajety: { [Player]: boolean } = {}

local function sygnal(nazwa: string): BindableFunction?
	local k = workspace:FindFirstChild("StanGracza")
	if not k or k:GetAttribute("Wygenerowane") ~= true or k:GetAttribute("SerwerStanuGotowy") ~= true then
		return nil
	end
	local sy = k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild(nazwa)
	return if f and f:IsA("BindableFunction") then f else nil
end

local function wolaj(nazwa: string, ...: any): any
	local f = sygnal(nazwa)
	if not f then
		return nil
	end
	local args = table.pack(...)
	local ok, w = pcall(function()
		return (f :: BindableFunction):Invoke(table.unpack(args, 1, args.n))
	end)
	if not ok then
		warn(P .. nazwa .. ": " .. tostring(w))
		return nil
	end
	return w
end

-- pakiet gracza albo nil, gdy profil się jeszcze wczytuje („czytaj” oddałby pusty i nagroda wypadłaby drugi raz)
local function czytaj(gracz: Player): any
	local wczytany = gracz:GetAttribute("StanGraczaWczytany")
	if not sygnal("DanePakietu") or not (wczytany == true or (wczytany == nil and RunService:IsStudio())) then
		return nil
	end
	local v = wolaj("DanePakietu", "czytaj", gracz, Dane.PAKIET)
	local d = if type(v) == "table" then v else {}
	return { d = if type(d.d) == "number" then d.d else 0, n = if type(d.n) == "number" and d.n >= 0 then math.floor(d.n) else 0 }
end

local function zapisz(gracz: Player, v: any): boolean
	local w = wolaj("DanePakietu", "zapisz", gracz, Dane.PAKIET, v)
	return type(w) == "table" and w.ok == true
end

local function widok(v: any): any
	local teraz = os.time()
	return { ok = true, dzien = v.n % ILE + 1, gotowa = v.d < teraz // 86400, zaS = 86400 - teraz % 86400 }
end

-- wypłata → odpowiedź jak NagrodyWspolne.daj
local function wyplac(gracz: Player, n: any, rybki: number): any
	if n.boost then
		local f = ServerStorage:FindFirstChild("SklepBoosty")
		if not (f and f:IsA("BindableFunction")) then
			return { ok = false, powod = "blad" }
		end
		local ok, w = pcall(function()
			return (f :: BindableFunction):Invoke(gracz, n.boost, n.boostS)
		end)
		return if ok and w == true then { ok = true, rybki = 0, diamenty = 0 } else { ok = false, powod = "blad" }
	end
	return Wspolne.daj(gracz, { rybki = rybki, diamenty = n.diamenty, pety = n.pety, pet = if n.pety then Dane.najlepszyPet(gracz) else nil, przedmiot = n.przedmiot }, Dane.ZRODLO)
end

local function odbierz(gracz: Player): any
	if gracz:GetAttribute("PoradnikTrwa") == true then
		return { ok = false, powod = "poradnik" }
	end
	local v = czytaj(gracz)
	if not v then
		return { ok = false, powod = "wczytywanie" }
	end
	local przed = widok(v)
	if not przed.gotowa then
		return { ok = false, powod = "jutro" }
	end
	local n = Dane.NAGRODY[przed.dzien]
	local rybki = if n.walki then Dane.rybki(n.walki, gracz:GetAttribute("Level")) else 0
	local nowy = { d = os.time() // 86400, n = v.n + 1 }
	if not zapisz(gracz, nowy) then
		return { ok = false, powod = "blad" }
	end
	local d = wyplac(gracz, n, rybki)
	if not d.ok then
		zapisz(gracz, v)
		if d.powod ~= "pelno" then
			warn(P .. "wypłata dnia " .. przed.dzien .. " odrzucona, odbiór cofnięty")
		end
		return { ok = false, powod = if d.powod == "pelno" then "pelno" else "blad" }
	end
	task.spawn(wolaj, "ZapiszTeraz", gracz) -- pakiet i wypłata są w tym samym profilu: przepadają albo zostają razem
	if Telemetria and type(Telemetria.zdarzenie) == "function" then
		pcall(Telemetria.zdarzenie, "nagroda_dzienna_" .. przed.dzien)
	end
	local w = widok(nowy)
	w.odebrano = { dzien = przed.dzien, rybki = d.rybki, diamenty = d.diamenty, boostS = n.boostS or 0, pety = d.pety, przedmiot = d.przedmiot }
	return w
end

local F = RS:FindFirstChild("NagrodyDzienne")
if not F then
	F = Instance.new("RemoteFunction")
	F.Name = "NagrodyDzienne"
	F.Parent = RS
end

(F :: RemoteFunction).OnServerInvoke = function(gracz: Player, akcja: any, ...: any)
	local t = os.clock()
	if t - (ostatnie[gracz] or -math.huge) < LIMIT then
		return { ok = false, powod = "za_szybko" }
	end
	ostatnie[gracz] = t
	if akcja == "stan" then
		local v = czytaj(gracz)
		return if v then widok(v) else { ok = false, powod = "wczytywanie" }
	elseif akcja == "odbierz" then
		if zajety[gracz] then
			return { ok = false, powod = "za_szybko" }
		end
		zajety[gracz] = true
		local ok, w = pcall(odbierz, gracz)
		zajety[gracz] = nil
		if not ok then
			warn(P .. tostring(w))
			return { ok = false, powod = "blad" }
		end
		return w
	end
	return { ok = false, powod = "nieznane" }
end

Players.PlayerRemoving:Connect(function(g)
	ostatnie[g] = nil
	zajety[g] = nil
end)
