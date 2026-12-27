--!nonstrict
-- Symulacja nowego gracza: gra bazy, kupuje skrzynki i ulepszenia, liczy minuty. Uruchomienie: luau testy/tempo.luau -a <ziarno> <minuty>
local D = require("../gra/wspolne/Dane")
local R = require("../gra/wspolne/Rachunki")
local B = require("../gra/wspolne/Bitwa")
local arg1, arg2, arg3, arg4 = ...
local ziarno, MIN, cicho = tonumber(arg1) or 1, tonumber(arg2) or 60, arg3 == "cicho"
-- „do=11” kończy przy tej bazie i wypisuje stan gracza (do prób w Studio); inne klucze zmieniają D.SKALA
local DO = math.huge
for k, v in string.gmatch(arg4 or "", "(%w+)=([%d%.]+)") do if k == "do" then DO = tonumber(v) :: number else (D.SKALA :: any)[k] = tonumber(v) end end
math.randomseed(ziarno)
local los = math.random

local kamienie = {}
-- jedna bitwa rozegrana przez średniego gracza; umie: 0..1 = jak dobrze gra
local function bitwa(pr, etap, umie)
	local talia = {}
	for _, k in pr.talia do local id, gw, war = R.rozbij(k); table.insert(talia, { id = id, gw = gw, war = war }) end
	local b = B.nowa({ etap = etap, talia = talia, sila = R.sila(pr), limit = R.limit(pr), regen = R.regen(pr), los = los })
	local h = b:bohater(1, 4, 0)
	h.max = R.bohaterHp(pr); h.hp = h.max; h.dmg = R.bohaterDmg(pr)
	b:oddzial()
	local cd, karta, maks = 0, 0, 0
	while not b.koniec do
		local cel = b:celBudynek(h)
		if cel and h.ko <= 0 then
			local o = b:doBudynku(h, cel)
			local v = R.bohaterPred(pr) * 0.1
			if o > 5 then
				local x, y = cel.p - h.p, cel.b - h.b
				local q = math.max(0.1, math.sqrt(x * x + y * y))
				h.p += x / q * v; h.b += y / q * v
			end
			cd -= 0.1
			if cd <= 0 then cd = D.BOHATER.tempo / (0.7 + 0.5 * umie); b:cios(1) end
		elseif h.ko > 0 then h.p = math.max(4, h.p - 2) end
		b:bohater(1, h.p, h.b)
		karta -= 0.1
		if karta <= 0 and #talia > 0 then
			karta = 1.3 - 0.8 * umie
			local moze = {}
			for i, w in talia do if D.koty[w.id].koszt <= b.energia then table.insert(moze, i) end end
			if #moze > 0 then b:wyslij(moze[los(#moze)]) end
		end
		if b.szal >= 100 and los() < 0.1 then b:szalStart() end
		b:krok(0.1)
		table.clear(b.zd); table.clear(b.traf)
		maks = math.max(maks, #b.koty + #b.wrogowie)
	end
	return b.koniec == "wygrana", b.t, b.rybki * R.mnoznikRybek(pr), b:postep(), maks, b
end

local function gra(minuty, umie)
	local pr = R.nowyProfil()
	R.dodaj(pr, "box", 1); R.poprawTalie(pr)
	local t, dz, porazki, otw = 25, {}, 0, 0
	local function zapisz(...) table.insert(dz, string.format("%5.1f min  ", t / 60) .. string.format(...)) end
	local seria = 0
	kamienie = {}
	while t < minuty * 60 and pr.etap < DO do
		local etap = math.min(pr.etap, D.OSTATNI)
		if seria >= 2 and etap > 1 then etap -= 1; seria = 0 end -- po dwóch porażkach gracz zbiera na łatwiejszej bazie
		local ok, ile, ryb, post, maks = bitwa(pr, etap, umie)
		t += ile + 8
		pr.rybki += ryb
		pr.rybki += R.dochod(pr) * (ile + 8)
		if ok then
			seria = 0
			if etap == pr.etap and etap <= D.OSTATNI then
				pr.etap += 1
				kamienie[etap] = { t / 60, ile, porazki }
				local pierwszy = pr.rekord < etap
				pr.rekord = math.max(pr.rekord, etap)
				zapisz("baza %2d PADLA w %3.0fs  armia %2d  rybki %s  moc %s  (naraz %d)", etap, ile, R.limit(pr), R.skrot(ryb), R.skrot(R.mocArmii(pr)), maks)
				if pierwszy then -- darmowe pudło za pierwszą wygraną
					local nr = 1
					for i = 1, #D.skrzynki do if R.odblokowana(pr, i) then nr = i end end
					local k = R.losujKota(nr, R.szczescie(pr), los); R.dodaj(pr, k, R.losujOdmiane(1, los)); t += 5; otw += 1
				end
				if etap == D.OSTATNI then zapisz("KONIEC SWIATA 2"); break end
			end
		else
			seria += 1; porazki += 1
			zapisz("  porazka na %d (%.0f%% bazy)", etap, post * 100)
		end
		-- zakupy: mniej więcej połowa rybek na skrzynki, połowa na ulepszenia (najtańsze ważone przydatnością)
		local nr = 1
		for i = 1, #D.skrzynki do if R.odblokowana(pr, i) then nr = i end end
		local nowe = pr.rybki - (pr.kSkrz or 0) - (pr.kUlep or 0)
		pr.kSkrz, pr.kUlep = (pr.kSkrz or 0) + nowe * 0.5, (pr.kUlep or 0) + nowe * 0.5
		while pr.kSkrz >= D.skrzynki[nr].cena do
			pr.kSkrz -= D.skrzynki[nr].cena; pr.rybki -= D.skrzynki[nr].cena; otw += 1; t += 2.4
			local l = pr.licznik[nr] or 0; pr.licznik[nr] = l + 1
			local k = R.losujKota(nr, R.szczescie(pr) * (l % 10 == 9 and 5 or 1), los)
			local nowy = R.dodaj(pr, k, R.losujOdmiane(R.szczescie(pr), los))
			if nowy then zapisz("      nowy kot: %s (%s)", D.koty[k].nazwa, D.koty[k].rzadkosc) end
		end
		while true do
			local naj, cn = nil, math.huge
			for _, u in D.ulepszenia do
				if u.id ~= "drzemka" and u.id ~= "szybkosc" and R.lvl(pr, u.id) < u.max then
					local c = R.cenaUlepszenia(u.id, R.lvl(pr, u.id)) * ((u.id == "sila" or u.id == "pazury") and 0.8 or u.id == "armia" and 0.7 or 1.6)
					if c < cn then naj, cn = u.id, c end
				end
			end
			local pu = naj and R.cenaUlepszenia(naj, R.lvl(pr, naj)) or math.huge
			if pr.kUlep < pu then break end
			pr.kUlep -= pu; pr.rybki -= pu; pr.ulep[naj] = R.lvl(pr, naj) + 1; t += 0.7
		end
		R.polacz(pr); pr.talia = R.najlepszaTalia(pr)
	end
	return pr, dz, porazki, otw, t
end

local pr, dz, por, otw, t = gra(MIN, 0.6)
if not cicho then for _, l in dz do print(l) end end
local ka = {}
for _, i in { 1, 2, 3, 5, 6, 8, 10, 11, 13, 15, 17, 20, 22, 25, 28, 30 } do local k = kamienie[i]; table.insert(ka, if k then string.format("%d:%.0f(%.0fs,%d)", i, k[1], k[2], k[3]) else i .. ":-") end
print(table.concat(ka, "  "))
local ul = {}
for _, u in D.ulepszenia do table.insert(ul, u.id .. " " .. R.lvl(pr, u.id)) end
print(string.format("ziarno %d: %.0f min, baza %d, porazki %d, skrzynki %d, rybki/s %.1f | %s | talia %s", ziarno, t / 60, pr.etap, por, otw, R.dochod(pr), table.concat(ul, ", "), table.concat(pr.talia, " ")))
if DO < math.huge then
	local ko, ul2 = {}, {}
	for k, ile in pr.koty do table.insert(ko, string.format('["%s"]=%d', k, ile)) end
	for k, l in pr.ulep do table.insert(ul2, k .. "=" .. l) end
	print("koty { " .. table.concat(ko, ", ") .. " }  ulep { " .. table.concat(ul2, ", ") .. " }  rybki " .. math.floor(pr.rybki))
end
