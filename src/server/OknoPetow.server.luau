--!strict
--[[
	OknoPetow (serwer) — dane i polecenia dla okna petów w HUD (Paweł 25.11, src/client/OknoPetowClient.client.luau).

	Pety i ich premie liczy serwer petów Karola (Workspace/PetyProba). Tutaj tylko wołamy jego haczyk
	Sygnaly/SterowanieSerwera ("stan", "wybierz" z pominięciem zasięgu zagrody) i czytamy jego dane (Moduly/DanePetow,
	Moduly/LogikaPetow) — bez zmian w jego plikach.

	Czego jego stan dziś nie umie (pytanie do Karola w sejfie):
	  - ma JEDNEGO aktywnego peta: slot 1 okna = jego aktywny pet (premia działa); slot 2 trzymamy tylko tutaj,
	    w pamięci serwera (pokazuje się w oknie, premii nie daje i znika po wyjściu z gry); od 29.11 idzie też
	    za graczem (atrybut gracza PetAktywny2 → klient petów);
	  - nie ma usuwania petów: DELETE odpowiada „jeszcze nie”.

	10.12.2026 (agent Karola, błąd zgłoszony przez Karola: „nie da się odłożyć peta do zagrody”): zdjęcie peta ze
	slotu 1 bez peta w slocie 2 oraz UNEQUIP ALL odstawiają go haczykiem "odstaw" serwera petów (bez zasięgu
	zagrody) — pet wraca do zagrody. Zdjęty strażnik „tylko Studio” (pakiet petów jest w wydaniu od 3.12).

	26.11 (agent Karola, za zgodą Karola): każdy pet ma w wierszu swoje Rybki na sekundę w zagrodzie (rybki_s, napis
	rybki „+0.04/s”, wZagrodzie — czy stoi tam teraz) i cenę kopii (sprzedaz); "sprzedaj" przekazuje listę do serwera
	petów Karola (on decyduje, sprawdza i płaci — haczyk "sprzedaj").

	16.12.2026 (agent Karola, D-286 — Karol, pytanie 207 a; plik Pawła w porozumieniu): łączenie w gwiazdki. Wiersz
	peta ma gwiazdki (0..3) i polacz = { moze, potrzeba, maks } z LogikaPetow.polaczenie, rybki_s/rybki już z mnożnikiem
	gwiazdek; "polacz", pet przekazuje id do serwera petów Karola (haczyk "polacz" — on sprawdza kopie, zabiera je
	i zapisuje gwiazdki). Przycisk MERGE i gwiazdki rysuje moduł src/client/GwiazdkiPetow.luau.

	Zdalne: ReplicatedStorage.OknoPetow (RemoteFunction)
	  "stan"                → { ok, pety = { { pet, nazwa, rzadkosc, rzadkoscNazwa, kolor, kopie, skill, krotko,
	                           rybki_s, rybki, wZagrodzie, sprzedaz, gwiazdki, polacz } },
	                           zalozone = { pet1?, pet2? }, sloty = 2, wszystkich = 4, razem = liczba kopii }
	  "sprzedaj", { { pet, ile } } → jak "stan" + sprzedaz = { ok, sztuk, suma, wyniki } (tekst: wynik po angielsku)
	  "zaloz", pet          → jak "stan" (+ tekst przy odmowie)
	  "zdejmij", slot       → jak "stan"
	  "najlepsze"           → jak "stan"
	  "zdejmij_wszystkie"   → jak "stan"
	  "usun", pet           → odmowa z tekstem
	  "polacz", pet         → jak "stan" + polaczenie = { ok, gwiazdki } (tekst: wynik po angielsku) — D-286
  "zaloz_slot", { pet, slot } → jak "stan" — D-292: pet przeciągnięty na miejsce 1 albo 2 (zamiana, gdy już tam jest)

	16.12.2026 wieczór (agent Karola, D-292 — Karol: „Mergowanie petów powinno kosztować … powinno być zaznaczone …
	wykrzyknikiem kiedy można to zrobić, mergowanie powinno dawać lepsze rybki/sec”, „Pety zamiast przycisku EQUIP
	… przeciągać tak samo jak bronie”; plik Pawła na zlecenie Karola):
	  - polacz w wierszu ma też cena (Rybki za następną gwiazdkę), stac (gracz ma tyle Rybek) i rybkiPo (napis Rybek
	    na sekundę po połączeniu); Rybki pobiera StanGracza razem z kopiami (serwer petów, haczyk "polacz");
	  - atrybut gracza Wykrzyknik_Pety = true, gdy jakiegoś peta da się teraz połączyć (kopie i Rybki) — znaczek „!”
	    na przycisku petów w HUD rysuje kod HUD (czyta atrybuty Wykrzyknik_*); liczony przy każdym "stan", przy zmianie
	    liczby petów i przy zmianie Rybek (z zapamiętanej najniższej ceny);
	  - pet w slocie 2 daje swoją premię jak pet w slocie 1: modyfikator bohatera ze źródła "pety2"
	    (StanGracza/Sygnaly/Modyfikatory — LogikaPetow.modPeta), zdejmowany razem z petem („bonus coming soon” znika).

	22.12.2026 (agent Karola — Karol: użyteczniejsze drzewko petów; plik Pawła na zlecenie Karola):
	  - THIRD PET (atrybut ST_PetSlots): trzecie miejsce w drużynie. Pety z miejsc 2 i 3 to lista `dodatkowi` bez dziur
	    (zdjęcie peta z miejsca 2 przesuwa trzeciego na jego miejsce); premie idą ze źródeł "pety2" i "pety3", modele za
	    graczem z atrybutów PetAktywny2 i PetAktywny3;
	  - drużyna zapisuje się w pakiecie serwera petów (haczyk "druzyna") — do 22.12 pet z miejsca 2 znikał po wyjściu z gry;
	  - PET BOND (ST_PetBond, % mocniejsze premie petów) i MERGE DEAL (ST_MergeDeal, % tańsze łączenie) liczy LogikaPetow.
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local SLOTY, WSZYSTKICH = 2, 4
local DODATKOWYCH_MAKS = 2 -- pety poza aktywnym: miejsce 2 i (z THIRD PET) miejsce 3
-- pety z miejsc 2 i 3: atrybuty gracza (klient petów stawia modele) i źródła premii w StanGracza
local ATRYBUTY_DODATKOWYCH = { "PetAktywny2", "PetAktywny3" }
local ZRODLA_DODATKOWYCH = { "pety2", "pety3" } -- D-292: premia pety2; pety3 — Karol 22.12
local LIMIT = 0.25 -- najmniejszy odstęp poleceń jednego gracza (s)
local KOLEJNOSC = { pospolity = 1, zwykly = 2, rzadki = 3, epicki = 4, legendarny = 5, unikat = 6 } -- unikat: D-332

local F = RS:FindFirstChild("OknoPetow") :: RemoteFunction?
if not F then
	local f = Instance.new("RemoteFunction")
	f.Name = "OknoPetow"
	f.Parent = RS
	F = f
end

local dodatkowi: { [Player]: { string } } = {} -- pety z miejsc 2 i 3 po kolei, bez dziur
local druzynaWczytana: { [Player]: boolean } = {} -- drużyna z zapisu serwera petów już wzięta
local druzynaZapisana: { [Player]: string } = {} -- ostatnio zapisana lista (bez zapisu, gdy nic się nie zmieniło)
local ostatnie: { [Player]: number } = {}
local ATRYBUT_WYKRZYKNIKA = "Wykrzyknik_Pety" -- D-292: „!” na przycisku petów w HUD
local najtansza: { [Player]: number } = {} -- najniższa cena łączenia spośród petów z kompletem kopii (math.huge: brak)
local modDodatkowych: { [Player]: { string } } = {} -- premie ustawione teraz z miejsc 2 i 3: „pet:PET BOND” ("" = żadna)

local function karol(): (any, any, BindableFunction?)
	local k = workspace:FindFirstChild("PetyProba")
	local mod = k and k:FindFirstChild("Moduly")
	local d = mod and mod:FindFirstChild("DanePetow")
	local l = mod and mod:FindFirstChild("LogikaPetow")
	local s = k and k:FindFirstChild("Sygnaly")
	local h = s and s:FindFirstChild("SterowanieSerwera")
	if not (d and d:IsA("ModuleScript") and l and l:IsA("ModuleScript") and h and h:IsA("BindableFunction")) then
		return nil, nil, nil
	end
	local ok, D, L = pcall(function()
		return require(d), require(l)
	end)
	if not ok or type(D) ~= "table" or type(L) ~= "table" or D.pety == nil then
		return nil, nil, nil
	end
	return D, L, h
end

-- suma węzłów drzewka (atrybut ST_<stat>, src/server/SkillTree.server.luau); brak = 0
local function zDrzewka(gracz: Player, atrybut: string): number
	local v = gracz:GetAttribute(atrybut)
	return if type(v) == "number" then v else 0
end

local function sloty(gracz: Player): number
	return SLOTY + math.clamp(math.floor(zDrzewka(gracz, "ST_PetSlots")), 0, DODATKOWYCH_MAKS + 1 - SLOTY)
end

local function zloto(gracz: Player): number
	local z = gracz:GetAttribute("Gold")
	return if type(z) == "number" then z else 0
end

-- Karol 18.12 (zgłoszenie z testu: „W opisach petów nie widzę, co one dają. Ukryj na razie ten Bonus »Fire« i tak dalej”):
-- okno pokazuje tylko liczby z premii peta (procent statystyki, Rybki i XP z walk), skróty statystyk jak na kartach
-- przedmiotów (D-252). Nazwy żywiołów (Fire, Light, Venom, Crystal) i ich efekty w walce na razie nie trafiają do okna;
-- pet bez liczbowej premii ma pusty opis (klient pisze wtedy, że zarabia Rybki w zagrodzie)
local SKROTY_STATYSTYK = { { "Strength", "STR" }, { "Constitution", "CON" }, { "Intelligence", "INT" },
	{ "Dexterity", "DEX" }, { "Luck", "LUCK" }, { "Armor", "ARM" } }
local function procent(v: number): string
	local p = v * 100
	return if math.abs(p - math.floor(p + 0.5)) < 0.01 then tostring(math.floor(p + 0.5)) else string.format("%.1f", p)
end
-- wiez = PET BOND z drzewka (% mocniejsze premie petów) — opis mówi to, co pet naprawdę daje
local function opisPremii(P: any, krotki: boolean?, wiez: number?): string
	local W = 1 + (wiez or 0) / 100
	local m = type(P) == "table" and type(P.skill) == "table" and P.skill.mod or nil
	if type(m) ~= "table" then
		return ""
	end
	local czesci = {}
	local pr = if type(m.procent) == "table" then m.procent else {}
	-- D-332: te same procenty wszystkich statystyk (Prism Pegasus) jako jeden napis
	local wspolny = pr[SKROTY_STATYSTYK[1][1]]
	for _, s in SKROTY_STATYSTYK do
		if pr[s[1]] ~= wspolny then
			wspolny = nil
		end
	end
	if type(wspolny) == "number" and wspolny > 0 then
		table.insert(czesci, "+" .. procent(wspolny * W) .. "% ALL STATS")
		pr = {}
	end
	for _, s in SKROTY_STATYSTYK do
		local v = pr[s[1]]
		if type(v) == "number" and v > 0 then
			table.insert(czesci, "+" .. procent(v * W) .. "% " .. s[2])
		end
	end
	-- krotki (pas TEAM BONUS — jedna linijka na telefonie): bez „from fights”
	local skad = if krotki then "" else " from fights"
	local lup = if type(m.lup) == "table" then m.lup else {}
	local z = if type(lup.zloto) == "number" then lup.zloto * W else 0
	local x = if type(lup.doswiadczenie) == "number" then lup.doswiadczenie * W else 0
	if z > 0 and z == x then
		table.insert(czesci, "+" .. procent(z) .. "% fish & XP" .. skad)
	else
		if z > 0 then
			table.insert(czesci, "+" .. procent(z) .. "% fish" .. skad)
		end
		if x > 0 then
			table.insert(czesci, "+" .. procent(x) .. "% XP" .. skad)
		end
	end
	return table.concat(czesci, ", ")
end

-- D-292: „!” na przycisku petów — Rybek starcza na najtańsze możliwe łączenie
local function ustawWykrzyknik(gracz: Player)
	local c = najtansza[gracz]
	local tak = c ~= nil and c < math.huge and zloto(gracz) >= c
	if gracz:GetAttribute(ATRYBUT_WYKRZYKNIKA) ~= tak then
		gracz:SetAttribute(ATRYBUT_WYKRZYKNIKA, tak)
	end
end

-- D-292: premia peta z miejsca 2 (Karol 22.12: i 3) jako modyfikator bohatera (źródła "pety2", "pety3"), mocniejsza o
-- PET BOND; bez stanu gracza — nic (spróbuje przy następnym "stan")
local function ustawPremieDodatkowych(gracz: Player, L: any, D: any, lista: { string })
	local wiez = zDrzewka(gracz, "ST_PetBond")
	local teraz = modDodatkowych[gracz] or { "", "" }
	modDodatkowych[gracz] = teraz
	for i, zrodlo in ipairs(ZRODLA_DODATKOWYCH) do
		local pet = lista[i]
		local cel = if pet then pet .. ":" .. wiez else ""
		if teraz[i] ~= cel then
			local S = D.stan_gracza
			local k = S and workspace:FindFirstChild(S.kontener)
			if not k or k:GetAttribute(S.gotowy) ~= true then
				return
			end
			local syg = k:FindFirstChild("Sygnaly")
			local f = syg and syg:FindFirstChild(S.sygnal_modyfikatorow)
			if not (f and f:IsA("BindableFunction")) then
				return
			end
			local mod = if pet then L.modPeta(D, pet, wiez) else nil
			local ok, w = pcall(function()
				if mod then
					return f:Invoke("ustaw", gracz, zrodlo, mod)
				end
				return f:Invoke("usun", gracz, zrodlo)
			end)
			if ok and type(w) == "table" and w.ok then
				teraz[i] = cel
			else
				warn("[OknoPetow] premia miejsca " .. (i + 1) .. ": " .. tostring(if ok and type(w) == "table" then w.powod else w))
			end
		end
	end
end

-- drużyna (miejsca 2 i 3) z zapisu: haczyk "druzyna" serwera petów → { wczytany, pety }; przed wczytaniem zapisu gracza
-- zostaje, co jest w pamięci, i pytamy przy następnym "stan"
local function wczytajDruzyne(gracz: Player, h: BindableFunction)
	if druzynaWczytana[gracz] then
		return
	end
	local ok, w = pcall(function()
		return h:Invoke("druzyna", gracz)
	end)
	if not ok or type(w) ~= "table" then
		druzynaWczytana[gracz] = true -- starszy serwer petów bez zapisu drużyny: działa jak do 22.12 (sama pamięć)
		return
	end
	if w.wczytany ~= true then
		return
	end
	druzynaWczytana[gracz] = true
	if type(w.pety) == "table" and #(dodatkowi[gracz] or {}) == 0 then
		local lista = {}
		for _, id in ipairs(w.pety) do
			if type(id) == "string" then
				table.insert(lista, id)
			end
		end
		dodatkowi[gracz] = lista
	end
	druzynaZapisana[gracz] = table.concat(dodatkowi[gracz] or {}, ",")
end

local function zapiszDruzyne(gracz: Player, h: BindableFunction, lista: { string })
	local klucz = table.concat(lista, ",")
	if not druzynaWczytana[gracz] or druzynaZapisana[gracz] == nil or druzynaZapisana[gracz] == klucz then
		return
	end
	local ok, w = pcall(function()
		return h:Invoke("druzyna", gracz, lista)
	end)
	if ok and type(w) == "table" and w.wczytany == true then
		druzynaZapisana[gracz] = klucz
	end
end

local function stan(gracz: Player, tekst: string?): any
	local D, L, h = karol()
	if not (D and L and h) then
		return { ok = false, tekst = "Your pets are loading. Try again in a moment." }
	end
	local okS, w = pcall(function()
		return h:Invoke("stan", gracz)
	end)
	local st = if okS and type(w) == "table" then w.pety else nil
	if type(st) ~= "table" or not st.ok then
		return { ok = false, tekst = "Your pets are loading. Try again in a moment." }
	end
	wczytajDruzyne(gracz, h)
	local wiez = zDrzewka(gracz, "ST_PetBond")
	local tansze = zDrzewka(gracz, "ST_MergeDeal")
	local zagroda = if okS and type(w) == "table" and type(w.zagroda) == "table" then w.zagroda.stoja else nil
	local wiersze = L.wierszeZagrody(D, st.kopie, st.aktywny, zagroda)
	-- D-286 (agent Karola 16.12): gwiazdki gatunku z serwera petów; bez nowej logiki (stary pakiet) — bez gwiazdek
	local gw = if type(w.gwiazdki) == "table" then w.gwiazdki else {}
	local zGw = type(L.mnoznikGwiazdek) == "function" and type(L.polaczenie) == "function"
	local pety, razem, mam = {}, 0, {}
	local ma = zloto(gracz)
	local min = math.huge
	for _, r in ipairs(wiersze) do
		local p = L.pet(D, r.pet)
		local n = if zGw and type(gw[r.pet]) == "number" then gw[r.pet] else 0
		local rybkiS = if n > 0 then r.rybki_s * L.mnoznikGwiazdek(D, n) else r.rybki_s
		local pol = if zGw then L.polaczenie(D, st.kopie, gw, r.pet, tansze) else nil
		table.insert(pety, { pet = r.pet, nazwa = r.nazwa, rzadkosc = p and p.rzadkosc or "", rzadkoscNazwa = r.rzadkosc,
			-- Karol 18.12 (zadanie: opisy petów): skill (karta) i krotko (pas TEAM BONUS) = same liczby premii, bez żywiołów
			kolor = r.kolor, kopie = r.kopie, skill = opisPremii(p, false, wiez), krotko = opisPremii(p, true, wiez),
			rybki_s = rybkiS, rybki = if n > 0 then L.rybkiTekst(rybkiS) else r.rybki, wZagrodzie = r.w_zagrodzie == true,
			sprzedaz = r.sprzedaz, gwiazdki = n,
			-- D-292: cena łączenia, czy gracza stać i Rybki na sekundę po połączeniu (następna gwiazdka)
			polacz = if pol then { moze = pol.ok == true, potrzeba = pol.potrzeba, maks = pol.powod == "maks",
				cena = if type(pol.cena) == "number" then pol.cena else 0,
				stac = ma >= (if type(pol.cena) == "number" then pol.cena else 0),
				rybkiPo = if pol.powod ~= "maks" then L.rybkiTekst(r.rybki_s * L.mnoznikGwiazdek(D, n + 1)) else nil } else nil })
		if pol and pol.ok == true and type(pol.cena) == "number" and pol.cena < min then
			min = pol.cena
		end
		razem += r.kopie
		mam[r.pet] = true
	end
	table.sort(pety, function(a, b)
		local ka, kb = KOLEJNOSC[a.rzadkosc] or 0, KOLEJNOSC[b.rzadkosc] or 0
		if ka ~= kb then
			return ka > kb
		end
		return a.nazwa < b.nazwa
	end)
	local pierwszy = if type(st.aktywny) == "string" and mam[st.aktywny] then st.aktywny else nil
	-- miejsca 2 i 3: tylko pety gracza, bez powtórzeń, tyle, ile ma miejsc; bez peta na miejscu 1 — nikogo
	local miejsc = sloty(gracz)
	local dod: { string } = {}
	if pierwszy then
		for _, id in ipairs(dodatkowi[gracz] or {}) do
			if mam[id] and id ~= pierwszy and not table.find(dod, id) and #dod < miejsc - 1 then
				table.insert(dod, id)
			end
		end
	end
	dodatkowi[gracz] = dod
	-- 29.11 (Paweł: „dwa pety, a tylko jeden za nami chodzi”): pety z dalszych miejsc w atrybutach gracza — klient petów
	-- (Workspace/PetyProba/KlientPetow) stawia ich modele obok gracza; sam obraz, premii nie daje
	for i, atrybut in ipairs(ATRYBUTY_DODATKOWYCH) do
		if gracz:GetAttribute(atrybut) ~= dod[i] then
			gracz:SetAttribute(atrybut, dod[i])
		end
	end
	-- D-292: premie dalszych miejsc i „!” łączenia
	ustawPremieDodatkowych(gracz, L, D, dod)
	zapiszDruzyne(gracz, h, dod)
	najtansza[gracz] = min
	ustawWykrzyknik(gracz)
	return { ok = true, pety = pety, zalozone = { pierwszy :: any, dod[1] :: any, dod[2] :: any }, pierwszy = pierwszy, drugi = dod[1],
		trzeci = dod[2], sloty = miejsc, slotyMaks = DODATKOWYCH_MAKS + 1,
		wszystkich = WSZYSTKICH, razem = razem, tekst = tekst,
		-- magazyn petów (D-203): baza 50 + ulepszenia Pet Bag z drzewka (atrybut ST_PetStorage)
		limit = 50 + (if typeof(gracz:GetAttribute("ST_PetStorage")) == "number" then gracz:GetAttribute("ST_PetStorage") :: number else 0) }
end

local function wybierz(gracz: Player, pet: string): (boolean, string?)
	local _, _, h = karol()
	if not h then
		return false, "Pets are not available"
	end
	local ok, w = pcall(function()
		return h:Invoke("wybierz", gracz, pet, true)
	end)
	if ok and type(w) == "table" and w.ok then
		return true, nil
	end
	return false, "You don't have this pet"
end

-- odstawienie peta ze slotu 1 do zagrody (haczyk serwera petów, bez zasięgu zagrody)
local function odstaw(gracz: Player): (boolean, string?)
	local _, _, h = karol()
	if not h then
		return false, "Pets are not available"
	end
	local ok, w = pcall(function()
		return h:Invoke("odstaw", gracz, true)
	end)
	if ok and type(w) == "table" and w.ok then
		return true, nil
	end
	return false, "Could not put the pet away - try again"
end

-- drużyna z odpowiedzi "stan": lista bez dziur (pierwszy, potem miejsca 2 i 3)
local function druzyna(s: any): { string }
	local t = {}
	for _, id in { s.pierwszy, s.drugi, s.trzeci } do
		table.insert(t, id)
	end
	return t
end

-- ustawia całą drużynę: pierwszy = aktywny pet serwera petów, reszta tutaj; gdy serwer odmówi zmiany pierwszego,
-- wracają poprzednie pety z miejsc 2 i 3
local function ustawDruzyne(gracz: Player, s: any, t: { string }): any
	local stare = dodatkowi[gracz] or {}
	local nowe = {}
	for i = 2, #t do
		table.insert(nowe, t[i])
	end
	dodatkowi[gracz] = nowe
	if t[1] ~= s.pierwszy then
		local ok, blad
		if t[1] then
			ok, blad = wybierz(gracz, t[1])
		else
			ok, blad = odstaw(gracz)
		end
		if not ok then
			dodatkowi[gracz] = stare
			return stan(gracz, blad)
		end
	end
	return stan(gracz)
end

local function maPeta(s: any, pet: string): boolean
	for _, p in ipairs(s.pety) do
		if p.pet == pet then
			return true
		end
	end
	return false
end

local function zaloz(gracz: Player, pet: any): any
	if type(pet) ~= "string" or #pet > 40 then
		return stan(gracz, "Unknown pet")
	end
	local s = stan(gracz)
	if not s.ok then
		return s
	end
	if not maPeta(s, pet) then
		return stan(gracz, "You don't have this pet")
	end
	local t = druzyna(s)
	if table.find(t, pet) then
		return s
	end
	-- pierwsze wolne miejsce; gdy zajęte wszystkie — zastępuje peta z ostatniego
	t[math.min(#t + 1, s.sloty)] = pet
	return ustawDruzyne(gracz, s, t)
end

local function zdejmij(gracz: Player, slot: any): any
	local s = stan(gracz)
	if not s.ok then
		return s
	end
	local t = druzyna(s)
	if type(slot) ~= "number" or t[slot] == nil then
		return s
	end
	table.remove(t, slot) -- pety z dalszych miejsc przesuwają się (miejsce 1 nigdy nie zostaje puste przy pełnym 2)
	return ustawDruzyne(gracz, s, t)
end

local function najlepsze(gracz: Player): any
	local s = stan(gracz)
	if not s.ok or #s.pety == 0 then
		return s
	end
	-- lista jest już ułożona od najrzadszych
	local t = {}
	for i = 1, math.min(s.sloty, #s.pety) do
		t[i] = s.pety[i].pet
	end
	return ustawDruzyne(gracz, s, t)
end

-- D-292 (Karol 16.12 wieczór: pety przeciągane na miejsca jak bronie): pet na konkretne miejsce. Miejsce 1 to aktywny
-- pet serwera petów (wybierz), dalsze pamiętamy tutaj. Przeciągnięcie peta z miejsca na miejsce zamienia oba; na miejsce
-- za końcem drużyny — pet idzie na pierwsze wolne.
local function zalozDoSlotu(gracz: Player, a: any): any
	local pet = if type(a) == "table" then a.pet else nil
	local slot = if type(a) == "table" then a.slot else nil
	if type(pet) ~= "string" or #pet > 40 or type(slot) ~= "number" or slot ~= math.floor(slot) or slot < 1
		or slot > sloty(gracz) then
		return stan(gracz, "Unknown pet")
	end
	local s = stan(gracz)
	if not s.ok then
		return s
	end
	if not maPeta(s, pet) then
		return stan(gracz, "You don't have this pet")
	end
	local t = druzyna(s)
	local skad = table.find(t, pet)
	if skad then
		local cel = math.min(slot, #t) -- jedyny założony pet zostaje na miejscu 1
		if cel == skad then
			return s
		end
		t[skad], t[cel] = t[cel], t[skad]
	else
		t[math.min(slot, #t + 1)] = pet
	end
	return ustawDruzyne(gracz, s, t)
end

-- sprzedaż (26.11): lista { { pet, ile } } idzie do serwera petów Karola — on sprawdza kopie, peta za graczem i pety
-- w zagrodzie, płaci Rybki (StanGracza) i odpowiada wynikiem dla każdej pozycji
local function sprzedaj(gracz: Player, lista: any): any
	local _, _, h = karol()
	if not h then
		return stan(gracz, "Pets are not available")
	end
	if type(lista) ~= "table" then
		return stan(gracz, "Nothing selected")
	end
	local ok, w = pcall(function()
		return h:Invoke("sprzedaj", gracz, lista)
	end)
	if not ok or type(w) ~= "table" then
		return stan(gracz, "Something went wrong — try again")
	end
	local tekst = if type(w.tekst) == "string" then w.tekst else nil
	if w.ok == true and type(w.wyniki) == "table" then
		for _, r in ipairs(w.wyniki) do
			if type(r) == "table" and r.ok ~= true and type(r.tekst) == "string" then
				tekst = (tekst or "") .. " · " .. r.tekst -- pierwsza pozycja, której nie sprzedano, i dlaczego
				break
			end
		end
	end
	local s = stan(gracz, tekst)
	s.sprzedaz = { ok = w.ok == true, sztuk = w.sztuk, suma = w.suma, wyniki = w.wyniki }
	return s
end

-- D-286 (agent Karola 16.12): łączenie w gwiazdki — tylko id peta; serwer petów Karola sprawdza kopie i zapisuje
local function polacz(gracz: Player, pet: any): any
	local _, _, h = karol()
	if not h then
		return stan(gracz, "Pets are not available")
	end
	if type(pet) ~= "string" or #pet > 40 then
		return stan(gracz, "Unknown pet")
	end
	local ok, w = pcall(function()
		return h:Invoke("polacz", gracz, pet)
	end)
	if not ok or type(w) ~= "table" then
		return stan(gracz, "Something went wrong — try again")
	end
	local s = stan(gracz, if type(w.tekst) == "string" then w.tekst else nil)
	s.polaczenie = { ok = w.ok == true, gwiazdki = w.gwiazdki, pet = pet }
	return s
end

(F :: RemoteFunction).OnServerInvoke = function(gracz: Player, polecenie: any, a: any): any
	if type(polecenie) ~= "string" then
		return { ok = false }
	end
	local t = os.clock()
	if polecenie ~= "stan" and ostatnie[gracz] and t - ostatnie[gracz] < LIMIT then
		return stan(gracz)
	end
	ostatnie[gracz] = t
	if polecenie == "stan" then
		return stan(gracz)
	elseif polecenie == "zaloz" then
		local w = zaloz(gracz, a)
		-- D-280 (15.12.2026): quest „Equip a pet” — src/server/Questy.server.luau (ServerStorage.QuestPostep)
		pcall(function() if w.ok and not w.tekst then game:GetService("ServerStorage").QuestPostep:Fire(gracz, "pet_zalozony", 1) end end)
		return w
	elseif polecenie == "zaloz_slot" then -- D-292: przeciągnięcie na miejsce
		local w = zalozDoSlotu(gracz, a)
		pcall(function() if w.ok and not w.tekst then game:GetService("ServerStorage").QuestPostep:Fire(gracz, "pet_zalozony", 1) end end)
		return w
	elseif polecenie == "zdejmij" then
		return zdejmij(gracz, a)
	elseif polecenie == "najlepsze" then
		return najlepsze(gracz)
	elseif polecenie == "zdejmij_wszystkie" then
		dodatkowi[gracz] = {}
		local s = stan(gracz)
		if s.ok and s.pierwszy then
			local ok, t = odstaw(gracz)
			return stan(gracz, if ok then nil else t)
		end
		return s
	elseif polecenie == "sprzedaj" then
		return sprzedaj(gracz, a)
	elseif polecenie == "polacz" then -- D-286 (agent Karola 16.12)
		return polacz(gracz, a)
	elseif polecenie == "usun" then
		return stan(gracz, "Deleting pets is coming soon")
	end
	return { ok = false }
end

-- D-292: „!” łączenia na bieżąco — liczba petów zmieniona (jajko, sprzedaż, łączenie): pełny "stan" po chwili;
-- Rybki zmienione (walka, zagroda co kilka sekund): tylko porównanie z zapamiętaną najniższą ceną
local czeka: { [Player]: boolean } = {}
local function sledz(gracz: Player)
	gracz:GetAttributeChangedSignal("Gold"):Connect(function()
		ustawWykrzyknik(gracz)
	end)
	local function odswiez()
		if czeka[gracz] then
			return
		end
		czeka[gracz] = true
		task.delay(1, function()
			czeka[gracz] = nil
			if gracz.Parent then
				pcall(stan, gracz)
			end
		end)
	end
	gracz:GetAttributeChangedSignal("PetyLiczba"):Connect(odswiez)
	-- Karol 22.12: węzły PETS drzewka zmieniają drużynę od razu (trzecie miejsce, mocniejsze premie, tańsze łączenie)
	for _, atrybut in { "ST_PetSlots", "ST_PetBond", "ST_MergeDeal" } do
		gracz:GetAttributeChangedSignal(atrybut):Connect(odswiez)
	end
	-- drużyna z zapisu wraca po wejściu do gry bez otwierania okna: pytamy, aż serwer petów wczyta zapis gracza
	task.spawn(function()
		for _ = 1, 20 do
			task.wait(3)
			if not gracz.Parent or druzynaWczytana[gracz] then
				return
			end
			pcall(stan, gracz)
		end
	end)
end
Players.PlayerAdded:Connect(sledz)
for _, g in Players:GetPlayers() do
	sledz(g)
end

Players.PlayerRemoving:Connect(function(gracz)
	dodatkowi[gracz] = nil
	druzynaWczytana[gracz] = nil
	druzynaZapisana[gracz] = nil
	ostatnie[gracz] = nil
	najtansza[gracz] = nil
	modDodatkowych[gracz] = nil
	czeka[gracz] = nil
end)
