--[[
	SklepRobux — zakupy za Robuxy po stronie serwera (Karol 18.12.2026, zadanie: „sklep Robux, tak aby faktycznie już
	można było w nim kupić”; agent Karola). Oferta: src/shared/SklepRobuxDane.

	• Prośba o zakup: ReplicatedStorage/SklepRobuxZdalna (RemoteFunction) — klient podaje TYLKO `id` pozycji:
	    "kup", id → { ok = true } | { ok = false, powod = "nieznana" | "za_szybko" | "masz_juz" | "klasa" | "region" | "profil" }
	  Numer produktu, cenę i to, co gracz dostanie, bierze serwer z SklepRobuxDane; okno zakupu otwiera serwer
	  (PromptGamePassPurchase / PromptProductPurchase).
	    "region" — Diamenty kupują węzły drzewka, wśród nich LUCKY FIND (szansa na dodatkowy składnik = „probability
	    modifier” w zasadach Roblox o płatnych losowaniach). Graczom z PolicyService.ArePaidRandomItemsRestricted (albo
	    gdy usługa nie odpowie) paczek Diamentów nie sprzedajemy — wtedy żaden ich Diament nie jest kupiony za Robuxy.
	    "profil" — profil gracza jeszcze się wczytuje albo gra bez zapisu: zakupu nie dałoby się bezpiecznie zapisać.
	• Podziękowanie: ReplicatedStorage/SklepRobuxZdarzenie (RemoteEvent, serwer → klient) "przyznano", id, ile.
	• Developer Products: JEDYNY MarketplaceService.ProcessReceipt w grze (sprawdzone 18.12: żaden inny skrypt miejsca
	  go nie ustawia; Telemetria tylko liczy zakup). Idempotentnie, według zasad Roblox:
	    1. gracza nie ma na serwerze → NotProcessedYet (Roblox poda paragon znowu przy jego wejściu);
	    2. nieznany produkt → NotProcessedYet (nic nie przepada, ostrzeżenie w konsoli);
	    3. profil niegotowy (Workspace/StanGracza: StanGraczaWczytany ≠ true albo StanGraczaZapis ≠ "aktywny") →
	       czekamy do 20 s, potem NotProcessedYet;
	    4. PurchaseId już w profilu (pakiet "sklep_robux" w DanePakietu) → bez drugiego przyznania;
	       inaczej korzyść + PurchaseId w profilu w JEDNYM kroku bez przerwy (jeden rekord zapisu);
	    5. zapis profilu TERAZ (StanGracza/Sygnaly/ZapiszTeraz) — PurchaseGranted dopiero po udanym zapisie; błąd zapisu
	       → NotProcessedYet (korzyść i PurchaseId zostają w pamięci i pójdą z następnym zapisem; następny paragon
	       znajdzie PurchaseId i nie doda drugi raz).
	  W Studio bez zapisu (próby ze znacznikiem ZapisProbaDo) krok 3 i 5 przepuszcza zakup testowy bez zapisu.
	• Próba w Studio: ServerStorage/SklepRobux/ProbaParagonu (BindableFunction, tylko Studio) — Invoke(paragon) woła ten
	  sam kod co ProcessReceipt i zwraca nazwę decyzji (zakupów testowych narzędzie nie kliknie).

	Karol 19.12.2026 (zadanie: D-306 — nowe produkty za Robuxy; agent Karola). Karnety nadaje jak dotąd
	src/server/Przepustki (atrybut gracza = pole `atrybut` w danych), a ten skrypt daje ich korzyści z profilu:
	• pakiet profilu "sklep_robux" = { p = { [PurchaseId] = os.time() }, n = paragonów, g = Diamentów z paczek,
	  b = sekundy boostu 2X EXP, które zostały (czas GRY), s = { b = true (broń STARTER dana), g = true (Diamenty
	  STARTER dane) }, v = dzień UTC ostatnich Diamentów VIP }. Każdy zapis czyta cały pakiet i zmienia tylko swoje pole.
	• STARTER PACK (atrybut StarterPack): broń z kuźni (Workspace/Kuznia/Sygnaly/Sklep "starter": Rare poziomu 1 klasy
	  gracza, wszystkie oceny B, uid "STARTER") — dopiero gdy gracz ma klasę (atrybut Class); potem flaga s.b. Diamenty
	  (Dane.STARTER.gemy) + flaga s.g w jednym kroku, tylko gdy PolicyService pozwala (jak paczki Diamentów); gdy nie
	  pozwala — sama broń, gdy nie odpowiada — próba co 30 s. Raz na konto (flagi w profilu), po zakupie w grze, przy
	  wejściu (karnet kupiony na stronie gry) i ponownie co 30 s, póki się nie uda (np. pełny plecak).
	• VIP (atrybut Vip): Dane.VIP.gemyDziennie Diamentów raz na dzień UTC (pole v), na tych samych zasadach PolicyService;
	  napis „[VIP]” przed nazwą (Humanoid.DisplayName); 6. miejsce w zagrodzie daje swiat/pety_proba (atrybut Vip);
	  premia EXP — niżej.
	• 2X EXP 30 MIN (Developer Product, pole boostS): paragon dokłada boostS sekund do boostu; koniec boostu =
	  atrybut gracza BoostXPDo (czas serwera, workspace:GetServerTimeNow()); w profilu (pole b) zostaje reszta czasu —
	  zapis co 30 s i przy wyjściu, więc czas płynie tylko w grze.
	• Premie EXP (Dane.PREMIE_XP) się dodają: karnet 2X EXP +1, boost +1, VIP +0,2 → atrybut gracza PremiaXPSklep (np.
	  2,2 = ×3,2); dolicza ją swiat/stan_gracza przy łupie z walki (nie przy nagrodach questów). Atrybut pisze tylko ten
	  skrypt (pętla co sekundę), klient go nie zmieni.
	• D-353 (Paweł 26.12.2026): mikstury — Dane.BOOSTY { xp, gemy, staty }, pole `boost` pozycji mówi, który boost dokłada
	  paragon; reszta czasu w polach b, bg, bs pakietu, koniec w atrybutach BoostXPDo, BoostGemyDo, BoostStatyDo.
	    gemy  — atrybut PremiaGemowSklep = ułamek premii (1 = 2X) do Diamentów z walk i za poziom; dolicza swiat/stan_gracza
	    staty — źródło „sklep_mikstura” w StanGracza/Modyfikatory (+10% sześciu statystyk w walce)
	  Pozycje z `losowanie = true` sprzedajemy tylko graczom, którym pozwala PolicyService. VIP dokłada raz na dzień UTC
	  Dane.VIP.boostDziennieS sekund 2X EXP (pole vb = dzień, niezależnie od Diamentów).
	  ServerStorage.SklepBoosty:Invoke(gracz, rodzaj, sekundy) → true / false: mikstura z innego miejsca niż zakup
	  (src/server/NagrodyDzienne).
	• Atrybut DiamentyZakazane (true / false, gdy PolicyService odpowie) — okno pokazuje wtedy opis bez Diamentów.
	• Próba w Studio: ServerStorage/SklepRobux/ProbaD306 (BindableFunction, tylko Studio) — "stan", gracz · "korzysci",
	  gracz (STARTER, VIP i sety od razu) · "zapisz_boost", gracz · "polityka", gracz, true/false/nil · "dzien_plus", n.

	Paweł 24.12.2026 (D-332, D-333, D-336; agent Pawła) — jajko premium i sety klas:
	• "stan" → { ok = true, jajkoDozwolone = true | false }: czy gracz może kupować płatne losowania (PolicyService).
	  Usługa nie odpowiada (trzy próby) = false, tak samo jak zakaz: karty jajka nie widać, a "kup" odmawia.
	• JAJKO PREMIUM (Developer Products x1 / x5 / x10, pole `jajek`): zakup tylko, gdy PolicyService na pewno pozwala
	  (zakaz albo błąd → powod "region"; to samo sprawdza paragon). Losuje serwer petów (Workspace/PetyProba,
	  SterowanieSerwera "premium_losuj": jawne szanse z danych, bez litości i bez węzłów drzewka, każde jajko osobno).
	  Kolejność w paragonie: PurchaseId + wylosowane pety w polu j pakietu (jeden zapis pakietu) → pety do magazynu
	  gracza ("premium_daj"), nierozdane zostają w j → trwały zapis profilu → PurchaseGranted. Pety, których magazyn nie
	  przyjął, czekają w j i idą do gracza później (co 30 s i przy wejściu). Limit 50 petów z gry (D-203) dotyczy tylko
	  jajek za Rybki, więc nie zatrzymuje kupionych petów.
	  Klient dostaje: "jajko", id pozycji, { wynik po wyniku: { pet, nazwa, rzadkosc, rzadkoscNazwa, kolor, skill, nowy } }
	  (kartę wyników rysuje src/client/WynikiJajkaPremiumClient), a zaraz potem "przyznano", id pozycji, liczba jajek.
	• SETY KLAS (Game Pass, atrybuty z Dane.Sety): części daje kuźnia (Sygnaly/Sklep "set": stałe uid, każda część
	  najwyżej raz — sprzedana nie wraca), flaga w polu z = { [id setu] = true } dopiero po całości; pełny plecak → reszta
	  co 30 s. Klient dostaje "przyznano", id setu, gdy części są w plecaku, i raz na sesję "set_pelno", id setu, ile
	  części czeka na miejsce.
	• Pakiet profilu ma więc też pola: j = { id petów czekających na magazyn }, z = { [id setu] = true }.
	• Próba w Studio: dopóki jajko nie ma numeru produktu, ProbaParagonu przyjmuje ProductId = −(liczba jajek).
]]

