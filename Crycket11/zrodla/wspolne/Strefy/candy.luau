--!optimize 2
-- PAS 3, CANDY: cukierkowa wyspa w niebie o zachodzie. Płot z cukrowych lasek, lizaki, drzewka z waty, gwiazdki.
-- Za bramką łuk z cukierków, a za nim koniec korytarza: wielki tort, ściana i tęcza.
local Wspolne = game:GetService("ReplicatedStorage"):WaitForChild("Pojedynek"):WaitForChild("Wspolne")
local L = require(Wspolne:WaitForChild("Klocki"))
local S = require(Wspolne:WaitForChild("Siatki"))
local B = require(script.Parent.Bryly)
local O = require(script.Parent.Ozdoby)
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi, abs = math.sin, math.cos, math.pi, math.abs
local TAU, NEON = 2 * pi, Enum.Material.Neon
local NA_PRZOD = B.NA_PRZOD
local los = O.los
local ROZ, KREM, BLEKIT, LILA, MIETA, CYTRYNA = RGB(248, 134, 208), RGB(255, 240, 250), RGB(120, 196, 250), RGB(172, 138, 244), RGB(116, 224, 196), RGB(255, 216, 120)
local BIEL, ZLOTO = RGB(255, 250, 250), RGB(255, 196, 72)
local CUKIERKI = { ROZ, BLEKIT, LILA, CYTRYNA, MIETA }
local TECZA = { RGB(255, 112, 140), RGB(255, 176, 96), RGB(255, 222, 120), RGB(124, 222, 150), RGB(112, 190, 255), RGB(186, 140, 250) }
local PION = KAT(-pi / 2, 0, 0) -- obręcz leżąca → stojąca, kąty 0–pi nad ziemią
local DNO = -18

local st = {
	ziemia = RGB(110, 214, 132), brzeg = KREM, mur = "murC", wieza = { trzon = KREM, pas = ROZ, kula = LILA },
	szyld = { y = 11.9, z = -2.1, tlo = RGB(160, 118, 240) }, sciezka = { ROZ, RGB(255, 226, 240), RGB(250, 170, 214) },
	linie = RGB(255, 250, 255), pasy = { RGB(122, 222, 140), RGB(98, 204, 126) }, punkt = { ROZ, KREM, ROZ },
	trybuny = { LILA, RGB(146, 116, 226) },
	futra = { RGB(244, 150, 66), RGB(250, 240, 236), RGB(116, 108, 140), RGB(250, 190, 210), RGB(160, 200, 246), RGB(236, 200, 130) },
	koszulki = CUKIERKI, cien = RGB(38, 62, 96),
	ozdoby = { "lizak", "wata", "pianka", "wysepka", "pilka" },
}
function st.slupek(w, cf, nr) -- cukrowa laska z kulką, wys. 2.8
	w("krem", KREM):cien(0.86, 1):toczone(cf, { { 0.3, 0 }, { 0.3, 2.0 } }, 8)
	for i = 0, 1 do w("roz", ROZ):cien(0.86, 1):toczone(cf * CF(0, 0.02 + i, 0), { { 0.28, 0 }, { 0.36, 0.05 }, { 0.36, 0.45 }, { 0.28, 0.5 } }, 8) end
	w(if nr % 2 == 0 then "blekit" else "zolty", if nr % 2 == 0 then BLEKIT else CYTRYNA):cien(0.8, 1):kula(cf * CF(0, 2.32, 0), V3(1, 1, 1), 8, 5)
end
function st.przeslo(w, a, b)
	local m, d = (a + b) / 2, (b - a).Magnitude
	w("krem", KREM):cien(0.82, 1):pudlo(CF(m + V3(0, 1.45, 0)), V3(0.26, 0.42, d), 0.12):pudlo(CF(m + V3(0, 0.7, 0)), V3(0.22, 0.3, d), 0.1)
end

