--[[
	LogikaKuzni — czysta logika kuźni (D-214, swiat/kuznia; ModuleScript w Workspace/Kuznia/Moduly). Bez instancji,
	usług, zegara i Random, więc ten sam plik wykonuje bez Studio interpreter tools/walka/luau_mini.py; lustro
	w Pythonie: swiat/kuznia/logika_kuzni.py (te same nazwy w snake_case, ta sama arytmetyka). Podzbiór Luau, który
	rozumie luau_mini: bez ipairs, table.remove, table.sort, string.match i `::`.

	D = require(DaneKuzni). „dane” = tabela pakietu „kuznia” w profilu StanGracza (Sygnaly/DanePakietu):
		{ wersja, skladniki = { [id] = n }, egzemplarze = { { uid, id, rzadkosc, statystyki, kraina, kiedy, zaklecie?,
		  oceny? = { [statystyka] = "F"…"SSS" }, dod? = statystyka dodatkowa } },
		  zalozone = { [slot] = uid }, odkryte = { [id] = true }, wykuc, bezEpika, bezLegendy, nastepny,
		  bilansTokenow = { [kraina] = n } }
	Funkcje zmieniające zwracają NOWĄ tabelę — serwer podmienia swoją po udanym zapisie. Losy podaje serwer:
	losy[1] rzadkość, losy[2] przedmiot z puli, losy[2 + i] ocena i-tej statystyki z D.statystyki, losy[3 + #D.statystyki]
	dodatkowa statystyka (Epic i wyżej), losy[4 + #D.statystyki] jej ocena, gdy przedmiot nie ma jej w bazie,
	losy[6 + 2·#D.statystyki] skok na następny szczebel puli (D-283).

	L.nowe(D) · L.czyste(D, v) · L.lupSkladnikow(D, gatunek, wynik, los) → id, ile | nil, 0
	L.dodajSkladniki(D, dane, wsad) → dane · L.tokenyDostepne(D, atrybuty, dane) → { las, bagno, dzungla }
	L.sprawdzWsad(D, wsad) → ok, powod, razem · L.krainaWykucia(D, kraina | nil, wsad) → kraina | nil
	D-283 (Karol 15.12.2026, bez szczęścia): L.najlepszySkladnik(D, wsad) · L.szanseStale(D, premia?) · L.szansaWyzej(D, razem)
	L.gwarancja(D, dane) · L.szanseZGwarancja(D, szanse, gw) · L.losujRzadkosc(D, szanse, los) · L.pula(D, klasa, slot, kraina)
	D-309 (Karol 20.12.2026, ukryta litość Legendary): L.litosc(D, dane) → punkty · L.szanseZLitoscia(D, szanse, punkty)
	L.drabina(D, pula, grupa) · L.szczebel(D, n, pozycja) · L.celWPuli(D, pula, r, pozycja, razem, poziom)
	L.podglad(D, klasa, slot, kraina, wsad, poziom) · L.rzutStatystyk(D, id, rzadkosc, kraina, losy)
	L.ocena(D, dane, kraina, wsad, premia?) → true, { kraina, skladnik, pozycja, razem, szansaWyzej, koszt, szanse,
	  gwarancja? } | false, powod
	L.plan(D, dane, klasa, kraina, slot, wsad, tokeny, poziom, premia?) → true, ocena + { slot, pula, poziom } | false, powod
	L.wykonaj(D, dane, plan, wsad, losy, kiedy) → dane, egzemplarz, nowy
	L.zaloz(D, dane, klasa, poziom, uid) / L.zdejmij(D, dane, uid | slot) → true, dane | false, powod
	L.mod(D, dane, klasa, kowalSloty, kowalBezTarczy, blok) → wpis Modyfikatory (egzemplarz zastępuje przedmiot kowala
	  w swoim slocie: jego statystyki minus statystyki przedmiotu kowala założonego w tym slocie; + `zaklecie` = id
	  zaklęcia założonej broni-egzemplarza, gdy silnik je zna)
	Enchanter (etap 2): L.planZaklecia(D, dane, uid) → true, { uid, kraina, koszt, poprzednie? } | false, powod
	L.losujZaklecie(D, losy) → { id, rzadkosc } (losy[1] rzadkość ze stałej tabeli, losy[2] zaklęcie z puli)
	L.zaklnij(D, dane, uid, losy) → dane, zaklecie, poprzednie | nil · L.szansaZaklecia(D, rzadkosc) → 0..1
	Oceny statystyk (D-245, 7.12.2026): L.indeksOceny(D, ocena) · L.wartoscOceny(D, id, rzadkosc, kraina, statystyka,
	  ocena, dodatkowa) · L.ocenaZLosu(D, los) · L.ocenaStatystyki(D, e, statystyka) · L.ocenyEgzemplarza(D, e)
	L.rzutStatystyk(…) → { statystyki, oceny, dod? }
	L.kosztRolki(D, egzemplarz, podstawowa?) → Rybki za jedną rolkę (kraina × rzadkość; podstawowa = sama kraina)
	L.planUlepszenia(D, dane, uid, statystyka, cel, podstawowa?) → true, { uid, stat, cel, obecna, kroki, szanse, szansa, kosztRolki,
	  kosztMaks, teraz, potem } | false, powod · L.ulepsz(D, dane, plan, losy) → dane, sukces, przebieg
	Sprzedaż (D-277): L.cenaSprzedazy(D, e) → Rybki · L.potwierdzSprzedaz(D, e) → bool
	L.sprzedaz(D, dane, klasa, uidy, potwierdzam, broniKowala) → { dane, sprzedane, odmowy = { [uid] = powód }, suma }
	L.sprawdzPrzypadki(D, przypadki) → ok, n, zle   (przypadki = moduł DaneKuzniPrzypadki)
]]
if not game:GetService("RunService"):IsStudio() then
	return {}
end

local L = {}
local NIL = "<nil>"

local function liczba(v)
	return type(v) == "number" and v == v and v ~= math.huge and v ~= -math.huge
end

local function calkowita(v, lo, hi)
	if not liczba(v) or math.floor(v) ~= v or v < lo then
		return false
	end
	return hi == nil or v <= hi
end

local function kopia(t)
	if type(t) ~= "table" then
		return t
	end
	local w = {}
	for k, v in t do
		w[k] = kopia(v)
	end
	return w
end
L.kopia = kopia

function L.zaokr4(v)
	return math.floor(v * 10000 + 0.5) / 10000
end

function L.nowe(D)
	-- Karol 18.12 (zadanie: statystyki ×10): skalaStatystyk = skala, w której są liczby egzemplarzy (D.skalaStatystyk)
	-- Karol 20.12 (zadanie: D-309 litość Legendary): bezLegendy = wykucia od ostatniego Legendary albo Unique
	return { wersja = D.wersjaDanych, skladniki = {}, egzemplarze = {}, zalozone = {}, odkryte = {}, wykuc = 0,
		bezEpika = 0, bezLegendy = 0, nastepny = 1, bilansTokenow = {}, skalaStatystyk = D.skalaStatystyk }
end

-- Karol 18.12 (statystyki ×10): ile razy pomnożyć liczby egzemplarzy zapisu v — zapis bez pola skalaStatystyk (sprzed
-- skali) = skala 1; zapis w bieżącej skali = 1 (nic się nie mnoży drugi raz). Lustro: mnoznik_skali w logika_kuzni.py
function L.mnoznikSkali(D, v)
	local s = if type(v) == "table" then v.skalaStatystyk else nil
	if not liczba(s) or s <= 0 then
		s = 1
	end
	return D.skalaStatystyk / s
end

local function skaluj(s, v, mn)
	if mn == 1 or s == "tarcza" then
		return v
	end
	return math.floor(v * mn + 0.5)
end

local function naLiscie(lista, v)
	for i = 1, #lista do
		if lista[i] == v then
			return true
		end
	end
	return false
end

local function czystyEgzemplarz(D, e, mn)
	if type(e) ~= "table" then
		return nil
	end
	local uid, pid, r, k = e.uid, e.id, e.rzadkosc, e.kraina
	if type(uid) ~= "string" or #uid < 1 or #uid > 16 then
		return nil
	end
	-- 6.12.2026: egzemplarz dawnego przedmiotu (zdjętego z gry 5.12) zostaje — dostaje id zamiennika z puli (ta sama
	-- klasa i slot), a rzadkość, wylosowane statystyki, zaklęcie i ulepszenia są jego; bez zamiennika wypada jak dotąd
	if type(pid) == "string" and D.przedmioty[pid] == nil and type(D.zamienniki) == "table" then
		pid = D.zamienniki[pid]
	end
	if type(pid) ~= "string" or D.przedmioty[pid] == nil then
		return nil
	end
	if type(r) ~= "string" or not naLiscie(D.rzadkosci.kolejnosc, r) then
		return nil
	end
	if type(k) ~= "string" or D.krainy[k] == nil then
		return nil
	end
	local st = {}
	if type(e.statystyki) == "table" then
		for i = 1, #D.statystyki do
			local s = D.statystyki[i]
			local v = e.statystyki[s]
			if liczba(v) and math.abs(v) <= 100000 then
				st[s] = skaluj(s, v, mn)
			end
		end
	end
	local w = { uid = uid, id = pid, rzadkosc = r, statystyki = st, kraina = k,
		kiedy = if liczba(e.kiedy) then e.kiedy else 0 }
	local z = e.zaklecie
	if type(z) == "table" and type(z.id) == "string" and type(z.rzadkosc) == "string" then
		w.zaklecie = { id = z.id, rzadkosc = z.rzadkosc }
	end
	-- oceny statystyk (D-245, 7.12.2026): tylko znane oceny statystyk, które egzemplarz ma; dod = statystyka dodatkowa
	if type(e.oceny) == "table" then
		local oc, jest = {}, false
		for i = 1, #D.statystyki do
			local s = D.statystyki[i]
			local o = e.oceny[s]
			if st[s] ~= nil and type(o) == "string" and L.indeksOceny(D, o) ~= nil then
				oc[s] = o
				jest = true
			end
		end
		if jest then
			w.oceny = oc
		end
	end
	if type(e.dod) == "string" and st[e.dod] ~= nil and naLiscie(D.dodatkowa.statystyki, e.dod) then
		w.dod = e.dod
	end
	-- bazy statystyk egzemplarza (Paweł 10.12.2026: statystyki dodatkowe losowane przy wykuciu, nie z przedmiotu)
	if type(e.bazy) == "table" then
		local bz, jest = {}, false
		for i = 1, #D.statystyki do
			local s = D.statystyki[i]
			local v = e.bazy[s]
			if st[s] ~= nil and liczba(v) and v ~= 0 and math.abs(v) <= 100000 then
				bz[s] = skaluj(s, v, mn)
				jest = true
			end
		end
		if jest then
			w.bazy = bz
		end
	end
	-- rozrzut ciosu wykutej broni (D-269)
	if liczba(e.rozrzut) and e.rozrzut >= 0 and e.rozrzut <= 0.5 then
		w.rozrzut = e.rozrzut
	end
	-- dawne ulepszanie mnożnikami (3.12.2026): liczba udanych ulepszeń i łączny mnożnik — tylko poprawne wartości
	local u, m = e.ulepszen, e.mnoznik
	if liczba(u) and u == math.floor(u) and u > 0 and u <= 1000 then
		w.ulepszen = u
	end
	if liczba(m) and m > 1 and m <= 1000000 then
		w.mnoznik = m
	end
	return w
end

function L.czyste(D, v)
	local w = L.nowe(D)
	if type(v) ~= "table" then
		return w
	end
	if type(v.skladniki) == "table" then
		for i = 1, #D.skladniki do
			local id = D.skladniki[i].id
			local n = v.skladniki[id]
			-- D-291 (Karol 16.12.2026, limit 99 sztuk): więcej z dawnego zapisu = przycięte do limitu, nie wyrzucone
			if calkowita(n, 1) then
				w.skladniki[id] = math.min(n, D.skladnikMaks)
			end
		end
	end
	local uidy = {}
	local mn = L.mnoznikSkali(D, v)
	if type(v.egzemplarze) == "table" then
		for i = 1, #v.egzemplarze do
			local c = czystyEgzemplarz(D, v.egzemplarze[i], mn)
			if c ~= nil and uidy[c.uid] == nil and #w.egzemplarze < D.egzemplarzeMaks then
				uidy[c.uid] = c
				table.insert(w.egzemplarze, c)
			end
		end
	end
	if type(v.zalozone) == "table" then
		for i = 1, #D.sloty do
			local slot = D.sloty[i]
			local uid = v.zalozone[slot]
			local e = if type(uid) == "string" then uidy[uid] else nil
			if e ~= nil and D.przedmioty[e.id].slot == slot then
				w.zalozone[slot] = uid
			end
		end
	end
	if type(v.odkryte) == "table" then
		for pid, x in v.odkryte do
			if type(pid) == "string" and D.przedmioty[pid] ~= nil and x == true then
				w.odkryte[pid] = true
			end
		end
	end
	for _, pole in { "wykuc", "bezEpika", "bezLegendy" } do -- Karol 20.12 (zadanie: D-309 litość Legendary): + bezLegendy
		if calkowita(v[pole], 0, 1000000000) then
			w[pole] = v[pole]
		end
	end
	if calkowita(v.nastepny, 1, 1000000000) then
		w.nastepny = v.nastepny
	end
	if type(v.bilansTokenow) == "table" then
		for i = 1, #D.kolejnoscKrain do
			local k = D.kolejnoscKrain[i]
			local n = v.bilansTokenow[k]
			if calkowita(n, -1000000) and n <= 1000000 and n ~= 0 then
				w.bilansTokenow[k] = n
			end
		end
	end
	return w
end

------------------------------------------------------------------ łup i składniki
function L.lupSkladnikow(D, gatunek, wynik, los)
	if wynik ~= "wygrana" or type(gatunek) ~= "string" then
		return nil, 0
	end
	local sid = D.gatunki[gatunek]
	if sid == nil then
		return nil, 0
	end
	local G = D.lup[D.skladnikPoId[sid].ranga]
	-- Paweł 5.12.2026: losowa liczba sztuk z przedziału min–max (równe szanse); bez przedziału — dawny wzór
	if type(G.min) == "number" and type(G.max) == "number" and G.max >= G.min then
		return sid, math.min(G.max, G.min + math.floor(los * (G.max - G.min + 1)))
	end
	local ile = G.sztuk + (if los < G.szansaDrugiej then 1 else 0)
	return sid, ile
end

function L.dodajSkladniki(D, dane, wsad)
	local w = kopia(dane)
	for i = 1, #D.skladniki do
		local id = D.skladniki[i].id
		local n = if type(wsad) == "table" then wsad[id] else nil
		if calkowita(n, 1) then
			w.skladniki[id] = math.min(D.skladnikMaks, (w.skladniki[id] or 0) + n)
		end
	end
	return w
end

function L.tokenyDostepne(D, atrybuty, dane)
	local w = {}
	for i = 1, #D.kolejnoscKrain do
		local k = D.kolejnoscKrain[i]
		local a = if type(atrybuty) == "table" then atrybuty[k] else nil
		a = if liczba(a) then math.floor(a) else 0
		w[k] = math.max(0, a + (dane.bilansTokenow[k] or 0))
	end
	return w
end

------------------------------------------------------------------ wsad i szczęście
function L.sprawdzWsad(D, wsad)
	local G = D.granice
	if type(wsad) ~= "table" then
		return false, "zly_wsad", 0
	end
	local kluczy, razem = 0, 0
	for k, n in wsad do
		kluczy += 1
		if kluczy > 32 then
			return false, "zly_wsad", 0
		end
		if type(k) ~= "string" or D.skladnikPoId[k] == nil then
			return false, "nieznany_skladnik", 0
		end
		if type(n) ~= "number" or n ~= n or math.floor(n) ~= n or n < 1 then
			return false, "zla_liczba", 0
		end
		if n > G.stos then
			return false, "za_duzy_stos", 0
		end
		razem += n
	end
	if razem < G.min then
		return false, "za_malo", razem
	end
	if razem > G.max then
		return false, "za_duzo", razem
	end
	if kluczy > G.sloty then
		return false, "za_duzo_slotow", razem
	end
	return true, "ok", razem
end

-- D-283 (Karol 15.12.2026): składniki nie dają szczęścia. Najlepszy składnik wsadu (dalsza kraina, potem dalsza
-- pozycja w krainie: zwykłe potwory po kolei stref, rzadki, Strażnik) wskazuje KRAINĘ wykucia i SZCZEBEL w puli
-- tej krainy; więcej sztuk we wsadzie (także słabszych) daje szansę na następny szczebel. Szanse rzadkości stałe
-- (D.szanse.stale), podnosi je premia z drzewka gracza i — od D-323 (Paweł 22.12.2026) — rzadkie składniki i składniki
-- Strażnika z krainy wykucia (L.premiaSkladnikow; tylko Legendary). Lustro najlepszy_skladnik … podglad z logika_kuzni.py.
function L.najlepszySkladnik(D, wsad)
	local best = nil
	for i = 1, #D.skladniki do
		local S = D.skladniki[i]
		local n = if type(wsad) == "table" then wsad[S.id] else nil
		if liczba(n) and n >= 1 then
			if best == nil or D.krainy[S.kraina].nr > D.krainy[best.kraina].nr
				or (S.kraina == best.kraina and S.pozycja > best.pozycja) then
				best = S
			end
		end
	end
	return best
end

-- kraina wykucia = kraina najlepszego składnika (token i koszt tej krainy); podana kraina musi się z nią zgadzać
function L.krainaWykucia(D, kraina, wsad)
	if kraina ~= nil and (type(kraina) ~= "string" or D.krainy[kraina] == nil) then
		return nil
	end
	local S = L.najlepszySkladnik(D, wsad)
	if S == nil then
		return nil
	end
	if kraina ~= nil and kraina ~= S.kraina then
		return nil
	end
	return S.kraina
end

-- stałe szanse (procenty) + premia z drzewka { [rzadkość] = punkty procentowe } (najwyżej D.szanse.drzewko.maks
-- na rzadkość), zabrana z pierwszej rzadkości (Common)
function L.szanseStale(D, premia)
	local T = D.szanse.stale
	local K = D.rzadkosci.kolejnosc
	local w = {}
	for i = 1, #K do
		w[K[i]] = T[K[i]] or 0
	end
	if type(premia) == "table" then
		local maks = D.szanse.drzewko.maks
		local dodane = 0
		for i = 2, #K do
			local p = premia[K[i]]
			if liczba(p) and p > 0 then
				p = math.min(p, maks)
				w[K[i]] = w[K[i]] + p
				dodane = dodane + p
			end
		end
		w[K[1]] = math.max(0, w[K[1]] - dodane)
	end
	local suma = 0
	for i = 1, #K do
		suma = suma + w[K[i]]
	end
	local out = {}
	for i = 1, #K do
		out[K[i]] = w[K[i]] * 100 / suma
	end
	return out
end

-- D-323 (Paweł 22.12.2026): punkty procentowe Legendary za lepsze składniki — D.szanse.skladniki.naSztuke[ranga] za
-- sztukę, tylko składniki z krainy wykucia, razem najwyżej maks. Lustro: premia_skladnikow
function L.premiaSkladnikow(D, kraina, wsad)
	local P = D.szanse.skladniki
	if P == nil or type(wsad) ~= "table" then
		return 0
	end
	local suma = 0
	for i = 1, #D.skladniki do
		local S = D.skladniki[i]
		local n = wsad[S.id]
		if S.kraina == kraina and liczba(n) and n >= 1 then
			suma = suma + n * (P.naSztuke[S.ranga] or 0)
		end
	end
	return math.min(suma, P.maks)
end

-- Paweł 23.12.2026: punkty procentowe za każdą sztukę wsadu ponad D.szanse.ilosc.od { [rzadkość] = punkty } albo nil.
-- Lustro: premia_ilosci
function L.premiaIlosci(D, wsad)
	local P = D.szanse.ilosc
	if P == nil or type(wsad) ~= "table" then
		return nil
	end
	local razem = 0
	for i = 1, #D.skladniki do
		local n = wsad[D.skladniki[i].id]
		if liczba(n) and n >= 1 then
			razem = razem + n
		end
	end
	local ponad = razem - P.od
	if ponad <= 0 then
		return nil
	end
	local w = {}
	for r, v in pairs(P.naSztuke) do
		w[r] = ponad * v
	end
	return w
end

-- premia z drzewka + premia za liczbę i rangę składników { [rzadkość] = punkty } albo nil, gdy wszystkich brak.
-- Lustro: premia_razem
function L.premiaRazem(D, premia, kraina, wsad)
	local pkt = L.premiaSkladnikow(D, kraina, wsad)
	local il = L.premiaIlosci(D, wsad)
	if pkt <= 0 and il == nil then
		return premia
	end
	local w = if type(premia) == "table" then kopia(premia) else {}
	local function dodaj(r, ile)
		local p = w[r]
		w[r] = (if liczba(p) and p > 0 then p else 0) + ile
	end
	if pkt > 0 then
		dodaj(D.szanse.skladniki.rzadkosc, pkt)
	end
	local K = D.rzadkosci.kolejnosc
	for i = 1, #K do
		if il ~= nil and il[K[i]] ~= nil then
			dodaj(K[i], il[K[i]])
		end
	end
	return w
end

-- ile punktów Legendary daje sam wsad (ranga + liczba składników) — napis „LEGENDARY +x%!” w oknie. Lustro: premia_legendary
function L.premiaLegendary(D, kraina, wsad)
	local il = L.premiaIlosci(D, wsad)
	return L.premiaSkladnikow(D, kraina, wsad) + (if il ~= nil then il[D.szanse.skladniki.rzadkosc] or 0 else 0)
end

-- szansa (procent) na następny szczebel puli: za każdą sztukę ponad odSztuk + naSztuke, najwyżej maks
function L.szansaWyzej(D, razem)
	local W = D.drabina.wyzej
	return math.max(0, math.min(W.maks, (razem - W.odSztuk) * W.naSztuke))
end

function L.ranga(D, r)
	local lista = D.rzadkosci.kolejnosc
	for i = 1, #lista do
		if lista[i] == r then
			return i
		end
	end
	return 0
end

function L.gwarancja(D, dane)
	local O = D.ochrona
	if dane.wykuc == 0 and O.pierwszeWykucie ~= nil then
		return O.pierwszeWykucie
	end
	if dane.bezEpika >= O.bezEpikaMaks then
		return O.gwarancjaPoLimicie
	end
	return nil
end

function L.szanseZGwarancja(D, s, gw)
	local w = kopia(s)
	if gw == nil then
		return w
	end
	local przed = 0
	local lista = D.rzadkosci.kolejnosc
	for i = 1, #lista do
		local r = lista[i]
		if r == gw then
			w[r] = s[r] + przed
			break
		end
		przed = przed + s[r]
		w[r] = 0
	end
	return w
end

-- Karol 20.12 (zadanie: D-309 litość Legendary): UKRYTA litość — tylko rzut serwera (L.plan), okno pokazuje bazę.
-- Punkty litości najbliższego wykucia: wykucie nr i = bezLegendy + 1 od ostatniego Legendary albo Unique;
-- max(0, i − od) × naWykucie. Brak litości w danych albo licznika w zapisie = 0. Lustro: litosc w logika_kuzni.py
function L.litosc(D, dane)
	local Li = D.ochrona.litosc
	if Li == nil or type(dane) ~= "table" then
		return 0
	end
	local n = dane.bezLegendy
	if not liczba(n) then
		n = 0
	end
	return math.max(0, n + 1 - Li.od) * Li.naWykucie
end

-- szanse + punkty litości dla rzadkości litości, zabrane po kolei z listy zabiera (Common, potem Rare, Epic); gdy niższe
-- rzadkości się skończą, litość rośnie tylko o to, co zabrano. Lustro: szanse_z_litoscia
function L.szanseZLitoscia(D, s, punkty)
	local w = kopia(s)
	local Li = D.ochrona.litosc
	if Li == nil or not liczba(punkty) or punkty <= 0 then
		return w
	end
	local zostalo = punkty
	for i = 1, #Li.zabiera do
		local r = Li.zabiera[i]
		local z = math.min(w[r] or 0, zostalo)
		w[r] = (w[r] or 0) - z
		zostalo = zostalo - z
	end
	w[Li.rzadkosc] = w[Li.rzadkosc] + (punkty - zostalo)
	return w
end

function L.losujRzadkosc(D, szanse, los)
	local x = los * 100
	local acc = 0
	local ostatnia = nil
	local lista = D.rzadkosci.kolejnosc
	for i = 1, #lista do
		local r = lista[i]
		local p = szanse[r] or 0
		if p > 0 then
			ostatnia = r
			acc = acc + p
			if x < acc then
				return r
			end
		end
	end
	return ostatnia or lista[1]
end

function L.pula(D, klasa, slot, kraina)
	local K = D.pule[klasa]
	local S = K and K[slot]
	local P = S and S[kraina]
	return if P then kopia(P) else {}
end

local STOPIEN_KOLEJ = { zwykly = 1, rzadki = 2, epicki = 3, legendary = 4, unique = 5 } -- D-285: + rzadki (Rare)

-- szczeble puli p dla grupy stopni (D-283; nil = wszystkie): przedmioty od najsłabszego (poziom, stopień, kolejność
-- w puli); ten sam poziom i stopień = jeden szczebel (wybór losowy). Sortowanie przez wstawianie (luau_mini bez table.sort).
function L.drabina(D, p, grupa)
	local lista = {}
	for i = 1, #p do
		local P = D.przedmioty[p[i]]
		if grupa == nil or naLiscie(grupa, P.stopien) then
			local x = { poziom = P.poziom, stopien = STOPIEN_KOLEJ[P.stopien] or 9, i = i, id = p[i] }
			local j = #lista
			while j >= 1 and (lista[j].poziom > x.poziom or (lista[j].poziom == x.poziom
				and (lista[j].stopien > x.stopien or (lista[j].stopien == x.stopien and lista[j].i > x.i)))) do
				lista[j + 1] = lista[j]
				j -= 1
			end
			lista[j + 1] = x
		end
	end
	local w, ost = {}, nil
	for i = 1, #lista do
		local x = lista[i]
		if ost ~= nil and ost.poziom == x.poziom and ost.stopien == x.stopien then
			table.insert(w[#w], x.id)
		else
			table.insert(w, { x.id })
			ost = x
		end
	end
	return w
end

-- pozycja składnika (1 … D.pozycji) → szczebel 1 … n: równo po drabinie, w dół (najwyższy tylko ze Strażnika albo skoku)
function L.szczebel(D, n, pozycja)
	local P = D.pozycji
	if n <= 1 or P <= 1 then
		return 1
	end
	return math.min(n, 1 + math.floor((pozycja - 1) * (n - 1) / (P - 1)))
end

local function celZDrabiny(D, dr, dozw, pozycja, razem)
	local s = L.szczebel(D, #dr, pozycja)
	local w = { drabina = dr, szczebel = math.min(s, dozw), szansaWyzej = 0 }
	if s + 1 <= dozw then
		w.nastepny = s + 1
		w.szansaWyzej = L.szansaWyzej(D, razem)
	end
	return w
end

-- gdzie w puli p celuje wsad przy rzadkości r (D-230: stopnie wg rzadkości; D-283: szczebel ze składnika, poziom
-- gracza jako górna granica) → { drabina, szczebel, nastepny?, szansaWyzej }; lustro cel_w_puli
function L.celWPuli(D, p, r, pozycja, razem, poziom)
	local lim = D.drabina.limitPoziomu and not (r == "unique" and D.drabina.uniqueBezLimitu)
	local pierwsza = nil
	local grupy = D.stopnieRzadkosci[r] or {}
	for g = 1, #grupy do
		local dr = L.drabina(D, p, grupy[g])
		if #dr > 0 then
			if pierwsza == nil then
				pierwsza = dr
			end
			local dozw = #dr
			if lim then
				dozw = 0
				for i = 1, #dr do
					if D.przedmioty[dr[i][1]].poziom <= poziom then
						dozw += 1
					end
				end
			end
			if dozw > 0 then
				return celZDrabiny(D, dr, dozw, pozycja, razem)
			end
		end
	end
	if pierwsza == nil then
		pierwsza = L.drabina(D, p, nil)
	end
	return celZDrabiny(D, pierwsza, 1, pozycja, razem)
end

-- okno (D-283): co wskazuje wsad przy rzucie Common → { kraina, skladnik, pozycja, przedmiot, ile, szczebel,
-- szczebli, szansaWyzej, nastepny? } | nil
function L.podglad(D, klasa, slot, kraina, wsad, poziom)
	local ok, _powod, razem = L.sprawdzWsad(D, wsad)
	if not ok then
		return nil
	end
	local k = L.krainaWykucia(D, kraina, wsad)
	local p = if k ~= nil then L.pula(D, klasa, slot, k) else {}
	if #p == 0 then
		return nil
	end
	local S = L.najlepszySkladnik(D, wsad)
	local c = L.celWPuli(D, p, D.rzadkosci.kolejnosc[1], S.pozycja, razem, poziom)
	local sz = c.drabina[c.szczebel]
	local w = { kraina = k, skladnik = S.id, pozycja = S.pozycja, przedmiot = sz[1], ile = #sz, szczebel = c.szczebel,
		szczebli = #c.drabina, szansaWyzej = c.szansaWyzej }
	if c.nastepny ~= nil then
		w.nastepny = c.drabina[c.nastepny][1]
	end
	return w
end

------------------------------------------------------------------ oceny statystyk (D-245, Paweł 7.12.2026)
-- Każda statystyka egzemplarza ma ocenę z D.oceny.kolejnosc (F, D, C, B, A, S, SS, SSS). Wartość statystyki wynika
-- z oceny: baza przedmiotu × mnożnik rzadkości × mnożnik oceny. Przy wykuciu ocenę losuje serwer (wagi wagiWykucia),
-- u kowala gracz podnosi ją na kole (L.planUlepszenia, L.ulepsz).
function L.indeksOceny(D, o)
	local K = D.oceny.kolejnosc
	for i = 1, #K do
		if K[i] == o then
			return i
		end
	end
	return nil
end

-- wartość statystyki `s` przy ocenie `o` (tarcza w setnych, reszta całkowita); `dod` = to statystyka dodatkowa
-- egzemplarza (Epic i wyżej) — dochodzi jej wartość z krainy × mnożnik oceny
-- baza statystyki: egzemplarz z losowymi statystykami ma własne bazy (e.bazy), dawne — bazę przedmiotu
local function bazaStat(D, pid, s, bazy)
	if bazy ~= nil then
		return bazy[s]
	end
	return D.przedmioty[pid].baza[s]
end
L.bazaStat = bazaStat

function L.wartoscOceny(D, pid, r, kraina, s, o, dod, bazy)
	local R = D.rzadkosci[r]
	local G = D.oceny.mnoznik[o]
	local naj = D.rzut.najmniej
	local v = 0
	local b = bazaStat(D, pid, s, bazy)
	if b ~= nil and b ~= 0 then
		if s == "tarcza" then
			local pp = b * 100
			v = math.max(naj, math.floor(pp * R.mnoznik * G + 0.5)) / 100
		else
			v = math.max(naj, math.floor(b * R.mnoznik * G + 0.5))
		end
	end
	if dod then
		v = v + math.max(naj, math.floor(D.dodatkowa.wartosc[kraina] * R.mnoznikDodatkowej * G + 0.5))
	end
	return v
end

-- los 0..1 → ocena przy wykuciu (wagi D.oceny.wagiWykucia, od najniższej)
function L.ocenaZLosu(D, los)
	local K = D.oceny.kolejnosc
	local W = D.oceny.wagiWykucia
	local suma = 0
	for i = 1, #K do
		suma = suma + W[K[i]]
	end
	local x = los * suma
	local dotad = 0
	for i = 1, #K do
		dotad = dotad + W[K[i]]
		if x < dotad then
			return K[i]
		end
	end
	return K[#K]
end

-- czy `s` jest statystyką dodatkową egzemplarza: zapisana przy wykuciu (e.dod); u egzemplarzy sprzed ocen — ta,
-- której przedmiot nie ma w bazie
local function jestDodatkowa(D, e, s)
	if e.dod ~= nil then
		return e.dod == s
	end
	local b = bazaStat(D, e.id, s, e.bazy)
	return b == nil or b == 0
end

-- ocena statystyki: zapisana (e.oceny) albo — u egzemplarzy sprzed ocen — najwyższa, której wartość nie przekracza
-- wartości egzemplarza (co najmniej najniższa); dzięki temu każdy stopień wyżej daje takiemu egzemplarzowi więcej
function L.ocenaStatystyki(D, e, s)
	local o = if e.oceny ~= nil then e.oceny[s] else nil
	if o ~= nil then
		return o
	end
	local K = D.oceny.kolejnosc
	local v = e.statystyki[s]
	local dod = jestDodatkowa(D, e, s)
	local w = K[1]
	for i = 2, #K do
		if L.wartoscOceny(D, e.id, e.rzadkosc, e.kraina, s, K[i], dod, e.bazy) <= v then
			w = K[i]
		end
	end
	return w
end

function L.ocenyEgzemplarza(D, e)
	local w = {}
	for i = 1, #D.statystyki do
		local s = D.statystyki[i]
		if e.statystyki[s] ~= nil then
			w[s] = L.ocenaStatystyki(D, e, s)
		end
	end
	return w
end

-- statystyki nowego egzemplarza: każda statystyka z bazy przedmiotu dostaje ocenę z losu (losy[2 + i]) i wartość
-- z oceny; od Epic dochodzi statystyka dodatkowa (losy[3 + n]) — gdy przedmiot nie ma jej w bazie, jej ocenę daje
-- losy[4 + n], inaczej dzieli ocenę ze statystyką z bazy. → { statystyki, oceny, dod? }
function L.rzutStatystyk(D, pid, r, kraina, losy)
	local P = D.przedmioty[pid]
	local R = D.rzadkosci[r]
	local w, oc = {}, {}
	local n = #D.statystyki
	local lista = D.dodatkowa.statystyki
	local dod = nil
	if R.dodatkowe > 0 then
		dod = lista[math.min(#lista, math.floor(losy[3 + n] * #lista) + 1)]
	end
	-- Paweł 10.12.2026: statystyki dodatkowe (STR, CON, INT, DEX, LUCK) nie są przypisane do przedmiotu — przedmiot
	-- daje tyle samo statystyk dodatkowych co jego wzór i o tych samych bazach, ale KTÓRE to są, losuje się przy wykuciu
	-- (losy[4 + n + j], bez powtórzeń). Główna statystyka slotu (obrażenia, pancerz, tarcza) zostaje.
	local bazy = nil
	if D.oceny.losoweStatystyki then
		bazy = {}
		local wartosci = {}
		for i = 1, n do
			local s = D.statystyki[i]
			local b = P.baza[s]
			if b ~= nil and b ~= 0 then
				if naLiscie(lista, s) then
					table.insert(wartosci, b)
				else
					bazy[s] = b
				end
			end
		end
		-- bez powtórzeń, także ze statystyką dodatkową (Paweł 10.12.2026: „żeby […] nie mógł się powtarzać”)
		local wolne = {}
		for i = 1, #lista do
			if lista[i] ~= dod then
				wolne[#wolne + 1] = lista[i]
			end
		end
		for j = 1, #wartosci do
			if #wolne == 0 then
				bazy[dod] = (bazy[dod] or 0) + wartosci[j] -- wzór z kompletem statystyk: nadmiar idzie do dodatkowej
			else
				local k = math.min(#wolne, math.floor((losy[4 + n + j] or 0) * #wolne) + 1) -- brak losu = 0
				bazy[wolne[k]] = wartosci[j]
				local reszta = {}
				for i = 1, #wolne do
					if i ~= k then
						reszta[#reszta + 1] = wolne[i]
					end
				end
				wolne = reszta
			end
		end
	end
	-- D-269: każda wykuta broń losuje własny rozrzut ciosu (losy[5 + 2n]; średni cios ten sam, przedział węższy albo
	-- szerszy) — silnik walki dostaje go jako bron.rozrzut
	local rozrzut = nil
	local RB = D.oceny.rozrzutBroni
	if RB ~= nil and P.slot == "Weapon" then
		rozrzut = math.floor((RB.min + (RB.max - RB.min) * (losy[5 + 2 * n] or 0)) * 100 + 0.5) / 100
	end
	for i = 1, n do
		local s = D.statystyki[i]
		local b = bazaStat(D, pid, s, bazy)
		local ma = b ~= nil and b ~= 0
		if ma or s == dod then
			local o = L.ocenaZLosu(D, (if ma then losy[2 + i] else losy[4 + n]) or 0)
			oc[s] = o
			w[s] = L.wartoscOceny(D, pid, r, kraina, s, o, s == dod, bazy)
		end
	end
	return { statystyki = w, oceny = oc, dod = dod, bazy = bazy, rozrzut = rozrzut }
end

function L.ocena(D, dane, kraina, wsad, premia)
	local ok, powod, razem = L.sprawdzWsad(D, wsad)
	if not ok then
		return false, powod
	end
	local k = L.krainaWykucia(D, kraina, wsad)
	if k == nil then
		return false, "zla_kraina"
	end
	local S = L.najlepszySkladnik(D, wsad)
	local gw = L.gwarancja(D, dane)
	local w = { kraina = k, skladnik = S.id, pozycja = S.pozycja, razem = razem, szansaWyzej = L.szansaWyzej(D, razem),
		koszt = D.koszty.wykucie[k], premiaSkladnikow = L.premiaSkladnikow(D, k, wsad), premiaLegendary = L.premiaLegendary(D, k, wsad),
		szanse = L.szanseZGwarancja(D, L.szanseStale(D, L.premiaRazem(D, premia, k, wsad)), gw) }
	if gw ~= nil then
		w.gwarancja = gw
	end
	return true, w
end

function L.plan(D, dane, klasa, kraina, slot, wsad, tokeny, poziom, premia)
	if type(klasa) ~= "string" or D.pule[klasa] == nil then
		return false, "zla_klasa"
	end
	local ok, o = L.ocena(D, dane, kraina, wsad, premia)
	if not ok then
		return false, o
	end
	if type(slot) ~= "string" or not naLiscie(D.sloty, slot) then
		return false, "zly_slot"
	end
	for i = 1, #D.skladniki do
		local id = D.skladniki[i].id
		local n = wsad[id]
		if n ~= nil and n > (dane.skladniki[id] or 0) then
			return false, "brak_skladnikow"
		end
	end
	local k = o.kraina
	if (tokeny[k] or 0) < D.granice.tokenNaWykucie then
		return false, "brak_tokenu"
	end
	local p = L.pula(D, klasa, slot, k)
	if #p == 0 then
		return false, "pusta_pula"
	end
	if #dane.egzemplarze >= D.egzemplarzeMaks then
		return false, "pelno"
	end
	o.slot = slot
	o.pula = p
	o.poziom = if liczba(poziom) then poziom else 1
	-- Karol 20.12 (zadanie: D-309 litość Legendary): rzut idzie z ukrytą litością (ocena — okno — zostaje przy bazie);
	-- gwarancja ochrony nakłada się po litości
	local lit = L.litosc(D, dane)
	if lit > 0 then
		o.szanse = L.szanseZGwarancja(D, L.szanseZLitoscia(D, L.szanseStale(D, L.premiaRazem(D, premia, k, wsad)), lit), o.gwarancja)
	end
	return true, o
end

function L.wykonaj(D, dane, pl, wsad, losy, kiedy)
	local w = kopia(dane)
	for i = 1, #D.skladniki do
		local id = D.skladniki[i].id
		local n = wsad[id]
		if n ~= nil then
			local zost = (w.skladniki[id] or 0) - n
			w.skladniki[id] = if zost > 0 then zost else nil
		end
	end
	local k = pl.kraina
	local b = (w.bilansTokenow[k] or 0) - D.granice.tokenNaWykucie
	w.bilansTokenow[k] = if b ~= 0 then b else nil
	local r = L.losujRzadkosc(D, pl.szanse, losy[1])
	-- D-283: szczebel ze składnika, skok na następny szczebel (losy[6 + 2n]; brak losu = bez skoku), przedmiot z szczebla
	local c = L.celWPuli(D, pl.pula, r, pl.pozycja, pl.razem, pl.poziom)
	local s = c.szczebel
	local xs = losy[6 + 2 * #D.statystyki]
	if c.nastepny ~= nil and xs ~= nil and xs * 100 < c.szansaWyzej then
		s = c.nastepny
	end
	local p = c.drabina[s]
	local pid = p[math.min(#p, math.floor(losy[2] * #p) + 1)]
	local rz = L.rzutStatystyk(D, pid, r, k, losy)
	local e = { uid = string.format("K%d", w.nastepny), id = pid, rzadkosc = r,
		statystyki = rz.statystyki, oceny = rz.oceny, dod = rz.dod, bazy = rz.bazy, rozrzut = rz.rozrzut, kraina = k,
		kiedy = kiedy }
	w.nastepny += 1
	table.insert(w.egzemplarze, e)
	local nowy = w.odkryte[pid] ~= true
	w.odkryte[pid] = true
	w.wykuc += 1
	if L.ranga(D, r) >= L.ranga(D, D.ochrona.gwarancjaPoLimicie) then
		w.bezEpika = 0
	else
		w.bezEpika += 1
	end
	-- Karol 20.12 (zadanie: D-309 litość Legendary): licznik litości zeruje Legendary albo Unique
	local Li = D.ochrona.litosc
	if Li ~= nil then
		if L.ranga(D, r) >= L.ranga(D, Li.rzadkosc) then
			w.bezLegendy = 0
		else
			w.bezLegendy = (w.bezLegendy or 0) + 1
		end
	end
	return w, e, nowy
end

------------------------------------------------------------------ zakładanie i walka
function L.egzemplarz(dane, uid)
	for i = 1, #dane.egzemplarze do
		local e = dane.egzemplarze[i]
		if e.uid == uid then
			return e
		end
	end
	return nil
end

function L.zaloz(D, dane, klasa, poziom, uid)
	if type(uid) ~= "string" then
		return false, "nie_masz"
	end
	local e = L.egzemplarz(dane, uid)
	if e == nil then
		return false, "nie_masz"
	end
	local P = D.przedmioty[e.id]
	if P.klasa ~= klasa then
		return false, "zla_klasa"
	end
	-- Paweł 8.12 (pytanie 189, pkt 8; D-255): bez wymogu poziomu — każdy przedmiot swojej klasy da się założyć
	local w = kopia(dane)
	w.zalozone[P.slot] = uid
	return true, w
end

function L.zdejmij(D, dane, cel)
	local w = kopia(dane)
	local bylo = false
	for i = 1, #D.sloty do
		local slot = D.sloty[i]
		local uid = w.zalozone[slot]
		if uid ~= nil and (uid == cel or slot == cel) then
			w.zalozone[slot] = nil
			bylo = true
		end
	end
	if not bylo then
		return false, "nie_zalozony"
	end
	return true, w
end

local BOJOWE = { bron = true, pancerz = true }

function L.mod(D, dane, klasa, kowalSloty, kowalBezTarczy, blok)
	local suma = {}
	for i = 1, #D.sloty do
		local slot = D.sloty[i]
		local uid = dane.zalozone[slot]
		local e = if uid ~= nil then L.egzemplarz(dane, uid) else nil
		local P = if e ~= nil then D.przedmioty[e.id] else nil
		if P ~= nil and P.klasa == klasa and P.slot == slot then
			local ks = kowalSloty[slot] or {}
			for j = 1, #D.statystyki do
				local s = D.statystyki[j]
				local v = e.statystyki[s]
				if v ~= nil then
					suma[s] = (suma[s] or 0) + v
				end
				v = ks[s]
				if v ~= nil then
					suma[s] = (suma[s] or 0) - v
				end
			end
			if slot == "OffHand" and kowalBezTarczy then
				suma.tarcza = (suma.tarcza or 0) + blok
			end
		end
	end
	local w, st, jest = {}, {}, false
	for j = 1, #D.statystyki do
		local s = D.statystyki[j]
		local v = suma[s] or 0
		if s == "tarcza" then
			v = L.zaokr4(v)
			if v ~= 0 then
				w[s] = v
			end
		elseif BOJOWE[s] then
			if v ~= 0 then
				w[s] = v
			end
		elseif v ~= 0 then
			st[s] = v
			jest = true
		end
	end
	if jest then
		w.statystyki = st
	end
	-- zaklęcie założonej broni-egzemplarza (enchanter, etap 2) → pole `zaklecie` wpisu (silnik: bron.zaklecie)
	local E = D.enchanter
	for i = 1, #E.sloty do
		local slot = E.sloty[i]
		local uid = dane.zalozone[slot]
		local e = if uid ~= nil then L.egzemplarz(dane, uid) else nil
		local P = if e ~= nil then D.przedmioty[e.id] else nil
		local z = if e ~= nil then e.zaklecie else nil
		if w.zaklecie == nil and P ~= nil and P.klasa == klasa and P.slot == slot and z ~= nil
			and naLiscie(E.pula, z.id) then
			w.zaklecie = z.id
		end
	end
	-- D-269 (Paweł 10.12.2026): ocena obrażeń założonej broni mnoży cały cios (mnoznik_broni), a broń ma własny
	-- rozrzut ciosu (rozrzut_broni) — stan gracza przekłada je na bron.obrazenia i bron.rozrzut silnika walki
	local uidB = dane.zalozone.Weapon
	local eB = if uidB ~= nil then L.egzemplarz(dane, uidB) else nil
	local PB = if eB ~= nil then D.przedmioty[eB.id] else nil
	if PB ~= nil and PB.klasa == klasa and PB.slot == "Weapon" then
		local MC = D.oceny.mnoznikCiosu
		if MC ~= nil and eB.statystyki.bron ~= nil then
			local m = MC[L.ocenaStatystyki(D, eB, "bron")]
			if m ~= nil and m ~= 1 then
				w.mnoznik_broni = m
			end
		end
		if eB.rozrzut ~= nil then
			w.rozrzut_broni = eB.rozrzut
		end
	end
	return w
end

------------------------------------------------------------------ enchanter (etap 2)
function L.planZaklecia(D, dane, uid)
	if type(uid) ~= "string" then
		return false, "nie_masz"
	end
	local e = L.egzemplarz(dane, uid)
	if e == nil then
		return false, "nie_masz"
	end
	if not naLiscie(D.enchanter.sloty, D.przedmioty[e.id].slot) then
		return false, "tylko_bron"
	end
	local w = { uid = uid, kraina = e.kraina, koszt = D.koszty.zaklecie[e.kraina] }
	if e.zaklecie ~= nil then
		w.poprzednie = kopia(e.zaklecie)
	end
	return true, w
end

function L.losujZaklecie(D, losy)
	local E = D.enchanter
	local r = L.losujRzadkosc(D, E.szanse, losy[1])
	local p = E.pula
	return { id = p[math.min(#p, math.floor(losy[2] * #p) + 1)], rzadkosc = r }
end

function L.zaklnij(D, dane, uid, losy)
	local w = kopia(dane)
	local z = L.losujZaklecie(D, losy)
	for i = 1, #w.egzemplarze do
		local e = w.egzemplarze[i]
		if e.uid == uid then
			local poprzednie = e.zaklecie
			e.zaklecie = { id = z.id, rzadkosc = z.rzadkosc }
			return w, z, poprzednie
		end
	end
	return w, nil, nil
end

function L.szansaZaklecia(D, r)
	return if type(r) == "string" then (D.enchanter.szansaZadzialania[r] or 0) else 0
end

------------------------------------------------------------------ ulepszanie ocen na kole (D-245, Paweł 7.12.2026)
-- Gracz wybiera egzemplarz, statystykę i ocenę docelową (wyższą od obecnej). Losowanie idzie od oceny startowej
-- (D.oceny.start: „F” albo „obecna”) po jednym stopniu: każda rolka ma szansę D.oceny.szansaAwansu[ocena] i kosztuje
-- L.kosztRolki Rybek. Pierwsze pudło kończy próbę — przedmiot zostaje taki, jaki był (nic nie przepada poza
-- Rybkami). Komplet trafień daje ocenę docelową. Gracz musi mieć Rybki na wszystkie rolki (kosztMaks); płaci za te,
-- które się odbyły.
-- Karol 1.01.2027 (uwagi z gry): „Im większe rarity w upgraderze tym droższe powinno być” — cena krainy ×
-- D.oceny.mnoznikRolki[rzadkość]. podstawowa = true (poradnik: Rybki są odliczone na próby) → sama cena krainy.
function L.kosztRolki(D, e, podstawowa)
	local G = D.oceny
	return G.kosztRolki[e.kraina] * (if podstawowa == true then 1 else G.mnoznikRolki[e.rzadkosc])
end

function L.planUlepszenia(D, dane, uid, stat, cel, podstawowa)
	local G = D.oceny
	if type(uid) ~= "string" then
		return false, "nie_masz"
	end
	local e = L.egzemplarz(dane, uid)
	if e == nil then
		return false, "nie_masz"
	end
	if type(stat) ~= "string" or e.statystyki[stat] == nil then
		return false, "zla_statystyka"
	end
	local ic = if type(cel) == "string" then L.indeksOceny(D, cel) else nil
	if ic == nil then
		return false, "zla_ocena"
	end
	local obecna = L.ocenaStatystyki(D, e, stat)
	local io = L.indeksOceny(D, obecna)
	if io >= #G.kolejnosc then
		return false, "ocena_maks"
	end
	if ic <= io then
		return false, "ocena_nie_wyzsza"
	end
	local i0 = if G.start == "obecna" then io else L.indeksOceny(D, G.start)
	local kroki, szanse = {}, {}
	local laczna = 1
	for i = i0, ic - 1 do
		local o = G.kolejnosc[i]
		kroki[#kroki + 1] = o
		szanse[#szanse + 1] = G.szansaAwansu[o]
		laczna = laczna * G.szansaAwansu[o]
	end
	local rolka = L.kosztRolki(D, e, podstawowa)
	local teraz = e.statystyki[stat]
	local potem = L.wartoscOceny(D, e.id, e.rzadkosc, e.kraina, stat, cel, jestDodatkowa(D, e, stat), e.bazy)
	if potem < teraz then
		potem = teraz
	end
	return true, { uid = uid, stat = stat, cel = cel, obecna = obecna, kroki = kroki, szanse = szanse,
		szansa = L.zaokr4(laczna), kosztRolki = rolka, kosztMaks = rolka * #kroki, teraz = teraz, potem = potem }
end

-- wynik: rolka i trafiona, gdy losy[i] < szanse[i]; pierwsze pudło kończy próbę bez zmian w egzemplarzu.
-- Komplet trafień: ocena statystyki = cel, wartość z oceny (nigdy niższa niż dotąd), ulepszeń + 1; przy okazji
-- utrwalają się oceny pozostałych statystyk (egzemplarze sprzed ocen).
-- → nowe dane, sukces, przebieg = { { z, na, szansa, los, trafiona } } (tyle wpisów, ile rolek się odbyło)
function L.ulepsz(D, dane, pl, losy)
	local w = kopia(dane)
	local K = D.oceny.kolejnosc
	local przebieg = {}
	local sukces = true
	local i = 1
	while sukces and i <= #pl.kroki do
		local traf = losy[i] < pl.szanse[i]
		przebieg[i] = { z = pl.kroki[i], na = K[L.indeksOceny(D, pl.kroki[i]) + 1], szansa = pl.szanse[i],
			los = losy[i], trafiona = traf }
		if not traf then
			sukces = false
		end
		i += 1
	end
	if not sukces then
		return w, false, przebieg
	end
	for j = 1, #w.egzemplarze do
		local e = w.egzemplarze[j]
		if e.uid == pl.uid then
			local oc = L.ocenyEgzemplarza(D, e)
			oc[pl.stat] = pl.cel
			e.oceny = oc
			local st = {}
			for s, v in e.statystyki do
				st[s] = v
			end
			st[pl.stat] = pl.potem
			e.statystyki = st
			e.ulepszen = (e.ulepszen or 0) + 1
			return w, true, przebieg
		end
	end
	return w, false, przebieg
end

------------------------------------------------------------------ sprzedaż (D-277, Paweł 15.12.2026)
-- Cennik B: cena = koszt wykucia krainy × udział rzadkości × średni mnożnik ocen statystyk (+ udział ceny zaklęcia
-- krainy, gdy broń ma zaklęcie), w dół, najmniej D.sprzedaz.najmniej. Liczy tylko serwer (klient nigdy nie wysyła ceny).
function L.cenaSprzedazy(D, e)
	local SP = D.sprzedaz
	if D.przedmioty[e.id].sklep ~= nil then
		return SP.najmniej -- D-333: część setu za Robuxy — cena stała, oceny ani zaklęcie jej nie podnoszą
	end
	local oc = L.ocenyEgzemplarza(D, e)
	local suma, n = 0, 0
	for i = 1, #D.statystyki do
		local o = oc[D.statystyki[i]]
		if o ~= nil then
			suma = suma + SP.mnoznikOcen[o]
			n = n + 1
		end
	end
	local m = if n > 0 then suma / n else 1
	local cena = D.koszty.wykucie[e.kraina] * SP.udzial[e.rzadkosc] * m
	if e.zaklecie ~= nil then
		cena = cena + D.koszty.zaklecie[e.kraina] * SP.udzialZaklecia
	end
	return math.max(SP.najmniej, math.floor(cena + 1e-6))
end

-- D-333 (Paweł 24.12.2026): legendarny set za Robuxy (D.setySklepu; woła tylko serwer po zakupie karnetu). Dokłada części
-- setu `sid`, których gracz jeszcze nie dostał: część ze stałym uid w plecaku albo już odkryta (dostał ją i sprzedał) nie
-- wraca. Statystyki stałe — baza przedmiotu × rzadkość × ocena startowa, bez losowania i statystyki dodatkowej, więc UPGRADE
-- liczy je jak zwykły egzemplarz. Pełny plecak przerywa w tym miejscu, resztę dokłada następne wywołanie.
-- → nowe dane, ile dołożono, ile jeszcze brakuje
function L.nadajSet(D, dane, sid, kiedy)
	local w = kopia(dane)
	local S = if type(sid) == "string" and D.setySklepu ~= nil then D.setySklepu[sid] else nil
	if S == nil then
		return w, 0, 0
	end
	local nowe, brak = 0, 0
	for i = 1, #S.przedmioty do
		local C = S.przedmioty[i]
		local P = D.przedmioty[C.id]
		if w.odkryte[C.id] ~= true and L.egzemplarz(w, C.uid) == nil then
			if #w.egzemplarze >= D.egzemplarzeMaks then
				brak = brak + 1
			else
				local st, oc, bz = {}, {}, {}
				for j = 1, #D.statystyki do
					local s = D.statystyki[j]
					local b = P.baza[s]
					if b ~= nil and b ~= 0 then
						bz[s] = b
						oc[s] = S.ocena
						st[s] = L.wartoscOceny(D, C.id, S.rzadkosc, S.kraina, s, S.ocena, false, bz)
					end
				end
				local e = { uid = C.uid, id = C.id, rzadkosc = S.rzadkosc, kraina = S.kraina, kiedy = kiedy,
					statystyki = st, oceny = oc, bazy = bz }
				if P.slot == "Weapon" then
					local RB = D.oceny.rozrzutBroni
					e.rozrzut = math.floor((RB.min + RB.max) / 2 * 100 + 0.5) / 100
				end
				table.insert(w.egzemplarze, e)
				w.odkryte[C.id] = true
				nowe = nowe + 1
			end
		end
	end
	return w, nowe, brak
end

-- czy sprzedaż wymaga potwierdzenia: rzadkość od potwierdzOd (Epic), zaklęcie albo ocena od potwierdzOcenaOd (S)
function L.potwierdzSprzedaz(D, e)
	local SP = D.sprzedaz
	if L.ranga(D, e.rzadkosc) >= L.ranga(D, SP.potwierdzOd) then
		return true
	end
	if e.zaklecie ~= nil then
		return true
	end
	local prog = L.indeksOceny(D, SP.potwierdzOcenaOd)
	local oc = L.ocenyEgzemplarza(D, e)
	for i = 1, #D.statystyki do
		local o = oc[D.statystyki[i]]
		if o ~= nil and L.indeksOceny(D, o) >= prog then
			return true
		end
	end
	return false
end

-- sprzedaż listy egzemplarzy → { dane, sprzedane = { uid }, odmowy = { [uid] = powód }, suma }. Kolejność listy
-- rozstrzyga: uid ponad maksNaRaz albo ponad kwotaMaks → „za_duzo”. Powody: nie_masz, zalozony, potwierdz (bez
-- potwierdzam == true), ostatnia_bron (po sprzedaży gracz nie miałby żadnej broni swojej klasy — liczą się egzemplarze
-- kuźni i broniKowala = bronie klasy w pakiecie kowala). Nie-napisy i powtórzone uid pomija. Licznik uid i odkryte
-- zostają (uid nie wraca, Index pamięta przedmiot).
function L.sprzedaz(D, dane, klasa, uidy, potwierdzam, broniKowala)
	local SP = D.sprzedaz
	local sprzedane, odmowy, juz = {}, {}, {}
	local suma, n = 0, 0
	if type(uidy) ~= "table" then
		return { dane = kopia(dane), sprzedane = sprzedane, odmowy = odmowy, suma = 0 }
	end
	local zostaje = if calkowita(broniKowala, 0) then broniKowala else 0
	for i = 1, #dane.egzemplarze do
		local P = D.przedmioty[dane.egzemplarze[i].id]
		if P.klasa == klasa and P.slot == SP.slotBroni then
			zostaje = zostaje + 1
		end
	end
	local skladnikiZbyte = {}
	for i = 1, #uidy do
		local uid = uidy[i]
		if type(uid) == "string" and not juz[uid] then
			juz[uid] = true
			n = n + 1
			local e = L.egzemplarz(dane, uid)
			local sid = L.idSkladnikaSprzedazy(uid)
			if n > SP.maksNaRaz then
				odmowy[uid] = "za_duzo"
			elseif sid ~= nil then
				-- Karol 16.12 (D-292): „materiały też można sprzedać” — „skladnik:<id>” sprzedaje cały stos składnika
				local ile = dane.skladniki[sid]
				local c = L.cenaSkladnika(D, sid)
				if not calkowita(ile, 1) or c == nil then
					odmowy[uid] = "nie_masz"
				elseif suma + c * ile > SP.kwotaMaks then
					odmowy[uid] = "za_duzo"
				else
					suma = suma + c * ile
					sprzedane[#sprzedane + 1] = uid
					skladnikiZbyte[sid] = true
				end
			elseif e == nil then
				odmowy[uid] = "nie_masz"
			else
				local P = D.przedmioty[e.id]
				local bron = P.klasa == klasa and P.slot == SP.slotBroni
				if dane.zalozone[P.slot] == uid then
					odmowy[uid] = "zalozony"
				elseif potwierdzam ~= true and L.potwierdzSprzedaz(D, e) then
					odmowy[uid] = "potwierdz"
				elseif bron and zostaje <= 1 then
					odmowy[uid] = "ostatnia_bron"
				else
					local c = L.cenaSprzedazy(D, e)
					if suma + c > SP.kwotaMaks then
						odmowy[uid] = "za_duzo"
					else
						suma = suma + c
						sprzedane[#sprzedane + 1] = uid
						if bron then
							zostaje = zostaje - 1
						end
					end
				end
			end
		end
	end
	local zbyte = {}
	for i = 1, #sprzedane do
		zbyte[sprzedane[i]] = true
	end
	local w = kopia(dane)
	local lista = {}
	for i = 1, #w.egzemplarze do
		local e = w.egzemplarze[i]
		if not zbyte[e.uid] then
			lista[#lista + 1] = e
		end
	end
	w.egzemplarze = lista
	for sid in skladnikiZbyte do
		w.skladniki[sid] = nil
	end
	return { dane = w, sprzedane = sprzedane, odmowy = odmowy, suma = suma }
end

-- Karol 16.12 (D-292): sprzedaż składników z ekwipunku. Pozycja na liście sprzedaży: „skladnik:<id>” (cały stos).
-- Cena sztuki = koszt wykucia krainy składnika × udział rangi (zwykły 2 %, z elity 5 %, ze Strażnika 25 %; w Lesie
-- 2 / 5 / 25 Rybek) — sprzedaż.udzialSkladnika w ustawieniach kuźni nadpisuje te liczby, gdy kiedyś tam trafi.
local UDZIAL_SKLADNIKA = { zwykly = 0.02, rzadki = 0.05, straznik = 0.25 }
function L.idSkladnikaSprzedazy(uid)
	if type(uid) == "string" and string.sub(uid, 1, 9) == "skladnik:" then
		return string.sub(uid, 10)
	end
	return nil
end

function L.cenaSkladnika(D, id)
	local udzialy = (D.sprzedaz and D.sprzedaz.udzialSkladnika) or UDZIAL_SKLADNIKA
	for i = 1, #D.skladniki do
		local Sk = D.skladniki[i]
		if Sk.id == id then
			local koszt = D.koszty.wykucie[Sk.kraina] or 0
			local u = udzialy[Sk.ranga] or udzialy.zwykly or 0
			return math.max(1, math.floor(koszt * u + 1e-6))
		end
	end
	return nil
end

------------------------------------------------------------------ przypadki wzorcowe (z dane.py, liczone lustrem)
local function rowne(a, b)
	if b == NIL then
		return a == nil
	end
	if type(b) == "number" then
		return type(a) == "number" and math.abs(a - b) < 1e-9
	end
	if type(b) ~= "table" then
		return a == b
	end
	if type(a) ~= "table" then
		return false
	end
	for k, v in b do
		if not rowne(a[k], v) then
			return false
		end
	end
	for k in a do
		if b[k] == nil then
			return false
		end
	end
	return true
end
L.rowne = rowne

local function arg(v)
	if v == NIL then
		return nil
	end
	return v
end

function L.sprawdzPrzypadki(D, przypadki)
	przypadki = przypadki or D.przypadki or {}
	local zle = {}
	local n = 0
	for i = 1, #przypadki do
		local c = przypadki[i]
		local a = c.a
		local fn = L[c.f]
		local ok = false
		if fn ~= nil then
			local r1, r2, r3 = fn(D, arg(a[1]), arg(a[2]), arg(a[3]), arg(a[4]), arg(a[5]), arg(a[6]), arg(a[7]),
				arg(a[8]), arg(a[9]))
			local r = { r1, r2, r3 }
			ok = true
			for j = 1, #c.w do
				if not rowne(r[j], c.w[j]) then
					ok = false
				end
			end
		end
		n += 1
		if not ok then
			table.insert(zle, string.format("%s #%d", c.f, i))
		end
	end
	return #zle == 0, n, zle
end

return L
