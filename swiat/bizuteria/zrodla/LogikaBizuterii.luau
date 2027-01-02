--!strict
--[[ LogikaBizuterii — czysta logika biżuterii z sakiew (D-271). Lustro swiat/bizuteria/logika_bizuterii.py:
	te same wyniki dla tych samych losów (sprawdza to L.sprawdzPrzypadki z przypadkami wzorcowymi z DaneBizuterii).
	Statystyk nie zapisujemy — liczy je L.wartosci z katalogu, krainy, ocen i plusa.
	D-281 (Paweł 15.12.2026): jedna sakwa — pula to sztuki odblokowanych krain (L.odblokowane), cena = najwyższa cena
	odblokowanej krainy (L.cenaSakwy), darmowe sakwy to jedna liczba (stary zapis { [kraina] = n } sumuje L.czyste). ]]
local L = {}

local function liczba(v: any): boolean
	return type(v) == "number" and v == v and v ~= math.huge and v ~= -math.huge
end

local function kopia(t: any): any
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

local function indeks(lista: { any }, v: any): number?
	for i = 1, #lista do
		if lista[i] == v then
			return i
		end
	end
	return nil
end

function L.nowe(D: any): any
	return { egzemplarze = {}, zalozone = {}, odkryte = {}, darmowe = 0, otwarc = 0, nastepny = 1 }
end

function L.egzemplarz(dane: any, uid: any): any
	for _, e in dane.egzemplarze do
		if e.uid == uid then
			return e
		end
	end
	return nil
end

function L.egzemplarzId(dane: any, pid: string): any
	for _, e in dane.egzemplarze do
		if e.id == pid then
			return e
		end
	end
	return nil
end

function L.czyste(D: any, v: any): any
	local w = L.nowe(D)
	if type(v) ~= "table" then
		return w
	end
	local uidy, ids = {}, {}
	local lista = if type(v.egzemplarze) == "table" then v.egzemplarze else {}
	for _, e in lista do
		if type(e) ~= "table" then
			continue
		end
		local uid, pid, k = e.uid, e.id, e.kraina
		if type(uid) ~= "string" or #uid < 1 or #uid > 16 or uidy[uid] then
			continue
		end
		if type(pid) ~= "string" or D.przedmioty[pid] == nil or ids[pid] then
			continue
		end
		if type(k) ~= "string" or D.krainy[k] == nil then
			continue
		end
		local P = D.przedmioty[pid]
		local oc = {}
		local src = if type(e.oceny) == "table" then e.oceny else {}
		for _, s in P.stat do
			local o = src[s]
			oc[s] = if type(o) == "string" and D.oceny.mnoznik[o] ~= nil then o else D.oceny.kolejnosc[1]
		end
		local plus = e.plus
		if not (liczba(plus) and plus == math.floor(plus) and plus >= 0 and plus <= D.laczenie.maks) then
			plus = 0
		end
		local kiedy = if liczba(e.kiedy) then e.kiedy else 0
		table.insert(w.egzemplarze, { uid = uid, id = pid, kraina = k, oceny = oc, plus = plus, kiedy = kiedy })
		uidy[uid] = true
		ids[pid] = true
		if #w.egzemplarze >= D.limity.egzemplarzeMaks then
			break
		end
	end
	local zal = if type(v.zalozone) == "table" then v.zalozone else {}
	for _, slot in D.sloty do
		local uid = zal[slot]
		local e = if type(uid) == "string" then L.egzemplarz(w, uid) else nil
		if e ~= nil and D.przedmioty[e.id].typ == slot then
			w.zalozone[slot] = uid
		end
	end
	local odk = if type(v.odkryte) == "table" then v.odkryte else {}
	for _, pid in D.kolejnoscPrzedmiotow do
		if odk[pid] == true or ids[pid] then
			w.odkryte[pid] = true
		end
	end
	-- D-281: jedna liczba; stary zapis (sakwy krain { [kraina] = n }) — suma
	local stare = {}
	if type(v.darmowe) == "table" then
		for _, k in D.kolejnoscKrain do
			table.insert(stare, v.darmowe[k] or false)
		end
	else
		stare = { v.darmowe }
	end
	local suma = 0
	for _, n in stare do
		if liczba(n) and n == math.floor(n) and n > 0 then
			suma = suma + n
		end
	end
	w.darmowe = math.min(suma, D.limity.darmoweMaks)
	for _, pole in { "otwarc", "nastepny" } do
		local n = v[pole]
		if liczba(n) and n == math.floor(n) and n >= 0 then
			w[pole] = n
		end
	end
	w.nastepny = math.max(1, w.nastepny)
	return w
