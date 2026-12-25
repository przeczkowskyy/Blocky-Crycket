-- Gra za rozsądnego gracza wieloma ziarnami i liczy, kiedy co osiąga. Używa prawdziwych akcji serwera (Akcje.luau), więc przy okazji
-- sprawdza, czy serwer nie przycina uczciwemu graczowi szczęścia.
local K, W = require(RS.Crycket.Katalog), require(RS.Crycket.Wzory)
local Stan, Akcje = require(SERWER.Stan), require(SERWER.Akcje)
local ZIARNA, GODZIN = tonumber(ARG[1]) or 60, tonumber(ARG[2]) or 12
local TYLKO = ARG[3] -- "tempo": bez porównania stylów gry

---------------------------------------------------------------- założenia o graczu
local STRZAL, KAPSULA, POWROT = 9, 6, 2 -- sekundy: animacja strzału, losowanie zwierzaka, ustawienie się do nowego biegu
local WEJSCIE, SKLEP, KARTA = 5, 10, 3 -- przejście między lobby a strefą, dojście do sklepu, jeden zakup
local POCZATEK = 20 -- rozglądanie się po wejściu do gry
local NOTES = 7 -- otwarcie notatnika
local STRATA = { trawa = 0.18, pustynia = 0.28, candy = 0.36 } -- szansa, że w jednym biegu obrońca wykopie piłkę graczowi bez butów
local POTKNIECIE = 1.12 -- wybicia i omijanie wydłużają bieg