local function gwiazda(kol, wn) -- zaokrąglona gwiazdka z poświatą (kształt z areny Sonic Fracture)
	local em = L.siatka()
	L.naroza(em, 0.72)
	local N = 40
	local a, c, p, z = em:AddColor(S.E(wn), 1), em:AddColor(S.E(kol), 1), em:AddColor(S.E(kol), 0.35), em:AddColor(S.E(kol), 0)
	local function k(j, d)
		local f = j / N * 2 * pi
		local x = abs((f * 5 / (2 * pi)) % 1 - 0.5) * 2
		return V3(sin(f), cos(f), 0) * (0.25 + 0.25 * x ^ 1.35 * (1 - 0.10 * x ^ 8) + d)
	end
	local function troj(q, w, e, kq, kw, ke) em:SetFaceColors(em:AddTriangle(em:AddVertex(q), em:AddVertex(w), em:AddVertex(e)), { kq, kw, ke }) end
	for j = 0, N - 1 do
		local a0, a1, b0, b1, c0, c1 = k(j, -0.05), k(j + 1, -0.05), k(j, 0), k(j + 1, 0), k(j, 0.12), k(j + 1, 0.12)
		troj(Vector3.zero, a0, a1, a, a, a)
		troj(a0, b0, b1, c, c, c)
		troj(a0, b1, a1, c, c, c)
		troj(b0, c0, c1, p, z, z)
		troj(b0, c1, b1, p, z, p)
	end
	local m = L.czesc(em, NEON, 0.02)
	m.DoubleSided = true
	return m
end

function st.wzory(k)
	k.wzor("lukC", function(w) -- łuk z cukierków, promień 17
		for i = 0, 23 do
			local n = i % 4
			w(if n == 0 then "roz" elseif n == 2 then "blekit" else "krem", if n == 0 then ROZ elseif n == 2 then BLEKIT else KREM):cien(0.82, 1):obrecz(PION, 17, 1.15, 3, 10, (i + 0.08) / 24 * pi, 0.84 / 24 * pi)
		end
		w("neon", RGB(150, 232, 250), NEON):obrecz(PION, 15.3, 0.3, 40, 6, 0, pi)
		-- medalion z łapą na szczycie i dwie wielkie kule u podstawy
		w("medal", LILA):cien(0.8, 1):placek(CF(0, 17.2, 0) * B.NA_PRZOD, B.kolo(0.01, 30), { { 2.7, -1.4 }, { 3.1, -1.0 }, { 3.1, 1.0 }, { 2.7, 1.4 } })
		w("krem"):lapa(CF(0, 17.05, -1.4) * B.NA_PRZOD, 1.6, 0.7, 12):lapa(CF(0, 17.05, 1.4) * KAT(0, pi, 0) * B.NA_PRZOD, 1.6, 0.7, 12)
		for _, x in { -1, 1 } do w("medal"):kula(CF(x * 17, 0.4, 0), V3(4.6, 3.6, 4.6), 16, 9) end
	end)
	k.wzor("bramacandy", function(w)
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
	end)
	k.wzor("tort", function(w) -- trzypiętrowy tort ze złotą piłką na szczycie, wys. 21
		for i, q in { { 11, 0, 6.4, "krem" }, { 7.6, 6.2, 5.2, "roz" }, { 4.6, 11.2, 4.2, "lila" } } do
			local r, y, h = q[1], q[2], q[3]
			w(q[4], ({ KREM, ROZ, LILA })[i]):cien(0.78, 1):walec(CF(0, y + h / 2, 0), r, h, 0.6, 34)
			-- lukier spływający z każdego piętra
			w("polewa", RGB(255, 252, 255)):cien(0.86, 1):placek(CF(), B.kolo(r - 0.2, 44), { { 0.1, function(_, n) return y + h - 0.9 - 1.5 * abs(sin(n * 0.43)) end }, { 0.62, function(_, n) return y + h - 0.7 - 1.5 * abs(sin(n * 0.43)) end }, { 0.72, y + h - 0.4 }, { 0.3, y + h + 0.3 }, { -0.8, y + h + 0.36 } }, true)
			for j = 1, 8 do -- kule na brzegach
				local f = (j + i * 0.5) / 8 * TAU
				w(if j % 2 == 0 then "blekit" else "zolty", if j % 2 == 0 then BLEKIT else CYTRYNA):cien(0.8, 1):kula(CF(cos(f) * (r - 0.7), y + h + 0.9, sin(f) * (r - 0.7)), V3(1.5, 1.5, 1.5), 9, 6)
			end
		end
		w("zolty"):lapa(CF(0, 3.1, 11) * KAT(0, pi, 0) * NA_PRZOD, 1.9, 0.6, 12)
		for j = -1, 1 do -- świeczki
			local x = j * 2.5
			w("blekit"):walec(CF(x, 16.8, 0.6), 0.36, 2.8, 0.1, 8)
			w("plomien", RGB(255, 206, 120), NEON):kula(CF(x, 18.8, 0.6), V3(0.8, 1.4, 0.8), 8, 6)
		end
	end)
	for i, kol in TECZA do
		k.wzor("tecza" .. i, function(w) w("t", kol:Lerp(KREM, 0.2)):obrecz(PION, 62 - 3.0 * i, 1.6, 40, 6, 0, pi) end)
	end
