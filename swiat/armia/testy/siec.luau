-- Migawka: koduj → dekoduj w prawdziwej bitwie, na każdej bazie i z każdym kotem; plus łączenie i szanse
local D = require("../gra/wspolne/Dane")
local R = require("../gra/wspolne/Rachunki")
local B = require("../gra/wspolne/Bitwa")
local S = require("../gra/wspolne/Siec")
math.randomseed(4)
local maks, n = 0, 0
local zd = {} -- ile razy zaszło każde zdarzenie: nowa sztuczka bez śladu tutaj = nie działa
for etap = 1, D.OSTATNI do
	for i = 1, #D.kolejnosc, 5 do
		local t = {}
		for j = 0, 4 do table.insert(t, { id = D.kolejnosc[(i + j - 1) % #D.kolejnosc + 1], gw = j, war = j % 3 + 1 }) end
		local b = B.nowa({ etap = etap, talia = t, sila = 1.42 ^ etap, limit = 36, regen = 4 })
		local h = b:bohater(7, 4, 0); h.max, h.hp, h.dmg = 500, 500, 20 * 1.6 ^ etap
		h.rzecz = D.przedmioty[(etap + i) % #D.przedmioty + 1].id
		b:oddzial()
		while not b.koniec do
			local c = b:celBudynek(h)
			if c then h.p += math.clamp(c.p - 7 - h.p, -2.4, 2.4) end
			b:bohater(7, h.p, h.b)
			b:cios(7); b:wyslij(math.random(5)); if b.szal >= 100 then b:szalStart() end
			b:krok(0.1)
			local u = S.koduj(b, 3, 7)
			maks = math.max(maks, buffer.len(u)); n += 1
			local m = S.dekoduj(u)
			assert(m.tor == 3 and #m.koty == #b.koty and #m.wrogowie == #b.wrogowie and #m.budynki == #b.budynki)
			for q, k in b.koty do
				local w = m.koty[q]
				assert(w.id == k.id and w.kot == k.kot and w.war == k.war and w.gw == k.gw and w.stan == k.stan and w.ciosy == k.ciosy and w.lvl == k.lvl and math.abs(w.p - math.max(0, k.p)) < 0.01 and math.abs(w.b - k.b) < 0.1)
			end
			for q, x in b.wrogowie do local w = m.wrogowie[q]; assert(w.id == x.id and w.co == x.co and w.stan == x.stan and w.ciosy == x.ciosy) end
			for _, z in b.zd do local k = if z[1] == "strzal" or z[1] == "rzecz" then z[1] .. " " .. z[3] else z[1]; zd[k] = (zd[k] or 0) + 1 end
			for q, x in b.budynki do local w = m.budynki[q]; assert(w.id == x.id and (w.hp > 0) == (x.hp > 0) and w.faza == x.faza and w.ogl == (x.ogl > 0) and w.sen == ((x.sen or 0) > 0) and w.ser == ((x.ser or 0) > 0) and w.slaby == x.slaby and (w.tarcza > 0) == ((x.tarcza or 0) > 0)) end
			table.clear(b.zd); table.clear(b.traf)
		end
	end
end
-- słaba armia przegrywa: taco raz wstaje, kot z donutem przepuszcza strzały
do
	local b = B.nowa({ etap = 12, talia = { { id = "taco", gw = 0, war = 1 }, { id = "donut", gw = 0, war = 1 } }, sila = 0.02, limit = 10, regen = 4 })
	b:oddzial()
	while not b.koniec do b:wyslij(math.random(2)); b:krok(0.1); for _, z in b.zd do zd[z[1]] = (zd[z[1]] or 0) + 1 end; table.clear(b.zd); table.clear(b.traf) end
	assert(b.koniec == "przegrana")
end
-- zwykła, nie za silna armia: mini-bossowie zdążą pokazać swoje cechy (wołanie potworów, tarcza, złość)
for etap = 3, D.OSTATNI do
	if D.etapy[etap].mini then
		local b = B.nowa({ etap = etap, talia = { { id = "box", gw = 0, war = 1 }, { id = "loaf", gw = 0, war = 1 }, { id = "nurse", gw = 0, war = 1 } }, sila = 0.55 * D.SKALA.silaX ^ (etap - 1), limit = 14, regen = 2 })
		b:oddzial()
		while not b.koniec do
			b:wyslij(math.random(3)); b:krok(0.1)
			assert(#b.wrogowie <= 20)
			for _, z in b.zd do zd[z[1]] = (zd[z[1]] or 0) + 1 end
			table.clear(b.zd); table.clear(b.traf)
		end
	end
end
-- szanse sumują się do 1 przy każdym szczęściu; trzy takie same dają gwiazdkę
for nr = 1, #D.skrzynki do for _, l in { 1, 2, 5, 60, 5000 } do local s = 0; for _, w in R.szanse(nr, l) do assert(w >= 0); s += w end; assert(math.abs(s - 1) < 1e-9) end end
local pr = R.nowyProfil(); for _ = 1, 10 do R.dodaj(pr, "box", 1) end; R.polacz(pr)
assert(pr.koty["box:0:1"] == 1 and pr.koty["box:2:1"] == 1 and not pr.koty["box:1:1"], "laczenie")
local ile = {}; for _ = 1, 200000 do local k = R.losujKota(1, 1, math.random); ile[k] = (ile[k] or 0) + 1 end
-- odmiany i półka: to, co gra pokazuje jako „1 na ile”, musi się zgadzać z losowaniem
do
	local od = { 0, 0, 0 }
	for _ = 1, 400000 do local w = R.losujOdmiane(1, math.random); od[w] += 1 end
	assert(math.abs(od[2] / 400000 * D.odmiany[2].szansa - 1) < 0.05, "zlote")
	assert(math.abs(od[3] / 400000 * D.odmiany[3].szansa - 1) < 0.12, "teczowe")
	for _, szcz in { 1, 2, 5, 10, 30 } do
		local s = 0
		for _, x in R.szansePolki(szcz) do assert(x > 0 and x <= 1, "polka"); s += x end
		assert(math.abs(s - 1) < 1e-9, "suma polki")
		for nr in D.skrzynki do
			local q = 0
			for _, x in R.szanse(nr, szcz) do assert(x > 0 and x <= 1, "pudlo"); q += x end
			assert(math.abs(q - 1) < 1e-9, "suma pudla")
		end
	end
	local rz = {}
	for _ = 1, 400000 do local x = R.losujPrzedmiot(1, math.random); rz[x.id] = (rz[x.id] or 0) + 1 end
	for i, x in D.przedmioty do
		if i > 1 and x.szansa <= 200 then assert(math.abs((rz[x.id] or 0) / 400000 * x.szansa - 1) < 0.12, "polka " .. x.id) end
	end
	print("odmiany 1 na", string.format("%.1f %.1f", 400000 / od[2], 400000 / od[3]), "- polka i pudla sumuja sie do 100%")
end
local l = {}; for k, v in zd do table.insert(l, k .. " " .. v) end; table.sort(l); print(table.concat(l, ", "))
for _, k in { "banka", "pekla", "powodz", "strzal rolka", "strzal pasta", "strzal banka", "strzal deszcz", "strzal skarpeta", "strzal kaczka", "strzal wiatr", "spiew", "chaps", "fala", "impreza", "taco", "placi", "mega", "perfekt", "para", "paraMoc", "paraBum", "spa", "nokaut", "tarcza", "rodzi", "wielkiBum", "zly", "mroz", "strzal popcorn" } do assert(zd[k], "brak: " .. k) end
print(string.format("migawek %d, najwieksza %d B | karton: box %.3f loaf %.3f sock %.3f bucket %.3f yarn %.4f", n, maks, ile.box / 2e5, ile.loaf / 2e5, ile.sock / 2e5, ile.bucket / 2e5, (ile.yarn or 0) / 2e5))

-- pełna armia: karta rzuca kotem; liczba kotów się nie zmienia, energia schodzi, a wieża obrywa jeszcze zanim ktokolwiek do niej dobiegnie
do
	local b = B.nowa({ etap = 5, talia = { { id = "box" } }, limit = 1, los = function() return 0.5 end })
	local function zycie() local s = 0; for _, x in b.budynki do s += x.hp end; return s end
	b.energia = 10
	assert(b:wyslij(1) and #b.koty == 1 and b.rzucone == 0, "pierwszy kot wchodzi na tor")
	local e0, h0 = b.energia, zycie()
	assert(b:wyslij(1) and #b.koty == 1 and b.rzucone == 1, "drugi leci jak kula")
	assert(b.energia == e0 - D.koty.box.koszt, "rzut kosztuje energię")
	assert(b.zd[#b.zd][1] == "armata", "klient dostaje zdarzenie")
	for _ = 1, 8 do b:krok(0.1) end
	assert(zycie() < h0, "wieża oberwała")
	b.energia = 0
	assert(not b:wyslij(1), "bez energii nie ma rzutu")
	print("rzut kotem: dobrze")
end
