--[[
	KodyGry — zasady kodów promocyjnych i ich magazyn (Karol 2.01.2027, zadanie: kody z filmów). Używa go tylko
	src/server/Opcje; testy bez Studio: swiat/stan_gracza/testy/test_kodow.py; lista kodów: tools/kody_gry.py.

	Lista kodów leży w DataStore, a nie w pliku: repozytorium jest publiczne, a kod ma być tajny do dnia ogłoszenia, i da
	się go dodać albo wyłączyć bez publikacji gry. W Studio nazwy magazynów mają przyrostek „_Studio” (próby nie ruszają
	prawdziwej listy, licznika ani numerów).
		KodyGry      / „lista”             { kody = { [KOD] = { rybki?, diamenty?, miejsce?, wygasa? } }, zmieniono }
		KodyGry      / „licznik_miejsc”    ostatni nadany numer (liczba; brak = 2, bo numery 1 i 2 są zarezerwowane)
		KodyGry      / „uzycia”            { [KOD] = ile razy wypłacony }
		KodyMiejsca  / „miejsce_<UserId>”  { nr, czas }, userIds = { UserId } — osobny klucz na gracza, żeby działało
		                                   usuwanie danych na żądanie (wzór klucza w Creator Hub: miejsce_{UserId})

	Zasady (czyste funkcje, bez usług Roblox):
		czystyKod(tekst, maks) → KOD | nil            wpis(v) → wpis | nil, powód        czystaLista(dane) → lista | nil, uwagi
		decyzja(s, kod, def, listaZnana, teraz, poradnik) → co zrobić z kodem (opis przy funkcji)
		kolejka(v, kody), odloz(czeka, kod, def), zdejmij(czeka, kod) — kody zapamiętane w poradniku
		numer(v) → 1…100 | nil                        nastepnyNumer(ostatni) → numer | nil (setka rozdana)
	Magazyn: nowy({ magazyn(nazwa) → DataStore, teraz(), log(tekst), budzet()? }) → { lista, odswiez, numer, policz, zapiszUzycia }
]]
local K = {}

K.Magazyn = "KodyGry"
K.MagazynMiejsc = "KodyMiejsca"
K.PrzyrostekStudio = "_Studio"
K.KluczListy = "lista"
K.KluczLicznika = "licznik_miejsc"
K.KluczUzyc = "uzycia"
K.KluczMiejsca = "miejsce_"

K.Granice = { rybki = 5000, diamenty = 100 } -- najwięcej za jeden kod; większa liczba w liście jest przycinana
K.KodMaks = 24 -- = OpcjeDane.KodMaks
K.KodowMaks = 200 -- wpisów na liście
K.CzekaMaks = 5 -- kodów zapamiętanych w poradniku
K.Miejsc = 100
K.Zarezerwowane = 2 -- numery 1 i 2 nie są rozdawane, licznik startuje od 2
K.BudzetMin = 5 -- poniżej tylu wolnych zapytań DataStore ustępujemy zapisom postępu graczy

------------------------------------------------------------------ zasady
-- wielkie litery bez spacji; złe znaki, pusty albo za długi tekst → nil
function K.czystyKod(tekst: any, maks: number): string?
	if type(tekst) ~= "string" or #tekst > 200 then
		return nil
	end
	local k = string.upper((string.gsub(tekst, "%s+", "")))
	if #k < 1 or #k > maks or string.find(k, "[^A-Z0-9_%-]") then
		return nil
	end
	return k
end

-- brak = 0; ułamek w dół; ujemna, nieskończona albo nie-liczba → nil
local function kwota(v: any, maks: number): number?
	if v == nil then
		return 0
	end
	if type(v) ~= "number" or v ~= v or v < 0 or v == math.huge then
		return nil
	end
	return math.min(math.floor(v), maks)
end

-- wpis listy → { rybki, diamenty, miejsce, wygasa? } | nil, powód
function K.wpis(v: any): (any, string?)
	if type(v) ~= "table" then
		return nil, "zly_wpis"
	end
	local rybki, diamenty = kwota(v.rybki, K.Granice.rybki), kwota(v.diamenty, K.Granice.diamenty)
	if not rybki or not diamenty then
		return nil, "zla_kwota"
	end
	if v.miejsce ~= nil and type(v.miejsce) ~= "boolean" then
		return nil, "zle_miejsce"
	end
	local wygasa = v.wygasa
	if wygasa ~= nil and (type(wygasa) ~= "number" or wygasa ~= wygasa or wygasa < 0) then
		return nil, "zly_termin"
	end
	if rybki == 0 and diamenty == 0 and v.miejsce ~= true then
		return nil, "pusty"
	end
	return { rybki = rybki, diamenty = diamenty, miejsce = v.miejsce == true, wygasa = wygasa }, nil
