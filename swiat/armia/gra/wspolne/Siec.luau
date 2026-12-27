--!nonstrict
-- Kocia armia: migawka bitwy w buforze (ok. 0,5 KB, 10 razy na sekundę) i spis zdalnych zdarzeń. Bez API Robloxa.
local D = require("./Dane")
local S = {}
local min, max, floor = math.min, math.max, math.floor

S.REMOTY = { { "RemoteEvent", "Stan" }, { "RemoteEvent", "Zdarzenia" }, { "RemoteEvent", "Ogloszenie" }, { "RemoteEvent", "Akcja" }, { "UnreliableRemoteEvent", "Migawka" }, { "RemoteFunction", "Prosba" } }
S.POTWORY = { "kurz", "gabka", "robot", "kaczuszka", "krab" } -- najwyżej 7: trzy bity w migawce
local NRK, NRP = {}, {}
for i, id in D.kolejnosc do NRK[id] = i end
for i, id in S.POTWORY do NRP[id] = i end
S.FAZY = { "wdech", "ssie", "kaszel", "zly" }
local NRF = { wdech = 1, ssie = 2, kaszel = 3, zly = 4 }

local function ulamek(x, m) return if x <= 0 then 0 else max(1, min(255, floor(x / m * 255 + 0.5))) end

