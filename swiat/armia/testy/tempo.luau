--!nonstrict
-- Symulacja nowego gracza: gra bazy, kupuje skrzynki i ulepszenia, liczy minuty. Uruchomienie: luau testy/tempo.luau -a <ziarno> <minuty>
local D = require("../gra/wspolne/Dane")
local R = require("../gra/wspolne/Rachunki")
local Gr = require("./gracz")
local arg1, arg2, arg3, arg4 = ...
local ziarno, MIN, cicho = tonumber(arg1) or 1, tonumber(arg2) or 60, arg3 == "cicho"
-- „do=11” kończy przy tej bazie i wypisuje stan gracza (do prób w Studio); inne klucze zmieniają D.SKALA
-- „losowo=1” = gracz klika karty na oślep zamiast patrzeć na słabości, trójki i pary
-- „cena8=” i „moc8=” zmieniają ósme pudło
-- „zycia=1” = gracz, który utknął, bierze nowe życie; „sen=1” = gdy utknie, idzie do snu bez końca; „s_x=0.6” zmienia D.SEN.x
local DO, ZYCIA, SEN = math.huge, false, false
local PO = 3 -- „po=1”: po ilu porażkach bez nowej bazy gracz bierze nowe życie (0 = od razu)
for k, v in string.gmatch(arg4 or "", "([%w_]+)=([%d%.]+)") do
	if k == "do" then DO = tonumber(v) :: number elseif k == "po" then PO = tonumber(v) :: number elseif k == "losowo" then Gr.losowo = v == "1" elseif k == "zycia" then ZYCIA = v == "1" elseif k == "sen" then SEN = v == "1"
	elseif string.sub(k, 1, 2) == "s_" then (D.SEN :: any)[string.sub(k, 3)] = tonumber(v)
	elseif string.sub(k, 1, 2) == "z_" then (D.ZYCIA :: any)[string.sub(k, 3)] = tonumber(v)
	elseif string.match(k, "^cena%d+$") then D.skrzynki[tonumber(string.sub(k, 5)) :: number].cena = tonumber(v) :: number
	elseif string.match(k, "^moc%d+$") then -- „moc8=1500”: siła wszystkich kotów z ósmego pudła
		local sk = D.skrzynki[tonumber(string.sub(k, 4)) :: number]
		local x = tonumber(v) :: number / sk.moc
		sk.moc *= x
		for _, q in sk.koty do D.koty[q.kot].hp *= x; D.koty[q.kot].dmg *= x end
	else (D.SKALA :: any)[k] = tonumber(v) end
end
math.randomseed(ziarno)
local los = math.random

local kamienie, padlo, bitw, sny, zycT = {}, {}, nil, {}, {}
local licz = { mega = 0, slabe = 0, razem = 0, polegle = 0, bitew = 0, rzuty = 0, giga = 0, pary = 0 }
-- jedna bitwa rozegrana przez średniego gracza (testy/gracz.luau); umie: 0..1 = jak dobrze gra
local function bitwa(pr, etap, umie)
	local b, maks = Gr.bitwa(pr, { etap = etap, sila = R.sila(pr), limit = R.limit(pr), regen = R.regen(pr) }, umie)
	bitw = b
	licz.mega += b.mega; licz.slabe += b.slabeDmg; licz.razem += b.kotyDmg; licz.polegle += b.polegle; licz.bitew += 1; licz.rzuty += b.rzucone; licz.giga += if b.najLvl == 2 then 1 else 0
	for _ in b.pary do licz.pary += 1 end
	return b.koniec == "wygrana", b.t, b.rybki * R.mnoznikRybek(pr), b:postep(), maks, b
end

