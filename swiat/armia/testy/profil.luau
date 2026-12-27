--!nonstrict
-- Jeden gotowy profil na kilku bazach po kolei: ile wygrywa, jak długo i na którym rzędzie staje.
-- luau testy/profil.luau -a <od> <do> "kot:gw:war kot:gw:war …" "sila=80,armia=24,…" <życia> [klucz=wartość D.SKALA,…]
local D = require("../gra/wspolne/Dane")
local R = require("../gra/wspolne/Rachunki")
local G = require("./gracz")
local a = { ... }
local od, do_ = tonumber(a[1]) or 1, tonumber(a[2]) or 10
for k, v in string.gmatch(a[6] or "", "([%w_]+)=([%d%.]+)") do (D.SKALA :: any)[k] = tonumber(v) end
local pr = R.nowyProfil()
pr.koty = {}
for k in string.gmatch(a[3] or "", "%S+") do pr.koty[k] = 1; local id, _, war = R.rozbij(k); pr.ksiega[id .. war] = true; table.insert(pr.talia, k) end
pr.talia = R.najlepszaTalia(pr)
for k, v in string.gmatch(a[4] or "", "([%w_]+)=([%d%.]+)") do pr.ulep[k] = tonumber(v) end
pr.zycia = tonumber(a[5]) or 0
print("moc", R.skrot(R.mocArmii(pr)), "talia", table.concat(pr.talia, " "), "koty", R.limit(pr))
for etap = od, do_ do
	pr.rekord, pr.etap = etap - 1, etap
	local wyg, t, post, rz = 0, 0, 0, {}
	for i = 1, 6 do
		math.randomseed(etap * 100 + i)
		local b = G.bitwa(pr, { etap = etap, sila = R.sila(pr), limit = R.limit(pr), regen = R.regen(pr) }, 0.6)
		if b.koniec == "wygrana" then wyg += 1 end
		t += b.t; post += b:postep()
		table.insert(rz, b.rzad .. "/" .. b.ostatni)
	end
	print(string.format("baza %d  wygrane %d/6  %3.0f s  postep %3.0f%%  rzedy %s  %s", etap, wyg, t / 6, post / 6 * 100, table.concat(rz, " "), D.etapy[etap].nazwa))
end