end

function st.buduj(c)
	local k, daj = c.k, c.daj
	local function lizak(x, z, sk, kol, obr) daj("lizak", x, z, sk, obr, { tarcza = kol }, 0.7) end
	local function wata(x, z, sk, kol, y) daj("wata", x, z, sk, x + z, { korona = kol }, if y then nil else 1.6, y) end
	local ROZW, NIEB, FIOL = RGB(250, 150, 220), RGB(150, 200, 250), RGB(200, 160, 250)
	-- za bramką: łuk z cukierków, tort i ściana
	c.K.zaslona(k.daj("lukC", CF(0, -0.5, -55.4)).cz, V3(0, 9, -55.4 + c.zl), 16, 9, 1.6)
	k.daj("tort", CF(0, -0.1, -67.4))
	k.cien(CF(0, 0, -67.4), 13.5, 13.5, 0.4)
	local pc = CF(0, 21.2, -67.4)
	c.rusza(k.daj("pilka", pc, 2.7, { biel = ZLOTO, laty = RGB(255, 250, 240) }), function(t) return pc * CF(0, 0.5 * sin(t * 1.3), 0) * KAT(0.3, t * 0.6, 0) end)
	k.cien(CF(-17, 0, -55.4), 3.4, 3.4, 0.4)
	k.cien(CF(17, 0, -55.4), 3.4, 3.4, 0.4)
	c.K.sciana(k, st.mur, V3(-c.LD.HX, 0, c.LD.KONIEC), V3(c.LD.HX, 0, c.LD.KONIEC), pi, c.zl)
	c.K.boki(k, st.mur, c.LD.KONIEC, c.LD.DO, c.zl)
	for _, x in { -1, 1 } do
		k.daj("wieza", CF(x * (c.LD.HX + 1), 0, c.LD.KONIEC - 1), nil, st.wieza)
		lizak(x * 24, -46, 2.4, BLEKIT)
		lizak(x * 40, -44, 2.9, ROZ, x * 0.3)
		lizak(x * 27, -63, 3.0, CYTRYNA, x * 0.3)
		wata(x * 32.6, -42, 2.0, ROZW)
		wata(x * 35.6, -56, 2.6, NIEB)
		wata(x * 21, -73.6, 2.2, FIOL)
		wata(x * 47, -68, 3.0, ROZW)
		wata(x * 64, -72, 2.6, FIOL)
		wata(x * 50, -36, 2.3, FIOL)
		lizak(x * 33.4, -26.5, 1.8, CYTRYNA, -x * 0.7)
		for i, q in { { 33, 50, 1.7 }, { 38, 60, 1.9 }, { 31.4, 65.6, 1.6 }, { 45, 52, 1.8 }, { 20.4, -44, 1.4 }, { 14.4, -47, 1.3 }, { 31, -34, 1.5 } } do -- przy wejściu tylko niskie
			daj("pianka", x * q[1], q[2], q[3], i * 2.1 + x, { a = CUKIERKI[i % 5 + 1], c = CUKIERKI[(i + 2) % 5 + 1] }, 1.0)
		end
	end
	-- lodowe pagórki między trybunami a ścianą
	for _, q in { { -60, 34, 21, 6, RGB(255, 190, 226) }, { -59, -4, 20, 5, RGB(166, 232, 206) }, { 60, 26, 22, 6.4, RGB(200, 180, 252) }, { 60, -10, 19, 4.8, RGB(255, 190, 226) }, { -64, 63, 15, 3.6, RGB(200, 180, 252) }, { 64, 62, 16, 3.6, RGB(166, 232, 206) } } do
		k.daj("wzgorze", CF(q[1], -0.2, q[2]) * KAT(0, q[1], 0), V3(q[3], q[4], q[3] * 0.9), { z = q[5] })
	end
	for i, q in { { -60, 34, 2.7, 5.6 }, { -50, 20, 1.9, 2.4 }, { -61, -6, 2.4, 4.6 }, { 60, 25, 2.8, 6 }, { 51, 40, 1.9, 2.2 }, { 61, -11, 2.3, 4.4 }, { -66, 58, 1.9, 2.8 }, { 66, 58, 2.0, 2.8 } } do wata(q[1], q[2], q[3], ({ ROZW, NIEB, FIOL })[i % 3 + 1], q[4]) end
	for i, q in { { -52, 6, 2.6 }, { -66, 14, 2.4 }, { 50, 8, 2.6 }, { 67, 6, 2.2 }, { -46, -24, 2.2 }, { 46, -23, 2.4 }, { -62, -30, 3 }, { 62, -34, 3 } } do lizak(q[1], q[2], q[3], CUKIERKI[i % 5 + 1], if q[1] > 0 then 0.9 else -0.9) end

	-- dookoła: tęcza za tortem, latające wyspy, gwiazdki, chmury
	for i = 1, 6 do k.daj("tecza" .. i, CF(0, -34, -210), 2.3) end
	for i, q in { { -110, 8, 30, 7 }, { 114, 12, -8, 7.5 }, { -96, 30, -104, 6.5 }, { 104, 26, -112, 6 }, { -168, 40, -40, 8 }, { 172, 44, 50, 8 } } do
		local cf, r = CF(q[1], q[2], q[3]) * KAT(0, i * 1.3, 0), q[4]
		k.daj("wysepka", cf, r, { dol = if i % 2 == 0 then RGB(188, 130, 230) else RGB(240, 146, 206) })
		k.daj("wata", cf * CF(-0.8 * r, 0, 0.2), r * 0.6, { korona = if i % 2 == 0 then RGB(250, 160, 226) else RGB(150, 206, 250) })
		k.daj("lizak", cf * CF(0.9 * r, 0, 0) * KAT(0, -i * 1.3, 0), r * 0.5, { tarcza = CUKIERKI[i % 5 + 1] })
	end
	for _, q in { { -122, 40, 40, 13, RGB(255, 190, 226) }, { 120, -30, 42, 14, RGB(200, 180, 252) }, { 116, 54, 38, 11, RGB(166, 232, 206) }, { -120, -46, 40, 12, RGB(200, 180, 252) } } do
		k.daj("wzgorze", CF(q[1], DNO - 2, q[2]), V3(q[3] * 1.2, q[4] - DNO + 2, q[3] * 1.1), { z = q[5] })
	end
	local ch = {}
	for i = 1, 9 do -- półkole chmur za końcem korytarza
		local f = pi + (i - 0.5) / 9 * pi
		table.insert(ch, { cos(f) * 170, -13 + 5 * los(i, 115), -70 + sin(f) * 110, 14 + 7 * los(i, 114) })
	end
	for _, q in { { -170, -12, 50, 14 }, { 172, -12, 40, 15 }, { -140, 66, -190, 11 }, { 130, 78, -200, 12 }, { -30, 96, -230, 10 } } do table.insert(ch, q) end
	O.chmury(k, ch, RGB(255, 206, 240), RGB(214, 166, 250))
	local wz = { gwiazda(RGB(255, 206, 120), RGB(255, 250, 220)), gwiazda(RGB(255, 120, 214), RGB(255, 214, 246)), gwiazda(RGB(110, 226, 255), RGB(214, 246, 255)) }
	for i, q in { { V3(-34, 24, -84), 5 }, { V3(33, 26, -86), 5.5 }, { V3(-17, 36, -100), 6 }, { V3(20, 40, -104), 5 }, { V3(56, 34, -96), 7 }, { V3(-58, 38, -96), 7 }, { V3(2, 47, -116), 6 } } do
		local cf = CF(q[1])
		local o = { cz = k.zbierz(function() k.czesc(wz[i % 3 + 1], q[2], cf) end) }
		c.rusza(o, function(t) return cf * CF(0, 0.8 * sin(t * 0.9 + i * 1.7), 0) * KAT(0, 0, 0.22 * sin(t * 0.7 + i * 1.7)) end)
	end
	for _, m in wz do m:Destroy() end
end
return st