local function gra(minuty, umie)
	local pr = R.nowyProfil()
	R.dodaj(pr, "box", 1); R.poprawTalie(pr)
	local t, dz, porazki, otw = 25, {}, 0, 0
	local function zapisz(...) table.insert(dz, string.format("%5.1f min  ", t / 60) .. string.format(...)) end
	local seria, utknal = 0, 0 -- utknal: porażki od ostatniej nowej bazy
	kamienie, sny = {}, {}
	pr.karnety = pr.karnety or {}
	while t < minuty * 60 and pr.etap < DO do
		if ZYCIA and utknal >= PO and R.odrodz(pr) then
			utknal, seria, pr.kSkrz, pr.kUlep = 0, 0, 0, 0
			table.insert(zycT, string.format("%d:%.0f", pr.zycia, t / 60))
			zapisz("NOWE ZYCIE %d", pr.zycia)
		end
		if SEN and pr.rekord >= D.SEN.od and utknal > 0 and utknal % 3 == 2 then
			utknal += 1
			local w = Gr.sen(pr, umie, 1)
			t += w.czas + 10
			pr.rybki += w.rybki + R.dochod(pr) * w.czas
			local nr = 1
			for i = 1, #D.skrzynki do if R.odblokowana(pr, i) then nr = i end end
			for _ = 1, w.pudla do R.dodaj(pr, R.losujKota(nr, R.szczescie(pr), los), R.losujOdmiane(R.szczescie(pr), los)); otw += 1; t += 0.5 end
			local q = sny[pr.rekord // 5 * 5] or { n = 0, p = 0, t = 0, r = 0, zt = 0, zr = 0, od = 0, l = 0, zero = 0 }
			sny[pr.rekord // 5 * 5] = q
			q.n += 1; q.p += w.pokonane; q.t += w.czas; q.r += w.rybki; q.od += w.od; q.l += w.legend; q.zero += if w.pokonane < 3 then 1 else 0
			-- do porównania: ta sama talia na ostatniej pokonanej bazie
			local z = Gr.bitwa(pr, { etap = math.min(pr.rekord, D.OSTATNI), sila = R.sila(pr), limit = R.limit(pr), regen = R.regen(pr) }, umie)
			q.zt += z.t + 8; q.zr += z.rybki * R.mnoznikRybek(pr) * (if z.koniec == "wygrana" then 1 else 0.7)
			zapisz("  sen: pietra %d-%d w %.1f min, rybki %s", w.od, w.pietro - 1, w.czas / 60, R.skrot(w.rybki))
			R.polacz(pr); pr.talia = R.najlepszaTalia(pr)
		end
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
				utknal = 0
				if not kamienie[etap] then kamienie[etap] = { t / 60, ile, porazki }; padlo[etap] = bitw.polegle end
				local pierwszy = pr.rekord < etap
				pr.rekord = math.max(pr.rekord, etap)
				zapisz("baza %2d PADLA w %3.0fs  armia %2d  rybki %s  moc %s  (naraz %d)", etap, ile, R.limit(pr), R.skrot(ryb), R.skrot(R.mocArmii(pr)), maks)
				if pierwszy then -- darmowe pudło za pierwszą wygraną
					local nr = 1
					for i = 1, #D.skrzynki do if R.odblokowana(pr, i) then nr = i end end
					local k = R.losujKota(nr, R.szczescie(pr), los); R.dodaj(pr, k, R.losujOdmiane(1, los)); t += 5; otw += 1
				end
				if etap == D.OSTATNI then zapisz("KONIEC GRY"); break end
			end
		else
			seria += 1; porazki += 1; utknal += 1
			zapisz("  porazka na %d (%.0f%% bazy)", etap, post * 100)
		end
		-- zakupy: mniej więcej połowa rybek na skrzynki, połowa na ulepszenia (najtańsze ważone przydatnością)
		local nr = 1
		for i = 1, #D.skrzynki do if R.odblokowana(pr, i) then nr = i end end
		local nowe = pr.rybki - (pr.kSkrz or 0) - (pr.kUlep or 0)
		pr.kSkrz, pr.kUlep = (pr.kSkrz or 0) + nowe * 0.5, (pr.kUlep or 0) + nowe * 0.5
		local przed = otw
		while pr.kSkrz >= D.skrzynki[nr].cena do
			pr.kSkrz -= D.skrzynki[nr].cena; pr.rybki -= D.skrzynki[nr].cena; otw += 1
			t += if otw - przed <= 8 then 2.4 else 0.4 -- dalej otwiera po osiem naraz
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
for _, i in { 1, 2, 3, 4, 5, 6, 8, 10, 11, 13, 15, 17, 20, 23, 25, 28, 30, 32, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50 } do local k = kamienie[i]; table.insert(ka, if k then string.format("%d:%.0f(%.0fs,%d)", i, k[1], k[2], k[3]) else i .. ":-") end
print(table.concat(ka, "  "))
local pd = {}
for i = 1, 50 do if padlo[i] then table.insert(pd, i .. ":" .. padlo[i]) end end
local ul = {}
for _, u in D.ulepszenia do table.insert(ul, u.id .. " " .. R.lvl(pr, u.id)) end
print(string.format("ziarno %d: %.0f min, baza %d, porazki %d, skrzynki %d, rybki/s %.1f | %s | talia %s", ziarno, t / 60, pr.etap, por, otw, R.dochod(pr), table.concat(ul, ", "), table.concat(pr.talia, " ")))
print(string.format("na bitwe: mega %.1f, z giga %.0f%%, pary %.1f, polegle %.1f, rzuty %.1f, obrazen w slaby punkt %.0f%%", licz.mega / licz.bitew, licz.giga / licz.bitew * 100, licz.pary / licz.bitew, licz.polegle / licz.bitew, licz.rzuty / licz.bitew, licz.slabe / licz.razem * 100))
print("polegle w wygranej walce " .. table.concat(pd, " "))
if DO < math.huge then
	local ko, ul2 = {}, {}
	for k, ile in pr.koty do table.insert(ko, string.format('["%s"]=%d', k, ile)) end
	for k, l in pr.ulep do table.insert(ul2, k .. "=" .. l) end
	print("koty { " .. table.concat(ko, ", ") .. " }  ulep { " .. table.concat(ul2, ", ") .. " }  rybki " .. math.floor(pr.rybki))
end
if ZYCIA or SEN then
	print("zycia (minuta): " .. table.concat(zycT, " "))
	for i = 10, 50, 5 do
		local q = sny[i]
		if q then print(string.format("sny od bazy %d: %d, start %.0f, pieter na sen %.1f, krotszych niz 3: %d, minut %.1f, legend %.1f, rybki/min x%.2f ostatniej bazy", i, q.n, q.od / q.n, q.p / q.n, q.zero, q.t / q.n / 60, q.l / q.n, (q.r / q.t) / math.max(1e-9, q.zr / math.max(1, q.zt)))) end
	end
end