end

-- rekord z DataStore → lista, uwagi do dziennika (bez całych kodów); nil = rekord zepsuty (zostaje poprzednia lista).
-- Brak rekordu to pusta lista: odczyt się udał, tylko nikt jeszcze nie dodał kodu
function K.czystaLista(dane: any): (any, { string })
	local lista, uwagi, ile = {}, {}, 0
	if dane == nil then
		return lista, uwagi
	end
	if type(dane) ~= "table" or type(dane.kody) ~= "table" then
		return nil, { "zepsuty rekord listy" }
	end
	for k, v in pairs(dane.kody) do
		local w, powod = nil, "zly_kod" :: string?
		if type(k) == "string" and K.czystyKod(k, K.KodMaks) == k then
			w, powod = K.wpis(v)
		end
		if w and ile >= K.KodowMaks then
			w, powod = nil, "za_duzo_kodow"
		end
		if w then
			lista[k] = w
			ile += 1
		else
			table.insert(uwagi, "pominięty wpis " .. string.sub(tostring(k), 1, 2) .. "…: " .. tostring(powod))
		end
	end
	return lista, uwagi
end

-- s = { wczytane, kody = { [KOD] = true }, czeka = { { k, … } } }; def = wpis listy albo nil; listaZnana = lista choć raz
-- wczytana; poradnik = "trwa" | "po" | "niewiadomo" (profil dopiero wczytany, poradnik może zaraz ruszyć)
-- → "wyplac" | "odloz" (w poradniku) | "czeka" (już zapamiętany) | "pelno" | "uzyty" | "wygasl" | "zly" | "blad"
--   (nie wiemy — spróbuj później) | "wczytywanie" | "za_szybko"
function K.decyzja(s: any, kod: string?, def: any, listaZnana: boolean, teraz: number, poradnik: string): string
	if not s.wczytane then
		return "wczytywanie"
	end
	if not kod then
		return "zly"
	end
	if s.kody[kod] then
		return "uzyty"
	end
	for _, w in s.czeka do
		if w.k == kod then
			return "czeka"
		end
	end
	if not def then
		return if listaZnana then "zly" else "blad"
	end
	if def.wygasa and teraz >= def.wygasa then
		return "wygasl"
	end
	if poradnik == "niewiadomo" then
		return "za_szybko"
	elseif poradnik == "trwa" then
		return if #s.czeka >= K.CzekaMaks then "pelno" else "odloz"
	end
	return "wyplac"
end

-- kolejka zawsze jako nowa tabela (stara zostaje do cofnięcia). Wpis niesie nagrodę z chwili wpisania kodu: gracz usłyszał
-- „Saved!”, więc wygaśnięcie albo zdjęcie kodu z listy przed końcem poradnika niczego mu nie zabiera
function K.odloz(czeka: any, kod: string, def: any): any
	local w = {}
	for _, x in czeka do
		table.insert(w, x)
	end
	table.insert(w, { k = kod, r = def.rybki, g = def.diamenty, m = def.miejsce == true })
	return w
end

function K.zdejmij(czeka: any, kod: string): any
	local w = {}
	for _, x in czeka do
		if x.k ~= kod then
			table.insert(w, x)
		end
	end
	return w
end

-- kolejka z profilu: tylko dobre wpisy, każdy kod raz i nieużyty (stare profile pola nie mają → pusta)
function K.kolejka(v: any, kody: any): any
	local w, byl = {}, {}
	if type(v) ~= "table" then
		return w
	end
	for _, x in v do
		if type(x) == "table" and K.czystyKod(x.k, K.KodMaks) == x.k and x.k ~= nil and not kody[x.k] and not byl[x.k] then
			local def = K.wpis({ rybki = x.r, diamenty = x.g, miejsce = x.m })
			if def then
				byl[x.k] = true
				table.insert(w, { k = x.k, r = def.rybki, g = def.diamenty, m = def.miejsce })
			end
		end
	end
	return w
end

function K.numer(v: any): number?
	if type(v) ~= "number" or v ~= v or math.floor(v) ~= v or v < 1 or v > K.Miejsc then
		return nil
	end
	return v
end

