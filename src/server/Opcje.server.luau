--[[
	Opcje — ustawienia gracza z okna opcji, ostatnio widziany wpis changelogu i kody (D-312, Paweł 20.12.2026;
	opis: B&C/UI/Okno opcji, changelog i kody (propozycja).md). Okno: src/client/OknoOpcjiClient, sekcja CODES w sklepie:
	src/client/SklepRobuxClient.

	Stan jest w profilu gracza Karola: Workspace/StanGracza/Sygnaly/DanePakietu, pakiet „opcje”:
	  { m = głośność muzyki 0–100, d = głośność dźwięków 0–100, a = auto-sprzedaż włączona, p = próg („sprzedaj poniżej”),
	    ch = id ostatnio widzianego wpisu changelogu, kody = { [KOD] = true },
	    czeka = { { k = KOD, r = Rybki, g = Diamenty, m = numer miejsca } } — kody wpisane w poradniku, do wypłaty po nim,
	    nr = numer miejsca 1–100, mc = true: numer się należy, ale magazyn go jeszcze nie potwierdził }
	Wczytanie po wczytaniu profilu (StanGraczaWczytany == true) — do tego czasu „stan” oddaje wartości domyślne
	z wczytane = false, a zmiany i kody czekają (klient pyta ponownie).

	ReplicatedStorage/Opcje (RemoteFunction, tworzy ten skrypt):
	  InvokeServer("stan")                  → { ok, wczytane, muzyka, dzwieki, auto, prog, widziany, najnowszy }
	  InvokeServer("ustaw", { muzyka?, dzwieki?, auto?, prog? }) → jak „stan” | { ok = false, powod }
	  InvokeServer("widzial", id)           → { ok } — id musi być wpisem z Shared.Changelog
	  InvokeServer("kod", tekst)            → { ok, tekst, nagroda? = { rybki, diamenty } } — tekst po angielsku
	Auto-sprzedaż: serwer tylko PAMIĘTA ustawienie. Sprzedaje klient zwykłym żądaniem „sprzedaj” kuźni
	(src/client/AutoSprzedaz) — wszystkie zabezpieczenia sprzedaży zostają po stronie serwera kuźni.

	Kody (Karol 2.01.2027, zadanie: kody z filmów): zasady i magazyn w src/server/KodyGry. Lista kodów leży w DataStore
	(tools/kody_gry.py), a nie tutaj — repozytorium jest publiczne. Czytana przy starcie serwera i co ok. minutę; nieudany
	odczyt zostawia ostatnią dobrą listę, a dopóki nie udał się żaden, gracz widzi „Try again later”, nie „Invalid code”.
	Kod jest jednorazowy na gracza, wielkość liter nie ma znaczenia, najwyżej jedna próba na D.OdstepKodu s.
	Nagrodę wypłaca stan gracza: SterowanieSerwera("nagroda", gracz, lup, ZRODLO_NAGRODY) — źródło z listy
	D.nagrody.zrodla pakietu swiat/stan_gracza. Kolejność: kod zużyty w profilu → wypłata; nieudana wypłata cofa zużycie.
	W poradniku: jego koniec zeruje Rybki i Diamenty (D-330), więc ważny kod czeka w profilu („Saved!”), a wypłata rusza
	sama po PoradnikTrwa = false — serwer poradnika ustawia to dopiero PO wyzerowaniu (SerwerPoradnika, ustawKrok). Gdy
	gracz wrócił później, o końcu poradnika mówi jego wpis w profilu (pakiet „poradnik”: koniec albo pominiety).
	Kod z miejsce = true daje na stałe numer miejsca 3–100 (1 i 2 zarezerwowane): atrybut gracza Miejsce100, tabliczka
	nad kotem w src/client/NazwyGraczyClient. Awaria magazynu nie wstrzymuje nagrody — numer dolicza się później.
	ReplicatedStorage/OpcjeZdarzenie (RemoteEvent, serwer → klient): "nagroda", { rybki, diamenty } — wypłata po
	poradniku; "miejsce", numer — właśnie nadany (słucha SklepRobuxClient).
	Próby w Studio: kody PROBA (ważny), PROBASTARA (wygasły) — tylko RunService:IsStudio().
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = RS:WaitForChild("Shared")
local D = require(Shared:WaitForChild("OpcjeDane"))
local Changelog = require(Shared:WaitForChild("Changelog"))

local KodyGry = require(script.Parent:WaitForChild("KodyGry"))

-- tylko kody próbne w Studio; prawdziwych tu nie wpisujemy (lista: DataStore, tools/kody_gry.py)
local PROBNE: { [string]: any } = {}
if RunService:IsStudio() then
	PROBNE.PROBA = KodyGry.wpis({ rybki = 100 })
	PROBNE.PROBASTARA = KodyGry.wpis({ rybki = 100, wygasa = 1 })
end
local ZRODLO_NAGRODY = "Kody"
local LIMIT = 0.2 -- s między zapytaniami gracza
local BEZ_STANU_S = 15 -- s: tyle czekamy na kontener StanGracza (potem tylko pamięć sesji)
local BEZ_ZAPISU_S = 2 -- s bez atrybutu StanGraczaWczytany = stan gracza bez zapisu (próba w Studio)
local LISTA_CO_S = 60 -- s między odczytami listy kodów (+ losowo do 20 s, żeby serwery nie pytały naraz)
local LISTA_PONOW_S = 10 -- s, dopóki nie udał się żaden odczyt
local UZYCIA_CO_S = 300 -- s między zapisami licznika użyć (+ losowo do 60 s)
local PONOW_S = 15 -- s do ponowienia nieudanej wypłaty albo numeru miejsca
local PROB_NUMERU = 3 -- na jedno wejście; potem przy następnym
local BEZ_WPISU_S = 10 -- s po wczytaniu profilu bez wpisu poradnika: tyle czekamy, czy serwer poradnika go nie zacznie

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
	czeka: { any }, numer: number?, miejsceCzeka: boolean, wczytane: boolean, wczytaneOd: number, ostatnie: number,
	ostatniKod: number, zajety: boolean, ponowienie: boolean, numerTrwa: boolean }
local stany: { [Player]: Stan } = {}

local function stan(gracz: Player): Stan
	local s = stany[gracz]
	if not s then
		local d = D.Domyslne
		s = { muzyka = d.muzyka, dzwieki = d.dzwieki, auto = d.auto, prog = d.prog, widziany = d.widziany, kody = {},
			czeka = {}, numer = nil, miejsceCzeka = false, wczytane = false, wczytaneOd = 0, ostatnie = 0, ostatniKod = 0,
			zajety = false, ponowienie = false, numerTrwa = false }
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
			{ m = s.muzyka, d = s.dzwieki, a = s.auto, p = s.prog, ch = s.widziany, kody = kody,
				czeka = if #s.czeka > 0 then s.czeka else nil, nr = s.numer, mc = if s.miejsceCzeka then true else nil })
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
		-- Karol 2.01.2027 (zadanie: kody z filmów): nieudany odczyt ponawiamy — zapis po nim skasowałby kody, kolejkę i numer
		local ok, d = false, nil :: any
		while true do
			ok, d = pcall(function()
				return (f :: BindableFunction):Invoke("czytaj", gracz, D.Pakiet)
			end)
			if ok then
				break
			end
			warn("[Opcje] odczyt ustawień: " .. tostring(d))
			task.wait(2)
			if not gracz.Parent then
				return
			end
		end
		if type(d) == "table" then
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
			s.czeka = KodyGry.kolejka(d.czeka, s.kody)
			s.numer = KodyGry.numer(d.nr)
			s.miejsceCzeka = d.mc == true
		end
	end
	s.wczytane = true
	s.wczytaneOd = os.clock()
end

local function widok(s: Stan): any
	return { ok = true, wczytane = s.wczytane, muzyka = s.muzyka, dzwieki = s.dzwieki, auto = s.auto, prog = s.prog,
		widziany = s.widziany, najnowszy = NAJNOWSZY }
end

------------------------------------------------------------------ kody
local Zd = RS:FindFirstChild("OpcjeZdarzenie")
if Zd and not Zd:IsA("RemoteEvent") then
	Zd:Destroy()
	Zd = nil
end
if not Zd then
	Zd = Instance.new("RemoteEvent")
	Zd.Name = "OpcjeZdarzenie"
	Zd.Parent = RS
end

local magazyny: { [string]: any } = {}
local kody = KodyGry.nowy({
	magazyn = function(nazwa: string): any
		if not magazyny[nazwa] then
			magazyny[nazwa] = game:GetService("DataStoreService"):GetDataStore(
				nazwa .. (if RunService:IsStudio() then KodyGry.PrzyrostekStudio else ""))
		end
		return magazyny[nazwa]
	end,
	teraz = os.time,
	log = function(tekst: string)
		warn("[Opcje] " .. tekst)
	end,
	budzet = function(): number?
		local ok, b = pcall(function()
			local DSS = game:GetService("DataStoreService")
			return math.min(DSS:GetRequestBudgetForRequestType(Enum.DataStoreRequestType.StandardRead),
				DSS:GetRequestBudgetForRequestType(Enum.DataStoreRequestType.StandardWrite))
		end)
		return if ok then b else nil
	end,
})

local function odswiezajListe()
	kody.odswiez()
	task.delay(if kody.lista then LISTA_CO_S + math.random() * 20 else LISTA_PONOW_S + math.random() * 5, odswiezajListe)
end
task.spawn(odswiezajListe)

local function zapisujUzycia()
	kody.zapiszUzycia()
	task.delay(UZYCIA_CO_S + math.random() * 60, zapisujUzycia)
end
task.delay(UZYCIA_CO_S + math.random() * 60, zapisujUzycia)
game:BindToClose(function()
	kody.zapiszUzycia()
end)

-- czy koniec poradnika (zerowanie Rybek i Diamentów) jest jeszcze przed graczem → "trwa" | "po" | "niewiadomo"
local function poradnik(gracz: Player, s: Stan): string
	local trwa = gracz:GetAttribute("PoradnikTrwa")
	if trwa ~= nil then
		return if trwa == true then "trwa" else "po" -- false stawia serwer poradnika, już po wyzerowaniu
	end
	local f = sygnal("DanePakietu")
	if not f or not workspace:FindFirstChild("Poradnik") then
		return "po"
	end
	local ok, w = pcall(function()
		return (f :: BindableFunction):Invoke("czytaj", gracz, "poradnik")
	end)
	if not ok then
		return "niewiadomo"
	elseif type(w) == "table" then
		-- wpis bez końca: gracz wrócił w środku poradnika, jego serwer zaraz ustawi PoradnikTrwa
		return if w.koniec == true or w.pominiety == true then "po" else "trwa"
	end
	-- bez wpisu: nowy gracz tuż przed startem poradnika albo weteran, który go nigdy nie dostanie (D-280)
	return if os.clock() - s.wczytaneOd < BEZ_WPISU_S then "niewiadomo" else "po"
end

local function wyplac(gracz: Player, rybki: number, diamenty: number): boolean
	if rybki <= 0 and diamenty <= 0 then
		return true -- kod daje sam numer miejsca
	end
	local f = sygnal("SterowanieSerwera")
	if not f then
		return false
	end
	local lup = { zloto = rybki, gemy = diamenty, doswiadczenie = 0, tokeny_krainy = 0, kraina = "" }
	local ok, w = pcall(function()
		return (f :: BindableFunction):Invoke("nagroda", gracz, lup, ZRODLO_NAGRODY)
	end)
	if not (ok and type(w) == "table" and w.ok == true) then
		warn("[Opcje] nagroda za kod: " .. tostring(if ok and type(w) == "table" then w.powod else w))
		return false
	end
	return true
end

-- numer miejsca: magazyn może czekać sekundy, więc zawsze osobno od nagrody. s.miejsceCzeka gaśnie dopiero, gdy numer
-- jest i w kluczu gracza, i w profilu; gracz, który wyszedł w trakcie, dostanie ten sam numer przy następnym wejściu
local function nadajNumer(gracz: Player, s: Stan, proba: number)
	if not s.miejsceCzeka or s.numerTrwa or stany[gracz] ~= s then
		return
	end
	s.numerTrwa = true
	local przed = s.numer
	local wynik, nr = kody.numer(gracz.UserId, przed)
	s.numerTrwa = false
	if stany[gracz] ~= s then
		return
	end
	s.numer = nr or przed
	s.miejsceCzeka = wynik == "blad"
	zapisz(gracz, s)
	if s.numer and s.numer ~= przed then
		gracz:SetAttribute("Miejsce100", s.numer)
		Zd:FireClient(gracz, "miejsce", s.numer)
		licz("kod_miejsce")
	end
	if s.miejsceCzeka and proba < PROB_NUMERU then
		task.delay(PONOW_S * proba, nadajNumer, gracz, s, proba + 1)
	end
end

-- jeden kod, w = { k, r, g, m }: w profilu zużyty i zdjęty z kolejki → wypłata. Nieudany zapis albo wypłata wszystko
-- cofa, więc nagroda nie przyjdzie dwa razy i nie przepadnie
local function odbierz(gracz: Player, s: Stan, w: any): boolean
	local czekaPrzed, miejscePrzed = s.czeka, s.miejsceCzeka
	local function cofnij()
		s.kody[w.k] = nil
		s.czeka, s.miejsceCzeka = czekaPrzed, miejscePrzed
	end
	s.kody[w.k] = true
	s.czeka = KodyGry.zdejmij(czekaPrzed, w.k)
	if w.m and not s.numer then
		s.miejsceCzeka = true
	end
	if not zapisz(gracz, s) then
		cofnij()
		return false
	end
	if not wyplac(gracz, w.r, w.g) then
		cofnij()
		zapisz(gracz, s)
		return false
	end
	kody.policz(w.k)
	licz("kod_uzyty")
	return true
end

-- kody zapamiętane w poradniku: po jego końcu, po wejściu do gry i ponownie po nieudanej wypłacie
local function wyplacKolejke(gracz: Player, s: Stan)
	if stany[gracz] ~= s or not gracz.Parent or not s.wczytane or #s.czeka == 0 then
		return
	end
	local p = poradnik(gracz, s)
	if p == "trwa" then
		return -- obudzi nas PoradnikTrwa = false
	end
	if p == "po" and not s.zajety then
		s.zajety = true
		local rybki, diamenty = 0, 0
		for _, w in s.czeka do
			if not odbierz(gracz, s, w) then
				break
			end
			rybki += w.r
			diamenty += w.g
		end
		s.zajety = false
		if rybki > 0 or diamenty > 0 then
			Zd:FireClient(gracz, "nagroda", { rybki = rybki, diamenty = diamenty })
		end
		task.spawn(nadajNumer, gracz, s, 1)
	end
	if #s.czeka > 0 and not s.ponowienie then
		s.ponowienie = true
		task.delay(PONOW_S, function()
			s.ponowienie = false
			wyplacKolejke(gracz, s)
		end)
	end
end

local ODMOWY = { zly = D.Teksty.kod_zly, uzyty = D.Teksty.kod_uzyty, wygasl = D.Teksty.kod_wygasl, blad = D.Teksty.kod_blad,
	wczytywanie = D.Teksty.kod_blad, za_szybko = D.Teksty.kod_szybko, pelno = D.Teksty.kod_poradnik }

local function kod(gracz: Player, s: Stan, tekst: any): any
	local T = D.Teksty
	local t = os.clock()
	if t - s.ostatniKod < D.OdstepKodu or s.zajety then
		return { ok = false, powod = "za_szybko", tekst = T.kod_szybko }
	end
	s.ostatniKod = t
	local k = KodyGry.czystyKod(tekst, D.KodMaks)
	local def = k and (PROBNE[k] or (kody.lista and kody.lista[k]))
	local p = if s.wczytane then poradnik(gracz, s) else "niewiadomo"
	local co = KodyGry.decyzja(s, k, def, kody.lista ~= nil, os.time(), p)
	if co == "czeka" then
		return { ok = true, powod = "czeka", tekst = if p == "trwa" then T.kod_czeka else T.kod_wdrodze }
	elseif co == "odloz" then
		local przed = s.czeka
		s.czeka = KodyGry.odloz(przed, k :: string, def)
		if not zapisz(gracz, s) then
			s.czeka = przed
			return { ok = false, powod = "blad", tekst = T.kod_blad }
		end
		licz("kod_czeka")
		return { ok = true, powod = "czeka", tekst = T.kod_czeka }
	elseif co ~= "wyplac" then
		if co == "zly" then
			licz("kod_zly")
		end
		return { ok = false, powod = co, tekst = ODMOWY[co] }
	end
	s.zajety = true
	local wyplacone = odbierz(gracz, s, { k = k, r = def.rybki, g = def.diamenty, m = def.miejsce })
	s.zajety = false
	if not wyplacone then
		return { ok = false, powod = "blad", tekst = T.kod_blad }
	end
	task.spawn(nadajNumer, gracz, s, 1)
	return { ok = true, tekst = T.kod_ok, nagroda = { rybki = def.rybki, diamenty = def.diamenty } }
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
	local s = stan(gracz)
	gracz:GetAttributeChangedSignal("PoradnikTrwa"):Connect(function()
		if gracz:GetAttribute("PoradnikTrwa") ~= true then
			task.defer(wyplacKolejke, gracz, s)
		end
	end)
	task.spawn(function()
		wczytaj(gracz, s)
		if not s.wczytane then
			return
		end
		if s.numer then
			gracz:SetAttribute("Miejsce100", s.numer)
		end
		wyplacKolejke(gracz, s)
		nadajNumer(gracz, s, 1)
	end)
end
Players.PlayerAdded:Connect(dodany)
for _, g in ipairs(Players:GetPlayers()) do
	dodany(g)
end
-- bez zapisu przy wyjściu (jak Questy): stan gracza mógł już zdjąć profil; każda zmiana zapisuje się od razu
Players.PlayerRemoving:Connect(function(g)
	stany[g] = nil
end)
