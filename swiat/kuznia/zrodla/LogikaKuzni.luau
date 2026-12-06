--[[
	LogikaKuzni — czysta logika kuźni (D-214, swiat/kuznia; ModuleScript w Workspace/Kuznia/Moduly). Bez instancji,
	usług, zegara i Random, więc ten sam plik wykonuje bez Studio interpreter tools/walka/luau_mini.py; lustro
	w Pythonie: swiat/kuznia/logika_kuzni.py (te same nazwy w snake_case, ta sama arytmetyka). Podzbiór Luau, który
	rozumie luau_mini: bez ipairs, table.remove, table.sort, string.match i `::`.

	D = require(DaneKuzni). „dane” = tabela pakietu „kuznia” w profilu StanGracza (Sygnaly/DanePakietu):
		{ wersja, skladniki = { [id] = n }, egzemplarze = { { uid, id, rzadkosc, statystyki, kraina, kiedy, zaklecie? } },
		  zalozone = { [slot] = uid }, odkryte = { [id] = true }, wykuc, bezEpika, nastepny, bilansTokenow = { [kraina] = n } }
	Funkcje zmieniające zwracają NOWĄ tabelę — serwer podmienia swoją po udanym zapisie. Losy podaje serwer:
	losy[1] rzadkość, losy[2] przedmiot z puli, losy[2 + i] rzut i-tej statystyki z D.statystyki, losy[3 + #D.statystyki]
	dodatkowa statystyka (Epic i wyżej).

	L.nowe(D) · L.czyste(D, v) · L.lupSkladnikow(D, gatunek, wynik, los) → id, ile | nil, 0
	L.dodajSkladniki(D, dane, wsad) → dane · L.tokenyDostepne(D, atrybuty, dane) → { las, bagno, dzungla }
	L.sprawdzWsad(D, wsad) → ok, powod, razem · L.krainaWykucia(D, kraina | nil, wsad) → kraina | nil
	L.szczescie(D, kraina, wsad) · L.szanseZTabeli(D, L) · L.gwarancja(D, dane) · L.szanseZGwarancja(D, szanse, gw)
	L.losujRzadkosc(D, szanse, los) · L.pula(D, klasa, slot, kraina) · L.pulaRzadkosci(D, pula, r) · L.rzutStatystyk(D, id, rzadkosc, kraina, losy)
	L.ocena(D, dane, kraina, wsad) → true, { kraina, szczescie, koszt, szanse, gwarancja? } | false, powod
	L.plan(D, dane, klasa, kraina, slot, wsad, tokeny) → true, ocena + { slot, pula } | false, powod
	L.wykonaj(D, dane, plan, wsad, losy, kiedy) → dane, egzemplarz, nowy
	L.zaloz(D, dane, klasa, poziom, uid) / L.zdejmij(D, dane, uid | slot) → true, dane | false, powod
	L.mod(D, dane, klasa, kowalSloty, kowalBezTarczy, blok) → wpis Modyfikatory (egzemplarz zastępuje przedmiot kowala
	  w swoim slocie: jego statystyki minus statystyki przedmiotu kowala założonego w tym slocie; + `zaklecie` = id
	  zaklęcia założonej broni-egzemplarza, gdy silnik je zna)
	Enchanter (etap 2): L.planZaklecia(D, dane, uid) → true, { uid, kraina, koszt, poprzednie? } | false, powod
	L.losujZaklecie(D, losy) → { id, rzadkosc } (losy[1] rzadkość ze stałej tabeli, losy[2] zaklęcie z puli)
	L.zaklnij(D, dane, uid, losy) → dane, zaklecie, poprzednie | nil · L.szansaZaklecia(D, rzadkosc) → 0..1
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
	return { wersja = D.wersjaDanych, skladniki = {}, egzemplarze = {}, zalozone = {}, odkryte = {}, wykuc = 0,
		bezEpika = 0, nastepny = 1, bilansTokenow = {} }
end

local function naLiscie(lista, v)
	for i = 1, #lista do
		if lista[i] == v then
			return true
		end
	end
	return false
end

local function czystyEgzemplarz(D, e)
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
				st[s] = v
			end
		end
	end
	local w = { uid = uid, id = pid, rzadkosc = r, statystyki = st, kraina = k,
		kiedy = if liczba(e.kiedy) then e.kiedy else 0 }
	local z = e.zaklecie
	if type(z) == "table" and type(z.id) == "string" and type(z.rzadkosc) == "string" then
		w.zaklecie = { id = z.id, rzadkosc = z.rzadkosc }
	end
	-- ulepszanie (3.12.2026): liczba udanych ulepszeń i łączny mnożnik — tylko poprawne wartości przechodzą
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
			if calkowita(n, 1, D.skladnikMaks) then
				w.skladniki[id] = n
			end
		end
	end
	local uidy = {}
	if type(v.egzemplarze) == "table" then
		for i = 1, #v.egzemplarze do
			local c = czystyEgzemplarz(D, v.egzemplarze[i])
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
	for _, pole in { "wykuc", "bezEpika" } do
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

function L.krainaWykucia(D, kraina, wsad)
	if type(kraina) == "string" then
		return if D.krainy[kraina] ~= nil then kraina else nil
	end
	if kraina ~= nil then
		return nil
	end
	local ile = {}
	for i = 1, #D.skladniki do
		local S = D.skladniki[i]
		local n = wsad[S.id]
		if n ~= nil then
			ile[S.kraina] = (ile[S.kraina] or 0) + n
		end
	end
	local best, bestn = nil, 0
	for i = 1, #D.kolejnoscKrain do
		local k = D.kolejnoscKrain[i]
		if (ile[k] or 0) > bestn then
			best, bestn = k, ile[k]
		end
	end
	return best
end

function L.szczescie(D, kraina, wsad)
	local nr = D.krainy[kraina].nr
	local suma = 0
	for i = 1, #D.skladniki do
		local S = D.skladniki[i]
		local n = wsad[S.id]
		if n ~= nil then
			local v = S.szczescie
			if D.krainy[S.kraina].nr < nr then
				v = v * D.mnoznikNizszejKrainy
			end
			suma = suma + n * v
		end
	end
	return suma
end

function L.szanseZTabeli(D, x)
	local T = D.szanse.tabela
	local n = #T
	local w
	if x <= T[1][1] then
		w = { T[1][2], T[1][3], T[1][4], T[1][5] }
	elseif x >= T[n][1] then
		w = { T[n][2], T[n][3], T[n][4], T[n][5] }
	else
		w = { T[1][2], T[1][3], T[1][4], T[1][5] }
		for i = 1, n - 1 do
			local a, b = T[i], T[i + 1]
			if a[1] <= x and x < b[1] then
				local t = (x - a[1]) / (b[1] - a[1])
				w = {}
				for j = 2, 5 do
					w[j - 1] = a[j] + (b[j] - a[j]) * t
				end
				break
			end
		end
	end
	local c, r, e, l = w[1], w[2], w[3], w[4]
	local u = 0
	local U = D.szanse.unique
	if U.aktywne and x >= U.od then
		u = U.procent
		c = math.max(0, c - u)
	end
	local suma = c + r + e + l + u
	return { common = c * 100 / suma, rare = r * 100 / suma, epic = e * 100 / suma, legendary = l * 100 / suma,
		unique = u * 100 / suma }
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

-- Q166 (b), Paweł 5.12: przedmiot setu wypada tylko przy rzadkości jego stopnia (lustro pula_rzadkosci)
function L.pulaRzadkosci(D, p, r)
	local grupy = D.stopnieRzadkosci[r] or {}
	for g = 1, #grupy do
		local grupa = grupy[g]
		local w = {}
		for i = 1, #p do
			local st = D.przedmioty[p[i]].stopien
			for j = 1, #grupa do
				if grupa[j] == st then
					table.insert(w, p[i])
					break
				end
			end
		end
		if #w > 0 then
			return w
		end
	end
	return kopia(p)
end

function L.rzutStatystyk(D, pid, r, kraina, losy)
	local P = D.przedmioty[pid]
	local R = D.rzadkosci[r]
	local Z = D.rzut
	local w = {}
	local n = #D.statystyki
	for i = 1, n do
		local s = D.statystyki[i]
		local b = P.baza[s]
		if b ~= nil and b ~= 0 then
			local rz = Z.min + losy[2 + i] * (Z.max - Z.min)
			if s == "tarcza" then
				local pp = b * 100
				w[s] = math.max(Z.najmniej, math.floor(pp * R.mnoznik * rz + 0.5)) / 100
			else
				w[s] = math.max(Z.najmniej, math.floor(b * R.mnoznik * rz + 0.5))
			end
		end
	end
	if R.dodatkowe > 0 then
		local lista = D.dodatkowa.statystyki
		local j = math.min(#lista, math.floor(losy[3 + n] * #lista) + 1)
		local s = lista[j]
		w[s] = (w[s] or 0) + D.dodatkowa.wartosc[kraina] * R.mnoznikDodatkowej
	end
	return w
end

------------------------------------------------------------------ wykucie
function L.ocena(D, dane, kraina, wsad)
	local ok, powod = L.sprawdzWsad(D, wsad)
	if not ok then
		return false, powod
	end
	local k = L.krainaWykucia(D, kraina, wsad)
	if k == nil then
		return false, "zla_kraina"
	end
	local x = L.szczescie(D, k, wsad)
	local gw = L.gwarancja(D, dane)
	local w = { kraina = k, szczescie = x, koszt = D.koszty.wykucie[k],
		szanse = L.szanseZGwarancja(D, L.szanseZTabeli(D, x), gw) }
	if gw ~= nil then
		w.gwarancja = gw
	end
	return true, w
end

function L.plan(D, dane, klasa, kraina, slot, wsad, tokeny)
	if type(klasa) ~= "string" or D.pule[klasa] == nil then
		return false, "zla_klasa"
	end
	local ok, o = L.ocena(D, dane, kraina, wsad)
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
	local p = L.pulaRzadkosci(D, pl.pula, r)
	local pid = p[math.min(#p, math.floor(losy[2] * #p) + 1)]
	local e = { uid = string.format("K%d", w.nastepny), id = pid, rzadkosc = r,
		statystyki = L.rzutStatystyk(D, pid, r, k, losy), kraina = k, kiedy = kiedy }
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
	if poziom < P.poziom then
		return false, "za_niski_poziom"
	end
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

------------------------------------------------------------------ ulepszanie (okno UPGRADE, Paweł i Karol 3.12.2026)
-- plan: egzemplarz gracza, mnożnik z D.ulepszanie.mnozniki, łączny mnożnik ≤ limitLaczny; szansa spada z każdym
-- udanym ulepszeniem (spadekNaPoziom^ulepszeń), koszt rośnie (1 + kosztNaPoziom × ulepszeń)
function L.planUlepszenia(D, dane, uid, mnoznik)
	local G = D.ulepszanie
	if type(uid) ~= "string" then
		return false, "nie_masz"
	end
	local e = L.egzemplarz(dane, uid)
	if e == nil then
		return false, "nie_masz"
	end
	if type(mnoznik) ~= "number" or not naLiscie(G.mnozniki, mnoznik) then
		return false, "zly_mnoznik"
	end
	local poziom = e.ulepszen or 0
	local laczny = e.mnoznik or 1
	if laczny * mnoznik > G.limitLaczny then
		return false, "limit_ulepszen"
	end
	local k = tostring(mnoznik)
	local szansa = L.zaokr4(G.szanse[k] * G.spadekNaPoziom ^ poziom)
	local koszt = math.floor(G.koszt[e.kraina] * G.kosztMnoznika[k] * (1 + G.kosztNaPoziom * poziom) + 0.5)
	return true, { uid = uid, mnoznik = mnoznik, szansa = szansa, koszt = koszt, ulepszen = poziom, laczny = laczny }
end

-- wynik: los < szansa → statystyki × mnożnik, ulepszeń + 1, łączny × mnożnik; inaczej egzemplarz znika (i ze slotu)
function L.ulepsz(D, dane, pl, los)
	local w = kopia(dane)
	local sukces = los < pl.szansa
	for i = 1, #w.egzemplarze do
		local e = w.egzemplarze[i]
		if e.uid == pl.uid then
			if sukces then
				local st = {}
				for s, v in e.statystyki do
					st[s] = v * pl.mnoznik
				end
				e.statystyki = st
				e.ulepszen = pl.ulepszen + 1
				e.mnoznik = pl.laczny * pl.mnoznik
			else
				local zostaja = {}
				for j = 1, #w.egzemplarze do
					if j ~= i then
						zostaja[#zostaja + 1] = w.egzemplarze[j]
					end
				end
				w.egzemplarze = zostaja
				local sloty = {}
				for slot, u in w.zalozone do
					if u == pl.uid then
						sloty[#sloty + 1] = slot
					end
				end
				for j = 1, #sloty do
					w.zalozone[sloty[j]] = nil
				end
			end
			return w, sukces
		end
	end
	return w, false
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
			local r1, r2, r3 = fn(D, arg(a[1]), arg(a[2]), arg(a[3]), arg(a[4]), arg(a[5]), arg(a[6]), arg(a[7]))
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
