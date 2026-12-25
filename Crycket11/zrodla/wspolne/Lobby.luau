--!optimize 2
-- LOBBY: cukierkowa wyspa w niebie. Z przodu trzy sklepy (wielki but, wielka bramka, wielki notatnik na dachu), z tyłu trzy bramy stref,
-- po bokach sześć zagród, w środku zielony plac do treningu. Miejsca i kolizje: LobbyDane. Rysuje klient.
--   local s = Lobby.nowe(workspace)            -- oddaje klatki w czasie budowy
--   s:ustaw(t, dt, { gracz = Vector3 })        -- gracz w układzie lobby
--   s:pokaz(tak), s:tabliczka(nr, tekst), s:usun()
local RS = game:GetService("ReplicatedStorage")
local Wspolne = RS:WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local S = require(Wspolne:WaitForChild("Siatki"))
local D = require(script.Parent.LobbyDane)
local B = require(script.Parent:WaitForChild("Strefy"):WaitForChild("Bryly"))
local O = require(script.Parent:WaitForChild("Strefy"):WaitForChild("Ozdoby"))
local Postac = require(script.Parent.Postac)
local Katalog = require(script.Parent.Katalog)
local Liczby = require(script.Parent.Liczby)
local DaneKota = require(RS:WaitForChild("Pojedynek"):WaitForChild("Ataki"):WaitForChild("klebek"):WaitForChild("DaneKota"))
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi, abs, max, min, exp = math.sin, math.cos, math.pi, math.abs, math.max, math.min, math.exp
local TAU = 2 * pi
local NEON, GLAD = B.NEON, B.GLAD
local los = O.los
local C = D.CF
local NA_PRZOD = B.NA_PRZOD
local ROZ, KREM, BLEKIT, LILA, MIETA, ZLOTO = RGB(250, 120, 196), RGB(255, 236, 232), RGB(92, 178, 250), RGB(160, 118, 240), RGB(84, 214, 182), RGB(255, 196, 72)
local KORAL, ATRAMENT, BIEL = RGB(255, 88, 92), RGB(62, 40, 120), RGB(255, 250, 250)
local CUKIERKI = { ROZ, BLEKIT, ZLOTO, MIETA, LILA, KORAL }
local ZAGRODY = { RGB(255, 120, 120), RGB(255, 170, 70), RGB(110, 206, 96), RGB(80, 176, 250), RGB(166, 122, 244), RGB(250, 120, 200) } -- barwa każdej zagrody
local M = {}
M.__index = M
M.BARWY_ZAGROD = ZAGRODY