local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local RunService = game:GetService("RunService")
local MarketplaceService = game:GetService("MarketplaceService")
local PolicyService = game:GetService("PolicyService")

local Dane = require(RS:WaitForChild("Shared"):WaitForChild("SklepRobuxDane")) :: any
local okT, Telemetria = pcall(function()
	return require(script.Parent:WaitForChild("Telemetria", 10))
end)
if not okT then
	Telemetria = nil
end

local P = "[SklepRobux] "
local PAKIET = "sklep_robux"
local MAKS_PARAGONOW = 100
local ODSTEP_PROSB = 1
local PROFIL_S = 20
local STUDIO = RunService:IsStudio()

-- Karol 19.12 (zadanie: D-306): atrybuty i liczby nowych produktów (z danych)
local function atrybutPozycji(id: string): string
	local p = Dane.pozycja(id)
	return if p and type(p.atrybut) == "string" then p.atrybut else ""
end
local ATR_STARTER = atrybutPozycji("starter")
local ATR_VIP = atrybutPozycji("vip")
local ATR_EXP2X = atrybutPozycji("exp2x")
local BOOSTY: { [string]: any } = Dane.BOOSTY
local ATR_PREMII = "PremiaXPSklep"
local ATR_PREMII_GEMOW = "PremiaGemowSklep"
local ZRODLO_MIKSTURY = "sklep_mikstura"
local ATR_BEZ_DIAMENTOW = "DiamentyZakazane"
local PREMIE = Dane.PREMIE_XP
local STARTER = Dane.STARTER or { gemy = 150 }
local VIP = Dane.VIP or { gemyDziennie = 30 }
local BOOST_MAKS_S = 7 * 24 * 3600 -- zapas przeciw zepsutej liczbie w profilu (tydzień gry = ok. 336 zakupów)
local CO_ILE_KORZYSCI = 30 -- s: ponowienie STARTER / VIP, zapis reszty boostu
local TAG_VIP = "[VIP] "
-- Paweł 24.12.2026 (D-332, D-333): jajko premium i sety klas
local JAJKO = Dane.Jajko or { id = "", zakupy = {} }
local SETY = Dane.Sety or {}
local ODSTEP_STANU = 0.5 -- s: "stan" ma własny limit, żeby nie blokował zakupu
local PROBY_POLITYKI, PRZERWA_POLITYKI = 3, 1 -- ile razy "stan" pyta PolicyService, zanim odpowie „nie”

------------------------------------------------------------ obiekty
local function obiekt(rodzic: Instance, klasa: string, nazwa: string): any
	local o = rodzic:FindFirstChild(nazwa)
	if not o then
		o = Instance.new(klasa)
		o.Name = nazwa
		o.Parent = rodzic
	end
	return o
end
local zdalna: RemoteFunction = obiekt(RS, "RemoteFunction", "SklepRobuxZdalna")
local zdarzenie: RemoteEvent = obiekt(RS, "RemoteEvent", "SklepRobuxZdarzenie")

-- { [numer Developer Product] = pozycja } — Diamenty (gemy) albo mikstura (boostS + boost, D-306, D-353)
local PRODUKTY: { [number]: any } = {}
for _, s in Dane.Sekcje do
	for _, p in s.pozycje do
		if p.rodzaj == "produkt" and type(p.produkt) == "number" and p.produkt > 0
			and (type(p.gemy) == "number" or (type(p.boostS) == "number" and BOOSTY[p.boost] ~= nil)) then
			PRODUKTY[p.produkt] = p
		end
	end
end
for _, p in Dane.WYCOFANE do -- już nie w oknie, ale zapłacony paragon trzeba oddać
	PRODUKTY[p.produkt] = p
end
for _, p in JAJKO.zakupy do -- D-332: jajka premium; bez numeru (0) nie ma sprzedaży, w Studio numer próby = −jajek
	if p.rodzaj == "produkt" and type(p.produkt) == "number" and type(p.jajek) == "number" then
		if p.produkt > 0 then
			PRODUKTY[p.produkt] = p
		elseif STUDIO then
			PRODUKTY[-p.jajek] = p
		end
	end
