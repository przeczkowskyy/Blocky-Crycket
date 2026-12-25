--!optimize 2
-- LOBBY: cukierkowy plac między dwiema ścianami. W +Z rząd sześciu zagród, w −Z wejście na łąkę, a po jego bokach trzy sklepy
-- (wielki but, wielka bramka, wielki notatnik na dachu) i złoty kotek na piłce. Środek jest pusty: tu się trenuje. Miejsca i kolizje: LobbyDane. Rysuje klient.
--   local s = Lobby.nowe(workspace)            -- oddaje klatki w czasie budowy; samo jeździ ze światem (Swiat.kotwicz)
--   s:ustaw(t, dt, { gracz = Vector3 })        -- gracz w układzie lobby; woła się zawsze, daleko od placu sam nic nie robi
--   s:mojaZagroda(nr)                          -- świecący krąg ulepszania przed zagrodą gracza (nil: brak)
--   s:pokaz(tak), s:tabliczka(nr, tekst), s:usun()
local RS = game:GetService("ReplicatedStorage")
local D = require(script.Parent.LobbyDane)
local Swiat = require(script.Parent.Swiat)
local B = require(script.Parent:WaitForChild("Strefy"):WaitForChild("Bryly"))
local O = require(script.Parent:WaitForChild("Strefy"):WaitForChild("Ozdoby"))
local K = require(script.Parent:WaitForChild("Strefy"):WaitForChild("Korytarz"))
local Postac = require(script.Parent.Postac)
local DaneKota = require(RS:WaitForChild("Pojedynek"):WaitForChild("Ataki"):WaitForChild("klebek"):WaitForChild("DaneKota"))
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi, abs, max, min, exp = math.sin, math.cos, math.pi, math.abs, math.max, math.min, math.exp
local TAU = 2 * pi
local NEON = B.NEON
local los = O.los
local NA_PRZOD = B.NA_PRZOD
local ROZ, KREM, BLEKIT, LILA, MIETA, ZLOTO = RGB(250, 120, 196), RGB(255, 236, 232), RGB(92, 178, 250), RGB(160, 118, 240), RGB(84, 214, 182), RGB(255, 196, 72)
local KORAL, ATRAMENT, BIEL = RGB(255, 88, 92), RGB(62, 40, 120), RGB(255, 250, 250)
local CUKIERKI = { ROZ, BLEKIT, ZLOTO, MIETA, LILA, KORAL }
local ZAGRODY = { RGB(255, 120, 120), RGB(255, 170, 70), RGB(110, 206, 96), RGB(80, 176, 250), RGB(166, 122, 244), RGB(250, 120, 200) } -- barwa każdej zagrody
local M = {}
M.__index = M
M.BARWY_ZAGROD = ZAGRODY

