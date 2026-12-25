--!optimize 2
-- STREFA TRAWA: łąka na wsi w słoneczny dzień. Drewniany płot, wiatrak z kręcącymi się śmigłami, wielka jabłoń, wzgórza, stodoła i owce.
local B = require(script.Parent.Bryly)
local O = require(script.Parent.Ozdoby)
local V3, CF, RGB, KAT = Vector3.new, CFrame.new, Color3.fromRGB, CFrame.Angles
local sin, cos, pi = math.sin, math.cos, math.pi
local los = O.los
local BIEL, DREWNO, CZERW, ZOLTY, BLEKIT = RGB(255, 252, 244), RGB(222, 156, 96), RGB(240, 84, 72), RGB(255, 206, 76), RGB(84, 164, 250)
local KWIATY = { RGB(255, 252, 244), RGB(255, 128, 150), RGB(255, 210, 84), RGB(150, 160, 255) }
local ROWNINA = -14 -- wysokość łąki dookoła wzniesienia z boiskiem

local st = {
	jasne = true, niebo = { { 0, RGB(150, 214, 130) }, { 0.46, RGB(170, 216, 220) }, { 0.5, RGB(190, 230, 252) }, { 0.56, RGB(124, 198, 252) }, { 0.68, RGB(74, 160, 246) }, { 1, RGB(40, 108, 224) } },
	obrzeze = RGB(112, 200, 84), brzeg = RGB(94, 184, 76), krople = 2.0,
	warstwy = { RGB(178, 118, 74), RGB(158, 100, 62), RGB(196, 140, 92), RGB(140, 92, 60) },
	linie = RGB(255, 255, 250), pasy = { RGB(136, 218, 98), RGB(114, 202, 86) }, punkt = { BIEL, CZERW, BIEL },
	trybuny = { RGB(214, 148, 92), RGB(186, 120, 74) },
	futra = { RGB(244, 150, 66), RGB(250, 240, 230), RGB(120, 112, 128), RGB(196, 140, 92), RGB(236, 200, 130), RGB(92, 84, 104) },
	koszulki = { CZERW, BLEKIT, ZOLTY, BIEL, RGB(92, 196, 96) }, flaga = CZERW, cien = RGB(30, 84, 52),
	SWIATLO = { Brightness = 1.4, Ambient = RGB(156, 158, 158), OutdoorAmbient = RGB(156, 158, 158) },
	ozdoby = { "drzewo", "jablka", "krzak", "kwiaty", "trawka", "siano", "wzgorze" },
}

