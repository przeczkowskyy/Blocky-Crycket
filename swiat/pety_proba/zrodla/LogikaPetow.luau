--[[
	LogikaPetow — czysta logika petów na próbę (ModuleScript w Workspace/PetyProba/Moduly; używa go SerwerPetow
	i KlientPetow). Bez Roblox: niczego nie zmienia w świecie, nie używa zegara ani Random (losową liczbę r podaje
	serwer). Lustro w Pythonie: swiat/pety_proba/logika_petow.py (te same nazwy w snake_case); testy uruchamiają ten
	plik w interpreterze tools/walka/luau_mini.py i porównują z lustrem. Dlatego tylko podzbiór Luau, który rozumie
	luau_mini: bez string.match, table.sort, table.clone, ipairs i `::`.

	D = DanePetow (wygenerowane przez dane_petow.py). Funkcje:
		pet(D, id), jajko(D, id), rzadkosc(D, id)  → wpis albo nil
		jajkoPeta(D, idPeta), jajkoKrainy(D, kraina) → jajko albo nil (każdy pet jest w puli jednego jajka)
		jajkoPremium(D, id), losujPremium(D, jajko, losy) → D-332: jajko za Robuxy (osobna lista D.jajkaPremium; nie zna go
		                                            zakup za Rybki) i lista petów, po jednym na los, same szanse jajka
		kupione(D, jajko, wydatki, tryb?)         → ile jajek liczy się do ceny (licznik osobny / wspólny)
		cena(D, jajko, kupione, tryb?)            → cena NASTĘPNEGO jajka: "stala" (domyślnie, decyzja 17.11),
		                                            "rosnaca" (rośnie z kupionymi do maks) albo "kalkulator"
		opisCeny(D, jajko, tryb?)                 → „cena: 300 Rybek” albo „od 300 Rybek · rośnie z każdym jajkiem”
		forma(formy, n), ileRybek(D, n, przypadek?) → „3 Rybki” (waluta Rybki = atrybut Gold, D-146; przypadek "m"
		                                            mianownik — domyślnie, "b" biernik „Kup za 1 Rybkę”, "d" dopełniacz)
		losuj(D, jajko, r, n?, szczescie?, pewne?) → id peta (r ∈ [0, 1), szanse po kolei; n = ukryty licznik
		                                            litości, D-309 — nil = bez niej; reszta jak szanseJajka)
		litosc(D, jajko), szanseZLitoscia(D, jajko, n), licznikPo(D, jajko, n, pet), czystaLitosc(D, v)
		                                          → ukryta litość na legendarnego peta (D-309, Karol 20.12.2026)
		procent(szansa), opisSkilla(D, pet), premiaPeta(D, id), tekstBraku(D, brakuje, zloto, cena)
		modPeta(D, id, wiez?)                     → modyfikator bohatera od peta (Sygnaly/Modyfikatory stanu gracza)
		wierszeSzans(D, jajko), wierszeZagrody(D, kopie, aktywny, stoja?), decyzja(D, stan)
		zagroda — Rybki (25.11.2026, propozycja, liczby robocze): stawka(D, id), poziomZagrody(D, wydatki),
		miejscaZagrody(D, poziom), cenaUlepszenia(D, poziom) (nil = najwyższy), czystyWybor(D, wybor) (nil = najrzadsze),
		wZagrodzie(D, kopie, aktywny, wybor, miejsc, poza), przychodS(D, lista), opisPrzychodu(D, s),
		stanZagrody(D, kopie, aktywny, wybor, wydatki, poza), zmienWybor(D, …, pet, tak) → wybór, powód,
		poWyborze(D, wybor, stary, nowy), poOdstawieniu(D, wybor, stary), tik(D, reszta, s, dt) → ile, reszta,
		tekstBrakuUlepszenia(D, brakuje, zloto, cena)
		sprzedaż (26.11.2026): rybkiTekst(v) → „+0.04/s”, cenaSprzedazy(D, id), sprzedaz(D, kopie, aktywny, stoja, lista)
		D-286 (16.12.2026): mnoznikGwiazdek(D, n), czysteGwiazdki(D, v, kopie?), polaczenie(D, kopie, gwiazdki, id) (D-292: + cena), cenaLaczenia(D, id, n),
		limitOffline(D, dodatek), offline(D, widziany, teraz, s, maksH) → ile, sekund; przychodS i stanZagrody biorą
		gwiazdki jako ostatni argument (mnożą Rybki z zagrody)
		22.12.2026 (Karol: użyteczniejsze jajka; węzły PETS drzewka): szanseJajka(D, jajko, n, szczescie, pewne) — LUCKY
		EGGS i LUCKY NEST, coGniazdo(D, poziom), jajkoPewne(D, g, poziom), gniazdoPo(D, g, poziom), czysteGniazdo(D, v),
		blizniak(D, r, procent) — TWIN YOLK, czystaDruzyna(D, v) — pety z dalszych miejsc drużyny; modPeta(…, wiez) — PET
		BOND, polaczenie(…, rabat) — MERGE DEAL
		rowne(a, b), sprawdzPrzypadki(D) → ok, n, bledy
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local L = {}

local function liczba(v): boolean
	return type(v) == "number" and v == v and v > -math.huge and v < math.huge
end

local function calkowitaNieujemna(v): boolean
	return liczba(v) and v >= 0 and math.floor(v) == v
end

function L.pet(D, id)
	for _, p in D.pety do
		if p.id == id then
			return p
		end
	end
	return nil
end

function L.jajko(D, id)
	for _, j in D.jajka do
		if j.id == id then
			return j
		end
	end
	return nil
end

function L.rzadkosc(D, id)
	for _, r in D.rzadkosci do
		if r.id == id then
			return r
		end
	end
	return nil
end

function L.jajkoPeta(D, id)
	for _, j in D.jajka do
		for _, x in j.pula do
			if x == id then
				return j
			end
		end
	end
	return nil
end

function L.jajkoKrainy(D, kraina)
	for _, j in D.jajka do
		if j.kraina == kraina then
			return j
		end
	end
	return nil
end

-- ile jajek liczy się do ceny jajka j: "osobny" — kupione jajka j; "wspolny" — kupione jajka wszystkich biomów
function L.kupione(D, j, wydatki, tryb): number
	local t = tryb or D.licznik_ceny.tryb
	local function n(id): number
		local v = if type(wydatki) == "table" then wydatki[id] else nil
		return if calkowitaNieujemna(v) then v else 0
	end
	if t == "wspolny" then
		local s = 0
		for _, x in D.jajka do
			s += n(x.id)
		end
		return s
	end
	return n(j.id)
end

function L.cena(D, j, kupione, tryb): number
	local c = j.cena
	local t = tryb or c.tryb
	local n = if calkowitaNieujemna(kupione) then kupione else 0
	if t == "stala" then
		return c.stala
	end
	if t == "kalkulator" then
		return c.kalkulator
	end
	return math.min(c.maks, c.start + c.krok * n)
end

-- EGG DEAL z drzewka (D-276 C, 14.12.2026): cena jajka po rabacie `rabat` procent (atrybut gracza
-- D.drzewko.atrybut_rabatu; śmieci i ujemne = 0, najwyżej rabat_maks), do całej Rybki, co najmniej 1
function L.cenaZDrzewkiem(D, c, rabat): number
	if not liczba(c) then
		return c
	end
	local r = if liczba(rabat) and rabat > 0 then math.min(rabat, D.drzewko.rabat_maks) else 0
	if r <= 0 then
		return c
	end
	return math.max(1, math.floor(c * (100 - r) / 100 + 0.5))
end

-- FISH FEAST z drzewka (D-276 C): Rybki na sekundę zagrody z premią `premia` procent (atrybut gracza
-- D.drzewko.atrybut_premii_zagrody; śmieci i ujemne = 0, najwyżej premia_maks)
function L.premiaZagrody(D, s, premia): number
	local st = if liczba(s) and s > 0 then s else 0
	local p = if liczba(premia) and premia > 0 then math.min(premia, D.drzewko.premia_maks) else 0
	return if p > 0 then st * (1 + p / 100) else st
end

-- odmiana przy liczbie: formy = { 1, 2–4, 5+ }; 0 i 12–14 jak 5+, 22–24, 32–34… jak 2–4
function L.forma(formy, n: number)
	n = math.floor(math.abs(n))
	if n == 1 then
		return formy[1]
	end
	local j, d = n % 10, n % 100
	if j >= 2 and j <= 4 and not (d >= 12 and d <= 14) then
		return formy[2]
	end
	return formy[3]
end

local PRZYPADKI_RYBEK = { m = "formy_rybki", b = "formy_rybki_biernik", d = "formy_rybki_dopelniacz" }

-- waluta Rybki (atrybut Gold, D-146): „1 Rybka / 3 Rybki / 5 Rybek” (m), „Kup za 1 Rybkę” (b), „Brakuje ci 1 Rybki” (d)
function L.ileRybek(D, n: number, przypadek: string?): string
	return string.format("%d %s", n, L.forma(D.teksty[PRZYPADKI_RYBEK[przypadek or "m"]], n))
end

function L.opisCeny(D, j, tryb): string
	local T = D.teksty
	local t = tryb or j.cena.tryb
	if t == "rosnaca" then
		return string.format(T.cena_od, L.ileRybek(D, L.cena(D, j, 0, t), "d")) .. " · " .. T.rosnie
	end
	return string.format(T.cena_tablica, L.ileRybek(D, L.cena(D, j, 0, t)))
end

-- n = ukryty licznik litości jajka (D-309; otwarcia od ostatniego legendarnego) — nil albo 0 = szanse bazowe;
-- szczescie (%) i pewne — węzły jajek z drzewka (szanseJajka)
-- D-332 (Paweł 24.12.2026): jajko za Robuxy
function L.jajkoPremium(D, id)
	for _, j in D.jajkaPremium or {} do
		if j.id == id then
			return j
		end
	end
	return nil
end

-- jeden los r ∈ [0, 1) na jajko; bez litości, szczęścia, gniazda i bliźniaka — dokładnie szanse z okna sklepu
function L.losujPremium(D, j, losy)
	local w = {}
	for _, r in losy do
		table.insert(w, L.losuj(D, { szanse = j.szanse }, r))
	end
	return w
end

function L.losuj(D, j, r, n, szczescie, pewne): string
	if not liczba(r) or r < 0 then
		r = 0
	end
	local szanse = L.szanseJajka(D, j, n, szczescie, pewne)
	local suma = 0
	for _, s in szanse do
		suma += s.szansa
		if r < suma then
			return s.pet
		end
	end
	return szanse[#szanse].pet
end

------------------------------------------------------------------ litość (D-309, Karol 20.12.2026)
-- wpis ukrytej litości jajka { pet, od, krok, maks } albo nil (jajko bez litości)
function L.litosc(D, j)
	local w = if type(j) == "table" then j.litosc else nil
	return if type(w) == "table" then w else nil
end

-- szanse jajka po n otwarciach bez peta litości (legendarnego). Do n < od — szanse bazowe (te pokazuje gra); od n ≥ od
-- szansa peta litości rośnie o krok × (n − od + 1), najwyżej do 1, a dodane punkty schodzą z najczęstszej rzadkości
-- (przy równych — wcześniejszej w puli), gdy jej zabraknie — z następnej. n śmieci / ujemne = 0. Gracz tego nie widzi.
-- szanse (22.12.2026) = szanse po węzłach drzewka, bez nich bazowe
function L.szanseZLitoscia(D, j, n, szanse)
	local baza = szanse or j.szanse
	local Li = L.litosc(D, j)
	local m = if calkowitaNieujemna(n) then n else 0
	if Li == nil or m < Li.od then
		return baza
	end
	local w = {}
	local cel = nil
	for _, s in baza do
		local k = { pet = s.pet, szansa = s.szansa }
		table.insert(w, k)
		if s.pet == Li.pet then
			cel = k
		end
	end
	if cel == nil then
		return baza
	end
	local dodaj = math.min(Li.krok * (m - Li.od + 1), 1 - cel.szansa)
	cel.szansa = cel.szansa + dodaj
	while dodaj > 0 do
		local naj = nil
		for _, s in w do
			if s ~= cel and s.szansa > 0 and (naj == nil or s.szansa > naj.szansa) then
				naj = s
			end
		end
		if naj == nil then
			break
		end
		local z = math.min(dodaj, naj.szansa)
		naj.szansa = naj.szansa - z
		dodaj = dodaj - z
	end
	return w
end

-- licznik litości jajka po otwarciu, z którego wyszedł pet: pet litości → 0, inny → n + 1 (najwyżej maks); jajko bez
-- litości → 0
function L.licznikPo(D, j, n, pet): number
	local Li = L.litosc(D, j)
	if Li == nil or pet == Li.pet then
		return 0
	end
	local m = if calkowitaNieujemna(n) then n else 0
	return math.min(m + 1, Li.maks)
end

-- liczniki litości z pakietu zapisu → { [id jajka] = 1..maks } tylko jajek z litością (stare zapisy bez pola, śmieci,
-- zera i obce jajka odpadają — liczą się jak 0)
function L.czystaLitosc(D, v)
	local w = {}
	if type(v) ~= "table" then
		return w
	end
	for k, n in v do
		local j = if type(k) == "string" then L.jajko(D, k) else nil
		local Li = if j then L.litosc(D, j) else nil
		if Li ~= nil and calkowitaNieujemna(n) and n >= 1 then
			w[k] = math.min(n, Li.maks)
		end
	end
	return w
end

------------------------------------------------------------------ węzły jajek z drzewka (22.12.2026, Karol)
-- numer rzadkości peta (1 = najczęstsza), 0 = nieznany
local function nrPeta(D, id): number
	local p = L.pet(D, id)
	for i, r in D.rzadkosci do
		if p and r.id == p.rzadkosc then
			return i
		end
	end
	return 0
end

-- pet od rzadkości D.drzewko.gniazdo_od w górę („Rare or better”)
local function lepszy(D, id): boolean
	local prog = 0
	for i, r in D.rzadkosci do
		if r.id == D.drzewko.gniazdo_od then
			prog = i
		end
	end
	return nrPeta(D, id) >= prog
end

-- szanse jajka dla gracza: LUCKY EGGS (szczescie %: każda szansa peta „Rare or better” × (1 + szczescie / 100), dodane
-- punkty schodzą z najczęstszego peta poniżej, potem z następnego), potem LUCKY NEST (pewne = true: tylko pety „Rare or
-- better”, w tych samych proporcjach), na końcu ukryta litość (n; nil = bez niej — tak liczy je karta jajka)
function L.szanseJajka(D, j, n, szczescie, pewne)
	local sz = if liczba(szczescie) and szczescie > 0 then math.min(szczescie, D.drzewko.szczescie_maks) else 0
	if sz <= 0 and pewne ~= true then
		return L.szanseZLitoscia(D, j, n)
	end
	local w = {}
	local dobre, slabe = 0, 0
	for _, s in j.szanse do
		table.insert(w, { pet = s.pet, szansa = s.szansa })
		if lepszy(D, s.pet) then
			dobre += s.szansa
		else
			slabe += s.szansa
		end
	end
	if dobre <= 0 then
		return L.szanseZLitoscia(D, j, n)
	end
	if pewne == true then
		for _, s in w do
			s.szansa = if lepszy(D, s.pet) then s.szansa / dobre else 0
		end
		return L.szanseZLitoscia(D, j, n, w)
	end
	local dodaj = math.min(dobre * sz / 100, slabe)
	local razy = 1 + dodaj / dobre
	for _, s in w do
		if lepszy(D, s.pet) then
			s.szansa = s.szansa * razy
		end
	end
	while dodaj > 0 do
		local naj = nil
		for _, s in w do
			if not lepszy(D, s.pet) and s.szansa > 0 and (naj == nil or s.szansa > naj.szansa) then
				naj = s
			end
		end
		if naj == nil then
			break
		end
		local z = math.min(dodaj, naj.szansa)
		naj.szansa = naj.szansa - z
		dodaj = dodaj - z
	end
	return L.szanseZLitoscia(D, j, n, w)
end

-- LUCKY NEST: co które jajko jest pewne przy poziomie węzła (nil = bez węzła)
function L.coGniazdo(D, poziom): number?
	local G = D.drzewko.gniazdo_co
	if not (liczba(poziom) and math.floor(poziom) == poziom) or poziom < 1 then
		return nil
	end
	return G[math.min(poziom, #G)]
end

-- g = ile jajek od ostatniego pewnego; czy następne jest pewne
function L.jajkoPewne(D, g, poziom): boolean
	local co = L.coGniazdo(D, poziom)
	return co ~= nil and (if calkowitaNieujemna(g) then g else 0) + 1 >= co
end

-- licznik gniazda po otwarciu jajka: bez węzła nie rośnie, po pewnym jajku wraca do 0
function L.gniazdoPo(D, g, poziom): number
	if L.coGniazdo(D, poziom) == nil or L.jajkoPewne(D, g, poziom) then
		return 0
	end
	return (if calkowitaNieujemna(g) then g else 0) + 1
end

-- licznik gniazda z pakietu zapisu: liczba całkowita 0..(najrzadsze gniazdo − 1); stare zapisy bez pola i śmieci = 0
function L.czysteGniazdo(D, v): number
	return if calkowitaNieujemna(v) then math.min(v, D.drzewko.gniazdo_co[1] - 1) else 0
end

-- TWIN YOLK: czy jajko daje darmowego drugiego peta (r ∈ [0, 1), procent z drzewka)
function L.blizniak(D, r, procent): boolean
	local p = if liczba(procent) and procent > 0 then math.min(procent, D.drzewko.blizniak_maks) else 0
	return liczba(r) and r >= 0 and r < p / 100
end

-- pety z dalszych miejsc drużyny (2, 3…) z zapisu albo okna: znane, bez powtórzeń, najwyżej limity.pety_dodatkowe
function L.czystaDruzyna(D, v)
	local w = {}
	if type(v) ~= "table" then
		return w
	end
	for _, id in v do
		if type(id) == "string" and #w < D.limity.pety_dodatkowe and L.pet(D, id) ~= nil then
			local jest = false
			for _, x in w do
				if x == id then
					jest = true
				end
			end
			if not jest then
				table.insert(w, id)
			end
		end
	end
	return w
end

function L.procent(szansa: number): string
	local p = szansa * 100
	local calk = math.floor(p + 0.5)
	if math.abs(p - calk) < 1e-9 then
		return string.format("%d%%", calk)
	end
	local dz = math.floor(p * 10 + 0.5)
	return string.format("%d.%d%%", math.floor(dz / 10), dz - 10 * math.floor(dz / 10))
end

local function proc(v: number): number
	return math.floor(v * 100 + 0.5)
end

local function lista(nazwy): string
	if #nazwy == 1 then
		return nazwy[1]
	end
	local t = nazwy[1]
	for i = 2, #nazwy - 1 do
		t = t .. ", " .. nazwy[i]
	end
	return t .. " and " .. nazwy[#nazwy]
end

-- części opisu skilla (D-101): żywioł, premie do statystyk (równe razem), premia do łupu
function L.czesciSkilla(D, p)
	local s = p.skill
	local T = D.teksty
	local m = s.mod
	local czesci = {}
	if s.zywiol then
		local Z = D.zywioly[s.zywiol]
		table.insert(czesci, Z.nazwa .. ": " .. Z.opis)
	end
	local pr = m.procent or {}
	local grupy = {}
	for _, a in D.kolejnosc_statystyk do
		local v = pr[a]
		if v and v ~= 0 then
			local n = proc(v)
			local znaleziona = false
			for _, g in grupy do
				if g.n == n then
					table.insert(g.nazwy, D.statystyki[a])
					znaleziona = true
					break
				end
			end
			if not znaleziona then
				table.insert(grupy, { n = n, nazwy = { D.statystyki[a] } })
			end
		end
	end
	for _, g in grupy do
		-- D-332: Prism Pegasus — te same procenty dla wszystkich statystyk
		table.insert(czesci, string.format("+%d%% ", g.n)
			.. (if #g.nazwy == #D.kolejnosc_statystyk then "All Stats" else lista(g.nazwy)))
	end
	local lup = m.lup or {}
	local z, x = proc(lup.zloto or 0), proc(lup.doswiadczenie or 0)
	if z > 0 and x > 0 and z == x then
		table.insert(czesci, string.format(T.skill_oba, z))
	else
		if z > 0 then
			table.insert(czesci, string.format(T.skill_zloto, z))
		end
		if x > 0 then
			table.insert(czesci, string.format(T.skill_xp, x))
		end
	end
	return czesci
end

-- skill jednym krótkim zdaniem (tablica szans, okno zagrody, napis po wykluciu)
function L.opisSkilla(D, p): string
	return table.concat(L.czesciSkilla(D, p), ", ")
end

-- najkrócej (tablica zagrody): nazwa żywiołu albo pierwsza premia
function L.opisSkillaKrotki(D, p): string
	if p.skill.zywiol then
		return D.zywioly[p.skill.zywiol].nazwa
	end
	return L.czesciSkilla(D, p)[1]
end

local function niepusta(t): boolean
	if type(t) ~= "table" then
		return false
	end
	for _ in t do
		return true
	end
	return false
end

-- modyfikator bohatera dla StanGracza/Sygnaly/Modyfikatory (źródło "pety"): procent, lup, pasywki żywiołu; wiez (%) =
-- PET BOND z drzewka (22.12.2026): mocniejsze procent i lup, żywioł bez zmian
function L.modPeta(D, id, wiez)
	local p = L.pet(D, id)
	if not p then
		return nil
	end
	local m = p.skill.mod
	local razy = 1 + (if liczba(wiez) and wiez > 0 then math.min(wiez, D.drzewko.wiez_maks) else 0) / 100
	local w = {}
	if niepusta(m.procent) then
		local t = {}
		for k, v in m.procent do
			t[k] = v * razy
		end
		w.procent = t
	end
	if niepusta(m.lup) then
		local t = {}
		for k, v in m.lup do
			t[k] = v * razy
		end
		w.lup = t
	end
	if p.skill.zywiol then
		local Z = D.zywioly[p.skill.zywiol]
		local t = {}
		for _, n in Z.pasywki do
			table.insert(t, n)
		end
		if #t > 0 then
			w.pasywki = t
		end
		if Z.zaklecie then
			w.zaklecie = Z.zaklecie -- zaklęcie broni silnika: podpalenie / trucizna przy ciosie gracza
		end
	end
	return w
end

-- premia do łupu {zloto, doswiadczenie} dla Pety("kup" / "aktywny") (zgodność wstecz stanu gracza)
function L.premiaPeta(D, id)
	local p = L.pet(D, id)
	local lup = if p then (p.skill.mod.lup or {}) else {}
	return { zloto = lup.zloto or 0, doswiadczenie = lup.doswiadczenie or 0 }
end

function L.tekstBraku(D, brakuje: number, zloto: number, c: number): string
	return string.format(D.teksty.za_malo, L.ileRybek(D, brakuje, "d"), zloto, c)
end

function L.wierszeSzans(D, j)
	local w = {}
	for _, s in j.szanse do
		local p = L.pet(D, s.pet)
		local r = L.rzadkosc(D, p.rzadkosc)
		table.insert(w, { pet = p.id, nazwa = p.nazwa, rzadkosc = r.nazwa, kolor = r.kolor, szansa = L.procent(s.szansa),
			skill = L.opisSkilla(D, p) })
	end
	return w
end

local function zawiera(lista, x): boolean
	for _, v in (if type(lista) == "table" then lista else {}) do
		if v == x then
			return true
		end
	end
	return false
end

-- 26.11.2026: też Rybki na sekundę peta w zagrodzie (rybki_s — ta sama liczba, którą płaci serwer; rybki — „+0.04/s”),
-- czy pet stoi teraz w zagrodzie (w_zagrodzie; stoja = lista id ze stanu zagrody, bez niej false) i cena kopii (sprzedaz)
function L.wierszeZagrody(D, kopie, aktywny, stoja)
	local w = {}
	for _, p in D.pety do
		local n = if type(kopie) == "table" then kopie[p.id] else nil
		if calkowitaNieujemna(n) and n > 0 then
			local r = L.rzadkosc(D, p.rzadkosc)
			table.insert(w, { pet = p.id, nazwa = p.nazwa, rzadkosc = r.nazwa, kolor = r.kolor, kopie = n,
				skill = L.opisSkilla(D, p), krotko = L.opisSkillaKrotki(D, p), aktywny = p.id == aktywny, jajko = p.jajko,
				rybki_s = p.rybki_s, rybki = L.rybkiTekst(p.rybki_s), w_zagrodzie = zawiera(stoja, p.id),
				sprzedaz = L.cenaSprzedazy(D, p.id) })
		end
	end
	return w
end

function L.decyzja(D, stan)
	local T = D.teksty
	if not stan.stan_gracza then
		return { ok = false, powod = "brak_stanu", tekst = T.brak_stanu }
	end
	if L.jajko(D, stan.jajko) == nil then
		return { ok = false, powod = "nieznane_jajko", tekst = T.nieznane }
	end
	if stan.zajety then
		return { ok = false, powod = "trwa_wyklucie", tekst = T.trwa }
	end
	return { ok = true, powod = "ok", tekst = "" }
end

-- równość głęboka (tabele: te same klucze i wartości; liczby z tolerancją 1e-9)
------------------------------------------------------------------ zagroda: Rybki (25.11.2026, propozycja)
-- Pety stojące w zagrodzie dają Rybki (atrybut Gold, D-146) na sekundę; pet idący za graczem i pety na wyprawie
-- (`poza` — wypraw jeszcze nie ma) nie stoją w zagrodzie. Miejsca z D.zagroda.poziomy (2 → 4 → 6 → 8), poziom z licznika
-- wydatków na cel D.zagroda.cel_ulepszenia w profilu StanGracza. Liczby robocze (ustawienia.json → zagroda).
function L.stawka(D, id): number
	local p = L.pet(D, id)
	return if p then p.rybki_s else 0
end

function L.poziomZagrody(D, wydatki): number
	local v = if type(wydatki) == "table" then wydatki[D.zagroda.cel_ulepszenia] else nil
	local n = if calkowitaNieujemna(v) then v else 0
	return math.min(1 + n, #D.zagroda.poziomy)
end

function L.miejscaZagrody(D, poziom): number
	local poz = D.zagroda.poziomy
	local i = if calkowitaNieujemna(poziom) then poziom else 1
	return poz[math.max(1, math.min(i, #poz))].miejsc
end

function L.cenaUlepszenia(D, poziom): number?
	local poz = D.zagroda.poziomy
	local i = math.max(1, if calkowitaNieujemna(poziom) then poziom else 1) -- 3.12.2026: poziom 0 = 1 (też przy jednym poziomie)
	if i >= #poz then
		return nil
	end
	return poz[i + 1].cena
end

function L.czystyWybor(D, wybor)
	if type(wybor) ~= "table" then
		return nil
	end
	local n = 0
	for k in wybor do
		if type(k) ~= "number" or k < 1 or math.floor(k) ~= k then
			return nil
		end
		n += 1
	end
	local w = {}
	for i = 1, n do
		local x = wybor[i]
		if type(x) == "string" and L.pet(D, x) ~= nil and not zawiera(w, x) and #w < #D.pety then
			table.insert(w, x)
		end
	end
	return w
end

local function nrRzadkosci(D, id): number
	local p = L.pet(D, id)
	for i, r in D.rzadkosci do
		if p and r.id == p.rzadkosc then
			return i
		end
	end
	return 0
end

local function przed(D, a, b, kolejnosc): boolean
	local ra, rb = nrRzadkosci(D, a), nrRzadkosci(D, b)
	if ra ~= rb then
		return ra > rb
	end
	local sa, sb = L.stawka(D, a), L.stawka(D, b)
	if sa ~= sb then
		return sa > sb
	end
	return kolejnosc[a] < kolejnosc[b]
end

function L.wZagrodzie(D, kopie, aktywny, wybor, miejsc, poza)
	local k = if type(kopie) == "table" then kopie else {}
	local pz = if type(poza) == "table" then poza else {}
	local kolejnosc, kandydaci = {}, {}
	for i, p in D.pety do
		kolejnosc[p.id] = i
		local n = k[p.id]
		if calkowitaNieujemna(n) and n > 0 and p.id ~= aktywny and not pz[p.id] then
			table.insert(kandydaci, p.id)
		end
	end
	local m = if calkowitaNieujemna(miejsc) then miejsc else 0
	local czysty = L.czystyWybor(D, wybor)
	local w = {}
	if czysty ~= nil then
		for _, x in czysty do
			if zawiera(kandydaci, x) and #w < m then
				table.insert(w, x)
			end
		end
		return w
	end
	-- wstawianie (luau_mini bez table.sort i table.insert z pozycją) — ta sama kolejność co w lustrze Pythona
	local lista = {}
	for _, x in kandydaci do
		local i = #lista + 1
		while i > 1 and przed(D, x, lista[i - 1], kolejnosc) do
			lista[i] = lista[i - 1]
			i -= 1
		end
		lista[i] = x
	end
	for i = 1, math.min(m, #lista) do
		w[i] = lista[i]
	end
	return w
end

function L.przychodS(D, lista, gwiazdki): number
	local s = 0
	local gw = if type(gwiazdki) == "table" then gwiazdki else {}
	for _, x in (if type(lista) == "table" then lista else {}) do
		s += L.stawka(D, x) * L.mnoznikGwiazdek(D, gw[x])
	end
	return s
end

function L.opisPrzychodu(D, s): string
	local v = if liczba(s) and s > 0 then s * 60 else 0
	local t
	if v >= 10 then
		t = string.format("%d", math.floor(v + 0.5))
	else
		local dz = math.floor(v * 10 + 0.5)
		t = if dz % 10 == 0 then string.format("%d", math.floor(dz / 10))
			else string.format("%d.%d", math.floor(dz / 10), dz % 10)
	end
	-- przy ułamku dopełniacz liczby pojedynczej („+2.4 fish/min”), przy całej liczbie odmiana (po angielsku jednakowa: „+3 fish”)
	local T = D.teksty
	local slowo = if string.find(t, ".", 1, true) then T.formy_rybki_dopelniacz[1]
		else L.forma(T.formy_rybki, tonumber(t) or 0)
	return string.format(T.przychod_min, t, slowo)
end

function L.stanZagrody(D, kopie, aktywny, wybor, wydatki, poza, gwiazdki)
	local poziom = L.poziomZagrody(D, wydatki)
	local miejsc = L.miejscaZagrody(D, poziom)
	local stoja = L.wZagrodzie(D, kopie, aktywny, wybor, miejsc, poza)
	local s = L.przychodS(D, stoja, gwiazdki)
	return { poziom = poziom, miejsc = miejsc, miejsc_maks = D.zagroda.poziomy[#D.zagroda.poziomy].miejsc,
		stoja = stoja, stawka_s = s, opis = L.opisPrzychodu(D, s), cena = L.cenaUlepszenia(D, poziom),
		reczny = L.czystyWybor(D, wybor) ~= nil }
end

local function bez(lista, x)
	local w = {}
	for _, v in lista do
		if v ~= x then
			table.insert(w, v)
		end
	end
	return w
end

function L.zmienWybor(D, kopie, aktywny, wybor, wydatki, poza, id, tak)
	local st = L.stanZagrody(D, kopie, aktywny, wybor, wydatki, poza)
	local stoja = st.stoja
	local n = if type(kopie) == "table" and type(id) == "string" then kopie[id] else nil
	if L.pet(D, id) == nil or not (calkowitaNieujemna(n) and n > 0) then
		return L.czystyWybor(D, wybor), "nie_masz"
	end
	if tak then
		if id == aktywny then
			return L.czystyWybor(D, wybor), "aktywny"
		end
		if zawiera(stoja, id) then
			return stoja, "juz"
		end
		if #stoja >= st.miejsc then
			return L.czystyWybor(D, wybor), "pelna"
		end
		local w = bez(stoja, nil)
		table.insert(w, id)
		return w, "ok"
	end
	if not zawiera(stoja, id) then
		return L.czystyWybor(D, wybor), "nie_stoi"
	end
	return bez(stoja, id), "ok"
end

function L.poWyborze(D, wybor, stary, nowy)
	local w = L.czystyWybor(D, wybor)
	if w == nil then
		return nil
	end
	if not zawiera(w, nowy) then
		return w
	end
	local zamiana = type(stary) == "string" and L.pet(D, stary) ~= nil and not zawiera(w, stary)
	local wynik = {}
	for _, x in w do
		if x ~= nowy then
			table.insert(wynik, x)
		elseif zamiana then
			table.insert(wynik, stary)
		end
	end
	return wynik
end

function L.poOdstawieniu(D, wybor, stary)
	local w = L.czystyWybor(D, wybor)
	if w == nil then
		return nil
	end
	if type(stary) == "string" and L.pet(D, stary) ~= nil and not zawiera(w, stary) then
		table.insert(w, stary)
	end
	return w
end

function L.tik(D, reszta, s, dt): (number, number)
	local d = math.min(math.max(if liczba(dt) then dt else 0, 0), D.zagroda.tik_maks_s)
	local r = if liczba(reszta) and reszta >= 0 and reszta < 1 then reszta else 0
	local st = if liczba(s) and s > 0 then s else 0
	local suma = r + st * d
	local ile = math.floor(suma + 1e-9)
	return ile, math.max(0, suma - ile)
end

------------------------------------------------------------------ D-286 (16.12.2026): gwiazdki (łączenie) i dochód poza grą
local function calkowita(v): boolean
	return liczba(v) and v == math.floor(v)
end

-- mnożnik Rybek z zagrody za gwiazdki gatunku: 0 (albo śmieci) → 1, 1..maks → zagroda.gwiazdki.mnozniki[n]
function L.mnoznikGwiazdek(D, n): number
	local G = D.zagroda.gwiazdki
	if not calkowita(n) or n < 1 or n > G.maks then
		return 1
	end
	return G.mnozniki[n]
end

-- gwiazdki z pakietu zapisu → { [id] = 1..maks } tylko znanych petów (i posiadanych, gdy podano kopie)
function L.czysteGwiazdki(D, v, kopie)
	local w = {}
	if type(v) ~= "table" then
		return w
	end
	local G = D.zagroda.gwiazdki
	for k, n in v do
		if type(k) == "string" and L.pet(D, k) ~= nil and calkowita(n) and n >= 1 and n <= G.maks then
			local ok = true
			if kopie ~= nil then
				local m = if type(kopie) == "table" then kopie[k] else nil
				ok = calkowita(m) and m > 0
			end
			if ok then
				w[k] = n
			end
		end
	end
	return w
end

-- D-292 (16.12.2026): Rybki za n-tą gwiazdkę peta (pet.cena_laczenia[n]); nieznany pet, n spoza 1..maks albo brak cen → 0
function L.cenaLaczenia(D, id, n): number
	local p = if type(id) == "string" then L.pet(D, id) else nil
	local c = if p then p.cena_laczenia else nil
	if type(c) ~= "table" or not calkowita(n) or n < 1 or n > #c then
		return 0
	end
	return c[n]
end

-- łączenie: trzy kopie gatunku → +1 gwiazdka; { ok, powod (ok | nie_masz | maks | za_malo), zabrac, gwiazdki, potrzeba,
-- cena } — cena (D-292): Rybki za następną gwiazdkę (też przy za_malo), przy nie_masz i maks 0; Rybki pobiera StanGracza;
-- rabat (%) = MERGE DEAL z drzewka (22.12.2026)
function L.polaczenie(D, kopie, gwiazdki, id, rabat)
	local G = D.zagroda.gwiazdki
	local potrzeba = G.kopii_na_krok
	if type(id) ~= "string" or L.pet(D, id) == nil then
		return { ok = false, powod = "nie_masz", zabrac = 0, gwiazdki = 0, potrzeba = potrzeba, cena = 0 }
	end
	local gw = L.czysteGwiazdki(D, gwiazdki)[id] or 0
	local m = if type(kopie) == "table" then kopie[id] else nil
	local ma = if calkowita(m) and m > 0 then m else 0
	if ma < 1 then
		return { ok = false, powod = "nie_masz", zabrac = 0, gwiazdki = 0, potrzeba = potrzeba, cena = 0 }
	end
	if gw >= G.maks then
		return { ok = false, powod = "maks", zabrac = 0, gwiazdki = gw, potrzeba = potrzeba, cena = 0 }
	end
	local cena = L.cenaLaczenia(D, id, gw + 1)
	local ra = if liczba(rabat) and rabat > 0 then math.min(rabat, D.drzewko.rabat_laczenia_maks) else 0
	if ra > 0 and cena > 0 then
		cena = math.max(1, math.floor(cena * (100 - ra) / 100 + 0.5))
	end
	if ma < potrzeba then
		return { ok = false, powod = "za_malo", zabrac = 0, gwiazdki = gw, potrzeba = potrzeba, cena = cena }
	end
	return { ok = true, powod = "ok", zabrac = potrzeba - 1, gwiazdki = gw + 1, potrzeba = potrzeba, cena = cena }
end

-- godziny dochodu poza grą: maks_h + węzeł drzewka (godziny), najwyżej maks_h_drzewko
function L.limitOffline(D, dodatek): number
	local O = D.zagroda.offline
	local d = if liczba(dodatek) and dodatek > 0 then dodatek else 0
	return math.min(O.maks_h + d, O.maks_h_drzewko)
end

-- dochód poza grą → całe Rybki, sekundy liczone; znacznik z zegara serwera (brak, przyszłość, przerwa < min_s → 0, 0)
function L.offline(D, widziany, teraz, s, maksH): (number, number)
	local O = D.zagroda.offline
	if not (liczba(widziany) and liczba(teraz)) or widziany > teraz then
		return 0, 0
	end
	local przerwa = teraz - widziany
	if przerwa < O.min_s then
		return 0, 0
	end
	local h = if liczba(maksH) and maksH > 0 then maksH else 0
	local sek = math.floor(math.min(przerwa, h * 3600))
	local st = if liczba(s) and s > 0 then s else 0
	return math.floor(sek * st * O.ulamek + 1e-9), sek
end

-- raport po zalogowaniu (22.12.2026): ile z `ile` Rybek zebrał każdy pet z listy (całe liczby, suma dokładnie `ile`)
function L.podzialOffline(D, stoja, gwiazdki, ile: number): { number }
	local gw = if type(gwiazdki) == "table" then gwiazdki else {}
	local wagi, razem = {}, 0
	for i, x in stoja do
		wagi[i] = L.stawka(D, x) * L.mnoznikGwiazdek(D, gw[x])
		razem += wagi[i]
	end
	local calk, reszty, kolej, zostalo = {}, {}, {}, ile
	for i in stoja do
		local v = if razem > 0 and ile >= 1 then ile * wagi[i] / razem else 0
		calk[i] = math.floor(v + 1e-9)
		reszty[i] = math.floor((v - calk[i]) * 1e6 + 0.5)
		kolej[i] = i
		zostalo -= calk[i]
	end
	if razem <= 0 or ile < 1 then
		return calk
	end
	-- wstawianie (luau_mini bez table.sort): największa reszta pierwsza, przy równych wcześniejszy pet
	for i = 2, #kolej do
		local x, j = kolej[i], i - 1
		while j >= 1 and reszty[kolej[j]] < reszty[x] do
			kolej[j + 1] = kolej[j]
			j -= 1
		end
		kolej[j + 1] = x
	end
	for n = 1, math.min(zostalo, #kolej) do
		calk[kolej[n]] += 1
	end
	return calk
end

function L.tekstBrakuUlepszenia(D, brakuje: number, zloto: number, c: number): string
	return string.format(D.teksty.za_malo_ulepszenie, L.ileRybek(D, brakuje, "d"), zloto, c)
end

------------------------------------------------------------------ sprzedaż petów (26.11.2026, propozycja)
-- Rybki na sekundę jako napis na kafelek okna (HUD po angielsku, kropka): „+0.015/s”, „+0.04/s”, „+0.25/s”, „+1.2/s”
function L.rybkiTekst(v): string
	if not liczba(v) or v <= 0 then
		return "+0/s"
	end
	local t = nil
	if v < 0.1 then
		local m = math.floor(v * 1000 + 0.5)
		if m < 100 then
			t = string.format("0.%03d", m)
		end
	end
	if t == nil and v < 1 then
		local h = math.floor(v * 100 + 0.5)
		if h < 100 then
			t = string.format("0.%02d", h)
		end
	end
	if t == nil then
		local d = math.floor(v * 10 + 0.5)
		t = string.format("%d.%d", math.floor(d / 10), d % 10)
	end
	while string.sub(t, -1) == "0" do
		t = string.sub(t, 1, -2)
	end
	if string.sub(t, -1) == "." then
		t = string.sub(t, 1, -2)
	end
	return "+" .. t .. "/s"
end

function L.cenaSprzedazy(D, id): number
	local p = L.pet(D, id)
	return if p then p.sprzedaz else 0
end

-- decyzja sprzedaży: lista = { id | { pet = id, ile = n } } (1..maks_pozycji; samo id = jedna kopia), po kolei,
-- z kopiami, które zostały; odmowa pozycji: nieznany, nie_masz, aktywny (ostatnia kopia peta za graczem),
-- w_zagrodzie (ostatnia kopia peta stojącego w zagrodzie), ostatni (ostatni pet gracza), za_duzo (suma > maks_kwoty)
function L.sprzedaz(D, kopie, aktywny, stoja, lista)
	local S = D.sprzedaz
	if type(lista) ~= "table" or #lista < 1 or #lista > S.maks_pozycji then
		return { ok = false, powod = "zla_lista", pozycje = {}, suma = 0, sztuk = 0, wyniki = {} }
	end
	local zostalo, razem = {}, 0
	for k, v in (if type(kopie) == "table" then kopie else {}) do
		if type(k) == "string" and calkowitaNieujemna(v) and v > 0 then
			zostalo[k] = v
			razem += v
		end
	end
	local pozycje, wyniki, suma, sztuk = {}, {}, 0, 0
	for _, x in lista do
		local id, ile = nil, nil
		if type(x) == "string" then
			id, ile = x, 1
		elseif type(x) == "table" and type(x.pet) == "string" then
			id, ile = x.pet, x.ile
		end
		if id == nil then
			table.insert(wyniki, { pet = "", ile = 0, ok = false, powod = "zly_wpis", cena = 0 })
		elseif not (calkowitaNieujemna(ile) and ile >= 1) then
			table.insert(wyniki, { pet = id, ile = 0, ok = false, powod = "zly_wpis", cena = 0 })
		else
			local ma = zostalo[id] or 0
			local cena1 = L.cenaSprzedazy(D, id)
			local powod = "ok"
			if L.pet(D, id) == nil then
				powod = "nieznany"
			elseif ma < ile then
				powod = "nie_masz"
			elseif ma == ile and id == aktywny then
				powod = "aktywny"
			elseif ma == ile and zawiera(stoja, id) then
				powod = "w_zagrodzie"
			elseif razem - ile < 1 then
				powod = "ostatni"
			elseif suma + cena1 * ile > S.maks_kwoty then
				powod = "za_duzo"
			end
			if powod ~= "ok" then
				table.insert(wyniki, { pet = id, ile = ile, ok = false, powod = powod, cena = 0 })
			else
				zostalo[id] = ma - ile
				razem -= ile
				pozycje[id] = (pozycje[id] or 0) + ile
				suma += cena1 * ile
				sztuk += ile
				table.insert(wyniki, { pet = id, ile = ile, ok = true, powod = "ok", cena = cena1 * ile })
			end
		end
	end
	local powod = "ok"
	if sztuk == 0 then
		powod = if #wyniki > 0 then wyniki[1].powod else "zla_lista"
	end
	return { ok = sztuk > 0, powod = powod, pozycje = pozycje, suma = suma, sztuk = sztuk, wyniki = wyniki }
end

function L.rowne(a, b): boolean
	if type(a) ~= type(b) then
		return false
	end
	if type(a) == "number" then
		return math.abs(a - b) <= 1e-9
	end
	if type(a) ~= "table" then
		return a == b
	end
	for k, v in a do
		if not L.rowne(v, b[k]) then
			return false
		end
	end
	for k in b do
		if a[k] == nil then
			return false
		end
	end
	return true
end

------------------------------------------------------------------ przypadki wzorcowe (lustro w Pythonie je liczy)
function L.sprawdzPrzypadki(D)
	local P = D.przypadki
	local bledy, n = {}, 0
	local function sprawdz(nazwa: string, i: number, ok: boolean)
		n += 1
		if not ok then
			table.insert(bledy, nazwa .. " #" .. tostring(i))
		end
	end
	for i, c in P.cena do
		sprawdz("cena", i, L.cena(D, L.jajko(D, c.jajko), c.kupione, c.tryb) == c.wynik)
	end
	for i, c in P.opis_ceny do
		sprawdz("opis_ceny", i, L.opisCeny(D, L.jajko(D, c.jajko), c.tryb) == c.wynik)
	end
	for i, c in P.kupione do
		sprawdz("kupione", i, L.kupione(D, L.jajko(D, c.jajko), c.wydatki, c.tryb) == c.wynik)
	end
	for i, c in P.jajko_peta do
		local j = L.jajkoPeta(D, c.pet)
		sprawdz("jajko_peta", i, j ~= nil and j.id == c.wynik)
	end
	for i, c in P.kraina do
		local j = L.jajkoKrainy(D, c.kraina)
		sprawdz("kraina", i, (if j then j.id else nil) == c.wynik)
	end
	for i, c in P.losuj do
		sprawdz("losuj", i, L.losuj(D, L.jajko(D, c.jajko), c.r) == c.wynik)
	end
	for i, c in P.losuj_premium or {} do
		sprawdz("losuj_premium", i, L.rowne(L.losujPremium(D, L.jajkoPremium(D, c.jajko), c.losy), c.wynik))
	end
	-- D-309: ukryta litość
	for i, c in P.litosc or {} do
		sprawdz("litosc", i, L.rowne(L.szanseZLitoscia(D, L.jajko(D, c.jajko), c.n), c.wynik))
	end
	for i, c in P.losuj_litosc or {} do
		sprawdz("losuj_litosc", i, L.losuj(D, L.jajko(D, c.jajko), c.r, c.n) == c.wynik)
	end
	for i, c in P.licznik_po or {} do
		sprawdz("licznik_po", i, L.licznikPo(D, L.jajko(D, c.jajko), c.n, c.pet) == c.wynik)
	end
	for i, c in P.czysta_litosc or {} do
		sprawdz("czysta_litosc", i, L.rowne(L.czystaLitosc(D, c.v), c.wynik))
	end
	for i, c in P.procent do
		sprawdz("procent", i, L.procent(c.szansa) == c.wynik)
	end
	for i, c in P.skill do
		local p = L.pet(D, c.pet)
		sprawdz("skill", i, p ~= nil and L.opisSkilla(D, p) == c.wynik and L.opisSkillaKrotki(D, p) == c.krotko
			and L.rowne(L.premiaPeta(D, c.pet), c.premia) and L.rowne(L.modPeta(D, c.pet), c.mod))
	end
	for i, c in P.zagroda do
		local w = L.wierszeZagrody(D, c.kopie, c.aktywny)
		local oczek = c.wynik
		if #oczek == 0 then
			sprawdz("zagroda", i, #w == 0)
		else
			sprawdz("zagroda", i, L.rowne(w, oczek))
		end
	end
	for i, c in P.decyzja do
		sprawdz("decyzja", i, L.rowne(L.decyzja(D, c.stan), c.wynik))
	end
	for i, c in P.szanse do
		sprawdz("szanse", i, L.rowne(L.wierszeSzans(D, L.jajko(D, c.jajko)), c.wynik))
	end
	-- zagroda: Rybki, miejsca, wybór (25.11.2026)
	for i, c in P.stawka do
		sprawdz("stawka", i, L.rowne(L.stawka(D, c.pet), c.wynik))
	end
	for i, c in P.poziom_zagrody do
		sprawdz("poziom_zagrody", i, L.poziomZagrody(D, c.wydatki) == c.wynik)
	end
	for i, c in P.miejsca_zagrody do
		sprawdz("miejsca_zagrody", i, L.miejscaZagrody(D, c.poziom) == c.wynik and L.cenaUlepszenia(D, c.poziom) == c.cena)
	end
	for i, c in P.opis_przychodu do
		sprawdz("opis_przychodu", i, L.opisPrzychodu(D, c.s) == c.wynik)
	end
	for i, c in P.rybki or {} do
		sprawdz("rybki", i, L.ileRybek(D, c.n) == c.m and L.ileRybek(D, c.n, "b") == c.b and L.ileRybek(D, c.n, "d") == c.d
			and L.tekstBraku(D, c.n, 7, 300) == c.brak and L.tekstBrakuUlepszenia(D, c.n, 7, 1000) == c.brakUlepszenia)
	end
	for i, c in P.stan_zagrody do
		sprawdz("stan_zagrody", i, L.rowne(L.stanZagrody(D, c.kopie, c.aktywny, c.wybor, c.wydatki, c.poza), c.wynik))
	end
	for i, c in P.zmien_wybor do
		local w, powod = L.zmienWybor(D, c.kopie, c.aktywny, c.wybor, c.wydatki, nil, c.pet, c.tak)
		sprawdz("zmien_wybor", i, L.rowne(w, c.wynik) and powod == c.powod)
	end
	for i, c in P.po_wyborze do
		sprawdz("po_wyborze", i, L.rowne(L.poWyborze(D, c.wybor, c.stary, c.nowy), c.wynik)
			and L.rowne(L.poOdstawieniu(D, c.wybor, c.stary), c.odstaw))
	end
	for i, c in P.tik do
		local ile, reszta = L.tik(D, c.r, c.s, c.dt)
		sprawdz("tik", i, ile == c.ile and L.rowne(reszta, c.reszta))
	end
	-- sprzedaż (26.11.2026)
	for i, c in P.rybki_tekst or {} do
		sprawdz("rybki_tekst", i, L.rybkiTekst(c.v) == c.wynik)
	end
	for i, c in P.cena_sprzedazy or {} do
		sprawdz("cena_sprzedazy", i, L.cenaSprzedazy(D, c.pet) == c.wynik)
	end
	for i, c in P.sprzedaz or {} do
		sprawdz("sprzedaz", i, L.rowne(L.sprzedaz(D, c.kopie, c.aktywny, c.stoja, c.lista), c.wynik))
	end
	-- drzewko umiejętności (D-276 C, 14.12.2026): EGG DEAL i FISH FEAST
	for i, c in P.cena_drzewka or {} do
		sprawdz("cena_drzewka", i, L.cenaZDrzewkiem(D, c.c, c.rabat) == c.wynik)
	end
	for i, c in P.premia_zagrody or {} do
		sprawdz("premia_zagrody", i, L.rowne(L.premiaZagrody(D, c.s, c.premia), c.wynik))
	end
	-- D-286 (16.12.2026): gwiazdki i dochód poza grą
	for i, c in P.mnoznik_gwiazdek or {} do
		sprawdz("mnoznik_gwiazdek", i, L.rowne(L.mnoznikGwiazdek(D, c.n), c.wynik))
	end
	for i, c in P.czyste_gwiazdki or {} do
		sprawdz("czyste_gwiazdki", i, L.rowne(L.czysteGwiazdki(D, c.v, c.kopie), c.wynik))
	end
	for i, c in P.polaczenie or {} do
		sprawdz("polaczenie", i, L.rowne(L.polaczenie(D, c.kopie, c.gw, c.pet), c.wynik))
	end
	-- 22.12.2026 (Karol): węzły jajek i drużyny z drzewka
	for i, c in P.szanse_jajka or {} do
		local j = L.jajko(D, c.jajko)
		sprawdz("szanse_jajka", i, L.rowne(L.szanseJajka(D, j, c.n, c.szcz, c.pewne), c.wynik)
			and L.losuj(D, j, c.r, c.n, c.szcz, c.pewne) == c.pet)
	end
	for i, c in P.gniazdo or {} do
		sprawdz("gniazdo", i, L.coGniazdo(D, c.poziom) == c.co and L.jajkoPewne(D, c.g, c.poziom) == c.pewne
			and L.gniazdoPo(D, c.g, c.poziom) == c.po and L.czysteGniazdo(D, c.g) == c.czyste)
	end
	for i, c in P.blizniak or {} do
		sprawdz("blizniak", i, L.blizniak(D, c.r, c.p) == c.wynik)
	end
	for i, c in P.czysta_druzyna or {} do
		sprawdz("czysta_druzyna", i, L.rowne(L.czystaDruzyna(D, c.v), c.wynik))
	end
	for i, c in P.mod_wiezi or {} do
		sprawdz("mod_wiezi", i, L.rowne(L.modPeta(D, c.pet, c.wiez), c.wynik))
	end
	for i, c in P.polaczenie_rabat or {} do
		sprawdz("polaczenie_rabat", i, L.rowne(L.polaczenie(D, c.kopie, c.gw, c.pet, c.rabat), c.wynik))
	end
	local wyd3 = {}
	wyd3[D.zagroda.cel_ulepszenia] = 3
	for i, c in P.stan_zagrody_gw or {} do
		sprawdz("stan_zagrody_gw", i, L.rowne(L.stanZagrody(D, c.kopie, nil, c.wybor, wyd3, nil, c.gw), c.wynik))
	end
	for i, c in P.limit_offline or {} do
		sprawdz("limit_offline", i, L.rowne(L.limitOffline(D, c.d), c.wynik))
	end
	for i, c in P.podzial_offline or {} do
		local w = L.podzialOffline(D, c.stoja, c.gw, c.ile)
		local zgodne = #w == #c.wynik
		for j, v in c.wynik do
			zgodne = zgodne and w[j] == v
		end
		sprawdz("podzial_offline", i, zgodne)
	end
	for i, c in P.offline or {} do
		local ile, sek = L.offline(D, c.w, c.t, c.s, c.h)
		sprawdz("offline", i, ile == c.ile and sek == c.sek)
	end
	return #bledy == 0, n, bledy
end

return L