end

------------------------------------------------------------ stan gracza (Workspace/StanGracza, pakiet Karola)
local function sygnal(nazwa: string): BindableFunction?
	local k = workspace:FindFirstChild("StanGracza")
	if not k or k:GetAttribute("Wygenerowane") ~= true or k:GetAttribute("SerwerStanuGotowy") ~= true then
		return nil
	end
	local sy = k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild(nazwa)
	return if f and f:IsA("BindableFunction") then f else nil
end

local function wolaj(nazwa: string, ...: any): (boolean, any)
	local f = sygnal(nazwa)
	if not f then
		return false, "brak_sygnalu"
	end
	local args = table.pack(...)
	return pcall(function()
		return (f :: BindableFunction):Invoke(table.unpack(args, 1, args.n))
	end)
end

-- "gotowy" (profil wczytany, zapis aktywny) | "bez_zapisu" (wczytany, ale gra bez zapisu) | "czeka" (wczytuje się)
-- | "brak" (atrybutu StanGraczaWczytany nie ma: serwer stanu bez zapisu — np. próba ze znacznikiem ZapisProbaDo)
local function stanProfilu(gracz: Player): string
	if not sygnal("DanePakietu") then
		return "czeka"
	end
	local w = gracz:GetAttribute("StanGraczaWczytany")
	if w == false then
		return "czeka"
	elseif w == nil then
		return "brak"
	end
	return if gracz:GetAttribute("StanGraczaZapis") == "aktywny" then "gotowy" else "bez_zapisu"
end

-- zakup bez trwałego zapisu tylko w Studio (zakupy testowe, próby bez zapisu)
local function profilPrzyjmie(gracz: Player): boolean
	local s = stanProfilu(gracz)
	return s == "gotowy" or (STUDIO and (s == "bez_zapisu" or s == "brak"))
end

-- Karol 19.12 (zadanie: D-306): odczyt całego pakietu (nil = błąd sygnału) i zapis całego pakietu — każdy, kto
-- zmienia jedno pole, zachowuje pozostałe (paragony, boost, flagi STARTER, dzień VIP)
local function czytajPakiet(gracz: Player): any
	local ok, v = wolaj("DanePakietu", "czytaj", gracz, PAKIET)
	if not ok then
		return nil
	end
	return if type(v) == "table" then v else {}
end

local function zapiszPakiet(gracz: Player, v: any): boolean
	local ok, w = wolaj("DanePakietu", "zapisz", gracz, PAKIET, v)
	if not ok or type(w) ~= "table" or w.ok ~= true then
		warn(P .. "zapis pakietu: " .. tostring(if type(w) == "table" then w.powod else w))
		return false
	end
	return true
end

-- zapis profilu od razu po przyznaniu korzyści karnetu (błąd = pójdzie ze zwykłym zapisem; Diamenty i flaga są
-- w tym samym profilu, więc przepadają albo zostają razem — nic się nie podwoi)
local function zapiszTerazCicho(gracz: Player)
	if stanProfilu(gracz) == "gotowy" then
		local ok, w = wolaj("ZapiszTeraz", gracz)
		if not ok or type(w) ~= "table" or w.ok ~= true then
			warn(P .. "zapis po korzyści karnetu: " .. tostring(if type(w) == "table" then w.powod else w))
		end
	end
end

-- Karol 23.12.2026 (zadanie: po samouczku od zera, D-330): pole r pakietu = wszystkie Diamenty dane za Robuxy (paczki,
-- STARTER PACK, VIP). Czyta je serwer poradnika: koniec samouczka zeruje Diamenty, ale kupione zostają.
local function doliczKupione(pakiet: any, ile: number)
	pakiet.r = (tonumber(pakiet.r) or 0) + ile
end

local function dodajGemy(gracz: Player, ile: number)
	local gemy = gracz:GetAttribute("Gems")
	gracz:SetAttribute("Gems", (if type(gemy) == "number" then gemy else 0) + ile)
end

------------------------------------------------------------ PolicyService (płatne losowania)
local polityka: { [Player]: boolean } = {} -- true = wolno dać / sprzedać Diamenty
-- Karol 19.12 (zadanie: D-306): trzy odpowiedzi — "tak", "nie" (zapamiętane) albo "?" (usługa nie odpowiedziała;
-- następne pytanie zapyta znowu)
local function politykaDiamentow(gracz: Player): string
	local z = polityka[gracz]
	if z ~= nil then
		return if z then "tak" else "nie"
	end
	local ok, info = pcall(PolicyService.GetPolicyInfoForPlayerAsync, PolicyService, gracz)
	if not ok or type(info) ~= "table" then
		warn(P .. "PolicyService: " .. tostring(info))
		return "?"
	end
	local wolno = info.ArePaidRandomItemsRestricted ~= true
	polityka[gracz] = wolno
	if gracz.Parent then
		gracz:SetAttribute(ATR_BEZ_DIAMENTOW, not wolno)
	end
	return if wolno then "tak" else "nie"
end

local function wolnoDiamenty(gracz: Player): boolean
	return politykaDiamentow(gracz) == "tak" -- nie wiadomo = ostrożnie
end

------------------------------------------------------------ prośba o zakup (klient podaje tylko id pozycji)
local ostatnio: { [Player]: number } = {}
local ostatniStan: { [Player]: number } = {}
zdalna.OnServerInvoke = function(gracz: Player, polecenie: any, id: any)
	if polecenie == "stan" then -- D-332: czy pokazać jajko premium
		local t = os.clock()
		if ostatniStan[gracz] and t - ostatniStan[gracz] < ODSTEP_STANU then
			return { ok = false, powod = "za_szybko" }
		end
		ostatniStan[gracz] = t
		local wolno = politykaDiamentow(gracz)
		for _ = 2, PROBY_POLITYKI do
			if wolno ~= "?" or not gracz.Parent then
				break
			end
			task.wait(PRZERWA_POLITYKI)
			wolno = politykaDiamentow(gracz)
		end
		return { ok = true, jajkoDozwolone = wolno == "tak" }
	end
	if polecenie ~= "kup" then
		return { ok = false, powod = "nieznana" }
	end
	local teraz = os.clock()
	if ostatnio[gracz] and teraz - ostatnio[gracz] < ODSTEP_PROSB then
		return { ok = false, powod = "za_szybko" }
	end
	ostatnio[gracz] = teraz
	local p = Dane.pozycja(id)
	if not p or type(p.produkt) ~= "number" or p.produkt <= 0 then
		return { ok = false, powod = "nieznana" }
	end
	if p.rodzaj == "pass" then
		if type(p.atrybut) == "string" and gracz:GetAttribute(p.atrybut) == true then
			return { ok = false, powod = "masz_juz" }
		end
		-- Karol 26.12.2026: „gra nie powinna mnie puścić do zakupu zestawu maga, jak jestem zwiadowcą” — set tylko swojej klasy
		if type(p.klasa) == "string" and gracz:GetAttribute("Class") ~= p.klasa then
			return { ok = false, powod = "klasa" }
		end
		if p.losowanie == true and not wolnoDiamenty(gracz) then
			return { ok = false, powod = "region" }
		end
		MarketplaceService:PromptGamePassPurchase(gracz, p.produkt)
		return { ok = true }
	elseif p.rodzaj == "produkt" then
		-- Karol 19.12 (zadanie: D-306): PolicyService tylko przy Diamentach (boost 2X EXP to nie losowanie)
		-- D-332: jajko premium to płatne losowanie — ten sam zakaz
		-- D-353: mikstura Diamentów (`losowanie`) tak samo
		if (type(p.gemy) == "number" or type(p.jajek) == "number" or p.losowanie == true) and not wolnoDiamenty(gracz) then
			return { ok = false, powod = "region" }
		end
		if not profilPrzyjmie(gracz) then
			return { ok = false, powod = "profil" }
		end
		MarketplaceService:PromptProductPurchase(gracz, p.produkt)
		return { ok = true }
	end
	return { ok = false, powod = "nieznana" }