function st.wzory(k)
	k.wzor("slupekT", function(w)
		w("drewno", DREWNO):cien(0.72, 1):pudlo(CF(0, 1.05, 0), V3(0.62, 2.5, 0.62), 0.16)
		w("czubek", RGB(255, 226, 176)):cien(0.86, 1):pudlo(CF(0, 2.36, 0), V3(0.84, 0.34, 0.84), 0.15)
	end)
	k.wzor("zerdzT", function(w) w("z", RGB(240, 180, 118)):cien(0.8, 1):pudlo(CF(0, 1.72, 0), V3(0.26, 0.42, 1), 0.12):pudlo(CF(0, 0.92, 0), V3(0.26, 0.42, 1), 0.12) end)
	k.wzor("wiatrak", function(w) -- wys. 13, przód w −Z
		w("mur", RGB(255, 242, 220)):cien(0.78, 1):toczone(CF(), { { 2.9, 0.9 }, { 2.55, 4.0 }, { 2.2, 8.6 } }, 20)
		w("kamien", RGB(186, 172, 170)):cien(0.8, 1):toczone(CF(), { { 0, -0.1 }, { 3.3, -0.1 }, { 3.35, 0.7 }, { 3.0, 1.2 }, { 2.7, 1.25 } }, 20)
		w("dach", CZERW):cien(0.80, 1):toczone(CF(), { { 0, 8.3 }, { 2.75, 8.3 }, { 2.95, 8.6 }, { 2.7, 9.0 }, { 1.5, 11.0 }, { 0.45, 12.6 }, { 0, 12.8 } }, 20)
		w("belki", RGB(170, 106, 62)):cien(0.8, 1):obrecz(CF(0, 5.0, 0), 2.50, 0.2, 24, 6):pudlo(CF(0, 2.2, -2.75) * KAT(0.1, 0, 0), V3(1.9, 3.1, 0.5), 0.2):walec(CF(0, 9.6, -2.3) * KAT(pi / 2, 0, 0), 0.34, 2.4, 0.1, 10)
		w("okno", RGB(255, 214, 110)):kula(CF(0, 6.7, -2.32), V3(1.25, 1.25, 0.4), 14, 6)
		w("belki"):obrecz(CF(0, 6.7, -2.38) * KAT(pi / 2 + 0.08, 0, 0), 0.68, 0.14, 18, 6)
	end)
	k.wzor("smigla", function(w) -- cztery śmigła, promień 6.4, oś Z
		w("piasta", CZERW):kula(CF(0, 0, -0.1), V3(1.2, 1.2, 1.0), 12, 8)
		for i = 0, 3 do
			local cf = KAT(0, 0, i * pi / 2)
			w("belka", RGB(170, 106, 62)):cien(1):pudlo(cf * CF(0, 3.2, 0), V3(0.3, 6.4, 0.3), 0.1)
			for j = 0, 3 do w("belka"):pudlo(cf * CF(0.72, 2.0 + 1.35 * j, 0.04), V3(1.6, 0.16, 0.16), 0.06) end
			w("plotno", BIEL):cien(1):pudlo(cf * CF(0.82, 4.0, 0.12), V3(1.36, 4.6, 0.1), 0.04)
		end
	end)
	k.wzor("stodola", function(w) -- szer. 10, wys. 10, przód w −Z
		w("sciany", CZERW):cien(0.76, 1):pudlo(CF(0, 3.2, 0), V3(10, 6.6, 12), 0.2):pudlo(CF(0, 6.9, 0) * KAT(0, 0, pi / 4), V3(5.6, 5.6, 11.8), 0.2)
		for _, x in { -1, 1 } do
			w("dach", RGB(112, 92, 128)):cien(0.82, 1):pudlo(CF(x * 3.05, 8.6, 0) * KAT(0, 0, -x * 0.72), V3(8.0, 0.6, 13.2), 0.25)
			w("biel", BIEL):pudlo(CF(x * 4.9, 3.2, -6), V3(0.5, 6.4, 0.4), 0.1):pudlo(CF(x * 2.1, 2.4, -6.05), V3(0.4, 4.6, 0.4), 0.1):pudlo(CF(0, 2.4, -6.05) * KAT(0, 0, x * 0.75), V3(0.36, 5.8, 0.36), 0.1)
		end
		w("biel"):pudlo(CF(0, 4.7, -6.05), V3(4.6, 0.4, 0.4), 0.1):pudlo(CF(0, 7.4, -6.0), V3(1.8, 1.8, 0.4), 0.15)
	end)
	k.wzor("owca", function(w) -- wys. 2.3, głowa w −Z
		local s = w("welna", RGB(255, 250, 240)):cien(0.78, 1)
		for _, q in { { 0, 1.35, 0.1, 1.9 }, { 0.45, 1.5, 0.75, 1.4 }, { -0.45, 1.45, 0.8, 1.4 }, { 0, 1.7, 0.3, 1.5 }, { 0, 1.35, -0.55, 1.4 }, { 0, 2.0, -0.95, 0.8 } } do s:kula(CF(q[1], q[2], q[3]), V3(1, 0.9, 1) * q[4], 9, 6) end
		local g = w("glowa", RGB(74, 60, 78)):cien(0.9, 1):kula(CF(0, 1.6, -1.3), V3(0.85, 0.95, 0.9), 10, 7)
		for _, x in { -1, 1 } do
			g:kula(CF(x * 0.55, 1.72, -1.15) * KAT(0, 0, -x * 0.5), V3(0.6, 0.26, 0.3), 7, 5)
			for _, z in { -0.5, 0.8 } do g:walec(CF(x * 0.42, 0.35, z), 0.16, 0.9, 0.05, 7) end
			w("welna"):kula(CF(x * 0.2, 1.72, -1.7), V3(0.2, 0.26, 0.12), 6, 4)
		end
	end)
	k.wzor("gora", function(w) -- odległa góra ze śniegiem: promień 1, wys. 1
		local function f(u, y) return (1 - y) ^ 1.15 * (1 + 0.12 * sin(u * 2 * pi * 5) + 0.05 * sin(u * 2 * pi * 9 + 2)) end
		w("skala", RGB(134, 170, 226)):cien(0.92, 1):powloka(30, 5, function(u, v) return V3(cos(u * 2 * pi) * f(u, v), v, sin(u * 2 * pi) * f(u, v)) end, function() return V3(0, -1, 0) end, true)
		w("snieg", RGB(250, 252, 255)):powloka(30, 3, function(u, v)
			local y = 0.64 + 0.07 * sin(u * 2 * pi * 5 + 1.4) + (0.37 - 0.07 * sin(u * 2 * pi * 5 + 1.4)) * v
			local r = f(u, math.min(y, 1)) + 0.012
			return V3(cos(u * 2 * pi) * r, y, sin(u * 2 * pi) * r)
		end, function() return V3(0, -1, 0) end, true)
	end)