---------------------------------------------------------------- wyspa, plac i drogi
local WZ, WX, WGL = 3, 67, 61 -- środek wyspy (z) i połowy boków
local ZIEL = { z = 7, a = 28, b = 33.5 } -- zielony plac
local function wyspa(w)
	local ob = B.prost(WX, WGL, 26, 10, 3)
	local cf = CF(0, 0, WZ)
	w("trawa", RGB(104, 206, 128)):placek(cf, ob, { { -0.6, -1.4 }, { 0, -1.0 }, { 0.1, -0.6 }, { -0.1, -0.22 }, { -0.6, -0.10 } })
	local function kropla(o, i) return -2.3 - 2.4 * (0.5 + 0.5 * sin(i * 1.05)) ^ 2 * (0.55 + 0.45 * los(i // 6, 3)) end
	w("lukier", RGB(255, 226, 240)):cien(0.86, 1):placek(cf, ob, { { -0.6, -2.2 }, { 0.5, kropla }, { 1.15, function(o, i) return kropla(o, i) + 0.5 end }, { 1.3, -1.6 }, { 1.0, -0.9 }, { 0.3, -0.72 }, { -0.4, -0.8 } }, false)
	for i, q in { { -0.4, -7, 0.1, -1.6, RGB(244, 140, 200) }, { -5.5, -14, -4.5, -6.6, RGB(255, 214, 190) }, { -14, -23, -11, -13, RGB(188, 124, 226) }, { -27, -34, -22, -22, RGB(146, 108, 220) } } do
		w("ciasto" .. i, q[5]):cien(0.72, 1):placek(cf, ob, { { q[1] - 2, q[2] - 0.6 }, { q[1] - 0.4, q[2] }, { q[3], q[2] + 1.6 }, { q[3], q[4] } })
	end
end
local function drogi(w)
	local cz, zewn, wewn = CF(0, 0, 5), B.prost(36, 41, 13, 10), B.prost(ZIEL.a, ZIEL.b, 9, 10)
	local zc = CF(0, 0, ZIEL.z)
	w("kraweznik", RGB(250, 130, 190)):plama(cz * CF(0, -0.065, 0), zewn, 0.7)
	w("droga", RGB(255, 224, 214)):plama(cz * CF(0, -0.045, 0), zewn)
	w("kraweznik"):pas(zc * CF(0, -0.025, 0), wewn, 0, 0.7)
	w("plac", RGB(124, 218, 116)):plama(zc * CF(0, -0.02, 0), wewn)
	local dz = 2 * ZIEL.b / 9
	for i = 1, 7, 2 do w("pasy", RGB(102, 202, 104)):plama(CF(0, 0, ZIEL.z - ZIEL.b + dz * (i + 0.5)), B.prost(ZIEL.a - 0.16, dz / 2, 0.05, 1)) end
	-- białe linie: brzeg placu, środek i koło startu z kocim odciskiem
	local l = w("linie", BIEL)
	l:pas(zc * CF(0, 0.028, 0), wewn, -1.5, -1.1)
	l:pas(CF(D.START + V3(0, 0.028, 0)), B.kolo(7, 56), -0.4, 0)
	for _, z in { -1, 1 } do l:plama(CF(z * 16.75, 0.028, D.START.Z), B.prost(9.75, 0.2, 0.05, 1)) end
	l:lapa(CF(D.START + V3(0, 0.0, 0)), 2.5, 0.06, 18)
	-- place przed sklepami
	for _, q in D.SKLEPY do
		w("kraweznik"):plama(CF(q.p + V3(0, -0.035, 0)), B.kolo(6.6, 40))
		w("droga"):plama(CF(q.p + V3(0, -0.012, 0)), B.kolo(6.0, 40))
	end
	for _, z in D.ZAGRODY do w("droga"):plama(z.cf * CF(0, -0.045, -z.gl / 2 - 0.6), B.prost(D.WEJSCIE / 2 + 0.4, 2, 0.4, 2)) end
end

---------------------------------------------------------------- wspólne części sklepów (układ sklepu: przód w −Z)
local function lada(w)
	w("podest", KREM):cien(0.8, 1):pudlo(CF(0, 0.2, 0), V3(21, 0.9, 13), 0.35)
	w("lada", ROZ):cien(0.74, 1):pudlo(CF(0, 1.6, -4.7), V3(14.4, 2.2, 1.7), 0.4)
	w("blat", KREM):cien(0.9, 1):pudlo(CF(0, 2.85, -4.75), V3(15.2, 0.46, 2.4), 0.22)
	w("tyl", ATRAMENT):cien(0.78, 1):pudlo(CF(0, 4.8, 5.0), V3(19, 8.8, 1), 0.3)
	w("polki", KREM):cien(0.8, 1):pudlo(CF(0, 3.5, 3.9), V3(15.6, 0.3, 1.7), 0.13):pudlo(CF(0, 6.1, 3.9), V3(15.6, 0.3, 1.7), 0.13)
end
local function markiza(w) -- jeden pas daszka, szer. 2; od ściany (z = 0) w dół ku graczowi
	local rz = {}
	for _, q in { { 0, 0 }, { -0.55, -0.12 }, { -1.05, -0.40 }, { -1.45, -0.80 }, { -1.62, -1.02 } } do
		local r = {}
		for i = 0, 6 do r[i + 1] = V3(-1 + i / 3, q[2], q[1]) end
		table.insert(rz, r)
	end
	local r = {}
	for i = 0, 6 do
		local x = -1 + i / 3
		r[i + 1] = V3(x, -1.12 - 0.72 * math.sqrt(1 - 0.98 * x * x), -1.68)
	end
	table.insert(rz, r)
	w("pas", ROZ):cien(0.84, 1):plachta(CF(), rz)
end
local function krag(w) -- krąg wejścia, promień 3.4
	w("tarcza", ROZ):plama(CF(0, 0.012, 0), B.kolo(3.0, 36))
	w("strzalka", BIEL):lapa(CF(0, 0.0, 0), 1.25, 0.07, 12)
	w("obrecz", RGB(255, 226, 150), NEON):obrecz(CF(0, 0.05, 0), 3.3, 0.15, 44, 6)
	w("swiatlo", RGB(255, 210, 130), NEON, 0.02):krycie(0.55, 0):powloka(44, 1, function(u, v)
		return V3(cos(u * TAU) * 3.3, 0.05 + 2.4 * v, sin(u * TAU) * 3.3)
	end, function(_, v) return V3(0, 0.05 + 2.4 * v, 0) end, true)
end

---------------------------------------------------------------- BUTY: pudełko na buty z wielkim trampkiem na pokrywce
local BUT = { -- przekroje cholewki: { z, połowa szerokości, wierzch }; nosek w −Z, podeszwa na y = 1.1
	{ -6.1, 2.0, 2.7 }, { -5.0, 2.35, 3.3 }, { -3.8, 2.55, 3.7 }, { -2.4, 2.55, 4.3 }, { -1.2, 2.4, 5.2 }, { 0, 2.25, 6.3 }, { 1.2, 2.2, 7.0 }, { 2.8, 2.25, 7.1 }, { 4.4, 2.25, 7.3 }, { 6.1, 2.1, 7.5 },
}
local function przekroj(z)
	local i = 1
	while i < #BUT - 1 and BUT[i + 1][1] < z do i += 1 end
	local a, b = BUT[i], BUT[i + 1]
	local x = math.clamp((z - a[1]) / (b[1] - a[1]), 0, 1)
	x = x * x * (3 - 2 * x)
	local e = 1
	if z < -4.2 then e = math.sqrt(max(0, 1 - ((z + 4.2) / 1.95) ^ 2)) elseif z > 4.7 then e = math.sqrt(max(0, 1 - ((z - 4.7) / 1.4) ^ 2)) end
	return (a[2] + (b[2] - a[2]) * x) * max(e, 0.02), 1.1 + (a[3] + (b[3] - a[3]) * x - 1.1) * max(if z < 0 then e ^ 0.8 else e ^ 0.3, 0.02)
end
local function naBucie(z, f, d) -- punkt na cholewce: f kąt w przekroju, d odsunięcie
	local sz, g = przekroj(z)
	local h, n = (g - 1.0) / 2, 0.74
	local a, b = cos(f), sin(f)
	return V3((sz + d) * (if a < 0 then -1 else 1) * abs(a) ^ n, 1.0 + h + (h + d) * (if b < 0 then -1 else 1) * abs(b) ^ n, z)
end
local function but(w)
	local function plat(s, z0, z1, d, nv)
		return s:powloka(26, nv, function(u, v)
			return naBucie(z0 + (z1 - z0) * v, u * TAU, d)
		end, function(_, v)
			local z = z0 + (z1 - z0) * v
			local _, g = przekroj(z)
			return V3(0, (1 + g) / 2, z * 0.92)
		end, true)
	end
	plat(w("cholewka", KORAL):cien(0.80, 1), -6.14, 6.09, 0, 34)
	plat(w("nosek", BIEL):cien(0.86, 1), -6.14, -3.5, 0.07, 14)
	plat(w("nosek"), 4.6, 6.09, 0.07, 8)
	w("wnetrze", ATRAMENT):kula(CF(0, 7.05, 3.1) * KAT(-0.06, 0, 0), V3(3.3, 0.9, 4.0), 16, 6)
	local pkt = {}
	for i = 0, 24 do
		local f = i / 24 * TAU
		pkt[i + 1] = V3(cos(f) * 1.85, 7.12 + 0.12 * sin(f), 3.1 + sin(f) * 2.2)
	end
	w("kolnierz", BIEL):cien(0.86, 1):rura(pkt, 0.36, 8, true)
	w("cholewka"):pudlo(CF(0, 6.9, 0.55) * KAT(0.85, 0, 0), V3(2.7, 2.9, 0.62), 0.28, 2) -- język
	for i, z in { -2.5, -1.65, -0.8, 0.05 } do -- sznurówki
		local p = {}
		for j = 0, 8 do p[j + 1] = naBucie(z + 0.35 * sin(j / 8 * pi) * (if i % 2 == 0 then 1 else -1), pi * (0.24 + 0.52 * j / 8), 0.16) end
		w("sznurowki", ZLOTO):rura(p, 0.21, 6)
	end
	for _, x in { -1, 1 } do w("znak", BIEL):lapa(CF(x * 2.28, 3.5, 1.6) * KAT(0, -x * pi / 2, 0) * NA_PRZOD, 1.35, 0.55, 12) end
	-- podeszwa z kolorowym paskiem i korkami
	local ob = B.obrys(44, function(u)
		local a, b = cos(u * TAU), sin(u * TAU)
		local z = 6.45 * (if a < 0 then -1 else 1) * abs(a) ^ 0.76
		local x = 2.86 * (if b < 0 then -1 else 1) * abs(b) ^ 0.70 * (1 - 0.13 * exp(-((z - 0.6) / 1.8) ^ 2)) * (if z > 0 then 0.93 else 1)
		return x, z
	end)
	w("podeszwa", BIEL):cien(0.8, 1):placek(CF(), ob, { { -0.35, 0 }, { 0, 0.22 }, { 0.08, 0.7 }, { 0, 1.25 }, { -0.35, 1.5 } })
	w("pasek", BLEKIT):placek(CF(), ob, { { 0, 0.42 }, { 0.14, 0.5 }, { 0.14, 0.74 }, { 0, 0.82 } }, false)
	for _, q in { { -1.5, -4.4 }, { 1.5, -4.4 }, { -1.9, -2.0 }, { 1.9, -2.0 }, { -1.5, 2.4 }, { 1.5, 2.4 }, { -1.3, 4.9 }, { 1.3, 4.9 } } do w("korki", BLEKIT):walec(CF(q[1], -0.2, q[2]), 0.52, 0.7, 0.16, 10) end
end
local function pudelko(w)
	for _, x in { -1, 1 } do w("sciany", MIETA):cien(0.74, 1):pudlo(CF(x * 9.7, 4.8, 0), V3(1.2, 8.9, 11.8), 0.4) end
	w("pokrywka", BIEL):cien(0.86, 1):pudlo(CF(0, 9.95, 0), V3(22, 1.9, 13.6), 0.5, 2)
	w("pasek", KORAL):pudlo(CF(0, 9.45, 0), V3(22.2, 0.5, 13.8), 0.2)
end

---------------------------------------------------------------- BRAMKI: murawa na dachu, a na niej wielka bramka z piłką
local function bramka(w) -- szer. 13, wys. 7.6, otwarta w −Z
	local X, W, G0, G1 = 6.5, 7.6, 1.5, 4.4
	local s = w("rama", BIEL):cien(0.86, 1)
	local p = {}
	table.insert(p, V3(-X, 0, 0))
	for i = 0, 6 do
		local f = pi - i / 6 * pi / 2
		table.insert(p, V3(-X + 1 + cos(f), W - 1 + sin(f), 0))
	end
	for i = 0, 6 do
		local f = pi / 2 - i / 6 * pi / 2
		table.insert(p, V3(X - 1 + cos(f), W - 1 + sin(f), 0))
	end
	table.insert(p, V3(X, 0, 0))
	s:rura(p, 0.46, 10)
	for _, x in { -X, X } do s:rura({ V3(x * 0.99, W - 0.25, 0.1), V3(x * 0.99, W - 0.3, G1 - 2.9), V3(x * 0.99, 0.3, G1) }, 0.24, 8) s:rura({ V3(x * 0.99, 0.3, 0), V3(x * 0.99, 0.3, G1) }, 0.24, 8) end
	s:rura({ V3(-X, W - 0.3, G0), V3(X, W - 0.3, G0) }, 0.24, 8):rura({ V3(-X, 0.3, G1), V3(X, 0.3, G1) }, 0.24, 8)
	-- ciemne płótno za siecią, żeby białe oczka było widać z daleka
	local t = w("plotno", RGB(74, 58, 176)):cien(0.8, 1)
	local a, b = V3(-X, W - 0.3, G0 + 0.05), V3(-X, 0.3, G1 + 0.05)
	t:plachta(CF(), { { a, a + V3(2 * X, 0, 0) }, { b, b + V3(2 * X, 0, 0) } })
	t:plachta(CF(), { { V3(-X, W - 0.25, 0), V3(X, W - 0.25, 0) }, { a, a + V3(2 * X, 0, 0) } })
	local n = w("siec", BIEL)
	for i = 0, 11 do
		local x = -X + 2 * X * (i + 0.5) / 12
		n:rura({ V3(x, W - 0.35, G0 - 0.06), V3(x, 0.3, G1 - 0.06) }, 0.085, 4, true)
	end
	for i = 1, 7 do
		local q = i / 8
		n:rura({ V3(-X, W - 0.3 + (0.6 - W) * q, G0 + (G1 - G0) * q - 0.06), V3(X, W - 0.3 + (0.6 - W) * q, G0 + (G1 - G0) * q - 0.06) }, 0.085, 4, true)
	end
	for _, x in { -X, X } do
		for i = 1, 6 do
			local y = W * i / 7
			local gl = G1 - (G1 - G0) * (y - 0.3) / (W - 0.6)
			n:rura({ V3(x, y, 0), V3(x, y, gl) }, 0.075, 4, true)
		end
		for i = 1, 3 do n:rura({ V3(x, 0.3, G1 * i / 4), V3(x, W - 0.3, G0 * i / 4) }, 0.075, 4, true) end
	end
end
local function murawa(w)
	for _, x in { -1, 1 } do
		for _, z in { -5.2, 4.6 } do
			w("slupy", BIEL):cien(0.82, 1):walec(CF(x * 9.4, 4.7, z), 0.75, 8.9, 0.2, 14)
			for j = 0, 2 do w("opaski", RGB(58, 176, 92)):walec(CF(x * 9.4, 1.8 + 2.6 * j, z), 0.82, 1.0, 0.12, 14) end
		end
		w("bok", RGB(58, 176, 92)):cien(0.74, 1):pudlo(CF(x * 9.4, 2.4, 0), V3(0.7, 3.6, 9.4), 0.25)
	end
	local ob = B.prost(11, 6.8, 1.6, 5, 1.1)
	w("dach", RGB(96, 206, 92)):cien(0.86, 1):placek(CF(), ob, { { -0.6, 9.0 }, { 0, 9.2 }, { 0.1, 9.9 }, { 0, 10.55 }, { -0.4, 10.8 } })
	w("fredzle", RGB(120, 224, 104)):cien(0.8, 1):placek(CF(), ob, { { 0, 9.6 }, { 0.22, function(_, i) return 9.05 - 0.75 * (i % 2) end }, { 0.34, 9.8 }, { 0.2, 10.6 }, { -0.3, 10.82 } }, false)
	w("linie", BIEL):pas(CF(0, 10.83, 0), ob, -1.1, -0.75)
end

---------------------------------------------------------------- NOTATNIKI: dom ze stosów książek, na dachu notatnik ze spiralą i ołówek
local function ksiazki(w)
	local kol = { BLEKIT, ROZ, ZLOTO, MIETA, KORAL }
	for _, x in { -1, 1 } do
		for i = 1, 6 do
			local cf = CF(x * (8.7 + 0.25 * sin(i * 2.3)), 1.48 * i - 0.2, 0) * KAT(0, 0.05 * sin(i * 3.1 + x), 0)
			local nr = (i + (if x > 0 then 2 else 0)) % 5 + 1
			local s = w("okladki" .. nr, kol[nr]):cien(0.78, 1)
			for _, y in { -0.58, 0.58 } do s:pudlo(cf * CF(0, y, 0), V3(3.6, 0.28, 11.2), 0.12) end
			s:pudlo(cf * CF(x * 1.68, 0, 0), V3(0.3, 1.4, 11.2), 0.14)
			w("kartki", RGB(255, 238, 214)):pudlo(cf * CF(-x * 0.1, 0, 0), V3(3.3, 1.0, 10.8), 0.1)
		end
	end
	-- dach: zamknięta księga
	local s = w("dach", LILA):cien(0.80, 1)
	s:pudlo(CF(0, 9.2, 0), V3(22, 0.5, 13.6), 0.22):pudlo(CF(0, 10.85, 0), V3(22, 0.5, 13.6), 0.22):pudlo(CF(10.8, 10.02, 0), V3(0.6, 2.1, 13.6), 0.28)
	w("kartki"):pudlo(CF(-0.3, 10.02, 0), V3(21.2, 1.3, 13.0), 0.2)
end
local function notatnik(w) -- szer. 9.4, wys. 9.6; okładka w −Z
	local H = 9.6
	w("okladka", RGB(66, 128, 246)):cien(0.82, 1):pudlo(CF(0, H / 2, -0.85), V3(9.4, H, 0.46), 0.22, 2):pudlo(CF(0, H / 2, 0.85), V3(9.4, H, 0.46), 0.22, 2)
	w("kartki", RGB(255, 246, 230)):cien(0.9, 1):pudlo(CF(0.1, H / 2, 0), V3(8.9, H - 0.5, 1.3), 0.12)
	w("ramka", RGB(132, 186, 255)):pas(CF(0.5, H / 2, -1.09) * NA_PRZOD, B.prost(3.55, 4.1, 0.8, 5), -0.26, 0)
	w("lapa", BIEL):lapa(CF(0.5, H / 2 - 0.15, -1.0) * NA_PRZOD, 2.3, 0.5, 16)
	for i = 0, 7 do w("spirala", RGB(255, 206, 96)):cien(0.8, 1):obrecz(CF(-4.55, 0.95 + 1.1 * i, 0), 1.18, 0.17, 18, 6) end
	for i, q in { KORAL, ZLOTO, MIETA } do w("zakladka" .. i, q):pudlo(CF(4.75, 7.9 - 1.7 * (i - 1), 0.05 * i), V3(1.3, 1.2, 0.3), 0.14) end
end
local function olowek(w) -- dł. 9, rysik w −Y
	w("drewno", RGB(255, 214, 160)):toczone(CF(), { { 0.24, 0.55 }, { 0.8, 1.8 } }, 6)
	w("grafit", ATRAMENT):toczone(CF(), { { 0, 0 }, { 0.27, 0.6 } }, 6)
	w("trzon", ZLOTO):cien(0.86, 1):toczone(CF(), { { 0.78, 1.75 }, { 0.82, 1.85 }, { 0.82, 7.4 }, { 0, 7.4 } }, 6)
	w("skuwka", RGB(214, 226, 246)):walec(CF(0, 7.7, 0), 0.88, 0.8, 0.12, 12)
	w("gumka", ROZ):walec(CF(0, 8.4, 0), 0.8, 1.0, 0.35, 12)
end

-- ten sam but i notatnik na półki: kilkanaście razy mniej trójkątów, skala jak u dużych
local function butek(w)
	local function plat(s, z0, z1, d, nv)
		return s:powloka(12, nv, function(u, v) return naBucie(z0 + (z1 - z0) * v, u * TAU, d) end, function(_, v)
			local z = z0 + (z1 - z0) * v
			local _, g = przekroj(z)
			return V3(0, (1 + g) / 2, z * 0.92)
		end, true)
	end
	plat(w("cholewka", KORAL):cien(0.80, 1), -6.14, 6.09, 0, 12)
	plat(w("nosek", BIEL):cien(0.86, 1), -6.14, -3.5, 0.1, 4)
	w("nosek"):pudlo(CF(0, 0.7, 0), V3(5.4, 1.4, 12.6), 0.6):kula(CF(0, 7.05, 3.1), V3(4.2, 1.1, 5), 10, 4)
	for _, z in { -2.5, -1.2, 0.1 } do w("sznurowki", BIEL):rura({ naBucie(z, pi * 0.24, 0.2), naBucie(z, pi * 0.5, 0.2), naBucie(z, pi * 0.76, 0.2) }, 0.3, 4, true) end
end
local function notes(w)
	w("okladka", RGB(66, 128, 246)):cien(0.82, 1):pudlo(CF(0, 4.8, 0), V3(9.4, 9.6, 2.2), 0.4)
	w("kartki", RGB(255, 246, 230)):pudlo(CF(0.3, 4.8, 0), V3(9.2, 9.0, 1.4), 0.2)
	w("lapa", BIEL):lapa(CF(0.5, 4.65, -1.05) * NA_PRZOD, 2.5, 0.4, 7)
	w("spirala", RGB(255, 206, 96)):pudlo(CF(-4.6, 4.8, 0), V3(1.0, 8.6, 2.9), 0.4)
end

---------------------------------------------------------------- BRAMY STREF (układ bramy: przód w −Z, przejście |x| < 4.5)
local function portal(w)
	local ob = { { 5.0, -5.1, 0, 0 }, { -5.0, -5.1, 0, 0 } } -- drzwi z półkolem u góry
	for i = 0, 20 do
		local f = pi - i / 20 * pi
		table.insert(ob, { cos(f) * 5.0, sin(f) * 5.0, 0, 0 })
	end
	w("tafla", BLEKIT, NEON):plama(CF(0, 5.1, 0.2) * KAT(-pi / 2, 0, 0) * KAT(0, 0, 0), ob)
end
local function wir(w)
	for a = 0, 2 do
		local s = w("wir", BIEL, NEON, 0.02)
		local od = #s.p + 1
		s:krycie(1):powloka(2, 22, function(u, v)
			local r = 0.3 + 4.3 * v
			local f = a / 3 * TAU + 3.1 * v ^ 0.8 + (u - 0.5) * (0.95 - 0.25 * v)
			return V3(cos(f) * r, sin(f) * r, 0)
		end, function() return V3(0, 0, 1) end, false)
		for i = od, #s.p do s.a[i] = 0.62 * sin(pi * min(1, 0.12 + 0.88 * ((i - od) // 2) / 22)) end
	end
end
local function bramaTrawa(w)
	local p = { V3(-6.3, -0.4, 0), V3(-6.1, 2.6, 0.1), V3(-6.4, 5.4, 0), V3(-5.7, 8.0, 0), V3(-3.9, 9.9, 0), V3(-1.4, 10.8, 0), V3(1.4, 10.8, 0), V3(3.9, 9.9, 0), V3(5.7, 8.0, 0), V3(6.4, 5.4, 0), V3(6.1, 2.6, 0.1), V3(6.3, -0.4, 0) }
	w("pnie", RGB(166, 104, 62)):cien(0.72, 1):rura(p, function(x) return 1.25 - 0.45 * sin(pi * x) end, 10)
	for _, x in { -1, 1 } do
		for j = 0, 2 do w("pnie"):rura({ V3(x * 6.3, 1.0, 0), V3(x * (6.3 + 1.3 * cos(j * 2.1)), 0.3, 1.3 * sin(j * 2.1)), V3(x * (6.3 + 2.1 * cos(j * 2.1)), -0.3, 2.1 * sin(j * 2.1)) }, 0.45, 7) end
	end
	local s = w("liscie", RGB(92, 194, 72)):cien(0.66, 1)
	for i, q in { { -6.6, 8.6, 3.8 }, { -4.6, 10.6, 4.2 }, { -1.8, 12.0, 4.4 }, { 1.6, 12.1, 4.5 }, { 4.6, 10.7, 4.2 }, { 6.7, 8.5, 3.7 }, { -7.7, 6.6, 2.6 }, { 7.7, 6.5, 2.6 } } do s:kula(CF(q[1], q[2], 0.4 * sin(i * 2)), V3(1, 0.86, 0.95) * q[3], 12, 8) end
	for i = 1, 13 do
		local x = -7.4 + 14.8 * (i - 0.5) / 13
		local y = 7.0 + 5.4 * math.sqrt(max(0, 1 - (x / 8.6) ^ 2)) - 1.0 + 1.5 * los(i, 41)
		w(if i % 2 == 0 then "kwiatyA" else "kwiatyB", if i % 2 == 0 then RGB(255, 250, 250) else RGB(255, 128, 176)):kula(CF(x, y, -1.95 - 0.1 * los(i, 42)), V3(0.95, 0.95, 0.5), 9, 5)
		w("srodki", ZLOTO):kula(CF(x, y, -2.22 - 0.1 * los(i, 42)), V3(0.42, 0.42, 0.3), 7, 4)
	end
end
local function bramaPustynia(w)
	for _, x in { -1, 1 } do
		for i, q in { { 4.4, 1.4 }, { 3.7, 2.5 }, { 3.5, 2.5 }, { 3.3, 2.5 }, { 3.9, 1.1 } } do
			local y = ({ 0.6, 2.5, 5.0, 7.5, 9.3 })[i]
			w(if i % 2 == 1 then "a" else "b", if i % 2 == 1 then RGB(226, 140, 84) else RGB(250, 190, 116)):cien(0.84, 1):pudlo(CF(x * 6.7, y, 0) * KAT(0, 0.03 * sin(i * 4 + x), 0), V3(q[1], q[2] + 0.1, q[1]), 0.32)
		end
		w("znak", RGB(70, 190, 200)):lapa(CF(x * 6.7, 5.0, -1.78) * NA_PRZOD, 1.0, 0.24, 10)
		-- uszy
		w("b"):placek(CF(x * 4.0, 13.4, 0) * KAT(-pi / 2, 0, 0) * KAT(0, -x * 0.2, 0), B.gwiazda(3, 2.7, 1.55, 21), { { -0.4, -0.9 }, { 0, -0.6 }, { 0, 0.6 }, { -0.4, 0.9 } })
		w("ucho", RGB(255, 128, 110)):placek(CF(x * 4.0, 13.3, -0.86) * KAT(-pi / 2, 0, 0) * KAT(0, -x * 0.2, 0), B.gwiazda(3, 1.5, 0.85, 15), { { -0.1, -0.2 }, { 0, 0 }, { -0.1, 0.2 } })
	end
	w("b"):pudlo(CF(0, 11.0, 0), V3(18.4, 2.5, 4.2), 0.5, 2)
	w("a"):pudlo(CF(0, 12.4, 0), V3(13.6, 0.7, 3.6), 0.25)
	w("b"):pudlo(CF(0, 13.2, 0), V3(8.8, 1.6, 2.6), 0.5, 2)
	for i = 0, 6 do w("znak"):pudlo(CF(-7.8 + 2.6 * i, 10.2, -2.1), V3(1.5, 0.5, 0.3), 0.12) end
	w("oko", RGB(255, 186, 70), NEON):kula(CF(0, 13.3, -1.3), V3(1.5, 1.5, 0.5), 14, 7)
end
local function bramaCandy(w)
	for _, x in { -1, 1 } do
		w("laska", BIEL):cien(0.84, 1):walec(CF(x * 6.3, 2.6, 0), 1.15, 5.8, 0.2, 16)
		local p = {}
		for i = 0, 26 do
			local f = i / 26 * 2.6 * TAU
			p[i + 1] = V3(x * 6.3 + cos(f) * 0.98, 0.15 + 5.1 * i / 26, sin(f) * 0.98)
		end
		w("pasek", ROZ):cien(0.86, 1):rura(p, 0.36, 7)
		w("podstawa", LILA):cien(0.78, 1):walec(CF(x * 6.3, 0.35, 0), 1.75, 1.0, 0.35, 16)
	end
	w("paczek", RGB(246, 184, 116)):cien(0.8, 1):obrecz(CF(0, 5.3, 0) * KAT(-pi / 2, 0, 0), 6.3, 1.45, 28, 12, 0, pi)
	-- polewa z kroplami na pączku
	local s = w("polewa", RGB(255, 104, 182)):cien(0.84, 1)
	s:powloka(13, 40, function(u, v)
		local f = 0.03 + (pi - 0.06) * v
		local g = (u - 0.5) * (2.9 + 0.5 * sin(v * 47) + 0.35 * sin(v * 23 + 1))
		local R = 6.3 + cos(g) * 1.58
		return V3(cos(f) * R, 5.3 + sin(f) * R, sin(g) * 1.58)
	end, function(_, v)
		local f = 0.03 + (pi - 0.06) * v
		return V3(cos(f) * 6.3, 5.3 + sin(f) * 6.3, 0)
	end, false)
	for i = 1, 30 do -- posypka
		local f, g = 0.12 + (pi - 0.24) * (i - 0.5) / 30, (los(i, 51) - 0.5) * 2.0 - 0.25
		local e = V3(cos(f), sin(f), 0)
		local n = e * cos(g) + V3(0, 0, 1) * sin(g)
		local p = V3(0, 5.3, 0) + e * 6.3 + n * 1.62
		local d = n:Cross(V3(los(i, 52) - 0.5, los(i, 53) - 0.5, los(i, 54) - 0.5)).Unit * 0.3
		w("posypka" .. i % 3, ({ [0] = BIEL, ZLOTO, BLEKIT })[i % 3]):rura({ p - d, p + d }, 0.14, 5)
	end
end

---------------------------------------------------------------- ZAGRODY (układ zagrody: wejście w −Z)
local function zagroda(w)
	local z = D.ZAGRODY[1]
	local sx, sz, we = z.szer / 2, z.gl / 2, D.WEJSCIE / 2
	local ob = B.prost(sx, sz, 1.2, 4)
	w("ziemia", RGB(255, 220, 190)):plama(CF(0, -0.03, 0), ob, -0.2)
	w("brzeg", ROZ):pas(CF(0, -0.012, 0), ob, -1.5, -1.0)
	local s, l = w("sztachety", BIEL):cien(0.80, 1), w("listwy", ROZ):cien(0.9, 1)
	local function bok(a, b)
		local d = b - a
		local n = math.max(1, math.round(d.Magnitude / 1.9))
		local cf = CFrame.lookAt(a, b)
		for i = 0, n - 1 do s:pudlo(cf * CF(0, 1.15 + 0.12 * (i % 2), -d.Magnitude * (i + 0.5) / n), V3(0.36, 2.5, 1.02), 0.18) end
		for _, y in { 0.75, 1.75 } do l:pudlo(cf * CF(0, y, -d.Magnitude / 2), V3(0.56, 0.36, d.Magnitude), 0.15) end
	end
	bok(V3(-sx, 0, -sz), V3(-sx, 0, sz))
	bok(V3(-sx, 0, sz), V3(sx, 0, sz))
	bok(V3(sx, 0, sz), V3(sx, 0, -sz))
	bok(V3(sx, 0, -sz), V3(we, 0, -sz))
	bok(V3(-we, 0, -sz), V3(-sx, 0, -sz))
	for _, x in { -1, 1 } do
		for _, q in { { sx, -sz, 3.0 }, { sx, sz, 3.0 }, { we, -sz, 5.2 } } do
			s:pudlo(CF(x * q[1], q[3] / 2, q[2]), V3(0.95, q[3] + 0.2, 0.95), 0.3)
			w("kule", ROZ):cien(0.8, 1):kula(CF(x * q[1], q[3] + 0.45, q[2]), V3(1.35, 1.35, 1.35), 12, 8)
		end
	end
	-- łuk nad wejściem z kocim odciskiem
	local p = {}
	for i = 0, 12 do
		local f = pi * (1 - i / 12)
		p[i + 1] = V3(cos(f) * we, 5.2 + 1.7 * sin(f), -sz)
	end
	l:rura(p, 0.30, 8)
	w("kule"):placek(CF(0, 7.0, -sz) * NA_PRZOD, B.kolo(0.01, 18), { { 1.0, -0.36 }, { 1.2, -0.2 }, { 1.2, 0.2 }, { 1.0, 0.36 } })
	s:lapa(CF(0, 6.95, -sz - 0.36) * NA_PRZOD, 0.72, 0.2, 9)
end
local function tabliczka(w)
	w("slup", RGB(255, 246, 246)):cien(0.76, 1):walec(CF(0, 1.9, 0.1), 0.24, 3.9, 0.08, 10)
	w("rama", ROZ):cien(0.84, 1):pudlo(CF(0, 4.6, 0), V3(6.8, 2.5, 0.5), 0.24, 2)
	w("tlo", ATRAMENT):pudlo(CF(0, 4.6, 0), V3(6.2, 1.9, 0.62), 0.1)
end
local function trojkacik(w) -- chorągiewka: u góry y = 0
	w("ch", ROZ):cien(0.8, 1):plachta(CF(), { { V3(-0.62, 0, 0), V3(0, 0, 0), V3(0.62, 0, 0) }, { V3(-0.34, -0.75, 0.05), V3(0, -0.78, 0.08), V3(0.34, -0.75, 0.05) }, { V3(-0.07, -1.35, 0), V3(0, -1.42, 0), V3(0.07, -1.35, 0) } })
end
local TECZA = { RGB(255, 112, 140), RGB(255, 176, 96), RGB(255, 222, 120), RGB(124, 222, 150), RGB(112, 190, 255), RGB(186, 140, 250) }
local function tecza(w)
	for i, kol in TECZA do w("t" .. i, kol:Lerp(BIEL, 0.25), GLAD):obrecz(CF() * KAT(-pi / 2, 0, 0), 62 - 3.0 * i, 1.6, 40, 6, 0, pi) end
end

---------------------------------------------------------------- sprzedawcy: model kotka z innym futrem i strojem
-- barwy w DaneKota: 1 futro, 2 pręgi, 3 pyszczek i brzuch, 7 środek ucha, 8 ubranie, 9 dodatki, 12 i 13 szalik, 14 brwi
local WIEKSZY = 1.25 -- sprzedawca jest większy od gracza, żeby było go widać z placu
local KOTY = {
	buty = { futro = "7C8FB8", pregi = "566892", jasne = "F2F6FF", stroj = "FF5A5E", dodatki = "FFD24A", ucho = "F2A7B8", szal = { "D9373F", "FF5A5E" }, brwi = "3C4870" },
	bramki = { futro = "FFF3E6", pregi = "F0C596", jasne = "FFFFFF", stroj = "36B25C", dodatki = "FFFFFF", ucho = "F7A7A7", szal = { "1F8A46", "36B25C" }, brwi = "B98A5C" },
	notatniki = { futro = "4C4070", pregi = "352B54", jasne = "D9CCF5", stroj = "8A5CF0", dodatki = "FFD24A", ucho = "E08BC0", szal = { "D99A2E", "FFC94A" }, brwi = "FFD24A" },
}
local function czapka(w) w("czapa", KORAL):cien(0.84, 1):kula(CF(0, 2.28, 0.05), V3(2.5, 1.5, 2.3), 14, 7):pudlo(CF(0, 2.24, -1.5) * KAT(-0.10, 0, 0), V3(1.9, 0.18, 1.3), 0.09, 2) w("guzik", BIEL):kula(CF(0, 3.02, 0.05), V3(0.4, 0.26, 0.4), 8, 4):lapa(CF(0, 2.62, -0.86) * KAT(0.5, 0, 0) * NA_PRZOD, 0.34, 0.12, 7) end
local function opaska(w) -- opaska trenera i gwizdek
	w("czapa", RGB(54, 178, 92)):cien(0.84, 1):placek(CF(), B.prost(1.40, 1.24, 0.5, 4), { { 0, 1.86 }, { 0.08, 1.92 }, { 0.08, 2.26 }, { 0, 2.32 } }, false)
	w("biel", BIEL):placek(CF(), B.prost(1.40, 1.24, 0.5, 4), { { 0.06, 2.0 }, { 0.12, 2.03 }, { 0.12, 2.14 }, { 0.06, 2.17 } }, false)
end
local function biret(w)
	w("czapa", ATRAMENT):cien(0.8, 1):walec(CF(0, 2.45, 0.05), 1.1, 0.7, 0.1, 14):pudlo(CF(0, 2.86, 0.05) * KAT(0, pi / 4, 0), V3(2.5, 0.2, 2.5), 0.09)
	w("zlote", ZLOTO):kula(CF(0, 3.0, 0.05), V3(0.36, 0.24, 0.36), 8, 4):rura({ V3(0, 3.0, 0.05), V3(0.9, 3.0, -0.5), V3(1.5, 2.8, -0.75), V3(1.6, 2.2, -0.8) }, 0.07, 5):walec(CF(1.6, 2.0, -0.8), 0.17, 0.6, 0.06, 8)
	for _, x in { -1, 1 } do w("zlote"):obrecz(CF(0.69 * x, 1.42, -1.36) * KAT(pi / 2, 0, 0), 0.52, 0.075, 18, 5) end
	w("zlote"):rura({ V3(-0.18, 1.45, -1.36), V3(0, 1.5, -1.38), V3(0.18, 1.45, -1.36) }, 0.07, 5)
end

---------------------------------------------------------------- budowa
local WZORY = {
	wyspa = wyspa, drogi = drogi, lada = lada, markiza = markiza, krag = krag, but = but, butek = butek, notes = notes, pudelko = pudelko, bramka = bramka, murawa = murawa, ksiazki = ksiazki, notatnik = notatnik, olowek = olowek,
	portal = portal, wir = wir, bramaTrawa = bramaTrawa, bramaPustynia = bramaPustynia, bramaCandy = bramaCandy, zagroda = zagroda, tabliczka = tabliczka, choragiewka = trojkacik, tecza = tecza,
	czapka = czapka, opaska = opaska, biret = biret,
}
function M.nowe(rodzic)
	local dom = Instance.new("Folder")
	dom.Name = "Lobby"
	local s = setmetatable({ dom = dom, rodzic = rodzic, ruch = {}, koty = {}, tabl = {}, neony = {} }, M)
	local osobne = {} -- warstwy, które na mapie zmieniają barwę; reszta wzoru skleja się w jedną siatkę
	for w in string.gmatch("lizak.tarcza wata.korona krzak.lisc kwiaty.platki pianka.a pianka.c lampa.czapka pilka.laty pilka.biel butek.cholewka bramka.plotno notes.okladka lada.lada lada.tyl "
		.. "markiza.pas krag.tarcza skrawek.ziemia skrawek.brzeg zagroda.ziemia zagroda.brzeg zagroda.listwy zagroda.kule tabliczka.rama choragiewka.ch wysepka.dol chmura.puch portal.tafla wir.wir", "%S+") do osobne[w] = true end
	local k = B.klocki(dom, nil, C, osobne)
	s.kl = k
	for n, f in WZORY do k.wzor(n, f) end
	O.daj(k, { "lizak", "wata", "pianka", "drzewo", "krzak", "kwiaty", "trawka", "kaktus", "palma", "skala", "chmura", "wysepka", "pilka", "lampa" })
	local RZUCA = { wata = 1.7, lizak = 0.7, drzewo = 2.1, krzak = 1.6, kaktus = 1.4, palma = 1.6, skala = 2.1 }
	local function daj(n, cf, sk, kol)
		if RZUCA[n] and cf.Y == 0 and type(sk) == "number" then k.cien(cf, RZUCA[n] * sk) end
		return k.daj(n, cf, sk, kol)
	end
	local function rusza(o, f) table.insert(s.ruch, { cz = o.cz, f = f }) end -- f(t) → CFrame w układzie lobby

	-- niebo: błękit, który przy chmurach robi się różowy
	local pasy = { { 0, RGB(178, 116, 224) }, { 0.34, RGB(222, 126, 214) }, { 0.49, RGB(246, 158, 212) }, { 0.55, RGB(170, 176, 248) }, { 0.64, RGB(96, 152, 246) }, { 1, RGB(56, 98, 222) } }
	for _, q in pasy do q[2] = S.E(q[2]) end -- barwy z ekranu przeliczone na Neon, inaczej jasne niebo wychodzi białe
	local niebo = S.niebo(230, -230, 230, pasy, true)
	niebo.Name, niebo.Size, niebo.CFrame, niebo.Parent = "Niebo", niebo.Size * 2.4, C, dom
	for _, q in { { 545, pasy[#pasy][2] }, { -545, pasy[1][2] } } do k.b(V3(1, 1110, 1110), q[2], CF(0, q[1], 0) * KAT(0, 0, pi / 2), B.WALEC, NEON) end

	daj("wyspa", CF())
	daj("drogi", CF())

	-- odciski łap prowadzą ze startu do sklepów i do bram
	k.wzor("slad", function(w) w("l", BIEL):lapa(CF(), 0.8, 0.07, 8) end)
	local function slady(do_, n, od)
		local a = D.START
		local d = (do_ - a) * V3(1, 0, 1)
		local cf = CFrame.lookAlong(a, d.Unit)
		for i = 1, n do
			local x = od + (d.Magnitude - od - 5.5) * (i - 1) / (n - 1)
			daj("slad", cf * CF((if i % 2 == 0 then 0.75 else -0.75), 0.012, -x))
		end
	end
	for _, q in D.SKLEPY do slady(q.p, 7, 10.5) end
	for _, q in D.BRAMY do slady(q.p, 9, 10.5) end

	-- szyld: zaokrąglona ramka i tablica z napisem
	k.wzor("szyld", function(w) w("rama", BIEL):cien(0.86, 1):pudlo(CF(0, 0, 0.12), V3(10, 2.5, 0.5), 0.24, 2) end)
	local function szyld(cf, szer, wys, tlo, tekst, kolor)
		daj("szyld", cf, V3((szer + 0.7) / 10, (wys + 0.6) / 2.5, 1))
		B.napis(k.b(V3(szer, wys, 0.36), tlo, cf), Enum.NormalId.Front, tekst, kolor, 0.94)
	end

	-- sklepy
	local STROJE = {
		buty = { lada = KORAL, tyl = RGB(38, 122, 140), kol = KORAL, dach = 9.0, napis = "SHOES", tab = KORAL },
		bramki = { lada = RGB(58, 176, 92), tyl = RGB(28, 104, 84), kol = RGB(58, 176, 92), dach = 9.0, napis = "GOALS", tab = RGB(40, 150, 78) },
		notatniki = { lada = LILA, tyl = RGB(84, 52, 156), kol = RGB(66, 128, 246), dach = 9.0, napis = "NOTEBOOKS", tab = RGB(66, 128, 246) },
	}
	for id, st in STROJE do
		local q = D.SKLEPY[id]
		local cf = q.cf
		daj("lada", cf, nil, { lada = st.lada, tyl = st.tyl })
		for i = 0, 8 do daj("markiza", cf * CF(-8.8 + 2.2 * i, st.dach, -6.1), V3(1.1, 1, 1), { pas = if i % 2 == 0 then st.kol else BIEL }) end
		local kr = daj("krag", CF(q.p), nil, { tarcza = st.kol })
		table.insert(s.neony, { p = kr.swiatlo, f = q.p.X, kol = RGB(255, 210, 130) })
		-- szyld nad daszkiem
		szyld(cf * CF(0, 10.05, -7.0), if #st.napis > 6 then 11.5 else 7.5, 1.8, st.tab, st.napis, BIEL)
	end
	local b = D.SKLEPY.buty.cf
	daj("pudelko", b)
	local bc = b * CF(0, 11.3, 0.2) * KAT(0, -pi / 2, 0)
	rusza(daj("but", bc, 1.16), function(t) return bc * KAT(0.035 * sin(t * 1.4), 0.10 * sin(t * 0.7), 0) end)
	for i = 0, 7 do -- buty na półkach
		local kol = CUKIERKI[(i * 2) % 6 + 1]
		daj("butek", b * CF(-5.7 + 3.8 * (i % 4), 3.72 + 2.6 * (i // 4), 3.9) * KAT(0, 0.9, 0), 0.19, { cholewka = kol })
	end
	for _, x in { -1, 1 } do daj("butek", b * CF(x * 5.4 + 0.5 * x, 3.12, -4.7) * KAT(0, x * 0.5 + 0.2, 0), 0.24, { cholewka = if x > 0 then BLEKIT else ZLOTO }) end

	b = D.SKLEPY.bramki.cf
	daj("murawa", b)
	daj("bramka", b * CF(0, 10.8, -1.6), 1.12)
	local pc = b * CF(-2.6, 12.8, -3.6)
	rusza(daj("pilka", pc, 2), function(t)
		local h = abs(sin(t * 2.2))
		return pc * CF(0, 1.5 * h, 0) * KAT(t * 0.8, 0, t * 0.5)
	end)
	for i = 0, 5 do daj("pilka", b * CF(-5.5 + 4.4 * (i % 3) + 1.1 * (i // 3), 4.35 + 2.6 * (i // 3), 3.9) * KAT(i, i * 2, 0), 0.68, { laty = ({ KORAL, ATRAMENT, BLEKIT })[i % 3 + 1] }) end
	for i, x in { -5.4, 5.4 } do daj("bramka", b * CF(x, 3.1, -4.9), 0.24, { plotno = if i == 1 then KORAL else ZLOTO }) end

	b = D.SKLEPY.notatniki.cf
	daj("ksiazki", b)
	local nc = b * CF(1.4, 11.05, 1.0) * KAT(0.10, 0.12, 0)
	rusza(daj("notatnik", nc, 0.98), function(t) return nc * KAT(0, 0.05 * sin(t * 0.8), 0.025 * sin(t * 1.3)) end)
	local oc = b * CF(-7.2, 11.3, -1.4) * KAT(0, 0.4, 0.20)
	rusza(daj("olowek", oc, 0.96), function(t) return oc * CF(0, 0.35 * abs(sin(t * 1.6)), 0) * KAT(0, 0.3 * sin(t * 0.8), 0.05 * sin(t * 1.6)) end)
	for i = 0, 7 do daj("notes", b * CF(-5.7 + 3.8 * (i % 4), 3.68 + 2.6 * (i // 4), 3.9) * KAT(0.1, 0.2, 0), 0.165, { okladka = CUKIERKI[(i * 5) % 6 + 1] }) end
	for _, x in { -1, 1 } do daj("notes", b * CF(x * 5.6, 3.12, -4.6) * KAT(0.2, -x * 0.3, 0), 0.2, { okladka = if x > 0 then RGB(142, 84, 214) else RGB(196, 128, 40) }) end

	-- bramy stref: każda stoi na skrawku swojej krainy
	local STREFY = {
		trawa = { ziemia = RGB(132, 220, 92), brzeg = RGB(86, 184, 70), portal = RGB(70, 200, 96), brama = "bramaTrawa", tab = RGB(150, 90, 52), y = 12.0, z = -2.7 },
		pustynia = { ziemia = RGB(250, 206, 130), brzeg = RGB(232, 158, 88), portal = RGB(250, 140, 50), brama = "bramaPustynia", tab = RGB(48, 150, 164), y = 11.05, z = -2.5 },
		candy = { ziemia = RGB(255, 170, 214), brzeg = RGB(250, 110, 186), portal = RGB(246, 84, 190), brama = "bramaCandy", tab = LILA, y = 11.9, z = -2.1 },
	}
	k.wzor("skrawek", function(w)
		local ob = B.obrys(40, function(u) return cos(u * TAU) * 11.5 * (1 + 0.05 * sin(u * TAU * 5)), sin(u * TAU) * 8.8 * (1 + 0.06 * sin(u * TAU * 4 + 1)) end)
		w("brzeg", ROZ):plama(CF(0, -0.032, 0), ob, 0.6)
		w("ziemia", KREM):plama(CF(0, -0.008, 0), ob)
	end)
	for id, st in STREFY do
		local q = D.BRAMY[id]
		local cf = q.cf
		daj("skrawek", cf * CF(0, 0, 1.5), nil, { ziemia = st.ziemia, brzeg = st.brzeg })
		daj(st.brama, cf)
		daj("portal", cf, nil, { tafla = st.portal })
		local w1 = cf * CF(0, 5.1, -0.05)
		rusza(daj("wir", w1, nil, { wir = st.portal:Lerp(BIEL, 0.55) }), function(t) return w1 * KAT(0, 0, t * 0.9) end)
		local wpis = Katalog.wg.STREFY[id]
		szyld(cf * CF(0, st.y, st.z) * KAT(-0.06, 0, 0), 12, 2.2, st.tab, wpis.nazwa, BIEL)
		szyld(cf * CF(0, st.y - 2.3, st.z + 0.1), 6.4, 1.3, ATRAMENT, "POWER " .. Liczby.skrot(wpis.sila), RGB(255, 226, 150))
	end
	b = D.BRAMY.trawa.cf
	for _, q in { { -9.5, 4.5, 1.25 }, { 8.6, 5.5, 1.05 }, { -2, 7.5, 1.35 } } do daj("drzewo", b * CF(q[1], 0, q[2]) * KAT(0, q[1], 0), q[3]) end
	for i, q in { { -9.2, -1.8 }, { 9.0, -1.4 }, { -8.2, -4.2 }, { 8.4, -4 } } do daj("kwiaty", b * CF(q[1], 0, q[2]) * KAT(0, i, 0), 1.3, { platki = if i % 2 == 0 then BIEL else RGB(255, 150, 190) }) end
	b = D.BRAMY.pustynia.cf
	daj("kaktus", b * CF(-10.4, 0, 1.2), 1.0)
	daj("palma", b * CF(9.6, 0, 3.4) * KAT(0, 0.4, 0), 1.25)
	daj("skala", b * CF(10.4, 0, -2.0) * KAT(0, 0.7, 0), 0.8)
	daj("skala", b * CF(-9.9, 0, -2.6) * KAT(0, 2.4, 0), 0.6)
	b = D.BRAMY.candy.cf
	daj("lizak", b * CF(9.8, 0, 0.8), 1.7, { tarcza = BLEKIT })
	daj("lizak", b * CF(-9.8, 0, 1.6), 1.35, { tarcza = ZLOTO })
	daj("wata", b * CF(3.5, 0, 7), 2.0)
	daj("wata", b * CF(-9, 0, 6), 1.6, { korona = RGB(140, 196, 255) })
	daj("pianka", b * CF(-8.9, 0, -2.6), 1.3)
	daj("pianka", b * CF(9.1, 0, -3) * KAT(0, 2, 0), 1.2, { a = ZLOTO, c = ROZ })

	-- zagrody
	for i, z in D.ZAGRODY do
		local kol = ZAGRODY[i]
		daj("zagroda", z.cf, nil, { ziemia = kol:Lerp(RGB(255, 240, 214), 0.62), brzeg = kol:Lerp(BIEL, 0.25), listwy = kol, kule = kol })
		daj("tabliczka", z.tabliczka, nil, { rama = kol })
		local t = k.b(V3(6.0, 1.7, 0.7), ATRAMENT, z.tabliczka * CF(0, 4.6, 0))
		s.tabl[i] = { B.napis(t, Enum.NormalId.Front, "", BIEL, 0.82), B.napis(t, Enum.NormalId.Back, "", BIEL, 0.82) }
		s:tabliczka(i, nil)
	end

	-- latarnie wzdłuż drogi i chorągiewki między nimi
	for _, x in { -1, 1 } do
		local zz = { -31, -7, 17, 41 }
		for i, z in zz do
			daj("lampa", CF(x * 35.4, 0, z), 1.25, { czapka = CUKIERKI[(i + (if x > 0 then 3 else 0)) % 6 + 1] })
			if i > 1 then
				local a, c = V3(x * 35.4, 8.85, zz[i - 1]), V3(x * 35.4, 8.85, z) -- wysoko, żeby chorągiewki nie zasłaniały tabliczek z imionami
				local function lina(u) return a:Lerp(c, u) - V3(0, 0.7 * 4 * u * (1 - u), 0) end
				for j = 0, 7 do
					local p, q = lina(j / 8), lina((j + 1) / 8)
					k.b(V3(0.09, 0.09, (q - p).Magnitude + 0.04), KREM, CFrame.lookAt((p + q) / 2, q))
					daj("choragiewka", CF((p + q) / 2) * KAT(0, x * pi / 2, 0), 0.95, { ch = CUKIERKI[(j + i) % 6 + 1] })
				end
			end
		end
	end

	-- zieleń: rogi, przerwy między budynkami, brzegi
	for _, x in { -1, 1 } do
		for i, q in { { 47, -52, 2.5, 1 }, { 55, -44, 2.9, 2 }, { 41, -47, 1.9, 3 }, { 60, -35, 1.8, 1 }, { 49, 53, 2.6, 2 }, { 58, 46, 2.2, 1 }, { 40, 56, 1.8, 3 } } do
			daj("wata", CF(x * q[1], 0, q[2]) * KAT(0, i * 1.7 + x, 0), q[3], { korona = ({ RGB(252, 140, 208), RGB(136, 190, 255), RGB(188, 150, 250) })[q[4]] })
		end
		daj("lizak", CF(x * 46, 0, -39.5) * KAT(0, -x * 0.5, 0), 2.2, { tarcza = if x < 0 then ROZ else BLEKIT })
		daj("lizak", CF(x * 13.6, 0, -46.5), 2.1, { tarcza = if x < 0 then ZLOTO else LILA })
		daj("krzak", CF(x * 12.2, 0, -43.6), 1.35)
		daj("krzak", CF(x * 15.4, 0, -43.4) * KAT(0, 2, 0), 1.15, { lisc = RGB(70, 196, 150) })
		daj("kwiaty", CF(x * 13.8, 0, -42.4), 1.5, { platki = RGB(255, 140, 190) })
		daj("krzak", CF(x * 12.6, 0, 53) * KAT(0, 1, 0), 1.6)
		daj("kwiaty", CF(x * 12.4, 0, 51), 1.6, { platki = RGB(150, 200, 255) })
		daj("wata", CF(x * 13, 0, 56.5), 1.7, { korona = RGB(188, 150, 250) })
		for i, z in { -31.8, -7, 17, 41.6 } do -- między zagrodami i za nimi
			daj("krzak", CF(x * 63.6, 0, z) * KAT(0, i, 0), 1.7, { lisc = if i % 2 == 0 then RGB(70, 196, 150) else RGB(86, 190, 90) })
			daj("pianka", CF(x * 62.8, 0, z + 6) * KAT(0, i * 2, 0), 1.5, { a = CUKIERKI[i], c = CUKIERKI[i + 2] })
		end
		for i, q in { { 39.5, -36.5 }, { 43, -33.2 }, { 38.8, 44.4 }, { 44, 43 }, { 30.5, 45.6 }, { 57, -30.8 } } do daj(if i % 2 == 0 then "trawka" else "kwiaty", CF(x * q[1], -0.08, q[2]) * KAT(0, i * 2, 0), 1.6, if i % 2 == 0 then nil else { platki = CUKIERKI[i] }) end
	end

	-- cienie pod tym, co stoi na ziemi
	for _, q in D.SKLEPY do k.cien(q.cf * CF(0, 0, -1.4), 13.5, 9.6, 0.42) end
	for _, q in D.BRAMY do for _, x in { -1, 1 } do k.cien(q.cf * CF(x * 6.4, 0, 0), 3.6, 3.2, 0.40) end end
	for _, z in D.ZAGRODY do k.cien(z.tabliczka, 1.3, 1.1, 0.3) end
	for _, x in { -1, 1 } do for _, z in { -31, -7, 17, 41 } do k.cien(CF(x * 35.4, 0, z), 1.6, 1.6, 0.34) end end
	k.cienie(ATRAMENT)

	-- daleko: tęcza za sklepami, piłka jak księżyc, latające wyspy, chmury
	daj("tecza", CF(0, -16, -190) * KAT(0, 0, 0))
	local kc = CF(-96, 62, -210)
	rusza(daj("pilka", kc, 21, { biel = RGB(255, 236, 248), laty = RGB(176, 132, 232) }), function(t) return kc * KAT(0.3, t * 0.05, 0) end)
	for i, q in { { -92, 14, -96, 6.5 }, { 98, 20, -104, 7.5 }, { -46, 34, -150, 4.6 }, { 60, 40, -160, 4.2 }, { -118, 10, 20, 7 }, { 122, 16, 34, 7.5 }, { -70, 18, 130, 7 }, { 62, 24, 136, 6.5 }, { 0, 12, 150, 6 } } do
		local cf = CF(q[1], q[2], q[3]) * KAT(0, i * 1.3, 0)
		daj("wysepka", cf, q[4], { dol = if i % 2 == 0 then RGB(188, 130, 230) else RGB(240, 146, 206) })
		daj("wata", cf * CF(-0.8 * q[4], 0, 0.2), q[4] * 0.62, { korona = if i % 2 == 0 then RGB(252, 150, 214) else RGB(140, 192, 255) })
		daj("lizak", cf * CF(0.9 * q[4], 0, 0) * KAT(0, -i * 1.3, 0), q[4] * 0.5, { tarcza = CUKIERKI[i % 6 + 1] })
	end
	local ch = {}
	for i = 1, 20 do -- pierścień chmur pod wyspą
		local f = i / 20 * TAU
		local r = 128 + 46 * los(i, 61)
		table.insert(ch, { cos(f) * r, -34 + 14 * los(i, 62), sin(f) * r, 15 + 8 * los(i, 63) })
	end
	for i = 1, 14 do
		local f = i / 14 * TAU + 0.3
		table.insert(ch, { cos(f) * 250, 26 + 70 * los(i, 64), sin(f) * 250, 9 + 8 * los(i, 65) })
	end
	O.chmury(k, ch, RGB(255, 250, 255), RGB(255, 206, 236))

	s:_sprzedawcy()
	dom.Parent = rodzic
	s.jest = true
	return s
end

---------------------------------------------------------------- sprzedawcy
function M:_sprzedawcy()
	for id, st in KOTY do
		local barwy = table.clone(DaneKota.barwy)
		barwy[1], barwy[2], barwy[3], barwy[7], barwy[8], barwy[9] = st.futro, st.pregi, st.jasne, st.ucho, st.stroj, st.dodatki
		barwy[12], barwy[13], barwy[14] = st.szal[1], st.szal[2], st.brwi
		local p
		local stara = Postac.SKALA
		Postac.SKALA = stara * WIEKSZY -- skala jest czytana od razu, na początku budowy, więc zaraz wraca zwykła
		task.spawn(function() p = Postac.nowa({ kosci = DaneKota.kosci, siatki = DaneKota.siatki, barwy = barwy }, self.dom, false) end)
		Postac.SKALA = stara
		while not p do task.wait() end
		for _, o in p.oczy do o.lid.Color = Color3.fromHex(st.futro) end
		p.cien.Transparency = 1
		local glowa = self.kl.daj(if id == "buty" then "czapka" elseif id == "bramki" then "opaska" else "biret", CF(), WIEKSZY)
		self.koty[id] = { p = p, glowa = glowa.cz, cf = D.SKLEPY[id].kasa, macha = 0, f = #id * 1.7, wzrok = 0 }
	end
end
local RAMIE = { "RightUpperArm", "RightLowerArm", "RightHand" }
function M:_kot(k, t, dt, gracz)
	local p = k.p
	local blisko, wzrok = 0, 0.5 * sin(t * 0.5 + k.f)
	if gracz then
		local d = k.cf:PointToObjectSpace(gracz)
		local r = (d * V3(1, 0, 1)).Magnitude
		blisko = if r < 20 then 1 else 0
		if r < 34 then wzrok = math.clamp(math.atan2(-d.X, -d.Z), -1, 1) end
	end
	k.macha += (blisko - k.macha) * (1 - exp(-dt * 5))
	k.wzrok += (wzrok - k.wzrok) * (1 - exp(-dt * 4))
	local x = (t * 0.21 + k.f) % 1
	local hop = 0.35 * max(0, sin(min(1, x * 8) * TAU)) * (if x < 1 / 8 then 1 else 0) * (1 - k.macha) -- co kilka sekund podskakuje z nudów
	p:ustaw(C * k.cf, { t = t + k.f, dt = dt, wzrok = k.wzrok, skok = hop + 0.10 * k.macha * abs(sin(t * 5)) })
	if k.macha > 0.02 then -- macha prawą łapą
		local m = k.macha
		p:_reka(p.R, "Right", -8 + 172 * m, 12 + m * (14 + 24 * sin(t * 9)), 22 + m * 12 * sin(t * 9 + 0.8), 0)
		for _, c in p.cz do if table.find(RAMIE, c.k) then c.m.CFrame = p.R[c.k] end end
	end
	for _, c in k.glowa do c.CFrame = p.R.Head end
end

---------------------------------------------------------------- co klatkę
function M:ustaw(t, dt, stan)
	if not self.jest then return end
	local cz, cf = {}, {}
	for _, r in self.ruch do
		local q = C * r.f(t)
		for _, p in r.cz do
			table.insert(cz, p)
			table.insert(cf, q)
		end
	end
	workspace:BulkMoveTo(cz, cf, Enum.BulkMoveMode.FireCFrameChanged)
	local g = stan and stan.gracz
	for _, n in self.neony do n.p.Transparency = 0.02 + 0.45 * (0.5 + 0.5 * sin(t * 3 + n.f)) end
	for _, k in self.koty do self:_kot(k, t, dt or 1 / 60, g) end
end
function M:pokaz(tak)
	if tak == self.jest then return end
	self.jest = tak
	self.dom.Parent = if tak then self.rodzic else nil
end
function M:tabliczka(nr, tekst) -- nil: wolna zagroda
	for _, n in self.tabl[nr] do
		n.Text = tekst or "FREE SPOT"
		n.TextTransparency = if tekst then 0 else 0.45
	end
end
function M:usun()
	self.jest = false
	self.kl.zwolnij()
	self.dom:Destroy()
	table.clear(self.ruch)
	table.clear(self.koty)
end
return M
