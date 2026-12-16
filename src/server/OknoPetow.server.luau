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
]]
local Players = game:GetService("Players")
local RS = game:GetService("ReplicatedStorage")

local SLOTY, WSZYSTKICH = 2, 4
local ATRYBUT_DRUGIEGO = "PetAktywny2" -- pet ze slotu 2 (czyta go klient petów — drugi pet idzie za graczem)
local LIMIT = 0.25 -- najmniejszy odstęp poleceń jednego gracza (s)
local KOLEJNOSC = { pospolity = 1, zwykly = 2, rzadki = 3, epicki = 4, legendarny = 5 }

local F = RS:FindFirstChild("OknoPetow") :: RemoteFunction?
if not F then
	local f = Instance.new("RemoteFunction")
	f.Name = "OknoPetow"
	f.Parent = RS
	F = f
end

local drugi: { [Player]: string } = {} -- slot 2 (tylko tutaj)
local ostatnie: { [Player]: number } = {}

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

local function stan(gracz: Player, tekst: string?): any
	local D, L, h = karol()
	if not (D and L and h) then
		return { ok = false, tekst = "Pets are not available (pet server missing)" }
	end
	local okS, w = pcall(function()
		return h:Invoke("stan", gracz)
	end)
	local st = if okS and type(w) == "table" then w.pety else nil
	if type(st) ~= "table" or not st.ok then
		return { ok = false, tekst = "Pets are not available (player state missing)" }
	end
	local zagroda = if okS and type(w) == "table" and type(w.zagroda) == "table" then w.zagroda.stoja else nil
	local wiersze = L.wierszeZagrody(D, st.kopie, st.aktywny, zagroda)
	-- D-286 (agent Karola 16.12): gwiazdki gatunku z serwera petów; bez nowej logiki (stary pakiet) — bez gwiazdek
	local gw = if type(w.gwiazdki) == "table" then w.gwiazdki else {}
	local zGw = type(L.mnoznikGwiazdek) == "function" and type(L.polaczenie) == "function"
	local pety, razem, mam = {}, 0, {}
	for _, r in ipairs(wiersze) do
		local p = L.pet(D, r.pet)
		local n = if zGw and type(gw[r.pet]) == "number" then gw[r.pet] else 0
		local rybkiS = if n > 0 then r.rybki_s * L.mnoznikGwiazdek(D, n) else r.rybki_s
		local pol = if zGw then L.polaczenie(D, st.kopie, gw, r.pet) else nil
		table.insert(pety, { pet = r.pet, nazwa = r.nazwa, rzadkosc = p and p.rzadkosc or "", rzadkoscNazwa = r.rzadkosc,
			kolor = r.kolor, kopie = r.kopie, skill = r.skill, krotko = r.krotko,
			rybki_s = rybkiS, rybki = if n > 0 then L.rybkiTekst(rybkiS) else r.rybki, wZagrodzie = r.w_zagrodzie == true,
			sprzedaz = r.sprzedaz, gwiazdki = n,
			polacz = if pol then { moze = pol.ok == true, potrzeba = pol.potrzeba, maks = pol.powod == "maks" } else nil })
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
	local d2 = drugi[gracz]
	if d2 and (not mam[d2] or d2 == pierwszy or not pierwszy) then
		drugi[gracz] = nil
		d2 = nil
	end
	-- 29.11 (Paweł: „dwa pety, a tylko jeden za nami chodzi”): pet ze slotu 2 w atrybucie gracza — klient petów
	-- (Workspace/PetyProba/KlientPetow) stawia jego model po drugiej stronie gracza; sam obraz, premii nie daje
	if gracz:GetAttribute(ATRYBUT_DRUGIEGO) ~= d2 then
		gracz:SetAttribute(ATRYBUT_DRUGIEGO, d2)
	end
	return { ok = true, pety = pety, zalozone = { pierwszy :: any, d2 :: any }, pierwszy = pierwszy, drugi = d2, sloty = SLOTY,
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

local function zaloz(gracz: Player, pet: any): any
	if type(pet) ~= "string" or #pet > 40 then
		return stan(gracz, "Unknown pet")
	end
	local s = stan(gracz)
	if not s.ok then
		return s
	end
	local mam = false
	for _, p in ipairs(s.pety) do
		mam = mam or p.pet == pet
	end
	if not mam then
		return stan(gracz, "You don't have this pet")
	end
	if s.pierwszy == pet or s.drugi == pet then
		return s
	end
	if not s.pierwszy then
		local ok, t = wybierz(gracz, pet)
		return stan(gracz, if ok then nil else t)
	end
	-- slot 1 zajęty: nowy pet idzie do slotu 2 (gdy i on zajęty — zastępuje go)
	drugi[gracz] = pet
	return stan(gracz)
end

local function zdejmij(gracz: Player, slot: any): any
	local s = stan(gracz)
	if not s.ok then
		return s
	end
	if slot == 2 then
		drugi[gracz] = nil
		return stan(gracz)
	end
	if slot == 1 and s.pierwszy then
		if s.drugi then
			local d2 = s.drugi
			drugi[gracz] = nil
			local ok, t = wybierz(gracz, d2)
			return stan(gracz, if ok then nil else t)
		end
		local ok, t = odstaw(gracz)
		return stan(gracz, if ok then nil else t)
	end
	return s
end

local function najlepsze(gracz: Player): any
	local s = stan(gracz)
	if not s.ok or #s.pety == 0 then
		return s
	end
	-- lista jest już ułożona od najrzadszych
	local a, b = s.pety[1], s.pety[2]
	if s.pierwszy ~= a.pet then
		local ok, t = wybierz(gracz, a.pet)
		if not ok then
			return stan(gracz, t)
		end
	end
	drugi[gracz] = if b then b.pet else nil
	return stan(gracz)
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
	elseif polecenie == "zdejmij" then
		return zdejmij(gracz, a)
	elseif polecenie == "najlepsze" then
		return najlepsze(gracz)
	elseif polecenie == "zdejmij_wszystkie" then
		drugi[gracz] = nil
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

Players.PlayerRemoving:Connect(function(gracz)
	drugi[gracz] = nil
	ostatnie[gracz] = nil
end)
