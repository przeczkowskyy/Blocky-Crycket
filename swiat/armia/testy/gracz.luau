--!nonstrict
-- Sztuczny gracz do symulacji: jedna bitwa i jeden cały sen. Używają go tempo.luau i sen.luau.
local D = require("../gra/wspolne/Dane")
local R = require("../gra/wspolne/Rachunki")
local B = require("../gra/wspolne/Bitwa")
local G = { losowo = false, poKroku = nil :: any }
local los = math.random
function G.talia(pr)
	local t = {}
	for _, k in pr.talia do local id, gw, war = R.rozbij(k); table.insert(t, { id = id, gw = gw, war = war }) end
	return t
end
-- co wysłałby gracz, który zna zasady: trzeci do MEGA, potem ten, którego wieża się boi, potem leczący albo wzmacniacz
local function madrze(b, talia, moze)
	local naj, ocena = nil, -1
	local slabe, jest = {}, {}
	for _, x in b.budynki do if x.hp > 0 and x.rzad == b.rzad and x.slaby then slabe[x.slaby] = true end end
	for _, k in b.koty do jest[k.d.klasa] = (jest[k.d.klasa] or 0) + 1 end
	for _, i in moze do
		local k = D.koty[talia[i].id]
		local para = b:doPary(k.id, 0)
		local o = los() * 0.5
		if para >= b.naMega - 1 then o += 6 elseif para == 1 then o += 1.5 end
		if slabe[k.klasa] then o += 3 end
		if (k.klasa == "leczy" or k.klasa == "wzmacnia" or k.klasa == "tank") and not jest[k.klasa] then o += 2.5 end
		if o > ocena then naj, ocena = i, o end
	end
	return naj, ocena
end
-- jedna bitwa rozegrana przez średniego gracza; umie: 0..1 = jak dobrze gra; run = sen, z którego przychodzą koty
function G.bitwa(pr, o, umie: number, run)
	o.talia, o.los = G.talia(pr), los
	local talia = o.talia
	local b = B.nowa(o)
	local h = b:bohater(1, b.start, 0)
	h.max = R.bohaterHp(pr); h.hp = h.max; h.dmg = R.bohaterDmg(pr) * (o.mnoz and o.mnoz.pazury or 1)
	if run and run.koty then b:wracaja(run.koty) end
	b:oddzial(if run and run.koty then math.max(3, math.floor(b.limit / 4)) else nil)
	local cd, karta, maks = 0, 0, 0
	while not b.koniec do
		local cel = b:celBudynek(h)
		if cel and h.ko <= 0 then
			local od = b:doBudynku(h, cel)
			local v = R.bohaterPred(pr) * 0.1
			if od > 5 then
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
			if #moze > 0 then
				if G.losowo then b:wyslij(moze[los(#moze)])
				else
					local i, oc = madrze(b, talia, moze)
					if oc > 1 or b.energia >= 8 then b:wyslij(i) end -- dobry gracz chwilę zaczeka na właściwą kartę
				end
			end
		end
		if b.szal >= 100 and los() < 0.1 then b:szalStart() end
		b:krok(0.1)
		if G.poKroku then G.poKroku(b) end
		table.clear(b.zd); table.clear(b.traf)
		maks = math.max(maks, #b.koty + #b.wrogowie)
	end
	return b, maks
end
-- cały sen, tak jak liczy go serwer; oddaje { od, pietro, pokonane, czas, rybki, pudla, legend, czasy }
function G.sen(pr, umie: number, x: number)
	local od = D.pietroStart(pr.rekord)
	local run: any = { wariant = los(D.SEN.warianty), pietro = od, moce = {}, pokonane = 0, x = x }
	local w = { od = od, czas = 0, rybki = 0, pudla = 0, legend = 0, czasy = {} }
	for _ = 1, od // 10 do local i = R.losujMoce(pr.talia, run.moce, false, los)[1]; run.moce[i] = (run.moce[i] or 0) + 1 end
	local ryb1 = B.skala(math.min(D.OSTATNI, math.max(1, pr.rekord))).rybki
	local lepsze = true
	pr.sen = pr.sen or { naj = 0 }
	while run.pokonane < 150 do
		local wyb = R.losujMoce(pr.talia, run.moce, lepsze, los)
		-- co druga moc rozsądna (najrzadsza z trzech), reszta na chybił trafił
		if los() < 0.35 + 0.5 * umie then table.sort(wyb, function(a, b) return D.MOCE[a].rz > D.MOCE[b].rz end) end
		run.moce[wyb[1]] = (run.moce[wyb[1]] or 0) + 1
		if D.MOCE[wyb[1]].rz == 3 then w.legend += 1 end
		local b = G.bitwa(pr, R.pietroSnu(pr, run, ryb1), umie, run)
		local wyg = b.koniec == "wygrana"
		w.czas += b.t + 5
		w.rybki += b.rybki * R.mnoznikRybek(pr) * (if wyg then 1 else 0.7)
		if not wyg then break end
		table.insert(w.czasy, b.t)
		lepsze = b.opis.boss ~= nil
		if lepsze then w.pudla += 1 end
		if run.pietro > pr.sen.naj then
			pr.sen.naj = run.pietro
			if run.pietro % D.SEN.rekordCo == 0 then w.pudla += D.SEN.rekordPudla end
		end
		run.koty, run.szal = b:ocalale(), b.szal
		run.pokonane += 1; run.pietro += 1
	end
	w.pietro, w.pokonane = run.pietro, run.pokonane
	return w
end
return G
