-- Migawka: koduj → dekoduj w prawdziwej bitwie, na każdej bazie i z każdym kotem; plus łączenie i szanse
local D = require("../gra/wspolne/Dane")
local R = require("../gra/wspolne/Rachunki")
local B = require("../gra/wspolne/Bitwa")
local S = require("../gra/wspolne/Siec")
math.randomseed(4)
local maks, n = 0, 0
for etap = 1, D.OSTATNI do
	for i = 1, #D.kolejnosc, 5 do
		local t = {}
		for j = 0, 4 do table.insert(t, { id = D.kolejnosc[(i + j - 1) % #D.kolejnosc + 1], gw = j, war = j % 3 + 1 }) end
		local b = B.nowa({ etap = etap, talia = t, sila = 1.42 ^ etap, limit = 36, regen = 4 })
		local h = b:bohater(7, 4, 0); h.max, h.hp, h.dmg = 500, 500, 20 * 1.6 ^ etap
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
				assert(w.id == k.id and w.kot == k.kot and w.war == k.war and w.gw == k.gw and w.stan == k.stan and w.ciosy == k.ciosy and math.abs(w.p - math.max(0, k.p)) < 0.01 and math.abs(w.b - k.b) < 0.1)
			end
			for q, x in b.budynki do assert(m.budynki[q].id == x.id and (m.budynki[q].hp > 0) == (x.hp > 0) and m.budynki[q].faza == x.faza) end
			table.clear(b.zd); table.clear(b.traf)
		end
	end
end
-- szanse sumują się do 1 przy każdym szczęściu; trzy takie same dają gwiazdkę
for nr = 1, #D.skrzynki do for _, l in { 1, 2, 5, 60, 5000 } do local s = 0; for _, w in R.szanse(nr, l) do assert(w >= 0); s += w end; assert(math.abs(s - 1) < 1e-9) end end
local pr = R.nowyProfil(); for _ = 1, 10 do R.dodaj(pr, "box", 1) end; R.polacz(pr)
assert(pr.koty["box:0:1"] == 1 and pr.koty["box:2:1"] == 1 and not pr.koty["box:1:1"], "laczenie")
local ile = {}; for _ = 1, 200000 do local k = R.losujKota(1, 1, math.random); ile[k] = (ile[k] or 0) + 1 end
print(string.format("migawek %d, najwieksza %d B | karton: box %.3f loaf %.3f sock %.3f bucket %.3f yarn %.4f", n, maks, ile.box / 2e5, ile.loaf / 2e5, ile.sock / 2e5, ile.bucket / 2e5, (ile.yarn or 0) / 2e5))