---------------------------------------------------------------- plac i drogi
local PLAC = { z = 10, a = 66.5, b = 33.5 } -- brzoskwiniowy bruk: środek (z) i połowy boków
local ZIEL = { z = 7.5, a = 47, b = 22 } -- zielone boisko do treningu
local ALEJA = 14.5 -- połowa szerokości drogi na łąkę
local WEJSCIE = D.Z[1] + D.OD -- tu zaczyna się łąka
local function drogi(w)
	local cz, zewn, wewn = CF(0, 0, PLAC.z), B.prost(PLAC.a, PLAC.b, 11, 10), B.prost(ZIEL.a, ZIEL.b, 9, 10)
	local zc = CF(0, 0, ZIEL.z)
	local k, d = w("kraweznik", RGB(250, 130, 190)), w("droga", RGB(255, 224, 214))
	-- aleja rozszerza się przy placu; jej koniec przykrywa fala trawy z łąki (y = −0.05)
	local function aleja(o)
		local r1, r2 = {}, {}
		for i = 0, 16 do
			local z = WEJSCIE + 0.3 + (PLAC.z - PLAC.b + 2 - WEJSCIE) * i / 16
			local x = ALEJA + o + 9 * max(0, (i - 9) / 7) ^ 2
			r1[i + 1], r2[i + 1] = V3(-x, 0, z), V3(x, 0, z)
		end
		return { r1, r2 }
	end
	k:plama(cz * CF(0, -0.095, 0), zewn, 0.7):plachta(CF(0, -0.095, 0), aleja(0.7))
	d:plama(cz * CF(0, -0.075, 0), zewn):plachta(CF(0, -0.075, 0), aleja(0))
	k:pas(zc * CF(0, -0.05, 0), wewn, 0, 0.7)
	w("plac", RGB(124, 218, 116)):plama(zc * CF(0, -0.045, 0), wewn)
	local dx = 2 * ZIEL.a / 13
	for i = 1, 11, 2 do w("pasy", RGB(102, 202, 104)):plama(CF(-ZIEL.a + dx * (i + 0.5), -0.02, ZIEL.z), B.prost(dx / 2, ZIEL.b - 0.16, 0.05, 1)) end
	-- białe linie: brzeg placu, środek i koło startu z kocim odciskiem
	local l = w("linie", BIEL)
	l:pas(zc * CF(0, 0.012, 0), wewn, -1.5, -1.1)
	l:pas(CF(D.START + V3(0, 0.012, 0)), B.kolo(7, 56), -0.4, 0)
	for _, z in { -1, 1 } do
		l:plama(CF(z * 26.25, 0.012, D.START.Z), B.prost(19.25, 0.2, 0.05, 1))
		l:pas(CF(z * 27, 0.012, D.START.Z), B.kolo(4.4, 40), -0.36, 0) -- małe koła: tu ćwiczą goście
	end
	l:lapa(CF(D.START), 2.5, 0.06, 18)
	-- place przed sklepami i pomnikiem, wejścia do zagród
	for _, q in D.SKLEPY do
		k:plama(CF(q.p + V3(0, -0.05, 0)), B.kolo(6.6, 40))
		d:plama(CF(q.p + V3(0, -0.03, 0)), B.kolo(6.0, 40))
	end
	k:plama(D.POMNIK * CF(0, -0.05, 0), B.kolo(10.6, 48))
	d:plama(D.POMNIK * CF(0, -0.03, 0), B.kolo(10, 48))
	-- odciski łap prowadzą ze startu do sklepów i na łąkę
	local function slady(do_, n, od, ku)
		local ruch = (do_ - D.START) * V3(1, 0, 1)
		local cf = CFrame.lookAlong(D.START, ruch.Unit)
		for i = 1, n do w("lapki", BIEL):lapa(cf * CF(if i % 2 == 0 then 0.75 else -0.75, 0, -(od + (ruch.Magnitude - od - ku) * (i - 1) / (n - 1))), 0.8, 0.075, 8) end
	end
	for _, q in D.SKLEPY do slady(q.p, 11, 10.5, 6) end
	slady(V3(0, 0, WEJSCIE), 11, 10.5, 1.5)
end

---------------------------------------------------------------- wspólne części sklepów (układ sklepu: przód w −Z)
local function lada(w)
	w("podest", KREM):cien(0.8, 1):pudlo(CF(0, 0.2, 0), V3(21, 0.9, 13), 0.35)
	w("lada", ROZ):cien(0.74, 1):pudlo(CF(0, 1.6, -4.7), V3(14.4, 2.2, 1.7), 0.4)
	w("blat", KREM):cien(0.9, 1):pudlo(CF(0, 2.85, -4.75), V3(15.2, 0.46, 2.4), 0.22)
	w("tyl", ATRAMENT):cien(0.78, 1):pudlo(CF(0, 4.8, 5.0), V3(19, 8.8, 1), 0.3)
	-- plecy sklepu widać z łąki
	w("plecy", ROZ):cien(0.74, 1):pudlo(CF(0, 4.7, 5.8), V3(20.4, 9.2, 0.7), 0.3)
	for i = -2, 2 do w("listwy", KREM):cien(0.8, 1):pudlo(CF(4.8 * i, 4.7, 6.2), V3(0.5, 9.0, 0.36), 0.14) end
	w("listwy"):placek(CF(0, 5.2, 6.3) * KAT(0, pi, 0) * NA_PRZOD, B.kolo(0.01, 24), { { 2.0, -0.3 }, { 2.3, 0 }, { 2.0, 0.3 } }):pudlo(CF(0, 0.9, 6.25), V3(20.6, 0.7, 0.5), 0.2)
	w("plecy"):lapa(CF(0, 5.1, 6.55) * KAT(0, pi, 0) * NA_PRZOD, 1.35, 0.3, 11)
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