end

function L.ocenaZLosu(D: any, los: number): string
	local K, W = D.oceny.kolejnosc, D.oceny.wagi
	local suma = 0
	for _, o in K do
		suma = suma + W[o]
	end
	local x = los * suma
	local dotad = 0
	for _, o in K do
		dotad = dotad + W[o]
		if x < dotad then
			return o
		end
	end
	return K[#K]
end

function L.losujRzadkosc(D: any, los: number): string
	local K, S = D.rzadkosci.kolejnosc, D.rzadkosci.szanse
	local x = los * 100
	local dotad = 0
	for _, r in K do
		dotad = dotad + S[r]
		if x < dotad then
			return r
		end
	end
	return K[1]
end

-- Karol 18.12 (zadanie: biżuteria Pustyni): pula sztuk zależy od krainy (D.pule[kraina][rzadkość]) — Pustynia ma własne
-- sztuki, Las / Bagno / Dżungla wspólne
function L.losujPrzedmiot(D: any, r: string, los: number, kraina: string): string
	local lista = D.pule[kraina][r]
	return lista[math.min(#lista, math.floor(los * #lista) + 1)]
end

function L.wartosci(D: any, e: any): { any }
	local P = D.przedmioty[e.id]
	local K = D.krainy[e.kraina]
	local r = P.rzadkosc
	local out = {}
	for i, s in P.stat do
		local v0
		if i == 1 then
			v0 = K.baza * D.rzadkosci.mnoznik[r]
		else
			v0 = K.dodatkowa * D.rzadkosci.mnoznikDodatkowej[r]
		end
		local o = e.oceny[s]
		local v = math.max(1, math.floor(v0 * D.oceny.mnoznik[o] + 0.5))
		local plus = 0
		if e.plus > 0 then
			-- Karol 18.12 (statystyki ×10): „co najmniej +1” = dawny punkt = +skala (balans bez zmian)
			plus = math.max(D.skalaStatystyk, math.floor(v0 * (D.laczenie.procentNaPoziom * e.plus) + 0.5))
		end
		table.insert(out, { s = s, wartosc = v, plus = plus, ocena = o })
	end
	return out
end

function L.wynikEgzemplarza(D: any, e: any): number
	local ki = indeks(D.kolejnoscKrain, e.kraina) or 0
	local suma = 0
	for _, s in D.przedmioty[e.id].stat do
		suma = suma + (indeks(D.oceny.kolejnosc, e.oceny[s]) or 0)
	end
	return ki * 1000 + suma
end

-- D-281: krainy w puli sakwy (kolejność krain). atrybuty = { [nazwa] = wartość } atrybutów gracza; kraina bez pola
-- atrybut jest otwarta od początku, reszta, gdy atrybut == true (PokonalStraznika…, to samo źródło co teleport)
function L.odblokowane(D: any, atrybuty: any): { string }
	local out = {}
	for _, k in D.kolejnoscKrain do
		local a = D.krainy[k].atrybut
		if a == nil or (type(atrybuty) == "table" and atrybuty[a] == true) then
			table.insert(out, k)
		end
	end
	if #out == 0 then
		table.insert(out, D.kolejnoscKrain[1])
	end
	return out
end

-- cena jednej sakwy = najwyższa cena spośród krain w puli (D-281, robocze)
function L.cenaSakwy(D: any, krainy: { string }): number
	local c = 0
	for _, k in krainy do
		c = math.max(c, D.krainy[k].cena)
	end
	return c
end

-- kraina sztuki z puli, z wagą D.krainy[k].waga (brak = 1)
function L.losujKraine(D: any, krainy: { string }, los: number): string
	local suma = 0
	for _, k in krainy do
		suma = suma + (D.krainy[k].waga or 1)
	end
	local x = los * suma
	local dotad = 0
	for _, k in krainy do
		dotad = dotad + (D.krainy[k].waga or 1)
		if x < dotad then
			return k
		end
	end
	return krainy[#krainy]
end

function L.koszt(D: any, krainy: { string }, ile: number): number
	return L.cenaSakwy(D, krainy) * D.otwarcia.placone[tostring(ile)]
end

-- otwiera `ile` sakiew (D-281: jedna sakwa, pula = krainy); losy: 6 liczb 0..1 na sakwę (rzadkość, przedmiot, 3 oceny,
-- kraina) → nowe dane, wyniki, zwrot
function L.otworz(D: any, dane: any, krainy: { string }, ile: number, losy: { number }, kiedy: number): (any, { any }, number)
	local w = kopia(dane)
	local cena = L.cenaSakwy(D, krainy)
	local rz = {}
	for i = 1, ile do
		rz[i] = L.losujRzadkosc(D, losy[6 * (i - 1) + 1])
	end
	local gw = D.otwarcia.gwarancja[tostring(ile)]
	if gw ~= nil then
		local prog = indeks(D.rzadkosci.kolejnosc, gw) or 1
		local jest = false
		for i = 1, ile do
			if (indeks(D.rzadkosci.kolejnosc, rz[i]) or 0) >= prog then
				jest = true
			end
		end
		if not jest then
			rz[ile] = gw
		end
	end
	local wyniki = {}
	local zwrot = 0
	local LACZ = D.laczenie
	for i = 1, ile do
		local b = 6 * (i - 1)
		local kraina = L.losujKraine(D, krainy, losy[b + 6]) -- kraina przed sztuką (ta sama liczba losu, inna kolejność)
		local pid = L.losujPrzedmiot(D, rz[i], losy[b + 2], kraina)
		local P = D.przedmioty[pid]
		local oc = {}
		for j, s in P.stat do
			oc[s] = L.ocenaZLosu(D, losy[b + 2 + j])
		end
		local nowy = { uid = "b" .. tostring(w.nastepny), id = pid, kraina = kraina, oceny = oc, plus = 0, kiedy = kiedy }
		local stary = L.egzemplarzId(w, pid)
		local wyn: any = { id = pid, rzadkosc = rz[i], kraina = kraina, oceny = kopia(oc), nowy = stary == nil,
			polaczono = false, zwrot = 0 }
		if stary == nil then
			if #w.egzemplarze >= D.limity.egzemplarzeMaks then
				wyn.zwrot = math.floor(cena * LACZ.zwrotPoMaks)
			else
				table.insert(w.egzemplarze, nowy)
				w.nastepny = w.nastepny + 1
				wyn.uid = nowy.uid
				wyn.plus = 0
			end
		elseif stary.plus >= LACZ.maks then
			if L.wynikEgzemplarza(D, nowy) > L.wynikEgzemplarza(D, stary) then
				stary.kraina, stary.oceny = nowy.kraina, nowy.oceny
			end
			wyn.zwrot = math.floor(cena * LACZ.zwrotPoMaks)
			wyn.uid = stary.uid
			wyn.plus = stary.plus
		else
			if L.wynikEgzemplarza(D, nowy) > L.wynikEgzemplarza(D, stary) then
				stary.kraina, stary.oceny = nowy.kraina, nowy.oceny
			end
			stary.plus = stary.plus + 1
			wyn.polaczono = true
			wyn.uid = stary.uid
			wyn.plus = stary.plus
		end
		zwrot = zwrot + wyn.zwrot
		w.odkryte[pid] = true
		table.insert(wyniki, wyn)
	end
	w.otwarc = w.otwarc + ile
	return w, wyniki, zwrot
end

function L.uzyjDarmowej(D: any, dane: any): (boolean, any)
	local n = dane.darmowe or 0
	if n < 1 then
		return false, "brak_darmowej"
	end
	local w = kopia(dane)
	w.darmowe = n - 1
	return true, w
end

function L.dodajDarmowa(D: any, dane: any): any
	local w = kopia(dane)
	w.darmowe = math.min(D.limity.darmoweMaks, (w.darmowe or 0) + 1)
	return w
end

function L.zaloz(D: any, dane: any, uid: any): (boolean, any)
	local e = if type(uid) == "string" then L.egzemplarz(dane, uid) else nil
	if e == nil then
		return false, "nie_masz"
	end
	local w = kopia(dane)
	w.zalozone[D.przedmioty[e.id].typ] = uid
	return true, w
end

function L.zdejmij(D: any, dane: any, cel: any): (boolean, any)
	local w = kopia(dane)
	local bylo = false
	for _, slot in D.sloty do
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

-- wpis Modyfikatory: statystyki założonych sztuk (z plusem), premie do łupu i — Karol 21.12 (zadanie: premie ⚙
-- biżuterii w walce) — premie ⚙ silnika walki (pole premie: modyfikatory silnika z dane.py, sumowane po slotach)
function L.mod(D: any, dane: any): any
	local st, lup, premie = {}, {}, {}
	local jestSt, jestLup, jestPremie = false, false, false
	for _, slot in D.sloty do
		local uid = dane.zalozone[slot]
		local e = if uid ~= nil then L.egzemplarz(dane, uid) else nil
		if e ~= nil and D.przedmioty[e.id].typ == slot then
			for _, x in L.wartosci(D, e) do
				local a = D.statystyki[x.s]
				st[a] = (st[a] or 0) + x.wartosc + x.plus
				jestSt = true
			end
			local pr = D.przedmioty[e.id].premia
			if pr ~= nil and pr.lup ~= nil then
				for _, k in { "zloto", "doswiadczenie" } do
					if pr.lup[k] ~= nil then
						lup[k] = (lup[k] or 0) + pr.lup[k]
						jestLup = true
					end
				end
			end
			if pr ~= nil and pr.premie ~= nil then
				for k, v in pr.premie do
					premie[k] = (premie[k] or 0) + v
					jestPremie = true
				end
			end
		end
	end
	local w = {}
	if jestSt then
		w.statystyki = st
	end
	if jestLup then
		w.lup = lup
	end
	if jestPremie then
		w.premie = premie
	end
	return w
end

------------------------------------------------------------------ sprzedaż (D-277, Paweł 15.12.2026)
-- cennik B: cena sakwy krainy egzemplarza × udział rzadkości sztuki × średni mnożnik ocen statystyk
-- × (1 + procentPlusa × plus), w dół, najmniej D.sprzedaz.najmniej. Liczy tylko serwer.
function L.cenaSprzedazy(D: any, e: any): number
	local SP = D.sprzedaz
	local P = D.przedmioty[e.id]
	local suma, n = 0, 0
	for _, s in P.stat do
		suma = suma + SP.mnoznikOcen[e.oceny[s]]
		n = n + 1
	end
	local m = if n > 0 then suma / n else 1
	local cena = D.krainy[e.kraina].cena * SP.udzial[P.rzadkosc] * m * (1 + SP.procentPlusa * e.plus)
	return math.max(SP.najmniej, math.floor(cena + 1e-6))
end

-- potwierdzenie gracza: rzadkość sztuki od potwierdzOd (Epic), plus od potwierdzPlusOd albo ocena od potwierdzOcenaOd (S)
function L.potwierdzSprzedaz(D: any, e: any): boolean
	local SP = D.sprzedaz
	local P = D.przedmioty[e.id]
	if (indeks(D.rzadkosci.kolejnosc, P.rzadkosc) or 0) >= (indeks(D.rzadkosci.kolejnosc, SP.potwierdzOd) or 0) then
		return true
	end
	if e.plus >= SP.potwierdzPlusOd then
		return true
	end
	local prog = indeks(D.oceny.kolejnosc, SP.potwierdzOcenaOd) or 0
	for _, s in P.stat do
		if (indeks(D.oceny.kolejnosc, e.oceny[s]) or 0) >= prog then
			return true
		end
	end
	return false
end

-- sprzedaż listy egzemplarzy → { dane, sprzedane = { uid }, odmowy = { [uid] = powód }, suma }. Powody: za_duzo (ponad
-- maksNaRaz uid albo kwotaMaks), nie_masz, zalozony, potwierdz (bez potwierdzam == true). Nie-napisy i powtórzone uid
-- pomija; odkryte i licznik uid zostają.
function L.sprzedaz(D: any, dane: any, uidy: any, potwierdzam: any): any
	local SP = D.sprzedaz
	local sprzedane, odmowy, juz = {}, {}, {}
	local suma, n = 0, 0
	if type(uidy) ~= "table" then
		return { dane = kopia(dane), sprzedane = sprzedane, odmowy = odmowy, suma = 0 }
	end
	local zal = {}
	for _, slot in D.sloty do
		local u = dane.zalozone[slot]
		if u ~= nil then
			zal[u] = true
		end
	end
	for i = 1, #uidy do
		local uid = uidy[i]
		if type(uid) == "string" and not juz[uid] then
			juz[uid] = true
			n = n + 1
			local e = L.egzemplarz(dane, uid)
			if n > SP.maksNaRaz then
				odmowy[uid] = "za_duzo"
			elseif e == nil then
				odmowy[uid] = "nie_masz"
			elseif zal[uid] then
				odmowy[uid] = "zalozony"
			elseif potwierdzam ~= true and L.potwierdzSprzedaz(D, e) then
				odmowy[uid] = "potwierdz"
			else
				local c = L.cenaSprzedazy(D, e)
				if suma + c > SP.kwotaMaks then
					odmowy[uid] = "za_duzo"
				else
					suma = suma + c
					table.insert(sprzedane, uid)
				end
			end
		end
	end
	local zbyte = {}
	for _, u in sprzedane do
		zbyte[u] = true
	end
	local w = kopia(dane)
	local lista = {}
	for _, e in w.egzemplarze do
		if not zbyte[e.uid] then
			table.insert(lista, e)
		end
	end
	w.egzemplarze = lista
	return { dane = w, sprzedane = sprzedane, odmowy = odmowy, suma = suma }
end

------------------------------------------------------------------ ulepszanie ocen na kole (D-292, Karol 16.12.2026)
-- U maga, w takim samym oknie jak UPGRADE u kowala (swiat/kuznia: L.planUlepszenia / L.ulepsz, D-245, D-270): gracz
-- wybiera sztukę, statystykę i ocenę docelową; koło losuje od oceny startowej (D.oceny.start — dziś „obecna”) po jednym
-- stopniu z szansą D.oceny.szansaAwansu[ocena]; każda rolka kosztuje L.kosztRolki (kraina × rzadkość) Rybek; pierwsze
-- pudło kończy próbę bez zmian w sztuce. Liczby koła wspólne z kuźnią (dane.py bierze je z swiat/kuznia/ustawienia.json).
local function zaokr4(x: number): number
	return math.floor(x * 10000 + 0.5) / 10000
end

-- wartość statystyki `s` sztuki `e` przy ocenie `o`, razem z premią z łączenia (jak w L.wartosci)
local function wartoscStat(D: any, e: any, s: string, o: string): number
	local x = { id = e.id, kraina = e.kraina, plus = e.plus, oceny = kopia(e.oceny) }
	x.oceny[s] = o
	for _, w in L.wartosci(D, x) do
		if w.s == s then
			return w.wartosc + w.plus
		end
	end
	return 0
end

-- cena jednej rolki: kraina × rzadkość sztuki (Karol 1.01.2027: „im większe rarity w upgraderze, tym droższe”)
function L.kosztRolki(D: any, e: any): number
	local G = D.oceny
	return G.kosztRolki[e.kraina] * G.mnoznikRolki[D.przedmioty[e.id].rzadkosc]
end

-- → true, plan = { uid, stat, cel, obecna, kroki, szanse, szansa, kosztRolki, kosztMaks, teraz, potem } | false, powód
function L.planUlepszenia(D: any, dane: any, uid: any, stat: any, cel: any): (boolean, any)
	local G = D.oceny
	local K = G.kolejnosc
	if type(uid) ~= "string" then
		return false, "nie_masz"
	end
	local e = L.egzemplarz(dane, uid)
	if e == nil then
		return false, "nie_masz"
	end
	if type(stat) ~= "string" or e.oceny[stat] == nil then
		return false, "zla_statystyka"
	end
	local ic = if type(cel) == "string" then indeks(K, cel) else nil
	if ic == nil then
		return false, "zla_ocena"
	end
	local obecna = e.oceny[stat]
	local io = indeks(K, obecna) or 1
	if io >= #K then
		return false, "ocena_maks"
	end
	if ic <= io then
		return false, "ocena_nie_wyzsza"
	end
	local i0 = if G.start == "obecna" then io else (indeks(K, G.start) or 1)
	local kroki, szanse = {}, {}
	local laczna = 1
	for i = i0, ic - 1 do
		local o = K[i]
		table.insert(kroki, o)
		table.insert(szanse, G.szansaAwansu[o])
		laczna = laczna * G.szansaAwansu[o]
	end
	local rolka = L.kosztRolki(D, e)
	local teraz = wartoscStat(D, e, stat, obecna)
	local potem = math.max(teraz, wartoscStat(D, e, stat, cel))
	return true, { uid = uid, stat = stat, cel = cel, obecna = obecna, kroki = kroki, szanse = szanse, szansa = zaokr4(laczna),
		kosztRolki = rolka, kosztMaks = rolka * #kroki, teraz = teraz, potem = potem }
end

-- rolka trafiona, gdy losy[i] < szanse[i]; pierwsze pudło kończy próbę bez zmian w sztuce
-- → nowe dane, sukces, przebieg = { { z, na, szansa, los, trafiona } } (tyle wpisów, ile rolek się odbyło)
function L.ulepsz(D: any, dane: any, pl: any, losy: { number }): (any, boolean, { any })
	local w = kopia(dane)
	local K = D.oceny.kolejnosc
	local przebieg = {}
	local sukces = true
	local i = 1
	while sukces and i <= #pl.kroki do
		local traf = losy[i] < pl.szanse[i]
		local z = pl.kroki[i]
		przebieg[i] = { z = z, na = K[(indeks(K, z) or 0) + 1], szansa = pl.szanse[i], los = losy[i], trafiona = traf }
		if not traf then
			sukces = false
		end
		i += 1
	end
	if not sukces then
		return w, false, przebieg
	end
	for _, e in w.egzemplarze do
		if e.uid == pl.uid then
			e.oceny[pl.stat] = pl.cel
			return w, true, przebieg
		end
	end
	return w, false, przebieg
end

------------------------------------------------------------------ przypadki wzorcowe (lustro z Pythonem)
local function rowne(a: any, b: any): boolean
	if type(a) == "number" and type(b) == "number" then
		return math.abs(a - b) < 1e-9
	end
	if type(a) ~= type(b) then
		return false
	end
	if type(a) ~= "table" then
		return a == b
	end
	for k, v in a do
		if not rowne(v, b[k]) then
			return false
		end
	end
	for k, _ in b do
		if a[k] == nil then
			return false
		end
	end
	return true
end
L.rowne = rowne

function L.sprawdzPrzypadki(D: any, przypadki: { any }?): (boolean, number, { string })
	local lista = przypadki or D.przypadki or {}
	local zle = {}
	for i, c in lista do
		local LL: any = L
		local fn = LL[c.f]
		local ok, wynik = pcall(function()
			local a = kopia(c.a)
			return { fn(D, a[1], a[2], a[3], a[4], a[5], a[6]) }
		end)
		if not ok or not rowne(wynik, c.w) then
			table.insert(zle, tostring(i) .. ":" .. tostring(c.f))
		end
	end
	return #zle == 0, #lista, zle
end

return L