end

function st.buduj(c)
	local k, W = c.k, c.W
	local function daj(n, x, z, sk, obr, kol, cien)
		if cien then k.cien(CF(x, 0, z), cien * sk, cien * sk) end
		return k.daj(n, CF(x, 0, z) * KAT(0, obr or 0, 0), sk, kol)
	end
	c.plot(6.5, function(p) k.daj("slupekT", CF(p)) k.cien(CF(p), 0.75, 0.75, 0.3) end, function(a, b) k.daj("zerdzT", CFrame.lookAt((a + b) / 2, b), V3(1, 1, (b - a).Magnitude)) end)

	-- za bramką: wiatrak po lewej, wielka jabłoń po prawej
	local wi = CF(-24.5, 0, W.z0 + 4.6) * KAT(0, pi - 0.28, 0)
	k.daj("wiatrak", wi, 1.08)
	k.cien(wi, 5, 5, 0.42)
	local os = wi * CF(0, 9.6 * 1.08, -3.9)
	c.rusza(k.daj("smigla", os, 1.08), function(t) return os * KAT(0, 0, t * 0.55) end)
	daj("drzewo", 24.5, W.z0 + 5.2, 2.35, 0.6, nil, 1.9)
	daj("jablka", 24.5, W.z0 + 5.2, 2.35, 0.6)
	for i, q in { { 16.4, -42.2, 1.35 }, { 32.5, -42.4, 1.5 }, { -15.6, -42.6, 1.2 }, { -32.6, -43, 1.6 }, { 35.6, -27, 1.35 }, { -35.4, -26.4, 1.5 } } do
		daj("drzewo", q[1], q[2], q[3], i * 1.3, if i % 3 == 0 then { korona = RGB(130, 206, 78) } else nil, 2.0)
		if i % 2 == 0 then daj("jablka", q[1], q[2], q[3], i * 1.3) end
	end
	for _, x in { -1, 1 } do
		daj("siano", x * 31.6, -31.8, 1.35, x * 0.5, nil, 1.3)
		daj("siano", x * 34.6, -34.4, 1.35, x * 1.4, nil, 1.3)
		daj("krzak", x * 20.2, -41.6, 1.25, x, nil, 1.6)
		daj("krzak", x * 37, -39, 1.4, x * 2, { lisc = RGB(126, 204, 84) }, 1.6)
		-- z tyłu tylko niskie: stoi tam kamera
		for i, q in { { 34.6, 50, 1.4 }, { 31.6, 57.5, 1.3 }, { 35.4, 63.6, 1.45 }, { 21, 66.4, 1.35 } } do daj("krzak", x * q[1], q[2], q[3], x * 3 + i, if i % 2 == 0 then { lisc = RGB(126, 204, 84) } else nil, 1.6) end
		daj("siano", x * 27, 65.4, 1.25, 0.3 * x, nil, 1.3)
		for i, q in { { 32, 53 }, { 36, 57 }, { 30.4, 62 }, { 17, 65 } } do daj("kwiaty", x * q[1], q[2], 1.4, i * 2, { platki = KWIATY[i] }) end
		for i = 0, 8 do -- kwiaty i trawa między płotem a trybuną
			local z = -21 + i * 8.2 + 2 * los(i, 41)
			if i % 2 == 0 then daj("kwiaty", x * 29.0, z, 0.95, i, { platki = KWIATY[(i // 2) % 4 + 1] }) else daj("trawka", x * 29.0, z, 1.1, i) end
		end
		for i, q in { { 14.6, -39.4 }, { 18.2, -44.4 }, { 28.6, -39.2 }, { 30.4, -26.2 }, { 37.2, -31.5 } } do daj(if i % 2 == 1 then "kwiaty" else "trawka", x * q[1], q[2], 1.4, i * 2, if i % 2 == 1 then { platki = KWIATY[i % 4 + 1] } else nil) end
	end
	daj("owca", 34.4, -38.2, 1.15, 2.4, nil, 1.3)
	daj("owca", -36.6, -34.8, 1.05, -2.2, nil, 1.3)
	daj("owca", 36.6, 59.6, 0.95, 1.0, nil, 1.3)

	-- dookoła: łąka, trzy plany wzgórz, góry, chmury
	k.b(V3(2, 1084, 1084), RGB(134, 210, 98), CF(0, ROWNINA - 1, -260) * KAT(0, 0, pi / 2), B.WALEC)
	local J1, J2, S1, S2, D1, D2 = RGB(126, 208, 88), RGB(150, 220, 98), RGB(108, 194, 92), RGB(168, 218, 104), RGB(120, 200, 146), RGB(142, 208, 170)
	for _, q in { -- x, z, promień, wysokość, barwa
		{ -78, -104, 64, 15, J1 }, { 82, -110, 70, 17, J2 }, { 4, -132, 74, 9, J2 }, { -130, -60, 70, 20, J2 }, { 132, -52, 72, 19, J1 },
		{ -130, 50, 84, 22, J1 }, { 130, 60, 86, 21, J2 }, { -60, 150, 92, 22, J2 }, { 64, 156, 90, 25, J1 }, { 4, 196, 110, 34, S1 },
		{ -170, -190, 120, 34, S1 }, { -48, -212, 120, 24, S2 }, { 72, -224, 124, 29, S1 }, { 196, -190, 120, 36, S2 }, { -230, -40, 120, 40, S1 }, { 232, -30, 120, 40, S2 },
		{ -300, -340, 170, 50, D1 }, { -120, -380, 180, 42, D2 }, { 60, -390, 180, 46, D1 }, { 250, -360, 170, 54, D2 },
	} do k.daj("wzgorze", CF(q[1], ROWNINA - 0.6, q[2]) * KAT(0, q[1], 0), V3(q[3], q[4], q[3] * 0.8), { z = q[5] }) end
	for i, q in { { -330, -500, 150, 84 }, { -190, -560, 170, 104 }, { -40, -600, 140, 82 }, { 110, -590, 170, 100 }, { 270, -540, 160, 92 } } do
		k.daj("gora", CF(q[1], ROWNINA - 2, q[2]) * KAT(0, i * 1.1, 0), V3(q[3], q[4], q[3] * 0.8))
	end
	-- na wzgórzach: stodoła, drzewa, bele i owce; y: wysokość zbocza w tym miejscu
	k.daj("stodola", CF(70, 1.6, -106) * KAT(0, pi - 0.55, 0), 1.7)
	for i, q in { { -58, -1.5, -98, 2.6 }, { -72, 0.4, -110, 3.1 }, { -92, -0.6, -112, 2.7 }, { 100, 0.6, -116, 3.0 }, { 45, -3.5, -112, 2.2 }, { -20, -6.6, -124, 2.4 }, { 16, -5.8, -138, 2.8 }, { -150, 14, -180, 4 }, { 60, 11, -210, 4.2 }, { 95, 11, -226, 3.8 }, { -40, 8.4, -206, 4 },
		{ -100, 0, 60, 3 }, { 104, 2, 70, 3.2 }, { -50, 4, 140, 3.4 }, { 40, 4, 146, 3 } } do
		k.daj("drzewo", CF(q[1], q[2], q[3]) * KAT(0, i * 1.9, 0), q[4], if i % 3 == 1 then { korona = RGB(130, 206, 78) } else nil)
	end
	for i, q in { { -40, -7.6, -100 }, { -47, -5.5, -94 }, { 34, -7.2, -104 }, { 21, -5.4, -128 }, { -22, -6.4, -114 } } do k.daj("owca", CF(q[1], q[2], q[3]) * KAT(0, i * 1.7, 0), 2.6) end
	k.daj("siano", CF(24, -5.6, -118) * KAT(0, 0.6, 0), 3)
	k.daj("siano", CF(50, -4.6, -98) * KAT(0, 2.0, 0), 3)
	local ch = { { -150, 46, -330, 13 }, { 20, 52, -420, 15 }, { 176, 50, -340, 14 }, { -60, 40, -290, 8 }, { 96, 44, -300, 9 }, { -230, 60, -200, 14 }, { 236, 64, -190, 14 }, { -40, 92, -230, 11 }, { 60, 112, -260, 13 }, { -150, 110, -150, 13 }, { 160, 118, -140, 14 },
		{ -170, 80, 60, 13 }, { 176, 84, 70, 13 }, { -60, 88, 180, 13 }, { 70, 76, 190, 12 }, { 0, 150, -60, 12 } }
	O.chmury(k, ch, RGB(255, 255, 255), RGB(232, 244, 255))
end
return st