---------------------------------------------------------------- POMNIK: złoty kotek z łapą na wielkiej piłce (kotek to Postac, patrz _pomnik)
local function cokol(w) -- przód w −Z
	w("stopien", KREM):cien(0.8, 1):walec(CF(0, 0.45, 0), 6.4, 1.1, 0.3, 40)
	w("rant", ROZ):cien(0.84, 1):obrecz(CF(0, 0.98, 0), 6.15, 0.24, 44, 7)
	w("cokol", LILA):cien(0.72, 1):walec(CF(0, 1.9, 0), 5.1, 2.0, 0.35, 36)
	w("blat", KREM):cien(0.86, 1):walec(CF(0, 3.05, 0), 5.5, 0.7, 0.28, 40)
	for i = 0, 6 do -- złote łapki dookoła
		local f = (i - 3) * 0.52
		w("zloto", ZLOTO):lapa(CF(0, 1.85, 0) * KAT(0, f, 0) * CF(0, 0, -5.02) * NA_PRZOD, 0.62, 0.24, 8)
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
		local n = math.max(1, math.round(d.Magnitude / 2.3))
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
		for _, q in { { sx, -sz, 3.0 }, { sx, sz, 3.0 }, { we + 0.45, -sz, 8.3 } } do
			s:pudlo(CF(x * q[1], q[3] / 2, q[2]), V3(0.95, q[3] + 0.2, 0.95), 0.3)
			w("kule", ROZ):cien(0.8, 1):kula(CF(x * q[1], q[3] + 0.45, q[2]), V3(1.35, 1.35, 1.35), 12, 8)
		end
	end
end
local function brama(w) -- szyld z imieniem właściciela nad wejściem (napis dokłada M.nowe), nad nim koci odcisk
	local sz = D.ZAGRODY[1].gl / 2
	local s = w("biel", BIEL)
	w("rama", ROZ):cien(0.84, 1):pudlo(CF(0, 6.95, -sz), V3(9.6, 2.7, 0.62), 0.3, 2)
	w("rama"):placek(CF(0, 9.0, -sz) * NA_PRZOD, B.kolo(0.01, 20), { { 1.05, -0.36 }, { 1.25, -0.2 }, { 1.25, 0.2 }, { 1.05, 0.36 } })
	for _, z2 in { 0, pi } do s:lapa(CF(0, 8.95, -sz) * KAT(0, z2, 0) * CF(0, 0, -0.36) * NA_PRZOD, 0.76, 0.2, 9) end
end
local function trojkacik(w) -- chorągiewka: u góry y = 0
	w("ch", ROZ):cien(0.8, 1):plachta(CF(), { { V3(-0.62, 0, 0), V3(0, 0, 0), V3(0.62, 0, 0) }, { V3(-0.34, -0.75, 0.05), V3(0, -0.78, 0.08), V3(0.34, -0.75, 0.05) }, { V3(-0.07, -1.35, 0), V3(0, -1.42, 0), V3(0.07, -1.35, 0) } })