local function godzina(t) return if t < 5400 then string.format("%.1f min", t / 60) else string.format("%.1f h", t / 3600) end
local function mediana(l, q)
	if #l == 0 then return nil end
	table.sort(l)
	return l[math.clamp(math.ceil(#l * (q or 0.5)), 1, #l)]
end

-- styl: { trening = jaka część czasu to trening (gdy siła jest potrzebna), ulamek = przy jakiej części szczęścia strzela, buty, strefa = najdalsza }
local function gra(ziarno, styl, koniec)
	local los = losowe(ziarno)
	local g = Stan.nowy(los)
	local s = g.stan
	local t = 0
	local kiedy, zakupy, wykres = {}, {}, {}
	local treningu, biegu, przyciete, zarobione, wStrefie = 0, 0, 0, 0, nil
	local nastWykres = 60
	-- za ile minut dochodu jest najtańsza rzecz, która coś daje (notatnik: gdy ma choć 3% na lepszy skill)
	local function najblizej()
		local naj = math.huge
		for _, x in K.BUTY do if not s.buty[x.id] then naj = math.min(naj, x.cena) end end
		for _, x in K.BRAMKI do if not s.bramki[x.id] then naj = math.min(naj, x.cena) end end
		for _, n in K.NOTATNIKI do
			local suma, dobre = 0, 0
			for id, w in n.szanse do
				suma += w
				if K.wg.SKILLE[id].nr > K.wg.SKILLE[s.skill].nr then dobre += w end
			end
			if dobre / suma >= 0.03 then naj = math.min(naj, n.cena) end
		end
		return naj / math.max(s.dochod, 0.1) / 60
	end
	local function mija(dt)
		t += dt
		zarobione += s.dochod * dt
		Stan.plyn(g, dt)
		while t >= nastWykres do
			table.insert(wykres, { t = nastWykres, sila = W.silaRazem(s), dochod = s.dochod, zarobione = zarobione, czeka = najblizej(), strefa = wStrefie or "-", monety = s.monety, skill = s.skill, bramka = s.bramka, but = s.but })
			nastWykres += 60
		end
	end
	local function raz(co) if not kiedy[co] then kiedy[co] = t end end
	local function akcja(...)
		table.clear(g.tempo) -- symulacja skacze w czasie, tempo sprawdzają testy
		return Akcje.wykonaj(g, t, ...)
	end
	local function trenuj(sek)
		local n = math.max(1, math.floor(sek / K.TRENING.odstep))
		for _ = 1, n do
			mija(K.TRENING.odstep)
			table.clear(g.tempo)
			Akcje.kop(g, t)
		end
		treningu += n * K.TRENING.odstep
	end
	local function najdalsza()
		local w
		for _, x in K.STREFY do
			if W.silaRazem(s) >= x.sila and not (styl.strefa and x.nr > K.wg.STREFY[styl.strefa].nr) then w = x end
		end
		return w
	end
	local function bieg()
		local x = najdalsza()
		if not x then return trenuj(20) end
		local od = t
		if wStrefie ~= x.id then
			mija(WEJSCIE)
			akcja("strefa", x.id)
			wStrefie = x.id
		end
		local v = W.szybkosc(s)
		local ulamek = styl.ulamek or 1
		while true do
			local pelny = x.droga * ulamek / v * POTKNIECIE
			if los:NextNumber() < STRATA[x.id] * ulamek * (K.GRACZ.szybkosc / v) ^ 1.5 then
				mija(pelny * (0.3 + 0.7 * los:NextNumber()) + 1.5) -- wykopana: od początku strefy
			else
				mija(pelny)
				break
			end
		end
		local chce = W.nabite(x, x.droga * ulamek)
		mija(1)
		local _, w = akcja("strzal", chce)
		if w.nabite < chce - 1e-6 then przyciete += 1 end
		mija(STRZAL + POWROT)
		if w.gol then
			mija(KAPSULA)
			raz("gol " .. x.id)
			if #s.plecak > 0 then
				akcja("zagroda", "najlepsze")
				while #s.plecak > 0 do akcja("zagroda", "sprzedaj", s.plecak[1].uid) end
			end
		end
		biegu += t - od
	end
	-- najtańsze ulepszenie; notatnik kosztuje cenę i czas otwierania, podzielone przez szansę na lepszy skill
	local otwarte = 0 -- w tej wizycie w sklepie
	local function cel()
		local lepszy, cena
		local function kandydat(sklep, x, c)
			if not cena or c < cena then lepszy, cena = { sklep, x }, c end
		end
		local function drabina(lista, sklep, moc, teraz)
			local wybor
			for _, x in lista do
				if x[moc] > teraz and (not wybor or x.cena <= s.monety) then wybor = x end -- najlepsze z tych, na które go stać, inaczej następne
			end
			if wybor then kandydat(sklep, wybor, wybor.cena) end
		end
		drabina(K.BRAMKI, "bramki", "kop", K.wg.BRAMKI[s.bramka].kop)
		if styl.buty ~= false then drabina(K.BUTY, "buty", "szybkosc", if s.but then K.wg.BUTY[s.but].szybkosc else 0) end
		local mam = K.wg.SKILLE[s.skill].nr
		for _, n in K.NOTATNIKI do
			local suma, dobre = 0, 0
			for id, w in n.szanse do
				suma += w
				if K.wg.SKILLE[id].nr > mam then dobre += w end
			end
			if dobre > 0 and otwarte < 4 then kandydat("notatniki", n, (n.cena + (NOTES + KARTA) * s.dochod) * suma / dobre) end
		end
		return lepszy
	end
	local function kupuj()
		local bylem = false
		otwarte = 0
		while true do
			local c = cel()
			if not c or c[2].cena > s.monety then return end
			if not bylem then mija(SKLEP) end
			bylem, wStrefie = true, nil
			mija(KARTA)
			local ok, w = akcja("kup", c[1], c[2].id)
			assert(ok, w)
			raz(c[2].id)
			raz(c[1])
			table.insert(zakupy, { t = t, id = c[2].id })
			if c[1] == "notatniki" then
				otwarte += 1
				mija(NOTES)
				local _, wynik = akcja("otworzNotatnik", 1)
				raz("skill " .. wynik.skill)
				if K.wg.SKILLE[wynik.skill].nr > K.wg.SKILLE[s.skill].nr then akcja("zaloz", "skille", wynik.skill) end
			end
		end
	end

	mija(POCZATEK)
	while t < koniec do
		kupuj()
		local x = najdalsza()
		local ostatnia = x and x.nr == #K.STREFY or (x and styl.strefa == x.id)
		if not x then
			trenuj(math.min(30, math.ceil((K.STREFY[1].sila - W.silaRazem(s)) / W.zaKopniecie(s)) * K.TRENING.odstep))
		elseif #s.zagroda < 3 and styl.trening < 1 then
			bieg()
		elseif not ostatnia and treningu < styl.trening * (treningu + biegu) then
			trenuj(40)
		else
			if styl.trening >= 1 and kiedy["gol trawa"] then trenuj(40) else bieg() end
		end
	end
	return { kiedy = kiedy, zakupy = zakupy, wykres = wykres, przyciete = przyciete, stan = s }
end

local function wiele(styl, koniec, ziarna)
	local w = {}
	for z = 1, ziarna or ZIARNA do w[z] = gra(z * 7919, styl, koniec) end
	return w
end
local function kiedy(gry, co, q) -- mediana z tych, którym się udało, i ilu
	local l = {}
	for _, r in gry do if r.kiedy[co] then table.insert(l, r.kiedy[co]) end end
	return mediana(l, q), #l
end

---------------------------------------------------------------- tempo
local DOBRY = { trening = 0.4 }
local gry = wiele(DOBRY, GODZIN * 3600)
print(string.format("TEMPO: %d gier po %d h, trening %d%% czasu, póki siła jest potrzebna\n", ZIARNA, GODZIN, DOBRY.trening * 100))
print("co                     co dziesiąty    mediana      najwolniejsi 10%   ilu")
local lista = { "gol trawa", "buty", "bramka02", "notatniki", "gol pustynia", "gol candy" }
for _, x in K.BUTY do table.insert(lista, x.id) end
for _, x in K.BRAMKI do if x.cena > 0 and x.id ~= "bramka02" then table.insert(lista, x.id) end end
for _, x in K.NOTATNIKI do table.insert(lista, x.id) end
for _, x in K.SKILLE do if not x.zawsze then table.insert(lista, "skill " .. x.id) end end
for _, co in lista do
	local m, ile = kiedy(gry, co)
	if m then print(string.format("%-22s %-15s %-12s %-18s %d", co, godzina(kiedy(gry, co, 0.1)), godzina(m), godzina(kiedy(gry, co, 0.9)), ile)) else print(co, "nikt") end
end

print("\nminuta   siła        monety/s    strefa     (mediany; strefa z pierwszej gry)   ostatni zakup w pierwszej grze")
for _, m in { 1, 2, 3, 5, 8, 12, 20, 30, 45, 60, 90, 120, 150, 180, 240, 300, 420, 600, 720 } do
	if m <= GODZIN * 60 then
		local sila, dochod = {}, {}
		for i, r in gry do sila[i], dochod[i] = r.wykres[m].sila, r.wykres[m].dochod end
		local ost = "-"
		for _, z in gry[1].zakupy do if z.t <= m * 60 then ost = z.id end end
		print(string.format("%-8d %-11s %-11s %-10s %-34s %s", m, require(RS.Crycket.Liczby).skrot(mediana(sila)), require(RS.Crycket.Liczby).skrot(mediana(dochod)), gry[1].wykres[m].strefa, "", ost))
	end
end

print("\nza ile minut stać go na najtańszą użyteczną rzecz (mediana / 90% chwil), i ile rzeczy kupuje w tym czasie jedna gra")
for _, okno in { { 2, 10 }, { 10, 30 }, { 30, 60 }, { 60, 120 }, { 120, 180 }, { 180, 300 }, { 300, 420 }, { 420, 600 } } do
	if okno[2] <= GODZIN * 60 then
		local czeka, n = {}, 0
		for _, r in gry do
			for m = okno[1], okno[2] do table.insert(czeka, r.wykres[m].czeka) end
			for _, z in r.zakupy do if z.t >= okno[1] * 60 and z.t < okno[2] * 60 then n += 1 end end
		end
		print(string.format("%4d–%-4d min  %5.1f / %5.1f min   zakupów: %.1f", okno[1], okno[2], mediana(czeka), mediana(czeka, 0.9), n / #gry))
	end
end
local prz = 0
for _, r in gry do prz += r.przyciete end
print("\nstrzały, którym serwer niesłusznie obciął szczęście: " .. prz)
if TYLKO == "tempo" then return end

---------------------------------------------------------------- style gry
print("\nSTYL GRY (mediana; ilu z " .. math.ceil(ZIARNA / 2) .. " zdążyło w 5 h)                pustynia            candy               zarobione w 1 h / 3 h / 5 h")
local function styl(nazwa, x)
	local r = wiele(x, 5 * 3600, math.ceil(ZIARNA / 2))
	local a, na = kiedy(r, "gol pustynia")
	local b, nb = kiedy(r, "gol candy")
	local d1, d3, d5 = {}, {}, {}
	for i, q in r do d1[i], d3[i], d5[i] = q.wykres[60].zarobione, q.wykres[180].zarobione, q.wykres[299].zarobione end
	local function f(m, n) return if m then godzina(m) .. " (" .. n .. ")" else "nikt" end
	print(string.format("%-62s %-19s %-19s %s / %s / %s", nazwa, f(a, na), f(b, nb), require(RS.Crycket.Liczby).skrot(mediana(d1)), require(RS.Crycket.Liczby).skrot(mediana(d3)), require(RS.Crycket.Liczby).skrot(mediana(d5))))
end
styl("samo boisko (trening tylko do pierwszego bramkarza)", { trening = 0 })
for _, f in { 0.2, 0.4, 0.6, 0.8 } do styl("trening " .. f * 100 .. "%", { trening = f }) end
styl("samo stanie i kopanie po pierwszym golu", { trening = 1 })
styl("trening 40%, nigdy nie kupuje butów", { trening = 0.4, buty = false })
for _, u in { 0, 0.25, 0.5, 0.75 } do styl("trening 40%, strzela przy " .. u * 100 .. "% szczęścia", { trening = 0.4, ulamek = u }) end
styl("trening 40%, zostaje na trawie", { trening = 0.4, strefa = "trawa" })
styl("trening 40%, zostaje na pustyni", { trening = 0.4, strefa = "pustynia" })