function S.koduj(b, tor: number, uid: number): buffer
	local nT = 0
	for _ in b.traf do nT += 1 end
	nT = min(nT, 40)
	local nK, nW, nB = min(#b.koty, 60), min(#b.wrogowie, 20), #b.budynki
	local u = buffer.create(28 + nK * 8 + nW * 7 + nB * 6 + nT * 7)
	local h = b.bohaterowie[uid]
	buffer.writeu8(u, 0, tor)
	buffer.writeu16(u, 1, floor(b.t * 100) % 65536)
	buffer.writeu8(u, 3, min(255, floor(b.energia * 20)))
	buffer.writeu8(u, 4, floor(b.szal))
	buffer.writeu8(u, 5, min(255, floor(b.szalT * 20)))
	buffer.writeu16(u, 6, max(0, floor((b.czas - b.t) * 10)))
	buffer.writeu8(u, 8, b.rzad)
	buffer.writef32(u, 9, b.rybki)
	buffer.writeu8(u, 13, floor(min(1, b.zadane / b.razemHp) * 250))
	buffer.writeu8(u, 14, if h then ulamek(h.hp, h.max) else 255)
	buffer.writeu8(u, 15, if h and h.ko > 0 then min(255, floor(h.ko * 50) + 1) else 0)
	buffer.writeu8(u, 16, if b.stop > 0 then 1 else 0)
	buffer.writeu16(u, 17, if b.kropka then floor(b.kropka.p * 200) + 1 else 0)
	buffer.writeu8(u, 19, if b.kropka then floor(b.kropka.b * 7 + 127.5) else 127)
	buffer.writeu8(u, 20, nK)
	buffer.writeu8(u, 21, nW)
	buffer.writeu8(u, 22, nB)
	buffer.writeu8(u, 23, nT)
	buffer.writeu8(u, 24, b.limit)
	buffer.writeu16(u, 25, min(65535, b.seria or 0))
	buffer.writeu8(u, 27, min(255, floor((b.seriaT or 0) * 100)))
	local o = 28
	for i = 1, nK do
		local k = b.koty[i]
		buffer.writeu16(u, o, k.id)
		buffer.writeu8(u, o + 2, NRK[k.kot] + (k.war - 1) * 64)
		buffer.writeu8(u, o + 3, k.stan + k.ciosy * 8 + k.gw * 32)
		buffer.writeu8(u, o + 4, ulamek(k.hp, k.max))
		buffer.writeu16(u, o + 5, floor(max(0, k.p) * 200))
		buffer.writeu8(u, o + 7, floor(k.b * 7 + 127.5))
		o += 8
	end
	for i = 1, nW do
		local w = b.wrogowie[i]
		buffer.writeu16(u, o, w.id)
		buffer.writeu8(u, o + 2, NRP[w.co] + w.stan * 8 + w.ciosy * 64)
		buffer.writeu8(u, o + 3, ulamek(w.hp, w.max))
		buffer.writeu16(u, o + 4, floor(max(0, w.p) * 200))
		buffer.writeu8(u, o + 6, floor(w.b * 7 + 127.5))
		o += 7
	end
	for _, x in b.budynki do
		buffer.writeu16(u, o, x.id)
		buffer.writeu16(u, o + 2, if x.hp <= 0 then 0 else max(1, floor(x.hp / x.max * 65535)))
		buffer.writeu8(u, o + 4, (if x.faza then NRF[x.faza] or 0 else 0) + (if x.ogl > 0 then 8 else 0) + (if x.sen and x.sen > 0 then 16 else 0) + (if x.ser and x.ser > 0 then 32 else 0))
		buffer.writeu8(u, o + 5, 0)
		o += 6
	end
	local i = 0
	for id, t in b.traf do
		i += 1
		if i > nT then break end
		buffer.writeu16(u, o, id)
		buffer.writef32(u, o + 2, t[1])
		buffer.writeu8(u, o + 6, if t[2] then 1 else 0)
		o += 7
	end
	return u
end

function S.dekoduj(u: buffer)
	local m = {
		tor = buffer.readu8(u, 0), t = buffer.readu16(u, 1) / 100, energia = buffer.readu8(u, 3) / 20, szal = buffer.readu8(u, 4), szalT = buffer.readu8(u, 5) / 20,
		czas = buffer.readu16(u, 6) / 10, rzad = buffer.readu8(u, 8), rybki = buffer.readf32(u, 9), postep = buffer.readu8(u, 13) / 250,
		hp = buffer.readu8(u, 14) / 255, ko = buffer.readu8(u, 15) / 50, stop = buffer.readu8(u, 16) == 1, limit = buffer.readu8(u, 24),
		seria = buffer.readu16(u, 25), seriaT = buffer.readu8(u, 27) / 100,
		kropka = nil, koty = {}, wrogowie = {}, budynki = {}, traf = {},
	}
	local kp = buffer.readu16(u, 17)
	if kp > 0 then m.kropka = { p = (kp - 1) / 200, b = (buffer.readu8(u, 19) - 127) / 7 } end
	local nK, nW, nB, nT = buffer.readu8(u, 20), buffer.readu8(u, 21), buffer.readu8(u, 22), buffer.readu8(u, 23)
	local o = 28
	for i = 1, nK do
		local a, c = buffer.readu8(u, o + 2), buffer.readu8(u, o + 3)
		m.koty[i] = { id = buffer.readu16(u, o), kot = D.kolejnosc[a % 64], war = a // 64 + 1, stan = c % 8, ciosy = c // 8 % 4, gw = c // 32, hp = buffer.readu8(u, o + 4) / 255, p = buffer.readu16(u, o + 5) / 200, b = (buffer.readu8(u, o + 7) - 127) / 7 }
		o += 8
	end
	for i = 1, nW do
		local a = buffer.readu8(u, o + 2)
		m.wrogowie[i] = { id = buffer.readu16(u, o), co = S.POTWORY[a % 8], stan = a // 8 % 8, ciosy = a // 64, hp = buffer.readu8(u, o + 3) / 255, p = buffer.readu16(u, o + 4) / 200, b = (buffer.readu8(u, o + 6) - 127) / 7 }
		o += 7
	end
	for i = 1, nB do
		local f = buffer.readu8(u, o + 4)
		m.budynki[i] = { id = buffer.readu16(u, o), hp = buffer.readu16(u, o + 2) / 65535, faza = S.FAZY[f % 8], ogl = f // 8 % 2 == 1, sen = f // 16 % 2 == 1, ser = f // 32 % 2 == 1 }
		o += 6
	end
	for i = 1, nT do
		m.traf[i] = { buffer.readu16(u, o), buffer.readf32(u, o + 2), buffer.readu8(u, o + 6) == 1 }
		o += 7
	end
	return m
end
-- opis bazy wysyłany raz, na początku bitwy
function S.opis(b)
	local l = {}
	for _, x in b.budynki do table.insert(l, { id = x.id, typ = x.typ, p = x.p, b = x.b, max = x.max, rzad = x.rzad }) end
	return l
end
return S