end
local function ulepsz(w) -- krąg ulepszania zagrody, promień 3: dwie strzałki w górę
	w("tarcza", RGB(255, 176, 60)):plama(CF(0, 0.02, 0), B.kolo(2.65, 36))
	w("rant", BIEL):pas(CF(0, 0.035, 0), B.kolo(2.65, 36), -0.28, 0)
	for i = 0, 1 do for _, x in { -1, 1 } do w("strzalka", BIEL):pudlo(CF(x * 0.62, 0.06, -0.62 + 1.15 * i) * KAT(0, -x * 0.82, 0), V3(1.95, 0.12, 0.62), 0.05) end end
	w("obrecz", RGB(255, 226, 150), NEON):obrecz(CF(0, 0.06, 0), 2.95, 0.15, 44, 6)
	w("swiatlo", RGB(255, 210, 130), NEON, 0.02):krycie(0.6, 0):powloka(44, 1, function(u, v)
		return V3(cos(u * TAU) * 2.95, 0.05 + 2.8 * v, sin(u * TAU) * 2.95)
	end, function(_, v) return V3(0, 0.05 + 2.8 * v, 0) end, true)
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
	drogi = drogi, lada = lada, markiza = markiza, krag = krag, but = but, butek = butek, notes = notes, pudelko = pudelko, bramka = bramka, murawa = murawa, ksiazki = ksiazki, notatnik = notatnik, olowek = olowek,
	cokol = cokol, zagroda = zagroda, brama = brama, choragiewka = trojkacik, ulepsz = ulepsz, czapka = czapka, opaska = opaska, biret = biret,
}
function M.nowe(rodzic)
	local dom = Instance.new("Folder")
	dom.Name = "Lobby"
	Swiat.postaw(rodzic)
	local s = setmetatable({ dom = dom, rodzic = rodzic, ruch = {}, koty = {}, tabl = {}, neony = {}, odlacz = {}, czesci = {}, gui = {} }, M)
	local osobne = {} -- warstwy, które na mapie zmieniają barwę; reszta wzoru skleja się w jedną siatkę
	for w in string.gmatch("lizak.tarcza wata.korona krzak.lisc kwiaty.platki pianka.a pianka.c lampa.czapka pilka.laty pilka.biel wzgorze.z butek.cholewka bramka.plotno notes.okladka lada.lada lada.tyl lada.plecy "
		.. "markiza.pas krag.tarcza zagroda.ziemia zagroda.brzeg zagroda.listwy zagroda.kule brama.rama choragiewka.ch wysepka.dol chmura.puch wieza.trzon wieza.pas wieza.kula ramka.rama", "%S+") do osobne[w] = true end
	local k = B.klocki(dom, nil, Swiat.lobby, osobne)
	s.kl = k
	table.insert(s.odlacz, Swiat.dodaj({ cz = k.cz, cf = k.cf, uklad = Swiat.lobby })) -- od razu, bo świat może się przesunąć w trakcie budowy
	for n, f in WZORY do k.wzor(n, f) end
	O.daj(k, { "lizak", "wata", "pianka", "krzak", "kwiaty", "trawka", "chmura", "wzgorze", "wysepka", "pilka", "lampa" })
	K.wzory(k, { "murL", "wieza", "ramka" })
	local RZUCA = { wata = 1.7, lizak = 0.7, krzak = 1.6, lampa = 1.3 }
	local function daj(n, cf, sk, kol)
		if RZUCA[n] and cf.Y == 0 and type(sk) == "number" then k.cien(cf, RZUCA[n] * sk) end
		return k.daj(n, cf, sk, kol)
	end
	local function rusza(o, f) table.insert(s.ruch, { cz = o.cz, f = f }) end -- f(t) → CFrame w układzie lobby

	-- ziemia razem z tym, co za ścianami, plac i ściany z trzech stron
	local TYL = D.TYL + 8
	k.b(V3(230, 3, TYL - WEJSCIE), RGB(112, 212, 132), CF(0, -1.62, (TYL + WEJSCIE) / 2))
	daj("drogi", CF())
	K.boki(k, "murL", WEJSCIE, D.TYL, 0)
	K.sciana(k, "murL", V3(-D.HX, 0, D.TYL), V3(D.HX, 0, D.TYL), 0, 0)
	for _, x in { -1, 1 } do daj("wieza", CF(x * (D.HX + 1), 0, D.TYL + 1), nil, { trzon = KREM, pas = ROZ, kula = ZLOTO }) end

		-- sklepy
	local STROJE = {
		buty = { lada = KORAL, tyl = RGB(38, 122, 140), kol = KORAL, dach = 9.0, napis = "SHOES", tab = KORAL },
		bramki = { lada = RGB(58, 176, 92), tyl = RGB(28, 104, 84), kol = RGB(58, 176, 92), dach = 9.0, napis = "GOALS", tab = RGB(40, 150, 78) },
		notatniki = { lada = LILA, tyl = RGB(84, 52, 156), kol = RGB(66, 128, 246), dach = 9.0, napis = "NOTEBOOKS", tab = RGB(66, 128, 246) },
	}
	for id, st in STROJE do
		local q = D.SKLEPY[id]
		local cf = q.cf
		s.czesci[id] = k.zbierz(function()
			daj("lada", cf, nil, { lada = st.lada, tyl = st.tyl, plecy = st.kol })
			for i = 0, 8 do daj("markiza", cf * CF(-8.8 + 2.2 * i, st.dach, -6.1), V3(1.1, 1, 1), { pas = if i % 2 == 0 then st.kol else BIEL }) end
			s.gui[id] = K.szyld(k, cf * CF(0, 10.05, -7.0), if #st.napis > 6 then 11.5 else 7.5, 1.8, st.tab, st.napis, BIEL)
		end)
		local kr = daj("krag", CF(q.p), nil, { tarcza = st.kol })
		table.insert(s.neony, { p = kr.swiatlo, f = q.p.X, kol = RGB(255, 210, 130) })
	end
	-- cały sklep robi się przezroczysty, gdy zasłania kotka
	local function sklep(id, f)
		local cz = s.czesci[id]
		table.move(k.zbierz(function() f(D.SKLEPY[id].cf) end), 1, 200, #cz + 1, cz)
		local p = D.SKLEPY[id].cf.Position
		local function r(x, y, z) return p + V3(x, y, z) end
		Swiat.zaslona(cz, { { r(-11, 0, -7), r(11, 11, 7) }, { r(-6, 11, -5), r(6, 19, 5) } }, s.gui[id])
	end
	sklep("buty", function(b)
		daj("pudelko", b)
		local bc = b * CF(0, 11.3, 0.2) * KAT(0, -pi / 2, 0)
		rusza(daj("but", bc, 1.16), function(t) return bc * KAT(0.035 * sin(t * 1.4), 0.10 * sin(t * 0.7), 0) end)
		for i = 0, 7 do -- buty na półkach
			local kol = CUKIERKI[(i * 2) % 6 + 1]
			daj("butek", b * CF(-5.7 + 3.8 * (i % 4), 3.72 + 2.6 * (i // 4), 3.9) * KAT(0, 0.9, 0), 0.19, { cholewka = kol })
		end
		for _, x in { -1, 1 } do daj("butek", b * CF(x * 5.4 + 0.5 * x, 3.12, -4.7) * KAT(0, x * 0.5 + 0.2, 0), 0.24, { cholewka = if x > 0 then BLEKIT else ZLOTO }) end
	end)

	sklep("bramki", function(b)
		daj("murawa", b)
		daj("bramka", b * CF(0, 10.8, -1.6), 1.12)
		local pc = b * CF(-2.6, 12.8, -3.6)
		rusza(daj("pilka", pc, 2), function(t)
			local h = abs(sin(t * 2.2))
			return pc * CF(0, 1.5 * h, 0) * KAT(t * 0.8, 0, t * 0.5)
		end)
		for i = 0, 5 do daj("pilka", b * CF(-5.5 + 4.4 * (i % 3) + 1.1 * (i // 3), 4.35 + 2.6 * (i // 3), 3.9) * KAT(i, i * 2, 0), 0.68, { laty = ({ KORAL, ATRAMENT, BLEKIT })[i % 3 + 1] }) end
		for i, x in { -5.4, 5.4 } do daj("bramka", b * CF(x, 3.1, -4.9), 0.24, { plotno = if i == 1 then KORAL else ZLOTO }) end
	end)

	sklep("notatniki", function(b)
		daj("ksiazki", b)
		local nc = b * CF(1.4, 11.05, 1.0) * KAT(0.10, 0.12, 0)
		rusza(daj("notatnik", nc, 0.98), function(t) return nc * KAT(0, 0.05 * sin(t * 0.8), 0.025 * sin(t * 1.3)) end)
		local oc = b * CF(-7.2, 11.3, -1.4) * KAT(0, 0.4, 0.20)
		rusza(daj("olowek", oc, 0.96), function(t) return oc * CF(0, 0.35 * abs(sin(t * 1.6)), 0) * KAT(0, 0.3 * sin(t * 0.8), 0.05 * sin(t * 1.6)) end)
		for i = 0, 7 do daj("notes", b * CF(-5.7 + 3.8 * (i % 4), 3.68 + 2.6 * (i // 4), 3.9) * KAT(0.1, 0.2, 0), 0.165, { okladka = CUKIERKI[(i * 5) % 6 + 1] }) end
		for _, x in { -1, 1 } do daj("notes", b * CF(x * 5.6, 3.12, -4.6) * KAT(0.2, -x * 0.3, 0), 0.2, { okladka = if x > 0 then RGB(142, 84, 214) else RGB(196, 128, 40) }) end
	end)

	-- zagrody
	for i, z in D.ZAGRODY do
		local kol = ZAGRODY[i]
		daj("zagroda", z.cf, nil, { ziemia = kol:Lerp(RGB(255, 240, 214), 0.62), brzeg = kol:Lerp(BIEL, 0.25), listwy = kol, kule = kol })
		local cz = daj("brama", z.cf, nil, { rama = kol }).cz
		local t = k.b(V3(8.9, 2.0, 0.76), ATRAMENT, z.tabliczka * CF(0, 6.95, 0))
		table.insert(cz, t)
		s.tabl[i] = { B.napis(t, Enum.NormalId.Front, "", BIEL, 0.86), B.napis(t, Enum.NormalId.Back, "", BIEL, 0.86) }
		K.zaslona(cz, z.tabliczka.Position + V3(0, 5.6, 0), 4.8, 4.8, 0.5, { s.tabl[i][1].Parent, s.tabl[i][2].Parent })
		s:tabliczka(i, nil)
	end
	local WATA = { RGB(252, 140, 208), RGB(136, 190, 255), RGB(188, 150, 250) }
	for i, x in { -48, -24, 0, 24, 48 } do -- w przerwach między zagrodami latarnia, krzewy i pianki
		daj("lampa", CF(x, 0, 45.6), 1.25, { czapka = CUKIERKI[i % 6 + 1] })
		daj("krzak", CF(x, 0, 51) * KAT(0, i, 0), 1.15, { lisc = if i % 2 == 0 then RGB(70, 196, 150) else RGB(86, 190, 90) })
		daj("pianka", CF(x, 0, 57.5) * KAT(0, i * 2, 0), 1.35, { a = CUKIERKI[i], c = CUKIERKI[i % 6 + 1] })
		daj("krzak", CF(x, 0, 64) * KAT(0, i * 2, 0), 1.15, { lisc = if i % 2 == 0 then RGB(86, 190, 90) else RGB(70, 196, 150) })
		daj("wata", CF(x, 0, 71.6) * KAT(0, i * 1.7, 0), 1.6, { korona = WATA[i % 3 + 1] })
	end

	-- wzdłuż ścian latarnie z chorągiewkami i trochę zieleni; sam plac zostaje pusty
	for _, x in { -1, 1 } do
		local zz = { -15, 4, 23, 42 }
		for i, z in zz do
			daj("lampa", CF(x * 71.4, 0, z), 1.3, { czapka = CUKIERKI[(i + (if x > 0 then 3 else 0)) % 6 + 1] })
			if i > 1 then
				local a, c = V3(x * 71.4, 9.2, zz[i - 1]), V3(x * 71.4, 9.2, z)
				local function lina(u) return a:Lerp(c, u) - V3(0, 0.6 * 4 * u * (1 - u), 0) end
				for j = 0, 5 do
					local p, q = lina(j / 6), lina((j + 1) / 6)
					k.b(V3(0.09, 0.09, (q - p).Magnitude + 0.04), KREM, CFrame.lookAt((p + q) / 2, q))
					daj("choragiewka", CF((p + q) / 2) * KAT(0, x * pi / 2, 0), 1.1, { ch = CUKIERKI[(j + i) % 6 + 1] })
				end
			end
			if i < 4 then
				daj(if i % 2 == 0 then "krzak" else "kwiaty", CF(x * 71.2, -0.08, z + 6) * KAT(0, i * 2, 0), 1.15, if i % 2 == 0 then nil else { platki = CUKIERKI[i + 1] })
				daj(if i % 2 == 0 then "kwiaty" else "pianka", CF(x * 71.2, -0.08, z + 12) * KAT(0, i, 0), 1.15, if i % 2 == 0 then { platki = CUKIERKI[i] } else { a = CUKIERKI[i + 1], c = CUKIERKI[i + 3] })
			end
		end
		-- za sklepami i przy wejściu na łąkę
		for i, q in { { 30, -45, 2.3, 1 }, { 47, -47, 2.7, 2 }, { 56, -45, 2.2, 3 }, { 69, -42, 2.6, 1 }, { 70.6, -25, 1.8, 2 } } do daj("wata", CF(x * q[1], 0, q[2]) * KAT(0, i * 1.7 + x, 0), q[3], { korona = WATA[q[4]] }) end
		daj("lizak", CF(x * 30.4, 0, -39.4) * KAT(0, -x * 0.5 + pi, 0), 1.7, { tarcza = if x < 0 then ZLOTO else LILA })
		daj("lizak", CF(x * 50, 0, -40.5) * KAT(0, -x * 0.3 + pi, 0), 2.3, { tarcza = if x < 0 then ROZ else BLEKIT })
		daj("krzak", CF(x * 27.6, 0, -40.4) * KAT(0, 2, 0), 1.35, { lisc = RGB(70, 196, 150) })
		daj("pianka", CF(x * 27, 0, -37.4), 1.4, { a = if x < 0 then BLEKIT else ROZ, c = ZLOTO })
		daj("krzak", CF(x * 63, 0, -41.5) * KAT(0, 1, 0), 1.6)
		for i, q in { { 25.6, -39.2 }, { 24.8, -41.8 }, { 51, -36.8 } } do daj(if i % 2 == 0 then "trawka" else "kwiaty", CF(x * q[1], -0.08, q[2]) * KAT(0, i * 2, 0), 1.5, if i % 2 == 0 then nil else { platki = CUKIERKI[i + 1] }) end
	end
	daj("cokol", D.POMNIK)
	k.cien(D.POMNIK, 8.4, 8.4, 0.42)
	daj("pilka", D.POMNIK * CF(1.75, 5.05, -2.35) * KAT(0.5, 0.6, 0), 1.65, { biel = RGB(255, 214, 104), laty = RGB(226, 142, 40) })

	-- krąg ulepszania: jeden, przestawiany pod zagrodę gracza
	s.krag = { od = #k.cz + 1 }
	s.krag.o = daj("ulepsz", CF(0, -50, 0))
	for _, p in s.krag.o.cz do p.Parent = nil end
	table.insert(s.neony, { p = s.krag.o.swiatlo, f = 0, kol = RGB(255, 210, 130) })

	-- cienie pod tym, co stoi na ziemi
	for _, q in D.SKLEPY do k.cien(q.cf * CF(0, 0, -1.4), 13.5, 9.6, 0.42) end
	k.cienie(ATRAMENT)

	-- dookoła: cukrowe pagórki za ścianami, piłka jak księżyc, latające wyspy, chmury
	for _, q in { { -116, 40, 44, 13, RGB(255, 190, 226) }, { -112, -16, 40, 10, RGB(166, 232, 206) }, { 114, 22, 46, 14, RGB(200, 180, 252) }, { 116, -30, 38, 10, RGB(255, 190, 226) }, { -64, 126, 46, 12, RGB(200, 180, 252) }, { 30, 136, 60, 17, RGB(255, 190, 226) }, { 92, 118, 40, 10, RGB(166, 232, 206) } } do
		daj("wzgorze", CF(q[1], -20, q[2]) * KAT(0, q[1], 0), V3(q[3] * 1.25, q[4] + 20, q[3] * 1.1), { z = q[5] })
	end
	for i, q in { { -110, 11.4, 38, 3.4 }, { -120, 9, 24, 2.8 }, { 112, 12.4, 26, 3.4 }, { 122, 11, 8, 2.9 }, { -58, 10.4, 122, 3 }, { 24, 15.6, 130, 3.4 }, { 40, 15, 138, 3 }, { 90, 8.4, 114, 2.8 } } do daj("wata", CF(q[1], q[2], q[3]) * KAT(0, i * 1.7, 0), q[4], { korona = WATA[i % 3 + 1] }) end
	local kc = CF(128, 74, 210)
	rusza(daj("pilka", kc, 21, { biel = RGB(255, 236, 248), laty = RGB(176, 132, 232) }), function(t) return kc * KAT(0.3, t * 0.05, 0) end)
	for i, q in { { -150, 26, 4, 7.5 }, { 156, 32, -10, 7.5 }, { -104, 36, 150, 7 }, { -10, 44, 190, 7.5 } } do
		local cf = CF(q[1], q[2], q[3]) * KAT(0, i * 1.3, 0)
		daj("wysepka", cf, q[4], { dol = if i % 2 == 0 then RGB(188, 130, 230) else RGB(240, 146, 206) })
		daj("wata", cf * CF(-0.8 * q[4], 0, 0.2), q[4] * 0.62, { korona = if i % 2 == 0 then RGB(252, 150, 214) else RGB(140, 192, 255) })
		daj("lizak", cf * CF(0.9 * q[4], 0, 0) * KAT(0, -i * 1.3, 0), q[4] * 0.5, { tarcza = CUKIERKI[i % 6 + 1] })
	end
	local ch = {}
	for i = 1, 14 do -- półkole chmur z tyłu i po bokach; z przodu są pasy
		local f = -0.25 + (pi + 0.5) * (i - 0.5) / 14
		local r = 150 + 46 * los(i, 61)
		table.insert(ch, { cos(f) * r, -13 + 5 * los(i, 62), 10 + sin(f) * r, 14 + 7 * los(i, 63) })
	end
	for i = 1, 7 do
		local f = pi * (i - 0.5) / 7
		table.insert(ch, { cos(f) * 270, 40 + 60 * los(i, 64), 20 + sin(f) * 270, 11 + 8 * los(i, 65) })
	end
	O.chmury(k, ch, RGB(255, 250, 255), RGB(255, 206, 236))

	table.insert(s.odlacz, Swiat.dodaj(function() if s.t then s:_ruchy() end end)) -- ruchome ozdoby w tej samej chwili ruchu, bez mrugnięcia
	s:_pomnik()
	s:_sprzedawcy()
	dom.Parent = rodzic
	s.jest = true
	return s
end

---------------------------------------------------------------- pomnik i sprzedawcy: modele kotka
local function kotek(dom, barwy, skala)
	local p
	local stara = Postac.SKALA
	Postac.SKALA = stara * skala -- skala jest czytana od razu, na początku budowy, więc zaraz wraca zwykła
	task.spawn(function() p = Postac.nowa({ kosci = DaneKota.kosci, siatki = DaneKota.siatki, barwy = barwy }, dom, false) end)
	Postac.SKALA = stara
	while not p do task.wait() end
	p.cien.Transparency = 1
	return p
end
function M:_pomnik()
	local barwy = {}
	for i = 1, #DaneKota.barwy do barwy[i] = "FFC84A" end
	barwy[2], barwy[7], barwy[9], barwy[13] = "F0A430", "F0A430", "FFE28A", "F0A430"
	barwy[3], barwy[8], barwy[12] = "FFE6A0", "F6B63C", "FFE28A"
	barwy[4], barwy[5] = "7A4210", "FFF0C0" -- oczy ciemniejsze, żeby pyszczek był czytelny
	local p = kotek(self.dom, barwy, 1.95)
	p:ustaw(Swiat.lobby() * D.POMNIK * CF(-0.4, 3.4, 0.7), { t = 1, dt = 1 / 60 })
	-- prawa łapa na piłce, prawa ręka w górze: raz ustawiony, dalej tylko jeździ ze światem
	local k = p.k
	local cf = Swiat.lobby() * D.POMNIK * CF(-0.4, 3.4, 0.7)
	local st = p:_noga(p.R, "Right", cf * V3(0.62 * k, 0.32 + 1.05 * k, -0.86 * k))
	p.R.RightFoot = CFrame.lookAlong(st, cf.LookVector) * KAT(0.15, 0, 0)
	p:_reka(p.R, "Right", 158, 22, 14, 0)
	for _, c in p.cz do c.m.CFrame = p.R[c.k] or p.R.Head end
	for _, o in p.oczy do for _, q in { o.lid, o.a, o.b } do q.Transparency = 1 end end
	table.insert(self.odlacz, Swiat.dodaj(p.dom))
end
function M:_sprzedawcy()
	for id, st in KOTY do
		local barwy = table.clone(DaneKota.barwy)
		barwy[1], barwy[2], barwy[3], barwy[7], barwy[8], barwy[9] = st.futro, st.pregi, st.jasne, st.ucho, st.stroj, st.dodatki
		barwy[12], barwy[13], barwy[14] = st.szal[1], st.szal[2], st.brwi
		local p = kotek(self.dom, barwy, WIEKSZY)
		for _, o in p.oczy do o.lid.Color = Color3.fromHex(st.futro) end
		-- nakrycie głowy chodzi razem z kotkiem, a nie jak nieruchome części lobby
		local kl = self.kl
		local od = #kl.cz
		local glowa = kl.daj(if id == "buty" then "czapka" elseif id == "bramki" then "opaska" else "biret", CF(), WIEKSZY).cz
		for _, c in glowa do c.Parent = p.dom end
		for _, c in p.cz do table.insert(self.czesci[id], c.m) end -- przezroczyścieje razem ze sklepem
		table.move(glowa, 1, #glowa, #self.czesci[id] + 1, self.czesci[id])
		for i = #kl.cz, od + 1, -1 do kl.cz[i], kl.cf[i] = nil, nil end
		table.insert(self.odlacz, Swiat.dodaj(p.dom))
		self.koty[id] = { p = p, glowa = glowa, cf = D.SKLEPY[id].kasa, macha = 0, f = #id * 1.7, wzrok = 0 }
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
	p:ustaw(Swiat.lobby() * k.cf, { t = t + k.f, dt = dt, wzrok = k.wzrok, skok = hop + 0.10 * k.macha * abs(sin(t * 5)) })
	if k.macha > 0.02 then -- macha prawą łapą
		local m = k.macha
		p:_reka(p.R, "Right", -8 + 172 * m, 12 + m * (14 + 24 * sin(t * 9)), 22 + m * 12 * sin(t * 9 + 0.8), 0)
		for _, c in p.cz do if table.find(RAMIE, c.k) then c.m.CFrame = p.R[c.k] end end
	end
	for _, c in k.glowa do c.CFrame = p.R.Head end
end

---------------------------------------------------------------- co klatkę
function M:_ruchy()
	local C, t = Swiat.lobby(), self.t
	local cz, cf = {}, {}
	for _, r in self.ruch do
		local q = C * r.f(t)
		for _, p in r.cz do
			table.insert(cz, p)
			table.insert(cf, q)
		end
	end
	workspace:BulkMoveTo(cz, cf, Enum.BulkMoveMode.FireCFrameChanged)
end
function M:ustaw(t, dt, stan)
	self.t = t
	if not self.jest or not Swiat.blisko(WEJSCIE, D.TYL) then return end
	self:_ruchy()
	local g = stan and stan.gracz or Swiat.p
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
function M:mojaZagroda(nr) -- krąg widzi tylko właściciel, bo lobby rysuje każdy u siebie
	local z = nr and D.ZAGRODY[nr]
	for i, p in self.krag.o.cz do
		local cf = if z then CF(z.ulepsz.p) * KAT(0, pi, 0) else CF(0, -50, 0) -- strzałki w górę dla kogoś, kto patrzy na zagrodę
		self.kl.cf[self.krag.od + i - 1] = cf
		p.CFrame = Swiat.lobby() * cf
		p.Parent = if z then self.dom else nil
	end
end
function M:usun()
	self.jest = false
	for _, f in self.odlacz do f() end
	for _, p in self.krag.o.cz do p:Destroy() end
	self.kl.zwolnij()
	self.dom:Destroy()
	Swiat.sprzataj()
	table.clear(self.ruch)
	table.clear(self.koty)
end
return M
