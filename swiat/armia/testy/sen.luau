-- Sen bez końca: układ każdego piętra, moce i przebieg całego snu dla graczy z różnych etapów. Uruchomienie: luau testy/sen.luau -a <ziarno> <snów na etap>
local D = require("../gra/wspolne/Dane")
local R = require("../gra/wspolne/Rachunki")
local B = require("../gra/wspolne/Bitwa")
local S = require("../gra/wspolne/Siec")
local a1, a2 = ...
local ziarno, SNOW = tonumber(a1) or 1, tonumber(a2) or 3
math.randomseed(ziarno)
local los = math.random

------------------------------------------------------------------ układ: 60 odmian po 200 pięter
do
	local swiaty, bossy, mini = {}, {}, 0
	for w = 1, D.SEN.warianty do
		for p = 1, 200 do
			local o: any = D.opis(w * 1000 + p)
			assert(D.pietro(w * 1000 + p) == p and o.bezKlatki and #o.rzedy >= 1 and #o.p == #o.rzedy or (o.boss and #o.p >= 1), "rzędy")
			for _, rzad in o.rzedy do assert(#rzad >= 1 and #rzad <= 3); for _, typ in rzad do assert(D.budynki[typ], typ) end end
			assert(D.wrogowie == nil or D.wrogowie[o.potwory[1].co], o.potwory[1].co)
			assert((p % D.SEN.bossCo == 0) == (o.boss ~= nil), "boss co pięć pięter")
			if o.boss then bossy[o.boss] = (bossy[o.boss] or 0) + 1; assert(#D.imieBossa(o.boss) > 2) end
			if o.mini then mini += 1; assert(D.CECHY[o.mini[3]]) end
			swiaty[D.swiat(w * 1000 + p)] = true
			local st = B.start(o)
			for _, q in B.graty(w * 1000 + p) do assert(q.p > st and q.p < D.TOR.dlugosc, "graty za armią") end
		end
	end
	local ile = 0
	for _ in bossy do ile += 1 end
	assert(#swiaty == #D.SWIATY and ile == 10, "wszystkie światy i dziesięciu bossów")
	print("układ: 12000 pięter, bossów " .. ile .. ", mini-bossów " .. mini)
end

------------------------------------------------------------------ moce: każda coś zmienia, a losowanie trzyma się zasad
do
	for i, m in D.MOCE do
		local mn = R.moceSnu({ [i] = 1 })
		local jest = next(mn.klDmg) ~= nil or next(mn.klHp) ~= nil
		for k in mn do if k ~= "klDmg" and k ~= "klHp" then jest = true end end
		assert(jest and D.MOC_RZ[m.rz], m.id)
	end
	local tylko = { "box:0:1", "yarn:0:1" }
	local ile = { 0, 0, 0 }
	for _ = 1, 4000 do
		local w = R.losujMoce(tylko, {}, false, los)
		assert(#w == 3 and w[1] ~= w[2] and w[2] ~= w[3] and w[1] ~= w[3], "trzy różne")
		for _, i in w do
			local m = D.MOCE[i]
			ile[m.rz] += 1
			assert(not m.kl or m.kl == D.koty.box.klasa or m.kl == D.koty.yarn.klasa, "moc klasy, której nie ma w talii: " .. m.id)
		end
	end
	local moce = {}
	for i, m in D.MOCE do if m.maks then moce[i] = m.maks end end
	for _ = 1, 500 do for _, i in R.losujMoce(tylko, moce, true, los) do assert(not D.MOCE[i].maks, "moc ponad limit") end end
	print(string.format("moce: %d, z losowania zwykłe %.0f%%, rzadkie %.0f%%, legendarne %.1f%%", #D.MOCE, ile[1] / 120, ile[2] / 120, ile[3] / 120))
end

------------------------------------------------------------------ całe sny: migawki, liczba kotów i powrót armii (jak długo trwa sen i ile płaci, liczy dlugo.py)
local Gr = require("./gracz")
local maksKotow, maksB, wstalo, wraca = 0, 0, 0, 0
Gr.poKroku = function(b)
	for _, z in b.zd do if z[1] == "wstaje" then wstalo += 1 end end
	maksKotow = math.max(maksKotow, #b.koty)
	if math.floor(b.t * 10) % 3 ~= 0 then return end
	local u = S.koduj(b, 3, 7)
	maksB = math.max(maksB, buffer.len(u))
	local m = S.dekoduj(u)
	assert(#m.koty == #b.koty and #m.wrogowie == #b.wrogowie and #m.budynki == #b.budynki, "migawka")
end
local TALIE = { { 10, 13, "knight:1:1", "disco:1:1", "nurse:2:1", "chef:1:1", "sock:2:1" }, { 20, 38, "spa:0:1", "boxer:3:1", "knight:3:1", "queen:0:1", "rocket:1:1" }, { 35, 66, "spa:3:1", "alien:2:1", "dragon:3:1", "queen:3:1", "galaxy:1:1" }, { 50, 80, "tuna:5:3", "alien:5:3", "cake:5:3", "galaxy:5:3", "blackhole:5:3" } }
for _, w in TALIE do
	local pr: any = R.nowyProfil()
	pr.rekord, pr.etap, pr.karnety, pr.talia = w[1], w[1] + 1, {}, { w[3], w[4], w[5], w[6], w[7] }
	for _, k in pr.talia do pr.koty[k] = 1 end
	pr.ulep = { sila = w[2], pazury = w[2], armia = math.min(24, w[2] // 2), energia = math.min(20, w[2] // 3) }
	for _ = 1, 2 do
		local q = Gr.sen(pr, 0.6, 1)
		wraca += q.pokonane
		assert(q.pokonane == #q.czasy and q.pietro == q.od + q.pokonane)
	end
end
assert(wraca > 10 and wstalo > 0, "armia przechodzi dalej, a NINE LIVES podnosi koty")
print("sny: pięter " .. wraca .. ", wstało kotów " .. wstalo .. ", najwięcej kotów naraz " .. maksKotow .. ", największa migawka " .. maksB .. " B")
assert(maksKotow <= 60 and maksB < 900)