-- przekształcenie licznika w UpdateAsync: nil = setka rozdana (licznik bez zmian). Zepsuty licznik = błąd, a nie „od nowa”
function K.nastepnyNumer(ostatni: any): number?
	if ostatni == nil then
		ostatni = K.Zarezerwowane
	end
	if type(ostatni) ~= "number" or ostatni ~= ostatni then
		error("zepsuty licznik miejsc")
	end
	local n = math.max(math.floor(ostatni), K.Zarezerwowane) + 1
	return if n <= K.Miejsc then n else nil
end

------------------------------------------------------------------ magazyn
function K.nowy(S: any): any
	local o: any = { lista = nil, uzycia = {} }
	local ostatnie = {} -- [co] = ostatni wpis w dzienniku: ta sama awaria co minutę pisze się raz

	local function zglos(co: string, tekst: string)
		if tekst ~= "" and ostatnie[co] ~= tekst then
			S.log(co .. ": " .. tekst)
		end
		ostatnie[co] = tekst
	end
	local function jestBudzet(): boolean
		local b = if S.budzet then S.budzet() else nil
		return b == nil or b >= K.BudzetMin
	end

	-- nieudany odczyt zostawia ostatnią dobrą listę; lista = nil tylko, dopóki nie udał się żaden odczyt
	function o.odswiez(): boolean
		if not jestBudzet() then
			return false
		end
		local ok, dane = pcall(function()
			return S.magazyn(K.Magazyn):GetAsync(K.KluczListy)
		end)
		if not ok then
			zglos("lista kodów", tostring(dane))
			return false
		end
		local nowa, uwagi = K.czystaLista(dane)
		zglos("lista kodów", table.concat(uwagi, "; "))
		if not nowa then
			return false
		end
		o.lista = nowa
		return true
	end

	-- numer miejsca gracza (jego klucz wygrywa z profilem, więc drugiego numeru nie dostanie nigdy)
	-- znany = numer z profilu, który nie ma jeszcze potwierdzonego klucza
	-- → "ok", numer | "brak" (setka rozdana) | "blad", numer? (spróbuj później; numer już nadany, tylko bez klucza)
	function o.numer(userId: number, znany: number?): (string, number?)
		if not jestBudzet() then
			return "blad", znany
		end
		local klucz = K.KluczMiejsca .. string.format("%d", userId)
		local ok, r = pcall(function()
			return S.magazyn(K.MagazynMiejsc):GetAsync(klucz)
		end)
		if not ok then
			zglos("numer miejsca", tostring(r))
			return "blad", znany
		end
		local zapisany = if type(r) == "table" then K.numer(r.nr) else nil
		if zapisany then
			return "ok", zapisany
		end
		local nr = znany
		if not nr then
			ok, r = pcall(function()
				return S.magazyn(K.Magazyn):UpdateAsync(K.KluczLicznika, function(ostatni)
					nr = K.nastepnyNumer(ostatni) -- przy ponowieniu przez Roblox liczy się ostatnie wywołanie
					return nr
				end)
			end)
			if not ok then
				zglos("licznik miejsc", tostring(r))
				return "blad", nil
			end
			if not nr then
				return "brak", nil
			end
		end
		for _ = 1, 3 do
			local wynik = nr
			ok, r = pcall(function()
				return S.magazyn(K.MagazynMiejsc):UpdateAsync(klucz, function(stary)
					wynik = (if type(stary) == "table" then K.numer(stary.nr) else nil) or nr
					return { nr = wynik, czas = S.teraz() }, { userId }
				end)
			end)
			if ok then
				return "ok", wynik
			end
		end
		zglos("numer miejsca", tostring(r))
		return "blad", nr
	end

	function o.policz(kod: string)
		o.uzycia[kod] = (o.uzycia[kod] or 0) + 1
	end

	-- licznik użyć dla marketingu: zebrane w pamięci dopisuje jednym UpdateAsync; przy błędzie wracają do pamięci
	function o.zapiszUzycia(): boolean
		if next(o.uzycia) == nil then
			return true
		end
		local paczka = o.uzycia
		o.uzycia = {}
		local ok, blad = pcall(function()
			S.magazyn(K.Magazyn):UpdateAsync(K.KluczUzyc, function(stare)
				local w = if type(stare) == "table" then stare else {}
				for k, n in pairs(paczka) do
					w[k] = (if type(w[k]) == "number" then w[k] else 0) + n
				end
				return w
			end)
		end)
		if not ok then
			for k, n in pairs(paczka) do
				o.uzycia[k] = (o.uzycia[k] or 0) + n
			end
			zglos("licznik użyć", tostring(blad))
		end
		return ok
	end

	return o
end

return K