end

------------------------------------------------------------ blokada odczyt → zmiana → zapis pakietu
local zajety: { [Player]: boolean } = {}
local function zablokuj(gracz: Player, czekajS: number): boolean
	local t = os.clock()
	while zajety[gracz] and gracz.Parent and os.clock() - t < czekajS do
		task.wait(0.2)
	end
	if zajety[gracz] or not gracz.Parent then
		return false
	end
	zajety[gracz] = true
	return true
end

------------------------------------------------------------ mikstury (D-306, D-353): czas gry w profilu
local boostWczytany: { [Player]: boolean } = {}

local function resztaBoostu(gracz: Player, rodzaj: string): number
	local d = gracz:GetAttribute(BOOSTY[rodzaj].atrybut)
	if type(d) ~= "number" or d ~= d then
		return 0
	end
	return math.max(0, d - workspace:GetServerTimeNow())
end

-- reszta boostów z profilu → atrybuty z końcem (raz po wczytaniu profilu; woła się pod blokadą)
local function wczytajBoost(gracz: Player, pakiet: any)
	if boostWczytany[gracz] then
		return
	end
	for _, B in BOOSTY do
		local b = if type(pakiet) == "table" then pakiet[B.pole] else nil
		if type(b) == "number" and b == b and b > 0 then
			gracz:SetAttribute(B.atrybut, workspace:GetServerTimeNow() + math.min(b, BOOST_MAKS_S))
		end
	end
	boostWczytany[gracz] = true
end

-- reszta boostów (w sekundach, w górę) → pola b, bg, bs profilu; czekajS = ile czekać na blokadę
local function zapiszBoost(gracz: Player, czekajS: number): boolean
	if not boostWczytany[gracz] or not profilPrzyjmie(gracz) then
		return false
	end
	if not zablokuj(gracz, czekajS) then
		return false
	end
	local ok, w = pcall(function(): boolean
		local pakiet = czytajPakiet(gracz)
		if not pakiet then
			return false
		end
		local zmiana = false
		for rodzaj, B in BOOSTY do
			local reszta = math.ceil(resztaBoostu(gracz, rodzaj))
			local nowe = if reszta > 0 then reszta else nil
			if pakiet[B.pole] ~= nowe then
				pakiet[B.pole] = nowe
				zmiana = true
			end
		end
		return if zmiana then zapiszPakiet(gracz, pakiet) else true
	end)
	zajety[gracz] = nil
	if not ok then
		warn(P .. "zapis boostu: " .. tostring(w))
		return false
	end
	return w
end

------------------------------------------------------------ jajko premium (D-332): losowanie i pety z pola j
local jajkaCzekaja: { [Player]: boolean } = {} -- w polu j profilu są pety, których magazyn jeszcze nie przyjął
local jajkaZablokowane: { [Player]: boolean } = {} -- pety dane, a pole j nie dało się wyczyścić: nic więcej w tej sesji
local pokazJajek: { [Player]: { [string]: any } } = {} -- [PurchaseId] = wyniki do pokazania po trwałym zapisie

local function serwerPetow(polecenie: string, gracz: Player, a: any, b: any): any
	local k = workspace:FindFirstChild("PetyProba")
	if not k or k:GetAttribute("SerwerPetowGotowy") ~= true then
		return nil
	end
	local sy = k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild("SterowanieSerwera")
	if not (f and f:IsA("BindableFunction")) then
		return nil
	end
	local ok, w = pcall(function()
		return (f :: BindableFunction):Invoke(polecenie, gracz, a, b)
	end)
	if not ok or type(w) ~= "table" then
		warn(P .. "serwer petów (" .. polecenie .. "): " .. tostring(w))
		return nil
	end
	return w
end

