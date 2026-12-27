--!nonstrict
-- Czy któraś baza jest trudna samym układem wież? Gracz rośnie dokładnie tak jak bazy, więc czasy powinny być podobne.
-- luau --codegen testy/uklady.luau -a <od> <do> [mnożnik siły]
local D = require("../gra/wspolne/Dane")
local R = require("../gra/wspolne/Rachunki")
local B = require("../gra/wspolne/Bitwa")
local G = require("./gracz")
local a = { ... }
local od, do_, S0 = tonumber(a[1]) or 11, tonumber(a[2]) or 50, tonumber(a[3]) or 1
-- cztery różne talie z tego samego pudła, żeby wynik nie zależał od jednego składu
local TALIE = { { "knight", "boxer", "spa", "wizard", "sushi" }, { "donut", "taco", "nurse", "yarn", "rocket" }, { "cactus", "ninja", "queen", "splash", "astro" }, { "box", "ghost", "chef", "plane", "disco" } }
local wzor = B.skala(20)
local wyn = {}
for etap = od, do_ do
	local sk = B.skala(etap)
	local x = sk.hp / wzor.hp
	local t, wyg, n, post = 0, 0, 0, 0
	for nr, l in TALIE do
		local pr = R.nowyProfil()
		pr.koty, pr.talia = {}, {}
		for _, id in l do table.insert(pr.talia, R.klucz(id, 0, 1)) end
		-- wszystkie koty mają tę samą moc podstawową, jak z jednego pudła
		for _, id in l do
			local k: any = D.koty[id]
			local r = (D.role :: any)[k.rola]
			k.hp, k.dmg = 100 * r.hp * k.koszt / 2, 10 * r.dps * r.tempo * k.koszt / 2
		end
		pr.ulep.pazury = 0
		for i = 1, 2 do
			math.randomseed(etap * 100 + nr * 10 + i)
			local o = { etap = etap, sila = S0 * wzor.hp / 260 * x, limit = 18, regen = 1.9, mnoz = { hp = (sk.sila / wzor.sila) / x } }
			local b = G.bitwa(pr, o, 0.6)
			t += b.t / b.czas; n += 1; post += b:postep()
			if b.koniec == "wygrana" then wyg += 1 end
		end
	end
	table.insert(wyn, string.format("%2d %-22s %3.0f%% czasu  wygrane %d/%d  postep %3.0f%%  %s", etap, D.etapy[etap].nazwa, t / n * 100, wyg, n, post / n * 100, string.rep("#", math.floor(t / n * 40))))
end
print(table.concat(wyn, "\n"))
