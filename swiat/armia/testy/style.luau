--!nonstrict
-- Czy opłaca się myśleć: ten sam gracz, ta sama baza, cztery sposoby gry. luau style.luau -a "<baza>" "<ile walk>" "<klucze SKALI>"
local D = require("../gra/wspolne/Dane")
local R = require("../gra/wspolne/Rachunki")
local B = require("../gra/wspolne/Bitwa")
local a1, a2, a3 = ...
for k, v in string.gmatch(a3 or "", "(%w+)=([%d%.]+)") do (D.SKALA :: any)[k] = tonumber(v) end
math.randomseed(7)
local los = math.random
-- typowe talie na kolejnych etapach: { baza, moc ulepszeń, talia mieszana, talia „same ciosy” }
local ETAPY = {
	{ 2, 2, { "box:0:1", "loaf:0:1", "sock:0:1" }, { "loaf:0:1", "sock:0:1" } },
	{ 4, 5, { "box:0:1", "loaf:1:1", "sock:0:1", "nurse:0:1", "plane:0:1" }, { "loaf:1:1", "sock:0:1", "plane:0:1", "bucket:0:1" } },
	{ 7, 11, { "cone:1:1", "loaf:1:1", "chef:0:1", "bucket:0:1", "plane:1:1" }, { "loaf:1:1", "sock:1:1", "bucket:0:1", "plane:1:1", "boxer:0:1" } },
	{ 10, 17, { "cactus:1:1", "banana:1:1", "chef:1:1", "ninja:0:1", "umbrella:0:1" }, { "banana:1:1", "ninja:0:1", "plane:1:1", "boxer:1:1", "loaf:2:1" } },
	{ 14, 24, { "knight:1:1", "wizard:0:1", "chef:1:1", "ninja:1:1", "disco:0:1" }, { "wizard:0:1", "ninja:1:1", "long:0:1", "banana:2:1", "boxer:1:1" } },
	{ 19, 33, { "knight:2:1", "long:0:1", "mermaid:0:1", "spa:0:1", "shark:0:1" }, { "long:0:1", "shark:0:1", "towel:1:1", "ninja:1:1", "snorkel:1:1" } },
	{ 25, 43, { "donut:0:1", "taco:1:1", "angel:0:1", "dragon:0:1", "queen:1:1" }, { "taco:1:1", "dragon:0:1", "ghost:1:1", "shark:1:1", "alien:0:1" } },
}
local function madrze(b, talia, moze)
	local naj, ocena, slabe, jest = nil, -1, {}, {}
	for _, x in b.budynki do if x.hp > 0 and x.rzad == b.rzad and x.slaby then slabe[x.slaby] = true end end
	for _, k in b.koty do jest[k.d.klasa] = true end
	for _, i in moze do
		local k = D.koty[talia[i].id]
		local para = b:doPary(k.id, 0)
		local o = los() * 0.5 + (if para >= 2 then 6 elseif para == 1 then 1.5 else 0) + (if slabe[k.klasa] then 4 else 0)
		if (k.klasa == "leczy" or k.klasa == "wzmacnia" or k.klasa == "tank") and not jest[k.klasa] then o += 3 end
		if o > ocena then naj, ocena = i, o end
	end
	return naj, ocena
end
local function walka(etap, moc, klucze, mysli)
	local pr = R.nowyProfil()
	for _, k in klucze do pr.koty[k] = 1 end
	pr.talia, pr.rekord = klucze, etap - 1
	pr.ulep = { sila = moc, pazury = moc, armia = math.floor(moc * 0.45), energia = math.floor(moc * 0.35) }
	local t = {}
	for i, k in klucze do local id, gw, war = R.rozbij(k); t[i] = { id = id, gw = gw, war = war } end
	local b = B.nowa({ etap = etap, talia = t, sila = R.sila(pr), limit = R.limit(pr), regen = R.regen(pr), los = los })
	local h = b:bohater(1, 4, 0); h.max = R.bohaterHp(pr); h.hp = h.max; h.dmg = R.bohaterDmg(pr)
	b:oddzial()
	local cd, karta = 0, 0
	while not b.koniec do
		local cel = b:celBudynek(h)
		if cel and h.ko <= 0 then
			if b:doBudynku(h, cel) > 5 then local x, y = cel.p - h.p, cel.b - h.b; local q = math.max(0.1, math.sqrt(x * x + y * y)); h.p += x / q * 2.4; h.b += y / q * 2.4 end
			cd -= 0.1
			if cd <= 0 then cd = 0.42; b:cios(1) end
		end
		b:bohater(1, h.p, h.b)
		karta -= 0.1
		if karta <= 0 then
			karta = 0.7
			local moze = {}
			for i, w in t do if D.koty[w.id].koszt <= b.energia then table.insert(moze, i) end end
			if #moze > 0 then
				if mysli then local i, o = madrze(b, t, moze); if o > 1.6 or b.energia >= 8 then b:wyslij(i, 1) end else b:wyslij(moze[los(#moze)], 1) end
			end
		end
		if b.szal >= 100 and los() < 0.1 then b:szalStart() end
		b:krok(0.1); table.clear(b.zd); table.clear(b.traf)
	end
	return b
end
local N = tonumber(a2) or 24
for _, e in ETAPY do
	if not a1 or a1 == "0" or tonumber(a1) == e[1] then
		for d = 0, 2, 1 do
			local w = {}
			for _, s in { { "mysli+mieszana", e[3], true }, { "mysli+ciosy", e[4], true }, { "losowo+mieszana", e[3], false }, { "losowo+ciosy", e[4], false } } do
				local wyg, czas, pad, mega, giga, perf, sl, kd = 0, 0, 0, 0, 0, 0, 0, 0
				for _ = 1, N do
					local b = walka(e[1] + d, e[2], s[2], s[3])
					if b.koniec == "wygrana" then wyg += 1 end
					czas += b.t; pad += b.polegle; mega += b.mega; perf += b.perfekty; sl += b.slabeDmg; kd += b.kotyDmg
					if b.najLvl == 2 then giga += 1 end
				end
				table.insert(w, string.format("%s %3.0f%% %3.0fs pad%4.1f mega%4.1f g%3.0f%% perf%4.1f slabe%3.0f%%", s[1], wyg / N * 100, czas / N, pad / N, mega / N, giga / N * 100, perf / N, sl / math.max(1, kd) * 100))
			end
			print(string.format("baza %2d | ", e[1] + d) .. table.concat(w, " | "))
		end
	end
end
