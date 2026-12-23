--[[
	Opcje — ustawienia gracza z okna opcji, ostatnio widziany wpis changelogu i kody (D-312, Paweł 20.12.2026;
	opis: B&C/UI/Okno opcji, changelog i kody (propozycja).md). Okno: src/client/OknoOpcjiClient, sekcja CODES w sklepie:
	src/client/SklepRobuxClient.

	Stan jest w profilu gracza Karola: Workspace/StanGracza/Sygnaly/DanePakietu, pakiet „opcje”:
	  { m = głośność muzyki 0–100, d = głośność dźwięków 0–100, a = auto-sprzedaż włączona, p = próg („sprzedaj poniżej”),
	    ch = id ostatnio widzianego wpisu changelogu, kody = { [KOD] = true } }
	Wczytanie po wczytaniu profilu (StanGraczaWczytany == true) — do tego czasu „stan” oddaje wartości domyślne
	z wczytane = false, a zmiany i kody czekają (klient pyta ponownie).

	ReplicatedStorage/Opcje (RemoteFunction, tworzy ten skrypt):
	  InvokeServer("stan")                  → { ok, wczytane, muzyka, dzwieki, auto, prog, widziany, najnowszy }
	  InvokeServer("ustaw", { muzyka?, dzwieki?, auto?, prog? }) → jak „stan” | { ok = false, powod }
	  InvokeServer("widzial", id)           → { ok } — id musi być wpisem z Shared.Changelog
	  InvokeServer("kod", tekst)            → { ok, tekst, nagroda? = { rybki, diamenty } } — tekst po angielsku
	Auto-sprzedaż: serwer tylko PAMIĘTA ustawienie. Sprzedaje klient zwykłym żądaniem „sprzedaj” kuźni
	(src/client/AutoSprzedaz) — wszystkie zabezpieczenia sprzedaży zostają po stronie serwera kuźni.

	Kody: lista KODY poniżej jest dziś PUSTA (Paweł: „kody będą potem, na razie zależy mi na samym oknie w sklepie”).
	UWAGA — repozytorium jest publiczne: kodu wpisanego tutaj nie da się utrzymać w tajemnicy do dnia ogłoszenia.
	Kod jest jednorazowy na gracza, wielkość liter nie ma znaczenia, najwyżej jedna próba na D.OdstepKodu s.
	Nagrodę wypłaca stan gracza: SterowanieSerwera("nagroda", gracz, lup, ZRODLO_NAGRODY) — źródło musi być na liście
	D.nagrody.zrodla pakietu swiat/stan_gracza (dopisać „Kody” przed pierwszym prawdziwym kodem). Nieudana wypłata =
	kod NIE jest zużyty, gracz widzi „Try again later”.
	Próby w Studio: kody PROBA (ważny), PROBASTARA (wygasły) — tylko RunService:IsStudio().
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = RS:WaitForChild("Shared")
local D = require(Shared:WaitForChild("OpcjeDane"))
local Changelog = require(Shared:WaitForChild("Changelog"))

-- KOD (wielkie litery, cyfry, „_”, „-”) = { rybki = n, diamenty = n, wygasa = czas Unix albo nil }
local KODY: { [string]: { rybki: number?, diamenty: number?, wygasa: number? } } = {}
if RunService:IsStudio() then
	KODY.PROBA = { rybki = 100 }
	KODY.PROBASTARA = { rybki = 100, wygasa = 1 }
end
local ZRODLO_NAGRODY = "Kody"
local LIMIT = 0.2 -- s między zapytaniami gracza
local BEZ_STANU_S = 15 -- s: tyle czekamy na kontener StanGracza (potem tylko pamięć sesji)
local BEZ_ZAPISU_S = 2 -- s bez atrybutu StanGraczaWczytany = stan gracza bez zapisu (próba w Studio)

local okT, Telemetria = pcall(function()
	return require(script.Parent:WaitForChild("Telemetria", 10))
end)
if not okT or type(Telemetria) ~= "table" then
	Telemetria = nil
end
local function licz(nazwa: string)
	if Telemetria and type(Telemetria.zdarzenie) == "function" then
		pcall(Telemetria.zdarzenie, nazwa)
	end
end

local WPISY: { [string]: boolean } = {}
for _, w in ipairs(Changelog) do
	WPISY[w.id] = true
end
local NAJNOWSZY: string = if Changelog[1] then Changelog[1].id else ""

type Stan = { muzyka: number, dzwieki: number, auto: boolean, prog: string, widziany: string, kody: { [string]: boolean },
	wczytane: boolean, ostatnie: number, ostatniKod: number, zajety: boolean }
local stany: { [Player]: Stan } = {}

local function stan(gracz: Player): Stan
	local s = stany[gracz]
	if not s then
		local d = D.Domyslne
		s = { muzyka = d.muzyka, dzwieki = d.dzwieki, auto = d.auto, prog = d.prog, widziany = d.widziany, kody = {},
			wczytane = false, ostatnie = 0, ostatniKod = 0, zajety = false }
		stany[gracz] = s
	end
	return s
end

------------------------------------------------------------------ profil (StanGracza/Sygnaly/DanePakietu)
local function stanGracza(): Instance?
	local k = workspace:FindFirstChild("StanGracza")
	return if k and k:GetAttribute("Wygenerowane") == true then k else nil
end

local function sygnal(nazwa: string): BindableFunction?
	local k = stanGracza()
	if not k or k:GetAttribute("SerwerStanuGotowy") ~= true then
		return nil
	end
	local sy = k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild(nazwa)
	return if f and f:IsA("BindableFunction") then f else nil
end

local function procent(v: any, zapas: number): number
	if type(v) ~= "number" or v ~= v then
		return zapas
	end
	return math.clamp(math.floor(v + 0.5), 0, 100)
end

local function zapisz(gracz: Player, s: Stan): boolean
	if not s.wczytane or not gracz.Parent then
		return false
	end
	local f = sygnal("DanePakietu")
	if not f then
		return false
	end
	local kody = {}
	for k, v in pairs(s.kody) do
		if v then
			kody[k] = true
		end
	end
	local ok, w = pcall(function()
		return (f :: BindableFunction):Invoke("zapisz", gracz, D.Pakiet,
			{ m = s.muzyka, d = s.dzwieki, a = s.auto, p = s.prog, ch = s.widziany, kody = kody })
	end)
	if not ok or type(w) ~= "table" or w.ok ~= true then
		warn("[Opcje] zapis ustawień: " .. tostring(if ok and type(w) == "table" then w.powod else w))
		return false
	end
	return true
end

-- Czekamy na StanGraczaWczytany == true (wzór: src/server/Questy — „czytaj” przed wczytaniem oddałby pusty profil,
-- a pierwszy zapis nadpisałby ustawienia z DataStore).
local function wczytaj(gracz: Player, s: Stan)
	local t0 = os.clock()
	local bezAtrybutuOd: number? = nil
	while gracz.Parent do
		local k = stanGracza()
		if not k then
			if os.clock() - t0 > BEZ_STANU_S then
				break
			end
		elseif k:GetAttribute("SerwerStanuGotowy") == true then
			local w = gracz:GetAttribute("StanGraczaWczytany")
			if w == true then
				break
			elseif w == nil then
				bezAtrybutuOd = bezAtrybutuOd or os.clock()
				if os.clock() - (bezAtrybutuOd :: number) >= BEZ_ZAPISU_S then
					break
				end
			else
				bezAtrybutuOd = nil
			end
		end
		task.wait(0.5)
	end
	if not gracz.Parent then
		return
	end
	local f = sygnal("DanePakietu")
	if f then
		local ok, d = pcall(function()
			return (f :: BindableFunction):Invoke("czytaj", gracz, D.Pakiet)
		end)
		if ok and type(d) == "table" then
			s.muzyka = procent(d.m, s.muzyka)
			s.dzwieki = procent(d.d, s.dzwieki)
			s.auto = d.a == true
			if type(d.p) == "string" and D.CzyProg[d.p] then
				s.prog = d.p
			end
			if type(d.ch) == "string" and #d.ch <= 40 then
				s.widziany = d.ch
			end
			if type(d.kody) == "table" then
				for k, v in pairs(d.kody) do
					if type(k) == "string" and v == true then
						s.kody[k] = true
					end
				end
			end
		end
	end
	s.wczytane = true
end

local function widok(s: Stan): any
	return { ok = true, wczytane = s.wczytane, muzyka = s.muzyka, dzwieki = s.dzwieki, auto = s.auto, prog = s.prog,
		widziany = s.widziany, najnowszy = NAJNOWSZY }
end

------------------------------------------------------------------ kody
local function czystyKod(tekst: any): string?
	if type(tekst) ~= "string" or #tekst > 200 then
		return nil
	end
	local k = string.upper((string.gsub(tekst, "%s+", "")))
	if #k < 1 or #k > D.KodMaks or string.find(k, "[^A-Z0-9_%-]") then
		return nil
	end
	return k
end

local function wyplac(gracz: Player, n: { rybki: number?, diamenty: number? }): boolean
	local f = sygnal("SterowanieSerwera")
	if not f then
		return false
	end
	local lup = { zloto = math.max(0, math.floor(n.rybki or 0)), gemy = math.max(0, math.floor(n.diamenty or 0)),
		doswiadczenie = 0, tokeny_krainy = 0, kraina = "" }
	local ok, w = pcall(function()
		return (f :: BindableFunction):Invoke("nagroda", gracz, lup, ZRODLO_NAGRODY)
	end)
	if not (ok and type(w) == "table" and w.ok == true) then
		warn("[Opcje] nagroda za kod: " .. tostring(if ok and type(w) == "table" then w.powod else w))
		return false
	end
	return true
end

local function kod(gracz: Player, s: Stan, tekst: any): any
	local T = D.Teksty
	local t = os.clock()
	if t - s.ostatniKod < D.OdstepKodu or s.zajety then
		return { ok = false, powod = "za_szybko", tekst = T.kod_szybko }
	end
	s.ostatniKod = t
	-- Karol 23.12.2026 (zadanie: po samouczku od zera, D-330): koniec poradnika zeruje Rybki i Diamenty, więc kod wpisany
	-- w jego trakcie przepadłby razem z nagrodą — kod zostaje niezużyty, gracz wpisze go po poradniku
	if gracz:GetAttribute("PoradnikTrwa") == true then
		return { ok = false, powod = "poradnik", tekst = "Finish the tutorial first!" }
	end
	if not s.wczytane then
		return { ok = false, powod = "wczytywanie", tekst = T.kod_blad }
	end
	local k = czystyKod(tekst)
	local def = k and KODY[k]
	if not k or not def then
		licz("kod_zly")
		return { ok = false, powod = "zly", tekst = T.kod_zly }
	end
	if s.kody[k] then
		return { ok = false, powod = "uzyty", tekst = T.kod_uzyty }
	end
	if def.wygasa and os.time() >= def.wygasa then
		return { ok = false, powod = "wygasl", tekst = T.kod_wygasl }
	end
	-- kolejność: kod zużyty w pamięci → wypłata → zapis; nieudana wypłata cofa zużycie
	s.zajety = true
	s.kody[k] = true
	local wyplacone = wyplac(gracz, def)
	if not wyplacone then
		s.kody[k] = nil
		s.zajety = false
		return { ok = false, powod = "blad", tekst = T.kod_blad }
	end
	zapisz(gracz, s)
	s.zajety = false
	licz("kod_uzyty")
	return { ok = true, tekst = T.kod_ok, nagroda = { rybki = def.rybki or 0, diamenty = def.diamenty or 0 } }
end

------------------------------------------------------------------ zdalna
local F = RS:FindFirstChild("Opcje")
if F and not F:IsA("RemoteFunction") then
	F:Destroy()
	F = nil
end
if not F then
	F = Instance.new("RemoteFunction")
	F.Name = "Opcje"
	F.Parent = RS
end

(F :: RemoteFunction).OnServerInvoke = function(gracz: Player, akcja: any, a: any, ...: any)
	local s = stan(gracz)
	if select("#", ...) > 0 or type(akcja) ~= "string" then
		return { ok = false, powod = "zle_argumenty" }
	end
	if akcja == "kod" then
		return kod(gracz, s, a)
	end
	local t = os.clock()
	if t - s.ostatnie < LIMIT then
		return { ok = false, powod = "za_szybko" }
	end
	s.ostatnie = t
	if akcja == "stan" then
		return widok(s)
	elseif akcja == "ustaw" then
		if not s.wczytane then
			return { ok = false, powod = "wczytywanie" }
		end
		if type(a) ~= "table" then
			return { ok = false, powod = "zle_argumenty" }
		end
		for k in pairs(a) do
			if k ~= "muzyka" and k ~= "dzwieki" and k ~= "auto" and k ~= "prog" then
				return { ok = false, powod = "zle_argumenty" }
			end
		end
		if a.prog ~= nil and not (type(a.prog) == "string" and D.CzyProg[a.prog]) then
			return { ok = false, powod = "zly_prog" }
		end
		if a.auto ~= nil and type(a.auto) ~= "boolean" then
			return { ok = false, powod = "zle_argumenty" }
		end
		local bylAuto = s.auto
		s.muzyka = procent(a.muzyka, s.muzyka)
		s.dzwieki = procent(a.dzwieki, s.dzwieki)
		if a.auto ~= nil then
			s.auto = a.auto
		end
		if a.prog ~= nil then
			s.prog = a.prog
		end
		if s.auto and not bylAuto then
			licz("auto_sprzedaz_wlaczona")
		end
		zapisz(gracz, s)
		return widok(s)
	elseif akcja == "widzial" then
		if not s.wczytane then
			return { ok = false, powod = "wczytywanie" }
		end
		if type(a) ~= "string" or not WPISY[a] then
			return { ok = false, powod = "zly_wpis" }
		end
		if s.widziany ~= a then
			s.widziany = a
			zapisz(gracz, s)
		end
		return { ok = true }
	end
	return { ok = false, powod = "zle_argumenty" }
end

local function dodany(gracz: Player)
	task.spawn(wczytaj, gracz, stan(gracz))
end
Players.PlayerAdded:Connect(dodany)
for _, g in ipairs(Players:GetPlayers()) do
	dodany(g)
end
-- bez zapisu przy wyjściu (jak Questy): stan gracza mógł już zdjąć profil; każda zmiana zapisuje się od razu
Players.PlayerRemoving:Connect(function(g)
	stany[g] = nil
end)
