--!nonstrict
-- Kocia armia: ekonomia, szanse i kolekcja. Czyste funkcje bez API Robloxa (te same na serwerze, w oknach i w próbach).
local D = require("./Dane")
local R = {}
local floor, max, min = math.floor, math.max, math.min

------------------------------------------------------------------ liczby dla gracza: do czterech cyfr, dalej K, M, B, T
local ZNAKI = { "", "K", "M", "B", "T", "Qa", "Qi" }
function R.skrot(n: number): string
	if n ~= n then return "0" end
	local minus = if n < 0 then "-" else ""
	n = math.abs(n)
	if n < 1000 then return minus .. tostring(floor(n)) end
	local i = min(#ZNAKI - 1, floor(math.log(n, 1000) + 1e-9))
	local x = n / 1000 ^ i
	local txt = if x >= 100 then string.format("%.0f", floor(x)) elseif x >= 10 then string.format("%.1f", floor(x * 10) / 10) else string.format("%.2f", floor(x * 100) / 100)
	if string.find(txt, "%.") then txt = string.gsub(string.gsub(txt, "0+$", ""), "%.$", "") end
	return minus .. txt .. ZNAKI[i + 1]
end
function R.przecinki(n: number): string
	local s = tostring(floor(n + 0.5))
	local k
	repeat s, k = string.gsub(s, "^(%-?%d+)(%d%d%d)", "%1,%2") until k == 0
	return s
end
-- procent zawsze czytelny: 50%, 0.4%, 0.0001%
function R.procent(u: number): string
	local p = u * 100
	if p >= 10 then return (string.gsub(string.format("%.1f", p), "%.0$", "")) .. "%" end
	if p >= 1 then return (string.gsub(string.gsub(string.format("%.2f", p), "0+$", ""), "%.$", "")) .. "%" end
	local miejsca = min(8, 1 - floor(math.log10(max(p, 1e-9))))
	return (string.gsub(string.gsub(string.format("%." .. miejsca .. "f", p), "0+$", ""), "%.$", "")) .. "%"
end
function R.czas(s: number): string
	s = max(0, floor(s))
	if s >= 3600 then return string.format("%d:%02d:%02d", floor(s / 3600), floor(s / 60) % 60, s % 60) end
	return string.format("%d:%02d", floor(s / 60), s % 60)
end

------------------------------------------------------------------ profil
function R.nowyProfil()
	return {
		wersja = 1, rybki = 0, etap = 1, rekord = 0, zycia = 0, zdobyte = 0, wygrane = 0,
		ulep = {}, koty = {}, talia = {}, ksiega = {}, otwarte = {}, licznik = {}, przedmioty = {}, przedmiot = nil, pchniecia = 0, bezPolki = 0,
		dzien = { nr = 0, data = 0 }, prezenty = { data = 0, ile = 0 }, kody = {}, darmowe = {}, karnety = {}, szczescieDo = 0,
		oferta = { data = 0, kot = "chef", pudlo = 2, kupiony = false },
		ostatnio = 0, czas = 0, wstep = false, krok = 1, swiat = 1, przyj = 0, pary = {}, misje = { data = 0, runda = 0, l = {} }, sen = { naj = 0, dzien = 0, ile = 0 }, ustaw = { muzyka = true, dzwiek = true, auto = false, najlepsze = true },
	}
end
-- moce zebrane we śnie { [numer mocy] = ile razy } → mnożniki dla Bitwy
local DODAJE = { kryt = true, aura = true, slabosc = true, limit = true, wstaje = true, szalT = true }
function R.moceSnu(moce)
	local mn: any = { klDmg = {}, klHp = {} }
	for i, ile in moce do
		for k, v in D.MOCE[i].x do
			for _ = 1, ile do
				if k == "klDmg" or k == "klHp" then mn[k][v[1]] = (mn[k][v[1]] or 1) * v[2]
				elseif k == "mega" then mn.mega = v
				elseif DODAJE[k] then mn[k] = (mn[k] or 0) + v
				else mn[k] = (mn[k] or 1) * v end
			end
		end
	end
	return mn
end
-- trzy różne moce do wyboru; moce klas tylko dla klas z talii, moc par tylko gdy w talii jest para
function R.losujMoce(talia, moce, lepsze: boolean, los)
	local klasy, idy, para = {}, {}, false
	for _, k in talia do local id = R.rozbij(k); idy[id] = true; klasy[D.koty[id].klasa] = true end
	for _, p in D.pary do if idy[p.a] and idy[p.b] then para = true end end
	local szanse, w = D.SEN.szanse[if lepsze then 2 else 1], {}
	for _ = 1, 3 do
		local x = los() * 100
		for rz = (if x < szanse[3] then 3 elseif x < szanse[3] + szanse[2] then 2 else 1), 1, -1 do
			local pula = {}
			for i, m in D.MOCE do
				if m.rz == rz and (not m.kl or klasy[m.kl]) and (m.id ~= "para" or para) and (moce[i] or 0) < (m.maks or 99) and not table.find(w, i) then table.insert(pula, i) end
			end
			if #pula > 0 then table.insert(w, pula[floor(los() * #pula) + 1]); break end
		end
	end
	return w
end
-- piętro snu jako opcje bitwy (B.nowa); ryb1 = rybki ze zwykłej bazy, do której doszedł gracz
function R.pietroSnu(pr, run, ryb1: number): any
	local mn: any = R.moceSnu(run.moce)
	return {
		etap = run.wariant * 1000 + run.pietro, sila = R.sila(pr), limit = min(D.SEN.tlum, R.limit(pr) + (mn.limit or 0)), regen = R.regen(pr) * (mn.regen or 1),
		mnoz = mn, energia = D.ENERGIA.max * 0.8, szal = run.szal, zloty = 0,
		rybki = ryb1 * D.SEN.rybki * (1 + D.SEN.rosnie * run.pokonane) * run.x * (mn.rybki or 1),
	}
end
function R.lvl(pr, id: string): number
	return pr.ulep[id] or 0
end
function R.ulep(id: string)
	for _, u in D.ulepszenia do if u.id == id then return u end end
	return nil
end
function R.cenaUlepszenia(id: string, lvl: number): number
	local u: any = R.ulep(id)
	local c = u.cena * u.wzrost ^ lvl
	local z = 10 ^ max(0, floor(math.log10(c)) - 2)
	return floor(c / z + 0.5) * z
end

------------------------------------------------------------------ pełne zestawy: koty z jednego pudła w jednej odmianie
function R.komplet(pr, nr: number, war: number): (number, number)
	local mam = 0
	for _, q in D.skrzynki[nr].koty do if pr.ksiega[q.kot .. war] then mam += 1 end end
	return mam, #D.skrzynki[nr].koty
end
function R.komplety(pr): number
	local n = 0
	for nr = 1, #D.skrzynki do
		for war = 1, #D.odmiany do local a, b = R.komplet(pr, nr, war); if a == b then n += 1 end end
	end
	return n
end

------------------------------------------------------------------ siła gracza
function R.sila(pr): number
	return 1.12 ^ R.lvl(pr, "sila") * D.ZYCIA.moc ^ pr.zycia * (1 + D.KOMPLET.sila * R.komplety(pr))
end
function R.limit(pr): number
	return D.ARMIA0 + R.lvl(pr, "armia") + (if pr.karnety.wiecej then 6 else 0)
end
function R.regen(pr): number
	return D.ENERGIA.regen * (1 + 0.07 * R.lvl(pr, "energia"))
end
function R.przedmiot(pr)
	for _, x in D.przedmioty do if x.id == pr.przedmiot then return x end end
	return nil
end
-- poziom przedmiotu = ile takich samych sztuk spadło z półki
function R.lvlPrzedmiotu(pr, id: string): number return min(D.POLKA.maks, pr.przedmioty[id] or 0) end
function R.mocPrzedmiotu(pr, x): number return x.moc * (1 + D.POLKA.poziom * max(0, R.lvlPrzedmiotu(pr, x.id) - 1)) end
function R.bohaterDmg(pr): number
	local p = R.przedmiot(pr)
	return D.BOHATER.dmg * 1.14 ^ R.lvl(pr, "pazury") * D.ZYCIA.moc ^ pr.zycia * (if p then R.mocPrzedmiotu(pr, p) else 1)
end
function R.bohaterHp(pr): number
	return D.BOHATER.hp * 1.14 ^ R.lvl(pr, "pazury") * D.ZYCIA.moc ^ pr.zycia
end
function R.bohaterPred(pr): number
	return D.BOHATER.pred + 0.8 * R.lvl(pr, "szybkosc")
end
function R.mnoznikRybek(pr): number
	return (1 + 0.1 * R.lvl(pr, "rybki")) * D.ZYCIA.rybki ^ pr.zycia * (if pr.karnety.rybki2 then 2 else 1) * (if pr.karnety.vip then 1.25 else 1) * (1 + D.ZNAJOMI.naOsobe * min(D.ZNAJOMI.maks, pr.przyj or 0)) * (1 + D.KOMPLET.rybki * R.komplety(pr))
end
-- trzy różne misje na daną rundę dnia; te same dla tego samego gracza, dnia i rundy
function R.noweMisje(pr, uid: number, dzien: number, runda: number)
	local x = (uid % 1000003) * 31 + dzien * 7919 + runda * 104729 + 1
	local function los(n: number): number x = x * 48271 % 2147483647; return x % n + 1 end
	los(9)
	local prog = min(3, (if pr.rekord < 3 then 1 elseif pr.rekord < 10 then 2 else 3) + (if runda > 2 then 1 else 0))
	local l, juz = {}, {}
	while #l < 3 do
		local m = D.MISJE[los(#D.MISJE)]
		-- na sam początek tylko to, co nowy gracz i tak robi
		if not juz[m.id] and not (pr.rekord < 1 and (m.id == "szal" or m.id == "seria")) then
			juz[m.id] = true
			table.insert(l, { id = m.id, cel = m.ile[prog], ile = 0, wziete = false })
		end
	end
	pr.misje = { data = dzien, runda = runda, l = l }
end
-- kot dnia: ten sam przez cały dzień, z jednego z dwóch pudeł przed graczem, czyli lepszy niż wszystko, co może teraz wylosować
function R.nowaOferta(pr, dzien: number)
	local nr = 1
	for i = 1, #D.skrzynki do if R.odblokowana(pr, i) then nr = i end end
	nr = min(#D.skrzynki, nr + 1)
	local nowe, wsz = {}, {}
	for i = nr, min(#D.skrzynki, nr + 1) do
		for j = 3, #D.skrzynki[1].koty do
			local q = D.skrzynki[i].koty[j]
			if q and D.KOT_DNIA.produkt[D.koty[q.kot].rzadkosc] then
				local x = { data = dzien, kot = q.kot, pudlo = i, kupiony = false }
				table.insert(wsz, x)
				if not pr.ksiega[q.kot .. D.KOT_DNIA.odmiana] then table.insert(nowe, x) end
			end
		end
	end
	local l = if #nowe > 0 then nowe else wsz
	pr.oferta = l[dzien * 7 % #l + 1]
end
function R.produktOferty(o): string return D.KOT_DNIA.produkt[D.koty[o.kot].rzadkosc] end
function R.szczescie(pr, teraz: number?, serwer: number?): number
	local s = 1 + 0.06 * R.lvl(pr, "szczescie")
	if pr.karnety.luck2 then s *= 2 end
	if pr.karnety.vip then s *= 1.25 end
	if teraz and pr.szczescieDo > teraz then s *= 2 end
	return s * (serwer or 1)
end

------------------------------------------------------------------ wydarzenia serwera: które trwa albo będzie następne i ile sekund zostało
function R.wydarzenie(teraz: number, start: number?)
	local W = D.WYDARZENIA
	local t = teraz - (start or 0)
	if t < 0 then return W.lista[1], false, -t end
	local k = floor(t / W.co)
	local r = t - k * W.co
	if r < W.trwa then return W.lista[k % #W.lista + 1], true, W.trwa - r end
	return W.lista[(k + 1) % #W.lista + 1], false, W.co - r
end

-- najazd Króla: co robi po t sekundach (nil = stoi), ile ta faza jeszcze potrwa i ile trwa cała
function R.fazaKrola(t: number): (string?, number, number)
	local N = D.NAJAZD
	if t < N.start then return "spada", N.start - t, N.start end
	local u = (t - N.start) % N.okno
	if u < 6 then return nil, 6 - u, 6 end
	if u < 7.2 then return "wdech", 7.2 - u, 1.2 end
	if u < 8.6 then return "ssie", 8.6 - u, 1.4 end
	return "kaszel", N.okno - u, N.okno - 8.6
end
function R.punktyRzutu(id: string, war: number, faza: string?): number
	return D.NAJAZD.pkt[D.koty[id].rzadkosc] * D.NAJAZD.odmiany[war] * (if faza == "kaszel" then 2 else 1)
end

------------------------------------------------------------------ klucze kotów: „box:2:1” = Box Cat, dwie gwiazdki, zwykły
function R.klucz(id: string, gw: number, war: number): string
	return id .. ":" .. gw .. ":" .. war
end
function R.rozbij(k: string): (string, number, number)
	local a, g, w = string.match(k, "^(%w+):(%d):(%d)$")
	return a or "box", tonumber(g) or 0, tonumber(w) or 1
end
function R.moc(id: string, gw: number, war: number): number
	local k = D.koty[id]
	return (k.hp / 10 + k.dmg / k.tempo) * D.GWIAZDKA ^ gw * D.odmiany[war].moc
end
function R.mocKlucza(k: string): number
	return R.moc(R.rozbij(k))
end
-- siła całej drużyny do pokazania jedną liczbą
function R.mocArmii(pr): number
	local s = 0
	for _, k in pr.talia do s += R.mocKlucza(k) end
	return floor(s * R.sila(pr) + 0.5)
end

------------------------------------------------------------------ szanse: szczęście x5 daje rzadkim kotom dokładnie pięć razy więcej
-- Liczymy od najrzadszego, a miejsce oddają te najczęstsze. Dzielenie wszystkich po równo zjadałoby całe szczęście powyżej 2,6x.
local function wagi(l, szczescie: number)
	local w, zostalo = table.create(#l, 0), 1
	for i = #l, 2, -1 do
		w[i] = min(zostalo * 0.92, szczescie / l[i].szansa)
		zostalo -= w[i]
	end
	w[1] = zostalo
	return w
end
function R.szanse(nr: number, szczescie: number) return wagi(D.skrzynki[nr].koty, szczescie) end
function R.losujKota(nr: number, szczescie: number, los: () -> number): (string, number)
	local w = R.szanse(nr, szczescie)
	local x, n = los(), #w
	for i = n, 1, -1 do
		if x < w[i] then return D.skrzynki[nr].koty[i].kot, w[i] end
		x -= w[i]
	end
	return D.skrzynki[nr].koty[1].kot, w[1]
end
function R.losujOdmiane(szczescie: number, los: () -> number): number
	local x = los()
	local t, z = szczescie / D.odmiany[3].szansa, szczescie / D.odmiany[2].szansa
	if x < t then return 3 elseif x < t + z then return 2 end
	return 1
end
-- półka: szanse przedmiotów przy danym szczęściu (jak w pudłach) i jeden kubek
function R.szansePolki(szczescie: number) return wagi(D.przedmioty, szczescie) end
function R.losujPrzedmiot(szczescie: number, los: () -> number)
	local w = R.szansePolki(szczescie)
	local x = los()
	for i = #w, 1, -1 do
		if x < w[i] then return D.przedmioty[i] end
		x -= w[i]
	end
	return D.przedmioty[1]
end

------------------------------------------------------------------ kolekcja
function R.dodaj(pr, id: string, war: number, gw: number?): boolean
	local k = R.klucz(id, gw or 0, war)
	pr.koty[k] = (pr.koty[k] or 0) + 1
	local nowy = not pr.ksiega[id .. war]
	pr.ksiega[id .. war] = true
	return nowy
end
-- kot z pudła: trzeci taki sam od razu daje gwiazdkę (a trzecia taka sama gwiazdka następną).
-- Zwraca: czy nowy w księdze, która to sztuka (1..3), ile gwiazdek po połączeniu (0 = bez połączenia)
function R.zPudla(pr, id: string, war: number): (boolean, number, number)
	local nowy = R.dodaj(pr, id, war)
	local ile, gw = pr.koty[R.klucz(id, 0, war)], 0
	while gw < D.GWIAZDKI and (pr.koty[R.klucz(id, gw, war)] or 0) >= D.DO_LACZENIA do
		local a, b = R.klucz(id, gw, war), R.klucz(id, gw + 1, war)
		pr.koty[a] -= D.DO_LACZENIA
		if pr.koty[a] <= 0 then
			pr.koty[a] = nil
			local i = table.find(pr.talia, a)
			if i then pr.talia[i] = b end
		end
		pr.koty[b] = (pr.koty[b] or 0) + 1
		gw += 1
	end
	return nowy, min(ile, D.DO_LACZENIA), gw
end
-- łączy, co się da: trzy takie same dają gwiazdkę. Zwraca listę { klucz nowego kota, ile }
function R.polacz(pr)
	local wynik = {}
	for gw = 0, D.GWIAZDKI - 1 do
		for _, id in D.kolejnosc do
			for war = 1, #D.odmiany do
				local k = R.klucz(id, gw, war)
				local n = pr.koty[k] or 0
				if n >= D.DO_LACZENIA then
					local ile = floor(n / D.DO_LACZENIA)
					local wyzej = R.klucz(id, gw + 1, war)
					pr.koty[k] = n - ile * D.DO_LACZENIA
					if pr.koty[k] == 0 then pr.koty[k] = nil end
					pr.koty[wyzej] = (pr.koty[wyzej] or 0) + ile
					table.insert(wynik, { wyzej, ile })
				end
			end
		end
	end
	return wynik
end
-- najlepsza talia: mocne koty różnych klas. Druga sztuka tej samej klasy liczy się mniej, a leczący i wzmacniacz więcej, niż widać po ich ciosach
function R.najlepszaTalia(pr)
	local naj = {} -- najmocniejsza sztuka każdego kota
	for k, n in pr.koty do
		if n > 0 then
			local id = R.rozbij(k)
			local m = R.mocKlucza(k)
			local q = naj[id]
			if not q or m > q.m or (m == q.m and k < q.k) then naj[id] = { k = k, id = id, m = m, kl = D.koty[id].klasa } end
		end
	end
	local t, klasy = {}, {}
	while #t < D.TALIA do
		local w, ocena = nil, 0
		for id, q in naj do
			local o = q.m * 0.6 ^ (klasy[q.kl] or 0) * (if q.kl == "leczy" or q.kl == "wzmacnia" then 1.9 else 1)
			if o > ocena or (o == ocena and w and q.k < w.k) then w, ocena = q, o end
		end
		if not w then break end
		naj[w.id] = nil
		klasy[w.kl] = (klasy[w.kl] or 0) + 1
		table.insert(t, w.k)
	end
	-- w pasku najpierw najtańsze: ręka szybko się uczy, gdzie co jest
	table.sort(t, function(a, b)
		local x, y = D.koty[R.rozbij(a)].koszt, D.koty[R.rozbij(b)].koszt
		if x ~= y then return x < y end
		return a < b
	end)
	return t
end
function R.poprawTalie(pr)
	local t, juz = {}, {}
	for _, k in pr.talia do
		local id = R.rozbij(k)
		if (pr.koty[k] or 0) > 0 and not juz[id] and #t < D.TALIA then juz[id] = true; table.insert(t, k) end
	end
	if #t == 0 then t = R.najlepszaTalia(pr) end
	pr.talia = t
end
-- rybki na sekundę od kotów śpiących w domu (dziesięć najmocniejszych)
function R.dochod(pr): number
	local l = {}
	for k, n in pr.koty do for _ = 1, min(n, 10) do table.insert(l, R.mocKlucza(k)) end end
	table.sort(l, function(a, b) return a > b end)
	local s = 0
	for i = 1, min(10, #l) do s += l[i] end
	-- moc kotów rośnie wolniej niż nagrody za bazy, więc od dwudziestej bazy pilnuje tego druga część: noc snu to zawsze kilkadziesiąt wygranych
	return max(s * 0.0022, D.SKALA.ryb * D.SKALA.rybX ^ (max(1, pr.rekord) - 1) * 0.0008) * (1 + 0.15 * R.lvl(pr, "drzemka")) * R.mnoznikRybek(pr)
end
function R.maksSen(pr): number -- sekundy zarobku bez gracza
	return 2 * 3600 + 900 * R.lvl(pr, "drzemka")
end
function R.odblokowana(pr, nr: number): boolean
	return pr.rekord >= D.skrzynki[nr].baza
end
function R.doZycia(pr): number
	return D.ZYCIA.baza + D.ZYCIA.coBaz * pr.zycia
end
function R.mozeZycie(pr): boolean
	return pr.zycia < D.ZYCIA.max and pr.etap > R.doZycia(pr)
end
function R.odrodz(pr): boolean
	if not R.mozeZycie(pr) then return false end
	pr.zycia += 1
	pr.rybki, pr.etap = 0, 1
	pr.ulep = { szczescie = pr.ulep.szczescie, szybkosc = pr.ulep.szybkosc }
	return true
end

------------------------------------------------------------------ co teraz najbardziej wzmocni gracza (rada po przegranej)
-- ile ulepszeń walki można kupić za to, co gracz ma teraz
local WALKA = { "sila", "armia", "pazury", "energia" }
function R.ileUlepszen(pr): number
	local r, l, ile = pr.rybki, {}, 0
	for _, id in WALKA do l[id] = R.lvl(pr, id) end
	while ile < 99 do
		local naj, c = nil, math.huge
		for _, id in WALKA do
			if l[id] < (R.ulep(id) :: any).max then
				local q = R.cenaUlepszenia(id, l[id])
				if q < c then naj, c = id, q end
			end
		end
		if not naj or c > r then break end
		r -= c
		l[naj] += 1
		ile += 1
	end
	return ile
end
-- porazki = przegrane z rzędu na tej samej bazie, postep = 0..1.
-- Zwraca "zycie" | "talia" | "darmowe" | "ulep" | "pudlo" | nil oraz liczbę (przy „pudlo” numer pudła).
-- Życie jest pierwsze i od razu po porażce. Symulacja (testy/tempo.luau, zycia=1,po=…): brane po jednej porażce daje całą grę w 4,5 h i 10 porażek,
-- po trzech 6 h i 45 porażek, a gracz, który nie bierze go wcale, stoi na bazie 29 całymi godzinami.
function R.najlepszyRuch(pr, porazki: number, postep: number): (string?, number)
	if R.mozeZycie(pr) and (porazki >= 2 or postep <= 0.8) then return "zycie", 0 end
	if pr.ustaw and pr.ustaw.najlepsze == false then
		local naj, moja = 0, 0
		for _, k in R.najlepszaTalia(pr) do naj += R.mocKlucza(k) end
		for _, k in pr.talia do moja += R.mocKlucza(k) end
		if naj > moja * 1.3 then return "talia", 0 end
	end
	local naj = 1
	for nr = 1, #D.skrzynki do if R.odblokowana(pr, nr) then naj = nr end end
	-- darmowe pudła liczą się tylko z dwóch najnowszych: starsze nie dadzą mocniejszego kota
	local ile = 0
	for nr = max(1, naj - 1), naj do ile += pr.darmowe[D.skrzynki[nr].id] or 0 end
	if ile > 0 then return "darmowe", ile end
	ile = R.ileUlepszen(pr)
	if ile > 0 then return "ulep", ile end
	if pr.rybki >= D.skrzynki[naj].cena then return "pudlo", naj end
	return nil, 0
end

return R