-- pety z pola j pakietu → magazyn gracza; w j zostają tylko nieprzyjęte. Woła się pod blokadą, zaraz po odczycie albo
-- zapisie pakietu (bez przerwy między „dane” a „wyczyszczone z j”). Zwraca { [id peta] = true } nowych gatunków.
local function rozdajJajka(gracz: Player, pakiet: any): { [string]: boolean }
	local nowe: { [string]: boolean } = {}
	local czeka = if type(pakiet.j) == "table" then pakiet.j else {}
	if #czeka == 0 or jajkaZablokowane[gracz] then
		jajkaCzekaja[gracz] = nil
		return nowe
	end
	local w = serwerPetow("premium_daj", gracz, czeka)
	if not w or w.ok ~= true then
		jajkaCzekaja[gracz] = true
		return nowe
	end
	for _, d in w.dane do
		if d.nowy then
			nowe[d.pet] = true
		end
	end
	if #w.dane > 0 then
		local nowy = table.clone(pakiet)
		nowy.j = if #w.reszta > 0 then w.reszta else nil
		if not zapiszPakiet(gracz, nowy) and not zapiszPakiet(gracz, nowy) then
			jajkaZablokowane[gracz] = true
			warn(P .. "jajko premium: pety dane, a pole j zostało w profilu")
		end
		print(string.format("%sjajko premium: %d petów do magazynu, czeka %d", P, #w.dane, #w.reszta))
	end
	jajkaCzekaja[gracz] = if #w.reszta > 0 and not jajkaZablokowane[gracz] then true else nil
	return nowe
end

-- pety, które zostały w polu j (magazyn wtedy ich nie przyjął albo serwer padł w trakcie); true = coś doszło
local function dokonczJajka(gracz: Player): boolean
	if not jajkaCzekaja[gracz] then
		return false
	end
	local pakiet = czytajPakiet(gracz)
	if not pakiet then
		return false
	end
	local bylo = if type(pakiet.j) == "table" then #pakiet.j else 0
	rozdajJajka(gracz, pakiet)
	return bylo > 0 and not jajkaCzekaja[gracz]
end

------------------------------------------------------------ paragony Developer Products (jedyny ProcessReceipt)
local function przetworz(info: any): Enum.ProductPurchaseDecision
	if type(info) ~= "table" then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local gracz = Players:GetPlayerByUserId(info.PlayerId)
	if not gracz then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local p = PRODUKTY[info.ProductId]
	if not p then
		warn(P .. "nieznany produkt " .. tostring(info.ProductId) .. " — paragon czeka")
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local idZakupu = tostring(info.PurchaseId or "")
	if idZakupu == "" or #idZakupu > 200 then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	-- 3. profil gotowy (wejście gracza: wczytywanie trwa kilka sekund)
	local t0 = os.clock()
	while gracz.Parent and os.clock() - t0 < PROFIL_S do
		local s = stanProfilu(gracz)
		-- „brak” tuż po wejściu bywa chwilą przed ustawieniem StanGraczaWczytany — czekamy 3 s
		if s ~= "czeka" and not (s == "brak" and os.clock() - t0 < 3) then
			break
		end
		task.wait(0.5)
	end
	if not gracz.Parent or not profilPrzyjmie(gracz) then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	-- D-332: jajko premium losujemy tylko graczowi, któremu PolicyService na to pozwala (okno zakupu może otworzyć
	-- sam klient, z pominięciem "kup"); paragon już zapisany w profilu przechodzi dalej — tam nic się nie losuje
	if type(p.jajek) == "number" then
		local pakiet = czytajPakiet(gracz)
		local znany = pakiet ~= nil and type(pakiet.p) == "table" and pakiet.p[idZakupu] ~= nil
		if not znany and politykaDiamentow(gracz) ~= "tak" then
			warn(P .. "jajko premium: PolicyService nie pozwala na płatne losowania — paragon czeka")
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end
	end
	-- jeden zapis pakietu gracza naraz (odczyt → dopisanie → zapis)
	if not zablokuj(gracz, 30) then
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local ok, decyzja = pcall(function(): Enum.ProductPurchaseDecision
		-- 4. odczyt pakietu i przyznanie bez przerwy (bez task.wait między odczytem a zapisem w pamięci)
		local pakiet = czytajPakiet(gracz)
		if not pakiet then
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end
		local paragony = if type(pakiet.p) == "table" then pakiet.p else {}
		local nowy = paragony[idZakupu] == nil
		-- D-332: losowanie przed jakąkolwiek zmianą — bez serwera petów paragon czeka, nic nie zapisane
		local wylosowane: { any }? = nil
		if nowy and type(p.jajek) == "number" then
			local w = serwerPetow("premium_losuj", gracz, JAJKO.id, p.jajek)
			if not w or w.ok ~= true or type(w.wyniki) ~= "table" or #w.wyniki ~= p.jajek then
				warn(P .. "jajko premium: serwer petów nie wylosował (" .. tostring(w and w.powod) .. ") — paragon czeka")
				return Enum.ProductPurchaseDecision.NotProcessedYet
			end
			wylosowane = w.wyniki
		end
		if nowy then
			paragony[idZakupu] = os.time()
			-- najwyżej MAKS_PARAGONOW najnowszych (stary, już potwierdzony paragon Roblox nie poda drugi raz)
			local lista = {}
			for k, t in paragony do
				table.insert(lista, { k, if type(t) == "number" then t else 0 })
			end
			if #lista > MAKS_PARAGONOW then
				table.sort(lista, function(a, b)
					return a[2] > b[2]
				end)
				for i = MAKS_PARAGONOW + 1, #lista do
					paragony[lista[i][1]] = nil
				end
			end
			-- Karol 19.12 (zadanie: D-306): nowy pakiet = stary z dopisanym paragonem (zostają pola b, s, v)
			local nowyPakiet = table.clone(pakiet)
			nowyPakiet.p = paragony
			nowyPakiet.n = (tonumber(pakiet.n) or 0) + 1
			local doBoostu = nil
			if type(p.gemy) == "number" then
				nowyPakiet.g = (tonumber(pakiet.g) or 0) + p.gemy
				doliczKupione(nowyPakiet, p.gemy)
			end
			if type(p.boostS) == "number" then
				wczytajBoost(gracz, pakiet) -- reszta z profilu, jeśli pętla jeszcze jej nie wczytała
				doBoostu = math.min(math.ceil(resztaBoostu(gracz, p.boost)) + p.boostS, BOOST_MAKS_S)
				nowyPakiet[BOOSTY[p.boost].pole] = doBoostu
			end
			if wylosowane then
				local czeka = {}
				for _, id in if type(pakiet.j) == "table" then pakiet.j else {} do
					table.insert(czeka, id)
				end
				for _, w in wylosowane do
					table.insert(czeka, w.pet)
				end
				nowyPakiet.j = czeka
			end
			if not zapiszPakiet(gracz, nowyPakiet) then
				return Enum.ProductPurchaseDecision.NotProcessedYet
			end
			if type(p.gemy) == "number" then
				dodajGemy(gracz, p.gemy)
				print(string.format("%s+%d Diamentów (%s)", P, p.gemy, p.id))
			end
			if doBoostu then
				gracz:SetAttribute(BOOSTY[p.boost].atrybut, workspace:GetServerTimeNow() + doBoostu)
				print(string.format("%s+%d s boostu %s (%s), razem %d s", P, p.boostS, BOOSTY[p.boost].napis, p.id, doBoostu))
			end
			if wylosowane then
				local nowe = rozdajJajka(gracz, nowyPakiet)
				for _, w in wylosowane do -- „nowy” tylko przy pierwszej kopii gatunku w tym zakupie
					w.nowy = nowe[w.pet] == true
					nowe[w.pet] = nil
				end
				local moje = pokazJajek[gracz] or {}
				moje[idZakupu] = wylosowane
				pokazJajek[gracz] = moje
				print(string.format("%sjajko premium: zakup %s, wylosowano %d", P, p.id, #wylosowane))
			end
		end
		-- 5. trwały zapis przed potwierdzeniem (także dla paragonu już w pamięci — mógł jeszcze nie trafić do zapisu)
		if stanProfilu(gracz) == "gotowy" then
			local okS, w = wolaj("ZapiszTeraz", gracz)
			if not okS or type(w) ~= "table" or w.ok ~= true then
				warn(P .. "zapis po zakupie nie wyszedł (" .. tostring(if type(w) == "table" then w.powod else w)
					.. ") — paragon czeka, zakup pójdzie z następnym zapisem")
				return Enum.ProductPurchaseDecision.NotProcessedYet
			end
		elseif not STUDIO then
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end
		if nowy then
			if Telemetria and type(Telemetria.zakup) == "function" then
				pcall(Telemetria.zakup, gracz, info.ProductId, info.CurrencySpent, p.nazwa)
			end
			if type(p.jajek) ~= "number" then
				zdarzenie:FireClient(gracz, "przyznano", p.id, if type(p.gemy) == "number" then p.gemy else p.boostS)
			end
		end
		-- D-332: wynik losowania dopiero po trwałym zapisie (także gdy zapis udał się dopiero przy ponowionym paragonie)
		local pokaz = if pokazJajek[gracz] then pokazJajek[gracz][idZakupu] else nil
		if pokaz then
			pokazJajek[gracz][idZakupu] = nil
			zdarzenie:FireClient(gracz, "jajko", p.id, pokaz)
			zdarzenie:FireClient(gracz, "przyznano", p.id, #pokaz)
		end
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end)
	zajety[gracz] = nil
	if not ok then
		warn(P .. "paragon: " .. tostring(decyzja))
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	return decyzja
end

MarketplaceService.ProcessReceipt = przetworz

------------------------------------------------------------ korzyści karnetów STARTER PACK i VIP (D-306)
local przesuniecieDnia = 0 -- tylko próby w Studio (ProbaD306 "dzien_plus")
local function dzienUTC(): number
	return os.time() // 86400 + przesuniecieDnia
end

local function sygnalKuzni(): BindableFunction?
	local k = workspace:FindFirstChild("Kuznia")
	if not k or k:GetAttribute("SerwerKuzniGotowy") ~= true then
		return nil
	end
	local sy = k:FindFirstChild("Sygnaly")
	local f = sy and sy:FindFirstChild("Sklep")
	return if f and f:IsA("BindableFunction") then f else nil
end

local pelnyPlecak: { [Player]: boolean } = {} -- komunikat „zrób miejsce” najwyżej raz na sesję

-- STARTER PACK: broń (kuźnia) i Diamenty — każda część z własną flagą w pakiecie; zwraca opis tego, co dano teraz
local function korzysciStartera(gracz: Player): any
	if ATR_STARTER == "" or gracz:GetAttribute(ATR_STARTER) ~= true then
		return nil
	end
	local pakiet = czytajPakiet(gracz)
	if not pakiet then
		return nil
	end
	local bylo = if type(pakiet.s) == "table" then pakiet.s else {}
	local s = table.clone(bylo)
	local dano: { bron: string?, gemy: number? } = {}
	-- broń: dopiero gdy gracz wybrał klasę (inaczej dostałby broń klasy domyślnej)
	local klasa = gracz:GetAttribute("Class")
	if s.b ~= true and type(klasa) == "string" and klasa ~= "" then
		local f = sygnalKuzni()
		if f then
			local okK, w = pcall(function()
				return (f :: BindableFunction):Invoke("starter", gracz)
			end)
			if okK and type(w) == "table" and w.ok == true then
				s.b = true
				if w.juz ~= true then
					dano.bron = if type(w.przedmiot) == "table" and type(w.przedmiot.nazwa) == "string" then w.przedmiot.nazwa
						else "Rare weapon"
				end
			elseif okK and type(w) == "table" and w.powod == "pelno" and not pelnyPlecak[gracz] then
				pelnyPlecak[gracz] = true
				zdarzenie:FireClient(gracz, "starter_pelno")
			elseif not okK then
				warn(P .. "kuźnia (starter): " .. tostring(w))
			end
		end
	end
	-- Diamenty: tylko gdy PolicyService pozwala ("nie" = bez Diamentów, "?" = następnym razem)
	local dodacGemy = s.g ~= true and politykaDiamentow(gracz) == "tak"
	if dodacGemy then
		s.g = true
	end
	if s.b ~= bylo.b or dodacGemy then
		local nowy = table.clone(pakiet)
		nowy.s = s
		if dodacGemy then
			doliczKupione(nowy, STARTER.gemy)
		end
		if not zapiszPakiet(gracz, nowy) then
			return nil -- broń (jeśli dana) ma uid STARTER: następna próba znajdzie ją i postawi flagę
		end
		if dodacGemy then
			dodajGemy(gracz, STARTER.gemy)
			dano.gemy = STARTER.gemy
		end
	end
	if dano.bron or dano.gemy then
		print(string.format("%sSTARTER PACK: broń %s, Diamenty %s", P, tostring(dano.bron), tostring(dano.gemy)))
		return dano
	end
	return nil
end

-- D-353: mikstura z nagród dziennych (src/server/NagrodyDzienne) — ta sama blokada i to samo pole profilu co paragon
local function dolozBoost(gracz: any, rodzaj: any, sekundy: any): boolean
	if typeof(gracz) ~= "Instance" or not gracz:IsA("Player") or BOOSTY[rodzaj] == nil
		or type(sekundy) ~= "number" or sekundy ~= sekundy or sekundy <= 0 then
		return false
	end
	if not profilPrzyjmie(gracz) or not zablokuj(gracz, 5) then
		return false
	end
	local ok, w = pcall(function(): boolean
		local pakiet = czytajPakiet(gracz)
		if not pakiet then
			return false
		end
		wczytajBoost(gracz, pakiet)
		local razem = math.min(math.ceil(resztaBoostu(gracz, rodzaj)) + sekundy, BOOST_MAKS_S)
		local nowy = table.clone(pakiet)
		nowy[BOOSTY[rodzaj].pole] = razem
		if not zapiszPakiet(gracz, nowy) then
			return false
		end
		gracz:SetAttribute(BOOSTY[rodzaj].atrybut, workspace:GetServerTimeNow() + razem)
		return true
	end)
	zajety[gracz] = nil
	if not ok then
		warn(P .. "mikstura z nagrody: " .. tostring(w))
	end
	return ok and w == true
end
obiekt(game:GetService("ServerStorage"), "BindableFunction", "SklepBoosty").OnInvoke = dolozBoost

-- VIP, raz na dzień UTC: Diamenty (pole v; tylko gdy PolicyService pozwala) i mikstura 2X EXP (pole vb; D-353).
-- Zwraca { gemy = n?, boostS = n? } — to, co doszło teraz.
local function korzysciVip(gracz: Player): any
	if ATR_VIP == "" or gracz:GetAttribute(ATR_VIP) ~= true then
		return nil
	end
	local pakiet = czytajPakiet(gracz)
	if not pakiet then
		return nil
	end
	local dzis = dzienUTC()
	local gemy = if pakiet.v ~= dzis and politykaDiamentow(gracz) == "tak" then VIP.gemyDziennie else nil
	local boostS = if pakiet.vb ~= dzis then VIP.boostDziennieS else nil
	if not gemy and not boostS then
		return nil
	end
	local nowy = table.clone(pakiet)
	local koniec = 0
	if gemy then
		nowy.v = dzis
		doliczKupione(nowy, gemy)
	end
	if boostS then
		wczytajBoost(gracz, pakiet) -- reszta z profilu, jeśli pętla jeszcze jej nie wczytała
		koniec = math.min(math.ceil(resztaBoostu(gracz, "xp")) + boostS, BOOST_MAKS_S)
		nowy.vb = dzis
		nowy[BOOSTY.xp.pole] = koniec
	end
	if not zapiszPakiet(gracz, nowy) then
		return nil
	end
	if gemy then
		dodajGemy(gracz, gemy)
	end
	if boostS then
		gracz:SetAttribute(BOOSTY.xp.atrybut, workspace:GetServerTimeNow() + koniec)
	end
	print(string.format("%sVIP: +%d Diamentów, +%d s 2X EXP (dzień %d)", P, gemy or 0, boostS or 0, dzis))
	return { gemy = gemy, boostS = boostS }
end

-- SETY KLAS (D-333): części z kuźni, flaga w polu z po całym secie; zwraca { { id, nowe, brak } } do pokazania
local setPelny: { [Player]: { [string]: boolean } } = {} -- „zrób miejsce” najwyżej raz na sesję i set
local function maSet(gracz: Player): boolean
	for _, s in SETY do
		if gracz:GetAttribute(s.atrybut) == true then
			return true
		end
	end
	return false
end

local function korzysciSetow(gracz: Player): { any }
	local wynik = {}
	if not maSet(gracz) then
		return wynik
	end
	local pakiet = czytajPakiet(gracz)
	if not pakiet then
		return wynik
	end
	local dane = if type(pakiet.z) == "table" then table.clone(pakiet.z) else {}
	local zmiana = false
	for _, s in SETY do
		if gracz:GetAttribute(s.atrybut) == true and dane[s.id] ~= true then
			local f = sygnalKuzni()
			if not f then
				break -- kuźnia jeszcze wstaje: następna próba za 30 s
			end
			local okK, w = pcall(function()
				return (f :: BindableFunction):Invoke("set", gracz, s.id)
			end)
			if okK and type(w) == "table" and (w.ok == true or w.powod == "pelno") then
				if w.ok == true then
					dane[s.id] = true
					zmiana = true
				end
				local nowe, brak = tonumber(w.nowe) or 0, tonumber(w.brak) or 0
				if nowe > 0 or brak > 0 then
					table.insert(wynik, { id = s.id, nowe = nowe, brak = brak })
				end
				if nowe > 0 then
					print(string.format("%sset %s: %d części, czeka %d", P, s.id, nowe, brak))
				end
			elseif not okK or type(w) ~= "table" or (w.powod ~= "zajety" and w.powod ~= "nieczynna") then
				warn(P .. "kuźnia (set " .. s.id .. "): " .. tostring(if type(w) == "table" then w.powod else w))
			end
		end
	end
	if zmiana then
		local nowy = table.clone(pakiet)
		nowy.z = dane
		zapiszPakiet(gracz, nowy) -- bez flagi nic się nie podwoi: kuźnia zna stałe uid i części już danych nie powtarza
	end
	return wynik
end

local korzysciTrwaja: { [Player]: boolean } = {}
local function korzysci(gracz: Player, czekajS: number): boolean
	if korzysciTrwaja[gracz] or not profilPrzyjmie(gracz) then
		return false
	end
	if gracz:GetAttribute(ATR_STARTER) ~= true and gracz:GetAttribute(ATR_VIP) ~= true and not maSet(gracz)
		and not jajkaCzekaja[gracz] then
		return true
	end
	korzysciTrwaja[gracz] = true
	local ok, blad = pcall(function()
		if not zablokuj(gracz, czekajS) then
			return
		end
		local okW, st, vip, sety, jajka = pcall(function(): (any, any, any, any)
			return korzysciStartera(gracz), korzysciVip(gracz), korzysciSetow(gracz), dokonczJajka(gracz)
		end)
		zajety[gracz] = nil
		if not okW then
			warn(P .. "korzyści karnetów: " .. tostring(st))
			return
		end
		local czesci = 0
		for _, x in sety do
			czesci += x.nowe
		end
		if st or vip or czesci > 0 or jajka then
			zapiszTerazCicho(gracz)
		end
		for _, x in sety do
			if x.nowe > 0 then
				zdarzenie:FireClient(gracz, "przyznano", x.id, x.nowe)
			end
			local powiedziane = setPelny[gracz] or {}
			if x.brak > 0 and not powiedziane[x.id] then
				powiedziane[x.id] = true
				setPelny[gracz] = powiedziane
				zdarzenie:FireClient(gracz, "set_pelno", x.id, x.brak)
			end
		end
		if st then
			zdarzenie:FireClient(gracz, "starter", st.bron, st.gemy)
		end
		if vip then
			zdarzenie:FireClient(gracz, "vip_dzienne", vip.gemy, vip.boostS)
		end
	end)
	korzysciTrwaja[gracz] = nil
	if not ok then
		warn(P .. "korzyści: " .. tostring(blad))
	end
	return ok
end

------------------------------------------------------------ premie EXP i Diamentów, statystyki, napis VIP, pętla
local function premiaGracza(gracz: Player): number
	local p = 0
	if ATR_EXP2X ~= "" and gracz:GetAttribute(ATR_EXP2X) == true then
		p += PREMIE.Exp2x
	end
	if ATR_VIP ~= "" and gracz:GetAttribute(ATR_VIP) == true then
		p += PREMIE.Vip
	end
	if resztaBoostu(gracz, "xp") > 0 then
		p += PREMIE.boost
	end
	return p
end

-- D-353: mikstura statystyk — jedno źródło modyfikatorów w stanie gracza; ustawiane i zdejmowane raz, przy zmianie
local MOD_STATOW = { procent = {} }
for _, a in { "Strength", "Constitution", "Intelligence", "Dexterity", "Luck", "Armor" } do
	MOD_STATOW.procent[a] = BOOSTY.staty.procent
end
local statyWzmocnione: { [Player]: boolean } = {}
local function ustawStaty(gracz: Player)
	local chce = resztaBoostu(gracz, "staty") > 0
	if (statyWzmocnione[gracz] == true) == chce then
		return
	end
	local ok, w
	if chce then
		ok, w = wolaj("Modyfikatory", "ustaw", gracz, ZRODLO_MIKSTURY, MOD_STATOW)
	else
		ok, w = wolaj("Modyfikatory", "usun", gracz, ZRODLO_MIKSTURY)
	end
	if ok and type(w) == "table" and w.ok == true then
		statyWzmocnione[gracz] = chce -- odmowa (profil się wczytuje) → następna próba za sekundę
	end
end

local function tagVip(gracz: Player)
	if ATR_VIP == "" or gracz:GetAttribute(ATR_VIP) ~= true then
		return
	end
	local ch = gracz.Character
	local h = ch and ch:FindFirstChildOfClass("Humanoid")
	if h then
		local chce = TAG_VIP .. gracz.DisplayName
		if h.DisplayName ~= chce then
			h.DisplayName = chce
		end
	end
end

local pilne: { [Player]: boolean } = {} -- karnet przyszedł: korzyści przy najbliższym tiku, nie za 30 s
local function tik(gracz: Player, licznik: number)
	if not gracz.Parent then
		return
	end
	-- boost skończony: atrybut znika, reszta 0 idzie do profilu
	for _, B in BOOSTY do
		local d = gracz:GetAttribute(B.atrybut)
		if type(d) == "number" and d <= workspace:GetServerTimeNow() then
			gracz:SetAttribute(B.atrybut, nil)
			task.spawn(zapiszBoost, gracz, 5)
		end
	end
	local premie = { [ATR_PREMII] = premiaGracza(gracz),
		[ATR_PREMII_GEMOW] = if resztaBoostu(gracz, "gemy") > 0 then BOOSTY.gemy.mnoznik - 1 else 0 }
	for atrybut, p in premie do
		local chce = if p > 0 then p else nil
		if gracz:GetAttribute(atrybut) ~= chce then
			gracz:SetAttribute(atrybut, chce)
		end
	end
	ustawStaty(gracz)
	tagVip(gracz)
	if not profilPrzyjmie(gracz) then
		return
	end
	if not boostWczytany[gracz] and not zajety[gracz] then
		zajety[gracz] = true
		local ok, blad = pcall(function()
			local pakiet = czytajPakiet(gracz)
			if pakiet then
				wczytajBoost(gracz, pakiet)
				if type(pakiet.j) == "table" and #pakiet.j > 0 then -- D-332: pety z zakupu, które czekają na magazyn
					jajkaCzekaja[gracz] = true
					pilne[gracz] = true
				end
			end
		end)
		zajety[gracz] = nil
		if not ok then
			warn(P .. "wczytanie boostu: " .. tostring(blad))
		end
	end
	if pilne[gracz] or licznik % CO_ILE_KORZYSCI == 0 then
		pilne[gracz] = nil
		task.spawn(korzysci, gracz, 5)
	end
	if licznik % CO_ILE_KORZYSCI == 15 then
		for rodzaj in BOOSTY do
			if resztaBoostu(gracz, rodzaj) > 0 then
				task.spawn(zapiszBoost, gracz, 5)
				break
			end
		end
	end
end

local function nowyGracz(gracz: Player)
	pilne[gracz] = true
	local atrybuty = { ATR_STARTER, ATR_VIP, "Class", "StanGraczaWczytany" }
	for _, s in SETY do
		table.insert(atrybuty, s.atrybut) -- D-333: części setu zaraz po zakupie
	end
	for _, a in atrybuty do
		if a ~= "" then
			gracz:GetAttributeChangedSignal(a):Connect(function()
				pilne[gracz] = true
			end)
		end
	end
	gracz.CharacterAdded:Connect(function()
		task.defer(tagVip, gracz)
	end)
end
Players.PlayerAdded:Connect(nowyGracz)
for _, g in Players:GetPlayers() do
	nowyGracz(g)
end

task.spawn(function()
	local licznik = 0
	while true do
		task.wait(1)
		licznik += 1
		for _, g in Players:GetPlayers() do
			local ok, blad = pcall(tik, g, licznik)
			if not ok then
				warn(P .. "tik: " .. tostring(blad))
			end
		end
	end
end)

Players.PlayerRemoving:Connect(function(g)
	-- reszta boostu do profilu (kolejność słuchaczy wyjścia nie jest pewna: gdy stan gracza zapisał profil wcześniej,
	-- zostaje reszta z zapisu sprzed najwyżej 30 s — gracz zyskuje te sekundy, nie traci)
	if boostWczytany[g] then
		pcall(zapiszBoost, g, 2)
	end
	statyWzmocnione[g] = nil
	polityka[g] = nil
	ostatnio[g] = nil
	boostWczytany[g] = nil
	pilne[g] = nil
	pelnyPlecak[g] = nil
	korzysciTrwaja[g] = nil
	ostatniStan[g] = nil
	setPelny[g] = nil
	jajkaCzekaja[g] = nil
	jajkaZablokowane[g] = nil
	pokazJajek[g] = nil
end)

-- haczyki próby (tylko Studio): paragon tą samą ścieżką co ProcessReceipt; D-306 — korzyści karnetów i boost
if STUDIO then
	local folder = obiekt(ServerStorage, "Folder", "SklepRobux")
	local f: BindableFunction = obiekt(folder, "BindableFunction", "ProbaParagonu")
	f.OnInvoke = function(info: any)
		return przetworz(info).Name
	end
	local f2: BindableFunction = obiekt(folder, "BindableFunction", "ProbaD306")
	f2.OnInvoke = function(polecenie: any, gracz: any, a: any)
		if polecenie == "dzien_plus" then
			przesuniecieDnia += if type(gracz) == "number" then math.floor(gracz) else 1
			return { ok = true, dzien = dzienUTC() }
		end
		if typeof(gracz) ~= "Instance" or not gracz:IsA("Player") or gracz.Parent ~= Players then
			return { ok = false, powod = "zly_gracz" }
		end
		if polecenie == "stan" then
			local h = gracz.Character and gracz.Character:FindFirstChildOfClass("Humanoid")
			return { ok = true, pakiet = czytajPakiet(gracz), premia = gracz:GetAttribute(ATR_PREMII),
				premiaGemow = gracz:GetAttribute(ATR_PREMII_GEMOW), resztaGemow = resztaBoostu(gracz, "gemy"), resztaStatow = resztaBoostu(gracz, "staty"),
				resztaBoostu = resztaBoostu(gracz, "xp"), boostWczytany = boostWczytany[gracz] == true,
				bezDiamentow = gracz:GetAttribute(ATR_BEZ_DIAMENTOW), gemy = gracz:GetAttribute("Gems"),
				nazwa = if h then h.DisplayName else nil, profil = stanProfilu(gracz), dzien = dzienUTC() }
		elseif polecenie == "korzysci" then
			return { ok = korzysci(gracz, 10) }
		elseif polecenie == "zapisz_boost" then
			return { ok = zapiszBoost(gracz, 10) }
		elseif polecenie == "polityka" then
			polityka[gracz] = if a == nil then nil else a == true
			gracz:SetAttribute(ATR_BEZ_DIAMENTOW, if a == nil then nil else a ~= true)
			return { ok = true }
		end
		return { ok = false, powod = "nieznane_polecenie" }
	end
end
